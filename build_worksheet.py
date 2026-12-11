# -*- coding: utf-8 -*-
"""성경 활동지 만들기 (/worksheet/). 실행: python3 build_worksheet.py
책·장·절을 고르면 개역한글 본문으로 빈칸 채우기·단어 찾기 활동지(+정답지)를 A4로 인쇄한다.
무료: 한 장(章) 단위 / 이용권: 여러 장 연속 + 교회·모임 이름. 본문 데이터는 data/bible/<번호>.json(build_transcribe.py가 생성)."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import reading_data as rd

W_CSS = """
.ws-wrap{max-width:900px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.ws-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.ws-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.ws-ctl{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:12px 0}
.ws-ctl label{display:block;font-size:13px;font-weight:700;color:#0b3d73;margin:0 0 4px}
.ws-ctl select,.ws-ctl input[type=number]{width:100%;box-sizing:border-box;min-height:44px;border:1px solid #bcd3f0;border-radius:10px;padding:0 10px;font-size:16px;font-family:inherit;background:#fff}
.ws-ctl select:disabled,.ws-ctl input:disabled{background:#f1f4f8;color:#99a}
.ws-quick{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 12px}
.ws-quick button{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:18px;padding:8px 13px;font-size:14px;cursor:pointer;font-family:inherit;min-height:40px}
.ws-tabs{display:flex;gap:6px}.ws-tabs button{flex:1;margin:0!important}
.ws-tabs button[aria-pressed=true]{background:#0073e6;color:#fff;border-color:#0073e6}
.ws-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
.ws-lock{background:#fffaf0;border:1px solid #f0e2bd;border-radius:12px;padding:10px 14px;font-size:14px;line-height:1.75;color:#6b4a00;margin:8px 0;display:none}
.ws-chk{display:flex;gap:14px;flex-wrap:wrap;font-size:14.5px;margin:4px 0 10px}.ws-chk label{display:flex;align-items:center;gap:6px;font-size:14.5px;font-weight:500;color:#222;margin:0}
.ws-sheet{background:#fff;border:1px solid #cfd8e6;border-radius:6px;padding:8mm 10mm 12mm;box-shadow:0 4px 18px rgba(0,0,0,.08);margin:14px 0;font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif}
.ws-h{display:flex;justify-content:space-between;align-items:flex-end;gap:10px;border-bottom:.5mm solid #0b3d73;padding-bottom:2mm;margin:0 0 4mm}
.ws-h h3{margin:0;font-size:17pt;color:#000}.ws-h small{display:block;font-size:9.5pt;color:#444;margin-top:1mm}.ws-h .cname{font-weight:800;font-size:11pt;display:block}
.ws-h .who{font-size:10pt;white-space:nowrap}
.ws-bank{border:.3mm dashed #8aa3c4;border-radius:2mm;padding:2.5mm 3mm;margin:0 0 4mm;font-size:11pt;line-height:1.9}
.ws-bank b{color:#0b3d73;margin-right:2mm}.ws-bank span{display:inline-block;border:.3mm solid #b9c3d0;border-radius:1.5mm;padding:0 2.2mm;margin:0 1.5mm 1.2mm 0}
.ws-v{break-inside:avoid;page-break-inside:avoid;margin:0 0 3.2mm;font-size:13pt;line-height:2.15;word-break:keep-all}
.ws-v b{font-size:.62em;color:#5b6f86;margin-right:1.2mm;vertical-align:.25em}
.ws-v u{display:inline-block;border-bottom:.35mm solid #222;text-decoration:none;color:transparent;min-width:2em;text-align:center}
.ws-sheet.ans .ws-v u{color:#c0392b;font-weight:800;border-bottom-color:#c0392b}
.ws-grid{display:grid;margin:0 auto 5mm;width:max-content;border:.4mm solid #0b3d73}
.ws-grid i{font-style:normal;display:flex;align-items:center;justify-content:center;width:var(--c,9.5mm);height:var(--c,9.5mm);border:.15mm solid #c7d2e0;font-size:calc(var(--c,9.5mm)*.55);font-weight:700;color:#111}
.ws-sheet.ans .ws-grid i.hit{background:#ffe08a;color:#a1281c;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.ws-words{display:grid;grid-template-columns:repeat(4,1fr);gap:1.5mm 4mm;font-size:12pt;margin-top:2mm}.ws-words span:before{content:"□ ";color:#555}
.ws-foot{margin-top:4mm;font-size:8.5pt;color:#667;display:flex;justify-content:space-between;gap:8px}
.ws-empty{padding:30px;text-align:center;color:#778}
@media(max-width:700px){.ws-sheet{padding:14px 12px}.ws-grid i{width:min(var(--c,9.5mm),7.2vw);height:min(var(--c,9.5mm),7.2vw)}.ws-words{grid-template-columns:repeat(2,1fr)}}
@media print{
  @page{size:A4 portrait;margin:11mm 12mm 12mm}
  html,body{background:#fff!important}
  .ws-wrap{max-width:none;padding:0}
  .ws-sheet{border:0;box-shadow:none;border-radius:0;padding:0;margin:0;break-after:page;page-break-after:always}
  .ws-sheet:last-of-type{break-after:auto;page-break-after:auto}
  body:not(.has-pass) .cname{display:none!important}
  .ws-sheet.ans .ws-grid i.hit,.ws-bank{-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
"""

JS_W = r"""
(function(){
  var BK=window.WS.books,cache={},mode='blank',pass=false,seed=1,cur=null;
  try{pass=!!(typeof checkAuthStatus==='function'&&checkAuthStatus());}catch(e){}
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  var bs=$('wsBook'),cs=$('wsCh'),ce=$('wsChEnd'),vf=$('wsVf'),vt=$('wsVt');
  function U(b){return BK[b][0]==='시편'?'편':'장';}
  bs.innerHTML=BK.map(function(b,i){return '<option value="'+i+'">'+b[0]+'</option>';}).join('');
  function fillCh(){var b=+bs.value,n=BK[b][1],h='',i;for(i=1;i<=n;i++)h+='<option value="'+i+'">'+i+U(b)+'</option>';cs.innerHTML=h;ce.innerHTML=h;}
  function load(b){if(cache[b])return Promise.resolve(cache[b]);return fetch('/data/bible/'+(b+1)+'.json').then(function(r){return r.json();}).then(function(d){cache[b]=d;return d;});}
  // 재현 가능한 난수
  function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;var t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  function hash(str){var h=2166136261,i;for(i=0;i<str.length;i++){h^=str.charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
  var PAR=['께서는','에게는','으로는','에서는','께서','에서','에게','으로','이라','이니','이요','이며','하고','와','과','는','은','이','가','을','를','의','에','로','도','만'];
  function stem(w){w=w.replace(/[“”"'.,;:!?()]/g,'');var i,p;for(i=0;i<PAR.length;i++){p=PAR[i];if(w.length-p.length>=2&&w.slice(-p.length)===p)return [w.slice(0,-p.length),p];}return [w,''];}
  var END=/(니라|도다|나이다|리로다|이다|로다|시니|시고|시며|하라|하니|하며|하고|하여|하시|하사|노라|시|니|라|다|며|고|서|사|으|나|지|요|려|까|야|치|한|므|되|면|게|던|리|하|는|은|듯|도|냐|랴|거|겠|할|함|됨|임)$/;
  function score(t,R){var l=t.s.length,sc=R();if(!END.test(t.s))sc+=10;if(l>=3&&l<=4)sc+=3;else if(l===2)sc+=1.5;if(t.p)sc+=8;return sc;}
  var STOP={'아니하므':1,'하심':1,'이것':1,'것같':1,'것임':1,'저를':1,'그것':1,'그리고':1,'그러나':1,'또한':1,'이는':1,'내가':1,'네가':1,'우리가':1,'너희가':1,'그가':1,'그의':1,'나의':1,'너의':1,'모든':1,'그런즉':1,'이에':1,'그때에':1};
  function pick(list,R){ // 장 선택 구절 목록 -> [{n,text,tokens:[{w,stem,par,blank}]}]
    return list.map(function(v){return {n:v[0],text:v[1],toks:v[1].split(/\s+/).filter(Boolean).map(function(w){var s=stem(w);return {w:w,s:s[0],p:s[1],blank:false};})};});
  }
  function blanks(vs,level,R){
    var per={e:1,m:2,h:3}[level],bank=[];
    vs.forEach(function(v){
      var cand=v.toks.map(function(t,i){return [t,i,score(t,R)];}).filter(function(x){return x[0].s.length>=2&&x[0].s.length<=5&&!STOP[x[0].w]&&!STOP[x[0].s]&&/^[가-힣]+$/.test(x[0].s);});
      cand.sort(function(a,b){return b[2]-a[2];});
      var chosen=[];
      cand.forEach(function(c){if(chosen.length>=per)return;if(chosen.some(function(o){return Math.abs(o[1]-c[1])<2;}))return;chosen.push(c);});
      chosen.forEach(function(c){c[0].blank=true;bank.push(c[0].s);});
    });
    return bank;
  }
  function shuffle(a,R){a=a.slice();var i,j,t;for(i=a.length-1;i>0;i--){j=Math.floor(R()*(i+1));t=a[i];a[i]=a[j];a[j]=t;}return a;}
  function verseHtml(v,ans){
    return '<div class="ws-v"><b>'+v.n+'</b>'+v.toks.map(function(t){return t.blank?'<u style="min-width:'+Math.max(2.4,t.s.length*1.15)+'em">'+esc(t.s)+'</u>'+esc(t.p):esc(t.w);}).join(' ')+'</div>';
  }
  // 단어 찾기
  function words(vs,N,R){
    var seen={},ws=[],ws2=[];
    vs.forEach(function(v){v.toks.forEach(function(t){var s=t.s;if(s.length<2||s.length>Math.min(5,N)||STOP[s]||STOP[t.w]||seen[s]||!/^[가-힣]+$/.test(s))return;if(!t.p&&END.test(s))return;seen[s]=1;(t.p?ws:ws2).push(s);});});
    ws=shuffle(ws,R).sort(function(a,b){return Math.abs(a.length-3.5)-Math.abs(b.length-3.5);});
    var want=N<=10?8:N<=13?10:12;ws=shuffle(ws,R).concat(shuffle(ws2,R));return ws.slice(0,Math.min(ws.length,want+2));
  }
  function build(ws,N,R,pool){
    var g=[],i,j,placed=[];for(i=0;i<N;i++){g.push([]);for(j=0;j<N;j++)g[i].push('');}
    var D=[[0,1],[1,0],[1,1]];
    ws.slice().sort(function(a,b){return b.length-a.length;}).forEach(function(w){
      var t,ok=false;
      for(t=0;t<300&&!ok;t++){
        var d=D[Math.floor(R()*D.length)],r=Math.floor(R()*N),c=Math.floor(R()*N),k,rr,cc;
        var er=r+d[0]*(w.length-1),ec=c+d[1]*(w.length-1);if(er>=N||ec>=N)continue;
        var fit=true;for(k=0;k<w.length;k++){rr=r+d[0]*k;cc=c+d[1]*k;if(g[rr][cc]&&g[rr][cc]!==w[k]){fit=false;break;}}
        if(!fit)continue;
        var cells=[];for(k=0;k<w.length;k++){rr=r+d[0]*k;cc=c+d[1]*k;g[rr][cc]=w[k];cells.push(rr+','+cc);}
        placed.push({w:w,cells:cells});ok=true;
      }
    });
    for(i=0;i<N;i++)for(j=0;j<N;j++)if(!g[i][j])g[i][j]=pool[Math.floor(R()*pool.length)];
    return {g:g,placed:placed};
  }
  function gridHtml(res,N,ans,cs){
    var hit={};if(ans)res.placed.forEach(function(p){p.cells.forEach(function(c){hit[c]=1;});});
    var h='<div class="ws-grid" style="grid-template-columns:repeat('+N+',auto);--c:'+cs+'mm">',i,j;
    for(i=0;i<N;i++)for(j=0;j<N;j++)h+='<i'+(hit[i+','+j]?' class="hit"':'')+'>'+esc(res.g[i][j])+'</i>';
    return h+'</div>';
  }
  function render(){
    var b=+bs.value,c=+cs.value,c2=pass?Math.max(c,+ce.value):c;
    load(b).then(function(d){
      var sel=[],ch,total=0;
      for(ch=c;ch<=c2;ch++){
        var vs=d[ch-1]||[],a=1,z=9999;if(c===c2){a=Math.max(1,+vf.value||1);z=+vt.value||9999;}
        var list=vs.filter(function(v){return v[0]>=a&&v[0]<=z;});if(list.length)sel.push([ch,list]);
      }
      sel.forEach(function(s){total+=s[1].length;});
      var withAns=$('wsAns').checked,bankOn=$('wsBank').checked,level=$('wsLevel').value,N=+$('wsGrid').value,u=U(b);
      var html='',answers='',nm=$('cn')?$('cn').value.trim():'';
      sel.forEach(function(s){
        var chn=s[0],list=s[1],R=rng(hash(BK[b][0]+chn+level+mode+seed)),title=BK[b][0]+' '+chn+u+(c===c2&&(vf.value||vt.value)?' '+list[0][0]+(list.length>1?'–'+list[list.length-1][0]:'')+'절':'');
        var head=function(t,sub){return '<div class="ws-h"><div><span class="cname"></span><h3>'+t+'</h3><small>'+sub+'</small></div><div class="who">이름 ________ &nbsp; 날짜 ____월 ____일</div></div>';};
        var foot='<div class="ws-foot"><span>'+title+' · 개역한글</span><span>crossero.com · 성경 활동지</span></div>';
        if(mode==='blank'){
          var vs=pick(list,R),bank=blanks(vs,level,R),bh='';
          if(bankOn)bh='<div class="ws-bank"><b>보기</b>'+shuffle(bank,R).map(function(w){return '<span>'+esc(w)+'</span>';}).join('')+'</div>';
          var body=vs.map(function(v){return verseHtml(v);}).join('');
          html+='<section class="ws-sheet">'+head(title+' 빈칸 채우기','말씀을 읽으며 빈칸에 알맞은 말을 써 넣으세요.')+bh+body+foot+'</section>';
          if(withAns)answers+='<section class="ws-sheet ans">'+head(title+' 빈칸 채우기 정답','정답은 빨간색으로 표시되어 있어요.')+body+foot+'</section>';
        }else{
          var vs2=pick(list,R),ws=words(vs2,N,R),pool=[];list.forEach(function(v){v[1].replace(/[^가-힣]/g,'').split('').forEach(function(x){pool.push(x);});});
          var res=build(ws,N,R,pool.length?pool:['은','혜']),found=res.placed.map(function(p){return p.w;}).sort();
          var cs2=N<=10?11:N<=13?9.5:8.4;
          var wl='<div class="ws-words">'+found.map(function(w){return '<span>'+esc(w)+'</span>';}).join('')+'</div>';
          html+='<section class="ws-sheet">'+head(title+' 단어 찾기','가로(→), 세로(↓), 대각선(↘) 방향으로 숨어 있는 낱말을 찾아 동그라미 하세요.')+gridHtml(res,N,false,cs2)+'<b style="font-size:11pt;color:#0b3d73">찾을 낱말 ('+found.length+'개)</b>'+wl+foot+'</section>';
          if(withAns)answers+='<section class="ws-sheet ans">'+head(title+' 단어 찾기 정답','노란 칸이 낱말이 숨은 자리예요.')+gridHtml(res,N,true,cs2)+wl+foot+'</section>';
        }
      });
      $('wsOut').innerHTML=(html||'<div class="ws-empty">선택한 범위에 본문이 없어요. 절 범위를 확인해 주세요.</div>')+answers;
      [].forEach.call(document.querySelectorAll('.ws-sheet .cname'),function(e){e.textContent=nm;});
      $('wsInfo').textContent=total?('총 '+total+'절 · '+(withAns?'정답지가 마지막 쪽에 포함돼요':'정답지는 포함하지 않았어요')):'';
      cur={c:c,c2:c2};
      try{localStorage.setItem('crs_ws_v1',JSON.stringify({b:b,c:c,m:mode,l:level,n:N}));}catch(e){}
    });
  }
  function lock(){ce.disabled=!pass;$('wsLock').style.display=pass?'none':'block';if(!pass)ce.value=cs.value;var multi=pass&&+ce.value>+cs.value;vf.disabled=vt.disabled=multi;
    $('wsLevelBox').style.display=mode==='blank'?'':'none';$('wsGridBox').style.display=mode==='find'?'':'none';$('wsBankBox').style.display=mode==='blank'?'':'none';$('wsShuf').style.display='';}
  bs.onchange=function(){fillCh();vf.value='';vt.value='';lock();render();};
  cs.onchange=function(){if(!pass||+ce.value<+cs.value)ce.value=cs.value;vf.value='';vt.value='';lock();render();};
  ce.onchange=function(){lock();render();};
  [vf,vt].forEach(function(e){e.oninput=render;});
  ['wsLevel','wsGrid','wsAns','wsBank'].forEach(function(id){$(id).onchange=render;});
  $('wsShuf').onclick=function(){seed++;render();track('worksheet_reshuffle',{mode:mode});};
  document.querySelectorAll('[data-mode]').forEach(function(x){x.onclick=function(){mode=x.getAttribute('data-mode');document.querySelectorAll('[data-mode]').forEach(function(y){y.setAttribute('aria-pressed',y===x?'true':'false');});lock();render();track('worksheet_mode',{mode:mode});};});
  document.querySelectorAll('[data-q]').forEach(function(x){x.onclick=function(){var q=x.getAttribute('data-q').split(',');bs.value=q[0];fillCh();cs.value=q[1];ce.value=q[1];vf.value=q[2]||'';vt.value=q[3]||'';lock();render();track('worksheet_quick',{q:x.textContent});};});
  $('wsPrint').onclick=function(){track('worksheet_print',{pass:pass?1:0,mode:mode,book:BK[+bs.value][0],level:$('wsLevel').value,multi:(cur&&cur.c2>cur.c)?1:0,ans:$('wsAns').checked?1:0});window.print();};
  if($('cn'))$('cn').addEventListener('input',function(){var nm=this.value.trim();[].forEach.call(document.querySelectorAll('.ws-sheet .cname'),function(e){e.textContent=nm;});});
  if(pass)document.body.classList.add('has-pass');
  var q=new URLSearchParams(location.search),st=null;try{st=JSON.parse(localStorage.getItem('crs_ws_v1'));}catch(e){}
  var bi=-1;if(q.get('b')){BK.forEach(function(b,i){if(b[0]===q.get('b'))bi=i;});}
  bs.value=bi>=0?bi:(st&&st.b!=null?st.b:18);fillCh();cs.value=q.get('c')||(bi>=0?1:(st&&st.c)||23);if(!cs.value)cs.value=1;ce.value=cs.value;
  if(q.get('vf'))vf.value=q.get('vf');if(q.get('vt'))vt.value=q.get('vt');
  if(st&&bi<0){mode=st.m||'blank';$('wsLevel').value=st.l||'m';$('wsGrid').value=st.n||13;}
  if(q.get('m')==='find')mode='find';
  document.querySelectorAll('[data-mode]').forEach(function(x){x.setAttribute('aria-pressed',x.getAttribute('data-mode')===mode?'true':'false');});
  lock();render();
})();
"""

QUICK = [("시편 23편", "시편", 23, "", ""), ("요한복음 3장 16절 앞뒤", "요한복음", 3, "14", "21"), ("주기도문 마 6:9–13", "마태복음", 6, "9", "13"),
         ("팔복 마 5:1–12", "마태복음", 5, "1", "12"), ("창세기 1장", "창세기", 1, "", ""), ("시편 1편", "시편", 1, "", ""),
         ("사랑장 고전 13장", "고린도전서", 13, "", ""), ("요나 1장", "요나", 1, "", ""), ("누가복음 2장 1–20", "누가복음", 2, "1", "20"), ("룻기 1장", "룻기", 1, "", "")]


def page():
    path = "/worksheet/"
    title = "성경 활동지 만들기 - 빈칸 채우기·단어 찾기 무료 인쇄 (주일학교·구역) | 십자가로세로"
    desc = "책과 장을 고르면 개역한글 본문으로 빈칸 채우기, 단어 찾기 활동지가 만들어집니다. 쉬움·보통·어려움, 정답지 포함, A4 무료 인쇄. 주일학교·교회학교·구역 모임용."
    faq = [("활동지는 어떻게 만드나요?", "책과 장(필요하면 절 범위)을 고르고 “빈칸 채우기” 또는 “단어 찾기”를 선택하면 화면에서 바로 미리 볼 수 있습니다. “인쇄하기”를 눌러 A4로 뽑거나 PDF로 저장하세요. 정답지는 마지막 쪽에 따로 붙습니다."),
           ("빈칸 채우기 난이도는 어떻게 달라지나요?", "쉬움은 한 절에 낱말 1개, 보통은 2개, 어려움은 3개가 빈칸이 됩니다. 쉬움·보통에서는 “보기” 상자에 정답 낱말을 섞어서 보여 주고, 끌 수도 있습니다."),
           ("단어 찾기는 어떻게 만들어지나요?", "고른 본문에 나오는 낱말 가운데 8~12개를 가로·세로·대각선 방향으로 숨깁니다. 격자 크기는 작게·보통·크게 중에서 고를 수 있습니다. “다른 배치”를 누르면 새로 섞입니다."),
           ("어떤 번역본인가요?", "개역한글입니다. 저작재산권이 소멸된 번역본이라 활동지로 자유롭게 인쇄해 쓰실 수 있습니다."),
           ("무료로 어디까지 되나요?", "한 번에 한 장(章)씩 무료로 인쇄할 수 있습니다. 여러 장을 이어서 한 번에 만들거나 교회·모임 이름을 넣는 것은 이용권 기능입니다."),
           ("어린이도 쓸 수 있나요?", "저학년에는 쉬움 난이도와 보기 표시를, 고학년과 청소년·어른에게는 보통이나 어려움을 권합니다. 단어 찾기는 격자를 작게 하면 더 쉽습니다.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "성경 활동지 만들기", "url": SITE + path, "applicationCategory": "EducationalApplication", "operatingSystem": "Web",
                    "inLanguage": "ko", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, path, ld, image=SITE + "/images/og/worksheet.png", extra_css=W_CSS)
    books = [[b["name"], b["ch"]] for b in rd.BOOKS]
    names = [b["name"] for b in rd.BOOKS]
    quick = "".join(f'<button type="button" data-q="{names.index(bk)},{c},{vf},{vt}">{esc(lab)}</button>' for lab, bk, c, vf, vt in QUICK)
    body = f"""<main class="ws-wrap">
<h1 class="noprint">🧩 성경 활동지 만들기</h1>
<p class="r-sub noprint">오늘 공과 본문을 고르면 <b>빈칸 채우기·단어 찾기 활동지</b>(정답지 포함)가 A4로 만들어집니다. 주일학교, 교회학교, 구역·소그룹 모임에서 바로 뽑아 쓰세요. 가입 없이 무료입니다.</p>
<div class="noprint">{br.church_bar()}
<div class="ws-quick" role="group" aria-label="많이 쓰는 본문">{quick}</div>
<div class="ws-ctl"><div><label for="wsBook">책</label><select id="wsBook"></select></div><div><label for="wsCh">장</label><select id="wsCh"></select></div>
<div><label for="wsChEnd">끝 장 (이용권)</label><select id="wsChEnd"></select></div>
<div><label for="wsVf">절 시작</label><input id="wsVf" type="number" min="1" inputmode="numeric" placeholder="처음"></div><div><label for="wsVt">절 끝</label><input id="wsVt" type="number" min="1" inputmode="numeric" placeholder="끝까지"></div></div>
<div class="ws-ctl"><div><label>활동 종류</label><div class="ws-tabs"><button class="r-btn sub" type="button" data-mode="blank" aria-pressed="true">빈칸 채우기</button><button class="r-btn sub" type="button" data-mode="find" aria-pressed="false">단어 찾기</button></div></div>
<div id="wsLevelBox"><label for="wsLevel">난이도</label><select id="wsLevel"><option value="e">쉬움 (절마다 1개)</option><option value="m" selected>보통 (2개)</option><option value="h">어려움 (3개)</option></select></div>
<div id="wsGridBox" style="display:none"><label for="wsGrid">격자 크기</label><select id="wsGrid"><option value="10">작게 10×10</option><option value="13" selected>보통 13×13</option><option value="15">크게 15×15</option></select></div></div>
<div class="ws-chk"><label><input type="checkbox" id="wsAns" checked> 정답지 포함</label><span id="wsBankBox"><label><input type="checkbox" id="wsBank" checked> 보기 상자 표시</label></span><button class="r-mini" type="button" id="wsShuf">🔀 다른 배치</button></div>
<div class="ws-lock" id="wsLock">🔒 여러 장을 이어서 만들기는 <a href="/support.html#pass">이용권</a> 기능이에요. 지금은 한 장씩 무료로 만들 수 있어요.</div>
<p class="ws-note" id="wsInfo"></p>
<button class="r-btn main" type="button" id="wsPrint" data-ga="worksheet_print_click">🖨️ 인쇄하기 (A4)</button>
<p class="ws-note">인쇄 창에서 용지 A4, 배율 100%로 맞춰 주세요. “배경 그래픽”을 켜면 정답지의 노란 표시와 보기 상자가 잘 나옵니다. PDF로 저장해도 됩니다.</p></div>
<div id="wsOut"></div>
<div class="noprint">
<h2>이렇게 활용하세요</h2>
<p class="r-p"><b>빈칸 채우기</b>는 공과 시간에 본문을 읽은 뒤 말씀을 되새기는 활동으로 좋습니다. 보기 상자를 켜면 저학년도 풀 수 있고, 어려움 난이도에서 보기를 끄면 암송 확인용이 됩니다. <b>단어 찾기</b>는 공과 시작 전 아이들이 모이는 시간이나 짝 활동에 알맞습니다.</p>
<p class="r-p">본문을 정하기 어렵다면 <a href="/teachers/">교사 허브</a>에서 연령대별 추천 자료를 찾거나 <a href="/dictionary/books/">66권 요약</a>으로 흐름을 확인하세요. 읽은 본문을 손으로 옮겨 쓰는 활동은 <a href="/transcribe/">성경 필사 용지</a>와 이어 쓸 수 있습니다. 겨울성경학교·수련회 안내문과 참가 신청서는 <a href="/flyer/?e=winter">교회 행사 전단지</a>에서 바로 인쇄할 수 있어요.</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">본문은 개역한글입니다. 활동지는 교회·학교·모임 안에서 자유롭게 인쇄해 쓰실 수 있습니다. 선택한 내용은 서버로 전송되지 않습니다.</p>
</div>
</main>
<script>window.WS={json.dumps({"books": books}, ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, br.tail(br.JS_CHURCH + JS_W)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- WORKSHEET-START -->.*?<!-- WORKSHEET-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- WORKSHEET-START -->\n  <url>\n    <loc>{SITE}/worksheet/</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n  <!-- WORKSHEET-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    d = os.path.join(ROOT, "worksheet")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("활동지 페이지 생성")


if __name__ == "__main__":
    main()
