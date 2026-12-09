# -*- coding: utf-8 -*-
"""성경 본문 읽기 (/bible/). 실행: python3 build_bible.py
책·장을 고르면 개역한글 본문을 보여 주고, 앞뒤 장 이동·글자 크기·절 선택(말씀카드/암송/필사 연결)을 제공한다.
본문은 data/bible/<번호>.json(build_transcribe.py가 생성)을 장별로 불러온다."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import reading_data as rd

B_CSS = """
.bb-wrap{max-width:760px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.bb-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.bb-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.bb-ctl{display:grid;grid-template-columns:2fr 1fr;gap:10px;margin:12px 0}
.bb-ctl select{width:100%;box-sizing:border-box;min-height:46px;border:1px solid #bcd3f0;border-radius:10px;padding:0 10px;font-size:16px;font-family:inherit;background:#fff}
.bb-nav{display:flex;gap:8px;align-items:center;margin:8px 0}
.bb-nav .r-btn{flex:1;margin:0;text-align:center}.bb-nav .sz{flex:0 0 auto}
.bb-card{background:#fff;border:1px solid #dbe6f3;border-radius:16px;padding:18px 18px 8px;margin:10px 0;box-shadow:0 4px 16px rgba(11,61,115,.07)}
.bb-title{font-size:20px;font-weight:800;color:#0b3d73;margin:0 0 12px}
.bb-v{display:block;line-height:2;font-size:var(--bbs,19px);margin:0 0 6px;padding:2px 6px;border-radius:8px;cursor:pointer;word-break:keep-all}
.bb-v sup{font-size:.62em;color:#0073e6;font-weight:800;margin-right:5px;user-select:none}
.bb-v.sel{background:#fff4c2}.bb-v.rng{background:#fff4c2}
.bb-act{position:sticky;bottom:10px;display:none;gap:8px;flex-wrap:wrap;background:#0b3d73;color:#fff;border-radius:14px;padding:10px 12px;margin:10px 0;align-items:center;box-shadow:0 6px 20px rgba(0,0,0,.25)}
.bb-act b{font-size:14.5px;flex:1 1 100%}.bb-act a{flex:1 1 auto;text-align:center;background:#fff;color:#0b3d73;border-radius:10px;padding:10px 8px;font-size:14.5px;font-weight:700;text-decoration:none}
.bb-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
"""

JS_B = r"""
(function(){
  var BK=window.BB.books,cache={},cur={b:42,c:3},sel=[],SZ=19;
  function $(id){return document.getElementById(id);}
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  try{var z=+localStorage.getItem('crs_bb_sz');if(z>=15&&z<=30)SZ=z;}catch(e){}
  function setSz(n){SZ=Math.max(15,Math.min(30,n));document.documentElement.style.setProperty('--bbs',SZ+'px');try{localStorage.setItem('crs_bb_sz',SZ);}catch(e){}}
  function unit(b){return BK[b][0]==='시편'?'편':'장';}
  function load(b){if(cache[b])return Promise.resolve(cache[b]);return fetch('/data/bible/'+(b+1)+'.json').then(function(r){return r.json();}).then(function(d){cache[b]=d;return d;});}
  var bs=$('bbBook'),cs=$('bbCh');
  bs.innerHTML=BK.map(function(b,i){return '<option value="'+i+'">'+b[0]+'</option>';}).join('');
  function fillCh(){var b=+bs.value,n=BK[b][1],h='',i;for(i=1;i<=n;i++)h+='<option value="'+i+'">'+i+unit(b)+'</option>';cs.innerHTML=h;}
  function ref(){var s=sel.slice().sort(function(a,b){return a-b;});return s.length?(s[0]===s[s.length-1]?s[0]:s[0]+'-'+s[s.length-1]):'';}
  function paintSel(){
    var s=sel.slice().sort(function(a,b){return a-b;}),lo=s[0],hi=s[s.length-1];
    [].forEach.call(document.querySelectorAll('.bb-v'),function(el){var n=+el.getAttribute('data-n');el.classList.toggle('sel',s.length>0&&n>=lo&&n<=hi);});
    var box=$('bbAct');if(!s.length){box.style.display='none';return;}
    var nm=BK[cur.b][0],cap=nm+' '+cur.c+(unit(cur.b)==='편'?'편 ':'장 ')+(lo===hi?lo:lo+'–'+hi)+'절';
    var q='b='+encodeURIComponent(nm)+'&c='+cur.c+'&vf='+lo+'&vt='+hi;
    box.style.display='flex';
    box.innerHTML='<b>'+esc(cap)+' 선택됨</b><a href="/verse/?v='+encodeURIComponent(nm+' '+cur.c+':'+lo)+'" data-ga="bible_to_verse">🎨 말씀카드</a><a href="/memorize/?'+q+'" data-ga="bible_to_memorize">🧠 외우기</a><a href="/transcribe/?'+q+'" data-ga="bible_to_transcribe">✍️ 필사</a><a href="#" id="bbClr">선택 해제</a>';
    $('bbClr').onclick=function(e){e.preventDefault();sel=[];paintSel();};
  }
  function show(b,c,vf,vt){
    cur={b:b,c:c};sel=[];
    load(b).then(function(d){
      var vs=d[c-1];if(!vs){$('bbBody').innerHTML='<p class="bb-note">그 장이 없어요.</p>';return;}
      bs.value=b;fillCh();cs.value=c;
      $('bbTitle').textContent=BK[b][0]+' '+c+unit(b)+' · 개역한글';
      $('bbBody').innerHTML=vs.map(function(v){return '<span class="bb-v" data-n="'+v[0]+'" id="v'+v[0]+'"><sup>'+v[0]+'</sup>'+esc(v[1])+'</span>';}).join('');
      if(vf){for(var i=vf;i<=(vt||vf);i++)sel.push(i);paintSel();var el=$('v'+vf);if(el)setTimeout(function(){el.scrollIntoView({block:'center'});},60);}else{paintSel();}
      var last=BK[b][1];
      $('bbPrev').style.visibility=(b>0||c>1)?'visible':'hidden';$('bbNext').style.visibility=(b<BK.length-1||c<last)?'visible':'hidden';
      $('bbTr').href='/transcribe/?b='+encodeURIComponent(BK[b][0])+'&c='+c;$('bbCk').href='/reading/check/';
      document.title=BK[b][0]+' '+c+unit(b)+' 본문 읽기 - 개역한글 | 십자가로세로';
      try{history.replaceState(null,'','?b='+encodeURIComponent(BK[b][0])+'&c='+c+(vf?'&vf='+vf+(vt&&vt!==vf?'&vt='+vt:''):''));}catch(e){}
      try{if(window.crsTrack)window.crsTrack('bible_view',{b:BK[b][0],c:c});}catch(e){}
    });
  }
  function step(dir){var b=cur.b,c=cur.c+dir;if(c<1){if(b===0)return;b--;c=BK[b][1];}else if(c>BK[b][1]){if(b===BK.length-1)return;b++;c=1;}show(b,c);window.scrollTo({top:$('bbTitle').offsetTop-90,behavior:'smooth'});}
  $('bbPrev').onclick=function(){step(-1);};$('bbNext').onclick=function(){step(1);};
  $('bbNext2').onclick=function(){step(1);};
  bs.onchange=function(){fillCh();show(+bs.value,1);};cs.onchange=function(){show(+bs.value,+cs.value);};
  $('bbBig').onclick=function(){setSz(SZ+2);};$('bbSmall').onclick=function(){setSz(SZ-2);};
  $('bbBody').addEventListener('click',function(e){
    var el=e.target.closest?e.target.closest('.bb-v'):null;if(!el)return;var n=+el.getAttribute('data-n');
    if(sel.length===1&&sel[0]!==n){var a=Math.min(sel[0],n),z=Math.max(sel[0],n);sel=[];for(var i=a;i<=z&&i<=a+5;i++)sel.push(i);}
    else if(sel.length===1&&sel[0]===n){sel=[];}else{sel=[n];}
    paintSel();
  });
  setSz(SZ);
  var q=new URLSearchParams(location.search),bi=-1;
  if(q.get('b')){BK.forEach(function(b,i){if(b[0]===q.get('b'))bi=i;});}
  if(bi>=0){show(bi,Math.max(1,Math.min(BK[bi][1],+q.get('c')||1)),+q.get('vf')||0,+q.get('vt')||0);}
  else{var st=null;try{st=JSON.parse(localStorage.getItem('crs_bb_last'));}catch(e){}show(st?st.b:42,st?st.c:3);}
  window.addEventListener('pagehide',function(){try{localStorage.setItem('crs_bb_last',JSON.stringify(cur));}catch(e){}});
})();
"""


def page():
    path = "/bible/"
    title = "성경 본문 읽기 - 개역한글 66권 장별 무료 | 십자가로세로"
    desc = "성경 66권을 장별로 읽는 개역한글 본문 보기. 앞뒤 장 이동, 글자 크기 조절, 구절을 눌러 말씀카드·암송·필사로 바로 이어갑니다. 가입 없이 무료입니다."
    faq = [("어떤 번역본인가요?", "개역한글입니다. 저작재산권이 소멸된 번역본이라 자유롭게 읽고 나눌 수 있습니다. 교회에서 쓰는 번역본과 표현이 다를 수 있습니다."),
           ("구절을 선택하면 무엇을 할 수 있나요?", "절 번호가 있는 문장을 누르면 노란색으로 표시됩니다. 다른 절을 한 번 더 누르면 그 사이(최대 6절)가 선택되고, 말씀카드 만들기, 암송하기, 필사 용지로 바로 이어갈 수 있습니다."),
           ("글자 크기를 바꿀 수 있나요?", "‘가’ 버튼으로 글자를 키우거나 줄일 수 있고, 선택한 크기는 이 기기에 기억됩니다."),
           ("2027 통독표와는 어떻게 연결되나요?", "통독표와 통독 체크 화면에서 오늘 읽을 장을 정한 뒤 이 화면에서 본문을 읽고, 읽은 장은 통독 체크에서 표시하면 됩니다.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "성경 본문 읽기", "url": SITE + path, "applicationCategory": "ReferenceApplication",
                    "operatingSystem": "Web", "inLanguage": "ko", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, path, ld, image=SITE + "/images/og/bible.png", extra_css=B_CSS)
    books = [[b["name"], b["ch"]] for b in rd.BOOKS]
    import urllib.parse as up
    slug = {e["name"]: e["slug"] for e in bd.BOOKS}

    def lst(items):
        return "".join(
            f'<a href="/bible/?b={up.quote(b["name"])}&c=1" style="display:inline-block;margin:0 8px 8px 0;padding:6px 11px;border:1px solid #bcd3f0;border-radius:16px;color:#0b3d73;text-decoration:none;font-size:14.5px">{esc(b["name"])} <small style="color:#667">{b["ch"]}</small></a>'
            for b in items)
    ot, nt = rd.BOOKS[:39], rd.BOOKS[39:]
    books_html = ('<p style="margin:0 0 6px;font-weight:800;color:#0b3d73">구약 39권</p><div>' + lst(ot) + '</div>'
                  '<p style="margin:12px 0 6px;font-weight:800;color:#0b3d73">신약 27권</p><div>' + lst(nt) + '</div>'
                  '<p class="bb-note">숫자는 장 수입니다. 책의 배경과 요약은 <a href="/dictionary/">성경사전</a>에서 볼 수 있습니다.</p>')
    body = f"""<main class="bb-wrap">
<h1>📖 성경 본문 읽기</h1>
<p class="r-sub">66권을 <b>장별로</b> 읽어요. 절을 눌러 <b>말씀카드·암송·필사</b>로 바로 이어갈 수 있고, 가입 없이 무료입니다.</p>
<div class="bb-ctl"><select id="bbBook" aria-label="책"></select><select id="bbCh" aria-label="장"></select></div>
<div class="bb-nav"><button class="r-btn sub" type="button" id="bbPrev">◀ 이전 장</button><span class="sz"><button class="r-mini" type="button" id="bbSmall" aria-label="글자 작게">가−</button> <button class="r-mini" type="button" id="bbBig" aria-label="글자 크게">가+</button></span><button class="r-btn sub" type="button" id="bbNext">다음 장 ▶</button></div>
<div class="bb-card"><div class="bb-title" id="bbTitle"></div><div id="bbBody"></div></div>
<div class="bb-act" id="bbAct"></div>
<div class="bb-nav"><button class="r-btn main" type="button" id="bbNext2">다음 장 읽기 ▶</button></div>
<div class="bb-nav"><a class="r-btn sub" id="bbCk" href="/reading/check/">✅ 통독 체크하러 가기</a><a class="r-btn sub" id="bbTr" href="/transcribe/">✍️ 이 장 필사하기</a></div>
<p class="bb-note">절 번호 문장을 누르면 선택돼요. 다른 절을 한 번 더 누르면 그 사이가 선택됩니다.</p>
<h2>이 화면으로 할 수 있는 것</h2>
<p class="r-p">성경사전에서 본 본문을 바로 읽고, <a href="/reading/">2027 성경 통독</a>의 오늘 분량을 읽고 <a href="/reading/check/">체크</a>할 수 있습니다. 마음에 남은 구절은 <a href="/verse/">말씀카드</a>로 만들거나 <a href="/memorize/">암송 챌린지</a>로 외우고, <a href="/transcribe/">필사 용지</a>로 손으로 써 보세요.</p>
<h2>성경 읽는 방법</h2>
<p class="r-p">처음 읽는다면 <b>요한복음</b>이나 <b>마가복음</b>으로 시작해 보세요. 하루에 한 장씩, 소리 내어 천천히 읽고, 마음에 남는 절에 표시해 두면 오래 기억에 남습니다. 구약은 이야기가 이어지는 <b>창세기·출애굽기</b>부터, 시와 지혜가 필요할 때는 <b>시편·잠언</b>을 읽으면 좋습니다. 한 권을 끝까지 읽는 것이 어렵다면 성경사전에서 책의 요약과 배경을 먼저 읽고 본문으로 들어가면 흐름이 훨씬 잘 보입니다.</p>
<p class="r-p">읽은 뒤에는 세 가지를 해 보세요. ① 오늘 본문에서 가장 마음에 남은 한 절을 고르고 ② 그 절이 나에게 무엇을 말하는지 한 문장으로 적어 보고 ③ 필요하다면 <a href="/memorize/">암송</a>하거나 <a href="/verse/">말씀카드</a>로 만들어 가까운 사람과 나눕니다. 1년에 성경을 한 번 읽는 계획은 <a href="/reading/2027/">2027 통독표</a>를 참고하세요.</p>
<h2>66권 바로 가기</h2>
{books_html}
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">본문은 개역한글입니다. 읽은 위치는 이 기기의 브라우저에만 저장되고 서버로 전송되지 않습니다.</p>
</main>
<script>window.BB={json.dumps({"books": books}, ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, br.tail(JS_B)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- BIBLE-START -->.*?<!-- BIBLE-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- BIBLE-START -->\n  <url>\n    <loc>{SITE}/bible/</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n  <!-- BIBLE-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    d = os.path.join(ROOT, "bible")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("성경 읽기 페이지 생성")


if __name__ == "__main__":
    main()
