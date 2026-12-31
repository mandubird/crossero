#!/usr/bin/env python3
"""인스타그램·스레드용 쇼츠 영상을 sns/media/<퍼즐ID>.mp4 로 만든다.

유튜브 쇼츠와 같은 생성기(youtube_shorts_generator/shorts_lib.py)를 쓰고, 끝 화면만 '구독' 대신 '팔로우'로 바꾼다.
main 에 합치면 https://crossero.com/sns/media/<퍼즐ID>.mp4 로 공개되고, 스레드·인스타그램은 이 주소에서 영상을 가져간다.

  python3 sns/make_media.py gen_001 gen_002            # 맥(애플 기본 글꼴)
  SHORTS_FONT=/경로/NanumGothic-Bold.ttf python3 sns/make_media.py gen_001   # 다른 컴퓨터

이미 있는 파일은 건너뛴다(--force 로 다시 만듦). ffmpeg·Pillow 필요.
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "youtube_shorts_generator"))
from shorts_lib import render_video  # noqa: E402

OUT = os.path.join(ROOT, "sns", "media")


def main(ids, force=False):
    os.makedirs(OUT, exist_ok=True)
    for qid in ids:
        out = os.path.join(OUT, f"{qid}.mp4")
        if os.path.exists(out) and not force:
            print(f"있음, 건너뜀: {out}")
            continue
        with tempfile.TemporaryDirectory() as frames:
            quiz = render_video(qid, out, frames, ending="sns")
        print(f"✅ {qid} {quiz['title']} → {out} ({os.path.getsize(out) // 1024}KB)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--force"]
    if not args:
        sys.exit("사용법: python3 sns/make_media.py <퍼즐ID> [...] [--force]")
    main(args, force="--force" in sys.argv)
