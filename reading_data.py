# -*- coding: utf-8 -*-
"""성경통독 데이터: 66권 장 수와 2027년 1년 1독 계획표(절 수에 맞춘 균형 분배).
build_reading.py 가 가져다 쓴다. 장을 나누지 않고, 하루에 최소 1장 이상 읽도록 정한다."""
import datetime
from collections import Counter

from verse_lib import KO_BOOKS, load_text

START = datetime.date(2027, 1, 1)
DAYS = 365


def _books():
    t = load_text()
    cnt = Counter((b, c) for (b, c, v) in t)
    out = []
    for i, name in enumerate(KO_BOOKS, 1):
        n = max(c for (b, c) in cnt if b == i)
        assert all((i, c) in cnt for c in range(1, n + 1)), name
        out.append(dict(i=i, name=name, ch=n, nt=i > 39, verses=[cnt[(i, c)] for c in range(1, n + 1)]))
    return out


BOOKS = _books()
CHAPTERS = [(b["i"], c) for b in BOOKS for c in range(1, b["ch"] + 1)]   # 1189장, 전체 순서
OFFSET = {}
_o = 0
for _b in BOOKS:
    OFFSET[_b["i"]] = _o
    _o += _b["ch"]
TOTAL_CH = len(CHAPTERS)


def _plan():
    cum, s = [], 0
    for b in BOOKS:
        for v in b["verses"]:
            s += v
            cum.append(s)
    total = s
    ends, prev = [], -1
    for d in range(1, DAYS + 1):
        target = d * total / DAYS
        best = min(range(len(cum)), key=lambda k: abs(cum[k] - target))
        best = max(best, prev + 1)                       # 하루 최소 1장
        best = min(best, TOTAL_CH - 1 - (DAYS - d))      # 남은 날마다 1장은 남겨 둔다
        ends.append(best)
        prev = best
    ends[-1] = TOTAL_CH - 1
    return ends


ENDS = _plan()   # d일차(1부터)의 마지막 장(전체 순서 0부터)


def day_range(d):
    """d일차(1~365)의 (시작 장 인덱스, 끝 장 인덱스)."""
    s = 0 if d == 1 else ENDS[d - 2] + 1
    return s, ENDS[d - 1]


def label(s, e):
    """장 인덱스 구간을 '창세기 1–3장' 처럼 읽기 쉬운 글로 만든다. 책이 바뀌면 ' · '로 이어 붙인다."""
    parts = []
    bi, c = CHAPTERS[s]
    cur = [bi, c, c]
    for k in range(s + 1, e + 1):
        b2, c2 = CHAPTERS[k]
        if b2 == cur[0]:
            cur[2] = c2
        else:
            parts.append(tuple(cur))
            cur = [b2, c2, c2]
    parts.append(tuple(cur))
    out = []
    for b, a, z in parts:
        nm = KO_BOOKS[b - 1]
        full = BOOKS[b - 1]["ch"]
        if full == 1:
            out.append(nm)
        elif a == z:
            out.append(f"{nm} {a}장")
        else:
            out.append(f"{nm} {a}–{z}장")
    return " · ".join(out)


def day_date(d):
    return START + datetime.timedelta(days=d - 1)


if __name__ == "__main__":
    sizes = [ENDS[0] + 1] + [ENDS[i] - ENDS[i - 1] for i in range(1, DAYS)]
    vs = []
    for d in range(1, DAYS + 1):
        s, e = day_range(d)
        vs.append(sum(BOOKS[CHAPTERS[k][0] - 1]["verses"][CHAPTERS[k][1] - 1] for k in range(s, e + 1)))
    print("총 장", TOTAL_CH, "하루 장 수 min/max", min(sizes), max(sizes), "하루 절 수 min/max", min(vs), max(vs), "평균", round(sum(vs) / DAYS, 1))
    for d in (1, 2, 3, 100, 200, 300, 364, 365):
        s, e = day_range(d)
        print(d, day_date(d), label(s, e), vs[d - 1])
