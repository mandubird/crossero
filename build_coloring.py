# -*- coding: utf-8 -*-
"""성경 핵심 사건 색칠북 32장(3,900원, 교사용 올인원 8,900원에 포함) 판매 페이지 /teachers/coloring/.

잠금 방식(부활절 스티커팩과 같음, 2026-12-19)
- 원본·인쇄 파일은 이 공개 저장소에 없다. 비공개 mandu-plans tools/coloring-pack/make_pack.py 가
  31장(무료 노아의 홍수 제외)과 32장 전체 PDF를 암호화해 teachers/coloring/f/*.bin 과 keys.json 을 만든다.
- 선생님이 코드(CRS-C1-XXXX-XXXX-XXXX)를 넣으면 브라우저가 pack.js 로 파일 키를 풀어 인쇄·저장한다. 코드는 서버로 보내지 않는다.
- 1일·7일·1개월·3개월 이용권과 절기팩(S1) 코드로는 열리지 않는다(이용권 코드는 공개 auth.js에 있어 잠금이 무의미해짐).
- 썸네일은 '견본' 표시가 들어간 300px 그림만 공개(images/coloring/*_t.jpg). 무료 1장은 images/coloring/the-flood-a4.png.
실행: python3 build_coloring.py && python3 site_chrome.py"""
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import build_church_pack as CP
import coloring_data as D
import coloring_guides as G
import json
import verse_lib as vl

PATH = "/teachers/coloring/"
OUT = os.path.join(ROOT, "teachers", "coloring")
IMG = "/images/coloring"
NAME = "성경 핵심 사건 색칠북"

CSS = """
.cb-lead{font-size:17px;line-height:1.75;word-break:keep-all}
.cb-pts{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px;margin:16px 0 22px;padding:0;list-style:none}
.cb-pts li{border:1px solid #eadfd3;background:#fffdf8;border-radius:14px;padding:12px 14px;line-height:1.55;word-break:keep-all}
.cb-pts b{display:block;font-size:16px;margin-bottom:3px}.cb-pts span{font-size:14px;color:#5a4a3e}
.cb-free{display:grid;grid-template-columns:minmax(0,200px) 1fr;gap:16px;align-items:center;border:2px solid #b7e1c6;background:#f3fbf6;border-radius:16px;padding:14px 16px;margin:16px 0}
.cb-free img{width:100%;height:auto;border:1px solid #d7e9dd;border-radius:8px;background:#fff}
@media(max-width:520px){.cb-free{grid-template-columns:1fr}.cb-free img{max-width:220px;margin:0 auto;display:block}}
.cb-tabs{display:flex;gap:8px;margin:18px 0 6px}.cb-tabs b{font-size:15px;color:#6b5a4e}
.cb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:10px 0 22px}
.cb{position:relative;margin:0;border:1px solid #eadfd3;border-radius:14px;background:#fff;overflow:hidden;display:flex;flex-direction:column}
.cb .th{position:relative;display:block;background:#fff}.cb img{display:block;width:100%;height:auto}
.cb .lk{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(255,253,248,.35)}
.cb .lk i{font-style:normal;width:58px;height:58px;border-radius:50%;background:rgba(74,42,31,.82);color:#fff;font-size:28px;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 14px rgba(0,0,0,.2)}
.cb.open .lk{display:none}
.cb figcaption{padding:8px 10px 10px;font-size:13px;line-height:1.45;border-top:1px solid #f1e8de;flex:1}
.cb figcaption b{display:block;font-size:15px}.cb figcaption a{color:#5a4a3e;text-decoration:none}.cb figcaption a:hover{text-decoration:underline}
.cb .no{position:absolute;left:8px;top:8px;background:#4a2a1f;color:#fff;font-size:12px;font-weight:700;border-radius:999px;padding:2px 8px;z-index:1}
.cb .free{position:absolute;right:8px;top:8px;background:#1f8a4c;color:#fff;font-size:12px;font-weight:700;border-radius:999px;padding:2px 8px;z-index:1}
.cb button.pr{display:none;width:calc(100% - 16px);margin:0 8px 8px;padding:9px;border:1px solid #bcd3f0;border-radius:10px;background:#f6faff;font:inherit;font-size:14px;cursor:pointer;min-height:40px}
.cb.open button.pr,.cb.isfree button.pr{display:block}
.cb-box{border:2px solid #f1d58a;background:#fffaf0;border-radius:16px;padding:16px 18px;margin:16px 0}
.cb-price{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:520px){.cb-price{grid-template-columns:1fr}}
.cb-price div{border:1px solid #f1d58a;background:#fff;border-radius:12px;padding:12px}
.cb-price small{display:block;font-size:14px;color:#6b5a4e}.cb-price b{font-size:28px;color:#4a2a1f}.cb-price span{display:block;font-size:13.5px;color:#6b5a4e;margin-top:3px;line-height:1.5;word-break:keep-all}
.cb-price .best{border:2px solid #e0a800;background:#fff7dc}.cb-price em{font-style:normal;font-size:12px;font-weight:800;background:#e0a800;color:#fff;border-radius:999px;padding:2px 8px;margin-left:6px;vertical-align:middle}
.cb-steps{margin:12px 0 0;padding-left:20px;line-height:1.7}.cb-steps li{margin:8px 0}.cb-steps b{margin-right:6px}.cb-steps span{display:block;font-size:14.5px;color:#4a3d34}
.cb-code{border:2px solid #bcd3f0;background:#f6faff;border-radius:16px;padding:16px 18px;margin:16px 0}
.cb-code input{width:100%;box-sizing:border-box;font-size:18px;padding:12px;border:1px solid #9fb7d6;border-radius:10px;letter-spacing:.5px;font-family:inherit}
.cb-msg{min-height:22px;margin:8px 0 0;font-size:14.5px}.cb-msg.bad{color:#c0392b}.cb-msg.ok{color:#1f8a4c;font-weight:700}
.cb-all{display:none;width:100%;text-align:left;margin:10px 0 0;padding:13px 14px;border:1px solid #bcd3f0;border-radius:12px;background:#fff;font:inherit;font-size:16px;cursor:pointer;min-height:48px}
.cb-how{counter-reset:h;list-style:none;padding:0;margin:12px 0 18px;display:grid;gap:10px}
.cb-how li{counter-increment:h;border:1px solid #eadfd3;border-radius:14px;padding:12px 14px 12px 52px;position:relative;background:#fffdf8;line-height:1.6;word-break:keep-all}
.cb-how li:before{content:counter(h);position:absolute;left:14px;top:12px;width:28px;height:28px;border-radius:50%;background:#4a2a1f;color:#fff;font-weight:800;display:flex;align-items:center;justify-content:center}
"""


def guide_data():
    """그림마다 교사 가이드 데이터. 구절은 BIBLE.csv(개역한글) 원문을 그대로 넣고, 없으면 빌드를 멈춘다."""
    T = vl.load_text()
    out = {}
    for i, (slug, name, sub, ref) in enumerate(D.SCENES, 1):
        g = G.GUIDES[slug]
        b, c, v = g["verse"]
        txt = T.get((vl.KO_BOOKS.index(b) + 1, c, v))
        if not txt:
            raise SystemExit(f"구절 없음: {slug} {b} {c}:{v}")
        out[slug] = {"no": i, "name": name, "sub": sub, "ref": ref, "vref": f"{b} {c}:{v}", "verse": txt,
                     "story": g["story"], "find": g["find"], "ask": g["ask"], "word": g["word"], "pray": g["pray"], "note": g.get("note", "")}
    assert len(out) == 32
    return out


def page():
    price = f"{D.PRICE:,}원"
    allp = f"{D.ALLINONE_PRICE:,}원"
    ot = D.SCENES[:20]
    nt = D.SCENES[20:]
    title = "성경 핵심 사건 색칠북 32장 · 주일학교 유치부·초등부 색칠 공부 (A4 인쇄) | 십자가로세로"
    desc = (f"천지창조부터 바울의 회심까지, 성경에서 가장 중요한 사건 32장면을 담은 주일학교 색칠북. 성경 본문과 대조해 검수한 오리지널 그림, "
            f"A4 300dpi 인쇄. 노아의 홍수 1장 무료, 전체 {price} · 교사용 올인원 {allp}에 포함.")
    faq = [
        ("어떤 사건들이 들어 있나요?", "성경 전체의 큰 줄기를 이루는 핵심 사건 32개예요. 구약 20장(천지창조·노아의 홍수·홍해 도하·다윗과 골리앗 등)과 신약 12장(예수님의 탄생·세례·오병이어·최후의 만찬·십자가·부활·승천·오순절·바울의 회심)이에요. 십자가로세로 성경 사건 사전의 32개 사건과 같아서, 사건 설명을 읽고 바로 색칠할 수 있어요."),
        ("어떻게 받나요?", f"계좌로 {price}을 입금하고 신청서를 쓰시면, 입금을 확인해 24시간 안에 이메일로 코드를 보내 드려요. 이 페이지의 ‘코드 넣기’ 칸에 코드를 넣으면 32장이 모두 열리고, 한 장씩 또는 32장 전체 PDF로 인쇄할 수 있어요."),
        ("이용권(1일·7일·1개월·3개월)이나 절기팩 코드로도 열리나요?", "아니요. 색칠북은 따로 사는 인쇄 파일 상품이라 CRS-C1-로 시작하는 색칠북 전용 코드로만 열려요. 교사용 올인원 패키지를 사시면 절기팩 코드(CRS-S1-)·스티커팩 코드(CRS-E1-)와 함께 색칠북 코드(CRS-C1-)도 보내 드려요."),
        ("그림은 어떻게 만들었나요?", "기존 색칠북이나 출판물을 따라 그리지 않고 새로 만든 그림이에요. 장면마다 성경 본문과 대조해 본문에 없는 요소는 넣지 않았어요(예: 예수님 탄생 장면에 동물·별 없음, 만나 장면에 메추라기 있음, 열두 정탐꾼은 정확히 12명). 유치부를 생각해 무서운 표현은 피했어요. 십자가 장면은 먼 언덕의 빈 십자가로 그렸어요."),
        ("교사 가이드는 무엇인가요?", "그림마다 A4 한 장짜리 교사용 안내예요. 오늘의 말씀(개역한글 원문), 아이들에게 들려줄 3~4문장 이야기, 그림에서 찾아보기, 함께 나눌 질문 3개, 오늘의 한 마디, 짧은 기도가 들어 있어요. 그림을 인쇄하면 함께 인쇄되고(끌 수도 있어요), 32장을 한꺼번에 인쇄할 수도 있어요. 그림이 아이 눈높이로 바꾼 부분은 ‘교사 참고’로 솔직하게 적어 두었어요."),
        ("인쇄는 어떻게 하나요?", "A4 세로, ‘실제 크기(100%)’ 또는 ‘용지에 맞춤’으로 인쇄하세요. 사방 10mm 여백이 들어 있어 가정용 프린터에서도 잘리지 않아요. 300dpi라 선이 또렷해요."),
        ("한 번 사면 계속 쓸 수 있나요?", "네. 기간 제한이 없고 같은 코드로 몇 번이든 다시 인쇄할 수 있어요. 이 기기에서는 코드를 기억해 두어 다음에 오면 바로 열려요."),
        ("다른 교회와 같이 써도 되나요?", "구매하신 교회·부서 안에서 아이들 수만큼 인쇄해 쓰시는 건 괜찮아요. 코드나 파일을 다른 사이트·단톡방에 올리는 건 하지 말아 주세요."),
    ]
    ld = br.jsonld(
        {"@context": "https://schema.org", "@type": "Product", "name": NAME + " 32장 (디지털 인쇄 파일)", "description": desc,
         "image": SITE + "/images/og/coloring.png", "brand": {"@type": "Organization", "name": "십자가로세로"},
         "offers": {"@type": "Offer", "price": str(D.PRICE), "priceCurrency": "KRW", "url": SITE + PATH, "availability": "https://schema.org/InStock"}},
        br.faq_ld(faq),
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "교사 허브", "item": SITE + "/teachers/"},
            {"@type": "ListItem", "position": 2, "name": NAME, "item": SITE + PATH}]})
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/coloring.png", extra_css=CSS)

    def card(i, s):
        slug, name, sub, ref = s
        free = slug == D.FREE
        lock = "" if free else '<span class="lk" aria-hidden="true"><i>🔒</i></span>'
        tag = '<span class="free tag tag-free">무료</span>' if free else ""
        return (f'<figure class="cb{" isfree" if free else ""}" id="{slug}" data-s="{slug}" data-n="{esc(name)}"><span class="no">{i}</span>{tag}'
                f'<span class="th"><img src="{IMG}/{slug}_t.jpg" alt="{esc(name)} 색칠 그림{"" if free else " 견본"}" width="300" height="450" loading="lazy">{lock}</span>'
                f'<figcaption><b>{esc(name)}</b><a href="/dictionary/{slug}.html">{esc(ref)} · 사건 읽기</a></figcaption>'
                f'<button type="button" class="pr" data-ga="coloring_print" data-ga-label="{slug}">🖨️ 그림 + 가이드 인쇄</button></figure>')
    grid_ot = "".join(card(i + 1, s) for i, s in enumerate(ot))
    grid_nt = "".join(card(i + 21, s) for i, s in enumerate(nt))
    bank = (esc(CP.BANK) + " (" + esc(CP.BANK_NAME) + ")") if CP.BANK else "이용권 계좌 준비 중"
    buy = (f'<div class="cb-box" id="buy"><div class="cb-price">'
           f'<div><small>{NAME} 32장</small><b>{price}</b><span>32장 전체 · 사건별 인쇄 + 전체 PDF · 기간 제한 없음</span></div>'
           f'<div class="best"><small>교사용 올인원 패키지<em>가장 알뜰</em></small><b>{allp}</b><span>교회 절기팩(5,900원) + 부활절 스티커팩(2,900원) + 이 색칠북(3,900원) — 따로 사면 12,700원</span></div>'
           f'</div>'
           f'<ol class="cb-steps"><li><b>입금</b><span>{bank} · 색칠북 {price} / 올인원 {allp}</span></li>'
           f'<li><b>신청서 쓰기</b><span>이용권 종류에서 <b>{NAME}</b> 또는 <b>교사용 올인원 패키지</b>를 골라 주세요.</span>'
           f'<a class="r-btn main" href="{CP.FORM_URL}" target="_blank" rel="noopener" data-ga="coloring_buy" data-ga-label="form">🎫 신청서 쓰기 →</a></li>'
           '<li><b>코드 받기</b><span>입금하고 신청서를 쓰시면 <b>24시간 안</b>에 이메일로 코드(CRS-C1-…)를 보내 드려요. 아래 칸에 넣으면 32장이 모두 열려요.</span></li></ol>'
           '<p class="r-note">자동 결제는 없어요. 1일·7일·1개월·3개월 이용권과 절기팩 코드로는 열리지 않는 별도 상품이에요.</p>'
           '<p class="r-note">함께 쓰면 좋은 교사 자료: <a href="/church-pack/" data-ga="coloring_to_allinone">교사용 올인원 구성 보기</a> · '
           '<a href="/teachers/stickers/easter/" data-ga="coloring_to_easter_stickers">부활절 어린양 스티커팩</a> · '
           '<a href="/teachers/stickers/" data-ga="coloring_to_stickers">어린양 칭찬 스티커(무료)</a> · '
           '<a href="/teachers/" data-ga="coloring_to_teachers">교사 허브</a></p></div>')
    code = ('<div class="cb-code" id="code"><h2 style="margin-top:0">코드 넣기</h2>'
            '<label for="cbCode">이메일로 받은 색칠북 코드</label>'
            '<input id="cbCode" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="CRS-C1-XXXX-XXXX-XXXX">'
            '<div class="r-tools" style="margin-top:10px"><button type="button" class="r-btn main" id="cbGo">🔓 열기</button></div>'
            '<p class="cb-msg" id="cbMsg" role="status"></p>'
            '<button type="button" class="cb-all" id="cbAll" data-ga="coloring_download_all">📄 32장 전체 PDF 내려받기 (그림)</button>'
            '<button type="button" class="cb-all" id="cbAllG" data-ga="coloring_guides_all">📝 교사 가이드 32장 한꺼번에 인쇄</button>'
            '<p class="r-note" id="cbNote" hidden>위 그림마다 ‘그림 + 가이드 인쇄’ 버튼이 생겼어요. <button type="button" id="cbForget" style="border:0;background:none;color:#0b5cad;text-decoration:underline;font-size:13.5px;cursor:pointer;padding:0">이 기기에서 코드 지우기</button></p></div>')
    body = f"""<main class="r-wrap">
<p class="r-crumb"><a href="/teachers/">교사 허브</a> › 성경 색칠북</p>
<h1>성경 핵심 사건 색칠북 32장</h1>
<p class="cb-lead"><b>천지창조부터 바울의 회심까지, 성경에서 가장 중요한 사건 32장면</b>을 한 권에 담았어요. 아이들이 색칠하는 동안 성경 전체의 큰 이야기를 따라가도록 성경 순서대로 엮었어요. 한 장씩 골라 그 주 공과에 맞춰 쓰거나, 32주 동안 한 장씩 이어 가며 '나만의 성경 이야기책'을 만들 수 있어요.</p>
<ul class="cb-pts">
<li><b>📖 성경의 핵심 사건 32개</b><span>구약 20장 + 신약 12장. 창조·타락·홍수·출애굽·다윗·포로와 귀환, 예수님의 탄생부터 부활·승천·오순절까지</span></li>
<li><b>✅ 성경 본문과 대조해 검수</b><span>본문에 없는 장식은 넣지 않았어요. 구유 장면에 동물·별 없음, 열두 정탐꾼은 정확히 12명, 열두 제자도 12명</span></li>
<li><b>🧒 유치부·초등부 눈높이</b><span>굵은 선, 큰 칸, 귀여운 그림체. 무서운 장면은 피하고 십자가는 먼 언덕의 빈 십자가로</span></li>
<li><b>🖨️ A4 300dpi 인쇄용</b><span>사방 10mm 여백이라 집·교회 프린터에서도 잘리지 않아요. 한 장씩 또는 32장 PDF로</span></li>
<li><b>🔗 사건 읽기 → 색칠 → 퍼즐</b><span>그림마다 성경 사건 사전으로 연결돼요. 이야기를 읽고, 색칠하고, 퍼즐로 복습해요</span></li>
<li><b>📝 그림마다 교사 가이드 1장</b><span>그림을 인쇄하면 뒷장에 ‘들려줄 이야기·본문 말씀(개역한글)·그림에서 찾아보기·함께 나눌 질문 3개·기도’가 함께 나와요. 준비 없이 바로 수업해요</span></li>
<li><b>🎨 직접 새로 그린 그림</b><span>다른 색칠북·출판물을 따라 그리지 않은 오리지널. 한 번 사면 기간 제한 없이 다시 인쇄</span></li>
</ul>
<div class="cb-free"><img src="{IMG}/{D.FREE}_t.jpg" alt="노아의 홍수 색칠 그림" width="300" height="450"><div><h2 style="margin:0 0 6px">노아의 홍수 1장은 무료예요</h2><p class="r-p" style="margin:0 0 10px">아이들과 먼저 써 보세요. 방주로 짝지어 들어가는 동물들과 노아 가족 8명(창 7:13)을 그렸어요. 교사 가이드 1장도 함께 인쇄돼요.</p><button type="button" class="r-btn main" id="cbFree" data-ga="coloring_print" data-ga-label="free">🖨️ 그림 + 교사 가이드 무료 인쇄</button> <button type="button" class="r-btn sub" id="cbFreeG" data-ga="coloring_guide_preview" data-ga-label="free">📝 교사 가이드만 보기</button></div></div>
<h2>구약 20장</h2>
<div class="cb-grid">{grid_ot}</div>
<h2>신약 12장</h2>
<div class="cb-grid">{grid_nt}</div>
<p class="r-note">미리보기에는 ‘견본’ 글자와 자물쇠가 있어요. 코드로 여는 인쇄 파일에는 없어요.</p>
<p class="r-p"><label><input type="checkbox" id="cbWithGuide" checked> 그림을 인쇄할 때 <b>교사 가이드 1장</b>도 함께 인쇄하기</label></p>
{buy}
{code}
<h2>수업에서 이렇게 쓰세요</h2>
<ol class="cb-how">
<li><b>사건 읽기 (5분)</b> — 그림 아래 ‘사건 읽기’를 눌러 성경 사건 사전의 핵심 내용과 본문을 함께 읽어요.</li>
<li><b>색칠하기 (15분)</b> — 색칠하는 동안 “누가 나와요?”, “하나님은 무엇을 하셨어요?” 같은 질문을 나눠요.</li>
<li><b>퍼즐로 복습 (5분)</b> — 초등부는 같은 사건의 성경 퍼즐로, 유치부는 그림 속 인물 이름 맞히기로 마무리해요.</li>
<li><b>모아서 책으로</b> — 매주 한 장씩 모아 학기 말에 묶으면 아이마다 ‘나만의 성경 이야기책’이 완성돼요.</li>
</ol>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
</main>
<script src="/teachers/coloring/pack.js"></script>"""
    gjs = "<script>window.CB_GUIDES=" + json.dumps(guide_data(), ensure_ascii=False).replace("</", "<\\/") + ";</script>\n"
    return "\n".join([h, body.replace('<script src="/teachers/coloring/pack.js"></script>', gjs + '<script src="/teachers/coloring/pack.js"></script>'), br.tail(JS)])


JS = r"""
(function(){
  var K='crs_coloring_code', key=null, keys=null, F='/teachers/coloring/f/';
  var inp=document.getElementById('cbCode'), msg=document.getElementById('cbMsg'), go=document.getElementById('cbGo'), all=document.getElementById('cbAll'), note=document.getElementById('cbNote');
  function say(t,c){msg.textContent=t;msg.className='cb-msg'+(c?' '+c:'');}
  var GCSS='.pg{width:210mm;height:296mm;box-sizing:border-box;page-break-after:always;break-after:page;overflow:hidden}.pg:last-child{page-break-after:auto;break-after:auto}'+
   '.pg img{display:block;width:210mm;height:297mm;object-fit:contain}'+
   '.gd{padding:15mm 16mm 10mm;font-size:12.6pt;line-height:1.62;word-break:keep-all}.gd .hd{display:flex;align-items:baseline;gap:8px;border-bottom:2.5px solid #4a2a1f;padding-bottom:6px;margin-bottom:10px}'+
   '.gd .no{background:#4a2a1f;color:#fff;border-radius:999px;padding:1px 10px;font-weight:800;font-size:11pt}.gd h1{font-size:21pt;margin:0}.gd .sub{color:#6b5a4e;font-size:11pt;margin-left:auto}'+
   '.gd .vs{background:#fff7dc;border:1.5px solid #e0b84a;border-radius:10px;padding:9px 13px;margin:0 0 10px}.gd .vs b{display:block;font-size:10.5pt;color:#7a5200;margin-bottom:2px}'+
   '.gd h2{font-size:13.5pt;margin:12px 0 4px;color:#4a2a1f}.gd p{margin:0}.gd ul,.gd ol{margin:2px 0 0;padding-left:22px}.gd li{margin:2px 0}'+
   '.gd .wd{margin-top:12px;border:2px dashed #e0a800;border-radius:10px;padding:8px 12px;font-weight:800;font-size:13.5pt;text-align:center}'+
   '.gd .tl{display:flex;gap:6px;margin:4px 0 0}.gd .tl div{flex:1;border:1px solid #d9cbbd;border-radius:8px;padding:5px 8px;font-size:10.5pt;line-height:1.4}.gd .tl b{display:block;font-size:11pt}'+
   '.gd .cut{margin-top:12px;border:2px dashed #999;border-radius:6px;padding:10px 14px;text-align:center}.gd .cut small{display:block;font-size:9pt;color:#888}.gd .cut b{display:block;font-size:14pt;margin:3px 0}.gd .cut span{font-size:11pt}'+
   '.gd .nt{margin-top:10px;font-size:10.5pt;color:#555;background:#f4f4f4;border-radius:8px;padding:6px 10px}.gd .ft{margin-top:10px;font-size:9.5pt;color:#888;text-align:right}';
  function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function guideHTML(s){
    var g=(window.CB_GUIDES||{})[s]; if(!g) return '';
    return '<div class="pg gd"><div class="hd"><span class="no">'+g.no+'</span><h1>'+esc(g.name)+'</h1><span class="sub">교사 가이드 · '+esc(g.ref)+'</span></div>'+
      '<div class="vs"><b>오늘의 말씀 · '+esc(g.vref)+' (개역한글)</b>“'+esc(g.verse)+'”</div>'+
      '<h2>📖 들려줄 이야기</h2><p>'+esc(g.story)+'</p>'+
      '<h2>🔍 그림에서 찾아보기</h2><ul>'+g.find.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ul>'+
      '<h2>💬 함께 이야기해요</h2><ol>'+g.ask.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ol>'+
      '<div class="wd">오늘의 한 마디 · '+esc(g.word)+'</div>'+
      '<h2>🙏 함께 기도해요</h2><p>'+esc(g.pray)+'</p>'+
      '<h2>⏱️ 20분 수업 순서</h2><div class="tl"><div><b>① 이야기 5분</b>말씀 읽고 이야기 들려주기</div><div><b>② 색칠 12분</b>찾아보기 하며 색칠</div><div><b>③ 나눔 3분</b>질문 나누고 기도</div></div>'+
      '<div class="cut"><small>✂ 오려서 아이에게 주세요</small><b>'+esc(g.word)+'</b><span>'+esc(g.vref)+'</span></div>'+
      (g.note?'<div class="nt">교사 참고 · '+esc(g.note)+'</div>':'')+
      '<div class="ft">십자가로세로 성경 핵심 사건 색칠북 · crossero.com</div></div>';
  }
  // 휴대폰(특히 아이폰 사파리)은 숨긴 iframe의 print()를 무시하고 바깥 페이지 전체를 인쇄한다.
  // 그래서 인쇄할 쪽을 이 페이지 안 #cbPrint에 넣고, 인쇄할 때만 나머지를 숨긴다.
  var PCSS='@media screen{#cbPrint{display:none!important}}'+
    '@media print{@page{size:A4 portrait;margin:0}html.cbp,html.cbp body{margin:0!important;padding:0!important;background:#fff!important;min-width:0!important}'+
    'html.cbp body>*:not(#cbPrint){display:none!important}html.cbp #cbPrint{display:block!important}html.cbp #cbPrint,html.cbp #cbPrint *{visibility:visible!important}}'+
    '#cbPrint{-webkit-print-color-adjust:exact;print-color-adjust:exact;font-family:"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;color:#222;background:#fff}'+
    GCSS.replace(/(^|\})([^{}@]+)\{/g,function(m,a,sel){return a+sel.split(',').map(function(x){return '#cbPrint '+x.trim();}).join(',')+'{';});
  function printJob(pages,title){
    var st=document.getElementById('cbPrintCss');
    if(!st){ st=document.createElement('style'); st.id='cbPrintCss'; st.textContent=PCSS; document.head.appendChild(st); }
    var box=document.getElementById('cbPrint');
    if(!box){ box=document.createElement('div'); box.id='cbPrint'; box.setAttribute('aria-hidden','true'); document.body.appendChild(box); }
    box.innerHTML=pages.map(function(p){return p.img?'<div class="pg"><img src="'+p.img+'" alt=""></div>':guideHTML(p.guide);}).join('');
    var ims=[].slice.call(box.querySelectorAll('img')), left=ims.length, done=false, oldT=document.title;
    document.documentElement.classList.add('cbp'); void box.offsetHeight;
    function go(){ if(done) return; done=true; setTimeout(function(){
      document.title=title;
      // 아이폰은 print()가 바로 돌아오고 afterprint도 일찍 올 수 있어, 인쇄 화면이 다 만들어지기 전에 되돌리면 페이지 전체가 인쇄된다.
      // 그래서 인쇄 뒤 사용자가 페이지를 다시 만질 때(1.5초 이후) 되돌린다. 화면 표시에는 영향 없음(@media print 안의 규칙).
      var t0=Date.now(), end=function(){ if(Date.now()-t0<1500) return; document.documentElement.classList.remove('cbp'); document.title=oldT; ['pointerdown','keydown','touchstart'].forEach(function(ev){window.removeEventListener(ev,end,true);}); };
      ['pointerdown','keydown','touchstart'].forEach(function(ev){window.addEventListener(ev,end,true);});
      setTimeout(function(){ window.print(); },150);
    },200); }
    if(!left) go(); else ims.forEach(function(im){ if(im.complete){ if(--left===0) go(); } else im.onload=im.onerror=function(){ if(--left===0) go(); }; });
  }
  function withGuide(){ var c=document.getElementById('cbWithGuide'); return !c||c.checked; }
  function scenePages(img,s){ var p=[{img:img}]; if(withGuide()) p.push({guide:s}); return p; }
  function open(on){
    [].forEach.call(document.querySelectorAll('.cb'),function(c){ c.classList.toggle('open',on); });
    all.style.display=on?'block':'none'; document.getElementById('cbAllG').style.display=on?'block':'none'; note.hidden=!on;
  }
  async function tryCode(c, quiet){
    if(!window.crypto||!crypto.subtle){say('이 브라우저에서는 열 수 없어요. 크롬·사파리 최신 버전으로 열어 주세요.','bad');return;}
    if(!ColoringPack.norm(c)){ if(!quiet) say(!c.trim()?'코드를 넣어 주세요.':(/^\s*CRS-?(S1|D1|W7|M1|E1)/i.test(c)?'이용권·절기팩·스티커팩 코드로는 열리지 않아요. 색칠북 전용 코드(CRS-C1-로 시작)를 넣어 주세요.':'색칠북 전용 코드(CRS-C1-로 시작, 12글자)가 필요해요. 받은 코드를 그대로 붙여 넣어 주세요.'),'bad'); return; }
    go.disabled=true; say('확인하는 중…');
    try{
      if(!keys){ var r=await fetch(F+'keys.json',{cache:'no-cache'}); keys=await r.json(); }
      var u=await ColoringPack.unlock(c, keys);
      if(u.ok){ key=u.key; try{localStorage.setItem(K,c.trim());}catch(e){} open(true); say('32장이 모두 열렸어요. 그림마다 ‘그림 + 가이드 인쇄’를 누르세요.','ok'); if(window.crsTrack){crsTrack('coloring_unlock');crsTrack('entitlement_activated',{product:'coloring'});}; }
      else { open(false); if(!quiet) say('맞지 않는 코드예요. 받은 이메일의 코드를 다시 확인해 주세요.','bad'); else { say(''); try{localStorage.removeItem(K);}catch(e){} } }
    }catch(e){ say('파일을 불러오지 못했어요. 잠시 뒤 다시 눌러 주세요.','bad'); }
    go.disabled=false;
  }
  async function getBlob(name,type){
    var r=await fetch(F+name); var data=await ColoringPack.openFile(await r.arrayBuffer(), key);
    return URL.createObjectURL(new Blob([data],{type:type}));
  }
  go.addEventListener('click',function(){tryCode(inp.value,false);});
  inp.addEventListener('keydown',function(e){if(e.key==='Enter')tryCode(inp.value,false);});
  document.getElementById('cbFree').addEventListener('click',function(){ printJob([{img:'/images/coloring/the-flood-a4.png'},{guide:'the-flood'}],'노아의 홍수 색칠'); });
  document.getElementById('cbFreeG').addEventListener('click',function(){ printJob([{guide:'the-flood'}],'노아의 홍수 교사 가이드'); });
  [].forEach.call(document.querySelectorAll('.cb button.pr'),function(b){
    b.addEventListener('click',async function(){
      var c=b.closest('.cb'), s=c.getAttribute('data-s'), n=c.getAttribute('data-n');
      if(c.classList.contains('isfree')){ printJob(scenePages('/images/coloring/the-flood-a4.png',s),n+' 색칠'); return; }
      if(!key){ location.hash='#code'; return; }
      var t=b.textContent; b.disabled=true; b.textContent='준비하는 중…';
      try{ printJob(scenePages(await getBlob(s+'.bin','image/png'),s), n+' 색칠'); }catch(e){ say('인쇄 파일을 열지 못했어요. 잠시 뒤 다시 눌러 주세요.','bad'); }
      b.disabled=false; b.textContent=t;
    });
  });
  [].forEach.call(document.querySelectorAll('.cb .th'),function(t){ t.addEventListener('click',function(){ var c=t.closest('.cb'); if(!c.classList.contains('open')&&!c.classList.contains('isfree')) document.getElementById('buy').scrollIntoView({behavior:'smooth'}); }); });
  all.addEventListener('click',async function(){
    if(!key) return; var t=all.textContent; all.disabled=true; all.textContent='내려받는 중… (약 3MB)';
    try{ var url=await getBlob('all.bin','application/pdf'), a=document.createElement('a'); a.href=url; a.download='성경_핵심사건_색칠북_32장_A4.pdf'; document.body.appendChild(a); a.click(); a.remove(); }catch(e){ say('내려받지 못했어요. 잠시 뒤 다시 눌러 주세요.','bad'); }
    all.disabled=false; all.textContent=t;
  });
  document.getElementById('cbAllG').addEventListener('click',function(){ if(!key) return; printJob(Object.keys(window.CB_GUIDES).map(function(k){return {guide:k};}),'교사 가이드 32장'); });
  document.getElementById('cbForget').addEventListener('click',function(){try{localStorage.removeItem(K);}catch(e){} key=null; open(false); inp.value=''; say('이 기기에서 코드를 지웠어요.');});
  var saved=null; try{saved=localStorage.getItem(K);}catch(e){}
  if(saved){ inp.value=saved; tryCode(saved,true); }
})();
"""


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- COLORING-START -->.*?<!-- COLORING-END -->", "", s, flags=re.S)
    block = ("\n  <!-- COLORING-START -->\n"
             f"  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
             "  <!-- COLORING-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


CTA_START, CTA_END = "<!--COLOR-CTA-->", "<!--/COLOR-CTA-->"


def cta(slug, name):
    free = slug == D.FREE
    sub = "무료로 A4 인쇄할 수 있어요" if free else f"성경 핵심 사건 색칠북 32장 중 한 장 · 노아의 홍수 1장 무료"
    return (f'{CTA_START}<a class="cta" href="{PATH}#{slug}" data-ga="dictionary_to_coloring" data-ga-label="{slug}" '
            f'style="background:linear-gradient(135deg,#f08c00,#e8590c)">🎨 {esc(name)} 색칠하기<small>{sub}</small></a>{CTA_END}')


def patch_event_pages():
    """성경 사전 사건 페이지 32곳에 '색칠하기' 버튼을 넣는다(build_dictionary.render_entry 도 같은 버튼을 만든다)."""
    n = 0
    for slug, name, *_ in D.SCENES:
        p = os.path.join(ROOT, "dictionary", slug + ".html")
        if not os.path.exists(p):
            continue
        s = open(p, encoding="utf-8").read()
        s = re.sub(re.escape(CTA_START) + ".*?" + re.escape(CTA_END) + r"\n?", "", s, flags=re.S)
        m = re.search(r'<a class="cta" href="/(play\.html\?id=|bible-crossword\.html)', s)
        if not m:
            continue
        s = s[:m.start()] + cta(slug, name) + "\n" + s[m.start():]
        open(p, "w", encoding="utf-8").write(s)
        n += 1
    return n


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("만듦:", PATH, "· 사건 페이지 버튼", patch_event_pages(), "곳")
