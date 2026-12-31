#!/usr/bin/env python3
"""스레드·인스타그램 대기 글 초안을 sns/queue/YYYY-MM-DD.json 으로 만든다(approved=false).

  python3 sns/make_queue.py 2027-01-04 gen_001 gen_002 exo_012 ...   # 첫 날짜부터 하루 1편씩

만든 초안은 대표님이 문구를 확인한 뒤에만 approved 를 true 로 바꾼다. 이미 있는 날짜 파일은 건너뛴다.
영상은 sns/make_media.py 로 먼저 만든다.
"""
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "youtube_shorts_generator"))
from shorts_lib import load_quiz, book_hashtag  # noqa: E402

QUEUE = os.path.join(ROOT, "sns", "queue")
TAGS = ["#성경퀴즈", "#주일학교", "#교회학교", "#성경공부", "#성경가로세로", "#십자가로세로"]


def drafts(quiz, day):
    book = book_hashtag(quiz["category"])
    if book == "성경일반":
        book = ""
    n = len(quiz["pairs"])
    first_clue = quiz["pairs"][0][0]
    ask = ("동그라미에 들어갈 말, 3초 안에 떠오르세요?" if "○" in first_clue
           else "정답, 3초 안에 떠오르세요?")
    link = (f"https://crossero.com/play.html?id={quiz['id']}"
            f"&utm_source=threads&utm_medium=social&utm_campaign=shorts_{day.replace('-', '')}")
    threads_text = (
        f"Q1. {first_clue}\n\n"
        f"{ask}\n"
        f"『{quiz['title']}』 성경 퀴즈 {n}문제예요. 몇 개 맞히셨는지 댓글로 알려 주세요.\n\n"
        f"전체 가로세로 퍼즐은 십자가로세로에서 무료로 풀 수 있어요.\n{link}\n\n#성경퀴즈"
    )
    tags = TAGS + ([f"#{book}"] if book else [])
    ig_caption = (
        f"Q1. {first_clue}\n\n"
        f"{ask}\n"
        f"『{quiz['title']}』 성경 퀴즈 {n}문제예요. 몇 개 맞히셨는지 댓글로 알려 주세요.\n\n"
        f"전체 가로세로 퍼즐은 crossero.com 에서 무료로 풀 수 있어요. (네이버에서 '십자가로세로' 검색)\n\n"
        + " ".join(tags)
    )
    return {
        "date": day,
        "approved": False,
        "quiz_id": quiz["id"],
        "title": quiz["title"],
        "video": f"https://crossero.com/sns/media/{quiz['id']}.mp4",
        "threads": {"text": threads_text},
        "instagram": {"caption": ig_caption},
        "published": {"threads": None, "instagram": None},
    }


def main(start, ids):
    os.makedirs(QUEUE, exist_ok=True)
    day = dt.date.fromisoformat(start)
    for qid in ids:
        path = os.path.join(QUEUE, f"{day.isoformat()}.json")
        if os.path.exists(path):
            print(f"있음, 건너뜀: {path}")
        else:
            post = drafts(load_quiz(qid), day.isoformat())
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps(post, ensure_ascii=False, indent=2) + "\n")
            print(f"✅ {day} {qid} {post['title']}")
        day += dt.timedelta(days=1)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("사용법: python3 sns/make_queue.py <첫 날짜 YYYY-MM-DD> <퍼즐ID> [...]")
    main(sys.argv[1], sys.argv[2:])
