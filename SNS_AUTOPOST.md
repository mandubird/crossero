# 십자가로세로 스레드·인스타그램 자동 게시 (2026-12-31 준비)

결정(2026-12-31 대표님): Upload-Post 같은 중간 서비스 없이 **Meta 공식 API**(Threads API, Instagram API with Instagram Login)로 올린다.
1차는 **십자가로세로 계정만**. 짱신기 계정은 아직 없어서 다음 순서.
콘텐츠: 유튜브 쇼츠와 같은 성경 퀴즈 영상(같은 생성기, 끝 화면만 '구독' 대신 '팔로우').
방식: 테라스페이스(terraceface-next)의 스레드 자동 게시를 옮겨 와 인스타그램 릴스를 더함. GitHub Actions 가 매일 **19:00(KST)** 에 그날 글 하나를 두 곳에 올린다.

| 무엇 | 어디 |
|---|---|
| 대기 글(하루 1편) | `sns/queue/YYYY-MM-DD.json` |
| 영상 | `sns/media/<퍼즐ID>.mp4` → `https://crossero.com/sns/media/<퍼즐ID>.mp4` 로 공개 |
| 올리는 스크립트 | `sns/sns_publish.py` (표준 라이브러리만) |
| 영상 만들기 | `sns/make_media.py` (유튜브 쇼츠 생성기 `youtube_shorts_generator/shorts_lib.py` 를 그대로 씀) |
| 초안 만들기 | `sns/make_queue.py` |
| 토큰 갱신 | `sns/sns_refresh_token.py`, `.github/workflows/sns-token-refresh.yml` |
| 매일 게시 | `.github/workflows/sns-publish.yml` |
| 게시 기록 | `SNS_LOG.md` (자동) |

---

## 0. 지켜야 할 것 (공개 글이라 되돌릴 수 없음)
- **대표님이 그 주 글을 직접 보고 "올려도 된다"고 답한 글만** `"approved": true` 로 바꿔 main 에 합친다. Claude·자동 작업이 혼자 바꾸지 않는다.
- **예약 실행은 저장소 변수 `SNS_AUTOPOST` 가 `on` 일 때만** 돈다. 이 변수는 대표님이 첫 게시를 확인한 뒤 직접 켠다(1-7). 변수를 지우거나 `off` 로 바꾸면 그날부터 멈춘다.
- 토큰·앱 시크릿은 채팅·문서·커밋에 쓰지 않는다. GitHub Secret 에만 넣는다(대표님이 직접).
- 영상은 crossero.com 에 공개된 `sns/media/` 파일만. 스크립트가 다른 주소는 막는다.
- 문구: 성경 구절은 data.js(개역한글) 그대로. 정답은 글에 쓰지 않는다(영상 끝에서 공개). 점괘처럼 보이는 표현은 쓰지 않는다.
- 이 폴더와 워크플로는 퍼즐 글 발행(`daily-publish.yml`, `PUBLISH_PAUSED`)과 따로 돈다.

## 1. 처음 한 번: 연결 설정 (대표님이 직접)

### 스레드
1-1. **테스터 등록**: 테라스페이스 때 만든 Meta 앱("테라스페이스 자동게시")을 그대로 쓴다.
     https://developers.facebook.com/apps → 그 앱 → 앱 역할 → 역할 → 사람 추가 → "Threads 테스터" → **십자가로세로 스레드 아이디**.
     십자가로세로 계정으로 스레드에 로그인 → 설정 → 계정 → 웹사이트 권한 → 초대 → 수락.
     (새 앱을 따로 만들어도 된다. 그때는 사용 사례 "Threads API 액세스", 권한 `threads_basic`·`threads_content_publish`.)
1-2. **토큰 받기**: 앱 → 사용 사례 → Threads API 액세스 → 맞춤 설정 → 설정 → User Token Generator 에서
     **십자가로세로** 계정 옆 "액세스 토큰 생성" → 로그인·허용 → 토큰(60일) 복사. 테라스페이스 토큰과 헷갈리지 않게 한다.

### 인스타그램
1-3. **프로페셔널 계정 확인**: 인스타그램 앱 → 십자가로세로 프로필 → 설정 → 계정 유형 및 도구 → '프로페셔널 계정으로 전환'(크리에이터 또는 비즈니스).
     이미 프로페셔널이면 건너뛴다. API 게시는 프로페셔널 계정만 된다.
1-4. **앱에 인스타그램 추가**: Meta 앱 → 사용 사례 추가 → "Instagram에서 메시지 및 콘텐츠 관리"(Instagram API).
     기존 앱에 추가할 수 없다고 나오면 새 앱("십자가로세로 자동게시")을 이 사용 사례로 만든다.
     권한: `instagram_business_basic`, `instagram_business_content_publish`.
     앱 역할 → 역할 → 사람 추가 → "Instagram 테스터" → 십자가로세로 인스타 아이디 → 인스타그램(웹) 설정 → 앱 및 웹사이트 → 테스터 초대 → 수락.
1-5. **토큰 받기**: 사용 사례 → Instagram API → "Instagram 로그인으로 API 설정" → 액세스 토큰 생성 → 계정 추가 → 십자가로세로로 로그인·허용 → 토큰(60일) 복사.
     (본인 계정에만 올리므로 앱 검수·공개는 필요 없다. 앱은 개발 모드 그대로.)

### GitHub
1-6. **Secret 넣기**: https://github.com/mandubird/crossero/settings/secrets/actions → New repository secret
     - `THREADS_ACCESS_TOKEN` = 1-2 토큰
     - `INSTAGRAM_ACCESS_TOKEN` = 1-5 토큰
     - (선택, 자동 갱신용) `SNS_SECRET_WRITER` = https://github.com/settings/personal-access-tokens/new 에서 Repository access 를 crossero 하나로,
       Permissions → Secrets 를 Read and write 로 만든 토큰. 만료일을 기록해 둔다. 없으면 60일마다 1-2·1-5 를 다시 해서 바꿔 넣어야 한다.
     넣은 뒤 sns/ 를 고친 커밋이 푸시되면 점검(check) 작업이 "threads: @계정 / instagram: @계정 올릴 준비 됨"을 로그에 남긴다(아무것도 올리지 않음).
1-7. **첫 게시와 켜기(대표님 확인 뒤)**: 승인한 글이 main 에 있는 날, GitHub → Actions → SNS publish → Run workflow → dry_run 을 끄고 실행해 한 편을 올려 본다.
     두 곳에 제대로 올라간 것을 보고 나서 Settings → Secrets and variables → Actions → Variables → New repository variable `SNS_AUTOPOST` = `on`.
     그 다음 날부터 매일 19:00 에 승인된 글이 올라간다.

## 2. 매주 흐름
1. Claude 가 다음 주 7편을 만든다(작업 브랜치, `approved: false`).
   `python3 sns/make_media.py <퍼즐ID ...>` → `python3 sns/make_queue.py <첫 날짜> <퍼즐ID ...>` → 문구 다듬기 → `python3 sns/sns_publish.py --check-all --offline`.
   영상은 맥에서는 애플 기본 글꼴로, 다른 컴퓨터에서는 `SHORTS_FONT=<한글 글꼴 경로>` 로 만든다.
2. 대표님께 7편 문구·영상·올라갈 날짜를 보여 준다.
3. 대표님이 확인한 글만 `approved: true` → main 에 합친다(영상이 crossero.com 에 배포돼야 올라간다).
4. 매일 19:00 워크플로가 그날 글을 올리고 `published`(플랫폼별 글 ID·링크·시각)와 `SNS_LOG.md` 를 커밋한다(`[skip ci]`).
5. 한 플랫폼만 실패하면 그 플랫폼만 다음에 손으로 다시 실행하면 된다(이미 올린 쪽은 건너뜀). 올린 글 파일은 지우지 않는다.

## 3. 글 형식
```json
{
  "date": "2027-01-04", "approved": false, "quiz_id": "gen_001", "title": "창세기: 천지창조",
  "video": "https://crossero.com/sns/media/gen_001.mp4",
  "threads": {"text": "… 500자 이하, 링크 5개 이하"},
  "instagram": {"caption": "… 2,200자 이하, 해시태그 30개 이하"},
  "published": {"threads": null, "instagram": null}
}
```
- 한 곳에만 올리려면 다른 쪽(`threads` 또는 `instagram`)을 지운다.
- 스레드 링크: `https://crossero.com/play.html?id=<퍼즐ID>&utm_source=threads&utm_medium=social&utm_campaign=shorts_YYYYMMDD`. 스레드 태그는 글 하나에 1개(#성경퀴즈).
- 인스타그램 캡션의 주소는 눌리지 않으므로 crossero.com 과 '네이버에서 십자가로세로 검색'을 적는다.
- 영상: 세로 1080×1920, 약 34초, 소리 없음, 한 편 약 0.6MB.

## 4. 다시 볼 것
- 첫 2주 뒤 글별 조회·댓글과 사이트 유입(utm_source=threads)을 보고 시각·문구를 조정한다.
- 다음 단계 후보: 짱신기 계정(계정을 만든 뒤 같은 방식, 토큰 Secret 이름만 따로), 새해 말씀뽑기·주일학교 활동지 같은 사진 글.
