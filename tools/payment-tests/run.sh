#!/bin/bash
# 결제 시험: 임시 PostgreSQL 16 + 모의 포트원 + Chrome. 운영 DB·실제 포트원에는 연결하지 않는다. 리눅스 root에서 실행.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; SQL="$HERE/../../supabase"; W=/tmp/crs-pay-test; B=/usr/lib/postgresql/16/bin
rm -rf $W; mkdir -p $W/tools/payment-tests $W/pg; chown postgres $W/pg
stop() { su postgres -c "$B/pg_ctl -D $W/pg -m fast stop" >/dev/null 2>&1 || true; }
trap stop EXIT
su postgres -c "$B/initdb -D $W/pg -A trust >/dev/null && $B/pg_ctl -D $W/pg -o '-p 5544 -k /tmp' -l $W/pg/log -w start" | tail -1
P="psql -h /tmp -p 5544 -U postgres -v ON_ERROR_STOP=1 -q"; export PGOPTIONS='-c client_min_messages=warning'
$P <<'S'
create role anon; create role authenticated; create role service_role bypassrls;
create schema extensions; create schema vault; grant usage on schema extensions, public to anon,authenticated,service_role;
alter default privileges in schema public grant all on tables to anon,authenticated,service_role;
alter default privileges in schema public grant execute on functions to anon,authenticated,service_role;
create table vault.secrets(name text unique, s text); create view vault.decrypted_secrets as select name, s decrypted_secret from vault.secrets;
create function vault.create_secret(a text,b text,c text) returns void language sql as 'insert into vault.secrets values(b,a)';
S
$P -f "$SQL/crossero_passes.sql"
$P -c "insert into crossero_passes(code_hash,kind,issued_on) values (encode(extensions.digest('CRS-H6-OLDONE','sha256'),'hex'),'H6',current_date-10),(encode(extensions.digest('CRS-Y1-OLDONE','sha256'),'hex'),'Y1',current_date-10)"
$P -f "$SQL/crossero_payments.sql"
cp -r "$HERE/../../." $W/site 2>/dev/null; cd $W/site/tools/payment-tests
npm init -y >/dev/null; npm i pg playwright-core deno >/dev/null 2>&1
node sql.test.mjs && node e2e.mjs
