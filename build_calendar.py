# -*- coding: utf-8 -*-
"""2027 말씀·통독 달력 페이지(/reading/calendar/). 실행: python3 build_calendar.py
월별 A4 한 장: 위쪽 말씀카드 사진+이달의 말씀(개역한글), 아래 날짜 칸에 그날 통독 분량·공휴일·교회 절기.
무료: 기본 사진·말씀으로 한 달씩 인쇄. 이용권: 달마다 사진(갤러리·내 사진)·말씀 고르기, 교회 이름, 12달 묶음 인쇄.
공휴일은 한국천문연구원 월력요항 2027 자료(2026-06-30 생성본) 기준."""
import datetime
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import reading_data as rd
from verse_lib import KO_BOOKS, load_text

SHORT = ["창", "출", "레", "민", "신", "수", "삿", "룻", "삼상", "삼하", "왕상", "왕하", "대상", "대하", "스", "느", "에", "욥", "시", "잠", "전", "아", "사", "렘", "애", "겔",
         "단", "호", "욜", "암", "옵", "욘", "미", "나", "합", "습", "학", "슥", "말", "마", "막", "눅", "요", "행", "롬", "고전", "고후", "갈", "엡", "빌", "골", "살전", "살후",
         "딤전", "딤후", "딛", "몬", "히", "약", "벧전", "벧후", "요일", "요이", "요삼", "유", "계"]
assert len(SHORT) == 66

HOL = {  # 2027 공휴일·대체공휴일 (한국천문연구원 월력요항 2027)
    "1-1": "신정", "2-6": "설날 연휴", "2-7": "설날", "2-8": "설날 연휴", "2-9": "대체공휴일", "3-1": "삼일절", "5-1": "노동절", "5-3": "대체공휴일",
    "5-5": "어린이날", "5-13": "부처님오신날", "6-6": "현충일", "7-17": "제헌절", "7-19": "대체공휴일", "8-15": "광복절", "8-16": "대체공휴일",
    "9-14": "추석 연휴", "9-15": "추석", "9-16": "추석 연휴", "10-3": "개천절", "10-4": "대체공휴일", "10-9": "한글날", "10-11": "대체공휴일",
    "12-25": "성탄절", "12-27": "대체공휴일",
}
EV = {  # 교회 절기(교단·교회에 따라 날짜가 다를 수 있음)
    "3-21": "종려주일", "3-26": "성금요일", "3-28": "부활절", "5-16": "성령강림절", "7-4": "맥추감사주일", "11-21": "추수감사주일", "11-28": "대림절", "12-31": "송구영신",
}
PHOTOS = ["snow2", "sunriseb1", "flower4", "flower7", "field7", "sea6", "lake2", "fieldb1", "field1", "autumn2", "autumn6", "snow5"]
VERSES = [("고린도후서", 5, 17), ("요한일서", 4, 19), ("요한복음", 11, 25), ("전도서", 3, 1), ("시편", 133, 1), ("시편", 46, 1),
          ("시편", 23, 1), ("시편", 121, 2), ("시편", 136, 1), ("갈라디아서", 6, 9), ("데살로니가전서", 5, 18), ("누가복음", 2, 11)]


def short_label(s, e):
    parts = []
    bi, c = rd.CHAPTERS[s]
    cur = [bi, c, c]
    for k in range(s + 1, e + 1):
        b2, c2 = rd.CHAPTERS[k]
        if b2 == cur[0]:
            cur[2] = c2
        else:
            parts.append(tuple(cur))
            cur = [b2, c2, c2]
    parts.append(tuple(cur))
    out = []
    for b, a, z in parts:
        nm = SHORT[b - 1]
        if rd.BOOKS[b - 1]["ch"] == 1:
            out.append(nm)
        elif a == z:
            out.append(f"{nm} {a}")
        else:
            out.append(f"{nm} {a}–{z}")
    return " · ".join(out)


def config():
    t = load_text()
    plan = []
    for d in range(1, rd.DAYS + 1):
        s, e = rd.day_range(d)
        plan.append(short_label(s, e))
    verses = []
    for n, c, v in VERSES:
        verses.append({"t": t[(KO_BOOKS.index(n) + 1, c, v)], "r": f"{n} {c}:{v}"})
    return {"plan": plan, "hol": HOL, "ev": EV, "photos": PHOTOS, "verses": verses}


CAL_CSS = """
.cal-wrap{max-width:900px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.cal-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.cal-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.cal-tabs{display:grid;grid-template-columns:repeat(12,1fr);gap:6px;margin:12px 0}
.cal-tabs button{min-height:44px;border:1px solid #bcd3f0;background:#fff;border-radius:10px;font-size:15px;font-weight:700;color:#0b3d73;cursor:pointer;font-family:inherit}
.cal-tabs button[aria-pressed=true]{background:#0073e6;border-color:#0073e6;color:#fff}
.cal-main{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:18px;align-items:start}
.cal-side{position:sticky;top:60px}
.cal-panel{border:1px solid #dbe6f3;border-radius:14px;padding:14px;background:#fff;margin:0 0 12px}
.cal-panel h3{font-size:16px;margin:0 0 8px;color:#0b3d73}
.cal-panel select,.cal-panel input[type=text],.cal-panel textarea{width:100%;box-sizing:border-box;min-height:42px;border:1px solid #bcd3f0;border-radius:10px;padding:8px 10px;font-size:15px;font-family:inherit;margin:0 0 8px}
.cal-ph{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;max-height:300px;overflow:auto;margin:0 0 8px}
.cal-ph button{padding:0;border:2px solid transparent;border-radius:8px;background:none;cursor:pointer;overflow:hidden;aspect-ratio:4/3}
.cal-ph button[aria-pressed=true]{border-color:#0073e6}.cal-ph img{width:100%;height:100%;object-fit:cover;display:block}
.cal-lock{background:#fffaf0;border:1px solid #f0e2bd;border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.75;color:#6b4a00}
.cal-lock a{font-weight:700}
.cal-sheet{container-type:inline-size;position:relative;width:100%;aspect-ratio:194/281;display:flex;flex-direction:column;background:#fff;border:1px solid #cfd8e6;border-radius:6px;overflow:hidden;box-shadow:0 4px 18px rgba(0,0,0,.08)}
@media screen{.cal-sheet:not(.on){display:none}}
.cal-top{position:relative;flex:0 0 38%;background:#dbe4ef;overflow:hidden}
.cal-top img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.cal-top{background-size:cover;background-position:center}
.cal-ov{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:space-between;padding:3.2cqw 4cqw;color:#fff;background:linear-gradient(180deg,rgba(0,0,0,.28) 0,rgba(0,0,0,0) 38%,rgba(0,0,0,.62) 100%);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.cal-mo{display:flex;align-items:baseline;gap:2cqw;text-shadow:0 1px 4px rgba(0,0,0,.45)}
.cal-mo b{font-size:11cqw;line-height:1;font-weight:800}.cal-mo span{font-size:2.6cqw;letter-spacing:.3cqw;opacity:.95}
.cal-v{text-shadow:0 1px 5px rgba(0,0,0,.6);word-break:keep-all}
.cal-v p{margin:0;font-size:3cqw;line-height:1.55;font-weight:700}.cal-v cite{display:block;font-style:normal;font-size:2.2cqw;margin-top:1cqw;opacity:.95}
.cal-sheet.lite .cal-top img{opacity:.5}
.cal-sheet.lite .cal-ov{color:#12304f;background:linear-gradient(180deg,rgba(255,255,255,0) 40%,rgba(255,255,255,.78) 100%)}
.cal-sheet.lite .cal-mo,.cal-sheet.lite .cal-v{text-shadow:none}
.cal-grid{flex:1 1 auto;display:grid;grid-template-columns:repeat(7,1fr);grid-template-rows:auto;grid-auto-rows:1fr;padding:1.6cqw 2cqw 0}
.cal-grid .hd{font-size:2.3cqw;font-weight:700;text-align:center;padding:.8cqw 0;color:#33506e;border-bottom:.3cqw solid #0b3d73}
.cal-grid .hd.sun{color:#c0392b}.cal-grid .hd.sat{color:#1565c0}
.cal-body{display:contents}
.cd{border-bottom:.2cqw solid #d9e2ee;border-right:.2cqw solid #eef2f7;padding:.7cqw .9cqw;min-height:0;overflow:hidden}
.cd:nth-child(7n+8){border-left:0}
.cd i{display:block;font-style:normal;font-size:2.8cqw;font-weight:800;color:#222;line-height:1.1}
.cd em{display:block;font-style:normal;font-size:1.55cqw;line-height:1.2;color:#c0392b;font-weight:700;margin-top:.2cqw}
.cd em.ev{color:#6a3ab5}
.cd span{display:block;font-size:1.75cqw;line-height:1.25;color:#34506e;margin-top:.3cqw;word-break:keep-all}
.cd.sun i,.cd.hol i{color:#c0392b}.cd.sat i{color:#1565c0}
.cal-foot{flex:0 0 auto;display:flex;justify-content:space-between;gap:2cqw;align-items:center;padding:1.2cqw 3cqw 1.6cqw;font-size:1.8cqw;color:#667;border-top:.2cqw solid #d9e2ee}
.cal-foot .cname{font-weight:800;color:#0b3d73;font-size:2.4cqw}.cal-foot .cr{flex:1;text-align:center;opacity:.85}
.cal-acts{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.cal-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
.hol-table td,.hol-table th{font-size:14.5px}
@media(max-width:820px){.cal-main{grid-template-columns:1fr}.cal-side{position:static}.cal-tabs{grid-template-columns:repeat(6,1fr)}}
@media print{
  @page{size:A4 portrait;margin:8mm}
  html,body{width:194mm}
  .cal-wrap{max-width:none;padding:0}
  .cal-main{display:block}.cal-side{display:none!important}
  .cal-sheet{width:194mm;height:281mm;aspect-ratio:auto;border:0;border-radius:0;box-shadow:none;break-after:page;page-break-after:always}
  .cal-sheet:last-of-type{break-after:auto;page-break-after:auto}
  body[data-pm=one] .cal-sheet:not(.on){display:none!important}
  .cal-top,.cal-top img,.cal-ov{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  /* 아이폰 인쇄에서 사진(img)이 검게 나오는 문제(2026-12-19 만두 제보): 아이폰에서는 같은 사진을 배경으로 인쇄 */
  html.ios .cal-top img{visibility:hidden}
  html.ios .cal-sheet.lite .cal-top::before{content:'';position:absolute;inset:0;background:rgba(255,255,255,.5)}
  body:not(.has-pass) .cname{display:none!important}
}
"""

JS_CAL = r"""
(function(){
  var D=window.CAL,KEY='crs_cal_v1',S={m:{},lite:false},PH={},LIST=[],cur=1;
  try{var s0=JSON.parse(localStorage.getItem(KEY));if(s0&&s0.m)S=s0;}catch(e){}
  var pass=false;try{pass=!!(typeof checkAuthStatus==='function'&&checkAuthStatus());}catch(e){}
  var UP={};
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function toast(m){var t=$('rToast');t.textContent=m;t.style.display='block';clearTimeout(toast.h);toast.h=setTimeout(function(){t.style.display='none';},2800);}
  function cfg(m){return pass?(S.m[m]||{}):{};}
  function photoId(m){return cfg(m).photo||D.photos[m-1];}
  function verse(m){var c=cfg(m);return c.v?{t:c.v,r:c.r||''}:D.verses[m-1];}
  var MON=['JANUARY','FEBRUARY','MARCH','APRIL','MAY','JUNE','JULY','AUGUST','SEPTEMBER','OCTOBER','NOVEMBER','DECEMBER'];
  function sheetHtml(m){
    var first=new Date(2027,m-1,1).getDay(),n=new Date(2027,m,0).getDate(),h='',i,d,k,dow,day,hol,ev,plan,cls;
    var hd=['일','월','화','수','목','금','토'];
    for(i=0;i<7;i++)h+='<div class="hd '+(i===0?'sun':i===6?'sat':'')+'">'+hd[i]+'</div>';
    for(i=0;i<first;i++)h+='<div class="cd"></div>';
    for(d=1;d<=n;d++){
      dow=(first+d-1)%7;k=m+'-'+d;hol=D.hol[k];ev=D.ev[k];
      day=Math.round((Date.UTC(2027,m-1,d)-Date.UTC(2027,0,1))/864e5);plan=D.plan[day]||'';
      cls='cd'+(dow===0?' sun':dow===6?' sat':'')+(hol?' hol':'');
      h+='<div class="'+cls+'"><i>'+d+'</i>'+(hol?'<em>'+hol+'</em>':'')+(ev?'<em class="ev">'+ev+'</em>':'')+'<span>'+esc(plan)+'</span></div>';
    }
    return '<div class="cal-top"><img alt="" decoding="sync"><div class="cal-ov"><div class="cal-mo"><b>'+m+'</b><span>2027 '+MON[m-1]+'</span></div>'+
      '<div class="cal-v"><p></p><cite></cite></div></div></div><div class="cal-grid">'+h+'</div>'+
      '<div class="cal-foot"><span class="cname"></span><span class="cr"></span><span>crossero.com · 말씀·통독 달력</span></div>';
  }
  var box=$('calSheets'),m;
  for(m=1;m<=12;m++){var sh=document.createElement('section');sh.className='cal-sheet';sh.id='sh'+m;sh.setAttribute('data-m',m);sh.innerHTML=sheetHtml(m);box.appendChild(sh);}
  function credit(p){return p?('사진: '+p.artist+' · '+p.lic+' · Wikimedia Commons'):'';}
  function fillSheet(m){
    var sh=$('sh'+m),id=photoId(m),p=PH[id],v=verse(m),img=sh.querySelector('img'),src=UP[m]&&cfg(m).up?UP[m]:'/images/studio/'+id+'.jpg';
    if(img.getAttribute('data-s')!==src){img.setAttribute('data-s',src);img.removeAttribute('src');}
    if(sh.classList.contains('on')||sh.getAttribute('data-load')){if(img.getAttribute('src')!==src)img.src=src;}
    if(img.getAttribute('src')){var tp=sh.querySelector('.cal-top');var bg='url("'+img.getAttribute('src')+'")';if(tp.style.backgroundImage!==bg)tp.style.backgroundImage=bg;}
    sh.querySelector('.cal-v p').textContent=v.t?'“'+v.t+'”':'';sh.querySelector('.cal-v cite').textContent=v.r;
    sh.querySelector('.cr').textContent=(UP[m]&&cfg(m).up)?'':credit(p);
    sh.classList.toggle('lite',!!S.lite);
    var nm=$('cn')?$('cn').value.trim():'';sh.querySelector('.cname').textContent=nm;
  }
  try{if(/iP(hone|ad|od)/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1))document.documentElement.classList.add('ios');}catch(e){}
  function loadImg(m){var sh=$('sh'+m);sh.setAttribute('data-load','1');fillSheet(m);var im=sh.querySelector('img');return new Promise(function(res){var dec=function(){if(im.decode)im.decode().then(res,res);else res();};if(im.complete&&im.naturalWidth)return dec();im.onload=dec;im.onerror=function(){res();};setTimeout(res,8000);});}
  function fillAll(){for(var q=1;q<=12;q++)fillSheet(q);}
  function show(mm){
    cur=mm;var q,b=document.querySelectorAll('#calTabs button');
    for(q=0;q<b.length;q++)b[q].setAttribute('aria-pressed',(q+1)===mm?'true':'false');
    for(q=1;q<=12;q++)$('sh'+q).classList.toggle('on',q===mm);
    fillSheet(mm);renderPanel();
  }
  var tabs=$('calTabs');for(m=1;m<=12;m++){var b=document.createElement('button');b.type='button';b.textContent=m+'월';b.setAttribute('data-m',m);b.setAttribute('aria-pressed','false');tabs.appendChild(b);}
  tabs.addEventListener('click',function(e){var t=e.target;if(t.tagName==='BUTTON'){show(+t.getAttribute('data-m'));track('calendar_month',{m:+t.getAttribute('data-m')});}});
  // 편집 패널(이용권)
  var theme='all';
  function setCfg(mm,o){if(!S.m[mm])S.m[mm]={};for(var k in o){if(o[k]===null)delete S.m[mm][k];else S.m[mm][k]=o[k];}save();fillSheet(mm);renderPanel(true);}
  function renderPanel(keep){
    var el=$('calPanel');
    if(!pass){el.innerHTML='<div class="cal-lock">🔒 <b>이용권</b>이 있으면 달마다 <b>사진(말씀카드 사진 270장·내 사진)</b>과 <b>말씀</b>을 직접 고르고, 교회 이름을 넣고, <b>12달을 한꺼번에</b> 인쇄할 수 있어요. 지금은 기본 사진·말씀으로 한 달씩 인쇄돼요.<br><a href="/support.html#pass" data-ga="calendar_to_support">이용권 안내 보기 →</a></div>';return;}
    if(keep&&$('calVerseT')&&document.activeElement&&/^(calVerseT|calVerseR)$/.test(document.activeElement.id)){return;}
    var c=cfg(cur),h='<div class="cal-panel"><h3>'+cur+'월 사진</h3><select id="calTheme" aria-label="사진 주제"><option value="all">전체 '+LIST.length+'장</option>';
    var th=(window.CALTH||{}),k;for(k in th)h+='<option value="'+k+'"'+(k===theme?' selected':'')+'>'+th[k]+'</option>';
    h+='</select><div class="cal-ph" id="calPh">';
    LIST.filter(function(p){return theme==='all'||p.theme===theme;}).forEach(function(p){h+='<button type="button" data-id="'+p.id+'" aria-pressed="'+((!c.up&&photoId(cur)===p.id)?'true':'false')+'" aria-label="'+p.id+'"><img loading="lazy" alt="" src="/images/studio/'+p.id+'_t.jpg"></button>';});
    h+='</div><label class="r-mini" style="display:inline-block;margin:0 6px 6px 0;cursor:pointer">📷 내 사진 올리기<input id="calUp" type="file" accept="image/*" style="display:none"></label><button class="r-mini" id="calPhReset" type="button">기본 사진</button>'+
      '<p class="cal-note" style="margin:6px 0 0">내 사진은 이 기기 안에서만 쓰이고 올라가지 않아요. 교회가 올린 사진의 사용 권한은 올리는 분에게 있습니다.</p></div>'+
      '<div class="cal-panel"><h3>'+cur+'월 말씀</h3><textarea id="calVerseT" rows="3" placeholder="말씀 본문을 붙여 넣으세요">'+esc(c.v!==undefined?c.v:D.verses[cur-1].t)+'</textarea><input id="calVerseR" type="text" placeholder="출처 예: 시편 23:1" value="'+esc(c.v!==undefined?(c.r||''):D.verses[cur-1].r)+'">'+
      '<button class="r-mini" id="calVReset" type="button">기본 말씀</button><p class="cal-note" style="margin:6px 0 0">기본 말씀은 개역한글입니다. 다른 번역본을 쓰려면 해당 번역본의 이용 조건을 확인해 주세요.</p></div>';
    el.innerHTML=h;
  }
  $('calPanel').addEventListener('click',function(e){
    var t=e.target.closest?e.target.closest('button'):null;if(!t)return;
    if(t.getAttribute('data-id')){setCfg(cur,{photo:t.getAttribute('data-id'),up:null});UPoff(cur);track('calendar_photo',{});}
    else if(t.id==='calPhReset'){setCfg(cur,{photo:null,up:null});UPoff(cur);}
    else if(t.id==='calVReset'){setCfg(cur,{v:null,r:null});}
  });
  function UPoff(mm){delete UP[mm];}
  $('calPanel').addEventListener('change',function(e){
    var t=e.target;
    if(t.id==='calTheme'){theme=t.value;renderPanel();}
    else if(t.id==='calUp'&&t.files&&t.files[0]){UP[cur]=URL.createObjectURL(t.files[0]);setCfg(cur,{up:1});track('calendar_upload',{});toast('내 사진을 넣었어요. 새로 고치면 다시 골라야 해요');}
  });
  $('calPanel').addEventListener('input',function(e){
    var t=e.target;if(t.id==='calVerseT'||t.id==='calVerseR'){
      if(!S.m[cur])S.m[cur]={};S.m[cur].v=$('calVerseT').value;S.m[cur].r=$('calVerseR').value;save();fillSheet(cur);}
  });
  $('calLite').checked=!!S.lite;
  $('calLite').addEventListener('change',function(){S.lite=this.checked;save();fillAll();});
  if($('cn'))$('cn').addEventListener('input',function(){setTimeout(fillAll,0);});

  // 스마트폰 배경화면 이미지(이용권)
  function wrap(x,t,maxW){var w=t.split(' '),l=[],cur='',i;for(i=0;i<w.length;i++){var tr=cur?cur+' '+w[i]:w[i];if(x.measureText(tr).width>maxW&&cur){l.push(cur);cur=w[i];}else cur=tr;}if(cur)l.push(cur);return l;}
  function rr(x,a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath();}
  function drawWall(mm,W,H,showPlan){
    return new Promise(function(res){
      var id=photoId(mm),p=PH[id],up=UP[mm]&&cfg(mm).up,src=up?UP[mm]:'/images/studio/'+id+'.jpg',im=new Image();
      function go(){
        var c=document.createElement('canvas');c.width=W;c.height=H;var x=c.getContext('2d'),F='"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
        if(im.naturalWidth){var sc=Math.max(W/im.naturalWidth,H/im.naturalHeight),iw=im.naturalWidth*sc,ih=im.naturalHeight*sc;x.drawImage(im,(W-iw)/2,(H-ih)/2,iw,ih);}else{x.fillStyle='#1d3557';x.fillRect(0,0,W,H);}
        var g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(0,0,0,.30)');g.addColorStop(.35,'rgba(0,0,0,.42)');g.addColorStop(1,'rgba(0,0,0,.62)');x.fillStyle=g;x.fillRect(0,0,W,H);
        x.textAlign='center';x.fillStyle='#fff';x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=W*.01;
        var u=W/1170,y=H*.27;
        x.font='800 '+(150*u)+'px '+F;x.fillText(mm+'월',W/2,y);
        x.font='600 '+(34*u)+'px '+F;x.globalAlpha=.9;x.fillText('2027 '+MON[mm-1],W/2,y+50*u);x.globalAlpha=1;
        var v=verse(mm);x.font='700 '+(46*u)+'px '+F;var lines=wrap(x,v.t?'“'+v.t+'”':'',W*.78),ly=y+135*u;
        for(var i=0;i<lines.length&&i<5;i++)x.fillText(lines[i],W/2,ly+i*66*u);
        x.font='500 '+(34*u)+'px '+F;x.globalAlpha=.92;x.fillText(v.r||'',W/2,ly+Math.min(lines.length,5)*66*u+30*u);x.globalAlpha=1;x.shadowBlur=0;
        // 달력 카드
        var first=new Date(2027,mm-1,1).getDay(),n=new Date(2027,mm,0).getDate(),rows=Math.ceil((first+n)/7),pw=W*.9,px=(W-pw)/2,cw=pw/7;
        var hh=64*u,rh=Math.min(showPlan?150*u:110*u,(H*.93-(ly+Math.min(lines.length,5)*66*u+90*u)-hh)/rows),py=H*.93-(hh+rh*rows)-60*u,ph=hh+rh*rows+16*u;
        if(py<ly+Math.min(lines.length,5)*66*u+70*u)py=ly+Math.min(lines.length,5)*66*u+70*u;
        x.fillStyle='rgba(255,255,255,.88)';rr(x,px,py,pw,ph,36*u);x.fill();
        var hd=['일','월','화','수','목','금','토'],k,d,dow,r;
        x.font='700 '+(30*u)+'px '+F;for(k=0;k<7;k++){x.fillStyle=k===0?'#c0392b':k===6?'#1565c0':'#33506e';x.fillText(hd[k],px+cw*k+cw/2,py+hh*.7);}
        x.strokeStyle='rgba(11,61,115,.35)';x.lineWidth=2*u;x.beginPath();x.moveTo(px+20*u,py+hh);x.lineTo(px+pw-20*u,py+hh);x.stroke();
        for(d=1;d<=n;d++){
          dow=(first+d-1)%7;r=Math.floor((first+d-1)/7);var cx=px+cw*dow+cw/2,cy=py+hh+rh*r,hol=D.hol[mm+'-'+d];
          x.fillStyle=(dow===0||hol)?'#c0392b':dow===6?'#1565c0':'#1b2b3f';x.font='800 '+(40*u)+'px '+F;x.fillText(d,cx,cy+48*u);
          if(showPlan){var pl=D.plan[Math.round((Date.UTC(2027,mm-1,d)-Date.UTC(2027,0,1))/864e5)]||'';x.fillStyle='#34506e';x.font='600 '+(23*u)+'px '+F;
            var parts=pl.split(' · ');if(parts.length>2)parts=[parts[0],parts[parts.length-1]];
            for(var q=0;q<parts.length&&q<2;q++){var tt=parts[q];while(x.measureText(tt).width>cw-6*u&&tt.length>2)tt=tt.slice(0,-1);x.fillText(tt,cx,cy+(48+30*(q+1))*u);}}
        }
        // 하단: 교회 이름 · 출처
        x.fillStyle='#fff';var nm=$('cn')?$('cn').value.trim():'';
        if(nm){x.font='800 '+(38*u)+'px '+F;x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=W*.008;x.fillText(nm,W/2,H*.945);x.shadowBlur=0;}
        x.font='500 '+(22*u)+'px '+F;x.globalAlpha=.7;x.fillText((up?'':credit(p))+(up?'':'  ·  ')+'crossero.com',W/2,H*.975);x.globalAlpha=1;
        res(c);
      }
      im.onload=go;im.onerror=go;im.src=src;
    });
  }
  function saveFiles(files){
    if(navigator.canShare&&navigator.canShare({files:files})&&/Android|iPhone|iPad/i.test(navigator.userAgent)){navigator.share({files:files}).catch(function(){});return;}
    files.forEach(function(f,i){setTimeout(function(){var a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=f.name;document.body.appendChild(a);a.click();a.remove();},i*700);});
  }
  function phoneSave(all){
    if(!pass){$('calPhoneNote').style.display='block';toast('폰 배경화면 저장은 이용권 기능이에요.');return;}
    var sz=$('calSize').value.split('x'),W=+sz[0],H=+sz[1],sp=$('calShowPlan').checked,ms=all?[1,2,3,4,5,6,7,8,9,10,11,12]:[cur];
    toast('이미지를 만드는 중이에요…');
    Promise.all(ms.map(function(mm){return drawWall(mm,W,H,sp).then(function(c){return new Promise(function(r){c.toBlob(function(b){r(new File([b],'crossero-calendar-2027-'+(mm<10?'0':'')+mm+'.png',{type:'image/png'}));},'image/png');});});})).then(function(files){
      saveFiles(files);track('calendar_phone',{all:all?1:0,size:W+'x'+H,plan:sp?1:0});toast(all?'12장을 저장해요':'저장해요. 사진 앱에서 배경화면으로 설정하세요');
    });
  }
  $('calPhone').onclick=function(){phoneSave(false);};
  $('calPhoneAll').onclick=function(){phoneSave(true);};
  // 인쇄
  function doPrint(mode){
    if(mode==='all'&&!pass){toast('12달 묶음 인쇄는 이용권 기능이에요. 이 달은 무료로 인쇄할 수 있어요.');$('calAllNote').style.display='block';return;}
    document.body.setAttribute('data-pm',mode);
    var ms=mode==='all'?[1,2,3,4,5,6,7,8,9,10,11,12]:[cur];
    Promise.all(ms.map(loadImg)).then(function(){track('calendar_print',{mode:mode,pass:pass?1:0,named:($('cn')&&$('cn').value.trim())?1:0,lite:S.lite?1:0});crsPrint(function(){document.body.setAttribute('data-pm','one');});});
  }
  // 아이폰 사파리는 print()가 바로 돌아온다. 그 자리에서 인쇄 영역을 지우면 빈 종이가 나올 수 있어, 정리는 인쇄 뒤 화면을 다시 만질 때 한다(데스크톱은 인쇄 창이 닫힌 뒤 바로).
  function crsPrint(td){var t=Date.now();window.print();if(Date.now()-t>400){if(td)td();return;}var t0=Date.now(),E=['pointerdown','keydown','touchstart'];var f=function(){if(Date.now()-t0<1500)return;E.forEach(function(e){window.removeEventListener(e,f,true);});if(td)td();};E.forEach(function(e){window.addEventListener(e,f,true);});}
  $('calPrintOne').onclick=function(){doPrint('one');};
  $('calPrintAll').onclick=function(){doPrint('all');};
  document.body.setAttribute('data-pm','one');
  if(pass)document.body.classList.add('has-pass');
  // 사진 목록
  fetch('/verse/studio_photos.json').then(function(r){return r.json();}).then(function(d){
    window.CALTH=d.themes;LIST=d.photos;d.photos.forEach(function(p){PH[p.id]=p;});fillAll();renderPanel();
  }).catch(function(){});
  show(1);
})();
"""


def calendar_page():
    path = "/reading/calendar/"
    title = "2027 성경 말씀·통독 달력 무료 인쇄 (A4 월별, 공휴일·교회 절기) | 십자가로세로"
    desc = "2027년 월별 A4 달력. 말씀카드 사진과 이달의 말씀(개역한글), 날짜별 성경 통독 분량, 공휴일·교회 절기가 들어갑니다. 한 달씩 무료 인쇄하고, 교회 이름·사진 선택은 이용권으로."
    faq = [("달력은 어떻게 인쇄하나요?", "달 버튼을 눌러 보고 싶은 달을 고른 뒤 “이 달 인쇄”를 누르면 A4 한 장으로 인쇄됩니다. 인쇄 창에서 용지는 A4, 배율은 100%, “배경 그래픽”은 켜 주세요. PDF로 저장해도 됩니다."),
           ("무료로 어디까지 쓸 수 있나요?", "기본 사진과 이달의 말씀으로 한 달씩 무료 인쇄할 수 있습니다. 달마다 사진과 말씀을 직접 고르기, 교회 이름 넣기, 12달 묶음 인쇄, 스마트폰 배경화면 저장은 이용권 기능입니다."),
           ("스마트폰 배경화면으로 쓸 수 있나요?", "이용권 기능입니다. 아이폰·갤럭시 긴 화면, 일반 폰, 태블릿 크기 중에서 골라 달력을 이미지(PNG)로 저장할 수 있고, 12달을 한꺼번에 받을 수도 있습니다. 저장한 이미지를 사진 앱에서 배경화면으로 설정하세요. 달력은 한 달 단위라 매달 바꿔 주셔야 합니다."),
           ("교회 사진을 넣을 수 있나요?", "이용권이 있으면 “내 사진 올리기”로 교회 사진을 넣을 수 있습니다. 사진은 이 기기 안에서만 쓰이고 서버로 올라가지 않습니다. 사진의 사용 권한은 올리는 분이 확인해 주세요."),
           ("공휴일은 믿어도 되나요?", "한국천문연구원이 정리한 2027년 월력요항 자료(2026년 6월 30일 생성)를 기준으로 했습니다. 임시공휴일은 앞으로 정해질 수 있어 반영되지 않습니다."),
           ("통독 분량은 어떤 기준인가요?", "2027 성경 통독표와 같은 계획(1월 1일 창세기 1장부터 12월 31일 요한계시록 22장까지)입니다. 책 이름은 줄임말로 적혀 있습니다."),
           ("사진은 어디서 온 건가요?", "말씀카드에 쓰는 위키미디어 커먼즈의 자유 이용 사진입니다. 달력 아래쪽에 사진가와 라이선스가 함께 인쇄됩니다.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "Article", "headline": "2027 성경 말씀·통독 달력", "description": desc, "inLanguage": "ko", "dateModified": bd.TODAY,
                    "author": {"@type": "Organization", "name": "십자가로세로"}, "publisher": {"@type": "Organization", "name": "십자가로세로", "url": SITE}, "mainEntityOfPage": SITE + path}, br.faq_ld(faq))
    h = br.page_head(title, desc, path, ld, image=SITE + "/images/og/reading-calendar.png", extra_css=CAL_CSS)
    hol_rows = "".join(f"<tr><td>{k.split('-')[0]}월 {k.split('-')[1]}일 ({br.WD[datetime.date(2027, int(k.split('-')[0]), int(k.split('-')[1])).weekday()]})</td><td>{esc(v)}</td></tr>" for k, v in HOL.items())
    ev_rows = "".join(f"<tr><td>{k.split('-')[0]}월 {k.split('-')[1]}일 ({br.WD[datetime.date(2027, int(k.split('-')[0]), int(k.split('-')[1])).weekday()]})</td><td>{esc(v)}</td></tr>" for k, v in EV.items())
    short = " · ".join(f"{s}={n}" for s, n in zip(SHORT, KO_BOOKS))
    body = f"""<main class="cal-wrap">
<p style="margin:0" class="noprint"><a href="/reading/">← 2027 성경 통독</a></p>
<h1 class="noprint">🗓️ 2027 성경 말씀·통독 달력</h1>
<p class="r-sub noprint">월별 A4 한 장에 <b>말씀카드 사진과 이달의 말씀</b>, 날짜마다 <b>그날 읽을 성경 분량</b>, 공휴일과 교회 절기를 담았습니다. 달을 골라 미리 보고, 한 달씩 무료로 인쇄하고, 이용권이 있으면 스마트폰 배경화면 이미지로도 저장하세요.</p>
<div class="noprint">{br.church_bar()}</div>
<div class="cal-tabs noprint" id="calTabs" role="group" aria-label="달 선택"></div>
<div class="cal-main">
<div><div id="calSheets"></div>
<div class="cal-acts noprint"><button class="r-btn main" type="button" id="calPrintOne" data-ga="calendar_print_click" data-ga-label="one">🖨️ 이 달 인쇄 (A4 1장)</button>
<button class="r-btn sub" type="button" id="calPrintAll" data-ga="calendar_print_click" data-ga-label="all">🖨️ 12달 모두 인쇄 (이용권)</button>
<label style="display:inline-flex;align-items:center;gap:6px;font-size:14.5px;margin-left:4px"><input type="checkbox" id="calLite"> 사진 연하게 (잉크 절약)</label></div>
<div class="cal-panel noprint" style="margin-top:6px"><h3>📱 스마트폰 배경화면으로 저장 <span style="font-size:12px;font-weight:700;background:#e6f0ff;color:#0b5cad;border-radius:8px;padding:2px 7px;vertical-align:middle">이용권</span></h3>
<p class="cal-note" style="margin:0 0 8px">사진 위에 말씀과 달력을 얹은 세로 이미지로 저장해 폰 배경화면으로 쓰세요. 윗부분은 잠금화면 시계 자리로 비워 둡니다. 매달 1일에 새 달로 바꿔 주세요.</p>
<select id="calSize" aria-label="화면 크기"><option value="1170x2532">아이폰·갤럭시 긴 화면 (1170×2532)</option><option value="1080x1920">일반 폰 (1080×1920)</option><option value="1536x2048">태블릿 (1536×2048)</option></select>
<label style="display:flex;align-items:center;gap:6px;font-size:14.5px;margin:0 0 8px"><input type="checkbox" id="calShowPlan" checked> 날짜 칸에 통독 분량 넣기</label>
<button class="r-btn main" type="button" id="calPhone" data-ga="calendar_phone_click" data-ga-label="one">📱 이 달 이미지 저장</button>
<button class="r-btn sub" type="button" id="calPhoneAll" data-ga="calendar_phone_click" data-ga-label="all">📱 12달 모두 저장</button>
<p class="cal-note" id="calPhoneNote" style="display:none;margin:6px 0 0">🔒 폰 배경화면 저장은 <a href="/support.html#pass">이용권</a> 기능이에요. 이용권이 있으면 달마다 사진·말씀도 고를 수 있어요.</p></div>
<p class="cal-note noprint" id="calAllNote" style="display:none">🔒 12달 묶음 인쇄는 <a href="/support.html#pass">이용권</a> 기능이에요. 무료로는 달을 하나씩 골라 인쇄할 수 있어요.</p>
<p class="cal-note noprint">인쇄 창에서 <b>용지 A4 · 배율 100% · 배경 그래픽 켜기</b>로 맞춰 주세요. 화면의 달력은 인쇄물과 같은 모양이며, 글자는 실제 A4에서 읽기 편한 크기입니다. 책 이름은 줄임말입니다(예: 창=창세기, 시=시편).</p></div>
<aside class="cal-side noprint" id="calPanel"></aside>
</div>
<div class="noprint">
<h2>이 달력은 이렇게 만들었어요</h2>
<p class="r-p">윗부분은 말씀카드에 쓰는 풍경 사진 위에 이달의 말씀을 얹었고, 아랫부분 날짜 칸에는 <a href="/reading/2027/">2027 통독표</a>와 같은 계획에 따라 그날 읽을 범위를 적었습니다. 하루 평균 3장 남짓이라 칸 안에 짧게 들어가며, 읽은 날은 칸에 체크하거나 폰의 <a href="/reading/check/">통독 체크</a>로 기록하면 됩니다.</p>
<p class="r-p">기본 말씀은 1월 “새 일”, 3월 부활, 5월 가정, 11월 감사, 12월 성탄처럼 달의 분위기에 맞춰 골랐고, 본문은 개역한글입니다. 이용권이 있으면 달마다 다른 구절이나 교회 표어로 바꿀 수 있습니다.</p>
<h2>2027년 공휴일</h2>
<p class="r-p">한국천문연구원이 정리한 2027년 월력요항 자료(2026년 6월 30일 생성본) 기준이며, 임시공휴일은 반영되지 않았습니다. 정확한 날짜는 우주항공청 공고를 함께 확인해 주세요.</p>
<table class="r-table hol-table"><thead><tr><th>날짜</th><th>이름</th></tr></thead><tbody>{hol_rows}</tbody></table>
<h2>교회 절기</h2>
<p class="r-p">교단·교회마다 날짜가 다를 수 있어 흔히 쓰는 날을 표시했습니다. 추수감사주일은 11월 셋째 주일 기준입니다.</p>
<table class="r-table hol-table"><thead><tr><th>날짜</th><th>절기</th></tr></thead><tbody>{ev_rows}</tbody></table>
<h2>책 이름 줄임말</h2>
<p class="r-p" style="font-size:14.5px">{esc(short)}</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">성경 본문은 이달의 말씀 한 구절만 싣습니다. 달력 사진은 위키미디어 커먼즈 자유 이용 사진이며 출처가 인쇄됩니다. 올리신 내 사진과 입력한 말씀은 서버로 전송되지 않습니다.</p>
</div>
<div class="r-toast" id="rToast" role="status"></div>
</main>
<script>window.CAL={json.dumps(config(), ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, br.tail(br.JS_CHURCH + JS_CAL)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- CAL-START -->.*?<!-- CAL-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- CAL-START -->\n  <url>\n    <loc>{SITE}/reading/calendar/</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n  <!-- CAL-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    d = os.path.join(ROOT, "reading", "calendar")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(calendar_page())
    update_sitemap()
    print("달력 페이지 생성")


if __name__ == "__main__":
    main()
