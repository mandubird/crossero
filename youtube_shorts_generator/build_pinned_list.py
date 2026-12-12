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
        if not u:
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


PAGE = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>십자가로세로 쇼츠 고정댓글</title>
<meta name="claude:search" content="십자가로세로 유튜브 쇼츠 예약 영상별 고정댓글을 날짜순으로 모은 복사 페이지. 영상마다 공개 날짜와 시간, 제목, 쇼츠 링크, 복사 버튼이 있는 댓글 칸이 있다. 단 댓글을 체크해 둘 수 있고 오늘 공개되는 영상으로 바로 이동한다.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#e9eaec,#141517);--card:light-dark(#fff,#1d1f22);--ink:light-dark(#111,#eceef0);--mute:light-dark(#5b5f66,#a2a7ae);--line:light-dark(#d3d5d9,#30333a);--acc:#ff4f00}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Geist,"Noto Sans KR",system-ui,sans-serif;overflow-x:clip}
header{background:#111;color:#f3f3f3;padding:28px 16px 22px}
.w{max-width:860px;margin:0 auto}
h1{font-size:clamp(28px,6vw,44px);line-height:1.05;margin:0 0 10px;font-weight:700}
header p{margin:0;color:#c9ccd1;max-width:62ch}
.bar{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
button,.bar a{font:inherit;font-size:15px;min-height:44px;padding:0 16px;border-radius:10px;border:1px solid #3a3d44;background:#1f2125;color:#f3f3f3;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center}
button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.bar .on{background:var(--acc);border-color:var(--acc);color:#111}
.stat{margin-top:14px;font-size:14px;color:#c9ccd1}
.stat b{color:var(--acc);font-size:20px}
main{padding:16px}
.day{margin:22px 0 8px;font-weight:700;font-size:15px;color:var(--mute);display:flex;gap:8px;align-items:center}
.day .tag{background:var(--acc);color:#111;border-radius:6px;padding:1px 8px;font-size:13px}
.v{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:10px}
.v.now{border-color:var(--acc);box-shadow:0 0 0 2px var(--acc)}
.v.done{opacity:.55}
.top{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:baseline}
.time{font-weight:700;font-size:15px}
.st{font-size:13px;color:var(--mute)}
.st.live{color:var(--acc);font-weight:700}
.t{margin:4px 0 10px;font-size:15px}
.t a{color:inherit}
pre{white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere;margin:0 0 10px;padding:12px;border-radius:10px;background:light-dark(#f3f4f6,#26292e);font:15px/1.6 "Noto Sans KR",system-ui,sans-serif;user-select:all}
.act{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.act button.copy{background:var(--acc);border-color:var(--acc);color:#111;font-weight:700}
.act a{font-size:15px;min-height:44px;display:inline-flex;align-items:center;padding:0 12px;border-radius:10px;border:1px solid var(--line);color:var(--ink);text-decoration:none}
label{display:inline-flex;gap:8px;align-items:center;min-height:44px;font-size:15px;cursor:pointer}
input[type=checkbox]{width:22px;height:22px;accent-color:var(--acc)}
.hide{display:none}
footer{padding:24px 16px 40px;color:var(--mute);font-size:14px}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
</style></head><body>
<header><div class="w"><h1>쇼츠 고정댓글 붙여넣기</h1>
<p>십자가로세로 예약 쇼츠 __N__편의 고정댓글입니다. 영상이 공개된 뒤 쇼츠를 열고, 복사한 댓글을 붙여넣은 다음 점 세 개 메뉴에서 '고정'을 누르면 됩니다. 예약 중에는 댓글이 막혀 있어요. 쇼츠 댓글의 주소는 눌리지 않아서, 댓글은 검색어로 안내합니다.</p>
<div class="bar"><button id="today" class="on">지금 달 차례</button><button id="all">전체 보기</button></div>
<div class="stat" id="stat"></div></div></header>
<main class="w" id="list"></main>
<footer class="w">공개 시간은 한국 시간입니다. 체크 표시는 이 브라우저에만 저장돼요. 목록 원본: crossero 저장소 youtube_shorts_generator/PINNED_COMMENTS.md</footer>
<script>
{
const V=__DATA__;
const K='crossero-pinned-done';
let done={};try{done=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem(K,JSON.stringify(done))}catch(e){}};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const at=v=>new Date(v.date+'T'+v.time+':00+09:00');
const wk=['일','월','화','수','목','금','토'];
const dayName=d=>{const x=new Date(d+'T12:00:00+09:00');return (+d.slice(5,7))+'월 '+(+d.slice(8))+'일 ('+wk[x.getUTCDay()]+')'};
let mode='today';
const list=document.getElementById('list');
function render(){
  const now=new Date();
  const kst=new Date(now.getTime()+9*3600e3).toISOString().slice(0,10);
  const live=V.filter(v=>at(v)<=now);
  const todo=live.filter(v=>!done[v.vid]);
  document.getElementById('stat').innerHTML='지금 공개된 영상 중 댓글 남은 것 <b>'+todo.length+'</b>편 · 공개됨 '+live.length+' / 전체 '+V.length;
  let rows=V;
  if(mode==='today'){rows=V.filter(v=>(at(v)<=now&&!done[v.vid])||v.date===kst);}
  let html='',last='';
  if(!rows.length)html='<p class="day">지금 달 댓글이 없어요. 다음 공개: '+esc((V.find(v=>at(v)>now)||{date:'-'}).date)+'</p>';
  for(const v of rows){
    if(v.date!==last){html+='<div class="day">'+dayName(v.date)+(v.date===kst?' <span class="tag">오늘</span>':'')+'</div>';last=v.date}
    const isLive=at(v)<=now,d=!!done[v.vid];
    html+='<section class="v'+(isLive&&!d?' now':'')+(d?' done':'')+'" id="v-'+esc(v.vid)+'"><div class="top"><span class="time">'+(v.time==='08:00'?'오전 8시':'저녁 8시')+'</span><span class="st'+(isLive&&!d?' live':'')+'">'+(d?'댓글 완료':isLive?'공개됨, 댓글 달 차례':'예약 중')+'</span></div>'
      +'<div class="t"><a href="https://youtube.com/shorts/'+esc(v.vid)+'">'+esc(v.title)+'</a></div>'
      +'<pre>'+esc(v.pin)+'</pre>'
      +'<div class="act"><button class="copy" data-v="'+esc(v.vid)+'">댓글 복사</button><a href="https://youtube.com/shorts/'+esc(v.vid)+'">쇼츠 열기</a><a href="https://studio.youtube.com/video/'+esc(v.vid)+'/edit">스튜디오</a><label><input type="checkbox" data-v="'+esc(v.vid)+'"'+(d?' checked':'')+'>달았음</label></div></section>';
  }
  list.innerHTML=html;
}
list.addEventListener('click',e=>{
  const b=e.target.closest('button.copy');if(!b)return;
  const v=V.find(x=>x.vid===b.dataset.v);
  const ok=()=>{b.textContent='복사됨';setTimeout(()=>b.textContent='댓글 복사',1600)};
  const fall=()=>{const t=document.createElement('textarea');t.value=v.pin;document.body.appendChild(t);t.select();let r=false;try{r=document.execCommand('copy')}catch(_){}t.remove();if(r)ok();else{b.textContent='길게 눌러 복사하세요';const p=b.closest('section').querySelector('pre');const s=getSelection(),g=document.createRange();g.selectNodeContents(p);s.removeAllRanges();s.addRange(g)}};
  try{navigator.clipboard.writeText(v.pin).then(ok,fall)}catch(_){fall()}
});
list.addEventListener('change',e=>{const c=e.target;if(!c.dataset.v)return;if(c.checked)done[c.dataset.v]=1;else delete done[c.dataset.v];save();render()});
const tb=document.getElementById('today'),ab=document.getElementById('all');
tb.onclick=()=>{mode='today';tb.classList.add('on');ab.classList.remove('on');render()};
ab.onclick=()=>{mode='all';ab.classList.add('on');tb.classList.remove('on');render();const n=new Date();const nx=V.find(v=>at(v)>n);if(nx)document.getElementById('v-'+nx.vid)?.scrollIntoView()};
render();setInterval(render,60000);
}
</script></body></html>"""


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
