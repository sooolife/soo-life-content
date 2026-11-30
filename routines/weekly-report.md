# 주간 성과 분석 루틴 (매주 토요일 10:00 KST 실행)

`config.json` 의 Metricool 브랜드(soo_life_, Asia/Seoul)를 사용합니다.

1. 지난 월~금(이번 주) 기간으로 Metricool 분석 도구를 사용해
   인스타그램·스레드 게시물별 도달, 좋아요, 댓글, 저장, 공유를 가져옵니다.
   (먼저 `getAnalyticsAvailableMetrics` 로 쓸 수 있는 지표를 확인)
2. `log.md` 의 주제와 매칭해 표로 정리합니다.
3. 분석:
   - 가장 반응 좋은 주제 2개 / 낮은 주제 2개와 그 이유 추정
   - 스레드 09:00 vs 15:00 비교
   - `getBestTimeToPostByNetwork`(instagram) 로 다음 주 최적 시간 확인
4. 다음 주 개선안:
   - 반응 좋은 주제와 비슷한 새 주제 5개를 `topics.md` 맨 위(첫 `- [ ]` 앞)에 추가
   - 게시 시간 변경이 필요해 보이면 **제안만** 적고 `config.json` 은 바꾸지 마세요.
5. 결과를 `reports/YYYY-Www.md` 로 저장하고 커밋·푸시합니다.
