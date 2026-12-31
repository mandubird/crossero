## 2026-12-31 스레드·인스타그램 자동 게시 (sns/, SNS_AUTOPOST.md)
- 매일 19:00 KST에 sns/queue/<날짜>.json 의 쇼츠를 스레드·인스타 릴스에 올림(.github/workflows/sns-publish.yml). **approved=true 는 대표님이 문구를 확인한 글만**, 예약 실행은 저장소 변수 SNS_AUTOPOST=on 일 때만. 토큰은 Secret(THREADS_ACCESS_TOKEN·INSTAGRAM_ACCESS_TOKEN)에만.
- 영상은 sns/make_media.py(유튜브 쇼츠 생성기, 끝 화면 '팔로우'), 초안은 sns/make_queue.py. 퍼즐 발행·PUBLISH_PAUSED와 따로 돈다.

## 🔴 2026-12-31 이용권 가격 개편과 카드 결제 (이용권 가격·종류는 이 항목이 가장 우선)
- **가격·약관·신청서는 2026-12-31 공개 완료. 카드 결제만 남았다(꺼 둔 상태). 이어서 할 일은 HANDOFF_PAYMENT.md를 먼저 읽는다.**
- **개인 이용권: 1일 1,900원(10회) · 7일 3,900원(30회) · 1개월 4,900원(100회) · 3개월 8,900원(M3, 처음 넣은 때부터 90일·무제한).** 6개월·1년은 새로 팔지 않는다. 이미 보낸 H6·Y1 코드의 기간·기능은 그대로 지킨다. 절기팩·올인원·스티커팩·색칠북 가격은 그대로.
- **3개월권에는 교회 전용 기능(부서·반·이름, 2027 출석판, 칭찬판 10·30칸, 반 명단)이 없다**(만두 결정). 칭찬판 맞춤 권한은 계속 S1·H6·Y1·ADM만.
- 가격을 바꿀 때 함께 고칠 곳: 서버 상품표 `crossero_pay_products`(실제 결제 금액), supabase/crossero_payments.sql, support.html, build_church_pack.PASSES, '1일 1,900원부터' 문구(생성기와 html), 구글 신청서.
- **카드 결제**(포트원 V2 + KG이니시스): 화면 `pay.js`(support.html의 #payBox), 모바일 복귀 `pay-return.html`(통계 코드 넣지 말 것), 서버 `supabase/functions/crossero-pay`(verify_jwt=false로 배포), 표·함수 `supabase/crossero_payments.sql`.
- **켜고 끄기**: `update crossero_pay_settings set enabled = true;`(끄기는 false). 배포 없이 바로 바뀐다. 켜기 전에 PG 계약 확인, 웹훅 키(`PORTONE_WEBHOOK_SECRET`), 첫 화면 사업자 정보 표시, 1,900원 실결제·취소 시험을 끝낸다.
- 주문 확인·코드 분실·환불 판단: SQL 편집기에서 `select crossero_pay_admin('주문번호');`. 환불은 포트원 콘솔에서 취소하면 웹훅이 이용권을 끈다. 일부 환불은 이용권을 끄지 않는다.
- Vault의 `crossero_pay_code_key`를 지우거나 바꾸지 말 것(카드 구매자의 코드 복구에 쓴다). API Secret·웹훅 키·시험 열쇠는 저장소에 적지 않는다.
- 사업자 정보는 site_chrome.biz_html()(홈·이용권·절기팩·색칠북·스티커팩 화면 맨 아래). 2026-12-12의 '표시하지 않음' 결정은 만두가 2026-12-31에 바꿈. 주소·전화는 BIZ_ADDR·BIZ_TEL에 넣는다.
- 환불 기준은 terms.html 제6조의2. 작업 기록과 시험 결과는 PAYMENT_INTEGRATION_2026-12-30.md.

## 🔴 2026-12-28 검색 실험 진행 중 (2027-02-23까지)
- experiments_groups.csv의 92쪽(변경 46·유지 46)은 제목·본문·링크를 다른 일로 고치지 않는다. 오류라서 고쳐야 하면 고치고 seo_change_log.csv에 적은 뒤 그 짝을 비교에서 뺀다. 규칙·판정일은 experiments.md.
- build_dictionary.py·build_guides.py는 seo_experiments.py를 읽어 실험 제목·링크를 넣는다. 그 파일을 지우거나 ON_* 값을 바꾸면 화면이 바뀐다.

## 🔴 2026-12-23 이용권 코드는 서버에서 확인 (auth.js에 코드 목록 없음 — 아래 옛 발급 방법보다 우선)
- 코드 확인: Supabase crossero 프로젝트 `crossero_passes`(코드 sha256만 저장, anon 직접 접근 불가) + `crossero_pass_redeem(p_code)` 함수. 스키마 supabase/crossero_passes.sql(여러 번 돌려도 됨). 틀린 시도: 같은 곳 15분 10번·전체 300번 넘으면 잠시 막음.
- **새 코드 발급(팔 때마다)**: SQL 편집기 또는 Claude(MCP)로 `select crossero_pass_issue('M1');` — 종류 D1(1일·10회)·W7(7일·30회)·M1(30일·100회)·M3(90일·무제한)·H6·Y1(옛 상품, 새로 팔지 않음)·S1(절기팩, `crossero_pass_issue('S1','2027-02-08')`). 돌려받은 코드는 그때 한 번만 보이므로 바로 메일로 보내고, 받은 사람은 비공개 mandu-plans/tools/passes/issued.txt 에만 적는다. **auth.js·저장소에 코드 원문을 적지 않는다.**
- 기간: D1·W7·M1은 서버가 '처음 넣은 때'부터 계산(기기가 달라도 같은 끝날). 2026-12-22 이전 발송 9개는 발송일부터로 옮김. 안 판 옛 코드(공개됐던 것)는 모두 폐기.
- 기기 저장값 `crossero_donor`(code·kind·expiry·printCount)는 그대로 쓰고, 하루 한 번 서버에 다시 확인해 서버에 없는 코드면 지운다. 서버가 '기간 끝남'이어도 기기의 끝날까지는 둔다(옛 구매자 보호).
- 관리자 테스트 코드(ADM, internal)는 이 기기를 통계에서 뺀다. 2026-12-23 새 관리자 코드(CRS-ADM-…, 원문은 저장소에 없음)로 바꾸고 옛 M1 형식 관리자 코드는 끔. 커밋 메시지에도 코드·구매자 이름을 적지 않는다(옛 커밋 메시지에 남은 코드 때문에 교체함). 칭찬판 맞춤 권한은 kind S1·H6·Y1·ADM.
- **멈춤 방지 조회(2026-12-28)**: `.github/workflows/supabase-ping.yml`이 하루 네 번 `crossero_ping()`을 부른다. 지우지 말 것. 틀린 코드로 redeem을 부르는 점검은 하지 않는다(실패 횟수가 쌓임).
- 남은 한계: 브라우저에서 기능을 여는 구조라 개발자 도구로 JS를 고치는 사람까지 막지는 못함. 파일 상품(색칠북·스티커팩)은 따로 암호화돼 있음.

## 🔴 2026-12-22 운영 원칙 (명세서 v2 검토 뒤 만두 결정)
- 계획 기준: REVIEW_SPEC_V2_2026-12-22.md(이미 있음/고칠 것/새로 만들 것, 일정, 이용권 보안 설계). 수치 기준선: ANALYTICS_BASELINE_2026-12-22.md(고치지 말고 새 측정은 새 파일).
- 이벤트는 `window.crsTrack(name, params)` 하나로만 보낸다(GA4+Clarity 동시). `gtag('event')`·`clarity('event')`를 따로 부르지 않는다. 같은 버튼에 `data-ga`와 수동 crsTrack을 같은 이름으로 함께 달지 않는다. 이름·이메일·코드는 이벤트에 넣지 않는다.
- 구매 흐름: product_view → checkout_start(신청서 링크 클릭 자동) → entitlement_activated. 운영자 기기 제외는 `?internal=1`.
- 스티커팩·색칠북·PPT·성인 컬러링북 새로 만들기는 보류(기존 상품 반응 확인 전까지).
- 이용권 서버 확인은 2026-12-23 완료(아래 항목). 다음: 1월 중 사건별 수업 꾸러미 3개 시범.

## 🔴 2026-12-19 상품 정책 변경 (main 공개됨 — 이 항목이 가장 우선)
- **성경 핵심 사건 색칠북 32장: 3,900원** (/teachers/coloring/). 노아의 홍수 1장 무료, 31장 + 전체 PDF는 CRS-C1- 코드 잠금. 1일·7일·1개월 이용권·절기팩 코드로는 안 열림.
- **교사용 올인원 패키지: 8,900원**(6,900원에서 변경) = 절기팩 + 부활절 스티커팩 + 색칠북. 발급은 S1 + E1 + C1 세 코드.
- **칭찬판·출석판 맞춤 출력**(부서·반·약속·이름, 2027 출석판, 10·30칸, 반 명단, 표시 숨기기)은 S1(절기팩·올인원)과 H6·Y1(6개월·1년) 코드만. 1일·7일·1개월 이용권으로는 안 열림. 무료 칭찬판 20칸(교회 이름만)은 그대로.
- 색칠북 코드 발급: 비공개 mandu-plans/tools/coloring-pack/codes.txt 에서 메모 없는 코드를 보내고 날짜 메모(받은 사람은 비공개 tools/passes/issued.txt). 코드 추가·끄기: `python3 make_pack.py --src <인쇄용 png 폴더> --crossero <경로> [--new 20]` → teachers/coloring/f/, images/coloring/, images/og/coloring.png 갱신.
- **교사 가이드**(2026-12-19 만두 요청): 그림마다 A4 1장. coloring_guides.py(이야기·찾아보기·질문 3개·한 마디·기도·교사 참고) + 본문 구절은 빌드 때 BIBLE.csv 개역한글 원문(없으면 빌드 오류). 그림 인쇄 때 뒷장으로 함께 인쇄(체크 해제 가능), 32장 한꺼번에 인쇄도 있음. 그림을 아이 눈높이로 바꾼 곳은 note에 솔직하게 적는다.
- 페이지: `python3 build_coloring.py && python3 site_chrome.py` (데이터 coloring_data.py). build_coloring은 성경 사전 사건 32쪽에 '색칠하기' 버튼(COLOR-CTA 표시)도 넣고, build_dictionary.render_entry도 같은 버튼을 만든다.

## 🔴 2026-12-15 현재 상품 정책 — 아래 이전 기록보다 이 항목이 우선(올인원 가격·구성은 위 2026-12-19 항목이 우선)

- **교회 절기팩: 5,900원**. 기간은 기존 S1과 동일하게 2027-02-08까지. 교회 맞춤 제작 권한 포함: 부서·반 이름, 약속·아이 이름 입력, 2027 출석판, 칭찬판 10칸·30칸, 반 명단 일괄 생성(최대 60장), 십자가로세로 표시 숨기기.
- **교사용 올인원 패키지: 6,900원**. 교회 절기팩 전체 + 부활절 어린양 스티커팩(PDF 40mm·22mm, 투명 PNG 24장). 발급은 S1 + E1 두 코드를 함께 보낸다.
- **부활절 어린양 스티커팩 단독: 2,900원**. E1 코드 하나로 파일을 연다. 절기팩 5,900원에는 포함되지 않는다. 올인원 6,900원에만 포함된다.
- **기본 어린양 칭찬 스티커 12종 PDF·PNG와 칭찬판 20칸 빈 판은 계속 무료**. 유료 부활절 어린양 스티커팩과 다른 상품이다.
- 2026-12-15 올인원 첫 구매 1건: 기존 발급 S1 코드와 E1 코드를 교사용 올인원 혜택으로 제공. E1은 비공개 저장소 `mandu-plans/tools/easter-pack/codes.txt`에서 권한 등록 메모 완료, 공개 저장소 `teachers/stickers/easter/f/keys.json`에서도 실제 코드로 파일 키를 해제할 수 있음을 확인함.
- **보안 주의**: S1 코드는 `auth.js`의 공개 클라이언트 JS에 존재해 소스 열람자가 볼 수 있다. 이번 수정은 기존 코드 형식과 검증 흐름을 유지했으며, 공개 인증 방식을 안전하다고 표현하지 않는다. 후속 보안 작업은 Supabase 등 서버 측 비공개 인증으로 이전하는 별도 작업으로 진행한다.
- 2026-12-15 가격·상품 안내를 바꿀 때는 `build_church_pack.py`, `church-pack/index.html`, `support.html`, `build_stickers_easter.py`, `teachers/stickers/easter/index.html`, `teachers/stickers/index.html`를 함께 확인한다. 디자인·CSS·기존 코드 포맷을 유지하고, 소스 생성기와 생성된 HTML을 함께 갱신한다.
- **이용권 발송 메모에 이름 금지(2026-12-19)**: auth.js는 공개 JS(crossero.com/auth.js)라서 `// [발송] 날짜`만 적는다. 받은 사람 이름·이메일은 비공개 `mandu-plans/tools/passes/issued.txt`에만 적는다. DEVLOG·CLAUDE.md에도 구매자 실명을 쓰지 않는다.
- **S1(절기팩·올인원) 코드는 미리 만들어 두지 않는다** — 미리 적으면 공개 JS에서 바로 쓸 수 있게 되기 때문. 팔 때마다 새로 만든다: `python3 -c "import secrets;print('CRS-S1-'+''.join(secrets.choice('ABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(4)))"` → auth.js ISSUED_LONG_CODES에 `"코드": "발급일", // [발송] 날짜` 한 줄 → main 푸시 → 배포 뒤 메일 발송 → issued.txt에 이름 기록. 올인원이면 E1도 함께(위 스티커팩 항목).
- 구글 신청서(편집 주소 docs.google.com/forms/d/1fLJt14U-nrSjykRBhUhXNya2MEURHu2mcZltIySYm0w/edit)는 만두가 부탁하면 Claude가 만두의 Chrome(Claude in Chrome)으로 고친다. 2026-12-19: '신청 종류'에 '성경 핵심 사건 색칠북 … / 3,900원' 추가, 올인원 항목을 '… + 성경 색칠북 32장) / 8,900원'으로 수정함(게시 주소에서 반영 확인). 가격·상품을 바꾸면 신청서도 같이 확인한다.

## 2026-12-23 화면 규칙 (만두 결정)
- NEW 표시는 3개만: site_chrome.NEW_HOME·NEW_TEACH의 앞 3개가 NEW 카드, 나머지는 접힌 '더 보기'. 순서 = 중요한 순.
- 다른 서비스 홍보(달려가노라·온쉼)는 site_chrome.PILGRIM_PATHS·ONSUIM_PATHS 페이지에만. 모바일 떠 있는 버튼은 1개만.
- 절기팩 전/후 견본: `python3 gen_pack_samples.py`(cairosvg·Pretendard 필요). 칭찬판 양식을 바꾸면 다시 돌린다.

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

## 부활절 어린양 스티커팩 (/teachers/stickers/easter/) — 2026-12-12 공개·판매, 2,900원, 코드 잠금
- 페이지: `python3 build_stickers_easter.py && python3 site_chrome.py` (글자·가격·파일 목록은 easter_pack_data.py, 계좌·신청서는 build_church_pack.BANK/BANK_NAME/FORM_URL을 그대로 씀).
- 잠금: 원본 PDF·PNG와 그림 코드(easter_art.py)는 이 공개 저장소에 두지 않는다. 비공개 저장소 mandu-plans의 tools/easter-pack/make_pack.py가 파일을 AES-GCM으로 암호화해 teachers/stickers/easter/f/*.bin과 keys.json(살아 있는 코드마다 파일 키를 PBKDF2로 잠근 것)을 만든다. 페이지의 pack.js가 브라우저 안에서 코드로 키를 풀어 내려받게 한다. 코드는 서버로 보내지 않는다. 미리보기 그림은 '견본' 표시가 있는 것만(images/stickers/easter/*_mark.jpg).
- 코드 형식: CRS-E1-XXXX-XXXX-XXXX (12글자, 헷갈리는 0·O·1·I·L 없음). auth.js 이용권과 별개. 2026-12-12 결정(만두가 Claude 의견에 맡김): **교사용 올인원 구매자에게만 E1 코드를 하나 더 보내 포함**. 일반 교회 절기팩 5,900원에는 포함하지 않으며, 단독 스티커팩은 2,900원. S1 코드로 바로 열지 않은 이유: S1은 발급하면 공개 auth.js에 그대로 적혀서 누구나 볼 수 있으니, 그걸로 열면 잠금이 없어짐. 그래서 E1 코드를 따로 보낸다.
- **코드 발급(만두)**: ① 입금·신청서 확인 → ② mandu-plans/tools/easter-pack/codes.txt에서 메모 없는 코드 하나를 이메일로 보냄 → ③ 그 줄 끝에 `# [발송] 날짜 이름` 메모. 메모만 다는 건 다시 만들 필요 없음. **올인원을 판 때만** S1 코드와 E1 코드 하나를 같은 메일로 보내고 `# [발송] 날짜 이름 (올인원 포함)`으로 메모.
- **코드가 모자라거나 끌 때(Claude)**: mandu-plans/tools/easter-pack에서 `python3 make_pack.py --crossero <crossero 경로> --new 20` (끄기는 codes.txt 줄 앞에 # 후 --new 없이) → crossero의 teachers/stickers/easter/f/와 images/stickers/easter/, images/og/stickers-easter.png가 바뀜 → crossero main에 올림. 실행마다 파일 키가 새로 바뀌고 이미 보낸 코드는 계속 열린다.
- 한계: 코드를 받은 사람이 코드나 내려받은 파일을 남에게 넘기는 것은 막을 수 없다(어떤 디지털 판매도 같음). 2026-12-12 이전 미리보기 브랜치 feat-easter-stk의 옛 커밋에는 잠그기 전 파일이 있었음 — 브랜치는 지움.

## 어린양 칭찬 스티커 · 선생님 자료실 (/teachers/stickers/) — 2026-12-12 공개(main)
- 생성: `python3 build_stickers.py && python3 site_chrome.py` (페이지만). PDF·PNG까지: `python3 build_stickers.py --assets` — cairosvg(pip)와 Pretendard 글꼴(fontconfig 설치)이 필요.
- 그림: lamb_art.py(어린양 부품·소품, 모두 코드로 그린 원본), stickers_data.py(12종 = 6종류 × 2, 글자·종류·그림 조합), sticker_svg.py(원형 스티커 한 장). 기준 그림은 만두가 보낸 2027 어린양(images/stickers/lamb-2027.png, 출석판 머리 그림) — 크림 양털·빨간 목도리·연두 포인트·진한 갈색 테두리를 지킨다. 다른 캐릭터를 닮게 그리지 않는다.
- 결과물: teachers/stickers/*.pdf(40mm 24개, 22mm 70개, 칭찬판 20칸 빈 판만 — 10·30칸·2027 출석판 빈 판 PDF는 2026-12-13 유료화로 뺌), lamb-stickers-png.zip, images/stickers/png(-notext)/*.png(투명 1000px), images/og/stickers.png. 칸 지름 22.8~26mm = 22mm 스티커가 들어감.
- 칭찬판·출석판은 페이지에서 이름·반·'다 모으면'을 넣어 인쇄(<template>의 SVG, .f-name/.f-class/.f-goal/.f-church/.f-brand). 무료 1장, 이용권이면 명단 전체·표시 숨기기. 이름은 localStorage crs_stk_v1.
- 출석판 특별한 날(SPECIAL_2027): 새해 첫 주일 1/3, 설날 2/7(연휴 2/6~9), 부활절 3/28, 어린이주일 5/2, 추수감사 11/21(교회마다 다름), 한 해 마무리 12/26. 2028판은 sundays(2028)와 새 표시를 더한다.
- 반응 버튼: 페이지에 RX 자리(teach 묶음, p:/teachers/stickers/)와 RXJS, rx.js(feat-react 브랜치와 같은 파일)를 넣었다. 서버 함수(supabase/crossero_rx.sql)가 없으면 버튼이 안 보인다. feat-react가 main에 합쳐지면 site_chrome이 RX 자리를 다시 만든다. '써 보신 선생님' 안내(#stRxHead)는 버튼이 보일 때만 나온다. 유료 방향은 디지털만(실물 시트는 만두가 접음, 2026-12-12): 부활절 스티커팩 2,900원 판매 중, 교사용 올인원 6,900원에 포함 — 계획은 mandu-plans plans/goods/2026-12-12-lamb-praise-stickers.md.
- 무료/유료 나눔(2026-12-13 main 반영): 무료 = 스티커 12종 PDF·PNG + 칭찬판 20칸(빈 판 PDF, 만들기는 교회 이름만·아래 표시 있음, 만두 결정 '교회만'). 이용권(어떤 이용권이든, auth.js checkAuthStatus) = 부서·반·약속·아이 이름 넣기, 2027 출석판·칭찬판 10/30칸·반 명단 한 번에(최대 60장)·표시 숨기기. 잠긴 판도 고르고 미리보기는 되지만 '미리보기 · 이용권' 워터마크가 찍히고 인쇄 버튼이 안내 상자로 보낸다. 무료일 때 부서·반·약속·이름 칸은 비활성, 판에도 안 찍힌다. 구매 버튼: /support.html#pass(1일 1,900원), /church-pack/(절기팩 5,900원 / 올인원 6,900원), /support.html#code-section.
- 남은 구멍(알고 둔 것): auth.js에 이용권 코드가 그대로 있고, checkAuthStatus는 localStorage만 믿는다. 고치려면 코드 확인을 서버로(Supabase crossero 프로젝트에 해시 표 + 확인 함수) 옮겨야 하고 18개 페이지가 함께 바뀐다 — 만두 결정 대기.
- 다음 후보(만두 결정 대기): 유료 Vol.1(50종) 여부·가격, 실물 시트(계획은 mandu-plans plans/goods/2026-12-12-lamb-praise-stickers.md).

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
- 공유 이미지: `OG_FONT_DIR=<Pretendard 폴더> python3 gen_og_newyear.py` → images/og/newyear-guide·countdown·service.png (진행 가이드·카운트다운·/newyear/). 다음 해에는 YEAR만 바꿈.
- 성경 지도 이미지 확대는 /map-zoom.js (img.zoomable). build_map_page.py, build_routes.py에서 불러옴.

## 새해~설 교회 절기팩 (/church-pack/, 2026-12-31 '성탄~설'에서 이름 바꿈) — 2026-12-12 공개, 2026-12-15 가격·상품 정책 개편
- 생성: `python3 build_church_pack.py && python3 site_chrome.py`. 결제는 기존 흐름(계좌 입금 → 구글 신청서 → 이메일 코드). 계좌·신청서 주소·가격표는 support.html과 같게 유지.
- 코드: auth.js LONG_PASS "CRS-S1-" { until } — 발급한 코드를 ISSUED_LONG_CODES에 적으면 until 날 자정까지 무제한. 다음 절기팩(예: 사순절~부활절)은 같은 방식으로 새 접두어와 until을 더한다.
- 이전 정책(2026-12-12)은 절기팩 구매자에게 E1을 포함했으나 2026-12-15 만두 결정으로 종료. 현재 절기팩 5,900원에는 E1 미포함, 교사용 올인원 6,900원에만 E1 포함. 올인원 발급 때 S1+E1을 같이 보낸다.
- 절기 달력은 SEASONS (시작·끝 MM-DD, 주소가 None이면 '준비 중'), 절기팩 밖 칸은 OUT_OF_PACK. 새 자료를 열면 None을 주소로 바꾼다.
- BUY_MODE "form"(기본) / "link"(BUY_URL 결제 링크). SELLER(사업자 정보)·REFUND가 비어 있으면 판매자 정보 칸은 안 보인다. 2026-12-12 만두 결정: 사업자 정보 표시는 지금은 하지 않고 수익이 늘면 다시 검토(전자상거래법 제10조 첫 화면 표시 의무와 매출 기준 없음은 안내함). 넣을 때는 별도 사업용 전화·이메일을 검토.
- 실제 구매 금액은 1천~3천원대(2026-02~12 신청서). 사업자등록·통신판매업 신고가 된 사업자(블루루반)가 있음(2026-12-12 만두). 사업자 세부 정보는 이 공개 저장소에 적지 않는다. 결제 서비스 가입·약관 동의는 대표자 본인이 한다.
- 계좌: 이용권은 사업자(블루루반) 계좌(support.html의 <!--PASS-BANK--> <!--PASS-HOLDER--> 와 build_church_pack.BANK/BANK_NAME, BANK_NAME = 실제 예금주 표시. 구글 신청서 설명의 입금 계좌와 같게), 후원은 김민규 계좌(대가 없음). 1일권은 인쇄 10회. 구글 신청서(편집은 만두 계정)에 절기팩 항목 있음. 부활절 어린양 스티커팩 항목은 2026-12-12 추가.


## 인사말·문구 모음 (/greetings/) — 2026-12-12 공개(main, 만두 "올려줘")
- 생성: `python3 build_greetings.py && python3 site_chrome.py`. 문구 greetings_data.py (MSG = (상황 ny/ye, 받는 사람 키들, 말투 p/w/m/f, 문구)), 페이지 설정 build_greetings.PAGES.
- 문구는 모두 직접 쓴다(다른 사이트 문구 금지). ○○ = 이름 자리. 신앙 표시는 받는 사람에 pastor/church 가 있거나 FAITH_STARTS 로 시작하는 문구.
- 말씀(VERSES)은 빌드 때 BIBLE.csv와 대조(틀리면 빌드 오류). 새 구절도 개역한글 원문 그대로.
- 이미지: `GREET_FONT_DIR=<Pretendard 폴더> python3 gen_greeting_images.py` (맥은 글꼴 지정 없이). 그림은 모두 코드로 그림, 외부 사진·무료 이미지 안 씀.
- 이름 칸: ○○가 있으면 그 자리에, 없으면 문구 맨 앞에 '이름님, '(친구·가족·부모님·연인 문구는 '이름, '). 부르는 말로 시작하는 문구('엄마, 아빠,' '목사님,')는 build_greetings.ADDR에 걸려 이름을 안 붙임. 고른 말씀은 카드 아래 .gr-v에 보이고 복사에도 붙음. 브라우저 확인은 jsdom(/tmp에 설치)으로 했음.
- 이모티콘 사용 설정(2026-12-13 main 공개): greetings_emoji.py가 문구마다 문장 끝 이모티콘을 고름(RULES 낱말 → 말투별, 정중·목사님은 UP_OK만, 어색하면 FIX). 화면은 .gr-e 자리를 greet.js가 채움(crs_greet_emo, 기본 안 함). 새 문구를 넣으면 `python3 -c "import build_greetings as b,greetings_emoji as g;[print(g.with_emoji(m)) for m in b.msg_list()]"`로 결과를 훑어볼 것.
- 홈 노출: site_chrome.greet_hero_html()(홈 허브 맨 위 큰 카드, GREET_HERO_WIN 12/1~1/15 한국 시간만), NEW_HOME 첫 줄 = 양띠 이미지, 홈 허브 카드 '💌 인사말 모음'. 1/15 이후 설날 묶음을 열면 카드 주소·문구를 설날로 바꾸고 기간을 설(2027-02-07)까지 늘리는 걸 검토.
- 다음 묶음: 설날(2027-01 공개 목표, 띠 이야기는 설에 더 정확), 생일·기념일, 위로·조문, 직장. OCC/MSG/PAGES/SOON 에 더한다. 2027년 말에는 '2027' 문구와 이미지·VERSES를 다음 해로.

## 송구영신 카운트다운 홍보 띠 (2026-12-12)
- site_chrome.py `cdb_html()`: 모바일은 메뉴 아래 띠, PC(1280px+)는 오른쪽 옆면 카드. `CDB_END_UTC` 이후 JS가 숨김(2027-01-01 0시 KST).
- 제외 페이지: verse/new-year/countdown/, quiet/, play.html, play2.html. 다음 해에는 CDB_END_UTC와 '2027' 문구만 바꿔 재사용.
- 0시가 지나면 띠·카드가 감사 인사(NY_THANKS) + 폭죽(FW_JS)으로 바뀌고 CDB_NY_OFF_UTC(1/2 0시)에 사라짐. 바로 아래 '새해 인사말' 띠·카드(greet_bar_html / greet_side_html, GRB_END_UTC = 1/16 0시)는 0시에 '새해 인사말 보내기'로 바뀜. 미리보기 ?preview=newyear / ?preview=midnight.
- 폭죽(FW_JS, 2026-12-12 화려하게 바꿈): 어두워지는 밤하늘 + 4가지 폭죽(국화·고리·금빛 버들·하트) + 양쪽 꽃가루 대포 + 색종이. 휴대폰은 입자 수 줄임, 움직임 줄이기 설정이면 정지 화면만. 카운트다운 페이지도 같은 코드. 가운데 감사 인사 카드(crsNyCard)는 crsFireworks(ms, 1)일 때 뜨고 닫기 전까지 남는다(캔버스 위 z-index 10000).
- 주의: build_countdown.py를 돌리면 sitemap.xml의 CDOWN 묶음이 지워짐 — 돌린 뒤 sitemap.xml은 되돌릴 것.
