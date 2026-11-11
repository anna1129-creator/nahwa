"""진짜 Gemini 에게 묻는 함수를 만든다. 모델 순서와 붐빌 때 넘기는 규칙은 사진 읽기(ai/vision.py)와 같다"""
import os

from google import genai
from google.genai import errors, types

from ai import usage, vision
from ai.agent import prompt, spec


class Busy(Exception):
    pass


def asker(today):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    config = types.GenerateContentConfig(
        system_instruction=prompt.system_text(today),
        tools=[spec.TOOL],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.2,
    )
    order = list(vision.MODELS)

    def ask(contents):
        busy = 0
        for model in list(order):
            try:
                response = client.models.generate_content(model=model, contents=contents, config=config)
            except errors.APIError as e:
                if e.code == 429:
                    continue
                if e.code == 503:
                    busy += 1
                    if busy < vision.BUSY_TRIES:
                        continue
                    break
                usage.add_usage(model, 0, 0, "chat_error")
                raise
            except Exception:
                usage.add_usage(model, 0, 0, "chat_error")
                raise
            meta = response.usage_metadata
            usage.add_usage(model, getattr(meta, "prompt_token_count", 0) or 0,
                            getattr(meta, "candidates_token_count", 0) or 0, "chat")
            order.remove(model)
            order.insert(0, model)
            return response
        usage.add_usage(vision.MODEL, 0, 0, "chat_busy")
        raise Busy()

    return ask
