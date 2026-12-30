# 카드 결제 마무리 인계서

2026-12-31 00:40 기준. **가격 개편·약관·신청서는 끝났고, 남은 일은 카드 결제뿐이다.** **다른 계정의 Claude가 이어서 끝내기 위한 문서**다. 먼저 이 문서와 `CLAUDE.md` 맨 위 항목을 읽는다. 자세한 기록과 시험 결과는 `PAYMENT_INTEGRATION_2026-12-30.md`.
이 저장소는 공개다. **API 키·웹훅 키·시험 열쇠·이용권 코드를 여기에 적지 않는다.**

## 지금 상태

| 항목 | 상태 |
|---|---|
| 사이트 | **main 배포 완료.** 새 가격, 약관 제6조의2, 개인정보처리방침, 사업자 정보가 crossero.com에 보임. 카드 버튼은 숨겨짐 |
| 운영 Supabase `iorlddiciajmjczjrhxc` | M3, 결제 표·함수, Edge Function `crossero-pay` 반영됨. 카드 결제 꺼짐(`enabled = false`) |
| `PORTONE_API_SECRET` | 등록돼 있으나 포트원이 **401로 거부** → 교체 필요 |
| `PORTONE_WEBHOOK_SECRET` | 등록 안 됨 |
| 포트원 V2 실연동 웹훅 주소 | 등록됨: `https://iorlddiciajmjczjrhxc.supabase.co/functions/v1/crossero-pay/webhook` |
| 구글 신청서 | **수정 완료.** 1일 1,900 · 7일 3,900 · 1개월 4,900 · 3개월 8,900원, 6개월·1년 삭제, 금액 예시 3900. 게시 화면에서 확인함 |
| 사업자 정보 | 상호·대표자·사업자등록번호·통신판매업·이메일은 사이트에 표시함. **주소·전화는 아직 받지 못함** |
| KG이니시스 MID의 crossero.com 사용 가능 여부 | 문의 중 |
| 실결제·취소 시험 | 안 함 |

가격 배포, 신청서 수정, DB 마이그레이션(`crossero_pass_m3`, `crossero_payments`), 함수 배포는 끝났으므로 **다시 하지 않는다**.

## 2026-12-31에 이미 바뀐 것(되돌리지 않는다)

| 항목 | 전 | 지금 |
|---|---|---|
| 1일 이용권 | 1,000원 | **1,900원** (10회) |
| 7일 이용권 | 2,000원 | **3,900원** (30회) |
| 1개월 이용권 | 3,000원 | **4,900원** (100회) |
| 3개월 이용권 | 없음 | **8,900원 새로 판매** (90일, 무제한, 교회 전용 기능 없음) |
| 6개월(10,000원)·1년(20,000원) | 판매 | **신규 판매 종료.** 이미 산 코드는 기간·기능 그대로 |
| 스티커팩 2,900 · 색칠북 3,900 · 절기팩 5,900 · 올인원 8,900원 | | 가격·구성 그대로 |
| 이용권 안내 가격표 순서 | 절기팩 → 올인원 → 스티커팩 → 색칠북 | 이용권 4종 → **스티커팩 → 색칠북 → 절기팩 → 올인원** |
| 이용권 기간 안내 | 6개월·1년은 발급일부터 | 1일·7일·1개월·3개월은 코드를 처음 넣은 때부터 |
| 약관 | 환불 원칙적 불가 | 제6조의2 환불 기준 신설 |
| 개인정보처리방침 | | 카드 결제 항목 추가(시행 2027-01-07) |
| 사업자 정보 | 표시 안 함 | 홈·이용권·절기팩·색칠북·스티커팩 화면 맨 아래에 표시 |
| 구글 신청서 | 옛 가격 | 새 가격. 상품 순서는 예전 그대로(절기팩 → 올인원 → 스티커팩 → 색칠북) |
| 절기 카드(홈·말씀 뽑기·오늘의 말씀) | 성탄 말씀을 1월 6일까지 크게 표시 | 12월 25일까지만 표시, 뒤에는 '다른 절기' 링크 |
| 성탄 홍보 문구 | 전단지·절기팩·교사 허브·교회 초대 QR 견본에 남아 있음 | 새해·설 또는 철과 관계없는 문구로 바꿈(성탄 자료 페이지는 그대로) |
| 절기팩 이름 | 성탄~설 교회 절기팩 | **새해~설 교회 절기팩**(사이트·신청서·서버. 가격·기간·코드 S1은 그대로) |

## 만두가 정한 것

- 3개월권(8,900원, 90일, 인쇄 무제한)에 교회 전용 기능은 **넣지 않는다**.
- 사업자 정보는 법으로 필요하면 표시한다(전자상거래법 제10조: 주소·전화도 필요).
- 가격 개편과 신청서는 1월 1일 전에 먼저 반영하고, 카드 결제는 따로 마무리한다(2026-12-31 완료).

환불 기준(`terms.html` 제6조의2)은 만두 요청으로 공개했다. Claude가 쓴 문안이며 법률 검토를 받은 것은 아니다.

## 새 계정에 연결할 것

1. GitHub `mandubird/crossero` (쓰기)
2. Supabase 커넥터: `iorlddiciajmjczjrhxc` 프로젝트가 있는 계정
3. Claude in Chrome: 포트원에 로그인되어 있는 크롬 프로필

## 만두가 직접 할 일(비밀값은 채팅에 붙이지 않음)

1. 포트원 [연동 정보](https://admin.portone.io/integration/manage) → 식별코드 · API Keys → **V2 API**에서 새 Secret 발급 → [Supabase Secrets](https://supabase.com/dashboard/project/iorlddiciajmjczjrhxc/functions/secrets)의 `PORTONE_API_SECRET` 값을 교체
2. 같은 화면의 결제알림(Webhook) 관리 → **V2 실연동** → 웹훅 시크릿 발급 → Supabase Secrets에 `PORTONE_WEBHOOK_SECRET`으로 추가
3. 사업장 주소·전화번호 알려 주기
4. KG이니시스·포트원 답변 전달: 기존 MID를 crossero.com 이용권 판매에 써도 되는지

## Claude가 할 일(순서대로)

### 1. 준비
- 최신 `main`에서 시작한다(결제 코드가 모두 들어 있음. 매일 09시 자동 발행 커밋이 생길 수 있음).
- 주소·전화를 받으면 `site_chrome.py`의 `BIZ_ADDR`, `BIZ_TEL`에 넣고 `python3 site_chrome.py` → main에 올려 배포한다. 바뀌는 화면은 홈·이용권·절기팩·색칠북·스티커팩 5쪽이다. main 푸시는 만두에게 배포 승인을 받고 한다.
- 결제 코드를 고쳤다면 `bash tools/payment-tests/run.sh` (모의 시험, 모두 `ok`여야 함).

### 2. 키 확인(결제 없이)
시험 열쇠를 새로 만든다. 나온 값은 저장소에 적지 않는다.
```sql
with k as (select encode(extensions.gen_random_bytes(16),'hex') v)
update public.crossero_pay_settings s set tester_hash = encode(extensions.digest(k.v,'sha256'),'hex') from k returning k.v;
```
- API 키: crossero.com을 연 크롬에서 `crossero-pay`에 `create`(product `pass_d1`, `agree: true`, `email`, 64자리 16진수 `token`, `tester`)를 보내고, 받은 주문번호로 `confirm`을 부른다. `state: "pending"`이면 정상, `500 server`면 키가 아직 틀린 것(함수 기록에 `portone 401`).
- 웹훅 키: 포트원 웹훅 화면의 '호출 테스트' 뒤 함수 기록에 200이 남으면 정상. 503 = 키 없음, 401 = 키가 다름.

### 3. 실결제 시험(PG 답변이 '가능'이고 키 확인이 끝난 뒤, 만두와 함께)
- 카드 버튼은 꺼 둔 채 `https://crossero.com/pay-return.html#test=시험열쇠`를 열면 그 탭에서만 카드 결제가 보인다. 이 기기는 통계에서 빠진다(끝나면 `?internal=0`으로 해제).
- 카드 정보 입력과 결제 승인은 만두가 직접 한다. 1일권 1,900원 → 코드 표시 → 새로고침 → 사용 시작 → 포트원에서 전액 취소 → 코드가 꺼지는지 `select crossero_pay_admin('주문번호');`로 확인. 휴대폰에서도 한 번.

### 4. 카드 결제 열기
조건: PG 답변 '가능', 키 2개 정상, 주소·전화 표시, 실결제·취소 성공, 2027-01-07(개인정보처리방침 시행일) 이후. 모두 맞으면 만두 확인을 받고:
```sql
update public.crossero_pay_settings set enabled = true, tester_hash = null;
```
끄기는 `enabled = false`. PG 답변이 늦어지면 1~2까지만 하고 카드 결제는 꺼 둔다.

### 5. 마무리
`PAYMENT_INTEGRATION_2026-12-30.md`와 `DEVLOG.md`에 결과를 적고, 다 끝나면 이 문서를 지운다.

## 참고
- 최신 포트원 콘솔 확인(2026-12-31): V2 API Secret은 3월에 만든 1개뿐이고, V2 실연동 웹훅 시크릿은 없었다. 테스트 채널은 0개다.
- Supabase 커넥터의 비밀값 입력 화면은 'Storing keys is paused'로 막혀 있었다. 대시보드의 Secrets 화면에서 직접 넣는다.
- 운영 `crossero_orders`에 결제하지 않은 시험 주문이 1건 있다(`tester = true`, `pending`). 문제없으니 그대로 둔다.
- 되돌리는 법은 `PAYMENT_INTEGRATION_2026-12-30.md` 8번.
