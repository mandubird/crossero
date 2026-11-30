# -*- coding: utf-8 -*-
"""성경 퀴즈·10분 모임 키트 공유 미리보기 이미지(1200x630) 생성 → images/og/*.png
실행: python3 gen_og_quiz_meeting.py  (macOS 기본 글꼴 사용, 로컬에서 만든 뒤 커밋)"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "images", "og")
FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
W, H = 1200, 630


def f(sz, bold=True):
    return ImageFont.truetype(FONT, sz, index=6 if bold else 0)


def base(top, bottom):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((60, 540, 470, 596), 28, fill=(255, 255, 255, 235))
    d.text((265, 568), "십자가로세로 · crossero.com", font=f(28), fill="#0b3d73", anchor="mm")
    return im, d


def badge(d, x, y, text, fill=(255, 212, 59, 255), color="#3b2f00"):
    w = d.textlength(text, font=f(30)) + 44
    d.rounded_rectangle((x, y, x + w, y + 54), 27, fill=fill)
    d.text((x + w / 2, y + 27), text, font=f(30), fill=color, anchor="mm")


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for word in text.split(" "):
        cand = (cur + " " + word).strip()
        if d.textlength(cand, font=font) <= maxw:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def quiz_hub(path):
    im, d = base((11, 44, 94), (31, 105, 178))
    badge(d, 60, 60, "가입 없이 무료")
    d.text((60, 150), "성경 퀴즈", font=f(104), fill="#ffffff")
    d.text((64, 290), "OX 퀴즈 · 인물 퀴즈", font=f(46), fill="#ffd43b")
    d.text((64, 362), "문제마다 정답과 해설, 근거 구절까지", font=f(38, False), fill="#dbe6fb")
    for cx, ch, col in ((900, "O", (76, 175, 106)), (1070, "X", (214, 80, 80))):
        d.ellipse((cx - 85, 180, cx + 85, 350), fill=col + (255,))
        d.text((cx, 262), ch, font=f(130), fill="#ffffff", anchor="mm")
    d.text((985, 430), "?", font=f(120), fill=(255, 255, 255, 90), anchor="mm")
    im.save(path)


def quiz_ox(path):
    im, d = base((11, 44, 94), (31, 105, 178))
    badge(d, 60, 60, "성경 OX 퀴즈 30문제")
    y = 150
    for ln in wrap(d, "다윗은 칼로 골리앗을 쓰러뜨렸다?", f(70), 700):
        d.text((60, y), ln, font=f(70), fill="#ffffff")
        y += 92
    d.text((64, y + 20), "정답과 해설, 근거 구절을 바로 보여 줘요", font=f(34, False), fill="#dbe6fb")
    for cx, ch, col in ((900, "O", (255, 255, 255)), (1070, "X", (255, 255, 255))):
        d.rounded_rectangle((cx - 75, 200, cx + 75, 350), 30, fill=(255, 255, 255, 40), outline=col + (230,), width=6)
        d.text((cx, 275), ch, font=f(110), fill="#ffffff", anchor="mm")
    im.save(path)


def quiz_people(path):
    im, d = base((11, 44, 94), (31, 105, 178))
    badge(d, 60, 60, "성경 인물 퀴즈 20문제")
    d.text((60, 150), "누구일까요?", font=f(92), fill="#ffffff")
    d.text((64, 272), "설명을 보고 4개 중에 골라요", font=f(40, False), fill="#dbe6fb")
    d.text((64, 330), "모세 · 다윗 · 다니엘 · 바울 …", font=f(40), fill="#ffd43b")
    for i, name in enumerate(("① 모세", "② 다윗", "③ 다니엘", "④ 바울")):
        y = 130 + i * 92
        fill = (76, 175, 106, 255) if i == 1 else (255, 255, 255, 235)
        d.rounded_rectangle((790, y, 1140, y + 72), 24, fill=fill)
        d.text((965, y + 36), name, font=f(36), fill="#ffffff" if i == 1 else "#0b3d73", anchor="mm")
    im.save(path)


STEPS = [("1분", "시작"), ("2분", "말씀"), ("3분", "나눔"), ("2분", "기도"), ("1분", "마무리")]


def steps_row(d, y):
    x = 60
    for mins, name in STEPS:
        w = 196
        d.rounded_rectangle((x, y, x + w - 14, y + 92), 20, fill=(255, 255, 255, 40))
        d.text((x + (w - 14) / 2, y + 28), mins, font=f(28), fill="#ffd43b", anchor="mm")
        d.text((x + (w - 14) / 2, y + 64), name, font=f(32), fill="#ffffff", anchor="mm")
        x += w


def meeting_hub(path):
    im, d = base((27, 42, 65), (70, 86, 122))
    badge(d, 60, 60, "폰 하나로 10분")
    d.text((60, 150), "10분 모임 키트", font=f(96), fill="#ffffff")
    d.text((64, 280), "학교 기도모임 · 소그룹을 위한 말씀·나눔·기도 순서", font=f(36, False), fill="#dbe6fb")
    steps_row(d, 370)
    im.save(path)


def meeting_week(path, n, title):
    im, d = base((27, 42, 65), (70, 86, 122))
    badge(d, 60, 60, f"10분 모임 키트 · {n}주차")
    y = 150
    for ln in wrap(d, title, f(74), 1080):
        d.text((60, y), ln, font=f(74), fill="#ffffff")
        y += 94
    steps_row(d, 370)
    im.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    quiz_hub(os.path.join(OUT, "quiz.png"))
    quiz_ox(os.path.join(OUT, "quiz-ox.png"))
    quiz_people(os.path.join(OUT, "quiz-people.png"))
    meeting_hub(os.path.join(OUT, "meeting.png"))
    import build_meeting as bm
    for i, k in enumerate(bm.KITS, 1):
        meeting_week(os.path.join(OUT, f"meeting-{k['slug']}.png"), i, k["title"])
    print("공유 이미지 생성:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
