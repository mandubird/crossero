# -*- coding: utf-8 -*-
"""성경 읽기표 고르기. 실행: python3 build_reading_plans.py && python3 site_chrome.py
 /reading/plans/    읽기표 비교·고르기 (1년 1독 · 맥체인 · 90일 · 신약 하루 1장)
 /reading/mcheyne/  맥체인 성경읽기표 365일 (하루 4곳, 구약 1번 · 신약과 시편 2번)
 /reading/90days/   90일 성경 통독표 (하루 약 13장)
 /reading/nt/       신약 통독표 하루 1장 (260일)
데이터는 reading_plans_data.py. 각 줄을 누르면 개역한글 본문(/bible/)으로 간다.
기록은 이 기기의 브라우저(localStorage crs_plan_<id>_v1)에만 저장한다. 서버에 보내지 않는다."""
import datetime
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br
import reading_data as rd
import reading_plans_data as pd

PLANS = {  # id: 이름, 기간(일), 하루 분량 설명, 이런 분께
    "year": ("1년 1독 (성경 순서)", 365, "하루 3장 남짓 · 약 85절", "처음으로 성경 전체를 읽어 보려는 분", "/reading/2027/"),
    "mcheyne": ("맥체인 읽기표", 365, "하루 4곳 · 약 114절", "구약 1번에 신약·시편을 2번 읽고 싶은 분, 가정예배", "/reading/mcheyne/"),
    "90days": ("90일 통독", 90, "하루 약 13장 · 약 345절", "방학·안식월처럼 시간을 낼 수 있는 분, 교회 집중 통독", "/reading/90days/"),
    "nt": ("신약 하루 1장", 260, "하루 1장 · 약 31절", "성경이 처음인 분, 새신자, 바쁜 직장인", "/reading/nt/"),
}

CSS = """
.rp-sum{background:#f4f8ff;border:1px solid #cfe0f7;border-radius:14px;padding:14px 16px;margin:0 0 16px;font-size:16.5px;line-height:1.85;word-break:keep-all}
.rp-sum b{color:#0b3d73}
.rp-cmp{width:100%;border-collapse:collapse;font-size:15px;margin:8px 0 14px}
.rp-cmp th,.rp-cmp td{border-bottom:1px solid #e3eaf3;padding:10px 6px;text-align:left;vertical-align:top;word-break:keep-all}
.rp-cmp th{background:#f4f8ff;color:#0b3d73}
.rp-q{border:1px solid #dbe6f3;border-radius:14px;padding:14px 16px;margin:0 0 14px;background:#fff}
.rp-q b{display:block;font-size:17px;color:#0b3d73;margin:0 0 8px}
.rp-q button{min-height:46px;border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:12px;padding:8px 14px;font-size:15.5px;margin:0 6px 8px 0;cursor:pointer;font-family:inherit}
.rp-q button[aria-pressed=true]{background:#0073e6;border-color:#0073e6;color:#fff}
#rpPick{display:none}
.rp-day{list-style:none;margin:6px 0 10px;padding:0}
.rp-day li{margin:0 0 6px}
.rp-day a{display:flex;justify-content:space-between;gap:8px;align-items:center;background:rgba(255,255,255,.12);border-radius:10px;padding:10px 12px;color:#fff!important;text-decoration:none;font-size:18px;font-weight:700;min-height:46px;box-sizing:border-box}
.rp-day a small{font-weight:400;font-size:12.5px;color:#ffd43b;white-space:nowrap}
.rp-day a span{word-break:keep-all}
.rp-grp{border:1px solid #dbe6f3;border-radius:12px;margin:0 0 8px;background:#fff}
.rp-grp>summary{list-style:none;cursor:pointer;padding:12px 14px;font-size:16.5px;font-weight:700;color:#0b3d73;min-height:48px;box-sizing:border-box;display:flex;justify-content:space-between;gap:8px}
.rp-grp>summary::-webkit-details-marker{display:none}
.rp-grp>summary em{font-style:normal;font-weight:400;font-size:13.5px;color:#556}
.rp-t{width:100%;border-collapse:collapse}
.rp-t td{border-top:1px solid #edf1f6;padding:7px 6px;font-size:15px;line-height:1.5;vertical-align:middle;word-break:keep-all}
.rp-t td.d{white-space:nowrap;color:#556;width:4.6em;font-size:13.5px}
.rp-t td.d b{display:block;color:#0b3d73;font-size:14.5px}
.rp-t td.r a{display:inline-block;margin:2px 10px 2px 0;color:#0b3d73;text-decoration:none;border-bottom:1px dotted #9fb6d6}
.rp-t td.c{width:48px;text-align:right}
.rp-t td.c button{width:42px;height:42px;border:1.5px solid #9fb6d6;border-radius:10px;background:#fff;font-size:18px;cursor:pointer;color:#fff}
.rp-t td.c button[aria-pressed=true]{background:#1f8a4c;border-color:#1f8a4c}
.rp-t tr.today td{background:#fff9db}
.rp-t tr.done td.r a{color:#889}
.rp-mc td.r a{display:block;margin:1px 0}
.rp-mc td.r a i{font-style:normal;font-size:12px;color:#889;margin-right:6px}
@media(max-width:700px){.rp-cmp{font-size:14px}.rp-t td{font-size:15.5px}}
@media print{
  @page{size:A4 portrait;margin:9mm}
  .rp-grp{border:0;margin:0 0 2mm;break-inside:auto}
  .rp-grp>summary{padding:0;min-height:0;font-size:10.5pt;color:#000;margin:1.5mm 0 .5mm}
  .rp-grp>summary em{display:none}
  .rp-t td{font-size:8.6pt;padding:.6mm .8mm;line-height:1.25;border-top:.2mm solid #ccc}
  .rp-t td.d{width:12mm;font-size:7.6pt}.rp-t td.d b{font-size:8.4pt}
  .rp-t td.r a{color:#000;border:0;margin:0 3mm 0 0}
  .rp-mc td.r a{display:inline;margin:0 3mm 0 0}.rp-mc td.r a i{display:none}
  .rp-t td.c{width:5mm}.rp-t td.c button{width:3.6mm;height:3.6mm;border:.3mm solid #444;border-radius:.5mm;background:#fff!important;color:#fff!important;font-size:0}
  .rp-t tr.today td{background:none}
  .rp-cols{column-count:2;column-gap:5mm}
}
"""

JS_PLAN = r"""
(function(){
  var P=window.RP,KEY='crs_plan_'+P.id+'_v1',N=P.days.length;
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function pad(n){return n<10?'0'+n:''+n;}
  function ymd(d){return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());}
  function parse(s){var a=s.split('-');return new Date(+a[0],+a[1]-1,+a[2]);}
  function today(){var n=new Date();return new Date(n.getFullYear(),n.getMonth(),n.getDate());}
  var S;try{S=JSON.parse(localStorage.getItem(KEY));}catch(e){}
  if(!S||typeof S!=='object'||!S.d)S={start:P.start,d:{}};
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){toast('이 브라우저에서는 기록을 저장할 수 없어요.');}}
  function toast(m){var t=$('rToast');t.textContent=m;t.style.display='block';clearTimeout(toast.h);toast.h=setTimeout(function(){t.style.display='none';},2400);}
  function dayNo(){return Math.round((today()-parse(S.start))/864e5)+1;}
  function dateOf(n){var d=new Date(parse(S.start).getTime()+(n-1)*864e5);return (d.getMonth()+1)+'월 '+d.getDate()+'일';}
  function cnt(){var c=0;for(var k in S.d)if(S.d[k])c++;return c;}
  function items(n){return P.days[n-1].map(function(x,i){return '<li><a href="'+x[1]+'" data-ga="plan_read" data-ga-label="'+P.id+'"><span>'+(P.cols?'<small style="margin-right:6px">'+P.cols[i]+'</small> ':'')+x[0]+'</span><small>본문 읽기 ›</small></a></li>';}).join('');}
  function renderToday(){
    var n=dayNo(),h='',el=$('rpToday');
    if(n<1){
      h='<div class="k">'+P.startLabel+' 시작까지 '+(1-n)+'일 남았어요. 1일차 분량:</div><ul class="rp-day">'+items(1)+'</ul>'+
        '<button class="r-btn sub" type="button" id="rpStartNow">오늘부터 1일차로 시작하기</button>';
    }else if(n>N){
      var left=N-cnt();
      h='<div class="k">계획 기간이 끝났어요</div><div class="big">'+(left?'남은 '+left+'일 분량을 이어서 읽어요':'🎉 끝까지 읽었어요!')+'</div>';
    }else{
      var done=!!S.d[n];
      h='<div class="k">'+n+'일차 · '+dateOf(n)+' 오늘 분량 (누르면 개역한글 본문)</div><ul class="rp-day">'+items(n)+'</ul>'+
        (done?'<div class="k">🎉 오늘 분량을 읽었어요</div>':'<button class="r-btn ok" type="button" id="rpDone">✅ 오늘 분량 다 읽었어요</button>');
      var behind=0;for(var k=1;k<n;k++)if(!S.d[k])behind++;
      if(behind)h+='<div class="k" style="margin-top:8px">앞에 못 읽은 날이 '+behind+'일 있어요. 괜찮아요, 오늘 분량부터 읽고 밀린 날은 주말에 채워도 돼요.</div>';
    }
    el.innerHTML=h;
    var b=$('rpDone');if(b)b.onclick=function(){S.d[dayNo()]=ymd(today());save();track('plan_today_done',{plan:P.id,day:dayNo()});refresh();toast('기록했어요 🙏');};
    var s=$('rpStartNow');if(s)s.onclick=function(){S.start=ymd(today());save();$('rpStart').value=S.start;refresh();track('plan_start_today',{plan:P.id});toast('오늘부터 1일차예요');};
  }
  function renderRows(){
    var n=dayNo(),rows=document.querySelectorAll('tr[data-d]');
    for(var i=0;i<rows.length;i++){var d=+rows[i].getAttribute('data-d'),on=!!S.d[d];
      rows[i].classList.toggle('done',on);rows[i].classList.toggle('today',d===n);
      var bt=rows[i].querySelector('button');if(bt){bt.setAttribute('aria-pressed',on?'true':'false');bt.textContent=on?'✓':'';}
      if(P.dyn){var dd=rows[i].querySelector('.dt');if(dd)dd.textContent=dateOf(d);}}
    var c=cnt();$('rpProg').style.width=(c*100/N)+'%';$('rpN').textContent=c+' / '+N+'일 ('+Math.floor(c*100/N)+'%)';
  }
  function openToday(){var n=Math.min(Math.max(dayNo(),1),N),r=document.querySelector('tr[data-d="'+n+'"]');if(r){var g=r.closest('details');if(g)g.open=true;}}
  function refresh(){renderToday();renderRows();}
  document.addEventListener('click',function(e){var t=e.target;if(!t||t.tagName!=='BUTTON')return;var d=t.getAttribute('data-d');if(d===null)return;d=+d;
    if(S.d[d])delete S.d[d];else S.d[d]=ymd(today());save();track('plan_check',{plan:P.id});refresh();});
  $('rpStart').value=S.start;
  $('rpStart').addEventListener('change',function(){if(this.value){S.start=this.value;save();refresh();openToday();track('plan_start_change',{plan:P.id});}});
  $('rpReset').onclick=function(){if(confirm('이 읽기표의 기록을 모두 지울까요?')){S={start:P.start,d:{}};save();$('rpStart').value=S.start;refresh();}};
  var opened=[];
  window.addEventListener('beforeprint',function(){var g=document.querySelectorAll('details.rp-grp');opened=[];for(var i=0;i<g.length;i++){opened.push(g[i].open);g[i].open=true;}});
  window.addEventListener('afterprint',function(){var g=document.querySelectorAll('details.rp-grp');for(var i=0;i<g.length;i++)g[i].open=opened[i];});
  refresh();openToday();
})();
"""

JS_PICK = r"""
(function(){
  var A={},R={
    'new-short':['nt','성경이 처음이고 시간이 적다면 <b>신약 하루 1장</b>으로 시작하세요. 하루 약 31절, 5분 남짓이면 충분해요. 신약을 다 읽고 나면 1년 1독으로 넘어가면 좋아요.'],
    'new-mid':['year','처음 성경 전체를 읽는다면 <b>1년 1독(성경 순서)</b>이 가장 편해요. 창세기부터 차례로 하루 약 85절씩 읽어요.'],
    'new-long':['90days','시간을 넉넉히 낼 수 있다면 <b>90일 통독</b>으로 석 달에 성경 전체를 읽어 보세요. 흐름이 한 번에 잡혀요.'],
    'old-short':['nt','바쁘다면 <b>신약 하루 1장</b>으로 끊기지 않게 이어 가세요. 한 장씩이라도 매일 읽는 게 오래 갑니다.'],
    'old-mid':['mcheyne','통독을 해 봤다면 <b>맥체인 읽기표</b>를 권해요. 하루 네 곳을 읽어 구약은 1번, 신약과 시편은 2번 읽게 돼요.'],
    'old-long':['90days','몰입해서 큰 흐름을 다시 보고 싶다면 <b>90일 통독</b>이 좋아요.']};
  function show(){if(!A.e||!A.t)return;var r=R[A.e+'-'+A.t],a=document.getElementById('rpPick');
    a.innerHTML='<p class="r-p">'+r[1]+'</p><a class="r-btn main" href="'+({year:'/reading/2027/',mcheyne:'/reading/mcheyne/','90days':'/reading/90days/',nt:'/reading/nt/'})[r[0]]+'" data-ga="plan_pick_go" data-ga-label="'+r[0]+'">이 읽기표 열기 ›</a>';
    a.style.display='block';if(window.crsTrack)window.crsTrack('plan_pick',{pick:r[0],q:A.e+'-'+A.t});}
  document.addEventListener('click',function(e){var b=e.target;if(!b.getAttribute)return;var q=b.getAttribute('data-q');if(!q)return;
    A[q]=b.getAttribute('data-v');var s=document.querySelectorAll('[data-q="'+q+'"]');for(var i=0;i<s.length;i++)s[i].setAttribute('aria-pressed',s[i]===b?'true':'false');show();});
})();
"""


def head(title, desc, path, ld):
    return br.page_head(title, desc, path, ld, image=SITE + "/images/og/reading.png", extra_css=CSS)


def article_ld(title, desc, path):
    return {"@context": "https://schema.org", "@type": "Article", "headline": title.split(" | ")[0], "description": desc, "inLanguage": "ko",
            "dateModified": bd.TODAY, "author": {"@type": "Organization", "name": "십자가로세로"},
            "publisher": {"@type": "Organization", "name": "십자가로세로", "url": SITE}, "mainEntityOfPage": SITE + path}


def crumb(path, name):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "성경 통독", "item": SITE + "/reading/"},
        {"@type": "ListItem", "position": 2, "name": "성경 읽기표 고르기", "item": SITE + "/reading/plans/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": SITE + path}]}


def others(cur):
    cards = []
    for pid, (nm, days, amt, who, url) in PLANS.items():
        if pid == cur:
            continue
        cards.append(f'<a class="r-card" href="{url}" data-ga="plan_other" data-ga-label="{pid}"><b>{esc(nm)}</b><span>{days}일 · {esc(amt)}<br>{esc(who)}</span></a>')
    return '<div class="r-grid">' + "".join(cards) + "</div>"


def tool_box():
    return ('<div class="r-box"><div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap"><b>내 진행</b><span id="rpN"></span></div>'
            '<div class="r-prog"><i id="rpProg"></i></div>'
            '<p class="r-p" style="margin:8px 0 0;font-size:15px">시작일 <input type="date" id="rpStart" style="min-height:44px;font-size:16px;border:1px solid #bcd3f0;border-radius:10px;padding:0 10px;font-family:inherit"> '
            '<button class="r-mini" id="rpReset" type="button">기록 지우기</button></p>'
            '<p class="r-note" style="margin:6px 0 0">읽은 날은 아래 표의 네모를 누르세요. 기록은 이 기기의 브라우저에만 저장됩니다.</p></div>')


def sheet(title, sub):
    return (f'<div class="sheet-h"><div><span class="cn cname"></span><h1>{esc(title)}</h1><small>{esc(sub)}</small></div>'
            f'<small style="text-align:right">crossero.com</small></div>')


def plan_page(pid, path, title, desc, h1, summary, faq, groups, rows_fn, intro_html, cols=None, dyn=False, start_label="2027년 1월 1일"):
    """groups: [(이름, [일차...])], rows_fn(n) -> (날짜칸 html, 읽기칸 html)"""
    ld = br.jsonld(article_ld(title, desc, path), br.faq_ld(faq), crumb(path, PLANS[pid][0]))
    h = head(title, desc, path, ld)
    grp_html = []
    for gname, days in groups:
        trs = []
        for n in days:
            dcell, rcell = rows_fn(n)
            trs.append(f'<tr data-d="{n}"><td class="d">{dcell}</td><td class="r">{rcell}</td><td class="c"><button type="button" data-d="{n}" aria-pressed="false" aria-label="{n}일차 읽음"></button></td></tr>')
        grp_html.append(f'<details class="rp-grp"><summary>{esc(gname)} <em>{days[0]}–{days[-1]}일차</em></summary><table class="rp-t{" rp-mc" if cols else ""}"><tbody>{"".join(trs)}</tbody></table></details>')
    data = {"id": pid, "start": pd.START.isoformat(), "startLabel": start_label, "cols": cols, "dyn": dyn,
            "days": [[[x[0], x[1]] for x in d] for d in DAYS[pid]]}
    body = f"""<main class="r-wrap">
<p style="margin:0" class="noprint"><a href="/reading/plans/">← 성경 읽기표 고르기</a></p>
<h1 class="noprint">{h1}</h1>
<div class="rp-sum noprint">{summary}</div>
<div class="r-bar noprint"><span>🆓 무료</span><span>🔒 가입 없음</span><span>📖 누르면 개역한글 본문</span><span>🖨️ A4 인쇄</span></div>
<div class="r-box today noprint" id="rpToday"></div>
<div class="noprint">{tool_box()}</div>
<div class="noprint">{br.church_bar()}<button class="r-btn main" type="button" data-print="1" data-ga="plan_print" data-ga-label="{pid}">🖨️ 읽기표 인쇄하기 (A4)</button></div>
{sheet(PLANS[pid][0] + " 성경 읽기표", PLANS[pid][2] + " · 읽은 날 네모에 체크")}
<h2 class="noprint">날짜별 읽기표 전체</h2>
<div class="rp-cols">{"".join(grp_html)}</div>
<div class="noprint">{intro_html}
<h2>다른 읽기표</h2>
{others(pid)}
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">성경 본문은 저작권 보호기간이 끝난 개역한글(대한성서공회, 2011년 12월 31일 저작재산권 소멸)로 보여 드립니다. 다른 번역본으로 읽어도 장 구분은 같습니다.</p></div>
<div class="r-toast" id="rToast" role="status"></div>
</main>
<script>window.RP={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, br.tail(br.JS_CHURCH + JS_PLAN)])


DAYS = {"mcheyne": pd.MCHEYNE, "90days": [[(p[0], p[1])] for p in pd.PLAN90], "nt": [[(p[0], p[1])] for p in pd.PLAN_NT]}


def links(day, cols=None):
    if cols:
        return "".join(f'<a href="{esc(u)}"><i>{c}</i>{esc(t)}</a>' for c, (t, u) in zip(cols, day))
    return "".join(f'<a href="{esc(u)}">{esc(t)}</a>' for (t, u) in day)


# ---------------------------------------------------------------- 맥체인
def mcheyne_page():
    pid, path = "mcheyne", "/reading/mcheyne/"
    title = "맥체인 성경읽기표 2027 - 날짜별 4곳, 본문 바로 읽기·체크·A4 인쇄 | 십자가로세로"
    desc = "맥체인 성경읽기표 365일을 날짜별로. 하루 네 곳을 읽어 1년에 구약 1번, 신약과 시편 2번. 누르면 개역한글 본문이 열리고, 읽은 날을 체크하고, A4로 인쇄합니다. 무료."
    faq = [("맥체인 성경읽기표가 무엇인가요?", "스코틀랜드의 목사 로버트 머리 맥체인(Robert Murray M'Cheyne)이 1842년 교인들을 위해 만든 1년 성경 읽기 계획입니다. 하루 네 곳을 읽어 1년 동안 구약을 한 번, 신약과 시편을 두 번 읽습니다."),
           ("하루에 얼마나 읽나요?", "네 곳, 평균 약 114절입니다. 1년 1독(하루 약 85절)보다 조금 많습니다. 원래는 두 곳은 가족과 함께(가정), 두 곳은 혼자(개인) 읽도록 만들어졌습니다."),
           ("1월 1일이 아니라 중간에 시작해도 되나요?", "됩니다. 시작일을 바꾸면 그날이 1일차가 되고, 표의 날짜도 바뀌어 보입니다. 날짜와 상관없이 1일차부터 차례로 읽으면 됩니다."),
           ("네 곳을 다 못 읽은 날은 어떻게 하나요?", "오늘 분량부터 읽고, 밀린 곳은 주말에 채워도 됩니다. 네 곳이 벅차면 앞의 두 곳만 1년 동안 읽고, 나머지 두 곳은 이듬해에 이어 읽는 방법도 있습니다."),
           ("이 읽기표는 어디서 가져왔나요?", "1842년 맥체인 읽기표 원본을 옮긴 공개 자료 두 곳을 날짜마다 맞춰 보고, 개역한글 장·절 수에 맞는지 모두 확인했습니다. 시편은 '편'으로 적었습니다.")]
    first = datetime.date(2027, 1, 1)
    groups = []
    for m in range(1, 13):
        days = [n for n in range(1, 366) if (first + datetime.timedelta(days=n - 1)).month == m]
        groups.append((f"{m}월", days))

    def rows(n):
        d = first + datetime.timedelta(days=n - 1)
        return f'<b>{n}일</b><span class="dt">{d.month}월 {d.day}일</span>', links(pd.MCHEYNE[n - 1], pd.MC_COLS)
    h1 = "맥체인 성경읽기표 2027: 하루 4곳, 1년에 신약·시편 두 번"
    summary = ("<b>결론부터:</b> 맥체인 읽기표는 하루 <b>네 곳</b>(평균 약 114절)을 읽어 1년에 <b>구약 1번, 신약과 시편 2번</b>을 읽는 계획입니다. "
               "2027년 1월 1일 창세기 1장 · 마태복음 1장 · 에스라 1장 · 사도행전 1장으로 시작합니다. 아래 오늘 분량을 누르면 개역한글 본문이 바로 열립니다.")
    intro = """<h2>맥체인 읽기표는 이렇게 짜여 있어요</h2>
<p class="r-p">하루에 읽는 네 곳은 서로 다른 자리에서 출발합니다. 첫째 칸은 창세기에서, 둘째 칸은 마태복음에서, 셋째 칸은 에스라에서, 넷째 칸은 사도행전에서 시작해 한 해 동안 각자 이어집니다. 그래서 같은 날 율법·복음서·지혜서·서신을 함께 읽게 되고, 구약의 약속과 신약의 성취를 나란히 보게 됩니다.</p>
<p class="r-p">로버트 머리 맥체인은 1842년 스코틀랜드 던디의 성 베드로 교회 교인들에게 이 표를 나눠 주었습니다. 앞의 두 곳은 <b>가정</b>에서 함께, 뒤의 두 곳은 <b>개인</b>이 따로 읽도록 했습니다. 가정예배 순서에 앞의 두 곳만 넣어도 좋습니다.</p>
<p class="r-p">출애굽기 12장, 시편 119편처럼 긴 장은 이틀이나 여러 날에 나눠 읽습니다. 그런 날은 '출애굽기 11:1–12:21'처럼 장:절로 표시했습니다. 처음부터 성경 순서대로 읽고 싶다면 <a href="/reading/2027/">1년 1독 통독표</a>, 짧게 시작하고 싶다면 <a href="/reading/nt/">신약 하루 1장</a>도 있습니다.</p>"""
    return plan_page(pid, path, title, desc, h1, summary, faq, groups, rows, intro, cols=pd.MC_COLS, dyn=True)


# ---------------------------------------------------------------- 90일
def days90_page():
    pid, path = "90days", "/reading/90days/"
    title = "90일 성경통독표 - 하루 약 13장, 석 달에 성경 1독 (본문·체크·인쇄) | 십자가로세로"
    desc = "90일에 성경 전체 1,189장을 읽는 통독표. 하루 약 13장(약 345절)을 절 수에 맞춰 고르게 나눴습니다. 누르면 개역한글 본문, 읽은 날 체크, A4 인쇄. 무료."
    faq = [("90일 성경통독이 가능한가요?", "하루 약 13장, 평균 345절을 읽으면 90일에 창세기부터 요한계시록까지 읽을 수 있습니다. 하루 시간을 넉넉히 내야 하는 분량이라 방학이나 안식월처럼 시간을 낼 수 있을 때 알맞습니다."),
           ("하루 분량은 어떻게 나눴나요?", "장을 중간에 자르지 않고, 하루 읽는 절 수가 비슷하도록(311~375절) 나눴습니다. 그래서 짧은 장이 모인 날은 장 수가 많고, 긴 장이 있는 날은 적습니다."),
           ("언제 시작하나요?", "기본은 2027년 1월 1일이고 3월 31일에 마칩니다. 시작일을 바꾸면 그날이 1일차가 되고 표의 날짜도 바뀝니다."),
           ("교회에서 함께 해도 되나요?", "됩니다. 교회·모임 이름을 넣어 인쇄할 수 있고(이용권), 성도들은 각자 폰으로 체크합니다. 함께 하는 방법은 교회 새해 통독 꾸러미를 참고하세요."),
           ("너무 벅차면요?", "1년 1독(하루 약 85절)이나 신약 하루 1장(약 31절)으로 바꾸어도 괜찮습니다. 끝까지 이어 가는 것이 가장 중요합니다.")]
    groups = [(f"{i + 1}–{i + 10}일차 · {pd.PLAN90[i][0].split(' ')[0]}부터", list(range(i + 1, i + 11))) for i in range(0, 90, 10)]

    def rows(n):
        p = pd.PLAN90[n - 1]
        return f'<b>{n}일</b><span class="dt"></span>', links([(p[0], p[1])]) + f'<small style="color:#889">{p[2]}장 · {p[3]}절</small>'
    h1 = "90일 성경통독표: 하루 약 13장이면 석 달에 성경 1독"
    summary = ("<b>결론부터:</b> 성경 1,189장을 90일에 나누면 하루 <b>약 13장, 345절</b>입니다. 장을 자르지 않고 절 수가 고르게 되도록 나눴습니다. "
               "2027년 1월 1일에 시작하면 3월 31일에 마칩니다. 오늘 분량을 누르면 개역한글 본문이 열립니다.")
    intro = """<h2>90일 통독, 이렇게 해 보세요</h2>
<p class="r-p">90일 통독의 좋은 점은 성경의 큰 흐름이 한 번에 잡힌다는 것입니다. 창조에서 족장, 출애굽과 광야, 왕국과 포로, 예수님의 생애와 교회의 시작까지 석 달 안에 이어서 읽기 때문에, 띄엄띄엄 읽을 때 놓치던 연결이 보입니다.</p>
<p class="r-p">하루 분량이 많으니 한 번에 다 읽기보다 <b>아침과 저녁 두 번</b>으로 나누면 덜 지칩니다. 레위기·민수기의 규례나 역대기의 족보처럼 낯선 부분은 흐름만 잡고 지나가도 괜찮습니다. 궁금한 인물과 지명은 <a href="/dictionary/">성경사전</a>, 책의 배경은 <a href="/dictionary/books/">66권 요약</a>에서 짧게 확인하세요.</p>"""
    return plan_page(pid, path, title, desc, h1, summary, faq, groups, rows, intro, dyn=True)


# ---------------------------------------------------------------- 신약
def nt_page():
    pid, path = "nt", "/reading/nt/"
    title = "신약 통독표 하루 1장 - 260일 신약 1독 (본문 바로 읽기·체크·인쇄) | 십자가로세로"
    desc = "마태복음 1장부터 요한계시록 22장까지 하루 한 장씩 260일에 신약을 한 번 읽는 통독표. 누르면 개역한글 본문, 읽은 날 체크, A4 인쇄. 새신자·처음 읽는 분께."
    faq = [("신약을 하루 1장씩 읽으면 얼마나 걸리나요?", "신약은 27권 260장이라 하루 1장이면 260일, 약 8개월 반입니다. 한 장은 평균 31절 정도로, 5분 남짓이면 읽습니다."),
           ("성경을 처음 읽는데 어디서부터 시작하나요?", "신약의 복음서부터 시작하면 예수님의 생애와 가르침을 먼저 알 수 있어서 처음 읽는 분께 좋습니다. 이 읽기표는 마태복음 1장에서 시작합니다."),
           ("주말에는 쉬어도 되나요?", "됩니다. 평일에만 읽으면 1년에 약 260일이라 1년 동안 신약을 한 번 읽게 됩니다. 시작일만 정해 두고, 날짜보다 1일차부터 차례로 읽는 것을 기준으로 삼으세요."),
           ("다 읽은 다음엔 무엇을 읽나요?", "구약까지 이어 읽고 싶다면 1년 1독 통독표나 맥체인 읽기표로 넘어가 보세요.")]
    groups = []
    n = 1
    for b in rd.BOOKS[39:]:
        days = list(range(n, n + b["ch"]))
        groups.append((b["name"], days))
        n += b["ch"]
    def rows(n):
        p = pd.PLAN_NT[n - 1]
        return f'<b>{n}일</b><span class="dt"></span>', links([(p[0], p[1])])
    h1 = "신약 통독표: 하루 1장이면 260일에 신약 한 번"
    summary = ("<b>결론부터:</b> 신약은 260장이라 <b>하루 1장(평균 약 31절, 5분 남짓)</b>이면 260일에 다 읽습니다. 평일에만 읽으면 1년이 걸립니다. "
               "성경이 처음인 분, 새신자, 바쁜 분께 가장 부담이 적은 읽기표입니다. 오늘 분량을 누르면 개역한글 본문이 열립니다.")
    intro = """<h2>신약 하루 1장, 이렇게 읽어 보세요</h2>
<p class="r-p">하루 한 장은 적어 보이지만 매일 이어지면 큰 힘이 됩니다. 읽고 나서 <b>마음에 남은 한 절</b>을 골라 보고, 그 절을 <a href="/verse/">말씀카드</a>로 만들거나 <a href="/memorize/">암송 챌린지</a>로 외워 보세요. 손으로 써 보고 싶다면 <a href="/transcribe/">필사 용지</a>도 있습니다.</p>
<p class="r-p">복음서 네 권은 같은 사건을 다른 눈으로 기록했습니다. 마태복음은 약속하신 왕, 마가복음은 섬기시는 분, 누가복음은 모든 사람의 구원자, 요한복음은 하나님의 아들로서의 예수님을 보여 줍니다. 각 책의 배경은 <a href="/dictionary/books/">66권 요약</a>에서 확인하세요.</p>"""
    return plan_page(pid, path, title, desc, h1, summary, faq, groups, rows, intro, dyn=True)


# ---------------------------------------------------------------- 고르기
def pick_page():
    path = "/reading/plans/"
    title = "성경 읽기표 어떤 걸 고를까? 1년 1독·맥체인·90일·신약 비교 | 십자가로세로"
    desc = "성경 읽기표 4가지를 하루 분량과 기간으로 비교하고, 두 가지 질문으로 나에게 맞는 읽기표를 골라 드립니다. 1년 1독, 맥체인, 90일 통독, 신약 하루 1장. 모두 무료."
    faq = [("성경 읽기표는 어떤 걸로 시작하면 좋나요?", "성경이 처음이라면 신약 하루 1장(하루 약 31절)이나 1년 1독(하루 약 85절)을 권합니다. 통독을 해 본 분은 맥체인 읽기표(하루 4곳, 약 114절), 시간을 낼 수 있다면 90일 통독(하루 약 345절)이 좋습니다."),
           ("맥체인 읽기표와 1년 1독은 무엇이 다른가요?", "1년 1독은 창세기부터 요한계시록까지 성경 순서대로 한 번 읽습니다. 맥체인은 하루 네 곳을 서로 다른 책에서 읽어, 1년에 구약은 한 번, 신약과 시편은 두 번 읽습니다."),
           ("어느 번역본으로 읽어야 하나요?", "어느 번역본이든 장 구분은 같아서 이 읽기표를 그대로 쓸 수 있습니다. 십자가로세로에서는 표를 누르면 개역한글 본문이 바로 열립니다."),
           ("중간에 시작해도 되나요?", "모든 읽기표에서 시작일을 바꿀 수 있습니다. 시작한 날이 1일차가 됩니다."),
           ("교회에서 함께 쓸 수 있나요?", "모든 읽기표를 A4로 인쇄할 수 있고, 이용권이 있으면 교회 이름이 들어갑니다. 진도 벽보와 참여표는 교회 새해 통독 꾸러미에 있습니다.")]
    ld = br.jsonld(article_ld(title, desc, path), br.faq_ld(faq))
    h = head(title, desc, path, ld)
    rows = "".join(f'<tr><td><a href="{url}"><b>{esc(nm)}</b></a></td><td>{days}일</td><td>{esc(amt)}</td><td>{esc(who)}</td></tr>' for pid, (nm, days, amt, who, url) in PLANS.items())
    cards = "".join(f'<a class="r-card" href="{url}" data-ga="plan_card" data-ga-label="{pid}"><b>{esc(nm)}</b><span>{days}일 · {esc(amt)}<br>{esc(who)}</span></a>' for pid, (nm, days, amt, who, url) in PLANS.items())
    body = f"""<main class="r-wrap">
<p style="margin:0"><a href="/reading/">← 2027 성경 통독</a></p>
<h1>성경 읽기표, 어떤 걸 고를까요?</h1>
<div class="rp-sum"><b>결론부터:</b> 성경이 처음이면 <a href="/reading/nt/">신약 하루 1장</a>이나 <a href="/reading/2027/">1년 1독</a>, 통독을 해 봤다면 <a href="/reading/mcheyne/">맥체인 읽기표</a>, 석 달 동안 몰입할 수 있다면 <a href="/reading/90days/">90일 통독</a>을 권합니다. 네 가지 모두 무료이고, 표를 누르면 개역한글 본문이 바로 열리고, 읽은 날을 체크하고, A4로 인쇄할 수 있습니다.</div>
<h2>두 가지만 고르면 골라 드려요</h2>
<div class="rp-q"><b>1. 성경을 끝까지 읽어 본 적이 있나요?</b><button type="button" data-q="e" data-v="new" aria-pressed="false">아직 없어요</button><button type="button" data-q="e" data-v="old" aria-pressed="false">한 번 이상 있어요</button></div>
<div class="rp-q"><b>2. 하루에 성경 읽을 시간은요?</b><button type="button" data-q="t" data-v="short" aria-pressed="false">5~10분</button><button type="button" data-q="t" data-v="mid" aria-pressed="false">15~25분</button><button type="button" data-q="t" data-v="long" aria-pressed="false">1시간 가까이</button></div>
<div class="r-box" id="rpPick" aria-live="polite"></div>
<h2>읽기표 4가지 한눈에 비교</h2>
<div style="overflow-x:auto"><table class="rp-cmp"><thead><tr><th>읽기표</th><th>기간</th><th>하루 분량</th><th>이런 분께</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="r-grid">{cards}</div>
<h2>읽기표를 고를 때 생각할 것</h2>
<p class="r-p"><b>끝까지 갈 수 있는 분량</b>이 가장 좋은 읽기표입니다. 많이 읽는 계획을 세웠다가 2월에 멈추는 것보다, 적게라도 12월까지 이어 가는 편이 낫습니다. 하루 분량이 부담되면 언제든 다른 읽기표로 바꿔도 됩니다.</p>
<p class="r-p"><b>함께 읽으면 오래 갑니다.</b> 가족이나 소그룹과 같은 읽기표를 쓰면 서로 진도를 묻고 격려할 수 있습니다. 교회 전체가 함께 한다면 <a href="/reading/church/">교회 새해 통독 꾸러미</a>의 진도 벽보와 참여표를 쓰세요.</p>
<p class="r-p"><b>읽은 뒤 한 절을 붙잡으세요.</b> 오늘 읽은 곳에서 마음에 남은 한 절을 <a href="/verse/">말씀카드</a>로 만들거나 <a href="/memorize/">암송</a>해 보세요. 모르는 인물과 지명은 <a href="/dictionary/">성경사전</a>에서 찾아볼 수 있습니다.</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">기록은 이 기기의 브라우저에만 저장됩니다. 맥체인 읽기표는 1842년 원본을 옮긴 공개 자료 두 곳을 맞춰 본 것이고, 90일·신약 읽기표는 십자가로세로가 개역한글 절 수에 맞춰 직접 나눴습니다.</p>
</main>"""
    return "\n".join([h, body, br.tail(JS_PICK)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- READPLANS-START -->.*?<!-- READPLANS-END -->", "", s, flags=re.S)
    urls = ["/reading/plans/", "/reading/mcheyne/", "/reading/90days/", "/reading/nt/"]
    block = "\n  <!-- READPLANS-START -->\n" + "".join(
        f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n" for u in urls) + "  <!-- READPLANS-END -->\n"
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    pages = {"plans": pick_page(), "mcheyne": mcheyne_page(), "90days": days90_page(), "nt": nt_page()}
    for sub, html in pages.items():
        d = os.path.join(ROOT, "reading", sub)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    update_sitemap()
    print("읽기표 페이지 생성:", len(pages), "개")


if __name__ == "__main__":
    main()
