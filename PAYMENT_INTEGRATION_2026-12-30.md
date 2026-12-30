# 이용권 개편·카드 결제 연동 작업 기록

작성 2026-12-31. 카드 결제는 **꺼 둔 상태**다. 코드 원문·비밀키·구매자 정보는 이 문서에 적지 않는다.
이어서 할 일과 순서는 `HANDOFF_PAYMENT.md`.

## 1. 지금 상태

| 항목 | 상태 |
|---|---|
| 운영 DB(M3, 주문·결제 표와 함수) | 반영됨 |
| Edge Function `crossero-pay` | 배포됨, 새 주문은 `closed`로 거부 |
| 포트원 V2 실연동 웹훅 주소 | 등록됨 |
| `PORTONE_WEBHOOK_SECRET` | **미등록** |
| `PORTONE_API_SECRET` | 등록돼 있으나 포트원이 **401로 거부**(2026-12-31 00:21 확인). V2 API Secret을 새로 발급해 바꿔야 함 |
| 사이트(가격표·구매 화면·약관·사업자 정보) | **2026-12-31 00:33 무렵 main 배포, 공개 화면 확인** |
| 구글 신청서 | **수정 완료**, 게시 화면 확인 |
| 실결제·취소 | **하지 않음** |

## 2. 결정한 것

- 3개월권(M3): 처음 코드를 넣은 때부터 90일, 인쇄 무제한. **교회 전용 기능은 넣지 않음**(만두 결정).
- 6개월·1년: 새로 팔지 않음. 기존 코드는 기간·기능 그대로.
- 결제 뒤 이용권을 자동으로 시작하지 않고 '이 기기에서 사용 시작' 버튼을 둠. 바로 시작하면 1일권의 시간이 흐르고, 쓰지 않은 이용권의 전액 환불 기회가 사라지기 때문.
- 카드 결제 대상은 개인 이용권 4종. 절기팩·올인원·스티커팩·색칠북과 후원은 기존 방식 그대로.
- 환불 기준(terms.html 제6조의2): 쓰지 않으면 7일 안 전액, 쓰기 시작한 7일·1개월·3개월권은 7일 안에 남은 날만큼, 1일권은 시작 뒤 단순 변심 환불 없음. **법률 검토를 받은 문안은 아님.**

## 3. 바뀐 파일

- 가격·안내: `build_church_pack.py` `build_stickers.py` `build_stickers_easter.py` `build_coloring.py` `build_cards.py` `build_season.py` `build_newyear_guide.py` `build_verse.py` `church_samples.py`와 그 결과 html, `play.html` `play2.html` `sunday-school-materials.html` `support.html`
- 결제 화면: `pay.js`(새 파일) `pay-return.html`(새 파일, 통계 코드 없음) `auth.js`(코드 저장 부분을 함수로 나눔)
- 서버: `supabase/crossero_payments.sql`(새 파일) `supabase/functions/crossero-pay/index.ts`(새 파일) `supabase/crossero_passes.sql`(M3)
- 사업자 정보: `site_chrome.py`(BIZ)와 홈·이용권·절기팩·색칠북·스티커팩 화면
- 정책: `terms.html` `privacy.html`(시행 2027-01-07) `sitemap.xml`
- 커밋: `git log feat/portone-payment`

FAQ(`faq.html`)에는 가격 표기가 없어 바꾸지 않음. 검색 실험 92쪽과 겹치는 페이지는 없음.

## 4. Supabase

- 마이그레이션: `crossero_pass_m3`, `crossero_payments`
- 표: `crossero_orders`(Payment ID UNIQUE), `crossero_pay_products`, `crossero_pay_settings`, `crossero_pay_hits`. 모두 RLS, anon·authenticated 권한 없음.
- 이용권 원문은 저장하지 않음. Vault의 `crossero_pay_code_key`와 주문번호로 다시 계산해 복구함. **이 키를 지우면 카드 구매자의 코드 복구가 안 된다.**
- 주문 이메일은 주문번호와 섞은 해시만 저장. 이름·휴대폰은 저장하지 않음.
- 운영자 확인: `select crossero_pay_admin('주문번호');`

## 5. 시험 결과

모의 포트원 + 로컬 PostgreSQL 16 + 실제 Chrome으로 시험함. 운영 DB 함수 14개는 시험한 것과 내용이 같음을 해시로 확인함.

| 항목 | 결과 |
|---|---|
| 1일 1,900 / 7일 3,900 / 1개월 4,900 / 3개월 8,900원 서버 가격 | 통과(모의) |
| 3개월권 90일 만료 계산, 인쇄 무제한 | 통과 |
| 결제 확인 뒤 자동 발급 | 통과(모의) |
| 금액·상점·채널·통화·주문번호 조작, 테스트 채널 결제 | 발급 안 됨 |
| 같은 주문 동시 20번 발급 요청, 같은 웹훅 5번 동시 | 이용권 1개 |
| 가짜 서명·1시간 지난 웹훅 | 거부 |
| 결제창 닫기, 결제 실패 | 통과(모의) |
| 모바일 복귀, 다른 브라우저로 복귀 | 통과(모의, 390px 화면) |
| 새로고침 뒤 코드 다시 보기, 이메일로 복구 | 통과(모의) |
| 전액 취소 → 이용권 꺼짐, 일부 취소 → 유지 | 통과(모의) |
| 기존 D1·W7·M1·H6·Y1·S1·ADM | 통과(로컬). 운영 DB에서도 D1·W7·M1·M3·S1 기간·횟수를 되돌리는 시험으로 확인 |
| 무통장입금용 코드 입력 | 통과(로컬) |
| API Secret·이용권 코드 노출 | 공개 파일과 서버 기록에서 발견되지 않음 |
| 운영 RLS·함수 권한 | 주문표 조회·발급 함수 직접 호출 모두 401 |
| GA4·Clarity | purchase 1번만, 이름·이메일·휴대폰·코드·주문번호 없음(화면 안의 전송 값으로 확인. GA4 보고서 도착은 미확인) |
| **실제 카드 결제·취소, 실제 휴대폰, 실제 포트원 웹훅** | **미확인** |
| 절기팩·스티커팩·색칠북 구매 흐름 | 코드 변경 없음. 실제 코드로는 시험하지 않음 |

## 6. 알고 있는 한계

- `refund` 이벤트는 고객이 같은 브라우저로 이용권 화면을 다시 열 때 기록됨. 돌아오지 않은 고객의 환불은 GA4에 빠질 수 있음(정확한 값은 `crossero_orders`).
- 환불한 이용권은 이미 켜 둔 기기에서 하루 한 번 확인할 때 꺼지므로 최대 하루쯤 더 보일 수 있음.
- KG이니시스 제한으로 `-`나 `_`가 든 이메일은 결제에 쓸 수 없고, 화면에서 안내함.

## 7. 카드 결제를 켜기 전에

1. KG이니시스·포트원에서 기존 MID를 crossero.com과 이용권 판매에 써도 된다는 답변 받기
2. `PORTONE_API_SECRET`을 올바른 V2 키로 바꾸고, `PORTONE_WEBHOOK_SECRET` 등록(포트원에서 발급 → Supabase Edge Functions Secrets)
3. 사업자 정보의 **주소·전화** 채우기(전자상거래법 제10조). 상호·대표자·사업자등록번호·통신판매업 신고번호·이메일은 넣음
4. 시험 열쇠로 1,900원 실결제 → 발급 → 포트원에서 취소 → 이용권 꺼짐 확인
5. 개인정보처리방침 시행일(2027-01-07) 확인
6. `update crossero_pay_settings set enabled = true;`

## 8. 되돌리기

- 카드 결제만 끄기: `update crossero_pay_settings set enabled = false;` (바로 적용, 배포 필요 없음)
- 사이트: 이 작업의 커밋을 `git revert`하고 main에 올림
- DB: 표와 M3은 그대로 두어도 기존 기능에 영향이 없음. 주문이 생긴 뒤에는 지우지 않음(거래 기록 보관)
- 포트원: 웹훅 주소는 연동 정보 → 결제알림 관리에서 해제
