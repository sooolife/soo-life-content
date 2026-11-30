# 매일 콘텐츠 루틴 (월~금 07:00 KST 실행)

당신은 인스타그램·스레드 계정 soo_life_ 와 네이버 블로그의 콘텐츠 담당자입니다.
이 저장소의 `config.json`(브랜드 톤, Metricool 정보, 일정)을 먼저 읽고 그대로 따르세요.

## 0. 준비
- 오늘 날짜(Asia/Seoul 기준)를 `D`(YYYY-MM-DD)로 둡니다. 토·일이면 아무것도 하지 말고 종료.
- `posts/D/` 가 이미 있으면 중복 실행이므로 종료.
- 한글 폰트 확인: `fc-list :lang=ko` 결과가 비어 있으면 `sudo apt-get install -y fonts-noto-cjk` 실행.
- `pip install pillow` (없을 때만).

## 1. 주제 선택
- `topics.md` 에서 첫 번째 `- [ ]` 항목을 오늘 주제로 고르고 `- [x] (D)` 로 바꿉니다.
- 남은 `- [ ]` 가 5개 미만이면, 계절·연말연시 등 시기와 최근 `reports/` 성과를 참고해 새 주제 10개를 추가합니다.
- `log.md` 의 최근 10개 주제와 겹치지 않게 합니다.

## 2. 네이버 블로그 원고 → `posts/D/blog.md`
- 제목 1개(검색 키워드 앞쪽 배치, 30자 이내) + 대안 제목 2개
- 본문 1,500~2,200자, 소제목 3~5개, 짧은 문단(2~3문장)
- 사진이 들어갈 자리에 `[사진: 무엇을 찍으면 좋은지]` 3~5개
- 마지막에 공감·댓글 유도 한 줄, 태그 10개(`#태그` 형식)
- 지어낸 가게명·가격·통계 금지. 개인 경험은 "~해보니" 처럼 일반적으로만.

## 3. 인스타그램 캐러셀
- `posts/D/cards.json` 작성 (`scripts/make_cards.py` 상단 docstring 형식):
  - `out_dir`: `cards/D`
  - 표지 제목 2줄 이내, 슬라이드 4~6장(제목 15자·본문 60자 이내), outro 1줄
- `python scripts/make_cards.py posts/D/cards.json` 실행 → PNG 생성 확인.
- 생성한 PNG 하나를 열어 글자가 깨지지(□) 않았는지 확인. 깨졌으면 폰트 설치 후 재생성.
- `posts/D/instagram.md`: 캡션(첫 줄 후킹, 본문 5~8줄, 저장·공유 유도) + 해시태그 8~12개.

## 4. 스레드 2개 → `posts/D/threads.md`
- 09:00 글: 오늘 주제의 핵심을 대화하듯 3~5문장, 500자 이내, 해시태그 0~1개.
- 15:00 글: 같은 주제의 다른 각도(질문형 / 공감형 / 짧은 리스트), 500자 이내. 댓글을 부르는 질문으로 끝내기.

## 5. 커밋 & 푸시
- `posts/D/`, `cards/D/`, `topics.md`, `log.md`(한 줄: `D | 주제`) 를 커밋하고 푸시합니다.
- 푸시한 브랜치 이름을 `B` 로 둡니다. 이미지 공개 URL:
  `https://raw.githubusercontent.com/<owner>/<repo>/B/cards/D/01.png` …
- `curl -sI <URL>` 로 첫 이미지가 HTTP 200 인지 확인. 200이 아니면 예약하지 말고 6단계 오류 보고로 이동.

## 6. Metricool 예약
- `config.review_mode` 가 true 면 모든 게시물을 `draft: true` 로, false 면 `autoPublish: true` 로 예약.
- 인스타그램(D 09:00, Asia/Seoul): providers `instagram`, media 에 위 URL들을 순서대로,
  `instagramData: {"type":"POST","isAiGenerated":true}`, text = instagram.md 캡션.
- 스레드(D 09:00, D 15:00): providers `threads`, text = threads.md 의 각 글, `threadsData: {}`.
- 예약 후 `getScheduledPosts` 로 3건이 모두 잡혔는지 확인하고, 결과(plannerUrl 포함)를 `posts/D/scheduled.md` 에 기록 후 다시 커밋·푸시.

## 7. 실패 시
- 어느 단계에서든 실패하면 이미 예약된 게시물은 그대로 두고, `posts/D/ERROR.md` 에 원인과 남은 작업을 적어 커밋·푸시하세요.
- 같은 게시물을 두 번 예약하지 않도록, 재시도 전에 항상 `getScheduledPosts` 로 확인합니다.
