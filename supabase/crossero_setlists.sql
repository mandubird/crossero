-- 십자가로세로 찬양 콘티 서버 저장 (crossero.com/worship/setlist/?v=<10글자> 팀 보기, ?e=<10글자>#k=<토큰> 고치기)
-- 넣는 곳: 십자가로세로 전용 Supabase 프로젝트 "crossero" (교회 초대 QR과 같은 프로젝트, 표·함수 이름은 crossero_setlist_ 로 시작).
-- 넣는 법: Supabase 대시보드 > SQL Editor 에 이 파일 전체를 붙여 넣고 Run. 여러 번 돌려도 같은 결과.
-- 지키는 것:
--   * 방문자(anon)는 표를 직접 읽거나 쓰지 못한다 (RLS 켜고 정책 없음 + 권한 회수). 아래 함수 다섯 개로만 드나든다.
--   * 고치기 토큰(64글자)은 원문을 저장하지 않고 sha256 값만 저장한다. 토큰을 잃으면 아무도 못 고친다.
--   * 받는 것: 예배 이름·날짜·인도자·주제 말씀·교회 이름·인도자 메모·곡(제목, 원키, 연주 키, 코드, 악보 주소)뿐. 사진·로고·가사는 화면에서 빼고 보낸다.
--   * 한 콘티는 40,000바이트까지, 한 시간에 새 콘티 60개까지 (도배 방지).
--   * 문제 콘티는 대시보드에서 hidden 을 true 로 바꾸면 바로 안 보인다. 400일 넘게 안 고친 콘티는 지워도 된다(아래 맨 끝 주석).

create table if not exists public.crossero_setlists (
  slug        text primary key check (slug ~ '^[a-z0-9]{10}$'),
  data        jsonb not null,
  token_hash  text not null,
  views       integer not null default 0,
  hidden      boolean not null default false,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

alter table public.crossero_setlists enable row level security;
revoke all on table public.crossero_setlists from anon, authenticated;

create or replace function public.crossero_setlist_check(p_data jsonb)
returns void language plpgsql immutable set search_path = public as $$
begin
  if p_data is null or jsonb_typeof(p_data) <> 'object' then
    raise exception 'bad_data';
  end if;
  if octet_length(p_data::text) > 40000 then
    raise exception 'too_long';
  end if;
  if jsonb_typeof(coalesce(p_data->'s', '[]'::jsonb)) <> 'array' or jsonb_array_length(coalesce(p_data->'s', '[]'::jsonb)) > 12 then
    raise exception 'bad_songs';
  end if;
end $$;

create or replace function public.crossero_setlist_hash(p_token text)
returns text language sql immutable set search_path = public as $$
  select encode(sha256(convert_to(coalesce(p_token, ''), 'UTF8')), 'hex');
$$;

-- 새 콘티: 보기 주소(10글자)와 고치기 토큰(64글자)을 돌려준다. 토큰은 이때 한 번만 보인다.
create or replace function public.crossero_setlist_create(p_data jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  abc text := 'abcdefghjkmnpqrstuvwxyz23456789';
  s text;
  t text;
  i int;
begin
  perform crossero_setlist_check(p_data);
  if (select count(*) from crossero_setlists p where p.created_at > now() - interval '1 hour') >= 60 then
    raise exception 'busy';
  end if;
  loop
    s := '';
    for i in 1..10 loop
      s := s || substr(abc, 1 + floor(random() * length(abc))::int, 1);
    end loop;
    exit when not exists (select 1 from crossero_setlists p where p.slug = s);
  end loop;
  t := replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', '');
  insert into crossero_setlists (slug, data, token_hash) values (s, p_data, crossero_setlist_hash(t));
  return jsonb_build_object('slug', s, 'token', t);
end $$;

-- 팀 보기: 숨기지 않은 콘티의 내용 (읽기만). 열 때마다 열린 수 +1
create or replace function public.crossero_setlist_get(p_slug text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare d jsonb;
begin
  update crossero_setlists p set views = p.views + 1
   where p.slug = p_slug and not p.hidden
  returning p.data into d;
  return d;
end $$;

-- 인도자 읽기(다른 기기에서 고치기 링크를 열 때): 내용 + 열린 수
create or replace function public.crossero_setlist_owner_get(p_slug text, p_token text)
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('data', p.data, 'views', p.views, 'updated_at', p.updated_at)
    from crossero_setlists p
   where p.slug = p_slug and p.token_hash = crossero_setlist_hash(p_token);
$$;

-- 고치기: 토큰이 맞으면 내용을 바꾸고 true
create or replace function public.crossero_setlist_update(p_slug text, p_token text, p_data jsonb)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  perform crossero_setlist_check(p_data);
  update crossero_setlists p set data = p_data, updated_at = now()
   where p.slug = p_slug and p.token_hash = crossero_setlist_hash(p_token);
  return found;
end $$;

-- 지우기: 토큰이 맞으면 지우고 true (되돌릴 수 없음)
create or replace function public.crossero_setlist_delete(p_slug text, p_token text)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  delete from crossero_setlists p
   where p.slug = p_slug and p.token_hash = crossero_setlist_hash(p_token);
  return found;
end $$;

-- 실행 권한: 방문자는 아래 다섯 개만
revoke all on function public.crossero_setlist_check(jsonb) from public, anon, authenticated;
revoke all on function public.crossero_setlist_hash(text) from public, anon, authenticated;
revoke all on function public.crossero_setlist_create(jsonb) from public;
revoke all on function public.crossero_setlist_get(text) from public;
revoke all on function public.crossero_setlist_owner_get(text, text) from public;
revoke all on function public.crossero_setlist_update(text, text, jsonb) from public;
revoke all on function public.crossero_setlist_delete(text, text) from public;
grant execute on function public.crossero_setlist_create(jsonb) to anon, authenticated;
grant execute on function public.crossero_setlist_get(text) to anon, authenticated;
grant execute on function public.crossero_setlist_owner_get(text, text) to anon, authenticated;
grant execute on function public.crossero_setlist_update(text, text, jsonb) to anon, authenticated;
grant execute on function public.crossero_setlist_delete(text, text) to anon, authenticated;

-- 오래된 콘티 정리(필요할 때 대시보드에서 직접): delete from public.crossero_setlists where updated_at < now() - interval '400 days';
