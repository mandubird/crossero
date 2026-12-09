# -*- coding: utf-8 -*-
"""성경 필사 용지 (/transcribe/). 실행: python3 build_transcribe.py
책별 개역한글 본문을 data/bible/<번호>.json 으로 만들고(필요한 책만 불러옴), 필사 용지를 A4로 인쇄한다.
무료: 한 장(章) 단위 / 이용권: 여러 장 연속 + 교회·모임 이름."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import reading_data as rd
from verse_lib import KO_BOOKS, load_text

T_CSS = """
.tr-wrap{max-width:900px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.tr-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.tr-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.tr-ctl{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:12px 0}
.tr-ctl label{display:block;font-size:13px;font-weight:700;color:#0b3d73;margin:0 0 4px}
.tr-ctl select,.tr-ctl input{width:100%;box-sizing:border-box;min-height:44px;border:1px solid #bcd3f0;border-radius:10px;padding:0 10px;font-size:16px;font-family:inherit;background:#fff}
.tr-ctl select:disabled,.tr-ctl input:disabled{background:#f1f4f8;color:#99a}
.tr-quick{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 12px}
.tr-quick button{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:18px;padding:8px 13px;font-size:14px;cursor:pointer;font-family:inherit;min-height:40px}
.tr-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
.tr-lock{background:#fffaf0;border:1px solid #f0e2bd;border-radius:12px;padding:10px 14px;font-size:14px;line-height:1.75;color:#6b4a00;margin:8px 0;display:none}
.tr-sheet{background:#fff;border:1px solid #cfd8e6;border-radius:6px;padding:7mm 9mm 12mm;box-shadow:0 4px 18px rgba(0,0,0,.08);margin:14px 0;font-family:"Noto Serif KR","Nanum Myeongjo","AppleMyungjo","Batang",serif}
.tr-sheet.sans{font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif}
.tr-h{display:flex;justify-content:space-between;align-items:flex-end;gap:10px;border-bottom:.5mm solid #0b3d73;padding-bottom:2mm;margin:0 0 3mm}
.tr-h h3{margin:0;font-size:18pt;color:#000}.tr-h small{display:block;font-size:9pt;color:#555}.tr-h .cname{font-weight:800;font-size:11pt}
.tr-h .who{font-size:10pt;white-space:nowrap}
.tr-v{break-inside:avoid;page-break-inside:avoid;margin:0 0 3mm}
.tr-v p{margin:0;font-size:var(--fs,13pt);line-height:var(--lh,9.5mm);word-break:keep-all}
.tr-v p b{font-size:.62em;color:#5b6f86;margin-right:1.2mm;vertical-align:.25em}
.tr-v .ln{height:calc(var(--lh,9.5mm)*var(--n,1));background-image:repeating-linear-gradient(to bottom,transparent 0,transparent calc(var(--lh,9.5mm) - .3mm),#b9c3d0 calc(var(--lh,9.5mm) - .3mm),#b9c3d0 var(--lh,9.5mm));-webkit-print-color-adjust:exact;print-color-adjust:exact}
.tr-sheet.trace .tr-v p{color:#b7bfca;background-image:repeating-linear-gradient(to bottom,transparent 0,transparent calc(var(--lh,9.5mm) - .3mm),#b9c3d0 calc(var(--lh,9.5mm) - .3mm),#b9c3d0 var(--lh,9.5mm));-webkit-print-color-adjust:exact;print-color-adjust:exact}
.tr-sheet.trace .tr-v p b{color:#9aa7b6}
.tr-foot{margin-top:4mm;font-size:8.5pt;color:#667;display:flex;justify-content:space-between;gap:8px}
.tr-empty{padding:30px;text-align:center;color:#778}
@media(max-width:700px){.tr-sheet{padding:14px 12px}}
@media print{
  @page{size:A4 portrait;margin:11mm 12mm 14mm}
  html,body{background:#fff!important}
  .tr-wrap{max-width:none;padding:0}
  .tr-sheet{border:0;box-shadow:none;border-radius:0;padding:0;margin:0}
  body:not(.has-pass) .cname{display:none!important}
  .tr-pfoot{display:block!important;position:fixed;left:0;right:0;bottom:-8mm;text-align:center;font-size:8pt;color:#777}
}
.tr-pfoot{display:none}
"""

JS_T = r"""
(function(){
  var BK=window.TR.books,KEY='crs_tr_v1',cache={},cur=null,mode='read',pass=false;
  try{pass=!!(typeof checkAuthStatus==='function'&&checkAuthStatus());}catch(e){}
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  var bs=$('trBook'),cs=$('trCh'),ce=$('trChEnd'),vf=$('trVf'),vt=$('trVt');
  bs.innerHTML=BK.map(function(b,i){return '<option value="'+i+'">'+b[0]+'</option>';}).join('');
  function fillCh(){var n=BK[+bs.value][1],h='',i;for(i=1;i<=n;i++)h+='<option value="'+i+'">'+i+(BK[+bs.value][0]==='시편'?'편':'장')+'</option>';cs.innerHTML=h;ce.innerHTML=h;}
  function load(b){
    if(cache[b])return Promise.resolve(cache[b]);
    return fetch('/data/bible/'+(b+1)+'.json').then(function(r){return r.json();}).then(function(d){cache[b]=d;return d;});
  }
  function render(){
    var b=+bs.value,c=+cs.value,c2=pass?Math.max(c,+ce.value):c;
    load(b).then(function(d){
      var out=[],ch,total=0,sel=[];
      for(ch=c;ch<=c2;ch++){
        var vs=d[ch-1]||[],a=1,z=9999;
        if(c===c2){a=Math.max(1,+vf.value||1);z=+vt.value||9999;}
        var list=vs.filter(function(v){return v[0]>=a&&v[0]<=z;});
        if(list.length)sel.push([ch,list]);
      }
      sel.forEach(function(s){total+=s[1].length;});
      var fs=$('trSize').value,sans=$('trFont').value==='sans';
      var lh={s:'8.5mm',m:'9.5mm',l:'11.5mm'}[fs],fsz={s:'11.5pt',m:'13pt',l:'16pt'}[fs];
      var html='',first=true,U=BK[b][0]==='시편'?'편':'장';
      sel.forEach(function(s,idx){
        var ch=s[0],list=s[1],title=BK[b][0]+' '+ch+U+(c===c2&&(vf.value||vt.value)?' '+(list[0][0])+(list.length>1?'–'+list[list.length-1][0]:'')+'절':'');
        var body=list.map(function(v){
          var n=Math.max(1,Math.ceil(v[1].length/(fs==='l'?24:fs==='s'?36:30)));
          return '<div class="tr-v"><p><b>'+v[0]+'</b>'+esc(v[1])+'</p>'+(mode==='read'?'<div class="ln" style="--n:'+n+'"></div>':'')+'</div>';
        }).join('');
        html+='<section class="tr-sheet '+(mode==='trace'?'trace ':'')+(sans?'sans':'')+'" style="--fs:'+fsz+';--lh:'+lh+(idx<sel.length-1?';break-after:page;page-break-after:always':'')+'">'+
          '<div class="tr-h"><div><span class="cname"></span><h3>'+title+'</h3><small>'+(mode==='trace'?'연한 글씨 위에 따라 쓰세요':'본문을 읽고 아래 줄에 옮겨 쓰세요')+' · 개역한글</small></div><div class="who">이름 ________ &nbsp; 날짜 ____월 ____일</div></div>'+body+
          '<div class="tr-foot"><span>'+BK[b][0]+' '+ch+U+'</span><span>crossero.com · 성경 필사 용지</span></div></section>';
      });
      $('trOut').innerHTML=html||'<div class="tr-empty">선택한 범위에 본문이 없어요. 절 범위를 확인해 주세요.</div>';
      var nm=$('cn')?$('cn').value.trim():'';[].forEach.call(document.querySelectorAll('.tr-sheet .cname'),function(e){e.textContent=nm;});
      $('trInfo').textContent=total?('총 '+total+'절 · 화면 아래 “인쇄하기”로 A4에 뽑아요'):'';
      cur={b:b,c:c,c2:c2};
      try{localStorage.setItem(KEY,JSON.stringify({b:b,c:c,m:mode,s:fs,f:$('trFont').value}));}catch(e){}
    });
  }
  function lock(){
    ce.disabled=!pass;$('trLock').style.display=pass?'none':'block';
    if(!pass)ce.value=cs.value;
    var multi=pass&&+ce.value>+cs.value;vf.disabled=vt.disabled=multi;
  }
  bs.onchange=function(){fillCh();vf.value='';vt.value='';lock();render();};
  cs.onchange=function(){if(!pass||+ce.value<+cs.value)ce.value=cs.value;vf.value='';vt.value='';lock();render();};
  ce.onchange=function(){lock();render();};
  [vf,vt].forEach(function(e){e.oninput=render;});
  $('trSize').onchange=$('trFont').onchange=render;
  document.querySelectorAll('[data-mode]').forEach(function(b){b.onclick=function(){mode=b.getAttribute('data-mode');document.querySelectorAll('[data-mode]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});render();track('transcribe_mode',{mode:mode});};});
  document.querySelectorAll('[data-q]').forEach(function(b){b.onclick=function(){var q=b.getAttribute('data-q').split(',');bs.value=q[0];fillCh();cs.value=q[1];ce.value=q[1];vf.value=q[2]||'';vt.value=q[3]||'';lock();render();track('transcribe_quick',{q:b.textContent});};});
  $('trPrint').onclick=function(){track('transcribe_print',{pass:pass?1:0,mode:mode,book:BK[+bs.value][0],multi:(cur&&cur.c2>cur.c)?1:0});window.print();};
  if($('cn'))$('cn').addEventListener('input',function(){var nm=this.value.trim();[].forEach.call(document.querySelectorAll('.tr-sheet .cname'),function(e){e.textContent=nm;});});
  if(pass)document.body.classList.add('has-pass');
  // 시작값: 주소(?b=시편&c=23) > 저장값 > 시편 23
  var q=new URLSearchParams(location.search),st=null;try{st=JSON.parse(localStorage.getItem(KEY));}catch(e){}
  var bi=-1;if(q.get('b')){BK.forEach(function(b,i){if(b[0]===q.get('b'))bi=i;});}
  bs.value=bi>=0?bi:(st&&st.b!=null?st.b:18);fillCh();cs.value=q.get('c')||(bi>=0?1:(st&&st.c)||23);if(!cs.value)cs.value=1;ce.value=cs.value;
  if(q.get('vf'))vf.value=q.get('vf');if(q.get('vt'))vt.value=q.get('vt');
  if(st&&bi<0){mode=st.m||'read';$('trSize').value=st.s||'m';$('trFont').value=st.f||'serif';}
  document.querySelectorAll('[data-mode]').forEach(function(x){x.setAttribute('aria-pressed',x.getAttribute('data-mode')===mode?'true':'false');});
  lock();render();
})();
"""

QUICK = [("시편 23편", "시편", 23, "", ""), ("사랑장 고린도전서 13장", "고린도전서", 13, "", ""), ("주기도문 마 6:9–13", "마태복음", 6, "9", "13"),
         ("팔복 마 5:1–12", "마태복음", 5, "1", "12"), ("요한복음 3장", "요한복음", 3, "", ""), ("시편 1편", "시편", 1, "", ""),
         ("시편 121편", "시편", 121, "", ""), ("빌립보서 4장", "빌립보서", 4, "", ""), ("이사야 53장", "이사야", 53, "", ""), ("로마서 8장", "로마서", 8, "", "")]


def write_data():
    t = load_text()
    d = os.path.join(ROOT, "data", "bible")
    os.makedirs(d, exist_ok=True)
    size = 0
    for b in rd.BOOKS:
        chs = []
        for c in range(1, b["ch"] + 1):
            chs.append([[v, t[(b["i"], c, v)]] for v in sorted(vv for (bb, cc, vv) in t if bb == b["i"] and cc == c)])
        s = json.dumps(chs, ensure_ascii=False, separators=(",", ":"))
        open(os.path.join(d, f"{b['i']}.json"), "w", encoding="utf-8").write(s)
        size += len(s.encode())
    return size


def page():
    path = "/transcribe/"
    title = "성경 필사 용지 무료 인쇄 - 개역한글 따라 쓰기·보고 쓰기 A4 | 십자가로세로"
    desc = "성경 필사를 위한 A4 용지를 무료로 만드세요. 책과 장을 고르면 개역한글 본문과 쓰기 줄이 들어간 필사 용지가 만들어집니다. 따라 쓰기·보고 쓰기, 글꼴·크기 선택."
    faq = [("필사 용지는 어떻게 만드나요?", "책과 장을 고르면 화면에 필사 용지가 바로 만들어집니다. “보고 쓰기”는 본문 아래에 쓰기 줄이 있고, “따라 쓰기”는 연한 글씨 위에 덧쓰는 방식입니다. “인쇄하기”를 눌러 A4로 뽑거나 PDF로 저장하세요."),
           ("어떤 번역본인가요?", "개역한글입니다. 저작재산권이 소멸된 번역본이라 필사 용지로 자유롭게 인쇄해 쓰실 수 있습니다. 다른 번역본은 지원하지 않습니다."),
           ("무료로 어디까지 되나요?", "한 번에 한 장(章)씩 무료로 인쇄할 수 있습니다. 여러 장을 이어서 한 번에 만들거나 교회·모임 이름을 넣는 것은 이용권 기능입니다."),
           ("서버에 기록이 남나요?", "아닙니다. 선택한 내용은 이 기기의 브라우저에만 저장되고, 서버로 보내지 않습니다."),
           ("글자 크기를 바꿀 수 있나요?", "작게·보통·크게 중에서 고를 수 있고, 명조체와 고딕체 중에서 글꼴을 고를 수 있습니다. 어르신용으로는 “크게”를 권합니다."),
           ("통독과 함께 쓸 수 있나요?", "2027 통독표의 읽을 범위와 같은 책·장을 골라 필사하면 됩니다. 통독 체크에서 읽은 장을 기록해 보세요.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "성경 필사 용지", "url": SITE + path, "applicationCategory": "LifestyleApplication", "operatingSystem": "Web",
                    "inLanguage": "ko", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, path, ld, image=SITE + "/images/og/transcribe.png", extra_css=T_CSS)
    books = [[b["name"], b["ch"]] for b in rd.BOOKS]
    quick = "".join(f'<button type="button" data-q="{[b["name"] for b in rd.BOOKS].index(bk)},{c},{vf},{vt}">{esc(lab)}</button>' for lab, bk, c, vf, vt in QUICK)
    body = f"""<main class="tr-wrap">
<h1 class="noprint">✍️ 성경 필사 용지</h1>
<p class="r-sub noprint">책과 장을 고르면 <b>개역한글 본문과 쓰기 줄이 들어간 A4 필사 용지</b>가 바로 만들어집니다. 새해 필사, 구역 모임, 어르신 필사에 무료로 쓰세요.</p>
<div class="noprint">{br.church_bar()}
<div class="tr-quick" role="group" aria-label="많이 쓰는 본문">{quick}</div>
<div class="tr-ctl"><div><label for="trBook">책</label><select id="trBook"></select></div><div><label for="trCh">장</label><select id="trCh"></select></div>
<div><label for="trChEnd">끝 장 (이용권)</label><select id="trChEnd"></select></div>
<div><label for="trVf">절 시작</label><input id="trVf" type="number" min="1" inputmode="numeric" placeholder="처음"></div><div><label for="trVt">절 끝</label><input id="trVt" type="number" min="1" inputmode="numeric" placeholder="끝까지"></div></div>
<div class="tr-ctl"><div><label>쓰기 방식</label><div style="display:flex;gap:6px"><button class="r-btn sub" type="button" data-mode="read" aria-pressed="true" style="margin:0;flex:1">보고 쓰기</button><button class="r-btn sub" type="button" data-mode="trace" aria-pressed="false" style="margin:0;flex:1">따라 쓰기</button></div></div>
<div><label for="trSize">글자 크기</label><select id="trSize"><option value="s">작게</option><option value="m" selected>보통</option><option value="l">크게</option></select></div>
<div><label for="trFont">글꼴</label><select id="trFont"><option value="serif">명조체</option><option value="sans">고딕체</option></select></div></div>
<div class="tr-lock" id="trLock">🔒 여러 장을 이어서 만들기는 <a href="/support.html#pass">이용권</a> 기능이에요. 지금은 한 장씩 무료로 만들 수 있어요.</div>
<p class="tr-note" id="trInfo"></p>
<button class="r-btn main" type="button" id="trPrint" data-ga="transcribe_print_click">🖨️ 인쇄하기 (A4)</button>
<p class="tr-note">인쇄 창에서 용지 A4, 배율 100%로 맞춰 주세요. PDF로 저장해도 됩니다. 쓰기 줄 배경이 보이려면 “배경 그래픽”을 켜 주세요.</p></div>
<div id="trOut"></div>
<div class="noprint">
<h2>필사 용지 쓰는 법</h2>
<p class="r-p"><b>보고 쓰기</b>는 본문을 한 절씩 읽고 바로 아래 줄에 옮겨 쓰는 방식이라 글씨 연습과 암송에 좋습니다. <b>따라 쓰기</b>는 연한 글씨 위에 덧쓰기 때문에 처음 필사하시는 분, 어르신, 아이들에게 편합니다. 한 장을 쓰는 데 보통 20~40분 걸립니다.</p>
<p class="r-p">새해에는 <a href="/reading/">2027 성경 통독</a>의 오늘 분량 가운데 마음에 남은 한 장을 골라 필사해 보세요. 읽고(통독), 쓰고(필사), 기억하는 순서로 이어지면 말씀이 오래 남습니다. 쓴 뒤에는 <a href="/verse/">말씀 뽑기</a>와 <a href="/cards/make/">말씀카드 만들기</a>로 마음에 남은 구절을 카드로 만들어 나눌 수도 있습니다.</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">본문은 개역한글입니다. 필사 용지는 개인·교회·모임 안에서 자유롭게 인쇄해 쓰실 수 있습니다. 선택한 내용은 서버로 전송되지 않습니다.</p>
</div>
</main>
<script>window.TR={json.dumps({"books": books}, ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, '<div class="tr-pfoot">십자가로세로 · crossero.com</div>', br.tail(br.JS_CHURCH + JS_T)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- TRANSCRIBE-START -->.*?<!-- TRANSCRIBE-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- TRANSCRIBE-START -->\n  <url>\n    <loc>{SITE}/transcribe/</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n  <!-- TRANSCRIBE-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    size = write_data()
    d = os.path.join(ROOT, "transcribe")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("필사 페이지 생성, 본문 데이터 %.1fMB" % (size / 1e6))


if __name__ == "__main__":
    main()
