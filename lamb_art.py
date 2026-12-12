# -*- coding: utf-8 -*-
"""어린양 캐릭터 그리기 (SVG 문자열). 기준 그림: 만두가 보낸 2027 어린양(images/stickers/lamb-2027.png).
크림색 양털 · 빨간 목도리 · 연두 포인트 · 진한 갈색 테두리 · 둥근 웃는 얼굴.
모두 코드로 그린 원본 그림이다(다른 캐릭터·이미지를 본뜨지 않음).

좌표: 머리 가운데가 (0,0), 머리 반지름 약 40, 발끝 약 y=80. lamb(pose=..., eyes=..., mouth=...)가 <g> 하나를 돌려준다."""
import math

INK = "#4a2a1f"      # 진한 갈색 테두리
WOOL = "#fdf1dc"     # 크림 양털
FACE = "#fff7ea"     # 얼굴
PINK = "#f6b3ad"     # 귀 안쪽
CHEEK = "#f59c97"    # 볼
MOUTH = "#e9686a"
TONGUE = "#f7a3a0"
RED = "#e23b3b"      # 목도리
RED2 = "#b92b2e"
GREEN = "#b7d67b"    # 연두 포인트
GREEN2 = "#8fb84f"
HOOF = "#5b3527"
SW = 3.6             # 테두리 굵기


def f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def cloud(circles, fill=WOOL, sw=SW):
    """둥근 털 뭉치: 원들을 먼저 테두리로, 그 위에 채움으로 그려 바깥 테두리만 남긴다."""
    a = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r + sw / 2)}" fill="{INK}"/>' for x, y, r in circles)
    b = "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r - sw / 2)}" fill="{fill}"/>' for x, y, r in circles)
    return a + b


def ring(cx, cy, rx, ry, a0, a1, n, r):
    out = []
    for i in range(n):
        t = math.radians(a0 + (a1 - a0) * i / (n - 1))
        out.append((cx + rx * math.cos(t), cy + ry * math.sin(t), r))
    return out


def ear(side):
    s = side
    return (f'<g transform="translate({f(-37 * s)},8) rotate({f(24 * s)})">'
            f'<ellipse rx="15.5" ry="9" fill="{FACE}" stroke="{INK}" stroke-width="{SW}"/>'
            f'<ellipse cx="{f(-2.5 * s)}" rx="9" ry="4.6" fill="{PINK}"/></g>')


def eyes(kind):
    if kind == "happy":   # ∩∩ 웃는 눈
        return "".join(f'<path d="M{f(x - 6)},12 q6,-7.5 12,0" fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/>' for x in (-14, 14))
    if kind == "closed":  # 기도: 아래로 감은 눈
        return "".join(f'<path d="M{f(x - 6)},10 q6,6 12,0" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>' for x in (-14, 14))
    if kind == "wink":
        return (f'<path d="M-20,12 q6,-7.5 12,0" fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/>'
                f'<ellipse cx="14" cy="9" rx="3.6" ry="4.6" fill="{INK}"/><circle cx="15.3" cy="7.4" r="1.4" fill="#fff"/>')
    # open: 동그란 눈
    return "".join(f'<ellipse cx="{x}" cy="9" rx="3.6" ry="4.6" fill="{INK}"/><circle cx="{f(x + 1.3)}" cy="7.4" r="1.4" fill="#fff"/>' for x in (-14, 14))


def mouth(kind):
    nose = f'<path d="M-3.2,15.5 q3.2,3 6.4,0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
    if kind == "open":
        return nose + (f'<path d="M-7,19 q7,12 14,0 z" fill="{MOUTH}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
                       f'<path d="M-3.6,25.2 q3.6,-3 7.2,0 q-3.6,2.6 -7.2,0z" fill="{TONGUE}"/>')
    if kind == "sing":
        return nose + f'<ellipse cx="0" cy="22.5" rx="4.6" ry="5.6" fill="{MOUTH}" stroke="{INK}" stroke-width="2.6"/>'
    # smile
    return nose + f'<path d="M-6,20 q3,4 6,0 q3,4 6,0" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'


def head(eye="happy", mth="open"):
    # 귀 → 얼굴 → 털모자(이마 위 둥근 털) → 눈·볼·입
    face = f'<ellipse cx="0" cy="9" rx="32" ry="26" fill="{FACE}" stroke="{INK}" stroke-width="{SW}"/>'
    cap = ring(0, -15, 30, 21, 158, 382, 11, 12) + [(-21, -5, 7.5), (-7, -7, 8), (7, -7, 8), (21, -5, 7.5), (0, -19, 22), (-15, -14, 13), (15, -14, 13)]
    cheeks = "".join(f'<ellipse cx="{x}" cy="22" rx="6.4" ry="4.4" fill="{CHEEK}" opacity=".85"/>' for x in (-21, 21))
    return ear(1) + ear(-1) + face + cloud(cap) + cheeks + f'<g transform="translate(0,3)">{eyes(eye)}{mouth(mth)}</g>'


def body():
    c = ring(0, 52, 23, 20, 0, 360, 11, 10.5)[:-1] + [(0, 52, 22)]
    legs = "".join(f'<rect x="{x - 6}" y="66" width="12" height="13" rx="5" fill="{HOOF}" stroke="{INK}" stroke-width="2.4"/>' for x in (-11, 11))
    return legs + cloud(c)


def scarf(tail=1):
    s = tail
    band = (f'<path d="M-24,27 q24,10 48,0 l1,8 q-25,11 -50,0 z" fill="{RED}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    tl = (f'<g transform="translate({f(-17 * s)},34) scale({s},1)">'
          f'<path d="M0,0 l-13,16 l7,4 l3,-5 l2,6 l6,-3 l-1,-6 l5,2 l4,-12 z" fill="{RED}" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
          f'<path d="M-3,4 l-6,8" stroke="{RED2}" stroke-width="2" stroke-linecap="round"/></g>')
    return band + tl


def arm(x, y, rot, s=1.0):
    return (f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(7.5 * s)}" ry="{f(11 * s)}" transform="rotate({f(rot)} {f(x)} {f(y)})" '
            f'fill="{WOOL}" stroke="{INK}" stroke-width="{SW}"/>')


ARMS = {  # 팔: (x, y, 회전)
    "down": [(-24, 50, 25), (24, 50, -25)],
    "front": [(-17, 44, 40), (17, 44, -40)],      # 앞으로 내민 두 팔(소품 들기) + 앞발
    "pray": [(-6, 41, 30), (6, 41, -30)],         # 두 손 모으기
    "up": [(-47, 18, -28), (47, 18, 28)],          # 만세(머리 옆으로)
    "wave": [(-24, 50, 25), (39, 34, 40)],         # 오른손 흔들기
    "raise": [(-24, 50, 25), (49, -4, 20)],        # 오른손 번쩍
    "hug": [(-17, 44, 50), (17, 44, -50)],          # 가슴에 안기 + 앞발
}


def paw(x, y):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="6.6" ry="5.8" fill="{WOOL}" stroke="{INK}" stroke-width="3"/>'


def lamb(pose="down", eye="happy", mth="open", tail=1, behind="", front="", paws=None):
    """behind: 몸 뒤 소품, front: 몸 앞 소품, paws: 소품을 잡은 앞발 위치(소품 위에 그림)."""
    a = ARMS[pose]
    out = [behind, body(), scarf(tail)]
    if pose == "down":
        out.append("".join(arm(*p) for p in a))
    elif pose in ("wave", "raise"):
        out.append(arm(*a[0]))
    elif pose in ("front", "hug"):
        out.append("".join(arm(*p) for p in a))
    out.append(head(eye, mth))
    if pose in ("pray", "up"):
        out.append("".join(arm(*p) for p in a))
    out.append(front)
    if pose in ("wave", "raise"):
        out.append(arm(*a[1]))
    for x, y in (paws or []):
        out.append(paw(x, y))
    return "<g>" + "".join(out) + "</g>"


# ---------- 소품 ----------
def star(cx, cy, r, fill="#ffd43b", sw=SW):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.46
        t = math.radians(-90 + 36 * i)
        pts.append(f"{f(cx + rr * math.cos(t))},{f(cy + rr * math.sin(t))}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'


def heart(cx, cy, s, fill="#f2607e", sw=SW):
    return (f'<path transform="translate({f(cx)},{f(cy)}) scale({f(s)})" d="M0,6 C-2,3 -10,-1 -10,-6 C-10,-10.5 -6.5,-13 -3.5,-13 C-1.7,-13 -0.5,-12 0,-10.5 '
            f'C0.5,-12 1.7,-13 3.5,-13 C6.5,-13 10,-10.5 10,-6 C10,-1 2,3 0,6 Z" fill="{fill}" stroke="{INK}" stroke-width="{f(sw / s)}" stroke-linejoin="round"/>')


def sparkle(cx, cy, r, fill="#ffd43b"):
    k = r * 0.28
    d = f"M{f(cx)},{f(cy - r)} Q{f(cx + k)},{f(cy - k)} {f(cx + r)},{f(cy)} Q{f(cx + k)},{f(cy + k)} {f(cx)},{f(cy + r)} Q{f(cx - k)},{f(cy + k)} {f(cx - r)},{f(cy)} Q{f(cx - k)},{f(cy - k)} {f(cx)},{f(cy - r)} Z"
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'


def dashes(cx, cy, color=GREEN, side=1):
    """기준 그림의 연두색 '반짝' 선 세 개."""
    s = side
    return (f'<g transform="translate({f(cx)},{f(cy)}) scale({s},1)" stroke="{INK}" stroke-width="2.2" fill="{color}" stroke-linejoin="round">'
            f'<rect x="-3" y="-14" width="6" height="12" rx="3" transform="rotate(-8)"/>'
            f'<rect x="7" y="-8" width="6" height="11" rx="3" transform="rotate(30 10 -3)"/>'
            f'<rect x="12" y="6" width="11" height="6" rx="3" transform="rotate(-10 17 9)"/></g>')


def badge(cx, cy, r):
    """'참 잘했어요' 꽃 모양 도장 + 체크."""
    petals = ring(cx, cy, r * 0.82, r * 0.82, 0, 360, 13, r * 0.32)[:-1] + [(cx, cy, r * 0.84)]
    chk = f'<path d="M{f(cx - r * .38)},{f(cy + r * .02)} l{f(r * .26)},{f(r * .28)} l{f(r * .5)},{f(-r * .52)}" fill="none" stroke="{INK}" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
    return cloud(petals, fill=GREEN, sw=3) + f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .6)}" fill="#fff8e1" stroke="{INK}" stroke-width="2.4"/>' + chk


def bible(cx, cy, w):
    h = w * 0.62
    x0, y0 = cx - w / 2, cy - h / 2
    pages = (f'<path d="M{f(cx)},{f(y0 + 4)} q{f(-w * .25)},-7 {f(-w / 2 + 2)},-1 v{f(h - 4)} q{f(w * .25)},-6 {f(w / 2 - 2)},1 z" fill="#fff" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
             f'<path d="M{f(cx)},{f(y0 + 4)} q{f(w * .25)},-7 {f(w / 2 - 2)},-1 v{f(h - 4)} q{f(-w * .25)},-6 {f(-w / 2 + 2)},1 z" fill="#fff" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>')
    cover = f'<path d="M{f(x0 - 2)},{f(y0 + 6)} v{f(h)} q{f(w / 4 + 2)},-5 {f(w / 2 + 2)},2 q{f(w / 4)},-7 {f(w / 2 + 2)},-2 v{f(-h)}" fill="{RED}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
    lines = "".join(f'<path d="M{f(cx + sgn * 4)},{f(y0 + 9 + i * 5.5)} h{f(sgn * (w / 2 - 10))}" stroke="#c9b8a6" stroke-width="1.8" stroke-linecap="round"/>' for sgn in (-1, 1) for i in range(3))
    mark = f'<path d="M{f(cx + w * .28)},{f(y0 + 2)} v{f(h * .55)} l3,-3 l3,3 v{f(-h * .55)}" fill="{GREEN}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
    return cover + pages + lines + mark


def puzzle_grid(cx, cy, s):
    """작은 가로세로 퍼즐판(십자가 모양 칸)."""
    cells = [(1, 0, "#fff"), (0, 1, "#fff"), (1, 1, "#ffd43b"), (2, 1, "#fff"), (1, 2, "#fff"), (1, 3, "#fff"), (2, 3, GREEN), (3, 1, GREEN), (2, 0, "#000")]
    out = []
    x0, y0 = cx - 2 * s, cy - 2 * s
    for c, r, col in cells:
        if col == "#000":
            continue
        out.append(f'<rect x="{f(x0 + c * s)}" y="{f(y0 + r * s)}" width="{f(s)}" height="{f(s)}" fill="{col}" stroke="{INK}" stroke-width="2.4"/>')
    out.append(f'<path d="M{f(x0 + 1.25 * s)},{f(y0 + 1.5 * s)} l{f(s * .2)},{f(s * .22)} l{f(s * .35)},{f(-s * .42)}" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def note(cx, cy, s=1, fill="#7c5cd6"):
    return (f'<g transform="translate({f(cx)},{f(cy)}) scale({f(s)})"><path d="M3,-14 v15" stroke="{INK}" stroke-width="2.6"/>'
            f'<path d="M3,-14 q6,1 8,6" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<ellipse cx="-1" cy="1.5" rx="5" ry="3.8" transform="rotate(-20 -1 1.5)" fill="{fill}" stroke="{INK}" stroke-width="2.2"/></g>')


def gift(cx, cy, s):
    return (f'<rect x="{f(cx - s)}" y="{f(cy - s * .7)}" width="{f(2 * s)}" height="{f(1.6 * s)}" rx="3" fill="#7cc4f0" stroke="{INK}" stroke-width="2.6"/>'
            f'<rect x="{f(cx - s * 1.12)}" y="{f(cy - s * 1.05)}" width="{f(2.24 * s)}" height="{f(s * .5)}" rx="3" fill="#a6daf7" stroke="{INK}" stroke-width="2.6"/>'
            f'<rect x="{f(cx - s * .2)}" y="{f(cy - s * 1.05)}" width="{f(s * .4)}" height="{f(s * 1.95)}" fill="{RED}" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{f(cx)},{f(cy - s * 1.05)} c-6,-9 -14,-4 -9,1 z M{f(cx)},{f(cy - s * 1.05)} c6,-9 14,-4 9,1 z" fill="{RED}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')


def flag(x, y, h, text_fill="#fff"):
    pole = f'<path d="M{f(x)},{f(y)} v{f(-h)}" stroke="{HOOF}" stroke-width="3.4" stroke-linecap="round"/>'
    cloth = f'<path d="M{f(x)},{f(y - h)} q14,-4 26,2 l-4,9 l4,9 q-12,-5 -26,-1 z" fill="{GREEN}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
    return pole + cloth + heart(x + 12, y - h + 12, 0.42, fill="#f2607e", sw=2)


def rays(cx, cy, r1, r2, n=7, a0=-160, a1=-20, color="#ffd43b"):
    out = []
    for i in range(n):
        t = math.radians(a0 + (a1 - a0) * i / (n - 1))
        out.append(f'<path d="M{f(cx + r1 * math.cos(t))},{f(cy + r1 * math.sin(t))} L{f(cx + r2 * math.cos(t))},{f(cy + r2 * math.sin(t))}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
    return "".join(out)
