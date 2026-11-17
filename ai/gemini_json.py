"""Gemini 에 JSON 으로 묻는 같은 길 (전성분 사진 읽기 · 성분 분류가 같이 쓴다).
모델을 차례로 부르고 429(그 모델의 한도 끝)는 다음 모델로, 503 · 시간 초과(붐빔)는 BUSY_TRIES 번까지 넘긴다.
사용량은 kind 를 앞에 붙여 '{kind}_ok' 처럼 적는다. 상자 사진 읽기(ai/vision.py 의 ask_ai)와 같은 규칙이다"""
import asyncio
import os

from google import genai
from google.genai import errors, types

from ai import vision

CALL_SECONDS = 30


async def ask(contents, kind, judge, models=None, schema=None, seconds=CALL_SECONDS):
    """judge(답 글자) → (값, 결과 꼬리 'ok' · 'empty' …). (값, 답한 모델) 을 돌려준다. 모든 모델이 붐비면 vision.Busy"""
    models = models or vision.MODELS
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=schema)
    busy = 0
    async with genai.Client(api_key=os.getenv("GEMINI_API_KEY")).aio as client:
        for model in models:
            try:
                response = await asyncio.wait_for(
                    client.models.generate_content(model=model, contents=contents, config=config), seconds)
            except asyncio.TimeoutError:
                busy += 1
                if busy < vision.BUSY_TRIES:
                    continue
                break
            except errors.APIError as e:
                if e.code == 429:
                    continue
                if e.code == 503:
                    busy += 1
                    if busy < vision.BUSY_TRIES:
                        continue
                    break
                await vision.record(model, 0, 0, f"{kind}_error")
                raise
            except Exception:
                await vision.record(model, 0, 0, f"{kind}_error")
                raise
            value, result = judge(response.text)
            meta = response.usage_metadata
            await vision.record(model, getattr(meta, "prompt_token_count", 0) or 0,
                                getattr(meta, "candidates_token_count", 0) or 0, f"{kind}_{result}")
            return value, model
    await vision.record(models[0], 0, 0, f"{kind}_busy")
    raise vision.Busy()
