# 인스타·스레드 직접 연결 설정 (Metricool 없이)

예약 글은 `queue/` 폴더에 들어 있고, GitHub 서버가 1시간마다 확인해서 시간이 된 글을 올려요.
그래서 PC가 꺼져 있어도 올라가요. 지금 12/16~12/31 글 11개가 들어 있어요.

아래는 **사장님이 직접 하셔야 하는 부분**이에요.
로그인, 권한 승인, 토큰은 제가 보거나 입력하면 안 되는 것들이라 직접 해 주세요.
메타 화면 메뉴 이름은 조금씩 바뀌기도 해서, 아래 이름과 똑같지 않을 수 있어요.

---

## 0. 먼저 확인
- 인스타그램 앱 → 프로필 → 설정 → **계정 유형**이 '비즈니스' 또는 '크리에이터'인지 확인해 주세요.
  '개인'이면 API로 올릴 수 없어서, 이 경우 '프로페셔널 계정으로 전환'을 해 주셔야 해요.

## 1. 메타 개발자 계정과 앱 만들기 (PC 권장)
1. developers.facebook.com 에 접속해서 페이스북 계정으로 로그인 → 개발자로 등록
2. **내 앱 → 앱 만들기**
3. 사용 사례에서 **Instagram API (Instagram 로그인)** 와 **Threads API** 두 개를 고르기
   - 한 앱에 둘 다 안 되면 앱을 두 개 만들어도 돼요 (인스타용, 스레드용).
4. 앱은 **개발 모드** 그대로 둬도 돼요. 본인 계정에만 올리는 거라 메타 심사(앱 검수)는 필요 없어요.

## 2. 인스타그램 연결
1. 앱 대시보드 → Instagram API → **API 설정 (Instagram 로그인)**
2. 권한: `instagram_business_basic`, `instagram_business_content_publish`
3. **계정 추가**에서 @soo_life_ 로 로그인하고 승인
   (테스터 초대가 뜨면 인스타그램 앱 → 설정 → 웹사이트 권한 → 테스터 초대에서 수락)
4. **토큰 생성** → 나온 긴 토큰과 **Instagram 사용자 ID**(숫자)를 메모장에 잠깐 복사

## 3. 스레드 연결
1. 앱 대시보드 → Threads API → 설정
2. 권한: `threads_basic`, `threads_content_publish`
3. **역할 → Threads 테스터**에 soo_life_ 추가 → 스레드 앱(또는 웹)에서 초대 수락
4. 토큰 생성 도구에서 **장기 토큰**과 **Threads 사용자 ID**(숫자)를 복사

## 4. GitHub 에 넣기 (토큰은 여기에만)
github.com/sooolife/soo-life-content → **Settings → Secrets and variables → Actions → New repository secret**
아래 2개를 하나씩 만들어 주세요. 이름은 똑같이 적어야 해요.

| 이름 | 값 |
|---|---|
| `IG_TOKEN` | 인스타 토큰 |
| `THREADS_TOKEN` | 스레드 토큰 (2026-12-15 넣음) |

다 넣었으면 메모장에 복사해 둔 토큰은 지워 주세요.

## 5. 토큰 자동 연장용 (한 번만)
토큰은 60일이 지나면 끊겨요. 매주 월요일에 자동으로 연장하려면 GitHub 토큰이 하나 더 필요해요.
1. GitHub → 오른쪽 위 프로필 → Settings → Developer settings → **Fine-grained tokens → Generate new token**
2. Repository access: `soo-life-content` 만 선택
3. Permissions → Repository permissions → **Secrets: Read and write**
4. 만든 토큰을 4번과 같은 곳에 `GH_PAT` 이름으로 저장
   (이 토큰도 만료일이 있어요. 1년으로 해 두시면 편해요.)

## 6. 끝나면
Claude 에게 "메타 연결 끝났어"라고만 말해 주세요.
실제로 올리지 않는 시험 실행부터 해서 확인하고, 그다음 첫 글(12/16 인스타)이 제대로 올라가는지 봐 드릴게요.

---

### 진행 기록
- 2026-12-15: 메타 앱 `soolife-publisher`(ID 1171888325751239) 만듦. 스레드 테스터 soo_life_ 수락, THREADS_TOKEN 저장.
  - 내장 브라우저는 메타가 새 기기로 보고 로그인을 막아서 크롬에서 진행함.
  - 스레드 테스터 초대가 '삭제' 버튼만 보이면 수락이 안 된 것. 테스터를 뺐다 다시 초대하면 '수락' 버튼이 생김.
- 인스타: 연결 실패. 페이스북 계정에 광고 정책 제한이 걸려 있어 비즈니스 포트폴리오 생성과 페이지-인스타 연결이 막힘.
  - 12월 인스타는 16·18·23일만 PC 예약 작업이 크롬으로 직접 올리고, 21·28·30일은 건너뜀.
  - 1월부터는 스레드가 GitHub로 옮겨 와서 Metricool 무료 20개를 인스타에만 씀.

### 참고
- 예약 시각보다 12시간 넘게 늦어지면 그 글은 올리지 않고 건너뛰어요 (엉뚱한 날 올라가지 않게).
- 결과는 `queue/날짜_채널.json` 의 `status` 에 적혀요: `pending`(대기) / `published`(게시됨) / `error`(실패) / `skipped`(건너뜀).
- 직접 올린 글이 있으면 그 파일의 `status` 를 `skipped` 로 바꾸면 중복으로 안 올라가요.
