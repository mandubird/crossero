# -*- coding: utf-8 -*-
"""검색 실험 X1·X2·X3 설정(2026-12-28 사전등록, 설명은 experiments.md, 그룹은 experiments_groups.csv).

여기 적힌 페이지만 '변경 그룹'이다. build_dictionary.py·build_guides.py가 이 파일을 읽어 같은 결과를 만든다.
실험이 끝날 때까지 이 페이지와 유지 그룹 페이지의 제목·본문·링크를 다른 일로 고치지 않는다.
이미 만들어진 HTML에 적용:  아래 ON_X1 등을 True로 바꾼 뒤 python3 seo_experiments.py apply x1 (또는 x2, x3, paul)
되돌리기:  해당 커밋을 git revert (실험마다 커밋이 하나씩이다)
"""
import html as _html
import os
import re
import sys
import urllib.parse as _up

ROOT = os.path.dirname(os.path.abspath(__file__))
esc = lambda s: _html.escape(s, quote=True)
BRAND = " | 십자가로세로"
# 켜진 실험만 생성기가 쓴다. 실험마다 커밋 하나가 이 줄과 HTML을 함께 바꾸므로, 그 커밋을 revert하면 둘 다 돌아온다.
ON_X1 = False

ON_X2 = False

ON_X3 = False

ON_PAUL = False

# ── X1 제목: <title>과 og:title만 바꾼다. h1·본문·설명·구조화 데이터는 그대로 ──
X1_GUIDES = {
    "john-3-16-explained": "요한복음 3장 16절 말씀과 뜻 - 세상·독생자·영생 풀이",
    "lords-prayer-explained": "주기도문 구절과 뜻 - 마태복음 6장 9~13절 한 구절씩 풀이",
    "ten-commandments-explained": "십계명(10계명) 순서와 뜻 - 열 가지 계명 한눈에 보기",
}
X1_BOOKS = ["book-ezekiel", "book-micah", "book-ezra", "book-colossians", "book-3-john", "book-philemon",
            "book-1-timothy", "book-2-john", "book-jude", "book-job", "book-daniel", "book-nehemiah", "book-ruth",
            "book-2-peter", "book-zechariah", "book-zephaniah", "book-1-kings", "book-2-timothy"]


def x1_book_title(e):
    """성경 책 요약: 모든 책이 같던 뒷말('핵심 내용·구절·핵심 메시지') 대신 그 책의 주제와 분량."""
    if not ON_X1 or e["slug"] not in X1_BOOKS:
        return None
    return f"{e['name']} 요약 - {e['sub']}, 총 {dict(e['facts'])['분량']} 내용과 배경{BRAND}"


def x1_guide_title(slug):
    t = X1_GUIDES.get(slug) if ON_X1 else None
    return t + BRAND if t else None


# ── X2 지명 → 활동지·지명 퍼즐 (본문 지도 바로 아래). 값: (활동지 본문, 지명 퍼즐 번호 또는 None) ──
#    지명 퍼즐은 그 지명이 낱말 목록에 실제로 있을 때만 넣는다.
X2 = {
    "ephesus": ("사도행전 19:1-20", "bib_110"),
    "capernaum": ("마가복음 1:21-34", "bib_110"),
    "laodicea": ("요한계시록 3:14-22", "bib_110"),
    "jordan-river": ("여호수아 3:1-17", None),
    "carmel": ("열왕기상 18:19-40", "bib_109"),
    "lystra": ("사도행전 14:8-18", None),
    "tyre": ("열왕기상 5:1-12", None),
    "haran": ("창세기 12:1-5", "bib_109"),
    "mount-sinai": ("출애굽기 19:1-25", "bib_109"),
    "bethel": ("창세기 28:10-22", "bib_109"),
    "cyprus": ("사도행전 13:4-12", "bib_110"),
    "jerusalem": ("사무엘하 5:6-10", None),
    "thyatira": ("요한계시록 2:18-29", None),
}


def ws_url(ref):
    m = re.match(r"^(.+?) (\d+)(?::(\d+)-(\d+))?$", ref)
    q = {"b": m.group(1), "c": m.group(2)}
    if m.group(3):
        q.update(vf=m.group(3), vt=m.group(4))
    return "/worksheet/?" + _up.urlencode(q)


def x2_html(slug, name):
    if not ON_X2 or slug not in X2:
        return ""
    ref, pz = X2[slug]
    out = (f'<a class="card" href="{esc(ws_url(ref))}" data-ga="dictionary_to_worksheet" data-ga-label="{esc(slug)}">'
           f'<b>🧩 {esc(ref)} 활동지</b><span>빈칸 채우기·단어 찾기 · 정답지 포함 A4</span></a>')
    if pz:
        era = "신약" if pz == "bib_110" else "구약"
        out += (f'<a class="card" href="/play.html?id={pz}" data-ga="dictionary_to_puzzle" data-ga-label="{esc(slug)}:place">'
                f'<b>🗺️ {era} 지명 퍼즐</b><span>{esc(name)} 등 성경 지명을 가로세로로 복습</span></a>')
    return f'<!--X2--><h2>수업·활동으로 이어 보기</h2><div class="cards">{out}</div><!--/X2-->'


# ── X3 가이드 → 이미 있는 활동지·퍼즐·도구 (본문 마지막 절 바로 아래) ──
def _ws(ref):
    unit = "" if ":" in ref else ("편" if ref.startswith("시편") else "장")
    return (ws_url(ref), f"🧩 {ref.replace('-', '~')}{unit} 활동지", "빈칸 채우기·단어 찾기 · 정답지 포함 A4 무료 인쇄", "guide_to_worksheet")


def _pz(pid, title):
    return (f"/play.html?id={pid}", f"✏️ {title} 퍼즐", "읽은 내용을 가로세로 낱말 퍼즐로 복습", "guide_to_puzzle")


def _tool(url, title, sub):
    return (url, title, sub, "guide_to_tool")


X3 = {
    "twelve-apostles-guide": [_pz("dis_155", "예수님의 열두 제자"), _ws("마태복음 10:1-8")],
    "how-to-read-the-psalms": [_pz("psa_045", "시편 ‘여호와는 나의 목자’"), _ws("시편 23")],
    "bible-memorization-methods": [_tool("/memorize/", "🧠 성경 암송 챌린지", "구절 가리기·순서 맞추기로 외우고 복습할 날까지"),
                                   _tool("/transcribe/", "✍️ 성경 필사 용지", "외울 본문을 쓰면서 익히는 A4 용지")],
    "how-to-do-qt-bible-meditation": [_tool("/quiet/", "🌿 1분 쉼 묵상", "말씀 한 구절을 천천히 읽어요"),
                                      _tool("/transcribe/", "✍️ 성경 필사 용지", "묵상할 본문을 A4에 따라 써요")],
    "david-life-overview": [_pz("cha_115", "인물 열전 ‘왕 다윗’"), _ws("사무엘상 17:40-50")],
    "how-to-start-reading-the-bible": [_tool("/reading/plans/", "📋 성경 읽기표 고르기", "분량과 기간에 맞는 표를 골라 인쇄"),
                                       _tool("/reading/check/", "✅ 통독 체크", "읽은 장을 눌러 표시해요")],
    "sunday-school-lesson-plan-guide": [_tool("/worksheet/", "🧩 성경 활동지 만들기", "공과 본문을 고르면 빈칸 채우기·단어 찾기 A4"),
                                        _tool("/teachers/", "🍎 교사 허브", "주일학교 수업에 쓰는 자료 모음")],
    "old-testament-timeline-overview": [_tool("/dictionary/timeline/", "⏳ 성경 연대표", "시대별 사건·인물·지명 한눈에"),
                                        _tool("/reading/plans/", "📋 성경 읽기표 고르기", "구약을 순서대로 읽을 표 고르기")],
    "genesis-overview": [_pz("gen_001", "창세기 ‘천지창조’"), _ws("창세기 1")],
    "small-group-bible-study-guide": [_tool("/meeting/", "🕯️ 10분 모임 키트", "학교·소그룹 기도모임용 무료 순서"),
                                      _tool("/worksheet/", "🧩 성경 활동지 만들기", "모임 본문으로 빈칸 채우기 A4")],
    "romans-overview": [_pz("rom_087", "로마서 ‘오직 의인은 믿음으로’"), _ws("로마서 8:28-39")],
    "bible-storytelling-for-children": [_ws("요나 1"), _pz("jon_063", "요나 ‘물고기 뱃속’")],
}


def _gcards(slug, items):
    return "".join(f'<a class="gcard" href="{esc(u)}" data-ga="{ga}" data-ga-label="{esc(slug)}"><b>{esc(t)}</b><span>{esc(s)}</span></a>'
                   for u, t, s, ga in items)


def x3_html(slug):
    if ON_X3 and slug in X3:
        return f'<!--X3--><h2>수업·활동으로 이어 보기</h2>{_gcards(slug, X3[slug])}<!--/X3-->'
    if ON_PAUL and slug == PAUL:
        return paul_html()
    return ""


# ── 실험 밖 고침: 바울 전도 여행 가이드의 '지도와 함께 읽기' 절에 지도 링크가 하나도 없었다 ──
PAUL = "paul-missionary-journeys"


def paul_html():
    maps = [("paul-journey-1", "1차 전도 여행 지도"), ("paul-journey-2", "2차 전도 여행 지도"),
            ("paul-journey-3", "3차 전도 여행 지도"), ("paul-journey-rome", "로마 압송 항해 지도")]
    return ('<!--PAULMAP--><div class="rel">' + "".join(
        f'<a href="/dictionary/map/{s}.html" data-ga="guide_to_map" data-ga-label="{s}">🗺️ {t}</a>' for s, t in maps) + "</div><!--/PAULMAP-->")


# ── 만들어진 HTML에 적용(다른 곳은 한 글자도 건드리지 않음) ──
def _edit(path, fn):
    p = os.path.join(ROOT, path)
    s = open(p, encoding="utf-8", newline="").read()
    n = fn(s)
    assert n != s, f"바뀐 것이 없음(이미 적용?): {path}"
    open(p, "w", encoding="utf-8", newline="").write(n)
    return path


def _title(new):
    def f(s):
        s, a = re.subn(r"<title>.*?</title>", lambda m: f"<title>{esc(new)}</title>", s, count=1, flags=re.S)
        s, b = re.subn(r'<meta property="og:title" content="[^"]*">', lambda m: f'<meta property="og:title" content="{esc(new)}">', s, count=1)
        assert a == b == 1
        return s
    return f


def _before(anchor, block, nl="\n"):
    def f(s):
        assert s.count(anchor) == 1, (anchor, s.count(anchor))
        assert block not in s, "이미 적용됨"
        return s.replace(anchor, block + nl + anchor, 1)
    return f


def apply(which):
    import build_dictionary as bd
    done = []
    if which == "x1":
        done += [_edit(f"guide/{s}/index.html", _title(x1_guide_title(s))) for s in X1_GUIDES]
        done += [_edit(f"dictionary/{s}.html", _title(x1_book_title(bd.BY_SLUG[s]))) for s in X1_BOOKS]
    elif which == "x2":
        done += [_edit(f"dictionary/{s}.html", _before("<h2>함께 읽을 본문</h2>", x2_html(s, bd.BY_SLUG[s]["name"]))) for s in X2]
    elif which in ("x3", "paul"):
        import build_guides as bg
        arts = {a["slug"]: a for a in bg.load_articles()}
        for s in (X3 if which == "x3" else [PAUL]):
            # 본문 마지막 절의 끝 = 생성기가 만든 본문(secs) 문자열의 끝
            secs = bg.sections_html(arts[s])

            def f(t, secs=secs, s=s):
                assert t.count(secs) == 1, s
                assert x3_html(s) not in t, "이미 적용됨"
                return t.replace(secs, secs + x3_html(s), 1)
            done.append(_edit(f"guide/{s}/index.html", f))
    else:
        raise SystemExit("x1 | x2 | x3 | paul")
    lastmod(done)
    return done


def lastmod(paths, day="2026-12-28"):
    """제목·링크가 실제로 바뀐 페이지만 sitemap의 lastmod를 바꾼다."""
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8", newline="").read()
    for x in paths:
        u = "https://crossero.com/" + re.sub(r"index\.html$", "", x)
        s, n = re.subn(rf"(<loc>{re.escape(u)}</loc>\s*<lastmod>)[^<]*", rf"\g<1>{day}", s)
        assert n == 1, (u, n)
    open(p, "w", encoding="utf-8", newline="").write(s)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "apply":
        r = apply(sys.argv[2])
        print(f"{sys.argv[2]}: {len(r)}쪽"); print("\n".join(r))
    else:
        print(__doc__)
