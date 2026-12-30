-- 카드 결제 주문·자동 발급 (2026-12-31). crossero_passes.sql 다음에 돌린다. 여러 번 돌려도 된다.
-- 원칙
--  · 표와 함수는 모두 서버 전용이다(anon·authenticated 권한 없음). 브라우저는 Edge Function crossero-pay 만 부른다.
--  · 이용권 코드 원문은 어디에도 저장하지 않는다. 서버 비밀키(Vault)와 주문번호로 같은 코드를 다시 계산해 복구한다.
--    → Vault 의 crossero_pay_code_key 를 지우거나 바꾸면 카드 구매자의 코드 복구가 안 된다(이미 받은 코드는 계속 쓸 수 있음).
--  · 이메일은 주문번호와 섞은 sha256 으로만 저장한다(주문자 확인용).
-- 카드 결제 열기:   update crossero_pay_settings set enabled = true;
-- 카드 결제 닫기:   update crossero_pay_settings set enabled = false;
-- 주문 확인(운영자): select crossero_pay_admin('주문번호');

create extension if not exists pgcrypto with schema extensions;

do $$
begin
  if not exists (select 1 from vault.secrets where name = 'crossero_pay_code_key') then
    perform vault.create_secret(encode(extensions.gen_random_bytes(32), 'hex'), 'crossero_pay_code_key', '카드 결제 이용권 코드 계산용. 지우지 말 것');
  end if;
end $$;

create table if not exists public.crossero_pay_settings (
  id          boolean primary key default true check (id),
  enabled     boolean not null default false,   -- 고객에게 카드 결제를 여는 스위치
  tester_hash text                              -- 닫혀 있을 때도 시험할 수 있는 열쇠의 sha256
);
insert into public.crossero_pay_settings(id) values (true) on conflict do nothing;

create table if not exists public.crossero_pay_products (
  code   text primary key,
  name   text not null,
  kind   text not null check (kind in ('D1','W7','M1','M3')),
  amount integer not null check (amount > 0),
  sort   smallint not null default 0,
  active boolean not null default true
);
insert into public.crossero_pay_products(code, name, kind, amount, sort) values
  ('pass_d1', '1일 이용권',   'D1', 1900, 1),
  ('pass_w7', '7일 이용권',   'W7', 3900, 2),
  ('pass_m1', '1개월 이용권', 'M1', 4900, 3),
  ('pass_m3', '3개월 이용권', 'M3', 8900, 4)
on conflict (code) do update set name = excluded.name, kind = excluded.kind, amount = excluded.amount, sort = excluded.sort;

create table if not exists public.crossero_orders (
  id               uuid primary key default gen_random_uuid(),   -- 주문 ID(통계에는 이 값만 보낸다)
  payment_id       text not null unique check (payment_id ~ '^CRS[0-9]{6}-[A-Z2-9]{20}$'),  -- 포트원 Payment ID = 고객 주문번호
  product          text not null references public.crossero_pay_products(code),
  kind             text not null,
  amount           integer not null check (amount > 0),
  currency         text not null default 'KRW',
  status           text not null default 'pending'
                   check (status in ('pending','paid','failed','cancelled','partial_cancelled','review')),
  method           text,
  paid_at          timestamptz,
  token_hash       text not null,     -- 산 브라우저만 가진 열쇠의 sha256
  email_hash       text not null,     -- sha256(주문번호 ':' 이메일)
  pass_hash        text unique references public.crossero_passes(code_hash),  -- 발급된 이용권(코드 원문 아님)
  code_n           smallint,          -- 코드 계산 순번(드물게 겹칠 때만 0보다 큼)
  issued_at        timestamptz,
  cancelled_at     timestamptz,
  cancelled_amount integer not null default 0,
  note             text,              -- review 사유
  tester           boolean not null default false,
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now()
);
create index if not exists crossero_orders_created on public.crossero_orders(created_at);
create index if not exists crossero_orders_product on public.crossero_orders(product);

create table if not exists public.crossero_pay_hits (
  what    text not null,
  ip_hash text not null,
  at      timestamptz not null default now()
);
create index if not exists crossero_pay_hits_at on public.crossero_pay_hits(what, at);

alter table public.crossero_pay_settings enable row level security;
alter table public.crossero_pay_products enable row level security;
alter table public.crossero_orders       enable row level security;
alter table public.crossero_pay_hits     enable row level security;
revoke all on public.crossero_pay_settings, public.crossero_pay_products, public.crossero_orders, public.crossero_pay_hits
  from public, anon, authenticated;

-- 짧은 시간에 너무 많이 부르면 false. 기록은 하루 지나면 지운다.
create or replace function public.crossero_pay_allow(p_what text, p_ip text, p_max int, p_max_all int)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
declare h text := encode(digest(coalesce(p_ip, '?'), 'sha256'), 'hex');
begin
  delete from crossero_pay_hits where at < now() - interval '1 day';
  if (select count(*) from crossero_pay_hits where what = p_what and ip_hash = h and at > now() - interval '15 minutes') >= p_max
     or (select count(*) from crossero_pay_hits where what = p_what and at > now() - interval '15 minutes') >= p_max_all then
    return false;
  end if;
  insert into crossero_pay_hits(what, ip_hash) values (p_what, h);
  return true;
end $$;

-- 시험 열쇠 확인
create or replace function public.crossero_pay_tester(p_key text)
returns boolean language sql stable security definer set search_path = public, extensions as $$
  select coalesce(p_key, '') <> '' and exists (
    select 1 from crossero_pay_settings where tester_hash = encode(digest(p_key, 'sha256'), 'hex'));
$$;

create or replace function public.crossero_pay_status(p_tester text default null)
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'enabled', (select enabled from crossero_pay_settings) or crossero_pay_tester(p_tester),
    'products', (select jsonb_agg(jsonb_build_object('code', code, 'name', name, 'amount', amount) order by sort)
                   from crossero_pay_products where active));
$$;

-- 주문 만들기. 금액은 서버 상품표에서만 가져온다.
create or replace function public.crossero_pay_create(p_product text, p_token_hash text, p_email text, p_tester text default null)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare
  p  crossero_pay_products%rowtype;
  t  boolean := crossero_pay_tester(p_tester);
  abc text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';   -- 32글자(치우침 없음)
  b  bytea := gen_random_bytes(20);
  pid text;
  o  crossero_orders%rowtype;
begin
  if not t and not (select enabled from crossero_pay_settings) then return jsonb_build_object('ok', false, 'reason', 'closed'); end if;
  select * into p from crossero_pay_products where code = p_product and active;
  if not found then return jsonb_build_object('ok', false, 'reason', 'product'); end if;
  pid := 'CRS' || to_char(now() at time zone 'Asia/Seoul', 'YYMMDD') || '-';
  for i in 0..19 loop pid := pid || substr(abc, 1 + (get_byte(b, i) % 32), 1); end loop;
  insert into crossero_orders(payment_id, product, kind, amount, token_hash, email_hash, tester)
  values (pid, p.code, p.kind, p.amount, p_token_hash,
          encode(digest(pid || ':' || lower(btrim(p_email)), 'sha256'), 'hex'), t)
  returning * into o;
  return jsonb_build_object('ok', true, 'order_id', o.id, 'payment_id', pid, 'product', p.code, 'name', p.name, 'amount', p.amount, 'currency', o.currency);
end $$;

-- 주문번호와 서버 비밀키로 이용권 코드를 계산한다(저장하지 않음). 다른 함수 안에서만 쓴다.
create or replace function public.crossero_pay_code(p_payment_id text, p_kind text, p_n int)
returns text language plpgsql stable security definer set search_path = public, extensions as $$
declare
  k text; h bytea; abc text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; c text := 'CRS-' || p_kind || '-';
begin
  select decrypted_secret into k from vault.decrypted_secrets where name = 'crossero_pay_code_key';
  if k is null then raise exception 'code_key_missing'; end if;
  h := hmac(p_payment_id || '|' || p_kind || '|' || p_n, k, 'sha256');
  for i in 0..9 loop c := c || substr(abc, 1 + (get_byte(h, i) % 32), 1); end loop;
  return c;
end $$;

-- 고객에게 돌려줄 주문 상태. 코드는 결제가 살아 있을 때만 들어간다.
create or replace function public.crossero_pay_view(p_payment_id text)
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('state', o.status, 'order_id', o.id, 'payment_id', o.payment_id, 'product', o.product,
                            'name', p.name, 'amount', o.amount, 'currency', o.currency, 'paid_at', o.paid_at,
                            'tester', o.tester, 'cancelled_amount', o.cancelled_amount)
         || case when o.status in ('paid','partial_cancelled') and o.pass_hash is not null
                 then jsonb_build_object('code', crossero_pay_code(o.payment_id, o.kind, o.code_n)) else '{}'::jsonb end
    from crossero_orders o join crossero_pay_products p on p.code = o.product
   where o.payment_id = p_payment_id;
$$;

-- 산 브라우저 확인(열쇠) / 다른 기기에서 복구(주문번호 + 이메일)
create or replace function public.crossero_pay_find(p_payment_id text, p_token_hash text default null, p_email text default null)
returns jsonb language sql stable security definer set search_path = public, extensions as $$
  select crossero_pay_view(o.payment_id) from crossero_orders o
   where o.payment_id = p_payment_id
     and ((p_token_hash is not null and o.token_hash = p_token_hash)
       or (p_email is not null and o.email_hash = encode(digest(o.payment_id || ':' || lower(btrim(p_email)), 'sha256'), 'hex')));
$$;

-- 검증된 결제를 기록하고 이용권을 한 번만 발급한다. 주문 줄을 잠그므로 동시에 여러 번 불러도 결과가 같다.
create or replace function public.crossero_pay_fulfill(p_payment_id text, p_amount int, p_currency text, p_method text, p_paid_at timestamptz)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare o crossero_orders%rowtype; h text; n int := 0;
begin
  select * into o from crossero_orders where payment_id = p_payment_id for update;
  if not found then return jsonb_build_object('state', 'unknown'); end if;
  if o.status = 'cancelled' or o.pass_hash is not null then return crossero_pay_view(p_payment_id); end if;
  if p_amount is distinct from o.amount or p_currency is distinct from o.currency then
    update crossero_orders set status = 'review', note = 'amount_mismatch', updated_at = now() where id = o.id;
    return crossero_pay_view(p_payment_id);
  end if;
  loop
    h := encode(digest(crossero_pay_code(o.payment_id, o.kind, n), 'sha256'), 'hex');
    begin
      insert into crossero_passes(code_hash, kind, internal) values (h, o.kind, o.tester);
      exit;
    exception when unique_violation then
      n := n + 1;
      if n > 20 then raise; end if;
    end;
  end loop;
  update crossero_orders set status = 'paid', method = p_method, paid_at = coalesce(p_paid_at, now()), note = null,
         pass_hash = h, code_n = n, issued_at = now(), updated_at = now() where id = o.id;
  return crossero_pay_view(p_payment_id);
end $$;

-- 웹훅이 받은 주문번호가 우리 주문인지(null이면 아님), 시험 주문인지
create or replace function public.crossero_pay_is_tester_order(p_payment_id text)
returns boolean language sql stable security definer set search_path = public as $$
  select tester from crossero_orders where payment_id = p_payment_id;
$$;

-- 결제 실패·확인 필요 기록. 이미 발급·취소된 주문은 바꾸지 않는다.
create or replace function public.crossero_pay_mark(p_payment_id text, p_status text, p_note text default null)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if p_status not in ('failed','review') then raise exception 'status?'; end if;
  update crossero_orders set status = p_status, note = left(p_note, 200), updated_at = now()
   where payment_id = p_payment_id and pass_hash is null and status in ('pending','failed','review');
  return crossero_pay_view(p_payment_id);
end $$;

-- 취소 반영. 전액 취소면 이용권을 끈다. 일부 취소면 이용권은 그대로 두고 금액만 적는다.
create or replace function public.crossero_pay_cancel(p_payment_id text, p_cancelled int, p_at timestamptz)
returns jsonb language plpgsql security definer set search_path = public as $$
declare o crossero_orders%rowtype; full_cancel boolean;
begin
  select * into o from crossero_orders where payment_id = p_payment_id for update;
  if not found then return jsonb_build_object('state', 'unknown'); end if;
  if o.status = 'cancelled' then return crossero_pay_view(p_payment_id); end if;
  full_cancel := p_cancelled is null or p_cancelled >= o.amount;
  update crossero_orders set status = case when full_cancel then 'cancelled' else 'partial_cancelled' end,
         cancelled_amount = greatest(o.cancelled_amount, coalesce(p_cancelled, o.amount)),
         cancelled_at = coalesce(p_at, now()), updated_at = now() where id = o.id;
  if full_cancel and o.pass_hash is not null then
    update crossero_passes set active = false where code_hash = o.pass_hash;
  end if;
  return crossero_pay_view(p_payment_id);
end $$;

-- 운영자 확인용(SQL 편집기에서만): 코드를 잃은 고객 안내, 환불 판단(처음 쓴 때·끝나는 때)
create or replace function public.crossero_pay_admin(p_payment_id text)
returns jsonb language sql stable security definer set search_path = public as $$
  select crossero_pay_view(o.payment_id) || jsonb_build_object('note', o.note, 'created_at', o.created_at, 'issued_at', o.issued_at,
           'cancelled_at', o.cancelled_at, 'first_used', s.first_used, 'pass_active', s.active,
           'ends_at', s.first_used + case o.kind when 'D1' then interval '24 hours' when 'W7' then interval '7 days'
                                                 when 'M1' then interval '30 days' else interval '90 days' end)
    from crossero_orders o left join crossero_passes s on s.code_hash = o.pass_hash
   where o.payment_id = p_payment_id;
$$;

revoke all on function
  public.crossero_pay_allow(text, text, int, int), public.crossero_pay_tester(text), public.crossero_pay_status(text),
  public.crossero_pay_create(text, text, text, text), public.crossero_pay_code(text, text, int), public.crossero_pay_view(text),
  public.crossero_pay_find(text, text, text), public.crossero_pay_fulfill(text, int, text, text, timestamptz),
  public.crossero_pay_mark(text, text, text), public.crossero_pay_cancel(text, int, timestamptz), public.crossero_pay_admin(text),
  public.crossero_pay_is_tester_order(text)
  from public, anon, authenticated, service_role;
grant execute on function
  public.crossero_pay_allow(text, text, int, int), public.crossero_pay_status(text), public.crossero_pay_create(text, text, text, text),
  public.crossero_pay_find(text, text, text), public.crossero_pay_fulfill(text, int, text, text, timestamptz),
  public.crossero_pay_mark(text, text, text), public.crossero_pay_cancel(text, int, timestamptz), public.crossero_pay_is_tester_order(text)
  to service_role;
