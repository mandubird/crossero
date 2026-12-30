import pg from 'pg'; import assert from 'node:assert';
const c=new pg.Client({host:'/tmp',port:5544,user:'postgres'}); await c.connect();
const q=async(s,a=[])=>(await c.query(s,a)).rows; const one=async(s,a)=>Object.values((await q(s,a))[0])[0];
const red=x=>one('select crossero_pass_redeem($1)',[x]);
// 기존·새 이용권
const exp={D1:[1,10],W7:[7,30],M1:[30,100],M3:[90,-1],H6:[null,-1],Y1:[null,-1],S1:[null,-1],ADM:[null,-1]};
for(const [k,[d,p]] of Object.entries(exp)){const code=await one('select crossero_pass_issue($1)',[k]);const r=await red(code);assert(r.ok,k);assert.equal(r.prints,p);if(d)assert(Math.abs(r.until-Date.now()-d*864e5)<5e3,k);const r2=await red(code);assert.equal(r2.until,r.until)}
for(const x of['CRS-H6-OLDONE','CRS-Y1-OLDONE'])assert((await red(x)).ok);
console.log('ok 이용권 8종 기간·횟수, 기존 H6·Y1 코드');
// 만료
await q("update crossero_passes set first_used=now()-interval '90 days 1 minute' where kind='M3'");
// 권한
for(const role of['anon','authenticated']){for(const t of['crossero_orders','crossero_pay_settings','crossero_pay_products','crossero_pay_hits','crossero_passes'])for(const op of['select * from','delete from']){await q('set role '+role);await assert.rejects(q(`${op} ${t}`),/permission denied/);await q('reset role')}
 const fs=await q(`select p.oid::regprocedure::text f from pg_proc p where proname like 'crossero_pay%' or proname='crossero_pass_issue'`);assert(fs.length>=13);
 for(const{f}of fs)assert.equal(await one('select has_function_privilege($1,$2,$3)',[role,f,'execute']),false,f)}
for(const f of['crossero_pay_code(text,text,int)','crossero_pay_admin(text)','crossero_pay_view(text)'])assert.equal(await one('select has_function_privilege($1,$2,$3)',['service_role',f,'execute']),false);
console.log('ok 표·함수 권한 차단');
// 동시 발급 20개
await q('update crossero_pay_settings set enabled=true');
const o=await one("select crossero_pay_create('pass_m3','h','a@b.co')");assert.equal(o.amount,8900);
const cs=await Promise.all([...Array(20)].map(async()=>{const k=new pg.Client({host:'/tmp',port:5544,user:'postgres'});await k.connect();await k.query('set role service_role');const r=(await k.query("select crossero_pay_fulfill($1,8900,'KRW','Card',now()) v",[o.payment_id])).rows[0].v;await k.end();return r.code}));
assert.equal(new Set(cs).size,1);assert.match(cs[0],/^CRS-M3-[A-Z2-9]{10}$/);
assert.equal(Number(await one("select count(*) from crossero_passes where kind='M3'")),2);
assert(!JSON.stringify(await q('select * from crossero_orders')).includes(cs[0].slice(7)));
console.log('ok 동시 20번 요청에 이용권 1개, 코드 원문 미저장');
console.log('ok 일부 취소 유지',(await one("select crossero_pay_cancel($1,100,now())",[o.payment_id])).code===cs[0],(await red(cs[0])).ok);
const x=await one("select crossero_pay_cancel($1,null,now())",[o.payment_id]);assert.equal(x.state,'cancelled');assert(!x.code);assert.equal((await red(cs[0])).reason,'invalid');
assert.equal((await one("select crossero_pay_fulfill($1,8900,'KRW','Card',now())",[o.payment_id])).state,'cancelled');
console.log('ok 전액 취소 → 이용권 꺼짐, 다시 발급 안 됨');await c.end();
