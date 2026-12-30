/* 십자가로세로 교회 초대 페이지 공용 스크립트 (build_church.py 가 만든다. 직접 고치지 말 것) */
(function(){
var SB={url:'https://iorlddiciajmjczjrhxc.supabase.co',key:'sb_publishable_YcU9bUP-k6yPsStKg403Tw_7KFU4P2s'};
var COLORS=['#1f5fa8','#0b6e4f','#a3283a','#6b3fa0','#b0611a'];
var DESIGNS=[{k:'basic',name:'기본',sub:'깔끔한 예배 안내'},{k:'xmas',name:'성탄',sub:'별과 눈이 내리는 성탄 초대'},{k:'newface',name:'새가족',sub:'처음 오는 분을 반기는 따뜻한 화면'}];
var SEASONS=[{"k": "invite", "name": "주일예배", "kick": "처음 오셔도 괜찮아요", "msg": "누구나 편하게 오실 수 있는 교회예요.\n주일예배에 초대합니다.", "vr": "마태복음 11:28", "d": "basic", "vt": "수고하고 무거운 짐진 자들아 다 내게로 오라 내가 너희를 쉬게 하리라"}, {"k": "welcome", "name": "새가족 환영", "kick": "처음 오신 분을 환영해요", "msg": "교회가 처음이어도 괜찮아요.\n오시면 반갑게 안내해 드릴게요.", "vr": "로마서 15:7", "d": "newface", "vt": "이러므로 그리스도께서 우리를 받아 하나님께 영광을 돌리심과 같이 너희도 서로 받으라"}, {"k": "xmas", "name": "성탄절", "kick": "Merry Christmas", "msg": "성탄 예배에 초대합니다.\n가족, 이웃, 친구와 함께 오세요.", "vr": "누가복음 2:11", "d": "xmas", "vt": "오늘날 다윗의 동네에 너희를 위하여 구주가 나셨으니 곧 그리스도 주시니라"}, {"k": "newyear", "name": "새해", "kick": "새해 복 많이 받으세요", "msg": "새해를 말씀으로 시작해요.\n신년 예배에 초대합니다.", "vr": "시편 119:105", "d": "basic", "vt": "주의 말씀은 내 발에 등이요 내 길에 빛이니이다"}, {"k": "easter", "name": "부활절", "kick": "Happy Easter", "msg": "부활절 예배에 초대합니다.\n부활의 기쁨을 함께 나눠요.", "vr": "요한복음 11:25", "d": "basic", "vt": "예수께서 가라사대 나는 부활이요 생명이니 나를 믿는 자는 죽어도 살겠고"}, {"k": "kids", "name": "주일학교", "kick": "어린이를 환영해요", "msg": "아이와 함께 오세요.\n즐거운 찬양과 말씀, 간식이 기다려요.", "vr": "마가복음 10:14", "d": "basic", "vt": "예수께서 보시고 분히 여겨 이르시되 어린아이들의 내게 오는 것을 용납하고 금하지 말라 하나님의 나라가 이런 자의 것이니라"}, {"k": "thanks", "name": "추수감사절", "kick": "감사가 넘치는 계절", "msg": "추수감사 예배에 초대합니다.\n한 해의 감사를 함께 나눠요.", "vr": "데살로니가전서 5:18", "d": "basic", "vt": "범사에 감사하라 이는 그리스도 예수 안에서 너희를 향하신 하나님의 뜻이니라"}];
var SAMPLE={"n": "늘푸른교회 (견본)", "k": "처음 오신 분을 환영해요", "m": "교회가 처음이어도 괜찮아요.\n오시면 반갑게 안내해 드릴게요.", "vr": "로마서 15:7", "vt": "이러므로 그리스도께서 우리를 받아 하나님께 영광을 돌리심과 같이 너희도 서로 받으라", "s": "welcome", "o": 0, "d": "newface", "t": "주일예배 오전 11시\n주일학교 오전 9시 30분\n수요예배 저녁 7시 30분", "et": "새가족 초청의 날", "ew": "매달 첫째 주일 오전 11시, 본당", "eb": "예배 뒤에 교회를 안내해 드려요.\n따뜻한 차와 간식을 준비했어요.", "a": "○○시 ○○구 ○○로 12 (견본 주소)", "p": "02-000-0000"};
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
