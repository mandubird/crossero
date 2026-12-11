# -*- coding: utf-8 -*-
"""단기선교 QR 안내 카드 만들기 (/mission/) + QR로 열리는 안내 페이지 (/mission/v/). 실행: python3 build_mission.py && python3 site_chrome.py
선교사님·단기선교팀이 팀 소개, 전하고 싶은 말, 성경 말씀, 일정, 링크를 현지어로 적으면
명함 크기 QR 카드 10장(A4) 또는 큰 안내판(A4)으로 인쇄하고, QR을 찍은 현지인은 휴대폰으로 안내 페이지를 본다.
서버 없이 동작: 입력 내용을 압축해 주소의 # 뒤에 넣는다(mission/view.js). # 뒤는 서버로 전송되지 않고 저장되지도 않는다.
그래서 내용을 고치면 QR도 새로 뽑아야 한다. 글이 길면 QR이 촘촘해진다(화면에 표시).
QR 그리기: mission/qrcode.js (qrcode-generator 1.4.4, Kazuhiko Arase, MIT 라이선스, npm에서 그대로 복사).
보기 화면(/mission/v/)은 검색 제외(noindex), 사이트 메뉴 없음, '보안 모드'면 팀 이름·연락처·crossero 표시를 주소에 넣지 않는다.
언어별 제목·안내 문구·예시 문장은 view.js 의 L. 언어를 더하려면 L 에 한 줄."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT
import build_reading as br

PATH = "/mission/"

VIEW_CSS = """
.mv{--mv:#0b6e4f;max-width:560px;margin:0 auto;background:#fff;color:#1d1d1d;font-family:system-ui,-apple-system,"Segoe UI","Noto Sans","Noto Sans Thai","Noto Sans KR",sans-serif;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere;text-align:left}
.mv-head{background:var(--mv);color:#fff;padding:34px 22px 26px}
.mv-head h1{font-size:26px;line-height:1.35;margin:0;color:#fff;white-space:pre-line}
.mv-team{margin:8px 0 0;opacity:.92;font-weight:700}
.mv-body{padding:4px 20px 18px}
.mv-sec h2{font-size:15px;color:var(--mv);margin:22px 0 8px;border-bottom:2px solid var(--mv);display:inline-block;padding-bottom:2px}
.mv-p{white-space:pre-line;margin:0;font-size:17px}
.mv-verse{margin:10px 0;padding:12px 14px;background:#f4f6f8;border-left:4px solid var(--mv);border-radius:6px}
.mv-verse p{margin:0;font-size:17px;white-space:pre-line}.mv-verse cite{display:block;font-style:normal;color:#555;font-size:14px;margin-top:4px}
.mv-lines{margin:0;padding-left:20px;font-size:16.5px}.mv-lines li{margin:3px 0}
.mv-links{list-style:none;margin:0;padding:0}.mv-links li{margin:10px 0}
.mv-links a{display:inline-block;background:var(--mv);color:#fff;text-decoration:none;padding:10px 16px;border-radius:10px;font-weight:700}
.mv-links small{display:block;color:#777;font-size:12px;margin-top:3px}
.mv-foot{text-align:center;color:#999;font-size:12px;padding:16px 0 24px}.mv-foot a{color:#999}
"""

M_CSS = """
.ms-wrap{max-width:1100px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.ms-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.ms-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.ms-cols{display:grid;grid-template-columns:minmax(300px,420px) 1fr;gap:22px;align-items:start}
.ms-lab{display:block;font-size:13px;font-weight:700;color:#0b3d73;margin:12px 0 5px}
.ms-form input[type=text],.ms-form input[type=url],.ms-form textarea,.ms-form select{width:100%;box-sizing:border-box;border:1px solid #bcd3f0;border-radius:10px;padding:9px 11px;font-size:16px;font-family:inherit;background:#fff;line-height:1.5}
.ms-form select{min-height:44px}.ms-form textarea{resize:vertical}
.ms-two{display:grid;grid-template-columns:1fr 1.6fr;gap:6px}.ms-two+.ms-two{margin-top:6px}
.ms-pal{display:flex;gap:8px;flex-wrap:wrap}.ms-pal button{width:38px;height:38px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 0 1px #bcd3f0;cursor:pointer;padding:0}
.ms-pal button[aria-pressed=true]{box-shadow:0 0 0 3px #0073e6}
.ms-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.ms-safe{background:#f3f7ff;border:1px solid #cfe0f7;border-radius:12px;padding:10px 14px;font-size:14.5px;line-height:1.7;margin:12px 0}
.ms-safe label{display:flex;gap:8px;align-items:flex-start;font-weight:700;color:#0b3d73}.ms-safe label input{margin-top:5px}
.ms-warn{background:#fff6f0;border:1px solid #f2cdb5;border-radius:12px;padding:10px 14px;font-size:14px;line-height:1.7;color:#8a3b00;margin:8px 0;display:none}
.ms-note{font-size:13.5px;color:#667;line-height:1.7;margin:6px 0}
.ms-side{position:sticky;top:10px;display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:16px;align-items:start}
.ms-phone{border:10px solid #222;border-radius:28px;overflow:hidden;background:#fff;height:600px;overflow-y:auto;box-shadow:0 6px 24px rgba(0,0,0,.18)}
.ms-phone .mv-head h1{font-size:22px}
.ms-qr{background:#fff;border:1px solid #dce6f2;border-radius:14px;padding:12px;text-align:center}
.ms-qr svg{width:100%;height:auto;display:block}
.ms-den{font-size:13px;line-height:1.6;border-radius:8px;padding:6px 8px;margin:8px 0;font-weight:700}
.ms-den.ok{background:#e8f6ee;color:#1f7a3a}.ms-den.mid{background:#fff7e0;color:#8a6100}.ms-den.bad{background:#fdecec;color:#a11}
.ms-qr .r-btn,.ms-qr .r-mini{width:100%;margin:4px 0}
.ms-cardpv{margin-top:10px;transform:scale(.72);transform-origin:0 0;height:calc(50mm*.72);width:calc(90mm*.72)}
.ms-tip{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:12px 0}
.ms-tip div{background:#f7f9fc;border:1px solid #e1e8f2;border-radius:12px;padding:12px 14px;font-size:14.5px;line-height:1.7}
.ms-tip b{display:block;color:#0b3d73;margin-bottom:2px}
#msPrint{display:none}
.mc{--mv:#0b6e4f;width:90mm;height:50mm;border:.2mm dashed #aaa;border-left:3mm solid var(--mv);box-sizing:border-box;display:flex;align-items:center;gap:3mm;padding:3mm 4mm 3mm 2.5mm;overflow:hidden;background:#fff;color:#1d1d1d;-webkit-print-color-adjust:exact;print-color-adjust:exact;font-family:system-ui,-apple-system,"Segoe UI","Noto Sans","Noto Sans KR",sans-serif;text-align:left}
.mc-q{width:42mm;height:42mm;flex:none}.mc-q svg{width:100%;height:100%;display:block}
.mc-t{display:flex;flex-direction:column;gap:1.6mm;min-width:0;word-break:keep-all;overflow-wrap:anywhere}
.mc-t b{font-size:10.5pt;line-height:1.3;color:var(--mv);display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.mc-t span{font-size:8.5pt;font-weight:800}.mc-t small{font-size:7pt;color:#555}
.mc-sheet{width:210mm;height:296mm;padding:23.5mm 15mm;box-sizing:border-box;display:grid;grid-template-columns:90mm 90mm;grid-auto-rows:50mm}
.mp{--mv:#0b6e4f;width:210mm;height:296mm;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;text-align:center;background:#fff;color:#1d1d1d;-webkit-print-color-adjust:exact;print-color-adjust:exact;font-family:system-ui,-apple-system,"Segoe UI","Noto Sans","Noto Sans KR",sans-serif;word-break:keep-all}
.mp-h{background:var(--mv);color:#fff;width:100%;padding:22mm 18mm 16mm;box-sizing:border-box}.mp-h b{font-size:28pt;line-height:1.3;display:block;white-space:pre-line}.mp-h small{display:block;font-size:14pt;margin-top:4mm;opacity:.92}
.mp-q{width:125mm;height:125mm;margin:18mm 0 8mm}.mp-q svg{width:100%;height:100%}.mp-s{font-size:22pt;font-weight:800;color:var(--mv)}
@media(max-width:980px){.ms-side{grid-template-columns:1fr;position:static}.ms-phone{height:520px}}
@media(max-width:860px){.ms-cols{grid-template-columns:1fr}}
@media print{
  html,body{background:#fff!important;margin:0!important;padding:0!important}
  body>*:not(#msPrint){display:none!important}
  #msPrint{display:block!important}
}
""" + VIEW_CSS

JS_M = r"""
(function(){
  var KEY='crs_mission_v1',L=MS.L,COL=MS.COLORS;
  var F=['h','n','a','m','v1r','v1t','v2r','v2t','s','k1n','k1u','k2n','k2u','c'];
  var BAD=['선교','교회','전도','목사','선교사','예배','mission','church','pastor','evangel','missionary','宣教','教会','传教','传福音','伝道'];
  var S={l:'en',o:0,x:false},cur='',curSvg='',tok=0,timer=null;
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  try{var o=JSON.parse(localStorage.getItem(KEY)||'null');if(o&&typeof o==='object')S=o;}catch(e){}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
  function t(k){return String(S[k]||'').trim();}
  function data(){
    var d={l:S.l,o:S.o|0};
    ['h','a','m','s'].forEach(function(k){if(t(k))d[k]=t(k);});
    if(!S.x){if(t('n'))d.n=t('n');if(t('c'))d.c=t('c');}else d.x=1;
    var v=[];[1,2].forEach(function(i){if(t('v'+i+'r')||t('v'+i+'t'))v.push([t('v'+i+'r'),t('v'+i+'t')]);});if(v.length)d.v=v;
    var k=[];[1,2].forEach(function(i){if(t('k'+i+'u'))k.push([t('k'+i+'n'),t('k'+i+'u')]);});if(k.length)d.k=k;
    return d;
  }
  function mk(text,lv){try{var q=qrcode(0,lv);q.addData(text);q.make();return q;}catch(e){return null;}}
  function qrSvg(text){
    // 오류 복원 M(15%)을 먼저 쓰고, 촘촘해지면 L(7%)이 더 작을 때 L로 바꾼다
    var q=mk(text,'M'),l;
    if(!q||q.getModuleCount()>65){l=mk(text,'L');if(l&&(!q||l.getModuleCount()<q.getModuleCount()))q=l;}
    if(!q)return null;
    var n=q.getModuleCount(),p='';
    for(var r=0;r<n;r++){for(var c=0;c<n;c++){if(q.isDark(r,c)){var s=c;while(c+1<n&&q.isDark(r,c+1))c++;p+='M'+s+' '+r+'h'+(c-s+1)+'v1h-'+(c-s+1)+'z';}}}
    return {svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 '+(n+4)+' '+(n+4)+'" shape-rendering="crispEdges" role="img" aria-label="QR"><rect x="-2" y="-2" width="'+(n+4)+'" height="'+(n+4)+'" fill="#fff"/><path d="'+p+'" fill="#000"/></svg>',ver:(n-17)/4};
  }
  function cardHtml(d,svg){
    var T=L[d.l]||L.en;
    return '<div class="mc" style="--mv:'+COL[d.o]+'"><div class="mc-q">'+svg+'</div><div class="mc-t"><b>'+esc(d.h||T.hello)+'</b><span>'+esc(T.scan)+' →</span>'+(d.n?'<small>'+esc(d.n)+'</small>':'')+'</div></div>';
  }
  function warn(){
    var box=$('msWarn');if(!S.x){box.style.display='none';return;}
    var all=['h','a','m','s','v1t','v2t','k1n','k1u','k2n','k2u'].map(t).join(' ').toLowerCase(),hit=[];
    BAD.forEach(function(w){if(all.indexOf(w.toLowerCase())>=0&&hit.indexOf(w)<0)hit.push(w);});
    box.style.display=hit.length?'block':'none';
    box.innerHTML='⚠️ 보안 모드인데 <b>'+hit.map(esc).join(', ')+'</b> 같은 단어가 들어 있어요. 현지에서 문제가 될 수 있으면 빼 주세요. 무엇을 써도 되는지는 현지 선교사님께 먼저 물어보세요.';
  }
  function refresh(){
    F.forEach(function(k){S[k]=$('f_'+k).value;});
    save();
    var d=data(),my=++tok;
    MS.render(d,$('msView'));
    $('msTeamRow').style.opacity=S.x?.45:1;$('msContactRow').style.opacity=S.x?.45:1;
    warn();
    MS.pack(d).then(function(code){
      if(my!==tok)return;
      cur=location.origin+'/mission/v/#'+code;
      var q=qrSvg(cur),den=$('msDen');
      if(!q){curSvg='';$('msQr').innerHTML='';den.className='ms-den bad';den.textContent='글이 너무 길어 QR에 다 들어가지 않아요. 소개나 말씀을 줄여 주세요.';setBtns(false);return;}
      curSvg=q.svg;$('msQr').innerHTML=q.svg;setBtns(true);
      if(q.ver<=12){den.className='ms-den ok';den.textContent='✓ QR이 넉넉해요. 명함 크기 카드도 잘 찍혀요.';}
      else if(q.ver<=20){den.className='ms-den mid';den.textContent='QR이 조금 촘촘해요. 명함 카드도 되지만 큰 안내판이 더 잘 찍혀요.';}
      else{den.className='ms-den bad';den.textContent='QR이 많이 촘촘해요. 글을 줄이거나 큰 안내판으로 뽑아 주세요.';}
      $('msCardPv').innerHTML=cardHtml(d,q.svg);
    });
  }
  function later(){clearTimeout(timer);timer=setTimeout(refresh,250);}
  function setBtns(on){['msCopy','msOpen','msPrintCards','msPrintPoster'].forEach(function(i){$(i).disabled=!on;});}
  function setPal(){[].forEach.call($('msPal').children,function(b,i){b.setAttribute('aria-pressed',String(i===(S.o|0)));});}
  // 언어 목록, 색
  var sel=$('msLang');Object.keys(L).forEach(function(k){var o=document.createElement('option');o.value=k;o.textContent=L[k].name;sel.appendChild(o);});
  COL.forEach(function(c,i){var b=document.createElement('button');b.type='button';b.style.background=c;b.setAttribute('aria-label','색 '+(i+1));b.onclick=function(){S.o=i;setPal();refresh();};$('msPal').appendChild(b);});
  sel.value=L[S.l]?S.l:'en';S.l=sel.value;
  F.forEach(function(k){$('f_'+k).value=S[k]||'';$('f_'+k).addEventListener('input',later);});
  $('msSafe').checked=!!S.x;setPal();
  sel.onchange=function(){S.l=this.value;refresh();track('mission_lang',{lang:S.l});};
  $('msSafe').onchange=function(){S.x=this.checked;refresh();track('mission_safe',{on:S.x?1:0});};
  $('msSample').onclick=function(){
    var T=L[S.l]||L.en;
    if((t('h')||t('a'))&&!confirm('지금 쓴 인사와 소개를 예시 문장으로 바꿀까요?'))return;
    $('f_h').value=T.hello;$('f_a').value=T.intro;refresh();track('mission_sample',{lang:S.l});
  };
  $('msReset').onclick=function(){if(!confirm('쓴 내용을 모두 지울까요?'))return;F.forEach(function(k){$('f_'+k).value='';});refresh();};
  $('msCopy').onclick=function(){
    var ok=function(){var b=$('msCopy');b.textContent='✓ 복사했어요';setTimeout(function(){b.textContent='🔗 링크 복사';},1600);};
    if(navigator.clipboard)navigator.clipboard.writeText(cur).then(ok,function(){prompt('아래 주소를 복사하세요',cur);});else prompt('아래 주소를 복사하세요',cur);
    track('mission_copy',{lang:S.l,safe:S.x?1:0});
  };
  $('msOpen').onclick=function(){window.open(cur,'_blank','noopener');track('mission_open',{lang:S.l});};
  function doPrint(kind){
    if(!curSvg)return;
    var d=data(),T=L[d.l]||L.en,box=$('msPrint');
    if(!box){box=document.createElement('div');box.id='msPrint';document.body.appendChild(box);}
    if(kind==='cards'){var h='';for(var i=0;i<10;i++)h+=cardHtml(d,curSvg);box.innerHTML='<div class="mc-sheet">'+h+'</div>';}
    else box.innerHTML='<div class="mp" style="--mv:'+COL[d.o]+'"><div class="mp-h"><b>'+esc(d.h||T.hello)+'</b>'+(d.n?'<small>'+esc(d.n)+'</small>':'')+'</div><div class="mp-q">'+curSvg+'</div><div class="mp-s">'+esc(T.scan)+'</div></div>';
    $('msPage').textContent='@media print{@page{size:A4 portrait;margin:0}}';
    track('mission_print',{kind:kind,lang:d.l,safe:d.x?1:0});
    window.print();
  }
  $('msPrintCards').onclick=function(){doPrint('cards');};
  $('msPrintPoster').onclick=function(){doPrint('poster');};
  refresh();
})();
"""


def page():
    title = "단기선교 QR 안내 카드 만들기 - 현지어 팀 소개·말씀·일정을 QR 한 장에 | 십자가로세로"
    desc = ("선교사님과 단기선교팀을 위한 무료 QR 안내 카드. 팀 소개, 전하고 싶은 말, 성경 말씀, 일정을 현지어로 적으면 "
            "명함 크기 QR 카드 10장이나 큰 안내판으로 인쇄됩니다. 영어·일본어·중국어·태국어·베트남어·필리핀어·인도네시아어·몽골어·러시아어·스페인어.")
    faq = [("어떻게 만드나요?", "현지 언어를 고르고 인사, 팀 소개, 전하고 싶은 말, 성경 말씀, 일정을 적으면 오른쪽 휴대폰 화면과 QR이 바로 바뀝니다. ‘명함 카드 10장’이나 ‘큰 안내판’을 눌러 인쇄하거나 PDF로 저장하세요."),
           ("어떤 언어로 되나요?", "영어, 일본어, 중국어(간체), 스페인어, 베트남어, 태국어, 인도네시아어, 필리핀어, 몽골어, 러시아어, 한국어. 고른 언어에 맞춰 ‘우리를 소개합니다’ 같은 제목과 ‘QR을 찍어 보세요’ 문구가 바뀝니다. 본문은 팀이 직접 현지어로 적습니다."),
           ("예시 문장은 그대로 써도 되나요?", "짧은 인사와 소개 예시를 넣어 두었지만, 꼭 현지 선교사님이나 현지인에게 한 번 확인받고 쓰세요."),
           ("입력한 내용은 어디에 저장되나요?", "십자가로세로 서버에는 저장되지 않습니다. 내용은 QR이 여는 주소 안에 압축되어 들어가고, 이 브라우저에만 임시로 남습니다. 그래서 내용을 고치면 QR도 다시 인쇄해야 하고, 한 번 나눠 준 QR은 지우거나 되돌릴 수 없습니다."),
           ("보안 지역으로 가는 팀은 어떻게 하나요?", "‘보안 모드’를 켜면 팀·교회 이름, 연락처, 십자가로세로 표시가 주소에서 빠집니다. ‘선교·교회’ 같은 단어가 들어가면 알려 드립니다. 무엇을 써도 되는지는 현지 선교사님과 먼저 상의하세요."),
           ("글을 길게 써도 되나요?", "글이 길수록 QR이 촘촘해져서 작은 카드에서는 잘 안 찍힐 수 있습니다. QR 아래에 ‘넉넉해요 / 조금 촘촘해요 / 많이 촘촘해요’가 표시되니, 촘촘하면 글을 줄이거나 큰 안내판으로 뽑으세요."),
           ("‘함께 볼 링크’에는 무엇을 넣나요?", "현지 교회나 현지어 복음 녹음, 어린이 찬양 영상 같은 주소를 넣으면 버튼으로 보입니다. 현지어 복음 녹음은 글로벌 레코딩스(GRN)가 여러 언어로 무료 제공합니다.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "단기선교 QR 안내 카드 만들기", "url": SITE + PATH,
                    "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ko",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/worksheet.png", extra_css=M_CSS)
    h = h.replace("</head>", '<style id="msPage"></style>\n</head>', 1)
    fld = lambda fid, lab, ph="", area=0, extra="": (f'<label class="ms-lab" for="f_{fid}">{lab}</label>' +
                                                    (f'<textarea id="f_{fid}" rows="{area}" placeholder="{ph}" maxlength="600"></textarea>' if area else f'<input id="f_{fid}" type="text" placeholder="{ph}" autocomplete="off" maxlength="120"{extra}>'))
    body = f"""<main class="ms-wrap">
<h1>✈️ 단기선교 QR 안내 카드 만들기</h1>
<p class="r-sub">팀 소개, 전하고 싶은 말, 성경 말씀, 일정을 <b>현지어로 적으면</b> QR 카드가 됩니다. 현지에서 만난 분들께 나눠 주면 휴대폰으로 안내 페이지가 열려요. 가입 없이 무료이고, 내용은 저희 서버에 저장되지 않습니다.</p>
<div class="ms-cols">
<div class="ms-form">
<span class="ms-lab">① 현지 언어 · 색</span>
<div class="ms-row"><select id="msLang" aria-label="현지 언어" style="flex:1"></select><button class="r-mini" type="button" id="msSample">예시 문장 넣기</button></div>
<div class="ms-pal" id="msPal" role="group" aria-label="색" style="margin-top:8px"></div>
<div class="ms-safe"><label><input type="checkbox" id="msSafe"> 보안 모드 (보안 지역·창의적 접근 지역)</label>
<span class="ms-note" style="display:block;margin:2px 0 0 24px">팀·교회 이름, 연락처, 십자가로세로 표시를 QR 주소에 넣지 않아요.</span></div>
<div class="ms-warn" id="msWarn"></div>
<span class="ms-lab">② 내용 (현지어로) <button class="r-mini" type="button" id="msReset" style="margin-left:6px">모두 지우기</button></span>
{fld("h", "인사 · 제목", "비워 두면 언어별 기본 인사가 나와요")}
<div id="msTeamRow">{fld("n", "팀·교회 이름 (선택)", "예: Grace Church Youth Team")}</div>
{fld("a", "우리를 소개합니다", "어디서 왜 왔는지 두세 문장", 3)}
{fld("m", "전하고 싶은 말", "예: 하나님이 당신을 사랑하세요", 3)}
<span class="ms-lab">성경 말씀 (현지어 성경에서 옮겨 적기)</span>
<div class="ms-two"><input id="f_v1r" type="text" placeholder="출처 예: John 3:16" maxlength="60" aria-label="말씀 1 출처"><textarea id="f_v1t" rows="2" placeholder="말씀 1 본문" maxlength="400" aria-label="말씀 1 본문"></textarea></div>
<div class="ms-two"><input id="f_v2r" type="text" placeholder="출처" maxlength="60" aria-label="말씀 2 출처"><textarea id="f_v2t" rows="2" placeholder="말씀 2 본문 (선택)" maxlength="400" aria-label="말씀 2 본문"></textarea></div>
{fld("s", "일정 (줄마다 하나)", "예: 1/14 Kids Camp 2-5PM", 3)}
<span class="ms-lab">함께 볼 링크 (선택, 2개까지)</span>
<div class="ms-two"><input id="f_k1n" type="text" placeholder="버튼 이름" maxlength="40" aria-label="링크 1 이름"><input id="f_k1u" type="text" placeholder="https://" maxlength="300" aria-label="링크 1 주소" inputmode="url"></div>
<div class="ms-two"><input id="f_k2n" type="text" placeholder="버튼 이름" maxlength="40" aria-label="링크 2 이름"><input id="f_k2u" type="text" placeholder="https://" maxlength="300" aria-label="링크 2 주소" inputmode="url"></div>
<div id="msContactRow">{fld("c", "연락처 (선택)", "현지 교회 연락처 등, 개인 번호는 넣지 마세요")}</div>
<p class="ms-note">팀원 이름·사진·개인 전화번호·여권 정보는 넣지 마세요. QR을 받은 사람은 누구나 볼 수 있고, 한 번 나눠 준 QR은 되돌릴 수 없어요.</p>
</div>
<div class="ms-side">
<div><span class="ms-lab">휴대폰에서 이렇게 보여요</span><div class="ms-phone"><div class="mv" id="msView"></div></div></div>
<div class="ms-qr"><span class="ms-lab" style="margin-top:0">QR</span><div id="msQr"></div><div class="ms-den" id="msDen"></div>
<button class="r-btn main" type="button" id="msPrintCards">🪪 명함 카드 10장 인쇄</button>
<button class="r-btn sub" type="button" id="msPrintPoster">🪧 큰 안내판(A4) 인쇄</button>
<button class="r-mini" type="button" id="msCopy">🔗 링크 복사</button>
<button class="r-mini" type="button" id="msOpen">↗ 새 창에서 열어 보기</button>
<p class="ms-note" style="text-align:left">출발 전에 링크를 팀 단톡방에 올려 휴대폰으로 함께 확인해 보세요. 인쇄 창에서 <b>배경 그래픽 켜기</b>, 여백 <b>없음</b>, 배율 <b>100%</b>.</p>
<span class="ms-lab" style="text-align:left">명함 카드 미리보기</span><div class="ms-cardpv" id="msCardPv"></div>
</div>
</div>
</div>
<h2>🛡️ 떠나기 전에 확인하세요</h2>
<div class="ms-tip">
<div><b>현지 선교사님과 먼저 상의</b>어떤 단어와 내용을 써도 되는지, QR 카드를 나눠도 되는 곳인지 현지 상황을 가장 잘 아는 분께 물어보세요.</div>
<div><b>보안 지역이면 보안 모드</b>팀·교회 이름과 연락처가 주소에서 빠집니다. ‘선교·교회’ 같은 단어가 있으면 알려 드려요.</div>
<div><b>개인 정보는 넣지 않기</b>팀원 이름·사진·개인 번호·숙소 위치는 적지 마세요. 나눠 준 QR은 되돌릴 수 없어요.</div>
<div><b>여행경보 확인</b>출발 전 외교부 해외안전여행 사이트에서 가는 나라의 여행경보를 확인하세요. 2025년 가을에는 캄보디아 일부 지역 여행금지로 겨울 단기선교가 여러 곳 취소됐어요. 경보는 자주 바뀌니 출발 직전에 다시 보세요.</div>
</div>
<h2>이렇게 쓰는 팀이 많아요</h2>
<div class="ms-tip">
<div><b>어린이 사역 후 부모님께</b>오늘 아이들과 한 노래·말씀과 다음 일정을 현지어로 알려 드려요.</div>
<div><b>현지 교회 방문 때 팀 소개</b>짧은 인사와 우리 교회 소개를 카드 한 장으로 전해요.</div>
<div><b>공연·거리 행사 후 나눔</b>무대에서 다 못 한 말과 말씀, 현지어 복음 녹음 링크를 담아요.</div>
<div><b>선교사님 사역지 안내</b>사역지에 붙여 두는 안내판으로 쓰고, 방문하는 팀마다 새로 뽑아요.</div>
</div>
<p class="r-p">겨울 단기선교는 1~2월에 가장 많이 떠납니다. 한국에서 미리 쓸 인쇄물은 <a href="/flyer/">교회 행사 전단지 만들기</a>(겨울성경학교·수련회 신청서), 말씀을 예쁜 카드로 나누려면 <a href="/cards/make/">말씀카드 만들기</a>, 성탄부터 설까지 교회 자료를 한 번에 쓰려면 <a href="/church-pack/">교회 절기팩</a>을 함께 보세요.</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">QR 그리기: qrcode-generator (Kazuhiko Arase, MIT). 언어별 제목과 예시 문장은 쓰기 전에 현지인에게 확인받으세요.</p>
</main>
<script src="/mission/qrcode.js"></script><script src="/mission/view.js"></script>"""
    return "\n".join([h, body, br.tail(JS_M)])


def viewer():
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer">
<title>Welcome</title>
<style>html,body{{margin:0;background:#eef1f4}}{VIEW_CSS}
.mv-msg{{max-width:560px;margin:40px auto;padding:24px;background:#fff;border-radius:12px;font-family:system-ui,sans-serif;line-height:1.7;text-align:center;color:#333}}</style>
</head>
<body>
<div class="mv" id="mv"></div>
<script src="/mission/view.js"></script>
<script>
(function(){{
  var box=document.getElementById('mv'),code=location.hash.slice(1);
  function msg(t){{box.className='mv-msg';box.innerHTML=t;}}
  if(!code){{msg('Please open this page by scanning the QR code.<br>QR코드로 열어야 내용이 보여요. <a href="/mission/">QR 안내 카드 만들기</a>');return;}}
  MS.unpack(code).then(function(d){{MS.render(d,box);if(d.h)document.title=d.h.split('\\n')[0];document.documentElement.lang=d.l||'en';}},
    function(e){{msg(e&&e.message==='old'?'Please update your browser to open this page.':'This page could not be opened. Please scan the QR code again.');}});
}})();
</script>
</body>
</html>
"""


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- MISSION-START -->.*?<!-- MISSION-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- MISSION-START -->\n  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n  <!-- MISSION-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    d = os.path.join(ROOT, "mission")
    os.makedirs(os.path.join(d, "v"), exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    open(os.path.join(d, "v", "index.html"), "w", encoding="utf-8").write(viewer())
    update_sitemap()
    print("단기선교 QR 안내 카드 페이지 생성")


if __name__ == "__main__":
    main()
