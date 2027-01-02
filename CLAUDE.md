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

## 송구영신·신년 예배 자료 (/newyear/)
- 생성: `python3 build_newyear_service.py && python3 site_chrome.py`. 내용은 newyear_service_data.py (kind: order 예배 순서 / reading 개역한글 낭독 / confess 고백문 / skit 스킷, 상상 대사는 True 표시 → ✱).
- 성탄 성극(/christmas/, build_christmas.py, build_dictionary.py가 생성)과 같은 형식과 CSS를 씀. 찬송 번호는 확인한 것만 적기.
- 성경 지도 이미지 확대는 /map-zoom.js (img.zoomable). build_map_page.py, build_routes.py에서 불러옴.

## 유튜브 쇼츠 (youtube_shorts_generator/)
- 절기 쇼츠: `generate_season.py` + `season_sets.json`(문제, 제목·설명·태그·고정댓글·예약 시간). 0초부터 문제가 보이는 20초 퀴즈. 자세한 이유는 DEVLOG 2026-12-12.
- 매일 쇼츠(2026-12-13~31): `generate_daily.py` + `daily_sets.json`. 요일마다 같은 형식(일 말씀 빈칸 · 월 퀴즈 · 화 OX · 수 자료 고르기 · 목 말씀 퀴즈 · 금 미니 가로세로 · 토 통독). 1월에 이어 갈 때도 요일 틀은 유지하고 문제만 새로 쓴다. 성경 문장은 data/bible에서 확인하고 쓴다.
- 하루 2편 추가분(2026-12-13~2027-01-15, 08:00 + 1월 20:00): `build_more_sets.py` → `more_sets.json`, `SHORTS_SETS=more python3 generate_daily.py`. 형식 chat(카톡 인사 3개)·images(양띠 이미지 고르기) 추가. 화면 글에 한자·이모지 금지(글꼴에 없음). 자세한 내용 DEVLOG 2026-12-12. 49편 모두 예약 완료(영상 ID: `more_uploads.json`). 2027-01-16부터는 예약된 쇼츠가 없으니 그 전에 다음 묶음을 만든다(08:00·20:00 두 칸).
- 2027-01-16~02-10 35편: `build_feb_sets.py` → `feb_sets.json`, `SHORTS_SETS=feb python3 generate_daily.py`. 새 형식 list(한 장 정리)·reveal(넌센스). OX 문제는 2줄까지. 예약 여부는 DEVLOG 2027-01-02 이후 기록을 볼 것.
- 따로 넣는 소개 쇼츠(낮 12:00 칸): `extra_sets.json` + `SHORTS_SETS=extra python3 generate_daily.py` → output/extra. 첫 편은 어린양 칭찬 스티커(형식 stickers, 그림 assets/stickers/, 2026-12-29 12:00 예약 완료). 업로드하면 yt.video_id를 적고 build_pinned_list.py를 다시 실행. DEVLOG 2026-12-12.
- 끝부분(2026-12-13~): 흰 화면 광고 마무리 없음. 결과 화면 아래 작은 한 줄(`generate_season.end_line`)만. 다시 광고 화면을 넣지 말 것(만두 "끝부분 가볍게").
- 이미 예약된 유튜브 쇼츠 68편(12/13 20:00~1/15 20:00)은 2026-12-13에 스튜디오 편집기 "트림 & 자르기"로 끝 흰 화면 2.5초를 잘라냄(영구, 되돌릴 수 없음). 주소·예약·고정댓글은 그대로. 자세한 건 DEVLOG 2026-12-13 (추가).
- 인스타 릴스(@cros_sero): 유튜브 쇼츠와 같은 영상·같은 시간, 캡션은 `REELS_CAPTIONS.md`(build_reels_list.py). Meta 비즈니스 스위트에서 예약(30일 앞까지). 예약 기록은 DEVLOG 2026-12-13.
- 날짜 사실 확인: 명절·공휴일·절기 날짜는 기억이나 음력 변환 결과로 쓰지 말고, 그해 월력요항(우주항공청·한국천문연구원)과 사이트의 reading/calendar 두 곳에서 요일까지 맞는지 보고 쓴다. 중국 달력 기준 자료는 하루 다를 수 있다(2027 설날: 한국 2/7(일), 중국 2/6). 2026-12-24에 쇼츠 4편을 고친 뒤 추가.
- 퍼즐 퀴즈 쇼츠: `generate_batch.py`(주 3편, shorts_state.json은 만두 맥에만 있음).
- 채널: 만두 Chrome의 구글 계정 안 브랜드 채널 '십자가로세로'. 오호아재·테라스페이스와 채널이 다르니 업로드 전 채널 이름 확인.
- 예약 공개 영상은 공개 전 댓글이 막혀 있어서 고정댓글은 공개 후에 단다. 영상별 고정댓글은 `youtube_shorts_generator/PINNED_COMMENTS.md`(build_pinned_list.py로 생성). 새로 예약하면 다시 생성. 붙여넣기 페이지 틀은 `youtube_shorts_generator/pinned_page.html`(build_pinned_list.py가 읽음). 페이지를 다시 올릴 때 db 선언(pins/{영상ID}, write admin)을 유지할 것. 쇼츠 댓글·설명의 주소는 클릭되지 않으니 고정댓글에는 주소 대신 '십자가로세로 ○○' 검색어를 쓴다(`shorts_lib.pin_without_link`).
- 업로드 설정 기준(오호아재와 같은 형식): 태그 15~20개, 아동용 아님, 연령 제한·유료 프로모션·AI 사용 모두 아니요(실제처럼 보이는 합성 인물·음성을 쓰면 예), 언어 한국어, 카테고리 비영리/사회운동, 댓글 켜짐.
- 지금 예약된 절기 쇼츠 3편(12/14·12/17·12/28 20:00)과 48시간·7일 분석 기준은 DEVLOG 2026-12-12 (추가) 항목.
## 성탄~설 교회 절기팩 (/church-pack/) — 2026-12-12 공개
- 생성: `python3 build_church_pack.py && python3 site_chrome.py`. 결제는 기존 흐름(계좌 입금 → 구글 신청서 → 이메일 코드). 계좌·신청서 주소·가격표는 support.html과 같게 유지.
- 코드: auth.js LONG_PASS "CRS-S1-" { until } — 발급한 코드를 ISSUED_LONG_CODES에 적으면 until 날 자정까지 무제한. 다음 절기팩(예: 사순절~부활절)은 같은 방식으로 새 접두어와 until을 더한다.
- 절기 달력은 SEASONS (시작·끝 MM-DD, 주소가 None이면 '준비 중'), 절기팩 밖 칸은 OUT_OF_PACK. 새 자료를 열면 None을 주소로 바꾼다.
- BUY_MODE "form"(기본) / "link"(BUY_URL 결제 링크). SELLER(사업자 정보)·REFUND가 비어 있으면 판매자 정보 칸은 안 보인다. 2026-12-12 만두 결정: 사업자 정보 표시는 지금은 하지 않고 수익이 늘면 다시 검토(전자상거래법 제10조 첫 화면 표시 의무와 매출 기준 없음은 안내함). 넣을 때는 별도 사업용 전화·이메일을 검토.
- 실제 구매 금액은 1천~3천원대(2026-02~12 신청서). 사업자등록·통신판매업 신고가 된 사업자(블루루반)가 있음(2026-12-12 만두). 사업자 세부 정보는 이 공개 저장소에 적지 않는다. 결제 서비스 가입·약관 동의는 대표자 본인이 한다.
- 계좌: 이용권은 사업자(블루루반) 계좌(support.html의 <!--PASS-BANK--> <!--PASS-HOLDER--> 와 build_church_pack.BANK/BANK_NAME, BANK_NAME = 실제 예금주 표시. 구글 신청서 설명의 입금 계좌와 같게), 후원은 김민규 계좌(대가 없음). 1일권은 인쇄 10회. 구글 신청서(편집은 만두 계정)에 절기팩 항목 있음.
