-- 이용권 코드 서버 확인 (2026-12-22)
-- 코드 원문은 저장하지 않는다. sha256 해시만 저장한다. 여러 번 돌려도 된다.
-- 표는 anon·authenticated가 직접 읽거나 쓸 수 없다(RLS 켜고 권한 회수). 브라우저는 crossero_pass_redeem 함수만 부른다.
-- 새 코드 발급: SQL 편집기(또는 Claude가 MCP)에서  select crossero_pass_issue('M1');   → 돌려받은 코드를 메일로 보내고,
--   받은 사람은 비공개 mandu-plans/tools/passes/issued.txt 에만 적는다.
--   종류: D1(1일·10회) W7(7일·30회) M1(30일·100회) M3(90일·무제한, 2026-12-31) H6(발급일부터 180일·무제한) Y1(발급일부터 365일·무제한)
--         H6·Y1은 2026-12-31부터 새로 팔지 않는다. 이미 보낸 코드는 기간과 기능을 그대로 지킨다.
--         S1(절기팩: p_until 날짜 자정까지·무제한, 기본 2027-02-08)
-- 코드 끄기:  update crossero_passes set active=false where code_hash = encode(extensions.digest(upper('CRS-..'),'sha256'),'hex');

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.crossero_passes (
  code_hash   text primary key,
  kind        text not null check (kind in ('D1','W7','M1','M3','H6','Y1','S1','ADM')),
  issued_on   date not null default (now() at time zone 'Asia/Seoul')::date,
  first_used  timestamptz,           -- D1·W7·M1·M3: 처음 넣은 때부터 기간 계산(기기가 달라도 같은 끝날)
  until_at    timestamptz,           -- S1·ADM: 정해진 끝 시각
  internal    boolean not null default false,  -- 운영자 테스트 코드(통계 제외)
  active      boolean not null default true,
  created_at  timestamptz not null default now()
);
-- 예전에 만든 표에도 M3을 더한다
alter table public.crossero_passes drop constraint if exists crossero_passes_kind_check;
alter table public.crossero_passes add constraint crossero_passes_kind_check check (kind in ('D1','W7','M1','M3','H6','Y1','S1','ADM'));
alter table public.crossero_passes enable row level security;
revoke all on public.crossero_passes from anon, authenticated;

create table if not exists public.crossero_pass_fails (
  ip_hash text not null,
  at      timestamptz not null default now()
);
create index if not exists crossero_pass_fails_at on public.crossero_pass_fails(at);
alter table public.crossero_pass_fails enable row level security;
revoke all on public.crossero_pass_fails from anon, authenticated;

-- 코드 확인(브라우저용). 돌려주는 값: ok, reason(invalid|expired|wait), kind, name, prints(-1=무제한), until(ms), internal
create or replace function public.crossero_pass_redeem(p_code text)
returns jsonb
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  c   text := upper(regexp_replace(coalesce(p_code,''), '\s', '', 'g'));
  h   text;
  ip  text;
  r   public.crossero_passes%rowtype;
  ends timestamptz;
  nm  text;
  pr  int;
begin
  begin
    ip := split_part(coalesce(current_setting('request.headers', true)::json->>'x-forwarded-for', '?'), ',', 1);
  exception when others then ip := '?';
  end;
  ip := encode(digest(ip, 'sha256'), 'hex');
  delete from crossero_pass_fails where at < now() - interval '1 day';
  -- 같은 곳에서 15분에 10번, 전체 15분에 300번 넘게 틀리면 잠시 막음
  if (select count(*) from crossero_pass_fails where ip_hash = ip and at > now() - interval '15 minutes') >= 10
     or (select count(*) from crossero_pass_fails where at > now() - interval '15 minutes') >= 300 then
    return jsonb_build_object('ok', false, 'reason', 'wait');
  end if;
  if length(c) < 8 or length(c) > 40 then
    insert into crossero_pass_fails(ip_hash) values (ip);
    return jsonb_build_object('ok', false, 'reason', 'invalid');
  end if;
  h := encode(digest(c, 'sha256'), 'hex');
  select * into r from crossero_passes where code_hash = h and active;
  if not found then
    insert into crossero_pass_fails(ip_hash) values (ip);
    return jsonb_build_object('ok', false, 'reason', 'invalid');
  end if;

  if r.kind in ('D1','W7','M1','M3') then
    if r.first_used is null then
      update crossero_passes set first_used = now() where code_hash = h;
      r.first_used := now();
    end if;
    ends := r.first_used + case r.kind when 'D1' then interval '24 hours' when 'W7' then interval '7 days' when 'M3' then interval '90 days' else interval '30 days' end;
  elsif r.kind in ('H6','Y1') then
    ends := (r.issued_on::timestamp at time zone 'Asia/Seoul') + ((case r.kind when 'H6' then 180 else 365 end) + 1) * interval '1 day';
  else
    ends := r.until_at;
  end if;

  nm := case r.kind when 'D1' then '1일 이용권' when 'W7' then '7일 이용권' when 'M1' then '1개월 이용권' when 'M3' then '3개월 이용권'
                    when 'H6' then '6개월 이용권' when 'Y1' then '1년 이용권' when 'S1' then '성탄~설 교회 절기팩'
                    else '관리자 테스트' end;
  pr := case r.kind when 'D1' then 10 when 'W7' then 30 when 'M1' then 100 else -1 end;

  if ends is null or now() >= ends then
    return jsonb_build_object('ok', false, 'reason', 'expired', 'kind', r.kind, 'name', nm);
  end if;
  return jsonb_build_object('ok', true, 'kind', r.kind, 'name', nm, 'prints', pr,
                            'until', floor(extract(epoch from ends) * 1000)::bigint, 'internal', r.internal);
end;
$$;
revoke all on function public.crossero_pass_redeem(text) from public;
grant execute on function public.crossero_pass_redeem(text) to anon, authenticated;

-- 새 코드 만들기(운영자 전용 — 브라우저에서는 못 부름). 코드는 이때 한 번만 보인다.
create or replace function public.crossero_pass_issue(p_kind text, p_until date default null, p_internal boolean default false)
returns text
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  alphabet text := 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
  code text;
  i int;
begin
  if p_kind not in ('D1','W7','M1','M3','H6','Y1','S1','ADM') then raise exception 'kind?'; end if;
  loop
    code := 'CRS-' || p_kind || '-';
    for i in 1..6 loop
      code := code || substr(alphabet, 1 + (get_byte(gen_random_bytes(1), 0) % length(alphabet)), 1);
    end loop;
    exit when not exists (select 1 from crossero_passes where code_hash = encode(digest(code, 'sha256'), 'hex'));
  end loop;
  insert into crossero_passes(code_hash, kind, until_at, internal)
  values (encode(digest(code, 'sha256'), 'hex'), p_kind,
          case when p_kind = 'S1' then ((coalesce(p_until, date '2027-02-08') + 1)::timestamp at time zone 'Asia/Seoul')
               when p_kind = 'ADM' then ((coalesce(p_until, date '2027-12-31') + 1)::timestamp at time zone 'Asia/Seoul') end,
          p_internal or p_kind = 'ADM');
  return code;
end;
$$;
revoke all on function public.crossero_pass_issue(text, date, boolean) from public, anon, authenticated;
