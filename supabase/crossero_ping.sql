-- 멈춤 방지용 조회 (2026-12-28)
-- Supabase 무료 프로젝트는 7일 동안 쓰임이 적으면 자동으로 멈춘다. .github/workflows/supabase-ping.yml 이 하루 네 번 부른다.
-- 읽기만 한다. 표를 읽지도 쓰지도 않고, 코드 확인 함수가 있는지만 true/false로 돌려준다. 여러 번 돌려도 된다.
create or replace function public.crossero_ping()
returns boolean
language sql
stable
security invoker
set search_path = ''
as $$
  select pg_catalog.to_regprocedure('public.crossero_pass_redeem(text)') is not null
$$;
revoke all on function public.crossero_ping() from public, authenticated;
grant execute on function public.crossero_ping() to anon;
