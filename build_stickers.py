# -*- coding: utf-8 -*-
"""어린양 칭찬 스티커 · 선생님 자료실 (/teachers/stickers/)
실행: python3 build_stickers.py && python3 site_chrome.py          (페이지만)
      python3 build_stickers.py --assets && python3 site_chrome.py (PDF·PNG까지 다시 만들기)
--assets 에는 cairosvg(pip)와 Pretendard 글꼴(fontconfig에 설치)이 필요하다.

- 스티커 12종: stickers_data.py(글자·종류), 그림은 lamb_art.py(코드로 그린 원본, 기준 그림 images/stickers/lamb-2027.png).
- 만드는 파일: images/stickers/png/*.png(투명 1000px), png-notext/*.png, teachers/stickers/*.pdf, teachers/stickers/lamb-stickers-png.zip
- 칭찬판·출석판은 페이지에서 이름을 넣어 바로 인쇄(SVG). 이름은 이 기기 localStorage(crs_stk_v1)에만 저장.
  무료: 칭찬판 20칸, 교회 이름만 넣어 인쇄, 아래 표시 있음.
  절기팩·올인원(S1 코드, auth.js checkAuthStatus의 code가 CRS-S1-) 전용(2026-12-19부터, 1일·7일·1개월·3개월 이용권 제외): 부서·반·약속·아이 이름 넣기, 10칸·30칸·2027 출석판, 반 명단 전체 한 번에, 아래 표시 숨기기.
  (2026-12-13 유료화 강화: 빈 10·30칸·출석판 PDF는 무료 내려받기에서 뺌)
"""
import base64
import datetime
import io
import json
import os
import re
import sys
import zipfile

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import verse_lib as vl
import lamb_art as L
import stickers_data as D
from sticker_svg import sticker_inner, sticker_svg, FONT

PATH = "/teachers/stickers/"
OUT = os.path.join(ROOT, "teachers", "stickers")
IMG = os.path.join(ROOT, "images", "stickers")
BASE_IMG = "/images/stickers/lamb-2027.png"   # 만두가 보낸 기준 그림(2027 어린양)

TEXT = vl.load_text()
VERSES = {"praise": ("시편", 23, 1), "attend": ("시편", 122, 1)}


def vtext(key):
    b, c, v = VERSES[key]
    return TEXT[(vl.KO_BOOKS.index(b) + 1, c, v)], f"{b} {c}:{v}"


# ---------------- 판 그리기 (단위 mm, A4 210×297) ----------------
def stk(n, x, y, d, text=True):
    """스티커 n을 (x,y) 왼쪽 위, 지름 d mm로."""
    return f'<g transform="translate({x:.2f},{y:.2f}) scale({d / 200:.4f})">{sticker_inner(n, text)}</g>'


def svg_a4(body, cls=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 210 297" width="210mm" height="297mm" class="{cls}">'
            f'<rect width="210" height="297" fill="#fff"/>{body}</svg>')


def t(x, y, s, size, weight=700, fill=L.INK, anchor="start", cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{c}{extra}>{esc(s)}</text>'


def frame(color="#fffaf0"):
    return f'<rect x="7" y="7" width="196" height="283" rx="9" fill="{color}" stroke="{L.INK}" stroke-width=".8"/>'


def name_line(x, y, label, w, cls, size=6):
    return (t(x, y, label, 4.2, 700, "#8a6f5f") +
            f'<line x1="{x + len(label) * 4.4 + 2:.1f}" y1="{y + 1.4:.1f}" x2="{x + len(label) * 4.4 + 2 + w:.1f}" y2="{y + 1.4:.1f}" stroke="#bfa999" stroke-width=".4"/>' +
            t(x + len(label) * 4.4 + 4, y, "", size, 800, L.INK, cls=cls))


def brand(y=284.5):
    return t(105, y, "crossero.com 십자가로세로 · 선생님 자료실 · 어린양 칭찬 스티커", 2.8, 500, "#a8968a", "middle", cls="f-brand")


def praise_board(n_cells=20, img=BASE_IMG):
    cols, rows = {10: (5, 2), 20: (5, 4), 30: (6, 5)}[n_cells]
    out = [frame()]
    # 머리: 손 흔드는 어린양 + 제목
    out.append(stk(11, 14, 13, 40, text=False))
    out.append(t(60, 30, "어린양 칭찬판", 13, 900))
    out.append(t(60, 39.5, "잘한 일이 있을 때마다 스티커를 한 장씩 붙여요", 4.4, 600, "#6b5446"))
    out.append(name_line(60, 50, "이름", 46, "f-name", 7) + name_line(132, 50, "반", 40, "f-class", 6))
    out.append(t(196, 18, "", 4, 700, "#8a6f5f", "end", cls="f-church"))
    # 칸 (뱀 모양 길)
    x0, x1, y0, y1 = 22, 188, 74, 224 if n_cells != 10 else 160
    px = (x1 - x0) / (cols - 1)
    py = (y1 - y0) / (rows - 1) if rows > 1 else 0
    r = 13 if n_cells != 30 else 12.2
    pts = []
    for i in range(n_cells):
        rr, cc = divmod(i, cols)
        if rr % 2:
            cc = cols - 1 - cc
        pts.append((x0 + cc * px, y0 + rr * py))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" fill="none" stroke="#e7d7c4" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
    out.append(f'<path d="{d}" fill="none" stroke="#cdb59e" stroke-width=".6" stroke-dasharray="1.6 1.6"/>')
    cats = list(D.CATS.values())
    for i, (x, y) in enumerate(pts):
        bg = cats[i % 6][1]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{L.INK}" stroke-width=".6"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 1.6}" fill="{bg}" stroke="#d9c6b3" stroke-width=".35" stroke-dasharray="1.2 1"/>')
        out.append(t(x, y + 2.6, str(i + 1), 7.5, 800, "#d2bfae", "middle", extra=' fill-opacity=".9"'))
        if (i + 1) % 10 == 0 and i + 1 != n_cells:
            out.append(f'<g transform="translate({x + r * .72:.1f},{y - r * .72:.1f}) scale(.13)">{L.star(0, 0, 20, sw=4)}</g>')
    sx, sy = pts[0]
    out.append(f'<rect x="{sx - 9:.1f}" y="{sy - r - 7.2:.1f}" width="18" height="6" rx="3" fill="{L.GREEN}" stroke="{L.INK}" stroke-width=".4"/>' + t(sx, sy - r - 2.8, "출발", 3.6, 800, L.INK, "middle"))
    gx, gy = pts[-1]
    out.append(f'<g transform="translate({gx + r * .55:.1f},{gy - r * .75:.1f}) scale(.2)">{L.star(0, 0, 20, sw=3)}</g>')
    # 다 모으면
    gy0 = (y1 + 21) if n_cells != 10 else 190
    out.append(f'<rect x="20" y="{gy0:.1f}" width="170" height="17" rx="8.5" fill="#fff" stroke="{L.INK}" stroke-width=".6"/>')
    out.append(f'<g transform="translate(28,{gy0 + 8.5:.1f}) scale(.32)">{L.heart(0, 4, 1)}</g>')
    out.append(t(36, gy0 + 10.6, f"{n_cells}칸을 다 모으면", 4.6, 800, "#c43d61"))
    out.append(t(76, gy0 + 10.8, "", 5.4, 800, L.INK, cls="f-goal"))
    out.append(f'<line x1="76" y1="{gy0 + 12.5:.1f}" x2="184" y2="{gy0 + 12.5:.1f}" stroke="#d6c4b4" stroke-width=".35"/>')
    v, ref = vtext("praise")
    out.append(t(105, 272, f"“{v}”", 4.6, 700, "#5d4537", "middle"))
    out.append(t(105, 278, ref, 3.4, 500, "#8a6f5f", "middle"))
    out.append(brand())
    return svg_a4("".join(out), "board")


def sundays(year):
    d = datetime.date(year, 1, 1)
    d += datetime.timedelta(days=(6 - d.weekday()) % 7)
    out = []
    while d.year == year:
        out.append(d)
        d += datetime.timedelta(days=7)
    return out


SPECIAL_2027 = {  # 날짜(MM-DD): 표시 — 설날 2027-02-07(일, 연휴 2/6~9). 추수감사는 교회마다 달라 11월 셋째 주일로 표시
    "01-03": "새해 첫 주일", "02-07": "설날", "03-28": "부활절", "05-02": "어린이주일",
    "11-21": "추수감사", "12-26": "한 해 마무리",
}


def attend_board(year=2027, img=BASE_IMG):
    days = sundays(year)
    out = [frame("#fffdf6")]
    out.append(f'<image x="10" y="9" width="62" height="41.3" href="{img}" xlink:href="{img}" preserveAspectRatio="xMidYMid meet"/>')
    out.append(t(76, 27, f"{year} 출석판", 13, 900))
    out.append(t(76, 36, "예배에 온 날 어린양 스티커를 붙여요 · 1년 52주", 4.3, 600, "#6b5446"))
    out.append(name_line(76, 47, "이름", 44, "f-name", 7) + name_line(146, 47, "반", 30, "f-class", 6))
    out.append(t(196, 15.5, "", 4, 700, "#8a6f5f", "end", cls="f-church"))
    cols, pxs, pys, x0, y0, r = 7, 26.2, 26.4, 26.4, 70, 11.4
    mcol = ["#fff3c2", "#ebe3fb", "#dcefff", "#e6f4d2", "#ffe2e8", "#ffe9d2"]
    for i, d in enumerate(days):
        rr, cc = divmod(i, cols)
        x, y = x0 + cc * pxs, y0 + rr * pys
        bg = mcol[(d.month - 1) % 6]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{bg}" stroke="{L.INK}" stroke-width=".5"/>')
        out.append(t(x, y + 1.6, f"{d.month}/{d.day}", 4.6, 800, "#b9a593", "middle"))
        sp = SPECIAL_2027.get(d.strftime("%m-%d")) if year == 2027 else None
        if sp:
            out.append(f'<rect x="{x - 10.5:.1f}" y="{y + r - 2.6:.1f}" width="21" height="4.6" rx="2.3" fill="{L.RED}" stroke="{L.INK}" stroke-width=".3"/>')
            out.append(t(x, y + r + .8, sp, 2.9, 800, "#fff", "middle"))
    # 남은 칸: 1년 개근 칸
    last = len(days)
    rr, cc = divmod(last, cols)
    x = x0 + cc * pxs - r
    y = y0 + rr * pys - r
    w = (cols - cc) * pxs - (pxs - 2 * r)
    out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{2 * r:.1f}" rx="{r}" fill="#fff" stroke="{L.INK}" stroke-width=".5" stroke-dasharray="1.4 1"/>')
    out.append(f'<g transform="translate({x + 12:.1f},{y + r:.1f}) scale(.22)">{L.star(0, 0, 20, sw=3)}</g>')
    out.append(t(x + 22, y + r - 1, "52주 다 오면", 3.8, 800, "#c43d61") + t(x + 22, y + r + 4.4, "", 4.4, 800, L.INK, cls="f-goal"))
    v, ref = vtext("attend")
    out.append(t(105, 276, f"“{v}”", 4.2, 700, "#5d4537", "middle"))
    out.append(t(105, 281.2, ref + " · 추수감사주일 등 교회 일정은 교회마다 달라요", 3, 500, "#8a6f5f", "middle"))
    out.append(brand(286.4))
    return svg_a4("".join(out), "board")


def sheet(big=True):
    """A4 스티커 시트. big: 40mm 24개(12종×2, 글자 있음) / small: 22mm 70개(글자 없음, 칭찬판 칸에 맞춤)."""
    out = []
    if big:
        cols, rows, d, pitch, x0, y0 = 4, 6, 40, 45, 17.5, 16
        order = [i % 12 + 1 for i in range(24)]
        title = "어린양 칭찬 스티커 40mm · 12종 × 2 · 실제 크기(100%)로 인쇄"
    else:
        cols, rows, d, pitch, x0, y0 = 7, 10, 22, 26, 13, 15.5
        order = [i % 12 + 1 for i in range(60)] + [11, 1, 3, 5, 7, 9, 11, 1, 2, 12]
        title = "어린양 칭찬 스티커 22mm(칭찬판·출석판 칸용) · 70개 · 실제 크기(100%)로 인쇄"
    out.append(t(105, 9.5, title, 3.2, 600, "#8a7a70", "middle"))
    k = 0
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * pitch, y0 + r * pitch
            out.append(f'<circle cx="{x + d / 2:.2f}" cy="{y + d / 2:.2f}" r="{d / 2 + .6:.2f}" fill="none" stroke="#d0c6bf" stroke-width=".25" stroke-dasharray="1 1"/>')
            out.append(stk(order[k], x, y, d, text=big))
            k += 1
    out.append(t(105, 291.5, "crossero.com 십자가로세로 선생님 자료실 · A4 전지 스티커 라벨지에 인쇄 후 점선을 따라 오리세요", 3, 500, "#a8968a", "middle"))
    return svg_a4("".join(out), "sheet")


# ---------------- 파일 만들기 ----------------
def base_img_data():
    p = os.path.join(ROOT, BASE_IMG.lstrip("/"))
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()


def assets():
    import cairosvg
    os.makedirs(OUT, exist_ok=True)
    for sub in ("png", "png-notext"):
        os.makedirs(os.path.join(IMG, sub), exist_ok=True)
    zbuf = io.BytesIO()
    z = zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED)
    for num, cat, label, slug in D.STICKERS:
        for sub, text in (("png", True), ("png-notext", False)):
            fn = f"{num:02d}-{slug}.png"
            data = cairosvg.svg2png(bytestring=sticker_svg(num, text).encode(), output_width=1000, output_height=1000)
            open(os.path.join(IMG, sub, fn), "wb").write(data)
            z.writestr(("어린양스티커_글자있음/" if text else "어린양스티커_글자없음/") + f"{num:02d}_{label.replace('!', '').replace(' ', '')}.png", data)
        # 페이지용 작은 그림
        th = cairosvg.svg2png(bytestring=sticker_svg(num, True).encode(), output_width=320, output_height=320)
        open(os.path.join(IMG, "png", f"{num:02d}-{slug}_t.png"), "wb").write(th)
    z.writestr("사용 안내.txt", "어린양 칭찬 스티커 12종 (십자가로세로 crossero.com)\n\n"
               "교회·교회학교·가정에서 아이들 칭찬용으로 자유롭게 인쇄해 쓰세요.\n"
               "판매·재배포(다른 사이트에 올리기)는 하지 말아 주세요.\n"
               "A4 인쇄용 PDF와 칭찬판·출석판: https://crossero.com/teachers/stickers/\n")
    z.close()
    open(os.path.join(OUT, "lamb-stickers-png.zip"), "wb").write(zbuf.getvalue())
    img = base_img_data()
    pdfs = {
        "lamb-stickers-40mm-a4.pdf": sheet(True),
        "lamb-stickers-22mm-a4.pdf": sheet(False),
        "praise-board-20.pdf": praise_board(20),  # 무료 맛보기는 20칸 빈 판 하나
    }
    for fn, s in pdfs.items():
        cairosvg.svg2pdf(bytestring=s.encode(), write_to=os.path.join(OUT, fn))
    # 미리보기 그림(시트·판)과 공유 이미지
    from PIL import Image
    for fn, s in (("sheet-40mm", sheet(True)), ("attendance-2027", attend_board(2027, img)), ("praise-board-20", praise_board(20))):
        im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(), output_width=900))).convert("RGB")
        im.save(os.path.join(IMG, fn + ".jpg"), quality=84, optimize=True)
    og = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="#fffaf0"/>'
          + "".join(f'<g transform="translate({60 + (i % 6) * 182},{150 + (i // 6) * 200}) scale(.86)">{sticker_inner(i + 1)}</g>' for i in range(12))
          + f'<text x="600" y="92" font-family="{FONT}" font-size="54" font-weight="900" fill="{L.INK}" text-anchor="middle">주일학교 어린양 칭찬 스티커 12종</text>'
          + f'<text x="600" y="600" font-family="{FONT}" font-size="26" font-weight="600" fill="#6b5446" text-anchor="middle">무료 인쇄 · 칭찬판 · 2027 출석판 · crossero.com</text></svg>')
    os.makedirs(os.path.join(ROOT, "images", "og"), exist_ok=True)
    cairosvg.svg2png(bytestring=og.encode(), write_to=os.path.join(ROOT, "images", "og", "stickers.png"), output_width=1200)
    print("파일:", ", ".join(pdfs), "+ PNG 24장, zip")


# ---------------- 페이지 ----------------
CSS = """
.st-sum{background:#fffaf0;border:1px solid #f0dcc0;border-radius:14px;padding:14px 16px;margin:0 0 16px;font-size:16.5px;line-height:1.85;word-break:keep-all}
.st-sum b{color:#7a3e1d}
.st-season{background:#fff3f3;border:1px solid #f6c9c9;border-radius:14px;padding:12px 14px;margin:0 0 18px;font-size:15px;line-height:1.75;word-break:keep-all}
.st-cats{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:10px 0 6px}
.st-cat{border:1px solid #eadfd3;border-radius:16px;padding:12px;background:#fff}
.st-cat h3{margin:0 0 2px;font-size:17px;color:#4a2a1f}.st-cat p{margin:0 0 8px;font-size:13.5px;color:#6b5446;line-height:1.55}
.st-cat .row{display:flex;gap:8px}.st-cat figure{margin:0;flex:1;text-align:center}.st-cat img{width:100%;max-width:130px;height:auto}
.st-cat figcaption{font-size:13px;color:#4a2a1f;font-weight:700}
.st-dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:10px 0}
.st-dl a{display:flex;gap:10px;align-items:center;border:1.5px solid #e2cdb6;border-radius:14px;padding:12px;text-decoration:none;color:#3b2418;background:#fff;min-height:48px}
.st-dl a:hover{border-color:#e23b3b;background:#fff8f3}.st-dl a i{font-style:normal;font-size:26px}.st-dl a b{display:block;font-size:15.5px}.st-dl a span{display:block;font-size:13px;color:#7a6556}
.st-tip{font-size:14px;color:#5d4537;background:#f8f4ee;border-radius:12px;padding:10px 12px;line-height:1.7;margin:8px 0 0}
.st-how{counter-reset:h;list-style:none;padding:0;margin:8px 0}.st-how li{position:relative;padding:8px 0 8px 40px;border-bottom:1px dashed #eadfd3;line-height:1.7;font-size:15.5px;word-break:keep-all}
.st-how li:before{counter-increment:h;content:counter(h);position:absolute;left:4px;top:9px;width:26px;height:26px;border-radius:50%;background:#e23b3b;color:#fff;font-weight:800;text-align:center;line-height:26px;font-size:14px}
.st-how img{width:34px;height:34px;vertical-align:middle;margin-right:4px}
.st-form{display:grid;grid-template-columns:1fr;gap:6px;max-width:560px}
.st-form label{font-weight:700;font-size:14.5px;margin-top:6px}
.st-form input[type=text],.st-form textarea{font:inherit;font-size:16px;padding:10px 12px;border:1px solid #cfdcec;border-radius:10px}
.st-form textarea{min-height:92px}
.st-seg{display:flex;flex-wrap:wrap;gap:6px}.st-seg button{border:1.5px solid #e2cdb6;background:#fff;border-radius:999px;padding:8px 14px;font:inherit;font-size:14.5px;cursor:pointer;min-height:42px;color:#3b2418}
.st-seg button[aria-pressed=true]{border-color:#e23b3b;background:#fff1ee;font-weight:800}
.st-lock{font-size:14px;background:#f4f8ff;border:1px solid #cfe0f7;border-radius:12px;padding:10px 12px;line-height:1.7;margin-top:8px;transition:box-shadow .3s}
.st-lock.st-hl{box-shadow:0 0 0 4px #ffd43b}
.st-pl{font-size:12px;font-weight:600;color:#0b5cad}#stPaidFields{display:contents}.st-form input:disabled,.st-form textarea:disabled{background:#f3f1ee;color:#999}
.st-lock ul{margin:6px 0;padding-left:18px}.st-buy{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.st-buy a{display:inline-block;border-radius:10px;padding:9px 14px;font-weight:800;text-decoration:none;font-size:14.5px;min-height:44px;box-sizing:border-box}
.st-buy .b1{background:#e23b3b;color:#fff}.st-buy .b2{background:#fff;color:#3b2418;border:1.5px solid #e2cdb6}.st-buy .b3{color:#0b5cad;text-decoration:underline;font-weight:600}
.st-seg button.lk:after{content:' 🔒';font-size:12px}
.st-tools{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.st-tools .main{background:#e23b3b;color:#fff;border:0;border-radius:12px;padding:12px 18px;font:inherit;font-weight:800;font-size:16px;cursor:pointer;min-height:48px}
#stStage{background:#efe9e2;border-radius:14px;padding:12px;overflow:hidden}
#stPaper{transform-origin:top left;width:794px}#stPaper svg{display:block;width:794px;height:1123px;box-shadow:0 2px 10px rgba(0,0,0,.15)}
#stPrintBox{display:none}
.st-prev{display:block;width:100%;max-width:520px;height:auto;border:1px solid #e6dccf;border-radius:10px;margin:8px auto}
@media print{
  body[data-p] main>*:not(#stPrintBox),body[data-p] header,body[data-p] footer,body[data-p] nav,body[data-p] .rx{display:none!important}
  body[data-p] #stPrintBox{display:block!important}
  body[data-p] .r-wrap{padding:0!important;max-width:none!important;margin:0!important}
  #stPrintBox svg{display:block;width:210mm;height:296.5mm;break-after:page;page-break-after:always}
  #stPrintBox svg:last-child{break-after:auto;page-break-after:auto}
  #stPrintBox .no-brand .f-brand{display:none}
}
"""

JS = r"""
(function(){var h=document.getElementById('stRxHead'),b=document.querySelector('.rx[data-item="p:/teachers/stickers/"]');if(!h||!b)return;var f=function(){h.hidden=b.hidden;};f();if(window.MutationObserver)new MutationObserver(f).observe(b,{attributes:true,attributeFilter:['hidden']});})();
(function(){
  var KEY='crs_stk_v1';
  function $(i){return document.getElementById(i);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  var pass=false;try{var _u=(typeof checkAuthStatus==='function')&&checkAuthStatus();pass=!!(_u&&(/^(S1|H6|Y1|ADM)$/.test(_u.kind||'')||/^CRS-(S1|H6|Y1)-/i.test(_u.code||'')));}catch(e){}  // 2026-12-19: 절기팩·올인원(S1)과 기존 6개월·1년 이용권만, 1일·7일·1개월·3개월(M3) 이용권으로는 안 열림
  var FREE={p20:1};
  function locked(){return !pass&&!FREE[S.b];}
  var S={b:'p20',names:'',cls:'',goal:'',brand:true};
  try{var o=JSON.parse(localStorage.getItem(KEY)||'null');if(o)for(var k in o)S[k]=o[k];}catch(e){}
  var q=new URLSearchParams(location.search);if(q.get('b')&&$('tpl-'+q.get('b')))S.b=q.get('b');
  var church='';try{church=localStorage.getItem('crs_church')||'';}catch(e){}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
  function names(){if(!pass)return [];return S.names.split(/\n/).map(function(x){return x.trim().slice(0,12);}).filter(Boolean);}
  function board(nm){
    var tp=$('tpl-'+S.b);var w=document.createElement('div');w.innerHTML=tp.innerHTML.trim();var s=w.firstChild;
    function set(c,v){[].forEach.call(s.querySelectorAll('.'+c),function(e){e.textContent=v;});}
    set('f-name',nm||'');set('f-class',pass?S.cls:'');set('f-goal',pass?S.goal:'');set('f-church',church);
    if(pass&&!S.brand)s.classList.add('no-brand');
    return s;
  }
  function mark(s){
    var ns='http://www.w3.org/2000/svg',g=document.createElementNS(ns,'g');g.setAttribute('class','st-wm');
    for(var y=40;y<297;y+=62){var t=document.createElementNS(ns,'text');t.setAttribute('x','105');t.setAttribute('y',y);t.setAttribute('text-anchor','middle');t.setAttribute('transform','rotate(-28 105 '+y+')');t.setAttribute('font-size','15');t.setAttribute('font-weight','800');t.setAttribute('fill','#e23b3b');t.setAttribute('fill-opacity','.22');t.textContent='미리보기 · 절기팩';g.appendChild(t);}
    s.appendChild(g);return s;
  }
  function scale(){var st=$('stStage'),pp=$('stPaper');pp.style.transform='none';var w=st.clientWidth-24,k=Math.min(1,w/794);pp.style.transform='scale('+k+')';st.style.height=(1123*k+24)+'px';}
  function render(){
    var n=names(),lk=locked(),bd=board(n[0]||'');if(lk)mark(bd);$('stPaper').innerHTML='';$('stPaper').appendChild(bd);scale();
    $('stPrint').textContent=lk?'🔒 절기팩으로 인쇄':'🖨️ 인쇄하기';
    $('stCount').textContent=pass?(n.length>1?n.length+'장 한꺼번에 인쇄돼요':''):(lk?'이 판은 교회 절기팩으로 인쇄해요. 아래 미리보기는 볼 수 있어요.':'무료: 교회 이름만 넣은 칭찬판이 인쇄돼요');
    [].forEach.call(document.querySelectorAll('[data-b]'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-b')===S.b?'true':'false');});
    $('stGoalWrap').style.display='contents';
  }
  document.addEventListener('click',function(e){var b=e.target.closest('[data-b]');if(b){S.b=b.getAttribute('data-b');render();save();track('stk_board',{b:S.b});}});
  var pg=document.createElement('style');document.head.appendChild(pg);
  $('stPrint').onclick=function(){
    if(!pass&&locked()){var lb=$('stLock');lb.classList.add('st-hl');lb.scrollIntoView({behavior:'smooth',block:'center'});setTimeout(function(){lb.classList.remove('st-hl');},1600);track('stk_lock',{b:S.b});return;}
    var n=names();if(!n.length)n=[''];
    var box=$('stPrintBox');box.innerHTML='';n.slice(0,60).forEach(function(nm){box.appendChild(board(nm));});
    pg.textContent='@media print{@page{size:A4 portrait;margin:0}}';
    document.body.setAttribute('data-p','board');
    track('stk_print',{b:S.b,pass:pass?1:0,n:names().length,named:church?1:0});
    setTimeout(render,400);
    setTimeout(function(){crsPrint(function(){document.body.removeAttribute('data-p');$('stPrintBox').innerHTML='';});},60);
  };
  // 아이폰 사파리는 print()가 바로 돌아온다. 그 자리에서 인쇄 영역을 지우면 빈 종이가 나올 수 있어, 정리는 인쇄 뒤 화면을 다시 만질 때 한다(데스크톱은 인쇄 창이 닫힌 뒤 바로).
  function crsPrint(td){var t=Date.now();window.print();if(Date.now()-t>400){if(td)td();return;}var t0=Date.now(),E=['pointerdown','keydown','touchstart'];var f=function(){if(Date.now()-t0<1500)return;E.forEach(function(e){window.removeEventListener(e,f,true);});if(td)td();};E.forEach(function(e){window.addEventListener(e,f,true);});}
  [].forEach.call(document.querySelectorAll('a[data-dl]'),function(a){a.addEventListener('click',function(){track('stk_download',{f:a.getAttribute('data-dl')});});});
  $('cn').value=church;$('cn').addEventListener('input',function(){church=this.value.trim().slice(0,30);try{localStorage.setItem('crs_church',church);}catch(e){}render();});
  $('stCls').value=S.cls;$('stCls').addEventListener('input',function(){S.cls=this.value.slice(0,14);render();save();});
  $('stGoal').value=S.goal;$('stGoal').addEventListener('input',function(){S.goal=this.value.slice(0,22);render();save();});
  $('stNames').value=S.names;$('stNames').addEventListener('input',function(){S.names=this.value.slice(0,3000);render();save();});
  $('stClear').onclick=function(){S.names='';$('stNames').value='';render();save();};
  if(pass)[].forEach.call(document.querySelectorAll('.st-seg .lk'),function(b){b.classList.remove('lk');});
  if(!pass){[].forEach.call(document.querySelectorAll('#stPaidFields input,#stPaidFields textarea'),function(x){x.disabled=true;x.placeholder='교회 절기팩이 있으면 쓸 수 있어요';});}else{[].forEach.call(document.querySelectorAll('.st-pl'),function(x){x.hidden=true;});}
  $('stPassOn').hidden=!pass;$('stLock').style.display=pass?'none':'';$('stBrand').checked=!S.brand;
  $('stBrand').onchange=function(){S.brand=!this.checked;render();save();};
  window.addEventListener('resize',scale);
  render();
})();
"""

USES = [  # (스티커 번호, 언제)
    (11, "예배에 온 아이를 맞으며 <b>출석</b> 스티커. 새친구가 오면 ‘새친구 환영해요!’"),
    (8, "찬양·기도 시간에 함께하면 <b>기도</b>·<b>참여</b> 스티커"),
    (5, "공과 시간에 말씀을 배우고 암송하면 <b>말씀</b> 스티커"),
    (6, "<a href=\"/teachers/sunday-school-puzzles.html\">주일학교 성경 퍼즐</a>을 다 풀면 ‘성경 퍼즐 완성!’"),
    (9, "친구를 챙기고 간식을 나누면 <b>사랑</b> 스티커"),
    (1, "칭찬판 칸이 다 차면 약속한 선물을 주고, 새 칭찬판으로 다시 시작해요"),
]


def page():
    title = "주일학교 칭찬 스티커 무료 인쇄 | 어린양 칭찬 스티커 12종 · 칭찬판 · 2027 출석판 | 십자가로세로"
    desc = ("교회학교 선생님이 매주 쓰는 어린양 칭찬 스티커 12종(칭찬·기도·말씀·참여·사랑·출석). A4 스티커 용지 PDF, 투명 PNG, "
            "칭찬판 20칸(교회 이름)도 무료. 아이 이름 넣기와 2027 출석판은 교회 절기팩으로.")
    faq = [
        ("스티커는 어떤 종이에 인쇄하나요?", "문구점이나 온라인에서 파는 A4 전지 스티커 라벨지(한 장이 통째로 스티커인 종이)에 인쇄한 뒤 점선을 따라 가위로 오리면 돼요. 일반 종이에 인쇄해 풀로 붙여도 됩니다. 40mm 원형 펀치가 있으면 더 빨라요."),
        ("인쇄하면 크기가 달라져요.", "인쇄 창에서 배율을 ‘실제 크기’ 또는 100%로 고르세요. ‘페이지에 맞춤’으로 인쇄하면 스티커가 칭찬판 칸보다 작게 나와요."),
        ("22mm 스티커는 무엇에 쓰나요?", "칭찬판과 출석판의 동그란 칸(지름 22~26mm)에 꼭 맞는 크기예요. 40mm는 아이 옷·공책에 붙여 주는 큰 칭찬 스티커예요."),
        ("무료로 써도 되나요?", "교회·교회학교·가정에서 아이들을 칭찬하는 데는 자유롭게 인쇄해 쓰셔도 돼요. 스티커 파일을 판매하거나 다른 사이트에 다시 올리는 것은 하지 말아 주세요."),
        ("아이 이름을 넣어도 괜찮나요?", "이름은 지금 쓰는 기기의 브라우저에만 저장되고 서버로 보내지 않아요. 다 쓴 뒤에는 ‘이름 지우기’를 누르세요."),
        ("반 아이들 이름을 한 번에 넣어 인쇄할 수 있나요?", "교회 절기팩(5,900원)이 있으면 부서·반·약속·아이 이름을 넣고 2027 출석판과 칭찬판 10칸·30칸을 만들 수 있어요. 반 명단 전체(최대 60장)도 한 번에 인쇄하고 아래 표시를 숨길 수 있어요. 부활절 스티커팩과 성경 색칠북까지 원하면 교사용 올인원(8,900원)을 선택하세요. 이미 쓰고 계신 6개월·1년 이용권으로도 열리고, 1일·7일·1개월·3개월 이용권으로는 열리지 않아요. 절기팩이 없으면 칭찬판 20칸에 교회 이름만 넣어 무료로 인쇄할 수 있어요."),
        ("2027 출석판은 무료인가요?", "2027 출석판과 칭찬판 10칸·30칸은 교회 절기팩 기능이에요(이미 쓰고 계신 6개월·1년 이용권으로도 열려요). 절기팩 없이도 판을 고르고 이름을 넣어 미리보기는 볼 수 있어요."),
        ("추수감사주일 날짜가 우리 교회와 달라요.", "출석판의 추수감사(11월 셋째 주일)는 많이 쓰는 날을 표시한 거예요. 교회마다 다르니 필요하면 손으로 고쳐 쓰세요. 설날(2월 7일)과 부활절(3월 28일)은 2027년 달력 기준이에요."),
    ]
    ld = br.jsonld(
        {"@context": "https://schema.org", "@type": "Article", "headline": title.split(" | ")[0], "description": desc, "inLanguage": "ko",
         "dateModified": bd.TODAY, "author": {"@type": "Organization", "name": "십자가로세로"},
         "publisher": {"@type": "Organization", "name": "십자가로세로", "url": SITE}, "mainEntityOfPage": SITE + PATH,
         "image": SITE + "/images/og/stickers.png"},
        br.faq_ld(faq),
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "교사 허브", "item": SITE + "/teachers/"},
            {"@type": "ListItem", "position": 2, "name": "어린양 칭찬 스티커", "item": SITE + PATH}]})
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/stickers.png", extra_css=CSS)
    cats = []
    for key, (name, bg, band, when) in D.CATS.items():
        figs = "".join(f'<figure><img src="/images/stickers/png/{n:02d}-{slug}_t.png" alt="어린양 {esc(name)} 스티커: {esc(lab)}" width="130" height="130" loading="lazy"><figcaption>{esc(lab)}</figcaption></figure>'
                       for n, c, lab, slug in D.STICKERS if c == key)
        cats.append(f'<div class="st-cat" style="background:{bg}55"><h3 style="color:{band}">{esc(name)} 스티커</h3><p>{esc(when)}</p><div class="row">{figs}</div></div>')
    dl = [("📄", "40mm 스티커 A4 (12종×2)", "아이에게 바로 붙여 주는 큰 스티커", "lamb-stickers-40mm-a4.pdf"),
          ("📄", "22mm 스티커 A4 (70개)", "칭찬판·출석판 칸에 꼭 맞는 크기", "lamb-stickers-22mm-a4.pdf"),
          ("🗂️", "투명 PNG 24장 (zip)", "글자 있음·없음 · 학습지·PPT·굿노트에", "lamb-stickers-png.zip"),
          ("🐑", "칭찬판 20칸 (빈 판)", "이름 없이 바로 인쇄", "praise-board-20.pdf")]
    dlh = '<div class="st-dl">' + "".join(
        f'<a href="{PATH}{fn}" download data-dl="{fn}"><i>{i}</i><span style="color:inherit;font-size:inherit"><b>{esc(n)}</b><span>{esc(d)}</span></span></a>' for i, n, d, fn in dl) + "</div>"
    dlh += '<p class="st-tip" style="margin-top:4px">📅 <b>2027 출석판</b>과 칭찬판 10칸·30칸은 <a href="#make">아래</a>에서 이름을 넣어 만들어요(교회 절기팩).</p>'
    uses = "".join(f'<li><img src="/images/stickers/png/{n:02d}-{D.STICKERS[n - 1][3]}_t.png" alt="" width="34" height="34">{u}</li>' for n, u in USES)
    tpls = {"p10": praise_board(10), "p20": praise_board(20), "p30": praise_board(30), "a27": attend_board(2027)}
    tplh = "".join(f'<template id="tpl-{k}">{v}</template>' for k, v in tpls.items())
    rel = [("🐣", "부활절 어린양 스티커 12종", "종려주일·고난주간·부활절용 · A4 인쇄 파일 2,900원", "/teachers/stickers/easter/"),
           ("📅", "새해~설 교회 절기팩", "출석판·칭찬판 맞춤 제작과 절기 자료 · 5,900원 / 스티커·색칠북 포함 올인원 8,900원", "/church-pack/"),
           ("🧩", "주일학교 성경 퍼즐", "다 풀면 ‘성경 퍼즐 완성!’ 스티커", "/teachers/sunday-school-puzzles.html"),
           ("⛺", "겨울성경학교 진행 꾸러미", "진행표·공과·퀴즈·수료증", "/teachers/bible-school/"),
           ("🧠", "성경 암송 챌린지", "외우면 ‘말씀을 배웠어요’ 스티커", "/memorize/"),
           ("📝", "성경 활동지 만들기", "빈칸 채우기·단어 찾기", "/worksheet/"),
           ("🖨️", "교회 행사 전단지", "겨울성경학교 안내·신청서", "/flyer/?e=winter")]
    relh = '<div class="r-grid">' + "".join(f'<a class="r-card" href="{u}" data-ga="stk_related" data-ga-label="{esc(u)}"><i>{i}</i><b>{esc(n)}</b><span>{esc(d)}</span></a>' for i, n, d, u in rel) + "</div>"
    body = f"""<main class="r-wrap">
<p style="margin:0"><a href="/teachers/">← 교사 허브</a></p>
<h1>주일학교 칭찬 스티커, 어린양 12종 무료 인쇄</h1>
<div class="st-sum"><b>결론부터:</b> 교회학교에서 매주 쓰는 <b>어린양 칭찬 스티커 12종</b>(칭찬·기도·말씀·참여·사랑·출석)을 A4 스티커 용지에 바로 인쇄하세요. 스티커와 <a href="#make">칭찬판 20칸</a>(교회 이름 넣기)은 무료, 가입 없이 써요. 아이 이름·부서를 넣은 판과 <a href="#make">2027 출석판</a>은 교회 절기팩(5,900원)으로 반 전체를 한 번에 뽑을 수 있어요.</div>
<div class="st-season">🗓️ <b>지금 준비하면 좋아요:</b> 2027년 첫 주일은 <b>1월 3일</b>이에요. 새 반이 시작되는 날 출석판과 칭찬판을 나눠 주고, 1월 겨울성경학교 때도 같은 스티커를 쓰면 아이들이 어린양을 기억해요.</div>
<div class="r-bar"><span>🆓 스티커 무료</span><span>🔒 가입 없음</span><span>🖨️ A4 스티커 용지</span><span>🐑 12종 · 6가지 상황</span></div>
<h2>스티커 12종, 이럴 때 주세요</h2>
<div class="st-cats">{"".join(cats)}</div>
<h2>A4로 받기</h2>
<img class="st-prev" src="/images/stickers/sheet-40mm.jpg" alt="어린양 칭찬 스티커 40mm A4 시트 미리보기" width="900" height="1273" loading="lazy">
{dlh}
<p class="st-tip">🖨️ <b>인쇄 팁:</b> A4 전지 스티커 라벨지 + 인쇄 배율 <b>실제 크기(100%)</b>. ‘페이지에 맞춤’으로 인쇄하면 칸보다 작아져요. 일반 종이에 인쇄해 풀로 붙여도 돼요.</p>
<h2>매주 이렇게 써요</h2>
<ol class="st-how">{uses}</ol>
<h2 id="make">칭찬판·출석판 만들기</h2>
<p class="r-p">판을 고르고 이름을 넣으면 A4로 인쇄돼요. 22mm 스티커가 칸에 꼭 맞아요.</p>
<div class="st-seg" role="group" aria-label="판 고르기"><button type="button" data-b="p20">칭찬판 20칸 <span class="tag tag-free">무료</span></button><button type="button" data-b="p10" class="lk">칭찬판 10칸 <span class="tag tag-paid">절기팩</span></button><button type="button" data-b="p30" class="lk">칭찬판 30칸 <span class="tag tag-paid">절기팩</span></button><button type="button" data-b="a27" class="lk">2027 출석판 <span class="tag tag-paid">절기팩</span></button></div>
<div class="st-form">
<label for="cn">교회 이름 (선택)</label><input id="cn" type="text" maxlength="30" placeholder="예: 은혜교회" autocomplete="off">
<div id="stPaidFields">
<label for="stCls">부서·반 <span class="st-pl">🔒 절기팩</span></label><input id="stCls" type="text" maxlength="14" placeholder="예: 유년부 사랑반" autocomplete="off">
<span id="stGoalWrap" style="display:contents"><label for="stGoal">다 모으면 (약속·선물) <span class="st-pl">🔒 절기팩</span></label><input id="stGoal" type="text" maxlength="22" placeholder="예: 선생님과 떡볶이 파티" autocomplete="off"></span>
<label for="stNames">아이 이름 (한 줄에 한 명, 비워 두면 빈 판) <span class="st-pl">🔒 절기팩</span></label><textarea id="stNames" placeholder="김하늘&#10;이바다&#10;박온유"></textarea>
<p class="r-note" style="margin:4px 0 0">이름은 이 기기의 브라우저에만 저장되고 어디에도 보내지 않아요. <button type="button" id="stClear" style="border:0;background:none;color:#0b5cad;text-decoration:underline;font-size:13.5px;cursor:pointer;padding:0">이름 지우기</button></p>
</div>
<div id="stPassOn" hidden><label style="font-weight:400"><input type="checkbox" id="stBrand"> 아래쪽 ‘십자가로세로’ 표시 숨기기</label></div>
<div class="st-lock" id="stLock">🆓 <b>칭찬판 20칸</b>은 교회 이름만 넣어 무료로 인쇄돼요.<br>🔒 <b>교회 절기팩</b>이 있으면 1월 새 반 준비가 한 번에 끝나요.
<ul><li>부서·반, 약속, <b>아이 이름</b> 넣기</li><li><b>2027 출석판</b>과 칭찬판 10칸·30칸</li><li>반 명단 전체를 <b>한 번에</b> (최대 60장)</li><li>아래 ‘십자가로세로’ 표시 숨기기</li></ul>
<div class="st-buy"><a class="b2" href="/church-pack/" data-ga="stk_buy" data-ga-label="church_pack">교회 절기팩 5,900원</a><a class="b1" href="/church-pack/#buy" data-ga="stk_buy" data-ga-label="allinone">교사용 올인원 8,900원</a><a class="b3" href="/support.html#code-section">코드가 있어요</a></div>
<p style="margin:6px 0 0;font-size:13px;color:#556">절기팩은 2월 8일까지 무제한이에요. 이미 쓰고 계신 6개월·1년 이용권으로도 열리고, 1일·7일·1개월·3개월 이용권으로는 열리지 않아요. 교사용 올인원 8,900원에는 부활절 스티커팩과 <a href="/teachers/coloring/">성경 색칠북 32장</a>도 들어 있어요.</p></div>
</div>
<div class="st-tools"><button type="button" class="main" id="stPrint">🖨️ 인쇄하기</button><span id="stCount" style="align-self:center;font-size:14px;color:#556"></span></div>
<div id="stStage"><div id="stPaper"></div></div>
<div id="stRxHead" hidden><h2>써 보신 선생님, 어땠나요?</h2>
<p class="r-p">아래 버튼으로 알려 주시면 다음 어린양 스티커를 고를 때 참고할게요.</p></div>
<!--RX--><div class="rx" data-item="p:/teachers/stickers/" data-set="teach" hidden></div><!--/RX-->
<h2>함께 쓰면 좋은 자료</h2>
{relh}
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">어린양 그림은 십자가로세로가 직접 그렸어요. 말씀은 개역한글 본문과 글자 그대로 맞췄어요.</p>
<div id="stPrintBox"></div>
{tplh}
</main>"""
    return "\n".join([h, body, br.tail(JS)])


RXJS = "<!--RXJS--><script>window.RX_CFG={url:'https://iorlddiciajmjczjrhxc.supabase.co',key:'sb_publishable_YcU9bUP-k6yPsStKg403Tw_7KFU4P2s',pre:'crossero_rx',site:'crs'};</script><script src=\"/rx.js\" defer></script><!--/RXJS-->"


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- STICKERS-START -->.*?<!-- STICKERS-END -->", "", s, flags=re.S)
    block = ("\n  <!-- STICKERS-START -->\n"
             f"  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
             "  <!-- STICKERS-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    if "--assets" in sys.argv:
        assets()
    os.makedirs(OUT, exist_ok=True)
    html = page()
    if "<!--RXJS-->" not in html:
        html = html.replace("</body>", RXJS + "\n</body>", 1)
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
    update_sitemap()
    print("어린양 칭찬 스티커:", PATH)


if __name__ == "__main__":
    main()
