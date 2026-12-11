#!/usr/bin/env python3
"""
네이버 블로그 '순서대로 복사' 도우미 페이지 생성기 (2026-12-12)

왜: 네이버 블로그는 글쓰기 API가 없고(2020-05 종료) 약관상 자동 게시를 막는다.
    페이지를 통째로 복사해 붙이면 사진이 빠진다(만두 경험).
그래서: 글·사진을 블록으로 나눠 두고, '다음 복사'(또는 스페이스바)를 누를 때마다
    다음 블록을 클립보드에 넣는다. 사진은 그림(PNG) 자체로 복사된다.
    만두는 네이버 글쓰기에서 Cmd+V만 반복하고, 발행 버튼은 직접 누른다.
    네이버 화면은 이 페이지가 건드리지 않는다.

사용: POSTS에 글 하나를 더하고 `python3 build_naver_draft.py`
     → naver-draft/<slug>/index.html (검색 제외 noindex, 사이트 어디에서도 링크하지 않음)
사진: 사이트에 이미 있는 이미지는 /images/... 경로, 새 캡처는 naver-draft/<slug>/01.png 처럼 넣고 '01.png'로 적는다.
"""
import json
import os
from html import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, 'naver-draft')
UTM = '?utm_source=naver_blog&utm_medium=blog&utm_campaign='

POSTS = [
    {
        'slug': '2026-12-12-christmas-props',
        'campaign': 'xmas_props',
        'title': '성탄 성극 소품 도안 무료 PDF, 별·왕관·양 머리띠부터 색칠 활동지까지',
        'tags': ['성탄성극', '성탄절소품', '성극소품', '주일학교', '크리스마스활동지', '성탄절색칠공부', '교회학교', '십자가로세로'],
        'blocks': [
            ('text', '<p>성탄 발표회가 2주 남짓 남았어요. 대본은 정했는데 소품이 아직이라면, 인쇄해서 색칠하고 오리기만 하면 되는 도안을 써 보세요.</p>'
                     '<p>제가 운영하는 <b>십자가로세로</b>(성경 가로세로 퍼즐 사이트)에 성탄 성극 소품 도안 8종을 무료 PDF로 올려 두었어요. 교회·주일학교·가정에서 비상업적으로 쓰시면 됩니다.</p>'),
            ('img', '/images/christmas/props-star.png', '베들레헴의 별 도안'),
            ('text', '<p><b>1. 베들레헴의 별</b></p>'
                     '<p>색칠해서 오린 뒤 막대에 붙이면 동방 박사들을 이끄는 별이 돼요. 「첫 성탄 이야기」, 「동방 박사와 별」, 「목자들의 밤」 대본에 나와요.</p>'),
            ('img', '/images/christmas/props-crown.png', '동방 박사의 왕관 도안'),
            ('text', '<p><b>2. 동방 박사의 왕관 (3개)</b></p>'
                     '<p>붙임 부분으로 머리 둘레에 맞춰 붙이면 돼요. 180g 안팎의 두꺼운 종이에 뽑으면 공연 내내 튼튼해요.</p>'),
            ('img', '/images/christmas/props-sheep.png', '양 머리띠 도안'),
            ('text', '<p><b>3. 양 머리띠와 귀</b></p>'
                     '<p>유치부 아이들이 가장 좋아하는 소품이에요. 솜이나 휴지를 붙여 귀를 꾸미면 준비 시간 자체가 활동이 돼요.</p>'
                     '<p>이 밖에 천사 날개와 후광, 구유와 아기 예수님, 황금·유향·몰약 선물 상자, 배역 이름표, 빈칸 안내 포스터까지 있어요. 전체 11쪽을 한 번에 받을 수도 있어요.</p>'
                     '<p>👉 <a href="https://crossero.com/christmas/props.html' + UTM + 'xmas_props">성탄 성극 소품 도안 전체 보기</a></p>'),
            ('img', '/images/christmas/act-coloring-stable.png', '마구간 색칠 공부 활동지'),
            ('text', '<p><b>4. 기다리는 아이들을 위한 색칠 활동지</b></p>'
                     '<p>리허설 중에 순서를 기다리는 아이들이 지루해하지 않도록 활동지도 만들었어요. 마구간·목자·동방 박사 색칠 공부, 미로, 낱말 찾기, 빈칸 채우기, OX 퀴즈 등 9종이에요.</p>'),
            ('img', '/images/christmas/act-maze.png', '성탄 미로 활동지'),
            ('text', '<p>👉 <a href="https://crossero.com/christmas/activities.html' + UTM + 'xmas_props">성탄 활동지 9종 보기</a></p>'
                     '<p>대본이 아직이라면 유치부 5분짜리부터 청소년 낭독극까지 10편을 모아 둔 <a href="https://crossero.com/christmas/' + UTM + 'xmas_props">성탄 성극 대본</a>도 함께 보세요. 준비 일정이 막막하면 4주 전부터 당일까지 정리한 <a href="https://crossero.com/christmas/guide.html' + UTM + 'xmas_props">성극 준비 가이드</a>가 도움이 될 거예요.</p>'
                     '<p>올해 성탄 발표회가 아이들에게 즐거운 기억으로 남기를 바라요. 🎄</p>'),
        ],
    },
]

PAGE = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>네이버 글 도우미 · __TITLE__</title>
<style>
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#f4f1ea;color:#1d1a16;font:16px/1.6 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}
header{position:sticky;top:0;z-index:5;background:#03c75a;color:#fff;padding:12px 16px;box-shadow:0 2px 8px #0002}
header h1{margin:0 0 6px;font-size:15px;font-weight:600;opacity:.9}
#next{width:100%;min-height:56px;border:0;border-radius:10px;background:#fff;color:#03a14a;font-size:19px;font-weight:800;cursor:pointer}
#next:focus-visible{outline:3px solid #1d1a16}
#msg{margin-top:6px;font-size:14px;min-height:22px}
main{max-width:760px;margin:0 auto;padding:16px}
.how{background:#fff;border-radius:10px;padding:12px 16px;font-size:15px}
.how ol{margin:6px 0 0;padding-left:20px}
kbd{background:#eee;border:1px solid #ccc;border-radius:4px;padding:0 5px;font-size:13px}
.b{background:#fff;border:2px solid transparent;border-radius:10px;padding:12px 14px;margin:12px 0;display:flex;gap:12px;align-items:flex-start}
.b .n{flex:none;width:34px;height:34px;border-radius:50%;background:#e7e2d8;display:grid;place-items:center;font-weight:700;font-size:14px}
.b .c{flex:1;min-width:0}
.b .k{font-size:12px;color:#7a7266;margin-bottom:4px}
.b img{max-width:220px;width:100%;border-radius:6px;border:1px solid #ddd}
.b button{flex:none;border:1px solid #03c75a;background:#fff;color:#03a14a;border-radius:8px;padding:8px 12px;font-size:14px;cursor:pointer;min-height:40px}
.b.cur{border-color:#03c75a;box-shadow:0 0 0 4px #03c75a33}
.b.done{opacity:.45}
.b.done .n{background:#03c75a;color:#fff}
.b p{margin:0 0 8px}
footer{max-width:760px;margin:0 auto;padding:8px 16px 40px;font-size:13px;color:#7a7266}
</style>
</head>
<body>
<header>
<h1>네이버 블로그 붙여넣기 도우미 · 이 페이지는 검색에 나오지 않아요</h1>
<button id="next" type="button">다음 복사</button>
<div id="msg" aria-live="polite">스페이스바를 눌러도 다음 블록이 복사돼요.</div>
</header>
<main>
<div class="how"><b>쓰는 법</b>
<ol>
<li>네이버 블로그 글쓰기를 새 창으로 열고, 이 도우미도 다른 크롬 창으로 띄워 두세요.</li>
<li>여기서 <kbd>스페이스</kbd>(또는 "다음 복사") → <kbd>Cmd</kbd>+<kbd>`</kbd>로 네이버 창 → <kbd>Cmd</kbd>+<kbd>V</kbd> → <kbd>Cmd</kbd>+<kbd>`</kbd>로 돌아오기. 끝까지 반복해요.</li>
<li>1번은 <b>제목 칸</b>, 마지막은 <b>태그 칸</b>에 붙여 넣어요. 사진은 그림으로 복사되니 본문에 그대로 붙어요.</li>
<li>다 붙였으면 미리보기로 한 번 보고 <b>발행은 직접</b> 눌러 주세요.</li>
</ol></div>
<div id="list"></div>
</main>
<footer>블록 옆 "복사" 버튼으로 아무 블록이나 다시 복사할 수 있어요. 사진 복사가 안 되면 사진을 오른쪽 클릭 → "이미지 복사"를 쓰세요.</footer>
<script>
{
const B = __BLOCKS__;
const list = document.getElementById('list'), btn = document.getElementById('next'), msg = document.getElementById('msg');
const kindLabel = {title:'제목 칸에 붙여넣기', text:'본문 글', img:'본문 사진', tags:'태그 칸에 붙여넣기'};
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
list.innerHTML = B.map((b, i) => {
  const body = b.k === 'img' ? '<img src="' + esc(b.src) + '" alt="' + esc(b.alt) + '">'
    : b.k === 'text' ? b.html : '<p>' + esc(b.plain) + '</p>';
  return '<div class="b" id="b' + i + '"><div class="n">' + (i + 1) + '</div><div class="c"><div class="k">' + kindLabel[b.k] + '</div>' + body + '</div><button type="button" data-i="' + i + '">복사</button></div>';
}).join('');
let cur = 0;
function mark() {
  document.querySelectorAll('.b').forEach((el, i) => { el.classList.toggle('cur', i === cur); el.classList.toggle('done', i < cur); });
  btn.textContent = cur < B.length ? '다음 복사 (' + (cur + 1) + ' / ' + B.length + ' · ' + kindLabel[B[cur].k] + ')' : '모두 복사했어요. 발행은 직접 눌러 주세요';
  if (cur < B.length) document.getElementById('b' + cur).scrollIntoView({block: 'center', behavior: 'smooth'});
}
function toPng(blob) {
  if (blob.type === 'image/png') return Promise.resolve(blob);
  return createImageBitmap(blob).then(bm => { const c = document.createElement('canvas'); c.width = bm.width; c.height = bm.height; c.getContext('2d').drawImage(bm, 0, 0); return new Promise(r => c.toBlob(r, 'image/png')); });
}
function copy(i) {
  const b = B[i];
  let p;
  if (b.k === 'img') {
    p = navigator.clipboard.write([new ClipboardItem({'image/png': fetch(b.src).then(r => r.blob()).then(toPng)})]);
  } else if (b.k === 'text') {
    p = navigator.clipboard.write([new ClipboardItem({'text/html': new Blob([b.html], {type: 'text/html'}), 'text/plain': new Blob([b.plain], {type: 'text/plain'})})]);
  } else {
    p = navigator.clipboard.writeText(b.plain);
  }
  return p.then(() => { msg.textContent = (i + 1) + '번 복사됨 · 네이버 창에서 Cmd+V'; return true; })
          .catch(() => { msg.textContent = (i + 1) + '번 복사가 안 됐어요. 사진이면 오른쪽 클릭 → 이미지 복사를 써 주세요.'; return false; });
}
btn.addEventListener('click', () => { if (cur >= B.length) return; const i = cur; copy(i).then(ok => { if (ok && cur === i) { cur++; mark(); } }); });
list.addEventListener('click', e => { const t = e.target.closest('button[data-i]'); if (!t) return; const i = +t.dataset.i; copy(i).then(ok => { if (ok) { cur = i + 1; mark(); } }); });
document.addEventListener('keydown', e => { if ((e.key === ' ' || e.key === 'Enter') && !e.metaKey && !e.ctrlKey) { e.preventDefault(); btn.click(); } });
mark();
}
</script>
</body>
</html>
'''


def plain_of(html):
    import re
    t = re.sub(r'</p>\s*<p>', '\n\n', html)
    t = re.sub(r'<a href="([^"]+)">([^<]+)</a>', r'\2 (\1)', t)
    t = re.sub(r'<[^>]+>', '', t)
    from html import unescape
    return unescape(t).strip()


def build(post):
    blocks = [{'k': 'title', 'plain': post['title']}]
    for b in post['blocks']:
        if b[0] == 'img':
            src = b[1] if b[1].startswith('/') else '/naver-draft/' + post['slug'] + '/' + b[1]
            blocks.append({'k': 'img', 'src': src, 'alt': b[2]})
        else:
            blocks.append({'k': 'text', 'html': b[1], 'plain': plain_of(b[1])})
    blocks.append({'k': 'tags', 'plain': ' '.join('#' + t for t in post['tags'])})
    data = json.dumps(blocks, ensure_ascii=False).replace('</', '<\\/')
    html = PAGE.replace('__TITLE__', escape(post['title'])).replace('__BLOCKS__', data)
    d = os.path.join(OUT_DIR, post['slug'])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    return d


if __name__ == '__main__':
    for p in POSTS:
        print('made', build(p))
