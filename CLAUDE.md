# 십자가로세로 (crossero.com) 작업 메모

정적 HTML 사이트. `build_*.py` 생성기가 페이지를 만들고, main에 푸시하면 Vercel이 배포한다.
매일 GitHub Action(daily-publish.yml, 파이썬 3.12)이 예약된 퍼즐 글을 발행하고 교사 허브·오늘의 말씀·공용 메뉴를 다시 만든다.
공용 메뉴·푸터를 바꾸면 `python3 site_chrome.py`로 모든 페이지에 적용한다. 레이아웃 폭 규칙은 DESIGN_RULES.md.

미리보기용 브랜치 이름은 짧게(20자 이하) 짓는다. Vercel 미리보기 주소 crossero-git-<브랜치>-daniel-kims-projects-88cea75e.vercel.app 이 63자를 넘으면 다른 주소로 줄어들어 이 규칙대로 만든 링크가 열리지 않는다.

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

## 찬양 코드 조옮김 (/worship/chords/) · 찬양 콘티표 (/worship/setlist/) — 2026-12-12 미리보기(feat-chords)
- 생성: `python3 build_worship.py && python3 site_chrome.py`. 조옮김 엔진은 build_worship.CORE_JS(WC: parse·detect·html·text·capos·bridge) 하나를 두 쪽이 같이 씀.
- 저작권 원칙(바꾸지 말 것): 곡·가사·악보·곡별 코드 모음을 싣거나 보관하지 않는다. 곡 검색·곡 목록 DB·서버 저장을 만들지 않는다. 붙여 넣은 글은 코드 줄과 구간 이름만 남기고 가사 줄은 버린다. 예시는 저작권이 끝난 곡이나 직접 만든 진행만.
- 콘티표(2026-12-12 만두 그림대로 다시 짬): '이번 주 ○○ 찬양 준비' → 곡 카드(N번 찬양 · 키 Key / 제목 / 코드 보기 · 악보 · 키 변경) → 곡 사이 전환 코드 → 인도자 메모 → '예배 준비 완료'(링크 복사·글 복사·A4 인쇄).
  - 악보: 사이트는 악보를 올리거나 보관하지 않는다. 인도자가 붙인 https 링크(rel=noopener nofollow ugc)로 원래 있는 곳을 열거나, 기기 사진을 그 브라우저에서만 보여 줌(1400px jpeg로 줄여 localStorage, 공유 링크에서 빠짐).
  - 공유 링크: 주소 #c= 뒤에 base64url JSON {n,d,l,v,c,m,a,s:[[제목,원키,연주키,코드,악보주소]]}. 서버로 안 감. 받은 사람은 보기 전용(키는 자기 화면에서만 바뀜), '내 콘티로 가져와 고치기'로 자기 기기에 저장.
  - 예배 당일 보기(#sLive, 한 곡씩 전체 화면, Wake Lock), 지난 콘티(crs_setlist_hist_v1 10개), 당일 보기 설정 crs_setlist_live.
  - 서버 저장은 build_worship.CLOUD 가 None이면 꺼짐. 켜려면 만두 허락 → Supabase crossero 프로젝트 SQL Editor에서 supabase/crossero_setlists.sql 실행 → CLOUD에 url·publishable 키. 켜면 '서버 저장 없음' 원칙 대신 '제목·키·코드·악보 주소·메모만, 목록·검색 없음, noindex'.
  - 저장 형식 crs_setlist_v1: {id,cloud,name,date,leader,verse,church,lead,songs:[{t,ok,k,src,url,img}],acc,num,fs,logo,brand,done}. 예전 곡별 memo는 lead로 옮김. 조옮김 쪽 '콘티에 담기'는 {t,ok,k,src}를 넣는다.
- #·b 표기: 키의 몇 번째 음인지로 이름을 정함(SPELL), E#·B#·Fb·Cb·겹올림은 피함. 파이썬 note_name()과 JS name()을 같은 규칙으로 유지.
- 이용권: 콘티표 교회 로고·아래 표시 숨기기. 인쇄 횟수 차감 없음.
