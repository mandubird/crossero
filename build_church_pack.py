# -*- coding: utf-8 -*-
"""교회 절기팩 판매 페이지 (/church-pack/). 실행: python3 build_church_pack.py → 마지막에 python3 site_chrome.py
기존 이용권 체계(auth.js, 계좌이체 + 구글 신청서 + 이메일 코드)를 그대로 쓴다. 새로 더한 것은 '성탄~설 절기팩' 한 가지:
auth.js LONG_PASS 의 "CRS-S1-" (끝나는 날이 PACK_UNTIL 로 정해진 무제한 인쇄 이용권). 발급은 서버 crossero_pass_issue('S1') 로 한다.
절기팩 5,900원과 교사용 올인원 8,900원을 함께 안내한다. 올인원은 절기팩 기능 + 부활절 스티커팩 + 성경 색칠북 32장(2026-12-19부터)을 포함한다.
한 해 절기 달력으로 '언제 무엇을 쓰는지'를 보여 주고, 자료는 무료라는 점과 이용권이 더해 주는 것을 솔직하게 나눈다.

결제 버튼은 BUY_MODE 로 바꾼다.
  "form" : 기존 흐름(계좌 입금 → 구글 신청서 → 이메일로 코드). 계좌·신청서 주소는 support.html 과 같아야 한다.
  "link" : BUY_URL(예: 결제 링크)로 가는 결제 버튼
판매를 열기 전에 SELLER 의 사업자 정보와 환불 규정을 채워야 한다(전자상거래법 표시 의무). 비어 있으면 '준비 중' 상자가 보인다.
"""
import os
import re

import build_dictionary as bd
from build_dictionary import SITE, ROOT, esc
import build_reading as br

PATH = "/church-pack/"
PRICE = 5900
ALLINONE_PRICE = 8900
PACK_NAME = "성탄~설 교회 절기팩"
ALLINONE_NAME = "교사용 올인원 패키지"
PACK_UNTIL = "2027-02-08"     # auth.js LONG_PASS["CRS-S1-"].until 과 같게
PACK_UNTIL_TEXT = "2027년 2월 8일"
BUY_MODE = "form"        # "form" | "link"
BUY_URL = ""             # BUY_MODE="link" 일 때 결제 링크
BANK = "카카오뱅크 3333-07-4278336"        # 이용권 전용 사업자 계좌. 비어 있으면 '준비 중'. support.html 의 PASS-BANK 와 같게
BANK_NAME = "조신혜"   # 예금주. support.html 의 PASS-HOLDER 와 같게
FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSd_w7HK6uMB-YDdt2__kDFixHxtrgnfzgVp70wnIht6C1a7mQ/viewform"
# 기존 이용권 (support.html 가격표와 같게)
PASSES = [("1일(24시간)", "1,900원", "인쇄 10회"), ("7일", "3,900원", "인쇄 30회"), ("1개월", "4,900원", "인쇄 100회"),
          ("3개월(90일)", "8,900원", "무제한")]   # 2026-12-31 개편. 6개월·1년은 새로 팔지 않음(기존 코드는 그대로 유효)
# 판매를 열기 전에 채운다. 하나라도 비어 있으면 페이지에 '판매 준비 중' 안내가 나온다.
SELLER = {"상호": "", "대표자": "", "사업자등록번호": "", "통신판매업 신고번호": "", "주소": "", "전화": "", "이메일": ""}
REFUND = ""              # 환불 규정 문장 (예: 구매 후 7일 안에 코드를 입력하지 않았다면 전액 환불 …)

# 한 해 절기 달력: 시작 MM-DD, 끝 MM-DD(지나면 '지난 절기'로 흐리게), 이름, 언제, 자료[(이름, 주소 또는 None=준비 중)], 이용권으로 더해지는 것, 준비 중 안내
SEASONS = [
    ("12-01", "12-25", "🎄", "성탄절", "12월",
     [("성탄 성극 대본 19편", "/christmas/"), ("성극 소품 도안", "/christmas/props.html"), ("성탄 활동지", "/christmas/activities.html"),
      ("성탄 성경 퍼즐", "/christmas/puzzles.html"), ("성탄 말씀 뽑기", "/verse/christmas/"), ("성탄 초청 전단지", "/flyer/"), ("교회 초대 QR (성탄 디자인, 무료)", "/c/")],
     "전단지에 교회 로고 · 아래 표시 숨기기 · 퍼즐 인쇄 · 말씀카드에 교회 이름", ""),
    ("12-26", "01-03", "🎆", "송구영신·신년예배", "12월 31일 ~ 1월 첫 주",
     [("송구영신·신년 예배 순서와 대본", "/newyear/"), ("새해 말씀 뽑기", "/verse/new-year/"), ("송구영신 진행 가이드", "/verse/new-year/guide/"),
      ("새해 카운트다운", "/verse/new-year/countdown/"), ("송구영신·신년 특새 전단지", "/flyer/")],
     "새해 말씀카드에 교회 이름 넣어 A4로 한꺼번에 인쇄 · 전단지 로고", ""),
    ("01-01", "01-31", "📖", "새해 성경 통독", "1월",
     [("교회 통독 꾸러미 (진도 벽보·참여표)", "/reading/church/"), ("2027 통독표", "/reading/2027/"), ("말씀·통독 달력", "/reading/calendar/"),
      ("통독 체크", "/reading/check/"),
      ("읽기표 고르기 (맥체인·90일·신약)", "/reading/plans/")],
     "통독 인쇄물에 교회 이름 · 달력을 우리 교회 사진으로 꾸미기", ""),
    ("01-04", "02-05", "❄️", "겨울성경학교·수련회", "1월 ~ 2월 초",
     [("성경학교 진행 꾸러미 (진행표·공과·퀴즈·수료증)", "/teachers/bible-school/"),
      ("성경 활동지 만들기", "/worksheet/"), ("주일학교 성경 퍼즐", "/teachers/sunday-school-puzzles.html"), ("겨울성경학교 전단지·신청서", "/flyer/"),
      ("성경 퀴즈 게임", "/quiz/")],
     "수료증 명단 한꺼번에 인쇄·교회 로고 · 활동지·퍼즐을 교회 이름 넣어 연속 인쇄 · 퍼즐 정답 바로 보기", ""),
    ("01-20", "02-08", "🏠", "설 명절 가정예배", "2월 초",
     [("설 가정예배 순서지", "/flyer/"), ("가족 성경 퀴즈", "/quiz/"), ("설 가정예배 대본", None)],
     "순서지에 교회 로고 · 아래 표시 숨기기", "설 가정예배 대본은 1월 중순에 열 예정이에요"),
    ("02-10", "03-28", "✝️", "사순절·부활절", "2027년 2월 10일 ~ 3월 28일",
     [("사순절 묵상·필사 용지", None), ("부활절 초청 전단지", None), ("부활절 말씀 뽑기", None), ("성경 필사 용지", "/transcribe/")],
     "필사 용지·전단지에 교회 이름과 로고", "사순절·부활절 자료는 2월 초에 열 예정이에요"),
    ("05-01", "05-31", "💐", "가정의 달", "5월",
     [("어버이날 말씀카드", None), ("가정예배 순서지", None), ("말씀카드 만들기", "/cards/make/")],
     "말씀카드 워터마크 없이 · 교회 이름 넣어 일괄 인쇄", "가정의 달 자료는 4월에 열 예정이에요"),
    ("", "", "🧩", "한 해 내내", "연중",
     [("성경 퍼즐", "/list.html"), ("성경 필사 용지", "/transcribe/"), ("성경 암송 챌린지", "/memorize/"), ("10분 모임 키트", "/meeting/")],
     "퍼즐 인쇄·이미지 저장 · 필사 용지 연속 인쇄 · 말씀카드 직접 입력", ""),
]

UNLOCKS = [
    ("⛪", "교회 이름·로고", "말씀카드, 통독표, 활동지, 필사 용지, 행사 전단지에 우리 교회 이름과 로고가 들어가요."),
    ("🐑", "출석판·칭찬판 맞춤 제작", "부서·반·약속·아이 이름을 넣고 2027 출석판과 칭찬판 10칸·30칸을 만들어요."),
    ("📋", "반 명단 한 번에", "최대 60명 명단을 한 번에 생성하고 인쇄물 아래쪽 십자가로세로 표시도 숨길 수 있어요."),
    ("🧼", "표시·워터마크 없이", "말씀카드 워터마크와 전단지 아래쪽 '십자가로세로' 표시를 지울 수 있어요."),
    ("🖨️", "기간 동안 인쇄 무제한", "퍼즐·활동지·카드를 몇 장이든 인쇄하고 이미지로 저장해요."),
    ("⚡", "정답 바로 보기", "퍼즐 정답을 30초 기다리지 않고 바로 확인해요."),
]

FAQ = [
    ("자료는 이용권이 없어도 쓸 수 있나요?", "네. 성극 대본, 예배 순서, 활동지, 전단지 같은 자료는 누구나 무료로 보고 쓸 수 있어요. 이용권은 인쇄물에 교회 이름과 로고를 넣고, 표시와 워터마크를 지우고, 인쇄를 무제한으로 쓰게 해 줘요."),
    ("절기팩은 언제까지 쓸 수 있나요?", f"산 날부터 {PACK_UNTIL_TEXT}(설 연휴)까지예요. 성탄, 송구영신, 새해 통독, 겨울성경학교, 설 가정예배를 한 번에 준비할 수 있어요."),
    ("사순절·부활절까지 쓰고 싶어요.", "3개월 이용권(8,900원)을 고르시면 처음 코드를 넣은 때부터 90일 동안 교회 이름·로고 넣기와 무제한 인쇄를 이어서 쓸 수 있어요. 부서·반·아이 이름을 넣는 출석판·칭찬판 맞춤 제작은 절기팩 기능이라 3개월 이용권에는 들어 있지 않아요."),
    ("교회에서 여러 사람이 써도 되나요?", "같은 교회 안이라면 사무실 컴퓨터와 담당 선생님 휴대폰처럼 여러 기기에 같은 코드를 넣어 쓸 수 있어요. 코드는 기기마다 한 번씩 입력해요."),
    ("절기팩에 부활절 스티커팩도 포함되나요?", "아니요. 교회 절기팩 5,900원에는 출석판·칭찬판 맞춤 제작 기능과 절기 자료가 포함되고, 부활절 어린양 스티커팩은 별도 상품 2,900원이에요. 스티커팩과 성경 색칠북(3,900원)까지 함께 쓰려면 교사용 올인원 패키지 8,900원을 선택해 주세요."),
    ("교사용 올인원 패키지에는 무엇이 들어 있나요?", "교회 절기팩(5,900원)의 모든 기능과 절기 자료에 부활절 어린양 스티커팩(2,900원)과 성경 핵심 사건 색칠북 32장(3,900원)이 더해져요. 따로 사면 12,700원이에요. 절기팩 코드(CRS-S1-), 스티커팩 코드(CRS-E1-), 색칠북 코드(CRS-C1-)를 함께 보내 드려요."),
    ("자동으로 다시 결제되나요?", "아니요. 기간이 끝나면 그대로 끝나고, 자동 결제는 없어요."),
    ("결제는 어떻게 하나요?", "계좌로 입금하고 신청서를 쓰시면, 입금을 확인해 24시간 안에 이메일로 이용 코드를 보내 드려요. 코드는 이용권 안내 페이지의 코드 입력 칸에 넣으면 바로 열려요."),
]


OUT_OF_PACK = {"사순절·부활절", "가정의 달"}


def season_html():
    rows = []
    for st, en, icon, name, when, items, adds, soon in SEASONS:
        tag = ('<span class="cp-tag out">3개월 이용권으로</span>' if name in OUT_OF_PACK else '<span class="cp-tag">절기팩에 포함</span>')
        links = []
        for t, u in items:
            if u:
                links.append(f'<a href="{u}">{esc(t)}</a>')
            else:
                links.append(f'<span class="cp-soon">{esc(t)} <em>준비 중</em></span>')
        soon_html = f'<p class="cp-next">🗓️ {esc(soon)}</p>' if soon else ""
        rows.append(
            f'<div class="cp-row" data-s="{st}" data-e="{en}"><div class="cp-when"><i>{icon}</i><b>{esc(name)}</b><small>{esc(when)}</small>'
            f'<span class="cp-now">지금 시기</span>{tag}</div><div class="cp-what"><div class="cp-links">{"".join(links)}</div>'
            f'<p class="cp-add"><b>이용권으로</b> {esc(adds)}</p>{soon_html}</div></div>')
    return '<div class="cp-cal">' + "".join(rows) + "</div>"


def seller_html():
    if all(SELLER.values()) and REFUND:
        info = " · ".join(f"{esc(k)} {esc(v)}" for k, v in SELLER.items())
        return (f'<div class="r-box cp-legal"><b>판매자 정보</b><p>{info} · '
                '<a href="https://www.ftc.go.kr/www/bizCommList.do?key=5375" target="_blank" rel="noopener">사업자정보 확인</a></p>'
                f'<b>환불 규정</b><p>{esc(REFUND)}</p></div>')
    # 2026-12-12 만두 결정: 사업자 정보 표시는 지금은 하지 않음(수익이 늘면 다시 검토). 비어 있으면 아무것도 안 보임.
    return ''


def buy_html():
    price = f"{PRICE:,}원"
    if BUY_MODE == "link" and BUY_URL:
        how = (f'<a class="r-btn main cp-buy" href="{esc(BUY_URL)}" target="_blank" rel="noopener" data-ga="church_pack_buy" '
               f'data-ga-label="link">{esc(PACK_NAME)} 구매하기 · {price}</a>'
               '<p class="r-note">결제가 끝나면 이용 코드를 이메일로 보내 드려요.</p>')
    else:
        how = (f'<ol class="cp-steps"><li><b>입금</b><span>{(esc(BANK) + " (" + esc(BANK_NAME) + ")") if BANK else "이용권 전용 사업자 계좌 준비 중 (공개 전에 들어갑니다)"}</span></li>'
               f'<li><b>신청서 쓰기</b><span>신청서에서 <b>교회 절기팩 5,900원</b> 또는 <b>교사용 올인원 패키지 8,900원</b>을 골라 주세요.</span>'
               f'<a class="r-btn main cp-buy" href="{FORM_URL}" target="_blank" rel="noopener" data-ga="church_pack_buy" data-ga-label="form">🎫 신청서 쓰기 →</a></li>'
               '<li><b>코드 받기</b><span>입금하고 신청서를 쓰시면 <b>24시간 안</b>에 이메일로 보내 드려요. 절기팩은 CRS-S1- 이용 코드, 올인원은 CRS-S1-·CRS-E1-·CRS-C1- 세 코드예요. <a href="/support.html#code-section">이용 코드 넣는 곳</a> · <a href="/teachers/stickers/easter/">스티커팩 받는 곳</a> · <a href="/teachers/coloring/">색칠북 받는 곳</a></span></li></ol>')
    rows = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in PASSES)
    return (f'<div class="cp-buybox" id="buy"><div class="cp-price"><small>{esc(PACK_NAME)}</small><b>{price}</b>'
            f'<span>지금부터 {esc(PACK_UNTIL_TEXT)}까지 · 출석판·칭찬판 맞춤 제작 · 인쇄 무제한 · 자동 결제 없음</span>'
            f'</div><div class="cp-allinone"><b>🐑 {esc(ALLINONE_NAME)} · {ALLINONE_PRICE:,}원</b><span>교회 절기팩 전체 + 부활절 어린양 스티커팩 + <a href="/teachers/coloring/">성경 핵심 사건 색칠북 32장</a></span><span>따로 사면 12,700원 · 세 코드(S1 + E1 + C1)를 함께 보내 드려요.</span></div>{how}'
            '<p class="cp-have" id="cpHave" hidden></p></div>'
            '<details class="cp-other"><summary>다른 기간 이용권 보기</summary>'
            f'<table class="r-table"><thead><tr><th>기간</th><th>금액</th><th>인쇄</th></tr></thead><tbody>{rows}</tbody></table>'
            '<p class="r-note">모든 이용권에서 교회 이름 넣기·워터마크 없애기·정답 바로 보기가 열려요. 신청 방법은 같아요. '
            '<a href="/support.html#pass" data-ga="church_pack_buy" data-ga-label="support">이용권 안내에서 보기 →</a></p></details>')


CSS = """
 .cp-allinone{margin:12px 0;padding:12px 14px;border:1px solid #e5c46b;border-radius:12px;background:#fff8e6;text-align:left}.cp-allinone b{display:block;color:#725000;font-size:16px}.cp-allinone span{display:block;color:#66563b;font-size:13.5px;line-height:1.6;margin-top:3px}
.cp-hero{background:linear-gradient(135deg,#0b3d73,#1d5fa8);color:#fff;border-radius:18px;padding:24px 20px;margin:6px 0 18px}
.cp-hero h1{color:#fff;margin:4px 0 8px}.cp-hero p{margin:0;font-size:16px;line-height:1.8;opacity:.95;word-break:keep-all}
.cp-hero .k{display:inline-block;background:#ffd43b;color:#5a3d00;font-weight:800;font-size:13px;border-radius:14px;padding:3px 10px}
.cp-cmp{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:12px 0 6px}.cp-cmp figure{margin:0;border:1px solid #d6e4f7;border-radius:14px;overflow:hidden;background:#fff}.cp-cmp img{display:block;width:100%;height:auto}.cp-cmp figcaption{padding:8px 10px;font-size:13.5px;line-height:1.45;color:#33506e}.cp-cmp figcaption b{margin-right:6px}
.cp-un{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:10px 0 6px}
.cp-un div{border:1px solid #dbe6f3;border-radius:14px;padding:14px;background:#fff}
.cp-un i{font-style:normal;font-size:26px}.cp-un b{display:block;color:#0b3d73;font-size:16.5px;margin:4px 0}.cp-un span{font-size:14px;color:#556;line-height:1.6;word-break:keep-all}
.cp-cal{border:1px solid #dbe6f3;border-radius:14px;overflow:hidden;background:#fff}
.cp-row{display:grid;grid-template-columns:170px 1fr;border-top:1px solid #e6edf6}.cp-row:first-child{border-top:0}
.cp-when{background:#f4f8ff;padding:14px;display:flex;flex-direction:column;gap:2px}
.cp-when i{font-style:normal;font-size:24px}.cp-when b{color:#0b3d73;font-size:16.5px;word-break:keep-all}.cp-when small{color:#667;font-size:13px;word-break:keep-all}
.cp-now{display:none;align-self:flex-start;background:#1f8a4c;color:#fff;font-size:12px;font-weight:700;border-radius:10px;padding:2px 8px;margin-top:4px}
.cp-row.now .cp-when{background:#e9f7ef}.cp-row.now .cp-now{display:inline-block}
.cp-row.past{opacity:.55}
.cp-what{padding:12px 14px}
.cp-links{display:flex;flex-wrap:wrap;gap:6px}
.cp-links a,.cp-soon{display:inline-block;border:1px solid #bcd3f0;border-radius:18px;padding:6px 12px;font-size:14px;text-decoration:none;color:#0b3d73;background:#fff}
.cp-links a:hover{background:#f0f6ff}
.cp-soon{border-style:dashed;color:#778;background:#fafbfd}.cp-soon em{font-style:normal;font-size:12px;color:#a06a00;margin-left:2px}
.cp-add{margin:10px 0 0;font-size:14.5px;line-height:1.7;color:#334;word-break:keep-all}.cp-add b{color:#1f8a4c;margin-right:4px}
.cp-next{margin:6px 0 0;font-size:13.5px;color:#8a5a00}
.cp-buybox{border:2px solid #0073e6;border-radius:18px;padding:20px 18px;margin:22px 0;background:#f7fbff;text-align:center}
.cp-price small{display:block;color:#556;font-size:14px}.cp-price b{display:block;font-size:34px;color:#0b3d73;margin:2px 0}
.cp-price span{display:block;font-size:14px;color:#556;margin-bottom:12px;word-break:keep-all}
.cp-buy{background:#0073e6;color:#fff}.cp-wait{background:#dfe6ef;color:#556;cursor:default}
.cp-have{margin:12px 0 0;background:#e9f7ef;border-radius:10px;padding:10px;color:#1f6b3d;font-weight:700}
.cp-tag{display:inline-block;align-self:flex-start;font-size:11.5px;font-weight:700;border-radius:10px;padding:2px 8px;margin-top:4px;background:#fff3cd;color:#7a5200}
.cp-tag.out{background:#eef1f5;color:#667}
.cp-steps{list-style:none;counter-reset:s;padding:0;margin:6px auto 0;max-width:460px;text-align:left}
.cp-steps li{counter-increment:s;position:relative;padding:10px 0 10px 40px;border-top:1px solid #dbe6f3}.cp-steps li:first-child{border-top:0}
.cp-steps li:before{content:counter(s);position:absolute;left:0;top:10px;width:28px;height:28px;border-radius:50%;background:#0073e6;color:#fff;font-weight:800;text-align:center;line-height:28px}
.cp-steps li>b{display:block;color:#0b3d73;font-size:16px}.cp-steps span{display:block;font-size:14.5px;color:#445;line-height:1.7;word-break:keep-all}
.cp-steps .cp-buy{margin-top:8px}
.cp-other{border:1px solid #dbe6f3;border-radius:14px;padding:10px 14px;margin:-8px 0 20px;background:#fff}
.cp-other summary{cursor:pointer;font-weight:700;color:#0b3d73;min-height:36px;line-height:36px}
.cp-legal p{margin:4px 0 10px;font-size:13.5px;line-height:1.8;color:#445}
@media (max-width:640px){.cp-row{grid-template-columns:1fr}.cp-when{flex-direction:row;flex-wrap:wrap;align-items:center;gap:6px}.cp-when small{width:auto}}
"""

JS = r"""
(function(){
  var d=new Date(),md=('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
  function inRange(s,e){if(!s)return false;return s<=e?(md>=s&&md<=e):(md>=s||md<=e);}
  var rows=document.querySelectorAll('.cp-row'),cur=null;
  rows.forEach(function(r){var s=r.dataset.s,e=r.dataset.e;if(inRange(s,e)){r.classList.add('now');if(!cur)cur=r;}});
  try{if(typeof checkAuthStatus==='function'){var u=checkAuthStatus();if(u){var h=document.getElementById('cpHave');
    h.hidden=false;h.textContent='✅ 이미 '+(u.typeName||'이용권')+'을 쓰고 계세요'+(typeof getRemainingText==='function'?' ('+getRemainingText(u)+')':'')+'. 위 기능이 모두 열려 있어요.';}}}catch(e){}
})();
"""


def build():
    desc = ("성탄~설 교회 절기팩 5,900원. 교회 이름·로고, 부서·반·아이 이름을 넣은 2027 출석판·칭찬판, 반 명단 최대 60장 일괄 제작과 절기 자료를 "
            "우리 교회 이름으로 맞춤 제작하세요. 교사용 올인원 패키지 8,900원은 부활절 어린양 스티커팩과 성경 핵심 사건 색칠북 32장까지 포함합니다.")
    ld = br.jsonld(
        {"@context": "https://schema.org", "@type": "Product", "name": "십자가로세로 " + PACK_NAME,
         "description": desc, "url": SITE + PATH, "brand": {"@type": "Brand", "name": "십자가로세로"},
         "offers": {"@type": "Offer", "price": str(PRICE), "priceCurrency": "KRW", "url": SITE + PATH + "#buy",
                    "availability": "https://schema.org/InStock", "priceValidUntil": PACK_UNTIL}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "교회 절기팩", "item": SITE + PATH}]},
        br.faq_ld(FAQ))
    unlocks = "".join(f"<div><i>{i}</i><b>{esc(t)}</b><span>{esc(s)}</span></div>" for i, t, s in UNLOCKS)
    body = f"""<main class="r-wrap">
<div class="cp-hero"><span class="k">성탄~설 교회 절기팩 · 5,900원</span>
<h1>성탄부터 설까지, 우리 교회 이름으로 인쇄하세요</h1>
<p>성탄 성극과 초청 전단지, 송구영신 순서와 새해 말씀카드, 새해 통독표, 겨울성경학교 활동지, 설 가정예배 순서지까지. 겨울 절기 인쇄물을 한 번에 준비하세요.</p></div>
<p class="r-sub">기본 자료는 무료로 볼 수 있어요. 절기팩은 <b>교회 맞춤 출석판·칭찬판 제작과 반 명단 일괄 생성</b>까지 열어 주는 교사용 이용권이에요. 부활절 스티커팩과 성경 색칠북 32장까지 필요하면 8,900원 올인원을 선택하세요.</p>
<a class="r-btn main" href="#buy">가격 보기 ↓</a> <a class="r-btn sub" href="#cal">올해 달력 보기 ↓</a>
<h2>이용권으로 열리는 것</h2>
<div class="cp-un">{unlocks}</div>
<h2>무료와 절기팩, 이렇게 달라요</h2>
<p class="r-p">같은 칭찬판 20칸 양식이에요. 무료로는 교회 이름만 넣을 수 있고, 절기팩으로는 아이 이름·반·약속을 넣고 아래 십자가로세로 표시를 숨겨 인쇄해요. 반 명단을 붙여 넣으면 아이마다 한 장씩 한꺼번에 나와요(최대 60장).</p>
<div class="cp-cmp"><figure><img src="/images/samples/board-free.jpg" width="600" height="849" loading="lazy" alt="무료 칭찬판 견본: 교회 이름만 들어가고 아래에 십자가로세로 표시가 있어요"><figcaption><b class="tag tag-free">무료</b> 교회 이름만 · 아래 표시 있음</figcaption></figure>
<figure><img src="/images/samples/board-pack.jpg" width="600" height="849" loading="lazy" alt="절기팩 칭찬판 견본: 아이 이름 김하늘, 유년부 2반, 약속 '선생님과 간식 파티'가 들어가고 표시가 없어요"><figcaption><b class="tag tag-paid">절기팩</b> 이름·반·약속 넣기 · 표시 숨기기</figcaption></figure></div>
<p class="r-p"><a href="/teachers/stickers/" data-ga="cp_cmp_to_stickers">내 교회 이름으로 칭찬판 미리 보기 →</a></p>
<h2 id="cal">교회 절기 달력: 언제 무엇을 쓰나요</h2>
<p class="r-p">지금 시기는 초록색으로 보여요. 성탄부터 설까지는 절기팩에, 사순절·부활절부터는 3개월 이용권으로 이어서 쓸 수 있어요.</p>
{season_html()}
{buy_html()}
<h2>자주 묻는 질문</h2>
{br.faq_html(FAQ)}
{seller_html()}
<p class="r-note">처음 오셨다면 <a href="/flyer/">교회 행사 전단지</a>, <a href="/c/">교회 초대 QR</a>이나 <a href="/newyear/">송구영신·신년 예배 순서</a>부터 무료로 써 보세요. 이용권 코드는 <a href="/support.html#code-section">이용권 안내 페이지</a>에서 입력해요.</p>
</main>"""
    html = br.page_head("성탄~설 교회 절기팩 5,900원 · 교사용 올인원 8,900원 | 십자가로세로", desc, PATH, ld, extra_css=CSS)
    html += "\n" + body + "\n" + br.tail(JS)
    os.makedirs(os.path.join(ROOT, "church-pack"), exist_ok=True)
    with open(os.path.join(ROOT, "church-pack", "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


def update_sitemap():
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- CHURCHPACK-START -->.*?<!-- CHURCHPACK-END -->", "", s, flags=re.S)
    block = (f"\n  <!-- CHURCHPACK-START -->\n  <url>\n    <loc>{SITE}{PATH}</loc>\n    <lastmod>{bd.TODAY}</lastmod>\n"
             "    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n  <!-- CHURCHPACK-END -->\n")
    open(p, "w", encoding="utf-8").write(s.replace("</urlset>", block + "</urlset>"))


if __name__ == "__main__":
    build()
    update_sitemap()
    print("church-pack: /church-pack/index.html")
