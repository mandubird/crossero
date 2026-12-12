# -*- coding: utf-8 -*-
"""교회 행사 전단지 만들기 (/flyer/). 실행: python3 build_flyer.py
행사를 고르고 글자만 바꾸면 A4·주보 삽입용(A5 두 장)·B4 전단지가 만들어진다. 디자인 3종 × 색 6가지.
첫 버전 행사(2026-12 기준, 지금부터 2월까지 가장 많은 교회가 인쇄물을 만드는 것): 성탄 축하·초청, 송구영신예배,
신년 특별새벽기도회, 겨울성경학교·수련회(신청서 절취선), 설 명절 가정예배 순서지.
무료: 모든 행사·디자인·색·크기, 교회 이름, QR. 이용권: 교회 로고 넣기, 하단 '십자가로세로' 표시 숨기기.
QR 이미지는 images/flyer/qr-<행사>.svg (qrcode 라이브러리가 있으면 이 스크립트가 다시 만든다).
행사를 더하려면 EVENTS 에 한 줄을 추가하고 QR 주소를 정하면 된다."""
import json
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br

PATH = "/flyer/"
UTM = "utm_source=flyer&utm_medium=print&utm_campaign="

# key, 버튼 이름, 언제, 마지막으로 쓸모 있는 날(MM-DD, 이 날이 지나면 다음 행사를 기본으로), 기본 색, 아이콘, QR 주소, QR 안내, 기본 글
EVENTS = [
    {"k": "xmas", "name": "성탄 축하·초청", "when": "12월 24~25일", "until": "12-24", "pal": "xmas", "icon": "star",
     "qr": "/christmas/puzzles.html", "qrText": "QR을 찍으면 가족과 함께 성탄 성경 퍼즐을 풀 수 있어요",
     "f": {"kicker": "Merry Christmas", "title": "성탄 축하의 밤에\n초대합니다",
           "verse": "오늘날 다윗의 동네에 너희를 위하여 구주가 나셨으니 곧 그리스도 주시니라", "ref": "누가복음 2:11",
           "date": "2026년 12월 24일(목) 저녁 7시", "place": "○○교회 본당",
           "body": "어린이 성탄 발표회 · 성가대 칸타타\n따뜻한 차와 작은 선물을 준비했어요.\n가족, 이웃, 친구와 함께 오세요.",
           "contact": "문의 교회 사무실 000-000-0000"}},
    {"k": "newyear", "name": "송구영신예배", "when": "12월 31일", "until": "12-31", "pal": "navy", "icon": "candle",
     "qr": "/verse/new-year/", "qrText": "QR을 찍으면 나에게 주시는 새해 말씀을 뽑을 수 있어요",
     "f": {"kicker": "송구영신예배", "title": "한 해를 감사로 닫고\n새해를 말씀으로 엽니다",
           "verse": "보라 내가 새 일을 행하리니 이제 나타낼 것이라 너희가 그것을 알지 못하겠느냐", "ref": "이사야 43:19",
           "date": "2026년 12월 31일(목) 밤 11시", "place": "○○교회 본당",
           "body": "감사 찬양 · 송구영신 말씀\n새해 말씀 카드 뽑기 · 가족 축복 기도\n온 가족이 함께 새해를 맞아요.",
           "contact": "문의 교회 사무실 000-000-0000"}},
    {"k": "dawn", "name": "신년 특별새벽기도회", "when": "1월 첫 주", "until": "01-08", "pal": "dawn", "icon": "sunrise",
     "qr": "/reading/check/", "qrText": "QR을 찍으면 2027년 성경 통독을 오늘부터 시작할 수 있어요",
     "f": {"kicker": "2027 신년 특별새벽기도회", "title": "새해 첫 시간을\n주님께 드립니다",
           "verse": "여호와여 아침에 주께서 나의 소리를 들으시리니 아침에 내가 주께 기도하고 바라리이다", "ref": "시편 5:3",
           "date": "2027년 1월 4일(월) ~ 9일(토) 새벽 5시 30분", "place": "○○교회 본당",
           "body": "날마다 다른 주제로 말씀과 기도를 이어 갑니다.\n가정, 자녀, 교회, 나라를 위해 함께 기도해요.\n마지막 날에는 아침 식사를 나눕니다.",
           "contact": "문의 교회 사무실 000-000-0000"}},
    {"k": "winter", "name": "겨울성경학교·수련회", "when": "1월", "until": "01-20", "pal": "winter", "icon": "snow", "form": True,
     "qr": "/teachers/sunday-school-puzzles.html", "qrText": "QR을 찍으면 아이와 함께 쉬운 성경 퍼즐을 풀 수 있어요",
     "f": {"kicker": "2027 겨울성경학교", "title": "말씀 따라 떠나는\n겨울 여행",
           "verse": "주의 말씀은 내 발에 등이요 내 길에 빛이니이다", "ref": "시편 119:105",
           "date": "2027년 1월 16일(토) 오전 10시 ~ 오후 3시", "place": "○○교회 교육관",
           "body": "대상: 유치부 ~ 초등부\n준비물: 성경, 필기도구, 따뜻한 옷\n점심과 간식을 준비합니다.",
           "contact": "문의 교회학교 담당 교사 000-0000-0000"}},
    {"k": "seol", "name": "설 가정예배 순서지", "when": "2027년 2월 7일", "until": "02-07", "pal": "seol", "icon": "home",
     "qr": "/quiz/", "qrText": "QR을 찍으면 가족이 함께 성경 퀴즈를 풀 수 있어요",
     "f": {"kicker": "2027 설 명절", "title": "설날 가정예배",
           "verse": "여호와를 경외하며 그 도에 행하는 자마다 복이 있도다", "ref": "시편 128:1",
           "date": "2027년 2월 7일(주일)", "place": "우리 집",
           "body": "묵도 · 신앙고백(사도신경)\n찬송 559장 「사철에 봄바람 불어 잇고」\n성경 봉독: 시편 128편 1~6절\n말씀 나눔: 올해 우리 가족이 감사할 일 한 가지씩\n가족 축복 기도 · 주기도문",
           "contact": "○○교회가 온 가족의 새해를 축복합니다"}},
]

# 행사별 '함께 쓰기 좋은 자료' (전단지를 만든 사람이 몰랐던 서비스로 이어지게)
REL = {
    "xmas": [("🧩", "성탄 성경 퍼즐", "가족·주일학교가 함께 푸는 성탄 낱말 퍼즐", "/christmas/puzzles.html"),
             ("🎭", "성탄 성극 대본", "어린이·청년 발표회용 대본 19편", "/christmas/"),
             ("⭐", "성탄 말씀 뽑기", "초청 손님께 드릴 성탄 말씀카드", "/verse/christmas/")],
    "newyear": [("🎴", "새해 말씀 뽑기", "송구영신예배 말씀카드 뽑기와 인쇄", "/verse/new-year/"),
                ("🕛", "송구영신예배 순서와 대본", "순서 예시·낭독·고백문·스킷", "/newyear/"),
                ("📋", "말씀 뽑기 진행 가이드", "카드 수량 계산과 30분 진행 순서", "/verse/new-year/guide/")],
    "dawn": [("✅", "성경 통독 체크", "새해 1독을 날마다 기록", "/reading/check/"),
             ("📅", "말씀·통독 달력", "교회 이름을 넣은 2027 달력", "/reading/calendar/"),
             ("⛪", "교회 새해 통독 꾸러미", "통독표·진도 벽보·참여표", "/reading/church/")],
    "winter": [("🎒", "성경학교 진행 꾸러미", "진행표·공과·퀴즈쇼·수료증 한 번에", "/teachers/bible-school/"),
               ("🧩", "주일학교 성경 퍼즐", "저학년도 푸는 쉬운 퍼즐", "/teachers/sunday-school-puzzles.html"),
               ("📝", "성경 활동지 만들기", "빈칸 채우기·단어 찾기 인쇄", "/worksheet/"),
               ("🧠", "성경 암송 챌린지", "빈칸 가리기로 말씀 외우기", "/memorize/")],
    "seol": [("❓", "성경 퀴즈", "명절에 온 가족이 함께 푸는 퀴즈", "/quiz/"),
             ("⛪", "교회 새해 통독 꾸러미", "새해 1독을 교회가 함께", "/reading/church/"),
             ("💌", "말씀카드 만들기", "부모님께 드릴 새해 축복 카드", "/cards/make/")],
}

PALETTES = [("xmas", "성탄 빨강", "#b3202a", "#1f6b45", "#fbf3ea"), ("navy", "밤하늘", "#16294f", "#c9a227", "#f4f1e8"),
            ("dawn", "새벽", "#4a2c6e", "#e9783a", "#fdf1e7"), ("winter", "겨울 하늘", "#1d6fb8", "#3aa6d8", "#eef7fd"),
            ("seol", "설빛", "#b8322a", "#24448f", "#fbf4ec"), ("olive", "올리브", "#3f6136", "#b88a2b", "#f3f1e6")]

ICONS = {
    "star": '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="currentColor" d="M24 3l5.9 13.4 14.6 1.3-11 9.7 3.3 14.3L24 34.2 11.2 41.7l3.3-14.3-11-9.7 14.6-1.3z"/></svg>',
    "candle": '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="currentColor" d="M24 4c3 4.5 5 7.6 5 10.4A5 5 0 0 1 24 19.4a5 5 0 0 1-5-5C19 11.6 21 8.5 24 4z"/><rect x="17" y="22" width="14" height="22" rx="2" fill="currentColor" opacity=".85"/></svg>',
    "sunrise": '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="currentColor" d="M10 34a14 14 0 0 1 28 0z"/><path stroke="currentColor" stroke-width="3" stroke-linecap="round" d="M4 38h40M24 8v6M9 14l4.5 4.5M39 14l-4.5 4.5M3 26h5M40 26h5"/></svg>',
    "snow": '<svg viewBox="0 0 48 48" aria-hidden="true"><g stroke="currentColor" stroke-width="3" stroke-linecap="round" fill="none"><path d="M24 4v40M6.7 14l34.6 20M6.7 34l34.6-20"/><path d="M18 8l6 5 6-5M18 40l6-5 6 5M7 21l8 3-2 7M41 27l-8-3 2-7M7 27l8-3-2-7M41 21l-8 3 2 7"/></g></svg>',
    "home": '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="M24 6L4 23h6v19h28V23h6zM22.5 22h3v4h4v3h-4v7h-3v-7h-4v-3h4z"/></svg>',
}

F_CSS = """
.fl-wrap{max-width:1100px;margin:0 auto;padding:22px 16px 40px;color:#222;text-align:left}
.fl-wrap h1{font-size:26px;line-height:1.4;margin:6px 0 8px;color:#0b3d73;word-break:keep-all}
.fl-wrap h2{font-size:20px;margin:26px 0 10px;color:#0b3d73;word-break:keep-all}
.fl-cols{display:grid;grid-template-columns:minmax(300px,400px) minmax(0,1fr);gap:22px;align-items:start}
.fl-cols>*{min-width:0}
.fl-lab{display:block;font-size:13px;font-weight:700;color:#0b3d73;margin:12px 0 5px}
.fl-ev{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.fl-ev button{border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:12px;padding:9px 10px;font-size:14.5px;font-weight:700;cursor:pointer;font-family:inherit;text-align:left;min-height:52px}
.fl-ev button small{display:block;font-weight:500;color:#667;font-size:12px;margin-top:2px}
.fl-ev button[aria-pressed=true]{background:#0073e6;color:#fff;border-color:#0073e6}.fl-ev button[aria-pressed=true] small{color:#dbeaff}
.fl-seg{display:flex;gap:6px;flex-wrap:wrap}.fl-seg button{flex:1;border:1px solid #bcd3f0;background:#fff;color:#0b3d73;border-radius:10px;padding:9px 8px;font-size:14px;cursor:pointer;font-family:inherit;min-height:42px}
.fl-seg button[aria-pressed=true]{background:#0b3d73;color:#fff;border-color:#0b3d73}
.fl-pal{display:flex;gap:8px;flex-wrap:wrap}.fl-pal button{width:40px;height:40px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 0 1px #bcd3f0;cursor:pointer;padding:0}
.fl-pal button[aria-pressed=true]{box-shadow:0 0 0 3px #0073e6}
.fl-form input[type=text],.fl-form textarea{width:100%;box-sizing:border-box;border:1px solid #bcd3f0;border-radius:10px;padding:9px 11px;font-size:16px;font-family:inherit;background:#fff;line-height:1.5}
.fl-form textarea{resize:vertical}
.fl-chk{display:flex;flex-direction:column;gap:8px;margin:12px 0;font-size:14.5px}.fl-chk label{display:flex;gap:8px;align-items:center}
.fl-lock{background:#fffaf0;border:1px solid #f0e2bd;border-radius:12px;padding:10px 14px;font-size:14px;line-height:1.75;color:#6b4a00;margin:8px 0}
.fl-note{font-size:13.5px;color:#667;line-height:1.7;margin:8px 0}
.fl-side{position:sticky;top:10px}
.fl-stage{width:100%;overflow:hidden;background:#e9eef5;border-radius:10px;padding:12px;box-sizing:border-box}
.fl-paper{transform-origin:0 0;display:flex;gap:0;background:#fff;box-shadow:0 6px 24px rgba(0,0,0,.18);width:max-content}
.fl-sheet{--k:1;--fs:1;--c1:#b3202a;--c2:#1f6b45;--c3:#fbf3ea;position:relative;width:calc(var(--k)*210mm);height:calc(var(--k)*296.4mm);overflow:hidden;box-sizing:border-box;background:#fff;color:#1d1d1d;
 font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact;word-break:keep-all;text-align:center}
.fl-pair .fl-sheet{height:calc(var(--k)*296mm)}
.fl-pair .fl-sheet+.fl-sheet{border-left:.2mm dashed #9aa}
.fl-in{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;padding:calc(var(--k)*16mm) calc(var(--k)*16mm) calc(var(--k)*11mm);box-sizing:border-box}
.fl-in>*{max-width:100%}
.fl-church{font-size:calc(var(--k)*var(--fs)*13pt);font-weight:800;letter-spacing:.04em;color:var(--c1);display:flex;align-items:center;gap:calc(var(--k)*2.5mm);min-height:1em}
.fl-church img{height:calc(var(--k)*11mm);max-width:calc(var(--k)*40mm);object-fit:contain}
.fl-icon{width:calc(var(--k)*20mm);height:calc(var(--k)*20mm);color:var(--c2);margin:calc(var(--k)*7mm) 0 calc(var(--k)*3mm)}.fl-icon svg{width:100%;height:100%}
.fl-kicker{font-size:calc(var(--k)*var(--fs)*14pt);font-weight:700;letter-spacing:.12em;color:var(--c2);margin:calc(var(--k)*2mm) 0}
.fl-title{font-size:calc(var(--k)*var(--fs)*var(--ts,1)*36pt);line-height:1.28;font-weight:900;color:var(--c1);margin:calc(var(--k)*3mm) 0 calc(var(--k)*6mm);letter-spacing:-.01em}
.fl-verse{font-size:calc(var(--k)*var(--fs)*12.5pt);line-height:1.75;color:#333;max-width:calc(var(--k)*150mm);margin:0 0 calc(var(--k)*7mm)}
.fl-verse cite{display:block;font-style:normal;font-size:.85em;color:#666;margin-top:calc(var(--k)*1.2mm)}
.fl-info{width:100%;max-width:calc(var(--k)*160mm);margin:0 0 calc(var(--k)*6mm);border-top:.5mm solid var(--c1);border-bottom:.5mm solid var(--c1);padding:calc(var(--k)*3.5mm) 0}
.fl-info div{display:flex;gap:calc(var(--k)*4mm);justify-content:center;align-items:baseline;font-size:calc(var(--k)*var(--fs)*15pt);line-height:1.6;margin:calc(var(--k)*1mm) 0}
.fl-info b{color:var(--c1);font-size:.8em;letter-spacing:.2em;white-space:nowrap}.fl-info span{font-weight:700}
.fl-body{font-size:calc(var(--k)*var(--fs)*13pt);line-height:1.85;color:#2a2a2a;white-space:pre-line;max-width:calc(var(--k)*160mm)}
.fl-contact{font-size:calc(var(--k)*var(--fs)*11.5pt);color:#444;margin-top:calc(var(--k)*5mm);font-weight:700}
.fl-cut{width:100%;margin-top:calc(var(--k)*6mm);border-top:.4mm dashed #777;padding-top:calc(var(--k)*3mm);text-align:left;font-size:calc(var(--k)*var(--fs)*10.5pt)}
.fl-cut p{margin:0 0 calc(var(--k)*2mm);color:#555;text-align:center}
.fl-cut table{width:100%;border-collapse:collapse}.fl-cut td{border:.25mm solid #888;padding:calc(var(--k)*2.6mm) calc(var(--k)*2.5mm);height:calc(var(--k)*5mm)}
.fl-cut td:nth-child(odd){width:22%;background:#f3f3f3;font-weight:700;text-align:center}
.fl-cut small{display:block;color:#666;margin-top:calc(var(--k)*1.5mm);text-align:center}
.fl-foot{margin-top:auto;padding-top:calc(var(--k)*5mm);display:flex;align-items:center;gap:calc(var(--k)*3.5mm);text-align:left;font-size:calc(var(--k)*9pt);color:#555;line-height:1.5;align-self:stretch;justify-content:center}
.fl-foot img{width:calc(var(--k)*19mm);height:calc(var(--k)*19mm);background:#fff;padding:calc(var(--k)*1mm);border-radius:calc(var(--k)*1mm)}
.fl-foot b{color:#222}
.st-a .fl-icon,.st-c .fl-icon{margin-top:auto}.fl-cut{margin-top:auto!important}.fl-cut+.fl-foot{margin-top:0}
.no-qr .fl-foot img,.no-qr .fl-qrt{display:none}.no-brand .fl-brand{display:none}.no-qr.no-brand .fl-foot{display:none}
/* 디자인 A 클래식 */
.st-a{background:var(--c3)}.st-a:before{content:"";position:absolute;inset:calc(var(--k)*7mm);border:calc(var(--k)*1.6mm) double var(--c1);border-radius:calc(var(--k)*1mm)}
.st-a .fl-title{font-family:"Noto Serif KR","Nanum Myeongjo","AppleMyungjo","Batang",serif;font-weight:800}
.st-a .fl-info{background:rgba(255,255,255,.7)}
/* 디자인 B 모던 */
.st-b{text-align:left}.st-b .fl-in{align-items:flex-start;padding:0}
.st-b .fl-head{background:var(--c1);color:#fff;width:100%;padding:calc(var(--k)*14mm) calc(var(--k)*16mm) calc(var(--k)*10mm);box-sizing:border-box;position:relative}
.st-b .fl-head:after{content:"";position:absolute;left:calc(var(--k)*16mm);bottom:calc(var(--k)*-2.5mm);width:calc(var(--k)*34mm);height:calc(var(--k)*5mm);background:var(--c2)}
.st-b .fl-church,.st-b .fl-title,.st-b .fl-kicker{color:#fff}.st-b .fl-kicker{opacity:.85}
.st-b .fl-icon{color:#fff;opacity:.9;position:absolute;right:calc(var(--k)*14mm);top:calc(var(--k)*12mm);margin:0;width:calc(var(--k)*26mm);height:calc(var(--k)*26mm)}
.st-b .fl-title{font-size:calc(var(--k)*var(--fs)*var(--ts,1)*40pt);margin-bottom:calc(var(--k)*4mm)}
.st-b .fl-verse{color:#fff;opacity:.92;margin:0}.st-b .fl-verse cite{color:#fff;opacity:.8}
.st-b .fl-rest{padding:calc(var(--k)*11mm) calc(var(--k)*16mm) calc(var(--k)*11mm);box-sizing:border-box;width:100%;flex:1;display:flex;flex-direction:column}
.st-b .fl-info{border:0;padding:0;max-width:none}.st-b .fl-info div{justify-content:flex-start;border-left:calc(var(--k)*1.4mm) solid var(--c2);padding-left:calc(var(--k)*4mm);margin:0 0 calc(var(--k)*3mm)}
.st-b .fl-body,.st-b .fl-contact{max-width:none}
.st-b .fl-foot{justify-content:flex-start}
/* 디자인 C 포근 */
.st-c{background:radial-gradient(circle at 12% 10%,color-mix(in srgb,var(--c2) 28%,#fff) 0,color-mix(in srgb,var(--c2) 28%,#fff) 22%,transparent 22.5%),radial-gradient(circle at 92% 88%,color-mix(in srgb,var(--c1) 20%,#fff) 0,color-mix(in srgb,var(--c1) 20%,#fff) 25%,transparent 25.5%),var(--c3)}
.st-c .fl-in{padding:calc(var(--k)*10mm)}
.st-c .fl-card{background:#fff;border-radius:calc(var(--k)*7mm);border:.6mm solid var(--c3);box-shadow:0 0 0 calc(var(--k)*1.5mm) rgba(255,255,255,.6);width:100%;flex:1;display:flex;flex-direction:column;align-items:center;padding:calc(var(--k)*9mm) calc(var(--k)*11mm) calc(var(--k)*6mm);box-sizing:border-box}
.st-c .fl-icon{width:calc(var(--k)*26mm);height:calc(var(--k)*26mm);color:var(--c1);margin-top:calc(var(--k)*3mm)}
.st-c .fl-kicker{background:var(--c2);color:#fff;border-radius:99px;padding:calc(var(--k)*1.2mm) calc(var(--k)*5mm);letter-spacing:.06em}
.st-c .fl-info{border:0;background:var(--c3);border-radius:calc(var(--k)*4mm);padding:calc(var(--k)*4mm) calc(var(--k)*5mm)}
.fl-wrap .fl-empty{padding:30px;text-align:center;color:#778}
@media(max-width:860px){.fl-cols{grid-template-columns:minmax(0,1fr)}.fl-side{position:static}}
@media print{
  html,body{background:#fff!important;margin:0!important;padding:0!important}
  .fl-wrap{max-width:none;padding:0;margin:0}.fl-cols{display:block}.fl-side{position:static}
  .fl-stage{padding:0;background:none;border-radius:0;height:auto!important;overflow:visible}
  .fl-paper{transform:none!important;box-shadow:none}
  .fl-pair .fl-sheet+.fl-sheet{border-left:.2mm dashed #bbb}
}
"""

JS_F = r"""
(function(){
  var D=window.FL,EV=D.events,PAL=D.palettes,ICON=D.icons,KEY='crs_flyer_v1';
  var SIZE={a4:{k:1,page:'A4 portrait',two:false,label:'A4'},a5:{k:0.7071,page:'A4 landscape',two:true,label:'A5 두 장(주보 삽입용)'},b4:{k:1.2238,page:'257mm 364mm',two:false,label:'B4'}};
  var FIELDS=['kicker','title','verse','ref','date','place','body','contact'];
  var pass=false;try{pass=!!(typeof checkAuthStatus==='function'&&checkAuthStatus());}catch(e){}
  function $(id){return document.getElementById(id);}
  function track(n,p){if(window.crsTrack)window.crsTrack(n,p||{});}
  function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function nl(t){return esc(t).replace(/\n/g,'<br>');}
  var S={ev:null,st:'a',pal:null,size:'a4',fs:1,qr:true,form:true,brand:true,logo:'',church:'',txt:{}};
  try{var o=JSON.parse(localStorage.getItem(KEY));if(o&&typeof o==='object'){for(var x in o)S[x]=o[x];}}catch(e){}
  try{if(!S.church)S.church=localStorage.getItem('crs_church')||'';}catch(e){}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){try{var c=JSON.parse(JSON.stringify(S));c.logo='';localStorage.setItem(KEY,JSON.stringify(c));}catch(e2){}}}
  function evById(k){for(var i=0;i<EV.length;i++)if(EV[i].k===k)return EV[i];return null;}
  function today(){var d=new Date();return ('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}
  function defaultEv(){var t=today();var md=function(s){var m=+s.slice(0,2);return (m<7?m+12:m)*100+ +s.slice(3);};var now=md(t);
    for(var i=0;i<EV.length;i++)if(md(EV[i].until)>=now)return EV[i].k;return EV[0].k;}
  var q=new URLSearchParams(location.search);
  if(q.get('e')&&evById(q.get('e')))S.ev=q.get('e');
  if(!S.ev||!evById(S.ev))S.ev=defaultEv();
  function cur(){return evById(S.ev);}
  function val(f){var t=S.txt[S.ev];return t&&t[f]!=null?t[f]:cur().f[f];}
  // 컨트롤 만들기
  $('flEv').innerHTML=EV.map(function(e){return '<button type="button" data-ev="'+e.k+'">'+esc(e.name)+'<small>'+esc(e.when)+'</small></button>';}).join('');
  $('flPal').innerHTML=PAL.map(function(p){return '<button type="button" data-pal="'+p[0]+'" title="'+esc(p[1])+'" aria-label="'+esc(p[1])+'" style="background:linear-gradient(135deg,'+p[2]+' 50%,'+p[3]+' 50%)"></button>';}).join('');
  function pressed(sel,attr,v){[].forEach.call(document.querySelectorAll(sel),function(b){b.setAttribute('aria-pressed',b.getAttribute(attr)===v?'true':'false');});}
  function fillForm(){FIELDS.forEach(function(f){$('f_'+f).value=val(f);});$('f_church').value=S.church;
    $('flFormBox').style.display=cur().form?'':'none';$('flLogoBox').style.display=pass?'':'none';$('flLock').style.display=pass?'none':'';$('flPassOn').style.display=pass?'':'none';
    $('flQr').checked=S.qr;$('flForm').checked=S.form;$('flBrand').checked=!S.brand;$('flBrand').disabled=!pass;$('flFs').value=String(S.fs);
    $('flQrInfo').textContent=cur().qrText;
    $('flRel').innerHTML=(cur().rel||[]).map(function(r){return '<a class="r-card" href="'+r[3]+'" data-ga="flyer_related" data-ga-label="'+S.ev+'"><i>'+r[0]+'</i><b>'+esc(r[1])+'</b><span>'+esc(r[2])+'</span></a>';}).join('');}
  function palOf(k){for(var i=0;i<PAL.length;i++)if(PAL[i][0]===k)return PAL[i];return PAL[0];}
  function sheet(){
    var e=cur(),p=palOf(S.pal||e.pal),st=S.st,sz=SIZE[S.size];
    var church=esc(S.church),logo=(pass&&S.logo)?'<img src="'+S.logo+'" alt="">':'';
    var top='<div class="fl-church">'+logo+'<span>'+church+'</span></div>';
    var icon='<div class="fl-icon">'+ICON[e.icon]+'</div>';
    var kick=val('kicker')?'<div class="fl-kicker">'+esc(val('kicker'))+'</div>':'';
    var title='<div class="fl-title" role="heading" aria-level="2">'+nl(val('title'))+'</div>';
    var verse=val('verse')?'<div class="fl-verse">“'+esc(val('verse'))+'”'+(val('ref')?'<cite>'+esc(val('ref'))+'</cite>':'')+'</div>':'';
    var info='';if(val('date'))info+='<div><b>일시</b><span>'+esc(val('date'))+'</span></div>';if(val('place'))info+='<div><b>장소</b><span>'+esc(val('place'))+'</span></div>';
    info=info?'<div class="fl-info">'+info+'</div>':'';
    var body=val('body')?'<div class="fl-body">'+esc(val('body'))+'</div>':'';
    var contact=val('contact')?'<div class="fl-contact">'+esc(val('contact'))+'</div>':'';
    var cut=(e.form&&S.form)?'<div class="fl-cut"><p>✂ 여기를 잘라 담당 선생님께 내 주세요</p><table><tr><td>이름</td><td></td><td>학년·부서</td><td></td></tr><tr><td>보호자</td><td></td><td>연락처</td><td></td></tr><tr><td>건강·알레르기</td><td colspan="3"></td></tr></table><small>적어 주신 내용은 이번 행사 안내와 안전을 위해서만 씁니다.</small></div>':'';
    var foot='<div class="fl-foot"><img src="/images/flyer/qr-'+e.k+'.svg" alt="QR코드"><span><span class="fl-qrt">'+esc(e.qrText)+'<br></span><span class="fl-brand"><b>crossero.com</b> 십자가로세로에서 무료로 만들었어요</span></span></div>';
    var inner;
    if(st==='b')inner='<div class="fl-head">'+top+icon+kick+title+verse+'</div><div class="fl-rest">'+info+body+contact+cut+foot+'</div>';
    else if(st==='c')inner='<div class="fl-card">'+top+icon+kick+title+verse+info+body+contact+cut+foot+'</div>';
    else inner=top+icon+kick+title+verse+info+body+contact+cut+foot;
    var cls='fl-sheet st-'+st+(S.qr?'':' no-qr')+((pass&&!S.brand)?' no-brand':'');
    var style='--k:'+sz.k+';--fs:'+S.fs+';--c1:'+p[2]+';--c2:'+p[3]+';--c3:'+p[4];
    var one='<section class="'+cls+'" style="'+style+'"><div class="fl-in">'+inner+'</div></section>';
    return sz.two?one+one:one;
  }
  function fit(){ // 넘치면 글자를 조금씩 줄인다
    [].forEach.call(document.querySelectorAll('.fl-sheet'),function(sh){
      var inn=sh.querySelector('.fl-in'),fs=S.fs,ts=1,n=0,t=sh.querySelector('.fl-title');
      sh.style.setProperty('--fs',fs);sh.style.setProperty('--ts',1);
      var lines=function(){var lh=parseFloat(getComputedStyle(t).lineHeight)||1;return Math.round(t.offsetHeight/lh);};
      var maxL=(val('title').split('\n').length)+0;while(lines()>Math.max(2,maxL)&&ts>0.6&&n<40){ts-=0.04;sh.style.setProperty('--ts',ts.toFixed(2));n++;}
      var over=function(){var box=sh.querySelector('.fl-card')||sh.querySelector('.fl-rest')||inn;return box.scrollHeight>box.clientHeight+1||inn.scrollHeight>inn.clientHeight+1;};
      while(over()&&fs>0.55&&n<80){fs-=0.03;sh.style.setProperty('--fs',fs.toFixed(2));n++;}
    });
  }
  function scale(){var stg=$('flStage'),pp=$('flPaper');pp.style.transform='none';var w=stg.clientWidth-24,s=Math.min(1,w/pp.offsetWidth);pp.style.transform='scale('+s+')';stg.style.height=(pp.offsetHeight*s+24)+'px';}
  function setPage(){$('flPage').textContent='@media print{@page{size:'+SIZE[S.size].page+';margin:0}}';}
  function render(){
    pressed('[data-ev]','data-ev',S.ev);pressed('[data-st]','data-st',S.st);pressed('[data-pal]','data-pal',S.pal||cur().pal);pressed('[data-size]','data-size',S.size);
    var pp=$('flPaper');pp.className='fl-paper'+(SIZE[S.size].two?' fl-pair':'');pp.innerHTML=sheet();
    setPage();fit();scale();save();
  }
  document.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;
    if(b.hasAttribute('data-ev')){S.ev=b.getAttribute('data-ev');S.pal=null;fillForm();render();track('flyer_event',{ev:S.ev});}
    else if(b.hasAttribute('data-st')){S.st=b.getAttribute('data-st');render();track('flyer_style',{st:S.st});}
    else if(b.hasAttribute('data-pal')){S.pal=b.getAttribute('data-pal');render();}
    else if(b.hasAttribute('data-size')){S.size=b.getAttribute('data-size');render();track('flyer_size',{size:S.size});}
  });
  FIELDS.forEach(function(f){$('f_'+f).addEventListener('input',function(){S.txt[S.ev]=S.txt[S.ev]||{};S.txt[S.ev][f]=this.value;render();});});
  $('f_church').addEventListener('input',function(){S.church=this.value.trim().slice(0,30);try{localStorage.setItem('crs_church',S.church);}catch(e){}render();});
  $('flReset').onclick=function(){delete S.txt[S.ev];fillForm();render();};
  $('flQr').onchange=function(){S.qr=this.checked;render();};
  $('flForm').onchange=function(){S.form=this.checked;render();};
  $('flBrand').onchange=function(){S.brand=!this.checked;render();};
  $('flFs').onchange=function(){S.fs=+this.value;render();};
  $('flLogo').onchange=function(){var f=this.files&&this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){var im=new Image();im.onload=function(){var c=document.createElement('canvas'),m=Math.min(1,400/Math.max(im.width,im.height));c.width=Math.round(im.width*m);c.height=Math.round(im.height*m);c.getContext('2d').drawImage(im,0,0,c.width,c.height);S.logo=c.toDataURL('image/png');render();};im.src=r.result;};r.readAsDataURL(f);};
  $('flLogoDel').onclick=function(){S.logo='';$('flLogo').value='';render();};
  $('flPrint').onclick=function(){track('flyer_print',{ev:S.ev,st:S.st,size:S.size,pass:pass?1:0,named:S.church?1:0,qr:S.qr?1:0});window.print();};
  window.addEventListener('resize',scale);
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){fit();scale();});
  fillForm();render();
})();
"""


def make_qr():
    """행사별 QR SVG를 images/flyer/ 에 만든다. qrcode 라이브러리가 없으면 이미 있는 파일을 쓴다."""
    out = os.path.join(ROOT, "images", "flyer")
    os.makedirs(out, exist_ok=True)
    try:
        import qrcode
        import qrcode.image.svg
    except ImportError:
        print("qrcode 라이브러리가 없어 기존 QR 이미지를 그대로 씁니다")
        return
    for e in EVENTS:
        url = f"{SITE}{e['qr']}?{UTM}{e['k']}"
        img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathFillImage, box_size=10, border=1,
                          error_correction=qrcode.constants.ERROR_CORRECT_M)
        img.save(os.path.join(out, f"qr-{e['k']}.svg"))


def page():
    title = "교회 행사 전단지 만들기 - 성탄·송구영신·신년 특새·겨울성경학교·설 가정예배 무료 양식 | 십자가로세로"
    desc = "교회 행사를 고르고 글자만 바꾸면 인쇄용 전단지가 됩니다. 성탄 축하·초청, 송구영신예배, 신년 특별새벽기도회, 겨울성경학교 신청서, 설 가정예배 순서지. A4, 주보 삽입용 A5, B4 무료 인쇄."
    faq = [("어떻게 만드나요?", "행사를 고르고 디자인과 색을 정한 다음, 교회 이름·일시·장소·내용을 고쳐 쓰면 오른쪽 미리보기가 바로 바뀝니다. “인쇄하기”를 누르고 인쇄 창에서 PDF로 저장하거나 프린터로 뽑으세요."),
           ("주보 사이에 넣을 크기도 되나요?", "“A5 두 장”을 고르면 A4 한 장에 같은 전단지가 두 개 나옵니다. 가운데 점선을 따라 자르면 접은 주보(A5) 사이에 넣기 좋은 크기입니다."),
           ("인쇄하면 색이 안 나와요.", "인쇄 창의 “설정 더보기”에서 “배경 그래픽”을 켜 주세요. 여백은 “없음”, 배율은 100%로 두면 미리보기와 같게 나옵니다."),
           ("글자가 길어지면 어떻게 되나요?", "종이 밖으로 넘치지 않도록 글자 크기가 자동으로 조금씩 줄어듭니다. 제목 줄을 바꾸고 싶으면 제목 칸에서 Enter로 줄을 나누세요."),
           ("무료로 어디까지 되나요?", "모든 행사, 디자인, 색, 크기, 교회 이름 넣기, QR코드까지 무료입니다. 교회 로고 넣기와 아래쪽 ‘십자가로세로’ 표시 숨기기는 이용권 기능입니다."),
           ("QR코드는 어디로 연결되나요?", "행사에 맞는 십자가로세로 페이지로 연결됩니다. 성탄은 성탄 성경 퍼즐, 송구영신은 새해 말씀 뽑기, 신년 특새는 2027 성경 통독, 겨울성경학교는 어린이 퍼즐, 설은 가족 성경 퀴즈입니다. 원하지 않으면 끌 수 있습니다."),
           ("입력한 내용은 어디에 저장되나요?", "이 브라우저에만 저장되고 서버로 보내지 않습니다. 다음에 다시 열면 쓰던 내용이 그대로 남아 있습니다.")]
    ld = br.jsonld({"@context": "https://schema.org", "@type": "WebApplication", "name": "교회 행사 전단지 만들기", "url": SITE + PATH,
                    "applicationCategory": "DesignApplication", "operatingSystem": "Web", "inLanguage": "ko",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}, "description": desc}, br.faq_ld(faq))
    h = br.page_head(title, desc, PATH, ld, image=SITE + "/images/og/worksheet.png", extra_css=F_CSS)
    h = h.replace("</head>", '<style id="flPage"></style>\n</head>', 1)
    data = {"events": [{k: e.get(k) for k in ("k", "name", "when", "until", "pal", "icon", "qrText", "f", "form")} | {"rel": REL[e["k"]]} for e in EVENTS],
            "palettes": [list(p) for p in PALETTES], "icons": ICONS}
    fld = lambda fid, lab, ph="", area=0: (f'<label class="fl-lab" for="f_{fid}">{lab}</label>' +
                                           (f'<textarea id="f_{fid}" rows="{area}" placeholder="{ph}"></textarea>' if area else f'<input id="f_{fid}" type="text" placeholder="{ph}" autocomplete="off">'))
    body = f"""<main class="fl-wrap">
<h1 class="noprint">🖨️ 교회 행사 전단지 만들기</h1>
<p class="r-sub noprint">행사를 고르고 <b>글자만 바꾸면</b> 인쇄용 전단지가 됩니다. 주보 사이에 넣거나 게시판에 붙이고, 이웃 초청장으로 나눠 주세요. 가입 없이 무료입니다.</p>
<div class="fl-cols">
<div class="noprint fl-form">
<span class="fl-lab">① 행사</span><div class="fl-ev" id="flEv" role="group" aria-label="행사 고르기"></div>
<span class="fl-lab">② 디자인</span><div class="fl-seg" role="group" aria-label="디자인"><button type="button" data-st="a">클래식</button><button type="button" data-st="b">모던</button><button type="button" data-st="c">포근</button></div>
<span class="fl-lab">색</span><div class="fl-pal" id="flPal" role="group" aria-label="색"></div>
<span class="fl-lab">③ 크기</span><div class="fl-seg" role="group" aria-label="크기"><button type="button" data-size="a4">A4</button><button type="button" data-size="a5">A5 두 장 (주보 삽입)</button><button type="button" data-size="b4">B4</button></div>
<span class="fl-lab">④ 글자 고치기 <button class="r-mini" type="button" id="flReset" style="margin-left:6px">기본 문구로</button></span>
{fld("church", "교회·모임 이름", "예: 은혜교회")}
{fld("kicker", "머리말", "예: Merry Christmas")}
{fld("title", "제목 (Enter로 줄 바꿈)", "", 2)}
{fld("verse", "말씀", "", 2)}
{fld("ref", "말씀 출처", "예: 누가복음 2:11")}
{fld("date", "일시")}
{fld("place", "장소")}
{fld("body", "내용 (줄마다 한 가지)", "", 4)}
{fld("contact", "문의·맺음말")}
<label class="fl-lab" for="flFs">글자 크기</label><select id="flFs" style="width:100%;min-height:44px;border:1px solid #bcd3f0;border-radius:10px;font-size:16px;font-family:inherit"><option value="0.9">조금 작게</option><option value="1">보통</option><option value="1.1">조금 크게</option></select>
<div class="fl-chk">
<label><input type="checkbox" id="flQr" checked> QR코드 넣기</label><span class="fl-note" id="flQrInfo" style="margin:0 0 0 26px"></span><span class="fl-note" style="margin:4px 0 0 26px">우리 교회 예배 시간·오시는 길이 열리는 QR이 필요하면 <a href="/c/">교회 초대 QR 만들기</a>(무료, 인쇄 뒤에도 고칠 수 있어요)</span>
<span id="flFormBox"><label><input type="checkbox" id="flForm" checked> 아래에 참가 신청서(절취선) 넣기</label></span>
<label><input type="checkbox" id="flBrand"> 아래쪽 ‘십자가로세로’ 표시 숨기기 (이용권)</label>
</div>
<div id="flLogoBox"><label class="fl-lab" for="flLogo">교회 로고 (이용권)</label><input type="file" id="flLogo" accept="image/*"> <button class="r-mini" type="button" id="flLogoDel">로고 빼기</button></div>
<div class="fl-note" id="flPassOn" style="display:none;color:#1f7a3a;font-weight:700">🎫 이용권 사용 중이에요. 교회 로고 넣기와 아래쪽 표시 숨기기를 쓸 수 있어요.</div>
<div class="fl-lock" id="flLock">🔒 <b>교회 로고 넣기</b>와 <b>아래쪽 표시 숨기기</b>는 <a href="/support.html#pass">이용권</a> 기능이에요. 나머지는 모두 무료로 쓸 수 있어요. 성탄부터 설까지 쓰는 <a href="/church-pack/" data-ga="church_pack_link" data-ga-label="flyer">교회 절기팩(5,000원)</a>도 있어요.</div>
<button class="r-btn main" type="button" id="flPrint" data-ga="flyer_print_click" style="width:100%;margin-top:12px">🖨️ 인쇄하기 · PDF 저장</button>
<p class="fl-note">인쇄 창에서 <b>배경 그래픽 켜기</b>, 여백 <b>없음</b>, 배율 <b>100%</b>로 맞춰 주세요. 주보 삽입용은 A4 가로로 두 장이 나오니 가운데 점선을 따라 자르세요.</p>
</div>
<div class="fl-side"><div class="fl-stage" id="flStage"><div class="fl-paper" id="flPaper"></div></div></div>
</div>
<div class="noprint">
<h2 id="flRelH">이 행사에 함께 쓰기 좋은 자료</h2>
<div class="r-grid" id="flRel"></div>
<h2>지금 많이 만드는 교회 행사</h2>
<p class="r-p">12월부터 2월까지는 교회 인쇄물이 가장 많은 때입니다. <b>성탄 축하의 밤</b>은 이웃 초청장으로, <b>송구영신예배</b>와 <b>신년 특별새벽기도회</b>는 주보 삽입 광고로, <b>겨울성경학교·수련회</b>는 학부모 안내와 신청서로, <b>설 가정예배 순서지</b>는 성도들이 집에 가져가 가족과 함께 쓰도록 나눠 주세요.</p>
<p class="r-p">새해 준비를 함께 하려면 <a href="/reading/church/">교회 새해 통독 꾸러미</a>와 <a href="/reading/calendar/">말씀·통독 달력</a>, 송구영신예배 순서와 낭독·스킷 대본은 <a href="/newyear/">송구영신·신년 예배 자료</a>, 말씀 뽑기는 <a href="/verse/new-year/guide/">송구영신 진행 가이드</a>를 참고하세요. 공과 활동은 <a href="/worksheet/">성경 활동지 만들기</a>와 <a href="/teachers/">교사 허브</a>에 모여 있습니다.</p>
<h2>자주 묻는 질문</h2>
{br.faq_html(faq)}
<p class="r-note">말씀은 개역한글입니다. 입력한 내용과 로고는 이 브라우저에만 저장되고 서버로 전송되지 않습니다.</p>
</div>
</main>
<script>window.FL={json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script>"""
    return "\n".join([h, body, br.tail(JS_F)])


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- FLYER-START -->.*?<!-- FLYER-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- FLYER-START -->\n  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n  <!-- FLYER-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


def main():
    make_qr()
    d = os.path.join(ROOT, "flyer")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page())
    update_sitemap()
    print("교회 행사 전단지 페이지 생성")


if __name__ == "__main__":
    main()
