# -*- coding: utf-8 -*-
"""송구영신 쪽 공유 미리보기 이미지(1200x630) 3장 → images/og/newyear-*.png  (2026-12-23)
- newyear-guide.png     /verse/new-year/guide/  송구영신 말씀 뽑기 진행 가이드
- newyear-countdown.png /verse/new-year/countdown/  송구영신 카운트다운
- newyear-service.png   /newyear/ 와 그 아래 쪽  송구영신·신년 예배 순서와 대본
실행: OG_FONT_DIR=<Pretendard otf 폴더> python3 gen_og_newyear.py   (지정 없으면 macOS 기본 글꼴)
그림은 모두 코드로 그린다(외부 이미지 없음). 다음 해에는 YEAR 만 바꾼다."""
import os
import random

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "images", "og")
W, H = 1200, 630
YEAR = "2027"
FD = os.environ.get("OG_FONT_DIR")


def f(sz, bold=True):
    if FD:
        return ImageFont.truetype(os.path.join(FD, "Pretendard-ExtraBold.otf" if bold else "Pretendard-Medium.otf"), sz)
    return ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", sz, index=6 if bold else 0)


def base(seed):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    top, bottom = (9, 24, 66), (32, 58, 128)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(seed)
    for _ in range(70):  # 별
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * .8), rnd.choice((1.2, 1.6, 2.2))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(90, 200)))
    d.rounded_rectangle((60, 540, 470, 596), 28, fill=(255, 255, 255, 235))
    d.text((265, 568), "십자가로세로 · crossero.com", font=f(28), fill="#0b3d73", anchor="mm")
    return im, d


def badge(d, x, y, text):
    w = d.textlength(text, font=f(30)) + 44
    d.rounded_rectangle((x, y, x + w, y + 54), 27, fill=(255, 212, 59, 255))
    d.text((x + w / 2, y + 27), text, font=f(30), fill="#3b2f00", anchor="mm")


def card(d, cx, cy, lines):
    """오른쪽에 말씀 카드 한 장(기울지 않은 흰 카드)."""
    d.rounded_rectangle((cx - 130, cy - 170, cx + 130, cy + 170), 22, fill=(255, 255, 255, 245))
    d.rounded_rectangle((cx - 130, cy - 170, cx + 130, cy - 110), 22, fill=(255, 212, 59, 255))
    d.rectangle((cx - 130, cy - 130, cx + 130, cy - 110), fill=(255, 212, 59, 255))
    d.text((cx, cy - 140), YEAR + " 말씀", font=f(30), fill="#3b2f00", anchor="mm")
    for i, t in enumerate(lines):
        d.text((cx, cy - 20 + i * 52), t, font=f(32, i > 0), fill="#0b3d73", anchor="mm")


def guide(path):
    im, d = base(1)
    badge(d, 60, 60, "12월 31일 송구영신예배")
    d.text((60, 150), "말씀 뽑기", font=f(100), fill="#ffffff")
    d.text((64, 285), "진행 가이드", font=f(64), fill="#ffd43b")
    d.text((64, 378), "준비물 · 30분 진행 순서 · 카드 무료 인쇄", font=f(36, False), fill="#dbe6fb")
    card(d, 960, 300, ["보라 내가", "새 일을 행하리니", "이사야 43:19"])
    im.save(path)


def countdown(path):
    im, d = base(2)
    badge(d, 60, 60, "예배 화면용 · 무료")
    d.text((60, 150), "송구영신", font=f(100), fill="#ffffff")
    d.text((64, 285), "카운트다운", font=f(64), fill="#ffd43b")
    d.text((64, 378), "자정이 되면 새해 말씀 뽑기로", font=f(36, False), fill="#dbe6fb")
    # 시계 숫자판
    d.rounded_rectangle((740, 170, 1150, 420), 28, fill=(255, 255, 255, 30), outline=(255, 255, 255, 120), width=3)
    d.text((945, 270), "00:00:10", font=f(76), fill="#ffffff", anchor="mm")
    d.text((945, 365), YEAR + "년까지", font=f(36, False), fill="#ffd43b", anchor="mm")
    im.save(path)


def service(path):
    im, d = base(3)
    badge(d, 60, 60, "인쇄 무료")
    d.text((60, 150), "송구영신·신년", font=f(92), fill="#ffffff")
    d.text((64, 280), "예배 순서와 대본", font=f(64), fill="#ffd43b")
    d.text((64, 374), "순서 예시 · 성경 낭독 · 고백문 · 스킷", font=f(36, False), fill="#dbe6fb")
    x0 = 790  # 순서지 한 장
    d.rounded_rectangle((x0, 120, x0 + 330, 470), 18, fill=(255, 255, 255, 245))
    d.text((x0 + 165, 165), "예배 순서", font=f(34), fill="#0b3d73", anchor="mm")
    for i, t in enumerate(("예배로 부름", "감사와 회개의 고백", "성경 봉독", "설교", "카운트다운", "말씀 뽑기")):  # newyear_service_data watchnight-order 순서
        y = 222 + i * 40
        d.ellipse((x0 + 34, y - 5, x0 + 44, y + 5), fill=(255, 212, 59, 255))
        d.text((x0 + 58, y), t, font=f(26, False), fill="#33506e", anchor="lm")
    im.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    guide(os.path.join(OUT, "newyear-guide.png"))
    countdown(os.path.join(OUT, "newyear-countdown.png"))
    service(os.path.join(OUT, "newyear-service.png"))
    print("images/og/newyear-{guide,countdown,service}.png")


if __name__ == "__main__":
    main()
