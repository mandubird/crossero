# 십자가로세로 (crossero.com) 작업 메모

정적 HTML 사이트. `build_*.py` 생성기가 페이지를 만들고, main에 푸시하면 Vercel이 배포한다.
매일 GitHub Action(daily-publish.yml, 파이썬 3.12)이 예약된 퍼즐 글을 발행하고 교사 허브·오늘의 말씀·공용 메뉴를 다시 만든다.
공용 메뉴·푸터를 바꾸면 `python3 site_chrome.py`로 모든 페이지에 적용한다. 레이아웃 폭 규칙은 DESIGN_RULES.md.

개발 기록은 DEVLOG.md 에 날짜별로 남긴다(무엇을, 왜, 어디를 바꿨는지). 다른 Claude 창·AI 도구도 이 두 파일을 먼저 읽는다.

## 교회 행사 전단지 만들기 (/flyer/) — 2026-12-12 공개
- 생성기 `build_flyer.py` → `flyer/index.html`, QR 이미지 `images/flyer/qr-<행사>.svg`. 고친 뒤에는 `python3 build_flyer.py && python3 site_chrome.py` 순서로 돌린다
  (site_chrome을 안 돌리면 아래쪽 메뉴 CSS가 빠져 링크가 줄글처럼 깨진다).
- 행사 5개: 성탄 축하·초청, 송구영신예배, 신년 특별새벽기도회, 겨울성경학교·수련회(신청서 절취선), 설 가정예배 순서지.
  오늘 날짜를 보고 아직 안 지난 첫 행사가 기본으로 열린다(EVENTS의 until). 행사 추가는 EVENTS에 한 줄.
- 디자인 3종(클래식·모던·포근) × 색 6가지, 크기 A4 / A5 두 장(주보 삽입, A4 가로에 2개) / B4(257×364mm).
- 무료: 모든 행사·디자인·크기, 교회 이름, QR. 이용권(auth.js `checkAuthStatus()`가 값을 주면 = 유효한 후원 코드 입력됨): 교회 로고, 아래쪽 '십자가로세로' 표시 숨기기. 인쇄 횟수는 차감하지 않는다.
- QR은 행사별 사이트 페이지로 연결(utm_source=flyer&utm_campaign=<행사>). 입력 내용은 localStorage `crs_flyer_v1`에만 저장.
- 노출: 홈 NEW 띠(NEW_HOME)·홈 허브 카드·절기 배너(build_verse.season_banner, 11/15~2/7, 홈·말씀 뽑기·오늘의 말씀), 교사 허브 NEW 띠·카드, 푸터 메뉴, 후원 페이지 무료/이용권 목록.
- 서로 오가는 링크: 전단지 아래 '이 행사에 함께 쓰기 좋은 자료'(build_flyer.REL, 고른 행사에 따라 바뀜). 반대로 성탄 퍼즐·성탄 대본 모음(build_christmas, build_dictionary.py로 생성), 송구영신 가이드, 교회 통독 꾸러미, 활동지에서 /flyer/?e=행사 로 연결. ?e= 로 행사를 미리 골라 열 수 있음.
- build_dictionary.py나 build_reading.py를 다시 돌리면 많은 페이지의 날짜(JSON-LD)만 바뀜. 의도한 페이지만 남기고 나머지는 되돌린 뒤 site_chrome.py를 마지막에 실행.
- 다음 후보: 2월 말 사순절·고난주간 특새·부활절(2027-03-28) 행사 추가, 카톡 공유용 이미지 저장, 이용권 전용 디자인 추가.

## 송구영신·신년 예배 자료 (/newyear/)
- 생성: `python3 build_newyear_service.py && python3 site_chrome.py`. 내용은 newyear_service_data.py (kind: order 예배 순서 / reading 개역한글 낭독 / confess 고백문 / skit 스킷, 상상 대사는 True 표시 → ✱).
- 성탄 성극(/christmas/, build_christmas.py, build_dictionary.py가 생성)과 같은 형식과 CSS를 씀. 찬송 번호는 확인한 것만 적기.
- 성경 지도 이미지 확대는 /map-zoom.js (img.zoomable). build_map_page.py, build_routes.py에서 불러옴.

## 성탄~설 교회 절기팩 (/church-pack/) — 2026-12-12 공개
- 생성: `python3 build_church_pack.py && python3 site_chrome.py`. 결제는 기존 흐름(계좌 입금 → 구글 신청서 → 이메일 코드). 계좌·신청서 주소·가격표는 support.html과 같게 유지.
- 코드: auth.js LONG_PASS "CRS-S1-" { until } — 발급한 코드를 ISSUED_LONG_CODES에 적으면 until 날 자정까지 무제한. 다음 절기팩(예: 사순절~부활절)은 같은 방식으로 새 접두어와 until을 더한다.
- 절기 달력은 SEASONS (시작·끝 MM-DD, 주소가 None이면 '준비 중'), 절기팩 밖 칸은 OUT_OF_PACK. 새 자료를 열면 None을 주소로 바꾼다.
- BUY_MODE "form"(기본) / "link"(BUY_URL 결제 링크). SELLER(사업자 정보)·REFUND가 비어 있으면 판매자 정보 칸은 안 보인다. 2026-12-12 만두 결정: 사업자 정보 표시는 지금은 하지 않고 수익이 늘면 다시 검토(전자상거래법 제10조 첫 화면 표시 의무와 매출 기준 없음은 안내함). 넣을 때는 별도 사업용 전화·이메일을 검토.
- 실제 구매 금액은 1천~3천원대(2026-02~12 신청서). 사업자등록·통신판매업 신고가 된 사업자(블루루반)가 있음(2026-12-12 만두). 사업자 세부 정보는 이 공개 저장소에 적지 않는다. 결제 서비스 가입·약관 동의는 대표자 본인이 한다.
- 계좌: 이용권은 사업자(블루루반) 계좌(support.html의 <!--PASS-BANK--> <!--PASS-HOLDER--> 와 build_church_pack.BANK/BANK_NAME, BANK_NAME = 실제 예금주 표시. 구글 신청서 설명의 입금 계좌와 같게), 후원은 김민규 계좌(대가 없음). 1일권은 인쇄 10회. 구글 신청서(편집은 만두 계정)에 절기팩 항목 있음.

## 네이버 블로그 붙여넣기 도우미 (/naver-draft/) — 2026-12-12 미리보기(브랜치 feat/naver-draft-helper, main 미반영)
- 생성: `python3 build_naver_draft.py` → `naver-draft/<날짜-주제>/index.html`. 글 추가는 POSTS에 한 항목(블록: ('text', html) / ('img', 경로, 설명)).
- 왜: 네이버 블로그는 글쓰기 API가 없고(2020-05 종료) 약관상 자동 게시 금지. 통째 복사는 사진이 빠짐. 그래서 '다음 복사'(스페이스바)로 제목→글→사진→…→태그를 하나씩 클립보드에 넣고, 만두가 네이버에서 Cmd+V·발행을 직접 함. 이 페이지는 네이버 화면을 건드리지 않음.
- 검색 제외(noindex,nofollow), 사이트 어디에도 링크하지 않음, sitemap에 넣지 않음. `<nav class="nav">`가 없어 site_chrome.py가 건드리지 않음.
- 링크는 utm_source=naver_blog&utm_campaign=<주제>. 네이버 글은 티스토리 글(blog_drafts/)을 그대로 쓰지 말고 새로 쓸 것(중복 문서).
- 새 캡처 사진은 naver-draft/<slug>/01.png처럼 넣고 블록에 '01.png'로 적음. 조사 근거: github.com/mandubird/mandu-plans plans/naver-blog-automation/
