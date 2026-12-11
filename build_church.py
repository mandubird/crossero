# -*- coding: utf-8 -*-
"""교회 초대 QR 페이지 (/c/). 실행: python3 build_church.py && python3 site_chrome.py
- /c/            만들기·고치기 화면 (빈칸 몇 개 → 교회 초대 페이지 + QR + 인쇄)
- /c/<6글자>     교회마다 고정 주소. vercel.json rewrites 가 /c/view/index.html 로 보낸다
- /c/sample      견본 교회 (서버 없이 보임)
- /c/church.js   보기 화면 공용 스크립트 (말씀 본문은 BIBLE.csv 개역한글에서)
저장은 Supabase(오호플과 같은 프로젝트)의 crossero_church_* 함수로만 한다. SQL: supabase/crossero_church_pages.sql
고치기 링크 = /c/#e=<주소>.<토큰>. 토큰은 서버에 해시만 남는다."""
import json
import os
import re

import build_reading as br
import verse_lib as vl
from build_dictionary import SITE, ROOT
from church_page_js import CHURCH_JS, VIEW_CSS

PATH = "/c/"

# key, 버튼 이름, 위 작은 글, 인사말, 말씀 출처
SEASONS = [
    ("invite", "언제나 초대", "처음 오셔도 괜찮아요", "누구나 편하게 오실 수 있는 교회예요.\n처음 오시면 안내해 드릴게요.", "마태복음 11:28"),
    ("xmas", "성탄절", "Merry Christmas", "성탄 예배에 초대합니다.\n가족, 이웃, 친구와 함께 오세요.", "누가복음 2:11"),
    ("newyear", "새해", "새해 복 많이 받으세요", "새해를 말씀으로 시작해요.\n신년 예배에 초대합니다.", "시편 119:105"),
    ("easter", "사순절·부활절", "Happy Easter", "부활절 예배에 초대합니다.\n부활의 기쁨을 함께 나눠요.", "요한복음 11:25"),
    ("kids", "주일학교·성경학교", "어린이를 환영해요", "아이와 함께 오세요.\n즐거운 찬양과 말씀, 간식이 기다려요.", "마가복음 10:14"),
    ("thanks", "추수감사절", "감사가 넘치는 계절", "추수감사 예배에 초대합니다.\n한 해의 감사를 함께 나눠요.", "데살로니가전서 5:18"),
]


def seasons_json():
    text = vl.load_text()
    out = []
    for k, name, kick, msg, ref in SEASONS:
        n, c, v = vl.parse_ref(ref)
        out.append({"k": k, "name": name, "kick": kick, "msg": msg, "vr": ref, "vt": text[(vl.KO_BOOKS.index(n) + 1, c, v)]})
    return out


def sample(seasons):
    x = seasons[1]
    return {"n": "늘푸른교회 (견본)", "k": x["kick"], "m": x["msg"], "vr": x["vr"], "vt": x["vt"], "s": x["k"], "o": 0,
            "t": "주일예배 오전 11시\n주일학교 오전 9시 30분\n수요예배 저녁 7시 30분",
            "et": "성탄 축하의 밤", "ew": "12월 24일(목) 저녁 7시, 본당", "eb": "어린이 성탄 발표와 작은 음악회가 있어요.\n따뜻한 차와 선물을 준비했어요.",
            "a": "○○시 ○○구 ○○로 12 (견본 주소)", "p": "02-000-0000"}


C_CSS = """

.hx{background:linear-gradient(180deg,#f3f7ff,#fff);border:1px solid #dce6f2;border-radius:20px;padding:22px 20px 18px;margin:8px 0 18px}
.hx-top{display:grid;grid-template-columns:1fr auto 300px;gap:18px;align-items:center}
.hx-say h1{margin:0 0 8px}
.hx-say p{font-size:17px;line-height:1.7;margin:0 0 12px;word-break:keep-all}
.hx-go{display:inline-block;background:#0073e6;color:#fff!important;text-decoration:none;font-weight:800;padding:12px 20px;border-radius:12px;font-size:17px}
.hx-qrbox{background:#fff;border:2px solid #0b3d73;border-radius:16px;padding:12px;width:170px;text-align:center;box-shadow:0 6px 18px rgba(11,61,115,.12)}
.hx-qrbox .hx-qr{width:146px;height:146px;margin:0 auto}
.hx-qrbox b{display:block;font-size:14px;color:#0b3d73;margin-top:6px}.hx-qrbox small{display:block;font-size:12px;color:#667}
.hx-arrow{font-size:30px;color:#0b3d73;text-align:center;line-height:1}.hx-arrow small{display:block;font-size:12px;font-weight:700;margin-top:4px}
.hx-mini{border:8px solid #222;border-radius:24px;height:330px;overflow:hidden;background:#fff;box-shadow:0 6px 20px rgba(0,0,0,.16);position:relative}
.hx-mini>div{transform:scale(.62);transform-origin:0 0;width:161%}
.hx-qr svg{width:100%;height:100%;display:block}
.hx-uses{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:20px}
.hx-use{text-align:center}.hx-use b{display:block;font-size:15px;color:#0b3d73;margin-top:8px}.hx-use span{display:block;font-size:13px;color:#667;line-height:1.5}
.hx-scene{height:150px;display:flex;align-items:center;justify-content:center;background:#eef3f9;border-radius:14px;overflow:hidden}
/* 전도 물티슈 */
.mk-tis{width:150px;height:96px;border-radius:22px;background:linear-gradient(160deg,#fff,#e9eef5);box-shadow:0 4px 10px rgba(0,0,0,.15),inset 0 0 0 1px #d4dbe6;position:relative;display:flex;align-items:center;justify-content:center}
.mk-tis:before{content:"";position:absolute;left:12px;right:12px;top:7px;height:6px;border-radius:3px;background:repeating-linear-gradient(90deg,#cdd6e2 0 4px,transparent 4px 7px)}
.mk-tis .lb{width:118px;height:62px;border-radius:12px;background:#1f5fa8;color:#fff;display:flex;align-items:center;gap:6px;padding:6px;box-sizing:border-box;text-align:left}
.mk-tis .lb i{font-style:normal;font-size:10px;line-height:1.3;font-weight:700}.mk-tis .lb i small{display:block;font-size:8px;opacity:.85;font-weight:400}
.mk-tis .hx-qr{width:46px;height:46px;flex:none;background:#fff;border-radius:4px;padding:2px;box-sizing:border-box}
/* 초대 카드 */
.mk-card{width:150px;height:84px;background:#fff;border-left:6px solid #a3283a;border-radius:6px;box-shadow:0 4px 10px rgba(0,0,0,.15);display:flex;align-items:center;gap:7px;padding:7px;box-sizing:border-box;text-align:left;transform:rotate(-4deg)}
.mk-card .hx-qr{width:62px;height:62px;flex:none}.mk-card i{font-style:normal;font-size:9px;color:#a3283a;font-weight:700;line-height:1.35}.mk-card i b{display:block;font-size:12px;color:#111}
/* 전단지 */
.mk-fly{width:96px;height:132px;background:#fff;box-shadow:0 4px 10px rgba(0,0,0,.15);border-radius:3px;overflow:hidden;position:relative;text-align:left}
.mk-fly .hd{background:#0b6e4f;color:#fff;font-size:9px;font-weight:800;padding:8px 6px;line-height:1.3}
.mk-fly .ln{height:4px;background:#dfe5ec;margin:6px 6px 0;border-radius:2px}.mk-fly .ln.s{width:55%}
.mk-fly .hx-qr{position:absolute;right:6px;bottom:6px;width:36px;height:36px}
/* 현수막 */
.mk-ban{width:176px;height:64px;background:#6b3fa0;color:#fff;border-radius:3px;box-shadow:0 4px 10px rgba(0,0,0,.18);display:flex;align-items:center;justify-content:space-between;padding:0 8px 0 14px;box-sizing:border-box;position:relative;text-align:left}
.mk-ban:before,.mk-ban:after{content:"";position:absolute;top:5px;width:5px;height:5px;border-radius:50%;background:#fff;opacity:.8}.mk-ban:before{left:4px}.mk-ban:after{right:4px}
.mk-ban i{font-style:normal;font-size:11px;font-weight:800;line-height:1.3}.mk-ban i small{display:block;font-size:8px;font-weight:400;opacity:.85}
.mk-ban .hx-qr{width:46px;height:46px;background:#fff;padding:2px;box-sizing:border-box;border-radius:3px}
.hx-steps{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px;font-size:14.5px}
.hx-steps span{background:#fff;border:1px solid #dce6f2;border-radius:999px;padding:7px 12px}
@media(max-width:900px){.hx-top{grid-template-columns:1fr;justify-items:center;text-align:center}.hx-arrow{transform:rotate(90deg)}.hx-mini{width:280px}.hx-uses{grid-template-columns:repeat(2,1fr)}}
.cb-wrap{max-width:1100px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.cb-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.cb-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.cb-cols{display:grid;grid-template-columns:minmax(300px,430px) 1fr;gap:22px;align-items:start}
.cb-lab{display:block;font-size:13.5px;font-weight:700;color:#0b3d73;margin:14px 0 5px}
.cb-lab small{font-weight:400;color:#778}
.cb-form input[type=text],.cb-form textarea{width:100%;box-sizing:border-box;border:1px solid #bcd3f0;border-radius:10px;padding:10px 12px;font-size:16px;font-family:inherit;background:#fff;line-height:1.5}
.cb-form textarea{resize:vertical}
.cb-chips{display:flex;flex-wrap:wrap;gap:6px}
.cb-chips button{border:1px solid #bcd3f0;background:#fff;border-radius:999px;padding:8px 13px;font-size:15px;cursor:pointer;font-family:inherit}
.cb-chips button[aria-pressed=true]{background:#0b3d73;color:#fff;border-color:#0b3d73}
.cb-pal{display:flex;gap:8px;flex-wrap:wrap}.cb-pal button{width:36px;height:36px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 0 1px #bcd3f0;cursor:pointer;padding:0}
.cb-pal button[aria-pressed=true]{box-shadow:0 0 0 3px #0073e6}
.cb-more{margin:14px 0 0;border:1px solid #dce6f2;border-radius:12px;padding:4px 12px 12px;background:#fafcff}
.cb-more summary{cursor:pointer;font-weight:700;color:#0b3d73;padding:8px 0}
.cb-err{color:#a11;font-size:13px;margin:4px 0 0;display:none}
.cb-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
.cb-side{position:sticky;top:10px;display:grid;grid-template-columns:minmax(0,1fr) 270px;gap:16px;align-items:start}
.cb-phone{border:10px solid #222;border-radius:28px;overflow:hidden;background:#fff;height:620px;overflow-y:auto;box-shadow:0 6px 24px rgba(0,0,0,.18)}
.cb-phone .cv-head h1{font-size:24px}
.cb-panel{background:#fff;border:1px solid #dce6f2;border-radius:14px;padding:12px;text-align:center}
.cb-panel svg{width:100%;height:auto;display:block}
.cb-panel .r-btn,.cb-panel .r-mini{width:100%;margin:4px 0}
.cb-wait{background:#f3f7ff;border-radius:10px;padding:14px 10px;font-size:14px;line-height:1.7;color:#345}
.cb-url{font-weight:800;font-size:15px;word-break:break-all;margin:6px 0;color:#0b3d73}
.cb-msg{font-size:13.5px;line-height:1.6;border-radius:8px;padding:8px;margin:8px 0;text-align:left;display:none}
.cb-msg.ok{display:block;background:#e8f6ee;color:#1f7a3a}.cb-msg.bad{display:block;background:#fdecec;color:#a11}
.cb-key{background:#fff8e6;border:1px solid #f0d58c;border-radius:12px;padding:10px 12px;text-align:left;font-size:13.5px;line-height:1.7;margin-top:10px}
.cb-key b{color:#7a5200}.cb-key code{display:block;word-break:break-all;font-size:11.5px;background:#fff;border:1px dashed #e0c070;border-radius:6px;padding:6px;margin:6px 0;color:#555}
.cb-mine{background:#f3f7ff;border:1px solid #cfe0f7;border-radius:12px;padding:10px 14px;margin:10px 0;font-size:14.5px;display:none}
.cb-mine button{margin:4px 6px 0 0}
.cb-tip{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:12px 0}
.cb-tip div{background:#f7f9fc;border:1px solid #e1e8f2;border-radius:12px;padding:12px 14px;font-size:14.5px;line-height:1.7}
.cb-tip b{display:block;color:#0b3d73;margin-bottom:2px}
#cbPrint{display:none}
.kc{--cv:#1f5fa8;width:90mm;height:50mm;border:.2mm dashed #aaa;border-left:3mm solid var(--cv);box-sizing:border-box;display:flex;align-items:center;gap:3mm;padding:3mm 4mm 3mm 2.5mm;overflow:hidden;background:#fff;color:#1d1d1d;-webkit-print-color-adjust:exact;print-color-adjust:exact;font-family:system-ui,-apple-system,"Noto Sans KR",sans-serif;text-align:left}
.kc-q{width:40mm;height:40mm;flex:none}.kc-q svg{width:100%;height:100%;display:block}
.kc-t{display:flex;flex-direction:column;gap:1.4mm;min-width:0;word-break:keep-all;overflow-wrap:anywhere}
.kc-t small{font-size:7.5pt;color:var(--cv);font-weight:700}.kc-t b{font-size:12pt;line-height:1.25;color:#111}
.kc-t span{font-size:7.5pt;line-height:1.4;color:#333}.kc-t i{font-style:normal;font-size:7pt;color:#666}
.kc-sheet{width:210mm;height:296mm;padding:23.5mm 15mm;box-sizing:border-box;display:grid;grid-template-columns:90mm 90mm;grid-auto-rows:50mm}
.kp{--cv:#1f5fa8;width:210mm;height:296mm;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;text-align:center;background:#fff;color:#1d1d1d;-webkit-print-color-adjust:exact;print-color-adjust:exact;font-family:system-ui,-apple-system,"Noto Sans KR",sans-serif;word-break:keep-all}
.kp-h{background:var(--cv);color:#fff;width:100%;padding:18mm 18mm 13mm;box-sizing:border-box}.kp-h small{display:block;font-size:15pt;opacity:.92}
.kp-h b{font-size:32pt;line-height:1.25;display:block;margin-top:2mm}.kp-h p{font-size:14pt;white-space:pre-line;margin:5mm 0 0}
.kp-q{width:105mm;height:105mm;margin:14mm 0 5mm}.kp-q svg{width:100%;height:100%}.kp-s{font-size:18pt;font-weight:800;color:var(--cv)}
.kp-t{font-size:13pt;line-height:1.7;margin-top:8mm;white-space:pre-line;color:#333}
@media(max-width:980px){.cb-side{grid-template-columns:1fr;position:static}.cb-phone{height:540px}}
@media(max-width:860px){.cb-cols{grid-template-columns:1fr}}
@media print{
  html,body{background:#fff!important;margin:0!important;padding:0!important}
  body>*:not(#cbPrint){display:none!important}
  #cbPrint{display:block!important}
  @page{size:A4 portrait;margin:0}
}
""" + VIEW_CSS

JS_B = r"""
(function(){
  var KEY='crs_church_v1',MINE='crs_church_mine',C=window.CH;
  var F=['n','t','a','m','vr','vt','et','ew','eb','p','ch','u','ul'];
  var S=null,mode={slug:'',token:''},timer=null,saved='';
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function fresh(){var x=JSON.parse(JSON.stringify(C.SAMPLE));x.n='';x.a='';x.p='';x.et='';x.ew='';x.eb='';var se=pickSeason();applySeason(x,se);return x;}
  function pickSeason(){var d=new Date(),m=d.getMonth()+1,day=d.getDate(),k='invite';
    if(m===12&&day<=26)k='xmas';else if((m===12&&day>26)||(m===1&&day<=15))k='newyear';else if((m===2&&day>=10)||m===3||(m===4&&day<=10))k='easter';else if(m>=6&&m<=8)k='kids';else if(m===10||m===11)k='thanks';
    return C.SEASONS.filter(function(s){return s.k===k;})[0];}
  function applySeason(x,se){x.s=se.k;x.k=se.kick;x.m=se.msg;x.vr=se.vr;x.vt=se.vt;}
  try{S=JSON.parse(localStorage.getItem(KEY)||'null');}catch(e){}
  if(!S||typeof S!=='object')S=fresh();
  function store(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
  function mine(){try{return JSON.parse(localStorage.getItem(MINE)||'[]')||[];}catch(e){return [];}}
  function remember(slug,token,name){var a=mine().filter(function(x){return x.slug!==slug;});a.unshift({slug:slug,token:token,n:name});try{localStorage.setItem(MINE,JSON.stringify(a.slice(0,10)));}catch(e){}}
  function forget(slug){try{localStorage.setItem(MINE,JSON.stringify(mine().filter(function(x){return x.slug!==slug;})));}catch(e){}}
  function data(){var d={o:S.o|0};if(S.s)d.s=S.s;if(S.k)d.k=String(S.k).trim();F.forEach(function(k){var v=String(S[k]||'').trim();if(v)d[k]=v;});return d;}
  function pageUrl(slug){return location.origin+'/c/'+slug;}
  function editUrl(){return location.origin+'/c/#e='+mode.slug+'.'+mode.token;}
  function mk(text,lv){try{var q=qrcode(0,lv);q.addData(text);q.make();return q;}catch(e){return null;}}
  function qrOf(text){var q=mk(text,'M');if(!q)return null;var n=q.getModuleCount(),p='';
    for(var r=0;r<n;r++){for(var c=0;c<n;c++){if(q.isDark(r,c)){var s=c;while(c+1<n&&q.isDark(r,c+1))c++;p+='M'+s+' '+r+'h'+(c-s+1)+'v1h-'+(c-s+1)+'z';}}}
    return {q:q,n:n,svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 '+(n+4)+' '+(n+4)+'" shape-rendering="crispEdges" role="img" aria-label="QR"><rect x="-2" y="-2" width="'+(n+4)+'" height="'+(n+4)+'" fill="#fff"/><path d="'+p+'" fill="#000"/></svg>'};}
  function checkLinks(){
    var okCh=!S.ch||!!C.kakaoUrl(S.ch),okU=!S.u||!!C.safeUrl(S.u);
    $('errCh').style.display=okCh?'none':'block';$('errU').style.display=okU?'none':'block';
    return okCh&&okU;
  }
  function refresh(){
    F.forEach(function(k){S[k]=$('f_'+k).value;});S.k=$('f_k').value;store();
    C.render(data(),$('cbView'),{preview:true});checkLinks();
    $('cbSave').disabled=!String(S.n||'').trim();
    if(mode.slug)$('cbSave').textContent=(JSON.stringify(data())===saved)?'✓ 저장된 상태예요':'💾 고친 내용 저장';
  }
  function later(){clearTimeout(timer);timer=setTimeout(refresh,200);}
  function fill(){F.forEach(function(k){$('f_'+k).value=S[k]||'';});$('f_k').value=S.k||'';setPal();setChips();refresh();}
  function setPal(){[].forEach.call($('cbPal').children,function(b,i){b.setAttribute('aria-pressed',String(i===(S.o|0)));});}
  function setChips(){[].forEach.call($('cbSeason').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.k===S.s));});}
  C.SEASONS.forEach(function(se){var b=document.createElement('button');b.type='button';b.textContent=se.name;b.dataset.k=se.k;
    b.onclick=function(){applySeason(S,se);fill();track('church_season',{k:se.k});};$('cbSeason').appendChild(b);});
  C.COLORS.forEach(function(c,i){var b=document.createElement('button');b.type='button';b.style.background=c;b.setAttribute('aria-label','색 '+(i+1));b.onclick=function(){S.o=i;setPal();refresh();};$('cbPal').appendChild(b);});
  F.concat(['k']).forEach(function(k){$('f_'+k).addEventListener('input',later);});
  function msg(t,ok){var m=$('cbMsg');m.className='cb-msg '+(ok?'ok':'bad');m.textContent=t;}
  function errText(e){
    if(e&&(e.code==='PGRST202'||e.status===404))return '저장 기능을 준비하고 있어요. 지금은 미리보기만 할 수 있어요.';
    var m=(e&&e.message)||'';
    if(m.indexOf('busy')>=0)return '지금 새 페이지가 많이 만들어지고 있어요. 한 시간쯤 뒤에 다시 눌러 주세요.';
    if(m.indexOf('too_long')>=0)return '글이 너무 길어요. 인사말이나 행사 설명을 조금 줄여 주세요.';
    if(m.indexOf('name_required')>=0)return '교회 이름을 적어 주세요.';
    return '저장하지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요.';
  }
  function showResult(fresh){
    var url=pageUrl(mode.slug),q=qrOf(url);
    $('cbWait').style.display='none';$('cbDone').style.display='block';
    $('cbUrl').textContent=url.replace(/^https?:\/\//,'');$('cbQr').innerHTML=q?q.svg:'';
    $('cbKey').style.display='block';$('cbKeyUrl').textContent=editUrl();
    $('cbKeyFresh').style.display=fresh?'block':'none';
    $('cbDel').style.display='inline-block';
    $('cbSave').textContent='✓ 저장된 상태예요';
  }
  $('cbSave').onclick=function(){
    if(!checkLinks()){msg('링크 주소를 확인해 주세요.',false);return;}
    var d=data(),b=this;b.disabled=true;b.textContent='저장하는 중…';
    var p=mode.slug?C.rpc('crossero_church_update',{p_slug:mode.slug,p_token:mode.token,p_data:d}).then(function(ok){if(!ok)throw new Error('token');return false;})
                   :C.rpc('crossero_church_create',{p_data:d}).then(function(r){mode.slug=r.slug;mode.token=r.token;return true;});
    p.then(function(isNew){saved=JSON.stringify(d);remember(mode.slug,mode.token,d.n);showResult(isNew);
        msg(isNew?'✓ 저장했어요. 아래 고치기 링크를 꼭 보관해 주세요.':'✓ 고친 내용을 저장했어요. 이미 인쇄한 QR에도 바로 반영돼요.',true);
        track(isNew?'church_create':'church_update',{s:d.s||''});b.disabled=false;refresh();})
     .catch(function(e){b.disabled=false;b.textContent=mode.slug?'💾 고친 내용 저장':'💾 저장하고 고정 주소 받기';
        msg(e&&e.message==='token'?'고치기 링크가 맞지 않아요. 처음 받은 고치기 링크로 다시 열어 주세요.':errText(e),false);});
  };
  function copy(text,btn,label){var ok=function(){btn.textContent='✓ 복사했어요';setTimeout(function(){btn.textContent=label;},1600);};
    if(navigator.clipboard)navigator.clipboard.writeText(text).then(ok,function(){prompt('아래 주소를 복사하세요',text);});else prompt('아래 주소를 복사하세요',text);}
  $('cbCopy').onclick=function(){copy(pageUrl(mode.slug),this,'🔗 주소 복사');track('church_copy');};
  $('cbOpen').onclick=function(){window.open(pageUrl(mode.slug),'_blank','noopener');};
  $('cbKeyCopy').onclick=function(){copy(editUrl(),this,'고치기 링크 복사');};
  $('cbKeyShare').onclick=function(){var t=(S.n||'교회')+' 초대 페이지 고치기 링크 (교회 담당자만 보관하세요)\n'+editUrl();
    if(navigator.share)navigator.share({text:t}).catch(function(){});else copy(editUrl(),$('cbKeyCopy'),'고치기 링크 복사');track('church_key_share');};
  $('cbPng').onclick=function(){var q=qrOf(pageUrl(mode.slug));if(!q)return;var n=q.n,m=4,sz=1200,cell=Math.floor(sz/(n+m*2)),cv=document.createElement('canvas');
    cv.width=cv.height=cell*(n+m*2);var g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.fillStyle='#000';
    for(var r=0;r<n;r++)for(var c=0;c<n;c++)if(q.q.isDark(r,c))g.fillRect((c+m)*cell,(r+m)*cell,cell,cell);
    var a=document.createElement('a');a.href=cv.toDataURL('image/png');a.download='church-qr-'+mode.slug+'.png';document.body.appendChild(a);a.click();a.remove();track('church_png');};
  function doPrint(kind){
    var url=pageUrl(mode.slug),q=qrOf(url);if(!q)return;var d=data(),col=C.color(d),box=$('cbPrint');
    if(!box){box=document.createElement('div');box.id='cbPrint';document.body.appendChild(box);}
    var t=C.lines(d.t);
    if(kind==='cards'){var one='<div class="kc" style="--cv:'+col+'"><div class="kc-q">'+q.svg+'</div><div class="kc-t">'+(d.k?'<small>'+esc(d.k)+'</small>':'')+'<b>'+esc(d.n||'')+'</b>'+(t[0]?'<span>'+esc(t[0])+'</span>':'')+'<i>QR을 찍으면 예배 시간과 오시는 길이 나와요</i></div></div>',h='';
      for(var i=0;i<10;i++)h+=one;box.innerHTML='<div class="kc-sheet">'+h+'</div>';}
    else box.innerHTML='<div class="kp" style="--cv:'+col+'"><div class="kp-h">'+(d.k?'<small>'+esc(d.k)+'</small>':'')+'<b>'+esc(d.n||'')+'</b>'+(d.m?'<p>'+esc(d.m)+'</p>':'')+'</div><div class="kp-q">'+q.svg+'</div><div class="kp-s">휴대폰 카메라로 QR을 찍어 보세요</div>'+(t.length?'<div class="kp-t">'+esc(t.slice(0,4).join('\n'))+'</div>':'')+'</div>';
    track('church_print',{kind:kind});window.print();
  }
  $('cbCards').onclick=function(){doPrint('cards');};
  $('cbPoster').onclick=function(){doPrint('poster');};
  $('cbNew').onclick=function(){if(!confirm('새 교회 페이지를 처음부터 만들까요? (지금 페이지는 그대로 남아요)'))return;mode={slug:'',token:''};saved='';S=fresh();
    $('cbDone').style.display='none';$('cbWait').style.display='block';$('cbKey').style.display='none';$('cbDel').style.display='none';$('cbMsg').className='cb-msg';
    $('cbSave').textContent='💾 저장하고 고정 주소 받기';fill();};
  $('cbDel').onclick=function(){if(!mode.slug||!confirm('이 교회 페이지를 지울까요? 지우면 되돌릴 수 없고, 이미 나눠 준 QR을 찍으면 "찾을 수 없어요"가 나와요.'))return;
    C.rpc('crossero_church_delete',{p_slug:mode.slug,p_token:mode.token}).then(function(ok){if(!ok)throw new Error('token');forget(mode.slug);msg('페이지를 지웠어요.',true);
      mode={slug:'',token:''};saved='';$('cbDone').style.display='none';$('cbWait').style.display='block';$('cbKey').style.display='none';$('cbDel').style.display='none';$('cbSave').textContent='💾 저장하고 고정 주소 받기';showMine();})
     .catch(function(e){msg(errText(e),false);});};
  function openEdit(slug,token){
    msg('불러오는 중…',true);
    C.rpc('crossero_church_owner_get',{p_slug:slug,p_token:token}).then(function(r){
      if(!r||!r.data){msg('이 고치기 링크로는 페이지를 찾을 수 없어요. 링크가 잘렸는지 확인해 주세요.',false);return;}
      mode={slug:slug,token:token};S=r.data;saved=JSON.stringify(r.data);remember(slug,token,r.data.n);fill();showResult(false);
      msg('✓ 불러왔어요. 고친 뒤 저장하면 인쇄한 QR에도 바로 반영돼요. 지금까지 '+(r.views|0)+'번 열렸어요.'+(r.hidden?' (지금은 운영자가 숨긴 상태예요)':''),true);
      track('church_edit_open');
    }).catch(function(e){msg(errText(e),false);});
  }
  function showMine(){var a=mine(),box=$('cbMine');if(!a.length||mode.slug){box.style.display='none';return;}
    box.style.display='block';box.innerHTML='<b>이 휴대폰에서 만든 페이지</b><br>';
    a.forEach(function(x){var b=document.createElement('button');b.type='button';b.className='r-mini';b.textContent='✏️ '+(x.n||x.slug)+' 고치기';b.onclick=function(){openEdit(x.slug,x.token);box.style.display='none';};box.appendChild(b);});}
  (function(){var q=qrOf(location.origin+'/c/sample');if(q)[].forEach.call(document.querySelectorAll('[data-qr=sample]'),function(e){e.innerHTML=q.svg;});
    C.render(C.SAMPLE,$('hxPhone'),{preview:true});})();
  var m=/^#e=([a-z0-9]{6})\.([a-f0-9]{64})$/.exec(location.hash);
  if(m){history.replaceState(null,'',location.pathname);openEdit(m[1],m[2]);}
  fill();showMine();
})();
"""


def page():
    title = "교회 초대 QR 페이지 만들기 - 인쇄한 뒤에도 고칠 수 있는 교회 QR | 십자가로세로"
    desc = ("전도지·초대 카드·전도 물티슈·주보에 넣는 교회 초대 QR을 무료로 만드세요. 교회 이름과 예배 시간만 바꾸면 "
            "예배 안내·오시는 길·행사·문의가 담긴 휴대폰 페이지와 QR이 생기고, 인쇄한 뒤에도 같은 QR로 내용을 고칠 수 있어요.")
    faq = [("어떻게 만드나요?", "절기를 고르고 교회 이름, 예배 시간, 주소, 문의 전화만 바꾸면 됩니다. 오른쪽 휴대폰 화면이 바로 바뀌고, ‘저장하고 고정 주소 받기’를 누르면 crossero.com/c/ 뒤에 여섯 글자가 붙은 교회 주소와 QR이 생겨요."),
           ("인쇄한 뒤에 시간이나 행사가 바뀌면요?", "QR은 그대로 두고 내용만 고치면 됩니다. 저장할 때 받은 ‘고치기 링크’로 열어 고치고 저장하면, 이미 나눠 준 전도지·물티슈의 QR을 찍어도 고친 내용이 보여요."),
           ("고치기 링크는 어떻게 보관하나요?", "저장하면 고치기 링크가 한 번 보입니다. ‘카톡으로 보내 두기’를 눌러 카톡 ‘나와의 채팅’이나 교회 담당자 단톡방에 보관하세요. 이 링크가 있으면 누구나 고칠 수 있으니 담당자끼리만 나누세요. 잃어버리면 다시 찾을 수 없어요."),
           ("가입해야 하나요?", "아니요. 아이디나 비밀번호 없이 고치기 링크 하나로 관리합니다. 만든 휴대폰에서는 이 화면 위쪽에 ‘이 휴대폰에서 만든 페이지’가 보여요."),
           ("어떤 정보를 넣으면 되나요?", "교회가 바깥에 알리고 싶은 것만 넣으세요. 교회 이름, 예배 시간, 주소, 교회 대표 전화, 카카오톡 채널 정도면 충분합니다. 교인 명단이나 개인 전화번호는 넣지 마세요. QR을 받은 사람은 누구나 볼 수 있어요."),
           ("전도 물티슈나 현수막 업체에 QR을 보내려면요?", "저장한 뒤 ‘QR 그림 저장(PNG)’을 누르면 큰 QR 그림이 내려받아집니다. 그 파일을 업체에 보내거나 미리캔버스·캔바에 올려 쓰세요."),
           ("몇 번 열렸는지 알 수 있나요?", "고치기 링크로 열면 지금까지 몇 번 열렸는지 보여 드려요. 전도지를 나눈 뒤 얼마나 찍혔는지 가늠할 수 있어요.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "교회 초대 QR 페이지 만들기", "url": SITE + PATH,
                    "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ko",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/worksheet.png", extra_css=C_CSS)

    def fld(fid, lab, ph="", area=0, mx=120, im=""):
        inp = (f'<textarea id="f_{fid}" rows="{area}" placeholder="{ph}" maxlength="{mx}"></textarea>' if area
               else f'<input id="f_{fid}" type="text" placeholder="{ph}" autocomplete="off" maxlength="{mx}"{im}>')
        return f'<label class="cb-lab" for="f_{fid}">{lab}</label>' + inp

    body = f"""<main class="cb-wrap">
<section class="hx" aria-label="교회 초대 QR이란">
<div class="hx-top">
<div class="hx-say">
<h1>⛪ 우리 교회 초대 QR 만들기</h1>
<p>전도 물티슈·초대 카드·전단지·현수막에 <b>QR 하나</b>를 붙이세요. 찍으면 <b>예배 시간, 오시는 길, 행사, 문의</b>가 휴대폰에 열려요.<br><b>인쇄한 뒤에도 같은 QR로 내용을 고칠 수 있어요.</b> 가입 없이 무료.</p>
<a class="hx-go" href="#cbStart">지금 만들기 ↓</a>
</div>
<div class="hx-qrbox"><div class="hx-qr" data-qr="sample"></div><b>휴대폰으로 찍어 보세요</b><small>견본 교회 페이지가 열려요</small></div>
<div style="display:flex;align-items:center;gap:10px"><div class="hx-arrow">➜<small>찍으면</small></div><div class="hx-mini" style="flex:1"><div id="hxPhone"></div></div></div>
</div>
<div class="hx-uses">
<div class="hx-use"><div class="hx-scene"><div class="mk-tis"><div class="lb"><div class="hx-qr" data-qr="sample"></div><i>늘푸른교회<small>QR로 예배 안내</small></i></div></div></div><b>전도 물티슈 라벨</b><span>QR 그림을 저장해 업체에 보내요</span></div>
<div class="hx-use"><div class="hx-scene"><div class="mk-card"><div class="hx-qr" data-qr="sample"></div><i>Merry Christmas<b>늘푸른교회</b>찍으면 오시는 길</i></div></div><b>초대 카드</b><span>A4 한 장에 10장 바로 인쇄</span></div>
<div class="hx-use"><div class="hx-scene"><div class="mk-fly"><div class="hd">성탄 축하의 밤에<br>초대합니다</div><div class="ln"></div><div class="ln"></div><div class="ln s"></div><div class="ln s"></div><div class="hx-qr" data-qr="sample"></div></div></div><b>전단지·주보 한 칸</b><span>종이에 다 못 넣는 안내를 QR로</span></div>
<div class="hx-use"><div class="hx-scene"><div class="mk-ban"><i>늘푸른교회<small>성탄 축하의 밤 · 12월 24일</small></i><div class="hx-qr" data-qr="sample"></div></div></div><b>교회 앞 현수막·게시판</b><span>지나가는 분도 바로 확인</span></div>
</div>
<div class="hx-steps"><span>① 교회 이름·예배 시간 적기</span><span>② 저장하면 우리 교회 QR이 생김</span><span>③ 인쇄하거나 업체에 보내기</span><span>✏️ 시간이 바뀌면 내용만 고치기, QR은 그대로</span></div>
</section>
<div id="cbStart"></div>
<div class="cb-mine" id="cbMine"></div>
<div class="cb-cols">
<div class="cb-form">
<span class="cb-lab">① 절기 고르기 <small>인사말과 말씀이 바뀌어요</small></span>
<div class="cb-chips" id="cbSeason" role="group" aria-label="절기"></div>
<span class="cb-lab">② 우리 교회 정보 <small>견본을 바꿔 쓰세요</small></span>
{fld("n", "교회 이름 *", "예: 늘푸른교회", mx=40)}
{fld("t", "예배 시간 <small>줄마다 하나</small>", "주일예배 오전 11시", 3, 300)}
{fld("a", "주소 <small>지도 버튼이 자동으로 생겨요</small>", "예: ○○시 ○○구 ○○로 12", mx=100)}
{fld("p", "문의 전화 <small>교회 대표 번호</small>", "예: 02-000-0000", mx=20, im=' inputmode="tel"')}
{fld("m", "인사말", "", 3, 300)}
<details class="cb-more"><summary>행사 알리기 (선택)</summary>
{fld("et", "행사 이름", "예: 성탄 축하의 밤", mx=60)}
{fld("ew", "언제·어디서", "예: 12월 24일(목) 저녁 7시, 본당", mx=80)}
{fld("eb", "한두 줄 설명", "", 2, 300)}
</details>
<details class="cb-more"><summary>더 넣기 (선택): 말씀, 카톡 채널, 링크, 색</summary>
{fld("k", "맨 위 작은 글", "예: Merry Christmas", mx=40)}
{fld("vr", "말씀 출처", "예: 누가복음 2:11", mx=40)}
{fld("vt", "말씀 본문", "", 2, 300)}
{fld("ch", "카카오톡 채널 주소", "https://pf.kakao.com/...", mx=300, im=' inputmode="url"')}
<p class="cb-err" id="errCh">카카오톡 채널(pf.kakao.com)이나 오픈채팅(open.kakao.com) 주소만 넣을 수 있어요.</p>
{fld("u", "더 알아보기 링크 (유튜브·홈페이지)", "https://", mx=300, im=' inputmode="url"')}
<p class="cb-err" id="errU">https:// 로 시작하는 주소만 넣을 수 있어요.</p>
{fld("ul", "링크 버튼 이름", "예: 지난 설교 보기", mx=30)}
<span class="cb-lab">색</span><div class="cb-pal" id="cbPal" role="group" aria-label="색"></div>
</details>
<p class="cb-note">교회가 바깥에 알리고 싶은 정보만 넣으세요. 교인 이름이나 개인 전화번호는 넣지 마세요. QR을 받은 사람은 누구나 볼 수 있어요.</p>
</div>
<div class="cb-side">
<div><span class="cb-lab" style="margin-top:0">휴대폰에서 이렇게 보여요</span><div class="cb-phone"><div id="cbView"></div></div></div>
<div class="cb-panel">
<button class="r-btn main" type="button" id="cbSave">💾 저장하고 고정 주소 받기</button>
<div class="cb-msg" id="cbMsg" role="status"></div>
<div class="cb-wait" id="cbWait">저장하면 이 교회만의 <b>고정 주소</b>와 <b>QR</b>이 생겨요. 인쇄한 뒤에도 내용을 고칠 수 있어요.<br><a href="/c/sample" target="_blank" rel="noopener">견본 교회 페이지 보기 ↗</a></div>
<div id="cbDone" style="display:none">
<div class="cb-url" id="cbUrl"></div><div id="cbQr"></div>
<button class="r-btn main" type="button" id="cbCards">🪪 초대 카드 10장 인쇄</button>
<button class="r-btn sub" type="button" id="cbPoster">🪧 A4 포스터 인쇄</button>
<button class="r-mini" type="button" id="cbPng">⬇️ QR 그림 저장 (PNG, 업체·캔바용)</button>
<button class="r-mini" type="button" id="cbCopy">🔗 주소 복사</button>
<button class="r-mini" type="button" id="cbOpen">↗ 열어 보기</button>
<p class="cb-note" style="text-align:left">인쇄 창에서 <b>배경 그래픽 켜기</b>, 여백 <b>없음</b>, 배율 <b>100%</b>.</p>
</div>
<div class="cb-key" id="cbKey" style="display:none"><b>🔑 고치기 링크</b>
<div id="cbKeyFresh">지금 한 번만 보여요. 이 링크가 있어야 나중에 고칠 수 있어요. 교회 담당자끼리만 나누세요.</div>
<code id="cbKeyUrl"></code>
<button class="r-mini" type="button" id="cbKeyShare">💬 카톡으로 보내 두기</button>
<button class="r-mini" type="button" id="cbKeyCopy">고치기 링크 복사</button>
</div>
<button class="r-mini" type="button" id="cbNew" style="margin-top:10px">＋ 다른 교회 페이지 새로 만들기</button>
<button class="r-mini" type="button" id="cbDel" style="display:none;color:#a11">🗑 이 페이지 지우기</button>
</div>
</div>
</div>
<h2>어디에 붙이면 좋을까요</h2>
<div class="cb-tip">
<div><b>전도지·초대 카드</b>종이에 다 못 넣는 예배 시간, 오시는 길, 행사 안내를 QR 하나로 보여 줘요.</div>
<div><b>전도 물티슈·핫팩 라벨</b>QR 그림을 저장해 업체에 보내세요. 나눠 준 뒤 시간이 바뀌어도 QR은 그대로예요.</div>
<div><b>주일학교 부모 안내</b>아이 손에 들려 보내는 안내문에 넣으면 부모님이 집에서 찍어 봐요.</div>
<div><b>교회 앞 게시판·현수막</b>지나가는 분이 행사와 예배 시간을 바로 확인해요.</div>
</div>
<p class="r-p">절기 인쇄물은 <a href="/flyer/">교회 행사 전단지 만들기</a>, 말씀을 카드로 나누려면 <a href="/cards/make/">말씀카드 만들기</a>, 성탄부터 설까지 교회 자료를 한 번에 쓰려면 <a href="/church-pack/">교회 절기팩</a>을 함께 보세요.</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">QR 그리기: qrcode-generator (Kazuhiko Arase, MIT). 말씀: 개역한글.</p>
</main>
<script src="/c/qrcode.js"></script><script src="/c/church.js"></script>"""
    return "\n".join([h, body, br.tail(JS_B)])


VIEW_JS = r"""
(function(){
  var root=document.getElementById('cv'),m=/^\/c\/([a-z0-9]{6})\/?$/.exec(location.pathname),q=/[?&]id=([a-z0-9]{6})/.exec(location.search);
  var slug=(m&&m[1])||(q&&q[1])||'';
  function show(d){CH.render(d,root);document.title=(d.n||'교회')+' 초대';var t=document.querySelector('meta[name=theme-color]');if(t)t.content=CH.color(d);}
  function fail(t){root.innerHTML='<div class="cv-none"><h1>'+t+'</h1><p>주소를 다시 확인해 주세요. 교회 초대 페이지는 <a href="/c/">여기</a>에서 만들 수 있어요.</p></div>';}
  if(slug==='sample'){show(CH.SAMPLE);return;}
  if(!slug){fail('페이지 주소가 없어요');return;}
  CH.rpc('crossero_church_get',{p_slug:slug}).then(function(d){if(d&&d.n)show(d);else fail('페이지를 찾을 수 없어요');})
    .catch(function(){fail('지금은 페이지를 열 수 없어요');});
})();
"""


def viewer():
    css = VIEW_CSS + """
html,body{margin:0;background:#eef2f6}
.cv-none{max-width:520px;margin:60px auto;padding:24px;background:#fff;border-radius:14px;font-family:system-ui,-apple-system,"Noto Sans KR",sans-serif;text-align:center;line-height:1.7}
.cv-none h1{font-size:20px}
.cv-load{text-align:center;color:#888;padding:80px 0;font-family:system-ui,sans-serif}
@media(min-width:600px){.cv{margin:24px auto;border-radius:16px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,.08)}}
"""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#1f5fa8">
<title>교회 초대</title>
<link rel="icon" href="/favicon.ico">
<style>{css}</style>
</head>
<body>
<div id="cv"><div class="cv-load">불러오는 중…</div></div>
<script src="/c/church.js"></script>
<script>{VIEW_JS}</script>
</body>
</html>
"""


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    block = f"<!-- CHURCHPAGE-START -->\n<url><loc>{SITE}{PATH}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n<!-- CHURCHPAGE-END -->\n"
    s = re.sub(r"<!-- CHURCHPAGE-START -->.*?<!-- CHURCHPAGE-END -->\n", "", s, flags=re.S)
    s = s.replace("</urlset>", block + "</urlset>", 1)
    open(p, "w", encoding="utf-8").write(s)


def main():
    seasons = seasons_json()
    js = CHURCH_JS.replace("__SEASONS__", json.dumps(seasons, ensure_ascii=False)).replace("__SAMPLE__", json.dumps(sample(seasons), ensure_ascii=False))
    os.makedirs(os.path.join(ROOT, "c", "view"), exist_ok=True)
    open(os.path.join(ROOT, "c", "church.js"), "w", encoding="utf-8").write(js)
    open(os.path.join(ROOT, "c", "index.html"), "w", encoding="utf-8").write(page())
    open(os.path.join(ROOT, "c", "view", "index.html"), "w", encoding="utf-8").write(viewer())
    update_sitemap()
    print("c/index.html, c/view/index.html, c/church.js 작성")


if __name__ == "__main__":
    main()
