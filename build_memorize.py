# -*- coding: utf-8 -*-
"""성경 암송 챌린지 (/memorize/). 실행: python3 build_memorize.py
구절을 고르면 단어를 단계적으로 가리며 외우고(가리기), 흩어진 낱말을 순서대로 눌러 맞추고(순서 맞추기), 외운 구절을 기록·복습한다.
기록은 이 기기의 브라우저에만 저장(백업 코드로 옮기기). 본문은 개역한글(data/bible/<번호>.json). 전체 무료."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import reading_data as rd

REC = [  # (분류, 라벨, 책, 장, 시작절, 끝절)
    ("자주 외우는 구절", "요한복음 3:16", "요한복음", 3, 16, 16), ("자주 외우는 구절", "시편 23:1", "시편", 23, 1, 1), ("자주 외우는 구절", "빌립보서 4:13", "빌립보서", 4, 13, 13),
    ("자주 외우는 구절", "잠언 3:5–6", "잠언", 3, 5, 6), ("자주 외우는 구절", "로마서 8:28", "로마서", 8, 28, 28), ("자주 외우는 구절", "여호수아 1:9", "여호수아", 1, 9, 9),
    ("자주 외우는 구절", "이사야 41:10", "이사야", 41, 10, 10), ("자주 외우는 구절", "예레미야 29:11", "예레미야", 29, 11, 11),
    ("위로와 평안", "마태복음 11:28", "마태복음", 11, 28, 28), ("위로와 평안", "요한복음 14:27", "요한복음", 14, 27, 27), ("위로와 평안", "시편 46:1", "시편", 46, 1, 1),
    ("위로와 평안", "빌립보서 4:6–7", "빌립보서", 4, 6, 7), ("위로와 평안", "베드로전서 5:7", "베드로전서", 5, 7, 7), ("위로와 평안", "시편 121:1–2", "시편", 121, 1, 2),
    ("믿음과 사랑", "히브리서 11:1", "히브리서", 11, 1, 1), ("믿음과 사랑", "고린도전서 13:4–7", "고린도전서", 13, 4, 7), ("믿음과 사랑", "요한일서 4:19", "요한일서", 4, 19, 19),
    ("믿음과 사랑", "에베소서 2:8–9", "에베소서", 2, 8, 9), ("믿음과 사랑", "갈라디아서 2:20", "갈라디아서", 2, 20, 20),
    ("새해와 감사", "고린도후서 5:17", "고린도후서", 5, 17, 17), ("새해와 감사", "시편 90:12", "시편", 90, 12, 12), ("새해와 감사", "데살로니가전서 5:16–18", "데살로니가전서", 5, 16, 18),
    ("새해와 감사", "시편 118:24", "시편", 118, 24, 24), ("새해와 감사", "이사야 43:19", "이사야", 43, 19, 19),
    ("어린이와 청소년", "시편 119:105", "시편", 119, 105, 105), ("어린이와 청소년", "디모데전서 4:12", "디모데전서", 4, 12, 12), ("어린이와 청소년", "전도서 12:1", "전도서", 12, 1, 1),
    ("어린이와 청소년", "에베소서 6:1", "에베소서", 6, 1, 1), ("어린이와 청소년", "잠언 22:6", "잠언", 22, 6, 6),
]

M_CSS = """
.mm-wrap{max-width:820px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.mm-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.mm-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.mm-ctl{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:12px 0}
.mm-ctl label{display:block;font-size:13px;font-weight:700;color:#0b3d73;margin:0 0 4px}
.mm-ctl select,.mm-ctl input{width:100%;box-sizing:border-box;min-height:44px;border:1px solid #bcd3f0;border-radius:10px;padding:0 10px;font-size:16px;font-family:inherit;background:#fff}
.mm-rec{margin:8px 0}.mm-rec b{display:block;font-size:13.5px;color:#0b3d73;margin:8px 0 4px}
.mm-rec button{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:18px;padding:8px 13px;font-size:14px;cursor:pointer;font-family:inherit;min-height:40px;margin:0 6px 6px 0}
.mm-rec button.done:after{content:" ✓";color:#1f8a4c;font-weight:800}
.mm-stage{background:#fff;border:1px solid #dbe6f3;border-radius:16px;padding:18px;margin:14px 0;box-shadow:0 4px 16px rgba(11,61,115,.08)}
.mm-ref{font-size:15px;font-weight:800;color:#0b3d73;margin:0 0 10px}
.mm-text{font-size:21px;line-height:2.15;word-break:keep-all;min-height:90px}
.mm-w{display:inline-block;margin:0 2px;padding:0 3px}
.mm-w.h{background:#e6edf6;color:transparent;border-radius:6px;cursor:pointer;user-select:none;border-bottom:2px solid #8aa3c4}
.mm-w.h.hint{color:#8aa3c4}.mm-w.h.show{background:#fff7d6;color:#7a5a00;border-bottom-color:#e0b400}
.mm-lvl{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0}
.mm-lvl .bar{flex:1 1 140px;height:10px;border-radius:6px;background:#e6edf6;overflow:hidden}.mm-lvl .bar i{display:block;height:100%;background:linear-gradient(90deg,#43b56f,#0073e6);width:0;transition:width .25s}
.mm-tabs{display:flex;gap:6px;margin:0 0 10px}.mm-tabs button{flex:1;margin:0!important}
.mm-tabs button[aria-pressed=true]{background:#0073e6;color:#fff;border-color:#0073e6}
.mm-ans{min-height:64px;border:2px dashed #bcd3f0;border-radius:12px;padding:10px;font-size:19px;line-height:2;margin:0 0 12px;word-break:keep-all}
.mm-chips{display:flex;flex-wrap:wrap;gap:8px}
.mm-chips button{min-height:46px;border:1px solid #bcd3f0;background:#f7faff;color:#0b3d73;border-radius:12px;padding:6px 12px;font-size:17px;cursor:pointer;font-family:inherit}
.mm-chips button.used{visibility:hidden}.mm-chips button.bad{background:#ffe3e0;border-color:#e57368;animation:mmshake .3s}
@keyframes mmshake{25%{transform:translateX(-4px)}75%{transform:translateX(4px)}}
.mm-done{display:none;background:#eefaf0;border:1px solid #b9e3c0;border-radius:12px;padding:12px 14px;margin-top:12px;font-size:16px;line-height:1.8}
.mm-list .it{display:flex;justify-content:space-between;align-items:center;gap:10px;border:1px solid #dbe6f3;border-radius:12px;padding:10px 12px;margin:0 0 8px;background:#fff}
.mm-list .it b{font-size:15.5px;color:#0b3d73}.mm-list .it small{display:block;color:#667;font-size:12.5px}.mm-list .due{color:#c0392b;font-weight:700}
.mm-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:8px 0 12px;text-align:center}
.mm-stats div{background:#f7faff;border:1px solid #dbe6f3;border-radius:12px;padding:10px 6px}.mm-stats b{display:block;font-size:22px;color:#0b3d73}.mm-stats span{font-size:12.5px;color:#667}
textarea.mm-code{width:100%;box-sizing:border-box;min-height:70px;border:1px solid #bcd3f0;border-radius:10px;padding:10px;font-size:12.5px;font-family:monospace;word-break:break-all}
.mm-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
@media(max-width:560px){.mm-text{font-size:19px}.mm-stats b{font-size:19px}}
"""

JS_M = r"""
(function(){
  var BK=window.MM.books,KEY='crs_mem_v1',cache={},mode='hide',lvl=1,seed=1,hint=false,words=[],order=[],cur=null,S={items:{}};
  try{var s0=JSON.parse(localStorage.getItem(KEY));if(s0&&s0.items)S=s0;}catch(e){}
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function toast(m){var t=$('rToast');t.textContent=m;t.style.display='block';clearTimeout(toast.h);toast.h=setTimeout(function(){t.style.display='none';},2400);}
  function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;var t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  function hash(str){var h=2166136261,i;for(i=0;i<str.length;i++){h^=str.charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
  function shuffle(a,R){a=a.slice();var i,j,t;for(i=a.length-1;i>0;i--){j=Math.floor(R()*(i+1));t=a[i];a[i]=a[j];a[j]=t;}return a;}
  function today(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}
  function addDays(s,n){var a=s.split('-'),d=new Date(+a[0],+a[1]-1,+a[2]+n);return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}
  var GAP=[1,3,7,14,30,60];
  function keyOf(o){return BK[o.b][0]+' '+o.c+':'+o.vf+(o.vt>o.vf?'-'+o.vt:'');}
  function labelOf(o){return BK[o.b][0]+' '+o.c+(BK[o.b][0]==='시편'?'편 ':'장 ')+o.vf+(o.vt>o.vf?'–'+o.vt:'')+'절';}
  function load(b){if(cache[b])return Promise.resolve(cache[b]);return fetch('/data/bible/'+(b+1)+'.json').then(function(r){return r.json();}).then(function(d){cache[b]=d;return d;});}
  var bs=$('mmBook'),cs=$('mmCh'),vf=$('mmVf'),vt=$('mmVt');
  bs.innerHTML=BK.map(function(b,i){return '<option value="'+i+'">'+b[0]+'</option>';}).join('');
  function fillCh(){var b=+bs.value,n=BK[b][1],h='',i;for(i=1;i<=n;i++)h+='<option value="'+i+'">'+i+(BK[b][0]==='시편'?'편':'장')+'</option>';cs.innerHTML=h;}
  function pickFromInputs(){return {b:+bs.value,c:+cs.value,vf:Math.max(1,+vf.value||1),vt:Math.max(1,+vt.value||+vf.value||1)};}
  function open(o){
    if(o.vt<o.vf)o.vt=o.vf;if(o.vt-o.vf>5)o.vt=o.vf+5;
    load(o.b).then(function(d){
      var vs=(d[o.c-1]||[]).filter(function(v){return v[0]>=o.vf&&v[0]<=o.vt;});
      if(!vs.length){$('mmStage').style.display='none';toast('그 구절이 없어요. 절 번호를 확인해 주세요.');return;}
      o.vf=vs[0][0];o.vt=vs[vs.length-1][0];cur=o;
      words=vs.map(function(v){return v[1];}).join(' ').split(/\s+/).filter(Boolean);
      order=shuffle(words.map(function(_,i){return i;}),rng(hash(keyOf(o))+seed));
      $('mmStage').style.display='block';$('mmRef').textContent=labelOf(o)+' · 개역한글';
      bs.value=o.b;fillCh();cs.value=o.c;vf.value=o.vf;vt.value=o.vt;
      $('mmDone').style.display='none';
      renderMode();updateRecBtns();
      try{history.replaceState(null,'','?b='+encodeURIComponent(BK[o.b][0])+'&c='+o.c+'&vf='+o.vf+'&vt='+o.vt);}catch(e){}
    });
  }
  // 가리기
  var FR=[0,.25,.5,.75,1];
  function renderHide(){
    var n=words.length,k=Math.round(n*FR[lvl]),hid={},i;
    for(i=0;i<k;i++)hid[order[i]]=1;
    $('mmText').innerHTML=words.map(function(w,i){return hid[i]?'<span class="mm-w h'+(hint?' hint':'')+'" data-i="'+i+'">'+(hint?esc(w.charAt(0))+'…':'&nbsp;'.repeat(Math.max(2,w.length*1.2|0)))+'</span>':'<span class="mm-w">'+esc(w)+'</span>';}).join(' ');
    $('mmBar').style.width=(lvl*100/4)+'%';$('mmLvl').textContent=['전체 보기','25% 가림','50% 가림','75% 가림','모두 가림'][lvl];
  }
  $('mmText').addEventListener('click',function(e){var t=e.target;if(t.classList&&t.classList.contains('h')){var i=+t.getAttribute('data-i');t.classList.toggle('show');t.innerHTML=t.classList.contains('show')?esc(words[i]):(hint?esc(words[i].charAt(0))+'…':'&nbsp;&nbsp;&nbsp;');}});
  $('mmUp').onclick=function(){if(lvl<4){lvl++;renderHide();track('memorize_level',{lvl:lvl});}else toast('모두 가렸어요! 소리 내어 외워 보세요');};
  $('mmDown').onclick=function(){if(lvl>0){lvl--;renderHide();}};
  $('mmHint').onclick=function(){hint=!hint;this.textContent=hint?'첫 글자 힌트 끄기':'첫 글자 힌트 켜기';renderHide();};
  $('mmMix').onclick=function(){seed++;order=shuffle(words.map(function(_,i){return i;}),rng(hash(keyOf(cur))+seed));renderMode();};
  // 순서 맞추기
  var chips=[],pos=0;
  function renderOrder(){
    var n=words.length,g=Math.max(1,Math.ceil(n/12)),parts=[],i;
    for(i=0;i<n;i+=g)parts.push(words.slice(i,i+g).join(' '));
    chips=parts.map(function(p,i){return {t:p,i:i};});pos=0;
    var sh=shuffle(chips,rng(hash(keyOf(cur))+seed+7));
    $('mmAns').innerHTML='<span style="color:#99a">여기에 순서대로 쌓여요</span>';
    $('mmChips').innerHTML=sh.map(function(c){return '<button type="button" data-i="'+c.i+'">'+esc(c.t)+'</button>';}).join('');
    $('mmDone').style.display='none';
  }
  $('mmChips').addEventListener('click',function(e){
    var b=e.target;if(b.tagName!=='BUTTON'||b.classList.contains('used'))return;
    var i=+b.getAttribute('data-i');
    if(i===pos){b.classList.add('used');var a=$('mmAns');if(pos===0)a.innerHTML='';a.innerHTML+=(pos?' ':'')+esc(chips[i].t);pos++;
      if(pos===chips.length){$('mmDone').style.display='block';$('mmDone').innerHTML='🎉 완성! 한 번 더 소리 내어 읽고, 외웠다면 아래 <b>“외웠어요”</b>를 눌러 기록하세요.';track('memorize_order_done',{n:chips.length});}}
    else{b.classList.add('bad');setTimeout(function(){b.classList.remove('bad');},350);}
  });
  function renderMode(){
    $('mmHideBox').style.display=mode==='hide'?'':'none';$('mmOrderBox').style.display=mode==='order'?'':'none';
    document.querySelectorAll('[data-mode]').forEach(function(x){x.setAttribute('aria-pressed',x.getAttribute('data-mode')===mode?'true':'false');});
    if(mode==='hide')renderHide();else renderOrder();
  }
  document.querySelectorAll('[data-mode]').forEach(function(x){x.onclick=function(){mode=x.getAttribute('data-mode');renderMode();track('memorize_mode',{mode:mode});};});
  // 기록
  function due(it){return addDays(it.last,GAP[Math.min(it.n,GAP.length)-1]||60);}
  function mark(){
    var k=keyOf(cur),it=S.items[k]||{b:cur.b,c:cur.c,vf:cur.vf,vt:cur.vt,n:0};
    if(it.last===today()){toast('오늘은 이미 기록했어요');return;}
    it.n++;it.last=today();S.items[k]=it;save();track('memorize_mark',{n:it.n});renderList();updateRecBtns();
    toast(it.n===1?'외운 구절로 기록했어요 🙏 곧 복습 알림이 떠요':'복습 완료! 다음 복습은 '+due(it).slice(5).replace('-','월 ')+'일이에요');
  }
  $('mmMark').onclick=mark;
  function updateRecBtns(){document.querySelectorAll('[data-rec]').forEach(function(b){var o=JSON.parse(b.getAttribute('data-rec'));b.classList.toggle('done',!!S.items[BK[o.b][0]+' '+o.c+':'+o.vf+(o.vt>o.vf?'-'+o.vt:'')]);});}
  function renderList(){
    var keys=Object.keys(S.items),t=today(),dueN=0,h='';
    keys.sort(function(a,b){return due(S.items[a])<due(S.items[b])?-1:1;});
    keys.forEach(function(k){var it=S.items[k],d=due(it),isDue=d<=t;if(isDue)dueN++;
      h+='<div class="it"><div><b>'+esc(labelOf(it))+'</b><small>'+it.n+'번 복습 · '+(isDue?'<span class="due">오늘 복습할 차례</span>':d.slice(5).replace('-','월 ')+'일에 복습')+'</small></div>'+
        '<span><button class="r-mini" type="button" data-open="'+esc(k)+'">외우기</button> <button class="r-mini" type="button" data-del="'+esc(k)+'" aria-label="삭제">✕</button></span></div>';});
    $('mmList').innerHTML=h||'<p class="mm-note">아직 외운 구절이 없어요. 위에서 구절을 고르고 “외웠어요”를 눌러 보세요.</p>';
    $('mmN').textContent=keys.length;$('mmDue').textContent=dueN;
    var wk=0,wa=addDays(t,-6);keys.forEach(function(k){if(S.items[k].last>=wa)wk++;});$('mmWeek').textContent=wk;
  }
  $('mmList').addEventListener('click',function(e){var b=e.target.closest?e.target.closest('button'):null;if(!b)return;
    if(b.getAttribute('data-open')){var it=S.items[b.getAttribute('data-open')];lvl=3;mode='hide';open({b:it.b,c:it.c,vf:it.vf,vt:it.vt});window.scrollTo({top:$('mmStage').offsetTop-80,behavior:'smooth'});}
    else if(b.getAttribute('data-del')){if(confirm('이 구절을 목록에서 지울까요?')){delete S.items[b.getAttribute('data-del')];save();renderList();updateRecBtns();}}});
  // 추천·선택
  document.querySelectorAll('[data-rec]').forEach(function(b){b.onclick=function(){var o=JSON.parse(b.getAttribute('data-rec'));lvl=1;open(o);track('memorize_pick',{ref:b.textContent});};});
  $('mmGo').onclick=function(){lvl=1;open(pickFromInputs());};
  bs.onchange=function(){fillCh();vf.value='';vt.value='';};
  $('mmShare').onclick=function(){var u=location.href;if(navigator.share){navigator.share({title:'성경 암송 챌린지',url:u}).catch(function(){});}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){toast('링크를 복사했어요');});}};
  // 백업
  function enc(){return 'CRSM1.'+btoa(unescape(encodeURIComponent(JSON.stringify(S.items)))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');}
  function dec(c){var m=(c||'').trim().match(/CRSM1\.([A-Za-z0-9_-]+)/);if(!m)return null;try{var t=m[1].replace(/-/g,'+').replace(/_/g,'/');while(t.length%4)t+='=';var o=JSON.parse(decodeURIComponent(escape(atob(t))));return o&&typeof o==='object'?o:null;}catch(e){return null;}}
  $('mmMake').onclick=function(){$('mmCode').value=enc();$('mmCodeBox').style.display='block';track('memorize_backup',{});};
  $('mmCopy').onclick=function(){if(navigator.clipboard){navigator.clipboard.writeText($('mmCode').value).then(function(){toast('복사했어요');});}else{$('mmCode').select();document.execCommand('copy');toast('복사했어요');}};
  $('mmRestore').onclick=function(){var o=dec($('mmRestoreBox').value);if(!o){toast('코드를 읽지 못했어요. 처음부터 끝까지 복사했는지 확인해 주세요.');return;}
    var n=Object.keys(o).length;if(!confirm('이 코드에는 '+n+'구절이 있어요. 지금 기록을 이 내용으로 바꿀까요?'))return;S.items=o;save();renderList();updateRecBtns();toast('불러왔어요');};
  fillCh();renderList();
  var q=new URLSearchParams(location.search),bi=-1;
  if(q.get('b')){BK.forEach(function(b,i){if(b[0]===q.get('b'))bi=i;});}
  if(bi>=0&&q.get('c')){open({b:bi,c:+q.get('c'),vf:+q.get('vf')||1,vt:+q.get('vt')||+q.get('vf')||1});}
  else{ // 오늘의 암송: 복습할 구절 우선, 없으면 날짜로 추천 구절
    var first=null,k;for(k in S.items){if(due(S.items[k])<=today()){first=S.items[k];break;}}
    if(first){open({b:first.b,c:first.c,vf:first.vf,vt:first.vt});}
    else{var rb=[].slice.call(document.querySelectorAll('[data-rec]')),d=new Date(),ix=(d.getFullYear()*372+d.getMonth()*31+d.getDate())%rb.length;lvl=1;open(JSON.parse(rb[ix].getAttribute('data-rec')));}
  }
})();
"""


def page():
    path = "/memorize/"
    title = "성경 암송 챌린지 - 구절 외우기·빈칸 가리기·순서 맞추기 무료 | 십자가로세로"
    desc = "성경 구절을 단어를 가려 가며 외우고, 흩어진 낱말을 순서대로 맞추며 암송하세요. 외운 구절 기록과 복습 알림까지. 개역한글, 가입 없이 무료입니다."
    faq = [("암송은 어떻게 하나요?", "구절을 고르면 먼저 전체가 보입니다. 단계 버튼을 눌러 25%, 50%, 75%, 모두 가림으로 올려 가며 소리 내어 외워 보세요. 가려진 낱말을 누르면 잠깐 볼 수 있고, 첫 글자 힌트도 켤 수 있습니다."),
           ("순서 맞추기는 무엇인가요?", "구절을 낱말 덩어리로 흩어 놓고 순서대로 눌러 맞추는 놀이입니다. 틀린 덩어리를 누르면 흔들리고, 다 맞추면 완성됩니다. 어린이와 함께하기 좋습니다."),
           ("외운 구절은 어떻게 기록하나요?", "외웠다고 생각되면 “외웠어요”를 누르세요. 1일, 3일, 7일, 14일, 30일 간격으로 복습할 차례를 알려 드립니다. 기록은 이 기기의 브라우저에만 저장되고 서버로 보내지 않습니다."),
           ("기기를 바꾸면 기록이 사라지나요?", "아래 “기록 옮기기·백업”에서 백업 코드를 만들어 새 기기에서 불러오면 됩니다."),
           ("어떤 번역본인가요?", "개역한글입니다. 저작재산권이 소멸된 번역본이라 자유롭게 쓰실 수 있습니다. 교회에서 쓰는 번역본과 표현이 다를 수 있습니다."),
           ("비용이 드나요?", "모든 기능이 무료입니다. 가입도 필요 없습니다.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "성경 암송 챌린지", "url": SITE + path, "applicationCategory": "EducationalApplication", "operatingSystem": "Web",
                    "inLanguage": "ko", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, path, ld, image=SITE + "/images/og/memorize.png", extra_css=M_CSS)
    names = [b["name"] for b in rd.BOOKS]
    books = [[b["name"], b["ch"]] for b in rd.BOOKS]
    cats = []
    for cat in dict.fromkeys(r[0] for r in REC):
        btns = "".join(f'<button type="button" data-rec=\'{json.dumps({"b": names.index(bk), "c": c, "vf": a, "vt": z})}\'>{esc(lab)}</button>' for k, lab, bk, c, a, z in REC if k == cat)
        cats.append(f"<b>{esc(cat)}</b>{btns}")
    body = f"""<main class="mm-wrap">
<h1>🧠 성경 암송 챌린지</h1>
<p class="r-sub">구절을 <b>단어 가리기</b>와 <b>순서 맞추기</b>로 외우고, 외운 구절을 기록하면 <b>복습할 날</b>을 알려 드려요. 가입 없이 무료이고, 기록은 내 기기에만 저장됩니다.</p>
<div class="r-bar"><span>🆓 무료</span><span>🔒 가입·로그인 없음</span><span>📱 폰에서 바로</span></div>
<div class="mm-stats"><div><b id="mmN">0</b><span>외운 구절</span></div><div><b id="mmDue">0</b><span>오늘 복습할 구절</span></div><div><b id="mmWeek">0</b><span>이번 주 암송</span></div></div>
<div class="mm-stage" id="mmStage" style="display:none">
<div class="mm-ref" id="mmRef"></div>
<div class="mm-tabs"><button class="r-btn sub" type="button" data-mode="hide" aria-pressed="true">가리며 외우기</button><button class="r-btn sub" type="button" data-mode="order" aria-pressed="false">순서 맞추기</button></div>
<div id="mmHideBox"><div class="mm-text" id="mmText"></div>
<div class="mm-lvl"><button class="r-mini" type="button" id="mmDown">◀ 쉽게</button><div class="bar"><i id="mmBar"></i></div><button class="r-mini" type="button" id="mmUp">어렵게 ▶</button><b id="mmLvl" style="font-size:13.5px;color:#0b3d73;min-width:5em"></b></div>
<button class="r-mini" type="button" id="mmHint">첫 글자 힌트 켜기</button> <button class="r-mini" type="button" id="mmMix">🔀 다른 순서로 가리기</button>
<p class="mm-note">가려진 칸을 누르면 낱말이 잠깐 보여요. 소리 내어 읽으면 더 잘 외워집니다.</p></div>
<div id="mmOrderBox" style="display:none"><div class="mm-ans" id="mmAns"></div><div class="mm-chips" id="mmChips"></div><div style="margin-top:10px"><button class="r-mini" type="button" id="mmMix2" onclick="document.getElementById('mmMix').click()">🔀 다시 섞기</button></div></div>
<div class="mm-done" id="mmDone"></div>
<div style="margin-top:14px"><button class="r-btn ok" type="button" id="mmMark" data-ga="memorize_mark_click">✅ 외웠어요</button><button class="r-btn sub" type="button" id="mmShare">🔗 이 구절 나누기</button>
<a class="r-btn sub" href="/verse/" data-ga="memorize_to_verse">🎨 말씀카드로 만들기</a></div>
</div>
<h2>구절 고르기</h2>
<div class="mm-rec">{''.join(cats)}</div>
<div class="mm-ctl"><div><label for="mmBook">책</label><select id="mmBook"></select></div><div><label for="mmCh">장</label><select id="mmCh"></select></div>
<div><label for="mmVf">절 시작</label><input id="mmVf" type="number" min="1" inputmode="numeric" placeholder="1"></div><div><label for="mmVt">절 끝 (최대 6절)</label><input id="mmVt" type="number" min="1" inputmode="numeric" placeholder="같은 절"></div></div>
<button class="r-btn main" type="button" id="mmGo">이 구절 외우기</button>
<h2>내 암송 구절</h2>
<div class="mm-list" id="mmList"></div>
<h2 id="backup">기록 옮기기·백업</h2>
<div class="r-box"><p class="r-p" style="margin:0 0 8px">브라우저 기록을 지우거나 기기를 바꾸면 기록이 사라질 수 있어요. <b>백업 코드</b>를 만들어 메모장이나 카카오톡 “나에게 보내기”에 저장해 두세요.</p>
<button class="r-btn main" type="button" id="mmMake">백업 코드 만들기</button><div id="mmCodeBox" style="display:none"><textarea class="mm-code" id="mmCode" readonly></textarea><button class="r-mini" type="button" id="mmCopy">코드 복사</button></div>
<h3 style="font-size:16px;margin:14px 0 6px;color:#0b3d73">백업 코드로 불러오기</h3><textarea class="mm-code" id="mmRestoreBox" placeholder="CRSM1.으로 시작하는 코드를 붙여넣으세요"></textarea><button class="r-btn sub" type="button" id="mmRestore">불러오기</button></div>
<h2>잘 외우는 방법</h2>
<p class="r-p">하루에 한 구절, 짧게 여러 번이 가장 효과적입니다. ① 구절을 소리 내어 세 번 읽고 ② 25% 가림으로 시작해 ③ 모두 가려도 말할 수 있을 때까지 단계를 올리고 ④ 잠들기 전과 다음 날 아침에 한 번씩 떠올리면 오래 남습니다. 복습 간격(1일, 3일, 7일, 14일, 30일)을 지키면 한 번 외운 구절이 잊히지 않습니다.</p>
<p class="r-p">가족과 함께한다면 <b>순서 맞추기</b>로 시작해 보세요. 외운 구절은 <a href="/verse/">말씀 뽑기</a>와 <a href="/cards/make/">말씀카드 만들기</a>로 예쁜 카드를 만들어 서로 나눌 수 있고, 책 한 권을 읽는 중이라면 <a href="/reading/">2027 성경 통독</a>의 오늘 분량에서 마음에 남은 구절을 골라 보세요. 손으로 써 보고 싶다면 <a href="/transcribe/">성경 필사 용지</a>를 쓰세요.</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">본문은 개역한글입니다. 외운 구절 기록은 서버로 전송되지 않으며, 이 기기의 브라우저에만 저장됩니다.</p>
<div class="r-toast" id="rToast" role="status"></div>
</main>
<script>window.MM={json.dumps({"books": books}, ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, br.tail(JS_M)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- MEMORIZE-START -->.*?<!-- MEMORIZE-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- MEMORIZE-START -->\n  <url>\n    <loc>{SITE}/memorize/</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n  <!-- MEMORIZE-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    d = os.path.join(ROOT, "memorize")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("암송 페이지 생성")


if __name__ == "__main__":
    main()
