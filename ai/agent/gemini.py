"""진짜 Gemini 에게 묻는 함수를 만든다 (비동기). 모델 순서와 붐빌 때 넘기는 규칙은 사진 읽기(ai/vision.py)와 같다
기다리는 동안 서버 스레드를 붙잡지 않도록 client.aio 로 부르고, 기록(SQLite)은 asyncio.to_thread 로 뺀다"""
import os
from contextlib import asynccontextmanager

from google import genai
from google.genai import errors, types

from ai import vision
from ai.agent import prompt, spec


class Busy(Exception):
    pass


@asynccontextmanager
async def asker(today, models=None):
    """async with asker(today) as ask: 한 번 말하는 동안 연결 하나를 쓰고, 끝나면 닫는다.
    models 를 주면 그 모델만 쓴다 (채점표에서 모델끼리 견줄 때)"""
    config = types.GenerateContentConfig(
        system_instruction=prompt.system_text(today),
        tools=[spec.TOOL],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.2,
    )
    order = list(models or vision.MODELS)
    async with genai.Client(api_key=os.getenv("GEMINI_API_KEY")).aio as client:

        async def ask(contents):
            busy = 0
            for model in list(order):
                try:
                    response = await client.models.generate_content(model=model, contents=contents, config=config)
                except errors.APIError as e:
                    if e.code == 429:
                        continue
                    if e.code == 503:
                        busy += 1
                        if busy < vision.BUSY_TRIES:
                            continue
                        break
                    await vision.record(model, 0, 0, "chat_error")
                    raise
                except Exception:
                    await vision.record(model, 0, 0, "chat_error")
                    raise
                meta = response.usage_metadata
                await vision.record(model, getattr(meta, "prompt_token_count", 0) or 0,
                                    getattr(meta, "candidates_token_count", 0) or 0, "chat")
                order.remove(model)
                order.insert(0, model)
                return response
            await vision.record(vision.MODEL, 0, 0, "chat_busy")
            raise Busy()

        yield ask
