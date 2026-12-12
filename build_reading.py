# -*- coding: utf-8 -*-
"""성경통독 페이지 생성. 실행: python3 build_reading.py
 /reading/            통독 허브
 /reading/check/      통독 체크(브라우저에만 저장, 백업 코드로 옮기기)
 /reading/2027/       2027 1년 1독 통독표(인쇄)
 /reading/church/     교회 새해 통독 꾸러미 안내
 /reading/church/wall/     진도 벽보(인쇄, 검색 제외)
 /reading/church/members/  성도 참여표(인쇄, 검색 제외)
성경 본문은 싣지 않고 읽을 범위만 안내한다(각자 가진 성경으로 읽는다). 서버에 기록을 저장하지 않는다."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import head, FOOTER, NAV, SITE, ROOT, esc
import reading_data as rd

GATE_CHURCH = True   # True: 인쇄물에 교회 이름을 넣는 것은 이용권 기능(미리보기는 누구나). False면 모두 허용.
WD = "월화수목금토일"

CSS = """
.r-wrap{max-width:820px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.r-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.r-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.r-sub{font-size:16.5px;line-height:1.85;color:#445;margin:0 0 16px;word-break:keep-all}
.r-bar{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
.r-bar span{background:#eef5ff;border:1px solid #cfe0f7;color:#0b3d73;border-radius:20px;padding:5px 12px;font-size:13.5px}
.r-p{font-size:16.5px;line-height:1.9;word-break:keep-all;margin:0 0 10px}
.r-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:14px 0}
.r-card{display:block;border:1px solid #dbe6f3;border-radius:14px;padding:16px;text-decoration:none;color:#222;background:#fff}
.r-card:hover{border-color:#0073e6;background:#f5f9ff}
.r-card i{display:block;font-style:normal;font-size:28px;margin-bottom:4px}
.r-card b{display:block;font-size:17px;color:#0b3d73;margin:2px 0 4px}.r-card span{font-size:14px;color:#556;line-height:1.6}
.r-btn{display:inline-block;border:0;border-radius:12px;padding:13px 22px;font-size:16.5px;font-weight:700;cursor:pointer;text-decoration:none;font-family:inherit;margin:4px 6px 4px 0;min-height:48px;box-sizing:border-box}
.r-btn.main{background:#0073e6;color:#fff}.r-btn.sub{background:#fff;color:#0b3d73;border:1px solid #bcd3f0}.r-btn.ok{background:#1f8a4c;color:#fff}
.r-note{font-size:13.5px;color:#667;line-height:1.7;margin-top:14px}
.r-box{border:1px solid #dbe6f3;border-radius:14px;padding:16px 18px;margin:0 0 14px;background:#fff}
.r-box.today{background:#0b3d73;color:#fff;border-color:#0b3d73}.r-box.today a{color:#ffd43b}
.r-box.today .big{font-size:24px;font-weight:800;line-height:1.5;margin:4px 0 10px;word-break:keep-all}
.r-box.next{background:#f4f8ff}
.r-box .k{font-size:13px;opacity:.85}
.r-prog{height:14px;border-radius:8px;background:#e6edf6;overflow:hidden;margin:6px 0}
.r-prog>i{display:block;height:100%;background:linear-gradient(90deg,#1f8a4c,#43b56f);border-radius:8px;transition:width .3s}
.r-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:10px 0 0;text-align:center}
.r-stats div{background:#f7faff;border:1px solid #dbe6f3;border-radius:12px;padding:10px 6px}
.r-stats b{display:block;font-size:22px;color:#0b3d73}.r-stats span{font-size:12.5px;color:#667}
.r-bk{border:1px solid #dbe6f3;border-radius:12px;margin:0 0 8px;background:#fff}
.r-bk>summary{list-style:none;cursor:pointer;padding:12px 14px;display:flex;align-items:center;gap:10px;font-size:16.5px;min-height:48px;box-sizing:border-box}
.r-bk>summary::-webkit-details-marker{display:none}
.r-bk>summary b{flex:0 0 auto;min-width:5.2em}
.r-bk>summary .p{flex:1 1 auto;height:8px;border-radius:5px;background:#e6edf6;overflow:hidden}
.r-bk>summary .p i{display:block;height:100%;background:#43b56f;width:0}
.r-bk>summary em{font-style:normal;font-size:13.5px;color:#556;flex:0 0 auto;min-width:3.6em;text-align:right}
.r-bk.done>summary b:after{content:" ✓";color:#1f8a4c}
.r-in{padding:4px 12px 14px}
.r-ch{display:grid;grid-template-columns:repeat(auto-fill,minmax(46px,1fr));gap:6px;margin:8px 0}
.r-ch button{min-height:46px;border:1px solid #bcd3f0;background:#fff;border-radius:10px;font-size:16px;font-weight:600;color:#0b3d73;cursor:pointer;font-family:inherit}
.r-ch button[aria-pressed=true]{background:#1f8a4c;border-color:#1f8a4c;color:#fff}
.r-links{font-size:14px;line-height:2}.r-links a{margin-right:12px}
.r-mini{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:10px;padding:8px 12px;font-size:14px;cursor:pointer;font-family:inherit;min-height:40px}
textarea.r-code{width:100%;box-sizing:border-box;min-height:84px;border:1px solid #bcd3f0;border-radius:10px;padding:10px;font-size:13px;font-family:monospace;word-break:break-all}
.r-warn{background:#fffaf0;border:1px solid #f0e2bd;border-radius:12px;padding:12px 16px;font-size:14.5px;line-height:1.8;margin:10px 0}
.r-toast{position:fixed;left:50%;bottom:76px;transform:translateX(-50%);background:#222;color:#fff;padding:10px 18px;border-radius:22px;font-size:14.5px;z-index:9500;display:none}
.r-table{width:100%;border-collapse:collapse;font-size:14.5px}.r-table th,.r-table td{border-bottom:1px solid #e3eaf3;padding:8px 6px;text-align:left}.r-table th{background:#f4f8ff;color:#0b3d73}
.cn-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:#f4f8ff;border:1px solid #cfe0f7;border-radius:12px;padding:12px 14px;margin:0 0 16px}
.cn-bar label{font-weight:700;color:#0b3d73;font-size:15px}.cn-bar input{flex:1 1 200px;min-height:44px;border:1px solid #bcd3f0;border-radius:10px;padding:0 12px;font-size:16px;font-family:inherit}
.cn-lock{display:none;width:100%;font-size:13.5px;color:#8a5a00;line-height:1.7}
body:not(.has-pass).has-name .cn-lock{display:block}
.cname{font-weight:800;color:#0b3d73}
.mo-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.mo{border:1px solid #dbe6f3;border-radius:12px;padding:10px 10px 6px;background:#fff;break-inside:avoid}
.mo h3{margin:0 0 6px;font-size:17px;color:#0b3d73}
.mo table{width:100%;border-collapse:collapse}.mo td{border-bottom:1px solid #edf1f6;padding:5px 3px;font-size:14px;line-height:1.35;vertical-align:middle;word-break:keep-all}
.mo td.d{white-space:nowrap;color:#556;width:3.7em}.mo td.d small{color:#889;margin-left:2px}.mo td.c{width:20px}
.mo tr.sun td{background:#fff6f6}
.mo td.c i{display:block;width:15px;height:15px;border:1.5px solid #8aa3c4;border-radius:3px}
.sheet-h{display:none}
.wall-pg{margin:0 0 20px}
.wall-pg h3{font-size:18px;color:#0b3d73;margin:0 0 8px}
.wall-cols{column-count:4;column-gap:12px}
.wb{break-inside:avoid;margin:0 0 9px}.wb b{display:block;font-size:14px;margin-bottom:3px;color:#222}
.wb div{display:flex;flex-wrap:wrap;gap:3px}
.wb i{display:flex;align-items:center;justify-content:center;font-style:normal;width:26px;height:26px;border:1.3px solid #7f9bc0;border-radius:4px;font-size:11px;color:#556;background:#fff}
.wall-nt .wb i{width:34px;height:34px;font-size:13px}.wall-nt .wall-cols{column-count:3}
.mem{width:100%;border-collapse:collapse;font-size:13px}
.mem th,.mem td{border:1px solid #9fb3cf;padding:0;height:30px;text-align:center}
.mem th{background:#eef5ff;color:#0b3d73;font-size:12px;height:26px}
.mem td:nth-child(2){min-width:90px}.mem td.cb{width:26px}
.peek,.pg-pill,.pg-side{display:none!important}
@media(max-width:700px){.r-wrap h1{font-size:22px}.r-grid{grid-template-columns:1fr}.mo-grid{grid-template-columns:1fr}.wall-cols{column-count:2}.wall-nt .wall-cols{column-count:2}.r-box.today .big{font-size:21px}.mo td{font-size:15px}}
@media print{
  nav,footer,.site-more,.fnav,.explore,.top-banner-wrap,.noprint,#premium-badge,.r-toast,.peek,.pg-pill,.pg-side,.crs-sub{display:none!important}
  body{background:#fff!important}
  .r-wrap{max-width:none;padding:0;margin:0}
  body:not(.has-pass) .cname{display:none!important}
  .sheet-h{display:flex!important;align-items:flex-end;justify-content:space-between;gap:8mm;margin:0 0 3mm;border-bottom:.4mm solid #0b3d73;padding-bottom:2mm}
  .sheet-h h1{font-size:15pt;margin:0;color:#000}.sheet-h .cn{font-size:11pt;font-weight:800}.sheet-h small{font-size:8pt;color:#333;display:block}
  .sheet-h img{width:17mm;height:17mm}
}
"""

PRINT_2027 = """
@media print{
  @page{size:A4 portrait;margin:8mm}
  .mo-sheet{page-break-after:always;break-after:page}.mo-sheet:last-child{page-break-after:auto;break-after:auto}
  .mo-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}
  .mo{border:.3mm solid #999;border-radius:1.5mm;padding:1mm 1.5mm}
  .mo h3{font-size:10pt;margin:0 0 1mm;color:#000}
  .mo td{font-size:8.6pt;padding:.8mm .5mm;line-height:1.15;border-bottom:.2mm solid #ccc}
  .mo td.d{width:11.5mm}.mo td.c{width:5mm}.mo td.c i{width:3.4mm;height:3.4mm;border:.3mm solid #444;border-radius:.4mm}
  .mo tr.sun td{background:#eee}
}
"""
PRINT_WALL = """
@media print{
  @page{size:A4 landscape;margin:8mm}
  .wall-pg{page-break-after:always;break-after:page;margin:0}.wall-pg:last-child{page-break-after:auto;break-after:auto}
  .wall-cols{column-count:4;column-gap:5mm}.wall-nt .wall-cols{column-count:3}
  .wb{margin:0 0 3.2mm}.wb b{font-size:9.5pt;margin-bottom:.8mm}.wb div{gap:.7mm}
  .wb i{width:6.4mm;height:6.4mm;font-size:6.5pt;border:.3mm solid #555;border-radius:.8mm}
  .wall-nt .wb i{width:8.4mm;height:8.4mm;font-size:8pt}
}
"""
PRINT_MEM = """
@media print{
  @page{size:A4 portrait;margin:8mm}
  .mem th,.mem td{border:.3mm solid #555}.mem td{height:9.2mm}.mem th{font-size:8pt;height:8mm}
}
"""

JS_CHURCH = r"""
(function(){
  var KEY='crs_church',inp=document.getElementById('cn');
  var pass=false;try{pass=!!(typeof checkAuthStatus==='function'&&checkAuthStatus());}catch(e){}
  if(pass)document.body.classList.add('has-pass');
  function apply(v){
    var a=document.querySelectorAll('.cname');for(var i=0;i<a.length;i++)a[i].textContent=v;
    document.body.classList.toggle('has-name',!!v);
  }
  var v='';try{v=localStorage.getItem(KEY)||'';}catch(e){}
  if(inp){inp.value=v;inp.addEventListener('input',function(){var x=inp.value.trim().slice(0,30);try{localStorage.setItem(KEY,x);}catch(e){}apply(x);});}
  apply(v);
  var pr=document.querySelectorAll('[data-print]');
  for(var k=0;k<pr.length;k++)pr[k].addEventListener('click',function(){if(window.crsTrack)window.crsTrack('reading_print',{page:location.pathname,pass:pass?1:0,named:document.body.classList.contains('has-name')?1:0});window.print();});
  var cp=document.querySelectorAll('[data-copy]');
  for(var j=0;j<cp.length;j++)cp[j].addEventListener('click',function(e){var b=e.currentTarget,t=document.getElementById(b.getAttribute('data-copy')).innerText;
    function ok(){var o=b.textContent;b.textContent='✅ 복사했어요';setTimeout(function(){b.textContent=o;},1800);if(window.crsTrack)window.crsTrack('reading_copy',{id:b.getAttribute('data-copy')});}
    if(navigator.clipboard){navigator.clipboard.writeText(t).then(ok);}else{var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove();ok();}});
})();
"""

JS_CHECK = r"""
(function(){
  var D=window.RD,B=D.books,E=D.ends,START=D.start,DAYS=E.length;
  var OFF=[],TOT=0,i;for(i=0;i<B.length;i++){OFF.push(TOT);TOT+=B[i][1];}
  var OT=OFF[39];
  var KEY='crs_reading_v1';
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function pad(n){return n<10?'0'+n:''+n;}
  function ymd(d){return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());}
  function parse(s){var a=s.split('-');return new Date(+a[0],+a[1]-1,+a[2]);}
  function load(){try{var s=JSON.parse(localStorage.getItem(KEY));if(s&&s.r&&typeof s.r==='object')return s;}catch(e){}return {start:START,r:{}};}
  var S=load();if(!S.start)S.start=START;
  var saveFailed=false;
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){if(!saveFailed){saveFailed=true;toast('이 브라우저에서는 기록을 저장할 수 없어요. 개인정보 보호 모드인지 확인해 주세요.');}}}
  try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist();}catch(e){}
  function toast(m){var t=$('rToast');t.textContent=m;t.style.display='block';clearTimeout(toast.h);toast.h=setTimeout(function(){t.style.display='none';},2600);}
  function isRead(k){return S.r[k]!==undefined;}
  function loc(k){var b=B.length-1;while(OFF[b]>k)b--;return [b,k-OFF[b]+1];}
  function label(s,e){
    var parts=[],a=loc(s),cur=[a[0],a[1],a[1]],k,l;
    for(k=s+1;k<=e;k++){l=loc(k);if(l[0]===cur[0])cur[2]=l[1];else{parts.push(cur);cur=[l[0],l[1],l[1]];}}
    parts.push(cur);
    return parts.map(function(p){var n=B[p[0]][0],full=B[p[0]][1];if(full===1)return n;if(p[1]===p[2])return n+' '+p[1]+'장';return n+' '+p[1]+'–'+p[2]+'장';}).join(' · ');
  }
  function dayRange(d){return [d===1?0:E[d-2]+1,E[d-1]];}
  function todayDate(){var n=new Date();return new Date(n.getFullYear(),n.getMonth(),n.getDate());}
  function planDay(){return Math.round((todayDate()-parse(S.start))/864e5)+1;}
  function countRead(a,b){var c=0,k;for(k=a;k<b;k++)if(isRead(k))c++;return c;}

  function linksFor(s,e){
    var seen={},out=[],k,b;
    for(k=s;k<=e;k++){b=loc(k)[0];if(seen[b])continue;seen[b]=1;
      out.push('<a href="/dictionary/'+B[b][3]+'.html" data-ga="reading_book_link" data-ga-label="'+B[b][0]+'">📖 '+B[b][0]+' 소개</a>');
      if(B[b][4])out.push('<a href="/play.html?id='+B[b][4]+'" data-ga="reading_puzzle_link" data-ga-label="'+B[b][0]+'">🧩 '+B[b][0]+' 퍼즐</a>');}
    return out.join('');
  }

  function renderTop(){
    var n=countRead(0,TOT),ot=countRead(0,OT),nt=countRead(OT,TOT);
    $('pAll').style.width=(n*100/TOT)+'%';
    $('nAll').textContent=n+' / '+TOT+'장 ('+Math.floor(n*100/TOT)+'%)';
    $('sOT').textContent=ot+'/'+OT;$('sNT').textContent=nt+'/'+(TOT-OT);
    $('sLeft').textContent=(TOT-n);
    $('allDone').style.display=n===TOT?'block':'none';
  }
  function streak(){
    var ds={},k,v;for(k in S.r){v=S.r[k];if(/^\d{4}-\d\d-\d\d$/.test(v))ds[v]=1;}
    var d=todayDate(),c=0;if(!ds[ymd(d)])d=new Date(d.getTime()-864e5);
    while(ds[ymd(d)]){c++;d=new Date(d.getTime()-864e5);}
    return c;
  }
  function renderToday(){
    var el=$('todayBox'),day=planDay(),h='',r,lab,done,n,total;
    if(day<1){
      r=dayRange(1);
      h='<div class="k">시작까지 '+(1-day)+'일 남았어요</div><div class="big">1일차: '+label(r[0],r[1])+'</div>'+
        '<button class="r-btn sub" id="btnStartToday" type="button">오늘부터 시작하기</button>';
    }else if(day>DAYS){
      h='<div class="k">2027 통독 계획 기간이 지났어요</div><div class="big">남은 '+(TOT-countRead(0,TOT))+'장을 이어서 읽어요</div><div class="k">아래 “다음에 읽을 곳”에서 이어 가세요.</div>';
    }else{
      r=dayRange(day);lab=label(r[0],r[1]);total=r[1]-r[0]+1;n=countRead(r[0],r[1]+1);done=n===total;
      var dt=parse(S.start);dt=new Date(dt.getTime()+(day-1)*864e5);
      h='<div class="k">'+day+'일차 · '+(dt.getMonth()+1)+'월 '+dt.getDate()+'일 오늘 분량</div><div class="big">'+lab+'</div>'+
        (done?'<div class="k" style="margin-bottom:8px">🎉 오늘 분량을 다 읽었어요</div><button class="r-btn sub" id="btnTodayUndo" type="button">체크 해제</button>':
          '<button class="r-btn ok" id="btnTodayDone" type="button" data-ga="reading_today_done">✅ 오늘 분량 다 읽었어요'+(n?' ('+n+'/'+total+'장 체크됨)':'')+'</button>')+
        '<div class="r-links" style="margin-top:6px">'+linksFor(r[0],r[1])+'</div>';
      var behind=(r[1]+1)-countRead(0,r[1]+1);
      if(behind>0&&!(done&&behind===0))h+='<div class="k" style="margin-top:10px">계획표보다 '+behind+'장 남았어요. 괜찮아요, 아래 “다음에 읽을 곳”부터 이어 읽으면 돼요.</div>';
      else h+='<div class="k" style="margin-top:10px">계획표대로 읽고 있어요 👏</div>';
    }
    var st=streak();if(st>=2)h+='<div class="k" style="margin-top:8px">🔥 '+st+'일 연속 읽었어요</div>';
    el.innerHTML=h;
    var b1=$('btnTodayDone');if(b1)b1.onclick=function(){var r2=dayRange(planDay()),k,d=ymd(todayDate());for(k=r2[0];k<=r2[1];k++)if(!isRead(k))S.r[k]=d;save();track('reading_today_done',{day:planDay()});refresh();toast('오늘 분량을 기록했어요 🙏');};
    var b2=$('btnTodayUndo');if(b2)b2.onclick=function(){var r2=dayRange(planDay()),k;for(k=r2[0];k<=r2[1];k++)delete S.r[k];save();refresh();};
    var b3=$('btnStartToday');if(b3)b3.onclick=function(){S.start=ymd(todayDate());save();$('startDate').value=S.start;refresh();toast('오늘부터 1일차예요');};
  }
  function renderNext(){
    var k,el=$('nextBox');for(k=0;k<TOT;k++)if(!isRead(k))break;
    if(k>=TOT){el.style.display='none';return;}
    el.style.display='block';
    var e=Math.min(k+2,TOT-1),lb=loc(k),le=loc(e);if(le[0]!==lb[0])e=OFF[lb[0]]+B[lb[0]][1]-1;
    $('nextLabel').textContent=label(k,e);
    $('btnNext').onclick=function(){var d=ymd(todayDate()),q;for(q=k;q<=e;q++)if(!isRead(q))S.r[q]=d;save();track('reading_next_done',{});refresh();toast('기록했어요 🙏');};
  }
  var bookEls=[];
  function buildBooks(){
    var out=['','',''],b,ch,h;
    for(b=0;b<B.length;b++){
      h='<details class="r-bk" id="bk'+b+'"><summary><b>'+B[b][0]+'</b><span class="p"><i></i></span><em></em></summary><div class="r-in"><div class="r-ch">';
      for(ch=1;ch<=B[b][1];ch++)h+='<button type="button" data-k="'+(OFF[b]+ch-1)+'" aria-pressed="false" aria-label="'+B[b][0]+' '+ch+'장">'+ch+'</button>';
      h+='</div><button class="r-mini" type="button" data-all="'+b+'">전체 읽음</button> <button class="r-mini" type="button" data-none="'+b+'">전체 해제</button>'+
        '<div class="r-links"><a href="/dictionary/'+B[b][3]+'.html">📖 '+B[b][0]+' 소개</a>'+(B[b][4]?'<a href="/play.html?id='+B[b][4]+'">🧩 퍼즐</a>':'')+'</div></div></details>';
      out[b<39?0:1]+=h;
    }
    $('listOT').innerHTML=out[0];$('listNT').innerHTML=out[1];
    for(b=0;b<B.length;b++)bookEls.push($('bk'+b));
  }
  function renderBook(b){
    var el=bookEls[b],n=0,ch,btn=el.querySelectorAll('.r-ch button'),total=B[b][1];
    for(ch=0;ch<total;ch++){var on=isRead(OFF[b]+ch);btn[ch].setAttribute('aria-pressed',on?'true':'false');if(on)n++;}
    el.querySelector('.p i').style.width=(n*100/total)+'%';
    el.querySelector('em').textContent=n+'/'+total;
    el.classList.toggle('done',n===total);
  }
  function renderBooks(){for(var b=0;b<B.length;b++)renderBook(b);}
  function refresh(){renderTop();renderToday();renderNext();renderBooks();}
  document.addEventListener('click',function(e){
    var t=e.target;if(!t||!t.getAttribute)return;
    var k=t.getAttribute('data-k'),a=t.getAttribute('data-all'),z=t.getAttribute('data-none'),q;
    if(k!==null&&t.tagName==='BUTTON'){k=+k;if(isRead(k))delete S.r[k];else S.r[k]=ymd(todayDate());save();track('reading_check',{});renderTop();renderToday();renderNext();renderBook(loc(k)[0]);}
    else if(a!==null){a=+a;for(q=0;q<B[a][1];q++)if(!isRead(OFF[a]+q))S.r[OFF[a]+q]=ymd(todayDate());save();track('reading_book_all',{book:B[a][0]});refresh();}
    else if(z!==null){z=+z;for(q=0;q<B[z][1];q++)delete S.r[OFF[z]+q];save();refresh();}
  });
  // 시작일
  $('startDate').value=S.start;
  $('startDate').addEventListener('change',function(){if(this.value){S.start=this.value;save();refresh();}});
  // 백업 코드
  function b64(bytes){var s='',k;for(k=0;k<bytes.length;k++)s+=String.fromCharCode(bytes[k]);return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');}
  function unb64(t){t=t.replace(/-/g,'+').replace(/_/g,'/');while(t.length%4)t+='=';var s=atob(t),o=[],k;for(k=0;k<s.length;k++)o.push(s.charCodeAt(k));return o;}
  function makeCode(){
    var nb=Math.ceil(TOT/8),bytes=[],k,sum=0;for(k=0;k<nb;k++)bytes.push(0);
    for(k=0;k<TOT;k++)if(isRead(k))bytes[k>>3]|=1<<(k&7);
    for(k=0;k<nb;k++)sum=(sum+bytes[k]*(k+1))%65536;
    return 'CRS1.'+b64(bytes)+'.'+S.start.replace(/-/g,'')+'.'+sum.toString(16);
  }
  function readCode(c){
    c=(c||'').trim();var m=c.match(/CRS1\.([A-Za-z0-9_-]+)\.(\d{8})\.([0-9a-f]+)/);if(!m)return null;
    var bytes;try{bytes=unb64(m[1]);}catch(e){return null;}
    var nb=Math.ceil(TOT/8);if(bytes.length!==nb)return null;
    var sum=0,k;for(k=0;k<nb;k++)sum=(sum+bytes[k]*(k+1))%65536;if(sum.toString(16)!==m[3])return null;
    var r={};for(k=0;k<TOT;k++)if(bytes[k>>3]&(1<<(k&7)))r[k]='restored';
    return {start:m[2].slice(0,4)+'-'+m[2].slice(4,6)+'-'+m[2].slice(6),r:r,n:Object.keys(r).length};
  }
  function copy(text,msg){
    if(navigator.clipboard){navigator.clipboard.writeText(text).then(function(){toast(msg);},function(){toast('복사하지 못했어요. 직접 선택해서 복사해 주세요.');});}
    else{var ta=$('codeBox');ta.select();document.execCommand('copy');toast(msg);}
  }
  $('btnMakeCode').onclick=function(){var c=makeCode();$('codeBox').value=c;$('codeOut').style.display='block';track('reading_backup_make',{});};
  $('btnCopyCode').onclick=function(){copy($('codeBox').value,'백업 코드를 복사했어요');};
  $('btnCopyLink').onclick=function(){copy(location.origin+'/reading/check/#r='+encodeURIComponent($('codeBox').value),'백업 링크를 복사했어요. 새 기기에서 열면 불러옵니다');};
  $('btnRestore').onclick=function(){
    var r=readCode($('restoreBox').value);
    if(!r){toast('코드를 읽지 못했어요. 처음부터 끝까지 복사했는지 확인해 주세요.');return;}
    if(!confirm('이 코드에는 '+r.n+'장이 기록되어 있어요.\n지금 기록을 이 내용으로 바꿀까요?'))return;
    S=r;delete S.n;save();$('startDate').value=S.start;refresh();track('reading_restore',{n:r.n});toast('불러왔어요');
  };
  $('btnReset').onclick=function(){if(confirm('이 기기의 통독 기록을 모두 지울까요?\n(백업 코드를 만들어 두지 않았다면 되돌릴 수 없어요)')){S={start:START,r:{}};save();$('startDate').value=S.start;refresh();}};
  // 링크로 열기(#r=코드)
  var hm=location.hash.match(/^#r=(.+)$/);
  if(hm){var rr=readCode(decodeURIComponent(hm[1]));if(rr){var bx=$('linkRestore');bx.style.display='block';$('linkN').textContent=rr.n;
    $('btnLinkYes').onclick=function(){S=rr;delete S.n;save();history.replaceState(null,'',location.pathname);bx.style.display='none';$('startDate').value=S.start;refresh();toast('불러왔어요');track('reading_restore_link',{n:rr.n});};
    $('btnLinkNo').onclick=function(){history.replaceState(null,'',location.pathname);bx.style.display='none';};}}
  buildBooks();refresh();
  if(location.hash==='#backup'){var bk=$('backup');if(bk)bk.scrollIntoView();}
})();
"""


def book_meta():
    by = {b["name"]: b for b in bd.BOOKS}
    out = []
    for b in rd.BOOKS:
        e = by[b["name"]]
        out.append([b["name"], b["ch"], 1 if b["nt"] else 0, e["slug"], (e.get("puzzles") or [""])[0]])
    return out


def page_head(title, desc, path, ld="", noindex=False, image=None, extra_css=""):
    h = head(title, desc, path, ld, image=image).replace(NAV, NAV.replace(" nav-active", ""))
    css = CSS + extra_css
    h = h.replace("</head>", f"<style>{css}</style>\n" + ('<meta name="robots" content="noindex,follow">\n' if noindex else "") + "</head>", 1)
    return h


def jsonld(*objs):
    return "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>\n' for o in objs)


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def faq_html(faq):
    return '<div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq) + "</div>"


def tail(js=""):
    return "\n".join([FOOTER, '<script src="/ga-events.js"></script><script src="/subscribe.js"></script><script src="/auth.js"></script>', f"<script>{js}</script>" if js else "", "</body>\n</html>\n"])


def church_bar(show_lock=True):
    lock = ('<div class="cn-lock">🔒 지금은 <b>미리보기</b>예요. <a href="/support.html#pass">이용권</a>이 있으면 인쇄물에 교회 이름이 들어갑니다.</div>' if (GATE_CHURCH and show_lock) else "")
    return f'<div class="cn-bar noprint"><label for="cn">교회·모임 이름</label><input id="cn" type="text" maxlength="30" placeholder="예: 은혜교회 청년부" autocomplete="off">{lock}</div>'


def sheet_head(title, sub=""):
    return (f'<div class="sheet-h"><div><span class="cn cname"></span><h1>{esc(title)}</h1><small>{esc(sub)}</small></div>'
            '<img src="/images/reading/qr-check.svg" alt="통독 체크 QR코드" width="64" height="64"></div>')


def plan_rows():
    rows = []
    for d in range(1, rd.DAYS + 1):
        s, e = rd.day_range(d)
        dt = rd.day_date(d)
        rows.append((d, dt, rd.label(s, e)))
    return rows


# ---------------------------------------------------------------- 허브
def hub_page():
    path = "/reading/"
    title = "2027 성경 통독 - 통독 체크·통독표·교회 꾸러미 무료 | 십자가로세로"
    desc = "2027년 성경 1년 1독을 시작하세요. 읽은 장 체크와 오늘 분량, 날짜별 통독표(A4 인쇄), 교회 새해 통독 꾸러미까지 가입 없이 무료입니다."
    faq = [("성경통독은 어떻게 시작하나요?", "2027년 1월 1일 창세기 1장부터 시작해 하루 평균 3장 남짓(약 85절)씩 읽으면 12월 31일에 요한계시록을 마칩니다. 중간에 시작해도 되고, 시작일은 통독 체크 화면에서 바꿀 수 있습니다."),
           ("성경 본문도 볼 수 있나요?", "아니요. 이 서비스는 읽을 범위와 진행 기록만 안내합니다. 본문은 가지고 계신 성경책이나 앱으로 읽으시면 됩니다. 어느 번역본으로 읽어도 장 구분은 같습니다."),
           ("기록은 어디에 저장되나요?", "내 폰이나 컴퓨터의 브라우저에만 저장되고, 서버로 보내지 않습니다. 대신 브라우저 기록을 지우거나 기기를 바꾸면 사라질 수 있어서, 백업 코드를 만들어 두시길 권합니다."),
           ("계획보다 늦어지면 어떻게 하나요?", "계획표를 따라잡으려 애쓰지 않아도 됩니다. 통독 체크 화면의 “다음에 읽을 곳”에서 읽다 멈춘 자리부터 이어 읽으면 됩니다."),
           ("비용이 드나요?", "통독 체크와 통독표 인쇄는 무료입니다. 교회·모임 이름을 인쇄물에 넣는 기능만 이용권 기능입니다.")]
    ld = jsonld({"@context": "https://schema.org", "@type": "CollectionPage", "name": "2027 성경 통독", "url": SITE + path, "description": desc, "inLanguage": "ko"}, faq_ld(faq))
    h = page_head(title, desc, path, ld, image=SITE + "/images/og/reading.png")
    body = f"""<main class="r-wrap">
<h1>📖 2027 성경 통독</h1>
<p class="r-sub">성경을 처음부터 끝까지 읽는 1년 1독을 <b>체크하고, 인쇄하고, 교회와 함께</b> 시작해 보세요. 읽은 장을 눌러 기록하고, 오늘 읽을 분량을 확인하고, 날짜별 통독표를 A4로 뽑을 수 있습니다.</p>
<div class="r-bar"><span>🆓 무료</span><span>🔒 가입·로그인 없음</span><span>📱 폰에서 바로</span></div>
<div class="r-grid">
<a class="r-card" href="/reading/check/" data-ga="reading_hub_click" data-ga-label="check"><i>✅</i><b>통독 체크</b><span>읽은 장 기록, 오늘 분량, 진행률. 백업 코드로 다른 기기에 옮겨요.</span></a>
<a class="r-card" href="/reading/plans/" data-ga="reading_hub_click" data-ga-label="plans"><i>📋</i><b>읽기표 고르기 <small style="color:#d6336c">NEW</small></b><span>1년 1독·맥체인·90일·신약 하루 1장. 두 가지 질문으로 골라 드려요.</span></a>
<a class="r-card" href="/reading/2027/" data-ga="reading_hub_click" data-ga-label="table"><i>🗓️</i><b>2027 통독표</b><span>365일 날짜별 읽을 범위. A4 4장으로 인쇄해 벽에 붙여요.</span></a>
<a class="r-card" href="/reading/calendar/" data-ga="reading_hub_click" data-ga-label="calendar"><i>📅</i><b>말씀·통독 달력</b><span>말씀카드 사진 위에 말씀과 통독 분량. 월별 A4 인쇄.</span></a>
<a class="r-card" href="/transcribe/" data-ga="reading_hub_click" data-ga-label="transcribe"><i>✍️</i><b>성경 필사 용지</b><span>읽은 장을 손으로 옮겨 써요. 개역한글 A4 필사 용지.</span></a>
<a class="r-card" href="/reading/church/" data-ga="reading_hub_click" data-ga-label="church"><i>⛪</i><b>교회 새해 통독 꾸러미</b><span>통독표·진도 벽보·참여표·광고 문구까지 한 번에.</span></a>
</div>
<h2>이 통독표는 이렇게 짜여 있어요</h2>
<p class="r-p">창세기 1장부터 요한계시록 22장까지 1,189장을 성경 순서대로 365일에 나눴습니다. 장을 반으로 쪼개지 않고, 하루 읽는 <b>절 수가 고르게</b> 되도록 맞췄습니다(하루 평균 약 85절). 시편 119편처럼 긴 장이 있는 날은 장 수가 적고, 짧은 장이 모인 날은 장 수가 많습니다.</p>
<p class="r-p">성경 본문은 이 사이트에서 보여 드리지 않습니다. 가지고 계신 성경으로 읽으시고, 이곳에서는 <b>어디를 읽을지, 어디까지 읽었는지</b>만 기록합니다. 읽다가 궁금한 인물이나 지명은 <a href="/dictionary/">성경사전</a>과 <a href="/dictionary/map/">성경 지도</a>에서 바로 찾아볼 수 있고, 각 책의 <a href="/dictionary/books/">66권 요약</a>과 퍼즐로 이어집니다.</p>
<h2>66권 한눈에</h2>
{books_table()}
<h2>자주 묻는 질문</h2>
{faq_html(faq)}
<p class="r-note">통독 기록과 교회 이름은 이 기기의 브라우저에만 저장됩니다. 십자가로세로 서버에는 올라가지 않습니다.</p>
</main>"""
    return "\n".join([h, body, tail(JS_CHURCH)])


def books_table():
    by = {b["name"]: b for b in bd.BOOKS}
    def rows(nt):
        return "".join(f'<tr><td><a href="/dictionary/{by[b["name"]]["slug"]}.html">{esc(b["name"])}</a></td><td>{b["ch"]}장</td><td>{sum(b["verses"])}절</td></tr>' for b in rd.BOOKS if b["nt"] == nt)
    t = lambda nt: f'<table class="r-table"><thead><tr><th>{"신약" if nt else "구약"}</th><th>장</th><th>절</th></tr></thead><tbody>{rows(nt)}</tbody></table>'
    return f'<details class="r-box"><summary style="cursor:pointer;font-size:16px;font-weight:700;color:#0b3d73">66권 장·절 수 보기</summary><div style="margin-top:10px">{t(False)}<div style="height:12px"></div>{t(True)}</div></details>'


# ---------------------------------------------------------------- 체크
def check_page():
    path = "/reading/check/"
    title = "성경 통독 체크 - 2027 1년 1독 진도 기록·오늘 읽을 분량 | 십자가로세로"
    desc = "읽은 장을 눌러 기록하고 오늘 읽을 분량과 다음에 읽을 곳을 확인하세요. 구약·신약 진행률, 연속 읽기, 백업 코드까지. 가입 없이 무료입니다."
    faq = [("기록은 어디에 저장되나요?", "내 기기의 브라우저에만 저장됩니다. 서버로 보내지 않아 개인정보가 남지 않습니다. 브라우저 방문 기록을 지우면 통독 기록도 사라질 수 있으니 백업 코드를 만들어 두세요."),
           ("폰을 바꾸면 기록이 사라지나요?", "아래 “기록 옮기기·백업”에서 백업 코드나 링크를 만들어 새 기기에서 불러오면 읽은 장이 그대로 옮겨집니다."),
           ("계획보다 밀리면요?", "계획표대로 따라잡지 않아도 됩니다. “다음에 읽을 곳”은 아직 읽지 않은 첫 장부터 안내합니다."),
           ("1월 1일이 아니라 중간에 시작해도 되나요?", "됩니다. 아래 시작일을 바꾸거나 “오늘부터 시작하기”를 누르면 그날이 1일차가 됩니다.")]
    ld = jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "성경 통독 체크", "url": SITE + path, "applicationCategory": "LifestyleApplication", "operatingSystem": "Web",
                 "inLanguage": "ko", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, faq_ld(faq))
    h = page_head(title, desc, path, ld, image=SITE + "/images/og/reading.png")
    data = {"books": book_meta(), "ends": rd.ENDS, "start": rd.START.isoformat()}
    body = f"""<main class="r-wrap">
<p style="margin:0"><a href="/reading/">← 2027 성경 통독</a></p>
<h1>✅ 성경 통독 체크</h1>
<p class="r-sub">읽은 장을 눌러 기록하세요. 기록은 <b>이 기기의 브라우저에만</b> 저장됩니다.</p>
<div id="linkRestore" class="r-warn" style="display:none"><b>다른 기기에서 만든 백업 링크예요.</b><br>이 링크에는 <b id="linkN">0</b>장의 기록이 들어 있어요. 지금 기록을 이 내용으로 바꿀까요?<br>
<button class="r-btn main" id="btnLinkYes" type="button">불러오기</button><button class="r-btn sub" id="btnLinkNo" type="button">그만두기</button></div>
<div class="r-box today" id="todayBox"></div>
<div class="r-box next" id="nextBox" style="display:none"><div class="k" style="color:#556">다음에 읽을 곳 (아직 읽지 않은 첫 장부터)</div><div class="big" style="font-size:20px;font-weight:800;color:#0b3d73;margin:4px 0 8px" id="nextLabel"></div>
<button class="r-btn main" id="btnNext" type="button">여기까지 읽었어요</button></div>
<div class="r-box"><div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap"><b>전체 진행률</b><span id="nAll"></span></div>
<div class="r-prog"><i id="pAll"></i></div>
<div class="r-stats"><div><b id="sOT">0</b><span>구약 (장)</span></div><div><b id="sNT">0</b><span>신약 (장)</span></div><div><b id="sLeft">0</b><span>남은 장</span></div></div>
<div id="allDone" class="r-warn" style="display:none;margin-top:12px">🎉 <b>성경 전체를 읽었어요!</b> 수고하셨습니다. 하나님께 감사드려요.</div></div>
<h2>구약 39권</h2><div id="listOT"></div>
<h2>신약 27권</h2><div id="listNT"></div>
<h2 id="backup">기록 옮기기·백업</h2>
<div class="r-box"><p class="r-p" style="margin:0 0 8px">폰을 바꾸거나 브라우저 기록을 지우면 통독 기록이 사라질 수 있어요. <b>백업 코드</b>를 만들어 메모장·카카오톡 “나에게 보내기”에 저장해 두세요.</p>
<button class="r-btn main" id="btnMakeCode" type="button">백업 코드 만들기</button>
<div id="codeOut" style="display:none"><textarea class="r-code" id="codeBox" readonly></textarea>
<button class="r-mini" id="btnCopyCode" type="button">코드 복사</button> <button class="r-mini" id="btnCopyLink" type="button">링크로 복사</button></div>
<h3 style="font-size:16px;margin:16px 0 6px;color:#0b3d73">백업 코드로 불러오기</h3>
<textarea class="r-code" id="restoreBox" placeholder="CRS1.으로 시작하는 코드를 붙여넣으세요"></textarea>
<button class="r-btn sub" id="btnRestore" type="button">불러오기</button></div>
<div class="r-box"><b>설정</b><p class="r-p" style="margin:6px 0">통독 시작일 <input type="date" id="startDate" style="min-height:44px;font-size:16px;border:1px solid #bcd3f0;border-radius:10px;padding:0 10px;font-family:inherit"> (기본 2027-01-01 · 1일차)</p>
<button class="r-mini" id="btnReset" type="button">이 기기의 기록 모두 지우기</button></div>
<div class="r-warn"><b>홈 화면에 추가해 두면 편해요.</b> 폰 브라우저 메뉴의 “홈 화면에 추가”를 누르면 앱처럼 바로 열 수 있습니다. 아이폰 사파리는 오랫동안 열지 않으면 저장된 기록을 지울 수 있으니, 가끔 백업 코드를 만들어 두세요.</div>
<h2>통독 체크, 이렇게 쓰세요</h2>
<p>통독 체크는 읽은 장에 표시를 남기는 도구입니다. 책별 장 칸을 눌러 읽은 장을 표시하면 진행률과 연속 읽기 일수가 계산됩니다. 오늘 읽을 분량은 <a href="/reading/2027/">2027 통독표</a>를 기준으로 안내하고, 본문은 <a href="/bible/">성경 본문 읽기</a>에서 바로 읽을 수 있습니다.</p>
<p>하루를 놓쳤다고 포기하지 않아도 됩니다. 밀린 날은 주말에 몰아 읽거나, 그날 분량만 건너뛰고 다음 날부터 이어 가도 됩니다. 중요한 것은 완벽한 기록이 아니라 꾸준히 이어 가는 것입니다. 기록은 이 기기의 브라우저에만 저장되므로, 정기적으로 위의 <b>백업 코드</b>를 저장해 두면 기기를 바꿔도 이어 갈 수 있습니다.</p>
<p>교회에서 함께 읽는다면 <a href="/reading/church/">교회 새해 통독 꾸러미</a>의 진도 벽보와 참여표를 인쇄해 쓰세요. 개인 정보를 모으지 않아도 서로 격려하며 진도를 나눌 수 있습니다.</p>
<h2>자주 묻는 질문</h2>
{faq_html(faq)}
<p class="r-note">성경 본문은 제공하지 않습니다. 가지고 계신 성경으로 읽어 주세요. 날짜별 계획은 <a href="/reading/2027/">2027 통독표</a>에서 인쇄할 수 있고, 교회 단위로는 <a href="/reading/church/">교회 새해 통독 꾸러미</a>를 쓰세요.</p>
<div class="r-toast" id="rToast" role="status"></div>
</main>
<script>window.RD={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, tail(JS_CHECK)])


# ---------------------------------------------------------------- 2027 통독표
def table_page():
    path = "/reading/2027/"
    title = "2027 성경 통독표 1년 1독 - 날짜별 읽을 범위 무료 인쇄 | 십자가로세로"
    desc = "2027년 1월 1일부터 12월 31일까지 날짜별 성경 읽을 범위를 한눈에. 창세기에서 요한계시록까지 1년 1독 통독표를 A4 4장으로 무료 인쇄하세요."
    faq = [("A4 몇 장으로 인쇄되나요?", "4장입니다. 한 장에 3개월씩 들어가며, 흑백으로 인쇄해도 읽기 쉽게 만들었습니다. 브라우저의 인쇄 화면에서 “PDF로 저장”을 고르면 파일로도 받을 수 있습니다."),
           ("하루에 얼마나 읽나요?", "하루 평균 3장 남짓, 약 85절입니다. 절 수가 고르게 되도록 나눴고, 장을 중간에 자르지 않습니다."),
           ("교회 이름을 넣어 인쇄할 수 있나요?", "위의 이름 칸에 입력하면 화면에서 미리 볼 수 있고, 이용권이 있으면 인쇄물에 교회 이름이 들어갑니다."),
           ("중간부터 시작해도 되나요?", "됩니다. 표는 날짜별 안내일 뿐이므로, 시작한 날을 1일차로 삼으려면 통독 체크에서 시작일을 바꾸세요.")]
    ld = jsonld({"@context": "https://schema.org", "@type": "Article", "headline": "2027 성경 통독표 1년 1독", "description": desc, "inLanguage": "ko", "dateModified": bd.TODAY,
                 "author": {"@type": "Organization", "name": "십자가로세로"}, "publisher": {"@type": "Organization", "name": "십자가로세로", "url": SITE}, "mainEntityOfPage": SITE + path}, faq_ld(faq))
    h = page_head(title, desc, path, ld, image=SITE + "/images/og/reading.png", extra_css=PRINT_2027)
    rows = plan_rows()
    months = []
    for m in range(1, 13):
        trs = "".join(f'<tr class="{"sun" if dt.weekday() == 6 else ""}"><td class="d">{dt.month}/{dt.day}<small>{WD[dt.weekday()]}</small></td><td class="t">{esc(lab)}</td><td class="c"><i></i></td></tr>'
                      for d, dt, lab in rows if dt.month == m)
        months.append(f'<section class="mo" id="m{m}"><h3>{m}월</h3><table><tbody>{trs}</tbody></table></section>')
    sheets = "".join(f'<div class="mo-sheet">{sheet_head("2027 성경 통독표 (1년 1독)", f"{i*3+1}~{i*3+3}월 · 읽은 날 칸에 체크하세요 · 폰으로 체크: crossero.com/reading/check/")}<div class="mo-grid">{"".join(months[i*3:i*3+3])}</div></div>' for i in range(4))
    body = f"""<main class="r-wrap" style="max-width:1000px">
<p style="margin:0" class="noprint"><a href="/reading/">← 2027 성경 통독</a></p>
<h1 class="noprint">🗓️ 2027 성경 통독표 (1년 1독)</h1>
<p class="r-sub noprint">1월 1일 창세기 1장부터 12월 31일 요한계시록 22장까지. 하루 평균 3장 남짓(약 85절)이고, 일요일은 연한 분홍색으로 표시했습니다. <b>A4 4장</b>으로 인쇄됩니다.</p>
<div class="noprint">{church_bar()}
<button class="r-btn main" type="button" data-print="1" data-ga="reading_print_click" data-ga-label="table">🖨️ 인쇄하기 (A4 4장)</button>
<a class="r-btn sub" href="/reading/check/" data-ga="reading_table_to_check">✅ 폰으로 체크하기</a></div>
{sheets}
<div class="noprint">
<h2>이 표를 쓰는 방법</h2>
<p class="r-p">읽은 날 오른쪽 칸에 체크하세요. 하루를 놓쳤다면 표를 따라잡으려 하지 말고 <b>멈춘 자리부터 이어 읽으면</b> 됩니다. 날짜가 밀려도 한 해 안에 한 번 읽는다는 목표는 그대로입니다. 폰으로 기록하고 싶다면 <a href="/reading/check/">통독 체크</a>를 쓰세요. 이 표와 같은 계획을 따릅니다.</p>
<p class="r-p">성경 본문은 싣지 않았습니다. 어느 번역본으로 읽어도 장 구분은 같으니, 가지고 계신 성경으로 읽으세요. 교회 단위로 함께 읽는다면 <a href="/reading/church/">교회 새해 통독 꾸러미</a>를 확인해 보세요.</p>
<h2>자주 묻는 질문</h2>
{faq_html(faq)}
</div>
</main>"""
    return "\n".join([h, body, tail(JS_CHURCH)])


# ---------------------------------------------------------------- 교회 꾸러미
AD_SHORT = "2027년 새해에는 온 성도가 함께 성경 1독에 도전합니다. 하루 3장 남짓, 통독표는 교회 입구와 crossero.com/reading/church/ 에서 받으실 수 있습니다."
AD_VOICE = ("[광고 시간에 읽는 안내]\n"
            "새해부터 우리 교회는 온 성도가 함께 성경을 읽습니다. 1월 1일 창세기 1장에서 시작해 하루 3장 남짓, 12월 31일에 요한계시록을 마치는 1년 1독입니다. "
            "통독표는 교회 입구에 준비해 두었습니다. 처음부터 완벽하게 읽지 않아도 괜찮습니다. 하루를 놓쳤다면 멈춘 자리부터 이어 읽으시면 됩니다. "
            "스마트폰으로 기록하고 싶은 분은 주보에 있는 QR코드를 찍어 보세요.")
AD_CHAT = ("[단톡방·문자용]\n"
           "📖 2027 온 성도 성경 통독 시작합니다!\n"
           "1/1 창세기 1–3장부터, 하루 3장 남짓이에요.\n"
           "▶ 통독표·체크: crossero.com/reading/check/\n"
           "놓친 날이 있어도 괜찮아요. 멈춘 자리부터 이어 읽어요 🙏")


def church_page():
    path = "/reading/church/"
    title = "교회 새해 성경 통독 꾸러미 - 통독표·진도 벽보·참여표 무료 | 십자가로세로"
    desc = "교회·청년부·소그룹이 새해에 함께 성경 1독을 시작할 수 있는 꾸러미. 2027 통독표, 진도 벽보, 성도 참여표, 광고 문구, 운영 안내를 무료로 받으세요."
    faq = [("교회가 성도들의 통독 기록을 볼 수 있나요?", "아니요. 개인 기록은 각자 기기에만 저장되고 서버로 모이지 않습니다. 교회는 종이 참여표와 진도 벽보로 함께 읽는 분위기를 만듭니다. 개인정보를 모으지 않으므로 별도의 동의 절차가 필요하지 않습니다."),
           ("교회 이름을 넣어 인쇄하려면요?", "이름 칸에 입력하면 화면에서 미리 볼 수 있고, 이용권이 있으면 통독표·벽보·참여표 인쇄물에 교회 이름이 들어갑니다. 이름이 없어도 모든 자료는 무료로 인쇄할 수 있습니다."),
           ("벽보는 큰 종이에 뽑을 수 있나요?", "A4 가로 3장(구약 2장, 신약 1장)으로 만들었고, 복사 가게에서 A3나 더 큰 종이로 확대하면 벽보로 쓰기 좋습니다."),
           ("중간에 시작하는 교회도 쓸 수 있나요?", "쓸 수 있습니다. 통독표의 날짜는 안내일 뿐이니, 시작하는 주에 맞춰 “우리는 몇 월 며칠부터”라고 안내하시면 됩니다."),
           ("본문을 같이 나눠 줄 수 있나요?", "이 꾸러미에는 성경 본문이 들어 있지 않습니다. 성도들이 각자 가진 성경으로 읽습니다.")]
    ld = jsonld({"@context": "https://schema.org", "@type": "HowTo", "name": "교회에서 새해 성경 통독 시작하기", "description": desc, "inLanguage": "ko",
                 "step": [{"@type": "HowToStep", "name": n, "text": t} for n, t in [
                     ("통독표 준비", "2027 통독표를 A4 4장으로 인쇄해 입구에 둡니다."), ("진도 벽보 붙이기", "벽보 3장을 인쇄해 게시판에 붙이고 매주 함께 읽은 장까지 칠합니다."),
                     ("참여표 돌리기", "성도 참여표에 이름을 적고 매달 체크합니다."), ("광고하기", "주보와 광고 시간에 안내 문구로 알립니다.")]]}, faq_ld(faq))
    h = page_head(title, desc, path, ld, image=SITE + "/images/og/reading.png")
    body = f"""<main class="r-wrap">
<p style="margin:0"><a href="/reading/">← 2027 성경 통독</a></p>
<h1>⛪ 교회 새해 통독 꾸러미</h1>
<p class="r-sub">새해에 교회·청년부·소그룹이 <b>함께 성경 1독</b>을 시작할 수 있도록 인쇄물과 안내 문구를 한 곳에 모았습니다. 가입 없이 무료로 쓰고, 성도들의 개인 기록은 어디에도 모으지 않습니다.</p>
<div class="r-bar"><span>🆓 무료</span><span>🖨️ A4 인쇄</span><span>🔒 개인정보 수집 없음</span></div>
{church_bar()}
<h2>꾸러미 구성</h2>
<div class="r-grid">
<a class="r-card" href="/reading/2027/" data-ga="reading_church_click" data-ga-label="table"><i>🗓️</i><b>① 2027 통독표</b><span>날짜별 읽을 범위. A4 4장. 입구에 두고 가져가게 해요.</span></a>
<a class="r-card" href="/reading/church/wall/" data-ga="reading_church_click" data-ga-label="wall"><i>🧱</i><b>② 진도 벽보</b><span>66권 전체 장 칸. 게시판에 붙이고 함께 읽은 장을 칠해 가요.</span></a>
<a class="r-card" href="/reading/church/members/" data-ga="reading_church_click" data-ga-label="members"><i>📋</i><b>③ 성도 참여표</b><span>이름과 월별 체크칸. 소그룹이 서로 격려하며 써요.</span></a>
<a class="r-card" href="/reading/calendar/" data-ga="reading_church_click" data-ga-label="calendar"><i>📅</i><b>④ 말씀·통독 달력</b><span>교회 이름과 사진을 넣은 2027 월별 달력.</span></a>
<a class="r-card" href="/flyer/?e=dawn" data-ga="reading_church_click" data-ga-label="flyer"><i>🖨️</i><b>⑤ 신년 특새 전단지</b><span>신년 특별새벽기도회 주보 삽입 광고. 교회 이름만 바꿔 인쇄.</span></a>
</div>
<h2>광고·안내 문구 (복사해서 쓰세요)</h2>
<div class="r-box"><b>주보에 한 줄</b><p class="r-p" id="ad1" style="margin:6px 0">{esc(AD_SHORT)}</p><button class="r-mini" type="button" data-copy="ad1">복사</button></div>
<div class="r-box"><b>광고 시간에 읽을 말</b><p class="r-p" id="ad2" style="margin:6px 0;white-space:pre-line">{esc(AD_VOICE)}</p><button class="r-mini" type="button" data-copy="ad2">복사</button></div>
<div class="r-box"><b>단톡방·문자</b><p class="r-p" id="ad3" style="margin:6px 0;white-space:pre-line">{esc(AD_CHAT)}</p><button class="r-mini" type="button" data-copy="ad3">복사</button></div>
<div class="r-box" style="display:flex;gap:14px;align-items:center;flex-wrap:wrap"><img src="/images/reading/qr-check.svg" alt="통독 체크 QR코드" width="110" height="110" style="background:#fff;border:1px solid #dbe6f3;border-radius:8px">
<div style="flex:1 1 200px"><b>통독 체크 QR코드</b><p class="r-p" style="margin:4px 0">폰으로 통독 체크를 열어 줍니다. 마우스 오른쪽 버튼으로 이미지를 저장해 주보나 포스터에 넣으세요. 모든 인쇄물 상단에도 들어 있습니다.</p></div></div>
<h2>이렇게 운영해 보세요</h2>
<ol class="r-p" style="padding-left:22px">
<li><b>시작 2~3주 전</b>: 주보·광고로 알리고 통독표와 참여표를 입구에 둡니다.</li>
<li><b>새해 첫 주</b>: 벽보를 붙이고, 1월 1일 창세기 1장부터 함께 시작한다고 선포합니다.</li>
<li><b>매주 한 번</b>: 소그룹이나 예배 전에 “이번 주 읽은 곳에서 마음에 남은 구절 하나”를 한 문장씩 나눕니다. 진도 점검보다 나눔이 오래갑니다.</li>
<li><b>벽보는 한 주에 한 번</b>: 계획표 기준으로 그 주까지의 장을 칠해, 교회 전체가 어디쯤 왔는지 보여 줍니다.</li>
<li><b>뒤처진 분에게</b>: “따라잡으세요” 대신 “멈춘 자리부터 이어 읽으시면 됩니다”라고 말해 주세요. 부담이 줄어야 끝까지 갑니다.</li>
<li><b>분기마다 감사 나눔</b>: 3·6·9월 말에 함께 읽은 책(예: 모세오경 완독)을 기념하는 시간을 가집니다.</li>
</ol>
<h2>개인정보는 어떻게 되나요?</h2>
<p class="r-p">통독 체크는 각자의 기기에만 기록되고 서버로 보내지지 않습니다. 참여표는 종이이므로 교회에서 직접 보관합니다. 종교 관련 정보는 법에서 특별히 보호하는 정보라, 이 꾸러미는 교회가 성도의 신앙 기록을 온라인에 모으지 않도록 설계했습니다.</p>
<h2>자주 묻는 질문</h2>
{faq_html(faq)}
<p class="r-note">성경 본문은 포함하지 않습니다. 자료는 교회·모임 안에서 자유롭게 인쇄해 쓰실 수 있습니다. 개인 통독은 <a href="/reading/check/">통독 체크</a>에서 시작하세요.</p>
</main>"""
    return "\n".join([h, body, tail(JS_CHURCH)])


def wall_page():
    path = "/reading/church/wall/"
    title = "성경 통독 진도 벽보(66권 장 칸) | 십자가로세로"
    desc = "성경 66권 1,189장을 칸으로 만든 통독 진도 벽보. A4 가로 3장으로 인쇄해 교회 게시판에 붙이고 함께 읽은 장을 칠해 가세요."
    h = page_head(title, desc, path, "", noindex=True, extra_css=PRINT_WALL)

    def book_block(b):
        boxes = "".join(f"<i>{c}</i>" for c in range(1, b["ch"] + 1))
        return f'<div class="wb"><b>{esc(b["name"])}</b><div>{boxes}</div></div>'
    ot1 = [b for b in rd.BOOKS if b["i"] <= 17]
    ot2 = [b for b in rd.BOOKS if 18 <= b["i"] <= 39]
    nt = [b for b in rd.BOOKS if b["nt"]]
    pages = []
    for cls, name, books in (("", "구약 1 (창세기~에스더)", ot1), ("", "구약 2 (욥기~말라기)", ot2), ("wall-nt", "신약 (마태복음~요한계시록)", nt)):
        pages.append(f'<section class="wall-pg {cls}">{sheet_head("성경 통독 진도 벽보", name + " · 함께 읽은 장은 색칠하거나 스티커를 붙이세요")}<div class="wall-cols">{"".join(book_block(b) for b in books)}</div></section>')
    body = f"""<main class="r-wrap" style="max-width:1100px">
<p style="margin:0" class="noprint"><a href="/reading/church/">← 교회 새해 통독 꾸러미</a></p>
<h1 class="noprint">🧱 성경 통독 진도 벽보</h1>
<p class="r-sub noprint">66권 1,189장을 칸으로 만들었습니다. <b>A4 가로 3장</b>(구약 2장, 신약 1장)으로 인쇄되고, 복사 가게에서 A3 이상으로 확대하면 벽보로 쓰기 좋습니다. 매주 함께 읽은 장까지 칠해 가세요.</p>
<div class="noprint">{church_bar()}<button class="r-btn main" type="button" data-print="1" data-ga="reading_print_click" data-ga-label="wall">🖨️ 인쇄하기 (A4 가로 3장)</button>
<p class="r-note">인쇄 창에서 용지를 <b>A4, 가로</b>로, 배율은 <b>100%</b>로 해 주세요.</p></div>
{"".join(pages)}
</main>"""
    return "\n".join([h, body, tail(JS_CHURCH)])


def members_page():
    path = "/reading/church/members/"
    title = "성경 통독 성도 참여표 | 십자가로세로"
    desc = "교회·소그룹이 함께 성경 1독을 할 때 쓰는 종이 참여표. 이름과 월별 체크칸을 A4 한 장에 담았습니다."
    h = page_head(title, desc, path, "", noindex=True, extra_css=PRINT_MEM)
    ths = "".join(f"<th>{m}월</th>" for m in range(1, 13))
    rows = "".join(f'<tr><td style="width:7mm">{n}</td><td></td>{"".join(["<td class=cb></td>"] * 12)}<td style="width:20mm"></td></tr>' for n in range(1, 26))
    body = f"""<main class="r-wrap" style="max-width:900px">
<p style="margin:0" class="noprint"><a href="/reading/church/">← 교회 새해 통독 꾸러미</a></p>
<h1 class="noprint">📋 성경 통독 성도 참여표</h1>
<p class="r-sub noprint">이름을 적고, 그달 계획대로 읽었으면 칸에 체크하세요. 완독하면 마지막 칸에 날짜를 적습니다. 한 장에 25명이며, 복사해서 쓰세요. 이 표는 종이로만 쓰이며 온라인에 기록되지 않습니다.</p>
<div class="noprint">{church_bar()}<button class="r-btn main" type="button" data-print="1" data-ga="reading_print_click" data-ga-label="members">🖨️ 인쇄하기 (A4)</button></div>
<section class="wall-pg">{sheet_head("2027 온 성도 성경 통독 참여표", "이름 · 달마다 읽은 달에 체크 · 완독하면 날짜 기록")}
<table class="mem"><thead><tr><th>번호</th><th>이름</th>{ths}<th>완독일</th></tr></thead><tbody>{rows}</tbody></table></section>
</main>"""
    return "\n".join([h, body, tail(JS_CHURCH)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- READING-START -->.*?<!-- READING-END -->", "", s, flags=re.S)
    urls = ["/reading/", "/reading/check/", "/reading/2027/", "/reading/church/"]
    block = "\n  <!-- READING-START -->\n" + "".join(
        f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n" for u in urls) + "  <!-- READING-END -->\n"
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    pages = {"": hub_page(), "check": check_page(), "2027": table_page(), "church": church_page(), "church/wall": wall_page(), "church/members": members_page()}
    for sub, html in pages.items():
        d = os.path.join(ROOT, "reading", *sub.split("/")) if sub else os.path.join(ROOT, "reading")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    update_sitemap()
    print("통독 페이지 생성:", len(pages), "개")
    import build_calendar
    build_calendar.main()


if __name__ == "__main__":
    main()
