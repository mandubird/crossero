# 카드 결제·가격 개편 마무리 인계서

2026-12-31 00:30 기준. **다른 계정의 Claude가 이어서 끝내기 위한 문서**다. 먼저 이 문서와 `CLAUDE.md` 맨 위 항목을 읽는다. 자세한 기록과 시험 결과는 `PAYMENT_INTEGRATION_2026-12-30.md`.
이 저장소는 공개다. **API 키·웹훅 키·시험 열쇠·이용권 코드를 여기에 적지 않는다.**

## 지금 상태

| 항목 | 상태 |
|---|---|
| 코드 | `feat/portone-payment`에 완성. **main에는 아직 없음** → crossero.com은 예전 가격 |
| 운영 Supabase `iorlddiciajmjczjrhxc` | M3, 결제 표·함수, Edge Function `crossero-pay` 반영됨. 카드 결제 꺼짐(`enabled = false`) |
| `PORTONE_API_SECRET` | 등록돼 있으나 포트원이 **401로 거부** → 교체 필요 |
| `PORTONE_WEBHOOK_SECRET` | 등록 안 됨 |
| 포트원 V2 실연동 웹훅 주소 | 등록됨: `https://iorlddiciajmjczjrhxc.supabase.co/functions/v1/crossero-pay/webhook` |
| 구글 신청서 | 예전 가격 그대로 |
| 사업자 정보 | 상호·대표자·사업자등록번호·통신판매업·이메일은 브랜치에 넣음. **주소·전화는 아직 받지 못함** |
| KG이니시스 MID의 crossero.com 사용 가능 여부 | 문의 중 |
| 실결제·취소 시험 | 안 함 |

DB 마이그레이션(`crossero_pass_m3`, `crossero_payments`)과 함수 배포는 끝났으므로 **다시 하지 않는다**.

## 만두가 정한 것

- 3개월권(8,900원, 90일, 인쇄 무제한)에 교회 전용 기능은 **넣지 않는다**.
- 사업자 정보는 법으로 필요하면 표시한다(전자상거래법 제10조: 주소·전화도 필요).
- 가격 배포, 신청서 수정, 카드 결제 마무리를 **한꺼번에** 진행한다.

아직 만두의 확인이 필요한 것: `terms.html` 제6조의2 환불 기준(Claude가 쓴 안이며 법률 검토를 받지 않음).

## 새 계정에 연결할 것

1. GitHub `mandubird/crossero` (쓰기)
2. Supabase 커넥터: `iorlddiciajmjczjrhxc` 프로젝트가 있는 계정
3. Claude in Chrome: 포트원에 로그인되어 있고 신청서 편집 권한이 있는 구글 계정을 쓰는 크롬 프로필

## 만두가 직접 할 일(비밀값은 채팅에 붙이지 않음)

1. 포트원 [연동 정보](https://admin.portone.io/integration/manage) → 식별코드 · API Keys → **V2 API**에서 새 Secret 발급 → [Supabase Secrets](https://supabase.com/dashboard/project/iorlddiciajmjczjrhxc/functions/secrets)의 `PORTONE_API_SECRET` 값을 교체
2. 같은 화면의 결제알림(Webhook) 관리 → **V2 실연동** → 웹훅 시크릿 발급 → Supabase Secrets에 `PORTONE_WEBHOOK_SECRET`으로 추가
3. 사업장 주소·전화번호 알려 주기
4. KG이니시스·포트원 답변 전달: 기존 MID를 crossero.com 이용권 판매에 써도 되는지

## Claude가 할 일(순서대로)

### 1. 준비
- `git fetch origin main feat/portone-payment`. main에 새 커밋(매일 09시 자동 발행)이 있으면 작업 브랜치에 합친다.
- 주소·전화를 받으면 `site_chrome.py`의 `BIZ_ADDR`, `BIZ_TEL`에 넣고 `python3 site_chrome.py`.
- 결제 코드를 고쳤다면 `bash tools/payment-tests/run.sh` (모의 시험, 모두 `ok`여야 함).

### 2. 키 확인(결제 없이)
시험 열쇠를 새로 만든다. 나온 값은 저장소에 적지 않는다.
```sql
with k as (select encode(extensions.gen_random_bytes(16),'hex') v)
update public.crossero_pay_settings s set tester_hash = encode(extensions.digest(k.v,'sha256'),'hex') from k returning k.v;
```
- API 키: crossero.com을 연 크롬에서 `crossero-pay`에 `create`(product `pass_d1`, `agree: true`, `email`, 64자리 16진수 `token`, `tester`)를 보내고, 받은 주문번호로 `confirm`을 부른다. `state: "pending"`이면 정상, `500 server`면 키가 아직 틀린 것(함수 기록에 `portone 401`).
- 웹훅 키: 포트원 웹훅 화면의 '호출 테스트' 뒤 함수 기록에 200이 남으면 정상. 503 = 키 없음, 401 = 키가 다름.

### 3. 사이트 배포
- `git push origin feat/portone-payment:main` → Vercel이 배포. **앞 계정에서는 자동 모드 안전장치가 main 푸시를 막았으므로, 만두에게 'main에 배포해도 된다'는 말을 직접 받고 한다.**
- 확인: `/support.html` 가격 4종, 카드 버튼이 **안 보임**, 무통장입금 안내, 홈 맨 아래 사업자 정보, `/church-pack/`, `/terms.html#refund`.

### 4. 구글 신청서(배포 확인 직후)
[편집 화면](https://docs.google.com/forms/d/1fLJt14U-nrSjykRBhUhXNya2MEURHu2mcZltIySYm0w/edit)의 '신청 종류'. 고치면 바로 공개된다.

| 지금 | 바꿀 값 |
|---|---|
| 1일 이용권 (10회 인쇄 / 24시간) / 1,000원 | 1일 이용권 (10회 인쇄 / 24시간) / 1,900원 |
| 7일 이용권 (30회 인쇄 / 7일) / 2,000원 | 7일 이용권 (30회 인쇄 / 7일) / 3,900원 |
| 1개월 이용권 (100회 인쇄 / 30일) / 3,000원 | 1개월 이용권 (100회 인쇄 / 30일) / 4,900원 |
| 6개월 이용권 (인쇄 무제한 / 180일) / 10,000원 | 3개월 이용권 (인쇄 무제한 / 90일) / 8,900원 |
| 1년 이용권 (인쇄 무제한 / 365일) / 20,000원 | 삭제 |

'입금 금액' 설명의 `(예: 2000)`도 `(예: 3900)`으로 바꾼다. 다른 항목은 그대로 둔다. 게시 주소에서 결과를 확인한다.

### 5. 실결제 시험(PG 답변이 '가능'이고 키 확인이 끝난 뒤, 만두와 함께)
- 카드 버튼은 꺼 둔 채 `https://crossero.com/pay-return.html#test=시험열쇠`를 열면 그 탭에서만 카드 결제가 보인다. 이 기기는 통계에서 빠진다(끝나면 `?internal=0`으로 해제).
- 카드 정보 입력과 결제 승인은 만두가 직접 한다. 1일권 1,900원 → 코드 표시 → 새로고침 → 사용 시작 → 포트원에서 전액 취소 → 코드가 꺼지는지 `select crossero_pay_admin('주문번호');`로 확인. 휴대폰에서도 한 번.

### 6. 카드 결제 열기
조건: PG 답변 '가능', 키 2개 정상, 주소·전화 표시, 실결제·취소 성공, 2027-01-07(개인정보처리방침 시행일) 이후. 모두 맞으면 만두 확인을 받고:
```sql
update public.crossero_pay_settings set enabled = true, tester_hash = null;
```
끄기는 `enabled = false`. PG 답변이 늦어지면 1~4까지만 하고 카드 결제는 꺼 둔다.

### 7. 마무리
`PAYMENT_INTEGRATION_2026-12-30.md`와 `DEVLOG.md`에 결과를 적고, 다 끝나면 이 문서를 지운다.

## 참고
- 운영 `crossero_orders`에 결제하지 않은 시험 주문이 1건 있다(`tester = true`, `pending`). 문제없으니 그대로 둔다.
- 되돌리는 법은 `PAYMENT_INTEGRATION_2026-12-30.md` 8번.
