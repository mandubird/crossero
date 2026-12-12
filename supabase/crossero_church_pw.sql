-- 십자가로세로 교회 초대 페이지: 관리 비밀번호 (2단계). crossero_church_pages.sql 다음에 실행.
-- 넣는 곳: 십자가로세로 전용 Supabase 프로젝트 "crossero" (iorlddiciajmjczjrhxc). 여러 번 돌려도 같은 결과. 2026-12-12 실행함.
-- 하는 일:
--   * 표에 칸 3개 추가: pw_hash(비밀번호를 bcrypt로 바꾼 값, 원문은 저장 안 함), pw_fails(연속으로 틀린 횟수), pw_locked_until(잠금 끝나는 시각).
--   * 함수 2개 추가 (방문자 anon 이 부를 수 있음):
--       crossero_church_set_pw(주소, 고치기토큰, 비밀번호)  → 고치기 토큰이 맞을 때만 비밀번호를 정하거나 바꾼다. 6~64글자.
--       crossero_church_pw_login(주소, 비밀번호)            → 맞으면 새 고치기 토큰을 만들어 돌려준다(예전 고치기 링크는 그때부터 안 됨).
--                                                           틀리면 null. 5번 연속 틀리면 그 페이지는 30분 동안 비밀번호로 못 들어옴.
--   * crossero_church_owner_get 이 비밀번호가 정해져 있는지(has_pw)도 알려 주게 바꾼다. 비밀번호 값은 어디로도 나가지 않는다.
--   * 보기 함수(crossero_church_get)는 그대로라 비밀번호 칸은 방문자에게 보이지 않는다. 표 직접 접근은 여전히 막혀 있다.

create schema if not exists extensions;
create extension if not exists pgcrypto with schema extensions;

alter table public.crossero_church_pages add column if not exists pw_hash text;
alter table public.crossero_church_pages add column if not exists pw_fails integer not null default 0;
alter table public.crossero_church_pages add column if not exists pw_locked_until timestamptz;

create or replace function public.crossero_church_set_pw(p_slug text, p_token text, p_pw text)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
begin
  if p_pw is null or length(p_pw) < 6 or length(p_pw) > 64 then
    raise exception 'pw_rule';
  end if;
  update crossero_church_pages p
     set pw_hash = extensions.crypt(p_pw, extensions.gen_salt('bf', 8)), pw_fails = 0, pw_locked_until = null
   where p.slug = p_slug and p.token_hash = crossero_church_hash(p_token);
  return found;
end $$;

create or replace function public.crossero_church_pw_login(p_slug text, p_pw text)
returns jsonb language plpgsql security definer set search_path = public, extensions as $$
declare
  r crossero_church_pages%rowtype;
  t text;
begin
  select * into r from crossero_church_pages p where p.slug = p_slug for update;
  if not found or r.pw_hash is null then
    return null;
  end if;
  if r.pw_locked_until is not null and r.pw_locked_until > now() then
    raise exception 'locked';
  end if;
  if extensions.crypt(coalesce(p_pw, ''), r.pw_hash) <> r.pw_hash then
    if r.pw_fails + 1 >= 5 then
      update crossero_church_pages p set pw_fails = 0, pw_locked_until = now() + interval '30 minutes' where p.slug = p_slug;
    else
      update crossero_church_pages p set pw_fails = r.pw_fails + 1 where p.slug = p_slug;
    end if;
    return null;
  end if;
  t := replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', '');
  update crossero_church_pages p set token_hash = crossero_church_hash(t), pw_fails = 0, pw_locked_until = null where p.slug = p_slug;
  return jsonb_build_object('slug', p_slug, 'token', t);
end $$;

create or replace function public.crossero_church_owner_get(p_slug text, p_token text)
returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('data', p.data, 'views', p.views, 'updated_at', p.updated_at, 'hidden', p.hidden, 'has_pw', p.pw_hash is not null)
    from crossero_church_pages p
   where p.slug = p_slug and p.token_hash = crossero_church_hash(p_token);
$$;

revoke all on function public.crossero_church_set_pw(text, text, text) from public;
revoke all on function public.crossero_church_pw_login(text, text) from public;
revoke all on function public.crossero_church_owner_get(text, text) from public;
grant execute on function public.crossero_church_set_pw(text, text, text) to anon, authenticated;
grant execute on function public.crossero_church_pw_login(text, text) to anon, authenticated;
grant execute on function public.crossero_church_owner_get(text, text) to anon, authenticated;
