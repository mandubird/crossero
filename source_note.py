# -*- coding: utf-8 -*-
"""퍼즐 글의 성경 번역본 출처 한 줄(<!--SRC-->). 자동 발행(auto_publish_with_images.py)이 새 글에 넣고,
이미 발행된 글에는 `python3 source_note.py`로 넣거나 고친다(여러 번 돌려도 한 줄만 남음).

문구는 그 글의 힌트 구성에 맞춘다: 성구 빈칸 힌트(○ + 장절)는 개역한글 본문, 나머지는 십자가로세로가 쓴 설명."""
import glob
import html
import os
import re

BIBLE = "성경전서 개역한글판(대한성서공회)"
_REF = re.compile(r"\([^()]*[가-힣]\s?\d+(?::\d+(?:[-–]\d+)?|편|장)?\)\s*$")
_BLOCK = re.compile(r"<!--SRC-->.*?<!--/SRC-->\n?", re.S)
STYLE = "margin:-8px 0 28px;padding:12px 14px;background:#f8f9fa;border-radius:8px;font-size:14px;line-height:1.75;color:#556"


def note_html(hints):
    """hints: 힌트 문장 목록 → 출처 한 줄 HTML"""
    hints = [h for h in hints if h]
    verse = [h for h in hints if "○" in h and _REF.search(h)]
    own = [h for h in hints if h not in verse]
    if verse:
        t = f"📖 성경 본문: {BIBLE}. 빈칸(○)과 장절이 있는 힌트는 이 본문을 따르며, 긴 구절은 줄였습니다."
        if own:
            t += " 나머지 힌트는 성경 내용을 바탕으로 십자가로세로가 쓴 설명입니다."
    elif any(_REF.search(h) for h in hints):
        t = f"📖 이 퍼즐의 힌트는 성경 내용을 바탕으로 십자가로세로가 쓴 설명입니다. 괄호 안 장절은 {BIBLE}에서 확인할 수 있습니다."
    else:
        t = "📖 이 퍼즐의 힌트는 십자가로세로가 쓴 설명입니다. 사이트의 성경 본문은 " + BIBLE + "을 씁니다."
    return f'<!--SRC--><p class="src-note" style="{STYLE}">{t} <a href="/editorial-policy.html">콘텐츠 제작 원칙</a></p><!--/SRC-->\n'


def apply(s):
    s = _BLOCK.sub("", s)
    hints = [html.unescape(x) for x in re.findall(r'<div class="hint-item">\d+\. (.*?)</div>', s)]
    # 마지막 힌트 묶음(hints-section) 바로 뒤
    i = s.rfind('<div class="hints-section">')
    if not hints or i < 0:
        return s
    m = re.compile(r"</div>\s*</div>\s*</div>\s*\n").search(s, s.rfind('<div class="hint-item">'))
    if not m:
        return s
    return s[:m.end()] + note_html(hints) + s[m.end():]


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    n = 0
    for f in sorted(glob.glob(os.path.join(root, "posts", "*.html"))):
        s = open(f, encoding="utf-8").read()
        t = apply(s)
        if t != s:
            open(f, "w", encoding="utf-8").write(t)
            n += 1
    print(f"번역본 출처 한 줄: {n}개 글")


if __name__ == "__main__":
    main()
