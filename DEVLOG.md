# 개발 기록 (DEVLOG)

새 기록을 위에 추가한다. 형식: 날짜 · 무엇을 · 왜 · 바꾼 파일.

## 2027-01-02 쇼츠 1월 16일~2월 10일 35편 준비 (예약 전, 만두 확인 기다림)
- 왜: 만두 "추가로 십자가로세로 유튜브도 올려야 하지 않아?"(1/2). 스튜디오에서 1/15 20:00까지 예약이 그대로이고 1/16부터 빈 것을 확인.
- 지난 28일 숫자(1/2 읽음): 조회 17,866, 계속 시청 27.0%(앞 기간 15.8%), 구독자 +8(14명), 쇼츠 피드 79.8%·유튜브 검색 19.0%. 형식별 조회 중간값/계속 시청: OX 610/28.7%(6편), 인사말 chat 478/31.1%(11편), 이미지 442/38.9%(3편), 가로세로 337/17.5%(3편), 말씀 빈칸 262/15.1%(6편), 자료 고르기 201/14.6%(4편), 3문제 퀴즈 192/20.3%(8편). 표본이 적음.
- 정한 안: 하루 1편 20:00, 설날 앞 9일(1/30~2/7)만 08:00 추가. OX·인사말을 늘리고 한 장 정리(list)·넌센스(reveal)를 새로 시험, 빈칸·가로세로는 줄이고 나머지는 뺌.
- 파일: `build_feb_sets.py` → `feb_sets.json`, `SHORTS_SETS=feb python3 generate_daily.py` → output/feb. 구절은 data/bible과 자동 대조, 통독 날짜는 reading/2027, 설날 2/7·재의 수요일 2/10·부활절 3/28은 reading/calendar와 대조.
- 아직 유튜브에 올린 것 없음. 예약하면 영상 ID와 고정댓글 페이지를 갱신할 것.

## 2027-01-02 릴스 1월 12일~15일 8편 예약 (@cros_sero) + 스레드 첫 2주 14편 예약
- 왜: 만두 "릴스 8편도 예약해 줘"(1/2), "스레드에는 글이 하나도 안 올라갔던데?"(1/2).
- 릴스: Meta 비즈니스 스위트 예약 목록에서 1/12 이후가 비어 있는 것을 확인하고 8편 예약. 캡션은 `REELS_CAPTIONS.md` 그대로(예약 목록에서 읽어 8편 모두 글자까지 같은 것 확인), 플래너에서 오전·오후와 중복 없음 확인.
  - 1/12 08:00 m0112_chat · 20:00 e0112_ox / 1/13 08:00 m0113_chat · 20:00 e0113_flyer / 1/14 08:00 m0114_chat · 20:00 e0114_quiz / 1/15 08:00 m0115_img · 20:00 e0115_cw
  - 영상: 6편은 다시 렌더링, e0113_flyer와 m0115_img는 12/24에 설날 날짜(2월 7일)를 고친 새 영상. 화면을 뽑아 "2월 6일"이 없는 것을 확인. 1/16부터는 릴스와 쇼츠 모두 예약된 것이 없음.
  - 건드리지 않은 것: 12/15 릴스, 1/11 옛 릴스(지금 예약 목록과 플래너에는 보이지 않음), 1/11 새 릴스.
- 스레드: threads.com/@cros_sero 프로필은 있고 글 0개, 팔로워 0명. 비즈니스 스위트의 게시 위치에는 인스타·페이스북만 있고 스레드가 없음. 스레드 웹의 새 글 창에 예약(시계 단추, 날짜·시각)이 있어 이 방법으로 정함. 개발자 앱·API는 필요 없음.
  - 1/4~1/17 글 14편 초안을 만듦. 링크는 utm_source=threads, utm_campaign=threads2701, utm_content=날짜.
  - 예약 완료(만두 "14편 예약해 줘", 1/2): 14편을 초안 그대로 cros_sero에 예약. 예약된 게시물 목록에서 본문·링크·태그·날짜·시각을 읽어 초안과 글자까지 같은지 대조(14편 일치, 중복 없음, 임시 저장본 0). 공개 범위는 기본값(전체), "Threads 친구"는 고르지 않음.
  - 일정: 1/4 12:00 · 1/5 10:00 · 1/6 12:00 · 1/7 09:00 · 1/8 10:00 · 1/9 10:00 · 1/10 16:00 · 1/11 12:00 · 1/12 10:00 · 1/13 12:00 · 1/14 09:00 · 1/15 10:00 · 1/16 10:00 · 1/17 16:00. 1/18부터는 비어 있음.
  - 다음에 할 때: `.html?`가 든 주소는 타자로 넣으면 링크가 `.html` 앞에서 끊긴다. 붙여넣기로 넣을 것. 예약한 글은 목록에서 글을 누르면 고칠 수 있고(업데이트), 1/16 글의 오타 한 글자(베들레헴)를 이렇게 바로잡음. 예약 뒤에는 목록의 글을 초안과 꼭 대조할 것.
  - 볼 것: 2주 뒤 글별 조회·댓글과 utm_source=threads 방문.
- 사이트 변경 없음.

## 2026-12-24 쇼츠의 2027년 설날 날짜 바로잡음 (2월 6일 → 2월 7일)
- 왜: 쇼츠 4편과 릴스 문구가 2027년 설날을 2월 6일(토)로 알리고 있었음. 맞는 날짜는 2월 7일(일)(우주항공청 2027년 월력요항, 연휴 2/6~2/8 + 대체공휴일 2/9). 한국과 중국은 시차 때문에 음력 새해가 하루 다른 해가 있는데 2027년이 그런 해(중국 2/6, 한국 2/7). 사이트(reading/calendar, 말씀 뽑기 등)는 처음부터 2/7로 맞음. 만두 "네, 고쳐 줘".
- 자료: `build_more_sets.py`·`more_sets.json`의 날짜를 모두 2월 7일(일)로 고침 → `PINNED_COMMENTS.md`·`REELS_CAPTIONS.md` 다시 만듦. 비공개 영상(more_uploads.json status "private")은 고정댓글·릴스 목록에서 빠지게 `build_pinned_list.py` 수정.
- 유튜브(스튜디오에서 저장 확인): 12/15 m1215_ox(v2qeqKtUrNA)는 영상 속 OX 정답이 틀려 공개 → 비공개(삭제 안 함). 1/11 m0111_chat(0sjpwB7S0sw)은 영상에 날짜가 없어 설명만 고침, 예약 그대로.
- 새 영상: 1/13 e0113_flyer, 1/15 m0115_img를 다시 렌더링해 날짜 장면 확인함(12.9초, 14.5초). 올린 결과는 아래 '교체' 줄에 적는다.
- 교체 완료(2026-12-25, 만두 "모두 진행해"): 새 영상을 올려 같은 시간에 예약(스튜디오 목록에서 '예약됨' 확인), 옛 영상 2편은 예약을 풀어 비공개로 둠(삭제 안 함).
  - 01/13 20:00 e0113_flyer → https://youtube.com/shorts/z0BjohiaDCc (옛 mN5GwyNv8KQ 비공개, 설명의 날짜도 2월 7일(일)로)
  - 01/15 08:00 m0115_img → https://youtube.com/shorts/s6NR-8sMA-Y (옛 vHouBROUScE 비공개, 설명은 그대로)
  - 제목·태그 16개·언어·카테고리·리믹스는 업로드 창의 '세부정보 재사용'으로 옛 영상에서 그대로 가져옴. 아동용 아님, 유료 프로모션·AI 사용 아니요.
  - 참고: studio.youtube.com/video/영상ID/edit 를 바로 열면 오호아재 계정(보기만)으로 열릴 수 있음. 채널 목록 주소를 먼저 열고 거기서 영상을 누를 것.
- 인스타 릴스 확인(2026-12-24): 12/15 릴스는 공개 중(틀린 정답), 1/11 08:00 릴스는 예약됨(캡션에 2월 6일). 1/12~1/15 8편은 아직 예약 안 됨(예약 목록 마지막은 1/11 저녁) → 예약할 때 새 영상과 고친 캡션을 쓴다.
- 인스타 고치기 시도(2026-12-25, 만두 "숨기고 고쳐 줘"): ① 1/11 08:00 예약 릴스 캡션 2월 7일로 수정 → 메타 비즈니스 스위트가 저장 때마다 '릴스를 처리하는 중에 문제가 발생했습니다' 오류(여러 번, 새로고침 뒤에도 같음). 예약과 옛 캡션 그대로 남음. ② 12/15 릴스 보관 → PC 웹 인스타·메타 비즈니스 스위트에는 릴스 보관 메뉴가 없고 삭제만 있음(삭제하지 않음). 보관은 폰 앱에서만.
- 1/11 릴스 새로 예약(2026-12-25, 만두 "새로 예약해 줘"): 같은 영상(m0111_chat 다시 렌더링)과 2월 7일 캡션으로 @cros_sero 1/11 08:00 예약 완료(릴스 ID 1163640219751225, 플래너에서 확인). 옛 예약(ID 1623799822832989)은 '임시 저장본으로 이동'이 '업데이트 실패'로 끝나고 목록에 '게시 실패' 표시로 남음. 플래너 달력에서는 빠짐. 삭제하지 않음(2026-12-31 만두 "그대로 두기"). 참고: 메타 '동영상 추가'는 파일 창을 띄우므로 자동화할 때는 파일 입력칸을 화면에 남긴 뒤 올린다.
- 붙여넣기 페이지(같은 주소): 1/11·1/15 문구 고침, 12/15 편 뺌. 체크 기록은 그대로.

## 2026-12-24 고정댓글 붙여넣기 페이지 새로 고침
- 왜: 만두 "완료됨 눌러도 적용이 안되", "새로올라간 리스트도 안나와", "딱 오늘 올릴것만 보이는게 좋지".
- 무엇: 첫 화면은 오늘 올라가는 영상만, 탭은 오늘·밀린 것·예정·달았음. 낮 12시가 잘못 보이던 시간 표시 오류 수정. '달았음' 체크는 페이지 db의 pins/{영상ID}에 저장(쓰기는 페이지 주인·편집자만, db 규칙 write admin)이라 다른 기기에서도 유지.
- 파일: youtube_shorts_generator/pinned_page.html(페이지 틀, 새 파일), build_pinned_list.py(이제 틀을 pinned_page.html에서 읽어 영상 목록만 채움). 확인: 69편(2026-12-13 → 2027-01-15).

## 2026-12-13 (추가) 이미 예약된 유튜브 쇼츠 68편 끝 흰 화면 잘라냄 (스튜디오 편집기)
- 왜: 만두 "그럼 십자가로세로 예약된 쇼츠도 다 바꿔야 하잖아??"
- 확인: 스튜디오 편집기(studio.youtube.com/video/영상ID/editor) > 트림 & 자르기 > 새로운 구간 잘라내기로 끝 흰 화면 2.5초를 잘라 낼 수 있음. 지우고 다시 올리지 않아도 되고 영상 주소·예약 시간·고정댓글 목록은 그대로. 시험: 12/13 20:00 d1213_verse(PBMPRGHO7H0), 잘라낼 구간 11:00~끝 → 새 길이 0:11.
- 단점: 저장할 때 "변경사항이 영구적으로 적용된다는 사실을 이해하였습니다" 체크가 필요하고 되돌릴 수 없음(원본은 Google 테이크아웃으로만). 적용까지 몇 분~몇 시간, 그동안은 원래 영상이 보임. 잘라내기만 하면 끝 한 줄 없이 결과 화면에서 끝남.
- 결정: 만두 "웅 나도 1번으로 가자" (스튜디오에서 끝 잘라내기, 영구 적용).
- 한 일 (12/13 오후~밤): 예약된 십자가로세로 쇼츠 68편 모두 끝 흰 화면(약 2.5초)을 잘라냄. 12/13 20:00 편부터 예약 순서대로, 마지막은 1/15 20:00 e0115_cw. 실패 0. 이미 공개된 12/13 08:00 m1213_verse(PpBDXtbbWeM)는 그대로 둠.
- 방법: 편집기 > 트림 & 자르기 > 새로운 구간 잘라내기 > 끝 칸 99:00(영상 끝으로 맞춰짐) > 시작 칸 = 영상 길이 - 2.5초 > ✓ > 저장 > "새 길이(m:ss)" 확인 > 영구 적용 체크 > 변경사항 확인 > "편집 진행 중" 확인. 편별 잘라낼 시작·새 길이 목록은 작업 메모에만(저장소 밖).
- 그대로인 것: 영상 주소, 예약 날짜·시간, 제목·설명·태그, 고정댓글 목록. 적용은 편마다 몇 분~몇 시간 걸리고 그동안은 원래 영상이 보임. 확인: 12/13 밤 목록에서 예약됨 유지, 앞서 적용된 편은 길이가 짧아져 있음(예: 16초 → 14초).
- 앞으로 새로 만드는 쇼츠는 생성기에서 이미 새 끝부분(결과 화면 아래 한 줄)이라 이 작업이 필요 없음.

## 2026-12-13 쇼츠 끝부분 가볍게 + 인스타 릴스 예약 (@cros_sero)
- 왜: 만두 "끝부분 가볍게 바꿔줘" — 마지막 흰 화면(무료로 더 해 보기·주소 카드·검색 안내·캐릭터 2.5초)이 광고처럼 느껴져 끝까지 안 보고 넘길 수 있음. 쇼츠·릴스는 끝까지 보는 비율과 다시 보기가 중요.
- 무엇: `generate_season.py`에 `end_line()`·`draw_end_line()` 추가. 흰 화면 끝 화면을 없애고, 마지막 "몇 개 맞혔어요?" 같은 결과 화면 아래(y=1480, 릴스 하단 캡션에 안 가리게)에 작은 한 줄만 넣음: 퀴즈·퍼즐 "더 많은 퍼즐: 십자가로세로", 인사말·이미지 "더 많은 인사말: 십자가로세로", 말씀 빈칸 "더 많은 말씀: 십자가로세로", 고르기·스티커 "더 많은 자료: 십자가로세로" (세트에 `end_line`을 넣으면 그 글이 우선). 결과 화면은 1.5초 → 2.5초(TAIL_SEC). 결과 화면이 없는 고르기형(chooser)은 같은 배경에 한 줄만 있는 화면 1.5초. 예전 끝 화면은 `frame_end_old`로 남겨 둠. 목소리 안내는 원래 없음(째깍·딩 소리만). 카톡 인사(chat) 화면 중간의 "문구 복사: 검색창에 '십자가로세로 인사말'" 줄은 그대로 둠.
- 영상 길이: 약 20초 → 약 19초. 69편 모두 다시 렌더링(output/ 은 저장소에 없음).
- 이미 유튜브에 예약된 쇼츠는 파일 교체가 안 돼서, 스튜디오 편집기로 끝 흰 화면을 잘라냄(위 (추가) 항목, 68편 완료).
- 인스타 릴스: Meta 비즈니스 스위트(business.facebook.com, @cros_sero 크리에이터 계정, 페이스북 페이지 연결 없이 예약됨)에서 캡션은 `REELS_CAPTIONS.md` 그대로, 날짜·시간은 유튜브와 같게 공개 예약. 12/13 20:00 ~ 12/19 08:00 12편은 예전 끝 화면으로 이미 예약됨(교체하려면 예약 삭제 후 새 영상으로 다시 예약). 그다음부터는 새 끝 화면 영상으로 예약.
- 결과(2026-12-13): 새 끝 화면으로 12/19 20:00 ~ 1/11 08:00 47편 예약 완료(각각 '게시되었습니다' 확인, 12/29 12:00 칭찬 스티커 포함). 12/13 08:00 1편은 시간이 지나 건너뜀. 1/11 20:00 1편은 올리던 중 크롬 연결이 끊겨 예약 안 됨(다시 하기 전 예약 목록에 1/11 20:00 있는지 확인). 1/12~1/15 8편은 30일 한도 때문에 나중에. 앞 12편 교체는 만두 답 기다림.
- 결과 2(2026-12-13 밤): 1/11 20:00 예약 완료(12/19 저녁~1/11 = 48편). 앞 12편 교체: 12/13 20:00은 이미 공개(예전 끝). 12/14 08:00~12/19 08:00 11편은 새 영상으로 다시 예약하고 예전 영상 11편 삭제(게시물 ID·영상 길이로 확인). Meta 예약 목록 최종 59편, 중복 없음. 남은 1/12~1/15 8편은 인스타 29일 한도 때문에 12/17 저녁 8시 30분 이후 한 번에 예약.
- 미리보기: https://claude.ai/artifact/3jGnNajTNyHqcqHR6dNX75

## 2026-12-12 (추가) 인스타 릴스 캡션 초안 (@cros_sero) — 아직 예약 안 함
- 왜: 만두 "인스타그램 만들었어. 십자가로세로 릴스 예약 걸자" (계정 @cros_sero). 유튜브 쇼츠 69편을 같은 날짜·시간에 릴스로.
- 조사(2026-12-12): 인스타 예약은 공개 계정이면 앱에서 가능, 하루 25개·30일 앞까지(help.instagram.com/iphone-app/439971288310029). 해시태그 게시물당 5개 제한(2025-12). 캡션 주소는 눌리지 않아 '프로필 링크'와 네이버 검색어로 안내. 프로필 링크(코디네이터 안): https://crossero.com/?utm_source=instagram&utm_medium=social&utm_campaign=profile
- 무엇: `youtube_shorts_generator/build_reels_list.py` → `REELS_CAPTIONS.md` (제목에서 #shorts 등 빼고, 고정댓글 문구를 '네이버에서 …/프로필 링크' 로 바꾸고, 주제별 해시태그 5개). 61편은 지금 예약 가능, 1/12~1/15 8편은 30일 전부터. 확인 페이지 https://claude.ai/artifact/3gHCN9PKGUBPu1ZXuFQFWW
- 영상 파일은 저장소에 없음(generate_*.py로 다시 만들 수 있음, 1080x1920 약 20초).
- 다음: 만두가 예약 방법을 고르고 캡션에 '좋아'하면 예약. 예약한 뒤 이 기록에 결과를 적는다.

## 2026-12-12 (추가) 어린양 칭찬 스티커 소개 쇼츠 1편 예약 완료
- 왜: 만두 요청 "이것도 쇼츠로 하나 올려야겠네. 적당한 시점에 추가해서 업로드 해놔" (교사 자료 /teachers/stickers/ 어린양 칭찬 스티커 12종·칭찬판·2027 출석판).
- 시점: 2026-12-29(화) 12:00 KST 제안. 08:00·20:00 칸은 1/15까지 모두 차 있어 낮 12시로 따로 넣음. 새해 첫 주일(1/3) 새 반 시작 5일 전이라 A4 라벨지를 사서 인쇄할 시간이 있음.
- 영상(18초): 0초 "주일학교 칭찬 스티커 · 무료 인쇄" + 12종 격자 → 두 장씩 6묶음(칭찬·기도·말씀·참여·사랑·출석) → 칭찬판·2027 출석판 → "제일 필요한 스티커는?" 댓글 번호 유도 → 끝 화면 검색어 "십자가로세로 칭찬 스티커". 그림은 페이지의 lamb-stickers-png.zip(글자있음)과 PDF 판을 그대로 씀.
- 만들기: `SHORTS_SETS=extra CROSSERO_FONT=<Pretendard-ExtraBold> python3 generate_daily.py` → output/extra/x1229_stickers.mp4. 형식 `stickers`(generate_daily.py), 데이터 `extra_sets.json`, 그림 `assets/stickers/`. generate_season.py 끝 화면 검색어를 세트별(end_search)로 바꿀 수 있게 함. PIN_KEYWORDS에 /teachers/stickers/ 추가.
- 상태: 만두가 제목·설명·태그·고정댓글 전문을 보고 "웅" → 십자가로세로 채널(UCSxRJ2gACzTJVAXtM5mpn4w)에 2026-12-29 12:00 GMT+0900 예약 완료. https://youtube.com/shorts/0r7PbkIkE9s (스튜디오 공개 상태 '예약됨' 확인). 태그 16개, 아동용 아님, 연령 제한·유료 프로모션·AI 아니요, 한국어.
- 영상 ID는 extra_sets.json의 yt.video_id. build_pinned_list.py가 extra_sets.json도 읽게 바꿔 PINNED_COMMENTS.md(69편)와 붙여넣기 페이지(같은 주소) 다시 만듦. 고정댓글은 12/29 공개 뒤 붙여넣기.

## 2026-12-12 (추가) 쇼츠 고정댓글에서 주소 빼고 검색어로
- 왜: 만두 지적 "쇼츠는 고정댓글에 링크 못 넣잖아". YouTube 고객센터(support.google.com/youtube/answer/13748639): 스팸·사기 방지로 쇼츠 댓글·설명의 URL은 클릭되지 않음. 클릭되는 곳은 채널 프로필 링크(최대 14개), 쇼츠 '관련 동영상' 링크 등.
- 무엇: 68편 고정댓글 끝의 '👉 https://crossero.com/…'를 "네이버·유튜브에서 '십자가로세로 ○○' 검색하면 바로 나와요 🔎 (채널 프로필 링크로도 들어갈 수 있어요)"로 바꿈. 검색어는 페이지별(새해 인사말·연말 인사말·새해 이미지·성탄 퍼즐·성경 통독·오늘의 말씀·교회 전단지 등). 채널 프로필에는 crossero.com 외 링크 4개가 이미 있음.
- 바꾼 파일: `shorts_lib.py`(PIN_KEYWORDS, pin_without_link), `build_more_sets.py`(생성 때 적용), `season_sets.json`·`daily_sets.json`·`more_sets.json`, `PINNED_COMMENTS.md`, 붙여넣기 페이지 다시 올림(같은 주소).
- 설명란 주소도 클릭은 안 되지만 이미 업로드된 상태라 그대로 둠(설명에는 검색 안내 줄이 이미 있음). 앞으로 새 쇼츠 고정댓글은 pin_without_link를 거쳐 만든다.

## 2026-12-12 (추가) 쇼츠 고정댓글 붙여넣기 목록
- 왜: 만두 요청 "올라가는 영상마다 댓글은 바로 붙여넣기 할 수 있게". 예약 공개 영상은 공개 전 댓글이 막혀 있어 공개 후 사람이 붙여넣어야 함.
- 무엇: 예약된 68편(절기 3 + 매일 16 + 하루 2편 추가 49)의 공개 날짜·시간·제목·쇼츠 링크·고정댓글을 `youtube_shorts_generator/PINNED_COMMENTS.md`로 정리. 복사 버튼·'달았음' 체크·지금 달 차례만 보기가 있는 페이지: https://claude.ai/artifact/NSNNR98XL75rzg6mbap788
- 만들기: `python3 youtube_shorts_generator/build_pinned_list.py [html경로]` (season/daily_sets.json의 video_id, more_sets.json + more_uploads.json에서 읽음). 쇼츠를 더 예약하면 다시 실행하고 페이지도 다시 올림.
- 확인: 댓글 속 crossero.com 주소 20개 모두 200(2026-12-12).

## 2026-12-12 (추가) 쇼츠 하루 2편 49편 예약 완료
- 만두 허락(👍) 후 십자가로세로 채널(UCSxRJ2gACzTJVAXtM5mpn4w)에 49편 모두 예약 공개. 오전 8시 34편(12/13~1/15) + 저녁 8시 15편(1/1~1/15), 시간대 현지 시간(GMT+0900). 기존 저녁 8시 매일 쇼츠와 합쳐 1/1~1/15는 하루 2편.
- 설정: 제목·설명·태그 16개, 아동용 아님, 연령 제한 아니요, 유료 프로모션 아니요, AI 사용 아니요, 언어 한국어. 예약 버튼 전에 날짜·시간·시간대를 확인(틀리면 멈춤).
- 확인: 스튜디오 Shorts 목록에서 49편 모두 '예약됨', 날짜가 표와 같음(2026-12-12 확인). 하루 업로드 한도에는 걸리지 않음.
- 영상 ID는 `youtube_shorts_generator/more_uploads.json`(build_more_sets.py가 more_sets.json을 다시 만들어도 지워지지 않게 따로 둠).
  - 12/13 08:00 m1213_verse → https://youtube.com/shorts/PpBDXtbbWeM
  - 12/14 08:00 m1214_chat → https://youtube.com/shorts/SIgmV3y4zHE
  - 12/15 08:00 m1215_ox → https://youtube.com/shorts/v2qeqKtUrNA
  - 12/16 08:00 m1216_chat → https://youtube.com/shorts/ddMEAU8_ciY
  - 12/17 08:00 m1217_quiz → https://youtube.com/shorts/H5GINfiHBgQ
  - 12/18 08:00 m1218_img → https://youtube.com/shorts/yvxC6KmKD70
  - 12/19 08:00 m1219_chat → https://youtube.com/shorts/_A75bl5dH9Y
  - 12/20 08:00 m1220_verse → https://youtube.com/shorts/s_e-fbcSESU
  - 12/21 08:00 m1221_chat → https://youtube.com/shorts/ewBAW83M0pI
  - 12/22 08:00 m1222_ox → https://youtube.com/shorts/yB4BsjbD-ns
  - 12/23 08:00 m1223_chat → https://youtube.com/shorts/x1yrDU19hmg
  - 12/24 08:00 m1224_chat → https://youtube.com/shorts/hp-x2nrgzjM
  - 12/25 08:00 m1225_img → https://youtube.com/shorts/mlcAEewja5I
  - 12/26 08:00 m1226_chat → https://youtube.com/shorts/YPNfTNNY0Ok
  - 12/27 08:00 m1227_verse → https://youtube.com/shorts/ZUyQ_rr9ylA
  - 12/28 08:00 m1228_chat → https://youtube.com/shorts/Cr9rB2BKW6k
  - 12/29 08:00 m1229_ox → https://youtube.com/shorts/QsOL7dKQ8t4
  - 12/30 08:00 m1230_chat → https://youtube.com/shorts/iJayrtwW40c
  - 12/31 08:00 m1231_chat → https://youtube.com/shorts/Z2TDatlxt5o
  - 01/01 08:00 m0101_chat → https://youtube.com/shorts/juI6l99TQs8
  - 01/01 20:00 e0101_cw → https://youtube.com/shorts/ro3u0mOaTWM
  - 01/02 08:00 m0102_img → https://youtube.com/shorts/lvmDHRXghho
  - 01/02 20:00 e0102_reading → https://youtube.com/shorts/OQgYiL6By2M
  - 01/03 08:00 m0103_verse → https://youtube.com/shorts/0zV5y8SF_-Y
  - 01/03 20:00 e0103_verse → https://youtube.com/shorts/PtcInSDFOWw
  - 01/04 08:00 m0104_chat → https://youtube.com/shorts/cRbgTTB8zrM
  - 01/04 20:00 e0104_quiz → https://youtube.com/shorts/9-8NZnw3u7A
  - 01/05 08:00 m0105_chat → https://youtube.com/shorts/sTW_eaFtvtY
  - 01/05 20:00 e0105_ox → https://youtube.com/shorts/OWWDoTgBQ5o
  - 01/06 08:00 m0106_chat → https://youtube.com/shorts/KU_yqUuAFPk
  - 01/06 20:00 e0106_qr → https://youtube.com/shorts/dctFEajHnqs
  - 01/07 08:00 m0107_chat → https://youtube.com/shorts/PapaHTS5ro8
  - 01/07 20:00 e0107_quiz → https://youtube.com/shorts/ozDv9QW1QhI
  - 01/08 08:00 m0108_chat → https://youtube.com/shorts/mEEoJLMqmB8
  - 01/08 20:00 e0108_cw → https://youtube.com/shorts/TilsocvWYrk
  - 01/09 08:00 m0109_chat → https://youtube.com/shorts/aK331ZW7_4c
  - 01/09 20:00 e0109_quiz → https://youtube.com/shorts/LogYQY5Ag8o
  - 01/10 08:00 m0110_verse → https://youtube.com/shorts/xfSxTurQj4k
  - 01/10 20:00 e0110_verse → https://youtube.com/shorts/eggtx9t5qUw
  - 01/11 08:00 m0111_chat → https://youtube.com/shorts/0sjpwB7S0sw
  - 01/11 20:00 e0111_quiz → https://youtube.com/shorts/zEv6d5Kwims
  - 01/12 08:00 m0112_chat → https://youtube.com/shorts/dzCELjcSTEs
  - 01/12 20:00 e0112_ox → https://youtube.com/shorts/P7t-tWP3Xro
  - 01/13 08:00 m0113_chat → https://youtube.com/shorts/sHyv6ZSEeYY
  - 01/13 20:00 e0113_flyer → https://youtube.com/shorts/mN5GwyNv8KQ (2026-12-25 비공개, 새 영상 z0BjohiaDCc로 교체)
  - 01/14 08:00 m0114_chat → https://youtube.com/shorts/nQVkKBWWwRM
  - 01/14 20:00 e0114_quiz → https://youtube.com/shorts/J58ve5Vi-RI
  - 01/15 08:00 m0115_img → https://youtube.com/shorts/vHouBROUScE (2026-12-25 비공개, 새 영상 s6NR-8sMA-Y로 교체)
  - 01/15 20:00 e0115_cw → https://youtube.com/shorts/nknOlDrXdvI
- 다음: 고정댓글은 각 영상 공개 후 만두가 "댓글 달아줘" 할 때 more_uploads.json의 `pinned_comment`에 기록. 1월 중순 이후 칸은 공개 48시간·7일 뒤 분석 보고 정함.

## 2026-12-12 (추가) 쇼츠 하루 2편으로 늘리기 계획 (49편 제작, 업로드는 만두 허락 후)
- 왜: 만두 요청 "지금 예약 시간과 12시간 차이 나게, 인사말 서비스로 1월 중순까지 추가 쇼츠". 기존 매일 쇼츠가 20:00이라 새 칸은 **08:00(한국 시간)**. 1/1~1/15는 20:00 칸도 이어서 채워 하루 2편.
- 무엇: 오전 8시 34편(12/13~1/15) + 저녁 8시 15편(1/1~1/15) = 49편.
  - 오전: 새 인사말·문구 모음(crossero.com/greetings/, feat-greetings 브랜치)으로 안내. 받는 사람별 카톡 인사 3개(chat 21편), 양띠 이미지 5종 고르기(images 4편), 인사에 붙이는 말씀 빈칸(verse), 새해·성탄 상식 OX·퀴즈. 1/3·1/10 주일은 새해 말씀 뽑기(verse/new-year/).
  - 저녁(1월): 통독(reading/, reading/2027/), 교회 초대 QR(c/), 행사 전단지(flyer/), 오늘의 말씀(today/), 가로세로 3편. 통독 첫 2주에 맞춰 창세기 문제 위주.
- 확인한 사실: 2027 = 정미년(양띠, 천간 정=불=붉은 양), 2027 설날 = ~~2월 6일(토)~~ → 2월 7일(일)이 맞음(2026-12-24 정정). 모든 성경 문장은 data/bible에서 대조(build_more_sets.py의 check()가 틀리면 멈춤). 수 1:9는 개역한글 "마음을 강하게 하고 담대히 하라". 창 1:16은 '두 큰 광명'이라 해·달 문제는 뺌. 화면 글꼴(Pretendard)에 한자가 없어 화면 글에서는 한자를 뺌.
- 바꾼 파일: `youtube_shorts_generator/generate_daily.py`(chat·images 형식 추가, `SHORTS_SETS=more`면 more_sets.json → output/more), `youtube_shorts_generator/build_more_sets.py`(49편 데이터 생성, 저장소 루트에 greetings_data.py 필요), `more_sets.json`, `images/greetings/2027-*.jpg`(feat-greetings와 같은 파일).
- 만들기: `python3 youtube_shorts_generator/build_more_sets.py` 후 `cd youtube_shorts_generator && SHORTS_SETS=more CROSSERO_FONT=... python3 generate_daily.py`.
- 확인표(영상 미리보기 포함): https://claude.ai/artifact/8EUQ8HB5bmmGcBRMHimo6F
- 남은 일: (완료, 위 '49편 예약 완료' 참고) greetings 페이지가 12/13 08:00 전에 공개돼 있어야 함. 하루 업로드 한도에 걸리면 이틀로 나눠 올림.

## 2026-12-12 (추가) 매일 쇼츠 16편 예약 완료
- 만두 허락("예약해줘") 후 십자가로세로 채널(UCSxRJ2gACzTJVAXtM5mpn4w)에 16편 모두 예약 공개, 한국 시간 20:00. 앞서 예약한 3편(12/14·12/17·12/28)과 합쳐 12/13~12/31 매일 1편.
- 설정: 제목·설명·태그 16개, 아동용 아님, 연령 제한 아니요, 유료 프로모션 아니요, AI 사용 아니요, 언어 한국어, 시간대 현지 시간(GMT+0900). `daily_sets.json`의 각 `yt`에 `video_id`, `status: scheduled` 기록.
  - 12/13 verse → https://youtube.com/shorts/PBMPRGHO7H0
  - 12/15 ox → https://youtube.com/shorts/lunFq_I7ofY
  - 12/16 play → https://youtube.com/shorts/2umaG-hV75A
  - 12/18 cw → https://youtube.com/shorts/RdQSRAe-B_U
  - 12/19 reading → https://youtube.com/shorts/_pOr6LsbDBA
  - 12/20 verse → https://youtube.com/shorts/zNF1fTd2KyM
  - 12/21 bethlehem → https://youtube.com/shorts/scZ4fqfCCwo
  - 12/22 ox → https://youtube.com/shorts/2PY_7jJk87U
  - 12/23 flyer → https://youtube.com/shorts/cQB-o567JeU
  - 12/24 eve → https://youtube.com/shorts/RstP7-qdflA
  - 12/25 cw → https://youtube.com/shorts/07C0ZPN2x4E
  - 12/26 reading → https://youtube.com/shorts/eipFprGwMgc
  - 12/27 verse → https://youtube.com/shorts/Ndnmx2a6xyE
  - 12/29 ox → https://youtube.com/shorts/LPMZ3hv1xlk
  - 12/30 newyear → https://youtube.com/shorts/X1yq6BjIFzo
  - 12/31 eve → https://youtube.com/shorts/Cn6RDjY7Dmw
- 실수와 고친 점: d1219_reading이 날짜 입력이 안 먹어 12/13로 잡혔다가 동영상 세부정보에서 12/19로 고침. 이후 예약 버튼 전에 날짜·시간·시간대를 확인하는 단계를 넣음.
- 다음: 고정댓글은 각 영상 공개 후 만두가 말할 때 `pinned_comment`로 단다. 공개 48시간·7일 뒤 분석.

## 2026-12-12 (추가) 매일 쇼츠 16편 (12/13~12/31) 만들기 — 업로드는 만두 허락 후

만두 요청: "쇼츠 하루에 하나씩, 12월 말까지. 교회 절기 잘 체크하고, 주 단위로 같은/비슷한 콘텐츠 반복."

- 조사(2026-12-12 유튜브 쇼츠 검색): '오늘의 말씀 | 책 장:절' 시리즈 1.2~2.5만, '90%가 틀리는 성경 문제' 2.8만, 넌센스 성경퀴즈 5.7만, OX 5문제 1.1만, '성탄절의 진짜 의미' 상식 뒤집기 5.8천, '성경 통독 잘하는 법' 8.8만. 말씀 뽑기 영상은 300~400회로 낮음. 오호아재 경험: 첫 1초에 목표가 보이는 퍼즐·퀴즈가 계속시청 가장 높음(33%), 상황극·50초 넘는 영상은 낮음.
- 절기(2026): 대림절 11/29 시작, 셋째 주일 12/13, 넷째 주일 12/20, 성탄 12/25(금), 성탄 후 첫 주일 12/27, 송구영신 12/31(목). 새해 통독 안내는 12/26 전에.
- 요일별 반복: 일 주일 말씀 빈칸(verse) · 월 성경 퀴즈 3문제(quiz3) · 화 헷갈리는 상식 OX(ox) · 수 우리 교회에 맞는 자료 고르기(chooser: 성극·전단지·송구영신) · 목 말씀 빈칸 3문제(quiz3) · 금 미니 가로세로(crossword) · 토 2027 통독(quiz3/chooser). 이미 예약된 12/14(월)·12/17(목)·12/28(월)은 그대로 둔다.
- 파일: `youtube_shorts_generator/generate_daily.py` (5가지 형식), `daily_sets.json` (16편의 문제·제목·설명·태그 16개·고정댓글·예약 시간·설정). `generate_season.py`는 정답 아래 '(개역한글)'을 성경 아닌 답에서 빼고(`bible_ref: false`), 머리 배지 문구를 `badge`로 바꿀 수 있게 함.
- 화면: 오른쪽 '@십자가로세로' 표시(세로 60% 지점)와 쇼츠 오른쪽 버튼 줄을 피하도록 OX 칸·고르기 카드·가로세로 힌트를 배치. 길이 13~24초.
- 설명란마다 "🔎 유튜브·네이버 검색창에 '십자가로세로'" 줄과 사이트 링크. 고정댓글은 영상 속 한 장면(첫 문제 등)을 짚고 검색을 권한다.
- 성경 본문은 data/bible(개역한글)에서 확인: 사 9:6, 눅 1:5·26·27·38, 2:7·10·11·14·26·52, 마 1:23, 2:1·11·12·13, 요 1:14, 시 90:12, 빌 3:13, 계 21:5, 사 43:19. '마구간'은 성경 본문에 없음.
- 만들기: `CROSSERO_FONT=…/Pretendard-ExtraBold.otf python3 generate_daily.py [id]` → output/daily/<id>.mp4, <id>_meta.txt
- 다음: 만두가 날짜표·샘플을 보고 허락하면 십자가로세로 채널(UCSxRJ2gACzTJVAXtM5mpn4w)인지 확인 후 예약 업로드. 고정댓글은 공개 후 만두가 말할 때.

## 2026-12-12 (추가) 절기 쇼츠 3편 예약 완료와 분석 계획
- 예약한 영상 (십자가로세로 채널, 모두 한국 시간 20:00 공개):
  - 12/14(월) 동방박사 예물 3가지 다 아세요? → https://youtube.com/shorts/rh80m7Vc3Yo
  - 12/17(목) 목자들이 받은 표적은? → https://youtube.com/shorts/2KzBDMhLKVM
  - 12/28(월) 새해 말씀 빈칸 3문제 → https://youtube.com/shorts/N_MylyINpfk
- 넣은 설정(오호아재 설정 형식 참고): 제목·설명(문제·정답·구절·사이트 링크·해시태그), 태그 16개, 아동용 아님, 연령 제한 아니요, 유료 프로모션 아니요,
  AI 사용 아니요(퀴즈 글자 그래픽·만화 마스코트·합성 효과음뿐, 실제처럼 보이는 합성 인물·사건·음성 없음), 개념 설명 자동 제공 허용, 언어 한국어,
  카테고리 비영리/사회운동(채널 기본값 유지), 댓글 켜짐·모든 사용자.
- 고정댓글: season_sets.json의 pinned_comment. 영상 속 한 장면(빈칸·문제)을 짚고 검색창에 '십자가로세로' 검색을 권함. 공개 후에만 달 수 있어 공개 직후 단다(만두 확인 후).
- 분석 계획(같은 Studio 탭 콘텐츠 → 영상 → 분석):
  - 공개 48시간 뒤: 조회수, 계속 시청 비율(스와이프하지 않은 비율), 평균 시청 시간·지속률, 댓글 수(0~3 답), 구독 증감.
  - 공개 7일 뒤: 같은 숫자 + 트래픽 소스(쇼츠 피드/검색), 검색어, 외부 링크 클릭(가능하면 Clarity에서 crossero.com 유입).
  - 판단 기준: 계속 시청 15.8%(지금 채널 평균)보다 높으면 '0초 퀴즈' 형식 유지·주 2편. 30% 이상이면 같은 틀로 1월 신년·설 퀴즈 시리즈.
    지속률이 2번 문제에서 크게 떨어지면 문제 수를 2개로 줄이거나 문제당 3초로. 댓글이 0이면 끝 화면 질문을 더 앞에(Q3 직후) 넣기.
  - 기존 말씀카드형(추수감사 263회, OX 퀴즈 221회)과 같은 기간 숫자를 나란히 비교.
- 바꾼 파일: season_sets.json(video_id·status 추가, 카테고리를 실제 값으로), DEVLOG.md, CLAUDE.md.

## 2026-12-12 · 절기 쇼츠 생성기(generate_season.py)와 업로드 자동화 시험 — shorts-autoupload 브랜치
- 무엇을: youtube_shorts_generator/generate_season.py + season_sets.json(새). 성탄 2편(동방박사 예물, 목자들이 받은 표적)·새해 말씀 1편, 각 20초.
  shorts_lib.py는 글꼴만 바꿈(CROSSERO_FONT 환경변수가 있으면 그 한글 폰트, 없으면 맥 기본 애플고딕 그대로).
- 왜: 십자가로세로 채널 Shorts 28일 '계속 시청' 15.8%(11/13~12/10, 조회 1.2천). 기존 퀴즈 쇼츠는 첫 3초가 안내 화면이고 31초.
  오호아재에서 '첫 1초에 목표가 보이는 퀴즈'가 계속 시청 50% 안팎으로 가장 좋았던 것을 반영해
  0초부터 1번 문제+타이머, 문제당 4초+정답 1.5초, '몇 개 맞혔어요? 댓글로 0~3'으로 끝냄. 째깍·딩 소리는 직접 합성(저작권 없음).
  정답 화면에 구절 위치(개역한글)를 보여 주고, 문제는 data/bible 개역한글 본문으로 확인함.
- 링크: 성탄 퍼즐(/christmas/puzzles.html), 성탄 성극 대본(/christmas/), 새해 말씀 뽑기(/verse/new-year/).
- 유튜브 채널: 같은 구글 계정(만두 Chrome) 안의 브랜드 채널 '십자가로세로'(@십자가로세로). Studio 오른쪽 위 프로필 → 계정 전환으로 로그인 없이 바뀜.
  오호아재·테라스페이스는 다른 채널이니 올리기 전에 왼쪽 위 채널 이름을 꼭 확인.
- 자동화로 알게 된 것: Studio 업로드 창에 숨은 파일 입력칸이 있어 Claude in Chrome이 파일을 넣을 수 있음(한 번에 3.8MB 이하, 20초 영상은 약 0.5MB).
  예약 공개 영상에는 공개 전 댓글을 달 수 없어 고정댓글은 공개 시각 이후에 달아야 함.
- 다시 만들 때(맥): cd youtube_shorts_generator && python3 generate_season.py  → output/season/<id>.mp4, <id>_meta.txt(제목·설명·태그·고정댓글·예약 시간)
  리눅스: CROSSERO_FONT=/경로/Pretendard-ExtraBold.otf python3 generate_season.py
- 바꾼 파일: youtube_shorts_generator/generate_season.py(새), season_sets.json(새), shorts_lib.py(글꼴), CLAUDE.md, DEVLOG.md. 사이트 페이지는 안 바꿈.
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
