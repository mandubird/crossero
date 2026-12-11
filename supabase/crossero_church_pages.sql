-- 십자가로세로 교회 초대 페이지 (crossero.com/c/<6글자>) 저장소
-- 넣는 곳: 오호플과 같은 Supabase 프로젝트 (qvfhqesqjymofstbfkfu). 이름이 모두 crossero_ 로 시작해서 오호플 것과 섞이지 않는다.
-- 넣는 법: Supabase 대시보드 > SQL Editor 에 이 파일 전체를 붙여 넣고 Run. 여러 번 돌려도 같은 결과.
-- 지키는 것:
--   * 방문자(anon)는 표를 직접 읽거나 쓰지 못한다 (RLS 켜고 정책 없음 + 권한 회수). 아래 함수로만 드나든다.
--   * 고치기 토큰은 원문을 저장하지 않고 sha256 값만 저장한다. 토큰을 잃으면 아무도 못 고친다.
--   * 교인 개인정보는 받지 않는다. 받는 것은 교회가 공개하려는 정보(이름, 예배 시간, 주소, 대표 연락처, 인사말)뿐.
--   * 문제 페이지는 대시보드에서 hidden 을 true 로 바꾸면 바로 안 보인다.
--   * 한 시간에 새 페이지 30개까지만 만들 수 있다 (도배 방지).

create table if not exists public.crossero_church_pages (
  slug        text primary key check (slug ~ '^[a-z0-9]{6}$'),
  data        jsonb not null,
  token_hash  text not null,
  views       integer not null default 0,
  hidden      boolean not null default false,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

alter table public.crossero_church_pages enable row level security;
revoke all on table public.crossero_church_pages from anon, authenticated;

-- 내용 검사 (공통)
create or replace function public.crossero_church_check(p_data jsonb)
returns void language plpgsql immutable set search_path = public as $$
begin
  if p_data is null or jsonb_typeof(p_data) <> 'object' then
    raise exception 'bad_data';
  end if;
  if octet_length(p_data::text) > 6000 then
    raise exception 'too_long';
  end if;
  if coalesce(length(btrim(p_data->>'n')), 0) = 0 then
    raise exception 'name_required';
  end if;
end $$;

create or replace function public.crossero_church_hash(p_token text)
returns text language sql immutable set search_path = public as $$
  select encode(sha256(convert_to(coalesce(p_token, ''), 'UTF8')), 'hex');
$$;

-- 새 페이지: 고정 주소(6글자)와 고치기 토큰(64글자)을 돌려준다. 토큰은 이때 한 번만 보인다.
create or replace function public.crossero_church_create(p_data jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  abc text := 'abcdefghjkmnpqrstuvwxyz23456789';  -- 헷갈리는 i l o 0 1 은 뺌 (그래서 'sample' 과도 겹치지 않음)
  s text;
  t text;
  i int;
begin
  perform crossero_church_check(p_data);
  if (select count(*) from crossero_church_pages p where p.created_at > now() - interval '1 hour') >= 30 then
    raise exception 'busy';
  end if;
  loop
    s := '';
    for i in 1..6 loop
      s := s || substr(abc, 1 + floor(random() * length(abc))::int, 1);
    end loop;
    exit when not exists (select 1 from crossero_church_pages p where p.slug = s);
  end loop;
  t := replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', '');
  insert into crossero_church_pages (slug, data, token_hash) values (s, p_data, crossero_church_hash(t));
  return jsonb_build_object('slug', s, 'token', t);
end $$;

-- 보기: 숨기지 않은 페이지의 내용. 열 때마다 열린 수 +1
create or replace function public.crossero_church_get(p_slug text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare d jsonb;
begin
  update crossero_church_pages p set views = p.views + 1
   where p.slug = p_slug and not p.hidden
  returning p.data into d;
  return d;
end $$;

-- 고치는 사람용 읽기: 내용 + 열린 수
create or replace function public.crossero_church_owner_get(p_slug text, p_token text)
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('data', p.data, 'views', p.views, 'updated_at', p.updated_at, 'hidden', p.hidden)
    from crossero_church_pages p
   where p.slug = p_slug and p.token_hash = crossero_church_hash(p_token);
$$;

-- 고치기: 토큰이 맞으면 내용을 바꾸고 true
create or replace function public.crossero_church_update(p_slug text, p_token text, p_data jsonb)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  perform crossero_church_check(p_data);
  update crossero_church_pages p set data = p_data, updated_at = now()
   where p.slug = p_slug and p.token_hash = crossero_church_hash(p_token);
  return found;
end $$;

-- 지우기: 토큰이 맞으면 페이지를 지우고 true (되돌릴 수 없음)
create or replace function public.crossero_church_delete(p_slug text, p_token text)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  delete from crossero_church_pages p
   where p.slug = p_slug and p.token_hash = crossero_church_hash(p_token);
  return found;
end $$;

-- 실행 권한: 방문자는 아래 다섯 개만
revoke all on function public.crossero_church_check(jsonb) from public, anon, authenticated;
revoke all on function public.crossero_church_hash(text) from public, anon, authenticated;
revoke all on function public.crossero_church_create(jsonb) from public;
revoke all on function public.crossero_church_get(text) from public;
revoke all on function public.crossero_church_owner_get(text, text) from public;
revoke all on function public.crossero_church_update(text, text, jsonb) from public;
revoke all on function public.crossero_church_delete(text, text) from public;
grant execute on function public.crossero_church_create(jsonb) to anon, authenticated;
grant execute on function public.crossero_church_get(text) to anon, authenticated;
grant execute on function public.crossero_church_owner_get(text, text) to anon, authenticated;
grant execute on function public.crossero_church_update(text, text, jsonb) to anon, authenticated;
grant execute on function public.crossero_church_delete(text, text) to anon, authenticated;
