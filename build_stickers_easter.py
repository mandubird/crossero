# -*- coding: utf-8 -*-
"""부활절 어린양 스티커팩(12종, 2,900원) 판매 페이지 /teachers/stickers/easter/.

잠금 방식(2026-12-12)
- 원본 PDF·PNG와 그림 코드는 이 공개 저장소에 없다. 비공개 mandu-plans tools/easter-pack/make_pack.py 가
  파일을 암호화해 teachers/stickers/easter/f/*.bin 과 keys.json 을 만든다.
- 선생님이 페이지에 코드(CRS-E1-XXXX-XXXX-XXXX)를 넣으면 브라우저가 pack.js 로 파일 키를 풀어 내려받는다.
  코드가 없거나 틀리면 키를 풀 수 없어서 .bin 을 받아도 열리지 않는다. 코드는 서버로 보내지 않는다.
- 이 파일은 페이지만 만든다(글자·가격은 easter_pack_data.py). 미리보기 그림은 '견본' 표시가 들어간 것만.
실행: python3 build_stickers_easter.py && python3 site_chrome.py"""
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import verse_lib as vl
import build_church_pack as CP          # 입금 계좌·신청서 주소는 이용권과 같은 것을 쓴다(새로 적지 않음)
import easter_pack_data as P

PATH = "/teachers/stickers/easter/"
OUT = os.path.join(ROOT, "teachers", "stickers", "easter")
IMG = "/images/stickers/easter"
PACK_NAME = "부활절 어린양 스티커팩"

CSS = """
.es-hero{display:grid;gap:14px}
.es-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px;margin:14px 0 22px}
.es{margin:0;padding:10px;border:1px solid #eadfd3;border-radius:14px;background:#fffdf8;text-align:center}
.es img{width:100%;max-width:130px;height:auto;border-radius:50%}.es b{display:block;font-size:15px;margin-top:4px}.es span{display:block;font-size:12.5px;color:#6b5a4e;margin-top:3px;line-height:1.4}
.es-box{border:2px solid #f1d58a;background:#fffaf0;border-radius:16px;padding:16px 18px;margin:16px 0}
.es-incl{margin:8px 0 0;font-size:14px;color:#5a3d00;background:#fff3c4;border-radius:10px;padding:8px 10px;word-break:keep-all}.es-incl a{color:#7a4a00;font-weight:700}
.es-price b{font-size:30px;color:#4a2a1f}.es-price small{display:block;font-size:14px;color:#6b5a4e}.es-price span{display:block;font-size:13.5px;color:#6b5a4e;margin-top:2px}
.es-steps{margin:12px 0 0;padding-left:20px;line-height:1.7}.es-steps li{margin:8px 0}.es-steps b{margin-right:6px}.es-steps span{display:block;font-size:14.5px;color:#4a3d34}
.es-code{border:2px solid #bcd3f0;background:#f6faff;border-radius:16px;padding:16px 18px;margin:16px 0}
.es-code input{width:100%;box-sizing:border-box;font-size:18px;padding:12px;border:1px solid #9fb7d6;border-radius:10px;letter-spacing:.5px;font-family:inherit}
.es-msg{min-height:22px;margin:8px 0 0;font-size:14.5px}.es-msg.bad{color:#c0392b}.es-msg.ok{color:#1f8a4c;font-weight:700}
.es-dl button{display:block;width:100%;text-align:left;margin:8px 0;padding:13px 14px;border:1px solid #bcd3f0;border-radius:12px;background:#fff;font:inherit;font-size:16px;cursor:pointer;min-height:48px}
.es-dl button:disabled{opacity:.6;cursor:wait}
.es-sheet img{width:100%;max-width:420px;height:auto;border:1px solid #eadfd3;border-radius:10px}
"""


def page():
    T = vl.load_text()
    v1 = T[(vl.KO_BOOKS.index("마태복음") + 1, 28, 6)]
    price = f"{P.PRICE:,}원"
    title = "부활절 어린양 스티커 12종 · 종려주일·고난주간·부활절 칭찬 스티커 (A4 인쇄) | 십자가로세로"
    desc = f"2027 부활절(3월 28일) 주일학교용 어린양 칭찬 스티커 12종. 40mm·22mm A4 스티커 용지 PDF와 투명 PNG. {price}, 코드로 바로 내려받기."
    faq = [
        ("어떻게 받나요?", f"계좌로 {price}을 입금하고 신청서를 쓰시면, 입금을 확인해 24시간 안에 이메일로 코드를 보내 드려요. 이 페이지의 ‘코드 넣기’ 칸에 코드를 넣으면 PDF와 PNG를 바로 내려받을 수 있어요."),
        ("어떤 코드가 필요하나요?", "CRS-E1-로 시작하는 부활절 스티커팩 전용 코드예요. 받은 이메일의 코드를 그대로 붙여 넣으면 돼요(대시·띄어쓰기는 있어도 없어도 돼요). 1일·7일·1개월·3개월 같은 이용권 코드로는 열리지 않아요."),
        ("교회 절기팩을 샀어요.", "교회 절기팩 5,900원에는 부활절 스티커팩이 포함되지 않아요. 스티커까지 함께 쓰려면 교사용 올인원 패키지 8,900원을 선택해 주세요. 올인원에는 성경 색칠북 32장도 들어 있고, 절기팩(CRS-S1-)·스티커팩(CRS-E1-)·색칠북(CRS-C1-) 코드를 각각 받아요."),
        ("한 번 받으면 다시 받을 수 있나요?", "네. 같은 코드로 몇 번이든 다시 받을 수 있어요. 이 기기에서는 코드를 기억해 두어서 다음에 오면 바로 열려요."),
        ("인쇄는 어떻게 하나요?", "A4 전지 스티커 라벨지에 ‘실제 크기(100%)’로 인쇄한 뒤 점선을 따라 오리세요. 22mm는 칭찬판·출석판 칸에 맞는 크기예요. 칭찬판은 무료 어린양 칭찬 스티커 페이지에서 받을 수 있어요."),
        ("다른 선생님과 같이 써도 되나요?", "구매하신 교회·부서 안에서 인쇄해 쓰시는 건 괜찮아요. 코드나 파일을 다른 사이트·단톡방에 올리는 건 하지 말아 주세요."),
    ]
    ld = br.jsonld(
        {"@context": "https://schema.org", "@type": "Product", "name": PACK_NAME + " 12종 (디지털 인쇄 파일)", "description": desc,
         "image": SITE + "/images/og/stickers-easter.png", "brand": {"@type": "Organization", "name": "십자가로세로"},
         "offers": {"@type": "Offer", "price": str(P.PRICE), "priceCurrency": "KRW", "url": SITE + PATH, "availability": "https://schema.org/InStock"}},
        br.faq_ld(faq),
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "교사 허브", "item": SITE + "/teachers/"},
            {"@type": "ListItem", "position": 2, "name": "어린양 칭찬 스티커", "item": SITE + "/teachers/stickers/"},
            {"@type": "ListItem", "position": 3, "name": "부활절 스티커팩", "item": SITE + PATH}]})
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/stickers-easter.png", extra_css=CSS)
    cards = "".join(
        f'<figure class="es"><img src="{IMG}/{slug}_mark.jpg" alt="{esc(label)} 부활절 어린양 스티커 견본" width="130" height="130" loading="lazy">'
        f'<figcaption><b>{esc(label)}</b><span>{esc(when)}</span></figcaption></figure>'
        for num, label, slug, bg, band, when in P.STICKERS)
    bank = (esc(CP.BANK) + " (" + esc(CP.BANK_NAME) + ")") if CP.BANK else "이용권 계좌 준비 중"
    buy = (f'<div class="es-box" id="buy"><div class="es-price"><small>{PACK_NAME} 12종</small><b>{price}</b>'
           '<span>40mm·22mm A4 PDF + 투명 PNG 24장 · 한 번 사면 계속 다시 받기 · 자동 결제 없음</span></div>'
           '<p class="es-incl">🐑 <a href="/church-pack/">교사용 올인원 패키지 8,900원</a>에는 교회 절기팩, 이 부활절 스티커팩, <a href="/teachers/coloring/">성경 색칠북 32장</a>이 함께 들어 있어요. 교회 절기팩 단독 상품은 5,900원이며 스티커팩은 별도예요.</p>'
           f'<ol class="es-steps"><li><b>입금</b><span>{bank} · {price}</span></li>'
           f'<li><b>신청서 쓰기</b><span>이용권 종류에서 <b>{PACK_NAME}</b>을 골라 주세요.</span>'
           f'<a class="r-btn main" href="{CP.FORM_URL}" target="_blank" rel="noopener" data-ga="easter_pack_buy" data-ga-label="form">🎫 신청서 쓰기 →</a></li>'
           '<li><b>코드 받기</b><span>입금하고 신청서를 쓰시면 <b>24시간 안</b>에 이메일로 코드(CRS-E1-…)를 보내 드려요. 아래 칸에 넣으면 바로 내려받아요.</span></li></ol></div>')
    dl = "".join(f'<button type="button" data-f="{b}" data-n="{esc(n)}" data-ga="easter_pack_download" data-ga-label="{b}">{esc(lbl)}</button>' for b, n, lbl in P.FILES)
    code = ('<div class="es-code" id="code"><h2 style="margin-top:0">코드 넣기</h2>'
            '<label for="esCode">이메일로 받은 코드</label>'
            '<input id="esCode" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="CRS-E1-XXXX-XXXX-XXXX">'
            '<div class="r-tools" style="margin-top:10px"><button type="button" class="r-btn main" id="esGo">🔓 열기</button></div>'
            '<p class="es-msg" id="esMsg" role="status"></p>'
            f'<div class="es-dl" id="esDl" hidden>{dl}<p class="r-note">A4 스티커 라벨지에 ‘실제 크기(100%)’로 인쇄하세요. <button type="button" id="esForget" style="border:0;background:none;color:#0b5cad;text-decoration:underline;font-size:13.5px;cursor:pointer;padding:0">이 기기에서 코드 지우기</button></p></div></div>')
    body = f"""<main class="r-wrap">
<p class="r-crumb"><a href="/teachers/">교사 허브</a> › <a href="/teachers/stickers/">어린양 칭찬 스티커</a> › 부활절</p>
<h1>부활절 어린양 스티커 12종</h1>
<p class="r-p">2027년 부활절은 <b>3월 28일</b>, 종려주일은 <b>3월 21일</b>이에요. 종려주일부터 고난주간, 부활절까지 두 주 동안 아이들에게 붙여 줄 수 있게 만들었어요. <a href="/teachers/stickers/">무료 어린양 칭찬 스티커</a>와 같은 캐릭터라 칭찬판에 섞어 붙여도 돼요. 스티커팩 단독 구매는 2,900원, 교회 절기팩과 함께 쓰는 올인원은 8,900원이에요.</p>
<div class="es-grid">{cards}</div>
{buy}
{code}
<h2>A4 스티커 용지 모양</h2>
<p class="es-sheet"><img src="{IMG}/sheet-40mm-mark.jpg" alt="부활절 어린양 스티커 40mm A4 용지 견본" width="420" height="594" loading="lazy"></p>
<p class="r-p">견본 그림에는 ‘견본’ 글자가 들어 있어요. 코드로 받는 PDF에는 없어요.</p>
<h2>말씀</h2>
<p class="r-p">“{esc(v1)}” (마태복음 28:6)</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">어린양 그림은 십자가로세로가 직접 그렸어요. 말씀은 개역한글과 글자 그대로 맞췄어요.</p>
</main>
<script src="/teachers/stickers/easter/pack.js"></script>"""
    return "\n".join([h, body, br.tail(JS)])


JS = r"""
(function(){
  var K='crs_easter_code', key=null, keys=null;
  var inp=document.getElementById('esCode'), msg=document.getElementById('esMsg'), dl=document.getElementById('esDl'), go=document.getElementById('esGo');
  function say(t,c){msg.textContent=t;msg.className='es-msg'+(c?' '+c:'');}
  async function tryCode(c, quiet){
    if(!window.crypto||!crypto.subtle){say('이 브라우저에서는 열 수 없어요. 크롬·사파리 최신 버전으로 열어 주세요.','bad');return;}
    if(!EasterPack.norm(c)){ if(!quiet) say(!c.trim()?'코드를 넣어 주세요.':(/^\s*CRS-?S1/i.test(c)?'절기팩 코드는 이용권 안내 페이지에서 넣는 코드예요. 절기팩과 함께 받은 CRS-E1- 코드를 넣어 주세요.':'이 팩 전용 코드(CRS-E1-로 시작, 12글자)가 필요해요. 받은 코드를 그대로 붙여 넣어 주세요.'),'bad'); return; }
    go.disabled=true; say('확인하는 중…');
    try{
      if(!keys){ var r=await fetch('/teachers/stickers/easter/f/keys.json',{cache:'no-cache'}); keys=await r.json(); }
      var u=await EasterPack.unlock(c, keys);
      if(u.ok){ key=u.key; try{localStorage.setItem(K,c.trim());}catch(e){} dl.hidden=false; say('열렸어요. 아래에서 내려받으세요.','ok'); if(window.crsTrack){crsTrack('easter_pack_unlock');crsTrack('entitlement_activated',{product:'easter_pack'});}; }
      else { dl.hidden=true; if(!quiet) say('맞지 않는 코드예요. 받은 이메일의 코드를 다시 확인해 주세요.','bad'); else say(''); try{ if(quiet) localStorage.removeItem(K);}catch(e){} }
    }catch(e){ say('파일을 불러오지 못했어요. 잠시 뒤 다시 눌러 주세요.','bad'); }
    go.disabled=false;
  }
  go.addEventListener('click',function(){tryCode(inp.value,false);});
  inp.addEventListener('keydown',function(e){if(e.key==='Enter')tryCode(inp.value,false);});
  [].forEach.call(dl.querySelectorAll('button[data-f]'),function(b){
    b.addEventListener('click',async function(){
      if(!key) return; var t=b.textContent; b.disabled=true; b.textContent='내려받는 중…';
      try{
        var r=await fetch('/teachers/stickers/easter/f/'+b.getAttribute('data-f'));
        var data=await EasterPack.openFile(await r.arrayBuffer(), key);
        var n=b.getAttribute('data-n'), type=/\.pdf$/.test(n)?'application/pdf':'application/zip';
        var url=URL.createObjectURL(new Blob([data],{type:type})), a=document.createElement('a');
        a.href=url; a.download=n; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function(){URL.revokeObjectURL(url);},60000);
      }catch(e){ say('내려받지 못했어요. 잠시 뒤 다시 눌러 주세요.','bad'); }
      b.disabled=false; b.textContent=t;
    });
  });
  document.getElementById('esForget').addEventListener('click',function(){try{localStorage.removeItem(K);}catch(e){} key=null; dl.hidden=true; inp.value=''; say('이 기기에서 코드를 지웠어요.');});
  var saved=null; try{saved=localStorage.getItem(K);}catch(e){}
  if(saved){ inp.value=saved; tryCode(saved,true); }
})();
"""


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- EASTER-STK-START -->.*?<!-- EASTER-STK-END -->", "", s, flags=re.S)
    block = ("\n  <!-- EASTER-STK-START -->\n"
             f"  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n"
             "  <!-- EASTER-STK-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("만듦:", PATH)
