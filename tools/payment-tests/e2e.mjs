import pg from 'pg'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import assert from 'node:assert'; import {spawn} from 'node:child_process'; import {chromium} from 'playwright-core';
const ROOT=path.resolve(import.meta.dirname,'../..'), pool=new pg.Pool({host:'/tmp',port:5544,user:'postgres',max:20});
const sql=async(s,a)=>(await pool.query(s,a)).rows;
await sql('truncate crossero_pay_hits, crossero_orders'); await sql("update crossero_pay_settings set enabled=true, tester_hash=encode(extensions.digest('tkey','sha256'),'hex')");
const P={}; let portoneDown=false, calls=0;
const body=r=>new Promise(o=>{let b='';r.on('data',d=>b+=d).on('end',()=>o(b))});
// 모의 PostgREST: service_role 권한으로 실행
http.createServer(async(q,s)=>{const n=q.url.split('/').pop(),a=JSON.parse(await body(q)||'{}');const role=q.headers.apikey==='svc'?'service_role':'anon';const c=await pool.connect();
 try{await c.query('set role '+role);const k=Object.keys(a);const r=await c.query(`select ${n}(${k.map((x,i)=>`${x}=>$${i+1}`).join(',')}) v`,k.map(x=>a[x]));s.setHeader('content-type','application/json');s.setHeader('access-control-allow-origin','*');s.end(JSON.stringify(r.rows[0].v))}catch(e){s.statusCode=400;s.end(JSON.stringify({m:e.message}))}finally{await c.query('reset role');c.release()}}).listen(7001);
http.createServer((q,s)=>{calls++;assert.equal(q.headers.authorization,'PortOne sek');if(portoneDown){s.statusCode=500;return s.end('{}')}const id=decodeURIComponent(q.url.split('/')[2].split('?')[0]);if(!P[id]){s.statusCode=404;return s.end('{"type":"PAYMENT_NOT_FOUND"}')}s.end(JSON.stringify(P[id]))}).listen(7002);
const WH='whsec_'+crypto.randomBytes(32).toString('base64');
const d=spawn('npx',['deno','run','-A','--node-modules-dir=none',ROOT+'/supabase/functions/crossero-pay/index.ts'],{env:{...process.env,SUPABASE_URL:'http://127.0.0.1:7001',SUPABASE_SERVICE_ROLE_KEY:'svc',PORTONE_API_SECRET:'sek',PORTONE_API_BASE:'http://127.0.0.1:7002',PORTONE_WEBHOOK_SECRET:WH,NO_PROXY:'127.0.0.1,localhost',no_proxy:'127.0.0.1,localhost'},stdio:['ignore','pipe','pipe']});
let log='';d.stdout.on('data',x=>log+=x);d.stderr.on('data',x=>log+=x);
const U='http://127.0.0.1:8000/crossero-pay';
for(let i=0;i<90;i++){try{await fetch(U,{method:'OPTIONS'});break}catch{await new Promise(r=>setTimeout(r,1000))}}
let ipn=0;const api=(b,ip)=>fetch(U,{method:'POST',headers:{'x-forwarded-for':ip||'9.9.9.'+(ipn++)},body:JSON.stringify(b)}).then(r=>r.json());
const S='store-ea9aeb2d-083b-4180-81b6-34f1d1b6381d',CK='channel-key-cff1a1ab-55f7-4dd8-bdef-1040117d1b55';
const pay=(id,total,x={})=>P[id]={status:'PAID',id,storeId:S,channel:{type:'LIVE',key:CK},currency:'KRW',amount:{total,paid:total,cancelled:0},method:{type:'PaymentMethodCard'},paidAt:new Date().toISOString(),...x};
const T=()=>crypto.randomBytes(32).toString('hex');
const mk=async(product,x={})=>{const token=T();const o=await api({action:'create',product,email:'Hong.gd@naver.com',agree:true,token,...x});return{...o,token}};
const conf=o=>api({action:'confirm',payment_id:o.payment_id,token:o.token});
const hook=(type,id,secret=WH,ts=Math.floor(Date.now()/1000))=>{const b=JSON.stringify({type,timestamp:new Date().toISOString(),data:{paymentId:id,transactionId:'t',storeId:S}}),i='msg_'+T();const sig=crypto.createHmac('sha256',Buffer.from(secret.slice(6),'base64')).update(`${i}.${ts}.${b}`).digest('base64');return fetch(U+'/webhook',{method:'POST',headers:{'webhook-id':i,'webhook-timestamp':''+ts,'webhook-signature':'v1,'+sig},body:b}).then(r=>r.status)};
const ok=m=>console.log('ok',m);
try{
 for(const [p,a,k] of[['pass_d1',1900,'D1'],['pass_w7',3900,'W7'],['pass_m1',4900,'M1'],['pass_m3',8900,'M3']]){const o=await mk(p,{amount:1});assert.equal(o.amount,a);assert.equal((await conf(o)).state,'pending');pay(o.payment_id,a);const v=await conf(o);assert(v.code.startsWith('CRS-'+k+'-'));assert.equal((await conf(o)).code,v.code)}
 ok('상품 4종 서버 가격(화면에서 보낸 금액 무시)·검증 뒤 발급·재요청 같은 코드');
 for(const [n,x,am] of[['금액',{},100],['상점',{storeId:'store-x'},1900],['채널',{channel:{type:'LIVE',key:'x'}},1900],['통화',{currency:'USD'},1900],['테스트 채널',{channel:{type:'TEST',key:CK}},1900],['주문번호',{id:'other'},1900]]){const o=await mk('pass_d1');pay(o.payment_id,am,x);const v=await conf(o);assert.equal(v.state,'review',n);assert(!v.code)}
 ok('금액·상점·채널·통화·테스트 결제·주문번호 조작은 발급 안 됨');
 {const o=await mk('pass_d1');pay(o.payment_id,1900);assert.equal((await api({action:'confirm',payment_id:o.payment_id,token:T()})).reason,'not_found');assert.equal((await api({action:'recover',payment_id:o.payment_id,email:'x@y.com'})).reason,'not_found');
  assert.equal(await hook('Transaction.Paid',o.payment_id,'whsec_'+Buffer.from('wrongwrongwrongwrong').toString('base64')),401);assert.equal(await hook('Transaction.Paid',o.payment_id,WH,Math.floor(Date.now()/1000)-3600),401);
  assert.equal((await sql('select status from crossero_orders where payment_id=$1',[o.payment_id]))[0].status,'pending');
  const n0=+(await sql('select count(*) c from crossero_passes'))[0].c;
  assert.deepEqual(await Promise.all([1,2,3,4,5].map(()=>hook('Transaction.Paid',o.payment_id))),[200,200,200,200,200]);
  const r=await api({action:'recover',payment_id:o.payment_id.toLowerCase(),email:' hong.GD@naver.com '});assert(r.code);assert.equal((await conf(o)).code,r.code);assert.equal(+(await sql('select count(*) c from crossero_passes'))[0].c,n0+1);
  ok('남의 열쇠·이메일 거부, 가짜·오래된 웹훅 거부, 창을 닫아도 웹훅으로 발급, 중복 웹훅 1개만, 이메일 복구');
  P[o.payment_id]={...P[o.payment_id],status:'CANCELLED',cancelledAt:new Date().toISOString(),amount:{total:1900,cancelled:1900}};assert.equal(await hook('Transaction.Cancelled',o.payment_id),200);assert.equal(await hook('Transaction.Paid',o.payment_id),200);
  const v=await conf(o);assert.equal(v.state,'cancelled');assert(!v.code);assert.equal((await sql('select crossero_pass_redeem($1) v',[r.code]))[0].v.reason,'invalid');ok('취소 웹훅 → 이용권 꺼짐, 뒤늦은 결제 웹훅에도 되살아나지 않음')}
 {const o=await mk('pass_m1');pay(o.payment_id,4900,{status:'PARTIAL_CANCELLED',amount:{total:4900,cancelled:1000},cancelledAt:new Date().toISOString()});const v=await conf(o);assert.equal(v.state,'partial_cancelled');assert(v.code);assert.equal(v.cancelled_amount,1000);ok('일부 취소 기록, 이용권 유지')}
 {const o=await mk('pass_d1');pay(o.payment_id,1900,{status:'FAILED'});assert.equal((await conf(o)).state,'failed');pay(o.payment_id,1900);assert((await conf(o)).code);const e=await mk('pass_d1');portoneDown=true;assert.equal(await hook('Transaction.Paid',e.payment_id),500);assert.equal((await conf(e)).ok,false);portoneDown=false;ok('실패 기록, 포트원 장애 때 웹훅 500(재전송)')}
 assert.equal(await hook('Transaction.Paid','other-shop-1'),200);
 for(const e of['a-b@naver.com','bad','a_b@x.com'])assert.equal((await mk('pass_d1',{email:e})).reason,'email');assert.equal((await mk('pass_h6')).reason,'product');assert.equal((await mk('pass_d1',{agree:false})).reason,'agree');
 let last;for(let i=0;i<16;i++)last=await api({action:'create',product:'pass_d1',email:'a@b.com',agree:true,token:T()},'5.5.5.5');assert.equal(last.reason,'wait');
 ok('입력 확인, 요청 횟수 제한');
 await sql('update crossero_pay_settings set enabled=false');assert.equal((await mk('pass_d1')).reason,'closed');{const o=await mk('pass_d1',{tester:'tkey'});pay(o.payment_id,1900);const v=await conf(o);assert(v.tester&&v.code);assert.equal((await sql('select crossero_pass_redeem($1) v',[v.code]))[0].v.internal,true)}
 ok('닫힘 상태에서 주문 거부, 시험 열쇠만 허용·통계 제외');
 // ── 화면
 const srv=http.createServer((q,s)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';if(!fs.existsSync(f)){s.statusCode=404;return s.end()}s.setHeader('content-type',{'.html':'text/html','.js':'text/javascript','.css':'text/css'}[path.extname(f)]||'application/octet-stream');s.end(fs.readFileSync(f))}).listen(7003);
 const br=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--no-proxy-server']});
 let next={kind:'ok'}, payIdSeen;
 const ctx=async(mobile)=>{const c=await br.newContext({viewport:mobile?{width:390,height:844}:{width:1200,height:900}});await c.addInitScript(()=>{window.__ev=[];const d=JSON.parse(sessionStorage.getItem('__ev')||'[]');window.__all=d;});
  await c.route(/^https:\/\/crossero\.com\//,async r=>{const u=new URL(r.request().url());const x=await fetch('http://127.0.0.1:7003'+(u.pathname||'/'));return r.fulfill({status:x.status,headers:{'content-type':x.headers.get('content-type')||''},body:Buffer.from(await x.arrayBuffer())})});
  await c.route(/^https?:\/\/(?!127\.0\.0\.1|crossero\.com)/,async r=>{const u=r.request().url();
   if(u.includes('/functions/v1/crossero-pay')){const x=await fetch(U,{method:r.request().method(),headers:{origin:'https://crossero.com','x-forwarded-for':'7.7.7.'+(ipn++%250)},body:r.request().postData()||undefined});return r.fulfill({status:x.status,headers:Object.fromEntries(x.headers),body:await x.text()})}
   if(u.includes('/rest/v1/rpc/')){const x=await fetch('http://127.0.0.1:7001/rest/v1/rpc/'+u.split('/').pop(),{method:'POST',body:r.request().postData()});return r.fulfill({status:x.status,headers:{'access-control-allow-origin':'*','content-type':'application/json'},body:await x.text()})}
   if(u.includes('browser-sdk.js'))return r.fulfill({contentType:'text/javascript',body:'window.PortOne={requestPayment:function(a){return window.__pay(a).then(function(x){if(x&&x.go){location.href=x.go;return new Promise(function(){})}return x})}}'});
   return r.abort()});
  await c.exposeFunction('__pay',async a=>{payIdSeen=a;if(next.kind==='close')return{code:'PG_PROVIDER_ERROR',message:'x',paymentId:a.paymentId};pay(a.paymentId,a.totalAmount);if(next.kind==='redirect')return{go:a.redirectUrl+'?paymentId='+a.paymentId};return{paymentId:a.paymentId}});
  return c};
 const evs=p=>p.evaluate(()=>(window.dataLayer||[]).filter(x=>x[0]==='event').map(x=>[x[1],x[2]]));
 const fill=async(p,prod)=>{await p.click(`[data-p=${prod}]`);await p.fill('#payMail','hong@naver.com');await p.fill('#payName','홍길동');await p.fill('#payTel','010-1234-5678')};
 const URLS='https://crossero.com/support.html';
 {const c=await ctx();const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto(URLS);await p.waitForTimeout(1200);assert.equal(await p.isVisible('#payBox'),false);assert(await p.isVisible('text=카카오뱅크 3333-07-4278336'));await p.locator('.price-table').screenshot({path:'/tmp/s_price.png'});assert.deepEqual(errs,[]);await c.close();ok('닫힘: 카드 버튼 안 보임, 무통장입금 그대로')}
 await sql('update crossero_pay_settings set enabled=true');
 {const c=await ctx();const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto(URLS);await p.waitForSelector('.pp');await p.click('[data-p=pass_m3]');await p.click('#payGo');assert(await p.textContent('#payErr'));await fill(p,'pass_m3');await p.click('#payGo');assert.match(await p.textContent('#payErr'),/동의/);await p.check('#payOk');await p.locator('#payBox').screenshot({path:'/tmp/s_form.png'});
  next.kind='close';await p.click('#payGo');await p.waitForSelector('text=결제가 완료되지 않았어요');let e=(await evs(p)).map(x=>x[0]);assert(e.includes('payment_failed')&&!e.includes('purchase'));
  next.kind='ok';await fill(p,'pass_m3');await p.check('#payOk');await p.click('#payGo');await p.waitForSelector('#payCode');const code=await p.textContent('#payCode');assert(code.startsWith('CRS-M3-'));assert.equal(payIdSeen.totalAmount,8900);assert.equal(payIdSeen.customer.phoneNumber,'01012345678');
  await p.locator('#payBox').screenshot({path:'/tmp/s_done.png'});
  let all=await evs(p);const pu=all.filter(x=>x[0]==='purchase');assert.equal(pu.length,1);assert.equal(pu[0][1].value,8900);
  await p.reload();await p.waitForSelector('#payCode');assert.equal(await p.textContent('#payCode'),code);all=all.concat(await evs(p));assert.equal(all.filter(x=>x[0]==='purchase').length,1);
  await p.click('#payUse');await p.waitForSelector('text=사용을 시작했어요');assert(await p.isVisible('#premium-badge'));assert.match(await p.textContent('#premium-badge'),/3개월 이용권 · 남은 (89|90)일 \(인쇄: 무제한/);all=all.concat(await evs(p));assert(all.some(x=>x[0]==='entitlement_activated'));
  const dump=JSON.stringify(all);for(const s of[code,payIdSeen.paymentId,'hong@','홍길동','01012345678'])assert(!dump.includes(s),s);
  await p.goto('https://crossero.com/teachers/stickers/');assert.equal(await p.evaluate(()=>{const u=checkAuthStatus();return /^(S1|H6|Y1|ADM)$/.test(u.kind)}),false);
  const id=payIdSeen.paymentId;P[id]={...P[id],status:'CANCELLED',amount:{total:8900,cancelled:8900}};await hook('Transaction.Cancelled',id);await p.goto(URLS);await p.waitForTimeout(1500);assert((await evs(p)).some(x=>x[0]==='refund'));
  await p.evaluate(()=>{const d=JSON.parse(localStorage.crossero_donor);d.checkedAt=0;localStorage.crossero_donor=JSON.stringify(d)});await p.reload();await p.waitForTimeout(1500);assert.equal(await p.evaluate(()=>localStorage.crossero_donor),undefined);
  assert.deepEqual(errs,[]);await c.close();ok('PC: 창 닫기 안내 → 결제 → 코드 → 새로고침 → 사용 시작 → 환불 뒤 기기에서 해제, purchase 1번, 통계에 개인정보·코드·주문번호 없음')}
 {const c=await ctx(true);const p=await c.newPage();await p.goto(URLS);await p.waitForSelector('.pp');await fill(p,'pass_d1');await p.check('#payOk');await p.locator('#payBox').screenshot({path:'/tmp/s_mobile.png'});next.kind='redirect';await p.click('#payGo');await p.waitForSelector('#payCode');assert(!p.url().includes('paymentId'));const code=await p.textContent('#payCode');assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  const id=payIdSeen.paymentId;const c2=await ctx(true);const q=await c2.newPage();await q.goto('https://crossero.com/pay-return.html?paymentId='+id);await q.waitForSelector('#recMail');assert.equal(await q.inputValue('#recId'),id);await q.fill('#recMail','hong@naver.com');await q.click('#recGo');await q.waitForSelector('#payCode');assert.equal(await q.textContent('#payCode'),code);assert(!(await evs(q)).some(x=>x[0]==='purchase'));await c.close();await c2.close();ok('휴대폰: 결제 뒤 복귀, 다른 브라우저로 돌아와도 이메일로 코드 확인')}
 {const c=await ctx(true);const p=await c.newPage();await p.goto(URLS);const [x]=await sql("select crossero_pass_issue('W7') v");p.on('dialog',d=>d.accept());await p.fill('#accessCode',x.v);await p.click('#activateBtn');await p.waitForURL(/index\.html/);assert.equal(await p.evaluate(()=>JSON.parse(localStorage.crossero_donor).printCount),30);await c.close();ok('무통장입금용 코드 직접 입력 정상')}
 assert(!/CRS-|@|홍길동/.test(log),'log');ok('서버 기록에 개인정보·코드 없음');
 await br.close();srv.close();
}catch(e){console.log('FAIL',e);console.log(log.slice(-2500))}
d.kill();spawn('pkill',['-P',''+d.pid]);process.exit();
