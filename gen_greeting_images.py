# -*- coding: utf-8 -*-
"""2027 양띠(정미년) 새해 인사 이미지 생성. 실행: python3 gen_greeting_images.py
출력: images/greetings/2027-<이름>.jpg (1080x1350 세로, 카톡·DM용), 2027-<이름>_t.jpg (미리보기 540px),
      images/og/greetings.jpg (1200x630 공유 미리보기)
모든 그림은 이 스크립트가 직접 그린다(외부 사진·무료 이미지 없음 → 저작권 걱정 없음).
글꼴: 환경변수 GREET_FONT_DIR 에 Pretendard TTF(OFL, npm 'pretendard' 패키지 dist/public/static/alternative)가 있으면 그것,
      없으면 macOS AppleSDGothicNeo. 한자는 쓰지 않는다(글꼴에 없음).
말씀은 개역한글(BIBLE.csv)과 같은지 build_greetings.py 와 같은 방식으로 확인한다."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "images", "greetings")
FD = os.environ.get("GREET_FONT_DIR", "")
W, H = 1080, 1350
S = 2  # 2배로 그린 뒤 줄여서 테두리를 부드럽게

IMAGES = [  # 파일 이름, 제목(페이지 표시), 설명
    ("sheep", "귀여운 양과 새해 인사", "빨간 목도리를 두른 아기 양 · 친구·가족에게"),
    ("sunrise", "양떼 언덕의 해돋이", "새해 첫 해와 양떼 · 누구에게나"),
    ("card", "단정한 신년 카드", "격식 있는 인사 · 직장상사·거래처·어른께"),
    ("snow", "눈 내린 새 아침과 말씀", "예레미야애가 3:23 · 교회 식구·성도에게"),
    ("shepherd", "목자와 양, 시편 23편", "여호와는 나의 목자시니 · 교회 식구·가족에게"),
]


def font(size, w="Bold"):
    size = int(size * S)
    if FD:
        return ImageFont.truetype(os.path.join(FD, f"Pretendard-{w}.ttf"), size)
    idx = {"Light": 0, "Regular": 0, "Medium": 2, "SemiBold": 4, "Bold": 6, "ExtraBold": 8, "Black": 8}.get(w, 0)
    return ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", size, index=idx)


def canvas(top, bottom, mid=None):
    """세로 그라데이션 바탕."""
    im = Image.new("RGB", (W * S, H * S), top)
    px = ImageDraw.Draw(im)
    stops = [(0, top)] + ([mid] if mid else []) + [(1, bottom)]
    for y in range(H * S):
        t = y / (H * S - 1)
        for i in range(len(stops) - 1):
            (t0, c0), (t1, c1) = stops[i], stops[i + 1]
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0 or 1)
                c = tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3))
                px.line([(0, y), (W * S, y)], fill=c)
                break
    return im


def P(*v):
    return [int(x * S) for x in v]


def text_c(d, y, s, f, fill, spacing=0, shadow=None):
    """가운데 정렬 글자. y 는 글줄 위쪽(1배 좌표). 여러 줄이면 아래로 쌓는다. 마지막 줄 아래 y를 돌려준다."""
    y = y * S
    for line in s.split("\n"):
        bb = d.textbbox((0, 0), line, font=f)
        x = (W * S - (bb[2] - bb[0])) / 2 - bb[0]
        if shadow:
            d.text((x + 2 * S, y + 3 * S), line, font=f, fill=shadow)
        d.text((x, y), line, font=f, fill=fill)
        y += (f.size * 1.32) + spacing * S
    return y / S


def soft_circle(im, cx, cy, r, color, blur):
    layer = Image.new("RGBA", im.size, tuple(color[:3]) + (0,))
    ImageDraw.Draw(layer).ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S))
    im.paste(layer, (0, 0), layer)


def sheep(im, cx, cy, s, face=(246, 222, 200), scarf=(200, 38, 48), wool=(255, 255, 255), line=(214, 205, 196), flip=False, scarf_on=True, smile=True):
    """귀여운 양. (cx, cy)=몸 가운데, s=몸 반지름 정도."""
    d = ImageDraw.Draw(im)
    sx = -1 if flip else 1
    # 다리
    for lx in (-0.55, -0.22, 0.25, 0.58):
        x = cx + lx * s * sx
        d.rounded_rectangle(P(x - s * 0.09, cy + s * 0.25, x + s * 0.09, cy + s * 0.88), radius=int(s * 0.08 * S), fill=(88, 72, 66))
    # 몸 (구름 모양 털)
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        pts.append((cx + math.cos(a) * s * 0.78, cy + math.sin(a) * s * 0.48))
    r = s * 0.33
    for x, y in pts:
        d.ellipse(P(x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=line)
    d.ellipse(P(cx - s * 0.85 - 4, cy - s * 0.55 - 4, cx + s * 0.85 + 4, cy + s * 0.55 + 4), fill=line)
    for x, y in pts:
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=wool)
    d.ellipse(P(cx - s * 0.85, cy - s * 0.55, cx + s * 0.85, cy + s * 0.55), fill=wool)
    # 꼬리
    tx = cx - s * 1.02 * sx
    d.ellipse(P(tx - s * 0.16, cy - s * 0.28, tx + s * 0.16, cy + s * 0.04), fill=line)
    d.ellipse(P(tx - s * 0.13, cy - s * 0.25, tx + s * 0.13, cy + s * 0.01), fill=wool)
    # 머리
    hx, hy = cx + s * 0.78 * sx, cy - s * 0.38
    hr, hv = s * 0.4, s * 0.46
    # 귀
    for e in (-1, 1):
        ex = hx + e * hr * 1.05
        d.ellipse(P(ex - s * 0.24, hy - s * 0.16, ex + s * 0.24, hy + s * 0.06), fill=(226, 190, 165))
        d.ellipse(P(ex - s * 0.17, hy - s * 0.12, ex + s * 0.17, hy + s * 0.03), fill=(244, 177, 170))
    d.ellipse(P(hx - hr, hy - hv, hx + hr, hy + hv), fill=face)
    # 머리 위 털
    for ox, oy, rr in ((-0.2, -0.42, 0.17), (0.0, -0.5, 0.19), (0.2, -0.42, 0.17), (-0.08, -0.34, 0.14), (0.1, -0.34, 0.14)):
        x, y, q = hx + ox * s, hy + oy * s, rr * s
        d.ellipse(P(x - q - 3, y - q - 3, x + q + 3, y + q + 3), fill=line)
    for ox, oy, rr in ((-0.2, -0.42, 0.17), (0.0, -0.5, 0.19), (0.2, -0.42, 0.17), (-0.08, -0.34, 0.14), (0.1, -0.34, 0.14)):
        x, y, q = hx + ox * s, hy + oy * s, rr * s
        d.ellipse(P(x - q, y - q, x + q, y + q), fill=wool)
    # 눈·볼·입
    for e in (-1, 1):
        ex, ey = hx + e * s * 0.16, hy + s * 0.02
        d.ellipse(P(ex - s * 0.055, ey - s * 0.07, ex + s * 0.055, ey + s * 0.07), fill=(45, 35, 35))
        d.ellipse(P(ex - s * 0.012 + s * 0.015, ey - s * 0.045, ex + s * 0.028, ey - s * 0.005), fill=(255, 255, 255))
        bx = hx + e * s * 0.26
        d.ellipse(P(bx - s * 0.08, hy + s * 0.13, bx + s * 0.08, hy + s * 0.22), fill=(250, 170, 165))
    if smile:
        d.arc(P(hx - s * 0.08, hy + s * 0.1, hx + s * 0.08, hy + s * 0.24), 20, 160, fill=(120, 70, 60), width=int(max(2, s * 0.025) * S))
    # 빨간 목도리 (정미년 = 붉은 양)
    if scarf_on:
        nx, ny = hx - s * 0.05 * sx, hy + hv * 0.92
        d.rounded_rectangle(P(nx - s * 0.36, ny - s * 0.09, nx + s * 0.36, ny + s * 0.09), radius=int(s * 0.09 * S), fill=scarf)
        tail = [(nx - s * 0.12 * sx, ny), (nx - s * 0.30 * sx, ny + s * 0.42), (nx - s * 0.12 * sx, ny + s * 0.46), (nx + s * 0.02 * sx, ny + s * 0.05)]
        d.polygon([tuple(int(v * S) for v in p) for p in tail], fill=tuple(max(0, c - 25) for c in scarf))
        for k in range(3):
            fx = nx - s * (0.32 - 0.06 * k) * sx
            d.line(P(fx, ny + s * 0.43, fx - s * 0.02 * sx, ny + s * 0.53), fill=tuple(max(0, c - 25) for c in scarf), width=int(s * 0.03 * S))


def small_sheep(im, cx, cy, s, flip=False, wool=(255, 255, 255), face=(70, 58, 56), line=(190, 186, 190)):
    """멀리 있는 작은 양(풀 뜯는 옆모습)."""
    d = ImageDraw.Draw(im)
    sx = -1 if flip else 1
    for lx in (-0.45, 0.45):
        x = cx + lx * s
        d.rectangle(P(x - s * 0.08, cy + s * 0.2, x + s * 0.08, cy + s * 0.75), fill=face)
    for i in range(9):
        a = 2 * math.pi * i / 9
        x, y, r = cx + math.cos(a) * s * 0.62, cy + math.sin(a) * s * 0.36, s * 0.32
        d.ellipse(P(x - r - 2, y - r - 2, x + r + 2, y + r + 2), fill=line)
    for i in range(9):
        a = 2 * math.pi * i / 9
        x, y, r = cx + math.cos(a) * s * 0.62, cy + math.sin(a) * s * 0.36, s * 0.32
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=wool)
    d.ellipse(P(cx - s * 0.7, cy - s * 0.42, cx + s * 0.7, cy + s * 0.42), fill=wool)
    hx, hy = cx + s * 0.85 * sx, cy - s * 0.05
    d.ellipse(P(hx - s * 0.26, hy - s * 0.2, hx + s * 0.26, hy + s * 0.3), fill=face)
    d.ellipse(P(hx - s * 0.3 * sx - s * 0.12, hy - s * 0.18, hx - s * 0.3 * sx + s * 0.12, hy - s * 0.02), fill=face)


def stamp(d, y=1296, color=(120, 120, 130)):
    text_c(d, y, "십자가로세로 · crossero.com", font(20, "Medium"), color)


def hills(im, base, color, amp, seed, k=3):
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    ph = [rnd.random() * 6 for _ in range(k)]
    pts = [(0, H)]
    for x in range(0, W + 10, 10):
        y = base + sum(math.sin(x / (180 + 90 * i) + ph[i]) * amp / (i + 1) for i in range(k))
        pts.append((x, y))
    pts.append((W, H))
    d.polygon([(int(x * S), int(y * S)) for x, y in pts], fill=color)


def img_sheep():
    im = canvas((255, 244, 236), (232, 246, 240), (0.55, (255, 236, 232)))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for _ in range(26):  # 작은 별·눈송이
        x, y, r = rnd.randint(40, W - 40), rnd.randint(380, H - 220), rnd.choice((4, 5, 6))
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=rnd.choice([(255, 210, 120), (255, 190, 190), (190, 225, 210)]))
    text_c(d, 120, "2027", font(64, "Black"), (210, 52, 60))
    text_c(d, 205, "정미년 양띠 해", font(30, "SemiBold"), (150, 110, 100))
    text_c(d, 262, "새해 복\n많이 받으세요", font(88, "ExtraBold"), (64, 44, 40), spacing=-4)
    d.ellipse(P(240, 1040, 840, 1110), fill=(222, 232, 226))
    sheep(im, 520, 835, 250)
    d = ImageDraw.Draw(im)
    text_c(d, 1150, "복은 양껏 받으세요!", font(46, "Bold"), (210, 52, 60))
    stamp(d)
    return im


def img_sunrise():
    im = canvas((30, 40, 92), (255, 196, 140), (0.58, (240, 120, 120)))
    soft_circle(im, 540, 900, 330, (255, 210, 150, 150), 60)
    d = ImageDraw.Draw(im)
    d.ellipse(P(400, 760, 680, 1040), fill=(255, 238, 200))
    rnd = random.Random(3)
    for _ in range(60):
        x, y = rnd.randint(0, W), rnd.randint(0, 420)
        r = rnd.choice((1.5, 2, 2.5))
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    hills(im, 960, (120, 92, 120), 40, 1)
    hills(im, 1040, (84, 98, 92), 46, 2)
    hills(im, 1130, (52, 78, 64), 36, 5)
    for x, y, s, f in ((250, 1105, 34, False), (330, 1120, 28, True), (760, 1135, 36, True), (870, 1150, 30, False), (560, 1190, 40, False)):
        small_sheep(im, x, y, s, flip=f, line=(200, 196, 200))
    sheep(im, 840, 1175, 62, scarf=(214, 46, 56))
    d = ImageDraw.Draw(im)
    text_c(d, 120, "2027 정미년", font(36, "SemiBold"), (255, 226, 196))
    text_c(d, 190, "새해에도\n늘 평안하세요", font(84, "ExtraBold"), (255, 255, 255), spacing=-4, shadow=(20, 24, 60))
    text_c(d, 440, "새해 첫 해처럼 환한 날들이\n가득하시길 바랍니다", font(34, "Medium"), (255, 236, 220))
    stamp(d, color=(225, 235, 225))
    return im


def img_card():
    im = canvas((250, 245, 234), (246, 238, 222))
    d = ImageDraw.Draw(im)
    red, gold = (168, 32, 40), (188, 148, 70)
    d.rectangle(P(48, 48, W - 48, H - 48), outline=gold, width=int(5 * S))
    d.rectangle(P(66, 66, W - 66, H - 66), outline=gold, width=int(2 * S))
    for cx, cy in ((66, 66), (W - 66, 66), (66, H - 66), (W - 66, H - 66)):
        d.ellipse(P(cx - 14, cy - 14, cx + 14, cy + 14), fill=red)
    text_c(d, 150, "2027 정미년", font(32, "SemiBold"), gold)
    text_c(d, 215, "근하신년", font(118, "Black"), red)
    d.line(P(430, 400, 650, 400), fill=gold, width=int(3 * S))
    text_c(d, 440, "새해 복 많이 받으십시오", font(52, "Bold"), (52, 40, 36))
    text_c(d, 540, "지난 한 해 베풀어 주신 마음에\n깊이 감사드립니다.\n새해에도 늘 건강하시고\n뜻하시는 일 모두 이루시길 바랍니다.", font(34, "Regular"), (80, 70, 64), spacing=6)
    # 아래 양 (단정하게, 금색 털 테두리)
    sheep(im, 540, 1050, 130, wool=(255, 252, 244), line=gold, face=(244, 224, 204), scarf=red)
    d = ImageDraw.Draw(im)
    stamp(d, 1232, color=(160, 140, 110))
    return im


def tree(d, x, base, h, col, snow):
    for k in range(4):
        w = h * (0.42 - k * 0.08)
        top = base - h * (0.28 + k * 0.2)
        bot = base - h * (0.0 + k * 0.2)
        d.polygon([(int(x * S), int((top - h * 0.12) * S)), (int((x - w) * S), int(bot * S)), (int((x + w) * S), int(bot * S))], fill=col)
        d.polygon([(int(x * S), int((top - h * 0.12) * S)), (int((x - w * 0.5) * S), int((top + (bot - top) * 0.45) * S)), (int((x + w * 0.5) * S), int((top + (bot - top) * 0.45) * S))], fill=snow)
    d.rectangle(P(x - h * 0.04, base, x + h * 0.04, base + h * 0.08), fill=(90, 70, 60))


def img_snow():
    im = canvas((178, 210, 236), (250, 236, 220), (0.6, (226, 232, 246)))
    soft_circle(im, 540, 640, 260, (255, 236, 200, 170), 50)
    d = ImageDraw.Draw(im)
    d.ellipse(P(470, 570, 610, 710), fill=(255, 246, 226))
    hills(im, 760, (196, 208, 228), 60, 11)
    hills(im, 860, (226, 234, 244), 40, 12)
    d = ImageDraw.Draw(im)
    for x, h in ((120, 260), (210, 200), (300, 160), (790, 180), (880, 250), (975, 210)):
        tree(d, x, 980, h, (52, 96, 88), (250, 252, 255))
    hills(im, 1010, (255, 255, 255), 24, 13)
    small_sheep(im, 640, 1060, 40, flip=True, line=(205, 210, 220))
    small_sheep(im, 760, 1080, 30, line=(205, 210, 220))
    d = ImageDraw.Draw(im)
    rnd = random.Random(21)
    for _ in range(90):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H - 60), rnd.choice((3, 4, 5, 6))
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    text_c(d, 110, "새 아침, 새 소망", font(80, "ExtraBold"), (34, 58, 96))
    text_c(d, 225, "2027년 새해 복 많이 받으세요", font(36, "SemiBold"), (70, 92, 126))
    d.rounded_rectangle(P(110, 1110, W - 110, 1270), radius=int(28 * S), fill=(255, 255, 255))
    text_c(d, 1140, "이것이 아침마다 새로우니\n주의 성실이 크도소이다", font(36, "Bold"), (40, 58, 90), spacing=-2)
    text_c(d, 1238, "예레미야애가 3:23", font(24, "Medium"), (110, 120, 140))
    stamp(d, 1302, color=(120, 128, 146))
    return im


def img_shepherd():
    im = canvas((214, 236, 250), (246, 236, 206), (0.55, (236, 244, 230)))
    soft_circle(im, 850, 560, 120, (255, 236, 190, 200), 40)
    d = ImageDraw.Draw(im)
    d.ellipse(P(800, 510, 900, 610), fill=(255, 240, 200))
    hills(im, 760, (170, 206, 150), 44, 31)
    hills(im, 860, (132, 182, 116), 38, 32)
    hills(im, 980, (104, 160, 96), 30, 33)
    d = ImageDraw.Draw(im)
    # 목자의 지팡이
    d.line(P(200, 1210, 200, 860), fill=(122, 86, 52), width=int(12 * S))
    d.arc(P(200, 810, 290, 900), 180, 360, fill=(122, 86, 52), width=int(12 * S))
    d.line(P(290, 855, 290, 885), fill=(122, 86, 52), width=int(12 * S))
    for x, y, s, f in ((420, 900, 30, True), (520, 920, 26, False), (760, 905, 32, True), (880, 930, 28, False)):
        small_sheep(im, x, y, s, flip=f, line=(200, 204, 196))
    sheep(im, 600, 1090, 150)
    d = ImageDraw.Draw(im)
    text_c(d, 110, "여호와는 나의 목자시니\n내가 부족함이 없으리로다", font(56, "ExtraBold"), (46, 72, 50), spacing=-2)
    text_c(d, 270, "시편 23:1", font(30, "SemiBold"), (96, 120, 96))
    text_c(d, 340, "2027 양띠 해, 선한 목자와 함께\n복된 새해 되세요", font(36, "Medium"), (70, 84, 70))
    stamp(d, color=(226, 240, 220))
    return im


def og():
    im = Image.new("RGB", (1200, 630), (255, 246, 238))
    d = ImageDraw.Draw(im)
    for i, (name, *_ ) in enumerate(IMAGES[:3]):
        t = Image.open(os.path.join(OUT, f"2027-{name}.jpg")).resize((196, 245), Image.LANCZOS)
        im.paste(t, (548 + i * 212, 150 + (i % 2) * 70))
    f1 = ImageFont.truetype(os.path.join(FD, "Pretendard-Black.ttf"), 76) if FD else ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", 76, index=8)
    f2 = ImageFont.truetype(os.path.join(FD, "Pretendard-SemiBold.ttf"), 34) if FD else ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", 34, index=4)
    d.text((60, 150), "2027", font=f1, fill=(210, 52, 60))
    d.text((60, 245), "새해 인사말", font=f1, fill=(52, 40, 36))
    d.text((60, 352), "받는 분 고르고 복사 한 번", font=f2, fill=(110, 90, 84))
    d.text((60, 400), "양띠 새해 이미지 무료", font=f2, fill=(110, 90, 84))
    d.text((60, 520), "십자가로세로 crossero.com", font=f2, fill=(150, 130, 120))
    im.save(os.path.join(ROOT, "images", "og", "greetings.jpg"), quality=88)


def main():
    os.makedirs(OUT, exist_ok=True)
    makers = {"sheep": img_sheep, "sunrise": img_sunrise, "card": img_card, "snow": img_snow, "shepherd": img_shepherd}
    for name, *_ in IMAGES:
        im = makers[name]().resize((W, H), Image.LANCZOS)
        im.save(os.path.join(OUT, f"2027-{name}.jpg"), quality=90, optimize=True, progressive=True)
        im.resize((540, 675), Image.LANCZOS).save(os.path.join(OUT, f"2027-{name}_t.jpg"), quality=82, optimize=True, progressive=True)
        print("만듦", name)
    og()


if __name__ == "__main__":
    main()
