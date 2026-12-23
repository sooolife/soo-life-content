# soo_life_ 콘텐츠 자동화

> **누가 무엇을 맡는지는 [TEAM.md](TEAM.md)를 봅니다.** 아래 내용과 다르면 TEAM.md가 맞습니다.

평일마다 클라우드의 Claude가 주제 하나로 **네이버 블로그 원고 + 인스타 캐러셀 + 스레드 2개**를 만들고,
인스타·스레드는 Metricool로 자동 예약합니다. 토요일에는 주간 성과 리포트를 씁니다.

| 채널 | 시간(월~금) | 방식 |
|---|---|---|
| 인스타그램 | 09:00 | 텍스트 카드 캐러셀, Metricool 자동 발행 |
| 스레드 | 09:00, 15:00 | Metricool 자동 발행 |
| 네이버 블로그 | 09:00 전 | `posts/날짜/blog.md` 원고 생성 → **직접 붙여넣기** |

> 네이버 블로그는 공식 글쓰기 API가 없고 자동 업로드는 계정 제재·캡차 위험이 있어 원고까지만 자동화합니다.

## 폴더 구조
```
config.json            목표, 브랜드 톤, Metricool 정보, 일정, review_mode
guidelines.md          작성 지침 (최우선)
naver-seo.md           네이버 블로그 노출 기준 (출처 포함)
my-notes.md            ★직접 입력: 내 실제 경험·사실
brand-facts.md         ★직접 입력: 수라이프 제품 사실, 스토어 주소
blog-stats.md          ★직접 입력: 블로그·스마트스토어 성과
insights.md            매일 분석으로 쌓이는 인사이트
topics.md              주제 큐 (직접 추가 가능)
log.md                 발행 기록
scripts/make_cards.py  인스타 카드 이미지 생성기
routines/daily.md      매일 루틴 지시문
routines/weekly-report.md 주간 리포트 지시문
posts/YYYY-MM-DD/      analysis.md, plan.md, blog.md, instagram.md, threads.md, review.md, scheduled.md
cards/YYYY-MM-DD/      01.png ... (인스타 이미지)
reports/               주간 리포트
```

## 설정 방법 (한 번만)

1. **GitHub 공개 저장소 만들기** — github.com → New repository → 이름 예: `soo-life-content`, **Public**.
   (인스타 이미지를 공개 URL로 Metricool에 넘기려면 공개여야 합니다. 블로그 원고도 공개된다는 점 참고.)
2. 이 폴더의 파일 전부를 저장소에 업로드 (Add file → Upload files, 폴더째 드래그).
3. **claude.ai/code** 에서 GitHub 연결 후 이 저장소를 선택하고, Metricool 커넥터가 연결돼 있는지 확인.
4. **루틴 2개 만들기** (claude.ai/code → Routines, 또는 Claude Code에서 `/schedule`):
   - 매일 루틴: 저장소 = 위 저장소, 일정 = 평일 07:00 KST (cron `0 22 * * 0-4`, UTC 기준)
     프롬프트: `routines/daily.md 의 지시를 그대로 수행해줘.`
   - 주간 리포트: 일정 = 토요일 10:00 KST (cron `0 1 * * 6`)
     프롬프트: `routines/weekly-report.md 의 지시를 그대로 수행해줘.`
   - 두 루틴 모두 Metricool 커넥터를 켜 두세요.

## 블로그 올리는 법 (매일)
1. (처음 한 번) GitHub 저장소 → Settings → Pages → Source: `Deploy from a branch`, Branch: `main` / `(root)` → Save.
   몇 분 뒤 `https://sooolife.github.io/soo-life-content/` 주소가 생깁니다.
2. **원고 확인:** 매일 `https://sooolife.github.io/soo-life-content/posts/날짜/blog.html` 을 엽니다 (예: `posts/2026-12-01/blog.html`). 사진·태그·카테고리까지 실제 게시물 순서대로 보입니다.
3. **발행:** 마음에 들면 Codex 에 "발행해"라고 하면서 `posts/날짜/naver/` 폴더(publish.json, publish.md, 01.jpg …)를 넘겨줍니다.
   Codex 는 로그인된 네이버 블로그(sahani11) 글쓰기 화면에서 제목·본문 입력 → 정해진 문단 사이에 사진 첨부 → 태그·카테고리 `리빙`·전체 공개 확인 → 발행 → 게시물 링크 확인.
4. 발행된 링크는 `posts/날짜/naver/publish.md` 의 기록 칸에 적어 두면 다음 날 성과 분석에 쓰입니다.

> Claude 의 브라우저 도구(내장 브라우저, Chrome 확장)는 네이버 주소 접속이 차단되어 있어 발행은 Codex 에서 합니다 (2026-11-30 확인).

## 운영 팁
- 처음 며칠은 `config.json` 의 `"review_mode": true` 로 두면 Metricool에 **임시저장**으로만 들어가서, 확인 후 직접 발행할 수 있어요. 마음에 들면 `false` 로.
- 쓰고 싶은 주제는 `topics.md` 맨 위에 `- [ ] 주제` 로 추가.
- 톤이 마음에 안 들면 `config.json` 의 `brand_voice` 를 고치면 다음 날부터 반영됩니다.
- 문제가 생기면 `posts/날짜/ERROR.md` 를 확인하세요.
