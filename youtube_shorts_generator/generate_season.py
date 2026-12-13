#!/usr/bin/env python3
"""
십자가로세로 절기 쇼츠 (성탄·새해 등) 생성 — 2026-12-12 추가.

기존 퍼즐 퀴즈 쇼츠(generate_batch.py)는 첫 3초가 안내 화면이라 넘김이 많았다
(채널 28일 '계속 시청' 15.8%). 이 버전은
  - 0초부터 1번 문제와 타이머가 함께 보이고 (무엇을 하는 영상인지 1초 안에 보이게)
  - 문제 3개 x (생각 4초 + 정답 1.5초) + 마무리 4초 = 약 20초
  - 정답 화면에 성경 구절 위치(개역한글)를 같이 보여 주고
  - 마지막에 '몇 개 맞혔어요? 댓글로' + 해당 사이트 페이지로 안내
  - 째깍 소리·정답 '딩' 소리를 직접 합성해서 넣는다 (저작권 걱정 없음)

문제·유튜브 제목/설명/태그/고정댓글/예약 시간은 season_sets.json 에 있다.

사용법:
  python3 generate_season.py              # season_sets.json 전부
  python3 generate_season.py xmas_gifts   # 하나만
리눅스 등 맥이 아닌 곳에서는 CROSSERO_FONT=/경로/Pretendard-ExtraBold.otf 처럼 한글 폰트를 지정.
결과: output/season/<id>.mp4, <id>_meta.txt
"""
import json
import math
import os
import struct
import subprocess
import sys
import wave

from PIL import Image, ImageDraw

from shorts_lib import (W, H, BRAND_URL, CHARACTER_PATH, apply_brand_watermark,
                        draw_badge, draw_centered_text, get_font)

HERE = os.path.dirname(os.path.abspath(__file__))
SETS_PATH = os.path.join(HERE, "season_sets.json")
OUT_DIR = os.path.join(HERE, "output", "season")
FRAMES_DIR = os.path.join(HERE, "_frames", "season")

FPS_SUB = 10          # 타이머 링이 줄어드는 단계 수 (초당)
THINK_SEC = 4         # 문제당 생각 시간
ANSWER_SEC = 1.5
RESULT_SEC = 1.5
END_SEC = 2.5          # (2026-12-13 이후 안 씀) 예전 흰 화면 광고 마무리 길이
TAIL_SEC = 1.0         # 마지막 '몇 개 맞혔어요?' 화면을 이만큼 더 보여 준다 (끝 한 줄 읽을 시간)
LIGHT_END_SEC = 1.5    # 결과 화면이 없는 영상(고르기형)의 가벼운 끝 화면 길이


def end_line(s):
    """영상 끝에 작게 넣는 한 줄 (2026-12-13: 흰 화면 광고 마무리 대신)."""
    if s.get("end_line"):
        return s["end_line"]
    t = s.get("type", "quiz3")
    if t in ("chat", "images"):
        return "더 많은 인사말: 십자가로세로"
    if t == "verse":
        return "더 많은 말씀: 십자가로세로"
    if t in ("stickers", "chooser"):
        return "더 많은 자료: 십자가로세로"
    return "더 많은 퍼즐: 십자가로세로"


def draw_end_line(d, s, y=1480):
    d.text((W / 2, y), end_line(s), font=get_font(44), fill=(203, 213, 225), anchor="mm")
SR = 44100


def _char(target_h):
    if not os.path.exists(CHARACTER_PATH):
        return None
    c = Image.open(CHARACTER_PATH).convert("RGBA")
    r = target_h / c.height
    return c.resize((int(c.width * r), target_h))


def _header(draw, s, idx, total):
    draw_badge(draw, f"{s['theme']} · {s.get('badge', '몇 개 맞혀요?')}", 250, fill=s["accent"], font_size=54)
    draw_centered_text(draw, s["hook"], 340, get_font(44), fill="#e2e8f0")
    # 진행 점 (1/3)
    gap, r = 60, 14
    x0 = W / 2 - gap * (total - 1) / 2
    for i in range(total):
        x = x0 + gap * i
        fill = s["accent"] if i <= idx else "#475569"
        draw.ellipse([x - r, 470 - r, x + r, 470 + r], fill=fill)


def frame_question(s, idx, q, remaining, progress):
    img = Image.new("RGB", (W, H), tuple(s["bg"]))
    d = ImageDraw.Draw(img)
    _header(d, s, idx, len(s["questions"]))
    d.text((W / 2, 580), f"Q{idx + 1}", font=get_font(64), fill=s["accent"], anchor="mm")
    y = 660
    for line in q["q"].split("\n"):
        y = draw_centered_text(d, line, y, get_font(76), fill="white", max_width=W - 110, line_gap=20)
        y += 8
    # 원형 타이머
    cx, cy, r, th = W / 2, 1180, 120, 16
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline="#334155", width=th)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-90, end=-90 + 360 * (1 - progress), fill=s["accent"], width=th)
    d.text((cx, cy), str(remaining), font=get_font(130), fill="white", anchor="mm")
    ch = _char(250)
    if ch:
        img.paste(ch, (80, 1300), ch)
    return apply_brand_watermark(img)


def frame_answer(s, idx, q):
    img = Image.new("RGB", (W, H), (10, 45, 28))
    d = ImageDraw.Draw(img)
    _header(d, s, idx, len(s["questions"]))
    draw_badge(d, "정답", 680, fill="#a7f3d0", text_color="#064e3b", font_size=56)
    d.text((W / 2, 880), q["a"], font=get_font(170), fill="white", anchor="mm")
    d.text((W / 2, 1060), q["ref"] + (" (개역한글)" if q.get("bible_ref", True) else ""), font=get_font(46), fill="#bbf7d0", anchor="mm")
    return apply_brand_watermark(img)


def frame_result(s):
    img = Image.new("RGB", (W, H), tuple(s["bg"]))
    d = ImageDraw.Draw(img)
    y = draw_centered_text(d, "몇 개 맞혔어요?", 640, get_font(104), fill="white")
    y += 30
    draw_centered_text(d, "댓글로 0~3 숫자만 남겨 주세요", y, get_font(52), fill=s["accent"])
    ch = _char(330)
    if ch:
        img.paste(ch, ((W - ch.width) // 2, 1040), ch)
    draw_end_line(d, s)
    return apply_brand_watermark(img)


def frame_end(s):
    """가벼운 끝 화면 (2026-12-13): 영상과 같은 배경에 한 줄만. 결과 화면이 없는 영상에만 쓴다."""
    img = Image.new("RGB", (W, H), tuple(s["bg"]))
    d = ImageDraw.Draw(img)
    draw_end_line(d, s, y=H // 2)
    return apply_brand_watermark(img)


def frame_end_old(s):
    """예전 마무리 (흰 화면 + 주소 카드 + 검색 안내). 2026-12-13 '너무 광고 같다'는 의견으로 안 씀."""
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 560), "무료로 더 해 보기", font=get_font(56), fill="#475569", anchor="mm")
    y = draw_centered_text(d, s["end_title"], 640, get_font(96), fill="#0f172a")
    y = draw_centered_text(d, s["end_sub"], y + 16, get_font(50), fill="#334155")
    # 주소 카드
    top = y + 60
    d.rounded_rectangle([140, top, W - 140, top + 230], radius=32, fill=(0, 52, 120))
    d.text((W / 2, top + 80), BRAND_URL, font=get_font(84), fill="white", anchor="mm")
    d.text((W / 2, top + 170), f'검색창에 "{s.get("end_search", "십자가로세로")}"', font=get_font(42), fill=(210, 225, 255), anchor="mm")
    ch = _char(280)
    if ch:
        img.paste(ch, ((W - ch.width) // 2, top + 290), ch)
    return apply_brand_watermark(img)


def build_sequence(s):
    seq, cues = [], []   # cues: (초, 'tick'|'ding')
    t = 0.0
    for idx, q in enumerate(s["questions"]):
        for sec in range(THINK_SEC, 0, -1):
            cues.append((t, "tick"))
            for i in range(FPS_SUB):
                prog = ((THINK_SEC - sec) + i / FPS_SUB) / THINK_SEC
                seq.append((frame_question(s, idx, q, sec, prog), 1.0 / FPS_SUB))
                t += 1.0 / FPS_SUB
        cues.append((t, "ding"))
        seq.append((frame_answer(s, idx, q), ANSWER_SEC))
        t += ANSWER_SEC
    seq.append((frame_result(s), RESULT_SEC + TAIL_SEC))
    t += RESULT_SEC + TAIL_SEC
    return seq, cues, t


def write_audio(path, cues, total):
    n = int(SR * total)
    buf = [0.0] * n

    def add_tone(start, freqs, dur, vol, decay):
        s0 = int(start * SR)
        for k in range(int(dur * SR)):
            if s0 + k >= n:
                break
            env = math.exp(-decay * k / SR)
            buf[s0 + k] += vol * env * sum(math.sin(2 * math.pi * f * k / SR) for f in freqs) / len(freqs)

    for t, kind in cues:
        if kind == "tick":
            add_tone(t, [1400], 0.05, 0.25, 60)
        else:
            add_tone(t, [880, 1320], 0.6, 0.35, 6)
            add_tone(t + 0.12, [1175, 1760], 0.6, 0.3, 6)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))


def render(s):
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(FRAMES_DIR, exist_ok=True)
    seq, cues, total = build_sequence(s)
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
    write_audio(wav, cues, total)
    out = os.path.join(OUT_DIR, f"{s['id']}.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat, "-i", wav,
        "-vf", f"scale={W}:{H}:flags=lanczos,format=yuv420p", "-r", "30",
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out,
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    y = s["yt"]
    meta = os.path.join(OUT_DIR, f"{s['id']}_meta.txt")
    with open(meta, "w", encoding="utf-8") as f:
        f.write(f"[제목]\n{y['title']}\n\n[설명]\n{y['description']}\n\n[태그]\n{', '.join(y['tags'])}\n\n"
                f"[고정댓글]\n{y['pinned_comment']}\n\n[예약 공개(한국시간)]\n{y['schedule_kst']}\n\n"
                f"[설정]\n아동용 아님 / Shorts / 공개 상태: 예약\n")
    return out, total


def main(only=None):
    with open(SETS_PATH, encoding="utf-8") as f:
        sets = json.load(f)
    for s in sets:
        if only and s["id"] != only:
            continue
        out, total = render(s)
        print(f"✅ {s['id']}  {total:.1f}초  →  {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
