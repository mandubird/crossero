"""예약된 십자가로세로 쇼츠의 고정댓글 목록을 만든다.

python3 build_pinned_list.py [html_out]
- PINNED_COMMENTS.md (저장소 개발 문서, 날짜·시간·제목·링크·고정댓글)
- html_out을 주면 복사 버튼이 있는 붙여넣기 페이지도 만든다.
데이터: season_sets.json, daily_sets.json (yt.video_id), more_sets.json + more_uploads.json, extra_sets.json(yt.video_id 있는 것만).
"""
import json, sys, html
from pathlib import Path

HERE = Path(__file__).parent


def load():
    rows = []
    for f in ["season_sets.json", "daily_sets.json"]:
        for s in json.loads((HERE / f).read_text()):
            yt = s["yt"]
            if not yt.get("video_id"):
                continue
            d, t = yt["schedule_kst"].split()[:2]
            rows.append(dict(id=s["id"], vid=yt["video_id"], date=d, time=t, title=yt["title"], pin=yt["pinned_comment"]))
    ups = {u["id"]: u for u in json.loads((HERE / "more_uploads.json").read_text())}
    for s in json.loads((HERE / "more_sets.json").read_text()):
        u = ups.get(s["id"])
        if not u or u.get("status") == "private":  # 비공개로 돌린 영상은 댓글을 달 일이 없으니 뺀다
            continue
        rows.append(dict(id=s["id"], vid=u["video_id"], date=u["date"], time=u["time_kst"], title=s["yt"]["title"], pin=s["yt"]["pinned_comment"]))
    for s in json.loads((HERE / "extra_sets.json").read_text()):
        yt = s["yt"]
        if not yt.get("video_id"):
            continue
        d, t = yt["schedule_kst"].split()
        rows.append(dict(id=s["id"], vid=yt["video_id"], date=d, time=t, title=yt["title"], pin=yt["pinned_comment"]))
    rows.sort(key=lambda r: (r["date"], r["time"]))
    return rows


def md(rows):
    out = ["# 십자가로세로 쇼츠 고정댓글 목록", "",
           "영상이 공개된 뒤(예약 시간 이후) 쇼츠에 아래 댓글을 달고 고정한다. 예약 중에는 댓글이 막혀 있다. 쇼츠 댓글·설명의 주소는 클릭되지 않으므로(YouTube 고객센터 13748639) 주소 대신 검색어와 채널 프로필 링크로 안내한다.",
           "만드는 법: `python3 youtube_shorts_generator/build_pinned_list.py` (데이터를 바꾸면 다시 실행).", ""]
    for r in rows:
        out += [f"## {r['date']} {r['time']} · {r['id']}", f"- 제목: {r['title']}",
                f"- 쇼츠: https://youtube.com/shorts/{r['vid']}", "", "```", r["pin"], "```", ""]
    return "\n".join(out)


PAGE = (HERE / "pinned_page.html").read_text()


def page(rows):
    data = json.dumps([dict(vid=r["vid"], date=r["date"], time=r["time"], title=r["title"], pin=r["pin"]) for r in rows], ensure_ascii=False)
    data = data.replace("</", "<\\/")
    return PAGE.replace("__DATA__", data).replace("__N__", str(len(rows)))


if __name__ == "__main__":
    rows = load()
    (HERE / "PINNED_COMMENTS.md").write_text(md(rows))
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(page(rows))
    print(len(rows), "videos;", rows[0]["date"], "→", rows[-1]["date"])
