# -*- coding: utf-8 -*-
"""인사말·문구 모음 (/greetings/) 생성. 실행: python3 build_greetings.py && python3 site_chrome.py
받는 사람·말투·길이를 고르면 카톡·문자·DM에 붙여넣을 문구만 남고, 누르면 복사된다(보내기 기능은 없음).
문구 데이터는 greetings_data.py, 양띠 이미지는 gen_greeting_images.py 가 만든다.
페이지: /greetings/ 허브, /greetings/new-year/ (2027 새해, 전체 필터), /greetings/year-end/ (12월·연말),
        /greetings/new-year/{boss,client,parents,friends,church}.html (검색 의도별), /greetings/new-year/images.html (양띠 이미지)
다음 묶음(설날·생일·경조사·직장)은 greetings_data.OCC/MSG 에 더하고 PAGES 에 페이지를 한 줄 더하면 된다.
허브의 '준비 중' 칸은 SOON 목록."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import greetings_data as gd
import greetings_emoji as ge
import gen_greeting_images as gi
import verse_lib

TO = dict(gd.TO)
TONE = dict(gd.TONES)

# 페이지 설정: 주소, 상황, 받는 사람(없으면 전체), 제목, 설명, h1, 머리 글, 함께 보여 줄 연말 문구 여부, FAQ
PAGES = [
    {"slug": "new-year/boss", "occ": "ny", "to": ["boss", "coworker"], "ye": True,
     "title": "직장상사·동료에게 보내는 새해 인사말 2027 - 정중한 신년 문자·카톡 복사",
     "desc": "부장님·팀장님 같은 직장상사와 동료·후배에게 보낼 2027년 새해 인사말. 정중한 신년 인사부터 가볍고 센스 있는 문구까지, 누르면 바로 복사됩니다. 연말 감사 인사도 함께 있어요.",
     "h1": "직장상사·동료에게 보내는 새해 인사말", "lead": "윗사람에게는 <b>정중하게</b>, 동료에게는 <b>가볍고 따뜻하게</b>. 받는 사람과 말투를 고르고 문구를 누르면 복사돼요. 카톡·문자에 붙여넣기만 하면 됩니다.",
     "faq": [("직장상사에게 새해 인사는 언제 보내나요?", "1월 1일 오전이나 새해 첫 출근 전날 저녁이 무난합니다. 자정 무렵에는 연락이 몰리니 피하는 편이 좋아요. 설 명절이 따로 있다면 설 전에 한 번 더 짧게 인사해도 좋습니다."),
             ("단체 대화방에 보내도 되나요?", "팀 전체 방에는 짧은 인사가 어울리고, 상사 한 분께는 개인 메시지로 이름을 넣어 보내면 더 정성스럽게 느껴집니다. 위의 이름 칸에 호칭을 쓰면 문구 속 ○○ 자리에 들어가요."),
             ("너무 딱딱하지 않게 하고 싶어요.", "말투에서 '친근하게'나 '마음을 담아'를 고르면 예의는 지키면서 덜 딱딱한 문구가 남습니다.")]},
    {"slug": "new-year/client", "occ": "ny", "to": ["client"], "ye": True,
     "title": "거래처·고객 새해 인사말 2027 - 신년 인사 문자·카톡 문구 복사",
     "desc": "거래처 담당자와 단골 고객에게 보낼 2027년 새해 인사말과 연말 감사 인사. 격식 있는 신년 인사, 가게 손님용 짧은 인사까지 누르면 복사됩니다.",
     "h1": "거래처·고객에게 보내는 새해 인사말", "lead": "지난 한 해의 <b>감사</b>와 올해의 <b>다짐</b>을 짧게 담는 것이 기본이에요. 문구를 누르면 복사되고, 단체 문자에 쓸 때는 이름 칸을 비워 두세요.",
     "faq": [("거래처 새해 인사에 꼭 들어갈 말은?", "지난 한 해의 협조에 대한 감사, 새해에도 잘 부탁드린다는 인사, 상대 회사와 담당자의 건강·번창을 비는 말이면 충분합니다. 길게 쓰기보다 세 문장 안팎이 읽기 좋아요."),
             ("고객 단체 문자로 보내도 되나요?", "광고 문자로 보일 수 있으니 할인·홍보 문구는 빼고 감사 인사만 짧게 보내는 것이 좋습니다. 영리 목적의 광고성 정보를 보낼 때는 받는 사람의 사전 동의가 필요하다는 점도 기억하세요."),
             ("연말에 보내는 게 좋을까요, 새해에 보내는 게 좋을까요?", "둘 다 괜찮습니다. 12월 마지막 주에는 감사 인사를, 1월 첫 주에는 새해 인사를 보내면 자연스럽습니다. 아래에 연말 문구도 함께 모아 두었어요.")]},
    {"slug": "new-year/parents", "occ": "ny", "to": ["parents", "family", "relatives"], "ye": True,
     "title": "부모님께 보내는 새해 인사말 2027 - 가족·친척 어른·조부모 신년 문자",
     "desc": "부모님, 할머니·할아버지, 친척 어른, 형제자매에게 보낼 2027년 새해 인사말. 마음을 담은 긴 인사부터 짧은 카톡 문구까지 누르면 복사됩니다.",
     "h1": "부모님·가족께 보내는 새해 인사말", "lead": "자주 못 하던 말을 새해에 꺼내기 좋아요. <b>감사</b>, <b>건강</b>, <b>자주 찾아뵙겠다는 약속</b>이 부모님께 가장 반가운 세 가지입니다.",
     "faq": [("부모님께 새해 인사, 전화가 나을까요 문자가 나을까요?", "가능하면 전화가 가장 반갑습니다. 전화 전에 마음을 정리하거나, 전화가 어려운 시간에는 문자에 진심을 담아 보내고 다음 날 통화하는 것도 좋아요."),
             ("시부모님·장인 장모님께도 써도 되나요?", "네. '정중하게'를 고르면 어른께 드리기 알맞은 문구가 남습니다. 문구 속 '엄마, 아빠'는 '어머님, 아버님'으로 바꿔 보내세요."),
             ("교회 다니시는 부모님께 드릴 문구도 있나요?", "있습니다. 신앙 표시가 붙은 문구를 고르거나, 위의 '말씀 한 줄 붙이기'에서 말씀을 고르면 복사할 때 성경 구절이 함께 붙어요.")]},
    {"slug": "new-year/friends", "occ": "ny", "to": ["friend", "partner"], "ye": True,
     "title": "친구에게 보내는 새해 인사말 2027 - 짧고 센스 있는 카톡 문구 (양띠)",
     "desc": "친구와 연인에게 보낼 2027년 새해 인사말. '복은 양껏 받아' 같은 양띠 센스 문구, 오랜만에 연락하는 친구에게 보낼 인사, 짧은 한 줄 문구까지 누르면 복사됩니다.",
     "h1": "친구·연인에게 보내는 새해 인사말", "lead": "친구에게는 <b>짧고 가볍게</b>, 연인에게는 <b>조금 더 다정하게</b>. 2027년은 양띠 해라서 '복은 양껏 받아' 같은 말장난도 잘 어울려요.",
     "faq": [("오랜만에 연락하는 친구에게는 뭐라고 보내나요?", "'새해 되니까 네 생각이 나서'처럼 연락한 이유를 가볍게 밝히고, 만나자는 말로 끝내면 부담이 없습니다. 아래 목록에 그런 문구가 있어요."),
             ("양띠 새해 말장난 문구가 있나요?", "'올해 복은 양껏 받아!', '복은 양보하지 말고 양껏 챙겨!'처럼 양과 '양껏'을 엮은 문구가 있습니다. 말투에서 '재치 있게'를 고르세요."),
             ("이미지도 같이 보내고 싶어요.", "아래 양띠 새해 이미지 5종을 무료로 저장해 문구와 함께 보내세요. 십자가로세로가 직접 그린 그림이라 마음껏 쓰셔도 됩니다.")]},
    {"slug": "new-year/church", "occ": "ny", "to": ["pastor", "church"], "ye": True,
     "title": "목사님·성도에게 보내는 새해 인사말 2027 - 교회 신년 인사 문구와 말씀",
     "desc": "목사님, 사모님, 교회 성도와 교회학교 선생님께 보낼 2027년 새해 인사말과 연말 감사 인사. 축복의 말씀(민수기 6:24, 시편 23:1 등)을 붙여 복사할 수 있습니다.",
     "h1": "목사님·성도에게 보내는 새해 인사말", "lead": "교회 식구에게는 <b>감사</b>와 <b>축복의 기도</b>를 담아 보내세요. '말씀 한 줄 붙이기'에서 구절을 고르면 복사할 때 개역한글 말씀이 함께 붙습니다.",
     "faq": [("목사님께 새해 인사는 언제 드리나요?", "송구영신예배나 신년 첫 주일에 직접 인사드리고, 문자는 1월 1일 낮이나 첫 주일 전후에 드리면 좋습니다. 12월 31일 밤은 예배 준비로 바쁘신 때라 피하는 편이 좋아요."),
             ("새해 인사에 어울리는 성경 구절은?", "민수기 6:24(여호와는 네게 복을 주시고 너를 지키시기를 원하며), 예레미야애가 3:23(이것이 아침마다 새로우니), 시편 23:1(여호와는 나의 목자시니), 요한삼서 1:2(네가 범사에 잘 되고 강건하기를)이 많이 쓰입니다. 모두 위 목록에서 고를 수 있어요."),
             ("양띠 해와 신앙을 함께 담을 수 있을까요?", "양은 성경에서 목자와 양의 비유로 자주 나옵니다. '양 한 마리도 놓치지 않으시는 목자의 사랑' 같은 문구와 시편 23편 이미지를 함께 보내 보세요. 띠 자체에 의미를 두기보다 목자 되신 하나님을 떠올리는 계기로 쓰면 자연스럽습니다.")]},
]

SOON = [("🧧", "설날 인사말", "부모님·친척·거래처 설 문자", "2027년 1월 공개"), ("🎂", "생일·기념일 축하", "생일, 결혼기념일, 승진, 개업", "준비 중"),
        ("🕊️", "위로·조문 문자", "부고 답장, 위로의 말", "준비 중"), ("💼", "직장 인사", "퇴사·이직·인사이동", "준비 중")]

RELATED = [("🎴", "새해 말씀 뽑기", "나에게 주시는 2027 새해 말씀", "/verse/new-year/"), ("🖼️", "새해 말씀카드", "이미지로 저장하는 말씀카드", "/cards/new-year/"),
           ("⏱️", "송구영신 카운트다운", "12월 31일 큰 화면 카운트다운", "/verse/new-year/countdown/"), ("🎆", "송구영신 예배 자료", "예배 순서·낭독·스킷 대본", "/newyear/")]

LUNAR = "띠는 보통 음력 설(2027년 2월 7일)을 기준으로 바뀝니다. 1월 1일 인사에 양띠 이야기를 써도 괜찮지만, 정확히 따지면 양띠 해는 설날부터예요."

G_CSS = """
.gr-wrap{max-width:var(--w-read,820px);margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.gr-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.gr-wrap h2{font-size:20px;margin:28px 0 10px;color:#0b3d73;word-break:keep-all}
.gr-crumb{font-size:13.5px;color:#667;margin:0 0 4px}.gr-crumb a{color:#556}
.gr-tools{background:#f6f9ff;border:1px solid #d6e4f6;border-radius:14px;padding:12px 12px 6px;margin:12px 0 10px}
.gr-row{margin:0 0 8px}.gr-row>span{display:block;font-size:13px;font-weight:700;color:#0b3d73;margin:0 0 5px}
.gr-chips{display:flex;flex-wrap:wrap;gap:6px}
.gr-chips button{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:20px;padding:7px 13px;font-size:14.5px;cursor:pointer;font-family:inherit;min-height:40px}
.gr-chips button[aria-pressed=true]{background:#0073e6;border-color:#0073e6;color:#fff;font-weight:700}
.gr-opt{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:4px 0 8px}
.gr-opt label{font-size:13px;font-weight:700;color:#0b3d73;display:block;margin:0 0 4px}
.gr-opt input,.gr-opt select{width:100%;box-sizing:border-box;min-height:44px;border:1px solid #bcd3f0;border-radius:10px;padding:0 10px;font-size:16px;font-family:inherit;background:#fff}
.gr-count{font-size:14px;color:#556;margin:8px 2px}
.gr-list{display:grid;gap:10px}
.gr-card{border:1px solid #dbe6f3;border-radius:14px;background:#fff;padding:14px 14px 10px;cursor:pointer;transition:border-color .15s,background .15s}
.gr-card:hover{border-color:#0073e6}
.gr-card.done{border-color:#1f8a4c;background:#f3fbf5}
.gr-t{font-size:16.5px;line-height:1.8;margin:0 0 8px;word-break:keep-all;white-space:pre-line}
.gr-pre{font-weight:700;color:#0b3d73}.gr-v{display:block;margin-top:8px;color:#5a6b80;font-size:15px}.gr-v:empty{display:none}
.gr-hint{font-size:13px;color:#5a6b80;margin:6px 0 0}
.gr-t mark{background:#fff1b8;color:inherit;border-radius:4px;padding:0 2px}
.gr-f{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.gr-f i{font-style:normal;font-size:12px;color:#5a6b80;background:#eef3fa;border-radius:10px;padding:3px 8px}
.gr-f i.fa{background:#fdf1e4;color:#9a5a12}
.gr-f button{margin-left:auto;border:0;background:#0073e6;color:#fff;border-radius:10px;padding:8px 14px;font-size:14.5px;font-weight:700;cursor:pointer;font-family:inherit;min-height:40px}
.gr-card.done .gr-f button{background:#1f8a4c}
.gr-hide{display:none!important}
.gr-empty{display:none;padding:18px;text-align:center;color:#667;border:1px dashed #cfdbe9;border-radius:12px}
.gr-imgs{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:12px 0}
.gr-imgs figure{margin:0;border:1px solid #dbe6f3;border-radius:14px;overflow:hidden;background:#fff}
.gr-imgs img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;background:#f2f2f2}
.gr-imgs figcaption{padding:8px 10px 10px;font-size:13.5px;line-height:1.5}
.gr-imgs figcaption b{display:block;color:#0b3d73;font-size:14.5px}
.gr-imgs .gr-ib{display:flex;gap:6px;margin-top:8px}
.gr-imgs .gr-ib a,.gr-imgs .gr-ib button{flex:1;text-align:center;border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:10px;padding:8px 4px;font-size:14px;font-weight:700;text-decoration:none;cursor:pointer;font-family:inherit;min-height:40px;box-sizing:border-box}
.gr-imgs .gr-ib a{background:#0073e6;border-color:#0073e6;color:#fff}
.gr-imgs.big{grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
.gr-note{font-size:13.5px;color:#667;line-height:1.75;margin:8px 0}
.gr-tip{background:#fffaf0;border:1px solid #f0e2bd;border-radius:12px;padding:10px 14px;font-size:14.5px;line-height:1.75;margin:10px 0;word-break:keep-all}
.gr-occ{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:12px 0}
.gr-occ a,.gr-occ div{display:block;border:1px solid #dbe6f3;border-radius:14px;padding:16px;text-decoration:none;color:#222;background:#fff}
.gr-occ a:hover{border-color:#0073e6;background:#f5f9ff}
.gr-occ i{display:block;font-style:normal;font-size:28px;margin-bottom:4px}
.gr-occ b{display:block;font-size:17px;color:#0b3d73;margin:2px 0 4px}.gr-occ span{font-size:14px;color:#556;line-height:1.6}
.gr-occ div{background:#f7f8fa;color:#889}.gr-occ div b{color:#778}.gr-occ em{font-style:normal;font-size:12px;background:#e9edf3;border-radius:10px;padding:2px 8px;color:#667;display:inline-block;margin-top:6px}
.gr-to{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.gr-to a{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:20px;padding:9px 15px;font-size:15px;text-decoration:none;font-weight:700}
.gr-to a:hover{background:#0073e6;color:#fff;border-color:#0073e6}
.gr-sw{display:flex;flex-wrap:wrap;gap:6px}
.gr-sw button{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:20px;padding:7px 13px;font-size:14.5px;cursor:pointer;font-family:inherit;min-height:40px}
.gr-sw button[aria-pressed=true]{background:#0073e6;border-color:#0073e6;color:#fff;font-weight:700}
.gr-emo-box{background:#f6f9ff;border:1px solid #d6e4f6;border-radius:14px;padding:12px 12px 4px;margin:8px 0 10px}
.gr-toast{position:fixed;left:50%;bottom:76px;transform:translateX(-50%);background:#222;color:#fff;padding:11px 18px;border-radius:22px;font-size:15px;z-index:9500;display:none;max-width:88vw;text-align:center;line-height:1.5}
@media(max-width:640px){.gr-wrap{padding:16px 12px 36px}.gr-wrap h1{font-size:22px}.gr-opt{grid-template-columns:1fr}.gr-imgs{grid-template-columns:1fr 1fr}.gr-chips button{padding:7px 11px;font-size:14px}}
"""

JS = r"""
(function(){
  var V=window.GR_VERSES||[];
  var toast=document.createElement('div');toast.className='gr-toast';document.body.appendChild(toast);var tt;
  function say(m){toast.textContent=m;toast.style.display='block';clearTimeout(tt);tt=setTimeout(function(){toast.style.display='none';},2600);}
  var nameIn=document.getElementById('grName'),verseSel=document.getElementById('grVerse');
  try{if(nameIn)nameIn.value=localStorage.getItem('crs_greet_name')||'';if(verseSel)verseSel.value=localStorage.getItem('crs_greet_verse')||'';}catch(e){}
  function nm(){return nameIn?nameIn.value.trim().slice(0,20):'';}
  function vline(){if(!verseSel||verseSel.value==='')return null;return V[+verseSel.value]||null;}
  function paint(){
    var n=nm(),ms=document.querySelectorAll('.gr-t mark'),v=vline();
    for(var i=0;i<ms.length;i++)ms[i].textContent=n||'○○';
    var ps=document.querySelectorAll('.gr-t');
    for(var j=0;j<ps.length;j++){var p=ps[j],c=p.parentNode,k=c.getAttribute('data-pre')||'';
      var pre=p.querySelector('.gr-pre'),vv=p.querySelector('.gr-v');
      if(pre)pre.textContent=(n&&k&&!p.querySelector('mark'))?(k==='n'?n.replace(/\s*님$/,'')+'님, ':n+', '):'';
      if(vv)vv.textContent=v?'“'+v[1]+'” ('+v[0]+')':'';}
  }
  if(nameIn)nameIn.addEventListener('input',function(){try{localStorage.setItem('crs_greet_name',nm());}catch(e){}paint();});
  if(verseSel)verseSel.addEventListener('change',function(){try{localStorage.setItem('crs_greet_verse',verseSel.value);}catch(e){}paint();});
  paint();
  // 이모티콘 사용 설정: .gr-e 자리에 문장 끝 이모티콘을 넣고 빼기 (복사는 보이는 글자 그대로)
  var EK='crs_greet_emo';
  function emoPaint(on){
    var es=document.querySelectorAll('.gr-e');
    for(var i=0;i<es.length;i++){var s=es[i],pu=s.getAttribute('data-p')||'',em=s.getAttribute('data-e')||'';s.textContent=on?(pu==='.'?em:pu+em):pu;}
    var bs=document.querySelectorAll('.gr-emo button[data-emo]');
    for(var j=0;j<bs.length;j++)bs[j].setAttribute('aria-pressed',((bs[j].getAttribute('data-emo')==='1')===on)?'true':'false');
  }
  var emoOn=false;try{emoOn=localStorage.getItem(EK)==='1';}catch(e){}
  emoPaint(emoOn);
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.gr-emo button[data-emo]');if(!b)return;
    var on=b.getAttribute('data-emo')==='1';try{localStorage.setItem(EK,on?'1':'0');}catch(x){}
    emoPaint(on);say(on?'문장 끝에 이모티콘이 붙었어요. 복사하면 그대로 들어가요':'이모티콘 없이 글자만 복사돼요');
    if(window.crsTrack)crsTrack('greet_emoji',{label:on?'on':'off'});
  });
  function copyText(t,ok){
    function fb(){var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.top='-200px';document.body.appendChild(a);a.select();
      try{document.execCommand('copy');ok();}catch(e){say('복사가 안 되면 글자를 길게 눌러 복사해 주세요');}document.body.removeChild(a);}
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,fb);}else fb();
  }
  function doCopy(card){
    var p=card.querySelector('.gr-t'),vv=p.querySelector('.gr-v'),n=nm(),extra='',v=vline();
    var t=p.textContent;if(vv)t=t.slice(0,t.length-vv.textContent.length);t=t.trim();
    if(v)extra='\n\n“'+v[1]+'” ('+v[0]+')';
    copyText(t+extra,function(){
      var d=document.querySelectorAll('.gr-card.done');for(var i=0;i<d.length;i++)d[i].classList.remove('done');
      card.classList.add('done');var b=card.querySelector('.gr-f button');if(b)b.textContent='복사됨 ✓';
      setTimeout(function(){if(b)b.textContent='복사';},2400);
      var hasBlank=!n&&p.querySelector('mark');
      say(hasBlank?'복사됐어요. ○○ 자리에 이름을 넣어 보내세요':(extra?'말씀과 함께 복사됐어요. 카톡·문자에 붙여넣으세요':'복사됐어요. 카톡·문자에 붙여넣으세요'));
      if(window.crsTrack)crsTrack('greet_copy',{label:card.id,verse:extra?'1':'0',page_path:location.pathname});
    });
  }
  document.addEventListener('click',function(e){
    var c=e.target.closest&&e.target.closest('.gr-card');
    if(c&&!(window.getSelection&&String(window.getSelection()).length>1&&!e.target.closest('button')))doCopy(c);
  });
  document.addEventListener('keydown',function(e){var c=e.target.closest&&e.target.closest('.gr-card');if(c&&(e.key==='Enter'||e.key===' ')&&e.target===c){e.preventDefault();doCopy(c);}});
  // 거르기
  var tools=document.querySelector('.gr-tools');
  if(tools){
    var st={to:'',tone:'',len:''};
    var q=new URLSearchParams(location.search);['to','tone','len'].forEach(function(k){if(q.get(k))st[k]=q.get(k);});
    function apply(){
      var groups=tools.querySelectorAll('.gr-chips');
      for(var g=0;g<groups.length;g++){var f=groups[g].getAttribute('data-f'),bs=groups[g].querySelectorAll('button');
        for(var j=0;j<bs.length;j++)bs[j].setAttribute('aria-pressed',bs[j].getAttribute('data-v')===st[f]?'true':'false');}
      var lists=document.querySelectorAll('.gr-list[data-filter]');
      for(var L=0;L<lists.length;L++){
        var cs=lists[L].querySelectorAll('.gr-card'),n=0;
        for(var i=0;i<cs.length;i++){var c=cs[i];
          var ok=(!st.to||(' '+c.getAttribute('data-to')+' ').indexOf(' '+st.to+' ')>=0)&&(!st.tone||c.getAttribute('data-tone')===st.tone)&&(!st.len||c.getAttribute('data-len')===st.len);
          c.classList.toggle('gr-hide',!ok);if(ok)n++;}
        var cnt=document.getElementById(lists[L].getAttribute('data-count'));if(cnt)cnt.textContent=n;
        var em=lists[L].querySelector('.gr-empty');if(em)em.style.display=n?'none':'block';
      }
    }
    tools.addEventListener('click',function(e){var b=e.target.closest('button[data-v]');if(!b)return;var f=b.parentNode.getAttribute('data-f');st[f]=b.getAttribute('data-v');apply();
      if(window.crsTrack)crsTrack('greet_filter',{label:f+':'+st[f]});});
    apply();
  }
  // 이미지 공유(지원하는 휴대폰만)
  var sh=document.querySelectorAll('.gr-share');
  for(var s=0;s<sh.length;s++){(function(b){
    if(!(navigator.share&&navigator.canShare)){b.style.display='none';return;}
    b.addEventListener('click',function(){
      fetch(b.getAttribute('data-src')).then(function(r){return r.blob();}).then(function(bl){
        var f=new File([bl],b.getAttribute('data-name'),{type:'image/jpeg'});
        if(navigator.canShare({files:[f]}))return navigator.share({files:[f]});
        say('이 브라우저는 바로 보내기를 지원하지 않아요. 저장한 뒤 보내 주세요');
      }).catch(function(){});
    });
  })(sh[s]);}
})();
"""


def check_verses():
    t = verse_lib.load_text()
    for ref, key, text in gd.VERSES:
        assert t.get(key) == text, f"말씀 불일치: {ref} {t.get(key)!r}"


def msg_list():
    out = []
    counters = {}
    for occ, to, tone, text in gd.MSG:
        counters[occ] = counters.get(occ, 0) + 1
        for k in to:
            assert k in TO, k
        assert tone in TONE, tone
        faith = any(k in ("pastor", "church") for k in to) or any(text.startswith(s) for s in gd.FAITH_STARTS)
        out.append({"id": f"{occ}{counters[occ]:03d}", "occ": occ, "to": to, "tone": tone, "text": text, "faith": faith,
                    "len": "s" if len(text) <= gd.SHORT_MAX else "l"})
    return out


ALL = None
# '엄마, 아빠,' '목사님,'처럼 호칭으로 시작하는 문구는 이름을 앞에 붙이지 않는다
ADDR = re.compile(r'^[^ ,.!?]{1,7}(, ?[^ ,.!?]{1,7})?,')


def card(m):
    t = ge.text_html(m)  # 이름 자리 <mark>, 문장 끝 이모티콘 자리 .gr-e (greetings_emoji.py)
    tags = "".join(f"<i>{esc(TO[k])}</i>" for k in m["to"][:3]) + f"<i>{TONE[m['tone']]}</i>" + ('<i class="fa">✝ 신앙</i>' if m["faith"] else "")
    pre = "" if ADDR.match(m["text"]) else ("c" if set(m["to"]) & {"friend", "family", "partner", "parents"} else "n")
    return (f'<article class="gr-card" id="{m["id"]}" tabindex="0" data-to="{" ".join(m["to"])}" data-tone="{m["tone"]}" data-len="{m["len"]}" data-pre="{pre}">'
            f'<p class="gr-t"><span class="gr-pre"></span>{t}<span class="gr-v"></span></p><div class="gr-f">{tags}<button type="button" aria-label="이 문구 복사">복사</button></div></article>')


def emo_html():
    """이모티콘 사용 설정. 버튼은 .gr-chips 가 아니라 .gr-sw (거르기 코드가 건드리지 않게)"""
    return ('<div class="gr-row gr-emo"><span>이모티콘 (문장 끝에 자동으로 붙여요)</span><div class="gr-sw">'
            '<button type="button" data-emo="0" aria-pressed="true">안 함</button>'
            '<button type="button" data-emo="1" aria-pressed="false">사용 😊</button></div></div>')


def tools_html(to_keys, show_to=True):
    rows = []
    if show_to and len(to_keys) > 1:
        rows.append('<div class="gr-row"><span>받는 사람</span><div class="gr-chips" data-f="to"><button type="button" data-v="">전체</button>' +
                    "".join(f'<button type="button" data-v="{k}">{esc(TO[k])}</button>' for k in to_keys) + "</div></div>")
    rows.append('<div class="gr-row"><span>말투</span><div class="gr-chips" data-f="tone"><button type="button" data-v="">전체</button>' +
                "".join(f'<button type="button" data-v="{k}">{v}</button>' for k, v in gd.TONES) + "</div></div>")
    rows.append('<div class="gr-row"><span>길이</span><div class="gr-chips" data-f="len"><button type="button" data-v="">전체</button>'
                '<button type="button" data-v="s">짧게 (한 줄)</button><button type="button" data-v="l">3~5줄</button></div></div>')
    rows.append(emo_html())
    opts = "".join(f'<option value="{i}">{esc(r)} · {esc(t[:16])}…</option>' for i, (r, _, t) in enumerate(gd.VERSES))
    rows.append('<div class="gr-opt"><div><label for="grName">받는 분 이름 (문구 맨 앞이나 ○○ 자리에 들어가요)</label><input id="grName" type="text" maxlength="20" placeholder="예: 김 부장, 민지, 박 집사" autocomplete="off"><p class="gr-hint">‘엄마, 아빠,’ ‘목사님,’처럼 부르는 말로 시작하는 문구에는 이름을 넣지 않아요.</p></div>'
                f'<div><label for="grVerse">말씀 한 줄 붙이기</label><select id="grVerse"><option value="">붙이지 않기</option>{opts}</select></div></div>')
    return '<div class="gr-tools">' + "".join(rows) + "</div>"


def list_html(msgs, cid, filt=True):
    return (f'<p class="gr-count"><b id="{cid}">{len(msgs)}</b>개 문구 · 문구나 <b>복사</b>를 누르면 복사돼요</p>'
            f'<div class="gr-list"{" data-filter" if filt else ""} data-count="{cid}">' + "".join(card(m) for m in msgs) +
            '<div class="gr-empty">이 조건에 맞는 문구가 없어요. 말투나 길이를 ‘전체’로 바꿔 보세요.</div></div>')


def images_html(big=False, intro=True):
    figs = []
    for name, title, desc in gi.IMAGES:
        full, thumb = f"/images/greetings/2027-{name}.jpg", f"/images/greetings/2027-{name}_t.jpg"
        figs.append(f'<figure><img src="{thumb}" width="540" height="675" loading="lazy" alt="2027 양띠 새해 인사 이미지: {esc(title)}">'
                    f'<figcaption><b>{esc(title)}</b>{esc(desc)}<div class="gr-ib"><a href="{full}" download="crossero-2027-{name}.jpg" data-ga="greet_img_save" data-ga-label="{name}">저장</a>'
                    f'<button type="button" class="gr-share" data-src="{full}" data-name="crossero-2027-{name}.jpg" data-ga="greet_img_share" data-ga-label="{name}">보내기</button></div></figcaption></figure>')
    note = ('<p class="gr-note">카톡·DM에 보내기 좋은 세로 이미지(1080×1350)예요. 십자가로세로가 직접 그린 그림이라 개인·교회에서 마음껏 쓰셔도 됩니다. '
            '아이폰에서 저장이 안 되면 그림을 길게 눌러 ‘사진 앱에 저장’을 고르세요. ‘보내기’는 휴대폰의 공유 창을 열어요.</p>') if intro else ""
    return f'<div class="gr-imgs{" big" if big else ""}">' + "".join(figs) + "</div>" + note


def related_html():
    g = "".join(f'<a class="r-card" href="{h}" data-ga="greet_related" data-ga-label="{esc(t)}"><i>{ic}</i><b>{esc(t)}</b><span>{esc(d)}</span></a>' for ic, t, d, h in RELATED)
    return f'<h2>새해를 함께 준비하는 자료</h2><div class="r-grid">{g}</div>'


def other_pages_html(cur):
    links = [("/greetings/new-year/", "2027 새해 인사말 전체"), ("/greetings/year-end/", "12월·연말 인사말"), ("/greetings/new-year/boss.html", "직장상사·동료"),
             ("/greetings/new-year/client.html", "거래처·고객"), ("/greetings/new-year/parents.html", "부모님·가족"), ("/greetings/new-year/friends.html", "친구·연인"),
             ("/greetings/new-year/church.html", "목사님·성도"), ("/greetings/new-year/images.html", "양띠 새해 이미지")]
    return ('<h2>다른 인사말 보기</h2><div class="gr-to">' +
            "".join(f'<a href="{h}" data-ga="greet_nav" data-ga-label="{esc(t)}">{esc(t)}</a>' for h, t in links if h != cur) + "</div>")


def crumb(items):
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}
    html = '<p class="gr-crumb">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' for n, u in items[:-1]) + (" › " if len(items) > 1 else "") + esc(items[-1][0]) + "</p>"
    return html, ld


def verses_js():
    return "window.GR_VERSES=" + json.dumps([[r, t] for r, _, t in gd.VERSES], ensure_ascii=False) + ";"


def page_shell(path, title, desc, h1, lead, body, faq, crumbs, image=None, ld_extra=()):
    ch, cld = crumb(crumbs)
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebPage", "name": h1, "url": SITE + path, "inLanguage": "ko", "description": desc,
                    "datePublished": "2026-12-12", "dateModified": bd.TODAY, "publisher": {"@type": "Organization", "name": "십자가로세로", "url": SITE}},
                   cld, *(([br.faq_ld(faq)]) if faq else []), *ld_extra)
    h = br.page_head(title, desc, path, ld, image=image or SITE + "/images/og/greetings.jpg", extra_css=G_CSS)
    main = f"""<main class="gr-wrap">
{ch}
<h1>{h1}</h1>
<p class="r-sub">{lead}</p>
{body}
{"<h2>자주 묻는 질문</h2>" + br.faq_html(faq) if faq else ""}
<p class="r-note">문구는 모두 십자가로세로가 직접 썼습니다. 말씀은 개역한글입니다. 이름 칸에 쓴 내용은 이 브라우저에만 저장되고 서버로 보내지 않습니다.</p>
</main>
<script>{verses_js()}</script>
<script src="/greetings/greet.js" defer></script>"""
    return "\n".join([h, main, br.tail()])


def tool_page(occ):
    msgs = [m for m in ALL if m["occ"] == occ]
    used = [k for k, _ in gd.TO if any(k in m["to"] for m in msgs)]
    if occ == "ny":
        path = "/greetings/new-year/"
        n = len(msgs)
        title = f"2027 새해 인사말 모음 {n}가지 - 직장상사·부모님·친구·거래처 카톡 문구 복사 (양띠 정미년) | 십자가로세로"
        desc = f"2027년 정미년 양띠 새해 인사말 {n}가지. 받는 사람(부모님, 직장상사, 동료, 거래처, 친구, 목사님 등)과 말투, 길이를 고르면 맞는 문구만 남고 누르면 바로 복사됩니다. 양띠 새해 이미지 5종 무료."
        h1 = "2027 새해 인사말 모음"
        lead = (f"받는 사람과 말투를 고르면 어울리는 문구만 남아요. 문구를 <b>누르면 복사</b>되니 카톡·문자·DM에 붙여넣어 보내세요. 미리미리 골라 두면 새해 첫날이 여유로워요. 지금 문구는 <b>{n}가지</b>입니다.")
        faq = [("새해 인사는 언제 보내는 게 좋을까요?", "12월 31일 밤부터 1월 1일 낮 사이가 가장 많습니다. 자정 직후에는 메시지가 몰려 늦게 읽히기 쉬우니, 윗사람에게는 1월 1일 오전, 친구에게는 자정 무렵이 무난해요. 설 명절(2027년 2월 7일)에 한 번 더 인사하는 분도 많습니다."),
               ("2027년은 무슨 띠인가요?", "2027년은 정미년(丁未年), 붉은 양의 해입니다. " + LUNAR),
               ("문구를 고쳐서 써도 되나요?", "네. 마음껏 고쳐 쓰세요. 이름 칸에 받는 분 이름을 쓰면 문구 속 ○○ 자리에 바로 들어가고, 복사한 뒤 카톡 입력창에서 한두 단어만 바꿔도 훨씬 내 말처럼 느껴집니다."),
               ("성경 말씀을 같이 보낼 수 있나요?", "‘말씀 한 줄 붙이기’에서 구절을 고르면 복사할 때 문구 아래에 개역한글 말씀이 함께 붙습니다. 교회 식구가 아닌 분께는 ‘붙이지 않기’로 두세요."),
               ("이미지도 무료인가요?", "아래 양띠 새해 이미지 5종은 십자가로세로가 직접 그린 그림이라 무료로 저장해 개인·교회에서 쓰실 수 있습니다.")]
        to_links = "".join(f'<a href="/greetings/new-year/{p["slug"].split("/")[1]}.html" data-ga="greet_to_page">{esc(" · ".join(TO[k] for k in p["to"][:2]))}</a>' for p in PAGES)
        body = (tools_html(used) + list_html(msgs, "grCnt") +
                f'<h2>받는 사람별로 모아 보기</h2><div class="gr-to">{to_links}</div>'
                '<h2 id="images">2027 양띠 새해 이미지</h2>' + images_html() +
                f'<p class="gr-tip">🐑 {LUNAR}</p>' +
                '<p class="r-p">12월에 보낼 송년 인사는 <a href="/greetings/year-end/">12월·연말 인사말</a>에 따로 모아 두었어요.</p>' +
                related_html() + other_pages_html(path))
        crumbs = [("홈", "/"), ("인사말·문구 모음", "/greetings/"), ("2027 새해 인사말", path)]
    else:
        path = "/greetings/year-end/"
        n = len(msgs)
        title = f"12월 인사말·연말 인사 문구 {n}가지 - 가족·친구·직장·거래처 송년 문자 복사 | 십자가로세로"
        desc = f"12월에 보내는 연말 인사말 {n}가지. 한 해 고마웠던 마음을 전하는 송년 문자를 받는 사람(부모님, 친구, 직장상사, 동료, 거래처, 선생님, 목사님)과 말투별로 골라 바로 복사하세요."
        h1 = "12월·연말 인사말 모음"
        lead = "올해가 가기 전에 고마운 사람들에게 한마디 전해 보세요. 받는 사람과 말투를 고르고 문구를 <b>누르면 복사</b>됩니다. 새해 인사는 <a href=\"/greetings/new-year/\">2027 새해 인사말</a>에 따로 있어요."
        faq = [("연말 인사는 언제 보내나요?", "12월 셋째 주부터 마지막 주 사이가 자연스럽습니다. 성탄절 전후에 보내면 성탄 인사와 함께 전할 수 있고, 마지막 주에는 새해 인사와 묶어서 보내도 좋아요."),
               ("연말 인사와 새해 인사를 한 번에 보내도 되나요?", "네. 연말 문구를 복사한 뒤 마지막에 ‘새해 복 많이 받으세요’ 한 줄을 더하면 됩니다. 1월 1일에 따로 짧게 한 번 더 보내면 더 정성스럽게 느껴져요."),
               ("선생님께 보내도 괜찮을까요?", "감사 인사 문자는 괜찮습니다. 선물이나 금품은 학교·기관 규정에 맞는지 먼저 확인하세요.")]
        body = (tools_html(used) + list_html(msgs, "grCnt") +
                '<h2>새해 인사도 미리 준비하세요</h2><p class="r-p">새해 첫날 보낼 문구는 <a href="/greetings/new-year/">2027 새해 인사말</a>에, 카톡에 함께 보낼 그림은 <a href="/greetings/new-year/images.html">양띠 새해 이미지</a>에 있어요.</p>' +
                images_html(intro=False) + related_html() + other_pages_html(path))
        crumbs = [("홈", "/"), ("인사말·문구 모음", "/greetings/"), ("12월·연말 인사말", path)]
    return path, page_shell(path, title, desc, h1, lead, body, faq, crumbs)


def intent_page(p):
    path = f"/greetings/{p['slug']}.html"
    ny = [m for m in ALL if m["occ"] == "ny" and any(k in m["to"] for k in p["to"])]
    ye = [m for m in ALL if m["occ"] == "ye" and any(k in m["to"] for k in p["to"])]
    body = tools_html(p["to"]) + list_html(ny, "grCnt")
    if p.get("ye") and ye:
        body += f'<h2>연말에 먼저 보내는 감사 인사</h2>' + list_html(ye, "grCnt2")
    body += ('<h2>문구와 함께 보낼 양띠 새해 이미지</h2>' + images_html(intro=False) +
             '<p class="r-p"><a href="/greetings/new-year/images.html">이미지 크게 보기와 저장 방법</a> · <a href="/greetings/new-year/">2027 새해 인사말 전체 보기</a></p>' +
             other_pages_html(path))
    title = p["title"] + " | 십자가로세로"
    crumbs = [("홈", "/"), ("인사말·문구 모음", "/greetings/"), ("2027 새해 인사말", "/greetings/new-year/"), (p["h1"], path)]
    return path, page_shell(path, title, p["desc"], p["h1"], p["lead"], body, p["faq"], crumbs)


def images_page():
    path = "/greetings/new-year/images.html"
    title = "2027 양띠 새해 이미지 무료 - 카톡·DM 모바일 연하장 5종 (정미년) | 십자가로세로"
    desc = "카카오톡·인스타 DM으로 보내기 좋은 2027년 정미년 양띠 새해 인사 이미지 5종. 귀여운 양, 해돋이, 근하신년 카드, 말씀 카드까지 무료로 저장하세요. 십자가로세로가 직접 그린 그림입니다."
    faq = [("이미지를 상업적으로 써도 되나요?", "개인·가족·교회·소모임에서 인사용으로 마음껏 쓰셔도 됩니다. 이미지를 고쳐서 판매하거나 다른 사이트에 모아서 다시 배포하는 것은 삼가 주세요."),
           ("휴대폰에 저장이 안 돼요.", "‘저장’을 눌렀는데 그림만 열리면 그림을 길게 눌러 ‘사진 앱에 저장’(아이폰) 또는 ‘이미지 다운로드’(안드로이드)를 고르세요. ‘보내기’를 누르면 휴대폰 공유 창이 열려 카톡으로 바로 보낼 수 있습니다(지원하는 휴대폰만)."),
           ("2027년은 정말 양띠인가요?", "네, 2027년은 정미년(丁未年) 붉은 양의 해입니다. " + LUNAR),
           ("이미지에 이름을 넣을 수 있나요?", "지금은 정해진 이미지만 있어요. 직접 문구를 넣은 카드를 만들고 싶으면 십자가로세로의 ‘말씀카드 만들기’를 써 보세요.")]
    ld_img = {"@context": "https://schema.org", "@type": "ImageGallery", "name": "2027 양띠 새해 이미지", "url": SITE + path,
              "image": [{"@type": "ImageObject", "contentUrl": f"{SITE}/images/greetings/2027-{n}.jpg", "name": t, "description": d,
                         "creator": {"@type": "Organization", "name": "십자가로세로"}, "creditText": "십자가로세로", "copyrightNotice": "십자가로세로",
                         "acquireLicensePage": SITE + path} for n, t, d in gi.IMAGES]}
    body = (images_html(big=True) + f'<p class="gr-tip">🐑 {LUNAR}</p>' +
            '<h2>이미지와 함께 보낼 문구</h2><div class="gr-to">' +
            "".join(f'<a href="{h}">{t}</a>' for h, t in (("/greetings/new-year/", "2027 새해 인사말 전체"), ("/greetings/new-year/boss.html", "직장상사·동료"),
                                                       ("/greetings/new-year/parents.html", "부모님·가족"), ("/greetings/new-year/friends.html", "친구·연인"),
                                                       ("/greetings/new-year/church.html", "목사님·성도"))) + "</div>" +
            '<p class="r-p">말씀이 들어간 새해 카드가 더 필요하면 <a href="/cards/new-year/">새해 말씀카드 갤러리</a>와 <a href="/cards/make/">말씀카드 만들기</a>도 있어요.</p>' +
            related_html())
    lead = "카톡·DM으로 보내기 좋은 세로 이미지예요. 2027년은 <b>정미년, 붉은 양의 해</b>라서 빨간 목도리를 두른 양을 그렸어요. <b>저장</b>을 누르거나 그림을 길게 눌러 저장하세요."
    crumbs = [("홈", "/"), ("인사말·문구 모음", "/greetings/"), ("2027 새해 인사말", "/greetings/new-year/"), ("양띠 새해 이미지", path)]
    html = page_shell(path, title, desc, "2027 양띠 새해 이미지 5종", lead, body, faq, crumbs,
                      image=SITE + "/images/greetings/2027-sheep.jpg", ld_extra=(ld_img,))
    return path, html


def hub_page():
    path = "/greetings/"
    title = "인사말·문구 모음 - 새해·연말 인사말 골라서 복사하기 | 십자가로세로"
    desc = "새해 인사말, 12월 연말 인사말을 받는 사람과 말투별로 골라 바로 복사하세요. 부모님, 직장상사, 거래처, 친구, 목사님께 보낼 문구와 2027 양띠 새해 이미지를 무료로 드립니다."
    ny = [m for m in ALL if m["occ"] == "ny"]
    ye = [m for m in ALL if m["occ"] == "ye"]
    occ = (f'<a href="/greetings/new-year/" data-ga="greet_hub" data-ga-label="ny"><i>🎍</i><b>2027 새해 인사말</b><span>{len(ny)}가지 · 받는 사람·말투별로 골라 복사</span></a>'
           f'<a href="/greetings/year-end/" data-ga="greet_hub" data-ga-label="ye"><i>🕯️</i><b>12월·연말 인사말</b><span>{len(ye)}가지 · 한 해 고마웠던 마음 전하기</span></a>'
           '<a href="/greetings/new-year/images.html" data-ga="greet_hub" data-ga-label="img"><i>🐑</i><b>양띠 새해 이미지</b><span>카톡·DM용 세로 이미지 5종 무료</span></a>' +
           "".join(f'<div><i>{ic}</i><b>{esc(t)}</b><span>{esc(d)}</span><br><em>{esc(w)}</em></div>' for ic, t, d, w in SOON))
    to_links = "".join(f'<a href="/greetings/new-year/{p["slug"].split("/")[1]}.html" data-ga="greet_to_page">{esc(" · ".join(TO[k] for k in p["to"][:2]))}</a>' for p in PAGES)
    pick_ids = ["ny001", "ny040", "ny028", "ny065", "ye013", "ye001"]
    picks = [m for i in pick_ids for m in ALL if m["id"] == i]
    body = (f'<div class="gr-occ">{occ}</div>'
            f'<h2>누구에게 보내세요?</h2><div class="gr-to">{to_links}</div>'
            '<h2>많이 고르는 문구</h2>' + f'<div class="gr-emo-box">{emo_html()}</div>' + list_html(picks, "grCntHub", filt=False) +
            '<p class="r-p"><a href="/greetings/new-year/">새해 인사말 전체 보기 →</a></p>'
            '<h2>2027 양띠 새해 이미지</h2>' + images_html(intro=False) +
            '<h2>이렇게 쓰세요</h2><p class="r-p">1. 받는 사람과 말투를 고릅니다. 2. 마음에 드는 문구를 누르면 복사돼요. 3. 카카오톡·문자·인스타그램 DM 입력창에 붙여넣고, 한두 단어만 내 말로 바꿔 보내세요. 십자가로세로는 메시지를 대신 보내지 않고, 입력한 내용도 서버에 저장하지 않습니다.</p>' +
            related_html())
    faq = [("인사말은 무료인가요?", "네. 모든 문구와 양띠 이미지는 가입 없이 무료입니다."),
           ("설날·생일·조문 문구도 있나요?", "지금은 새해와 연말 인사가 있습니다. 설날 인사말은 2027년 1월에 열고, 생일·기념일과 위로·조문 문구도 차례로 더할 예정입니다."),
           ("교회 다니지 않는 사람에게 보내도 되나요?", "네. 대부분의 문구는 신앙 표현이 없는 일반 인사입니다. 신앙 문구에는 ‘✝ 신앙’ 표시가 붙어 있어 구별하기 쉬워요.")]
    return path, page_shell(path, title, desc, "인사말·문구 모음", "상황과 받는 사람을 고르면 보내기 좋은 문구가 나와요. <b>누르면 복사</b>되니 카톡·문자·DM에 붙여넣기만 하세요. <b>미리미리 준비하세요.</b>",
                            body, faq, [("홈", "/"), ("인사말·문구 모음", path)])


def update_sitemap(paths):
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- GREETINGS-START -->.*?<!-- GREETINGS-END -->", "", s, flags=re.S)
    urls = "".join(f"\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{'0.8' if u.endswith('/') else '0.7'}</priority>\n  </url>" for u in paths)
    block = f"\n  <!-- GREETINGS-START -->{urls}\n  <!-- GREETINGS-END -->\n"
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def write(path, html):
    f = os.path.join(ROOT, path.lstrip("/"))
    if f.endswith("/"):
        f += "index.html"
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf-8").write(html)


def main():
    global ALL
    check_verses()
    ALL = msg_list()
    pages = [hub_page(), tool_page("ny"), tool_page("ye")] + [intent_page(p) for p in PAGES] + [images_page()]
    for path, html in pages:
        write(path, html)
    os.makedirs(os.path.join(ROOT, "greetings"), exist_ok=True)
    open(os.path.join(ROOT, "greetings", "greet.js"), "w", encoding="utf-8").write(JS.strip() + "\n")
    update_sitemap([p for p, _ in pages])
    print(f"인사말 페이지 {len(pages)}쪽 생성 (문구 {len(ALL)}개)")


if __name__ == "__main__":
    main()
