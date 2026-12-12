# 십자가로세로 (crossero.com) 작업 메모

정적 HTML 사이트. `build_*.py` 생성기가 페이지를 만들고, main에 푸시하면 Vercel이 배포한다.
매일 GitHub Action(daily-publish.yml, 파이썬 3.12)이 예약된 퍼즐 글을 발행하고 교사 허브·오늘의 말씀·공용 메뉴를 다시 만든다.
공용 메뉴·푸터를 바꾸면 `python3 site_chrome.py`로 모든 페이지에 적용한다. 레이아웃 폭 규칙은 DESIGN_RULES.md.

미리보기용 브랜치 이름은 짧게(20자 이하) 짓는다. Vercel 미리보기 주소 crossero-git-<브랜치>-daniel-kims-projects-88cea75e.vercel.app 이 63자를 넘으면 다른 주소로 줄어들어 이 규칙대로 만든 링크가 열리지 않는다.

개발 기록은 DEVLOG.md 에 날짜별로 남긴다(무엇을, 왜, 어디를 바꿨는지). 다른 Claude 창·AI 도구도 이 두 파일을 먼저 읽는다.

## 교회 초대 QR 페이지 (/c/) — 2026-12-12 브랜치 feat/church-page (main 아님)
- 생성: `python3 build_church.py && python3 site_chrome.py`. 보기 화면 스크립트 원본은 church_page_js.py(CHURCH_JS, VIEW_CSS), 절기·견본은 build_church.SEASONS/sample().
- 주소: /c/ 만들기·고치기, /c/<6글자> 교회 페이지(vercel.json rewrites → /c/view/index.html), /c/sample 견본. 고치기 링크 = /c/#e=<주소>.<토큰64>, 열면 주소창에서 지움.
- 저장: Supabase 'crossero' 프로젝트(iorlddiciajmjczjrhxc, 서울, 무료, 만두의 gmail 쪽 Supabase 계정 — 오호플 프로젝트와 별개)의 crossero_church_pages 표 + crossero_church_{create,get,owner_get,update,delete} 함수. 스키마는 supabase/crossero_church_pages.sql(여러 번 돌려도 됨).
  표는 anon이 직접 못 만짐. 토큰은 sha256만 저장. 문제 페이지는 대시보드에서 hidden=true. 함수가 아직 없으면 만들기 화면에 '저장 기능을 준비하고 있어요'가 뜬다.
- 만들기 화면 4단계(① 교회 정보 ② 초대 문구 = build_church.SEASONS, 각 문구에 어울리는 디자인 ③ 디자인 ④ 완성). 디자인 3종은 church_page_js.py DESIGNS·VIEW_CSS(.cv-basic/.cv-xmas/.cv-newface), 데이터 키 d.
- 보기 화면 아래 따라다니는 버튼 줄(.cv-quick): 전화·네이버 지도·카카오맵·카톡. 지도는 주소 검색 링크(유료 API 없음). 빈 칸이면 버튼 없음.
- 관리 비밀번호: supabase/crossero_church_pw.sql(set_pw, pw_login, owner_get has_pw) — crossero 프로젝트에 넣음(2026-12-12). pw_login 성공 = 새 고치기 토큰 발급(예전 링크 무효), 5번 틀리면 30분 잠금.
- 이 휴대폰에서 만든 페이지 목록은 localStorage `crs_church_mine`(토큰 포함), 쓰던 글은 `crs_church_v2`(예전 `crs_church_v1`도 읽음).
- 받지 않는 것: 교인 이름·개인 번호. 링크는 https만, 카톡은 pf.kakao.com·open.kakao.com만.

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

## 성탄 성극 대본 (/christmas/) — 2026-12-12 19편으로 늘려 공개
- 내용: christmas_data.py SCRIPTS(대본), FILTER(slug → 대상 목록, 최소·최대 인원 = 허브의 '우리 부서에 맞는 대본 찾기'), NEW_2026(NEW 표시). 새 대본을 넣으면 FILTER에도 한 줄 꼭 넣는다(없으면 빌드 오류).
- 대상 태그는 5개로 고정: 유치부 / 유년부(초1~3) / 초등부(초4~6) / 청소년(중고등부) / 청년·장년.
- 다시 만들기: build_christmas.render_all만 돌리면 된다(build_dictionary 전체를 돌리면 다른 페이지 날짜가 바뀜). 예: build_dictionary를 import해 head·esc·FOOTER·SITE·OUT·BY_SLUG를 넘겨 render_all 호출 → python3 site_chrome.py.
- 저작권 원칙: 다른 교회·작가·방송·출판 대본은 원문도, 장면 순서를 그대로 따른 각색도 올리지 않는다. 쓸 수 있는 것은 성경 본문(개역한글), 저작권이 끝난 원작(예: 안데르센 1845, 헨리 반 다이크 1895)의 줄거리를 바탕으로 새로 쓴 글, 역사 기록(1818 '고요한 밤')뿐. 찬양 가사는 옛 찬송 제목만 적고 최근 곡 가사는 싣지 않는다.
- 숫자 '19편'이 들어간 곳: build_christmas(자동), build_season, build_church_pack, build_newyear_service, build_flyer, build_map_page(llms.txt)와 그 결과 html. 대본 수가 바뀌면 같이 고친다.

## 성경 읽기표 고르기 (/reading/plans/ 외 3쪽) — 2026-12-12 공개(main, 만두 "올려줘")
- 생성: `python3 build_reading_plans.py && python3 site_chrome.py`. 데이터 reading_plans_data.py (맥체인 365일 영문 원표 MCHEYNE_EN → 한글 라벨·본문 링크, 90일·신약은 절 수 균형 분배).
- 맥체인 표는 공개 자료 두 곳을 대조한 것. 고치지 말고, 고칠 일이 있으면 원 자료를 다시 대조할 것. `python3 reading_plans_data.py`로 빠진 장·절 수 검사.
- 읽기표를 더할 때: PLANS(build_reading_plans.py)에 한 줄, DAYS에 데이터, 페이지 함수 하나, update_sitemap의 urls.

## 성경학교 진행 꾸러미 (/teachers/bible-school/) — 2026-12-12 공개(main, 만두 "올려줘")
- 생성: `python3 build_bible_school.py && python3 site_chrome.py`. 내용은 bible_school_data.py (THEMES: 주제 말씀·공과 3과·퀴즈 10문제, DAY1/DAY2A/DAY2B 진행표, PREP 체크리스트).
- 말씀·퀴즈 정답은 생성 때 BIBLE.csv와 자동 대조(check). 주제를 더할 때도 개역한글 원문 그대로 적고, 퀴즈 정답은 그 절에 실제로 있는 낱말로.
- 찬양 곡·가사는 싣지 않는다(저작권). 수료증 이용권 기능: 명단 일괄 인쇄·로고·표시 숨기기. 무료는 첫 이름 1장.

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


## 인사말·문구 모음 (/greetings/) — 2026-12-12 공개(main, 만두 "올려줘")
- 생성: `python3 build_greetings.py && python3 site_chrome.py`. 문구 greetings_data.py (MSG = (상황 ny/ye, 받는 사람 키들, 말투 p/w/m/f, 문구)), 페이지 설정 build_greetings.PAGES.
- 문구는 모두 직접 쓴다(다른 사이트 문구 금지). ○○ = 이름 자리. 신앙 표시는 받는 사람에 pastor/church 가 있거나 FAITH_STARTS 로 시작하는 문구.
- 말씀(VERSES)은 빌드 때 BIBLE.csv와 대조(틀리면 빌드 오류). 새 구절도 개역한글 원문 그대로.
- 이미지: `GREET_FONT_DIR=<Pretendard 폴더> python3 gen_greeting_images.py` (맥은 글꼴 지정 없이). 그림은 모두 코드로 그림, 외부 사진·무료 이미지 안 씀.
- 이름 칸: ○○가 있으면 그 자리에, 없으면 문구 맨 앞에 '이름님, '(친구·가족·부모님·연인 문구는 '이름, '). 부르는 말로 시작하는 문구('엄마, 아빠,' '목사님,')는 build_greetings.ADDR에 걸려 이름을 안 붙임. 고른 말씀은 카드 아래 .gr-v에 보이고 복사에도 붙음. 브라우저 확인은 jsdom(/tmp에 설치)으로 했음.
- 홈 노출: site_chrome.greet_hero_html()(홈 허브 맨 위 큰 카드, GREET_HERO_WIN 12/1~1/15 한국 시간만), NEW_HOME 첫 줄 = 양띠 이미지, 홈 허브 카드 '💌 인사말 모음'. 1/15 이후 설날 묶음을 열면 카드 주소·문구를 설날로 바꾸고 기간을 설(2027-02-07)까지 늘리는 걸 검토.
- 다음 묶음: 설날(2027-01 공개 목표, 띠 이야기는 설에 더 정확), 생일·기념일, 위로·조문, 직장. OCC/MSG/PAGES/SOON 에 더한다. 2027년 말에는 '2027' 문구와 이미지·VERSES를 다음 해로.

## 송구영신 카운트다운 홍보 띠 (2026-12-12)
- site_chrome.py `cdb_html()`: 모바일은 메뉴 아래 띠, PC(1280px+)는 오른쪽 옆면 카드. `CDB_END_UTC` 이후 JS가 숨김(2027-01-01 0시 KST).
- 제외 페이지: verse/new-year/countdown/, quiet/, play.html, play2.html. 다음 해에는 CDB_END_UTC와 '2027' 문구만 바꿔 재사용.
- 0시가 지나면 띠·카드가 감사 인사(NY_THANKS) + 폭죽(FW_JS)으로 바뀌고 CDB_NY_OFF_UTC(1/2 0시)에 사라짐. 바로 아래 '새해 인사말' 띠·카드(greet_bar_html / greet_side_html, GRB_END_UTC = 1/16 0시)는 0시에 '새해 인사말 보내기'로 바뀜. 미리보기 ?preview=newyear / ?preview=midnight.
- 주의: build_countdown.py를 돌리면 sitemap.xml의 CDOWN 묶음이 지워짐 — 돌린 뒤 sitemap.xml은 되돌릴 것.

## 반응 버튼 (rx.js) — 2026-12-12 브랜치 feat-react (main 아님)
- 설계·원칙: docs/REACTIONS.md. 자유 댓글·답글 만들지 않음, 실제 숫자만, 광고와 연결 금지(만두 규칙).
- 페이지 반응 바는 site_chrome.py RX_SETS(경로 → 묶음)로 붙는다(noindex 페이지 포함, c/·feedback/ 제외). 퍼즐 풀기 화면은 play.html의 <!--RXPLAY--> 블록(퍼즐 완성 칸 안). 새 섹션을 만들면 RX_SETS에 경로를 더하고 site_chrome.py를 돌린다. 인사말 카드는 build_greetings.py가 붙인다.
- 서버: supabase/crossero_rx.sql (Supabase 프로젝트 crossero). 만두 "넣어줘" 전에는 실행하지 않는다. 미리보기는 주소 뒤 ?rxdemo=1.
- 애드센스 점검 목록: docs/ADSENSE_CHECK.md (다음 신청 전에 다시 볼 것).

