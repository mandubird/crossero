## 2026-12-24
- 애드센스 재신청 점검(만두 요청, 신청은 안 함). 결과·근거는 비공개 mandu-plans/plans/crossero/2026-12-24-adsense-audit.md. 함께 고친 작은 오류: 퍼즐 글 28쪽 소제목 '열왕기상란?' → '열왕기상이란?'(받침 있는 책 이름, 생성기 auto_publish_with_images.py도 같게. 마스터 글 23쪽은 다른 작업이 고치는 중이라 남겨 둠), 홈의 '성탄절 성극 대본 10편' → 19편(site_chrome.py도).
- 이용권 사는 길목 고치기(만두 '즉시 진행', GPT v3 검토 합의 1번). ① 퍼즐 안내창(play.html·play2.html): 버튼 '후원하고 바로 보기' → '이용권 보기 (1일 1,000원부터)', 이용권 자리(/support.html#pass)로 바로 이동. 후원은 기능을 열지 않으므로 틀린 안내였음. 새 클릭 기록 1개 `popup_to_pass`(label = print·sns·answer, play.html). ② 말씀카드 만들기의 이용권 링크 5곳(build_verse.py·verse/studio.js)을 #pass로. ③ support.html 검색 제목·설명을 화면 제목과 같게('이용권·후원 안내'), 주소는 그대로. ④ 코드 적용 뒤 홈 대신 보던 화면으로 돌아감(auth.js crsSafeBack·crsPassBack, localStorage `crs_pass_back` 7일, 같은 사이트 주소만, 홈·안내 문서 제외). 기존 구매자 저장값 `crossero_donor`의 형식·판정은 그대로(시험: 저장값 글자까지 같음). 다른 창에서 코드를 적용하면 열려 있던 퍼즐의 안내창이 닫히고 표시가 바로 바뀜. ⑤ '후원하면 인쇄가 열린다'는 옛 설명을 이용권으로(about·faq·sunday-school-materials·성탄 퍼즐·교사 퍼즐 4쪽·주보 퍼즐·절기팩, 생성기 원본 포함). ⑥ play2.html에서 무제한 이용권(인쇄 -1)이 '모두 소진'으로 막히던 것 바로잡음.
- 남은 일: 코드 발송 시간 안내(만두 결정 대기).

## 2026-12-23
- 홈 NEW 카드의 무료·유료 표시가 NEW 배지 색(빨강)으로 보이던 것 바로잡음(site_chrome CSS). 실서버에서 인물·지명·퍼즐 글·홈 확인.
- 공통 디자인 정리(만두 '확인 받지말고 다음으로 진행해', 전면 재개발 없이 site_chrome 공용 CSS 중심): ① 버튼·카드 — 색·모서리 토큰(:root), 주요/보조 버튼(.btn-main/.btn-sub, 기존 r-btn·m-btn·vbtn.sub 같은 모양), 링크 카드 모서리 14px·여백·글자 크기 통일, 키보드 초점 테두리. ② 색상 — 공용 CSS의 비슷한 파랑·회색을 토큰으로(36곳), 사전 CSS 회색·제목색 정리. ③ 모바일 메뉴 — 640px 이하는 5묶음(홈·말씀·성경공부·퍼즐·퀴즈·교사), 누르면 아래로 펼침(MNAV). PC 메뉴 그대로. ④ 무료·유료 표시 — .tag-free/.tag-paid/.tag-preview, 홈·교사 허브 NEW 카드(NEW_TAG), 칭찬판 고르기(무료/절기팩), 색칠북 무료 표시, 절기팩 비교 그림. 규칙은 DESIGN_RULES.md. 주소·SEO·무료 기능·구매자 권한 변경 없음.
- 페이지 간 연결(만두 '이어서 개발 진행하자'): ① 성경사전 render_activities — 인물 → 관련 사건 색칠하기(그 사건 글에 이름이 2번 이상 나오는 것, 최대 2개)·성경 인물 퀴즈(퀴즈에 나오는 인물만)·첫 본문 활동지(/worksheet/?b=&c=&vf=&vt=), 사건 → 활동지, 지명 → '이곳에서 일어난 사건'. 123쪽, 기존 .cards 모양, 새 배너 없음. ② 퍼즐 글 261쪽·퍼즐 풀이 화면 → 교사 자료 한 줄(site_chrome teach_html, 책 이름으로 시작하는 글은 그 책 활동지로). ③ 색칠북 → 올인원·부활절 스티커팩·칭찬 스티커·교사 허브 링크(build_coloring). data-ga: dictionary_to_coloring(기존), dictionary_to_quiz, dictionary_to_worksheet, place_to_event, puzzle_to_worksheet/teachers/coloring, coloring_to_*.
- 옛 절기팩 코드 끔(만두가 구매자에게 새 코드 메일 보낸 뒤). 서버 확인: 옛 절기팩·옛 관리자 코드는 '유효하지 않음', 새 절기팩 코드는 2/28까지 정상. 공개 기록에 남은 판매 코드 중 아직 열리는 것은 1월 초에 끝나는 1개월권 3개뿐.
- 절기팩 구매자 1명 이용기간 연장(만두 '2월 말까지'): 새로 보낸 절기팩 코드만 2027-02-28까지(서버 until_at, 3/1 0시 KST). 기능·권한 그대로. 안내 메일이 다른 주소로 가서 그동안 못 썼을 수 있어서. 옛 코드는 만두가 새 메일을 보낸 뒤 끔.
- 화면 정리(site_chrome.py): 홈·교사 허브 NEW 표시는 앞 3개만(NEW_MAX), 나머지는 '새로 나온 자료 더 보기'로 접음. 달려가노라·온쉼 홍보는 주제 맞는 쪽에만(PILGRIM_PATHS 사전·지도·성경 본문 / ONSUIM_PATHS 묵상·모임·오늘의 말씀, 약 800쪽 → 363쪽), 모바일 떠 있는 알약은 1개만, 알약이 있으면 모바일 후원 마스코트 숨김, 이용권 사용 중이면 후원 마스코트 숨김.
- 유료 견본: 절기팩 페이지에 '무료와 절기팩, 이렇게 달라요'(실제 칭찬판 20칸 양식으로 그린 전/후 그림, gen_pack_samples.py → images/samples/board-free·pack.jpg). 후원 페이지 이용권 신청에 교회 이름 넣은 말씀카드 견본 3장(기존 images/cards/church-sample-*). data-ga cp_cmp_to_stickers, pass_sample_click, pass_sample_to_studio.
- 송구영신 보완: 새해 말씀뽑기에 '2027 성경 통독표' 안내 상자 추가(build_season.py, data-ga season_to_reading2027). 카톡 공유 이미지 3장 새로 그림(gen_og_newyear.py → images/og/newyear-guide·countdown·service.png) → 진행 가이드·카운트다운·예배 순서(/newyear/ 13쪽) og:image 교체(생성기 3곳도 같게). sitemap은 4쪽 lastmod만.
- 이용권 보안 마무리(만두 '시작'): 공개 기록에 남은 판매 코드 중 관리자 코드는 새 코드로 바꾸고 옛 코드 끔, 절기팩 구매자용 새 S1 코드 발급(같은 끝날 2/8, 옛 코드는 만두가 새 코드를 메일로 보낸 뒤 끔), 1개월권 3개는 1월 초 끝나므로 그대로. 새 코드는 저장소에 적지 않음. auth.js 하루 한 번 재확인 보완: 코드 없는 저장값은 지우고, 확인 시각이 미래면 다시 확인.
- 1월 전 추가 작업 6가지(이용권 보안 검수, 공통 디자인, 페이지 간 연결, 송구영신 SEO, 유료 미리보기, 교사 체험단)를 저장소·배포 사이트·서버와 대조 → SCOPE_2026-12-23.md(이미 있음/고칠 것/새로 할 것, 12/31 전·1월 순서). 코드 변경 없음, 보안 세부 내용은 공개 문서에 적지 않음.
- 이용권 코드 확인을 서버로 옮김(만두 "코드 목록 옮기자"). auth.js에서 코드 63개 삭제 → Supabase crossero_passes(해시만)·crossero_pass_redeem·crossero_pass_issue(운영자 전용). 발송 기록 있는 9개 + 관리자 코드만 옮김(발송일 기준 기간), 안 판 코드·발송 기록 없는 옛 코드는 폐기. 하루 한 번 저장값 재확인(가짜 값 삭제). 칭찬판 맞춤 권한 판정에 kind 추가.
- 검수: SQL(anon 역할)로 정상·만료·폐기·관리자 응답 확인, anon은 표·발급 함수 접근 불가 확인. 미리보기(pass-srv)에서 Chrome으로 코드 적용→배지·리다이렉트, 가짜 저장값 자동 삭제, 관리자 코드로 칭찬판 맞춤 칸 열림 확인.

## 2026-12-22
- P0 마무리(만두 승인): ① GA4 이벤트를 Clarity에도 같은 이름으로(ga-events.js crsTrack), 중복 3곳 정리(rx.js Clarity 직접 호출, 통독 오늘 분량 버튼 이중 기록, 교회 상자 무료 인쇄는 season_print_all_click label church_box) ② 구매 흐름 이벤트 product_view·checkout_start·entitlement_activated(auth.js·색칠북·스티커팩) ③ 운영자 제외 ?internal=1·관리자 코드 기기 ④ 교사 허브 순서: 검색→3문항 도우미→소개→새 자료 띠→대상별 ⑤ 절기 말씀뽑기 결과 버튼: 꾸미기·카드 저장·공유 + '다른 형식·책갈피' 접기.
- ANALYTICS_BASELINE_2026-12-22.md(Clarity 30일·3일·히트맵·서치콘솔·판매 기준선), REVIEW_SPEC 갱신(최종 결정·일정·P0 결과·이용권 보안 설계·측정 정의).
- 스티커 페이지(/teachers/stickers/) 이용권 안내를 실제 권한(S1 절기팩·올인원, H6·Y1 6개월·1년)에 맞춤(만두 '수정해놔'). 첫 문단 '이용권(24시간 1,000원)' → '교회 절기팩(5,900원)이나 6개월·1년 이용권', 잠긴 판 미리보기 워터마크 '미리보기 · 이용권' → '미리보기 · 절기팩', 만들기 영역·FAQ(출석판)에 '6개월·1년 이용권으로도 열려요' 추가, 하단 '개역한글(BIBLE.csv)' → '개역한글 본문'. 권한 로직·주소·무료 기능은 그대로. build_stickers.py → teachers/stickers/index.html, sitemap.xml(lastmod).
- 다른 AI의 점검 의견·「고도화 개발명세서 v2.0」을 저장소와 대조 → REVIEW_SPEC_V2_2026-12-22.md(이미 있음/고칠 것/새로 만들 것, P0~P2 계획). 측정은 GA4 data-ga 이벤트가 이미 있어 새로 만들지 않음.
- 사이트 점검(만두 요청). Clarity 30일: 방문 2,874·사용자 약 2,250·재방문 15%, 유입 네이버 약 1,280 > 구글 441 > 빙 139. 많이 본 쪽: 새해 말씀뽑기 495, 말씀 265, 홈 184, 성탄 대본 181, 성탄 말씀뽑기 178. 서치콘솔 28일: 클릭 391·노출 1.52만, 검색어 1위 '말씀뽑기'. 신청서 11건(대부분 1일·7일·1개월권). 유료 교사 상품 쪽은 상위에 없음.
- 그래서 송구영신 전에 새해 말씀뽑기(/verse/new-year/) 뽑기 버튼 바로 아래에 교회용 상자(#church)를 넣음: '말씀카드 124장 무료 인쇄'(기존 #vprintall을 누름), '사진 카드로 예쁘게·교회 이름 넣기'(/verse/#church-print), 이용권 안내(1일 1,000원부터)와 진행 가이드 링크. build_season.py(new-year만).
- '후원하시면 워터마크/교회 이름' 문구를 '이용권(1일 1,000원부터)이 있으면'으로 바꿈(2026-12 후원·이용권 분리 반영): build_season, build_verse, build_cards, build_newyear_guide, church_samples와 해당 html.


## 2026-12-19 성경 핵심 사건 색칠북 32장 + 올인원 8,900원 + 칭찬판 절기팩 전용 (미리보기 브랜치 coloring)
- 만두 결정: 색칠북 3,900원, 교사용 올인원 8,900원에 포함, 1일·7일·1개월 이용권으로는 못 쓰게. 노아의 홍수만 무료, 나머지는 썸네일 + 자물쇠. 설명에 '성경에서 가장 중요한 사건 32개'를 넣고 홍보 문구 보강.
- 그림: ChatGPT가 만들고 Claude가 장마다 성경 본문 대조 검수(32장). 인쇄용은 potrace 벡터화 + A4 300dpi(비공개 mandu-plans tools/coloring-pack).
- 잠금: 부활절 스티커팩과 같은 AES-GCM + keys.json 방식, 코드 CRS-C1-XXXX-XXXX-XXXX(teachers/coloring/pack.js). 한 장씩 인쇄 + 32장 전체 PDF.
- 연결: 성경 사전 사건 32쪽 '색칠하기' 버튼, 교사 허브 NEW 띠, 후원 페이지 가격표, 절기팩·스티커 페이지 올인원 안내.
- 칭찬판·출석판 맞춤 출력: 어떤 이용권이든 → S1·H6·Y1 코드만(build_stickers.py). 무료 20칸은 그대로.
- 교사 가이드 32장(만두 '올려줘' 때 요청): coloring_guides.py. 오늘의 말씀(개역한글 원문), 들려줄 이야기, 그림에서 찾아보기, 질문 3개, 오늘의 한 마디, 기도, 20분 수업 순서, 오려 주는 말씀 띠, 교사 참고. 그림 인쇄 때 함께 인쇄. 가이드 32장 PDF 렌더로 모두 한 장에 들어가는 것 확인.
- 확인: 로컬 크롬에서 색칠북 코드 열기(32장), 무료 인쇄, M1 코드로 칭찬판 이름 칸 잠김·S1로 열림.
- 달력: 아이폰 인쇄에서 사진이 검게 나옴(만두 제보, 크롬은 정상). 사진 img를 decoding=sync + decode() 뒤 인쇄로 바꾸고, 아이폰(html.ios)에서는 같은 사진을 .cal-top 배경으로 인쇄(img는 숨김). 아이폰에서 다시 확인 필요.
- 유료 인쇄 전체 점검(2026-12-19 만두 요청). 크롬 PDF로 퍼즐(play)·칭찬판·수료증·진행표·달력 12달·전단지·활동지·필사·말씀카드(한 장·여러 장)를 인쇄해 봄.
  · 모든 페이지 인쇄물 위에 사이트 메뉴(.nav)가 찍히고 그 때문에 빈 2쪽이 생기던 문제: 2026-12-15 site_chrome의 `.nav{display:flex!important}`가 인쇄 숨김(nav{display:none!important})을 이김 → site_chrome CSS에 `@media print{.nav,.subnav,.playinfo{display:none!important}}`. 퍼즐 정답쪽 아래 '이용 안내'(.playinfo)가 3쪽으로 넘치던 것도 같이.
  · 필사 용지가 늘 빈 2쪽까지 나오던 문제: 페이지 밖(bottom:-8mm)에 고정한 .tr-pfoot 때문 → 인쇄에서 뺌(장마다 .tr-foot에 표시 있음).
  · 아이폰 대비: print() 직후·afterprint에서 인쇄 영역을 지우던 곳(퍼즐 play/play2, 칭찬판, 성경학교, 달력, 절기 말씀)을 crsPrint로 바꿈 — 데스크톱처럼 인쇄 창이 막고 있으면 바로, 아이폰처럼 바로 돌아오면 화면을 다시 만질 때 정리.
  · 말씀카드(verse/studio.js) 한 장·여러 장 인쇄를 숨긴 iframe에서 페이지 안(#vsPrintBox) 방식으로 바꿈. 이 페이지의 `body *{visibility:hidden}` 인쇄 규칙 때문에 인쇄 칸에 visibility:visible도 넣음(색칠북에도 같은 안전장치).
- 색칠북 인쇄 오류 수정(만두 아이폰 제보): 숨긴 iframe에서 print()를 부르던 방식이 아이폰 사파리에서 바깥 페이지 전체(6쪽)를 인쇄함. 인쇄할 쪽을 페이지 안 #cbPrint에 넣고 html.cbp일 때 @media print로 나머지를 숨기는 방식으로 바꿈(build_coloring.printJob). 인쇄 뒤 화면을 다시 만지면 원래대로. 크롬 PDF로 무료 2쪽·가이드만 1쪽·장면 2쪽·가이드 32쪽 확인.
- 색칠북 카드 본문 표시를 그림 장면에 맞게 고침(사전 첫 본문을 그대로 쓰던 15곳: 여리고 수 2→6장, 오순절 행 1→2장, 탄생 눅 1→2장, 소돔 창 18→19장 등). coloring_data.SCENES 4번째 값.
- main 공개(2026-12-19 만두 '올려줘'). 구글 신청서도 Claude가 만두 Chrome에서 수정: 색칠북 3,900원 항목 추가, 올인원 8,900원·구성 수정(게시 주소 확인).
- 남은 일: 기존 올인원 구매자 1명에게 색칠북 선물 코드 발송(만두).

## 2026-12-19 공개 auth.js에서 구매자 이름 제거 (main)
- 왜: auth.js는 crossero.com/auth.js로 누구나 열 수 있는 공개 파일인데, 발송 메모에 구매자 실명이 적혀 있었음(만두 "이름정리부터").
- 한 것: 발송 메모를 `// [발송] 날짜`만 남김, 코드↔이름 기록은 비공개 mandu-plans/tools/passes/issued.txt로 옮김. CLAUDE.md·DEVLOG의 실명도 뺌. 코드 자체·검증 방식은 그대로(이용자 영향 없음).
- 한계: GitHub 옛 커밋에는 이름이 남아 있음(기록 지우기는 하지 않음).
- CLAUDE.md에 S1 코드 만드는 방법 추가: 12-15 올인원 판매 때 미리 만든 S1 코드가 없어서 ChatGPT가 새로 만들었음. S1은 미리 만들면 공개 JS에서 바로 쓸 수 있으므로 팔 때마다 만든다.
- 다음: 코드 확인을 Supabase(crossero 프로젝트)로 옮기는 작업(만두 "순차적으로").

## 2026-12-19 남아 있던 절기팩 옛 가격(5,000원) 표기 정정 (main)
- 왜: 12-15 가격 개편(절기팩 5,900원) 뒤에도 전단지 잠금 안내와 교사 허브 NEW 띠에 '5,000원'이 남아 있었음(Claude 점검 중 발견).
- 바꾼 파일: build_flyer.py, flyer/index.html, site_chrome.py(NEW_TEACH), teachers/index.html.
- 같은 점검에서 확인한 보안 상태(변경 없음, 만두 결정 대기): auth.js에 미사용 D1/W7/M1 코드 전체와 S1 발급 코드가 공개됨, checkAuthStatus는 localStorage만 믿음, 발송 메모에 구매자 실명이 공개 JS에 남아 있음. E1 스티커팩은 암호화 방식이라 해당 없음.

## 2026-12-15 교회 절기팩·교사용 올인원 상품 정책 개편 (main)

- 결정: 교회 절기팩 5,900원 / 교사용 올인원 패키지 6,900원 / 부활절 어린양 스티커팩 단독 2,900원.
- 절기팩 5,900원에는 교회 맞춤 제작 6가지(부서·반, 약속·아이 이름, 2027 출석판, 칭찬판 10·30칸, 최대 60명 일괄 생성, 십자가로세로 표시 숨기기)와 기존 절기 자료를 포함한다.
- 올인원 6,900원은 절기팩 전체와 부활절 어린양 스티커팩 PDF·PNG를 포함한다. 기본 절기팩에는 스티커팩을 무료 증정하지 않는다. 스티커팩 단독은 2,900원.
- 기본 어린양 칭찬 스티커 12종과 칭찬판 20칸 빈 판 무료 정책은 유지한다(유료 부활절 스티커팩과 구분).
- 2026-12-15 올인원 구매자 1명은 기존 S1 + E1 코드 쌍으로 올인원 혜택을 특별 제공. S1 발급 주석을 발송 완료로 정리하고, E1 비공개 발급 기록을 올인원 제공으로 명확히 함. E1은 keys.json에 실제 활성 상태인지 암호화 키 해제로 확인.
- 바꾼 파일: build_church_pack.py, church-pack/index.html, support.html, build_stickers_easter.py, teachers/stickers/easter/index.html, teachers/stickers/index.html, auth.js, CLAUDE.md; 비공개 mandu-plans/tools/easter-pack/codes.txt.
- 기존 HTML/CSS와 S1/E1 코드 형식은 유지. S1 코드가 공개 auth.js에 노출되는 기존 보안 한계는 해결하지 않았으며, 서버 측 인증으로 이전할 별도 과제로 기록.
- 구글 신청서는 만두가 직접 수정 예정이며 GitHub에서는 변경하지 않음.

# 개발 기록 (DEVLOG)

새 기록을 위에 추가한다. 형식: 날짜 · 무엇을 · 왜 · 바꾼 파일.

## 2026-12-13 인사말 '이모티콘 사용' 설정 공개(main, 만두 "이거 왜 안했어?" = 올려 달라는 뜻) — 12-12 미리보기 브랜치 greet-emoji
- 계기: 만두 "새해 인사말 모음에 이모티콘 사용 설정이 있어서, 사용으로 되어 있으면 문장 끝에 포인트로 자동으로 붙게 하자"(아이폰 이모티콘 화면 캡처 첨부).
- 만든 것: 받는 사람·말투·길이 아래에 '이모티콘 안 함 / 사용 😊' 버튼. 허브(/greetings/)의 '많이 고르는 문구' 위에도 있음. 고른 값은 이 휴대폰에 저장(localStorage crs_greet_emo, 기본 '안 함' = 지금과 같음). 복사 버튼은 보이는 글자 그대로 복사.
- 붙이는 방식(greetings_emoji.py): 1~2문장 문구는 마지막 문장, 3~4문장은 첫 문장과 마지막 문장에만(너무 많지 않게). '.'로 끝나면 마침표 대신(…받으세요🙏), '!' '?'는 뒤에(…보자!🤗). 문장 끝 낱말에 맞춰 고르고(감사→🙏/🥰/💛, 건강→🍀, 따뜻·추위→🧣, 연말→🎄, 양껏→🐑, 기도→🙏, 월급→💰 등), 직장상사·거래처·목사님께는 차분한 것만(UP_OK). 한 문구에 같은 이모티콘 두 번 안 씀. 어색한 것은 FIX에 직접 지정.
- 쓰지 않는 것: 🙂(비꼬는 느낌), 😏, 🧧·🎍(중국·일본 설 장식), 👌. 모두 아이폰·안드로이드·카톡 기본 이모티콘.
- 화면 구조: 문장 끝 <span class="gr-e" data-e="🙏" data-p=".">.</span> — HTML에는 문장부호만 있고(검색 결과에 이모티콘이 섞이지 않음) greet.js가 설정에 따라 글자를 바꿈. 버튼은 .gr-chips가 아니라 .gr-sw(거르기 코드가 aria-pressed를 지우지 않게).
- feat-react(반응 버튼, main 아님)와 겹침: 둘 다 build_greetings.py의 card()·JS를 고침. 이 브랜치는 card()의 return 줄과 doCopy를 건드리지 않아서 합칠 때 충돌이 작다. 나중에 합친 브랜치는 build_greetings.py를 다시 돌릴 것.
- 바꾼 파일: greetings_emoji.py(새), build_greetings.py, greetings/greet.js, greetings/*.html(9쪽).
- 확인: jsdom으로 켜기·끄기, 이름 칸과 함께 복사, 거르기 버튼을 눌러도 설정이 유지됨. 문구 108개 이모티콘 결과를 모두 눈으로 검토.

## 2026-12-13 칭찬 스티커 페이지 유료화 강화 (main 반영)
- 왜: 만두 "지금은 너무 무료로 풀려있어서 유료화를 더 강화하고 싶어". 새던 길: ① 빈 판 PDF 4종(칭찬판 10·20·30칸, 2027 출석판)을 받아 몇 장이든 인쇄 ② 첫 이름만 바꿔 한 장씩 계속 인쇄 ③ 이용권 코드가 공개 auth.js에 그대로 ④ 이용권 여부를 localStorage만 보고 판단.
- 결정(Claude 제안): 1월 3일 새 반 시작 전에 꼭 필요한 2027 출석판을 유료 쪽으로. 스티커 12종과 칭찬판 20칸은 무료로 남겨 검색 유입과 맛보기를 지킴. 값은 새로 만들지 않고 기존 이용권(24시간 1,000원부터)·절기팩(5,000원)으로 연다.
- 바꾼 곳: build_stickers.py(무료 판 p20만, 하루 3장 제한, 잠긴 판 워터마크·안내 상자·구매 버튼, 설명·요약·FAQ 글, --assets에서 10·30칸·출석판 PDF 안 만듦), teachers/stickers/index.html, sitemap.xml, 빈 PDF 3개 삭제(praise-board-10/30, attendance-2027).
- 확인: jsdom으로 무료(20칸 3장 후 잠김, 출석판 인쇄 막힘·워터마크)와 이용권(출석판 2명 2장, 워터마크 없음) 동작.
- 미리보기 후 만두 수정(같은 날): "칭찬판에는 … 유료부터는 부서와 이름을 쓸 수 있도록" → "교회만". 무료 칭찬판 20칸은 교회 이름만, 부서·반·약속·아이 이름은 이용권부터. 하루 3장 제한은 이름이 없어지면서 뺌. "바로 실서버에 올려줘"로 main 반영.
- 남은 일: ③④ 서버 확인은 만두 결정 대기(CLAUDE.md 참고).

## 2026-12-12 절기팩에 부활절 어린양 스티커팩 포함
- 결정: 만두가 Claude 의견에 맡김 → 절기팩(5,000원) 구매자는 포함, 1일·7일·1개월 이용권 코드로는 안 열림. 절기팩 값어치가 같은 값에 커지고, 싼 이용권이 스티커팩 판매를 깎지 않게.
- 방식: 절기팩 코드(CRS-S1)는 발급하면 공개 auth.js에 적혀 누구나 볼 수 있어서, 그걸로 파일을 열면 잠금이 사라짐. 그래서 절기팩을 팔 때 E1 코드를 하나 더 같은 메일로 보내기로 함(암호화 파일·keys.json은 그대로).
- 바꾼 곳: build_church_pack.py(구매 칸 '덤' 표시, 코드 받기 단계, FAQ 한 개), build_stickers_easter.py(구매 칸 안내, FAQ, S1 코드를 넣으면 'E1 코드를 넣어 주세요' 안내). CLAUDE.md 발급 방법에 절기팩 줄 추가.
- 신청서: 구글 신청서 선택지에 '부활절 어린양 스티커팩' 추가(Claude가 만두 Chrome에서). 옛 미리보기 브랜치 feat-easter-stk 삭제.
- 실수와 고침: 첫 배포에서 절기팩 페이지 구매 칸의 입금·신청서 단계가 몇 분 동안 '{how}' 글자로 보였음(f-string 빠짐) → 바로 고쳐 다시 배포, 실제 사이트에서 확인. 부활절 페이지의 '목록에 없으면 남기는 말에' 문구는 항목이 생겨서 뺌.

## 2026-12-12 부활절 어린양 스티커팩 공개·판매 (2,900원, 코드로 내려받기)
- 계기: 만두 결정 "공개 및 판매하는 것 그리고 이용권 코드를 넣게 하는 방식으로 하자". 가격은 앞서 제안한 2,900원.
- 만든 것: /teachers/stickers/easter/ 판매 페이지(12종 견본, 입금·신청서·코드 받기 3단계, 코드 넣기 칸, 내려받기 3개), pack.js(브라우저에서 코드로 파일 키 풀기), 암호화 파일 f/e40.bin·e22.bin·epng.bin과 keys.json(코드 30개), 견본 그림, 공유 이미지 images/og/stickers-easter.png.
- 왜 이렇게: 저장소가 공개라서 '숨긴 주소'나 저장소 안 코드 목록으로는 막을 수 없음. 그래서 파일 자체를 암호화하고, 원본·그림 코드·코드 목록은 비공개 mandu-plans에만 둠. 서버 설정(환경 변수)이 필요 없어 만두가 Vercel에서 할 일이 없음.
- 확인: 빈 코드·다른 형식(CRS-M1-…)·틀린 CRS-E1 코드는 거절, 맞는 코드는 열리고 40mm PDF(138KB, %PDF) 받아짐(jsdom + Node 웹크립토).
- 연결: 무료 스티커 페이지 '함께 쓰면 좋은 자료' 첫 카드, llms.txt, sitemap(EASTER-STK 구간).
- 정하지 않은 것: 절기팩(5,000원) 구매자에게 포함할지, 기존 이용권 코드로도 열지 — 만두 결정 대기. 구글 신청서에 '부활절 어린양 스티커팩' 항목 추가는 만두(신청서 편집 권한).
- 바꾼 파일: build_stickers_easter.py·easter_pack_data.py(새), teachers/stickers/easter/(새), images/stickers/easter/(새), images/og/stickers-easter.png, build_stickers.py, teachers/stickers/index.html, llms.txt, sitemap.xml, CLAUDE.md.

## 2026-12-12 어린양 칭찬 스티커 공개(main, 만두 👍 '공개할까요?'에 동의)
- feat-stickers를 main에 합침 → https://crossero.com/teachers/stickers/ 공개.
- 공개 전 정리: '더 많은 어린양 스티커(절기·성경 인물·퍼즐)를 준비하고 있어요' 문구는 정해진 계획이 아니라서 뺌. '써 보신 선생님, 어땠나요?' 안내는 반응 버튼이 실제로 보일 때만 나오게 함(서버 SQL 전에는 버튼이 숨겨져 안내만 남는 걸 막음).
- 정하지 않은 것: 3,900원 단독 팩은 만들지 않음. 실물 시트는 만두 판단으로 접고 디지털만(절기 스티커팩 2,900원 제안, 결정 대기 — mandu-plans plans/goods/2026-12-12-lamb-praise-stickers.md).
- 바꾼 파일: build_stickers.py, teachers/stickers/index.html.

## 2026-12-12 어린양 칭찬 스티커 12종 + 선생님 자료실 (/teachers/stickers/) — 미리보기 브랜치 feat-stickers
- 계기: 만두가 "칭찬스티커 개발하자", 이어서 방향을 줌 — 스티커를 상품이 아니라 선생님이 매주 쓰는 교육 도구로. 기준 캐릭터는 만두가 보낸 2027 어린양 그림, 6종류(칭찬·기도·말씀·참여·사랑·출석), 디지털 먼저, 12종으로 선생님 3~5명 시험, 무료 칭찬판으로 십자가로세로와 연결.
- 만든 것: 스티커 12종(종류마다 2개, 표정·동작·소품이 다름), A4 PDF(40mm 24개 / 칭찬판 칸용 22mm 70개), 투명 PNG 24장(글자 있음·없음, zip), 칭찬판 10·20·30칸, 2027 출석판(주일 52칸, 설날·부활절 등 표시), 페이지에서 이름 넣어 인쇄.
- 바꾼 문구(이유): '적극적으로 참여했어요' → '발표했어요!'(40mm에 읽히는 길이, 아이가 아는 말), 참여 2번째는 매주 있는 '찬양했어요', 말씀 2번째는 '성경 퍼즐 완성!'(퍼즐을 끝낸 아이에게 주는 십자가로세로 연결 고리), 출석 2번째는 새친구가 왔을 때 쓰는 '새친구 환영해요!', 사랑 2번째는 '친구와 나눴어요'.
- 시기: 2027년 첫 주일 1/3 = 새 반 시작, 1월 겨울성경학교. 그래서 출석판을 2027년 주일 날짜로 만들고 성경학교 꾸러미에서 연결.
- 연결: 교사 허브 카드·NEW 띠, 성경학교 꾸러미 '함께 쓰면 좋은 자료', llms.txt, sitemap(STICKERS 구간). 반응 버튼 자리(teach) — rx.js는 feat-react와 같은 파일.
- 바꾼 파일: build_stickers.py·lamb_art.py·stickers_data.py·sticker_svg.py(새), teachers/stickers/(새), images/stickers/(새), images/og/stickers.png, rx.js, build_teacher_hub.py, teachers/index.html, build_bible_school.py, teachers/bible-school/index.html, site_chrome.py(NEW_TEACH), llms.txt, sitemap.xml, CLAUDE.md.
- 확인한 것: PDF 6개 모두 A4(595×842pt), 글꼴 Pretendard 포함. 페이지에서 판 고르기·이름·반·'다 모으면'·인쇄 상자 동작(jsdom).
- 확인 못 한 것: 실제 프린터·스티커 라벨지 인쇄 크기, 휴대폰 사파리 인쇄.

## 2026-12-12 새해 0시 폭죽을 더 화려하게 — 공개(main, 만두 👍 '올릴까요?'에 동의)
- 만두 의견: 폭죽이 밋밋함, 새해 첫날이니 카카오톡 축하 폭죽처럼 화려하게. 카카오 그림·코드는 쓰지 않고 직접 새로 만듦.
- site_chrome.FW_JS(crsFireworks(ms)) 새로 작성: 화면이 잠깐 어두운 밤하늘처럼 어두워지고(투명도 0.6, 끝나면 서서히 밝아짐), 처음에 폭죽 3개(PC 5개)가 한꺼번에 터지며 양쪽 아래에서 꽃가루 대포, 위에서는 색종이가 계속 내림. 이후 0.3~0.5초마다 1~3개씩(솟아오르는 로켓 + 바로 터지는 것), 중간쯤 한꺼번에 4~6개 터지는 '피날레'와 꽃가루 대포 한 번 더.
- 폭죽 모양 4가지: 국화(두 가지 색), 고리(안쪽 반짝임), 금빛 버들(천천히 떨어지며 반짝), 하트. 'lighter' 합성으로 겹치면 밝게 빛남.
- 휴대폰(짧은 변 700px 미만)은 입자 상한 950개, PC 1900개. 화면 비율(devicePixelRatio)은 2까지만. 소리 없음, 화면 클릭 막지 않음(pointer-events:none). 끝나면 캔버스 스스로 지움.
- 움직임 줄이기 설정: 움직이는 효과 없이 색종이·🎆 그림만 2초쯤 보였다가 사라짐.
- 같은 FW_JS를 카운트다운 페이지(build_countdown, __FW__)도 씀 → 두 곳 같이 바뀜. 미리보기 ?preview=midnight(10초 뒤 0시), ?preview=newyear.
- 같은 날 고침(만두 "문구도 넣자고 한거였는데 왜 뺀거야"): 감사 문구는 위쪽 띠·옆 카드에만 있었는데 새 폭죽의 어두운 화면(캔버스 z-index 9999)에 가려 안 보였음. 가운데 큰 카드(crsNyCard, z-index 10000)를 새로 띄움: '🎉 2027년 새해' / '2027년 새해를 맞게 해주신 하나님께 감사드립니다.' / '새해 복 많이 받으세요' / '💌 새해 인사말 보내기'(→ /greetings/new-year/). 첫 폭죽 1.3초 뒤 서서히 나타나고, 폭죽이 끝나도 × 를 누를 때까지 남음(반투명 남색 카드라 밝은 화면에서도 읽힘). crsFireworks(ms, 1)로 부르면 카드도 뜸 — 홈 등 모든 페이지(cdb_html)와 카운트다운 페이지 둘 다. 움직임 줄이기 설정이면 바로 보임.
- 확인: 가짜 캔버스로 프레임을 그림 파일로 뽑아 휴대폰·PC 화면 모양 확인, jsdom으로 홈 블록·카운트다운 페이지 오류 없음·캔버스 자동 삭제 확인.

## 2026-12-12 카운트다운 아래 '새해 인사말' 배너 + 1월 1일 0시 폭죽·감사 인사
- 만두 요청: 카운트다운 카드 밑에 '새해 인사말 모음' 배너, 0시가 되면 폭죽 + "2027년 새해를 맞게 해주신 하나님께 감사드립니다." + '새해 인사말 보내기', 1월 1일 24시까지 켜 두기.
- site_chrome.cdb_html(path): PC는 오른쪽 옆면에 .cdb-side 묶음(위 카운트다운 카드, 아래 인사말 카드 .grb-card), 휴대폰은 카운트다운 띠 바로 아래 얇은 인사말 띠(.grb). 인사말 페이지(/greetings/) 안에서는 인사말 띠·카드 없음. 닫기는 각각 따로(sessionStorage cdbOff / grbOff).
- 시간: 0시(CDB_END_UTC) 전 카운트다운 → 0시가 되면 새로고침 없이(1초마다 확인) 띠·카드가 감사 인사로 바뀌고 폭죽(FW_JS, 캔버스, 소리 없음, 동작 줄이기 설정이면 생략), 인사말 띠·카드는 '새해 인사말 보내기'로 바뀜. 카운트다운 띠·카드는 1/2 0시(CDB_NY_OFF_UTC)에 사라지고, 인사말 띠·카드는 1/15까지(GRB_END_UTC, 1/16 0시에 사라짐). 1월 1일 중 페이지를 처음 열 때도 폭죽 한 번(탭마다 1회, nyFw).
- 미리보기: 아무 페이지 주소 뒤 ?preview=newyear(0시 지난 모습), ?preview=midnight(10초 뒤 0시로 바뀌는 모습).
- 카운트다운 페이지(build_countdown.py): 0시 화면에 감사 인사 줄(.cd-thx), '💌 새해 인사말 보내기' 버튼, 폭죽(지켜보던 사람은 15초, 0시 뒤에 연 사람은 6초). ?preview=newyear 추가. build_countdown을 돌리면 sitemap의 CDOWN 묶음이 지워지는 문제가 있어 sitemap.xml은 되돌림(다음에 고칠 것).
- 확인: jsdom으로 평소 / preview=newyear / preview=midnight(10초 뒤 자동 전환·폭죽) 상태 확인.

## 2026-12-12 인사말·문구 모음 공개(main) + 이름·말씀 미리보기 + 홈 노출
- 만두 "올려줘"로 feat-greetings를 main에 합침.
- 만두 화면 확인에서 나온 문제: 이름을 넣고 말씀을 골라도 카드에 안 보임(○○ 없는 문구는 이름이 들어갈 자리가 없었고, 말씀은 복사할 때만 붙었음).
  - 고침: 이름을 넣으면 ○○ 없는 문구 맨 앞에 '이름님, '(부모님·가족·친구·연인 문구는 '이름, ') 붙여 카드에 바로 보이고 그대로 복사됨. '김 부장님'처럼 님까지 쓰면 님이 두 번 붙지 않게 함.
  - '엄마, 아빠,' '목사님,'처럼 부르는 말로 시작하는 문구는 이름을 붙이지 않음(build_greetings.ADDR 정규식 → 카드 data-pre=""). 이름 칸 아래 안내 한 줄.
  - 고른 말씀은 각 카드 아래 회색 줄(.gr-v)로 바로 보이고, 복사 때도 같이 붙음.
- 홈 노출: site_chrome.greet_hero_html() — 홈 허브 맨 위 큰 카드(양 이미지 + '2027 새해 인사말 모음'), GREET_HERO_WIN 12/1~1/15(한국 시간) 밖에는 스크립트가 지움. 홈 NEW 띠 첫 줄은 '양띠 새해 인사 이미지 5종'(/greetings/new-year/images.html)로 바꿔 겹치지 않게, 홈 허브 카드에 '💌 인사말 모음' 추가.
- 확인: jsdom으로 이름·말씀 넣고 카드 표시·복사 문자열 확인, WeasyPrint로 홈·인사말 휴대폰 폭 확인.

## 2026-12-12 인사말·문구 모음 (/greetings/) — 미리보기 브랜치 feat-greetings (main 아님, 만두 '올려줘' 기다리는 중)
- 계기: 만두가 연말·새해·명절·경조사 인사 문구를 받는 사람별로 골라 복사하는 기능과 2027 양띠 이미지를 요청. 무료로 운영(검색으로 일반 방문자를 데려오는 입구).
- 첫 묶음 범위: 2027 새해 인사 74개 + 12월·연말 인사 34개 = 108개(모두 직접 씀, 다른 인사말 사이트 문구를 옮기지 않음), 양띠 이미지 5종, 검색 의도별 페이지.
  다음 묶음(설날 2027-01, 생일·기념일, 위로·조문, 직장)은 greetings_data.OCC/MSG + build_greetings.PAGES 에 더한다. 허브의 '준비 중' 칸 = SOON.
  안 한 것: 댓글·'응원 한마디' 게시판, Supabase, 광고·유료 기능(만두·코디네이터 결정).
- 페이지 9쪽: /greetings/ 허브, /greetings/new-year/ (받는 사람·말투·길이 거르기 전체), /greetings/year-end/ (12월·연말),
  /greetings/new-year/{boss,client,parents,friends,church}.html, /greetings/new-year/images.html.
- 기능: 문구나 '복사'를 누르면 복사(클립보드, 안 되면 예전 방식). 보내기 기능 없음. '받는 분 이름' 칸에 쓰면 문구 속 ○○ 자리에 들어감(localStorage crs_greet_name).
  '말씀 한 줄 붙이기'(개역한글 9구절, 빌드 때 BIBLE.csv와 대조)를 고르면 복사할 때 문구 아래에 붙음. 주소 ?to=boss&tone=p&len=s 로 미리 고를 수 있음.
  GA 이벤트: greet_copy(label=문구 id), greet_filter, greet_img_save, greet_img_share, greet_nav, greet_related, greet_hub.
- 페이지 이름은 검색어 조사 기준: 키자드(네이버 검색량 표) 기준 12월인사말·연하장·송년회인사말·새해인사말 순으로 많음 → '12월·연말 인사말', '새해 인사말', '모바일 연하장' 표현을 제목·설명에 씀.
  네이버 자동완성은 이 환경에서 막혀 확인 못 함.
- 이미지: gen_greeting_images.py 가 직접 그림(외부 사진 없음). 1080×1350 세로 jpg + 540px 미리보기, og 이미지 images/og/greetings.jpg.
  귀여운 양(빨간 목도리 = 정미년 붉은 양), 양떼 언덕 해돋이, 근하신년 카드, 눈 내린 새 아침(애가 3:23), 목자와 양(시 23:1). 띠는 음력 설(2027-02-07) 기준이라는 안내를 페이지에 넣음.
  이 컴퓨터(클라우드)에서는 Pretendard 글꼴(OFL, npm pretendard)로 그렸음: GREET_FONT_DIR=<폴더> python3 gen_greeting_images.py. 맥에서는 글꼴 지정 없이 AppleSDGothicNeo. 한자는 글꼴에 없어 안 씀.
- 연결: 공용 푸터 '말씀·묵상'에 '💌 새해·연말 인사말', 홈 NEW 띠 맨 앞, 송구영신 카운트다운 아래 링크, 송구영신 진행 가이드 버튼, /newyear/ 위쪽 버튼, llms.txt(build_map_page.py), sitemap(GREETINGS 구간).
- 바꾼 파일: greetings_data.py·build_greetings.py·gen_greeting_images.py(새), greetings/*, images/greetings/*, images/og/greetings.jpg, site_chrome.py, build_countdown.py, build_newyear_guide.py, build_newyear_service.py, build_map_page.py,
  verse/new-year/countdown/index.html, verse/new-year/guide/index.html, newyear/index.html, llms.txt, sitemap.xml, CLAUDE.md, 공용 푸터가 들어간 전체 html(site_chrome).
- 확인 못 한 것: 아이폰 사파리에서 '저장' 버튼 동작(길게 눌러 저장 안내를 붙임), 카톡 안 브라우저에서 복사·공유.

## 2026-12-12 교회 초대 QR 공개 (feat/church-page → main, 만두 "올려줘")
- main에 합침(오늘 main에 먼저 들어간 성경학교·읽기표·후원 오리·카운트다운 띠와 함께). DEVLOG 겹침만 손으로 풀었고 나머지는 자동 병합.
- QR·공유·고치기 링크 주소를 location.origin 대신 https://crossero.com 으로 고정(build_church.py SITE). 이유: 만두가 미리보기에서 만든 QR을 찍으니 vercel.app 미리보기 주소로 감.
- 링크 넣은 곳: 전체 메뉴 '퍼즐·교사 자료'에 📱 교회 초대 QR, 새 자료 띠(교사·홈)에 한 칸씩, 교사 허브 카드, 절기팩 성탄절 자료 줄과 첫 안내 문장, 전단지 QR 체크 아래 안내.
- 바꾼 파일: build_church.py, site_chrome.py, build_teacher_hub.py, build_church_pack.py, build_flyer.py, 생성된 페이지들(메뉴 한 줄씩).
- /mission/(feat/mission-qr)은 합치지 않음(보류).
- 실서버 확인(만두 Chrome): crossero.com/c/ 새 4단계 화면·견본 정상, 시험 페이지 만들어 저장 → 보이는 주소 crossero.com/c/<주소>, 고치기 링크 https://crossero.com/c/#e=…, QR을 브라우저 BarcodeDetector로 읽으니 https://crossero.com/c/<주소>(견본 QR도 crossero.com/c/sample). 방문자 페이지 성탄 디자인·전화 버튼 정상. 시험 페이지 지움(get null), 브라우저 목록·초안도 지움. /teachers/·/church-pack/·/flyer/·홈에 /c/ 링크 확인.

## 2026-12-12 교회 초대 QR: 4단계 만들기 + 디자인 3종 + 방문자 버튼 + 관리 비밀번호 (브랜치 feat/church-page, main 아님)
- 왜: 만두 검토 "기능은 좋은데 페이지 제작 도구 느낌, 입력칸이 길다, 디자인이 하나, 방문자에게 지도·길찾기·전화가 필요, 수정 링크를 잃어버리면 어떻게 다시 찾나". 성탄 전에 쓸 것만 함(미니 홈페이지·주보·헌금·구독·통계는 안 함).
- 만들기 화면: 긴 입력칸 → 4단계(① 교회 정보: 이름·예배 시간·주소·전화, 카톡은 접어 둠 ② 초대 문구: 주일예배·새가족 환영·성탄절·새해·부활절·주일학교·추수감사, 고른 뒤 고쳐 쓰기, 말씀·행사는 접어 둠 ③ 디자인: 우리 교회 글로 그린 미리보기 3개, 기본일 때만 색 5가지, 링크는 접어 둠 ④ 완성).
  문구를 고르면 어울리는 디자인이 따라옴(성탄절→성탄, 새가족 환영→새가족). 디자인을 직접 고르면 그 뒤로는 유지. 이름 없이 다음으로 못 감. 위쪽 단계 버튼으로 오갈 수 있음.
- 완성 단계: QR·주소, QR 그림 저장(업체용 PNG), 인쇄용 이미지 저장(1080×1350 PNG, 디자인 색·교회 이름·QR·예배 시간 두 줄, 카톡·캔바용), 링크 복사, 열어 보기, 카드 10장·A4 포스터 인쇄.
  고치기 링크 상자를 크게: "카톡으로 나에게 보내기"(휴대폰은 공유 창 → 카카오톡 나와의 채팅, 컴퓨터는 복사 + 안내), "고치기 링크 복사". 카카오 SDK·앱 등록은 쓰지 않음.
- 교회 페이지(보기 화면): 디자인 키 d = basic | xmas(진초록 머리·눈 점·금색 별) | newface(살구색 둥근 머리·'처음 오신 분, 환영해요' 배지). 예전 페이지(d 없음)는 basic.
  화면 아래에 따라다니는 버튼 줄(position:sticky): 📞 전화 걸기(tel:) · 🗺️ 네이버 지도 · 🧭 카카오맵 · 💬 카톡 문의. 빈 칸이면 그 버튼은 없음.
  지도는 주소로 검색하는 링크(map.naver.com/p/search/…, map.kakao.com/link/search/…)라 유료 지도 API가 없다. 좌표가 없어서 길찾기 화면으로 바로 가지는 못하고, 지도가 열린 뒤 '길찾기'를 한 번 누르게 안내함.
- 관리 비밀번호(가입 없이 다시 찾기): supabase/crossero_church_pw.sql (2단계, 만두 "넣어줘" 뒤 같은 날 crossero 프로젝트 SQL Editor에서 실행 = Success).
  칸 3개(pw_hash bcrypt / pw_fails / pw_locked_until) + 함수 set_pw(주소, 고치기토큰, 비밀번호)·pw_login(주소, 비밀번호) + owner_get 이 has_pw 도 돌려줌.
  pw_login 이 맞으면 새 고치기 토큰을 발급(예전 고치기 링크는 그때부터 무효). 5번 연속 틀리면 그 페이지는 30분 잠금(고치기 링크는 계속 됨). 틀린 주소·비밀번호 없음·틀린 비밀번호는 모두 같은 답(null).
  만들기 화면 위쪽 '이미 만든 페이지가 있나요?'에서 주소+비밀번호로 들어옴. 함수가 없으면 '곧 열려요'만 보이고 나머지는 그대로 동작.
- 확인: 로컬 PostgreSQL 16에 두 SQL을 두 번씩 넣고 anon으로 시험(짧은 비밀번호 거부, 틀린 토큰으로 못 정함, bcrypt $2a$08 저장, 보기 함수·표 직접 읽기로 비밀번호 안 나감, 비밀번호로 들어오면 예전 토큰 무효·새 토큰 동작, 5번 틀리면 locked, 잠겨도 고치기 링크로 수정됨).
  jsdom 47개 항목(단계 이동, 문구→디자인 연동, 버튼 숨김, 저장, 공유, 인쇄, 비밀번호 정하기·로그인·예전 링크 무효, 위험한 글, 예전 데이터) 통과.
- 같은 날 비밀번호 SQL을 실제 crossero 프로젝트에 넣음(만두 "넣어줘"). anon 권한: set_pw·pw_login·owner_get·get true, hash false, 표 직접 읽기 false, pw 칸 3개 생김.
  미리보기(window.CH.rpc)에서 시험 페이지 2개로 확인: 비밀번호 전 저장·고치기 정상(has_pw false), 짧은 비밀번호 pw_rule, 틀린 토큰 false, 정하기 true,
  보기·owner_get 어디에도 해시 안 나옴, 틀린 비밀번호·없는 주소 null, 맞으면 새 토큰(예전 토큰 owner_get null), 5번 틀린 뒤 맞는 비밀번호 = locked, 잠긴 동안 고치기 링크로 수정 true.
  화면: 잠김 문구 정상, 주소+비밀번호로 들어오면 '들어왔어요'+새 링크 안내+4단계 완성 화면. 375px 폭(iframe)으로 만들기 1·3·4단계, 견본, 방문자 페이지 확인.
  시험 페이지 2개 지움(틀린 토큰 삭제 false 확인), 표 0행. 브라우저에 남은 시험용 내 페이지 목록·초안도 지움.
- 바꾼 파일: church_page_js.py, build_church.py, c/index.html·c/view/index.html·c/church.js(생성), supabase/crossero_church_pw.sql(새), CLAUDE.md.

## 2026-12-12 교회 초대 QR 페이지 (/c/) — 브랜치 feat/church-page 미리보기, main 아님 (만두 '올려줘' 기다림)
- 무엇을: 교회 이름·예배 시간·주소·문의 전화만 바꾸면 교회 초대 페이지(crossero.com/c/<6글자>)와 QR이 생기는 도구. 인쇄 뒤에도 같은 QR로 내용을 고친다.
  절기 6개(언제나 초대·성탄·새해·사순절부활절·주일학교성경학교·추수감사)를 고르면 인사말·말씀(개역한글)이 바뀜. 행사 알리기, 카톡 채널, 링크 1개, 색 5개는 선택.
  저장 뒤: 초대 카드 10장(90×50mm) 인쇄, A4 포스터, QR 그림 PNG 저장(물티슈·현수막 업체, 캔바용), 고치기 링크(카톡 공유), 몇 번 열렸는지, 지우기.
- 왜: 조사(mandu-plans plans/church-qr/2026-12-12-placement-research.md) 결과 — 매주 주보는 무료 주보 앱이 차지, 비어 있는 곳은 '교회 밖 사람에게 건네는 종이'(전도지·초대 카드·전도 물티슈·주일학교 부모 안내).
  그 종이는 한 번 찍으면 못 바꾸니 '고칠 수 있는 고정 QR'이 핵심. 만드는 사람(작은 교회 목사·전도사·교사)이 휴대폰만으로, 아이디 없이 쓰게 함.
- 저장: Supabase, 십자가로세로 전용 프로젝트 'crossero'(iorlddiciajmjczjrhxc, 서울, 무료 플랜, 만두의 gmail 쪽 Supabase 계정). 처음엔 오호플 프로젝트에 넣을 생각이었으나 그 프로젝트가 다른 계정에 있어 새로 만듦(만두 선택). 표·함수 이름은 모두 crossero_ 로 시작. SQL은 supabase/crossero_church_pages.sql.
  방문자는 표를 직접 못 읽고 못 씀(RLS 켜고 정책 없음 + 권한 회수). 함수 5개(create/get/owner_get/update/delete)로만 드나듦. 고치기 토큰 64글자는 sha256만 저장. 한 시간에 새 페이지 30개까지.
  교인 개인정보는 받지 않음(교회가 공개하려는 정보만). 링크는 https만, 카톡은 pf.kakao.com·open.kakao.com만. 보기 화면은 noindex·no-referrer, 글은 textContent로만 넣음. 신고는 /feedback/, 숨기기는 대시보드에서 hidden=true.
- 주소: vercel.json rewrites 로 /c/<6글자> → /c/view/index.html. /c/sample 은 서버 없이 견본.
- 확인: 로컬 PostgreSQL 16에 SQL을 두 번 넣고 anon 권한으로 시험(직접 읽기·쓰기 거부, 틀린 토큰 고치기·지우기 실패, 이름 없음·너무 김·배열 거부, 31번째 생성 'busy', 숨긴 페이지 안 보임).
  jsdom으로 만들기→저장→인쇄 2종→고치기→보기→다른 기기에서 고치기 링크→틀린 토큰→견본→없는 주소→스크립트 넣기 시도→지우기 흐름을 진짜 SQL 함수에 붙여 확인.
- 같은 날 Supabase 연결: 만두가 crossero 프로젝트를 만들고(DB 비밀번호는 만두만 앎) SQL을 SQL Editor에서 실행. anon 권한 확인 = 표 직접 접근 false, RLS true, check·hash 함수 false, 나머지 5개 true.
  church_page_js.py 의 SB 주소·publishable 키를 새 프로젝트 것으로 바꿈(publishable 키는 브라우저용 공개 키라 저장소에 둬도 됨; secret 키는 어디에도 안 씀).
  미리보기에서 진짜 저장 시험: 만들기(6글자 주소·64글자 토큰) → 보기 → 틀린 토큰 고치기 false → 고치기 true → 보기 화면 반영 → 틀린 토큰 지우기 false → 지우기 true → 다시 보기 null. 표 직접 읽기·hash 함수는 401. 시험 페이지 2개 모두 지움(남은 줄 0).
- 아직 안 한 것: 절기팩·이용권과 묶기(무료/유료 선은 만두 결정), 사진 넣기, 실제 휴대폰 스캔·인쇄 확인, 홈·교사 허브·전단지 연결.
- 같은 날 고침 (만두 피드백 "시각적으로 뭘 하라는 건지 모르겠다, QR이 먼저 보이고 전도 물티슈 같은 예시 그림"): 만들기 화면 맨 위에 첫 화면 구역을 넣음.
  찍을 수 있는 진짜 견본 QR(/c/sample) → 찍으면 열리는 휴대폰 화면 → 전도 물티슈 라벨·초대 카드·전단지·현수막 목업 4개(직접 그린 CSS, 남의 사진 없음, 목업 속 QR도 같은 견본 QR) → 3단계 안내 → '지금 만들기' 버튼. 입력 칸은 그 아래.
  같은 문제가 /mission/(브랜치 feat/mission-qr, 보류)에도 있음 — 다시 열면 같은 방식으로 첫 화면에 예시를 먼저 둘 것.
- 바꾼 파일: build_church.py(새), church_page_js.py(새), c/index.html·c/view/index.html·c/church.js(생성), c/qrcode.js(MIT, mission과 같은 것), supabase/crossero_church_pages.sql(새), vercel.json(rewrites), sitemap.xml(CHURCHPAGE 구간), CLAUDE.md.

## 2026-12-12 송구영신 카운트다운 홍보 띠 + 카운트다운 숫자 색 고침 — 2026-12-12 main에 합쳐 공개 (만두 👍, 브랜치 cd-banner)

만두 요청: 카운트다운 때까지 오른쪽에 따라다니는 배너 또는 메인에만 12월 31일까지 노출. 위치는 알아서.

- 위치 결정: 휴대폰(1279px 이하)은 아래 양쪽 구석이 이미 순례길·기도실 알약(왼쪽)과 후원 오리(오른쪽)로 차 있어, 떠 있는 버튼을 하나 더 두면 본문을 가린다. 그래서 메뉴 바로 아래 얇은 띠(본문을 가리지 않고 스크롤과 함께 올라감). PC(1280px 이상)는 왼쪽 순례길 카드와 짝을 이루는 오른쪽 옆면 카드(fixed, top 248px, 후원 오리 아래).
- 페이지: 메뉴가 있는 거의 모든 페이지(검색으로 들어오는 첫 화면이 대부분 본문 페이지라 메인에만 두면 덜 보임). 제외: 카운트다운 페이지 자신, /quiet/(묵상), play.html·play2.html(게임). 인쇄 때 숨김.
- 남은 시간이 1초마다 줄어듦. 2027-01-01 00:00 KST(Date.UTC(2026,11,31,15)) 이후에는 JS가 아예 보여 주지 않음. × 누르면 그 탭(세션)에서는 다시 안 보임(sessionStorage cdbOff).
- 클릭 측정: data-ga="countdown_banner_click", 라벨 top_bar / pc_right.
- 카운트다운 숫자 버그: 숫자(h1.cd-time)가 공용 /dictionary/style.css의 h1 색(#16324f, 남색)을 받아 남색 배경에 거의 안 보였다. build_countdown.py의 .cd-time에 color:#fff 추가.
- 바꾼 파일: site_chrome.py(cdb_html, CSS, apply), build_countdown.py, 생성된 HTML 전체(site_chrome.py 실행 결과).
- 내년에 다시 쓸 때: site_chrome.py의 CDB_END_UTC 연도와 문구 '2027'만 바꾸면 된다. 안 쓸 때는 apply()의 CDB 블록을 지우고 site_chrome.py 실행.

## 2026-12-12 후원 오리(오른쪽 마스코트) 고침 — 2026-12-12 main에 합쳐 공개 (만두 '올려줘', 브랜치 fix-duck)

만두 제보: 성경퀴즈·통독 페이지에 후원 오리가 안 보이고, '후원 ❤️' 글씨를 누르면 후원 페이지로 안 가고 오리 그림을 눌러야만 간다.

- 원인 1: `.peek`(오리 링크) 전체가 `pointer-events:none`이고 그림만 `auto`라서 말풍선 글씨는 눌리지 않았다. → `site_chrome.py` CSS의 `.peek-b`에 `pointer-events:auto;cursor:pointer` 추가. 이제 글씨와 그림 모두 /support.html로 간다.
- 원인 2: 각 생성기 CSS에 `.peek,.pg-pill,.pg-side{display:none!important}`가 있어 일부 화면에서 오리를 일부러 숨기고 있었다. → `build_quiz.py`, `build_reading.py`(성경 본문·달력·교회 꾸러미·전단지·암송·필사·활동지가 이 CSS를 같이 씀), `build_meeting.py`에서 `.peek`만 빼서 오리는 보이게 했다. 순례길 카드(.pg-pill/.pg-side)는 그대로 숨김.
- 일부러 계속 숨기는 곳: `/quiet/`(1분 쉼 묵상, 깜빡이는 말풍선이 묵상을 방해), `/verse/new-year/countdown/`(전체 화면 카운트다운). 인쇄할 때는 모든 화면에서 숨김.
- 생성기를 다시 돌리지 않고 같은 문자열을 HTML에서도 바꾼 뒤 `site_chrome.py`만 돌렸다(날짜 변경 없음). 생성기를 다시 돌려도 결과는 같다.

## 2026-12-12 성경 읽기표 고르기 (/reading/plans/, /reading/mcheyne/, /reading/90days/, /reading/nt/) — 2026-12-12 main에 합쳐 공개 (만두 '1번 2번 하자' → '올려줘', 브랜치 feat/reading-plans)
- 무엇을: 1년 1독(기존)·맥체인·90일·신약 하루 1장을 비교하고 두 가지 질문(통독 경험·하루 시간)으로 골라 주는 페이지와, 읽기표 3개(날짜별 전체 표, 오늘 분량, 날짜별 체크, 시작일 바꾸기, A4 인쇄, 이용권이면 교회 이름 인쇄). 각 줄을 누르면 개역한글 본문(/bible/?b=&c=, 장 안 절 범위면 vf·vt)으로 간다.
- 왜: 블로그 「나는 크리스천입니다」의 2010년대 인기 중심이 읽기표 글(약 15편)이었고, 지금 crossero는 1년 1독 한 가지 순서만 있음. 12월 말~1월이 가장 찾는 때라 12/26 전 공개 목표. 근거: mandu-plans plans/blog/2026-12-12-crossero-service-picks.md
- 맥체인 데이터: 1842년 원본(저작권 문제 없음)을 옮긴 공개 자료 두 곳(github speric/mcheyne-api plan.json, willswire/mcheyne PlanConstants.swift)을 365일 × 4곳 모두 대조 — 범위가 모두 같고 표기만 다름('12:22ff' / '12:22-51'). 개역한글 장·절 수 검사 통과, 모든 장이 빠짐없이 들어감(구약 1번, 신약·시편 2번). 시편은 '편'으로 표기. reading_plans_data.py 맨 아래 __main__ 으로 다시 검사 가능.
- 90일·신약: 개역한글 절 수로 직접 나눔(장을 자르지 않음). 90일은 하루 311~375절(평균 345, 약 13장), 신약은 260장 하루 1장.
- 기록: localStorage crs_plan_<id>_v1 {start, d:{일차:날짜}}. 서버 저장 없음.
- 검색: 질문형 제목·'결론부터' 요약·FAQPage·Article·BreadcrumbList JSON-LD, sitemap READPLANS 구간, llms.txt 3줄.
- 노출: /reading/ 허브 카드(NEW), 공용 푸터 '📋 성경 읽기표 고르기'(그래서 site_chrome으로 전체 html 푸터가 바뀜), 절기팩 달력 '새해 성경 통독' 칸.
- 바꾼 파일: reading_plans_data.py(새), build_reading_plans.py(새), reading/plans·mcheyne·90days·nt/index.html(새), build_reading.py, build_church_pack.py, site_chrome.py, llms.txt, sitemap.xml, 푸터가 들어간 전체 html(푸터 한 줄).
- 다시 만들 때: python3 build_reading_plans.py && python3 site_chrome.py
- 확인 못 한 것: 실제 프린터 인쇄, 아이폰 사파리 인쇄.

## 2026-12-12 겨울·여름성경학교 진행 꾸러미 (/teachers/bible-school/) — 2026-12-12 main에 합쳐 공개 (만두 '1번 2번 하자' → '올려줘', 브랜치 feat/bible-school)
- 무엇을: 주제 3가지(빛의 자녀 엡 5:8 · 선한 목자 예수님 요 10:11 · 말씀은 내 발의 등 시 119:105)를 고르고 하루·이틀을 고르면, 그 주제에 맞춘 진행표(교사 단톡 붙여넣기 복사), 준비 체크리스트, 교사용 공과 3과(개역한글 본문 원문·핵심 한 문장·분반 질문 3개·활동), 성경 퀴즈쇼 10문제(정답·구절), 암송 카드(A4 8장), 수료증 만들기가 한 페이지에 나온다. 부분별 A4 인쇄.
- 왜: 블로그 「나는 크리스천입니다」에서 성경학교 자료 글이 꾸준히 읽혔고, 1월은 겨울성경학교 시기. crossero에는 활동지·퍼즐·전단지는 있지만 '하루를 어떻게 진행하나'를 묶은 곳이 없었다. 근거: mandu-plans plans/blog/2026-12-12-crossero-service-picks.md
- 수익: 수료증은 이름 하나 한 장 무료. 이용권(절기팩 포함)이면 명단 전체 한꺼번에 인쇄(최대 200장) · 교회 로고 · 아래 '십자가로세로' 표시 숨기기. 절기팩 달력 '겨울성경학교' 칸의 첫 자료와 '이용권으로' 문구에 넣음. 진행표·공과 등 인쇄물의 교회 이름은 기존처럼 이용권일 때만 찍힘(.cname).
- 검증: build_bible_school.py check() 가 주제 말씀을 BIBLE.csv와 글자 그대로, 퀴즈 정답 낱말이 표시한 절 본문에 들어 있는지 대조하고 다르면 멈춘다. 찬양은 저작권 때문에 곡·가사를 싣지 않고 교회가 쓰는 찬양을 쓰라고 안내.
- 개인정보: 아이 이름은 localStorage crs_bs_v1 에만 저장, 서버 전송 없음, '이름 지우기' 버튼.
- 검색: 질문형 제목·'결론부터' 요약·Article·FAQPage(7문)·BreadcrumbList JSON-LD, sitemap BSCHOOL 구간, llms.txt 한 줄.
- 노출: 교사 허브(요약 문장 + NEW 카드), 절기팩 달력, 전단지 겨울성경학교 '함께 쓰기 좋은 자료' 첫 카드. 공용 푸터는 바꾸지 않음(읽기표 브랜치와 충돌 피함).
- 바꾼 파일: bible_school_data.py(새), build_bible_school.py(새), teachers/bible-school/index.html(새), build_church_pack.py, build_flyer.py, build_teacher_hub.py, church-pack/index.html, flyer/index.html, teachers/index.html, llms.txt, sitemap.xml
- 다시 만들 때: python3 build_bible_school.py && python3 site_chrome.py
- 확인 못 한 것: 실제 프린터 인쇄, 아이폰 사파리에서 수료증 여러 장 인쇄.

## 2026-12-12 성탄 성극 대본 6편 추가 + '우리 부서에 맞는 대본 찾기' — 2026-12-12 main에 합쳐 공개 (만두 '올려줘', 브랜치 feat-xmas-plays)
- 계기: 만두가 인터넷에서 모은 성탄 성극 대본 파일 23개(08~30번, 01~07번은 받지 못함)를 보내며 업데이트하자고 함.
- 판단: 받은 원문은 올리지 않음. 여러 편에 다른 교회 이름·공연 연도·극본가·방송 정보·'출판된 대본 일부 수정' 문구가 있고(1990~2000년대 작품이라 저작권이 살아 있음), 한 편은 어린이 실명이 적혀 있음. 사이트 허브의 '다른 사이트 대본을 옮긴 것이 아님' 약속과도 맞지 않음.
  대신 받은 대본에서 교사들이 찾는 주제를 보고, 사이트에 없던 주제를 저작권이 끝난 원작·성경 본문·역사 기록으로 새로 씀.
- 새 대본 6편(christmas_data.py):
  - 마구간 친구들의 선물 (유치부 5분, 7명+) — 동물들이 드리는 선물
  - 애굽으로 가는 밤 (초등 고학년·청소년 7분, 6명) — 마 2:13-23, 폭력 장면은 무대에 올리지 않음
  - 고요한 밤이 처음 불린 밤 (초등 고학년~장년 8분, 5명+성가대) — 1818 오베른도르프 실화(브리태니커·스미소니언 기준), 오르간 고장 이야기는 전설이라 ✱
  - 성냥팔이 소녀, 다시 쓰는 성탄 밤 (초등 고학년·청소년 9분, 8명) — 안데르센(1845) 바탕, 2부는 교회 가족이 소녀를 만나는 새 결말, 아버지 폭력 장면 없음
  - 등불을 준비한 사람들 (청소년·청년 7분, 6~12명) — 마 25:1-13 대화극
  - 네 번째 박사 알타반 (청소년~장년 12분, 8명) — 헨리 반 다이크(1895) 바탕, 마 25:35-40
- 허브 /christmas/: 대상(유치부·유년부·초등부·중고등부·청년장년)·인원·시간 버튼으로 맞는 대본만 남기는 찾기 상자(GA 이벤트 christmas_finder), 새 대본 NEW 표시, 연령 묶음에 새 대본 넣음, FAQ에 원작 안내·찾기 안내 추가.
- 숫자 13편 → 19편: 성탄 퍼즐·말씀 뽑기·전단지·절기팩·송구영신 페이지 카드, llms.txt. sitemap에 새 6쪽.
- 바꾼 파일: christmas_data.py, build_christmas.py, christmas/*.html(새 6쪽 포함), build_season.py, build_church_pack.py, build_newyear_service.py, build_flyer.py, build_map_page.py, verse/christmas/index.html, flyer/index.html, church-pack/index.html, newyear/index.html, llms.txt, sitemap.xml, CLAUDE.md.
- 미리보기 브랜치 이름을 feat-xmas-plays로 바꿈: feat-christmas-plays-2026은 Vercel 미리보기 주소가 63자를 넘어 줄어든 주소가 따로 만들어져서, 짐작한 주소가 열리지 않았음.
- 참고: 공개 전 build_flyer.py를 다시 돌리면 sitemap.xml의 FLYER 구간이 사라지는 현상이 있어 되돌림(원인 미확인, 이번 변경과 무관).
- 확인 못 한 것: 실제 인쇄 모양, 배역 이름표 PDF(props/nametags.pdf)에는 새 6편 배역이 아직 없음(gen_christmas_props.py로 다시 만들어야 함).

## 2026-12-12 성탄~설 교회 절기팩 5,000원 (/church-pack/) — 2026-12-12 main에 합쳐 공개 (만두 '절기팩 올려줘')
- 무엇을: 기존 이용권 흐름(계좌 입금 → 구글 신청서 → 이메일 코드)을 그대로 쓰는 절기팩 판매 페이지. 2027-02-08까지 무제한 인쇄.
  auth.js LONG_PASS에 "CRS-S1-"(until 날짜로 끝나는 이용권) 한 줄과 끝나는 날 계산만 더함. 다른 이용권은 그대로.
  교회 절기 달력(성탄 → 송구영신·신년 → 새해 통독 → 겨울성경학교 → 설 = 절기팩 / 사순절·부활절 2027-03-28, 가정의 달 = 6개월·1년 이용권)에 자료 링크, 준비 중 자료, 이용권으로 더해지는 것.
- 왜 5,000원: 2026-02~12 신청서 기준 실제 구매는 1천~3천원 이용권(12월 3건). 처음 검토한 연 2~3만원은 지금 구매 금액의 약 10배라 접고, 1개월(3천)과 6개월(1만) 사이에 둠.
- 처음 만든 판(같은 브랜치 첫 커밋)은 '교회 행사팩 1년 2만원 + 카드 결제 1월 오픈 예정'이었는데, 위 판매 데이터를 보고 바꿈.
- 노출: 교사 허브 NEW 띠, 공용 푸터 메뉴 '십자가로세로' 칸(교회 절기팩·이용권), 전단지 이용권 안내 줄, 후원 페이지 가격표에 한 줄 + 아래 안내, sitemap(CHURCHPACK 구간).
- 공개 전에 할 것: 구글 신청서 이용권 종류에 '성탄~설 절기팩 5,000원' 추가(사람), 이용약관 환불 문구 확인. (사업자 정보 표시는 아래 결정으로 보류)
- 바꾼 파일: build_church_pack.py(새), church-pack/index.html, auth.js, site_chrome.py, build_flyer.py, flyer/index.html, support.html, sitemap.xml, 푸터 메뉴가 들어간 전체 html.
- 확인 못 한 것: CRS-S1 코드 실제 입력(발급한 코드 없음), 이용권이 있는 브라우저에서 '이미 쓰고 계세요' 표시.
- 같은 날 추가 (만두 결정): 1일권은 인쇄 10회(auth.js printCount, 후원 페이지 표, 절기팩 표). 구글 신청서 '신청 종류'에 '성탄~설 교회 절기팩 (인쇄 무제한 / 2027년 2월 8일까지) / 5,000원' 한 줄 추가(1년권 아래, 이미 공개됨).
  계좌 분리: 이용권 = 사업자(블루루반) 계좌(같은 날 계좌 받아 넣음, 은행 이름은 확인 중, support.html PASS-BANK/PASS-HOLDER 표시와 build_church_pack.BANK), 후원 = 김민규 계좌, 대가 없는 선물(이용권·기능 없음)이라고 문구 정리.
  공개 전: 구글 신청서 설명의 입금 계좌 문구 바꾸기. (신청서 1일권 문구는 같은 날 '10회 인쇄'로 고침)
- 같은 날 추가: 이용권 계좌 은행 = 카카오뱅크(사업자 블루루반). 사업자 정보 표시는 만두 결정으로 지금은 하지 않음 — 수익이 늘면 다시 검토(법상 첫 화면 표시 의무, 매출 기준 없음은 안내함). 그래서 절기팩 페이지의 '판매자 정보 준비 중' 상자를 없앰(SELLER가 비면 아무것도 안 보임). 사업자 세부 정보는 이 공개 저장소에 적지 않음.
- 공개 후 같은 날: 이용권 계좌의 예금주 표시를 실제 예금주 이름으로 고침(만두 확인, 사이트·신청서 같게). 값은 support.html PASS-HOLDER와 build_church_pack.BANK_NAME에만 있음. 구글 신청서 설명의 입금 계좌도 이용권 계좌로 바꿈.

## 2026-12-12 · 교회 행사 전단지 만들기(/flyer/) 공개
- 무엇을: 교회 행사를 고르고 글자만 바꿔 인쇄하는 전단지 도구. 성탄 축하·초청, 송구영신예배, 신년 특별새벽기도회, 겨울성경학교·수련회(신청서 절취선), 설 가정예배 순서지. 디자인 3종, 색 6가지, A4·A5 두 장(주보 삽입)·B4.
- 왜: 12월~2월은 교회 인쇄물이 가장 많은 때. 교회 담당자·교사가 매번 디자인을 새로 하지 않게 돕고, QR로 퍼즐·말씀 뽑기·통독으로 사람을 모으고, 로고·표시 숨기기는 이용권으로 연결.
  행사는 ChatGPT 예시(수능 100일 기도회·전도축제)가 아니라 지금 시점 교회 연간 일정 기준으로 골랐다.
- 무료/이용권: 교회 이름·QR까지 무료(사람 모으기 우선). 이용권 코드가 있으면 로고 넣기·아래쪽 표시 숨기기가 자동으로 열린다(auth.js checkAuthStatus).
- 노출: 홈 NEW 띠·허브 카드·절기 배너, 교사 허브, 푸터 메뉴, 후원 페이지 목록.
- 바꾼 파일: build_flyer.py(새), flyer/index.html, images/flyer/qr-*.svg, site_chrome.py, build_verse.py, build_teacher_hub.py, support.html, CLAUDE.md(새), DEVLOG.md(새), 공용 푸터 메뉴가 들어간 전체 html.
- 확인 못 한 것: 실제 프린터 인쇄(배경 그래픽·여백 없음 설정), 휴대폰 사파리 인쇄.
- 고친 문제: 미리보기에서 아래쪽 메뉴가 줄글처럼 깨진 것은 build_flyer.py를 다시 돌린 뒤 site_chrome.py를 안 돌려서 메뉴 CSS가 빠졌던 것. 순서를 CLAUDE.md에 적어 둠.

## 2026-12-12 (추가) 전단지 ↔ 관련 서비스 서로 잇기
- 전단지 페이지: 고른 행사에 맞춰 '이 행사에 함께 쓰기 좋은 자료' 카드 3개 (성탄→성탄 퍼즐·성극 대본·성탄 말씀 뽑기, 송구영신→새해 말씀 뽑기·진행 가이드·카운트다운, 특새→통독 체크·달력·통독 꾸러미, 겨울성경학교→주일학교 퍼즐·활동지·암송 챌린지, 설→성경 퀴즈·통독 꾸러미·말씀카드 만들기). GA 이벤트 flyer_related.
- 되돌아오는 링크: /christmas/, /christmas/puzzles.html, /verse/new-year/guide/, /reading/church/, /worksheet/ → /flyer/?e=행사.
- 왜: 전단지를 만들러 온 교회 담당자가 몰랐던 무료 서비스를 이어서 쓰고, QR로 들어온 성도는 전단지까지 알게 해서 머무는 시간과 재방문을 늘리려고.

## 2026-12-12 송구영신·신년 예배 순서와 대본 (/newyear/), 성경 지도 확대 — 2026-12-12 main에 합쳐 공개 (사용자 확인 후)
- 왜: Clarity 30일 데이터에서 ChatGPT 유입(약 161회)이 거의 성탄 성극 대본 페이지로 들어옴. 같은 형식(분명한 제목·FAQ·구조화 데이터)으로 12/31 송구영신·신년 자료를 만들어 AI 검색이 추천하게 하려고. 성경 지도 이미지는 모바일에서 확대가 안 돼 헛탭 47회(그 페이지 탭의 39%).
- 만든 것 (build_newyear_service.py + newyear_service_data.py → newyear/ 12쪽):
  - 예배 순서: 송구영신예배(75분, 22:50~00:20), 신년감사예배(60분), 가정 신년예배(15분)
  - 성경 낭독 대본(개역한글 본문 나눠 읽기): 시편 90편 발췌, 예레미야애가 3:19-26, 이사야 43장 발췌, 요한계시록 21:1-7
  - 고백문(십자가로세로 작성, 교독형): 송구영신 감사와 회개, 신년 결단
  - 스킷 3~4분(상상 대사 ✱): 열두 장의 달력, 새해 결심 가게
  - 근거: UMC 한국어 송구영신예배 순서(촛불·결단·축도), Reformed Worship 신년예배(감사·회개·소망), 한국 교회에서 흔한 말씀 뽑기·카운트다운·서로 축복. 찬송 번호는 확인된 301장(지금까지 지내온 것)만 적음.
- 연결: 성탄 성극 허브(CTA·카드)와 대본 13편 아래, 송구영신 가이드, 카운트다운, 새해 말씀 뽑기, 전단지(송구영신 관련 자료), 홈 NEW 띠 맨 앞, 교사 허브 NEW 띠, llms.txt, sitemap(NYSVC 구간).
- 지도 확대: map-zoom.js — img.zoomable 누르면 전체 화면, 두 손가락 확대·두 번 탭·＋/－ 버튼·뒤로가기로 닫기. 성경 지도와 경로 지도 8쪽에 적용. GA 이벤트 map_zoom.
- 다시 만들 때: python3 build_newyear_service.py → (성탄은 build_dictionary.py) → python3 site_chrome.py 마지막. 날짜만 바뀐 페이지는 되돌릴 것.
