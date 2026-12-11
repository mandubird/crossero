/* 십자가로세로 교회 초대 페이지 공용 스크립트 (build_church.py 가 만든다. 직접 고치지 말 것) */
(function(){
var SB={url:'https://qvfhqesqjymofstbfkfu.supabase.co',key:'sb_publishable_-VQtmA76QQk70fU5pF5Jvg_uv5yhFJO'};
var COLORS=['#1f5fa8','#0b6e4f','#a3283a','#6b3fa0','#b0611a'];
var SEASONS=[{"k": "invite", "name": "언제나 초대", "kick": "처음 오셔도 괜찮아요", "msg": "누구나 편하게 오실 수 있는 교회예요.\n처음 오시면 안내해 드릴게요.", "vr": "마태복음 11:28", "vt": "수고하고 무거운 짐진 자들아 다 내게로 오라 내가 너희를 쉬게 하리라"}, {"k": "xmas", "name": "성탄절", "kick": "Merry Christmas", "msg": "성탄 예배에 초대합니다.\n가족, 이웃, 친구와 함께 오세요.", "vr": "누가복음 2:11", "vt": "오늘날 다윗의 동네에 너희를 위하여 구주가 나셨으니 곧 그리스도 주시니라"}, {"k": "newyear", "name": "새해", "kick": "새해 복 많이 받으세요", "msg": "새해를 말씀으로 시작해요.\n신년 예배에 초대합니다.", "vr": "시편 119:105", "vt": "주의 말씀은 내 발에 등이요 내 길에 빛이니이다"}, {"k": "easter", "name": "사순절·부활절", "kick": "Happy Easter", "msg": "부활절 예배에 초대합니다.\n부활의 기쁨을 함께 나눠요.", "vr": "요한복음 11:25", "vt": "예수께서 가라사대 나는 부활이요 생명이니 나를 믿는 자는 죽어도 살겠고"}, {"k": "kids", "name": "주일학교·성경학교", "kick": "어린이를 환영해요", "msg": "아이와 함께 오세요.\n즐거운 찬양과 말씀, 간식이 기다려요.", "vr": "마가복음 10:14", "vt": "예수께서 보시고 분히 여겨 이르시되 어린아이들의 내게 오는 것을 용납하고 금하지 말라 하나님의 나라가 이런 자의 것이니라"}, {"k": "thanks", "name": "추수감사절", "kick": "감사가 넘치는 계절", "msg": "추수감사 예배에 초대합니다.\n한 해의 감사를 함께 나눠요.", "vr": "데살로니가전서 5:18", "vt": "범사에 감사하라 이는 그리스도 예수 안에서 너희를 향하신 하나님의 뜻이니라"}];
var SAMPLE={"n": "늘푸른교회 (견본)", "k": "Merry Christmas", "m": "성탄 예배에 초대합니다.\n가족, 이웃, 친구와 함께 오세요.", "vr": "누가복음 2:11", "vt": "오늘날 다윗의 동네에 너희를 위하여 구주가 나셨으니 곧 그리스도 주시니라", "s": "xmas", "o": 0, "t": "주일예배 오전 11시\n주일학교 오전 9시 30분\n수요예배 저녁 7시 30분", "et": "성탄 축하의 밤", "ew": "12월 24일(목) 저녁 7시, 본당", "eb": "어린이 성탄 발표와 작은 음악회가 있어요.\n따뜻한 차와 선물을 준비했어요.", "a": "○○시 ○○구 ○○로 12 (견본 주소)", "p": "02-000-0000"};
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
