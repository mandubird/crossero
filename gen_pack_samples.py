# -*- coding: utf-8 -*-
"""절기팩 '넣기 전/후' 견본 그림(2026-12-23) → images/samples/board-free.jpg, board-pack.jpg
실제 칭찬판 20칸 양식(teachers/stickers/index.html 의 <template id="tpl-p20">)에 글자만 넣어 그린다.
  무료: 교회 이름만 + 아래 십자가로세로 표시 / 절기팩: 이름·반·약속까지 넣고 표시 숨기기
실행: pip install cairosvg pillow, Pretendard 글꼴 설치(fontconfig) 뒤  python3 gen_pack_samples.py
칭찬판 양식(build_stickers.py)을 바꾸면 다시 돌린다."""
import io
import os
import re

import cairosvg
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "images", "samples")
SAMPLE = {"church": "○○교회", "name": "김하늘", "cls": "유년부 2반", "goal": "선생님과 간식 파티"}


def fill(t, vals, brand=True):
    for c, v in vals.items():
        t = re.sub(r'(<[^>]*class="' + c + r'"[^>]*>)[^<]*(</)', lambda m: m.group(1) + v + m.group(2), t)
    if not brand:
        t = re.sub(r'<[^>]*class="f-brand"[^>]*>.*?</text>', '', t, flags=re.S)
    return t


def render(svg, path, w=600):
    svg = svg.replace('width="210mm" height="297mm"', 'width="%d" height="%d"' % (w * 2, round(w * 2 * 297 / 210)))
    png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), background_color="white", url=ROOT + "/")
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im = im.resize((w, round(w * 297 / 210)), Image.LANCZOS)
    im.save(path, quality=84, optimize=True, progressive=True)


def main():
    s = open(os.path.join(ROOT, "teachers", "stickers", "index.html"), encoding="utf-8").read()
    t = re.search(r'<template id="tpl-p20">(.*?)</template>', s, re.S).group(1).strip()
    os.makedirs(OUT, exist_ok=True)
    render(fill(t, {"f-church": SAMPLE["church"], "f-name": "", "f-class": "", "f-goal": ""}), os.path.join(OUT, "board-free.jpg"))
    render(fill(t, {"f-church": SAMPLE["church"], "f-name": SAMPLE["name"], "f-class": SAMPLE["cls"], "f-goal": SAMPLE["goal"]}, brand=False),
           os.path.join(OUT, "board-pack.jpg"))
    print("images/samples/board-free.jpg, board-pack.jpg")


if __name__ == "__main__":
    main()
