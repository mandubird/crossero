# -*- coding: utf-8 -*-
"""교회 초대 QR 페이지 (/c/). 실행: python3 build_church.py && python3 site_chrome.py
- /c/            만들기·고치기 화면 (빈칸 몇 개 → 교회 초대 페이지 + QR + 인쇄)
- /c/<6글자>     교회마다 고정 주소. vercel.json rewrites 가 /c/view/index.html 로 보낸다
- /c/sample      견본 교회 (서버 없이 보임)
- /c/church.js   보기 화면 공용 스크립트 (말씀 본문은 BIBLE.csv 개역한글에서)
저장은 Supabase 'crossero' 프로젝트(iorlddiciajmjczjrhxc)의 crossero_church_* 함수로만 한다.
만들기 화면은 4단계: ① 교회 정보 ② 초대 문구 ③ 디자인(기본·성탄·새가족) ④ 완성(QR·이미지·인쇄·고치기 링크·관리 비밀번호). SQL: supabase/crossero_church_pages.sql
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
    ("invite", "주일예배", "처음 오셔도 괜찮아요", "누구나 편하게 오실 수 있는 교회예요.\n주일예배에 초대합니다.", "마태복음 11:28", "basic"),
    ("welcome", "새가족 환영", "처음 오신 분을 환영해요", "교회가 처음이어도 괜찮아요.\n오시면 반갑게 안내해 드릴게요.", "로마서 15:7", "newface"),
    ("xmas", "성탄절", "Merry Christmas", "성탄 예배에 초대합니다.\n가족, 이웃, 친구와 함께 오세요.", "누가복음 2:11", "xmas"),
    ("newyear", "새해", "새해 복 많이 받으세요", "새해를 말씀으로 시작해요.\n신년 예배에 초대합니다.", "시편 119:105", "basic"),
    ("easter", "부활절", "Happy Easter", "부활절 예배에 초대합니다.\n부활의 기쁨을 함께 나눠요.", "요한복음 11:25", "basic"),
    ("kids", "주일학교", "어린이를 환영해요", "아이와 함께 오세요.\n즐거운 찬양과 말씀, 간식이 기다려요.", "마가복음 10:14", "basic"),
    ("thanks", "추수감사절", "감사가 넘치는 계절", "추수감사 예배에 초대합니다.\n한 해의 감사를 함께 나눠요.", "데살로니가전서 5:18", "basic"),
]


def seasons_json():
    text = vl.load_text()
    out = []
    for k, name, kick, msg, ref, dz in SEASONS:
        n, c, v = vl.parse_ref(ref)
        out.append({"k": k, "name": name, "kick": kick, "msg": msg, "vr": ref, "d": dz, "vt": text[(vl.KO_BOOKS.index(n) + 1, c, v)]})
    return out


def sample(seasons):
    x = [z for z in seasons if z["k"] == "welcome"][0]   # 철과 관계없는 견본(2026-12-31 성탄 견본에서 바꿈)
    return {"n": "늘푸른교회 (견본)", "k": x["kick"], "m": x["msg"], "vr": x["vr"], "vt": x["vt"], "s": x["k"], "o": 0, "d": x["d"],
            "t": "주일예배 오전 11시\n주일학교 오전 9시 30분\n수요예배 저녁 7시 30분",
            "et": "새가족 초청의 날", "ew": "매달 첫째 주일 오전 11시, 본당", "eb": "예배 뒤에 교회를 안내해 드려요.\n따뜻한 차와 간식을 준비했어요.",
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
.cb-wrap [hidden]{display:none!important}
.cb-err{display:block}.cb-mine{display:block}
.cb-back{border:1px solid #cfe0f7;background:#f6f9ff;border-radius:14px;padding:4px 14px 10px;margin:0 0 14px}
.cb-back summary{cursor:pointer;font-weight:800;color:#0b3d73;padding:8px 0;font-size:16px}
.cb-backf{display:grid;grid-template-rows:auto auto;grid-auto-flow:column;grid-auto-columns:1fr 1fr auto;gap:0 10px;align-items:end}
.cb-backf button{grid-row:2;width:auto;margin:0}
.cb-back input,.cb-form input[type=password]{width:100%;box-sizing:border-box;border:1px solid #bcd3f0;border-radius:10px;padding:10px 12px;font-size:16px;font-family:inherit;background:#fff;line-height:1.5}
.cb-stepper{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:6px;padding:0;margin:0 0 14px}
.cb-stepper button{width:100%;border:1px solid #cfe0f7;background:#fff;border-radius:12px;padding:9px 4px;font:inherit;font-size:15px;font-weight:700;color:#456;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:6px}
.cb-stepper b{display:inline-flex;width:24px;height:24px;border-radius:50%;background:#e3ecf8;color:#0b3d73;align-items:center;justify-content:center;font-size:13px;flex:none}
.cb-stepper button[aria-current=step]{background:#0b3d73;color:#fff;border-color:#0b3d73}.cb-stepper button[aria-current=step] b{background:#fff;color:#0b3d73}
.cb-stepper button.done b{background:#1f7a3a;color:#fff}
.cb-wrap .cb-h{margin-top:0}
.cb-nav{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:18px;flex-wrap:wrap}
.cb-nav .r-btn{width:auto;margin:0}
.cb-big{width:100%;font-size:18px;padding:14px;margin-top:10px}
.cb-designs{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.cb-dcard{border:2px solid #dce6f2;background:#fff;border-radius:14px;padding:8px;cursor:pointer;text-align:center;font:inherit;min-width:0}
.cb-dcard[aria-pressed=true]{border-color:#0073e6;box-shadow:0 0 0 3px rgba(0,115,230,.18)}
.cb-dcard b{display:block;font-size:15px;color:#0b3d73;margin-top:6px}.cb-dcard span{display:block;font-size:12px;color:#667;line-height:1.4}
.cb-dthumb{height:170px;overflow:hidden;border-radius:10px;border:1px solid #e5e9ef;pointer-events:none;background:#fff}
.cb-dthumb>div{transform:scale(.34);transform-origin:0 0;width:294%}
.cb-dthumb .cv-quick{position:static}
.cb-res{display:grid;grid-template-columns:190px 1fr;gap:16px;align-items:start;background:#fff;border:1px solid #dce6f2;border-radius:14px;padding:14px;margin-top:12px}
.cb-qr svg{width:100%;height:auto;display:block}
.cb-resr .r-btn,.cb-resr .r-mini{width:100%;margin:4px 0}
.cb-prints{margin-top:10px}.cb-prints .r-mini{margin:4px 6px 0 0}
.cb-wrap .cb-key{padding:14px 16px;margin-top:14px;font-size:14.5px}
.cb-keyh{display:block;font-size:18px}.cb-key p{margin:4px 0}
.cb-wrap .cb-key code{font-size:13px;padding:8px}
.cb-keyb{display:flex;gap:8px;flex-wrap:wrap}.cb-keyb .r-btn{width:auto;flex:1;min-width:170px;margin:4px 0}
.cb-key small{display:block;color:#6b5a2a;font-size:12.5px;line-height:1.6;margin-top:6px}
.cb-pw{background:#f5f7fb;border:1px solid #dce3ee;border-radius:12px;padding:12px 14px;margin-top:12px;font-size:14px;line-height:1.7}
.cb-pw b{color:#0b3d73;font-size:16px}.cb-pw p{margin:4px 0}.cb-pw .r-btn{margin-top:10px}
.cb-wrap .cb-cols{grid-template-columns:minmax(0,1fr) 340px}
.cb-wrap .cb-side{display:block;position:sticky;top:10px}
@media(max-width:860px){.cb-wrap .cb-cols{grid-template-columns:1fr}.cb-wrap .cb-side{position:static}.cb-backf{display:block}.cb-backf button{width:100%;margin-top:10px}.cb-res{grid-template-columns:1fr}.cb-qr{max-width:240px;margin:0 auto;width:100%}.cb-stepper button{flex-direction:column;font-size:13px;gap:2px;padding:7px 2px}}
@media(max-width:560px){.cb-designs{gap:6px}.cb-dthumb{height:140px}.cb-dthumb>div{transform:scale(.24);width:417%}.cb-dcard{padding:5px}.cb-dcard span{display:none}.cb-nav .r-btn{flex:1}}
""" + VIEW_CSS

JS_B = r"""
(function(){
  var KEY='crs_church_v2',OLDKEY='crs_church_v1',MINE='crs_church_mine',C=window.CH;
  var F=['n','t','a','p','ch','k','m','vr','vt','et','ew','eb','u','ul'];
  var S=null,mode={slug:'',token:'',hasPw:false},timer=null,saved='',cur=1;
  function $(id){return document.getElementById(id);}
  function show(id,on){var e=$(id);if(e)e.hidden=!on;}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function seasonOf(k){return C.SEASONS.filter(function(s){return s.k===k;})[0]||C.SEASONS[0];}
  function pickSeason(){var d=new Date(),m=d.getMonth()+1,day=d.getDate(),k='invite';
    if(m===12&&day<=26)k='xmas';else if((m===12&&day>26)||(m===1&&day<=15))k='newyear';else if((m===2&&day>=10)||m===3||(m===4&&day<=10))k='easter';else if(m>=6&&m<=8)k='kids';else if(m===10||m===11)k='thanks';
    return seasonOf(k);}
  function applySeason(x,se){x.s=se.k;x.k=se.kick;x.m=se.msg;x.vr=se.vr;x.vt=se.vt;if(!x._dp)x.d=se.d;}
  function fresh(){var x=JSON.parse(JSON.stringify(C.SAMPLE));x.n='';x.a='';x.p='';x.et='';x.ew='';x.eb='';x.o=0;x._dp=false;applySeason(x,pickSeason());return x;}
  try{S=JSON.parse(localStorage.getItem(KEY)||localStorage.getItem(OLDKEY)||'null');}catch(e){}
  if(!S||typeof S!=='object')S=fresh();
  function store(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
  function mine(){try{return JSON.parse(localStorage.getItem(MINE)||'[]')||[];}catch(e){return [];}}
  function remember(slug,token,name){var a=mine().filter(function(x){return x.slug!==slug;});a.unshift({slug:slug,token:token,n:name});try{localStorage.setItem(MINE,JSON.stringify(a.slice(0,10)));}catch(e){}}
  function forget(slug){try{localStorage.setItem(MINE,JSON.stringify(mine().filter(function(x){return x.slug!==slug;})));}catch(e){}}
  function data(){var d={o:S.o|0,d:C.design(S)};if(S.s)d.s=S.s;F.forEach(function(k){var v=String(S[k]||'').trim();if(v)d[k]=v;});return d;}
  var SITE='https://crossero.com'; // QR·공유·고치기 링크는 미리보기에서 만들어도 항상 실제 주소로
  function pageUrl(slug){return SITE+'/c/'+slug;}
  function editUrl(){return SITE+'/c/#e='+mode.slug+'.'+mode.token;}
  function mk(text,lv){try{var q=qrcode(0,lv);q.addData(text);q.make();return q;}catch(e){return null;}}
  function qrOf(text){var q=mk(text,'M');if(!q)return null;var n=q.getModuleCount(),p='';
    for(var r=0;r<n;r++){for(var c=0;c<n;c++){if(q.isDark(r,c)){var s=c;while(c+1<n&&q.isDark(r,c+1))c++;p+='M'+s+' '+r+'h'+(c-s+1)+'v1h-'+(c-s+1)+'z';}}}
    return {q:q,n:n,svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -2 '+(n+4)+' '+(n+4)+'" shape-rendering="crispEdges" role="img" aria-label="QR"><rect x="-2" y="-2" width="'+(n+4)+'" height="'+(n+4)+'" fill="#fff"/><path d="'+p+'" fill="#000"/></svg>'};}
  function checkLinks(){
    var okCh=!S.ch||!!C.kakaoUrl(S.ch),okU=!S.u||!!C.safeUrl(S.u);
    show('errCh',!okCh);show('errU',!okU);
    return okCh&&okU;
  }
  function thumbs(){var d=data();[].forEach.call(document.querySelectorAll('[data-thumb]'),function(box){var x=JSON.parse(JSON.stringify(d));x.d=box.dataset.thumb;C.render(x,box,{preview:true});});}
  function refresh(){
    F.forEach(function(k){S[k]=$('f_'+k).value;});store();
    C.render(data(),$('cbView'),{preview:true});checkLinks();thumbs();
    if(String(S.n||'').trim())show('errN',false);
    var b=$('cbSave');
    b.disabled=!String(S.n||'').trim();
    if(mode.slug)b.textContent=(JSON.stringify(data())===saved)?'✓ 저장된 상태예요':'💾 고친 내용 저장 (인쇄한 QR에도 바로 반영)';
  }
  function later(){clearTimeout(timer);timer=setTimeout(refresh,200);}
  function fill(){F.forEach(function(k){$('f_'+k).value=S[k]||'';});setPal();setChips();setDesign();refresh();}
  function setPal(){[].forEach.call($('cbPal').children,function(b,i){b.setAttribute('aria-pressed',String(i===(S.o|0)));});}
  function setChips(){[].forEach.call($('cbSeason').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.k===S.s));});}
  function setDesign(){var k=C.design(S);[].forEach.call($('cbDesign').children,function(b){b.setAttribute('aria-pressed',String(b.dataset.k===k));});show('cbPalBox',k==='basic');}
  function step(n){
    if(n>1&&!String(S.n||'').trim()){n=1;show('errN',true);$('f_n').focus();}
    cur=n;[].forEach.call(document.querySelectorAll('.cb-step'),function(s){s.hidden=String(n)!==s.dataset.step;});
    [].forEach.call($('cbStepper').querySelectorAll('button'),function(b){var g=+b.dataset.go;b.setAttribute('aria-current',g===n?'step':'false');b.classList.toggle('done',g<n||(g<4&&!!mode.slug));});
    var top=$('cbStepper');if(top&&top.getBoundingClientRect().top<0)top.scrollIntoView({behavior:'smooth',block:'start'});
    track('church_step',{n:n});
  }
  C.SEASONS.forEach(function(se){var b=document.createElement('button');b.type='button';b.textContent=se.name;b.dataset.k=se.k;
    b.onclick=function(){applySeason(S,se);fill();track('church_season',{k:se.k});};$('cbSeason').appendChild(b);});
  C.DESIGNS.forEach(function(ds){var b=document.createElement('button');b.type='button';b.className='cb-dcard';b.dataset.k=ds.k;
    b.innerHTML='<div class="cb-dthumb"><div data-thumb="'+ds.k+'"></div></div><b>'+esc(ds.name)+'</b><span>'+esc(ds.sub)+'</span>';
    b.onclick=function(){S.d=ds.k;S._dp=true;setDesign();refresh();track('church_design',{k:ds.k});};$('cbDesign').appendChild(b);});
  C.COLORS.forEach(function(c,i){var b=document.createElement('button');b.type='button';b.style.background=c;b.setAttribute('aria-label','색 '+(i+1));b.onclick=function(){S.o=i;setPal();refresh();};$('cbPal').appendChild(b);});
  F.forEach(function(k){$('f_'+k).addEventListener('input',later);});
  [].forEach.call(document.querySelectorAll('[data-next],[data-prev],[data-go]'),function(b){b.addEventListener('click',function(){refresh();step(+(b.dataset.next||b.dataset.prev||b.dataset.go));});});
  function msg(id,t,ok){var m=$(id);m.className='cb-msg '+(ok?'ok':'bad');m.textContent=t;}
  function missing(e){return e&&(e.code==='PGRST202'||e.status===404);}
  function errText(e){
    if(missing(e))return '저장 기능을 준비하고 있어요. 지금은 미리보기만 할 수 있어요.';
    var m=(e&&e.message)||'';
    if(m.indexOf('busy')>=0)return '지금 새 페이지가 많이 만들어지고 있어요. 한 시간쯤 뒤에 다시 눌러 주세요.';
    if(m.indexOf('too_long')>=0)return '글이 너무 길어요. 인사말이나 행사 설명을 조금 줄여 주세요.';
    if(m.indexOf('name_required')>=0)return '교회 이름을 적어 주세요.';
    return '저장하지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요.';
  }
  function pwState(){
    if(mode.hasPw){$('cbPwState').textContent='✓ 관리 비밀번호가 정해져 있어요. 고치기 링크를 잃어버려도 교회 페이지 주소와 이 비밀번호로 다시 들어올 수 있어요.';show('cbPwForm',false);show('cbPwEdit',true);}
    else{$('cbPwState').textContent='정해 두면 고치기 링크를 잃어버려도 교회 페이지 주소와 비밀번호로 다시 들어올 수 있어요. 6글자 이상, 교회 담당자끼리만 아는 것으로 정하세요.';show('cbPwForm',true);show('cbPwEdit',false);}
  }
  function showResult(isNew){
    var url=pageUrl(mode.slug),q=qrOf(url);
    show('cbPre',false);show('cbDone',true);
    $('cbUrl').textContent=url.replace(/^https?:\/\//,'');$('cbQr').innerHTML=q?q.svg:'';
    $('cbKeyUrl').textContent=editUrl();
    show('cbKeyFresh',!!isNew);
    pwState();
    $('cbSave').textContent='✓ 저장된 상태예요';
  }
  $('cbSave').onclick=function(){
    if(!checkLinks()){msg('cbMsg','링크 주소를 확인해 주세요. (③ 디자인 단계의 링크, ① 단계의 카톡 주소)',false);return;}
    var d=data(),b=this;b.disabled=true;b.textContent='저장하는 중…';
    var p=mode.slug?C.rpc('crossero_church_update',{p_slug:mode.slug,p_token:mode.token,p_data:d}).then(function(ok){if(!ok)throw new Error('token');return false;})
                   :C.rpc('crossero_church_create',{p_data:d}).then(function(r){mode.slug=r.slug;mode.token=r.token;mode.hasPw=false;return true;});
    p.then(function(isNew){saved=JSON.stringify(d);remember(mode.slug,mode.token,d.n);showResult(isNew);
        msg('cbMsg',isNew?'✓ 우리 교회 QR이 생겼어요. 아래 고치기 링크를 꼭 보관해 주세요.':'✓ 고친 내용을 저장했어요. 이미 인쇄한 QR에도 바로 반영돼요.',true);
        track(isNew?'church_create':'church_update',{s:d.s||'',d:d.d});b.disabled=false;refresh();})
     .catch(function(e){b.disabled=false;b.textContent=mode.slug?'💾 고친 내용 저장 (인쇄한 QR에도 바로 반영)':'💾 저장하고 우리 교회 QR 받기';
        msg('cbMsg',e&&e.message==='token'?'고치기 링크가 맞지 않아요. 처음 받은 고치기 링크로 다시 열거나, 위쪽 ‘이미 만든 페이지 고치기’에서 관리 비밀번호로 들어와 주세요.':errText(e),false);});
  };
  function copy(text,btn,label){var ok=function(){btn.textContent='✓ 복사했어요';setTimeout(function(){btn.textContent=label;},1600);};
    if(navigator.clipboard)navigator.clipboard.writeText(text).then(ok,function(){prompt('아래 주소를 복사하세요',text);});else prompt('아래 주소를 복사하세요',text);}
  $('cbCopy').onclick=function(){copy(pageUrl(mode.slug),this,'🔗 교회 페이지 링크 복사');track('church_copy');};
  $('cbOpen').onclick=function(){window.open(pageUrl(mode.slug),'_blank','noopener');};
  $('cbKeyCopy').onclick=function(){copy(editUrl(),this,'📋 고치기 링크 복사');track('church_key_copy');};
  $('cbKeyShare').onclick=function(){var t='[보관용] '+(S.n||'교회')+' 초대 페이지 고치기 링크\n교회 담당자만 보관하세요. 이 링크로 인쇄한 QR의 내용을 고칠 수 있어요.\n'+editUrl();
    if(navigator.share)navigator.share({text:t}).catch(function(){});else{copy(t,$('cbKeyCopy'),'📋 고치기 링크 복사');msg('cbKeyMsg','복사했어요. 카톡 PC의 ‘나와의 채팅’에 붙여 넣어 보관하세요.',true);}
    track('church_key_share');};
  function download(href,name){var a=document.createElement('a');a.href=href;a.download=name;document.body.appendChild(a);a.click();a.remove();}
  $('cbPng').onclick=function(){var q=qrOf(pageUrl(mode.slug));if(!q)return;var n=q.n,m=4,sz=1200,cell=Math.floor(sz/(n+m*2)),cv=document.createElement('canvas');
    cv.width=cv.height=cell*(n+m*2);var g=cv.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,cv.width,cv.height);g.fillStyle='#000';
    for(var r=0;r<n;r++)for(var c=0;c<n;c++)if(q.q.isDark(r,c))g.fillRect((c+m)*cell,(r+m)*cell,cell,cell);
    download(cv.toDataURL('image/png'),'church-qr-'+mode.slug+'.png');track('church_png');};
  function wrap(g,text,max){var out=[],line='';String(text).split('').forEach(function(ch){var t=line+ch;if(g.measureText(t).width>max&&line){out.push(line);line=ch;}else line=t;});if(line)out.push(line);return out;}
  $('cbImg').onclick=function(){var q=qrOf(pageUrl(mode.slug));if(!q)return;var d=data(),dk=C.design(d),col=C.color(d),W=1080,H=1350,cv=document.createElement('canvas');cv.width=W;cv.height=H;
    var g=cv.getContext('2d'),font='"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
    var bg=dk==='xmas'?'#0f3d2e':dk==='newface'?'#ffe9d9':col,fg=dk==='newface'?'#7a3418':'#ffffff',acc=dk==='xmas'?'#f3c969':fg;
    g.fillStyle=dk==='newface'?'#fffaf5':'#ffffff';g.fillRect(0,0,W,H);g.fillStyle=bg;g.fillRect(0,0,W,420);
    if(dk==='xmas'){g.fillStyle='#d4a843';g.fillRect(0,420,W,10);}
    g.textAlign='center';g.textBaseline='alphabetic';var y=120;
    if(d.k){g.fillStyle=acc;g.font='700 44px '+font;g.fillText(d.k,W/2,y);y+=30;}
    g.fillStyle=fg;g.font='800 84px '+font;var nl=wrap(g,d.n||'',W-120).slice(0,2);nl.forEach(function(s){y+=96;g.fillText(s,W/2,y);});
    var ml=C.lines(d.m)[0];if(ml){g.font='400 38px '+font;g.globalAlpha=.92;g.fillText(wrap(g,ml,W-140)[0],W/2,Math.min(y+70,400));g.globalAlpha=1;}
    var n=q.n,qs=560,cell=Math.floor(qs/(n+2)),ox=(W-cell*(n+2))/2,oy=480;g.fillStyle='#fff';g.fillRect(ox,oy,cell*(n+2),cell*(n+2));g.fillStyle='#000';
    for(var r=0;r<n;r++)for(var c=0;c<n;c++)if(q.q.isDark(r,c))g.fillRect(ox+(c+1)*cell,oy+(r+1)*cell,cell,cell);
    var by=oy+cell*(n+2)+76;g.fillStyle=col;g.font='800 46px '+font;g.fillText('휴대폰 카메라로 QR을 찍어 보세요',W/2,by);
    g.fillStyle='#444';g.font='400 36px '+font;C.lines(d.t).slice(0,2).forEach(function(s,i){g.fillText(wrap(g,s,W-120)[0],W/2,by+64+i*52);});
    download(cv.toDataURL('image/png'),'church-invite-'+mode.slug+'.png');track('church_img');};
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
  function resetMode(){mode={slug:'',token:'',hasPw:false};saved='';show('cbDone',false);show('cbPre',true);$('cbSave').textContent='💾 저장하고 우리 교회 QR 받기';}
  $('cbNew').onclick=function(){if(!confirm('새 교회 페이지를 처음부터 만들까요? (지금 페이지는 그대로 남아요)'))return;resetMode();S=fresh();$('cbMsg').className='cb-msg';fill();step(1);showMine();};
  $('cbDel').onclick=function(){if(!mode.slug||!confirm('이 교회 페이지를 지울까요? 지우면 되돌릴 수 없고, 이미 나눠 준 QR을 찍으면 "찾을 수 없어요"가 나와요.'))return;
    C.rpc('crossero_church_delete',{p_slug:mode.slug,p_token:mode.token}).then(function(ok){if(!ok)throw new Error('token');forget(mode.slug);resetMode();msg('cbMsg','페이지를 지웠어요.',true);showMine();})
     .catch(function(e){msg('cbMsg',errText(e),false);});};
  $('cbPwEdit').onclick=function(){show('cbPwForm',true);this.hidden=true;$('pw1').focus();};
  $('cbPwSet').onclick=function(){var a=$('pw1').value,b=$('pw2').value,btn=this;
    if(a.length<6){msg('cbPwMsg','비밀번호는 6글자 이상으로 정해 주세요.',false);return;}
    if(a.length>64){msg('cbPwMsg','비밀번호가 너무 길어요. 64글자 안으로 정해 주세요.',false);return;}
    if(a!==b){msg('cbPwMsg','두 칸의 비밀번호가 달라요. 같게 적어 주세요.',false);return;}
    btn.disabled=true;
    C.rpc('crossero_church_set_pw',{p_slug:mode.slug,p_token:mode.token,p_pw:a}).then(function(ok){btn.disabled=false;if(!ok)throw new Error('token');
      mode.hasPw=true;$('pw1').value='';$('pw2').value='';pwState();msg('cbPwMsg','✓ 관리 비밀번호를 정했어요. 교회 페이지 주소('+pageUrl(mode.slug).replace(/^https?:\/\//,'')+')와 함께 기억해 두세요.',true);track('church_pw_set');})
     .catch(function(e){btn.disabled=false;msg('cbPwMsg',missing(e)?'관리 비밀번호 기능은 곧 열려요. 지금은 고치기 링크를 꼭 보관해 주세요.':(e&&e.message==='token')?'고치기 링크가 맞지 않아요.':((e&&e.message||'').indexOf('pw_rule')>=0?'비밀번호는 6~64글자로 정해 주세요.':'저장하지 못했어요. 다시 눌러 주세요.'),false);});
  };
  function openEdit(slug,token,note){
    
    return C.rpc('crossero_church_owner_get',{p_slug:slug,p_token:token}).then(function(r){
      if(!r||!r.data){$('cbBack').open=true;msg('rcMsg','이 고치기 링크로는 페이지를 찾을 수 없어요. 링크가 잘렸거나, 관리 비밀번호로 들어와서 링크가 새로 바뀌었을 수 있어요. 아래에 교회 페이지 주소와 관리 비밀번호를 넣어 들어와 주세요.',false);return;}
      mode={slug:slug,token:token,hasPw:!!r.has_pw};S=r.data;S._dp=true;saved=JSON.stringify(data());remember(slug,token,r.data.n);fill();showResult(false);step(4);
      msg('cbMsg',(note?note+' ':'')+'✓ 불러왔어요. 위 단계를 눌러 고친 뒤 저장하면 인쇄한 QR에도 바로 반영돼요. 지금까지 '+(r.views|0)+'번 열렸어요.'+(r.hidden?' (지금은 운영자가 숨긴 상태예요)':''),true);
      show('cbMine',false);$('cbBack').open=false;track('church_edit_open');
    }).catch(function(e){$('cbBack').open=true;msg('rcMsg',errText(e),false);});
  }
  function slugFrom(v){v=String(v||'').trim().toLowerCase().replace(/[?#].*$/,'').replace(/\/+$/,'');var m=/(?:^|\/c\/|^)([a-z0-9]{6})$/.exec(v);return m?m[1]:'';}
  $('rcGo').onclick=function(){var slug=slugFrom($('rcAddr').value),pw=$('rcPw').value,btn=this;
    if(!slug){msg('rcMsg','교회 페이지 주소를 확인해 주세요. 예: crossero.com/c/abc234',false);return;}
    if(!pw){msg('rcMsg','관리 비밀번호를 적어 주세요.',false);return;}
    btn.disabled=true;msg('rcMsg','확인하는 중…',true);
    C.rpc('crossero_church_pw_login',{p_slug:slug,p_pw:pw}).then(function(r){btn.disabled=false;
      if(!r||!r.token){msg('rcMsg','주소나 비밀번호가 맞지 않아요. 비밀번호를 정하지 않은 페이지는 고치기 링크로만 들어올 수 있어요.',false);return;}
      $('rcPw').value='';msg('rcMsg','✓ 들어왔어요.',true);track('church_pw_login');
      openEdit(r.slug,r.token,'새 고치기 링크가 만들어졌어요. 예전 고치기 링크는 이제 쓸 수 없으니, 아래 새 링크를 보관해 주세요.');})
     .catch(function(e){btn.disabled=false;var m=(e&&e.message)||'';
      msg('rcMsg',missing(e)?'관리 비밀번호로 들어오는 기능은 곧 열려요. 지금은 고치기 링크로 열어 주세요.':m.indexOf('locked')>=0?'비밀번호를 여러 번 틀려서 30분 동안 잠겼어요. 고치기 링크로는 지금도 들어올 수 있어요.':'확인하지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요.',false);});
  };
  function showMine(){var a=mine(),box=$('cbMine');if(!a.length||mode.slug){box.hidden=true;return;}
    box.hidden=false;box.innerHTML='<b>이 휴대폰(컴퓨터)에서 만든 페이지</b><br>';
    a.forEach(function(x){var b=document.createElement('button');b.type='button';b.className='r-mini';b.textContent='✏️ '+(x.n||x.slug)+' 고치기';b.onclick=function(){openEdit(x.slug,x.token);};box.appendChild(b);});}
  (function(){var q=qrOf(SITE+'/c/sample');if(q)[].forEach.call(document.querySelectorAll('[data-qr=sample]'),function(e){e.innerHTML=q.svg;});
    C.render(C.SAMPLE,$('hxPhone'),{preview:true});})();
  fill();showMine();step(1);
  var m=/^#e=([a-z0-9]{6})\.([a-f0-9]{64})$/.exec(location.hash);
  if(m){history.replaceState(null,'',location.pathname);openEdit(m[1],m[2]);}
  else if(mine().length){$('cbBack').open=true;}
})();
"""


def page():
    title = "교회 초대 QR 페이지 만들기 - 인쇄한 뒤에도 고칠 수 있는 교회 QR | 십자가로세로"
    desc = ("전도지·초대 카드·전도 물티슈·주보에 넣는 교회 초대 QR을 무료로 만드세요. 교회 이름과 예배 시간만 바꾸면 "
            "예배 안내·오시는 길·행사·문의가 담긴 휴대폰 페이지와 QR이 생기고, 인쇄한 뒤에도 같은 QR로 내용을 고칠 수 있어요.")
    faq = [("어떻게 만드나요?", "네 단계예요. ① 교회 이름·예배 시간·주소·전화를 적고 ② 성탄절·새가족 환영 같은 초대 문구를 고르고 ③ 디자인(기본·성탄·새가족)을 고른 뒤 ④ 저장하면 crossero.com/c/ 뒤에 여섯 글자가 붙은 교회 주소와 QR이 생겨요. 오른쪽 휴대폰 화면이 바로바로 바뀌어요."),
           ("인쇄한 뒤에 시간이나 행사가 바뀌면요?", "QR은 그대로 두고 내용만 고치면 됩니다. 고치기 링크로 열어 고치고 저장하면, 이미 나눠 준 전도지·물티슈의 QR을 찍어도 고친 내용이 보여요."),
           ("고치기 링크는 어떻게 보관하나요?", "저장하면 고치기 링크가 크게 보입니다. ‘카톡으로 나에게 보내기’를 눌러 카톡 ‘나와의 채팅’에 보관하세요. 이 링크가 있으면 누구나 고칠 수 있으니 담당자끼리만 나누세요."),
           ("고치기 링크를 잃어버리면요?", "저장한 뒤 ‘관리 비밀번호’를 정해 두세요. 그러면 이 화면 위쪽 ‘이미 만든 페이지 고치기’에서 교회 페이지 주소와 비밀번호로 다시 들어올 수 있어요. 이때 새 고치기 링크가 만들어지고 예전 링크는 더 이상 쓸 수 없어요. 비밀번호를 여러 번 틀리면 30분 동안 잠깁니다."),
           ("가입해야 하나요?", "아니요. 아이디 없이 고치기 링크와 관리 비밀번호로 관리합니다. 만든 휴대폰에서는 위쪽 ‘이미 만든 페이지 고치기’에 그 페이지가 보여요."),
           ("QR을 찍은 사람은 무엇을 보나요?", "교회 이름과 인사말, 말씀, 이번 행사, 예배 안내, 오시는 길이 나오고, 화면 아래에 전화 걸기·네이버 지도·카카오맵·카톡 문의 버튼이 따라다녀요. 지도 버튼을 누르면 교회 주소로 지도가 열리고, 거기서 길찾기를 누르면 됩니다. 빈 칸은 버튼이 생기지 않아요."),
           ("어떤 정보를 넣으면 되나요?", "교회가 바깥에 알리고 싶은 것만 넣으세요. 교회 이름, 예배 시간, 주소, 교회 대표 전화, 카카오톡 채널 정도면 충분합니다. 교인 명단이나 개인 전화번호는 넣지 마세요. QR을 받은 사람은 누구나 볼 수 있어요."),
           ("전도 물티슈나 현수막 업체에 QR을 보내려면요?", "완성 단계에서 ‘QR 그림 저장’을 누르면 큰 QR 그림이 내려받아집니다. 카톡 단체방이나 캔바에 올릴 그림은 ‘인쇄용 이미지 저장’을 누르세요."),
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
<div class="hx-use"><div class="hx-scene"><div class="mk-card"><div class="hx-qr" data-qr="sample"></div><i>처음 오셔도 괜찮아요<b>늘푸른교회</b>찍으면 오시는 길</i></div></div><b>초대 카드</b><span>A4 한 장에 10장 바로 인쇄</span></div>
<div class="hx-use"><div class="hx-scene"><div class="mk-fly"><div class="hd">새가족 초청의 날에<br>초대합니다</div><div class="ln"></div><div class="ln"></div><div class="ln s"></div><div class="ln s"></div><div class="hx-qr" data-qr="sample"></div></div></div><b>전단지·주보 한 칸</b><span>종이에 다 못 넣는 안내를 QR로</span></div>
<div class="hx-use"><div class="hx-scene"><div class="mk-ban"><i>늘푸른교회<small>새가족 초청 · 주일 11시</small></i><div class="hx-qr" data-qr="sample"></div></div></div><b>교회 앞 현수막·게시판</b><span>지나가는 분도 바로 확인</span></div>
</div>
<div class="hx-steps"><span>① 교회 정보</span><span>② 초대 문구</span><span>③ 디자인</span><span>④ 완성: QR·인쇄</span><span>✏️ 시간이 바뀌면 내용만 고치기, QR은 그대로</span></div>
</section>
<div id="cbStart"></div>
<details class="cb-back" id="cbBack"><summary>✏️ 이미 만든 페이지가 있나요? 여기서 고치기</summary>
<div class="cb-mine" id="cbMine" hidden></div>
<p class="cb-note">고치기 링크가 있으면 그 링크를 그냥 여세요. 링크를 잃어버렸다면 교회 페이지 주소와 관리 비밀번호로 들어올 수 있어요.</p>
<div class="cb-backf">
<label class="cb-lab" for="rcAddr">교회 페이지 주소</label><input id="rcAddr" type="text" placeholder="예: crossero.com/c/abc234" autocomplete="off" autocapitalize="off" maxlength="80">
<label class="cb-lab" for="rcPw">관리 비밀번호</label><input id="rcPw" type="password" autocomplete="current-password" maxlength="64">
<button class="r-btn main" type="button" id="rcGo">들어가기</button>
</div>
<div class="cb-msg" id="rcMsg" role="status"></div>
</details>
<ol class="cb-stepper" id="cbStepper" aria-label="만드는 순서">
<li><button type="button" data-go="1"><b>1</b>교회 정보</button></li>
<li><button type="button" data-go="2"><b>2</b>초대 문구</button></li>
<li><button type="button" data-go="3"><b>3</b>디자인</button></li>
<li><button type="button" data-go="4"><b>4</b>완성</button></li>
</ol>
<div class="cb-cols">
<div class="cb-form">
<section class="cb-step" data-step="1">
<h2 class="cb-h">① 우리 교회 정보</h2>
<p class="cb-note">네 칸만 채우면 돼요. 전화와 주소를 넣으면 방문자 화면에 <b>전화 걸기·지도</b> 버튼이 생겨요.</p>
{fld("n", "교회 이름 *", "예: 늘푸른교회", mx=40)}
<p class="cb-err" id="errN" hidden>교회 이름을 적어 주세요.</p>
{fld("t", "예배 시간 <small>줄마다 하나</small>", "주일예배 오전 11시", 3, 300)}
{fld("a", "주소 <small>지도 버튼이 자동으로 생겨요</small>", "예: ○○시 ○○구 ○○로 12", mx=100)}
{fld("p", "교회 전화 <small>전화 걸기 버튼이 생겨요</small>", "예: 02-000-0000", mx=20, im=' inputmode="tel"')}
<details class="cb-more"><summary>카카오톡 문의 버튼 넣기 (선택)</summary>
{fld("ch", "카카오톡 채널·오픈채팅 주소", "https://pf.kakao.com/...", mx=300, im=' inputmode="url"')}
<p class="cb-err" id="errCh" hidden>카카오톡 채널(pf.kakao.com)이나 오픈채팅(open.kakao.com) 주소만 넣을 수 있어요.</p>
</details>
<p class="cb-note">교회가 바깥에 알리고 싶은 정보만 넣으세요. 교인 이름이나 개인 전화번호는 넣지 마세요. QR을 받은 사람은 누구나 볼 수 있어요.</p>
<div class="cb-nav"><span></span><button class="r-btn main" type="button" data-next="2">다음: 초대 문구 고르기 →</button></div>
</section>
<section class="cb-step" data-step="2" hidden>
<h2 class="cb-h">② 초대 문구 고르기</h2>
<p class="cb-note">하나를 누르면 인사말과 말씀이 바뀌어요. 고른 뒤 글을 고쳐 써도 돼요.</p>
<div class="cb-chips" id="cbSeason" role="group" aria-label="초대 문구"></div>
{fld("k", "맨 위 작은 글", "예: Merry Christmas", mx=40)}
{fld("m", "인사말", "", 3, 300)}
<details class="cb-more"><summary>말씀 바꾸기</summary>
{fld("vr", "말씀 출처", "예: 누가복음 2:11", mx=40)}
{fld("vt", "말씀 본문", "", 2, 300)}
</details>
<details class="cb-more"><summary>이번 행사 알리기 (선택)</summary>
{fld("et", "행사 이름", "예: 새가족 초청의 날", mx=60)}
{fld("ew", "언제·어디서", "예: 12월 24일(목) 저녁 7시, 본당", mx=80)}
{fld("eb", "한두 줄 설명", "", 2, 300)}
</details>
<div class="cb-nav"><button class="r-btn sub" type="button" data-prev="1">← 이전</button><button class="r-btn main" type="button" data-next="3">다음: 디자인 고르기 →</button></div>
</section>
<section class="cb-step" data-step="3" hidden>
<h2 class="cb-h">③ 디자인 고르기</h2>
<p class="cb-note">QR을 찍은 분이 보는 휴대폰 화면이에요. 우리 교회 글로 바로 보여 드려요.</p>
<div class="cb-designs" id="cbDesign" role="group" aria-label="디자인"></div>
<div id="cbPalBox"><span class="cb-lab">색</span><div class="cb-pal" id="cbPal" role="group" aria-label="색"></div></div>
<details class="cb-more"><summary>더 알아보기 링크 넣기 (선택): 유튜브·홈페이지</summary>
{fld("u", "링크 주소", "https://", mx=300, im=' inputmode="url"')}
<p class="cb-err" id="errU" hidden>https:// 로 시작하는 주소만 넣을 수 있어요.</p>
{fld("ul", "링크 버튼 이름", "예: 지난 설교 보기", mx=30)}
</details>
<div class="cb-nav"><button class="r-btn sub" type="button" data-prev="2">← 이전</button><button class="r-btn main" type="button" data-next="4">다음: 완성하기 →</button></div>
</section>
<section class="cb-step" data-step="4" hidden>
<h2 class="cb-h">④ 완성</h2>
<div id="cbPre" class="cb-wait">저장하면 우리 교회만의 <b>고정 주소</b>와 <b>QR</b>이 생겨요. 인쇄한 뒤에도 같은 QR로 내용을 고칠 수 있어요.</div>
<button class="r-btn main cb-big" type="button" id="cbSave">💾 저장하고 우리 교회 QR 받기</button>
<div class="cb-msg" id="cbMsg" role="status"></div>
<div id="cbDone" hidden>
<div class="cb-res">
<div class="cb-qr" id="cbQr"></div>
<div class="cb-resr">
<span class="cb-lab" style="margin-top:0">우리 교회 페이지 주소</span>
<div class="cb-url" id="cbUrl"></div>
<button class="r-btn main" type="button" id="cbPng">⬇️ QR 그림 저장 (물티슈·현수막 업체용)</button>
<button class="r-btn sub" type="button" id="cbImg">🖼 인쇄용 이미지 저장 (카톡·캔바용)</button>
<button class="r-mini" type="button" id="cbCopy">🔗 교회 페이지 링크 복사</button>
<button class="r-mini" type="button" id="cbOpen">↗ 열어 보기</button>
</div>
</div>
<div class="cb-prints">
<button class="r-mini" type="button" id="cbCards">🪪 초대 카드 10장 바로 인쇄 (A4)</button>
<button class="r-mini" type="button" id="cbPoster">🪧 A4 포스터 바로 인쇄</button>
<p class="cb-note">인쇄 창에서 <b>배경 그래픽 켜기</b>, 여백 <b>없음</b>, 배율 <b>100%</b>.</p>
</div>
<div class="cb-key" id="cbKey">
<b class="cb-keyh">🔑 고치기 링크: 꼭 보관하세요</b>
<p id="cbKeyFresh">이 링크가 있어야 인쇄한 뒤에도 시간이나 행사를 고칠 수 있어요. 지금 카톡 ‘나와의 채팅’에 보내 두세요.</p>
<code id="cbKeyUrl"></code>
<div class="cb-keyb"><button class="r-btn main" type="button" id="cbKeyShare">💬 카톡으로 나에게 보내기</button><button class="r-btn sub" type="button" id="cbKeyCopy">📋 고치기 링크 복사</button></div>
<small>휴대폰: 공유 창에서 카카오톡 → ‘나와의 채팅’을 고르세요. 컴퓨터: 복사한 뒤 카톡 PC ‘나와의 채팅’에 붙여 넣으세요. 이 링크가 있으면 누구나 고칠 수 있으니 담당자끼리만 나누세요.</small>
<div class="cb-msg" id="cbKeyMsg" role="status"></div>
</div>
<div class="cb-pw" id="cbPw">
<b>🔒 관리 비밀번호 (추천)</b>
<p id="cbPwState"></p>
<div id="cbPwForm">
<label class="cb-lab" for="pw1">관리 비밀번호 <small>6글자 이상</small></label><input id="pw1" type="password" autocomplete="new-password" maxlength="64">
<label class="cb-lab" for="pw2">한 번 더</label><input id="pw2" type="password" autocomplete="new-password" maxlength="64">
<button class="r-btn main" type="button" id="cbPwSet">비밀번호 정하기</button>
</div>
<button class="r-mini" type="button" id="cbPwEdit" hidden>비밀번호 바꾸기</button>
<div class="cb-msg" id="cbPwMsg" role="status"></div>
</div>
<div class="cb-nav"><button class="r-mini" type="button" id="cbNew">＋ 다른 교회 페이지 새로 만들기</button><button class="r-mini" type="button" id="cbDel" style="color:#a11">🗑 이 페이지 지우기</button></div>
</div>
<div class="cb-nav"><button class="r-btn sub" type="button" data-prev="3">← 디자인으로</button><span></span></div>
</section>
</div>
<div class="cb-side">
<span class="cb-lab" style="margin-top:0">QR을 찍으면 이렇게 보여요</span>
<div class="cb-phone"><div id="cbView"></div></div>
</div>
</div>
<h2>어디에 붙이면 좋을까요</h2>
<div class="cb-tip">
<div><b>전도지·초대 카드</b>종이에 다 못 넣는 예배 시간, 오시는 길, 행사 안내를 QR 하나로 보여 줘요.</div>
<div><b>전도 물티슈·핫팩 라벨</b>QR 그림을 저장해 업체에 보내세요. 나눠 준 뒤 시간이 바뀌어도 QR은 그대로예요.</div>
<div><b>주일학교 부모 안내</b>아이 손에 들려 보내는 안내문에 넣으면 부모님이 집에서 찍어 봐요.</div>
<div><b>교회 앞 게시판·현수막</b>지나가는 분이 행사와 예배 시간을 바로 확인해요.</div>
</div>
<p class="r-p">절기 인쇄물은 <a href="/flyer/">교회 행사 전단지 만들기</a>, 말씀을 카드로 나누려면 <a href="/cards/make/">말씀카드 만들기</a>, 설까지 교회 자료를 한 번에 쓰려면 <a href="/church-pack/">교회 절기팩</a>을 함께 보세요.</p>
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
