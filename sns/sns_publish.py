#!/usr/bin/env python3
"""십자가로세로 쇼츠를 스레드·인스타그램(릴스)에 올린다.

sns/queue/YYYY-MM-DD.json 중 오늘(KST) 날짜 파일을 읽어, "approved": true 인 글만 올린다.
플랫폼마다 따로 올리고, 올린 뒤 같은 파일의 "published" 에 글 ID·링크·시각을 적고 SNS_LOG.md 에 한 줄을 더한다.
한 플랫폼이 이미 올라갔으면 그 플랫폼은 다시 올리지 않는다(중복 방지). 규칙은 SNS_AUTOPOST.md.

  python3 sns/sns_publish.py --check-all                 # 모든 대기 글 점검(토큰 불필요)
  python3 sns/sns_publish.py --date 2027-01-04 --dry-run # 그날 글 점검 + (토큰이 있으면) 연결 계정 확인
  THREADS_ACCESS_TOKEN=... INSTAGRAM_ACCESS_TOKEN=... python3 sns/sns_publish.py

표준 라이브러리만 쓴다.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "sns" / "queue"
LOG = ROOT / "SNS_LOG.md"
KST = dt.timezone(dt.timedelta(hours=9))

THREADS_API = "https://graph.threads.net/v1.0"
IG_API = "https://graph.instagram.com/v25.0"

MEDIA_HOSTS = {"crossero.com", "www.crossero.com"}   # 영상은 우리 사이트에 공개된 파일만
THREADS_MAX_TEXT = 500      # 스레드 글자 수 한도
THREADS_MAX_LINKS = 5       # 스레드 글 하나에 고유 링크 5개까지
IG_MAX_CAPTION = 2200       # 인스타그램 캡션 글자 수 한도
IG_MAX_HASHTAGS = 30        # 인스타그램 해시태그 한도
PLATFORMS = ("threads", "instagram")
TOKEN_ENV = {"threads": "THREADS_ACCESS_TOKEN", "instagram": "INSTAGRAM_ACCESS_TOKEN"}


def kst_today() -> str:
    return dt.datetime.now(KST).date().isoformat()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, post: dict) -> None:
    path.write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def targets(post: dict) -> list[str]:
    return [p for p in PLATFORMS if post.get(p)]


# ---- 점검 -----------------------------------------------------------------

def check_video(url: str) -> str | None:
    """공개 주소에서 영상을 받을 수 있는지 HEAD 로 확인. 문제가 있으면 이유를 돌려준다."""
    host = urllib.parse.urlparse(url).hostname or ""
    if not url.startswith("https://") or host not in MEDIA_HOSTS:
        return f"우리 사이트(https://crossero.com) 영상이 아님: {url}"
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "crossero-sns/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            ctype = r.headers.get("Content-Type", "")
            if r.status != 200 or not ctype.startswith("video/"):
                return f"{url} → {r.status} {ctype}"
    except Exception as exc:  # noqa: BLE001
        return f"{url} → {exc} (main 에 합쳐 배포된 뒤에야 열린다)"
    return None


def validate(post: dict, path: Path, online: bool) -> list[str]:
    errs: list[str] = []
    if post.get("date") != path.stem:
        errs.append(f"date 값({post.get('date')})이 파일 이름({path.stem})과 다름")
    video = post.get("video", "")
    if not video:
        errs.append("video(영상 주소)가 비어 있음")
    else:
        local = ROOT / urllib.parse.urlparse(video).path.lstrip("/")
        if not local.exists():
            errs.append(f"저장소에 영상 파일이 없음: {local.relative_to(ROOT)}")
    if not targets(post):
        errs.append("threads 나 instagram 중 하나는 있어야 함")
    th = post.get("threads")
    if th:
        text = th.get("text", "")
        if not text.strip():
            errs.append("threads.text 가 비어 있음")
        if len(text) > THREADS_MAX_TEXT:
            errs.append(f"threads.text 가 {len(text)}자 (한도 {THREADS_MAX_TEXT}자)")
        links = set(re.findall(r"https?://[^\s)]+", text))
        if len(links) > THREADS_MAX_LINKS:
            errs.append(f"threads.text 링크가 {len(links)}개 (한도 {THREADS_MAX_LINKS}개)")
    ig = post.get("instagram")
    if ig:
        cap = ig.get("caption", "")
        if not cap.strip():
            errs.append("instagram.caption 이 비어 있음")
        if len(cap) > IG_MAX_CAPTION:
            errs.append(f"instagram.caption 이 {len(cap)}자 (한도 {IG_MAX_CAPTION}자)")
        tags = re.findall(r"#\S+", cap)
        if len(tags) > IG_MAX_HASHTAGS:
            errs.append(f"instagram.caption 해시태그 {len(tags)}개 (한도 {IG_MAX_HASHTAGS}개)")
    if online and video:
        problem = check_video(video)
        if problem:
            errs.append(problem)
    return errs


# ---- API 공통 --------------------------------------------------------------

def call(base: str, token_env: str, method: str, path: str, params: dict) -> dict:
    data = dict(params, access_token=os.environ[token_env])
    if method == "GET":
        req = urllib.request.Request(f"{base}/{path}?{urllib.parse.urlencode(data)}")
    else:
        req = urllib.request.Request(f"{base}/{path}", data=urllib.parse.urlencode(data).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise RuntimeError(f"API 오류 {exc.code} ({path.split('?')[0]}): {body}") from None
    except (urllib.error.URLError, OSError) as exc:
        raise RuntimeError(f"연결 실패 ({base}/{path.split('?')[0]}): {exc}") from None


def th(method: str, path: str, params: dict) -> dict:
    return call(THREADS_API, TOKEN_ENV["threads"], method, path, params)


def ig(method: str, path: str, params: dict) -> dict:
    return call(IG_API, TOKEN_ENV["instagram"], method, path, params)


def now() -> str:
    return dt.datetime.now(KST).isoformat(timespec="seconds")


# ---- 스레드 ----------------------------------------------------------------

def threads_account() -> dict:
    return th("GET", "me", {"fields": "id,username"})


def publish_threads(post: dict) -> dict:
    uid = threads_account()["id"]
    container = th("POST", f"{uid}/threads", {
        "media_type": "VIDEO", "video_url": post["video"], "text": post["threads"]["text"],
    })["id"]
    for _ in range(40):  # 최대 약 7분
        st = th("GET", container, {"fields": "status,error_message"})
        if st.get("status") == "FINISHED":
            break
        if st.get("status") in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"스레드 영상 처리 실패: {st}")
        time.sleep(10)
    else:
        raise RuntimeError("스레드 영상 처리가 끝나지 않음(시간 초과)")
    media_id = th("POST", f"{uid}/threads_publish", {"creation_id": container})["id"]
    info = th("GET", media_id, {"fields": "permalink"})
    return {"id": media_id, "permalink": info.get("permalink", ""), "at": now()}


# ---- 인스타그램(릴스) --------------------------------------------------------

def instagram_account() -> dict:
    me = ig("GET", "me", {"fields": "user_id,username"})
    me["publish_id"] = me.get("user_id") or me.get("id")
    return me


def publish_instagram(post: dict) -> dict:
    uid = instagram_account()["publish_id"]
    container = ig("POST", f"{uid}/media", {
        "media_type": "REELS", "video_url": post["video"],
        "caption": post["instagram"]["caption"], "share_to_feed": "true",
    })["id"]
    for _ in range(20):  # 30초마다, 최대 10분
        time.sleep(30)
        st = ig("GET", container, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"인스타그램 영상 처리 실패: {st}")
    else:
        raise RuntimeError("인스타그램 영상 처리가 끝나지 않음(시간 초과)")
    media_id = ig("POST", f"{uid}/media_publish", {"creation_id": container})["id"]
    info = ig("GET", media_id, {"fields": "permalink"})
    return {"id": media_id, "permalink": info.get("permalink", ""), "at": now()}


PUBLISHERS = {"threads": publish_threads, "instagram": publish_instagram}
ACCOUNTS = {
    "threads": lambda: "@" + threads_account().get("username", "?"),
    "instagram": lambda: "@" + instagram_account().get("username", "?"),
}


def append_log(post: dict, platform: str) -> None:
    first = (post.get(platform, {}).get("text") or post.get(platform, {}).get("caption") or "").strip()
    first = first.splitlines()[0][:40] if first else ""
    line = f"| {post['date']} | {platform} | {post.get('quiz_id', '')} | {first} | {post['published'][platform]['permalink']} |\n"
    if not LOG.exists():
        LOG.write_text("# SNS 게시 기록\n\n자동 기록(sns/sns_publish.py). 규칙은 SNS_AUTOPOST.md.\n\n"
                       "| 날짜 | 플랫폼 | 퍼즐 | 첫 줄 | 링크 |\n|---|---|---|---|---|\n", encoding="utf-8")
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line)


# ---- main ----------------------------------------------------------------

def check_all(online: bool) -> int:
    bad = 0
    files = sorted(QUEUE.glob("*.json"))
    if not files:
        print("대기 글 없음")
    for path in files:
        post = load(path)
        pub = post.get("published") or {}
        left = [p for p in targets(post) if not pub.get(p)]
        if not left:
            continue
        errs = validate(post, path, online)
        mark = "승인" if post.get("approved") is True else "확인 대기"
        print(f"{'OK ' if not errs else 'ERR'} {path.name} [{mark}] {post.get('quiz_id', '')} → {', '.join(left)}")
        for e in errs:
            print(f"     - {e}")
        bad += bool(errs)
    return 1 if bad else 0


def show_accounts() -> None:
    """연결 확인: 토큰이 있는 플랫폼의 계정 이름만 보여 준다(아무것도 올리지 않음)."""
    for p in PLATFORMS:
        if not os.environ.get(TOKEN_ENV[p]):
            print(f"{p}: {TOKEN_ENV[p]} 없음 → 연결 확인 건너뜀")
            continue
        try:
            print(f"{p}: {ACCOUNTS[p]()} 계정으로 올릴 준비 됨")
        except RuntimeError as exc:
            print(f"{p}: 연결 확인 실패 ({str(exc)[:200]})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=kst_today(), help="올릴 날짜(KST, 기본 오늘)")
    ap.add_argument("--dry-run", action="store_true", help="점검만 하고 올리지 않음")
    ap.add_argument("--check-all", action="store_true", help="대기 중인 모든 글 점검")
    ap.add_argument("--offline", action="store_true", help="영상 주소 확인 생략")
    args = ap.parse_args()

    if args.check_all:
        return check_all(online=not args.offline)

    if args.dry_run:
        show_accounts()

    path = QUEUE / f"{args.date}.json"
    if not path.exists():
        print(f"{args.date}: 올릴 글 없음")
        return 0
    post = load(path)
    post.setdefault("published", {})
    post["published"] = post["published"] or {}
    left = [p for p in targets(post) if not post["published"].get(p)]
    if not left:
        print(f"{args.date}: 이미 모두 올림")
        return 0
    errs = validate(post, path, online=not args.offline)
    if errs:
        print(f"{args.date}: 점검 실패")
        for e in errs:
            print(f" - {e}")
        return 1
    if post.get("approved") is not True:
        print(f"{args.date}: 아직 확인받지 않은 글이라 올리지 않음(approved 가 true 가 아님)")
        return 0
    if args.dry_run:
        print(f"{args.date}: 점검 통과, {', '.join(left)} 에 올릴 준비 됨(dry-run 이라 올리지 않음)")
        return 0

    failed = 0
    for p in left:
        if not os.environ.get(TOKEN_ENV[p]):
            print(f"{p}: {TOKEN_ENV[p]} 가 없어 건너뜀 → SNS_AUTOPOST.md 1번(설정)")
            failed += 1
            continue
        try:
            post["published"][p] = PUBLISHERS[p](post)
        except RuntimeError as exc:
            print(f"{p}: 올리지 못함 → {exc}")
            failed += 1
            continue
        save(path, post)          # 플랫폼마다 바로 적어 둔다(다음 실행 때 중복 방지)
        append_log(post, p)
        print(f"{p}: 올림 → {post['published'][p]['permalink']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
