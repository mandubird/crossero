# -*- coding: utf-8 -*-
"""c/church.js 본문 (build_church.py 가 말씀 본문을 BIBLE.csv 에서 채워 넣어 쓴다).
디자인 3종: basic(기본, 색 5가지) / xmas(성탄) / newface(새가족). 데이터 키 d 가 없으면 basic.
방문자 버튼(아래에 붙어 따라오는 줄): 전화(tel:), 네이버 지도, 카카오맵(주소로 검색 링크, 유료 지도 API 없음), 카톡 문의. 빈 칸이면 버튼을 숨긴다."""

CHURCH_JS = r"""/* 십자가로세로 교회 초대 페이지 공용 스크립트 (build_church.py 가 만든다. 직접 고치지 말 것) */
(function(){
var SB={url:'https://iorlddiciajmjczjrhxc.supabase.co',key:'sb_publishable_YcU9bUP-k6yPsStKg403Tw_7KFU4P2s'};
var COLORS=['#1f5fa8','#0b6e4f','#a3283a','#6b3fa0','#b0611a'];
var DESIGNS=[{k:'basic',name:'기본',sub:'깔끔한 예배 안내'},{k:'xmas',name:'성탄',sub:'별과 눈이 내리는 성탄 초대'},{k:'newface',name:'새가족',sub:'처음 오는 분을 반기는 따뜻한 화면'}];
var SEASONS=__SEASONS__;
var SAMPLE=__SAMPLE__;
function rpc(fn,body){
  return fetch(SB.url+'/rest/v1/rpc/'+fn,{method:'POST',headers:{apikey:SB.key,'Content-Type':'application/json'},body:JSON.stringify(body||{})})
  .then(function(r){return r.text().then(function(t){var j=null;try{j=t?JSON.parse(t):null;}catch(e){}
    if(!r.ok){var e=new Error((j&&j.message)||('HTTP '+r.status));e.code=(j&&j.code)||'';e.status=r.status;throw e;}
    return j;});});
}
function host(u){try{return new URL(u).hostname.replace(/^www\./,'');}catch(e){return '';}}
function safeUrl(u){u=String(u||'').trim();if(!u||u.length>300)return '';try{var x=new URL(u);return x.protocol==='https:'&&x.hostname.indexOf('.')>0?x.href:'';}catch(e){return '';}}
function kakaoUrl(u){u=safeUrl(u);var h=host(u);return (h==='pf.kakao.com'||h==='open.kakao.com'||h==='qr.kakao.com')?u:'';}
function telHref(p){var d=String(p||'').replace(/[^0-9+]/g,'');return d.replace(/\D/g,'').length>=8&&d.length<=16?'tel:'+d:'';}
function naverMap(a){return 'https://map.naver.com/p/search/'+encodeURIComponent(a);}
function kakaoMap(a){return 'https://map.kakao.com/link/search/'+encodeURIComponent(a);}
function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e;}
function lines(s){return String(s||'').split('\n').map(function(x){return x.trim();}).filter(Boolean);}
function design(d){var k=d&&d.d;return (k==='xmas'||k==='newface')?k:'basic';}
function color(d){var k=design(d);if(k==='xmas')return '#a3283a';if(k==='newface')return '#c2603a';return COLORS[(d&&d.o|0)]||COLORS[0];}
function link(href,cls,label){var a=el('a',cls,label);a.href=href;a.rel='noopener nofollow';if(/^https:/.test(href))a.target='_blank';return a;}
function quick(d){
  var out=[],tel=telHref(d.p),ch=kakaoUrl(d.ch);
  if(tel)out.push([tel,'📞','전화 걸기']);
  if(d.a){out.push([naverMap(d.a),'🗺️','네이버 지도']);out.push([kakaoMap(d.a),'🧭','카카오맵']);}
  if(ch)out.push([ch,'💬','카톡 문의']);
  return out;
}
function render(d,root,opt){
  opt=opt||{};d=d||{};root.innerHTML='';
  var dk=design(d),w=el('div','cv cv-'+dk);w.style.setProperty('--cv',color(d));
  var head=el('header','cv-head');
  if(dk==='xmas'){var st=el('div','cv-deco','✦ ✧ ✦');st.setAttribute('aria-hidden','true');head.appendChild(st);}
  if(dk==='newface')head.appendChild(el('p','cv-badge','👋 처음 오신 분, 환영해요'));
  if(d.k)head.appendChild(el('p','cv-kick',d.k));
  head.appendChild(el('h1',null,d.n||'교회 이름'));
  if(d.m)head.appendChild(el('p','cv-msg',d.m));
  w.appendChild(head);
  var body=el('div','cv-body');
  function sec(title){var s=el('section','cv-sec');s.appendChild(el('h2',null,title));body.appendChild(s);return s;}
  if(d.vt){var q=el('blockquote','cv-verse');q.appendChild(el('p',null,d.vt));if(d.vr)q.appendChild(el('cite',null,d.vr));body.appendChild(q);}
  if(d.et){var s=sec('이번 행사');var box=el('div','cv-event');box.appendChild(el('b',null,d.et));if(d.ew)box.appendChild(el('p','cv-when',d.ew));if(d.eb)box.appendChild(el('p',null,d.eb));s.appendChild(box);}
  var t=lines(d.t);if(t.length){var s2=sec('예배 안내'),ul=el('ul','cv-lines');t.forEach(function(x){ul.appendChild(el('li',null,x));});s2.appendChild(ul);}
  if(d.a){var s3=sec('오시는 길');s3.appendChild(el('p','cv-p',d.a));s3.appendChild(el('p','cv-hint','아래 지도 버튼을 누르면 이 주소로 지도가 열려요. 지도에서 ‘길찾기’를 누르면 돼요.'));}
  var tel=telHref(d.p);
  if(tel){var s4=sec('문의');var pp=el('p','cv-p');pp.appendChild(link(tel,'cv-tel',d.p));s4.appendChild(pp);}
  var lk=safeUrl(d.u);
  if(lk){var s5=sec('더 알아보기');s5.appendChild(link(lk,'cv-more',d.ul||'교회 소식 보기'));s5.appendChild(el('small','cv-small',host(lk)+' 로 이동해요'));}
  w.appendChild(body);
  var f=el('footer','cv-foot');
  f.appendChild(document.createTextNode('이 페이지는 교회가 '));var a=el('a',null,'십자가로세로');a.href='/c/';f.appendChild(a);f.appendChild(document.createTextNode('에서 직접 만들었어요.'));
  if(!opt.preview){f.appendChild(el('br'));var r=el('a',null,'이 페이지 신고하기');r.href='/feedback/';f.appendChild(r);}
  w.appendChild(f);
  var qs=quick(d);
  if(qs.length){var nav=el('nav','cv-quick n'+qs.length);nav.setAttribute('aria-label','바로가기');
    qs.forEach(function(x){var b=link(x[0],'cv-q');b.appendChild(el('span','cv-qi',x[1]));b.appendChild(el('span','cv-ql',x[2]));nav.appendChild(b);});
    w.appendChild(nav);}
  root.appendChild(w);
}
window.CH={SB:SB,rpc:rpc,COLORS:COLORS,DESIGNS:DESIGNS,SEASONS:SEASONS,SAMPLE:SAMPLE,render:render,safeUrl:safeUrl,kakaoUrl:kakaoUrl,telHref:telHref,host:host,lines:lines,color:color,design:design,naverMap:naverMap,kakaoMap:kakaoMap};
})();
"""

VIEW_CSS = """
.cv{--cv:#1f5fa8;max-width:560px;margin:0 auto;background:#fff;color:#1d1d1d;font-family:system-ui,-apple-system,"Segoe UI","Noto Sans KR",sans-serif;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere;text-align:left;position:relative}
.cv-head{background:var(--cv);color:#fff;padding:32px 22px 26px}
.cv-kick{margin:0 0 4px;font-weight:700;opacity:.92;font-size:15px}
.cv-head h1{font-size:28px;line-height:1.3;margin:0;color:#fff}
.cv-msg{margin:12px 0 0;white-space:pre-line;font-size:17px}
.cv-body{padding:6px 20px 12px}
.cv-verse{margin:18px 0 4px;padding:12px 14px;background:#f4f6f8;border-left:4px solid var(--cv);border-radius:6px}
.cv-verse p{margin:0;font-size:16.5px}.cv-verse cite{display:block;font-style:normal;color:#555;font-size:14px;margin-top:4px}
.cv-sec h2{font-size:15px;color:var(--cv);margin:22px 0 8px;border-bottom:2px solid var(--cv);display:inline-block;padding-bottom:2px}
.cv-p{margin:0;font-size:17px;white-space:pre-line}
.cv-hint{margin:6px 0 0;font-size:13.5px;color:#777}
.cv-tel{color:var(--cv);font-weight:700;text-decoration:none}
.cv-event{background:#fbf7ee;border:1px solid #eadfc4;border-radius:12px;padding:12px 14px}
.cv-event b{font-size:18px;display:block}.cv-event p{margin:4px 0 0;white-space:pre-line}.cv-when{font-weight:700;color:var(--cv)}
.cv-lines{margin:0;padding-left:20px;font-size:17px}.cv-lines li{margin:3px 0}
.cv-more{display:inline-block;background:var(--cv);color:#fff;text-decoration:none;padding:11px 16px;border-radius:10px;font-weight:700;font-size:16px;margin-top:4px}
.cv-small{display:block;color:#777;font-size:12px;margin-top:3px}
.cv-foot{text-align:center;color:#999;font-size:12px;padding:20px 0 22px;line-height:1.9}.cv-foot a{color:#888}
.cv-quick{position:sticky;bottom:0;z-index:2;display:grid;gap:6px;padding:8px 10px calc(8px + env(safe-area-inset-bottom));background:rgba(255,255,255,.96);border-top:1px solid #e3e6ea;box-shadow:0 -4px 14px rgba(0,0,0,.06)}
.cv-quick.n1{grid-template-columns:1fr}.cv-quick.n2{grid-template-columns:1fr 1fr}.cv-quick.n3{grid-template-columns:repeat(3,1fr)}.cv-quick.n4{grid-template-columns:repeat(4,1fr)}
.cv-q{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-height:54px;border-radius:12px;background:var(--cv);color:#fff;text-decoration:none;font-weight:700;font-size:13px;line-height:1.2;text-align:center;padding:4px}
.cv-qi{font-size:20px;line-height:1.1}
/* 성탄 */
.cv-xmas .cv-head{background:#0f3d2e;background-image:radial-gradient(circle at 12% 22%,rgba(255,255,255,.85) 0 1.6px,transparent 2.2px),radial-gradient(circle at 78% 14%,rgba(255,255,255,.7) 0 1.3px,transparent 2px),radial-gradient(circle at 42% 70%,rgba(255,255,255,.6) 0 1.4px,transparent 2px),radial-gradient(circle at 88% 64%,rgba(255,255,255,.8) 0 1.8px,transparent 2.4px),radial-gradient(circle at 25% 88%,rgba(255,255,255,.55) 0 1.2px,transparent 1.8px),linear-gradient(165deg,#0f3d2e,#17573f);text-align:center;padding:30px 22px;border-bottom:5px solid #d4a843}
.cv-xmas .cv-deco{color:#f3c969;letter-spacing:8px;font-size:18px;margin-bottom:6px}
.cv-xmas .cv-kick{color:#f3c969;font-size:17px;font-style:italic;letter-spacing:.5px}
.cv-xmas .cv-head h1{font-size:30px}
.cv-xmas .cv-verse{background:#fbf5ea;border-left-color:#d4a843}
.cv-xmas .cv-event{background:#fdf1f1;border-color:#f1c9cc}
.cv-xmas .cv-q:nth-child(even){background:#0f3d2e}
/* 새가족 */
.cv-newface{background:#fffaf5}
.cv-newface .cv-head{background:#ffe9d9;color:#5a2a14;border-radius:0 0 26px 26px;padding:30px 22px 28px}
.cv-newface .cv-head h1{color:#7a3418}
.cv-newface .cv-badge{display:inline-block;margin:0 0 10px;background:#c2603a;color:#fff;border-radius:999px;padding:4px 12px;font-size:14px;font-weight:700}
.cv-newface .cv-kick{color:#a04a26;opacity:1}
.cv-newface .cv-verse{background:#fff;border-left-color:#e8a27f;box-shadow:0 1px 6px rgba(160,74,38,.08)}
.cv-newface .cv-sec h2{border-bottom:none;background:#ffe9d9;color:#7a3418;padding:3px 12px;border-radius:999px}
.cv-newface .cv-event{background:#fff;border-color:#f3d2bf}
.cv-newface .cv-quick{background:rgba(255,250,245,.96)}
.cv-newface .cv-q{border-radius:16px}
"""
