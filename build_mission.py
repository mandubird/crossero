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
.mv-ln{margin:0 0 10px;font-size:17.5px;white-space:pre-line}
.mv-ko{display:none;font-size:13.5px;color:#777;margin-top:2px;white-space:pre-line}
.mv-showko .mv-ko{display:block}
.mv-ref{font-weight:800;color:var(--mv);font-size:17px}
.mv-read{display:inline-block;margin-left:10px;font-size:14px;color:var(--mv);font-weight:700;text-decoration:none;border:1.5px solid var(--mv);border-radius:8px;padding:2px 10px}
.mv-verse .mv-ko{margin-top:6px}
.mv-kow{text-align:center;padding:6px 0 0}
.mv-kobtn{background:#fff;border:1px solid #ccc;border-radius:8px;color:#666;font-size:13px;padding:6px 12px;cursor:pointer}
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
.ms-packs{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:6px 0 4px}
.ms-pack{text-align:left;background:#fff;border:1.5px solid #bcd3f0;border-radius:12px;padding:9px 11px;cursor:pointer;font-family:inherit;line-height:1.45}
.ms-pack b{display:block;color:#0b3d73;font-size:15px}.ms-pack small{display:block;color:#667;font-size:12.5px;margin-top:2px}
.ms-pack[aria-pressed=true]{border-color:#0073e6;background:#eef5ff;box-shadow:0 0 0 2px #0073e6 inset}
.ms-trans{background:#fff8e6;border:1px solid #f0d58a;border-radius:12px;padding:9px 13px;font-size:13.5px;line-height:1.65;color:#6b4e00;margin:8px 0}
.ms-trans.bad{background:#fdecec;border-color:#f2b8b8;color:#8a1f1f}
.ms-cat{border:1px solid #dce6f2;border-radius:12px;margin:7px 0;background:#fff}
.ms-cat summary{cursor:pointer;padding:10px 13px;font-weight:800;color:#0b3d73;font-size:15px}
.ms-n{display:inline-block;background:#0073e6;color:#fff;border-radius:10px;font-size:12px;padding:0 7px;margin-left:4px;vertical-align:1px}
.ms-ph{display:flex;gap:9px;align-items:flex-start;padding:8px 13px;border-top:1px solid #eef2f7;cursor:pointer;line-height:1.5}
.ms-ph.on{background:#f3f8ff}.ms-ph input{margin-top:4px;flex:none;width:18px;height:18px}
.ms-ph-ko{display:block;font-size:15px;color:#222}.ms-ph-ko em{font-style:normal;font-size:12px;background:#e9eef6;color:#345;border-radius:6px;padding:0 6px;margin-right:2px}
.ms-ph-tr{display:block;font-size:13.5px;color:#5b6b7f;margin-top:2px}
.ms-f{font-style:normal;color:#a06a00;font-size:12px;margin-right:4px}.ms-ok{font-style:normal;font-size:11.5px;color:#1f7a3a;background:#e8f6ee;border-radius:6px;padding:0 5px}
.ms-two2{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.ms-form .ms-two2 input,.ms-form .ms-two2 select,.ms-form input[type=date],.ms-form input[type=time]{width:100%;box-sizing:border-box;border:1px solid #bcd3f0;border-radius:10px;padding:9px 11px;font-size:16px;font-family:inherit;background:#fff;min-height:44px}
.ms-slots{background:#f7f9fc;border:1px solid #e1e8f2;border-radius:12px;padding:4px 13px 12px;margin:8px 0}
.ms-own{border:1px dashed #bcd3f0;border-radius:12px;padding:4px 13px 10px;margin:14px 0}.ms-own summary{cursor:pointer;font-weight:800;color:#0b3d73;padding:6px 0}
.ms-hero{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:18px;align-items:stretch;margin:14px 0 8px}
.ms-hbox{background:#fff;border:1px solid #dce6f2;border-radius:18px;padding:14px 16px;box-shadow:0 4px 18px rgba(11,61,115,.06)}
.ms-eyebrow{margin:0 0 8px;font-size:13px;font-weight:800;color:#0073e6;letter-spacing:.02em}
.ms-hlang{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}
.ms-hlang button{border:1.5px solid #bcd3f0;background:#fff;border-radius:999px;padding:5px 12px;font-size:14px;cursor:pointer;font-family:inherit}
.ms-hlang button[aria-pressed=true]{background:#0b3d73;border-color:#0b3d73;color:#fff}
.ms-hrow{display:grid;grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr);gap:8px;align-items:center}
.ms-hcard{display:flex;gap:10px;align-items:center;background:#fff;border:1px solid #d6dde6;border-left:8px solid #0b6e4f;border-radius:10px;padding:10px;box-shadow:0 8px 20px rgba(0,0,0,.12);transform:rotate(-3deg);text-decoration:none;color:#1d1d1d}
.ms-hcard .q{width:46%;flex:none}.ms-hcard .q svg{width:100%;display:block}
.ms-hcard b{display:block;font-size:15px;line-height:1.35;color:#0b6e4f;word-break:keep-all}.ms-hcard span{display:block;font-size:12.5px;font-weight:800;margin-top:6px}
.ms-hcap{display:block;text-align:center;font-size:12px;color:#667;margin-top:10px}
.ms-harrow{text-align:center;font-size:26px;color:#0073e6;line-height:1}.ms-harrow small{display:block;font-size:11px;color:#667;margin-top:3px}
.ms-hphone{border:8px solid #222;border-radius:24px;overflow:hidden;background:#fff;height:330px;position:relative}
.ms-hphone:after{content:"";position:absolute;left:0;right:0;bottom:0;height:46px;background:linear-gradient(rgba(255,255,255,0),#fff)}
.ms-hphone .mv-head{padding:18px 14px 14px}.ms-hphone .mv-head h1{font-size:17px}.ms-hphone .mv-body{padding:0 12px}
.ms-hphone .mv-sec h2{font-size:12.5px;margin:12px 0 6px}.ms-hphone .mv-ln{font-size:13.5px;margin-bottom:6px}.ms-hphone .mv-foot,.ms-hphone .mv-kow{display:none}
.ms-scene svg{width:100%;height:auto;display:block;border-radius:14px}
.ms-scene p{margin:10px 2px 0;font-size:14.5px;line-height:1.65;color:#334}
.ms-uses{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.ms-uses span{background:#f3f7ff;border:1px solid #cfe0f7;border-radius:999px;padding:4px 10px;font-size:13px;color:#0b3d73}
.ms-steps{list-style:none;margin:14px 0 6px;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;counter-reset:st}
.ms-steps li{background:#f7f9fc;border:1px solid #e1e8f2;border-radius:14px;padding:12px 14px;position:relative}
.ms-steps li b{display:block;color:#0b3d73;font-size:15.5px;margin-bottom:8px}
.ms-steps li b:before{counter-increment:st;content:counter(st);display:inline-block;width:24px;height:24px;border-radius:50%;background:#0073e6;color:#fff;text-align:center;line-height:24px;font-size:13px;margin-right:6px}
.ms-sv{background:#fff;border:1px solid #dce6f2;border-radius:10px;padding:9px 11px;font-size:14px;line-height:1.5;min-height:46px}
.ms-sv .ck{color:#0073e6;font-weight:800;margin-right:4px}
.ms-sv.cards{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;padding:8px}.ms-sv.cards i{display:block;height:20px;border:1px solid #ccd;border-left:4px solid #0b6e4f;border-radius:3px;background:repeating-linear-gradient(90deg,#fff 0 55%,#e8edf3 55% 100%)}
.ms-sv.local{font-size:15px;font-weight:700;color:#0b6e4f}
.ms-steps li:not(:last-child):after{content:"→";position:absolute;right:-12px;top:42%;font-size:18px;color:#0073e6;background:#fff;border-radius:50%;width:16px;text-align:center}
.ms-start{display:block;margin:10px auto 4px;font-size:16px}
@media(max-width:860px){.ms-hero{grid-template-columns:1fr}.ms-steps{grid-template-columns:1fr}.ms-steps li:not(:last-child):after{content:"↓";right:auto;left:50%;top:auto;bottom:-14px}}
@media(max-width:480px){.ms-hrow{grid-template-columns:1fr;justify-items:center}.ms-hcard{max-width:260px}.ms-harrow{transform:rotate(90deg)}.ms-hphone{width:100%;max-width:300px}}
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
  var KEY='crs_mission_v2',L=MS.L,COL=MS.COLORS,M=window.MP;
  var F=['h','n','a','m','v1r','v1t','v2r','v2t','s','k1n','k1u','k2n','k2u','c'];
  var BAD=['선교','교회','전도','목사','선교사','예배','mission','church','pastor','evangel','missionary','宣教','教会','传教','传福音','伝道'];
  // 빈칸: 문장에 {이름}이 있으면 그 칸이 보인다. map은 '지도 보기' 버튼(c11)을 고르면 보인다.
  var SLOTS=[
    ['date','날짜','date',''],['time','시간 (시작 – 끝)','time2',''],['place','장소','text','현지어나 영어로. 예: Ban Nong Khai School'],
    ['age','나이','text','예: 5-12'],['town','머무는 곳 (도시·마을)','text','예: Chiang Mai'],['until','머무는 마지막 날','date',''],
    ['church','현지 교회 이름 (현지어로)','text','현지 교회에 정확한 표기를 물어보세요'],['svc','예배 요일·시간','svc',''],
    ['addr','교회 주소 (현지어로)','text','구글 지도에서 복사'],['phone','교회 연락처','text','교회 대표 번호. 팀원 개인 번호는 넣지 마세요'],
    ['map','지도 링크','url','구글 지도 → 공유 → 링크 복사']];
  var DAYS=['일요일','월요일','화요일','수요일','목요일','금요일','토요일'];
  var S={l:'th',o:0,x:false,p:[],f:{},t:'',ko:true},cur='',curSvg='',tok=0,timer=null;
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  try{var o=JSON.parse(localStorage.getItem(KEY)||'null');if(o&&typeof o==='object'){for(var k in o)S[k]=o[k];}}catch(e){}
  if(!Array.isArray(S.p))S.p=[];if(!S.f||typeof S.f!=='object')S.f={};
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
  function t(k){return String(S[k]||'').trim();}
  var BYID={};M.items.forEach(function(it){BYID[it.k]=it;});M.verses.forEach(function(v){BYID[v.k]=v;});
  function picked(){return S.p.filter(function(id){return BYID[id];});}
  function usedSlots(){
    var u={};picked().forEach(function(id){var it=BYID[id];String(it.ko||'').replace(/\{(\w+)\}/g,function(m,k){u[k]=1;});if(it.t==='map')u.map=1;});
    return u;
  }
  function slotData(){
    var u=usedSlots(),f={},F2=S.f;
    if(u.date&&F2.date)f.date=F2.date;
    if(u.time){if(F2.t1)f.t1=F2.t1;if(F2.t2)f.t2=F2.t2;}
    if(u.svc){if(F2.sd!==undefined&&F2.sd!=='')f.sd=+F2.sd;if(F2.st)f.st=F2.st;}
    if(u.until&&F2.until)f.until=F2.until;
    ['place','age','town','church','addr','phone','map'].forEach(function(k){if(u[k]&&String(F2[k]||'').trim())f[k]=String(F2[k]).trim();});
    return f;
  }
  function data(){
    var d={l:S.l,o:S.o|0};
    var p=picked();if(p.length){d.p=p;var f=slotData();for(var k in f){d.f=f;break;}if(S.t)d.t=S.t;}
    ['h','a','m','s'].forEach(function(k){if(t(k))d[k]=t(k);});
    if(!S.x){if(t('n'))d.n=t('n');if(t('c'))d.c=t('c');}else d.x=1;
    var v=[];[1,2].forEach(function(i){if(t('v'+i+'r')||t('v'+i+'t'))v.push([t('v'+i+'r'),t('v'+i+'t')]);});if(v.length)d.v=v;
    var k2=[];[1,2].forEach(function(i){if(t('k'+i+'u'))k2.push([t('k'+i+'n'),t('k'+i+'u')]);});if(k2.length)d.k=k2;
    return d;
  }
  function mk(text,lv){try{var q=qrcode(0,lv);q.addData(text);q.make();return q;}catch(e){return null;}}
  function qrSvg(text){
    var q=mk(text,'M'),l;
    if(!q||q.getModuleCount()>65){l=mk(text,'L');if(l&&(!q||l.getModuleCount()<q.getModuleCount()))q=l;}
    if(!q)return null;
    var n=q.getModuleCount(),p='';
    for(var r=0;r<n;r++){for(var c=0;c<n;c++){if(q.isDark(r,c)){var s=c;while(c+1<n&&q.isDark(r,c+1))c++;p+='M'+s+' '+r+'h'+(c-s+1)+'v1h-'+(c-s+1)+'z';}}}
    return {svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 '+(n+4)+' '+(n+4)+'" shape-rendering="crispEdges" role="img" aria-label="QR"><rect x="-2" y="-2" width="'+(n+4)+'" height="'+(n+4)+'" fill="#fff"/><path d="'+p+'" fill="#000"/></svg>',ver:(n-17)/4};
  }
  function cardHtml(d,svg){
    var T=L[d.l]||L.en;
    return '<div class="mc" style="--mv:'+COL[d.o]+'"><div class="mc-q">'+svg+'</div><div class="mc-t"><b>'+esc(MS.title(d))+'</b><span>'+esc(T.scan)+' →</span>'+(d.n?'<small>'+esc(d.n)+'</small>':'')+'</div></div>';
  }
  function hasPB(){return M.langs.indexOf(S.l)>=0;}
  function langName(){return (L[S.l]||L.en).name;}
  function reviewed(id){var r=M.reviewed[S.l]||[];return r.indexOf(id)>=0;}
  function warn(){
    var box=$('msWarn'),msgs=[];
    if(S.x){
      var all=['h','a','m','s','v1t','v2t','k1n','k1u','k2n','k2u'].map(t).join(' ').toLowerCase(),hit=[];
      BAD.forEach(function(w){if(all.indexOf(w.toLowerCase())>=0&&hit.indexOf(w)<0)hit.push(w);});
      if(hit.length)msgs.push('⚠️ 보안 모드인데 <b>'+hit.map(esc).join(', ')+'</b> 같은 단어가 들어 있어요.');
      var fa=picked().filter(function(id){return BYID[id].faith||/^v\d/.test(id);});
      if(fa.length)msgs.push('⚠️ 보안 모드인데 하나님·교회·성경이 나오는 문장이 <b>'+fa.length+'개</b> 골라져 있어요 (목록에 ✝ 표시).');
      if(msgs.length)msgs.push('현지에서 문제가 될 수 있으면 빼 주세요. 무엇을 써도 되는지는 현지 선교사님께 먼저 물어보세요.');
    }
    box.style.display=msgs.length?'block':'none';box.innerHTML=msgs.join('<br>');
  }
  function transNote(){
    var b=$('msTrans');
    if(S.l==='ko'){b.className='ms-trans';b.innerHTML='한국어를 고르면 고른 문장이 한국어 그대로 나와요.';return;}
    if(!hasPB()){b.className='ms-trans bad';b.innerHTML='<b>'+esc(langName())+'</b>는 아직 문장 모음이 없어요. 고른 문장은 <b>영어</b>로 나와요. 제목과 안내 문구만 '+esc(langName())+'로 바뀌어요.';return;}
    var p=picked().filter(function(id){return BYID[id].ko&&!BYID[id].t;}),ok=p.filter(reviewed).length;
    b.className='ms-trans';
    b.innerHTML='⚠️ <b>'+esc(langName())+'</b> 문장은 십자가로세로가 번역한 <b>초안</b>이에요'+(p.length?' (현지인 확인 '+ok+'/'+p.length+'문장)':'')+'. 인쇄하기 전에 현지 선교사님이나 현지 교회에 꼭 한 번 보여 주세요. 아래 <b>‘현지인 확인용 목록 복사’</b>를 눌러 카톡으로 보내면 돼요.';
  }
  function renderPacks(){
    var box=$('msPacks');box.innerHTML='';
    M.packs.forEach(function(pk){
      var b=document.createElement('button');b.type='button';b.className='ms-pack';b.setAttribute('aria-pressed',String(S.t===pk.k));
      b.innerHTML='<b>'+esc(pk.ko)+'</b><small>'+esc(pk.desc)+'</small>';
      b.onclick=function(){
        if(picked().length&&S.t!==pk.k&&!confirm('지금 고른 문장을 ‘'+pk.ko+'’ 추천 문장으로 바꿀까요?'))return;
        S.p=pk.items.slice();S.t=pk.k;renderPacks();renderList();renderSlots();refresh();track('mission_pack',{pack:pk.k,lang:S.l});
      };
      box.appendChild(b);
    });
  }
  function preview(it){
    var d={l:S.l,f:slotData()};
    if(/^v\d/.test(it.k)){return MS.verseRef(it,MS.plang(S.l));}
    if(it.t)return '';
    return MS.phraseText(it,MS.plang(S.l),S.f);
  }
  function rowHtml(it,ko){
    var on=S.p.indexOf(it.k)>=0,pv=preview(it);
    return '<label class="ms-ph'+(on?' on':'')+'"><input type="checkbox" data-id="'+it.k+'"'+(on?' checked':'')+'><span><span class="ms-ph-ko">'+(it.faith||/^v\d/.test(it.k)?'<i class="ms-f" title="신앙 문장">✝</i>':'')+(it.note?'<em>'+esc(it.note)+'</em> ':'')+esc(ko)+(reviewed(it.k)?' <i class="ms-ok">현지인 확인</i>':'')+'</span>'+(pv&&S.l!=='ko'?'<span class="ms-ph-tr" lang="'+MS.plang(S.l)+'">'+esc(pv)+'</span>':'')+'</span></label>';
  }
  function renderList(){
    var box=$('msList'),h='';
    M.cats.forEach(function(cat){
      var rows='';
      if(cat.k==='word')M.verses.forEach(function(v){rows+=rowHtml(v,MS.verseRef(v,'ko')+' — '+v.ko);});
      else M.items.forEach(function(it){if(it.c===cat.k)rows+=rowHtml(it,it.ko);});
      var n=picked().filter(function(id){var it=BYID[id];return cat.k==='word'?/^v\d/.test(id):it.c===cat.k;}).length;
      h+='<details class="ms-cat"'+(n?' open':'')+'><summary>'+esc(cat.ko)+(n?' <span class="ms-n">'+n+'</span>':'')+'</summary>'+rows+'</details>';
    });
    box.innerHTML=h;
    [].forEach.call(box.querySelectorAll('input[data-id]'),function(c){
      c.onchange=function(){
        var id=this.getAttribute('data-id'),i=S.p.indexOf(id);
        if(this.checked&&i<0)S.p.push(id);if(!this.checked&&i>=0)S.p.splice(i,1);
        this.parentNode.classList.toggle('on',this.checked);
        var sm=this.closest('details').querySelector('summary'),cnt=this.closest('details').querySelectorAll('input:checked').length;
        var sp=sm.querySelector('.ms-n');if(cnt){if(!sp){sp=document.createElement('span');sp.className='ms-n';sm.appendChild(document.createTextNode(' '));sm.appendChild(sp);}sp.textContent=cnt;}else if(sp)sp.remove();
        renderSlots();refresh();
      };
    });
    $('msCount').textContent=picked().length?'고른 문장 '+picked().length+'개':'아직 고른 문장이 없어요';
  }
  function renderSlots(){
    var u=usedSlots(),box=$('msSlots'),h='',any=false;
    SLOTS.forEach(function(sl){
      var k=sl[0];if(!u[k])return;any=true;
      var lab='<span class="ms-lab">'+esc(sl[1])+'</span>';
      if(sl[2]==='time2')h+=lab+'<div class="ms-two2"><input type="time" data-f="t1" aria-label="시작 시간"><input type="time" data-f="t2" aria-label="끝 시간"></div>';
      else if(sl[2]==='svc'){var o='<option value="">요일</option>';DAYS.forEach(function(d,i){o+='<option value="'+i+'">'+d+'</option>';});h+=lab+'<div class="ms-two2"><select data-f="sd" aria-label="예배 요일">'+o+'</select><input type="time" data-f="st" aria-label="예배 시간"></div>';}
      else h+=lab+'<input type="'+(sl[2]==='url'?'url':sl[2])+'" data-f="'+k+'" placeholder="'+esc(sl[3])+'" maxlength="160"'+(sl[2]==='url'?' inputmode="url"':'')+'>';
    });
    $('msSlotWrap').style.display=any?'block':'none';
    box.innerHTML=h;
    [].forEach.call(box.querySelectorAll('[data-f]'),function(inp){
      var k=inp.getAttribute('data-f');inp.value=S.f[k]!==undefined?S.f[k]:'';
      inp.addEventListener('input',function(){S.f[k]=this.value;later();});
      inp.addEventListener('change',function(){S.f[k]=this.value;later();});
    });
  }
  function reviewText(){
    var l=MS.plang(S.l),lines=['[단기선교 QR 문장 확인 부탁드려요]','언어: '+langName(),'어색하거나 틀린 문장은 번호와 고친 문장을 알려 주세요. 문장마다 아래 줄이 현지어예요.',''],n=0;
    var d=data();
    M.cats.forEach(function(cat){
      if(cat.k==='word'){M.verses.forEach(function(v){if(S.p.indexOf(v.k)>=0){n++;lines.push(n+'. (성경 장절) '+MS.verseRef(v,'ko')+'\n   → '+MS.verseRef(v,l));}});return;}
      M.items.forEach(function(it){if(it.c!==cat.k||S.p.indexOf(it.k)<0||it.t)return;n++;lines.push(n+'. '+MS.phraseText(it,'ko',d.f)+'\n   → '+MS.phraseText(it,l,d.f));});
    });
    lines.push('','제목: '+MS.title(d));
    if(cur)lines.push('','휴대폰 화면: '+cur);
    return lines.join('\n');
  }
  function refresh(){
    F.forEach(function(k){S[k]=$('f_'+k).value;});
    save();
    var d=data(),my=++tok;
    MS.render(d,$('msView'));
    $('msView').classList.toggle('mv-showko',!!S.ko&&S.l!=='ko');
    $('msTeamRow').style.opacity=S.x?.45:1;$('msContactRow').style.opacity=S.x?.45:1;
    warn();transNote();
    $('msReview').disabled=!picked().length||S.l==='ko';
    MS.pack(d).then(function(code){
      if(my!==tok)return;
      cur=location.origin+'/mission/v/#'+code;
      var q=qrSvg(cur),den=$('msDen');
      if(!q){curSvg='';$('msQr').innerHTML='';den.className='ms-den bad';den.textContent='글이 너무 길어 QR에 다 들어가지 않아요. 직접 쓴 글을 줄여 주세요.';setBtns(false);return;}
      curSvg=q.svg;$('msQr').innerHTML=q.svg;setBtns(true);
      if(q.ver<=12){den.className='ms-den ok';den.textContent='✓ QR이 넉넉해요. 명함 크기 카드도 잘 찍혀요.';}
      else if(q.ver<=20){den.className='ms-den mid';den.textContent='QR이 조금 촘촘해요. 명함 카드도 되지만 큰 안내판이 더 잘 찍혀요.';}
      else{den.className='ms-den bad';den.textContent='QR이 많이 촘촘해요. 직접 쓴 글을 줄이거나 큰 안내판으로 뽑아 주세요.';}
      $('msCardPv').innerHTML=cardHtml(d,q.svg);
    });
  }
  function later(){clearTimeout(timer);timer=setTimeout(function(){renderListPreviewOnly();refresh();},250);}
  function renderListPreviewOnly(){[].forEach.call($('msList').querySelectorAll('input[data-id]'),function(c){var it=BYID[c.getAttribute('data-id')],sp=c.parentNode.querySelector('.ms-ph-tr');if(sp&&it&&!it.t&&!/^v\d/.test(it.k))sp.textContent=MS.phraseText(it,MS.plang(S.l),S.f);});}
  function setBtns(on){['msCopy','msOpen','msPrintCards','msPrintPoster'].forEach(function(i){$(i).disabled=!on;});}
  function setPal(){[].forEach.call($('msPal').children,function(b,i){b.setAttribute('aria-pressed',String(i===(S.o|0)));});}
  // 언어 목록: 문장 모음이 있는 언어 먼저
  var sel=$('msLang'),g1=document.createElement('optgroup'),g2=document.createElement('optgroup');
  g1.label='문장 모음 있음 (한국어로 고르면 현지어로)';g2.label='문장 모음 준비 중 (고른 문장은 영어로)';
  M.langs.forEach(function(k){var o=document.createElement('option');o.value=k;o.textContent=L[k].name+(k==='en'?' (필리핀 등)':'');g1.appendChild(o);});
  Object.keys(L).forEach(function(k){if(M.langs.indexOf(k)>=0)return;var o=document.createElement('option');o.value=k;o.textContent=L[k].name;g2.appendChild(o);});
  sel.appendChild(g1);sel.appendChild(g2);
  COL.forEach(function(c,i){var b=document.createElement('button');b.type='button';b.style.background=c;b.setAttribute('aria-label','색 '+(i+1));b.onclick=function(){S.o=i;setPal();refresh();};$('msPal').appendChild(b);});
  sel.value=L[S.l]?S.l:'th';S.l=sel.value;
  F.forEach(function(k){$('f_'+k).value=S[k]||'';$('f_'+k).addEventListener('input',later);});
  $('msSafe').checked=!!S.x;$('msKo').checked=!!S.ko;setPal();
  sel.onchange=function(){S.l=this.value;renderList();refresh();track('mission_lang',{lang:S.l});};
  $('msSafe').onchange=function(){S.x=this.checked;refresh();track('mission_safe',{on:S.x?1:0});};
  $('msKo').onchange=function(){S.ko=this.checked;refresh();};
  $('msClear').onclick=function(){if(!picked().length||!confirm('고른 문장을 모두 뺄까요?'))return;S.p=[];S.t='';renderPacks();renderList();renderSlots();refresh();};
  $('msSample').onclick=function(){
    var T=L[S.l]||L.en;
    if((t('h')||t('a'))&&!confirm('지금 쓴 인사와 소개를 예시 문장으로 바꿀까요?'))return;
    $('f_h').value=T.hello;$('f_a').value=T.intro;refresh();track('mission_sample',{lang:S.l});
  };
  $('msReset').onclick=function(){if(!confirm('직접 쓴 내용을 모두 지울까요?'))return;F.forEach(function(k){$('f_'+k).value='';});refresh();};
  function copyText(txt,btn,label){
    var ok=function(){btn.textContent='✓ 복사했어요';setTimeout(function(){btn.textContent=label;},1600);};
    if(navigator.clipboard)navigator.clipboard.writeText(txt).then(ok,function(){prompt('아래 내용을 복사하세요',txt);});else prompt('아래 내용을 복사하세요',txt);
  }
  $('msCopy').onclick=function(){copyText(cur,$('msCopy'),'🔗 링크 복사');track('mission_copy',{lang:S.l,safe:S.x?1:0});};
  $('msReview').onclick=function(){copyText(reviewText(),$('msReview'),'📋 현지인 확인용 목록 복사');track('mission_review_copy',{lang:S.l,n:picked().length});};
  $('msOpen').onclick=function(){window.open(cur,'_blank','noopener');track('mission_open',{lang:S.l});};
  function doPrint(kind){
    if(!curSvg)return;
    var d=data(),T=L[d.l]||L.en,box=$('msPrint');
    if(!box){box=document.createElement('div');box.id='msPrint';document.body.appendChild(box);}
    if(kind==='cards'){var h='';for(var i=0;i<10;i++)h+=cardHtml(d,curSvg);box.innerHTML='<div class="mc-sheet">'+h+'</div>';}
    else box.innerHTML='<div class="mp" style="--mv:'+COL[d.o]+'"><div class="mp-h"><b>'+esc(MS.title(d))+'</b>'+(d.n?'<small>'+esc(d.n)+'</small>':'')+'</div><div class="mp-q">'+curSvg+'</div><div class="mp-s">'+esc(T.scan)+'</div></div>';
    $('msPage').textContent='@media print{@page{size:A4 portrait;margin:0}}';
    track('mission_print',{kind:kind,lang:d.l,safe:d.x?1:0,n:(d.p||[]).length,pack:d.t||''});
    window.print();
  }
  $('msPrintCards').onclick=function(){doPrint('cards');};
  $('msPrintPoster').onclick=function(){doPrint('poster');};
  renderPacks();renderList();renderSlots();refresh();
  // ===== 맨 위 완성 예시 (언어를 누르면 견본 카드·휴대폰 화면이 그 언어로 바뀜) =====
  var HL=M.langs.filter(function(k){return k!=='en';}),hl=HL.indexOf(S.l)>=0?S.l:'th',htok=0;
  function heroData(l){return {l:l,o:0,t:'kids',p:['k1','k2','k3','k4','k5','k7','k10'],f:{date:'2027-01-14',t1:'14:00',t2:'17:00',place:'Community Hall'}};}
  function hero(l){
    hl=l;var d=heroData(l),T=L[l]||L.en,my=++htok;
    [].forEach.call($('msHeroLang').children,function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-l')===l));});
    MS.render(d,$('msHeroView'));
    $('msStep3').textContent=MS.phraseText(BYID.k1,l,{})+' '+MS.phraseText(BYID.k7,l,{});
    $('msStep3').setAttribute('lang',l);
    var st=$('msSceneTxt');if(st)st.textContent=T.name+' ✓';
    MS.pack(d).then(function(code){
      if(my!==htok)return;
      var u=location.origin+'/mission/v/#'+code,q=qrSvg(u),c=$('msHeroCard');
      c.href=u;c.innerHTML='<div class="q">'+(q?q.svg:'')+'</div><div><b lang="'+l+'">'+esc(MS.title(d))+'</b><span lang="'+l+'">'+esc(T.scan)+' →</span></div>';
    });
  }
  HL.forEach(function(k){var b=document.createElement('button');b.type='button';b.setAttribute('data-l',k);b.textContent={th:'태국어',mn:'몽골어',ja:'일본어',vi:'베트남어',id:'인도네시아어'}[k]||k;
    b.onclick=function(){hero(k);track('mission_hero_lang',{lang:k});};$('msHeroLang').appendChild(b);});
  $('msHeroStart').onclick=function(){
    var pk=M.packs.filter(function(x){return x.k==='kids';})[0];
    if(picked().length&&!confirm('지금 고른 문장을 견본(부모님 안내 카드)으로 바꿀까요?')){$('msForm').scrollIntoView({behavior:'smooth'});return;}
    S.l=hl;sel.value=hl;S.p=pk.items.slice();S.t='kids';
    renderPacks();renderList();renderSlots();refresh();
    $('msForm').scrollIntoView({behavior:'smooth'});track('mission_hero_start',{lang:hl});
  };
  hero(hl);
})();
"""


def page():
    title = "단기선교 현지어 QR 카드 만들기 - 한국어로 고르면 태국어·몽골어·일본어·베트남어·인도네시아어로 | 십자가로세로"
    desc = ("단기선교팀을 위한 무료 현지어 QR 카드. 공연 해설, 어린이 프로그램 부모님 안내, 현지 교회 안내, 복음 이야기 문장을 한국어로 고르면 "
            "QR을 찍은 현지인 휴대폰에 태국어·몽골어·일본어·베트남어·인도네시아어·영어로 보입니다. 명함 카드 10장·큰 안내판 인쇄.")
    faq = [("어떻게 만드나요?", "가는 나라 언어를 고르고, 카드 종류(공연 해설·부모님 안내·현지 교회 안내·복음·팀 인사)를 누르면 추천 문장이 골라집니다. 한국어 문장을 더 고르거나 빼고, 날짜·시간·장소 같은 빈칸을 채우면 오른쪽 휴대폰 화면과 QR이 바로 바뀝니다."),
           ("어떤 언어로 나오나요?", "문장 모음은 태국어, 몽골어, 일본어, 베트남어, 인도네시아어, 영어(필리핀 등)로 준비되어 있습니다. 한국 단기선교팀이 많이 가면서 영어가 잘 통하지 않는 나라부터 골랐습니다. 다른 언어를 고르면 제목만 그 언어로 바뀌고 문장은 영어로 나옵니다."),
           ("번역은 믿을 만한가요?", "지금 문장은 십자가로세로가 번역한 초안입니다. 신앙 용어는 오역이 생기기 쉬우니 인쇄하기 전에 꼭 현지 선교사님이나 현지 교회에 보여 주세요. ‘현지인 확인용 목록 복사’를 누르면 한국어와 현지어가 짝지어진 목록이 복사되어 카톡으로 바로 보낼 수 있습니다. 고친 문장을 알려 주시면 사이트에 반영하고, 확인된 문장에는 ‘현지인 확인’ 표시가 붙습니다."),
           ("성경 말씀은 어떻게 나오나요?", "각 나라 성서공회 번역의 저작권 때문에 본문을 싣지 않고, 현지어 책 이름과 장절을 보여 주며 ‘읽기’를 누르면 그 나라 말 성경(bible.com)에서 바로 열립니다. 복음 카드에는 영화 「예수」 현지어 더빙판으로 가는 버튼도 넣을 수 있습니다."),
           ("입력한 내용은 어디에 저장되나요?", "십자가로세로 서버에는 저장되지 않습니다. 고른 문장 번호와 빈칸 내용만 QR 주소 안에 압축되어 들어가고, 이 브라우저에만 임시로 남습니다. 날짜·장소를 고치면 QR을 다시 인쇄해야 합니다."),
           ("보안 지역으로 가는 팀은 어떻게 하나요?", "‘보안 모드’를 켜면 팀·교회 이름, 연락처, 십자가로세로 표시가 주소에서 빠지고, 하나님·교회·성경이 나오는 문장(✝)을 고르면 알려 드립니다. 무엇을 써도 되는지는 현지 선교사님과 먼저 상의하세요."),
           ("현지어를 직접 써도 되나요?", "‘현지어로 직접 더 쓰기’를 열면 제목, 소개, 말씀, 일정, 링크를 현지어로 직접 적을 수 있습니다. 여기 적은 글은 번역되지 않고 적은 그대로 보입니다.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "단기선교 현지어 QR 카드 만들기", "url": SITE + PATH,
                    "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "ko",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/worksheet.png", extra_css=M_CSS)
    h = h.replace("</head>", '<style id="msPage"></style>\n</head>', 1)
    fld = lambda fid, lab, ph="", area=0, extra="": (f'<label class="ms-lab" for="f_{fid}">{lab}</label>' +
                                                    (f'<textarea id="f_{fid}" rows="{area}" placeholder="{ph}" maxlength="600"></textarea>' if area else f'<input id="f_{fid}" type="text" placeholder="{ph}" autocomplete="off" maxlength="120"{extra}>'))
    body = f"""<main class="ms-wrap">
<h1>✈️ 단기선교 현지어 QR 카드 만들기</h1>
<p class="r-sub">전할 말을 <b>한국어로 고르면</b>, QR을 찍은 현지 분들 휴대폰에는 <b>태국어·몽골어·일본어·베트남어·인도네시아어</b>로 보여요. 말 없는 공연의 뜻, 어린이 프로그램 안내, 팀이 떠난 뒤 다닐 현지 교회까지 카드 한 장에 담으세요. 가입 없이 무료이고, 내용은 저희 서버에 저장되지 않습니다.</p>
<section class="ms-hero" aria-label="완성 예시">
<div class="ms-hbox">
<p class="ms-eyebrow">완성하면 이렇게 돼요 · 언어를 눌러 보세요</p>
<div class="ms-hlang" id="msHeroLang"></div>
<div class="ms-hrow">
<div><a class="ms-hcard" id="msHeroCard" target="_blank" rel="noopener" href="#" aria-label="견본 카드 휴대폰 화면 열기"></a><span class="ms-hcap">인쇄한 명함 카드 (실제로 찍혀요)</span></div>
<div class="ms-harrow" aria-hidden="true">→<small>찍으면</small></div>
<div><div class="ms-hphone"><div class="mv" id="msHeroView"></div></div><span class="ms-hcap">현지 분 휴대폰 화면</span></div>
</div>
</div>
<div class="ms-hbox ms-scene">
<svg viewBox="0 0 360 230" role="img" aria-label="단기선교 팀원이 현지 부모님께 QR 카드를 건네고, 부모님 휴대폰에 현지어 안내가 열리는 그림">
<rect width="360" height="230" fill="#eaf4ef"/>
<rect x="18" y="22" width="120" height="44" rx="8" fill="#fff" opacity=".7"/><text x="78" y="40" text-anchor="middle" font-size="11" fill="#0b6e4f" font-weight="700">어린이 프로그램 후</text><text x="78" y="56" text-anchor="middle" font-size="10" fill="#557">팀원이 카드를 건네요</text>
<ellipse cx="180" cy="214" rx="160" ry="10" fill="#cfe5d8"/>
<g><rect x="70" y="160" width="12" height="50" rx="5" fill="#2b3a4a"/><rect x="88" y="160" width="12" height="50" rx="5" fill="#2b3a4a"/>
<rect x="62" y="98" width="46" height="70" rx="16" fill="#0b6e4f"/><text x="85" y="138" text-anchor="middle" font-size="9" fill="#fff" font-weight="700">TEAM</text>
<circle cx="85" cy="80" r="17" fill="#f1c7a1"/><path d="M68 78q2-18 17-18t17 18q-6-9-17-9t-17 9z" fill="#2a2a2a"/>
<path d="M104 112q22 4 38 0" stroke="#0b6e4f" stroke-width="11" stroke-linecap="round" fill="none"/><circle cx="144" cy="111" r="6" fill="#f1c7a1"/></g>
<g transform="translate(146 92) rotate(-8)"><rect width="50" height="32" rx="3" fill="#fff" stroke="#b8c2cc"/><rect width="4" height="32" fill="#0b6e4f"/>
<rect x="8" y="5" width="22" height="22" fill="#fff"/><rect x="8" y="5" width="7" height="7" fill="#111"/><rect x="23" y="5" width="7" height="7" fill="#111"/><rect x="8" y="20" width="7" height="7" fill="#111"/><rect x="18" y="15" width="3" height="3" fill="#111"/><rect x="23" y="20" width="3" height="3" fill="#111"/><rect x="27" y="16" width="3" height="3" fill="#111"/><rect x="18" y="22" width="3" height="5" fill="#111"/>
<rect x="33" y="9" width="13" height="3" fill="#0b6e4f"/><rect x="33" y="15" width="10" height="2" fill="#99a"/></g>
<g><rect x="232" y="158" width="13" height="52" rx="5" fill="#3b3b5a"/><rect x="251" y="158" width="13" height="52" rx="5" fill="#3b3b5a"/>
<rect x="224" y="92" width="48" height="74" rx="16" fill="#c76a00"/>
<circle cx="248" cy="73" r="17" fill="#c98b5c"/><path d="M230 74q0-22 18-22t18 22l-4-10q-14-6-28 0z" fill="#1d1d1d"/>
<path d="M228 112q-14 8-22 2" stroke="#c76a00" stroke-width="11" stroke-linecap="round" fill="none"/><circle cx="204" cy="113" r="6" fill="#c98b5c"/>
<path d="M268 112q10 14 2 30" stroke="#c76a00" stroke-width="11" stroke-linecap="round" fill="none"/>
<rect x="262" y="128" width="22" height="38" rx="4" fill="#222"/><rect x="264.5" y="132" width="17" height="30" rx="2" fill="#fff"/><rect x="264.5" y="132" width="17" height="8" fill="#0b6e4f"/><rect x="266" y="144" width="14" height="2" fill="#99a"/><rect x="266" y="149" width="11" height="2" fill="#99a"/><rect x="266" y="154" width="13" height="2" fill="#99a"/></g>
<g><rect x="298" y="176" width="9" height="34" rx="4" fill="#3b3b5a"/><rect x="311" y="176" width="9" height="34" rx="4" fill="#3b3b5a"/>
<rect x="293" y="134" width="32" height="48" rx="12" fill="#7a4fb0"/><circle cx="309" cy="120" r="13" fill="#c98b5c"/><path d="M296 120q0-16 13-16t13 16q-3-8-13-8t-13 8z" fill="#1d1d1d"/></g>
<g><rect x="250" y="20" width="96" height="36" rx="14" fill="#fff" stroke="#0b6e4f" stroke-width="1.5"/><path d="M276 55l-6 14 16-14z" fill="#fff" stroke="#0b6e4f" stroke-width="1.5"/><rect x="271" y="52" width="16" height="4" fill="#fff"/>
<text id="msSceneTxt" x="298" y="43" text-anchor="middle" font-size="15" font-weight="700" fill="#0b6e4f">ไทย ✓</text></g>
</svg>
<p>공연이 끝난 뒤, 어린이 프로그램 전에, 팀이 떠나기 전에 <b>현지 분들께 카드를 나눠 주거나 안내판으로 붙여 두세요.</b> 말이 안 통해도 휴대폰으로 그 나라 말 안내가 열려요.</p>
<div class="ms-uses"><span>🎭 무언극·워십 댄스 뜻 풀이</span><span>👨‍👩‍👧 부모님께 일정 안내</span><span>⛪ 팀이 떠난 뒤 다닐 교회</span><span>📖 현지어 성경·영화</span></div>
</div>
</section>
<ol class="ms-steps" aria-label="만드는 순서">
<li><b>한국어로 문장 고르기</b><div class="ms-sv"><span class="ck">☑</span>어린이 프로그램을 열어요.<br><span class="ck">☑</span>참가비는 없어요. 무료예요.</div></li>
<li><b>QR 카드 인쇄해서 나눠 주기</b><div class="ms-sv cards" aria-label="명함 카드 10장"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></li>
<li><b>현지 분이 찍으면 현지어로</b><div class="ms-sv local" id="msStep3"></div></li>
</ol>
<button class="r-btn main ms-start" type="button" id="msHeroStart">이 견본으로 바로 시작하기 ↓</button>
<div class="ms-cols" id="msForm">
<div class="ms-form">
<span class="ms-lab">① 가는 나라 언어 · 색</span>
<div class="ms-row"><select id="msLang" aria-label="현지 언어" style="flex:1"></select></div>
<div class="ms-pal" id="msPal" role="group" aria-label="색" style="margin-top:8px"></div>
<div class="ms-safe"><label><input type="checkbox" id="msSafe"> 보안 모드 (보안 지역·창의적 접근 지역)</label>
<span class="ms-note" style="display:block;margin:2px 0 0 24px">팀·교회 이름, 연락처, 십자가로세로 표시를 QR 주소에 넣지 않아요. 신앙 문장(✝)을 고르면 알려 드려요.</span></div>
<div class="ms-warn" id="msWarn"></div>
<span class="ms-lab">② 어떤 카드를 만들까요? (누르면 추천 문장이 골라져요)</span>
<div class="ms-packs" id="msPacks"></div>
<span class="ms-lab">③ 전할 문장을 한국어로 고르세요 <span id="msCount" style="font-weight:400;color:#667"></span> <button class="r-mini" type="button" id="msClear" style="margin-left:6px">모두 빼기</button></span>
<div class="ms-trans" id="msTrans"></div>
<div id="msList"></div>
<div id="msSlotWrap" class="ms-slots" style="display:none"><span class="ms-lab">④ 빈칸 채우기 (날짜·시간·요일은 현지어로 자동 표시)</span><div id="msSlots"></div></div>
<details class="ms-own"><summary>✏️ 현지어로 직접 더 쓰기 (현지어를 아는 분만, 선택)</summary>
<p class="ms-note">여기 적은 글은 번역되지 않고 적은 그대로 보여요. 현지어를 아는 선교사님·통역 청년이 쓸 때만 쓰세요. <button class="r-mini" type="button" id="msSample">예시 인사 넣기</button> <button class="r-mini" type="button" id="msReset">직접 쓴 글 지우기</button></p>
{fld("h", "제목", "비워 두면 카드 종류에 맞는 제목이 현지어로 나와요")}
<div id="msTeamRow">{fld("n", "팀·교회 이름", "예: Grace Church Youth Team")}</div>
{fld("a", "우리를 소개합니다", "현지어로 두세 문장", 3)}
{fld("m", "전하고 싶은 말", "현지어로", 3)}
<span class="ms-lab">성경 말씀 (현지어 성경에서 옮겨 적기)</span>
<div class="ms-two"><input id="f_v1r" type="text" placeholder="출처 예: John 3:16" maxlength="60" aria-label="말씀 1 출처"><textarea id="f_v1t" rows="2" placeholder="말씀 1 본문" maxlength="400" aria-label="말씀 1 본문"></textarea></div>
<div class="ms-two"><input id="f_v2r" type="text" placeholder="출처" maxlength="60" aria-label="말씀 2 출처"><textarea id="f_v2t" rows="2" placeholder="말씀 2 본문 (선택)" maxlength="400" aria-label="말씀 2 본문"></textarea></div>
{fld("s", "일정 (줄마다 하나)", "예: 1/14 Kids Camp 2-5PM", 3)}
<span class="ms-lab">함께 볼 링크 (2개까지)</span>
<div class="ms-two"><input id="f_k1n" type="text" placeholder="버튼 이름" maxlength="40" aria-label="링크 1 이름"><input id="f_k1u" type="text" placeholder="https://" maxlength="300" aria-label="링크 1 주소" inputmode="url"></div>
<div class="ms-two"><input id="f_k2n" type="text" placeholder="버튼 이름" maxlength="40" aria-label="링크 2 이름"><input id="f_k2u" type="text" placeholder="https://" maxlength="300" aria-label="링크 2 주소" inputmode="url"></div>
<div id="msContactRow">{fld("c", "연락처", "현지 교회 연락처 등, 개인 번호는 넣지 마세요")}</div>
</details>
<p class="ms-note">팀원 이름·사진·개인 전화번호·여권 정보는 넣지 마세요. QR을 받은 사람은 누구나 볼 수 있고, 한 번 나눠 준 QR은 되돌릴 수 없어요.</p>
</div>
<div class="ms-side">
<div><span class="ms-lab">휴대폰에서 이렇게 보여요 <label style="font-weight:400;color:#445;margin-left:6px"><input type="checkbox" id="msKo"> 한국어 함께 보기</label></span><div class="ms-phone"><div class="mv" id="msView"></div></div></div>
<div class="ms-qr"><span class="ms-lab" style="margin-top:0">QR</span><div id="msQr"></div><div class="ms-den" id="msDen"></div>
<button class="r-btn main" type="button" id="msPrintCards">🪪 명함 카드 10장 인쇄</button>
<button class="r-btn sub" type="button" id="msPrintPoster">🪧 큰 안내판(A4) 인쇄</button>
<button class="r-mini" type="button" id="msCopy">🔗 링크 복사</button>
<button class="r-mini" type="button" id="msOpen">↗ 새 창에서 열어 보기</button>
<button class="r-mini" type="button" id="msReview">📋 현지인 확인용 목록 복사</button>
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
<p class="r-note">QR 그리기: qrcode-generator (Kazuhiko Arase, MIT). 성경 링크: bible.com 각 언어 성서공회 번역. 영화 「예수」: Jesus Film Project(jesusfilm.org). 현지어 문장은 번역 초안이라 쓰기 전에 현지인에게 확인받으세요.</p>
</main>
<script src="/mission/qrcode.js"></script><script src="/mission/phrases.js"></script><script src="/mission/view.js"></script>"""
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
<script src="/mission/phrases.js"></script>
<script src="/mission/view.js"></script>
<script>
(function(){{
  var box=document.getElementById('mv'),code=location.hash.slice(1);
  function msg(t){{box.className='mv-msg';box.innerHTML=t;}}
  if(!code){{msg('Please open this page by scanning the QR code.<br>QR코드로 열어야 내용이 보여요. <a href="/mission/">QR 안내 카드 만들기</a>');return;}}
  MS.unpack(code).then(function(d){{MS.render(d,box);document.title=MS.title(d).split('\\n')[0];document.documentElement.lang=d.l||'en';}},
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


def phrases_js():
    """mission_phrases.py → mission/phrases.js (window.MP). 성경 한국어는 개역한글(BIBLE.csv)."""
    import csv
    import mission_phrases as mp
    kr = {}
    for row in csv.reader(open(os.path.join(ROOT, "BIBLE.csv"), encoding="utf-8")):
        try:
            kr[(int(float(row[0])), int(float(row[1])), int(float(row[2])))] = row[3]
        except ValueError:
            pass
    verses = []
    for v in mp.VERSES:
        b, c, n = v["n"]
        verses.append({"k": v["k"], "b": v["b"], "c": c, "v": n, "ko": kr[(b, c, n)]})
    ids = [it["k"] for it in mp.ITEMS] + [v["k"] for v in mp.VERSES]
    assert len(ids) == len(set(ids)), "문장 id가 겹쳐요"
    for it in mp.ITEMS:
        if it.get("t"):
            continue
        for l in mp.LANGS:
            assert it.get(l), f"{it['k']} {l} 번역 없음"
            assert sorted(re.findall(r"\{(\w+)\}", it[l])) == sorted(re.findall(r"\{(\w+)\}", it["ko"])), f"{it['k']} {l} 빈칸이 한국어와 달라요"
    data = {"langs": mp.LANGS, "cats": mp.CATS, "items": mp.ITEMS, "verses": verses, "books": mp.BOOKS, "bible": mp.BIBLE,
            "film": mp.FILM, "labels": mp.LABELS, "packs": mp.PACKS, "reviewed": mp.REVIEWED}
    return ("/* 단기선교 QR 문장 모음 — build_mission.py 가 mission_phrases.py 로 만든 파일. 직접 고치지 말고 mission_phrases.py 를 고치세요. */\n"
            "window.MP=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")


def main():
    d = os.path.join(ROOT, "mission")
    open(os.path.join(d, "phrases.js"), "w", encoding="utf-8").write(phrases_js())
    os.makedirs(os.path.join(d, "v"), exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    open(os.path.join(d, "v", "index.html"), "w", encoding="utf-8").write(viewer())
    update_sitemap()
    print("단기선교 QR 안내 카드 페이지 생성")


if __name__ == "__main__":
    main()
