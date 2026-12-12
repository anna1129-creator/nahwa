<p align="center">
  <a href="https://nahwa.pythonanywhere.com/portfolio"><img src=".github/readme/hero.jpg" alt="나화: 나만의 화장대 비서. 홈 · 나화몬 · 관리자 화면"></a>
</p>

<p align="center">
  <a href="https://nahwa.pythonanywhere.com/portfolio"><img src=".github/readme/btn_portfolio.png" width="330" alt="포트폴리오 보기: 기술 · 구조 · 트러블슈팅 · 시연 영상"></a>
  <a href="https://nahwa.pythonanywhere.com/demo"><img src=".github/readme/btn_trial.png" width="330" alt="나화 체험판 들어가기: 로그인 없이 견본 화장대로 시작"></a>
</p>

<p align="center"><sub><b>포트폴리오</b>에는 기술 스택 · 구조 · ERD · API · 트러블슈팅과 <b>시연 영상(1분 40초)</b>이 있습니다. <b>체험판</b>은 로그인 없이 견본 화장대로 바로 시작합니다.</sub></p>

## 나화 (nahwa)

나화는 **나만의 화장대**입니다.
화장품에는 유통기한과 별도로 **사용기한**이 있습니다. 제품에는 "개봉 후 12개월(12M)" 같은 사용기간(PAO)이 적혀 있고, 개봉한 뒤에는 이 기간 안에 사용해야 안전합니다.
나화는 **개봉일을 입력하면 화장품의 사용 가능 기간을 알려 주고**, **기간이 끝나기 전에 알림**을 보냅니다. 사진 한 장으로 제품과 사용기간을 인식해 등록할 수도 있습니다.
AI 비서 **나화몬**에게 "토너 다 썼어"처럼 자연어로 말하면 바로 확인 창을 띄우고, 사용자가 **[확인]을 누른 뒤에** 화장대를 정리합니다.

- **Google Play 정식 출시** (2026.12) · https://play.google.com/store/apps/details?id=com.nawha.nahwa
- **웹 체험판** · https://nahwa.pythonanywhere.com/demo (로그인 없이 견본 화장대로 시작)
- **1인 개발 · 2026.09 ~ 운영 중** · 기획, 프런트엔드, 백엔드, AI, 배포, Google Play 운영을 맡았습니다. AI 코딩 도구(Claude Code)를 함께 사용했고, 결과는 **측정 · 재현 테스트 · 의사결정 기록**으로 검증했습니다.

## 시연 영상

실제 사용 과정을 보여 주는 1분 40초 영상입니다.
[포트폴리오의 시연 · 배포](https://nahwa.pythonanywhere.com/portfolio)에서 소리와 함께 볼 수 있습니다.

## 한눈에

| 항목 | 수치 |
|---|---|
| 배포 | **Google Play 정식 출시** (2026.12, Android · TWA) · 웹 · 아이폰(홈 화면 추가) |
| 자동 테스트 | **383개** (백엔드 pytest 361 · 프런트엔드 Vitest 22) + TypeScript 타입 검사 |
| 나화몬 채점표 | **47/49 (96%)** · 공격 문장 **9/9** 방어 ([결과 파일](ai/agent/evals/results/)) |
| 나화몬 도구 | **10개** (조회 6 · 변경 3 · 화면 이동 1), Gemini Function Calling |
| 커밋 | **250여 개** (2026.09 ~). 커밋 제목에 무엇이 문제였는지를 함께 기록했습니다 |
| DB | SQLite 테이블 24개, 마이그레이션 9단계 (`PRAGMA user_version`) |
| 운영 비용 | **0원** (PythonAnywhere 무료 계정 · Gemini 무료 등급 안에서 운영) |

## 핵심 흐름

```
사진 찍기 ─→ AI가 브랜드 · 제품명 · 사용기간 인식 ─→ 확인 후 개봉일 입력
                                     │ 인식하지 못하면 종류별 예상 사용기간 제안
                                     ▼
            화장대(남은 기간 순) ─→ 기한이 다가오면 저녁 8시 알림 (하루 1개)
                                     │
             나화몬에게 요청 ─→ 등록 · 삭제 · 수정 확인 창 ─→ [확인] 시 실행, 10분 안에 되돌리기
                                     ▼
                       삭제 시 이유 기록 (다 씀 · 기한 지남 · 안 맞음 …)
```

## 기능

| 기능 | 내용 | 경로 |
|---|---|---|
| 사진으로 등록 | Gemini 가 제품 사진에서 브랜드 · 제품명 · 개봉 후 사용기간을 인식해 입력 칸을 채움. Gemini 가 혼잡하면 기기 내 문자 인식(Tesseract.js)으로 전환 | `/photo` |
| 직접 입력 | 사용기간을 모르면 종류를 골라 종류별 예상값을 입력 | `/add` |
| 내 화장대 | 남은 기간이 짧은 순으로 정렬하고, 시드는 꽃 그림으로 상태를 표시 | `/list` |
| 나화몬에게 말하기 | AI 에이전트가 화장대를 조회하고, 등록 · 삭제 · 수정 확인 창과 관련 화면 바로가기를 제공 | `/chat` |
| 전성분 · 성분 분류 | 뒷면 사진으로 전성분을 인식하고 성분별 역할(13가지)을 표시. "맞지 않아 삭제한 제품"에 자주 포함된 성분을 분석 | 화장품 상세 |
| 알림 | 웹 푸시. 매일 저녁 8시에 가장 급한 제품 1개만 알림 | `/alarm` |
| 삭제 기록 | 삭제 이유와 사용 일수를 기록해 나중에 돌아볼 수 있음 | `/delete/<id>` |
| 재방문 콘텐츠 | 다 쓴 화장품으로 꽃을 키우는 정원 · 마을, 포춘쿠키 · 짧은 이야기 · 심리테스트 | `/garden` · `/fortune` · `/story` · `/quiz` |
| 체험판 | 로그인 없이 견본 화장품으로 사용해 보기. 7일 뒤 자동 삭제 | `/demo` |
| 개인정보 | 개인정보처리방침, 계정과 모든 기록 삭제, AI 답변 신고 | `/privacy` · `/account/delete` |
| 관리자 통계 | 방문 · 사진 인식 성공률 · 나화몬 실패 대화 · 평균 토큰 | `/admin` |

## 시스템 구조

앱(TWA)과 브라우저가 같은 React 화면을 공유하고, 서버는 `/api` 로 JSON 만 주고받습니다. AI 를 호출하는 곳마다 혼잡할 때를 대비한 대체 경로를 두었습니다.

```mermaid
flowchart LR
  A["Android 앱<br>TWA · Google Play"] --> W["React 화면<br>Vite · PWA"]
  B["브라우저 · 아이폰"] --> W
  W -->|"/api · JSON<br>서명된 쿠키"| S["FastAPI · ASGI<br>PythonAnywhere"]
  S --> D[("SQLite<br>테이블 24개 · 스키마 버전 9")]
  S -->|"사진 인식 · 도구 호출"| G["Gemini API<br>경량 모델 우선<br>20초 초과 시 다음 모델"]
  S -.->|"응답 후 성분 분류<br>BackgroundTasks"| G
  S --> U["사용량 기록 워커<br>모아서 한 번에 commit"]
  U --> D
  S -->|"VAPID"| P["Web Push"]
  C["예약 작업<br>매일 20시"] -->|"/cron/send"| S
  W -.->|"Gemini 혼잡 시"| O["Tesseract.js<br>기기 내 문자 인식"]
```

## 기술 스택과 선택 이유

| 영역 | 사용 기술 | 선택 이유 |
|---|---|---|
| 프런트엔드 | React 19 · TypeScript · Vite · React Router | 모바일 기준으로 설계했습니다. 처음 한 번 불러온 뒤에는 JSON 데이터만 주고받아, 화면 전환 시 새로고침이 없고 AI 응답을 기다리는 동안에도 화면을 계속 사용할 수 있습니다 |
| 백엔드 | Python 3.13 · FastAPI (ASGI) | 처음에는 Flask 를 사용했지만, AI 응답을 기다리는 동안 다른 사용자의 요청이 막히지 않도록 비동기를 지원하는 FastAPI 로 전환했습니다 |
| 데이터 | SQLite · 버전 관리 마이그레이션 · 커버링 인덱스 · N:M 정규화 | 무료 서버 한 대에서 비용 0원으로 운영합니다. 쓰기 경합은 기록 전용 워커가 모아서 한 번에 commit 합니다 |
| 로그인 | Google OAuth (Authlib) · 서명된 쿠키 (itsdangerous) | `openid` 범위만 받고 **이메일은 저장하지 않습니다**. 사용자 구분은 `sub` 하나로 합니다 |
| AI | Gemini API · Function calling · Structured output (enum) | 무료 등급으로 운영하기 위해 모델별 한도와 응답 시간을 측정해 호출 순서를 정했습니다 |
| 알림 | Web Push (VAPID, `pywebpush`) · 서비스 워커 · cron-job.org | 브라우저와 TWA 앱이 같은 구독 방식으로 알림을 받습니다 |
| 앱 | TWA (Trusted Web Activity) · Google Play | 웹앱 하나로 안드로이드 앱까지 제공합니다. 화면은 서버 배포만으로 바로 갱신됩니다 |
| 테스트 | pytest · Vitest · `tsc --noEmit` | 테스트와 함께 개발했습니다. 수정 전에 기존 코드에서 실패하는 테스트를 먼저 작성해, 같은 실수가 반복되지 않게 했습니다 |

## 나화몬: Function Calling 기반 AI 에이전트

<img src=".github/readme/agent.jpg" alt="나화몬 확인 창과 되돌리기 화면">

나화몬은 Gemini 의 Function Calling 으로 화장대 도구 10개 중 필요한 것을 골라 호출합니다. 도구 실행 결과를 다시 모델에 전달하는 루프([`ai/agent/loop.py`](ai/agent/loop.py))에 확인 창 · 횟수 제한 · 실행 기록 같은 서비스 규칙을 함께 넣었습니다.

**LangChain 같은 에이전트 프레임워크 대신 SDK 를 쓴 이유** 모델이 Gemini 하나, 도구가 10개라 SDK 의 Function Calling 으로 충분했습니다. 대신 변경 도구는 확인 창만 만들기, 하루 대화 횟수 제한, 20초를 넘기면 다음 모델로 전환, 대화마다 도구 · 시간 · 토큰 기록 같은 서비스 규칙을 루프 안에서 직접 다뤄야 했고, 무료 등급이라 호출 횟수를 정확히 세야 했습니다. 여러 모델을 섞거나 문서 검색(RAG), 여러 단계로 나뉜 에이전트가 필요하면 LangChain · LangGraph 를 쓰는 것이 맞다고 봅니다.

```python
for rounds in range(1, MAX_ROUNDS + 1):          # 최대 5회
    response = await ask(contents)               # 모델에 질문 (비동기)
    calls = response.function_calls or []
    if not calls:                                # 텍스트로 답하면 종료
        ...
        return Turn(reply=text, cards=cards)
    contents.append(response.candidates[0].content)
    parts = [function_response(call, await call_tool(...)) for call in calls]
    contents.append(Content(role="user", parts=parts))   # 도구 실행 결과를 붙여 다시 질문
return Turn(reply=TOO_LONG, stopped=True)
```

**AI 의 작업은 사용자가 확인한 뒤에만 실행되도록 설계했습니다.**

- 등록 · 삭제 · 수정 도구는 바로 저장하지 않고 **확인 창**만 띄웁니다. 확인 창은 서명된 토큰(유효 30분)으로 전달하고, 사용자가 실행한 뒤에도 10분 안에 되돌릴 수 있습니다.
- 같은 확인 창은 서버 DB 에 **먼저 기록된 요청만** 실행합니다(`INSERT OR IGNORE`). [확인]을 빠르게 두 번 눌러도 한 번만 반영됩니다.
- 일일 대화 횟수(40회, 체험 계정 5회)는 `ON CONFLICT DO UPDATE … WHERE count < ?` 한 문장으로 세므로, 동시에 요청해도 한도를 넘지 않습니다.
- 모델이 확인 창 없이 "아래 확인 창에서 확인을 눌러 주세요"라고만 답하면 한 번 다시 요청하고, 그래도 없으면 정해 둔 안내 문구로 바꿉니다. 답변과 화면이 어긋나지 않게 하기 위해서입니다.
- 조건 검색 도구는 모델이 고른 조건을 SQL 로 변환하되, 값은 모두 `?` 파라미터로 넘깁니다.

### 관리자 화면

<img src=".github/readme/admin.jpg" alt="관리자 화면: 방문 · 사진 성공률 · 토큰 · 나화몬 실행 기록">

**운영 지표를 확인합니다.** 대화마다 반복 횟수 · 호출한 도구 · 소요 시간 · 토큰을 기록하고(`agent_runs`), 관리자 화면에서 실패한 대화와 답변 신고를 확인합니다. 신고된 대화가 아니면 사용자가 입력한 글은 저장하지 않습니다.
프롬프트나 도구를 수정한 뒤에는 **채점표 49문제 + 공격 문장 9개**를 실제 모델로 실행해 정답률을 다시 측정합니다([`ai/agent/evals/`](ai/agent/evals/)).

## 트러블슈팅: 수정 전에 먼저 측정

수정할 때마다 같은 순서를 지켰습니다. **문제를 측정하고 → 기존 코드에서 실패하는 테스트를 먼저 작성하고 → 수정한 뒤 다시 측정했습니다.** 측정값에는 측정 조건을 함께 적었습니다.

| 문제 | 전 → 후 |
|---|---|
| AI 응답을 기다리는 동안 다른 사용자의 화면까지 멈춤 | 목록 응답 **2.82초 → 0.11초** |
| 비동기로 바꾸자 기록 쓰기가 밀림 | 쓰기 한 번의 최대 시간 **4.6초 → 0.12초** (로컬, 동시 200명) |
| 무료 AI 응답 한 번에 3분 가까이 걸림 | 모델 1회 호출 **30~160초 → 약 1초**, 비용 0원 유지 |
| 인덱스를 추가했더니 두 배 느려짐 | 이번 달 토큰 합계 **23.5ms → 1.76ms** (커버링 인덱스) |
| [확인]을 두 번 누르면 두 번 등록 | 재현 테스트 **5개 실패 → 통과** |
| 채점표를 전부 실행했더니 오답 4개는 채점표 오류 | 정답률 **9/13 → 47/49** |
| 공용 성분 분류를 한 사용자가 정할 수 있음 | Gemini 호출 **5회 → 1회**, 단독 확정 불가 |
| 제품 사진의 "6M"을 12개월로 인식 | 같은 사진 정답 **2/8 → 10/10** |
| Google Play 출시 심사에서 "업데이트 없음"으로 반려 | 앱 버전 관리 · 1.2.0 재신청 → **2026.12 정식 출시** |
| 운영 DB 를 0 → 9단계로 한 번에 마이그레이션해야 함 | 복사본 리허설 **32ms**, GET 234회 모두 정상 |

<details>
<summary><b>AI 응답을 기다리는 동안 다른 사용자의 화면까지 멈췄습니다</b> · 목록 2.82초 → 0.11초</summary>

- **문제** 나화몬이 Gemini 응답을 기다리는 동안 서버가 점유되어, 다른 사용자의 목록 요청까지 대기했습니다.
- **원인** Gemini 호출과 SQLite 작업이 이벤트 루프에서 동기 방식으로 실행됐습니다.
- **해결** `client.aio` 로 Gemini 를 비동기 호출하고, 사진 축소와 DB 작업은 `asyncio.to_thread` 로 분리했습니다.
- **결과** 채팅 60건이 몰린 뒤 0.5초에 요청한 목록 2.82초 → 0.11초, 가장 늦게 끝난 채팅 6.6초 → 4.3초.
- **조건** 로컬 환경, 가짜 Gemini(3초 대기). 200건으로 늘려도 목록 0.18초.

</details>

<details>
<summary><b>비동기로 바꾸자 이번에는 기록 쓰기가 밀렸습니다</b> · 4.6초 → 0.12초</summary>

- **문제** 로컬에서 200명이 동시에 대화하는 상황을 만들자, 쓰기 한 번에 길게는 4.6초가 걸렸습니다.
- **원인** SQLite 는 한 번에 하나의 쓰기만 허용합니다. 요청마다 따로 commit 하면서 서로 차례를 기다렸습니다.
- **해결** 기록 전용 워커 하나가 그사이 쌓인 기록을 commit 한 번으로 저장합니다([`ai/usage_writer.py`](ai/usage_writer.py)). aiosqlite 는 도구 코드를 모두 바꿔야 해서 선택하지 않았습니다.
- **결과** 쓰기 한 번의 최대 시간 4.6초 → 0.12초 (400번을 commit 120번으로, 쓰기 시간 합계 70.5초 → 2.9초), 가장 늦게 끝난 채팅 12.33초 → 6.8~7.4초.
- **조건** 로컬 환경, 가짜 Gemini(1.5초씩 두 번). 동시 60명일 때 가장 늦은 채팅 5.85 → 3.55초.

</details>

<details>
<summary><b>무료 AI 응답 한 번에 3분 가까이 걸렸습니다</b> · 30~160초 → 약 1초</summary>

- **문제** 나화몬 응답이 자주 끊기고, 한 번 답하는 데 30초에서 160초까지 걸렸습니다.
- **원인** 사용하던 모델의 무료 한도가 하루 20회(429)였고, 혼잡할 때는 구글 서버에서 오래 대기했습니다. 이름이 다른 모델 중에도 같은 한도를 공유하는 모델이 있었습니다.
- **해결** 유료로 전환하지 않고, 모델마다 한도와 응답 시간을 실제 호출로 측정해 경량 모델을 먼저 쓰고 20초를 넘기면 다음 모델로 넘기게 했습니다. 성공한 모델은 다음 호출에서 가장 먼저 시도합니다. 사진은 기기 내 문자 인식(Tesseract.js)을 예비로 두었습니다.
- **조건** 2026.11.13 실제 호출로 측정한 값.

</details>

<details>
<summary><b>인덱스를 추가했더니 오히려 두 배 느려졌습니다</b> · 23.5ms → 45.3ms → 1.76ms</summary>

- **문제** 인덱스가 하나도 없어 내 화장대 · 실행 기록 · 이번 달 토큰을 조회할 때마다 테이블 전체를 스캔했습니다. 날짜는 `LIKE` 로 찾고 있어 인덱스를 추가해도 활용되지 않았습니다.
- **원인** 이번 달 기록은 전체의 약 1/11이라, 인덱스로 위치를 찾은 뒤 테이블을 다시 읽는 방식이 전체 스캔보다 느렸습니다.
- **해결** 날짜 조건은 `>= '2026-11' AND < '2026-11~'` 범위로 바꾸고, 합계에 필요한 컬럼까지 인덱스에 포함해 테이블을 읽지 않게(커버링 인덱스) 했습니다. `EXPLAIN QUERY PLAN` 으로 확인하는 테스트도 추가했습니다.
- **결과** 이번 달 토큰 합계 23.5ms → (일반 인덱스) 45.3ms → (커버링 인덱스) 1.76ms, 내 화장대 조회 7.00ms → 0.14ms.
- **조건** 가짜 데이터(사용자 2,000명 × 화장품 20개, 기록 10만 행), 300회 평균.

</details>

<details>
<summary><b>확인 버튼을 빠르게 두 번 누르면 두 번 등록됐습니다</b> · 재현 테스트 5개 실패 → 통과</summary>

- **문제** "이미 처리한 확인 창"과 일일 대화 횟수를 쿠키에 저장했습니다. 두 요청이 같은 이전 쿠키를 가지고 오면 둘 다 실행됐고, 다시 로그인하면 횟수가 0으로 초기화됐습니다.
- **원인** 쿠키는 응답이 돌아온 뒤에야 갱신됩니다. 서버가 신뢰할 수 있는 기록이 아니었습니다.
- **해결** 확인 창은 `INSERT OR IGNORE` 로 먼저 기록된 요청만 실행하고([`ai/agent/claims.py`](ai/agent/claims.py)), 횟수는 `ON CONFLICT DO UPDATE … WHERE count < ?` 한 문장으로 셉니다([`ai/agent/quota.py`](ai/agent/quota.py)). 탈퇴 시 삭제할 테이블도 직접 나열하지 않고 자동으로 찾게 바꾸면서, 새로 만든 테이블이 목록에서 빠져 있던 문제까지 발견했습니다.
- **결과** 확인 창 2 · 횟수 2 · 탈퇴 1, 기존 코드에서 실패하는 재현 테스트 5개 → 모두 통과. 테스트 252 → 282개.

</details>

<details>
<summary><b>채점표를 처음 전부 실행했더니, 오답 4개는 채점표의 오류였습니다</b> · 9/13 → 47/49</summary>

- **문제** 나화몬 채점표 49문제를 만들어 두고 실제 모델로는 5문제만 실행해, 전체 정답률을 알지 못했습니다. 처음 전체를 실행했을 때는 17번째에서 멈췄습니다.
- **원인** 멈춘 원인은 하루 한도가 아니라 분당 한도였습니다. "오답" 4개는 나화몬이 조건 검색 도구를 올바르게 쓴 경우였는데, 해당 문제들은 그 도구를 추가하기 전에 만들어져 목록 조회만 정답으로 처리하고 있었습니다.
- **해결** 두 도구를 모두 정답으로 인정하고, 이전 결과 파일은 지우지 않았습니다. 혼잡하면 30초 쉬고 한 번 더 실행합니다. 남은 실패 2개는 응답을 다시 읽어, 이름에 브랜드가 섞여 있으면 검색하지 못하던 도구 버그를 찾아 재현 테스트를 먼저 작성하고 수정했습니다.
- **조건** gemini-3.5-flash-lite, 문제마다 새 화장대, 평균 2.5초. "전"은 이전 기준으로 채점한 13문제. 남은 실패: 이유를 되묻는 답변과 이유를 임의로 채운 확인 창이 함께 나옴.

</details>

<details>
<summary><b>모든 사용자가 공유하는 성분 분류를 한 사용자가 정할 수 있었습니다</b> · 호출 5회 → 1회</summary>

- **문제** 성분의 역할(보습 · 진정 · 향 …)은 공용 테이블에 저장해 다시 묻지 않게 했습니다. 그런데 Gemini 가 이름을 조금 바꿔 답한 성분은 화면을 열 때마다 다시 질의했고, 처음 들어온 답이 그대로 확정됐습니다.
- **원인** "한 번 받은 답 = 공용 값"이라 누가 넣은 값인지 구분하지 않았습니다. 성분 이름은 사용자가 입력하는 글이라, 이름에 지시문을 섞으면 흔한 성분이 모든 사용자에게 틀린 값으로 남을 수 있었습니다.
- **해결** 모델 응답은 13가지 enum 으로 제한하고, 응답을 받은 뒤에도 요청한 성분명과 정해 둔 역할만 남깁니다. 한 사용자의 결과는 **추정값**으로만 두고 본인에게만 보여 줍니다. 다른 사용자의 결과와 일치해야 공용 값이 되고, 결과가 없거나 엇갈리면 7일 뒤에 다시 질의합니다. 체험 계정은 질의하지 않게 해서 계정 두 개로 혼자 확정하는 경로도 막았습니다([`ai/ingredient_roles.py`](ai/ingredient_roles.py)).
- **조건** 재현 테스트로 측정한 값. 분류는 전체 사용자 합산 하루 20회까지라, 반복 질의가 이 한도를 모두 소진할 수 있었습니다.

</details>

<details>
<summary><b>제품 사진의 "6M"을 12개월로 인식했습니다</b> · 2/8 → 10/10</summary>

- **문제** 개봉 후 6개월(6M) 제품을 사진으로 등록하면 사용기간이 12개월로 저장되는 일이 잦았습니다.
- **원인** 사진 방향과 축소 방식을 하나씩 바꿔 봤지만 원인이 아니었습니다. 사진을 1024px 로 줄여 보내면서 "6M" 글자가 약 8픽셀밖에 되지 않았습니다.
- **해결** 화면(`BOX_SIDE`)과 서버(`shrink()`) 모두 제품 사진을 1600px 까지 보내도록 바꿨습니다. 서버가 다시 축소하지 않는지 확인하는 테스트를 추가했습니다.
- **조건** 같은 제품 사진 · 같은 모델로 반복 인식. 1024px 8회 중 2회 정답 → 1600px 10회 모두 정답.

</details>

<details>
<summary><b>Google Play 출시 심사에서 "앱 업데이트가 없다"는 이유로 반려됐습니다</b> · 재신청 후 2026.12 정식 출시</summary>

- **문제** 2026.10.29 신청, 10.31 반려. 사유는 테스터 참여 부족과, 업데이트로 의견을 반영하지 않았다는 것이었습니다.
- **원인** 화면은 서버 배포로 계속 바뀌었지만 Play 앱 버전은 처음 올린 그대로라, 구글에는 업데이트가 0회로 보였습니다. 브라우저 · 아이폰 사용은 앱 참여로 집계되지 않았습니다.
- **해결** 앱 버전을 따로 관리해 1.1.1 로 올리고, 데이터 보안 양식을 실제 기능에 맞게 수정했습니다. 앱 실행일을 브라우저 방문과 따로 집계하는 테이블을 만들었습니다. 큰 기능을 웹에 배포할 때는 앱 버전도 함께 올리고 출시 노트에 변경 사항을 남깁니다(1.2.0).
- **결과** 테스터 의견을 반영한 1.2.0 으로 다시 신청해 승인을 받았고, 2026년 12월 Google Play 에 정식 출시했습니다.
- **배운 것** 웹 배포만으로는 Play 에서 업데이트로 집계되지 않았습니다. 그 뒤로는 지표마다 앱과 브라우저 중 어디서 집계되는지부터 확인합니다.

</details>

<details>
<summary><b>운영 서버 DB 가 0단계라, 배포 시 스키마를 9단계까지 한 번에 올려야 했습니다</b> · 리허설 32ms, 234회 정상</summary>

- **문제** 운영 서버는 스키마 정리 전 코드라 DB 버전이 0이었습니다. 이번 배포에서는 테스터 데이터가 든 DB 를 9단계까지 한 번에 마이그레이션해야 했습니다.
- **원인** 서버가 DB 에 처음 연결할 때 남은 단계를 적용하는 구조라, 실패하면 실제 사용자가 첫 요청에서 오류를 보게 됩니다. 빈 DB 로 한 테스트만으로는 실제 데이터에서 동작하는지 알 수 없었습니다.
- **해결** 앱이 동작하는 중에도 특정 시점의 온전한 복사본을 만드는 SQLite backup 으로 백업하고, 복사본에 마이그레이션을 미리 실행한 뒤 모든 사용자 계정으로 GET 엔드포인트를 호출했습니다. 데이터 내용은 열어 보지 않고 결과 수치만 확인했으며, AI 호출은 차단했습니다. 확인 후 복사본은 삭제했습니다.
- **결과** 0 → 9단계 마이그레이션 32ms, 사용자 18명 × GET 엔드포인트 13개 = 234회 모두 정상. 무결성 검사 ok, 기존 테이블 20개의 행 수 유지. 실제 배포도 오류 없이 완료했습니다.

</details>

## 설계에서 신경 쓴 것

- **다른 사용자의 데이터 차단**: 모든 쿼리에 `WHERE user_id = ?`를 붙여, URL 의 번호만 바꿔서는 다른 사용자의 화장품을 볼 수 없게 했습니다.
- **로그인 확인은 한 곳에서**: 모든 요청은 `server/guard.py`의 `check` 한 곳을 거칩니다. 로그인이 만료되면 화면 요청은 로그인 화면으로 보내고, `/api/` 요청에는 401을 돌려줍니다.
- **화면에 넣는 글은 이스케이프**: 사용자가 입력한 브랜드 · 제품명은 React 가 텍스트로만 렌더링합니다. 서버는 HTML 을 만들지 않습니다. 만화 그림도 서버가 JSON 조각으로 보내고 React 가 렌더링합니다.
- **AI 결과를 그대로 믿지 않기**: 사용기간은 1~60개월의 정수만 받습니다. `"12M"`, `"12개월"`은 12로 바꾸고, 날짜(`"2027.05"`)처럼 다른 값은 버립니다(`ai/vision.py` 의 `to_month`). 성분 분류도 정해 둔 13가지 외의 답은 받지 않습니다.
- **AI 비용 상한**: 호출마다 토큰을 기록하고(`ai/usage.py`), 한 달 예산을 넘으면 사진 인식을 중단합니다. 사진은 하루 30회, 10MB 를 넘으면 413 을 돌려줍니다.
- **사진과 이메일은 저장하지 않음**: 사진은 인식에만 쓰고 서버에 저장하지 않습니다. 로그인은 `openid` 범위만 받습니다.
- **전환 중에도 로그인 유지**: Flask 에서 FastAPI 로 옮길 때 로그인 쿠키 형식을 그대로 유지해(`server/session.py`), 기존 사용자가 다시 로그인하지 않아도 되게 했습니다.
- **탈퇴하면 전부 삭제**: `user_id` 컬럼이 있는 모든 테이블을 찾아 삭제합니다. 테이블을 새로 만들어도 빠지지 않습니다.

## 폴더 구조

기능마다 폴더와 파일을 나눴습니다. 서버는 HTML 없이 JSON 만 제공하고, 화면은 `frontend/` 에서 따로 만듭니다.

```
server/           FastAPI 서버. 요청은 로그인 쿠키 → 로그인 검사 → 라우트 순서로 처리
  main.py           앱 구성 (로컬 실행: python -m uvicorn server.main:app)
  session.py        로그인 쿠키 (Flask 때와 같은 형식)
  guard.py          로그인 검사. 모든 요청이 거치는 한 곳
  routes/           API 라우트. 기능마다 한 파일
                    login · account · cosmetics · photo · ingredients · chat · alarm · push · admin
                    privacy · home · garden · village · room · fortune · story · quiz
ai/               AI
  vision.py         제품 사진 인식 (Gemini, 1600px 까지)
  ingredient_reader.py · ingredient_roles.py   전성분 사진 인식 · 성분 역할 분류 (13가지 enum)
  gemini_json.py    Gemini JSON 요청 공통 모듈 (모델 전환)
  usage.py · usage_writer.py   토큰 기록 · 모아서 한 번에 쓰는 기록 워커
  tools.py          나화몬 도구의 화장대 조회 · 변경
  agent/            나화몬: loop(도구 호출 루프) · gemini(모델 전환) · spec(도구 10개 명세) · prompt
                    actions(확인 창) · queries(조건 검색) · claims(확인 창 중복 방지) · quota(일일 횟수)
                    runs(실행 기록) · reports(답변 신고) · evals/(채점표와 결과)
cosmetics/        화장품: cosmetic.py(날짜 계산) · category.py(종류와 예상 사용기간) · ingredients.py(전성분)
                  date_utils.py · report.py(삭제 기록) · demo.py(체험판 견본)
db/               저장: schema.py(테이블 스키마와 마이그레이션) · storage.py(조회 · 저장) · stats.py(관리자 통계)
notify/           알림: push.py(웹 푸시 발송) · message.py(남은 기간별 문구)
game/ · content/  나화 마을 · 정원 게임, 포춘쿠키 · 심리테스트 · 만화

frontend/         React 프런트엔드 소스 (TypeScript)
  src/api/          API 호출. endpoints/(엔드포인트별 함수) · types/(요청 · 응답 타입)
  src/pages/        경로별 화면. 데이터를 받아 컴포넌트를 배치
  src/features/     기능별 컴포넌트와 CSS (cosmetics · chat · garden · village · story · quiz …)
  src/components/   공통 컴포넌트 (헤더, 하단 탭, 메뉴, 나화몬, 오류 화면)
  src/lib/          사진 축소 · 기기 내 문자 인식 · 날짜 표시 등
  src/styles/       색상 토큰(tokens.css) · 유리 효과(glass.css) · 배경(backdrop.css)

static/app/       frontend 빌드 결과. 서버가 그대로 제공 (저장소에 포함)
static/           서비스 워커 · 앱 연결(assetlinks.json) · 이미지 · 소리 · 앱 아이콘 · manifest
static/portfolio/ 개발자 포트폴리오 페이지. 같은 서버가 /portfolio 로 제공
tests/            pytest. 위 폴더와 같은 구조
```

`data/`(DB)와 `.env`(키)는 저장소에 올리지 않습니다.

## 로컬에서 실행하기

```bash
python -m venv venv
venv\Scripts\activate            # macOS · Linux: source venv/bin/activate
pip install -r requirements.txt
notepad .env                     # GEMINI_API_KEY · GOOGLE_CLIENT_ID · GOOGLE_CLIENT_SECRET · FLASK_SECRET_KEY 를 한 줄씩
mkdir data
python -m db.setup
python -m uvicorn server.main:app --reload --port 5000
```

같은 와이파이의 폰에서 보려면 `--host 0.0.0.0`을 붙이고 `http://<PC 주소>:5000/demo`로 접속합니다.

### 프런트엔드(React)를 수정할 때

Node.js 가 필요합니다. 처음 한 번 `npm install` 을 하고, 수정할 때는 터미널 두 개를 띄웁니다.

```bash
python -m uvicorn server.main:app --reload --port 5000   # 터미널 1: 서버 (5000)
cd frontend
npm install                      # 처음 한 번
npm run dev                      # 터미널 2: 수정 사항이 바로 반영되는 개발 서버 (5173). API 요청은 5000 으로 전달
```

수정을 마치면 `npm run build` 로 `static/app/` 을 새로 만들어 함께 올립니다. 서버(PythonAnywhere)에는 Node.js 가 없어서 빌드 결과를 저장소에 포함합니다.

## 테스트

```bash
python -m pytest                 # 백엔드 (361개)
cd frontend && npm test          # 프런트엔드 (Vitest 22개)
cd frontend && npx tsc --noEmit  # 타입 검사
python -m ai.agent.evals.run --model gemini-3.5-flash-lite   # 나화몬 채점표 (실제 Gemini 를 호출해 무료 한도를 사용)
```

## 배포 (PythonAnywhere)

0. 로컬에서 `cd frontend && npm run build` 한 결과(`static/app/`)까지 커밋해 올립니다
1. 서버 콘솔에서 `cd ~/nahwa` → `git pull`
2. `venv/bin/pip install -r requirements.txt` (새 패키지가 있을 때)
3. `venv/bin/python -m db.setup` (새 테이블이나 컬럼이 있을 때 생성. 여러 번 실행해도 안전합니다)
4. `pa website reload --domain nahwa.pythonanywhere.com` (코드를 받기만 해서는 실행 중인 서버에 반영되지 않습니다)

FastAPI 는 ASGI 라서 Web 탭(WSGI)이 아니라 PythonAnywhere 의 ASGI 사이트(베타)로 실행합니다. Web 탭의 웹 앱에서는 스레드가 동작하지 않아서
a2wsgi 로 감싸면 응답 없이 멈춥니다. 처음 한 번만 Web 탭의 웹 앱을 지우고 콘솔에서 사이트를 만듭니다
(`pip3.13 install --user pythonanywhere`, Account 의 API token 이 필요합니다):

```bash
pa website create --domain nahwa.pythonanywhere.com --command '/home/nahwa/nahwa/venv/bin/uvicorn --app-dir /home/nahwa/nahwa --uds ${DOMAIN_SOCKET} server.main:app'
```

ASGI 사이트는 Web 탭에 보이지 않고 정적 파일 매핑도 없어서, `/static` 은 FastAPI 가 직접 제공합니다.
로그는 `/var/log/nahwa.pythonanywhere.com.error.log` 에 남습니다.

---

<p align="center"><sub>Google Play 개발자 <b>nawha</b> · 나화(nahwa)</sub></p>
