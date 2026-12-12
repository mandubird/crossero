# 애드센스 점검 (2026-12-12)

다음 신청 전에 이 목록을 다시 본다. 오호플도 같은 형식의 문서가 있다(ohopl 저장소 docs/ADSENSE_CHECK.md).

## Google이 실제로 보는 것 (공식 도움말)
- 사이트 준비: 쉬운 탐색, 독창적인 콘텐츠, "댓글란을 두는 것을 고려" + 댓글은 관리해야 함 — https://support.google.com/adsense/answer/7299563
- 사용자 제작 콘텐츠(UGC)에는 투표·좋아요·하트도 포함되고, 정책 준수 책임은 사이트 운영자에게 있음 — https://support.google.com/adsense/answer/1355699
- 자격: 고품질 독창 콘텐츠, 정책 준수 — https://support.google.com/adsense/answer/9724
- 승인 안 되는 이유: 코드 없음, 사이트 접속·robots 문제, 고유 콘텐츠 부족·사용 경험 부족, 정책 위반. 검토는 며칠~2~4주 — https://support.google.com/adsense/answer/9061852
- 개인정보처리방침 필수 문구: Google 등 제3자 광고 업체의 쿠키 사용 + Ads Settings 또는 aboutads.info로 맞춤 광고 끄는 방법 — https://support.google.com/adsense/answer/1348695

반응 버튼은 "참여"를 보여 주는 데 도움이 되지만 승인을 보장하지 않는다. 승인 여부는 결국 독창적이고 쓸모 있는 콘텐츠로 정해진다.

## 십자가로세로 점검 결과
| 항목 | 상태 |
|---|---|
| ads.txt | 있음 (pub-0717185892763061) |
| robots.txt | 전체 허용 |
| 소개·약관·개인정보·FAQ·편집 원칙·문의(메일) | 모두 푸터에 있음 |
| 얇은 페이지 | thin_audit.py 기준 얇은 쪽은 이미 noindex. 제목이 겹치는 '성경 속 동물 이야기' 2쪽도 둘 다 noindex라 문제 없음 |
| 개인정보처리방침 | **고침**: Supabase(반응·복사 수) 수집 항목·제3자 도구·보관 기간 추가, Google 필수 쿠키 문장과 adssettings·aboutads.info 링크 추가, 시행일 2026-12-12 |
| 이용약관 | **고침**: 반응 버튼 규칙(한 기기 한 번, 숫자 부풀리기 금지, 광고와 무관, 자유 댓글 없음) 추가 |
| 방문자 참여 | **더함**: 문서 504쪽 + 인사말 카드 108개에 반응 버튼 (docs/REACTIONS.md) |

교회 초대 QR(/c/, 브랜치 feat/church-page)을 공개할 때 개인정보처리방침에 그 수집 항목(교회가 공개하려는 정보, Supabase 저장)을 더해야 한다.

지난 거절 사유: "가치가 별로 없는 콘텐츠" 2번 (REVIEW_2026-10-31.md). 그래서 다음 신청 전에도 콘텐츠 쪽(직접 쓴 해설·자료가 있는 페이지 비중)을 먼저 본다.
