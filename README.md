<p align="center">
  <a href="https://nahwa.pythonanywhere.com/portfolio"><img src=".github/readme/hero.jpg" alt="나화: 나만의 화장대 비서. 홈 · 나화몬 · 관리자 화면"></a>
</p>

<p align="center">
  <a href="https://nahwa.pythonanywhere.com/portfolio"><img src=".github/readme/btn_portfolio.png" width="330" alt="포트폴리오 보기: 기술 · 구조 · 트러블슈팅 · 시연 영상"></a>
  <a href="https://nahwa.pythonanywhere.com/demo"><img src=".github/readme/btn_trial.png" width="330" alt="나화 체험판 들어가기: 로그인 없이 견본 화장대로 시작"></a>
</p>

<p align="center"><sub><b>포트폴리오</b>에 기술 스택 · 구조 · ERD · API · 트러블슈팅과 <b>시연 영상(1분 10초)</b>이 있어요. <b>체험판</b>은 로그인 없이 견본 화장대로 바로 시작해요.</sub></p>

## 나화 (nahwa)

화장품에는 유통기한과 다른 **사용기한**이 존재해요. 
화장품을 살펴보면 "개봉 후 12개월(12M)" 같은 사용기간(PAO)이 적혀 있고, 개봉 후에는 해당 기한에 맞춰 사용해야 안전합니다.
나화는 **사진 한 장으로 제품과 사용기간을 읽어** 화장대에 넣어 두고, **사용기한이 끝나기 전에 알림**을 보내줍니다.
나화는 AI 비서 서비스를 제공하는데요, **나화몬**에게 "토너 다 썼어"라고 자언어로 말하면 사용자에게 바로 확인할 수 있는 창을 띄운 후
**확인 창에서 [확인]을 누르면** ai가 화장대를 관리해줍니다.

- **1인 개발** · 2026.09 ~ 운영 중 · 기획, 화면, 서버, AI, 배포, Google Play 운영까지 혼자 진행했습니다.
- AI 코딩 에이전트(Claude Code)를 활용하여 작업하였고, **측정 · 재현 테스트 · 결정 기록**으로 검증했습니다.
- 체험판 https://nahwa.pythonanywhere.com/demo (로그인 없이 견본 화장대로 시작) · 안드로이드는 Google Play 비공개 테스트 중이에요(같은 웹앱을 TWA 로 감쌌어요).

## 시연 영상

실제 사용을 직접 보여주는 1분 10초 영상입니다. 
[포트폴리오의 시연 · 배포](https://nahwa.pythonanywhere.com/portfolio)에서 소리와 함께 볼 수 있어요.

## 한눈에

| 항목 | 숫자 |
|---|---|
| 자동 테스트 | **373개** (서버 pytest 351 · 화면 Vitest 22) + TypeScript 타입 검사 |
| 나화몬 채점표 | **47/49 (96%)** · 공격 문장 **9/9** 막음 ([결과 파일](ai/agent/evals/results/)) |
| 나화몬 도구 | **10개** (읽기 6 · 쓰기 3 · 화면 열기 1), 프레임워크 없이 직접 짠 루프 |
| 커밋 | **233개** (2026.09.12 ~). 제목에 "무엇이 문제였는지"를 적어오며 기록했습니다. |
| DB | SQLite 표 24개, 마이그레이션 9단계 (`PRAGMA user_version`) |
| 운영 비용 | **0원** (PythonAnywhere 무료 계정 · Gemini 무료 등급) |

## 핵심 흐름

```
사진 찍기 ─→ AI가 브랜드 · 제품명 · 사용기간을 읽음 ─→ 맞는지 확인하고 개봉일 입력
                                     │ 못 읽으면 종류별 예상 사용기간을 제안
                                     ▼
            화장대(남은 날 순) ─→ 기한이 다가오면 저녁 8시에 알림 (하루 한 개)
                                     │
             나화몬에게 말하기 ─→ 등록 · 빼기 · 고치기 확인 창 ─→ 누르면 실행, 10분 안에 되돌리기
                                     ▼
                       버릴 때 이유를 남김 (다 씀 · 기한 지남 · 안 맞음 …)
```

## 기능

| 기능 | 내용 | 주소 |
|---|---|---|
| 사진으로 등록 | Gemini 가 상자 사진에서 브랜드 · 제품명 · 개봉 후 사용기간을 읽어 입력 칸을 채움. Gemini 가 붐비면 폰 안에서 글자 읽기(Tesseract.js)로 넘어감 | `/photo` |
| 직접 입력 | 종류를 고르면 사용기간을 모를 때 종류별 예상값을 넣음 | `/add` |
| 내 화장대 | 남은 날이 적은 순으로, 꽃이 시드는 모양으로 상태를 보여 줌 | `/list` |
| 나화몬에게 말하기 | AI 에이전트가 화장대를 찾고, 등록 · 빼기 · 고치기 확인 창을 띄우고, 맞는 화면 단추를 붙임 | `/chat` |
| 전성분 · 성분 분류 | 뒷면 사진으로 전성분을 읽고, 성분마다 하는 일(13가지)을 보여 줌. "안 맞아서 뺀 제품"에 자주 있던 성분을 찾아 줌 | 화장품 상세 |
| 알림 | 웹 푸시. 매일 저녁 8시에 그날 가장 급한 것 하나만 | `/alarm` |
| 버리기 기록 | 버린 이유와 그때까지 쓴 날을 남겨 나중에 돌아봄 | `/delete/<id>` |
| 나화 마을 · 방 | 꽃을 키우고 꿀로 집 · 가게 · 공방을 짓는 마을 게임, 배경음이 있는 방 | `/garden` · `/room` |
| 포춘쿠키 · 이야기 · 심리테스트 | 매일 들어올 이유를 만드는 가벼운 즐길 거리 | `/fortune` · `/story` · `/quiz` |
| 둘러보기 | 로그인 없이 견본 화장품으로 써 보기. 7일 뒤 자동으로 지워짐 | `/demo` |
| 개인정보 | 처리방침, 계정과 모든 기록 지우기, AI 답변 신고 | `/privacy` · `/account/delete` |
| 관리자 통계 | 방문 · 사진 성공률 · 나화몬 실패한 대화 · 평균 토큰 | `/admin` |

## 시스템 구조

앱(TWA)과 브라우저가 같은 React 화면을 쓰고, 서버는 `/api` 로 JSON 만 주고받아요. AI 를 부르는 자리마다 붐빌 때 넘어갈 길을 열어 두었습니다.

```mermaid
flowchart LR
  A["Android 앱<br>TWA · Google Play"] --> W["React 화면<br>Vite · PWA"]
  B["브라우저 · 아이폰"] --> W
  W -->|"/api · JSON<br>서명한 쿠키"| S["FastAPI · ASGI<br>PythonAnywhere"]
  S --> D[("SQLite<br>표 24개 · 버전 9")]
  S -->|"사진 읽기 · 도구 호출"| G["Gemini API<br>가벼운 모델 먼저<br>20초 넘으면 다음"]
  S -.->|"응답 뒤 성분 분류<br>BackgroundTasks"| G
  S --> U["사용량 기록 일꾼<br>모아서 commit 한 번"]
  U --> D
  S -->|"VAPID"| P["Web Push"]
  C["예약 작업<br>매일 20시"] -->|"/cron/send"| S
  W -.->|"Gemini 가 붐빌 때"| O["Tesseract.js<br>폰 안에서 글자 읽기"]
```

## 기술과 고른 이유

| 영역 | 쓴 것 | 고른 이유 |
|---|---|---|
| 화면 | React 19 · TypeScript · Vite · React Router | 폰에서 사용하는 기준으로 설계했습니다. 비동기를 지원하는 프레임워크를 사용해서 사용시간 단축 및 ai호출에 어려움이 없도록 설계했습니다. |
| 서버 | Python 3.13 · FastAPI (ASGI) | Flask를 사용하다가 Flask의 비동기 방식의 한계를 느꼈습니다. AI 답을 기다리는 동안 다른 사람의 요청을 막지 않으려면 비동기로 전환했습니다 |
| 데이터 | SQLite · 버전 관리 마이그레이션 · 덮는 인덱스 · N:M 정규화 | 무료 서버 한 대에서 비용 0원. 쓰기 경합은 기록 일꾼이 모아서 commit 해요 |
| 로그인 | Google OAuth (Authlib) · 서명한 쿠키 (itsdangerous) | `openid` 범위만 받고 **이메일은 저장하지 않아요**. 사용자 구분은 `sub` 하나 |
| AI | Gemini API · Function calling · Structured output (enum) | 무료 등급으로 돌아가게 모델마다 한도와 시간을 재서 순서를 정했어요 |
| 알림 | Web Push (VAPID, `pywebpush`) · 서비스 워커 · cron-job.org | 브라우저와 TWA 앱이 같은 구독 방식으로 알림을 받아요 |
| 앱 | TWA (Trusted Web Activity) · Google Play | 웹앱 하나로 안드로이드 앱까지. 화면은 서버 배포로 바로 바뀌어요 |
| 테스트 | pytest · Vitest · `tsc --noEmit` | 테스트를 진행하면서 코딩을 진행했습니다. 여러 시행착오를 적기 전 테스트를 통해서 막을 수 있는 기회가 많았습니다. |

## 나화몬: 프레임워크 없이 짠 AI 에이전트

<img src=".github/readme/agent.jpg" alt="나화몬 확인 창과 되돌리기 화면">

나화몬은 Gemini 의 function calling 으로 화장대 도구 10개를 골라 불러요. 루프는 LangChain 같은 프레임워크 없이 직접 짰어요([`ai/agent/loop.py`](ai/agent/loop.py)).

```python
for rounds in range(1, MAX_ROUNDS + 1):          # 최대 5바퀴
    response = await ask(contents)               # 모델에게 묻기 (비동기)
    calls = response.function_calls or []
    if not calls:                                # 글로 답하면 끝
        ...
        return Turn(reply=text, cards=cards)
    contents.append(response.candidates[0].content)
    parts = [function_response(call, await call_tool(...)) for call in calls]
    contents.append(Content(role="user", parts=parts))   # 도구 결과를 붙여 다시 묻기
return Turn(reply=TOO_LONG, stopped=True)
```

**AI의 작업을 사람이 확인한 후 진행하도록 설계했습니다.**

- 등록 · 빼기 · 고치기 도구는 저장하지 않고 **확인 창**만 띄워요. 확인 창은 서명한 표(30분)로 보내고, 사용자가 누른 뒤에도 10분 안에 되돌릴 수 있어요.
- 같은 확인 창은 서버 DB 에 **먼저 적은 요청만** 실행해요(`INSERT OR IGNORE`). 확인을 빠르게 두 번 눌러도 한 번만 들어가요.
- 하루 대화 수(40번, 둘러보기 5번)는 `ON CONFLICT DO UPDATE … WHERE count < ?` 한 문장으로 세서 동시에 보내도 넘지 않아요.
- 모델이 확인 창을 띄우지 않고 "아래 확인 창에서 확인을 눌러 주세요"라고 답하면 한 번 다시 묻고, 그래도 없으면 정해 둔 문구로 바꿔요. 말과 화면이 어긋나지 않게요.
- 조건 찾기 도구는 모델이 고른 조건을 SQL 로 바꾸되 값은 모두 `?` 로 넘겨요.

### 관리자 화면

<img src=".github/readme/admin.jpg" alt="관리자 화면: 방문 · 사진 성공률 · 토큰 · 나화몬 실행 기록">

**운영하며 숫자를 봐요.** 대화마다 바퀴 수 · 부른 도구 · 걸린 시간 · 토큰을 남기고(`agent_runs`), 관리자 화면에서 실패한 대화와 답변 신고를 봅니다. 신고한 대화가 아니면 사용자가 적은 글은 남기지 않아요.
프롬프트나 도구를 바꾼 뒤에는 **채점표 49문제 + 공격 문장 9개**를 진짜 모델로 돌려 정답률을 다시 재요([`ai/agent/evals/`](ai/agent/evals/)).

## 트러블슈팅: 바꾸기 전에 먼저 재기

고칠 때마다 같은 순서를 지켰어요. **문제를 숫자로 재고 → 옛 코드에서 실패하는 테스트를 먼저 만들고 → 고친 뒤 다시 재요.** 숫자 옆에는 잰 조건을 같이 적었어요.

| 문제 | 전 → 후 |
|---|---|
| AI 답을 기다리는 동안 다른 사람 화면까지 멈춤 | 목록 응답 **2.82초 → 0.11초** |
| 비동기로 바꾸자 기록 쓰기가 줄을 섬 | 기록 400번 쓰기 **70.5초 → 2.9초** |
| 무료 AI 가 한 번 답하는 데 3분 가까이 | 모델 한 번 부르기 **30~160초 → 약 1초**, 비용 0원 그대로 |
| 인덱스를 넣었더니 두 배 느려짐 | 이번 달 토큰 합계 **23.5ms → 1.76ms** (덮는 인덱스) |
| [확인]을 두 번 누르면 두 번 등록 | 재현 테스트 **5개 실패 → 통과** |
| 채점표를 다 돌렸더니 틀린 4개는 채점표가 틀림 | 정답률 **9/13 → 47/49** |
| 모두가 쓰는 성분 분류를 한 사람이 정할 수 있음 | Gemini 호출 **5번 → 1번**, 혼자서는 못 정함 |
| 상자 사진의 "6M"을 12개월로 읽음 | 같은 사진 정답 **2/8 → 10/10** |
| Play 프로덕션 심사에서 "업데이트 없음"으로 탈락 | 앱 버전 1.1.1 → 1.2.0, 앱으로 연 날을 따로 셈 |
| 실제 DB 를 0 → 9단계로 한 번에 바꿔야 함 | 복사본 리허설 **32ms**, GET 234번 모두 정상 |

<details>
<summary><b>AI 답을 기다리는 동안 다른 사람 화면까지 멈췄어요</b> · 목록 2.82초 → 0.11초</summary>

- **문제** 나화몬이 Gemini 답을 기다리는 동안 서버가 묶여서, 다른 사람의 목록 요청까지 줄을 섰어요.
- **원인** Gemini 호출과 SQLite 작업이 이벤트 루프 위에서 동기로 돌았어요.
- **해결** `client.aio` 로 Gemini 를 비동기로 부르고, 사진 줄이기 · DB 는 `asyncio.to_thread` 로 뺐어요.
- **숫자** 채팅 60개가 몰린 뒤 0.5초에 부른 목록 2.82초 → 0.11초, 가장 늦게 끝난 채팅 6.6초 → 4.3초.
- **조건** 내 컴퓨터, 가짜 Gemini(3초 대기). 200개로 늘려도 목록 0.18초.

</details>

<details>
<summary><b>비동기로 바꾸자 이번엔 기록 쓰기가 줄을 섰어요</b> · 70.5초 → 2.9초</summary>

- **문제** 동시에 200명이 말하면 사용량 기록 400번을 쓰는 데 70초가 넘게 걸렸어요.
- **원인** SQLite 는 한 번에 한 곳만 써요. 요청마다 따로 commit 하니 서로 차례를 기다렸어요.
- **해결** 기록 일꾼 하나가 그사이 쌓인 기록을 commit 한 번으로 써요([`ai/usage_writer.py`](ai/usage_writer.py)). aiosqlite 는 도구 코드를 다 바꿔야 해서 고르지 않았어요.
- **숫자** 기록 400번 쓰기 70.5초 → 2.9초, 가장 늦게 끝난 채팅 12.33초 → 6.8~7.4초.
- **조건** 위와 같음. 동시 60명일 때 가장 늦은 채팅 5.85 → 3.55초.

</details>

<details>
<summary><b>무료 AI 가 한 번 답하는 데 3분 가까이 걸렸어요</b> · 30~160초 → 약 1초</summary>

- **문제** 나화몬이 자주 끊기고, 답 하나에 30초에서 160초까지 걸렸어요.
- **원인** 쓰던 모델의 무료 한도가 하루 20번(429)이었고, 붐빌 때는 구글 쪽에서 오래 기다렸어요. 이름이 다른 모델 중에도 같은 한도를 나눠 쓰는 것이 있었어요.
- **해결** 유료로 바꾸지 않고, 모델마다 한도와 시간을 실제로 불러 재서 가벼운 모델을 먼저 쓰고 20초를 넘기면 다음 모델로 넘겼어요. 잘 된 모델은 다음엔 맨 앞에 둬요. 사진은 폰 안 글자 읽기(Tesseract.js)를 예비로 두었어요.
- **조건** 2026.11.13 실제 호출로 잰 값.

</details>

<details>
<summary><b>인덱스를 넣었더니 오히려 두 배 느려졌어요</b> · 23.5ms → 45.3ms → 1.76ms</summary>

- **문제** 인덱스가 하나도 없어서 내 화장대 · 실행 기록 · 이번 달 토큰을 읽을 때마다 표 전체를 훑었어요. 날짜는 `LIKE` 로 찾아서 인덱스를 넣어도 못 썼어요.
- **원인** 이번 달 기록은 전체의 1/11쯤이라, 인덱스로 위치를 찾은 뒤 표에 다시 가서 읽는 쪽이 그냥 다 훑는 것보다 느렸어요.
- **해결** 날짜는 `>= '2026-11' AND < '2026-11~'` 범위로 바꾸고, 합계에 필요한 칸까지 인덱스에 넣어 표에 가지 않게(덮는 인덱스) 했어요. `EXPLAIN QUERY PLAN` 으로 확인하는 테스트도 남겼어요.
- **숫자** 이번 달 토큰 합계 23.5ms → (인덱스만) 45.3ms → (덮는 인덱스) 1.76ms, 내 화장대 읽기 7.00ms → 0.14ms.
- **조건** 가짜 데이터(사용자 2,000명 × 화장품 20개, 기록 10만 줄), 300번 평균.

</details>

<details>
<summary><b>확인 단추를 빠르게 두 번 누르면 두 번 등록됐어요</b> · 재현 테스트 5개 실패 → 통과</summary>

- **문제** "이미 처리한 확인 창"과 하루 대화 횟수를 쿠키에 적었어요. 두 요청이 같은 옛 쿠키를 들고 오면 둘 다 실행됐고, 다시 로그인하면 횟수가 0으로 돌아갔어요.
- **원인** 쿠키는 응답이 돌아와야 바뀌어요. 서버가 믿을 수 있는 기록이 아니었어요.
- **해결** 확인 창은 `INSERT OR IGNORE` 로 먼저 적은 요청만 실행하고([`ai/agent/claims.py`](ai/agent/claims.py)), 횟수는 `ON CONFLICT DO UPDATE … WHERE count < ?` 한 문장으로 세요([`ai/agent/quota.py`](ai/agent/quota.py)). 탈퇴할 때 지울 표도 손으로 나열하지 않고 찾게 바꾸다가, 막 만든 표가 목록에 빠져 있던 것까지 찾았어요.
- **숫자** 확인 창 2 · 횟수 2 · 탈퇴 1, 옛 코드에서 실패하는 재현 테스트 5개 → 모두 통과. 테스트 252 → 282개.

</details>

<details>
<summary><b>채점표를 처음 다 돌렸더니, 틀린 4개는 채점표가 틀린 거였어요</b> · 9/13 → 47/49</summary>

- **문제** 나화몬 채점표 49문제를 만들어 두고 진짜 모델로는 5문제만 돌려 봐서 정답률을 몰랐어요. 처음 다 돌렸을 때는 17번째에서 멈췄어요.
- **원인** 멈춘 건 하루 한도가 아니라 분당 한도였어요. "틀림" 4개는 나화몬이 조건 찾기 도구를 맞게 쓴 건데, 그 문제들은 그 도구를 더하기 전에 만들어서 목록 보기만 정답이었어요.
- **해결** 두 도구를 모두 맞게 치고, 예전 결과 파일은 지우지 않았어요. 붐비면 30초 쉬고 한 번 더 해요. 남은 실패 2개는 답 글을 다시 읽어, 이름 칸에 브랜드를 섞어 넣으면 못 찾던 도구 버그를 재현 테스트부터 만들고 고쳤어요.
- **조건** gemini-3.5-flash-lite, 문제마다 새 화장대, 평균 2.5초. "전"은 낡은 기준으로 센 13문제. 남은 실패: 이유를 묻는 글과 이유를 지어낸 확인 창이 같이 나옴.

</details>

<details>
<summary><b>모두가 같이 쓰는 성분 분류를 한 사람이 정할 수 있었어요</b> · 호출 5번 → 1번</summary>

- **문제** 성분이 하는 일(보습 · 진정 · 향 …)은 모든 사람이 같이 쓰는 표에 두고 다시 묻지 않게 했어요. 그런데 Gemini 가 이름을 조금 바꿔 답한 성분은 화면을 열 때마다 다시 물었고, 처음 들어온 답이 그대로 고정됐어요.
- **원인** "한 번 받은 답 = 모두의 값"이라 누가 넣은 값인지 구분하지 않았어요. 성분 이름은 사용자가 적는 글이라, 이름 칸에 지시를 섞으면 흔한 성분이 모두에게 틀린 값으로 남을 수 있었어요.
- **해결** 모델 답은 13가지 enum 으로 묶고, 받은 뒤에도 물어본 이름 · 정해 둔 일만 남겨요. 한 사람의 답은 **짐작**으로만 두고 그 사람에게만 보여요. 다른 사람의 답과 같아야 모두의 값이 되고, 답이 없거나 갈리면 7일 뒤에 다시 물어요. 둘러보기 계정은 묻지 않게 해서 계정 두 개로 혼자 확인하는 길도 막았어요([`ai/ingredient_roles.py`](ai/ingredient_roles.py)).
- **조건** 재현 테스트로 잰 값. 분류는 모든 사람을 합쳐 하루 20번까지라, 다시 묻기가 이 몫을 다 써 버릴 수 있었어요.

</details>

<details>
<summary><b>상자 사진의 "6M"을 12개월로 읽었어요</b> · 2/8 → 10/10</summary>

- **문제** 개봉 후 6개월(6M)인 상자를 사진으로 등록하면 사용기간이 12개월로 들어가는 일이 잦았어요.
- **원인** 사진 방향 · 줄이는 품질을 하나씩 바꿔 봤지만 원인이 아니었어요. 사진을 1024px 로 줄여 보내서 "6M" 글자가 8픽셀쯤밖에 안 됐어요.
- **해결** 화면(`BOX_SIDE`)과 서버(`shrink()`) 모두 상자 사진을 1600px 까지 보내요. 서버가 다시 줄이지 않는지 확인하는 테스트를 남겼어요.
- **조건** 같은 상자 사진 · 같은 모델로 여러 번 읽힘. 1024px 8번 중 2번 정답 → 1600px 10번 모두 정답.

</details>

<details>
<summary><b>Play 프로덕션 심사에서 "앱 업데이트가 없다"며 떨어졌어요</b></summary>

- **문제** 2026.10.29 신청, 10.31 탈락. 사유는 테스터 참여 부족과 업데이트로 의견을 반영하지 않았다는 것이었어요.
- **원인** 화면은 서버 배포로 매번 바뀌었지만 Play 앱 버전은 처음 올린 그대로라, 구글에는 업데이트가 0번으로 보였어요. 브라우저 · 아이폰으로 쓴 것은 앱 참여로 잡히지 않았어요.
- **해결** 앱 버전을 따로 관리해 1.1.1 로 올리고, 데이터 보안 양식을 실제 기능에 맞게 고쳤어요. "앱으로 연 날"을 브라우저 방문과 따로 세는 표를 만들었어요. 큰 기능을 웹에 배포할 때는 앱 버전도 함께 올려 출시 노트에 바뀐 점을 남겨요(1.2.0).
- **배운 것** 만드는 일과 출시해 운영하는 일은 다른 일이었어요. 숫자가 어디서 세어지는지(앱 / 브라우저)부터 알아야 했어요.

</details>

<details>
<summary><b>실제 서버 DB 가 0단계라, 배포하면 표를 9단계까지 한 번에 바꿔야 했어요</b> · 리허설 32ms, 234번 정상</summary>

- **문제** 실제 서버는 표 정리 전 코드라 DB 버전이 0이었어요. 이번 배포는 테스터 데이터가 든 DB 를 9단계까지 한 번에 바꿔요.
- **원인** 서버가 처음 DB 를 열 때 남은 단계를 도는 구조라, 실패하면 실제 사용자가 첫 요청에서 오류를 봐요. 빈 DB 로 한 테스트만으로는 실제 데이터에서 도는지 알 수 없었어요.
- **해결** 앱이 쓰는 중에도 한 시점의 온전한 복사본을 만드는 SQLite backup 으로 백업을 받고, 복사본에 바꾸기를 미리 돌린 뒤 모든 사용자로 GET 주소를 불렀어요. 내용은 열어 보지 않고 숫자만 봤고, AI 는 부르지 못하게 막았어요. 확인한 뒤 복사본은 지웠어요.
- **숫자** 0 → 9단계 바꾸기 32ms, 사용자 18명 × GET 주소 13개 = 234번 모두 정상. 무결성 검사 ok, 있던 표 20개의 줄 수 그대로. 실제 배포도 오류 없이 끝났어요.

</details>

## 설계에서 신경 쓴 것

- **남의 자료를 못 보게**: 모든 쿼리에 `WHERE user_id = ?`를 붙여 주소의 번호만 바꿔서는 다른 사람의 화장품을 볼 수 없게 했어요.
- **로그인 확인은 한 곳에서**: 모든 주소는 `server/guard.py`의 `check` 한 곳을 지나요. 로그인이 풀리면 화면 주소는 로그인으로 보내고, `/api/` 주소는 401을 돌려줘요.
- **화면에 넣는 글은 이스케이프**: 사용자가 쓴 브랜드 · 제품명은 React가 글자로만 넣어요. 서버는 HTML을 만들지 않아요. 만화 그림도 서버가 조각(JSON)으로 보내고 React가 그려요.
- **AI 결과를 믿지 않기**: 사용기간은 1~60개월의 정수만 받아요. `"12M"`, `"12개월"`은 12로 바꾸고, 날짜(`"2027.05"`)처럼 다른 값은 버려요(`ai/vision.py` 의 `to_month`). 성분 분류도 정해 둔 13가지 밖의 답은 받지 않아요.
- **AI 비용 상한**: 호출마다 토큰을 기록하고(`ai/usage.py`), 한 달 예산을 넘으면 사진 읽기를 멈춰요. 사진은 하루 30번, 10MB 를 넘으면 413 을 돌려줘요.
- **사진과 이메일은 남기지 않음**: 사진은 읽는 데만 쓰고 서버에 저장하지 않아요. 로그인은 `openid` 범위만 받아요.
- **서버를 바꿔도 로그인이 이어지게**: 로그인 쿠키는 Flask 때와 같은 모양으로 서명해요(`server/session.py`). Flask 에서 FastAPI 로 바꿔도, 되돌려도 테스터들이 다시 로그인하지 않아요.
- **탈퇴하면 전부 지우기**: `user_id` 칸이 있는 모든 표를 찾아 지워요. 표를 새로 만들어도 빠지지 않아요.

## 폴더 지도

기능마다 폴더와 파일을 나눴어요. 서버는 HTML 없이 JSON 만 주고, 화면은 `frontend/` 에서 따로 만들어요.

```
server/           FastAPI 서버. 요청은 로그인 쿠키 → 로그인 검사 → 주소 순서로 지나요
  main.py           앱 조립 (내 컴퓨터에서: python -m uvicorn server.main:app)
  session.py        로그인 쿠키 (Flask 때와 같은 모양)
  guard.py          로그인 검사. 모든 주소가 지나는 한 곳
  routes/           자료 주소. 기능마다 한 파일
                    login · account · cosmetics · photo · ingredients · chat · alarm · push · admin
                    privacy · home · garden · village · room · fortune · story · quiz
ai/               AI
  vision.py         상자 사진 읽기 (Gemini, 1600px 까지)
  ingredient_reader.py · ingredient_roles.py   전성분 사진 읽기 · 성분이 하는 일 나누기 (13가지 enum)
  gemini_json.py    Gemini 에 JSON 으로 묻는 같은 길 (모델 넘기기)
  usage.py · usage_writer.py   토큰 기록 · 모아서 한 번에 쓰는 기록 일꾼
  tools.py          나화몬 도구가 쓰는 화장대 읽기 · 쓰기
  agent/            나화몬: loop(도구 호출 루프) · gemini(모델 넘기기) · spec(도구 10개 설명서) · prompt
                    actions(확인 창) · queries(조건 찾기) · claims(확인 창 한 번만) · quota(하루 횟수)
                    runs(실행 기록) · reports(답변 신고) · evals/(채점표와 결과)
cosmetics/        화장품: cosmetic.py(날짜 계산) · category.py(종류와 예상 사용기간) · ingredients.py(전성분)
                  date_utils.py · report.py(버린 기록) · demo.py(둘러보기 견본)
db/               저장: schema.py(표 모양과 마이그레이션 단계) · storage.py(읽기 · 쓰기) · stats.py(관리자 숫자)
notify/           알림: push.py(웹 푸시 보내기) · message.py(남은 날에 따른 문구)
game/ · content/  나화 마을 · 정원 게임, 포춘쿠키 · 심리테스트 · 만화

frontend/         React 화면의 원본 (TypeScript)
  src/api/          서버 부르기. endpoints/(주소 하나에 함수 하나) · types/(주고받는 자료의 모양)
  src/pages/        주소 하나에 화면 하나. 자료를 받아 부품을 놓기만 함
  src/features/     기능별 부품과 CSS (cosmetics · chat · garden · village · story · quiz …)
  src/components/   어느 화면에서나 쓰는 부품 (머리, 아래 탭, 메뉴, 나화몬, 오류 화면)
  src/lib/          사진 줄이기 · 폰 안 글자 읽기 · 날짜 글자 등
  src/styles/       색 이름(tokens.css) · 유리(glass.css) · 바탕(backdrop.css)

static/app/       frontend 를 빌드한 결과. 서버가 이걸 그대로 보내요 (저장소에 올림)
static/           서비스 워커 · 앱 연결(assetlinks.json) · 그림 · 소리 · 앱 아이콘 · manifest
tests/            pytest. 위 폴더와 같은 이름으로 나눔
.env.example      필요한 환경 변수 목록 (값은 비어 있음)
```

`data/`(DB)와 `.env`(키)는 저장소에 올리지 않아요.

## 내 컴퓨터에서 실행하기

```bash
python -m venv venv
venv\Scripts\activate            # macOS · Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # 값 채우기
mkdir data
python -m db.setup
python -m uvicorn server.main:app --reload --port 5000
```

같은 와이파이의 폰에서 보려면 `--host 0.0.0.0`을 붙이고 `http://<PC 주소>:5000/demo`로 들어가요.

### 화면(React)을 고칠 때

Node.js 가 필요해요. 처음 한 번 `npm install` 을 하고, 고칠 때는 두 창을 띄워요.

```bash
python -m uvicorn server.main:app --reload --port 5000   # 창 1: 서버 (5000)
cd frontend
npm install                      # 처음 한 번
npm run dev                      # 창 2: 고치면 바로 바뀌는 화면 (5173). 자료는 5000 으로 넘겨 줌
```

다 고치면 `npm run build` 로 `static/app/` 을 새로 만들어 함께 올려요. 서버(PythonAnywhere)에는 Node.js 가 없어서 빌드한 결과를 저장소에 넣어요.

## 테스트

```bash
python -m pytest                 # 서버 (351개)
cd frontend && npm test          # 화면 계산 (Vitest 22개)
cd frontend && npx tsc --noEmit  # 타입 검사
python -m ai.agent.evals.run --model gemini-3.5-flash-lite   # 나화몬 채점표 (진짜 Gemini 를 불러서 무료 한도를 써요)
```

## 배포 (PythonAnywhere)

0. 내 컴퓨터에서 `cd frontend && npm run build` 한 결과(`static/app/`)까지 커밋해서 올림
1. 서버 콘솔에서 `cd ~/nahwa` → `git pull`
2. `venv/bin/pip install -r requirements.txt` (새 패키지가 있을 때)
3. `venv/bin/python -m db.setup` (새 표나 칸이 있을 때 만들어 줌. 여러 번 돌려도 괜찮음)
4. `pa website reload --domain nahwa.pythonanywhere.com` (코드를 받기만 하면 돌고 있는 서버는 그대로예요)

FastAPI 는 ASGI 라서 Web 탭(WSGI)이 아니라 PythonAnywhere 의 ASGI 사이트(시험판)로 돌려요. Web 탭의 웹 앱 안에서는 스레드가 돌지 않아서
a2wsgi 로 감싸면 응답 없이 멈춰요. 처음 한 번만 Web 탭의 웹 앱을 지우고 콘솔에서 사이트를 만들어요
(`pip3.13 install --user pythonanywhere`, Account 의 API token 이 있어야 해요):

```bash
pa website create --domain nahwa.pythonanywhere.com --command '/home/nahwa/nahwa/venv/bin/uvicorn --app-dir /home/nahwa/nahwa --uds ${DOMAIN_SOCKET} server.main:app'
```

ASGI 사이트는 Web 탭에 보이지 않고, 정적 파일 연결도 없어서 `/static` 은 FastAPI 가 직접 내줘요.
기록은 `/var/log/nahwa.pythonanywhere.com.error.log` 에 남아요.

---

<p align="center"><sub><b>nawha</b> (나와) · 앱 하나하나를 만드는 이름 · 나화(nahwa)는 그 첫 앱이에요</sub></p>
