// 십자가로세로 카드 결제 서버 (2026-12-31)
//   POST /crossero-pay           { action: "status" | "create" | "confirm" | "recover", ... }  ← 브라우저(/pay.js)
//   POST /crossero-pay/webhook   ← 포트원 웹훅(서명 확인)
// 비밀값은 Supabase Secrets에만 둔다: PORTONE_API_SECRET, PORTONE_WEBHOOK_SECRET. 이 파일은 공개 저장소에 있으므로 값을 적지 않는다.
// 이용권은 포트원 API로 직접 조회한 결제가 상점·채널·금액·통화·주문번호까지 모두 맞을 때만 나간다.
// 배포: verify_jwt=false (브라우저 공개 키가 JWT가 아니고, 웹훅은 서명으로 확인한다)
import { verify, WebhookVerificationError } from "npm:@portone/server-sdk@0.21.0/webhook";

const STORE_ID = "store-ea9aeb2d-083b-4180-81b6-34f1d1b6381d";
const CHANNEL_KEY = "channel-key-cff1a1ab-55f7-4dd8-bdef-1040117d1b55";
const PORTONE = Deno.env.get("PORTONE_API_BASE") ?? "https://api.portone.io";
const PAYMENT_ID = /^CRS\d{6}-[A-Z2-9]{20}$/;
// KG이니시스는 이메일에 @ 와 . 말고 다른 특수문자를 받지 않는다.
const EMAIL = /^[A-Za-z0-9]+(\.[A-Za-z0-9]+)*@[A-Za-z0-9]+(\.[A-Za-z0-9]+)+$/;

type View = Record<string, unknown> & { state: string };

function cors(req: Request): Record<string, string> {
  const o = req.headers.get("origin") ?? "";
  const ok = /^https:\/\/(www\.)?crossero\.com$/.test(o) ||
    /^https:\/\/crossero-[a-z0-9-]+-daniel-kims-projects-88cea75e\.vercel\.app$/.test(o);
  return {
    "Access-Control-Allow-Origin": ok ? o : "https://crossero.com",
    "Access-Control-Allow-Headers": "content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}

function reply(req: Request, body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...cors(req), "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
  });
}

async function rpc<T>(name: string, args: Record<string, unknown>): Promise<T> {
  const key = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
  const r = await fetch(`${Deno.env.get("SUPABASE_URL")}/rest/v1/rpc/${name}`, {
    method: "POST",
    headers: { apikey: key, Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify(args),
  });
  if (!r.ok) throw new Error(`rpc ${name} ${r.status}`);
  return await r.json() as T;
}

async function sha256(s: string): Promise<string> {
  const b = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
  return [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
}

// deno-lint-ignore no-explicit-any
async function getPayment(paymentId: string): Promise<any | null> {
  const r = await fetch(`${PORTONE}/payments/${encodeURIComponent(paymentId)}?storeId=${STORE_ID}`, {
    headers: { Authorization: `PortOne ${Deno.env.get("PORTONE_API_SECRET") ?? ""}` },
    signal: AbortSignal.timeout(15000),
  });
  if (r.status === 404) {
    await r.body?.cancel();
    return null; // 결제창에서 결제를 시도하지 않은 주문
  }
  if (!r.ok) {
    await r.body?.cancel();
    throw new Error(`portone ${r.status}`);
  }
  return await r.json();
}

// 포트원의 실제 상태를 주문에 반영한다. 고객 확인과 웹훅이 같은 길을 쓴다.
async function sync(paymentId: string, tester: boolean): Promise<View | null> {
  const p = await getPayment(paymentId);
  if (!p) return null;
  const paid = ["PAID", "PARTIAL_CANCELLED", "CANCELLED"].includes(p.status);
  if (paid) {
    const wrong = p.id !== paymentId ? "payment_id"
      : p.storeId !== STORE_ID ? "store"
      : p.channel?.key !== CHANNEL_KEY ? "channel"
      : p.channel?.type !== "LIVE" && !tester ? "test_channel"
      : p.currency !== "KRW" ? "currency"
      : typeof p.amount?.total !== "number" ? "amount"
      : null;
    if (wrong) {
      console.error("payment check failed", wrong);
      return await rpc<View>("crossero_pay_mark", { p_payment_id: paymentId, p_status: "review", p_note: wrong });
    }
  }
  if (p.status === "CANCELLED") {
    return await rpc<View>("crossero_pay_cancel", { p_payment_id: paymentId, p_cancelled: null, p_at: p.cancelledAt ?? null });
  }
  if (p.status === "PAID" || p.status === "PARTIAL_CANCELLED") {
    const v = await rpc<View>("crossero_pay_fulfill", {
      p_payment_id: paymentId,
      p_amount: p.amount.total,
      p_currency: p.currency,
      p_method: String(p.method?.type ?? "").slice(0, 60) || null,
      p_paid_at: p.paidAt ?? null,
    });
    if (p.status === "PAID" || v.state === "review") return v;
    return await rpc<View>("crossero_pay_cancel", {
      p_payment_id: paymentId,
      p_cancelled: p.amount.cancelled ?? 0,
      p_at: p.cancelledAt ?? null,
    });
  }
  if (p.status === "FAILED") {
    return await rpc<View>("crossero_pay_mark", { p_payment_id: paymentId, p_status: "failed", p_note: null });
  }
  return null; // READY, PAY_PENDING 등 아직 끝나지 않음
}

async function webhook(req: Request): Promise<Response> {
  const secret = Deno.env.get("PORTONE_WEBHOOK_SECRET");
  if (!secret) return new Response("webhook secret not set", { status: 503 });
  const body = await req.text();
  // deno-lint-ignore no-explicit-any
  let hook: any;
  try {
    hook = await verify(secret, body, Object.fromEntries(req.headers));
  } catch (e) {
    if (e instanceof WebhookVerificationError) return new Response("bad signature", { status: 401 });
    return new Response("bad request", { status: 400 });
  }
  const id = hook?.data?.paymentId;
  // 같은 상점의 다른 결제나 결제와 관계없는 알림은 받기만 하고 넘긴다.
  if (typeof id !== "string" || !PAYMENT_ID.test(id)) return new Response("ignored");
  // 처리하다 실패하면 500을 돌려줘 포트원이 다시 보내게 한다.
  const tester = await rpc<boolean>("crossero_pay_is_tester_order", { p_payment_id: id });
  if (tester === null) return new Response("ignored");
  await sync(id, tester);
  return new Response("ok");
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });
  if (req.method !== "POST") return reply(req, { ok: false, reason: "method" }, 405);
  try {
    if (new URL(req.url).pathname.replace(/\/+$/, "").endsWith("/webhook")) return await webhook(req);

    const raw = await req.text();
    if (raw.length > 4000) return reply(req, { ok: false, reason: "bad_request" }, 400);
    let b: Record<string, unknown>;
    try {
      b = JSON.parse(raw);
      if (!b || typeof b !== "object") throw 0;
    } catch {
      return reply(req, { ok: false, reason: "bad_request" }, 400);
    }
    const str = (k: string, max = 200) => (typeof b[k] === "string" ? (b[k] as string).slice(0, max) : "");
    const ip = (req.headers.get("x-forwarded-for") ?? "?").split(",")[0].trim();

    if (b.action === "status") {
      return reply(req, { ok: true, ...(await rpc<Record<string, unknown>>("crossero_pay_status", { p_tester: str("tester") || null })) });
    }

    if (b.action === "create") {
      const email = str("email").trim(), token = str("token");
      if (b.agree !== true) return reply(req, { ok: false, reason: "agree" });
      if (!EMAIL.test(email)) return reply(req, { ok: false, reason: "email" });
      if (!/^[0-9a-f]{64}$/.test(token)) return reply(req, { ok: false, reason: "bad_request" }, 400);
      if (!await rpc<boolean>("crossero_pay_allow", { p_what: "create", p_ip: ip, p_max: 15, p_max_all: 300 })) {
        return reply(req, { ok: false, reason: "wait" });
      }
      const o = await rpc<Record<string, unknown>>("crossero_pay_create", {
        p_product: str("product"),
        p_token_hash: await sha256(token),
        p_email: email,
        p_tester: str("tester") || null,
      });
      return reply(req, o.ok ? { ...o, store_id: STORE_ID, channel_key: CHANNEL_KEY } : o);
    }

    if (b.action === "confirm" || b.action === "recover") {
      const id = str("payment_id").trim().toUpperCase(), token = str("token"), email = str("email").trim();
      const recover = b.action === "recover";
      if (!PAYMENT_ID.test(id) || (recover ? !email : !/^[0-9a-f]{64}$/.test(token))) return reply(req, { ok: false, reason: "not_found" });
      if (!await rpc<boolean>("crossero_pay_allow", { p_what: String(b.action), p_ip: ip, p_max: recover ? 10 : 90, p_max_all: recover ? 200 : 3000 })) {
        return reply(req, { ok: false, reason: "wait" });
      }
      const own = await rpc<View | null>("crossero_pay_find", {
        p_payment_id: id,
        p_token_hash: recover ? null : await sha256(token),
        p_email: recover ? email : null,
      });
      if (!own) return reply(req, { ok: false, reason: "not_found" });
      // 이미 발급·취소된 주문은 저장된 결과를 돌려준다(이후 취소는 웹훅이 반영). 나머지는 포트원에 다시 묻는다.
      const done = own.code !== undefined || own.state === "cancelled";
      const v = done ? own : (await sync(id, own.tester === true)) ?? own;
      return reply(req, { ok: true, ...v });
    }
    return reply(req, { ok: false, reason: "bad_request" }, 400);
  } catch (e) {
    console.error("crossero-pay", e instanceof Error ? e.message : "error"); // 고객 정보·코드는 남기지 않는다
    return reply(req, { ok: false, reason: "server" }, 500);
  }
});
