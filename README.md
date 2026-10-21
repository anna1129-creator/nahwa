# 나화 (nahwa)

**개봉한 화장품을 언제까지 써도 되는지 알려 주는 앱**이에요. 만든 곳은 nawha(나와)예요.

화장품 상자에는 "개봉 후 12개월(12M)" 같은 사용기간이 적혀 있지만, 언제 열었는지는 아무도 기억하지 못해요.
나화는 사진 한 장으로 제품과 사용기간을 읽어 화장대에 넣어 두고, 버릴 때가 다가오면 알림을 보내요.

- 웹: https://nahwa.pythonanywhere.com (구글 로그인 없이 **둘러보기**로 써 볼 수 있어요)
- 안드로이드: Google Play 비공개 테스트 중 (TWA로 감싼 같은 웹앱)

## 핵심 흐름

```
사진 찍기 ─→ AI가 브랜드 · 제품명 · 사용기간을 읽음 ─→ 맞는지 확인하고 개봉일 입력
                                     │ 못 읽으면 종류별 예상 사용기간을 제안
                                     ▼
            화장대(남은 날 순) ─→ 기한이 다가오면 저녁 8시에 알림 (하루 한 개)
                                     ▼
                       버릴 때 이유를 남김 (다 씀 · 기한 지남 · 안 맞음 …)
```

## 기능

| 기능 | 내용 | 주소 |
|---|---|---|
| 사진으로 등록 | Gemini가 사진에서 브랜드 · 제품명 · 개봉 후 사용기간을 읽어 입력 칸을 채움 | `/photo` |
| 직접 입력 | 종류를 고르면 사용기간을 모를 때 종류별 예상값을 넣음 | `/add` |
| 내 화장대 | 남은 날이 적은 순으로, 꽃이 시드는 모양으로 상태를 보여 줌 | `/list` |
| 알림 | 웹 푸시. 매일 저녁 8시에 그날 가장 급한 것 하나만 | `/alarm` |
| 버리기 기록 | 버린 이유와 그때까지 쓴 날을 남겨 나중에 돌아봄 | `/delete/<id>` |
| 나화몬 정원 · 방 | 씨앗을 심고 물을 주는 작은 게임, 배경음이 있는 방 | `/garden` · `/room` |
| 포춘쿠키 · 이야기 · 심리테스트 | 매일 들어올 이유를 만드는 가벼운 즐길 거리 | `/fortune` · `/story` · `/quiz` |
| 둘러보기 | 로그인 없이 견본 화장품으로 써 보기. 7일 뒤 자동으로 지워짐 | `/demo` |
| 개인정보 | 처리방침, 계정과 모든 기록 지우기 | `/privacy` · `/account/delete` |
| 관리자 통계 | 가입 · 등록 · 버린 이유 · 사진 성공률 | `/admin` |

## 기술

| 영역 | 쓴 것 |
|---|---|
| 서버 | Python 3.13, Flask 3.1, SQLite |
| 로그인 | Google OAuth (Authlib). `openid` 범위만 받고 **이메일은 저장하지 않음**, 사용자 구분은 `sub` 하나 |
| AI | Google Gemini (`google-genai`). 결과는 JSON으로 받고 서버에서 다시 검사 |
| 알림 | Web Push (VAPID, `pywebpush`) + 서비스 워커, 매일 실행은 cron-job.org |
| 앱 | TWA(Trusted Web Activity)로 감싸 Google Play에 등록 |
| 배포 | PythonAnywhere 무료 계정 |
| 테스트 | pytest (118개) |

## 설계에서 신경 쓴 것

- **남의 자료를 못 보게**: 모든 쿼리에 `WHERE user_id = ?`를 붙여 주소의 번호만 바꿔서는 다른 사람의 화장품을 볼 수 없게 했어요.
- **화면에 넣는 글은 이스케이프**: 사용자가 쓴 브랜드 · 제품명은 `escape()`를 거쳐 화면에 들어가요.
- **AI 결과를 믿지 않기**: 사용기간은 1~60개월의 정수만 받아요. `"12M"`, `"12개월"`은 12로 바꾸고, 날짜(`"2027.05"`)처럼 다른 값은 버려요 (`vision.to_month`).
- **AI 비용 상한**: 호출마다 토큰을 기록하고(`usage.py`), 한 달 예산을 넘으면 사진 읽기를 멈춰요.
- **무료 등급의 한계를 안내하기**: 무료 Gemini는 붐빌 때(503) 요청을 거절하고, 모델마다 하루 20번까지만 받아요(429).
  붐비면 "지금 붐벼요"를 알려 다시 찍기나 직접 입력으로 넘기고, 하루 한도가 찬 경우에만 한도가 따로인 다음 모델로 넘어가요.
- **사진은 저장하지 않음**: 사진은 읽는 데만 쓰고 서버에 남기지 않아요.

## 폴더 지도

```
web.py            Flask 앱. 모든 주소(라우트)와 화면의 공통 껍데기 page()
storage.py        SQLite 읽기 · 쓰기 (화장품, 사용자, 둘러보기 손님)
cosmetic.py       화장품 한 개 (사용기간이 끝나는 날, 남은 날, 꽃 상태)
date_utils.py     날짜 계산 (개봉일 + n개월 등)
category.py       종류 목록과 종류별 예상 사용기간
vision.py         사진 읽기 (Gemini 호출, 결과 정리, 사진 줄이기)
usage.py          AI 사용량과 한 달 예산
message.py        알림 문구 (남은 날에 따라)
push.py           웹 푸시 보내기
report.py         버린 이유 기록과 요약
stats.py          관리자 화면의 숫자들
demo.py           둘러보기 견본 화장품
fortune.py        포춘쿠키 글귀
garden.py         나화몬 정원 게임
story.py          나화 이야기(만화) 화면 조각
quiz.py           심리테스트 문항과 결과
privacy.py        개인정보처리방침 본문
tools.py          AI 에이전트가 쓸 도구들 (만드는 중)
db_setup.py       DB 표 만들기 · 칸 추가 (배포할 때마다 한 번 실행)

static/           CSS · JS · 서비스 워커 · 그림(img/) · 소리(audio/) · 앱 아이콘
templates/        관리자 화면 (Jinja)
tests/            pytest
scripts/          가끔 쓰는 도구 (앱 아이콘 만들기)
docs/             테스터 피드백과 원인 · 해결 기록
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
python db_setup.py
python -m flask --app web run
```

같은 와이파이의 폰에서 보려면 `--host 0.0.0.0`을 붙이고 `http://<PC 주소>:5000/demo`로 들어가요.

## 테스트

```bash
python -m pytest
```

## 배포 (PythonAnywhere)

1. 서버 콘솔에서 `git pull`
2. `venv/bin/python db_setup.py` (새 표나 칸이 있을 때 만들어 줌. 여러 번 돌려도 괜찮음)
3. Web 탭에서 **Reload** (코드를 받기만 하면 돌고 있는 앱은 그대로예요)

## 기록

테스터에게 받은 문제는 [docs/feedback_log.md](docs/feedback_log.md)에 **받은 말 → 원인 → 고친 것 → 확인** 순서로 남겨요.
