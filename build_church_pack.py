# -*- coding: utf-8 -*-
"""교회 행사팩 이용권 판매 페이지 (/church-pack/). 실행: python3 build_church_pack.py → 마지막에 python3 site_chrome.py
새 결제·코드 체계를 만들지 않는다. 기존 '1년 이용권'(auth.js, CRS-Y1- 코드, 무제한 인쇄)을
교회용으로 묶어 보여 주는 페이지다. 한 해 절기 달력으로 '언제 무엇을 쓰는지'를 보여 주고,
자료 자체는 누구나 무료라는 점과 이용권이 더해 주는 것(교회 이름·로고, 표시 숨기기, 무제한 인쇄)을 솔직하게 나눈다.

결제 버튼은 BUY_MODE 로 바꾼다.
  "soon" : 카드 결제 준비 중 표시 + 기존 계좌이체 신청(/support.html#pass) 안내 (2026-12 미리보기 기본값)
  "link" : BUY_URL(예: 토스페이먼츠 링크페이 등 결제 링크)로 가는 결제 버튼
판매를 열기 전에 SELLER 의 사업자 정보와 환불 규정을 채워야 한다(전자상거래법 표시 의무). 비어 있으면 '준비 중' 상자가 보인다.
"""
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br

PATH = "/church-pack/"
PRICE = 20000            # 기존 1년 이용권 가격과 같게 둔다
BUY_MODE = "soon"        # "soon" | "link"
BUY_URL = ""             # BUY_MODE="link" 일 때 결제 링크
# 판매를 열기 전에 채운다. 하나라도 비어 있으면 페이지에 '판매 준비 중' 안내가 나온다.
SELLER = {"상호": "", "대표자": "", "사업자등록번호": "", "통신판매업 신고번호": "", "주소": "", "전화": "", "이메일": ""}
REFUND = ""              # 환불 규정 문장 (예: 구매 후 7일 안에 코드를 입력하지 않았다면 전액 환불 …)

# 한 해 절기 달력: 시작 MM-DD, 끝 MM-DD(지나면 '지난 절기'로 흐리게), 이름, 언제, 자료[(이름, 주소 또는 None=준비 중)], 이용권으로 더해지는 것, 준비 중 안내
SEASONS = [
    ("12-01", "12-25", "🎄", "성탄절", "12월",
     [("성탄 성극 대본 13편", "/christmas/"), ("성극 소품 도안", "/christmas/props.html"), ("성탄 활동지", "/christmas/activities.html"),
      ("성탄 성경 퍼즐", "/christmas/puzzles.html"), ("성탄 말씀 뽑기", "/verse/christmas/"), ("성탄 초청 전단지", "/flyer/")],
     "전단지에 교회 로고 · 아래 표시 숨기기 · 퍼즐 인쇄 · 말씀카드에 교회 이름", ""),
    ("12-26", "01-03", "🎆", "송구영신·신년예배", "12월 31일 ~ 1월 첫 주",
     [("송구영신·신년 예배 순서와 대본", "/newyear/"), ("새해 말씀 뽑기", "/verse/new-year/"), ("송구영신 진행 가이드", "/verse/new-year/guide/"),
      ("새해 카운트다운", "/verse/new-year/countdown/"), ("송구영신·신년 특새 전단지", "/flyer/")],
     "새해 말씀카드에 교회 이름 넣어 A4로 한꺼번에 인쇄 · 전단지 로고", ""),
    ("01-01", "01-31", "📖", "새해 성경 통독", "1월",
     [("교회 통독 꾸러미 (진도 벽보·참여표)", "/reading/church/"), ("2027 통독표", "/reading/2027/"), ("말씀·통독 달력", "/reading/calendar/"),
      ("통독 체크", "/reading/check/")],
     "통독 인쇄물에 교회 이름 · 달력을 우리 교회 사진으로 꾸미기", ""),
    ("01-04", "02-05", "❄️", "겨울성경학교·수련회", "1월 ~ 2월 초",
     [("성경 활동지 만들기", "/worksheet/"), ("주일학교 성경 퍼즐", "/teachers/sunday-school-puzzles.html"), ("겨울성경학교 전단지·신청서", "/flyer/"),
      ("성경 퀴즈 게임", "/quiz/")],
     "활동지·퍼즐을 교회 이름 넣어 연속 인쇄 · 퍼즐 정답 바로 보기", ""),
    ("01-20", "02-08", "🏠", "설 명절 가정예배", "2월 초",
     [("설 가정예배 순서지", "/flyer/"), ("가족 성경 퀴즈", "/quiz/"), ("설 가정예배 대본", None)],
     "순서지에 교회 로고 · 아래 표시 숨기기", "설 가정예배 대본은 1월 중순에 열 예정이에요"),
    ("02-10", "03-28", "✝️", "사순절·부활절", "2027년 2월 10일 ~ 3월 28일",
     [("사순절 묵상·필사 용지", None), ("부활절 초청 전단지", None), ("부활절 말씀 뽑기", None), ("성경 필사 용지", "/transcribe/")],
     "필사 용지·전단지에 교회 이름과 로고", "사순절·부활절 자료는 2월 초에 열 예정이에요"),
    ("05-01", "05-31", "💐", "가정의 달", "5월",
     [("어버이날 말씀카드", None), ("가정예배 순서지", None), ("말씀카드 만들기", "/cards/make/")],
     "말씀카드 워터마크 없이 · 교회 이름 넣어 일괄 인쇄", "가정의 달 자료는 4월에 열 예정이에요"),
    ("", "", "🧩", "한 해 내내", "연중",
     [("성경 퍼즐", "/list.html"), ("성경 필사 용지", "/transcribe/"), ("성경 암송 챌린지", "/memorize/"), ("10분 모임 키트", "/meeting/")],
     "퍼즐 인쇄·이미지 저장 · 필사 용지 연속 인쇄 · 말씀카드 직접 입력", ""),
]

UNLOCKS = [
    ("⛪", "교회 이름·로고", "말씀카드, 통독표, 활동지, 필사 용지, 행사 전단지에 우리 교회 이름과 로고가 들어가요."),
    ("🧼", "표시·워터마크 없이", "말씀카드 워터마크와 전단지 아래쪽 '십자가로세로' 표시를 지울 수 있어요."),
    ("🖨️", "1년 동안 인쇄 무제한", "퍼즐·활동지·카드를 몇 장이든 인쇄하고 이미지로 저장해요."),
    ("⚡", "정답 바로 보기", "퍼즐 정답을 30초 기다리지 않고 바로 확인해요."),
]

FAQ = [
    ("자료는 이용권이 없어도 쓸 수 있나요?", "네. 성극 대본, 예배 순서, 활동지, 전단지 같은 자료는 누구나 무료로 보고 쓸 수 있어요. 이용권은 인쇄물에 교회 이름과 로고를 넣고, 표시와 워터마크를 지우고, 1년 동안 인쇄를 무제한으로 쓰게 해 줘요."),
    ("새로 나오는 절기 자료도 들어가나요?", "네. 이용 기간 안에 새로 여는 자료(사순절·부활절, 가정의 달 등)도 같은 이용권으로 똑같이 열려요."),
    ("교회에서 여러 사람이 써도 되나요?", "같은 교회 안이라면 사무실 컴퓨터와 담당 선생님 휴대폰처럼 여러 기기에 같은 코드를 넣어 쓸 수 있어요. 코드는 기기마다 한 번씩 입력해요."),
    ("자동으로 다시 결제되나요?", "아니요. 1년이 지나면 끝나고, 자동 결제는 없어요."),
    ("이미 1년 이용권이 있어요.", "교회 행사팩은 1년 이용권과 같은 이용권이에요. 지금 쓰시는 코드로 위 기능이 모두 열려 있어요."),
]


def season_html():
    rows = []
    for st, en, icon, name, when, items, adds, soon in SEASONS:
        links = []
        for t, u in items:
            if u:
                links.append(f'<a href="{u}">{esc(t)}</a>')
            else:
                links.append(f'<span class="cp-soon">{esc(t)} <em>준비 중</em></span>')
        soon_html = f'<p class="cp-next">🗓️ {esc(soon)}</p>' if soon else ""
        rows.append(
            f'<div class="cp-row" data-s="{st}" data-e="{en}"><div class="cp-when"><i>{icon}</i><b>{esc(name)}</b><small>{esc(when)}</small>'
            f'<span class="cp-now">지금 시기</span></div><div class="cp-what"><div class="cp-links">{"".join(links)}</div>'
            f'<p class="cp-add"><b>이용권으로</b> {esc(adds)}</p>{soon_html}</div></div>')
    return '<div class="cp-cal">' + "".join(rows) + "</div>"


def seller_html():
    if all(SELLER.values()) and REFUND:
        info = " · ".join(f"{esc(k)} {esc(v)}" for k, v in SELLER.items())
        return (f'<div class="r-box cp-legal"><b>판매자 정보</b><p>{info} · '
                '<a href="https://www.ftc.go.kr/www/bizCommList.do?key=5375" target="_blank" rel="noopener">사업자정보 확인</a></p>'
                f'<b>환불 규정</b><p>{esc(REFUND)}</p></div>')
    return ('<div class="r-warn cp-legal">🛠️ <b>판매 준비 중</b> · 카드 결제를 열기 전에 이 자리에 판매자 정보(상호, 대표자, 사업자등록번호, '
            '통신판매업 신고번호, 주소, 연락처)와 환불 규정이 들어갑니다.</div>')


def buy_html():
    price = f"{PRICE:,}원"
    if BUY_MODE == "link" and BUY_URL:
        btn = (f'<a class="r-btn main cp-buy" href="{esc(BUY_URL)}" target="_blank" rel="noopener" data-ga="church_pack_buy" '
               f'data-ga-label="link">교회 행사팩 구매하기 · {price}</a>')
        alt = '<p class="r-note">결제가 끝나면 이용권 코드를 이메일로 보내 드려요. <a href="/support.html#code-section">코드 입력하는 곳</a></p>'
    else:
        btn = '<span class="r-btn cp-buy cp-wait" aria-disabled="true">카드 결제는 1월에 열려요</span>'
        alt = ('<p class="r-note">지금 바로 쓰고 싶으면 같은 <b>1년 이용권</b>을 후원 페이지에서 계좌이체로 신청할 수 있어요. '
               '<a href="/support.html#pass" data-ga="church_pack_buy" data-ga-label="support">1년 이용권 신청하기 →</a></p>')
    return (f'<div class="cp-buybox" id="buy"><div class="cp-price"><small>교회 행사팩 · 1년</small><b>{price}</b>'
            f'<span>한 해 절기 자료를 우리 교회 이름으로 · 자동 결제 없음</span></div>{btn}{alt}'
            '<p class="cp-have" id="cpHave" hidden></p></div>')


CSS = """
.cp-hero{background:linear-gradient(135deg,#0b3d73,#1d5fa8);color:#fff;border-radius:18px;padding:24px 20px;margin:6px 0 18px}
.cp-hero h1{color:#fff;margin:4px 0 8px}.cp-hero p{margin:0;font-size:16px;line-height:1.8;opacity:.95;word-break:keep-all}
.cp-hero .k{display:inline-block;background:#ffd43b;color:#5a3d00;font-weight:800;font-size:13px;border-radius:14px;padding:3px 10px}
.cp-un{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:10px 0 6px}
.cp-un div{border:1px solid #dbe6f3;border-radius:14px;padding:14px;background:#fff}
.cp-un i{font-style:normal;font-size:26px}.cp-un b{display:block;color:#0b3d73;font-size:16.5px;margin:4px 0}.cp-un span{font-size:14px;color:#556;line-height:1.6;word-break:keep-all}
.cp-cal{border:1px solid #dbe6f3;border-radius:14px;overflow:hidden;background:#fff}
.cp-row{display:grid;grid-template-columns:170px 1fr;border-top:1px solid #e6edf6}.cp-row:first-child{border-top:0}
.cp-when{background:#f4f8ff;padding:14px;display:flex;flex-direction:column;gap:2px}
.cp-when i{font-style:normal;font-size:24px}.cp-when b{color:#0b3d73;font-size:16.5px;word-break:keep-all}.cp-when small{color:#667;font-size:13px;word-break:keep-all}
.cp-now{display:none;align-self:flex-start;background:#1f8a4c;color:#fff;font-size:12px;font-weight:700;border-radius:10px;padding:2px 8px;margin-top:4px}
.cp-row.now .cp-when{background:#e9f7ef}.cp-row.now .cp-now{display:inline-block}
.cp-row.past{opacity:.55}
.cp-what{padding:12px 14px}
.cp-links{display:flex;flex-wrap:wrap;gap:6px}
.cp-links a,.cp-soon{display:inline-block;border:1px solid #bcd3f0;border-radius:18px;padding:6px 12px;font-size:14px;text-decoration:none;color:#0b3d73;background:#fff}
.cp-links a:hover{background:#f0f6ff}
.cp-soon{border-style:dashed;color:#778;background:#fafbfd}.cp-soon em{font-style:normal;font-size:12px;color:#a06a00;margin-left:2px}
.cp-add{margin:10px 0 0;font-size:14.5px;line-height:1.7;color:#334;word-break:keep-all}.cp-add b{color:#1f8a4c;margin-right:4px}
.cp-next{margin:6px 0 0;font-size:13.5px;color:#8a5a00}
.cp-buybox{border:2px solid #0073e6;border-radius:18px;padding:20px 18px;margin:22px 0;background:#f7fbff;text-align:center}
.cp-price small{display:block;color:#556;font-size:14px}.cp-price b{display:block;font-size:34px;color:#0b3d73;margin:2px 0}
.cp-price span{display:block;font-size:14px;color:#556;margin-bottom:12px;word-break:keep-all}
.cp-buy{background:#0073e6;color:#fff}.cp-wait{background:#dfe6ef;color:#556;cursor:default}
.cp-have{margin:12px 0 0;background:#e9f7ef;border-radius:10px;padding:10px;color:#1f6b3d;font-weight:700}
.cp-legal p{margin:4px 0 10px;font-size:13.5px;line-height:1.8;color:#445}
@media (max-width:640px){.cp-row{grid-template-columns:1fr}.cp-when{flex-direction:row;flex-wrap:wrap;align-items:center;gap:6px}.cp-when small{width:auto}}
"""

JS = r"""
(function(){
  var d=new Date(),md=('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
  function inRange(s,e){if(!s)return false;return s<=e?(md>=s&&md<=e):(md>=s||md<=e);}
  var rows=document.querySelectorAll('.cp-row'),cur=null;
  rows.forEach(function(r){var s=r.dataset.s,e=r.dataset.e;if(inRange(s,e)){r.classList.add('now');if(!cur)cur=r;}});
  try{if(typeof checkAuthStatus==='function'){var u=checkAuthStatus();if(u){var h=document.getElementById('cpHave');
    h.hidden=false;h.textContent='✅ 이미 '+(u.typeName||'이용권')+'을 쓰고 계세요'+(typeof getRemainingText==='function'?' ('+getRemainingText(u)+')':'')+'. 위 기능이 모두 열려 있어요.';}}}catch(e){}
})();
"""


def build():
    desc = ("교회 행사팩 1년 이용권. 성탄 성극, 송구영신·신년예배, 새해 통독, 겨울성경학교, 설 가정예배, 사순절·부활절까지 "
            "한 해 절기 자료를 우리 교회 이름과 로고로 인쇄하세요. 자료는 모두 무료, 이용권은 교회 이름·로고와 무제한 인쇄.")
    ld = br.jsonld(
        {"@context": "https://schema.org", "@type": "Product", "name": "십자가로세로 교회 행사팩 (1년 이용권)",
         "description": desc, "url": SITE + PATH, "brand": {"@type": "Brand", "name": "십자가로세로"},
         "offers": {"@type": "Offer", "price": str(PRICE), "priceCurrency": "KRW", "url": SITE + PATH + "#buy",
                    "availability": "https://schema.org/PreOrder" if BUY_MODE != "link" else "https://schema.org/InStock"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "교회 행사팩", "item": SITE + PATH}]},
        br.faq_ld(FAQ))
    unlocks = "".join(f"<div><i>{i}</i><b>{esc(t)}</b><span>{esc(s)}</span></div>" for i, t, s in UNLOCKS)
    body = f"""<main class="r-wrap">
<div class="cp-hero"><span class="k">교회 행사팩 · 1년 이용권</span>
<h1>한 해 절기 자료를 우리 교회 이름으로</h1>
<p>성탄 성극부터 송구영신, 새해 통독, 겨울성경학교, 설 가정예배, 부활절까지. 교회 달력에 맞춰 필요한 자료를 그때그때 열고, 인쇄물에는 우리 교회 이름과 로고를 넣으세요.</p></div>
<p class="r-sub">자료는 누구나 무료로 쓸 수 있어요. 교회 행사팩은 그 자료를 <b>우리 교회 인쇄물</b>로 만들어 주는 1년 이용권이에요.</p>
<a class="r-btn main" href="#buy">가격 보기 ↓</a> <a class="r-btn sub" href="#cal">올해 달력 보기 ↓</a>
<h2>이용권으로 열리는 것</h2>
<div class="cp-un">{unlocks}</div>
<h2 id="cal">우리 교회 1년 달력: 언제 무엇을 쓰나요</h2>
<p class="r-p">지금 시기는 초록색으로 보여요. <em>준비 중</em> 자료는 열리는 대로 같은 이용권으로 쓸 수 있어요.</p>
{season_html()}
{buy_html()}
<h2>자주 묻는 질문</h2>
{br.faq_html(FAQ)}
{seller_html()}
<p class="r-note">처음 오셨다면 <a href="/flyer/">교회 행사 전단지</a>나 <a href="/newyear/">송구영신·신년 예배 순서</a>부터 무료로 써 보세요. 이용권 코드는 <a href="/support.html#pass">후원 페이지</a>에서 입력해요.</p>
</main>"""
    html = br.page_head("교회 행사팩 1년 이용권 | 절기 자료를 우리 교회 이름으로 | 십자가로세로", desc, PATH, ld, extra_css=CSS)
    html += "\n" + body + "\n" + br.tail(JS)
    os.makedirs(os.path.join(ROOT, "church-pack"), exist_ok=True)
    with open(os.path.join(ROOT, "church-pack", "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- CHURCHPACK-START -->.*?<!-- CHURCHPACK-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- CHURCHPACK-START -->\n  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n"
             "    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n  <!-- CHURCHPACK-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


if __name__ == "__main__":
    build()
    update_sitemap()
    print("church-pack: /church-pack/index.html")
