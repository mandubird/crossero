# -*- coding: utf-8 -*-
"""c/church.js 본문 (build_church.py 가 말씀 본문을 BIBLE.csv 에서 채워 넣어 쓴다)."""

CHURCH_JS = r"""/* 십자가로세로 교회 초대 페이지 공용 스크립트 (build_church.py 가 만든다. 직접 고치지 말 것) */
(function(){
var SB={url:'https://iorlddiciajmjczjrhxc.supabase.co',key:'sb_publishable_YcU9bUP-k6yPsStKg403Tw_7KFU4P2s'};
var COLORS=['#1f5fa8','#0b6e4f','#a3283a','#6b3fa0','#b0611a'];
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
function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e;}
function lines(s){return String(s||'').split('\n').map(function(x){return x.trim();}).filter(Boolean);}
function color(d){return COLORS[(d&&d.o|0)]||COLORS[0];}
function btn(href,label,sub){var li=el('li'),a=el('a',null,label);a.href=href;a.rel='noopener nofollow';if(/^https:/.test(href))a.target='_blank';li.appendChild(a);if(sub)li.appendChild(el('small',null,sub));return li;}
function render(d,root,opt){
  opt=opt||{};d=d||{};root.innerHTML='';
  var w=el('div','cv');w.style.setProperty('--cv',color(d));
  var head=el('header','cv-head');
  if(d.k)head.appendChild(el('p','cv-kick',d.k));
  head.appendChild(el('h1',null,d.n||'교회 이름'));
  if(d.m)head.appendChild(el('p','cv-msg',d.m));
  w.appendChild(head);
  var body=el('div','cv-body');
  function sec(title){var s=el('section','cv-sec');s.appendChild(el('h2',null,title));body.appendChild(s);return s;}
  if(d.vt){var q=el('blockquote','cv-verse');q.appendChild(el('p',null,d.vt));if(d.vr)q.appendChild(el('cite',null,d.vr));body.appendChild(q);}
  if(d.et){var s=sec('함께해요');var box=el('div','cv-event');box.appendChild(el('b',null,d.et));if(d.ew)box.appendChild(el('p','cv-when',d.ew));if(d.eb)box.appendChild(el('p',null,d.eb));s.appendChild(box);}
  var t=lines(d.t);if(t.length){var s2=sec('예배 안내'),ul=el('ul','cv-lines');t.forEach(function(x){ul.appendChild(el('li',null,x));});s2.appendChild(ul);}
  if(d.a){var s3=sec('오시는 길');s3.appendChild(el('p','cv-p',d.a));var ul3=el('ul','cv-links cv-row'),qa=encodeURIComponent(d.a);
    ul3.appendChild(btn('https://map.naver.com/p/search/'+qa,'네이버 지도'));ul3.appendChild(btn('https://map.kakao.com/?q='+qa,'카카오맵'));s3.appendChild(ul3);}
  var tel=telHref(d.p),ch=kakaoUrl(d.ch),lk=safeUrl(d.u);
  if(tel||ch){var s4=sec('문의');var ul4=el('ul','cv-links cv-row');if(tel)ul4.appendChild(btn(tel,'📞 전화하기',d.p));if(ch)ul4.appendChild(btn(ch,'💬 카카오톡 문의'));s4.appendChild(ul4);}
  if(lk){var s5=sec('더 알아보기');var ul5=el('ul','cv-links');ul5.appendChild(btn(lk,d.ul||'교회 소식 보기',host(lk)+' 로 이동해요'));s5.appendChild(ul5);}
  w.appendChild(body);
  var f=el('footer','cv-foot');
  f.appendChild(document.createTextNode('이 페이지는 교회가 '));var a=el('a',null,'십자가로세로');a.href='/c/';f.appendChild(a);f.appendChild(document.createTextNode('에서 직접 만들었어요.'));
  if(!opt.preview){f.appendChild(el('br'));var r=el('a',null,'이 페이지 신고하기');r.href='/feedback/';f.appendChild(r);}
  w.appendChild(f);root.appendChild(w);
}
window.CH={SB:SB,rpc:rpc,COLORS:COLORS,SEASONS:SEASONS,SAMPLE:SAMPLE,render:render,safeUrl:safeUrl,kakaoUrl:kakaoUrl,telHref:telHref,host:host,lines:lines,color:color};
})();
"""

VIEW_CSS = """
.cv{--cv:#1f5fa8;max-width:560px;margin:0 auto;background:#fff;color:#1d1d1d;font-family:system-ui,-apple-system,"Segoe UI","Noto Sans KR",sans-serif;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere;text-align:left}
.cv-head{background:var(--cv);color:#fff;padding:32px 22px 26px}
.cv-kick{margin:0 0 4px;font-weight:700;opacity:.9;font-size:15px}
.cv-head h1{font-size:28px;line-height:1.3;margin:0;color:#fff}
.cv-msg{margin:12px 0 0;white-space:pre-line;font-size:17px}
.cv-body{padding:6px 20px 12px}
.cv-verse{margin:18px 0 4px;padding:12px 14px;background:#f4f6f8;border-left:4px solid var(--cv);border-radius:6px}
.cv-verse p{margin:0;font-size:16.5px}.cv-verse cite{display:block;font-style:normal;color:#555;font-size:14px;margin-top:4px}
.cv-sec h2{font-size:15px;color:var(--cv);margin:22px 0 8px;border-bottom:2px solid var(--cv);display:inline-block;padding-bottom:2px}
.cv-p{margin:0;font-size:17px;white-space:pre-line}
.cv-event{background:#fbf7ee;border:1px solid #eadfc4;border-radius:12px;padding:12px 14px}
.cv-event b{font-size:18px;display:block}.cv-event p{margin:4px 0 0;white-space:pre-line}.cv-when{font-weight:700;color:var(--cv)}
.cv-lines{margin:0;padding-left:20px;font-size:17px}.cv-lines li{margin:3px 0}
.cv-links{list-style:none;margin:8px 0 0;padding:0}.cv-links li{margin:8px 0}
.cv-row{display:flex;flex-wrap:wrap;gap:8px}.cv-row li{margin:0}
.cv-links a{display:inline-block;background:var(--cv);color:#fff;text-decoration:none;padding:11px 16px;border-radius:10px;font-weight:700;font-size:16px}
.cv-links small{display:block;color:#777;font-size:12px;margin-top:3px}
.cv-foot{text-align:center;color:#999;font-size:12px;padding:20px 0 26px;line-height:1.9}.cv-foot a{color:#888}
"""
