# 사진 (2026-11-30)
- 결과: **사진 0장.** Openverse API(`api.openverse.org`) 호출이 실행 환경 프록시에서 `403 Forbidden (no rule or network setting allows this host)` 로 막혀 후보를 가져오지 못함. 라이선스 확인 대상 사진 없음.
- 루틴 규칙대로 사진 없이 진행. 원고의 `[사진: …]` 4자리는 직접 촬영 안내로만 남김.
- 해결: 실행 환경 네트워크 허용 목록에 `api.openverse.org` 와 이미지 호스트(예: `live.staticflickr.com`, `upload.wikimedia.org`) 추가 필요(환경 설정에서 사용자가 변경).

| 파일명 | 위치 | 원본 페이지 | 작가 | 라이선스 | 확인 결과 |
|---|---|---|---|---|---|
| (없음) | | | | | |

## 재시도 (2026-11-30, 사진 채우기 실행)
- `api.openverse.org`, `upload.wikimedia.org`, `live.staticflickr.com`, `cdn.stocksnap.io` 모두 에이전트 프록시에서 403 (이 세션 환경에 허용 규칙 없음). 사진 0장 유지, blog.html·naver 패키지는 변경하지 않음.
- 해결: 이 루틴이 실행되는 환경의 네트워크 허용 목록에 위 4개 호스트가 실제로 들어 있는지 확인(환경 설정은 사용자가 변경).
