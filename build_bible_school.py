# -*- coding: utf-8 -*-
"""겨울·여름성경학교 진행 꾸러미. 실행: python3 build_bible_school.py && python3 site_chrome.py
 /teachers/bible-school/  주제 3개(빛의 자녀 · 선한 목자 · 말씀은 내 발의 등) × 1일·2일 진행표,
                          교사용 공과 3과(개역한글 본문·질문·활동), 퀴즈쇼 진행지 10문제, 암송 카드, 수료증 만들기.
데이터는 bible_school_data.py. 생성할 때 주제 말씀과 퀴즈 정답을 BIBLE.csv(개역한글)와 대조하고, 다르면 멈춘다.
수료증: 누구나 한 장(이름 하나) 무료. 이용권이 있으면 명단 전체 한꺼번에 인쇄 · 교회 로고 · 아래 표시 숨기기.
아이 이름은 이 기기의 브라우저(localStorage crs_bs_v1)에만 저장한다. 서버로 보내지 않는다."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import verse_lib as vl
import bible_school_data as D

PATH = "/teachers/bible-school/"
TEXT = vl.load_text()


def bidx(book):
    return vl.KO_BOOKS.index(book) + 1


def vtext(book, c, v):
    return TEXT[(bidx(book), c, v)]


def blink(book, c, v1, v2):
    return f"/bible/?b={book}&c={c}&vf={v1}&vt={v2}"


def ref(book, c, v1, v2=None):
    return f"{book} {c}:{v1}" + (f"-{v2}" if v2 and v2 != v1 else "")


def check():
    """주제 말씀이 글자 그대로인지, 퀴즈 정답 낱말이 그 절에 있는지 확인한다."""
    for t in D.THEMES:
        b, c, v, s = t["verse"]
        assert vtext(b, c, v) == s, (t["id"], vtext(b, c, v))
        for q, a, b, c, v in t["quiz"]:
            assert a.replace(" ", "") in vtext(b, c, v).replace(" ", ""), (t["id"], q, a, vtext(b, c, v))
        for L in t["lessons"]:
            for v in range(L[3], L[4] + 1):
                vtext(L[1], L[2], v)


CSS = """
.bs-sum{background:#f4f8ff;border:1px solid #cfe0f7;border-radius:14px;padding:14px 16px;margin:0 0 16px;font-size:16.5px;line-height:1.85;word-break:keep-all}
.bs-sum b{color:#0b3d73}
.bs-step{font-size:14px;font-weight:800;color:#0073e6;margin:22px 0 4px}
.bs-th{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:8px 0 6px}
.bs-th button{text-align:left;border:1.5px solid #dbe6f3;background:#fff;border-radius:14px;padding:14px;cursor:pointer;font-family:inherit;color:#222;min-height:48px}
.bs-th button i{font-style:normal;font-size:26px;display:block}
.bs-th button b{display:block;font-size:17.5px;color:#0b3d73;margin:2px 0 4px}
.bs-th button q{display:block;font-size:14px;color:#334;line-height:1.6;quotes:none}
.bs-th button span{display:block;font-size:13px;color:#667;line-height:1.6;margin-top:6px}
.bs-th button[aria-pressed=true]{border-color:#0073e6;background:#eef5ff;box-shadow:0 0 0 2px #0073e6 inset}
.bs-len button{min-height:46px;border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:12px;padding:8px 16px;font-size:16px;margin:4px 6px 4px 0;cursor:pointer;font-family:inherit}
.bs-len button[aria-pressed=true]{background:#0073e6;border-color:#0073e6;color:#fff}
.bs-sec{border-top:2px solid #e3eaf3;margin-top:28px;padding-top:4px}
.bs-tools{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}
.bs-tools button,.bs-tools a{min-height:44px;border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:10px;padding:8px 14px;font-size:15px;cursor:pointer;font-family:inherit;text-decoration:none;display:inline-flex;align-items:center}
.bs-tools .main{background:#0073e6;border-color:#0073e6;color:#fff;font-weight:700}
.bs-tb{width:100%;border-collapse:collapse;font-size:15.5px;margin:6px 0 10px}
.bs-tb th,.bs-tb td{border-bottom:1px solid #e3eaf3;padding:9px 6px;text-align:left;vertical-align:top;word-break:keep-all;line-height:1.6}
.bs-tb th{background:#f4f8ff;color:#0b3d73;font-size:14px}
.bs-tb td.t{white-space:nowrap;color:#0b3d73;font-weight:700;width:3.6em}
.bs-tb td.m{white-space:nowrap;color:#667;font-size:13.5px;width:3.2em}
.bs-tb caption{caption-side:top;text-align:left;font-weight:800;color:#0b3d73;padding:6px 0;font-size:16px}
.bs-l{border:1px solid #dbe6f3;border-radius:14px;padding:14px 16px;margin:0 0 12px;background:#fff}
.bs-l h3{margin:0 0 6px;font-size:18.5px;color:#0b3d73;word-break:keep-all}
.bs-l h3 small{font-size:13px;color:#667;font-weight:400;margin-left:6px}
.bs-l .key{background:#fff9db;border-radius:10px;padding:8px 12px;margin:8px 0;font-weight:700;word-break:keep-all}
.bs-l blockquote{margin:8px 0;padding:10px 12px;background:#f8fafc;border-left:4px solid #9fb6d6;font-size:15.5px;line-height:1.9;word-break:keep-all}
.bs-l blockquote sup{color:#889;font-size:11px;margin-right:2px}
.bs-l ol{margin:6px 0 6px 20px;padding:0;line-height:1.8}
.bs-l p{margin:6px 0;line-height:1.8;word-break:keep-all}
.bs-quiz td.a{color:#1f8a4c;font-weight:700}
.bs-quiz td.n{width:2em;color:#0b3d73;font-weight:800}
.bs-quiz td.r{white-space:nowrap;font-size:13px;color:#667}
.bs-cards{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.bs-card{border:1.5px dashed #9fb6d6;border-radius:12px;padding:12px;font-size:15px;line-height:1.75;word-break:keep-all;background:#fff}
.bs-card b{display:block;color:#0b3d73;font-size:13px;margin-bottom:4px}
.bs-card cite{display:block;text-align:right;font-style:normal;font-size:13px;color:#445;margin-top:4px}
.bs-card small{display:block;border-top:1px solid #dde;margin-top:8px;padding-top:4px;color:#889;font-size:12px}
.bs-form label{display:block;font-weight:700;font-size:14.5px;color:#0b3d73;margin:10px 0 4px}
.bs-form input[type=text],.bs-form textarea{width:100%;box-sizing:border-box;min-height:44px;border:1px solid #bcd3f0;border-radius:10px;padding:8px 12px;font-size:16px;font-family:inherit}
.bs-form textarea{min-height:120px;line-height:1.7}
.bs-lock{background:#fff8e6;border:1px solid #f0d58c;border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.7;color:#6b4a00;margin:10px 0}
#bsStage{background:#eef2f7;border-radius:14px;padding:12px;overflow:hidden;margin:12px 0}
#bsPaper{transform-origin:0 0;width:794px}
.ct{width:794px;height:1123px;box-sizing:border-box;padding:46px;background:#fff;position:relative;font-family:inherit;color:#222}
.ct-in{height:100%;box-sizing:border-box;border:6px double var(--c);border-radius:6px;padding:70px 64px 56px;display:flex;flex-direction:column;align-items:center;text-align:center}
.ct-top{display:flex;align-items:center;gap:12px;font-size:22px;font-weight:800;color:#333;min-height:60px}
.ct-top img{max-height:60px;max-width:160px}
.ct h2{font-size:78px;letter-spacing:22px;margin:50px 0 10px;color:var(--c);border:0;padding:0}
.ct-prog{font-size:24px;color:#445;margin:0 0 56px}
.ct-name{font-size:52px;font-weight:800;border-bottom:2px solid #333;padding:0 40px 8px;min-width:320px;margin:0 0 46px}
.ct-name small{font-size:24px;font-weight:400;margin-left:10px}
.ct-body{font-size:24px;line-height:2;word-break:keep-all;max-width:560px}
.ct-verse{margin:40px 0 0;padding:18px 26px;border-radius:12px;background:#f7f7f2;font-size:21px;line-height:1.8;word-break:keep-all;max-width:580px}
.ct-verse cite{display:block;font-style:normal;font-size:17px;color:#556;margin-top:6px}
.ct-date{margin-top:auto;font-size:22px;color:#333}
.ct-sign{font-size:24px;font-weight:800;margin-top:22px}
.ct-sign span{font-weight:400;margin-left:18px}
.ct-brand{position:absolute;left:0;right:0;bottom:16px;text-align:center;font-size:12px;color:#99a}
.ct.no-brand .ct-brand{display:none}
#bsPrintBox{display:none}
@media(max-width:700px){.bs-tb{font-size:14.5px}.bs-cards{grid-template-columns:1fr}}
@media print{
  body[data-p] .bs-sec,body[data-p] .bs-hide-p,body[data-p] main>*:not(.bs-sec):not(#bsPrintBox){display:none!important}
  body[data-p=plan] #s-plan,body[data-p=prep] #s-prep,body[data-p=lesson] #s-lesson,body[data-p=quiz] #s-quiz,body[data-p=verse] #s-verse{display:block!important;border:0;margin:0}
  body[data-p] .bs-tools,body[data-p] .bs-sec>h2,body[data-p] .bs-sec>.r-p,body[data-p] .bs-sec>.r-note{display:none!important}
  body[data-p] .sheet-h{display:flex!important}
  .bs-l{break-inside:avoid;border:0;border-bottom:.3mm solid #999;border-radius:0;padding:3mm 0}
  .bs-l blockquote{background:none}
  .bs-cards{grid-template-columns:1fr 1fr!important;gap:3mm}.bs-card{break-inside:avoid;padding:4mm}
  body[data-p=cert] #bsPrintBox{display:block!important}
  body[data-p=cert] .r-wrap{padding:0!important;max-width:none!important}
  #bsPrintBox .ct{width:210mm;height:296mm;padding:12mm;break-after:page;page-break-after:always}
  #bsPrintBox .ct:last-child{break-after:auto;page-break-after:auto}
  #bsPrintBox .ct-in{padding:18mm 16mm 14mm}
}
"""


def theme_css():
    out = []
    for t in D.THEMES:
        out.append(f'body[data-th="{t["id"]}"] [data-t]:not([data-t="{t["id"]}"])')
    out.append('body[data-len="1"] [data-len="2"]')
    out.append('body[data-len="2"] [data-len="1"]')
    return ",\n".join(out) + "{display:none!important}\n"


def sheet_h(title):
    return (f'<div class="sheet-h"><div><span class="cn cname"></span><h1>{esc(title)}</h1></div>'
            '<small style="text-align:right">crossero.com/teachers/bible-school/</small></div>')


def sched_table(t, rows, cap, length):
    les = t["lessons"]
    trs = []
    for tm, name, mins, what in rows:
        if what in ("L1", "L2", "L3"):
            n = int(what[1])
            L = les[n - 1]
            what = (f'<a href="#l-{t["id"]}-{n}">{n}과 「{esc(L[0])}」</a> '
                    f'<small>({esc(ref(L[1], L[2], L[3], L[4]))})</small>')
        elif what == "quiz":
            what = f'<a href="#s-quiz">퀴즈쇼 진행지</a> 10문제, 조별 대항'
        elif what == "puzzle":
            what = '<a href="/teachers/sunday-school-puzzles.html">주일학교 성경 퍼즐</a> 또는 <a href="/worksheet/">활동지</a>'
        elif what == "verse":
            b, c, v, s = t["verse"]
            what = f'<a href="#s-verse">암송 카드</a> {esc(ref(b, c, v))}' + (', <a href="#s-cert">수료증</a> 나눠 주기' if length == 1 else "")
        elif what == "cert":
            what = '암송 발표 뒤 <a href="#s-cert">수료증</a> 나눠 주기'
        else:
            what = esc(what)
        trs.append(f'<tr><td class="t">{tm}</td><td><b>{esc(name)}</b><br>{what}</td><td class="m">{mins}분</td></tr>')
    return (f'<table class="bs-tb" data-t="{t["id"]}" data-len="{length}"><caption>{esc(cap)}</caption>'
            '<thead><tr><th>시각</th><th>순서와 내용</th><th>시간</th></tr></thead><tbody>' + "".join(trs) + "</tbody></table>")


def plan_sec():
    tables = []
    for t in D.THEMES:
        tables.append(sched_table(t, D.DAY1, f'하루 진행표 · {t["title"]}', 1))
        tables.append(sched_table(t, D.DAY2A, f'이틀 진행표 첫째 날 · {t["title"]}', 2))
        tables.append(sched_table(t, D.DAY2B, f'이틀 진행표 둘째 날 · {t["title"]}', 2))
    return f"""<section class="bs-sec" id="s-plan">
<h2>진행표</h2>
<div class="bs-tools"><button type="button" class="main" data-pr="plan">🖨️ 진행표 인쇄</button><button type="button" id="bsCopy">📋 교사 단톡에 붙여넣기</button></div>
{sheet_h("성경학교 진행표")}
{"".join(tables)}
<p class="r-note" data-len="1">하루 진행표에는 1과와 2과가 들어가요. 3과는 다음 주 공과로 쓰거나, 아이들 나이에 맞는 과로 바꿔 쓰세요.</p>
<p class="r-note">시각과 시간은 예시예요. 방학 일정과 교회 사정에 맞게 바꿔 쓰세요. 찬양은 교회가 평소 쓰는 공과 교재나 예배 찬양을 쓰시면 돼요(저작권 때문에 곡과 가사는 싣지 않았어요).</p>
</section>"""


def prep_sec():
    cols = "".join(f'<div class="bs-l"><h3>{esc(when)}</h3><ol>' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ol></div>" for when, items in D.PREP)
    return f"""<section class="bs-sec" id="s-prep">
<h2>준비 체크리스트</h2>
<div class="bs-tools"><button type="button" data-pr="prep">🖨️ 체크리스트 인쇄</button><a href="/flyer/?e=winter">🖨️ 전단지·신청서 만들기</a></div>
{sheet_h("성경학교 준비 체크리스트")}
{cols}
</section>"""


def lesson_sec():
    out = []
    for t in D.THEMES:
        for n, (title, book, c, v1, v2, key, qs, act) in enumerate(t["lessons"], 1):
            verses = "".join(f"<sup>{v}</sup>{esc(vtext(book, c, v))} " for v in range(v1, v2 + 1))
            out.append(f"""<div class="bs-l" id="l-{t['id']}-{n}" data-t="{t['id']}">
<h3>{n}과 {esc(title)}<small>{esc(t['title'])}</small></h3>
<p>📖 본문 <a href="{blink(book, c, v1, v2)}">{esc(ref(book, c, v1, v2))}</a></p>
<blockquote>{verses}</blockquote>
<div class="key">핵심: {esc(key)}</div>
<b>분반 질문</b>
<ol><li>{esc(qs[0])} <small>(찾아보기)</small></li><li>{esc(qs[1])} <small>(생각하기)</small></li><li>{esc(qs[2])} <small>(내 삶에)</small></li></ol>
<p>🎲 활동: {esc(act)}</p>
<p class="bs-hide-p">📝 이 본문으로 <a href="/worksheet/?b={book}&c={c}&vf={v1}&vt={v2}">빈칸 채우기 활동지 만들기</a></p>
</div>""")
    return f"""<section class="bs-sec" id="s-lesson">
<h2>교사용 공과 3과</h2>
<p class="r-p">본문은 개역한글 원문이에요. 질문은 찾아보기 → 생각하기 → 내 삶에 순서예요. 유치부는 첫 질문과 활동만, 고학년은 세 질문 모두 나누면 알맞아요.</p>
<div class="bs-tools"><button type="button" class="main" data-pr="lesson">🖨️ 공과 인쇄 (교사용)</button></div>
{sheet_h("성경학교 교사용 공과")}
{"".join(out)}
</section>"""


def quiz_sec():
    tabs = []
    for t in D.THEMES:
        rows = "".join(f'<tr><td class="n">{i}</td><td>{esc(q)}</td><td class="a">{esc(a)}</td><td class="r"><a href="{blink(b, c, v, v)}">{esc(ref(b, c, v))}</a></td></tr>'
                       for i, (q, a, b, c, v) in enumerate(t["quiz"], 1))
        tabs.append(f'<table class="bs-tb bs-quiz" data-t="{t["id"]}"><caption>퀴즈쇼 10문제 · {esc(t["title"])}</caption>'
                    f'<thead><tr><th>#</th><th>문제</th><th>정답</th><th>구절</th></tr></thead><tbody>{rows}</tbody></table>')
    return f"""<section class="bs-sec" id="s-quiz">
<h2>성경 퀴즈쇼 진행지</h2>
<p class="r-p">공과에서 배운 본문에서만 냈어요. 조마다 종이나 작은 화이트보드에 답을 써서 동시에 들게 하면 모두가 참여해요. 맞힌 조에 10점, 마지막 문제는 20점으로 하면 끝까지 재미있어요.</p>
<div class="bs-tools"><button type="button" class="main" data-pr="quiz">🖨️ 진행지 인쇄 (정답 포함)</button><a href="/quiz/">🎯 화면으로 하는 성경 퀴즈 게임</a></div>
{sheet_h("성경 퀴즈쇼 진행지 (진행자용)")}
{"".join(tabs)}
</section>"""


def verse_sec():
    out = []
    for t in D.THEMES:
        b, c, v, s = t["verse"]
        card = f'<div class="bs-card"><b>{esc(t["icon"])} {esc(t["title"])} · 암송 말씀</b>{esc(s)}<cite>{esc(ref(b, c, v))}</cite><small>이름 ____________ &nbsp; 외운 날 ______</small></div>'
        out.append(f'<div data-t="{t["id"]}"><p class="r-p bs-hide-p">📖 <a href="/memorize/?b={b}&c={c}&vf={v}&vt={v}">{esc(ref(b, c, v))} 암송 챌린지로 연습하기</a> (빈칸 가리기·순서 맞추기)</p>'
                   f'<div class="bs-cards">{card * 8}</div></div>')
    return f"""<section class="bs-sec" id="s-verse">
<h2>암송 카드</h2>
<p class="r-p">A4 한 장에 8장이 나와요. 잘라서 첫날 나눠 주고, 마지막 시간에 외워 발표하게 하세요.</p>
<div class="bs-tools"><button type="button" class="main" data-pr="verse">🖨️ 암송 카드 인쇄</button></div>
{"".join(out)}
</section>"""


def cert_sec():
    return """<section class="bs-sec" id="s-cert">
<h2>수료증 만들기</h2>
<p class="r-p">교회 이름과 아이 이름을 넣으면 A4 수료증이 나와요. 주제 말씀이 함께 들어가요.</p>
<div class="bs-form">
<label for="cn">교회·부서 이름</label><input id="cn" type="text" maxlength="30" placeholder="예: 은혜교회 유년부" autocomplete="off">
<label for="bsProg">행사 이름</label><input id="bsProg" type="text" maxlength="30">
<label for="bsDate">날짜</label><input id="bsDate" type="text" maxlength="30" placeholder="예: 2027년 1월 9일">
<label for="bsNames">아이 이름 (한 줄에 한 명)</label><textarea id="bsNames" placeholder="김하늘&#10;이바다&#10;박온유"></textarea>
<p class="r-note" style="margin:4px 0 0">이름은 이 기기의 브라우저에만 저장되고 어디에도 보내지 않아요. <button type="button" id="bsClear" style="border:0;background:none;color:#0b5cad;text-decoration:underline;font-size:13.5px;cursor:pointer;padding:0">이름 지우기</button></p>
<div id="bsPassOn" hidden>
<label for="bsLogo">교회 로고 (선택)</label><input id="bsLogo" type="file" accept="image/*"> <button type="button" id="bsLogoDel" class="r-mini">로고 빼기</button>
<label style="font-weight:400"><input type="checkbox" id="bsBrand"> 아래쪽 '십자가로세로' 표시 숨기기</label>
</div>
<div class="bs-lock" id="bsLock">🆓 수료증은 <b>한 장씩</b> 무료로 인쇄할 수 있어요(첫 번째 이름). 명단 전체를 한 번에 인쇄하고, 교회 로고를 넣고, 아래 표시를 지우려면 <a href="/church-pack/">이용권</a>이 필요해요. 성탄~설 절기팩에 겨울성경학교 수료증이 들어 있어요.</div>
</div>
<div class="bs-tools"><button type="button" class="main" data-pr="cert" id="bsCertBtn">🖨️ 수료증 인쇄</button><span id="bsCount" style="align-self:center;font-size:14px;color:#556"></span></div>
<div id="bsStage"><div id="bsPaper"></div></div>
</section>"""


JS = r"""
(function(){
  var TH=window.BS.themes,KEY='crs_bs_v1';
  function $(i){return document.getElementById(i);}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  var pass=false;try{pass=!!(typeof checkAuthStatus==='function'&&checkAuthStatus());}catch(e){}
  if(pass)document.body.classList.add('has-pass');
  var now=new Date(),m=now.getMonth()+1,yr=now.getFullYear()+(m===12?1:0);
  var S={th:TH[0].id,len:'1',prog:yr+' '+((m>=5&&m<=9)?'여름':'겨울')+'성경학교',date:'',names:'',logo:'',brand:true};
  try{var o=JSON.parse(localStorage.getItem(KEY)||'null');if(o)for(var k in o)S[k]=o[k];}catch(e){}
  var q=new URLSearchParams(location.search);if(q.get('t'))S.th=q.get('t');if(q.get('d')==='2'||q.get('d')==='1')S.len=q.get('d');
  function th(){for(var i=0;i<TH.length;i++)if(TH[i].id===S.th)return TH[i];return TH[0];}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){try{var c=JSON.parse(JSON.stringify(S));c.logo='';localStorage.setItem(KEY,JSON.stringify(c));}catch(e2){}}}
  var church='';try{church=localStorage.getItem('crs_church')||'';}catch(e){}
  function names(){return S.names.split(/\n/).map(function(x){return x.trim().slice(0,20);}).filter(Boolean);}
  function cert(nm){
    var t=th(),v=t.verse,logo=(pass&&S.logo)?'<img src="'+S.logo+'" alt="">':'';
    return '<section class="ct'+((pass&&!S.brand)?' no-brand':'')+'" style="--c:'+t.color+'"><div class="ct-in">'+
      '<div class="ct-top">'+logo+'<span>'+esc(church)+'</span></div>'+
      '<h2>수료증</h2><div class="ct-prog">'+esc(S.prog)+'</div>'+
      '<div class="ct-name">'+(nm?esc(nm):'&nbsp;')+'</div>'+
      '<div class="ct-body">위 어린이는 '+esc(S.prog)+'에 즐겁게 참여하여<br>「'+esc(t.title)+'」 말씀을 배우고<br>모든 과정을 마쳤으므로 이 증서를 드립니다.</div>'+
      '<div class="ct-verse">“'+esc(v[3])+'”<cite>'+esc(v[0]+' '+v[1]+':'+v[2])+'</cite></div>'+
      '<div class="ct-date">'+esc(S.date)+'</div>'+
      '<div class="ct-sign">'+esc(church)+'<span>담당 교역자 __________</span></div>'+
      '</div><div class="ct-brand">crossero.com 십자가로세로에서 만들었어요</div></section>';
  }
  function scale(){var st=$('bsStage'),pp=$('bsPaper');pp.style.transform='none';var w=st.clientWidth-24,s=Math.min(1,w/794);pp.style.transform='scale('+s+')';st.style.height=(1123*s+24)+'px';}
  function names2(){[].forEach.call(document.querySelectorAll('.cname'),function(e){e.textContent=church;});}
  function renderCert(){names2();
    var n=names();$('bsPaper').innerHTML=cert(n[0]||'');scale();
    $('bsCount').textContent=n.length?(pass?n.length+'장 인쇄돼요':'첫 번째 이름 1장이 인쇄돼요'+(n.length>1?' (이용권이면 '+n.length+'장 한꺼번에)':'')):'';
  }
  function press(){
    [].forEach.call(document.querySelectorAll('[data-th]'),function(b){if(b.tagName==='BUTTON')b.setAttribute('aria-pressed',b.getAttribute('data-th')===S.th?'true':'false');});
    [].forEach.call(document.querySelectorAll('[data-lenb]'),function(b){b.setAttribute('aria-pressed',b.getAttribute('data-lenb')===S.len?'true':'false');});
    document.body.setAttribute('data-th',S.th);document.body.setAttribute('data-len',S.len);
  }
  function all(){press();renderCert();save();}
  document.addEventListener('click',function(e){
    var b=e.target.closest('button');if(!b)return;
    if(b.tagName==='BUTTON'&&b.hasAttribute('data-th')){S.th=b.getAttribute('data-th');all();track('bschool_theme',{t:S.th});}
    else if(b.hasAttribute('data-lenb')){S.len=b.getAttribute('data-lenb');all();track('bschool_len',{d:S.len});}
    else if(b.hasAttribute('data-pr')){doPrint(b.getAttribute('data-pr'));}
  });
  var pg=document.createElement('style');document.head.appendChild(pg);
  function doPrint(k){
    if(k==='cert'){var n=names();if(!pass)n=n.slice(0,1);if(!n.length)n=[''];
      $('bsPrintBox').innerHTML=n.slice(0,200).map(cert).join('');pg.textContent='@media print{@page{size:A4 portrait;margin:0}}';}
    else{pg.textContent='@media print{@page{size:A4 portrait;margin:12mm}}';}
    document.body.setAttribute('data-p',k);
    track('bschool_print',{k:k,t:S.th,d:S.len,pass:pass?1:0,named:church?1:0,n:k==='cert'?names().length:0});
    setTimeout(function(){crsPrint(function(){document.body.removeAttribute('data-p');$('bsPrintBox').innerHTML='';});},50);
  }
  // 아이폰 사파리는 print()가 바로 돌아온다. 그 자리에서 인쇄 영역을 지우면 빈 종이가 나올 수 있어, 정리는 인쇄 뒤 화면을 다시 만질 때 한다(데스크톱은 인쇄 창이 닫힌 뒤 바로).
  function crsPrint(td){var t=Date.now();window.print();if(Date.now()-t>400){if(td)td();return;}var t0=Date.now(),E=['pointerdown','keydown','touchstart'];var f=function(){if(Date.now()-t0<1500)return;E.forEach(function(e){window.removeEventListener(e,f,true);});if(td)td();};E.forEach(function(e){window.addEventListener(e,f,true);});}
  $('bsCopy').onclick=function(){
    var tb=document.querySelectorAll('.bs-tb[data-t="'+S.th+'"][data-len="'+S.len+'"]'),out=['['+S.prog+' 진행표 · 주제: '+th().title+']'];
    [].forEach.call(tb,function(t){out.push('');out.push('■ '+t.caption.textContent.split(' · ')[0]);[].forEach.call(t.tBodies[0].rows,function(r){out.push(r.cells[0].textContent+' '+r.cells[1].innerText.replace(/\n/g,' · ')+' ('+r.cells[2].textContent+')');});});
    out.push('');out.push('자료: https://crossero.com/teachers/bible-school/?t='+S.th+'&d='+S.len);
    var txt=out.join('\n'),btn=this;
    function ok(){var o=btn.textContent;btn.textContent='✅ 복사했어요. 단톡에 붙여넣으세요';setTimeout(function(){btn.textContent=o;},2200);track('bschool_copy',{t:S.th});}
    if(navigator.clipboard){navigator.clipboard.writeText(txt).then(ok,function(){fallback();});}else fallback();
    function fallback(){var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');}catch(e){}ta.remove();ok();}
  };
  $('cn').value=church;$('cn').addEventListener('input',function(){church=this.value.trim().slice(0,30);try{localStorage.setItem('crs_church',church);}catch(e){}renderCert();});
  $('bsProg').value=S.prog;$('bsProg').addEventListener('input',function(){S.prog=this.value.slice(0,30);renderCert();save();});
  $('bsDate').value=S.date;$('bsDate').addEventListener('input',function(){S.date=this.value.slice(0,30);renderCert();save();});
  $('bsNames').value=S.names;$('bsNames').addEventListener('input',function(){S.names=this.value.slice(0,4000);renderCert();save();});
  $('bsClear').onclick=function(){S.names='';$('bsNames').value='';renderCert();save();};
  $('bsPassOn').hidden=!pass;$('bsLock').style.display=pass?'none':'';$('bsBrand').checked=!S.brand;
  $('bsBrand').onchange=function(){S.brand=!this.checked;renderCert();save();};
  $('bsLogo').onchange=function(){var f=this.files&&this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){var im=new Image();im.onload=function(){var c=document.createElement('canvas'),k=Math.min(1,400/Math.max(im.width,im.height));c.width=Math.round(im.width*k);c.height=Math.round(im.height*k);c.getContext('2d').drawImage(im,0,0,c.width,c.height);S.logo=c.toDataURL('image/png');renderCert();save();};im.src=r.result;};r.readAsDataURL(f);};
  $('bsLogoDel').onclick=function(){S.logo='';$('bsLogo').value='';renderCert();save();};
  window.addEventListener('resize',scale);
  all();
})();
"""


def page():
    title = "겨울성경학교 진행 어떻게 할까? 진행표·공과·퀴즈·수료증 한 번에 | 십자가로세로"
    desc = ("겨울·여름성경학교 진행 꾸러미. 주제 3가지(빛의 자녀·선한 목자·말씀은 내 발의 등)마다 하루·이틀 진행표, "
            "교사용 공과 3과, 성경 퀴즈쇼 10문제, 암송 카드, 수료증 만들기. 개역한글 말씀, 무료 인쇄.")
    faq = [
        ("겨울성경학교는 보통 언제, 며칠 동안 하나요?", "교회마다 다르지만 학교 겨울방학이 시작되는 1월에 하루나 이틀 동안 하는 경우가 흔해요. 이 페이지에는 하루 진행표와 이틀 진행표가 모두 있어요."),
        ("성경학교 주제는 어떻게 정하나요?", "아이들에게 한 가지 메시지가 남도록 주제 말씀 한 구절을 중심에 두세요. 겨울에는 '빛의 자녀', 처음 온 친구가 많으면 '선한 목자 예수님', 새해 첫 행사라면 '말씀은 내 발의 등'을 권해요. 주제마다 말씀 3과, 퀴즈, 암송 구절이 맞춰져 있어요."),
        ("찬양은 어떻게 하나요?", "찬양 곡과 가사는 저작권이 있어 이 페이지에 싣지 않았어요. 교회가 평소 쓰는 공과 교재의 찬양이나 예배 때 부르는 찬양을 쓰시면 돼요."),
        ("성경 구절은 어떤 번역인가요?", "개역한글이에요. 저작권 보호 기간이 끝난 번역이라 본문을 그대로 실을 수 있어요. 개역개정을 쓰는 교회는 장과 절 위치가 같으니 교회 성경으로 함께 읽으셔도 돼요."),
        ("여름성경학교에도 쓸 수 있나요?", "네. 진행표와 공과, 퀴즈, 암송 카드는 계절과 상관없이 쓸 수 있어요. 수료증의 행사 이름만 '여름성경학교'로 바꾸세요."),
        ("수료증은 무료인가요?", "교회 이름과 아이 이름을 넣은 수료증을 한 장씩 무료로 인쇄할 수 있어요. 명단 전체를 한 번에 인쇄하고, 교회 로고를 넣고, 아래 표시를 지우는 것은 이용권 기능이에요."),
        ("아이들 이름을 넣어도 괜찮나요?", "이름은 지금 쓰는 기기의 브라우저에만 저장되고 서버로 보내지 않아요. 다 쓴 뒤에는 '이름 지우기'를 누르세요."),
    ]
    ld = br.jsonld(
        {"@context": "https://schema.org", "@type": "Article", "headline": title.split(" | ")[0], "description": desc, "inLanguage": "ko",
         "dateModified": bd.TODAY, "author": {"@type": "Organization", "name": "십자가로세로"},
         "publisher": {"@type": "Organization", "name": "십자가로세로", "url": SITE}, "mainEntityOfPage": SITE + PATH},
        br.faq_ld(faq),
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "교사 허브", "item": SITE + "/teachers/"},
            {"@type": "ListItem", "position": 2, "name": "성경학교 진행 꾸러미", "item": SITE + PATH}]})
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/worksheet.png", extra_css=CSS + theme_css())
    tb = "".join(
        f'<button type="button" data-th="{t["id"]}" aria-pressed="false"><i>{t["icon"]}</i><b>{esc(t["title"])}</b>'
        f'<q>“{esc(t["verse"][3])}” ({esc(ref(t["verse"][0], t["verse"][1], t["verse"][2]))})</q><span>{esc(t["for"])}</span></button>' for t in D.THEMES)
    data = {"themes": [{"id": t["id"], "title": t["title"], "color": t["color"], "verse": list(t["verse"])} for t in D.THEMES]}
    rel = [("🖨️", "겨울성경학교 전단지·신청서", "보호자 연락처·건강 메모 칸이 있는 신청서", "/flyer/?e=winter"),
           ("📝", "성경 활동지 만들기", "공과 본문으로 빈칸 채우기·단어 찾기", "/worksheet/"),
           ("🧩", "주일학교 성경 퍼즐", "저학년도 푸는 쉬운 낱말 퍼즐", "/teachers/sunday-school-puzzles.html"),
           ("🎯", "성경 퀴즈 게임", "화면에 띄워 함께 푸는 퀴즈", "/quiz/"),
           ("🧠", "성경 암송 챌린지", "빈칸 가리기로 말씀 외우기", "/memorize/"),
           ("🐑", "어린양 칭찬 스티커", "출석·암송·참여 칭찬 스티커와 칭찬판", "/teachers/stickers/"),
           ("⛪", "성탄~설 교회 절기팩", "겨울 절기 인쇄물을 우리 교회 이름으로", "/church-pack/")]
    relh = '<div class="r-grid">' + "".join(f'<a class="r-card" href="{u}" data-ga="bschool_related" data-ga-label="{esc(u)}"><i>{i}</i><b>{esc(n)}</b><span>{esc(d)}</span></a>' for i, n, d, u in rel) + "</div>"
    body = f"""<main class="r-wrap">
<p style="margin:0" class="bs-hide-p"><a href="/teachers/">← 교사 허브</a></p>
<h1>겨울성경학교 진행, 어떻게 할까요?</h1>
<div class="bs-sum"><b>결론부터:</b> 주제 하나를 고르고 <b>하루</b> 또는 <b>이틀</b> 진행표를 따라가면 됩니다. 주제마다 <a href="#s-lesson">교사용 공과 3과</a>(개역한글 본문·분반 질문·활동), <a href="#s-quiz">성경 퀴즈쇼 10문제</a>, <a href="#s-verse">암송 카드</a>, <a href="#s-cert">수료증</a>이 맞춰져 있어요. 모두 무료로 보고 A4로 인쇄하고, 여름성경학교에도 그대로 쓸 수 있어요.</div>
<div class="r-bar"><span>🆓 무료</span><span>🔒 가입 없음</span><span>🖨️ A4 인쇄</span><span>☀️ 여름성경학교에도</span></div>
<div class="bs-step">1단계</div>
<h2 style="margin-top:0">주제 고르기</h2>
<div class="bs-th">{tb}</div>
<div class="bs-step">2단계</div>
<h2 style="margin-top:0">며칠 하나요?</h2>
<div class="bs-len"><button type="button" data-lenb="1" aria-pressed="false">하루 (10시~4시)</button><button type="button" data-lenb="2" aria-pressed="false">이틀 (첫날 오후 + 둘째 날)</button></div>
{plan_sec()}
{prep_sec()}
{lesson_sec()}
{quiz_sec()}
{verse_sec()}
{cert_sec()}
<h2 class="bs-hide-p">함께 쓰면 좋은 자료</h2>
{relh}
<h2 class="bs-hide-p">자주 묻는 질문</h2>
<div class="bs-hide-p">{br.faq_html(faq)}</div>
<p class="r-note bs-hide-p">말씀은 개역한글(BIBLE.csv)과 글자 그대로 맞췄고, 퀴즈 정답은 표시한 구절에서 확인할 수 있어요. 진행표와 질문, 활동은 십자가로세로가 직접 만든 예시예요.</p>
<div id="bsPrintBox"></div>
</main>
<script>window.BS={json.dumps(data, ensure_ascii=False)};</script>"""
    return "\n".join([h, body, br.tail(JS)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- BSCHOOL-START -->.*?<!-- BSCHOOL-END -->", "", s, flags=re.S)
    block = ("\n  <!-- BSCHOOL-START -->\n"
             f"  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
             "  <!-- BSCHOOL-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    check()
    d = os.path.join(ROOT, "teachers", "bible-school")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("성경학교 진행 꾸러미:", PATH)


if __name__ == "__main__":
    main()
