# -*- coding: utf-8 -*-
"""사이트 공용 메뉴·서브메뉴·푸터·'계속 둘러보기'. 모든 HTML에 같은 구조를 적용한다(멱등).
사용: python3 site_chrome.py"""
import glob
import os
import re

NAV_ITEMS = [  # (key, label, href)
    ("home", "홈", "/"),
    ("puzzle", "퍼즐", "/list.html"),
    ("quiz", "성경퀴즈", "/quiz/"),
    ("dict", "성경사전", "/dictionary/"),
    ("map", "성경지도", "/dictionary/map/"),
    ("reading", "통독", "/reading/"),
    ("teacher", "교사허브", "/teachers/"),
    ("today", "오늘의 말씀", "/today/"),
]

# 성경사전 분류 (type, 폴더, 칩 라벨, 아이콘, 설명)
CATS = [
    ("지명", "places", "성경 지명", "📍", "예루살렘, 베들레헴, 갈릴리 바다… 오늘의 위치와 사진까지"),
    ("인물", "people", "성경 인물", "👤", "아브라함, 모세, 다윗, 바울… 삶과 핵심 구절"),
    ("사건", "events", "성경 사건", "📜", "천지창조, 출애굽, 십자가와 부활… 흐름으로 이해"),
    ("신앙 용어", "terms", "신앙 용어", "✝️", "구원, 은혜, 칭의, 성령… 쉬운 말로 풀이"),
    ("성경 책", "books", "66권 요약", "📚", "창세기부터 요한계시록까지 책별 핵심 요약"),
]
TYPE2CAT = {c[0]: c for c in CATS}

ACTIVE_RULES = [  # (경로 접두어/이름, key) 위에서부터 첫 일치
    ("index.html", "home"), ("dictionary/map/", "map"), ("reading/", "reading"), ("christmas/", "today"), ("dictionary/", "dict"),
    ("play.html", "puzzle"), ("play2.html", "puzzle"), ("list.html", "puzzle"), ("posts/", "puzzle"),
    ("bible-crossword", "puzzle"), ("how-to-crossword", "puzzle"),
    ("quiz/", "quiz"), ("today/", "today"), ("verse/new-year/guide", "guide"), ("verse/", "today"), ("guide/", "guide"), ("cards/", "cards"),
    ("teachers/", "teacher"), ("sunday-school", "teacher"), ("church-bulletin", "teacher"),
]

FOOT_COLS = [
    ("성경사전", [("📍 성경 지명", "/dictionary/places/"), ("👤 성경 인물", "/dictionary/people/"), ("📜 성경 사건", "/dictionary/events/"),
                 ("✝️ 신앙 용어", "/dictionary/terms/"), ("📚 66권 요약", "/dictionary/books/"), ("⏳ 연대표", "/dictionary/timeline/"), ("👪 가계도", "/dictionary/genealogy/"), ("🔎 구절로 찾기", "/dictionary/verses/"), ("🗺️ 성경 지도", "/dictionary/map/")]),
    ("말씀·묵상", [("🌿 1분 쉼 묵상", "/quiet/"), ("🕯️ 10분 모임 키트", "/meeting/"), ("📖 성경 본문 읽기", "/bible/"), ("🔖 2027 성경 통독", "/reading/"), ("✅ 통독 체크", "/reading/check/"), ("📋 성경 읽기표 고르기", "/reading/plans/"), ("🗓️ 말씀·통독 달력", "/reading/calendar/"), ("✍️ 성경 필사 용지", "/transcribe/"), ("🧩 성경 활동지 만들기", "/worksheet/"), ("🖨️ 교회 행사 전단지", "/flyer/"), ("🧠 성경 암송 챌린지", "/memorize/"), ("⛪ 교회 통독 꾸러미", "/reading/church/"), ("🎨 말씀카드 만들기", "/cards/make/"), ("🖼️ 말씀카드 갤러리", "/cards/"), ("📘 성경공부 가이드", "/guide/"), ("📅 오늘의 말씀", "/today/"), ("🎴 말씀 뽑기", "/verse/"), ("🎭 성탄 성극 대본", "/christmas/"), ("✂️ 성극 소품 도안", "/christmas/props.html"), ("🎨 성탄 활동지", "/christmas/activities.html"), ("🎁 성탄 퍼즐", "/christmas/puzzles.html"), ("🎊 새해 말씀 뽑기", "/verse/new-year/"), ("🕛 송구영신 진행 가이드", "/verse/new-year/guide/"), ("⏱️ 송구영신 카운트다운", "/verse/new-year/countdown/"), ("💌 새해·연말 인사말", "/greetings/"),
                 ("🎄 성탄 말씀 뽑기", "/verse/christmas/"), ("🍂 추수감사 말씀 뽑기", "/verse/thanksgiving/")]),
    ("퍼즐·교사 자료", [("🧩 퍼즐 목록", "/list.html"), ("🎯 성경 퀴즈 게임", "/quiz/"), ("⭕ 성경 OX 퀴즈", "/quiz/ox/"), ("👤 성경 인물 퀴즈", "/quiz/people/"), ("📋 퍼즐 게시판", "/posts/"), ("✏️ 성경 십자말풀이", "/bible-crossword.html"),
                   ("💡 십자말풀이 하는 법", "/how-to-crossword.html"), ("🍎 교사 허브", "/teachers/"), ("🎒 주일학교 자료", "/sunday-school-materials.html"),
                   ("🏫 교회·주일학교 활용", "/church-bulletin-puzzle.html"), ("📱 교회 초대 QR", "/c/")]),
    ("십자가로세로", [("ℹ️ 서비스 소개", "/about.html"), ("💝 후원하기", "/support.html"), ("🎫 교회 절기팩·이용권", "/church-pack/"), ("⭐ 명예의 전당", "/supporters.html"), ("❓ FAQ", "/faq.html"),
                  ("📝 콘텐츠 제작 원칙", "/editorial-policy.html"), ("🤝 홍보·제휴 문의", "/partner.html"), ("💬 검수·의견 보내기", "/feedback/"), ("📄 이용약관", "/terms.html"), ("🔒 개인정보처리방침", "/privacy.html"),
                  ("✉️ 문의", "mailto:mandubird@naver.com")]),
]

MORE = [  # key, 아이콘, 제목, 설명, href
    ("puzzle", "🧩", "성경 퍼즐", "말씀을 가로세로로 풀어요", "/list.html"),
    ("dict", "📖", "성경사전", "인물·사건·지명·용어 한눈에", "/dictionary/"),
    ("map", "🗺️", "성경 지도", "지명이 지금은 어디에?", "/dictionary/map/"),
    ("teacher", "🧑‍🏫", "교사 허브", "주일학교 자료 모음", "/teachers/"),
    ("today", "📅", "오늘의 말씀", "매일 새로운 한 구절", "/today/"),
    ("guide", "📘", "성경공부 가이드", "읽는 법·구약 흐름·본문 해설", "/guide/"),
    ("cards", "🖼️", "말씀카드 갤러리", "새해·성탄·위로 카드 이미지", "/cards/"),
]
SUPPORT = ("support", "💝", "후원하기", "무료로 운영되는 이 사역을 응원해 주세요", "/support.html")

CSS = """
:root{--w-read:820px;--w-col:780px;--w-wide:1100px;--c-main:#0073e6;--c-main-d:#0052cc;--c-navy:#0b3d73;--c-link:#0b5cad;--c-accent:#ffd43b;--c-sub-line:#bcd3f0;--c-line:#e5e7eb;--c-line-soft:#d6e4f7;--c-soft:#f4f8ff;--c-text:#222;--c-muted:#667;--c-free:#1f8a4c;--c-paid:#c2410c;--r-btn:12px;--r-card:14px;--r-pill:999px}
/* 공용 버튼(2026-12-23 디자인 정리 1단계): 주요 = 채운 파랑, 보조 = 흰 바탕 + 연파랑 테두리. 기존 r-btn·m-btn·vbtn도 같은 색·모서리 */
.btn-main,.btn-sub{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:11px 18px;font-size:15.5px;font-weight:700;text-decoration:none!important;cursor:pointer;font-family:inherit;box-sizing:border-box;line-height:1.35}
.btn-main,.r-btn.main,.m-btn.main{background:var(--c-main)!important;color:#fff!important;border:0!important;border-radius:var(--r-btn)}
.btn-main:hover,.r-btn.main:hover,.m-btn.main:hover{background:var(--c-main-d)!important}
.btn-sub,.r-btn.sub,.m-btn.sub,.vbtn.sub{background:#fff!important;color:var(--c-navy)!important;border:1px solid var(--c-sub-line)!important;border-radius:var(--r-btn)}
.btn-sub:hover,.r-btn.sub:hover,.m-btn.sub:hover,.vbtn.sub:hover{background:var(--c-soft)!important}
.btn-main:focus-visible,.btn-sub:focus-visible,.r-btn:focus-visible,.m-btn:focus-visible,.vbtn:focus-visible,.cta:focus-visible,a.card:focus-visible,.sm-card:focus-visible{outline:3px solid var(--c-accent);outline-offset:2px}
/* 무료·유료·미리보기 표시(4단계): 어디서나 같은 모양 */
.tag{display:inline-block;padding:1px 8px;border-radius:var(--r-pill);font-size:12px;font-weight:800;line-height:1.6;vertical-align:middle;white-space:nowrap}
.tag-free{background:#e6f4ea;color:var(--c-free)}.tag-paid{background:#fff1e6;color:var(--c-paid)}.tag-preview{background:#eef2f6;color:#445}
.nb-c em.tag{position:static;display:inline-block;margin-top:6px;box-shadow:none;letter-spacing:0;padding:1px 8px;font-size:12px;border-radius:var(--r-pill)}.nb-c em.tag-free{background:#e6f4ea;color:var(--c-free)}.nb-c em.tag-paid{background:#fff1e6;color:var(--c-paid)}
/* 공용 카드: 모서리 14px, 테두리 회색 하나, 여백·글자 크기 통일 */
a.card,.sm-card,.hh-card,.nb-list a{border-radius:var(--r-card)!important;border-color:var(--c-line)!important}
a.card,.sm-card{padding:14px 16px!important}
a.card b,.sm-card b{font-size:15.5px!important;line-height:1.4}a.card span,.sm-card span{font-size:13px!important;line-height:1.5}
a.card:hover,.sm-card:hover,.hh-card:hover{border-color:var(--c-main)!important}
.cta{border-radius:var(--r-card)!important}
@media (max-width:640px){a.card,.sm-card{padding:12px 14px!important}}
.crumb a{display:inline-block;padding:8px 4px;margin:-8px -4px}
.fnav a{padding-top:7px!important;padding-bottom:7px!important}
.nav{position:sticky;top:0;z-index:100;display:flex!important;justify-content:center;gap:4px!important;flex-wrap:nowrap!important;overflow-x:auto;scrollbar-width:none}
.nav::-webkit-scrollbar{display:none}
.nav .nav-item{flex:0 0 auto;padding:11px 15px!important;font-size:15px!important}
@media (max-width:640px){.nav{justify-content:space-between!important;gap:0!important;padding:2px 4px!important}.nav .nav-item{padding:11px 3.5px!important;font-size:13px!important}}
.mnav{display:none}
@media (max-width:640px){.nav{overflow:visible!important;padding:0!important}.nav>.nav-item{display:none!important}.mnav{display:flex;position:relative;width:100%}.mn-g{flex:1;display:flex;flex-direction:column;align-items:center;gap:1px;padding:7px 2px 6px;border:0;background:none;font:inherit;font-size:12.5px;font-weight:600;color:inherit;text-decoration:none!important;cursor:pointer;min-height:48px;box-sizing:border-box}.mn-g i{font-style:normal;font-size:17px;line-height:1.1}.mn-g.on{color:var(--c-main);font-weight:800;box-shadow:inset 0 -3px 0 var(--c-main)}.mn-g[aria-expanded=true]{background:var(--c-soft)}.mn-p{position:absolute;left:0;right:0;top:100%;z-index:120;display:flex;flex-wrap:wrap;gap:8px;padding:12px;background:#fff;border-bottom:1px solid var(--c-line);box-shadow:0 8px 18px rgba(0,0,0,.12)}.mn-p[hidden]{display:none}.mn-p a{padding:10px 14px;border-radius:var(--r-pill);border:1px solid var(--c-line-soft);background:var(--c-soft);color:var(--c-navy)!important;font-size:14.5px;font-weight:700;text-decoration:none!important}}
@media print{.mnav{display:none!important}}
.subnav{background:#fff;border-bottom:1px solid #e5e5e5}
.subnav-in{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;padding:10px 12px;max-width:var(--w-read);margin:0 auto}
.sn-chip{flex:0 0 auto;padding:6px 11px;border-radius:16px;border:1px solid var(--c-line-soft);background:var(--c-soft);color:#33506e!important;font-size:13px;text-decoration:none!important;white-space:nowrap}
.sn-chip:hover{background:#e6f0ff}
@media (min-width:641px){.subnav-in{display:grid;grid-template-columns:repeat(5,1fr);gap:6px 8px}.sn-chip{text-align:center}}
@media (max-width:640px){.subnav-in{gap:5px;padding:8px 8px}.sn-chip{padding:5px 9px;font-size:12.5px}}
.sn-chip.on{background:var(--c-main);border-color:var(--c-main);color:#fff!important;font-weight:700}
@media print{.nav,.subnav,.playinfo{display:none!important}}
.site-more{max-width:var(--w-read);margin:34px auto 8px;padding:0 16px}
.site-more h2{font-size:16px;margin:0 0 10px;color:#334}
.sm-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.sm-card{display:block;background:#fff;border:1px solid var(--c-line);border-radius:12px;padding:12px 12px;text-decoration:none!important;color:#222!important}
.sm-card:hover{border-color:var(--c-main);background:var(--c-soft)}
.sm-card b{display:block;font-size:14px}
.sm-card span{display:block;font-size:12px;color:var(--c-muted);margin-top:2px;line-height:1.4}
.fnav{display:grid;grid-template-columns:repeat(4,1fr);gap:18px 14px;max-width:var(--w-read);margin:0 auto 16px;padding:0 16px;text-align:left}
.fnav h3{font-size:13px;color:#334;margin:0 0 8px}
.fnav a{display:block;font-size:13px;color:#666;text-decoration:none;padding:4px 0}
.fnav a:hover{color:var(--c-main)}
.vsb{max-width:var(--w-col);margin:6px auto 22px;text-align:left}
.vsb-h{font-weight:800;font-size:17px;color:var(--c-navy);margin-bottom:10px;display:flex;align-items:center;justify-content:center;gap:6px 8px;flex-wrap:wrap;text-align:center}.vsb-h span{font-weight:500;font-size:13px;color:var(--c-muted)}
.vsb-row{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.vsb-c{position:relative;display:flex;flex-direction:column;align-items:center;gap:3px;padding:18px 8px 14px;background:var(--g,var(--c-link));color:#fff;border-radius:16px;text-decoration:none;text-align:center;box-shadow:0 6px 16px rgba(0,0,0,.16);transition:transform .15s}
.vsb-c:hover{transform:translateY(-3px)}
.vsb-c i{font-style:normal;font-size:30px;line-height:1.1}.vsb-c b{font-size:16px}.vsb-c span{font-size:12px;opacity:.92;line-height:1.4}
.vsb-c em{position:absolute;top:-9px;right:10px;font-style:normal;background:#ffd43b;color:#5b4a00;font-size:11px;font-weight:800;padding:2px 9px;border-radius:10px;box-shadow:0 2px 6px rgba(0,0,0,.2)}
@media(max-width:560px){.vsb-row{gap:7px}.vsb-c{padding:14px 4px 11px}.vsb-c b{font-size:13.5px}.vsb-c span{font-size:11.5px}.vsb-c i{font-size:26px}.vsb-h{font-size:15px}}
.wrap{max-width:var(--w-read)!important}
@media (max-width:640px){.playinfo{max-width:calc(100% - 20px)!important;box-sizing:border-box!important}}
.newband{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;max-width:var(--w-col);margin:0 auto 18px}
.newband.wide{max-width:none;margin:14px 0}
.nb-c{position:relative;display:flex;align-items:center;gap:12px;padding:16px 16px 14px;border-radius:16px;text-decoration:none!important;color:#fff!important;background:linear-gradient(135deg,var(--c-navy),#0a6bd6);border:2px solid #ffd43b;animation:nbglow 2.2s ease-in-out infinite}
.nb-c.g{background:linear-gradient(135deg,#17653a,var(--c-free))}
.nb-c.o{background:linear-gradient(135deg,#a8530a,#d98a1c)}
.nb-c i{font-style:normal;font-size:34px;line-height:1;flex:none}
.nb-c b{display:block;font-size:16.5px;line-height:1.35}.nb-c span{display:block;font-size:12.5px;line-height:1.5;opacity:.95;margin-top:2px}
.nb-c em{position:absolute;top:-10px;left:12px;font-style:normal;font-weight:800;font-size:11.5px;letter-spacing:.5px;background:#ff3b30;color:#fff;padding:2px 9px;border-radius:10px;box-shadow:0 2px 6px rgba(0,0,0,.25)}
@keyframes nbglow{0%,100%{box-shadow:0 0 0 0 rgba(255,212,59,.0),0 4px 12px rgba(0,0,0,.12)}50%{box-shadow:0 0 0 4px rgba(255,212,59,.55),0 4px 16px rgba(0,0,0,.18)}}
@media (prefers-reduced-motion:reduce){.nb-c{animation:none}}
.teach-line{max-width:var(--w-col);margin:22px auto 0;padding:12px 14px;background:var(--c-soft);border:1px solid var(--c-line-soft);border-radius:14px;font-size:14px;line-height:1.7;color:#33506e;box-sizing:border-box}.teach-line a{font-weight:700}
@media (max-width:640px){.teach-line{margin:18px 10px 0}}
@media print{.teach-line{display:none}}
.nb-more{max-width:var(--w-col);margin:-6px auto 18px}.newband.wide+.nb-more{max-width:none;margin:-4px 0 14px}
.nb-more summary{cursor:pointer;font-size:14px;font-weight:700;color:var(--c-link);padding:6px 2px}
.nb-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:8px;margin-top:6px}
.nb-list a{display:flex;gap:10px;align-items:center;padding:10px 12px;border:1px solid var(--c-line-soft);border-radius:14px;background:var(--c-soft);text-decoration:none!important;color:var(--c-navy)!important}
.nb-list i{font-style:normal;font-size:22px;flex:none}.nb-list b{display:block;font-size:14.5px}.nb-list small{display:block;font-size:12.5px;color:var(--c-muted)}
@media (max-width:1279px){body:has(.pg-pill) .peek{display:none}}
body:has(#premium-badge) .peek{display:none}
.home-hub{max-width:var(--w-col);margin:0 auto 22px}
.gh-hero{display:flex;align-items:center;gap:16px;background:linear-gradient(135deg,#fff4ec,#ffe3e3);border:2px solid #f3b7a8;border-radius:20px;padding:14px 16px;margin:4px 0 16px;text-decoration:none!important;color:#5a1d14!important;box-shadow:0 6px 18px rgba(179,32,42,.12)}
.gh-hero img{width:92px;height:auto;border-radius:12px;flex:none;box-shadow:0 3px 10px rgba(0,0,0,.15)}
.gh-tx{display:flex;flex-direction:column;gap:3px;min-width:0}.gh-tx em{font-style:normal;font-size:12.5px;font-weight:800;color:#b3202a}.gh-tx b{font-size:20px;color:#7a1f16}.gh-tx>span{font-size:13.5px;color:#6b3a33;line-height:1.5;word-break:keep-all}
.gh-btn{font-style:normal;align-self:flex-start;margin-top:4px;background:#b3202a;color:#fff;font-weight:700;font-size:14px;padding:8px 14px;border-radius:20px}
@media(max-width:560px){.gh-hero{gap:12px;padding:12px}.gh-hero img{width:78px}.gh-tx b{font-size:17px}.gh-tx>span{font-size:12.5px}.gh-btn{font-size:13px;padding:7px 12px}}
.home-hub h2{font-size:18px;margin:6px 0 10px;text-align:center}
.hh-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.hh-card{display:block;background:#fff;border:1px solid var(--c-line);border-radius:14px;padding:14px 8px;text-align:center;text-decoration:none!important;color:#222!important}
.hh-card:hover{border-color:var(--c-main);background:var(--c-soft)}
.hh-card i{display:block;font-style:normal;font-size:26px;margin-bottom:4px}
.hh-card b{display:block;font-size:14px}
.hh-card span{display:block;font-size:11.5px;color:var(--c-muted);margin-top:2px}
.support-band{background:linear-gradient(135deg,var(--c-main),var(--c-main-d));color:#fff;margin:40px 0 0;padding:44px 20px;text-align:center}.support-band h2{color:#fff;font-size:22px;margin:0 0 10px}.support-band p{margin:0 0 20px;font-size:15px;line-height:1.8;opacity:.95}.sb-btn{display:inline-block;background:#fff;color:#0059d6!important;font-weight:700;font-size:16px;padding:13px 30px;border-radius:30px;text-decoration:none!important;box-shadow:0 4px 14px rgba(0,0,0,.18)}.sb-btn:hover{transform:translateY(-1px)}
.explore{max-width:820px;margin:28px auto 0;padding:18px 16px;background:#fff;border:1px solid var(--c-line);border-radius:16px}
.explore h2{font-size:18px;margin:0 0 6px}.ex-g{margin:14px 0 0}.ex-g h3{font-size:15px;margin:0 0 6px;display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.ex-more{font-size:13px;font-weight:500;color:var(--c-main);display:inline-block;padding:9px 4px;margin:-9px -4px}.ex-l{display:flex;flex-wrap:wrap;gap:8px 8px}
.ex-l a{background:var(--c-soft);border:1px solid var(--c-line-soft);border-radius:18px;padding:8px 13px;font-size:13.5px;line-height:1.3;color:#33506e;text-decoration:none}
.ex-l a:hover{background:#e6f0ff}
.puzzle-zone{background:#eaf3ff;border:2px solid #bcd6f7;border-radius:22px;padding:16px 14px 18px;margin:26px auto;max-width:860px}
.pz-label{display:inline-block;background:var(--c-main);color:#fff;font-weight:700;font-size:13px;padding:5px 12px;border-radius:14px;margin-bottom:8px}
.pg-side{display:none}
.pg-pill{display:none}
@media (min-width:1280px){
.pg-side{display:block;position:fixed;left:max(14px,calc(50% - 410px - 196px));top:150px;width:170px;z-index:80;background:linear-gradient(160deg,#fff7ed,#ffedd5);border:1px solid #fdba74;border-radius:16px;padding:12px 10px 12px;text-align:center;box-shadow:0 6px 18px rgba(154,52,18,.15)}
.pg-side a{display:block;text-decoration:none;color:#7c2d12}
.pg-side img{width:84px;height:auto;image-rendering:pixelated;display:block;margin:0 auto 6px}
.pg-side b{display:block;font-size:14px;line-height:1.4}
.pg-side span{display:block;font-size:11.5px;color:#9a3412;margin:4px 0 8px;line-height:1.4}
.pg-side i{display:block;font-style:normal;font-weight:700;font-size:12.5px;background:#c2410c;color:#fff;border-radius:14px;padding:6px 0}
.pg-side a.pg-strip{display:block;margin-top:10px;padding:9px 6px;border-radius:12px;background:linear-gradient(135deg,var(--c-link),#2f8fe8);color:#fff;font-weight:800;font-size:13px;line-height:1.3;white-space:nowrap;box-shadow:0 4px 12px rgba(11,92,173,.35)}
.pg-side a.pg-strip small{display:block;font-weight:500;font-size:11px;opacity:.9;margin-top:1px}
.pg-x{position:absolute;right:4px;top:2px;border:0;background:none;font-size:18px;line-height:1;color:#9a3412;cursor:pointer;padding:2px 6px}
}
@media (max-width:1279px){
.pg-pill{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:0;position:fixed;left:8px;bottom:14px;z-index:80;width:48px;height:48px;box-sizing:border-box;background:#fff7ed;border:1px solid #fdba74;border-radius:50%;padding:0;text-decoration:none;color:#7c2d12;font-size:10px;font-weight:800;line-height:1.2;box-shadow:0 3px 10px rgba(0,0,0,.18);transform:translateY(130px);opacity:0;transition:transform .45s ease,opacity .45s ease}
.pg-pill.on{transform:none;opacity:.94}
.pg-pill.pg-p2{background:var(--c-link);border-color:var(--c-link);color:#fff}
.pg-pill img{width:22px;height:auto;image-rendering:pixelated;display:block}
.pg-pill i{font-style:normal;font-size:17px;line-height:1.15}
.pg-side{display:none!important}
}
.peek{position:fixed;right:0;top:112px;height:78px;pointer-events:none;-webkit-tap-highlight-color:transparent;z-index:90;display:flex;align-items:flex-end;text-decoration:none!important;transform:translateX(0);animation:peek-in 7s ease-in-out infinite}
.peek img{pointer-events:auto;width:62px;height:auto;display:block;margin-right:-8px;filter:drop-shadow(0 2px 4px rgba(0,0,0,.25))}
.peek-b{pointer-events:auto;cursor:pointer;background:#fff;color:#c2410c;border:2px solid #fdba74;border-radius:14px 14px 0 14px;padding:6px 10px;font-size:13px;font-weight:800;margin-bottom:34px;box-shadow:0 3px 10px rgba(0,0,0,.15);white-space:nowrap;animation:peek-blink 1.6s ease-in-out infinite}
.peek-x{pointer-events:auto;position:absolute;left:-6px;top:-8px;width:20px;height:20px;border-radius:50%;border:0;background:var(--c-muted);color:#fff;font-size:12px;line-height:20px;padding:0;cursor:pointer;opacity:.0}
.peek:hover .peek-x,.peek:focus-within .peek-x{opacity:.85}
@keyframes peek-in{0%,12%{transform:translateX(105%)}22%,78%{transform:translateX(0)}90%,100%{transform:translateX(105%)}}
@keyframes peek-blink{0%,100%{opacity:1}50%{opacity:.35}}
@media (prefers-reduced-motion:reduce){.peek{animation:none}.peek-b{animation:none}}
@media (max-width:640px){.peek{top:auto;bottom:16px}.peek img{width:46px}.peek-b{font-size:12px;padding:5px 8px;margin-bottom:26px}}
.cdb{display:none}.cdb-card{display:none}.grb{display:none}.grb-card{display:none}
@media (max-width:1279px){.cdb.on{display:flex;align-items:center;gap:8px;background:linear-gradient(90deg,#162038,#2b4170);color:#fff;padding:9px 10px 9px 14px;font-size:14px;line-height:1.35}
.cdb a{flex:1;display:flex;align-items:center;flex-wrap:wrap;gap:2px 8px;color:#fff;text-decoration:none;min-width:0}
.cdb b{font-variant-numeric:tabular-nums;font-weight:800;color:#ffe08a;letter-spacing:.02em}
.cdb u{text-decoration:none;font-weight:700;white-space:nowrap;background:#ffffff26;border-radius:12px;padding:2px 9px;font-size:13px}
.cdb-x{border:0;background:none;color:#c9d6ee;font-size:20px;line-height:1;padding:4px 6px;cursor:pointer;flex:none}}
@media (min-width:1280px){.cdb-side{position:fixed;right:max(14px,calc(50% - 410px - 196px));top:248px;width:170px;z-index:80;display:flex;flex-direction:column;gap:12px}
.cdb-card.on{display:block;position:relative;background:radial-gradient(circle at 50% 20%,#2b4170,#162038);border-radius:16px;padding:14px 10px 12px;text-align:center;box-shadow:0 6px 18px rgba(22,32,56,.35)}
.cdb-card a{display:block;color:#fff;text-decoration:none}
.cdb-card span{display:block;font-size:12.5px;color:#c9d6ee;letter-spacing:.04em}
.cdb-card b{display:block;font-size:19px;font-weight:800;color:#fff;font-variant-numeric:tabular-nums;margin:4px 0 2px}
.cdb-card small{display:block;font-size:11.5px;color:#9fb0d2;margin-bottom:9px}
.cdb-card i{display:block;font-style:normal;font-weight:700;font-size:12.5px;background:#ffe08a;color:#162038;border-radius:14px;padding:6px 0}
.cdb-card .cdb-x{position:absolute;right:4px;top:2px;border:0;background:none;font-size:18px;line-height:1;color:#9fb0d2;cursor:pointer;padding:2px 6px}}
@media (max-width:1279px){.grb.on{display:flex;align-items:center;gap:8px;background:linear-gradient(90deg,#fff4e0,#ffe6c7);color:#6b2a12;padding:8px 10px 8px 14px;font-size:14px;line-height:1.35;border-bottom:1px solid #f2c99b}
.grb a{flex:1;display:flex;align-items:center;flex-wrap:wrap;gap:2px 8px;color:#6b2a12;text-decoration:none;min-width:0}.grb a b{font-weight:800;color:#a3261b}
.grb u{text-decoration:none;font-weight:700;white-space:nowrap;background:#b3202a;color:#fff;border-radius:12px;padding:2px 9px;font-size:13px}
.grb .cdb-x{color:#a07a5a}}
@media (min-width:1280px){.grb-card.on{display:block;position:relative;background:linear-gradient(160deg,#fff8ea,#ffe4b5);border:1px solid #f0c674;border-radius:16px;padding:12px 10px 12px;text-align:center;box-shadow:0 6px 18px rgba(160,90,20,.22)}
.grb-card a{display:block;color:#6b2a12;text-decoration:none}
.grb-card img{display:block;width:64px;height:auto;margin:2px auto 6px;border-radius:9px;box-shadow:0 2px 6px rgba(0,0,0,.15)}
.grb-card span{display:block;font-size:12px;color:#a3261b;font-weight:700}
.grb-card b{display:block;font-size:17px;font-weight:800;color:#7a1f16;margin:2px 0}
.grb-card small{display:block;font-size:11.5px;color:#8a5a40;margin-bottom:9px;line-height:1.45}
.grb-card i{display:block;font-style:normal;font-weight:700;font-size:12.5px;background:#b3202a;color:#fff;border-radius:14px;padding:6px 0}
.grb-card .cdb-x{position:absolute;right:4px;top:2px;border:0;background:none;font-size:18px;line-height:1;color:#b08a6a;cursor:pointer;padding:2px 6px}}
.cdb.ny{background:linear-gradient(90deg,#7a1f16,#b3202a)}.cdb.ny a{font-weight:700}
@media (min-width:1280px){.cdb-card.ny{background:radial-gradient(circle at 50% 20%,#c2410c,#7a1f16)}.cdb-card.ny b{font-size:16px;line-height:1.35}.cdb-card.ny small{color:#ffe7c2;font-size:12px;line-height:1.5}}
@media print{.cdb,.cdb-card,.grb,.grb-card{display:none!important}}
@media (max-width:640px){.sm-grid,.hh-grid{grid-template-columns:repeat(2,1fr)}.fnav{grid-template-columns:repeat(2,1fr)}}
"""


def active_key(path):
    for pre, key in ACTIVE_RULES:
        if path.startswith(pre):
            return key
    return None


# 모바일 메뉴(640px 이하): 쓰는 목적에 따라 5묶음. 묶음을 누르면 아래에 그 묶음 메뉴가 펼쳐진다(2026-12-23).
MNAV = [
    ("🏠", "홈", ["home"], [("홈", "/")]),
    ("📖", "말씀", ["today", "reading", "guide", "cards"], [("오늘의 말씀", "/today/"), ("말씀 뽑기", "/verse/"), ("통독", "/reading/"), ("말씀카드", "/cards/")]),
    ("📚", "성경공부", ["dict", "map"], [("성경사전", "/dictionary/"), ("성경지도", "/dictionary/map/"), ("성경공부 가이드", "/guide/")]),
    ("🧩", "퍼즐·퀴즈", ["puzzle", "quiz"], [("성경 퍼즐", "/list.html"), ("성경퀴즈", "/quiz/")]),
    ("🍎", "교사", ["teacher"], [("교사허브", "/teachers/"), ("활동지 만들기", "/worksheet/"), ("교회 절기팩", "/church-pack/")]),
]


def mnav_html(key):
    out = []
    for i, (ic, t, keys, links) in enumerate(MNAV):
        on = " on" if key in keys else ""
        if len(links) == 1:
            out.append(f'<a class="mn-g{on}" href="{links[0][1]}"><i>{ic}</i>{t}</a>')
        else:
            out.append(f'<button class="mn-g{on}" type="button" aria-expanded="false" aria-controls="mnP{i}" data-mn="{i}"><i>{ic}</i>{t}</button>')
    panels = "".join(
        f'<div class="mn-p" id="mnP{i}" hidden>' + "".join(f'<a href="{h}" data-ga="mnav_click" data-ga-label="{lt}">{lt}</a>' for lt, h in links) + '</div>'
        for i, (ic, t, keys, links) in enumerate(MNAV) if len(links) > 1)
    js = ('<script>(function(){var m=document.currentScript.parentNode,bs=m.querySelectorAll("button.mn-g");'
          'function close(){[].forEach.call(bs,function(b){b.setAttribute("aria-expanded","false");var p=document.getElementById(b.getAttribute("aria-controls"));if(p)p.hidden=true;});}'
          '[].forEach.call(bs,function(b){b.addEventListener("click",function(e){e.stopPropagation();var o=b.getAttribute("aria-expanded")==="true";close();if(!o){b.setAttribute("aria-expanded","true");document.getElementById(b.getAttribute("aria-controls")).hidden=false;}});});'
          'document.addEventListener("click",function(e){if(!m.contains(e.target))close();});})();</script>')
    return '<div class="mnav">' + "".join(out) + panels + js + '</div>'


def nav_html(key):
    rows = [f'  <a href="{h}" class="nav-item{" nav-active" if k == key else ""}">{t}</a>' for k, t, h in NAV_ITEMS]
    return '<nav class="nav">\n' + "\n".join(rows) + "\n" + mnav_html(key) + "\n</nav>"


def subnav_html(path, s):
    on = None
    if path == "dictionary/map/index.html" or path.startswith("dictionary/map/"):
        on = "map"
    elif path == "dictionary/index.html":
        on = "all"
    elif path.startswith("dictionary/verses/"):
        on = "verses"
    elif path.startswith("dictionary/timeline/"):
        on = "timeline"
    elif path.startswith("dictionary/genealogy/"):
        on = "genealogy"
    else:
        m = re.match(r"dictionary/(places|people|events|terms|books)/index\.html$", path)
        if m:
            on = m.group(1)
        else:
            b = re.search(r'<span class="badge">([^<]+)</span>', s)
            if b and b.group(1) in TYPE2CAT:
                on = TYPE2CAT[b.group(1)][1]
    chips = [("all", "전체", "/dictionary/")] + [(c[1], f"{c[3]} {c[2]}", f"/dictionary/{c[1]}/") for c in CATS] + [("timeline", "⏳ 연대표", "/dictionary/timeline/"), ("genealogy", "👪 가계도", "/dictionary/genealogy/"), ("verses", "📖 구절로 찾기", "/dictionary/verses/"), ("map", "🗺️ 성경 지도", "/dictionary/map/")]
    a = "".join(f'<a class="sn-chip{" on" if k == on else ""}" href="{h}">{t}</a>' for k, t, h in chips)
    return f'<!--SUBNAV--><div class="subnav"><div class="subnav-in">{a}</div></div><!--/SUBNAV-->'


def footer_html():
    cols = "".join(
        f'<div><h3>{h}</h3>' + "".join(f'<a href="{u}">{t}</a>' for t, u in links) + "</div>" for h, links in FOOT_COLS)
    return f'<!--FL--><nav class="fnav" aria-label="사이트 전체 메뉴">{cols}</nav>{ALIGN_JS}<!--/FL-->'


ALIGN_JS = ('<script>(function(){var m=document.querySelector("main")||document.querySelector(".container,.section");if(!m)return;'
            'function a(){var c=getComputedStyle(m),w=m.getBoundingClientRect().width-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight),on=w>280&&innerWidth>640,cap=m.classList.contains("vwrap")?780:99999;'
            'document.querySelectorAll(".site-more,.fnav,.playinfo").forEach(function(e){var pi=e.classList.contains("playinfo");'
            'if(on){e.style.boxSizing="border-box";e.style.maxWidth=Math.min(w,cap)+"px";if(!pi)e.style.padding="0"}'
            'else{e.style.maxWidth="";e.style.boxSizing="";if(!pi)e.style.padding=""}})}'
            'a();addEventListener("resize",a)})();</script>')


XMAS_CARDS = [  # 아이콘, 제목, 설명, href
    ("🎁", "성탄 말씀 뽑기", "나에게 주시는 성탄 말씀 한 구절", "/verse/christmas/"),
    ("🖼️", "성탄 말씀카드", "사진·글꼴을 골라 무료로 만들어요", "/cards/christmas/"),
    ("🎤", "성탄 인터뷰", "성탄 인물들의 이야기를 들어요", "/christmas/interview.html"),
    ("📖", "성탄 진행 가이드", "교회학교 성탄 행사 준비", "/christmas/guide.html"),
    ("🧩", "성탄 퍼즐", "성탄 말씀 가로세로 퍼즐", "/christmas/puzzles.html"),
    ("🌿", "1분 쉼 묵상", "말씀 한 구절과 호흡으로 쉬기", "/quiet/"),
    ("🕯️", "10분 모임 키트", "소그룹·기도모임 10분 순서", "/meeting/"),
]


def xmas_html(path):
    """성탄 페이지끼리 서로 이어 주는 블록: 말씀 뽑기·말씀카드·인터뷰·가이드·퍼즐로 연결(자기 자신은 제외)."""
    me = "/" + path.replace("index.html", "")
    cards = [c for c in XMAS_CARDS if c[3] != me][:6]
    g = "".join(f'<a class="sm-card" href="{h}" data-ga="xmas_more_click" data-ga-label="{t}"><b>{ic} {t}</b><span>{d}</span></a>' for ic, t, d, h in cards)
    return f'<!--XMAS--><section class="site-more"><h2>성탄 자료 더 보기</h2><div class="sm-grid">{g}</div></section><!--/XMAS-->'


READING_PATHS = ("today/", "quiz/", "verse/index.html", "cards/index.html", "dictionary/index.html", "dictionary/books/", "dictionary/book-", "reading/")


def teach_html(path):
    """퍼즐 → 교사 자료 한 줄(2026-12-23). 퍼즐 글 이름이 성경 책으로 시작하면 그 책 활동지로 바로 연결."""
    import urllib.parse as _up
    from verse_lib import KO_BOOKS
    book = ""
    if path.startswith("posts/"):
        b0 = _up.unquote(path[6:]).split("-")[0]
        book = b0 if b0 in KO_BOOKS else ""
    ws = "/worksheet/" + ("?" + _up.urlencode({"b": book, "c": 1}) if book else "")
    label = f"{book} 활동지 만들기" if book else "성경 활동지 만들기"
    return ('<!--TEACH--><p class="teach-line">🍎 주일학교·소그룹에서 쓰신다면 '
            f'<a href="{ws}" data-ga="puzzle_to_worksheet">{label}</a>(빈칸 채우기·단어 찾기, 정답지 포함) · '
            '<a href="/teachers/" data-ga="puzzle_to_teachers">교사 허브</a> · '
            '<a href="/teachers/coloring/" data-ga="puzzle_to_coloring">성경 색칠북</a></p><!--/TEACH-->')


def reading_html(path):
    """2027 성경 통독 안내 띠(오늘의 말씀·퀴즈·사전 책 소개 등에서 통독으로 이어 준다)."""
    if path.startswith("reading/"):
        return ""
    return ('<!--READING--><section class="site-more"><a href="/reading/" data-ga="reading_promo_click" data-ga-label="' + path + '" '
            'style="display:flex;gap:14px;align-items:center;background:linear-gradient(135deg,#0b3d73,#0073e6);color:#fff!important;border-radius:16px;padding:16px 18px;text-decoration:none!important">'
            '<span style="font-size:34px">📖</span><span style="flex:1"><b style="display:block;font-size:17px">2027 성경 통독, 같이 시작해요</b>'
            '<span style="font-size:13.5px;opacity:.92;line-height:1.5">읽은 장 체크 · 날짜별 통독표 인쇄 · 교회 새해 통독 꾸러미 (무료)</span></span>'
            '<span style="font-size:20px">→</span></a></section><!--/READING-->')


def more_html(key, path=""):
    if key == "home":  # 홈은 위 허브와 겹치므로 전폭 후원 띠 한 장만
        return ('<!--MORE--><section class="support-band"><div class="sb-in"><h2>🙏 이 사역을 함께해 주세요</h2>'
                '<p>십자가로세로는 개인 사역으로 무료 운영됩니다.<br>작은 응원이 새 퍼즐과 자료가 됩니다.</p>'
                '<a class="sb-btn" href="/support.html" data-ga="more_click" data-ga-label="support_band">후원하고 함께하기</a></div></section><!--/MORE-->')
    cards = [m for m in MORE if m[0] != key][:3]
    if key != "support" and not path.startswith(("support", "supporters", "sponsor")):
        cards.append(SUPPORT)
    else:
        cards = [m for m in MORE if m[0] != key][:4]
    g = "".join(f'<a class="sm-card" href="{h}" data-ga="more_click" data-ga-label="{k}"><b>{i} {t}</b><span>{d}</span></a>' for k, i, t, d, h in cards)
    return f'<!--MORE--><section class="site-more"><h2>계속 둘러보기</h2><div class="sm-grid">{g}</div></section><!--/MORE-->'


def season_html():
    import build_verse as bv
    return bv.season_banner()


NEW_HOME = [("g", "🐑", "양띠 새해 인사 이미지 5종", "카톡·DM으로 보내기 좋은 세로 이미지 · 저장 무료", "/greetings/new-year/images.html"), ("o", "🎆", "송구영신·신년 예배 순서와 대본", "순서 예시 · 성경 낭독 · 고백문 · 짧은 스킷", "/newyear/"), ("", "📖", "2027 성경 통독 시작", "읽은 장 체크 · 오늘 분량 · 통독표 인쇄", "/reading/check/"), ("o", "⛪", "교회 새해 통독 꾸러미", "진도 벽보 · 성도 참여표 · 광고 문구", "/reading/church/"), ("g", "🖨️", "교회 행사 전단지 만들기", "성탄·송구영신·신년 특새·겨울성경학교 · 글자만 바꿔 인쇄", "/flyer/"), ("", "📱", "교회 초대 QR 페이지", "전도 물티슈·초대 카드에 붙이고, 인쇄한 뒤에도 내용 고치기", "/c/")]
NEW_TEACH = [("o", "🎨", "성경 핵심 사건 색칠북 32장", "천지창조~바울의 회심 · 노아의 홍수 1장 무료 · A4", "/teachers/coloring/"), ("o", "🐑", "어린양 칭찬 스티커 12종", "칭찬판·2027 출석판 · A4 스티커 용지 무료 인쇄", "/teachers/stickers/"), ("", "🖨️", "2027 통독표 인쇄", "날짜별 읽을 범위 A4 4장 · 교회 이름 넣기", "/reading/2027/"), ("g", "🗓️", "말씀·통독 달력", "월별 A4 인쇄 · 우리 교회 사진으로 꾸미기", "/reading/calendar/"), ("o", "⛪", "새해 통독 꾸러미", "진도 벽보 · 성도 참여표 · 광고 문구", "/reading/church/"), ("", "🧩", "성경 활동지 만들기", "빈칸 채우기·단어 찾기 · 정답지 포함 A4", "/worksheet/"), ("o", "🖨️", "교회 행사 전단지", "성탄·송구영신·신년 특새·겨울성경학교 · 글자만 바꿔 인쇄", "/flyer/"), ("g", "📱", "교회 초대 QR 페이지", "인쇄한 뒤에도 고칠 수 있는 QR · 예배 시간·지도·전화", "/c/"), ("", "🎆", "송구영신·신년 예배 대본", "순서 예시 · 낭독 · 고백문 · 스킷", "/newyear/"), ("g", "🎫", "성탄~설 교회 절기팩", "5,900원 · 겨울 절기 인쇄물에 우리 교회 이름과 로고", "/church-pack/")]


NEW_MAX = 3


# NEW 카드의 무료·유료 표시(주소 기준). 없으면 표시 안 함.
NEW_TAG = {"/teachers/coloring/": ("paid", "3,900원 · 1장 무료"), "/church-pack/": ("paid", "5,900원"),
           "/teachers/stickers/": ("free", "무료"), "/reading/2027/": ("free", "무료"), "/reading/calendar/": ("free", "무료"),
           "/reading/church/": ("free", "무료"), "/worksheet/": ("free", "무료"), "/flyer/": ("free", "무료"), "/c/": ("free", "무료"),
           "/newyear/": ("free", "무료"), "/greetings/new-year/images.html": ("free", "무료"), "/reading/check/": ("free", "무료")}


def _tag(h):
    t = NEW_TAG.get(h)
    return f'<em class="tag tag-{t[0]}">{t[1]}</em>' if t else ""


def newband_html(kind):
    items = NEW_TEACH if kind == "teach" else NEW_HOME
    # NEW 표시는 앞의 3개만(2026-12-23 만두 결정). 나머지는 '더 보기'로 접어 둔다. 순서 = 중요한 순.
    g = "".join(f'<a class="nb-c {c}" href="{h}" data-ga="newband_click" data-ga-label="{kind}:{t}"><em>NEW</em><i>{ic}</i><span style="flex:1"><b>{t}</b><span>{d}</span>{_tag(h)}</span></a>' for c, ic, t, d, h in items[:NEW_MAX])
    rest = items[NEW_MAX:]
    more = ('<details class="nb-more"><summary>새로 나온 자료 더 보기 (' + str(len(rest)) + ')</summary><div class="nb-list">'
            + "".join(f'<a href="{h}" data-ga="newband_click" data-ga-label="{kind}:{t}"><i>{ic}</i><span><b>{t} {_tag(h)}</b><small>{d}</small></span></a>' for c, ic, t, d, h in rest)
            + '</div></details>') if rest else ''
    return f'<!--NEWBAND--><div class="newband{" wide" if kind == "teach" else ""}">{g}</div>{more}<!--/NEWBAND-->'



# 홈 맨 위 인사말 카드: 12/1 ~ 1/15(한국 시간)만 보이고 그 밖에는 스크립트가 지운다. 해가 바뀌면 문구의 연도·띠만 바꿔 재사용.
GREET_HERO_WIN = (1201, 115)


def greet_hero_html():
    f, t = GREET_HERO_WIN
    return ('<a class="gh-hero" id="ghHero" href="/greetings/new-year/" data-ga="home_greet_hero" data-f="%d" data-t="%d">'
            '<img src="/images/greetings/2027-sheep_t.jpg" alt="2027 양띠 새해 인사 이미지" width="540" height="675" loading="eager">'
            '<span class="gh-tx"><em>미리미리 준비하세요</em><b>2027 새해 인사말 모음</b>'
            '<span>부모님·직장상사·친구·교회… 받는 사람 고르고 누르면 복사 · 양띠 이미지 무료</span>'
            '<i class="gh-btn">문구 고르러 가기 →</i></span></a>'
            "<script>(function(){var e=document.getElementById('ghHero');if(!e)return;var K=new Date(Date.now()+((new Date().getTimezoneOffset()+540)*60000)),md=(K.getMonth()+1)*100+K.getDate(),f=+e.dataset.f,t=+e.dataset.t;"
            "if(!(f<=t?(md>=f&&md<=t):(md>=f||md<=t)))e.parentNode.removeChild(e);})();</script>") % (f, t)

def hub_html():
    cards = [("🧩", "퍼즐 풀기", "가로세로 낱말 퍼즐", "/list.html"), ("📖", "성경사전", "인물·지명·사건·66권 요약", "/dictionary/"),
             ("🎯", "성경 퀴즈", "OX 퀴즈·인물 퀴즈", "/quiz/"), ("🗺️", "성경 지도", "지명이 지금은 어디에?", "/dictionary/map/"),
             ("📅", "오늘의 말씀", "매일 새로운 구절", "/today/"), ("🎴", "말씀 뽑기", "내게 주시는 말씀", "/verse/"),
             ("🖼️", "말씀카드", "샘플과 직접 만들기", "/cards/"), ("🧑‍🏫", "교사 허브", "주일학교 자료 모음", "/teachers/"),
             ("📍", "성경 지명", "오늘의 위치와 사진", "/dictionary/places/"), ("👤", "성경 인물", "삶과 핵심 구절", "/dictionary/people/"),
             ("📜", "성경 사건", "흐름으로 이해", "/dictionary/events/"), ("📚", "66권 요약", "책별 핵심 요약", "/dictionary/books/"),
             ("⏳", "성경 연대표", "시대별 흐름", "/dictionary/timeline/"), ("🔎", "구절로 찾기", "구절에 얽힌 인물·사건", "/dictionary/verses/"),
             ("📘", "성경공부 가이드", "읽는 법·교사 자료", "/guide/"), ("🌿", "1분 쉼", "말씀과 호흡으로 쉬기", "/quiet/"),
             ("🕯️", "10분 모임 키트", "기도모임·소그룹 순서", "/meeting/"), ("✍️", "성경 필사", "개역한글 A4 필사 용지", "/transcribe/"), ("🧩", "성경 활동지", "빈칸 채우기·단어 찾기", "/worksheet/"), ("🖨️", "행사 전단지", "교회 행사 안내문 인쇄", "/flyer/"), ("🧠", "암송 챌린지", "가리며 외우고 복습까지", "/memorize/"), ("📖", "성경 본문 읽기", "개역한글 장별 읽기", "/bible/"), ("🎄", "성탄 자료", "성극 대본·활동지·말씀", "/christmas/"),
             ("🕊️", "송구영신", "카운트다운·말씀 뽑기", "/verse/new-year/countdown/"), ("💌", "인사말 모음", "새해·연말 문구 복사", "/greetings/"),
             ("🏡", "온쉼 기도 마을", "잠시 쉬어가는 3D 마을", "https://onsuim.vercel.app/?utm_source=crossero&utm_medium=home_hub&utm_campaign=hub_card")]
    g = "".join(f'<a class="hh-card" href="{h}" data-ga="home_hub_click" data-ga-label="{t}"><i>{ic}</i><b>{t}</b><span>{d}</span></a>' for ic, t, d, h in cards)
    return f'<!--HUB--><section class="home-hub">{greet_hero_html()}{newband_html('home')}{season_html()}<h2>무엇을 찾으세요?</h2><div class="hh-grid">{g}</div></section><!--/HUB-->'


def explore_html():
    from build_dictionary import BY_SLUG
    from build_routes import ROUTES
    from timeline_data import ERAS
    groups = [
        ("📍 성경 지명", "/dictionary/places/", ["jerusalem", "bethlehem", "nazareth", "jordan-river", "sea-of-galilee", "capernaum", "jericho", "mount-sinai", "babylon", "rome", "ephesus", "damascus", "corinth", "patmos"]),
        ("👤 성경 인물", "/dictionary/people/", ["abraham", "moses", "david", "paul", "jesus", "peter", "elijah", "daniel", "esther", "ruth", "mary", "john-apostle", "isaiah", "joseph"]),
        ("📜 성경 사건", "/dictionary/events/", ["creation", "the-flood", "red-sea-crossing", "ten-commandments", "david-and-goliath", "birth-of-jesus", "crucifixion", "resurrection", "pentecost", "babylonian-exile", "feeding-the-five-thousand", "last-supper"]),
    ]
    rows = []
    for title, more, slugs in groups:
        links = " ".join(f'<a href="/dictionary/{s}.html">{BY_SLUG[s]["name"]}</a>' for s in slugs if s in BY_SLUG)
        rows.append(f'<div class="ex-g"><h3>{title} <a class="ex-more" href="{more}">전체 보기 →</a></h3><div class="ex-l">{links}</div></div>')
    rows.append('<div class="ex-g"><h3>🎭 성탄 성극 <a class="ex-more" href="/christmas/">대본 전체 보기 →</a></h3><div class="ex-l"><a href="/christmas/">성탄절 성극 대본 19편</a> <a href="/christmas/guide.html">성극 준비 가이드</a> <a href="/christmas/reading-luke2.html">누가복음 2장 낭독극</a> <a href="/verse/christmas/">성탄 말씀 뽑기</a></div></div>')
    rl = " ".join(f'<a href="/dictionary/map/{r["slug"]}.html">{r["short"]}</a>' for r in ROUTES)
    rows.append(f'<div class="ex-g"><h3>🗺️ 성경 지도·경로 <a class="ex-more" href="/dictionary/map/">지도 보기 →</a></h3><div class="ex-l">{rl}</div></div>')
    el = " ".join(f'<a href="/dictionary/timeline/{x["slug"]}.html">{x["name"]}</a>' for x in ERAS)
    rows.append(f'<div class="ex-g"><h3>⏳ 시대별 연대표 <a class="ex-more" href="/dictionary/timeline/">전체 보기 →</a></h3><div class="ex-l">{el} <a href="/dictionary/genealogy/">가계도</a> <a href="/dictionary/verses/">구절로 찾기</a></div></div>')
    return ('<!--EXPLORE--><section class="explore"><h2>성경 콘텐츠 둘러보기</h2>' + "".join(rows) + '</section><!--/EXPLORE-->')


# 다른 서비스 홍보(2026-12-23 만두 결정: 페이지 주제와 맞는 곳에만, 모바일은 떠 있는 버튼 1개만)
# 달려가노라(바울 순례 게임) = 성경사전·지도·성경 본문 / 온쉼(3D 기도실) = 묵상·모임·오늘의 말씀
PILGRIM_PATHS = ("dictionary/", "bible/")
ONSUIM_PATHS = ("quiet/", "meeting/", "today/")


def pilgrim_html(pil=True, ons=True):
    """PC 왼쪽 옆면 카드(1280px 이상) + 모바일 하단 왼쪽 알약 1개(스크롤 후)."""
    base = "https://dallyeoganora.vercel.app/?utm_source=crossero&utm_medium=%s&utm_campaign=%s"
    onu = "https://onsuim.vercel.app/?utm_source=crossero&utm_medium=%s&utm_campaign=%s"
    if not (pil or ons):
        return ""
    side = '<aside class="pg-side" id="pgSide" aria-label="함께 보면 좋은 곳"><button class="pg-x" id="pgX" aria-label="닫기" type="button">×</button>'
    if pil:
        side += (f'<a href="{base % ("side", "pc_left")}" target="_blank" rel="noopener" data-ga="pilgrim_side_click" data-ga-label="pc_left">'
                 '<img src="/images/paul-face.png" alt="" width="84" height="92"><b>바울과 함께<br>순례자의 길</b><span>달려가노라 · 하루 한 걸음 순례 게임</span><i>순례 시작 →</i></a>')
    if ons:
        side += (f'<a class="pg-strip" href="{onu % ("side_strip", "pc_left_strip")}" target="_blank" rel="noopener" data-ga="onsuim_side_click" data-ga-label="pc_left_strip"'
                 + ('' if pil else ' style="margin-top:0"') + '>🕊️ 온라인 기도실 입장 →<small>온쉼 · 3D 기도 마을</small></a>')
    side += '</aside>'
    if pil:
        pill = (f'<a class="pg-pill" id="pgPill" href="{base % ("float", "mobile_pill")}" target="_blank" rel="noopener" data-ga="pilgrim_side_click" data-ga-label="mobile_pill" aria-label="바울과 순례자의 길">'
                '<img src="/images/paul-face.png" alt="" width="22" height="24"><span>순례길</span></a>')
    else:
        pill = (f'<a class="pg-pill pg-p2" id="pgPill" href="{onu % ("float", "mobile_pill2")}" target="_blank" rel="noopener" data-ga="onsuim_side_click" data-ga-label="mobile_pill2" aria-label="온라인 기도실 입장"><i aria-hidden="true">🕊️</i><span>기도실</span></a>')
    js = ('<script>(function(){var s=document.getElementById("pgSide"),p=document.getElementById("pgPill");if(!s||!p)return;'
          'var off=false;try{off=!!sessionStorage.getItem("pgOff")}catch(e){}'
          'function hide(){off=true;try{sessionStorage.setItem("pgOff","1")}catch(e){}s.style.display="none";p.style.display="none"}'
          'document.getElementById("pgX").addEventListener("click",hide);'
          'if(off){hide();return}'
          'var shown=false;function chk(){var h=document.documentElement.scrollHeight-innerHeight;if(!shown&&h>0&&scrollY/h>0.3){shown=true;p.classList.add("on");removeEventListener("scroll",chk)}}'
          'addEventListener("scroll",chk,{passive:true});chk();})();</script>')
    return '<!--PILGRIM-->' + side + pill + js + '<!--/PILGRIM-->'


def playinfo_html():
    return ('<!--PLAYINFO--><section class="playinfo" style="max-width:820px;margin:28px auto 0;padding:18px 18px;background:#fff;border:1px solid #e5e7eb;border-radius:14px;line-height:1.8;font-size:14.5px;color:#374151">'
            '<h2 style="font-size:17px;margin:0 0 8px">성경 가로세로 퍼즐 이용 안내</h2>'
            '<p style="margin:0 0 8px"><b>풀이 방법</b> 빈칸을 누르고 힌트를 읽은 뒤 글자를 입력합니다. 방향키로 칸을 옮기고 Backspace로 고칠 수 있으며, 모바일에서도 같은 방식으로 풉니다.</p>'
            '<p style="margin:0 0 8px"><b>난이도</b> 가볍게(5문항), 보통(12문항), 어렵게(25문항) 중에서 고를 수 있고, 초등 저학년은 가볍게, 청소년·성인은 보통 이상을 권합니다.</p>'
            '<p style="margin:0 0 8px"><b>정답 확인·인쇄</b> 퍼즐 풀이는 무료입니다. 정답은 이용권이 없어도 30초 기다리면 볼 수 있고, 이용권이 있으면 바로 열립니다. 인쇄는 이용권으로 열립니다. 인쇄한 퍼즐은 주보나 주일학교 활동으로 쓸 수 있습니다.</p>'
            '<p style="margin:0"><b>함께 보면 좋은 곳</b> <a href="/list.html">퍼즐 목록</a> · <a href="/dictionary/">성경사전</a> · <a href="/dictionary/map/">성경 지도</a> · <a href="/teachers/">교사 허브</a> · <a href="/faq.html">자주 묻는 질문</a></p></section><!--/PLAYINFO-->')


def peek_html():
    # 위치: 메뉴(서브메뉴) 바닥 기준 오프셋. 페이지마다 본문 시작 높이가 달라 콘텐츠를 덜 가리도록 조정한다.
    return ('<!--PEEK--><a class="peek" id="crsPeek" href="/support.html" data-ga="peek_support_click" aria-label="후원하기">'
            '<span class="peek-b">후원 ❤️</span><img src="/images/mascot-peek.png" alt="" width="62" height="78"></a>'
            '<script>(function(){var e=document.getElementById("crsPeek");if(!e)return;'
            'try{if(sessionStorage.getItem("peekOff")){e.style.display="none";return}}catch(x){}'
            'function pos(){if(window.matchMedia&&matchMedia("(max-width:640px)").matches){e.style.top="";return}var sn=document.querySelector(".subnav"),nv=document.querySelector(".nav"),el=sn||nv;if(!el)return;'
            'var b=el.getBoundingClientRect().bottom,p=location.pathname,o=sn?22:(/^\\/(list|puzzle)/.test(p)?6:66);'
            'e.style.top=Math.max(48,b+o)+"px"}'
            'pos();window.addEventListener("resize",pos);window.addEventListener("load",pos)})();</script><!--/PEEK-->')


# 송구영신 카운트다운 홍보(2027-01-01 0시 KST 전까지만). 그 뒤에는 JS가 숨기고, 다음 해에 날짜만 바꿔 다시 쓴다.
CDB_END_UTC = (2026, 11, 31, 15)  # JS Date.UTC 형식(월은 0부터): 2026-12-31 15:00 UTC = 2027-01-01 00:00 KST
CDB_URL = "/verse/new-year/countdown/"


# 새해 인사말 홍보(카운트다운 띠 바로 아래 / PC는 카운트다운 카드 아래). 카운트다운보다 길게 1/15까지(새해 인사는 1월 초에도 많이 보냄).
GRB_END_UTC = (2027, 0, 15, 15)  # 2027-01-16 00:00 KST
GRB_URL = "/greetings/new-year/"
# 0시가 지나면 카운트다운 띠·카드는 폭죽 + 감사 인사로 바뀌고 1월 1일 하루 동안 보인다.
CDB_NY_OFF_UTC = (2027, 0, 1, 15)  # 2027-01-02 00:00 KST
NY_THANKS = "2027년 새해를 맞게 해주신 하나님께 감사드립니다."

# 가벼운 폭죽(캔버스, 소리 없음, '동작 줄이기' 설정이면 안 터짐). 카운트다운 페이지(build_countdown)도 같은 코드를 쓴다.
# 새해 0시 축하 효과: 어두운 밤하늘 배경 + 여러 색 폭죽(국화·고리·금빛 버들·하트) + 양쪽 아래 꽃가루 대포 + 위에서 내리는 색종이.
# crsFireworks(ms, msg): msg가 있으면 가운데에 감사 인사 카드(crsNyCard: '2027년 새해를 맞게 해주신 하나님께 감사드립니다.' + '새해 인사말 보내기' 버튼, 닫기 전까지 남음)도 띄움. ms 동안 쏘고 몇 초 뒤 스스로 사라짐. 소리 없음. 움직임 줄이기 설정이면 움직임 없이 색종이·🎆만 잠깐 보였다 사라짐.
# 휴대폰(짧은 변 700px 미만)은 입자 수를 절반 가까이로 줄임. 원본(줄바꿈 있는 버전)은 이 문자열을 그대로 보면 됨.
FW_JS = 'window.crsNyCard=window.crsNyCard||function(delay){var d=document;if(d.getElementById(\'crsNy\'))return;if(!d.getElementById(\'crsNyCss\')){var st=d.createElement(\'style\');st.id=\'crsNyCss\';st.textContent=\'.crs-ny{position:fixed;left:50%;top:46%;transform:translate(-50%,-50%) scale(.9);z-index:10000;width:min(88vw,470px);box-sizing:border-box;padding:28px 18px 24px;border-radius:22px;background:rgba(12,16,44,.66);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);color:#fff;text-align:center;box-shadow:0 18px 50px rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.2);opacity:0;transition:opacity 1s,transform 1s}.crs-ny.on{opacity:1;transform:translate(-50%,-50%) scale(1)}.crs-ny .y{display:block;font-size:15px;font-weight:800;letter-spacing:.06em;color:#ffd43b;margin-bottom:10px}.crs-ny b{display:block;font-size:clamp(19px,5.6vw,32px);line-height:1.45;font-weight:800;text-shadow:0 2px 14px rgba(0,0,0,.55);word-break:keep-all;color:#fff}.crs-ny p{margin:12px 0 20px;font-size:16px;color:#fff;opacity:.92}.crs-ny a{display:inline-block;padding:13px 24px;border-radius:999px;background:#ffd43b;color:#1a1a2e;font-weight:800;text-decoration:none;font-size:17px;box-shadow:0 4px 14px rgba(0,0,0,.25)}.crs-ny .x{position:absolute;right:6px;top:4px;border:0;background:none;color:#fff;font-size:24px;line-height:1;opacity:.75;cursor:pointer;padding:8px 12px}@media print{.crs-ny{display:none}}\';d.head.appendChild(st)}var c=d.createElement(\'div\');c.id=\'crsNy\';c.className=\'crs-ny\';c.setAttribute(\'role\',\'dialog\');c.setAttribute(\'aria-label\',\'새해 인사\');c.innerHTML=\'<button class="x" type="button" aria-label="닫기">×</button><span class="y">🎉 2027년 새해</span><b>2027년 새해를 맞게 해주신<br>하나님께 감사드립니다.</b><p>새해 복 많이 받으세요</p><a href="/greetings/new-year/" data-ga="ny_card_greet">💌 새해 인사말 보내기</a>\';c.querySelector(\'.x\').onclick=function(){c.classList.remove(\'on\');setTimeout(function(){c.parentNode&&c.parentNode.removeChild(c)},600)};d.body.appendChild(c);setTimeout(function(){c.classList.add(\'on\')},delay||0)};window.crsFireworks=window.crsFireworks||function(ms,msg){var d=document,rm=false;try{rm=matchMedia(\'(prefers-reduced-motion: reduce)\').matches}catch(e){}if(msg)crsNyCard(rm?0:1300);if(window.__crsFw)return;window.__crsFw=1;var c=d.createElement(\'canvas\');c.setAttribute(\'aria-hidden\',\'true\');c.style.cssText=\'position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:9999\';d.body.appendChild(c);var x=c.getContext(\'2d\');function done(){removeEventListener(\'resize\',rs);c.parentNode&&c.parentNode.removeChild(c);window.__crsFw=0}if(!x){done();return}var W,H,M,R,P=[],K=[],F=[],Q=[],t0=Date.now(),last=t0,nx=0,PAL=[[\'#ff4d6d\',\'#ffd6e0\'],[\'#ffd43b\',\'#fff9db\'],[\'#4dabf7\',\'#e7f5ff\'],[\'#b197fc\',\'#f3f0ff\'],[\'#38d9a9\',\'#e6fcf5\'],[\'#ff922b\',\'#fff4e6\'],[\'#f06595\',\'#fff0f6\'],[\'#ffffff\',\'#ffe066\']],CF=[\'#ff4d6d\',\'#ffd43b\',\'#4dabf7\',\'#38d9a9\',\'#b197fc\',\'#ff922b\',\'#ffffff\',\'#f06595\',\'#94d82d\'];function rs(){R=Math.min(window.devicePixelRatio||1,2);W=innerWidth;H=innerHeight;M=Math.min(W,H);c.width=W*R;c.height=H*R;x.setTransform(R,0,0,R,0,0)}rs();addEventListener(\'resize\',rs);var sm=M<700,CAP=sm?950:1900;function r(a,b){return a+Math.random()*(b-a)}function pk(a){return a[Math.random()*a.length|0]}function sp(px,py,vx,vy,col,life,g,dr,w,tw){if(P.length<CAP)P.push({x:px,y:py,px:px,py:py,vx:vx,vy:vy,c:col,l:1,dl:1/life,g:g,dr:dr,w:w,tw:tw})}function boom(bx,by,big){var p=pk(PAL),S=M*(big?.0185:.0145)*r(.85,1.12),t=Math.random(),n=sm?90:150,i,a,v;F.push({x:bx,y:by,l:1,s:M*(big?.32:.24),c:p[0]});if(t<.12){for(i=0;i<n;i++){a=6.2832*i/n;var h=16*Math.pow(Math.sin(a),3),k=-(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a));sp(bx,by,h*S*.068,k*S*.068,i%2?p[0]:\'#ff8fab\',90,.022,.962,2.8,0)}}else if(t<.32){for(i=0;i<n;i++){a=6.2832*i/n;v=S;sp(bx,by,Math.cos(a)*v,Math.sin(a)*v,p[0],82,.025,.962,2.6,0);if(i%2)sp(bx,by,Math.cos(a)*v*.55,Math.sin(a)*v*.55,p[1],72,.025,.962,1.8,1)}}else if(t<.52){for(i=0;i<n;i++){a=r(0,6.2832);v=S*Math.sqrt(Math.random())*1.05;sp(bx,by,Math.cos(a)*v,Math.sin(a)*v,\'#ffd43b\',120,.035,.955,1.8,1)}}else{for(i=0;i<n;i++){a=r(0,6.2832);v=S*r(.35,1.05);sp(bx,by,Math.cos(a)*v,Math.sin(a)*v,i%3?p[0]:p[1],r(70,98),.028,.962,2.6,i%4==0?1:0)}}}function rocket(){var tx=W*r(.12,.88),ty=H*r(.12,.45);K.push({x:tx+r(-W*.06,W*.06),y:H+10,tx:tx,ty:ty,vy:-Math.sqrt(2*.3*(H+10-ty)),big:Math.random()<.4})}function popper(left){var n=sm?55:90,i;for(i=0;i<n;i++){var dir=left?1:-1;Q.push({x:left?-5:W+5,y:H*r(.82,.98),vx:dir*r(1.5,8)*Math.min(W/400,2.2),vy:-Math.sqrt(.28*H*r(.4,.85)),r:r(0,6.28),vr:r(-.25,.25),f:r(0,6.28),vf:r(.08,.25),w:r(6,11),h:r(4,7),c:pk(CF),sw:r(0,6.28)})}}function rain(){Q.push({x:r(0,W),y:-12,vx:r(-.6,.6),vy:r(1.5,3),r:r(0,6.28),vr:r(-.12,.12),f:r(0,6.28),vf:r(.06,.2),w:r(6,10),h:r(4,7),c:pk(CF),sw:r(0,6.28)})}if(rm){c.style.transition=\'opacity .7s\';c.style.opacity=\'0\';for(var i=0;i<(sm?60:120);i++){x.fillStyle=pk(CF);x.globalAlpha=.85;x.fillRect(r(0,W),r(0,H),r(5,9),r(3,6))}x.globalAlpha=1;x.font=(M*.16|0)+\'px sans-serif\';x.textAlign=\'center\';x.textBaseline=\'middle\';x.fillText(\'🎆\',W/2,H*.32);requestAnimationFrame(function(){c.style.opacity=\'1\'});setTimeout(function(){c.style.opacity=\'0\'},1900);setTimeout(done,2700);return}for(var j=0,J=sm?3:5;j<J;j++)boom(W*(.12+.76*j/(J-1))+r(-25,25),H*r(.15,.4),j%2==0);popper(true);popper(false);nx=500;(function f(){var now=Date.now(),e=now-t0,k=Math.min((now-last)/16.67,3),i,q;last=now;if(e<ms){if(e>nx){var s=Math.random()<.3?3:Math.random()<.5?2:1;while(s--){if(Math.random()<.5)rocket();else boom(W*r(.1,.9),H*r(.1,.5),Math.random()<.35)}nx=e+r(260,520)}if(e<ms*.75)for(i=0;i<(sm?1:2);i++)if(Math.random()<.6)rain()}if(!f.fin&&e>ms*.6){f.fin=1;popper(true);popper(false);for(i=0;i<(sm?4:6);i++)boom(W*(.1+.8*i/((sm?4:6)-1))+r(-20,20),H*r(.12,.42),i%2==0)}x.globalCompositeOperation=\'source-over\';x.clearRect(0,0,W,H);var bd=e<450?e/450:e<ms?1:Math.max(0,1-(e-ms)/1600);if(bd>0){x.globalAlpha=1;x.fillStyle=\'rgba(10,14,40,\'+(bd*.6)+\')\';x.fillRect(0,0,W,H)}x.globalCompositeOperation=\'lighter\';for(i=F.length-1;i>=0;i--){q=F[i];q.l-=.09*k;if(q.l<=0){F.splice(i,1);continue}var g=x.createRadialGradient(q.x,q.y,0,q.x,q.y,q.s);g.addColorStop(0,\'rgba(255,255,255,\'+(q.l*.55)+\')\');g.addColorStop(1,\'rgba(255,255,255,0)\');x.fillStyle=g;x.globalAlpha=1;x.beginPath();x.arc(q.x,q.y,q.s,0,6.2832);x.fill()}for(i=K.length-1;i>=0;i--){q=K[i];var oy=q.y;q.y+=q.vy*k;q.vy+=.3*k;q.x+=(q.tx-q.x)*.02*k;sp(q.x+r(-1,1),q.y,r(-.3,.3),r(.5,1.5),\'#ffe8a3\',18,.02,.95,1.6,1);x.globalAlpha=1;x.strokeStyle=\'#fff3bf\';x.lineWidth=2.4;x.beginPath();x.moveTo(q.x,oy);x.lineTo(q.x,q.y);x.stroke();if(q.vy>=-.4||q.y<=q.ty){K.splice(i,1);boom(q.x,q.y,q.big)}}x.lineCap=\'round\';for(i=P.length-1;i>=0;i--){q=P[i];q.px=q.x;q.py=q.y;q.vx*=Math.pow(q.dr,k);q.vy=q.vy*Math.pow(q.dr,k)+q.g*k;q.x+=q.vx*k;q.y+=q.vy*k;q.l-=q.dl*k;if(q.l<=0){P.splice(i,1);continue}x.globalAlpha=q.tw&&Math.random()<.45?q.l*.25:q.l;x.strokeStyle=q.c;x.lineWidth=q.w*(.55+q.l*.45);x.beginPath();x.moveTo(q.px-q.vx*2.5,q.py-q.vy*2.5);x.lineTo(q.x,q.y);x.stroke()}x.globalCompositeOperation=\'source-over\';for(i=Q.length-1;i>=0;i--){q=Q[i];q.vx*=Math.pow(.985,k);q.vy=Math.min(q.vy+.14*k,2.6+Math.sin(q.sw)*.6);q.sw+=.05*k;q.x+=(q.vx+Math.sin(q.sw)*.6)*k;q.y+=q.vy*k;q.r+=q.vr*k;q.f+=q.vf*k;if(q.y>H+20||(e>ms+2500&&q.y>H*.6&&Math.random()<.05)){Q.splice(i,1);continue}x.save();x.translate(q.x,q.y);x.rotate(q.r);x.scale(1,Math.cos(q.f));x.globalAlpha=e>ms+2000?Math.max(0,1-(e-ms-2000)/1500):1;x.fillStyle=q.c;x.fillRect(-q.w/2,-q.h/2,q.w,q.h);x.restore()}if((e<ms||P.length||K.length||Q.length)&&e<ms+4000)requestAnimationFrame(f);else done()})()};'


def _grb_on(path):
    return not path.startswith("greetings/")


def greet_bar_html(path=""):
    if not _grb_on(path):
        return ""
    return ('<div class="grb" id="grbBar" hidden><a href="' + GRB_URL + '" data-ga="greet_banner_click" data-ga-label="top_bar">'
            '<span id="grbS1">💌 <b>2027 새해 인사말 모음</b> · 누르면 복사</span><u id="grbU1">보러 가기 ›</u></a>'
            '<button class="cdb-x" type="button" aria-label="닫기">×</button></div>')


def greet_side_html(path=""):
    if not _grb_on(path):
        return ""
    return ('<aside class="grb-card" id="grbCard" hidden aria-label="새해 인사말 모음"><button class="cdb-x" type="button" aria-label="닫기">×</button>'
            '<a href="' + GRB_URL + '" data-ga="greet_banner_click" data-ga-label="pc_right"><img src="/images/greetings/2027-sheep_t.jpg" alt="" width="540" height="675" loading="lazy">'
            '<span id="grbS2">미리미리 준비하세요</span><b id="grbB2">새해 인사말 모음</b><small>받는 사람 고르고<br>누르면 복사 · 양띠 이미지</small><i>문구 고르기 →</i></a></aside>')


def cdb_html(path=""):
    """송구영신 띠·카드 + 새해 인사말 띠·카드. 0시(한국 시간)가 되면 새로고침 없이 폭죽·감사 인사·'새해 인사말 보내기'로 바뀐다.
    미리보기: 주소 뒤 ?preview=newyear(0시 지난 모습), ?preview=midnight(10초 뒤 0시)."""
    def U(t):
        return "Date.UTC(%d,%d,%d,%d,0,0)" % t
    return ('<!--CDB--><div class="cdb" id="cdbBar" hidden><a id="cdbA1" href="' + CDB_URL + '" data-ga="countdown_banner_click" data-ga-label="top_bar">'
            '<span id="cdbS1">🎆 2027 새해까지 <b id="cdbT1"></b></span><u id="cdbU1">송구영신 카운트다운 ›</u></a>'
            '<button class="cdb-x" type="button" aria-label="닫기">×</button></div>' + greet_bar_html(path) +
            '<div class="cdb-side"><aside class="cdb-card" id="cdbCard" hidden aria-label="송구영신 카운트다운"><button class="cdb-x" type="button" aria-label="닫기">×</button>'
            '<a id="cdbA2" href="' + CDB_URL + '" data-ga="countdown_banner_click" data-ga-label="pc_right"><span id="cdbS2">🎆 2027 새해까지</span><b id="cdbT2"></b>'
            '<small id="cdbM2">한국 시간 1월 1일 0시</small><i id="cdbU2">송구영신 카운트다운 →</i></a></aside>' + greet_side_html(path) + '</div>'
            '<script>' + FW_JS + '(function(){var END=' + U(CDB_END_UTC) + ',OFF=' + U(CDB_NY_OFF_UTC) + ',GEND=' + U(GRB_END_UTC) + ',$=function(i){return document.getElementById(i)},off=0;'
            'try{var pv=new URLSearchParams(location.search).get("preview");if(pv==="newyear")off=END+3000-Date.now();else if(pv==="midnight")off=END-10500-Date.now()}catch(e){}'
            'function now(){return Date.now()+off}'
            'var bar=$("cdbBar"),card=$("cdbCard"),gb=$("grbBar"),gc=$("grbCard"),cOff=false,gOff=false,ny=false;'
            'try{cOff=!!sessionStorage.getItem("cdbOff");gOff=!!sessionStorage.getItem("grbOff")}catch(e){}'
            'function show(e,on){if(!e)return;e.hidden=!on;e.classList.toggle("on",on)}'
            'function p(n){return(n<10?"0":"")+n}'
            'function toNY(live){ny=true;'
            'if(bar){$("cdbS1").textContent="🎉 ' + NY_THANKS + '";$("cdbU1").textContent="새해 말씀 ›";$("cdbA1").href="/verse/new-year/";bar.classList.add("ny")}'
            'if(card){card.classList.add("ny");$("cdbS2").textContent="🎉 2027년 새해";$("cdbT2").textContent="새해 복 많이 받으세요";$("cdbM2").textContent="' + NY_THANKS + '";$("cdbU2").textContent="새해 말씀 뽑기 →";$("cdbA2").href="/verse/new-year/"}'
            'if(gb){$("grbS1").innerHTML="💌 <b>새해 인사말 보내기</b> · 누르면 복사";$("grbU1").textContent="보내러 가기 ›"}'
            'if(gc){$("grbS2").textContent="새해 복 많이 받으세요";$("grbB2").textContent="새해 인사말 보내기"}'
            'var fired=false;try{fired=!live&&!off&&!!sessionStorage.getItem("nyFw");sessionStorage.setItem("nyFw","1")}catch(e){}'
            'if(!fired&&window.crsFireworks)crsFireworks(live?9000:4500,1);if(live&&window.crsTrack)crsTrack("cdb_newyear")}'
            'function tick(){var t=now();'
            'if(t<END){var s=Math.floor((END-t)/1000),d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60),x=s%60,v=(d>0?d+"일 ":"")+p(h)+":"+p(m)+":"+p(x);'
            'if(bar)$("cdbT1").textContent=v;if(card)$("cdbT2").textContent=v}'
            'else if(!ny)toNY(started);'
            'show(bar,!cOff&&t<OFF);show(card,!cOff&&t<OFF);show(gb,!gOff&&t<GEND);show(gc,!gOff&&t<GEND)}'
            'var xs=document.querySelectorAll("#cdbBar .cdb-x,#cdbCard .cdb-x");for(var i=0;i<xs.length;i++)xs[i].addEventListener("click",function(){cOff=true;try{sessionStorage.setItem("cdbOff","1")}catch(e){}tick()});'
            'var gx=document.querySelectorAll("#grbBar .cdb-x,#grbCard .cdb-x");for(var j=0;j<gx.length;j++)gx[j].addEventListener("click",function(){gOff=true;try{sessionStorage.setItem("grbOff","1")}catch(e){}tick()});'
            'var started=false;tick();started=true;if(now()<GEND)setInterval(tick,1000)})();</script><!--/CDB-->')


CARD_TOOL_CSS = "@media (max-width:1279px){.pg-pill,.peek{display:none!important}}"


def is_card_tool(path):
    # 말씀을 뽑고 카드를 꾸미는 화면: 아래쪽 버튼을 가리지 않아야 한다
    return path in ("verse/index.html", "cards/make/index.html") or bool(re.match(r"verse/[^/]+/index\.html$", path))


def _strip(s, tag):
    return re.sub(rf"<!--{tag}-->.*?<!--/{tag}-->\n?", "", s, flags=re.S)


ICONS = ('<!--ICONS--><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="48x48" href="/images/favicon-48.png">'
         '<link rel="icon" type="image/png" sizes="256x256" href="/images/favicon.png"><link rel="apple-touch-icon" href="/images/apple-touch-icon.png"><!--/ICONS-->')


# 광고 코드를 두지 않는 목록·안내·도구 화면(2026-12-27 만두 결정). 구글 게시자 정책: 탐색용 화면,
# 게시자 콘텐츠가 없거나 적은 화면에는 광고를 둘 수 없음(support.google.com/publisherpolicies/answer/11112688).
# 다시 넣으려면 여기서 경로를 빼고 그 페이지 <head>에 다른 페이지와 같은 adsbygoogle.js 한 줄을 넣는다. 홈(index.html)은 심사 확인용이라 빼지 않는다.
NO_ADS = {
    "list.html", "play.html",
    "dictionary/books/index.html", "dictionary/events/index.html", "dictionary/people/index.html",
    "dictionary/places/index.html", "dictionary/terms/index.html",
    "teachers/leader-puzzles.html", "teachers/newcomer-puzzles.html", "teachers/sunday-school-puzzles.html", "teachers/youth-puzzles.html",
    "terms.html", "privacy.html", "support.html", "partner.html", "faq.html", "editorial-policy.html", "feedback/index.html",
    "church-pack/index.html", "teachers/coloring/index.html", "teachers/stickers/easter/index.html", "c/index.html",
}


# 판매자 정보(전자상거래법 제10조). 첫 화면과 상품을 파는 화면의 맨 아래에만 둔다. 만두가 준 값(2026-12-31).
# 주소·전화는 아직 받지 못함: 받으면 BIZ_ADDR·BIZ_TEL에 넣고 python3 site_chrome.py
BIZ_ADDR, BIZ_TEL = "", ""
BIZ_PATHS = ("index.html", "support.html", "church-pack/index.html", "teachers/coloring/index.html", "teachers/stickers/easter/index.html")


def biz_html():
    more = (f"주소 {BIZ_ADDR} · " if BIZ_ADDR else "") + (f"전화 {BIZ_TEL} · " if BIZ_TEL else "")
    return ('<!--BIZ--><p style="max-width:var(--w-read);margin:10px auto 0;padding:0 16px;font-size:12px;line-height:1.8;color:#667;text-align:center;word-break:keep-all">'
            '운영: 블루루반 · 대표 조신혜 · 사업자등록번호 110-27-91182 · 통신판매업 신고 제2024-경기양평-0644호<br>'
            f'{more}이메일 <a href="mailto:eunhaebleu@naver.com" style="color:inherit">eunhaebleu@naver.com</a> · 호스팅 Vercel Inc. · '
            '<a href="https://www.ftc.go.kr/bizCommPop.do?wrkr_no=1102791182" target="_blank" rel="noopener" style="color:inherit">사업자정보 확인</a> · '
            '<a href="/terms.html#refund" style="color:inherit">환불 안내</a></p><!--/BIZ-->')


def apply(path, s):
    key = active_key(path)
    # 파비콘(모든 페이지 동일하게: ico + png + 애플 터치 아이콘)
    s = re.sub(r'<link[^>]*rel="(?:shortcut )?icon"[^>]*>\n?', "", s)
    s = re.sub(r'<link[^>]*rel="apple-touch-icon"[^>]*>\n?', "", s)
    s = re.sub(r"<!--ICONS-->.*?<!--/ICONS-->\n?", "", s, flags=re.S)
    s = s.replace("</head>", ICONS + "\n</head>", 1)
    # 스타일
    s = re.sub(r'<style id="crs-chrome">.*?</style>\n?', "", s, flags=re.S)
    s = s.replace("</head>", f'<style id="crs-chrome">{CSS}{CARD_TOOL_CSS if is_card_tool(path) else ""}</style>\n</head>', 1)
    # 메뉴 + 서브메뉴
    s = _strip(s, "SUBNAV")
    s = re.sub(r'<nav class="nav">.*?</nav>', lambda m: nav_html(key), s, count=1, flags=re.S)
    if path.startswith("dictionary/"):
        s = s.replace("</nav>", "</nav>\n" + subnav_html(path, s), 1)
    # 송구영신 카운트다운 홍보 띠(모바일: 메뉴 아래 얇은 띠 / PC: 오른쪽 옆면 카드). 카운트다운·묵상·게임 화면 제외
    s = _strip(s, "CDB")
    n0 = s.find('<nav class="nav">')
    if n0 >= 0 and not path.startswith(("play.html", "play2.html", "quiet/", "verse/new-year/countdown/")):
        if "<!--/SUBNAV-->" in s:
            s = s.replace("<!--/SUBNAV-->", "<!--/SUBNAV-->\n" + cdb_html(path), 1)
        else:
            n1 = s.find("</nav>", n0) + len("</nav>")
            s = s[:n1] + "\n" + cdb_html(path) + s[n1:]
    # 홈 허브
    s = _strip(s, "HUB")
    if path == "index.html":
        s = s.replace("<main>", "<main>\n" + hub_html(), 1)
    # 교사 허브: 통독표·달력 인쇄 배너
    s = _strip(s, "NEWBAND") if path == "teachers/index.html" else s
    if path == "teachers/index.html":
        # 2026-12-22: 검색·3문항 도우미를 맨 위에 두고, 새 자료 띠는 그 아래(대상별 퍼즐 모음 앞)로 옮김(명세서 v2 7.1)
        s = s.replace('<h2>대상별 퍼즐 모음</h2>', '<!--NEWBAND--><h2>새로 나온 교사 자료</h2>' + newband_html("teach").replace('<!--NEWBAND-->', '', 1) + '\n<h2>대상별 퍼즐 모음</h2>', 1)
    # 홈: 성경 콘텐츠 둘러보기(내부 링크)
    s = _strip(s, "EXPLORE")
    if path == "index.html" and "</main>" in s:
        s = s.replace("</main>", explore_html() + "\n</main>", 1)
    # 푸터
    f0 = s.find("<footer")
    if f0 < 0:
        return s
    f1 = s.find("</footer>", f0)
    foot = s[f0:f1]
    i = foot.find("만든 이유")
    if i >= 0:  # 예전 CTA 버튼 줄
        st = foot.rfind("<div", 0, i)
        en = foot.find("</div>", i)
        if st >= 0 and en >= 0 and "<div" not in foot[st + 4:en]:
            foot = foot[:st] + foot[en + 6:]
    legacy = None
    fm = re.search(r"<!--FL-->.*?<!--/FL-->\n?", foot, flags=re.S)
    if fm:
        legacy = fm.start()
        foot = foot[:fm.start()] + foot[fm.end():]
    rows = re.compile(r'[ \t]*<div class="footer-links"[^>]*>.*?</div>\n?', re.S)
    m = rows.search(foot)
    if m:
        if legacy is None:
            legacy = m.start()
        foot = rows.sub("", foot)
    elif legacy is None:  # 아주 오래된 게시글: 주일학교 자료 한 줄만 있는 푸터
        j = foot.find("sunday-school-materials.html")
        if j >= 0:
            st = foot.rfind("<div", 0, j)
            en = foot.find("</div>", j)
            if st >= 0 and en >= 0 and "<div" not in foot[st + 4:en]:
                legacy = st
                foot = foot[:st] + foot[en + 6:]
    block = footer_html() + "\n"
    if legacy is None:
        k = foot.find("<div class=\"footer-divider\"></div>")
        legacy = (k + len('<div class="footer-divider"></div>')) if k >= 0 else len("<footer>")
    foot = foot[:legacy] + block + foot[legacy:]
    foot = _strip(foot, "BIZ")
    if path in BIZ_PATHS:
        foot = foot.rstrip() + "\n" + biz_html() + "\n"
    s = s[:f0] + foot + s[f1:]
    # 퍼즐 화면 정적 이용 안내(얇은 JS 화면 보강)
    s = _strip(s, "PLAYINFO")
    if path == "play.html":
        f0 = s.find("<footer")
        if f0 > 0:
            s = s[:f0] + playinfo_html() + "\n" + s[f0:]
    # 우측 마스코트 후원 안내(게임 화면 제외)
    s = _strip(s, "PEEK")
    if not path.startswith(("play.html", "play2.html", "support.html")) and "</body>" in s:
        s = s.replace("</body>", peek_html() + "\n</body>", 1)
    # 달려가노라 순례 게임 카드(PC 왼쪽 옆면·모바일 알약, 게임·후원 화면 제외)
    s = _strip(s, "PILGRIM")
    _pil, _ons = path.startswith(PILGRIM_PATHS), path.startswith(ONSUIM_PATHS)
    if (_pil or _ons) and "</body>" in s:
        s = s.replace("</body>", pilgrim_html(_pil, _ons) + "\n</body>", 1)
    # 성탄 페이지 묶음 연결(성탄 허브·하위 페이지·말씀 뽑기·말씀카드)
    s = _strip(s, "XMAS")
    if path.startswith("christmas/") or path in ("verse/christmas/index.html", "cards/christmas/index.html"):
        f0 = s.find("<footer")
        s = s[:f0] + xmas_html(path) + "\n" + s[f0:]
    # 통독 안내 띠(오늘의 말씀·퀴즈·사전 책 소개·말씀 뽑기)
    s = _strip(s, "READING")
    if path.startswith(READING_PATHS) and not path.startswith("reading/"):
        f0 = s.find("<footer")
        s = s[:f0] + reading_html(path) + "\n" + s[f0:]
    # 퍼즐 → 교사 자료 한 줄(퍼즐 글·퍼즐 풀이 화면)
    s = _strip(s, "TEACH")
    if (path.startswith("posts/") and path != "posts/index.html") or path in ("play.html", "play2.html"):
        f0 = s.find("<footer")
        if f0 > 0:
            s = s[:f0] + teach_html(path) + "\n" + s[f0:]
    # 계속 둘러보기(푸터 바로 위, 게임 화면 제외)
    s = _strip(s, "MORE")
    if not path.startswith(("play.html", "play2.html")):
        f0 = s.find("<footer")
        s = s[:f0] + more_html(key, path) + "\n" + s[f0:]
    # 검색 제외(가치가 낮아 숨긴) 페이지와 목록·안내 화면(NO_ADS)에는 애드센스 코드를 두지 않는다
    if re.search(r'name="robots"[^>]*noindex', s) or path in NO_ADS:
        s = re.sub(r'\s*<script async src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js[^"]*"[^>]*></script>', "", s, flags=re.S)
    return s


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    n = 0
    for f in glob.glob(os.path.join(root, "**/*.html"), recursive=True):
        rel = os.path.relpath(f, root)
        if rel.startswith(("node_modules", "images")):
            continue
        s = open(f, encoding="utf-8").read()
        if '<nav class="nav">' not in s:
            continue
        t = apply(rel, s)
        if t != s:
            open(f, "w", encoding="utf-8").write(t)
            n += 1
    print(f"공용 메뉴·푸터 적용: {n}개 파일")


if __name__ == "__main__":
    main()
