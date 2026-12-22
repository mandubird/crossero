# -*- coding: utf-8 -*-
"""송구영신·신년 예배 순서와 대본 (/newyear/). 성탄 성극 대본(/christmas/)과 같은 형식.
실행: python3 build_newyear_service.py && python3 site_chrome.py   (site_chrome은 항상 마지막)
데이터: newyear_service_data.py"""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import esc, head, FOOTER, SITE, ROOT
from build_christmas import CSS as CX_CSS
from verse_lib import KO_BOOKS, load_text
from newyear_service_data import ITEMS, GROUPS, KIND_NAME
OG_IMG = SITE + "/images/og/newyear-service.png"  # 공유 미리보기(gen_og_newyear.py, 2026-12-23)

OUT = os.path.join(ROOT, "newyear")
BY = {x["slug"]: x for x in ITEMS}

CSS = CX_CSS.replace("</style>", """
.ord{width:100%;border-collapse:collapse;margin:12px 0;font-size:15px;background:#fff}
.ord th,.ord td{border:1px solid #e5e5e5;padding:9px 10px;text-align:left;vertical-align:top;line-height:1.7;word-break:keep-all}
.ord th{background:#fff7ed;color:#9a3412;font-size:13px}.ord td.t{white-space:nowrap;font-weight:700;color:#9a3412;width:64px}
.ord td.n{font-weight:700;width:130px}.ord td.w{color:#667;font-size:13.5px;width:110px}
.qlist li{margin:4px 0}
.ny-kind{display:inline-block;font-size:11.5px;font-weight:700;color:#fff;background:#16294f;border-radius:10px;padding:1px 8px;margin-right:6px;vertical-align:2px}
@media(max-width:600px){.ord,.ord tbody,.ord tr,.ord td{display:block;width:auto!important}.ord tr:first-child{display:none}
.ord tr{border:1px solid #e5e5e5;border-radius:10px;margin:8px 0;padding:6px 10px}.ord td{border:0;padding:2px 0}.ord td.t{display:inline-block;margin-right:8px}.ord td.n{display:inline-block}}
@media print{.ord{font-size:12.5px}.ord td,.ord th{padding:5px 7px}}
</style>""")


def tail():
    return FOOTER + '\n<script src="/ga-events.js"></script><script src="/subscribe.js"></script>\n</body>\n</html>\n'


def ldjson(*objs):
    return "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + "</script>\n" for x in objs)


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def faq_html(faq):
    return '<h2>자주 묻는 질문</h2><div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq) + "</div>"


def item_faq(x):
    if x.get("faq"):
        return x["faq"]
    k = x["kind"]
    f = [(f"{x['title']}은 몇 분 걸리나요?", f"약 {x['minutes']}분이며 대상은 {x['age']}, 인원은 {x['cast_n']}입니다.")]
    if k == "reading":
        f.append(("어떤 성경 번역을 쓰나요?", "저작권이 만료된 개역한글판 본문을 그대로 나누어 읽습니다. 교회에서 쓰는 개역개정판으로 바꿔 읽으셔도 됩니다."))
        f.append(("예배 어느 순서에 넣으면 좋나요?", "성경 봉독 순서에 넣거나, 예배로 부름이나 설교 직전에 넣을 수 있습니다."))
    elif k == "confess":
        f.append(("이 고백문은 교독문인가요?", "찬송가에 실린 교독문이 아니라 십자가로세로가 성경 말씀을 바탕으로 쓴 고백문입니다. 인도자와 회중이 교독문처럼 주고받으며 읽으면 됩니다."))
        f.append(("문구를 바꿔도 되나요?", "네. 교회 형편과 올해 있었던 일에 맞게 고쳐 쓰셔도 됩니다."))
    else:
        f.append(("성경에 없는 대사가 있나요?", "있습니다. 스킷의 상상 대사는 ✱ 표시로 구별했고, 인용한 성경 구절은 개역한글 본문 그대로입니다."))
        f.append(("소품은 무엇을 준비하나요?", ", ".join(x["props"]) + " 정도면 충분합니다."))
    f.append(("인쇄해서 써도 되나요?", "교회·주일학교·가정에서의 비상업적 사용은 자유롭게 인쇄해 쓰셔도 됩니다. 판매나 재배포는 하지 말아 주세요."))
    return f


def card(x):
    return (f'<a class="cx-card" href="/newyear/{x["slug"]}.html" data-ga="newyear_item" data-ga-label="{x["slug"]}"><span class="ny-kind">{KIND_NAME[x["kind"]]}</span>'
            f'<b>{esc(x["title"])}</b><em>{x["minutes"]}분 · {esc(x["cast_n"])}</em><span>{esc(x["sub"])} — {esc(x["summary"][:68])}…</span></a>')


HUB_FAQ = [
    ("송구영신예배와 신년예배 순서를 그대로 써도 되나요?", "네. 교회마다 사정이 다르니 시간표와 순서를 고쳐서 주보나 진행표로 인쇄해 쓰시면 됩니다. 교회·주일학교·가정에서의 비상업적 사용은 자유롭고, 판매나 재배포는 하지 말아 주세요."),
    ("송구영신예배에 어울리는 짧은 연극이나 스킷이 있나요?", "4분짜리 스킷 '열두 장의 달력'은 한 해를 돌아보는 송구영신예배에, '새해 결심 가게'는 청소년·청년부 신년예배나 신년 첫 모임에 맞습니다. 상상 대사는 ✱ 표시로 성경과 구별했습니다."),
    ("성경 낭독 대본은 어떻게 쓰나요?", "개역한글 본문을 배역별로 나누어 두었습니다. 맡은 부분만 소리 내어 읽으면 3~4분 안에 성경 봉독 순서를 함께 드릴 수 있습니다."),
    ("가정에서 드리는 신년예배 순서도 있나요?", "네. 가정 신년예배 순서(15분)는 1월 1일 아침이나 설날에 온 가족이 시편 121편을 읽고 감사와 소망을 나누고 서로 축복하는 순서입니다."),
    ("이 자료는 어디서 가져온 건가요?", "십자가로세로가 교회에서 흔히 드리는 송구영신·신년예배 순서를 바탕으로 직접 정리하고 썼습니다. 성경 본문은 저작권이 만료된 개역한글판입니다."),
]


def render_hub():
    path = "/newyear/"
    title = "송구영신예배 순서 · 신년예배 순서와 대본 - 낭독·고백문·스킷 무료 | 십자가로세로"
    desc = "송구영신예배 순서 예시(75분), 신년감사예배 순서, 가정 신년예배 순서와 함께 시편 90편·예레미야애가 3장·이사야 43장·요한계시록 21장 낭독 대본, 감사와 결단의 고백문, 3~4분 송구영신 스킷 대본을 무료로 인쇄해 쓰세요."
    ld = ldjson({"@context": "https://schema.org", "@type": "CollectionPage", "name": "송구영신·신년 예배 순서와 대본 모음", "description": desc, "inLanguage": "ko", "url": SITE + path,
                 "hasPart": [{"@type": "CreativeWork", "name": x["title"], "url": f"{SITE}/newyear/{x['slug']}.html"} for x in ITEMS]},
                {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "송구영신·신년 예배", "item": SITE + path}]},
                faq_ld(HUB_FAQ))
    out = [head(title, desc, path, ld, image=OG_IMG).replace("</head>", CSS + "\n</head>", 1), '<main class="wrap">']
    out.append('<div class="crumb"><a href="/">홈</a> › 송구영신·신년 예배</div>')
    out.append('<h1>🎆 송구영신·신년 예배 순서와 대본</h1><div class="sub">12월 31일 밤부터 새해 첫 주일까지 바로 쓰는 자료</div>')
    out.append('<div class="summary">송구영신예배와 신년감사예배, 가정 신년예배의 순서 예시를 시간표로 정리하고, 예배 안에서 함께 읽을 성경 낭독 대본, 인도자와 회중이 주고받는 고백문, 3~4분 스킷 대본을 모았습니다. 모두 교회 사정에 맞게 고쳐서 무료로 인쇄해 쓰실 수 있습니다.</div>')
    out.append('<a class="cta" href="/newyear/watchnight-order.html" data-ga="newyear_cta_order">🕛 송구영신예배 순서 바로 보기<small>밤 10시 50분 시작 · 카운트다운 · 말씀 뽑기 · 서로 축복까지</small></a>')
    out.append('<a class="cta" href="/verse/new-year/guide/" style="background:linear-gradient(135deg,#16294f,#2c4a8a)" data-ga="newyear_cta_guide">🎴 새해 말씀 뽑기 진행 가이드<small>말씀카드 수량 계산 · 30분 진행 순서 · 무료 인쇄</small></a>')
    out.append('<a class="cta" href="/flyer/?e=newyear" style="background:linear-gradient(135deg,#7c3aed,#5b21b6)" data-ga="newyear_cta_flyer">🖨️ 송구영신예배 안내 전단지<small>교회 이름만 바꿔 주보 삽입용·A4로 인쇄</small></a>')
    out.append('<a class="cta" href="/greetings/new-year/" style="background:linear-gradient(135deg,#c2410c,#9a3412)" data-ga="newyear_cta_greet">💌 2027 새해 인사말 모음<small>목사님·성도·가족에게 보낼 문구 복사 · 양띠 새해 이미지</small></a>')
    for g, slugs in GROUPS:
        out.append(f"<h2>{esc(g)}</h2>")
        out.extend(card(BY[s]) for s in slugs)
    out.append('<div class="note2">스킷의 ✱ 표시는 성경에 없는 상상 대사입니다. 고백문과 스킷은 십자가로세로가 썼고, 성경 본문은 개역한글판입니다. 교회·주일학교·가정에서 비상업적으로 인쇄해 쓰실 수 있고, 판매나 재배포는 하지 말아 주세요.</div>')
    out.append('<h2>함께 보면 좋은 자료</h2><div class="cards">'
               '<a class="card" href="/verse/new-year/"><b>🎴 새해 말씀 뽑기</b><span>말씀카드 뽑기와 인쇄</span></a>'
               '<a class="card" href="/verse/new-year/countdown/"><b>⏳ 송구영신 카운트다운</b><span>자정 예배 화면용</span></a>'
               '<a class="card" href="/reading/church/"><b>⛪ 교회 새해 통독 꾸러미</b><span>통독표·진도 벽보·참여표</span></a>'
               '<a class="card" href="/christmas/"><b>🎭 성탄 성극 대본</b><span>19편</span></a></div>')
    out.append(faq_html(HUB_FAQ))
    out.append("</main>")
    out.append(tail())
    return "\n".join(out)


def render_item(x, text, bidx):
    path = f"/newyear/{x['slug']}.html"
    k = x["kind"]
    title = f"{x['title']} ({x['minutes']}분, {x['age']}) - 송구영신·신년 예배 | 십자가로세로"
    desc = f"{x['title']} - {x['summary']}"[:150]
    faq = item_faq(x)
    ld = ldjson({"@context": "https://schema.org", "@type": "CreativeWork", "name": x["title"], "description": x["summary"], "inLanguage": "ko",
                 "learningResourceType": KIND_NAME[k], "audience": {"@type": "Audience", "audienceType": x["age"]}, "timeRequired": f"PT{x['minutes']}M",
                 "isAccessibleForFree": True, "author": {"@type": "Organization", "name": "십자가로세로"}, "url": SITE + path},
                {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "송구영신·신년 예배", "item": SITE + "/newyear/"},
                    {"@type": "ListItem", "position": 3, "name": x["title"], "item": SITE + path}]},
                faq_ld(faq))
    out = [head(title, desc, path, ld, image=OG_IMG).replace("</head>", CSS + "\n</head>", 1), '<main class="wrap">']
    out.append(f'<div class="crumb"><a href="/">홈</a> › <a href="/newyear/">송구영신·신년 예배</a> › {esc(x["title"])}</div>')
    icon = {"order": "🕛", "reading": "📖", "confess": "🙏", "skit": "🎭"}[k]
    out.append(f'<h1>{icon} {esc(x["title"])}</h1><div class="sub">{esc(x["sub"])}</div>')
    out.append(f'<div class="summary">{esc(x["summary"])}</div>')
    who = "맡는 사람" if k == "order" else "인원"
    out.append(f'<div class="cx-meta"><div><b>대상</b>{esc(x["age"])}</div><div><b>소요 시간</b>약 {x["minutes"]}분</div><div><b>{who}</b>{esc(x["cast_n"])}</div><div><b>성경 본문</b>{esc(", ".join(r for r, _ in x["refs"]))}</div></div>')
    out.append(f'<div class="btnrow"><button class="pbtn" onclick="window.print()" data-ga="newyear_print" data-ga-label="{x["slug"]}">🖨️ {"순서지" if k == "order" else "대본"} 인쇄하기</button></div>')
    if k != "order":
        out.append(("<h2>읽는 사람</h2><p>" if k in ("reading", "confess") else "<h2>등장 인물</h2><p>") +
                   " ".join(f'<span style="display:inline-block;background:#f1f6ff;border-radius:14px;padding:3px 11px;margin:3px 3px 3px 0;font-size:14px">{esc(c)}</span>' for c in x["cast"]) + "</p>")
    out.append("<h2>준비물</h2><ul>" + "".join(f"<li>{esc(p)}</li>" for p in x["props"]) + "</ul>")
    if k == "order":
        out.append("<h2>순서</h2>")
        rows = "".join(f'<tr><td class="t">{esc(t)}</td><td class="n">{esc(n)}</td><td>{esc(d)}</td><td class="w">{esc(w)}</td></tr>' for t, n, d, w in x["rows"])
        out.append(f'<table class="ord"><tr><th>시간</th><th>순서</th><th>내용</th><th>맡는 사람</th></tr>{rows}</table>')
        out.append('<div class="note2">시간은 예시입니다. 교회 사정에 맞게 순서를 빼거나 바꿔 쓰세요. 아래 낭독 대본과 고백문을 순서 안에 그대로 넣을 수 있습니다.</div>')
    else:
        out.append("<h2>대본</h2>")
        if k == "reading":
            out.append('<div class="note2">성경 본문(개역한글)을 그대로 나누어 읽는 낭독 대본입니다. 맡은 부분만 소리 내어 읽습니다.</div>')
            rows = []
            for sp, book, c, v1, v2 in x["reading"]:
                body = " ".join(text[(bidx[book], c, v)] for v in range(v1, v2 + 1) if (bidx[book], c, v) in text)
                assert body, (x["slug"], book, c, v1)
                rows.append(f'<div class="ln"><span class="sp">{esc(sp)}</span><span class="tx">{esc(body)} <span style="color:#9aa5b1;font-size:12px">({esc(book)} {c}:{v1}' + (f"-{v2}" if v2 != v1 else "") + ')</span></span></div>')
        else:
            if k == "skit":
                out.append('<div class="note2">✱ 표시는 성경에 없는 상상 대사입니다. 공연 전에 성경 본문과 상상 부분을 구별해 소개해 주세요.</div>')
            else:
                out.append('<div class="note2">십자가로세로가 성경 말씀을 바탕으로 쓴 고백문입니다. 인도자와 회중이 교독문처럼 주고받으며 읽습니다.</div>')
            rows = []
            for ln in x["lines"]:
                sp, tx = ln[0], ln[1]
                fic = len(ln) > 2 and ln[2] is True
                cls = "ln dir" if sp == "지문" else "ln"
                rows.append(f'<div class="{cls}"><span class="sp">{esc(sp)}</span><span class="tx">{esc(tx)}' + ('<span class="fic">✱</span>' if fic else "") + "</span></div>")
        out.append('<div class="script">' + "".join(rows) + "</div>")
    if x.get("questions"):
        out.append("<h2>함께 나눌 질문</h2><ul class=\"qlist\">" + "".join(f"<li>{esc(q)}</li>" for q in x["questions"]) + "</ul>")
    out.append("<h2>진행 팁</h2><ul>" + "".join(f"<li>{esc(t)}</li>" for t in x["tips"]) + "</ul>")
    out.append("<h2>함께 읽을 성경</h2><ul>" + "".join(f"<li><b>{esc(r)}</b> — {esc(n)}</li>" for r, n in x["refs"]) + "</ul>")
    rl = x.get("related_links") or [("/verse/new-year/", "🎴 새해 말씀 뽑기"), ("/newyear/watchnight-order.html", "🕛 송구영신예배 순서"), ("/flyer/?e=newyear", "🖨️ 송구영신 안내 전단지")]
    out.append("<h2>함께 쓰면 좋은 자료</h2><div class=\"cards\">" + "".join(
        f'<a class="card" href="{h}" data-ga="newyear_related" data-ga-label="{x["slug"]}"><b>{esc(t)}</b></a>' for h, t in rl) + "</div>")
    others = [o for o in ITEMS if o["slug"] != x["slug"] and o["kind"] != x["kind"]][:4]
    out.append("<h2>다른 송구영신·신년 자료</h2><div class=\"cards\">" + "".join(
        f'<a class="card" href="/newyear/{o["slug"]}.html"><b>{esc(o["title"])}</b><span>{o["minutes"]}분 · {KIND_NAME[o["kind"]]}</span></a>' for o in others) + '</div><p><a href="/newyear/">전체 자료 보기 →</a></p>')
    out.append('<div class="note2">이 자료는 십자가로세로가 작성했습니다. 교회·주일학교·가정에서 비상업적으로 인쇄해 사용하실 수 있고, 판매나 재배포는 하지 말아 주세요. 성경 본문은 저작권이 만료된 개역한글판입니다.</div>')
    out.append(faq_html(faq))
    out.append("</main>")
    out.append(tail())
    return "\n".join(out)


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- NYSVC-START -->.*?<!-- NYSVC-END -->", "", s, flags=re.S)
    urls = ["/newyear/"] + [f"/newyear/{x['slug']}.html" for x in ITEMS]
    block = "\n  <!-- NYSVC-START -->\n" + "".join(
        f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{'0.8' if u == '/newyear/' else '0.7'}</priority>\n  </url>\n" for u in urls) + "  <!-- NYSVC-END -->\n"
    s = s.replace("</urlset>", block + "</urlset>")
    open(p, "w", encoding="utf-8").write(s)


def main():
    os.makedirs(OUT, exist_ok=True)
    text = load_text()
    bidx = {b: i + 1 for i, b in enumerate(KO_BOOKS)}
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(render_hub())
    for x in ITEMS:
        open(os.path.join(OUT, f"{x['slug']}.html"), "w", encoding="utf-8").write(render_item(x, text, bidx))
    update_sitemap()
    print("송구영신·신년 예배 자료 생성:", len(ITEMS) + 1, "쪽")


if __name__ == "__main__":
    main()
