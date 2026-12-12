"""예약된 십자가로세로 쇼츠를 인스타그램 릴스용 캡션 목록으로 바꾼다.

python3 build_reels_list.py [json_out]
- REELS_CAPTIONS.md (날짜·시간·영상 파일 id·캡션)
- json_out을 주면 확인 페이지용 데이터도 쓴다.

규칙 (2026-12-12 조사):
- 인스타 앱 예약: 공개 계정, 하루 25개, 30일 앞까지 (help.instagram.com 439971288310029)
- 해시태그는 게시물당 5개까지 (2025-12 인스타 정책)
- 캡션의 주소는 눌리지 않으므로 '프로필 링크' 또는 네이버 검색어로 안내
- 쇼츠와 같은 날짜·시간(08:00 / 20:00 KST)에 올린다
"""
import json, re, sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from build_pinned_list import load  # noqa: E402

BASE = ["#십자가로세로"]
TAGS = {
    "연말인사": ["#연말인사", "#연말인사말", "#교회", "#크리스천"],
    "새해인사": ["#새해인사", "#새해인사말", "#2027년", "#크리스천"],
    "성탄인사": ["#성탄인사", "#메리크리스마스", "#교회", "#크리스천"],
    "새해이미지": ["#새해이미지", "#양띠", "#새해인사", "#크리스천"],
    "오늘의말씀": ["#오늘의말씀", "#성경말씀", "#말씀묵상", "#크리스천"],
    "새해말씀": ["#새해말씀", "#성경말씀", "#말씀뽑기", "#크리스천"],
    "성경퀴즈": ["#성경퀴즈", "#성경", "#교회학교", "#크리스천"],
    "가로세로": ["#성경퀴즈", "#가로세로퍼즐", "#성경", "#교회학교"],
    "성경통독": ["#성경통독", "#성경1독", "#성경읽기", "#크리스천"],
    "성탄성극": ["#성탄성극", "#성탄절", "#교회학교", "#주일학교"],
    "교회전단지": ["#교회전단지", "#교회행사", "#교회", "#목회자"],
    "교회전도": ["#교회전도", "#전도", "#교회", "#목회자"],
    "송구영신": ["#송구영신예배", "#송구영신", "#교회", "#크리스천"],
    "주일학교": ["#주일학교", "#교회학교", "#칭찬스티커", "#교회"],
}
DEFAULT = ["#성경", "#교회", "#크리스천", "#성경퀴즈"]


def caption(r):
    tags = re.findall(r"#(\S+)", r["title"])
    cat = next((t for t in tags if t in TAGS), None)
    head = re.sub(r"\s*#\S+", "", r["title"]).strip()
    body = r["pin"]
    body = body.replace("네이버·유튜브에서", "네이버에서")
    body = body.replace("(채널 프로필 링크로도 들어갈 수 있어요)", "(프로필 링크로도 바로 들어갈 수 있어요)")
    hashtags = BASE + TAGS.get(cat, DEFAULT)
    return f"{head}\n\n{body}\n\n{' '.join(hashtags[:5])}", cat


def main():
    rows = load()
    today = date(2026, 12, 12)
    limit = today + timedelta(days=30)
    out = []
    for r in rows:
        cap, cat = caption(r)
        d = date.fromisoformat(r["date"])
        out.append(dict(id=r["id"], vid=r["vid"], date=r["date"], time=r["time"], cap=cap,
                        now=d <= limit, from_date=str(d - timedelta(days=30))))
    md = ["# 십자가로세로 인스타 릴스 캡션 목록", "",
          "유튜브 쇼츠와 같은 영상·같은 시간(한국 시간)에 릴스로 예약한다. 인스타 예약은 30일 앞까지라서 "
          f"{limit} 이후 영상은 그 30일 전부터 예약할 수 있다. 해시태그는 5개까지.",
          "만드는 법: `python3 youtube_shorts_generator/build_reels_list.py`", ""]
    for o in out:
        md += [f"## {o['date']} {o['time']} · {o['id']}" + ("" if o["now"] else f" (예약 가능: {o['from_date']}부터)"),
               f"- 같은 영상 쇼츠: https://youtube.com/shorts/{o['vid']}", "", "```", o["cap"], "```", ""]
    (HERE / "REELS_CAPTIONS.md").write_text("\n".join(md))
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False))
    print(len(out), "reels;", sum(o["now"] for o in out), "schedulable now")


if __name__ == "__main__":
    main()
