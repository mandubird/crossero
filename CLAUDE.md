# 십자가로세로 (crossero.com) 작업 메모

정적 HTML 사이트. `build_*.py` 생성기가 페이지를 만들고, main에 푸시하면 Vercel이 배포한다.
매일 GitHub Action(daily-publish.yml, 파이썬 3.12)이 예약된 퍼즐 글을 발행하고 교사 허브·오늘의 말씀·공용 메뉴를 다시 만든다.
공용 메뉴·푸터를 바꾸면 `python3 site_chrome.py`로 모든 페이지에 적용한다. 레이아웃 폭 규칙은 DESIGN_RULES.md.

## 진행 중: 교회 행사 전단지 만들기 (/flyer/) — 브랜치 feat/church-flyer
- 2026-12-12 첫 버전. 생성기 `build_flyer.py` → `flyer/index.html`, QR 이미지 `images/flyer/qr-<행사>.svg`.
- 행사 5개(지금~2월 기준): 성탄 축하·초청, 송구영신예배, 신년 특별새벽기도회, 겨울성경학교·수련회(신청서 절취선), 설 가정예배 순서지.
  오늘 날짜를 보고 아직 안 지난 첫 행사가 기본으로 열린다(EVENTS의 until).
- 디자인 3종(클래식·모던·포근) × 색 6가지, 크기 A4 / A5 두 장(주보 삽입, A4 가로에 2개) / B4(257×364mm).
- 무료: 모든 행사·디자인·크기, 교회 이름, QR. 이용권(auth.js의 checkAuthStatus): 교회 로고, 아래쪽 '십자가로세로' 표시 숨기기.
- QR은 행사별 사이트 페이지로 연결(utm_source=flyer&utm_campaign=<행사>). 입력 내용은 localStorage `crs_flyer_v1`에만 저장.
- 메뉴 연결: site_chrome.py 푸터 메뉴와 교사 허브 NEW 띠(NEW_TEACH), build_teacher_hub.py '교사를 위한 글' 카드.
- 아직 main에 합치지 않음. 합치기·배포는 만두가 정한다.
- 다음 후보: 2월 말 사순절·고난주간 특새·부활절(2027-03-28) 행사 추가, 카톡 공유용 이미지 저장, 디자인 추가(이용권).
