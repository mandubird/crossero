-- 십자가로세로 한 번 눌러 남기는 반응(공감) 버튼 + 문구 복사 수
-- 넣는 곳: 십자가로세로 전용 Supabase 프로젝트 "crossero" (iorlddiciajmjczjrhxc). 교회 초대 QR과 같은 프로젝트.
-- 넣는 법: Supabase 대시보드 > SQL Editor 에 이 파일 전체를 붙여 넣고 Run. 여러 번 돌려도 같은 결과.
--          기존 표(crossero_church_pages 등)는 건드리지 않는다. 새로 만드는 것은 crossero_rx 로 시작하는 표 3개·함수 5개·보기 1개뿐.
-- 지키는 것:
--   * 자유 글(댓글)은 받지 않는다. 정해진 반응 종류(아래 crossero_rx_kinds) 중 하나만 저장한다.
--   * 한 기기는 한 콘텐츠에 반응 하나만 (다시 누르면 취소, 다른 걸 누르면 바뀜). 숫자는 실제로 누른 것만 센다. 시작 숫자를 꾸며 넣지 않는다.
--   * 방문자(anon)는 표를 직접 읽거나 쓰지 못한다 (RLS 켜고 정책 없음 + 권한 회수). 아래 함수로만 드나든다.
--   * 기기 번호는 원문을 저장하지 않고 sha256 값만 저장한다. IP도 원문 없이 한 시간 단위 횟수 세기에만 sha256으로 쓴다.
--   * 도배 방지: 기기 하나는 한 시간에 120번, 같은 IP는 한 시간에 600번까지만.

create table if not exists public.crossero_rx (
  item        text not null check (item ~ '^[a-z]:[A-Za-z0-9/._%~-]+$' and length(item) <= 300),  -- p:/경로 (페이지) · g:ny001 (인사말 문구)
  dev         text not null,          -- sha256(기기 번호)
  kind        text not null,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  primary key (item, dev)
);
create index if not exists crossero_rx_item_idx on public.crossero_rx (item, kind);
create index if not exists crossero_rx_time_idx on public.crossero_rx (updated_at);

create table if not exists public.crossero_rx_copy (   -- 문구 '복사' 수 (같은 기기는 하루 한 번만 셈)
  item  text not null check (item ~ '^[a-z]:[A-Za-z0-9/._%~-]+$' and length(item) <= 300),
  dev   text not null,
  day   date not null default ((now() at time zone 'Asia/Seoul')::date),
  primary key (item, dev, day)
);

create table if not exists public.crossero_rx_rate (   -- 도배 방지용 시간당 횟수 (이틀 지나면 지워짐)
  who  text not null,
  hr   timestamptz not null,
  n    integer not null default 0,
  primary key (who, hr)
);

alter table public.crossero_rx      enable row level security;
alter table public.crossero_rx_copy enable row level security;
alter table public.crossero_rx_rate enable row level security;
revoke all on table public.crossero_rx, public.crossero_rx_copy, public.crossero_rx_rate from anon, authenticated;

-- 쓸 수 있는 반응 종류 (화면 글자는 /rx.js 에 있음). 새 종류를 쓰려면 여기와 rx.js 둘 다 고친다.
create or replace function public.crossero_rx_kinds()
returns text[] language sql immutable set search_path = public as $$
  select array['like','warm','useful','amen','heart','share','fun','use','grace','new','help','thanks']::text[];
$$;

-- 내부용: 기기 번호 검사 + 시간당 횟수 제한. 기기 번호의 sha256 을 돌려준다.
create or replace function public.crossero_rx_gate(p_device text)
returns text language plpgsql security definer set search_path = public as $$
declare
  d   text;
  ip  text;
  h   timestamptz := date_trunc('hour', now());
  n1  int;
  n2  int;
begin
  if p_device is null or p_device !~ '^[a-z0-9]{8,40}$' then
    raise exception 'bad_device';
  end if;
  d := encode(sha256(convert_to(p_device, 'UTF8')), 'hex');
  insert into crossero_rx_rate as r (who, hr, n) values ('d' || d, h, 1)
    on conflict (who, hr) do update set n = r.n + 1 returning r.n into n1;
  ip := split_part(coalesce(nullif(current_setting('request.headers', true), '')::json ->> 'x-forwarded-for', ''), ',', 1);
  if ip <> '' then
    insert into crossero_rx_rate as r (who, hr, n) values ('i' || encode(sha256(convert_to(btrim(ip), 'UTF8')), 'hex'), h, 1)
      on conflict (who, hr) do update set n = r.n + 1 returning r.n into n2;
  end if;
  if n1 > 120 or coalesce(n2, 0) > 600 then
    raise exception 'slow_down';
  end if;
  if random() < 0.02 then
    delete from crossero_rx_rate where hr < now() - interval '2 days';
  end if;
  return d;
end $$;

-- 반응 남기기·바꾸기·취소(p_kind 가 비면 취소). 그 콘텐츠의 반응 수를 돌려준다: {"like":3,"warm":1}
create or replace function public.crossero_rx_set(p_item text, p_kind text, p_device text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare d text; out jsonb;
begin
  if p_item is null or p_item !~ '^[a-z]:[A-Za-z0-9/._%~-]+$' or length(p_item) > 300 then
    raise exception 'bad_item';
  end if;
  d := crossero_rx_gate(p_device);
  if coalesce(p_kind, '') = '' then
    delete from crossero_rx where item = p_item and dev = d;
  else
    if not (p_kind = any (crossero_rx_kinds())) then
      raise exception 'bad_kind';
    end if;
    insert into crossero_rx as r (item, dev, kind) values (p_item, d, p_kind)
      on conflict (item, dev) do update set kind = excluded.kind, updated_at = now();
  end if;
  select coalesce(jsonb_object_agg(kind, n), '{}'::jsonb) into out
    from (select kind, count(*) n from crossero_rx where item = p_item group by kind) t;
  return out;
end $$;

-- 문구 복사 1번 (같은 기기·같은 날은 한 번만 셈)
create or replace function public.crossero_rx_copy_add(p_item text, p_device text)
returns void language plpgsql security definer set search_path = public as $$
declare d text;
begin
  if p_item is null or p_item !~ '^[a-z]:[A-Za-z0-9/._%~-]+$' or length(p_item) > 300 then
    raise exception 'bad_item';
  end if;
  d := crossero_rx_gate(p_device);
  insert into crossero_rx_copy (item, dev) values (p_item, d) on conflict do nothing;
end $$;

-- 여러 콘텐츠의 반응 수 + 복사 수(kind = 'copy') 한 번에 (한 번에 400개까지)
create or replace function public.crossero_rx_counts(p_items text[])
returns table(item text, kind text, n bigint) language plpgsql stable security definer set search_path = public as $$
begin
  if coalesce(array_length(p_items, 1), 0) > 400 then
    raise exception 'too_many';
  end if;
  return query
    select r.item, r.kind, count(*)::bigint from crossero_rx r where r.item = any (p_items) group by r.item, r.kind
    union all
    select c.item, 'copy'::text, count(*)::bigint from crossero_rx_copy c where c.item = any (p_items) group by c.item;
end $$;

-- 관리자용 통계(대시보드 Table Editor 나 SQL Editor 에서 보기만). 방문자는 못 본다.
create or replace view public.crossero_rx_stats with (security_invoker = on) as
  select item, kind,
         count(*) as total,
         count(*) filter (where updated_at > now() - interval '7 days') as last_7_days,
         max(updated_at) as last_at
    from public.crossero_rx group by item, kind
  union all
  select item, 'copy', count(*), count(*) filter (where day > (now() at time zone 'Asia/Seoul')::date - 7), max(day)::timestamptz
    from public.crossero_rx_copy group by item;
revoke all on public.crossero_rx_stats from anon, authenticated;

revoke execute on function public.crossero_rx_gate(text) from public, anon, authenticated;
grant execute on function public.crossero_rx_set(text, text, text) to anon, authenticated;
grant execute on function public.crossero_rx_copy_add(text, text) to anon, authenticated;
grant execute on function public.crossero_rx_counts(text[]) to anon, authenticated;
