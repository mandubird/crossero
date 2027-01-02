#!/usr/bin/env python3
"""
십자가로세로 매일 쇼츠 (2026-12-13 ~ 12-31) 생성 — 2026-12-12 추가.

요일마다 같은 형식이 돌아오게 만든다 (주 단위 반복):
  일  verse      주일 말씀 빈칸 1구절 (대림절·성탄 후 주일)        약 13초
  월  quiz3      성경 퀴즈 3문제 (generate_season.py와 같은 틀)      약 20초
  화  ox         헷갈리는 성탄·새해 상식 OX 3문제                    약 23초
  수  chooser    우리 교회에 맞는 자료 고르기 (성극·전단지·예배 순서) 약 14초
  목  quiz3      말씀 빈칸 퀴즈 3문제                                약 20초
  금  crossword  미니 가로세로 (십자가로세로 본업)                    약 17초
  토  quiz3/chooser  2027 성경 통독                                 약 14~20초

모든 형식이 0초부터 '무엇을 하는 영상인지'가 보이게 한다
(오호아재에서 첫 1초에 목표가 보이는 퀴즈가 계속 시청이 가장 높았음).
문제·제목·설명·태그·고정댓글·예약 시간은 daily_sets.json 에 있다.

사용법:
  python3 generate_daily.py                 # 전부
  python3 generate_daily.py d1213_verse     # 하나만
맥이 아닌 곳: CROSSERO_FONT=/경로/Pretendard-ExtraBold.otf
결과: output/daily/<id>.mp4, <id>_meta.txt
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

import generate_season as gs
from shorts_lib import (W, H, BRAND_TEXT, BRAND_URL, apply_brand_watermark, draw_badge,
                        draw_centered_text, get_font)

HERE = os.path.dirname(os.path.abspath(__file__))
# SHORTS_SETS=more 이면 more_sets.json → output/more (하루 2편 추가분, 2026-12-12)
# SHORTS_SETS=feb 이면 feb_sets.json → output/feb (2027-01-16~02-10, 한 장 정리 list·넌센스 reveal 형식 추가)
# SHORTS_SETS=extra 이면 extra_sets.json → output/extra (낮 12시 따로 넣는 소개 쇼츠, 2026-12-12)
_SET_NAME = os.environ.get("SHORTS_SETS", "daily")
SETS_PATH = os.path.join(HERE, f"{_SET_NAME}_sets.json")
OUT_DIR = os.path.join(HERE, "output", _SET_NAME)
FRAMES_DIR = os.path.join(HERE, "_frames", "daily")
SUB = gs.FPS_SUB


# ---------- 공통 ----------
def _bg(s):
    return Image.new("RGB", (W, H), tuple(s["bg"]))


def _badge(d, s, text=None):
    draw_badge(d, text or f"{s['theme']} · {s.get('badge', '몇 개 맞혀요?')}", 250, fill=s["accent"], font_size=54)


def _timer(d, s, cx, cy, r, remaining, progress, th=14, font=110):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline="#334155", width=th)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-90, end=-90 + 360 * (1 - progress), fill=s["accent"], width=th)
    d.text((cx, cy), str(remaining), font=get_font(font), fill="white", anchor="mm")


def _lines(d, text, y, size, fill="white", gap=18, maxw=W - 130):
    for line in text.split("\n"):
        y = draw_centered_text(d, line, y, get_font(size), fill=fill, max_width=maxw, line_gap=gap)
        y += 10
    return y


def _countdown(seq, cues, t, secs, make):
    """secs초 동안 째깍 소리와 함께 make(remaining, progress) 프레임을 넣는다."""
    for sec in range(secs, 0, -1):
        cues.append((t, "tick"))
        for i in range(SUB):
            prog = ((secs - sec) + i / SUB) / secs
            seq.append((make(sec, prog), 1.0 / SUB))
            t += 1.0 / SUB
    return t


def frame_result(s):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    y = draw_centered_text(d, s.get("result_title", "몇 개 맞혔어요?"), 640, get_font(100), fill="white")
    draw_centered_text(d, s.get("result_sub", "댓글로 0~3 숫자만 남겨 주세요"), y + 30, get_font(52), fill=s["accent"])
    ch = gs._char(330)
    if ch:
        img.paste(ch, ((W - ch.width) // 2, 1040), ch)
    gs.draw_end_line(d, s)
    return apply_brand_watermark(img)


def _tail(seq, t, s, with_result=True):
    # 2026-12-13: 흰 화면 광고 마무리를 없애고, 결과 화면 아래 작은 한 줄로 바꿈
    if with_result:
        seq.append((frame_result(s), gs.RESULT_SEC + gs.TAIL_SEC))
        return t + gs.RESULT_SEC + gs.TAIL_SEC
    seq.append((gs.frame_end(s), gs.LIGHT_END_SEC))
    return t + gs.LIGHT_END_SEC


# ---------- quiz3 (기존 틀 재사용) ----------
def seq_quiz3(s):
    seq, cues, t = [], [], 0.0
    for idx, q in enumerate(s["questions"]):
        t = _countdown(seq, cues, t, gs.THINK_SEC, lambda sec, p, idx=idx, q=q: gs.frame_question(s, idx, q, sec, p))
        cues.append((t, "ding"))
        seq.append((gs.frame_answer(s, idx, q), gs.ANSWER_SEC))
        t += gs.ANSWER_SEC
    return seq, cues, _tail(seq, t, s)


# ---------- ox ----------
def _ox_boxes(d, hi=None):
    for k, (label, col) in enumerate([("O", "#3b82f6"), ("X", "#ef4444")]):
        x0 = 150 + k * 420
        box = [x0, 860, x0 + 360, 1100]
        if hi is None or hi == label:
            d.rounded_rectangle(box, radius=40, fill=col)
            d.text(((box[0] + box[2]) / 2, 980), label, font=get_font(190), fill="white", anchor="mm")
        else:
            d.rounded_rectangle(box, radius=40, outline="#475569", width=8)
            d.text(((box[0] + box[2]) / 2, 980), label, font=get_font(200), fill="#475569", anchor="mm")


def frame_ox_q(s, idx, q, remaining, progress):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    gs._header(d, s, idx, len(s["questions"]))
    d.text((W / 2, 580), f"Q{idx + 1}", font=get_font(64), fill=s["accent"], anchor="mm")
    _lines(d, q["q"], 660, 68)
    _ox_boxes(d)
    _timer(d, s, W / 2, 1290, 80, remaining, progress, th=12, font=80)
    return apply_brand_watermark(img)


def frame_ox_a(s, idx, q):
    img = Image.new("RGB", (W, H), (10, 45, 28))
    d = ImageDraw.Draw(img)
    gs._header(d, s, idx, len(s["questions"]))
    draw_badge(d, "정답", 600, fill="#a7f3d0", text_color="#064e3b", font_size=56)
    col = "#3b82f6" if q["a"] == "O" else "#ef4444"
    d.ellipse([W / 2 - 150, 680, W / 2 + 150, 980], fill=col)
    d.text((W / 2, 830), q["a"], font=get_font(220), fill="white", anchor="mm")
    y = _lines(d, q["why"], 1040, 58, fill="white", gap=14)
    d.text((W / 2, y + 40), q["ref"] + (" (개역한글)" if q.get("bible", True) else ""), font=get_font(44), fill="#bbf7d0", anchor="mm")
    return apply_brand_watermark(img)


def seq_ox(s):
    seq, cues, t = [], [], 0.0
    for idx, q in enumerate(s["questions"]):
        t = _countdown(seq, cues, t, 4, lambda sec, p, idx=idx, q=q: frame_ox_q(s, idx, q, sec, p))
        cues.append((t, "ding"))
        seq.append((frame_ox_a(s, idx, q), 2.5))
        t += 2.5
    return seq, cues, _tail(seq, t, s)


# ---------- verse (주일 말씀 빈칸 1구절) ----------
def frame_verse_q(s, q, remaining, progress):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, f"{s['theme']} · 빈칸 맞혀 보세요")
    draw_centered_text(d, s["hook"], 340, get_font(44), fill="#e2e8f0")
    y = _lines(d, q["q"], 520, 74, gap=22)
    d.text((W / 2, y + 40), q["ref"], font=get_font(46), fill=s["accent"], anchor="mm")
    _timer(d, s, W / 2, max(y + 260, 1260), 110, remaining, progress)
    return apply_brand_watermark(img)


def frame_verse_a(s, q):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, f"정답: {q['a']}")
    y = _lines(d, q["full"], 430, 64, gap=20)
    d.text((W / 2, y + 30), q["ref"] + " (개역한글)", font=get_font(46), fill=s["accent"], anchor="mm")
    top = y + 110
    d.rounded_rectangle([110, top, W - 110, top + 230], radius=30, fill=(255, 255, 255))
    _lines_dark = q["note"]
    yy = top + 40
    for line in _lines_dark.split("\n"):
        yy = draw_centered_text(d, line, yy, get_font(46), fill="#0f172a", max_width=W - 300, line_gap=12) + 8
    return apply_brand_watermark(img)


def seq_verse(s):
    seq, cues, t = [], [], 0.0
    q = s["questions"][0]
    t = _countdown(seq, cues, t, 5, lambda sec, p: frame_verse_q(s, q, sec, p))
    cues.append((t, "ding"))
    seq.append((frame_verse_a(s, q), 4.5))
    t += 4.5
    return seq, cues, _tail(seq, t, s)


# ---------- chooser (우리 교회에 맞는 자료 고르기) ----------
def _cards(d, s, opts, hi=None):
    y = 640
    for i, o in enumerate(opts):
        box = [110, y, W - 140, y + 150]
        on = hi is None or hi == i
        d.rounded_rectangle(box, radius=34, fill=s["accent"] if hi == i else ((30, 41, 59) if on else (20, 26, 38)),
                            outline=s["accent"] if on else "#334155", width=6)
        tc = "#0f172a" if hi == i else ("white" if on else "#64748b")
        d.text((180, y + 75), "ABC"[i], font=get_font(70), fill=tc, anchor="mm")
        d.text((260, y + 75), o["label"], font=get_font(62), fill=tc, anchor="lm")
        y += 175
    return y


def frame_choose(s, remaining, progress):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, f"{s['theme']} · 골라 보세요")
    _lines(d, s["prompt"], 380, 78, gap=20)
    y = _cards(d, s, s["options"])
    _timer(d, s, W / 2, y + 110, 80, remaining, progress, th=12, font=80)
    return apply_brand_watermark(img)


def frame_pick(s, i):
    o = s["options"][i]
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, f"{s['theme']} · 골라 보세요")
    _cards(d, s, s["options"], hi=i)
    top = 330
    d.rounded_rectangle([90, top, W - 90, top + 270], radius=30, fill=(255, 255, 255))
    d.text((W / 2, top + 50), f"{'ABC'[i]}라면 이거 추천", font=get_font(40), fill="#64748b", anchor="mm")
    yy = draw_centered_text(d, o["pick"], top + 90, get_font(66), fill="#0f172a", max_width=W - 260, line_gap=10)
    draw_centered_text(d, o["detail"], yy + 18, get_font(44), fill="#334155", max_width=W - 260, line_gap=10)
    return apply_brand_watermark(img)


def seq_chooser(s):
    seq, cues, t = [], [], 0.0
    t = _countdown(seq, cues, t, 3, lambda sec, p: frame_choose(s, sec, p))
    for i in range(len(s["options"])):
        cues.append((t, "ding"))
        seq.append((frame_pick(s, i), 2.8))
        t += 2.8
    return seq, cues, _tail(seq, t, s, with_result=False)


# ---------- crossword (미니 가로세로) ----------
def _cells(s):
    cells = {}
    for w in s["words"]:
        for k, ch in enumerate(w["ans"]):
            rc = (w["r"], w["c"] + k) if w["dir"] == "가로" else (w["r"] + k, w["c"])
            if rc in cells and cells[rc] != ch:
                raise ValueError(f"{s['id']}: {rc} 글자 충돌 {cells[rc]} vs {ch}")
            cells[rc] = ch
    return cells


def _grid(d, s, show, flash=None):
    cells = _cells(s)
    rows = max(r for r, _ in cells) + 1
    cols = max(c for _, c in cells) + 1
    size = min(150, int((W - 200) / cols))
    x0 = (W - size * cols) / 2
    y0 = 430
    starts = {(w["r"], w["c"]): w["num"] for w in s["words"]}
    for (r, c), ch in cells.items():
        x, y = x0 + c * size, y0 + r * size
        fill = s["accent"] if flash and (r, c) in flash else "white"
        d.rectangle([x, y, x + size, y + size], fill=fill, outline="#0f172a", width=5)
        if (r, c) in starts:
            d.text((x + 10, y + 6), str(starts[(r, c)]), font=get_font(30), fill="#475569")
        if (r, c) in show:
            d.text((x + size / 2, y + size / 2 + 6), ch, font=get_font(int(size * 0.6)), fill="#0f172a", anchor="mm")
    return y0 + rows * size


def _clues(d, s, y):
    y += 40
    for w in s["words"]:
        txt = f"{w['dir']} {w['num']}. {w['clue']}"
        d.text((120, y), txt, font=get_font(44), fill="#e2e8f0")
        y += 66
    return y


def frame_cw_q(s, remaining, progress):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, f"{s['theme']} · 몇 칸 채워요?")
    draw_centered_text(d, s["hook"], 340, get_font(44), fill="#e2e8f0")
    y = _grid(d, s, show=set())
    y = _clues(d, s, y)
    _timer(d, s, W / 2, y + 90, 70, remaining, progress, th=10, font=70)
    return apply_brand_watermark(img)


def frame_cw_a(s, upto):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, f"{s['theme']} · 정답")
    draw_centered_text(d, s["hook"], 340, get_font(44), fill="#e2e8f0")
    show, flash = set(), set()
    for k, w in enumerate(s["words"][:upto + 1]):
        for i in range(len(w["ans"])):
            rc = (w["r"], w["c"] + i) if w["dir"] == "가로" else (w["r"] + i, w["c"])
            show.add(rc)
            if k == upto:
                flash.add(rc)
    y = _grid(d, s, show=show, flash=flash)
    w = s["words"][upto]
    y += 60
    d.text((W / 2, y), f"{w['dir']} {w['num']}. {w['ans']}", font=get_font(64), fill="white", anchor="mm")
    d.text((W / 2, y + 80), w["ref"] + (" (개역한글)" if w.get("bible", True) else ""), font=get_font(42), fill=s["accent"], anchor="mm")
    return apply_brand_watermark(img)


def seq_crossword(s):
    seq, cues, t = [], [], 0.0
    _cells(s)  # 충돌 검사
    t = _countdown(seq, cues, t, 7, lambda sec, p: frame_cw_q(s, sec, p))
    for k in range(len(s["words"])):
        cues.append((t, "ding"))
        seq.append((frame_cw_a(s, k), 1.6))
        t += 1.6
    return seq, cues, _tail(seq, t, s)


# ---------- chat (카톡 말풍선 인사 3개, 2026-12-12 추가) ----------
CHAT_PANEL = (178, 199, 217)      # 카톡 채팅방 배경 비슷한 회청색
CHAT_BUBBLE = (254, 229, 0)       # 노란 말풍선
CHAT_TOP, CHAT_BOTTOM = 560, 1140  # 워터마크(y 1152~1220, 오른쪽)를 피한다


def _wrap(d, text, font, maxw):
    """단어 단위로 줄바꿈하고, 한 단어가 너무 길면 글자 단위로 자른다."""
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if d.textlength(test, font=font) <= maxw:
            cur = test
            continue
        if cur:
            lines.append(cur)
        cur = ""
        for ch in word:
            if d.textlength(cur + ch, font=font) > maxw and cur:
                lines.append(cur)
                cur = ""
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def _chat_base(s, n, total):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, s.get("badge_full") or f"{s['theme']} · 복사해서 보내요")
    _lines(d, s["prompt"], 350, 66, gap=14)
    d.rounded_rectangle([70, CHAT_TOP, W - 70, CHAT_BOTTOM], radius=36, fill=CHAT_PANEL)
    d.text((W - 110, CHAT_TOP + 40), f"{n} / {total}", font=get_font(40), fill="#334155", anchor="rm")
    draw_centered_text(d, s.get("copy_line", "문구 복사: 검색창에 '십자가로세로 인사말'"), 1290, get_font(46), fill=s["accent"])
    return img, d


def _chat_label(d, m, n):
    f = get_font(40)
    txt = f"{n}. {m['label']}"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([110, CHAT_TOP + 14, 110 + tw + 48, CHAT_TOP + 70], radius=28, fill=(255, 255, 255))
    d.text((134, CHAT_TOP + 42), txt, font=f, fill="#0f172a", anchor="lm")


def frame_chat(s, i, typing):
    msgs = s["messages"]
    m = msgs[i]
    img, d = _chat_base(s, i + 1, len(msgs))
    _chat_label(d, m, i + 1)
    top = CHAT_TOP + 110
    if typing:
        d.rounded_rectangle([140, top, 400, top + 120], radius=40, fill=CHAT_BUBBLE)
        for k in range(3):
            cx = 205 + k * 65
            d.ellipse([cx - 16, top + 44, cx + 16, top + 76], fill="#78716c")
        return apply_brand_watermark(img)
    maxw = W - 2 * 140 - 2 * 44
    for size in (54, 50, 46, 42, 38):
        f = get_font(size)
        lines = _wrap(d, m["text"], f, maxw)
        lh = int(size * 1.42)
        if top + len(lines) * lh + 70 <= CHAT_BOTTOM - 20:
            break
    bw = max(d.textlength(l, font=f) for l in lines) + 88
    bh = len(lines) * lh + 60
    d.rounded_rectangle([140, top, 140 + bw, top + bh], radius=36, fill=CHAT_BUBBLE)
    d.polygon([(140, top + 40), (110, top + 30), (140, top + 70)], fill=CHAT_BUBBLE)
    y = top + 30
    for l in lines:
        d.text((184, y), l, font=f, fill="#1c1917")
        y += lh
    return apply_brand_watermark(img)


def seq_chat(s):
    seq, cues, t = [], [], 0.0
    for i, m in enumerate(s["messages"]):
        seq.append((frame_chat(s, i, True), 0.7))
        t += 0.7
        cues.append((t, "ding"))
        dur = round(min(5.5, 2.2 + len(m["text"]) / 25), 2)
        seq.append((frame_chat(s, i, False), dur))
        t += dur
    s.setdefault("result_title", "몇 번 보낼래요?")
    s.setdefault("result_sub", "댓글로 번호만 남겨 주세요")
    return seq, cues, _tail(seq, t, s)


# ---------- list / reveal (한 장 정리, 캡처용. 2027-01-02 추가) ----------
# list: 첫 화면부터 10줄이 다 보이고 한 줄씩 짚어 준다. reveal: 오른쪽 답이 '?'였다가 한 줄씩 열린다(넌센스).
PAPER, INK = (255, 251, 240), "#1f2937"


def _font_w(weight, size):
    """CROSSERO_FONT가 Pretendard-ExtraBold.otf면 같은 폴더의 다른 굵기를 쓴다. 없으면 기본 글꼴."""
    import shorts_lib
    p = shorts_lib._font_path().replace("ExtraBold", weight)
    from PIL import ImageFont
    return ImageFont.truetype(p if os.path.exists(p) else shorts_lib._font_path(), size)


def _balance(d, lines, font):
    """두 줄로 나뉠 때 끝 낱말 하나만 남지 않게 두 줄 길이를 비슷하게 맞춘다."""
    if len(lines) != 2:
        return lines
    ws = " ".join(lines).split(" ")
    cuts = [(" ".join(ws[:i]), " ".join(ws[i:])) for i in range(1, len(ws))]
    lim = max(d.textlength(l, font=font) for l in lines)
    return list(min((c for c in cuts if max(d.textlength(x, font=font) for x in c) <= lim),
                    key=lambda c: abs(d.textlength(c[0], font=font) - d.textlength(c[1], font=font)), default=lines))


def _list_layout(d, s):
    """줄마다 (칸 이름, 글)이 x 935 안, 표 높이 안에 들어가는 가장 큰 글자를 고른다."""
    top, bottom, left, right = s["_top"], 1395, 100, 935
    rows = s["rows"]
    for size in range(s.get("max_size", 50), 29, -2):
        fl, ft = _font_w("ExtraBold", size), _font_w("SemiBold", size)
        lw = max(d.textlength(r[0], font=fl) for r in rows)
        x1 = left + lw + 34
        if s["type"] == "reveal":                       # 답은 문제 아래가 아니라 오른쪽에
            aw = max(d.textlength(r[2], font=fl) for r in rows)
            wraps = [_wrap(d, r[1], ft, right - aw - 40 - x1) for r in rows]
        else:
            wraps = [_wrap(d, r[1], ft, right - x1) for r in rows]
        wraps = [_balance(d, w, ft) for w in wraps]
        lh = size * 1.28
        need = sum(len(w) * lh + 16 for w in wraps)
        if need <= bottom - top and max(len(w) for w in wraps) <= 2:
            break
    pad = min(34, (bottom - top - need) / len(rows))
    boxes, y = [], top
    for w in wraps:
        h = len(w) * lh + 16 + pad
        boxes.append((y, y + h))
        y += h
    return fl, ft, x1, right, wraps, lh, boxes


def frame_list(s, hi=None, shown=None, done=False):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([50, 190, 1030, 1500], radius=34, fill=PAPER)
    y = 236
    d.text((W / 2, y), s["kicker"], font=_font_w("Bold", 42), fill=s["pen"], anchor="ma")
    y += 62
    for line in s["sheet_title"].split("\n"):
        size = 84
        while d.textlength(line, font=get_font(size)) > 880:
            size -= 2
        d.text((W / 2, y), line, font=get_font(size), fill=INK, anchor="ma")
        y += int(size * 1.22)
    d.line([(100, y + 18), (980, y + 18)], fill=s["pen"], width=6)
    s["_top"] = y + 40
    fl, ft, x1, right, wraps, lh, boxes = _list_layout(d, s)
    for i, (r, lines, (a, b)) in enumerate(zip(s["rows"], wraps, boxes)):
        if hi == i:
            d.rounded_rectangle([76, a + 3, 1004, b - 3], radius=18, fill="#fde68a")
        elif i:
            d.line([(100, a), (980, a)], fill="#e7dfcd", width=2)
        cy = (a + b) / 2
        d.text((100, cy), r[0], font=fl, fill=s["pen"], anchor="lm")
        yy = cy - (len(lines) - 1) * lh / 2
        for l in lines:
            d.text((x1, yy), l, font=ft, fill=INK, anchor="lm")
            yy += lh
        if s["type"] == "reveal":
            if shown is not None and i >= shown:
                d.text((right, cy), "?", font=fl, fill="#9ca3af", anchor="rm")
            else:
                d.text((right, cy), r[2], font=fl, fill=s["pen"], anchor="rm")
    d.text((W / 2, 1452), s["foot_done"] if done else s["foot"], font=_font_w("Bold", 40), fill=s["pen"] if done else "#6b7280", anchor="mm")
    d.text((W / 2, 1545), gs.end_line(s), font=get_font(38), fill=(226, 232, 240), anchor="mm")
    d.text((W / 2, 150), BRAND_TEXT, font=get_font(36), fill=(226, 232, 240), anchor="mm")
    return img


def seq_list(s):
    seq, cues, t = [], [], 0.0
    n = len(s["rows"])
    if s["type"] == "reveal":
        for i in range(n):
            cues.append((t, "tick"))
            seq.append((frame_list(s, hi=i, shown=i), 1.5))
            t += 1.5
            cues.append((t, "ding"))
            seq.append((frame_list(s, hi=i, shown=i + 1), 0.8))
            t += 0.8
        seq.append((frame_list(s, shown=n, done=True), 2.5))
        return seq, cues, t + 2.5
    seq.append((frame_list(s), 1.2))
    t += 1.2
    for i, r in enumerate(s["rows"]):
        cues.append((t, "tick"))
        dur = round(max(0.9, min(1.7, 0.55 + len(r[1]) / 22)), 2)
        seq.append((frame_list(s, hi=i), dur))
        t += dur
    cues.append((t, "ding"))
    seq.append((frame_list(s, done=True), 2.5))
    return seq, cues, t + 2.5


# ---------- images (새해 이미지 고르기, 2026-12-12 추가) ----------
IMG_DIR = os.path.join(os.path.dirname(HERE), "images", "greetings")


def _load_img(key, w):
    im = Image.open(os.path.join(IMG_DIR, f"2027-{key}.jpg")).convert("RGB")
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def frame_img_grid(s, remaining, progress):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    _badge(d, s, s.get("hook") or f"{s['theme']} · 골라 보세요")
    _lines(d, s["prompt"], 340, 66, gap=14)
    tw, th, gap = 240, 300, 24
    rows = [s["items"][:3], s["items"][3:]]
    y = 530
    n = 0
    for row in rows:
        x = (W - (len(row) * tw + (len(row) - 1) * gap)) / 2
        for it in row:
            n += 1
            im = _load_img(it["key"], tw).crop((0, 0, tw, th))
            img.paste(im, (int(x), y))
            d.rounded_rectangle([x + 10, y + 10, x + 70, y + 70], radius=14, fill=s["accent"])
            d.text((x + 40, y + 41), str(n), font=get_font(44), fill="#0f172a", anchor="mm")
            x += tw + gap
        y += th + 18
    _timer(d, s, W / 2, 1300, 66, remaining, progress, th=10, font=66)
    return apply_brand_watermark(img)


def frame_img_one(s, i):
    it = s["items"][i]
    img = _bg(s)
    d = ImageDraw.Draw(img)
    draw_badge(d, f"{i + 1}. {it['name']}", 250, fill=s["accent"], font_size=54)
    im = _load_img(it["key"], 620)
    img.paste(im, ((W - im.width) // 2, 340))   # 340 ~ 1115, 워터마크(1152~) 위에서 끝남
    draw_centered_text(d, it["sub"], 1270, get_font(46), fill="#e2e8f0")
    return apply_brand_watermark(img)


def seq_images(s):
    seq, cues, t = [], [], 0.0
    t = _countdown(seq, cues, t, 3, lambda sec, p: frame_img_grid(s, sec, p))
    for i in range(len(s["items"])):
        cues.append((t, "ding"))
        seq.append((frame_img_one(s, i), 1.8))
        t += 1.8
    return seq, cues, _tail(seq, t, s)


# ---------- stickers (어린양 칭찬 스티커 소개, 2026-12-12 추가) ----------
STK_DIR = os.path.join(HERE, "assets", "stickers")


def _stk(n, w):
    im = Image.open(os.path.join(STK_DIR, f"lamb_{n:02d}.png")).convert("RGBA")
    return im.resize((w, w), Image.LANCZOS)


def frame_stk_hook(s):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    draw_badge(d, s["hook"], 250, fill=s["accent"], font_size=54)
    _lines(d, s["prompt"], 330, 66, gap=10)
    w, gap = 180, 12   # 3줄이 1125 안에서 끝나 워터마크(1152~)와 겹치지 않음
    x0 = (W - (4 * w + 3 * gap)) // 2
    for i in range(12):
        r, c = divmod(i, 4)
        im = _stk(i + 1, w)
        img.paste(im, (x0 + c * (w + gap), 548 + r * (w + gap)), im)
    return apply_brand_watermark(img)


def frame_stk_pair(s, i, g):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    draw_badge(d, f"{i + 1}. {g['name']}", 250, fill=s["accent"], font_size=56)
    _lines(d, g["when"], 350, 62, gap=12)
    w = 440
    x0 = (W - (2 * w + 40)) // 2
    for k, n in enumerate(g["n"]):
        im = _stk(n, w)
        img.paste(im, (x0 + k * (w + 40), 560), im)
    return apply_brand_watermark(img)


def frame_stk_boards(s):
    img = _bg(s)
    d = ImageDraw.Draw(img)
    draw_badge(d, s["boards_badge"], 250, fill=s["accent"], font_size=54)
    _lines(d, s["boards_text"], 340, 60, gap=12)
    h = 640
    ims = []
    for name in ["board_praise20", "board_att2027"]:
        b = Image.open(os.path.join(STK_DIR, name + ".png")).convert("RGB")
        ims.append(b.resize((int(b.width * h / b.height), h), Image.LANCZOS))
    gap = 40
    x = (W - sum(b.width for b in ims) - gap) // 2
    for b in ims:
        img.paste(b, (x, 500))
        x += b.width + gap
    return apply_brand_watermark(img)


def seq_stickers(s):
    seq, cues, t = [], [], 0.0
    cues.append((t, "ding"))
    seq.append((frame_stk_hook(s), 2.6))
    t += 2.6
    for i, g in enumerate(s["groups"]):
        cues.append((t, "ding"))
        seq.append((frame_stk_pair(s, i, g), 1.5))
        t += 1.5
    cues.append((t, "ding"))
    seq.append((frame_stk_boards(s), 2.4))
    t += 2.4
    return seq, cues, _tail(seq, t, s)


BUILDERS = {"quiz3": seq_quiz3, "ox": seq_ox, "verse": seq_verse, "chooser": seq_chooser, "crossword": seq_crossword,
            "chat": seq_chat, "images": seq_images, "stickers": seq_stickers,
            "list": seq_list, "reveal": seq_list}


def render(s):
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    seq, cues, total = BUILDERS[s["type"]](s)
    lines, last = [], None
    for i, (img, dur) in enumerate(seq):
        p = os.path.join(FRAMES_DIR, f"{s['id']}_{i:03d}.png")
        img.save(p)
        lines += [f"file '{p}'", f"duration {dur}"]
        last = p
    lines.append(f"file '{last}'")
    concat = os.path.join(FRAMES_DIR, f"{s['id']}_concat.txt")
    with open(concat, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    wav = os.path.join(FRAMES_DIR, f"{s['id']}.wav")
    gs.write_audio(wav, cues, total)
    out = os.path.join(OUT_DIR, f"{s['id']}.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat, "-i", wav,
        "-vf", f"scale={W}:{H}:flags=lanczos,format=yuv420p", "-r", "30",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out,
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for f in os.listdir(FRAMES_DIR):
        if f.startswith(s["id"] + "_") and f.endswith(".png"):
            os.remove(os.path.join(FRAMES_DIR, f))
    y = s["yt"]
    with open(os.path.join(OUT_DIR, f"{s['id']}_meta.txt"), "w", encoding="utf-8") as f:
        f.write(f"[제목]\n{y['title']}\n\n[설명]\n{y['description']}\n\n[태그]\n{', '.join(y['tags'])}\n\n"
                f"[고정댓글]\n{y['pinned_comment']}\n\n[예약 공개(한국시간)]\n{y['schedule_kst']}\n")
    return out, total


def main(only=None):
    with open(SETS_PATH, encoding="utf-8") as f:
        sets = json.load(f)
    for s in sets:
        if only and s["id"] != only:
            continue
        out, total = render(s)
        print(f"✅ {s['id']}  {s['type']}  {total:.1f}초  →  {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
