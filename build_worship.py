# -*- coding: utf-8 -*-
"""찬양팀 도구: 찬양 코드 조옮김(/worship/chords/) + 찬양 콘티표(/worship/setlist/). 실행: python3 build_worship.py && python3 site_chrome.py

저작권 원칙 (mandu-plans plans/wadiz-benchmark/2026-12-12-round3.md 2장):
- 사이트는 어떤 곡의 가사·악보·코드도 싣지 않는다. 곡별 코드 모음(DB)·곡 검색·공유 링크를 만들지 않는다.
- 사용자가 붙여 넣은 글에서 '코드 줄'만 뽑아 브라우저 안에서 키를 바꾼다. 가사 줄은 화면에서 빼고 저장하지 않는다.
- 저장은 이 브라우저(localStorage)에만. 서버 전송 없음.
- 예시는 저작권이 끝난 곡(고요한 밤, 1818)의 간단 반주 코드와 직접 만든 연습용 진행뿐.
무료: 조옮김·카포·숫자 코드·인쇄·콘티표 전부, 교회 이름. 이용권(auth.js checkAuthStatus): 콘티표 교회 로고, 아래 '십자가로세로' 표시 숨기기.
"""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br

P_CHORDS = "/worship/chords/"
P_SET = "/worship/setlist/"

# ---------- 파이썬 쪽 음 이름 (정적 표용, JS와 같은 규칙) ----------
LET = "CDEFGAB"
NAT = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KEYS = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
SHARPS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLATS = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
# 으뜸음에서 반음 몇 개 → (몇 번째 음, 올림·내림)
SPELL = {0: (0, 0), 1: (1, -1), 2: (1, 0), 3: (2, -1), 4: (2, 0), 5: (3, 0), 6: (3, 1), 7: (4, 0), 8: (5, -1), 9: (5, 0), 10: (6, -1), 11: (6, 0)}
KR = {"C": "도", "D": "레", "E": "미", "F": "파", "G": "솔", "A": "라", "B": "시"}


def note_name(pc, key_pc):
    kn = KEYS[key_pc]
    flats = "b" in kn or kn == "F"
    off = (pc - key_pc) % 12
    deg, _ = SPELL[off]
    L = LET[(LET.index(kn[0]) + deg) % 7]
    acc = ((pc - NAT[L] + 18) % 12) - 6
    name = L + ("#" if acc == 1 else "b" if acc == -1 else "")
    if abs(acc) > 1 or name in ("E#", "B#", "Fb", "Cb"):
        name = (FLATS if flats else SHARPS)[pc]
    return name


def diatonic(key_pc):
    q = ["", "m", "m", "", "", "m", "dim"]
    steps = [0, 2, 4, 5, 7, 9, 11]
    return [note_name((key_pc + s) % 12, key_pc) + q[i] for i, s in enumerate(steps)]


def kr_key(name):
    s = KR[name[0]]
    if name[1:] == "#":
        s += "#"
    elif name[1:] == "b":
        s += "b"
    return s


# ---------- 공통 CSS ----------
CSS = """
.w-wrap{max-width:var(--w-wide,1100px);margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.w-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.w-wrap h2{font-size:20px;margin:28px 0 10px;color:#0b3d73;word-break:keep-all}
.w-sum{background:#f4f8ff;border:1px solid #cfe0f7;border-radius:14px;padding:14px 16px;margin:0 0 16px;font-size:16px;line-height:1.85;word-break:keep-all}
.w-sum b{color:#0b3d73}
.w-cols{display:grid;grid-template-columns:minmax(300px,420px) minmax(0,1fr);gap:22px;align-items:start}
.w-cols>*{min-width:0}
.w-lab{display:block;font-size:13.5px;font-weight:700;color:#0b3d73;margin:14px 0 6px}
.w-ta,.w-in,.w-sel{width:100%;box-sizing:border-box;border:1px solid #bcd3f0;border-radius:10px;padding:9px 11px;font-size:16px;font-family:inherit;background:#fff;line-height:1.5}
.w-ta{font-family:ui-monospace,Menlo,Consolas,"D2Coding",monospace;resize:vertical}
.w-sel{min-height:44px}
.w-keys{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.w-keys button,.w-seg button,.w-mini{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:10px;padding:8px 4px;font-size:15px;font-weight:700;cursor:pointer;font-family:inherit;min-height:44px}
.w-keys button[aria-pressed=true]{background:#0073e6;color:#fff;border-color:#0073e6}
.w-keys button.orig{box-shadow:inset 0 -3px 0 #f59f00}
.w-seg{display:flex;gap:6px;flex-wrap:wrap}.w-seg button{flex:1;font-weight:600;font-size:14px;padding:8px 8px}
.w-seg button[aria-pressed=true]{background:#0b3d73;color:#fff;border-color:#0b3d73}
.w-mini{min-height:36px;padding:5px 12px;font-size:13.5px;font-weight:600}
.w-shift{display:flex;align-items:center;gap:8px;margin-top:8px;flex-wrap:wrap}
.w-shift span{font-size:14.5px;color:#334}
.w-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
.w-ok{font-size:13.5px;color:#1f7a3a;line-height:1.7;margin:6px 0}
.w-warn{background:#fffaf0;border:1px solid #f0e2bd;border-radius:12px;padding:10px 14px;font-size:14px;line-height:1.75;color:#6b4a00;margin:8px 0}
.w-capo{display:flex;flex-direction:column;gap:6px}
.w-capo button{display:flex;justify-content:space-between;align-items:center;text-align:left;border:1px solid #dbe6f3;background:#fff;border-radius:10px;padding:8px 12px;font-size:14.5px;cursor:pointer;font-family:inherit;color:#223;min-height:44px}
.w-capo button[aria-pressed=true]{border-color:#0073e6;background:#eef5ff}
.w-capo em{font-style:normal;font-size:12px;background:#1f8a4c;color:#fff;border-radius:8px;padding:1px 7px;margin-left:6px}
.w-side{position:sticky;top:10px}
.w-sheet{background:#fff;border:1px solid #dbe6f3;border-radius:14px;padding:18px 20px;box-shadow:0 4px 16px rgba(11,61,115,.07)}
.w-sh-h{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap;border-bottom:2px solid #0b3d73;padding-bottom:8px;margin-bottom:10px}
.w-sh-h b{font-size:20px;color:#0b3d73;word-break:keep-all}
.w-sh-h span{font-size:14px;color:#445}
.w-key{display:inline-block;background:#0b3d73;color:#fff;border-radius:8px;padding:2px 10px;font-weight:800;font-size:15px;margin-right:6px}
.w-out{font-family:ui-monospace,Menlo,Consolas,"D2Coding",monospace;font-size:calc(19px*var(--fs,1));line-height:1.9;color:#111;word-break:break-word}
.w-out .ln{display:flex;flex-wrap:wrap;gap:4px 14px;margin:2px 0}
.w-out .lb{font-family:"Noto Sans KR","Apple SD Gothic Neo",sans-serif;font-weight:800;font-size:.72em;color:#0b5cad;margin:10px 0 0;letter-spacing:.02em}
.w-out .sp{color:#9aa}
.w-out .gap{height:.6em}
.w-out .ch{font-weight:700}
.w-empty{color:#889;font-size:15px;line-height:1.8;padding:20px 4px;font-family:inherit}
.w-acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.w-btn{display:inline-block;border:0;border-radius:12px;padding:12px 18px;font-size:16px;font-weight:700;cursor:pointer;text-decoration:none;font-family:inherit;min-height:48px;box-sizing:border-box}
.w-btn.main{background:#0073e6;color:#fff}.w-btn.sub{background:#fff;color:#0b3d73;border:1px solid #bcd3f0}.w-btn.ok{background:#1f8a4c;color:#fff}
.w-tbl{border-collapse:collapse;width:100%;font-size:14.5px;margin:8px 0}
.w-tbl th,.w-tbl td{border:1px solid #dbe6f3;padding:7px 6px;text-align:center}
.w-tbl th{background:#f4f8ff;color:#0b3d73}
.w-tbl td:first-child{font-weight:800;color:#0b3d73;background:#fbfdff}
.w-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.w-p{font-size:16px;line-height:1.9;word-break:keep-all;margin:0 0 10px}
.w-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#0b3d73;color:#fff;border-radius:22px;padding:10px 18px;font-size:15px;z-index:200;display:none}
/* 콘티표 */
.s-song{border:1px solid #dbe6f3;border-radius:14px;padding:12px 14px;margin:0 0 10px;background:#fff}
.s-song .s-top{display:flex;gap:8px;align-items:center}
.s-song .s-num{flex:none;width:30px;height:30px;border-radius:50%;background:#0b3d73;color:#fff;font-weight:800;display:flex;align-items:center;justify-content:center}
.s-song .s-top input{flex:1;min-width:0}
.s-row{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.s-row label{font-size:12.5px;color:#556;font-weight:700}
.s-tools{display:flex;gap:6px;justify-content:flex-end;margin-top:8px;flex-wrap:wrap}
.s-trans{font-size:13.5px;color:#7a4b00;background:#fff7e6;border:1px dashed #f0c36d;border-radius:10px;padding:6px 10px;margin:-2px 0 10px;line-height:1.6}
.s-paper{background:#fff;border:1px solid #dbe6f3;border-radius:14px;padding:20px 22px;box-shadow:0 4px 16px rgba(11,61,115,.07)}
.s-ph{border-bottom:3px solid #0b3d73;padding-bottom:8px;margin-bottom:8px}
.s-ph .s-church{display:flex;align-items:center;gap:8px;font-weight:800;color:#0b5cad;font-size:14px;min-height:1em}
.s-ph .s-church img{height:28px;max-width:110px;object-fit:contain}
.s-ph h3{font-size:22px;margin:4px 0;color:#0b3d73;word-break:keep-all}
.s-ph .s-meta{font-size:14px;color:#445;display:flex;gap:14px;flex-wrap:wrap}
.s-item{padding:10px 0;border-bottom:1px solid #e6edf6;break-inside:avoid}
.s-item h4{margin:0 0 4px;font-size:17px;color:#111;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.s-item h4 small{font-size:13px;color:#556;font-weight:600}
.s-item .w-out{font-size:calc(16px*var(--fs,1));line-height:1.75}
.s-memo{font-size:13.5px;color:#444;margin-top:4px;white-space:pre-line}
.s-tr{font-size:12.5px;color:#8a5a00;margin-top:4px}
.s-foot{margin-top:12px;font-size:12px;color:#778;text-align:center}
.no-brand .s-foot{display:none}
@media(max-width:860px){.w-cols{grid-template-columns:minmax(0,1fr)}.w-side{position:static}}
@media(max-width:640px){.w-wrap{padding:16px 10px 32px}.w-wrap h1{font-size:22px}.w-keys{grid-template-columns:repeat(4,1fr)}.w-sheet,.s-paper{padding:14px 12px}.s-row{grid-template-columns:1fr}}
@media print{
  html,body{background:#fff!important}
  .w-wrap{max-width:none;padding:0}.w-cols{display:block}.w-side{position:static}
  .w-sheet,.s-paper{border:0;box-shadow:none;padding:0}
  .w-out{font-size:calc(17px*var(--fs,1))}
  @page{size:A4 portrait;margin:14mm}
}
"""

# ---------- 공통 JS (코드 읽기·조옮김) ----------
CORE_JS = r"""
var WC=(function(){
  var NAT={C:0,D:2,E:4,F:5,G:7,A:9,B:11},LET='CDEFGAB';
  var KEYS=['C','Db','D','Eb','E','F','F#','G','Ab','A','Bb','B'];
  var SH=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],FL=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'];
  var SPELL={0:[0,0],1:[1,-1],2:[1,0],3:[2,-1],4:[2,0],5:[3,0],6:[3,1],7:[4,0],8:[5,-1],9:[5,0],10:[6,-1],11:[6,0]};
  var KR={C:'도',D:'레',E:'미',F:'파',G:'솔',A:'라',B:'시'};
  var QRE=/^(?:maj|min|dim|aug|sus|add|alt|M|m|o|°|ø|\+|-|\d{1,2}|\(|\)|[#b♭♯](?=\d)|,)*$/;
  var SEP=/^(?:\|{1,2}|\|:|:\||-+|\/|%|\.{1,3}|…|→|~|x\d+|\(x\d+\)|\d+x|×\d+|N\.?C\.?|\(|\)|,|:)$/i;
  var LABEL=/^[\[(<]?(?:intro|verse|v\d*|chorus|c\d|pre-?chorus|pc|bridge|b\d|interlude|inst\.?|instrumental|outro|ending|tag|coda|refrain|전주|간주|후주|후렴|브릿지|브리지|엔딩|마무리|반복|코러스|버스|인트로|아웃트로|\d+\s*절|후렴\s*\d*|[1-9]절|[A-D]\d?)\s*\d*[\])>]?\s*[:.]?$/i;
  function pc(s){var m=/^([A-G])([#♯b♭]?)/.exec(s);if(!m)return null;var p=NAT[m[1]];if(m[2]==='#'||m[2]==='♯')p++;else if(m[2])p--;return (p+12)%12;}
  function chord(tok){
    var t=tok;if(/^\[.*\]$/.test(t)||/^\(.*\)$/.test(t))t=t.slice(1,-1);
    var m=/^([A-G](?:#|♯|b|♭)?)([^\/]*)(?:\/([A-G](?:#|♯|b|♭)?))?$/.exec(t);
    if(!m||!QRE.test(m[2]))return null;
    return {r:pc(m[1]),q:m[2].replace(/♯/g,'#').replace(/♭/g,'b'),b:m[3]?pc(m[3]):null};
  }
  function isLabel(s){return s.length<=16&&LABEL.test(s.trim());}
  // 붙여 넣은 글 → 코드 줄·구간 이름만. 가사 줄은 버린다(개수만 셈)
  function parse(src){
    var out=[],dropped=0,n=0,raw=String(src||'').replace(/\r/g,'').split('\n');
    for(var i=0;i<raw.length&&i<400;i++){
      var line=raw[i].replace(/\t/g,' ').trim();
      if(!line){if(out.length&&out[out.length-1].t!=='g')out.push({t:'g'});continue;}
      var toks=line.replace(/\|/g,' | ').split(/\s+/).filter(Boolean),items=[],ok=true,cc=0;
      for(var j=0;j<toks.length;j++){var c=chord(toks[j]);if(c){items.push({c:c});cc++;}else if(SEP.test(toks[j]))items.push({s:toks[j]});else{ok=false;break;}}
      if(ok&&cc){out.push({t:'c',i:items});n+=cc;continue;}
      if(isLabel(line)){out.push({t:'l',x:line.replace(/[\[\]<>:]/g,'').trim()});continue;}
      // "Verse: G D Em C" 처럼 이름 + 코드
      var m=/^([^:]{1,14}):\s*(.+)$/.exec(line);
      if(m&&isLabel(m[1])){var sub=parse(m[2]);if(sub.n&&!sub.dropped){out.push({t:'l',x:m[1].replace(/[\[\]<>]/g,'').trim()});out=out.concat(sub.lines.filter(function(x){return x.t!=='g';}));n+=sub.n;continue;}}
      // 가사 사이 [G] 같은 코드 → 코드만 한 줄로
      var br=line.match(/\[[^\]]{1,12}\]/g);
      if(br){var it=[];br.forEach(function(x){var c=chord(x);if(c)it.push({c:c});});if(it.length){out.push({t:'c',i:it});n+=it.length;dropped++;continue;}}
      dropped++;
    }
    while(out.length&&out[out.length-1].t==='g')out.pop();
    return {lines:out,dropped:dropped,n:n};
  }
  function allChords(lines){var a=[];lines.forEach(function(l){if(l.t==='c')l.i.forEach(function(x){if(x.c)a.push(x.c);});});return a;}
  function isMin(q){return /^(m(?!aj)|min|-(?!\d))/.test(q);}
  function detect(lines){
    var cs=allChords(lines);if(!cs.length)return null;var best=0,bs=-1e9;
    var EXP={0:'M',2:'m',4:'m',5:'M',7:'M',9:'m'};
    for(var k=0;k<12;k++){var s=0;cs.forEach(function(c){var d=(c.r-k+12)%12,e=EXP[d];if(e)s+=(e==='m')===isMin(c.q)?2:1;else if(d===10)s+=.3;else s-=1;});
      if(cs[0].r===k&&!isMin(cs[0].q))s+=2;var L=cs[cs.length-1];if(L.r===k&&!isMin(L.q))s+=3;
      if(cs[0].r===(k+9)%12&&isMin(cs[0].q))s+=1;
      if(s>bs){bs=s;best=k;}}
    return best;
  }
  function keyName(k,acc){if(k===6)return acc==='b'?'Gb':'F#';if(k===1&&acc==='#')return 'C#';return KEYS[k];}
  function name(p,key,acc){
    if(acc==='#')return SH[p];if(acc==='b')return FL[p];
    var kn=KEYS[key],flats=kn.indexOf('b')>0||kn==='F',off=(p-key+12)%12,s=SPELL[off],L=LET[(LET.indexOf(kn[0])+s[0])%7];
    var a=((p-NAT[L]+18)%12)-6,nm=L+(a===1?'#':a===-1?'b':'');
    if(Math.abs(a)>1||/^(E#|B#|Fb|Cb)$/.test(nm))nm=(flats?FL:SH)[p];
    return nm;
  }
  function num(p,key){var off=(p-key+12)%12,s=SPELL[off];return (s[1]<0?'b':s[1]>0?'#':'')+(s[0]+1);}
  // mode: 'real' 실제 코드 / 'num' 숫자 코드. shift = 반음 몇 개, key = 바뀐 키(이름 붙이는 기준)
  function fmt(c,shift,key,mode,acc){
    var r=(c.r+shift+120)%12,b=c.b==null?null:(c.b+shift+120)%12;
    if(mode==='num')return num(r,key)+c.q+(b==null?'':'/'+num(b,key));
    return name(r,key,acc)+c.q+(b==null?'':'/'+name(b,key,acc));
  }
  function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function html(lines,shift,key,mode,acc){
    return lines.map(function(l){
      if(l.t==='g')return '<div class="gap"></div>';
      if(l.t==='l')return '<div class="lb">'+esc(l.x)+'</div>';
      return '<div class="ln">'+l.i.map(function(x){return x.c?'<span class="ch">'+esc(fmt(x.c,shift,key,mode,acc))+'</span>':'<span class="sp">'+esc(x.s)+'</span>';}).join('')+'</div>';
    }).join('');
  }
  function text(lines,shift,key,mode,acc){
    return lines.map(function(l){if(l.t==='g')return '';if(l.t==='l')return '['+l.x+']';
      return l.i.map(function(x){return x.c?fmt(x.c,shift,key,mode,acc):x.s;}).join(' ');}).join('\n');
  }
  // 기타 카포: 실제 키 k에서 쉬운 모양(G C D A E)
  function capos(k){var SHP=[['G',7],['C',0],['D',2],['A',9],['E',4]],o=[];SHP.forEach(function(s){var c=(k-s[1]+12)%12;if(c<=7)o.push({capo:c,shape:s[0],sp:s[1]});});
    o.sort(function(a,b){return a.capo-b.capo;});var rec=null;o.forEach(function(x){if(!rec&&x.capo===0&&/[GCD]/.test(x.shape))rec=x;});o.forEach(function(x){if(!rec&&x.capo<=5&&/[GCD]/.test(x.shape))rec=x;});if(!rec)rec=o[0];o.forEach(function(x){x.rec=x===rec;});return o;}
  function near(from,to){var d=(to-from+12)%12;return d>6?d-12:d;}
  function kr(n){var s=KR[n[0]];if(n[1]==='#')s+='#';else if(n[1]==='b')s+='b';return s;}
  // 다음 곡으로 넘어가는 코드
  function bridge(a,b,acc){
    if(a==null||b==null)return '';var A=keyName(a,acc),B=keyName(b,acc);
    if(a===b)return A+' → '+B+': 같은 키라 바로 이어 갈 수 있어요.';
    var d=(b-a+12)%12,V=name((b+7)%12,b,acc);
    if(d===5)return A+' → '+B+': '+A+'가 '+B+'의 5도 화음이라 마지막 '+A+'(또는 '+A+'7)에서 바로 넘어가요.';
    if(d===1||d===2)return A+' → '+B+' (반음 '+d+'개 올림): 마지막 마디에 '+V+'7을 한두 박 넣고 '+B+'로 올라가면 자연스러워요.';
    return A+' → '+B+': 간주 끝에 '+V+'(또는 '+V+'7) 한 마디를 넣고 '+B+'로 들어가요.';
  }
  return {parse:parse,detect:detect,keyName:keyName,name:name,html:html,text:text,capos:capos,near:near,kr:kr,bridge:bridge,esc:esc,KEYS:KEYS,isLabel:isLabel};
})();
function wTrack(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
function wToast(t){var el=document.getElementById('wToast');if(!el)return;el.textContent=t;el.style.display='block';clearTimeout(wToast.t);wToast.t=setTimeout(function(){el.style.display='none';},1800);}
function wCopy(t,ok){function done(){wToast(ok||'복사했어요');}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done,function(){fb();});}else fb();
  function fb(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy');done();}catch(e){}document.body.removeChild(a);}}
"""

EX_SILENT = "[전주]\nC | G7 | C | C\n[1절]\nC | C | G7 | C\nF | C | F | C\nG7 | C | C G7 | C"
EX_PRACTICE = "Intro: G D/F# | Em7 Csus2\n\nVerse\nG D/F# Em7 C\nG D/F# Csus2 D\n\nChorus\nC D Bm7 Em7\nAm7 D/F# G | G"

# ---------- 조옮김 페이지 ----------
JS_CHORDS = r"""
(function(){
  var KEY='crs_chords_v1',SETKEY='crs_setlist_v1';
  function $(id){return document.getElementById(id);}
  var S={src:'',orig:null,auto:true,to:null,shift:0,mode:'real',acc:'auto',capo:null,fs:1,title:'',hi:''};
  try{var o=JSON.parse(localStorage.getItem(KEY));if(o)for(var x in o)S[x]=o[x];}catch(e){}
  var P={lines:[],dropped:0,n:0},EX=window.WCEX;
  function save(){try{var c={};for(var x in S)c[x]=S[x];localStorage.setItem(KEY,JSON.stringify(c));}catch(e){}}
  function curKey(){return S.orig==null?null:(S.orig+S.shift+120)%12;}
  // 키 버튼
  $('wTo').innerHTML=WC.KEYS.map(function(k,i){return '<button type="button" data-to="'+i+'">'+(i===6?'F#':k)+'</button>';}).join('');
  $('wOrig').innerHTML='<option value="">자동으로 찾기</option>'+WC.KEYS.map(function(k,i){return '<option value="'+i+'">'+(i===6?'F#':k)+' ('+WC.kr(i===6?'F#':k)+')</option>';}).join('');
  var HI=[['67','솔 (G4)'],['68','솔# (G#4)'],['69','라 (A4)'],['70','시b (Bb4)'],['71','시 (B4)'],['72','높은 도 (C5)'],['73','높은 도# (C#5)'],['74','높은 레 (D5)'],['75','높은 미b (Eb5)'],['76','높은 미 (E5)'],['77','높은 파 (F5)'],['78','높은 파# (F#5)'],['79','높은 솔 (G5)'],['80','높은 솔# (G#5)'],['81','높은 라 (A5)']];
  $('wHi').innerHTML='<option value="">원키에서 가장 높은 음 고르기</option>'+HI.map(function(h){return '<option value="'+h[0]+'">'+h[1]+'</option>';}).join('');
  var NOTE_KR=['도','도#','레','미b','미','파','파#','솔','솔#','라','시b','시'],NOTE_EN=['C','C#','D','Eb','E','F','F#','G','G#','A','Bb','B'];
  function pressed(sel,attr,v){[].forEach.call(document.querySelectorAll(sel),function(b){b.setAttribute('aria-pressed',String(b.getAttribute(attr))===String(v)?'true':'false');});}
  function render(){
    P=WC.parse(S.src);
    var det=WC.detect(P.lines);
    if(S.auto)S.orig=det;
    $('wOrig').value=S.auto||S.orig==null?'':String(S.orig);
    $('wDet').textContent=det==null?'':(S.auto?'코드를 보고 찾은 원래 키: ':'자동으로 찾은 키는 ')+WC.keyName(det,S.acc)+(S.auto?'':'예요. 직접 고른 키를 씁니다.');
    var k=curKey();
    [].forEach.call(document.querySelectorAll('[data-to]'),function(b){b.classList.toggle('orig',S.orig!=null&&+b.getAttribute('data-to')===S.orig);});
    pressed('[data-to]','data-to',k==null?-1:k);pressed('[data-mode]','data-mode',S.mode);pressed('[data-acc]','data-acc',S.acc);
    $('wDrop').innerHTML=P.dropped?('✂ 코드가 아닌 줄 <b>'+P.dropped+'줄</b>은 빼고 코드만 보여 드려요. 가사는 저장하지 않아요.'):'';
    if(S.orig==null){$('wShiftTxt').textContent='코드를 넣으면 키를 바꿀 수 있어요';}
    else{var on=WC.keyName(S.orig,S.acc),kn=WC.keyName(k,S.acc);
      $('wShiftTxt').textContent=S.shift===0?('원키 '+on+' 그대로'):(on+' → '+kn+' (반음 '+Math.abs(S.shift)+'개 '+(S.shift>0?'올림':'내림')+')');}
    // 카포
    var cp=k==null?[]:WC.capos(k);if(S.capo!=null&&!cp.some(function(c){return c.capo===S.capo;}))S.capo=null;
    var pick=null;cp.forEach(function(c){if(S.capo==null?c.rec:c.capo===S.capo)pick=c;});
    $('wCapo').innerHTML=cp.map(function(c){return '<button type="button" data-capo="'+c.capo+'" aria-pressed="'+(c===pick)+'"><span>'+(c.capo?'카포 <b>'+c.capo+'</b>':'카포 없이')+' + <b>'+c.shape+'</b> 모양'+(c.rec?'<em>추천</em>':'')+'</span><span style="color:#667;font-size:13px">소리는 '+WC.keyName(k,S.acc)+'</span></button>';}).join('');
    // 결과
    var out=$('wOut');out.style.setProperty('--fs',S.fs);
    if(!P.n){out.innerHTML='<div class="w-empty">왼쪽 칸에 코드를 붙여 넣으면 여기에서 키가 바뀐 코드가 나와요.<br>예시 버튼을 눌러 먼저 해 보세요.</div>';$('wHead').innerHTML='';return save();}
    var shown,head;
    if(S.mode==='capo'&&pick){shown=WC.html(P.lines,S.shift-pick.capo,pick.sp,'real','auto');head='<span class="w-key">'+WC.keyName(k,S.acc)+'</span>기타: '+(pick.capo?'카포 '+pick.capo+' + ':'')+pick.shape+' 모양';}
    else if(S.mode==='num'){shown=WC.html(P.lines,S.shift,k,'num',S.acc);head='<span class="w-key">'+WC.keyName(k,S.acc)+'</span>숫자 코드 (1 = '+WC.keyName(k,S.acc)+')';}
    else{shown=WC.html(P.lines,S.shift,k,'real',S.acc);head='<span class="w-key">'+WC.keyName(k,S.acc)+'</span>'+(S.shift?'원키 '+WC.keyName(S.orig,S.acc)+'에서 반음 '+Math.abs(S.shift)+'개 '+(S.shift>0?'올림':'내림'):'원키');}
    out.innerHTML=shown;
    $('wHead').innerHTML='<b>'+WC.esc(S.title||'코드 진행')+'</b><span>'+head+'</span>';
    // 최고음
    if(S.hi){var nv=+S.hi+S.shift,nm=NOTE_KR[nv%12]+' ('+NOTE_EN[nv%12]+(Math.floor(nv/12)-1)+')',msg;
      if(nv<=74)msg='회중이 부르기 편한 높이예요.';else if(nv<=76)msg='조금 높아요. 청년 예배는 괜찮지만 장년 회중에는 한 키 내려 보세요.';else msg='높아요. 회중 찬양이면 키를 내리는 걸 권해요.';
      $('wHiOut').innerHTML='이 키에서 가장 높은 음: <b>'+(nv>=72?'높은 ':'')+nm+'</b> · '+msg;}else $('wHiOut').textContent='';
    save();
  }
  function setShift(d){if(S.orig==null)return;S.shift=Math.max(-11,Math.min(11,d));S.capo=null;render();wTrack('chords_transpose',{shift:S.shift});}
  document.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
    if(b.hasAttribute('data-to')){if(S.orig==null)return;setShift(WC.near(S.orig,+b.getAttribute('data-to')));}
    else if(b.hasAttribute('data-mode')){S.mode=b.getAttribute('data-mode');render();wTrack('chords_mode',{mode:S.mode});}
    else if(b.hasAttribute('data-acc')){S.acc=b.getAttribute('data-acc');render();}
    else if(b.hasAttribute('data-capo')){S.capo=+b.getAttribute('data-capo');S.mode='capo';render();wTrack('chords_capo',{capo:S.capo});}
    else if(b.hasAttribute('data-ex')){var ex=EX[b.getAttribute('data-ex')];S.src=ex.src;S.title=ex.title;S.auto=true;S.shift=0;S.capo=null;$('wSrc').value=S.src;$('wTitle').value=S.title;render();wTrack('chords_example',{ex:b.getAttribute('data-ex')});}
  });
  $('wDown').onclick=function(){setShift(S.shift-1);};$('wUp').onclick=function(){setShift(S.shift+1);};$('wReset').onclick=function(){setShift(0);};
  var tm;$('wSrc').addEventListener('input',function(){var v=this.value;clearTimeout(tm);tm=setTimeout(function(){S.src=v;render();},150);});
  // 가사는 남기지 않는다: 칸을 떠나면 코드 줄만 남긴 글로 바꾼다
  $('wSrc').addEventListener('blur',function(){if(!P.n)return;var clean=WC.text(P.lines,0,S.orig==null?0:S.orig,'real','auto');if(P.dropped){var d=P.dropped;S.src=clean;this.value=clean;render();wToast('코드가 아닌 줄 '+d+'줄은 지우고 코드만 남겼어요');}});
  $('wClear').onclick=function(){S.src='';S.title='';S.shift=0;S.auto=true;$('wSrc').value='';$('wTitle').value='';render();};
  $('wOrig').onchange=function(){if(this.value===''){S.auto=true;}else{S.auto=false;S.orig=+this.value;}S.shift=0;render();};
  $('wTitle').addEventListener('input',function(){S.title=this.value.slice(0,40);render();});
  $('wFs').onchange=function(){S.fs=+this.value;render();};
  $('wHi').onchange=function(){S.hi=this.value;render();};
  $('wCopy').onclick=function(){if(!P.n)return;var k=curKey(),pick=null;WC.capos(k).forEach(function(c){if(S.capo==null?c.rec:c.capo===S.capo)pick=c;});
    var t=(S.title?S.title+' ':'')+'('+WC.keyName(k,S.acc)+')\n'+(S.mode==='capo'&&pick?('기타 카포 '+pick.capo+' + '+pick.shape+' 모양\n'+WC.text(P.lines,S.shift-pick.capo,pick.sp,'real','auto')):WC.text(P.lines,S.shift,k,S.mode==='num'?'num':'real',S.acc));
    wCopy(t,'코드를 복사했어요. 찬양팀 단톡에 붙여 넣으세요');wTrack('chords_copy',{});};
  $('wPrint').onclick=function(){wTrack('chords_print',{mode:S.mode});window.print();};
  $('wAdd').onclick=function(){if(!P.n){wToast('먼저 코드를 넣어 주세요');return;}
    var st={songs:[]};try{st=JSON.parse(localStorage.getItem(SETKEY))||st;}catch(e){}st.songs=st.songs||[];
    if(st.songs.length>=12){wToast('콘티에는 12곡까지 담을 수 있어요');return;}
    st.songs.push({t:S.title||'',ok:S.orig,k:curKey(),src:WC.text(P.lines,0,S.orig,'real','auto'),memo:''});
    try{localStorage.setItem(SETKEY,JSON.stringify(st));}catch(e){}
    wTrack('chords_to_setlist',{n:st.songs.length});$('wAdded').innerHTML='콘티에 담았어요 ('+st.songs.length+'곡). <a href="/worship/setlist/" data-ga="chords_open_setlist">콘티표 열기 ›</a>';};
  $('wSrc').value=S.src;$('wTitle').value=S.title;$('wFs').value=String(S.fs);$('wHi').value=S.hi||'';
  render();
})();
"""


def key_table():
    rows = []
    for k in range(12):
        d = diatonic(k)
        kn = "F#" if k == 6 else KEYS[k]
        rows.append(f"<tr><td>{kn} <small style='font-weight:500;color:#667'>({kr_key(kn)})</small></td>" + "".join(f"<td>{esc(x)}</td>" for x in d) + "</tr>")
    return ('<div class="w-scroll"><table class="w-tbl"><thead><tr><th>키</th><th>1</th><th>2m</th><th>3m</th><th>4</th><th>5</th><th>6m</th><th>7dim</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")


def capo_table():
    shapes = [("C", 0), ("G", 7), ("D", 2), ("A", 9), ("E", 4)]
    rows = []
    for c in range(0, 8):
        rows.append(f"<tr><td>{'카포 없음' if c == 0 else f'카포 {c}'}</td>" + "".join(f"<td>{note_name((p + c) % 12, (p + c) % 12)}</td>" for _, p in shapes) + "</tr>")
    return ('<div class="w-scroll"><table class="w-tbl"><thead><tr><th>카포</th>' + "".join(f"<th>{s} 모양</th>" for s, _ in shapes)
            + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")


def crumb(path, name):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "십자가로세로", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": SITE + path}]}


def app_ld(name, path, desc):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "url": SITE + path,
            "applicationCategory": "MusicApplication", "operatingSystem": "Web", "inLanguage": "ko",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}


REL = [("🗒️", "찬양 콘티표 만들기", "곡 순서·키·코드·전환 메모를 A4 한 장으로", P_SET),
       ("🕛", "송구영신예배 순서와 대본", "예배 순서 예시·낭독·고백문·스킷", "/newyear/"),
       ("🎭", "성탄 성극 대본", "발표회용 대본 19편, 대상·인원으로 찾기", "/christmas/"),
       ("🖨️", "교회 행사 전단지", "성탄·송구영신 초청장과 순서지", "/flyer/"),
       ("📖", "성경 본문 읽기", "주제 말씀을 개역한글로 찾기", "/bible/")]


def rel_html(skip):
    return '<div class="r-grid">' + "".join(
        f'<a class="r-card" href="{u}" data-ga="worship_related" data-ga-label="{u}"><i>{i}</i><b>{esc(t)}</b><span>{esc(s)}</span></a>'
        for i, t, s, u in REL if u != skip) + "</div>"


def page_chords():
    title = "찬양 코드 조옮김, 어떻게 하나요? 코드만 붙여 넣으면 키·카포를 바꿔 드려요 | 십자가로세로"
    desc = "찬양 코드를 붙여 넣고 바꿀 키를 누르면 모든 코드가 한 번에 바뀝니다. 기타 카포 위치, 숫자 코드(1·4·5), #·b 표기, 회중이 부르기 편한 높이까지. 가사는 저장하지 않는 무료 조옮김 도구."
    faq = [("찬양 코드 조옮김은 어떻게 하나요?", "코드 악보의 코드를 칸에 붙여 넣고, 바꿀 키 버튼을 누르면 모든 코드가 같은 간격만큼 한꺼번에 바뀝니다. 예를 들어 G키에서 A키로 바꾸면 반음 2개를 올리므로 G→A, D/F#→E/G#, Em7→F#m7이 됩니다. 반음 단위로 한 칸씩 올리고 내릴 수도 있습니다."),
           ("가사가 섞인 악보를 붙여 넣어도 되나요?", "됩니다. 코드가 아닌 줄은 자동으로 빼고 코드 줄과 구간 이름(전주·1절·후렴 등)만 보여 줍니다. 가사는 화면에 다시 보여 주지 않고 저장하지도 않습니다. 찬양 가사와 악보에는 저작권이 있으니 코드만 쓰는 것을 권합니다."),
           ("기타 카포는 몇 번에 끼우면 되나요?", "바꾼 키에 맞춰 G·C·D·A·E 같은 쉬운 모양으로 칠 수 있는 카포 위치를 보여 줍니다. 예를 들어 A키는 카포 2 + G 모양, Bb키는 카포 3 + G 모양이 편합니다. 카포 위치를 누르면 그 모양으로 잡을 코드로 바꿔 보여 줍니다."),
           ("숫자 코드(내쉬빌 넘버)는 무엇인가요?", "키의 으뜸화음을 1로 두고 코드를 숫자로 적는 방법입니다. G키의 G-C-D-Em은 1-4-5-6m입니다. 숫자로 적어 두면 예배 중에 인도자가 키를 바꿔도 반주자가 같은 악보로 따라갈 수 있습니다."),
           ("회중 찬양은 어떤 키가 좋나요?", "많은 찬양 인도 자료가 회중이 부르는 곡의 가장 높은 음을 높은 레(D5)~미(E5) 정도로 잡으라고 권합니다. 원키 최고음을 고르면 바꾼 키에서 가장 높은 음이 무엇인지 알려 드립니다. 장년이 많은 예배는 조금 낮게, 청년 예배는 조금 높아도 괜찮습니다."),
           ("#과 b 중 무엇으로 적어야 하나요?", "기본은 키에 맞춰 자동으로 적습니다. F·Bb·Eb·Ab·Db 키는 b으로, G·D·A·E·B 키는 #으로 적고, 키 밖의 코드도 쓰임새에 맞게 적습니다(예: C키의 Bb, D키의 F#m). 팀에서 정한 방식이 있으면 # 또는 b로 고정할 수 있습니다."),
           ("입력한 코드는 어디에 저장되나요?", "이 브라우저에만 저장되고 서버로 보내지 않습니다. 사이트에는 곡별 코드 모음이나 공유 링크가 없습니다.")]
    ld = br.jsonld(app_ld("찬양 코드 조옮김", P_CHORDS, desc), br.faq_ld(faq), crumb(P_CHORDS, "찬양 코드 조옮김"))
    h = br.page_head(title, desc, P_CHORDS, ld, image=SITE + "/images/og/worksheet.png", extra_css=CSS)
    ex = {"silent": {"title": "고요한 밤 거룩한 밤", "src": EX_SILENT}, "practice": {"title": "연습용 코드 진행", "src": EX_PRACTICE}}
    body = f"""<main class="w-wrap">
<h1 class="noprint">🎹 찬양 코드 조옮김, 어떻게 하나요?</h1>
<div class="w-sum noprint"><b>결론부터:</b> 코드를 아래 칸에 붙여 넣고 <b>바꿀 키</b>를 누르면 모든 코드가 한 번에 바뀝니다. 기타는 <b>카포 위치</b>, 팀은 <b>숫자 코드(1·4·5)</b>로도 볼 수 있어요. 가사가 섞여 있어도 <b>코드 줄만</b> 뽑아 보여 주고, 가사는 저장하지 않습니다. 가입 없이 무료입니다.</div>
<div class="w-cols">
<div class="noprint">
<span class="w-lab">① 코드 붙여 넣기</span>
<div class="w-acts" style="margin:0 0 8px"><button class="w-mini" type="button" data-ex="silent" data-ga="chords_ex">예시: 고요한 밤 (1818)</button><button class="w-mini" type="button" data-ex="practice">예시: 연습용 진행</button><button class="w-mini" type="button" id="wClear">지우기</button></div>
<textarea class="w-ta" id="wSrc" rows="9" placeholder="예)&#10;[전주]&#10;G D/F# | Em7 C&#10;[후렴]&#10;C D Bm7 Em7&#10;&#10;가사는 넣지 않아도 돼요. 코드만 넣으세요." spellcheck="false" autocapitalize="off" autocomplete="off"></textarea>
<p class="w-note" id="wDrop" style="color:#7a4b00"></p>
<label class="w-lab" for="wTitle">곡 제목 (선택, 인쇄·콘티에 표시)</label><input class="w-in" id="wTitle" type="text" maxlength="40" placeholder="예: 3번째 곡, 또는 곡 제목" autocomplete="off">
<label class="w-lab" for="wOrig">② 원래 키</label><select class="w-sel" id="wOrig"></select>
<p class="w-ok" id="wDet"></p>
<span class="w-lab">③ 바꿀 키 <small style="font-weight:500;color:#889">(노란 줄 = 원키)</small></span>
<div class="w-keys" id="wTo" role="group" aria-label="바꿀 키"></div>
<div class="w-shift"><button class="w-mini" type="button" id="wDown">− 반음</button><button class="w-mini" type="button" id="wUp">+ 반음</button><button class="w-mini" type="button" id="wReset">원키로</button><span id="wShiftTxt"></span></div>
<span class="w-lab">④ 보기</span>
<div class="w-seg" role="group" aria-label="보기"><button type="button" data-mode="real">실제 코드</button><button type="button" data-mode="capo">기타 카포</button><button type="button" data-mode="num">숫자 코드</button></div>
<span class="w-lab">기타 카포 위치</span><div class="w-capo" id="wCapo"></div>
<span class="w-lab">#·b 표기</span>
<div class="w-seg" role="group" aria-label="샵 플랫"><button type="button" data-acc="auto">키에 맞게 (자동)</button><button type="button" data-acc="#"># 위주</button><button type="button" data-acc="b">b 위주</button></div>
<label class="w-lab" for="wFs">글자 크기</label><select class="w-sel" id="wFs"><option value="0.85">작게</option><option value="1">보통</option><option value="1.25">크게 (보면대용)</option><option value="1.5">아주 크게</option></select>
<label class="w-lab" for="wHi">이 키, 회중이 부르기 괜찮을까? (선택)</label><select class="w-sel" id="wHi"></select>
<p class="w-ok" id="wHiOut"></p>
</div>
<div class="w-side">
<div class="w-sheet"><div class="w-sh-h" id="wHead"></div><div class="w-out" id="wOut"></div></div>
<div class="w-acts noprint"><button class="w-btn main" type="button" id="wAdd" data-ga="chords_add_click">🗒️ 콘티에 담기</button><button class="w-btn sub" type="button" id="wCopy">📋 코드 복사</button><button class="w-btn sub" type="button" id="wPrint">🖨️ 인쇄</button></div>
<p class="w-ok noprint" id="wAdded"></p>
<p class="w-note noprint">휴대폰을 보면대에 올려 둘 때는 글자 크기를 ‘크게’로 바꾸세요. 인쇄하면 이 코드 칸만 A4에 나옵니다.</p>
</div>
</div>
<div class="noprint">
<h2>성탄·송구영신 찬양, 키를 미리 맞춰 두세요</h2>
<p class="w-p">12월 말에는 성탄 축하예배, 칸타타, 송구영신예배가 이어져 찬양팀이 연습할 곡이 많습니다. 반주자가 바뀌거나 인도자가 바뀌면 키를 다시 정하는 일이 생기는데, 코드를 한 번 붙여 넣어 두면 키를 누를 때마다 바로 다시 적어 줍니다. 곡 순서와 넘어가는 코드는 <a href="{P_SET}">찬양 콘티표</a>에서 한 장으로 정리하고, 예배 순서와 낭독·고백문은 <a href="/newyear/">송구영신 예배 자료</a>를 함께 쓰세요.</p>
<h2>키별 기본 코드표 (다이아토닉 코드)</h2>
<p class="w-p">한 키에서 가장 많이 쓰는 코드 일곱 개입니다. 찬양 대부분이 이 안에서 움직이기 때문에, 숫자 코드로 적어 두면 어느 키로 바꿔도 같은 자리의 코드를 이 표에서 찾으면 됩니다. 예: 숫자 1-5-6m-4는 G키에서 G-D-Em-C, A키에서 A-E-F#m-D입니다.</p>
{key_table()}
<h2>기타 카포 표: 카포를 끼우면 실제로 무슨 키가 되나요?</h2>
<p class="w-p">왼쪽은 카포 위치, 위쪽은 손으로 잡는 코드 모양입니다. 칸에 적힌 것이 실제로 나는 소리의 키입니다. 예를 들어 카포 2에 G 모양으로 치면 A키, 카포 3에 G 모양이면 Bb키입니다.</p>
{capo_table()}
<h2>저작권, 괜찮나요?</h2>
<p class="w-p">찬양의 가사와 멜로디·악보에는 저작권이 있습니다. 이 도구는 곡이나 가사를 싣지 않고, 사용자가 넣은 코드의 키만 브라우저 안에서 바꿉니다. 곡별 코드 모음이나 공유 링크를 만들지 않고, 가사 줄은 자동으로 빼고 저장하지 않습니다. 예시의 ‘고요한 밤 거룩한 밤’은 1818년에 만들어져 저작권이 끝난 곡이며, 간단한 반주 코드만 적었습니다. 교회에서 쓰는 악보를 나눠 줄 때는 원래 악보의 이용 조건을 따라 주세요.</p>
<h2>함께 쓰기 좋은 자료</h2>
{rel_html(P_CHORDS)}
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">입력한 코드는 이 브라우저에만 저장되고 서버로 보내지 않습니다. 이 페이지는 법률 자문이 아닙니다.</p>
</div>
</main>
<div class="w-toast" id="wToast" role="status"></div>
<script>window.WCEX={json.dumps(ex, ensure_ascii=False)};</script>"""
    return "\n".join([h, body, br.tail(CORE_JS + JS_CHORDS)])


# ---------- 콘티표 페이지 ----------
TEMPLATES = {
    "newyear": {"name": "송구영신예배", "verse": "이사야 43:19", "songs": [
        ("감사 찬양", "밝은 곡으로 시작. 한 해 동안 받은 은혜를 떠올리며 회중 모두 일어나서"),
        ("고백 찬양", "말씀 전에 차분하게. 간주에서 대표 기도로 이어 가기"),
        ("결단·새해 소망", "말씀 뒤 기도와 함께. 후렴을 반복하며 자정 카운트다운 준비"),
        ("축복·파송 찬양", "새해 인사 뒤 가족끼리 축복하며. 마지막 후렴은 한 키 올려도 좋아요")]},
    "xmas": {"name": "성탄 축하예배", "verse": "누가복음 2:11", "songs": [
        ("경배 (옛 성탄 찬송)", "회중이 다 아는 성탄 찬송으로 시작"),
        ("기쁨의 찬양", "어린이 발표 순서 전후로. 빠르고 밝게"),
        ("고백 찬양", "말씀 전에 조용히. 촛불 순서가 있으면 이때"),
        ("파송 찬양", "축도 전에. 이웃 초청 손님도 따라 부르기 쉬운 곡")]},
    "sunday": {"name": "주일 예배 찬양", "verse": "", "songs": [
        ("여는 찬양", "빠른 곡, 밝은 키"), ("두 번째 찬양", "같은 키나 가까운 키로 이어 가기"),
        ("고백 찬양", "느린 곡, 기도로 이어 가기"), ("마무리 찬양", "후렴 반복 뒤 기도")]},
}

JS_SET = r"""
(function(){
  var KEY='crs_setlist_v1',T=window.WSTPL;
  function $(id){return document.getElementById(id);}
  var pass=false;try{pass=!!(typeof checkAuthStatus==='function'&&checkAuthStatus());}catch(e){}
  var S={name:'',date:'',leader:'',verse:'',church:'',songs:[],acc:'auto',num:false,fs:1,logo:'',brand:true};
  try{var o=JSON.parse(localStorage.getItem(KEY));if(o)for(var x in o)S[x]=o[x];}catch(e){}
  try{if(!S.church)S.church=localStorage.getItem('crs_church')||'';}catch(e){}
  if(!S.songs)S.songs=[];
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){try{var c=JSON.parse(JSON.stringify(S));c.logo='';localStorage.setItem(KEY,JSON.stringify(c));}catch(e2){}}}
  var keyOpts=function(sel,none){return '<option value="">'+none+'</option>'+WC.KEYS.map(function(k,i){var n=i===6?'F#':k;return '<option value="'+i+'"'+(sel===i?' selected':'')+'>'+n+'</option>';}).join('');};
  function E(t){return WC.esc(t);}
  function eff(s){return s.k!=null?s.k:(s.ok!=null?s.ok:null);}
  function list(){
    $('sList').innerHTML=S.songs.length?S.songs.map(function(s,i){
      var tr=i<S.songs.length-1?WC.bridge(eff(s),eff(S.songs[i+1]),S.acc):'';
      return '<div class="s-song" data-i="'+i+'"><div class="s-top"><span class="s-num">'+(i+1)+'</span><input class="w-in" data-f="t" value="'+E(s.t)+'" maxlength="40" placeholder="곡 제목 (가사는 적지 마세요)"></div>'+
        '<div class="s-row"><div><label>원래 키</label><select class="w-sel" data-f="ok">'+keyOpts(s.ok,'모름')+'</select></div><div><label>연주할 키</label><select class="w-sel" data-f="k">'+keyOpts(s.k,'원래 키 그대로')+'</select></div></div>'+
        '<label class="w-lab" style="font-size:12.5px">코드 (선택, 원래 키로)</label><textarea class="w-ta" data-f="src" rows="3" placeholder="G D/F# Em7 C" spellcheck="false" autocapitalize="off">'+E(s.src||'')+'</textarea>'+
        '<label class="w-lab" style="font-size:12.5px">진행 메모</label><textarea class="w-in" data-f="memo" rows="2" placeholder="예: 후렴 2번 → 간주 4마디 → 기도">'+E(s.memo||'')+'</textarea>'+
        '<div class="s-tools"><button class="w-mini" type="button" data-act="up">▲ 위로</button><button class="w-mini" type="button" data-act="down">▼ 아래로</button><button class="w-mini" type="button" data-act="del">삭제</button></div></div>'+
        (tr?'<div class="s-trans">↪ '+E(tr)+'</div>':'');
    }).join(''):'<p class="w-empty">아직 곡이 없어요. 아래 ‘곡 추가’를 누르거나, 예배 틀을 골라 시작하세요. <a href="/worship/chords/">코드 조옮김</a>에서 ‘콘티에 담기’를 눌러도 여기로 들어와요.</p>';
  }
  function paper(){
    var logo=(pass&&S.logo)?'<img src="'+S.logo+'" alt="">':'';
    var meta=[];if(S.date)meta.push('📅 '+E(S.date));if(S.leader)meta.push('🎤 인도 '+E(S.leader));if(S.verse)meta.push('📖 '+E(S.verse));
    var h='<div class="s-ph"><div class="s-church">'+logo+'<span>'+E(S.church)+'</span></div><h3>'+E(S.name||'찬양 콘티')+'</h3><div class="s-meta">'+meta.map(function(m){return '<span>'+m+'</span>';}).join('')+'</div></div>';
    h+=S.songs.map(function(s,i){
      var ok=s.ok===''||s.ok==null?null:+s.ok,k=s.k===''||s.k==null?ok:+s.k,P=WC.parse(s.src||''),body='';
      if(P.n){var o=ok==null?WC.detect(P.lines):ok,kk=k==null?o:k,sh=WC.near(o,kk);body='<div class="w-out">'+WC.html(P.lines,sh,kk,S.num?'num':'real',S.acc)+'</div>';if(k==null)k=kk;if(ok==null)ok=o;}
      var keyTxt=k==null?'':'<span class="w-key">'+WC.keyName(k,S.acc)+'</span>';
      var sub=[];if(ok!=null&&k!=null&&ok!==k){var d=WC.near(ok,k);sub.push('원키 '+WC.keyName(ok,S.acc)+' → 반음 '+Math.abs(d)+'개 '+(d>0?'올림':'내림'));}
      if(k!=null){var c=WC.capos(k).filter(function(x){return x.rec;})[0];if(c&&c.capo)sub.push('기타 카포 '+c.capo+' + '+c.shape+' 모양');}
      var nx=S.songs[i+1],tr='';if(nx){var nk=nx.k===''||nx.k==null?(nx.ok===''||nx.ok==null?null:+nx.ok):+nx.k;var t=WC.bridge(k,nk,S.acc);if(t)tr='<div class="s-tr">↪ '+E(t)+'</div>';}
      return '<div class="s-item"><h4>'+(i+1)+'. '+keyTxt+E(s.t||'곡 제목')+(sub.length?' <small>'+E(sub.join(' · '))+'</small>':'')+'</h4>'+body+(s.memo?'<div class="s-memo">'+E(s.memo)+'</div>':'')+tr+'</div>';
    }).join('');
    h+='<div class="s-foot">crossero.com 십자가로세로에서 무료로 만들었어요</div>';
    var p=$('sPaper');p.innerHTML=h;p.style.setProperty('--fs',S.fs);p.classList.toggle('no-brand',pass&&!S.brand);
  }
  function all(){list();paper();save();head();}
  function head(){$('sName').value=S.name;$('sDate').value=S.date;$('sLeader').value=S.leader;$('sVerse').value=S.verse;$('sChurch').value=S.church;$('sNum').checked=!!S.num;$('sFs').value=String(S.fs);
    $('sBrand').checked=!S.brand;$('sBrand').disabled=!pass;$('sLogoBox').style.display=pass?'':'none';$('sLock').style.display=pass?'none':'';
    [].forEach.call(document.querySelectorAll('[data-acc]'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-acc')===S.acc?'true':'false');});}
  [['sName','name'],['sDate','date'],['sLeader','leader'],['sVerse','verse']].forEach(function(a){$(a[0]).addEventListener('input',function(){S[a[1]]=this.value.slice(0,50);paper();save();});});
  $('sChurch').addEventListener('input',function(){S.church=this.value.trim().slice(0,30);try{localStorage.setItem('crs_church',S.church);}catch(e){}paper();save();});
  $('sNum').onchange=function(){S.num=this.checked;paper();save();};
  $('sFs').onchange=function(){S.fs=+this.value;paper();save();};
  $('sBrand').onchange=function(){S.brand=!this.checked;paper();save();};
  function onEdit(e){var el=e.target,box=el.closest('.s-song');if(!box)return;var i=+box.getAttribute('data-i'),f=el.getAttribute('data-f');
    if(f==='ok'||f==='k'){S.songs[i][f]=el.value===''?null:+el.value;all();return;}
    if(e.type==='change')return;S.songs[i][f]=el.value;paper();save();}
  $('sList').addEventListener('input',onEdit);$('sList').addEventListener('change',function(e){if(e.target.tagName==='SELECT')onEdit(e);});
  $('sList').addEventListener('focusout',function(e){var el=e.target;if(el.getAttribute('data-f')!=='src')return;var box=el.closest('.s-song'),i=+box.getAttribute('data-i'),P=WC.parse(el.value);
    if(P.dropped&&P.n){var s=S.songs[i],o=s.ok==null?WC.detect(P.lines):s.ok;s.src=WC.text(P.lines,0,o,'real','auto');el.value=s.src;wToast('코드 줄만 남겼어요');}
    if(P.n&&S.songs[i].ok==null){S.songs[i].ok=WC.detect(P.lines);all();}else{paper();save();}});
  document.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
    var act=b.getAttribute('data-act');
    if(act){var i=+b.closest('.s-song').getAttribute('data-i'),a=S.songs;
      if(act==='del'){if(!confirmDel(i))return;a.splice(i,1);}else if(act==='up'&&i>0){a.splice(i-1,0,a.splice(i,1)[0]);}else if(act==='down'&&i<a.length-1){a.splice(i+1,0,a.splice(i,1)[0]);}
      all();return;}
    if(b.hasAttribute('data-acc')){S.acc=b.getAttribute('data-acc');all();}
    if(b.hasAttribute('data-tpl')){var t=T[b.getAttribute('data-tpl')];
      if(S.songs.length&&!window.confirm('지금 콘티를 이 틀로 바꿀까요? 적어 둔 곡이 지워져요.'))return;
      S.name=t.name;S.verse=t.verse;S.songs=t.songs.map(function(x){return {t:'',ok:null,k:null,src:'',memo:x[0]+': '+x[1]};});all();wTrack('setlist_template',{t:b.getAttribute('data-tpl')});}
  });
  function confirmDel(i){var s=S.songs[i];return !(s.t||s.src||s.memo)||window.confirm((s.t||(i+1)+'번째 곡')+'을(를) 지울까요?');}
  $('sAdd').onclick=function(){if(S.songs.length>=12){wToast('12곡까지 넣을 수 있어요');return;}S.songs.push({t:'',ok:null,k:null,src:'',memo:''});all();wTrack('setlist_add',{n:S.songs.length});var l=document.querySelectorAll('.s-song');if(l.length)l[l.length-1].querySelector('input').focus();};
  $('sPrint').onclick=function(){wTrack('setlist_print',{n:S.songs.length,pass:pass?1:0});window.print();};
  $('sCopy').onclick=function(){var lines=[(S.name||'찬양 콘티')+(S.date?' ('+S.date+')':'')];if(S.verse)lines.push('주제 말씀: '+S.verse);
    S.songs.forEach(function(s,i){var ok=s.ok==null?null:s.ok,k=s.k==null?ok:s.k,P=WC.parse(s.src||'');if(P.n){var o=ok==null?WC.detect(P.lines):ok,kk=k==null?o:k;ok=o;k=kk;}
      lines.push('');lines.push((i+1)+'. '+(s.t||'곡')+(k!=null?' ('+WC.keyName(k,S.acc)+')':''));
      if(P.n)lines.push(WC.text(P.lines,WC.near(ok,k),k,S.num?'num':'real',S.acc));if(s.memo)lines.push('- '+s.memo);});
    wCopy(lines.join('\n'),'콘티를 복사했어요. 찬양팀 단톡에 붙여 넣으세요');wTrack('setlist_copy',{n:S.songs.length});};
  $('sClear').onclick=function(){if(!window.confirm('콘티를 모두 지울까요?'))return;S.songs=[];S.name='';S.verse='';S.date='';S.leader='';all();};
  $('sLogo').onchange=function(){var f=this.files&&this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){var im=new Image();im.onload=function(){var c=document.createElement('canvas'),m=Math.min(1,300/Math.max(im.width,im.height));c.width=Math.round(im.width*m);c.height=Math.round(im.height*m);c.getContext('2d').drawImage(im,0,0,c.width,c.height);S.logo=c.toDataURL('image/png');paper();save();};im.src=r.result;};r.readAsDataURL(f);};
  $('sLogoDel').onclick=function(){S.logo='';$('sLogo').value='';paper();save();};
  all();
})();
"""


def page_setlist():
    title = "찬양 콘티 어떻게 짜나요? 곡 순서·키·코드를 A4 한 장으로, 찬양 콘티표 만들기 | 십자가로세로"
    desc = "찬양 콘티를 곡 순서, 연주할 키, 코드, 진행 메모로 한 장에 정리합니다. 곡과 곡 사이 넘어가는 코드와 기타 카포 위치를 자동으로 적어 주고, A4 인쇄·단톡 복사가 됩니다. 송구영신·성탄 예배 틀 포함, 무료."
    faq = [("찬양 콘티는 어떻게 짜나요?", "예배 흐름에 맞춰 여는 찬양(밝고 빠르게) → 고백 찬양(차분하게) → 결단·마무리 찬양 순서로 3~5곡을 고르고, 곡마다 연주할 키와 반복·간주 같은 진행 메모를 적습니다. 이 페이지의 송구영신·성탄·주일 예배 틀을 누르면 흐름이 미리 적혀 있어 곡 제목만 넣으면 됩니다."),
           ("곡과 곡 사이 키가 다르면 어떻게 넘어가나요?", "다음 곡 키의 5도 화음(예: A키로 갈 때 E 또는 E7)을 앞 곡 끝이나 간주에 한 마디 넣으면 자연스럽게 넘어갑니다. 다음 곡이 반음·온음 위라면 마지막 후렴 전에 5도 화음을 한두 박 넣고 올라갑니다. 콘티표에 곡을 넣으면 곡 사이에 이 전환 코드를 자동으로 적어 줍니다."),
           ("가사도 넣을 수 있나요?", "넣지 않습니다. 찬양 가사와 악보에는 저작권이 있어 이 콘티표는 곡 제목·키·코드·메모만 다룹니다. 코드 칸에 가사가 섞여 들어오면 코드 줄만 남깁니다."),
           ("찬양팀 단톡에 보낼 수 있나요?", "‘텍스트로 복사’를 누르면 예배 이름, 주제 말씀, 곡 순서와 키, 코드, 메모가 글로 복사되어 단톡에 그대로 붙여 넣을 수 있습니다. 인쇄하거나 PDF로 저장해 보내도 됩니다."),
           ("숫자 코드로 인쇄할 수 있나요?", "‘숫자 코드로 보기’를 켜면 1·4·5·6m 같은 숫자로 인쇄됩니다. 예배 중에 키를 바꿔도 같은 종이로 따라갈 수 있어 반주자가 여럿인 팀에 편합니다."),
           ("무료로 어디까지 되나요?", "곡 추가, 키·코드·전환 코드, 인쇄, 텍스트 복사, 교회 이름까지 모두 무료입니다. 콘티표에 교회 로고 넣기와 아래쪽 ‘십자가로세로’ 표시 숨기기는 이용권 기능입니다."),
           ("적은 내용은 어디에 저장되나요?", "이 브라우저에만 저장되고 서버로 보내지 않습니다. 다른 기기에서 쓰려면 텍스트로 복사해 옮겨 주세요.")]
    ld = br.jsonld(app_ld("찬양 콘티표 만들기", P_SET, desc), br.faq_ld(faq), crumb(P_SET, "찬양 콘티표 만들기"))
    h = br.page_head(title, desc, P_SET, ld, image=SITE + "/images/og/worksheet.png", extra_css=CSS)
    tpl = {k: {"name": v["name"], "verse": v["verse"], "songs": v["songs"]} for k, v in TEMPLATES.items()}
    body = f"""<main class="w-wrap">
<h1 class="noprint">🗒️ 찬양 콘티 어떻게 짜나요?</h1>
<div class="w-sum noprint"><b>결론부터:</b> 예배 흐름(여는 찬양 → 고백 → 결단·마무리)에 맞춰 곡을 넣고 <b>연주할 키</b>만 고르면, 곡마다 코드와 <b>기타 카포 위치</b>, 곡 사이 <b>넘어가는 코드</b>까지 적힌 콘티표가 A4 한 장으로 나옵니다. 가사는 넣지 않고, 단톡용 <b>텍스트 복사</b>도 됩니다.</div>
<div class="w-cols">
<div class="noprint">
<span class="w-lab">예배 틀로 시작하기</span>
<div class="w-seg"><button type="button" data-tpl="newyear">🕛 송구영신</button><button type="button" data-tpl="xmas">🎄 성탄 축하</button><button type="button" data-tpl="sunday">⛪ 주일 예배</button></div>
<label class="w-lab" for="sName">예배 이름</label><input class="w-in" id="sName" type="text" placeholder="예: 송구영신예배, 청년부 주일 예배" autocomplete="off">
<div class="s-row"><div><label class="w-lab" for="sDate" style="margin-top:6px">날짜</label><input class="w-in" id="sDate" type="text" placeholder="예: 12월 31일 밤 11시" autocomplete="off"></div>
<div><label class="w-lab" for="sLeader" style="margin-top:6px">인도자</label><input class="w-in" id="sLeader" type="text" placeholder="예: 김OO" autocomplete="off"></div></div>
<label class="w-lab" for="sVerse">주제 말씀 (선택)</label><input class="w-in" id="sVerse" type="text" placeholder="예: 이사야 43:19" autocomplete="off">
<label class="w-lab" for="sChurch">교회·팀 이름</label><input class="w-in" id="sChurch" type="text" maxlength="30" placeholder="예: 은혜교회 찬양팀" autocomplete="off">
<span class="w-lab">곡 순서</span>
<div id="sList"></div>
<button class="w-btn sub" type="button" id="sAdd" style="width:100%">＋ 곡 추가</button>
<p class="w-note">코드는 원래 키로 넣고 ‘연주할 키’만 고르면 바뀐 키로 인쇄돼요. 코드를 키별로 미리 보고 싶으면 <a href="{P_CHORDS}">코드 조옮김</a>에서 ‘콘티에 담기’를 누르세요.</p>
<span class="w-lab">보기·인쇄</span>
<div class="w-seg" role="group" aria-label="샵 플랫"><button type="button" data-acc="auto">#·b 자동</button><button type="button" data-acc="#"># 위주</button><button type="button" data-acc="b">b 위주</button></div>
<div class="fl-chk" style="margin:10px 0;font-size:14.5px;display:flex;flex-direction:column;gap:8px">
<label><input type="checkbox" id="sNum"> 숫자 코드(1·4·5)로 보기</label>
<label><input type="checkbox" id="sBrand"> 아래쪽 ‘십자가로세로’ 표시 숨기기 (이용권)</label></div>
<label class="w-lab" for="sFs">글자 크기</label><select class="w-sel" id="sFs"><option value="0.9">작게 (곡이 많을 때)</option><option value="1">보통</option><option value="1.2">크게</option></select>
<div id="sLogoBox" style="display:none"><label class="w-lab" for="sLogo">교회 로고 (이용권)</label><input type="file" id="sLogo" accept="image/*"> <button class="w-mini" type="button" id="sLogoDel">로고 빼기</button></div>
<div class="w-warn" id="sLock">🔒 <b>교회 로고 넣기</b>와 <b>아래쪽 표시 숨기기</b>는 <a href="/support.html#pass">이용권</a> 기능이에요. 나머지는 모두 무료예요. 성탄부터 설까지 쓰는 <a href="/church-pack/" data-ga="church_pack_link" data-ga-label="setlist">교회 절기팩(5,000원)</a>에도 들어 있어요.</div>
</div>
<div class="w-side">
<div class="s-paper" id="sPaper"></div>
<div class="w-acts noprint"><button class="w-btn main" type="button" id="sPrint" data-ga="setlist_print_click">🖨️ 인쇄 · PDF</button><button class="w-btn sub" type="button" id="sCopy">📋 텍스트로 복사</button><button class="w-btn sub" type="button" id="sClear">모두 지우기</button></div>
<p class="w-note noprint">인쇄 창에서 배율 100%로 두세요. 곡이 많으면 글자 크기를 ‘작게’로 바꾸면 한 장에 들어가요.</p>
</div>
</div>
<div class="noprint">
<h2>송구영신·성탄 예배 콘티, 이렇게 짜 보세요</h2>
<p class="w-p"><b>송구영신예배</b>는 감사로 시작해 말씀 뒤 결단과 새해 소망, 자정 뒤 축복으로 끝나는 흐름이 많습니다. 자정 전후로 순서가 길어지니 후렴 반복 횟수와 간주 길이를 메모에 적어 두면 반주자와 인도자가 맞추기 쉽습니다. <b>성탄 축하예배</b>는 회중 모두가 아는 옛 성탄 찬송으로 시작하고, 어린이 발표 사이사이에 밝은 곡을 두고, 초청 손님이 따라 부르기 쉬운 곡으로 마무리하면 좋습니다. 위의 ‘예배 틀로 시작하기’ 버튼을 누르면 이 흐름이 메모로 들어갑니다.</p>
<p class="w-p">마지막 후렴에서 한 키 올리고 싶으면 그 곡의 메모에 ‘마지막 후렴 반음 올림’이라고 적고, 다음 곡의 연주할 키를 올린 키로 맞추세요. 곡 사이 전환 코드가 바뀐 키에 맞춰 다시 적힙니다.</p>
<h2>함께 쓰기 좋은 자료</h2>
{rel_html(P_SET)}
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">적은 내용과 로고는 이 브라우저에만 저장되고 서버로 전송되지 않습니다. 찬양 가사·악보는 저작권이 있어 싣지 않습니다.</p>
</div>
</main>
<div class="w-toast" id="wToast" role="status"></div>
<script>window.WSTPL={json.dumps(tpl, ensure_ascii=False)};</script>"""
    return "\n".join([h, body, br.tail(CORE_JS + JS_SET)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- WORSHIP-START -->.*?<!-- WORSHIP-END -->", "", s, flags=re.S)
    urls = "".join(f"\n  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>" for u in (P_CHORDS, P_SET))
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", f"\n  <!-- WORSHIP-START -->{urls}\n  <!-- WORSHIP-END -->\n</urlset>"))


def main():
    for path, fn in ((P_CHORDS, page_chords), (P_SET, page_setlist)):
        d = os.path.join(ROOT, path.strip("/"))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(fn())
    update_sitemap()
    print("찬양팀 도구 2쪽 생성:", P_CHORDS, P_SET)


if __name__ == "__main__":
    main()
