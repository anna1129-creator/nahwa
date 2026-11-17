"""전성분 사진 읽기: 화장품 뒷면의 성분 목록을 Gemini 로 읽는다.
읽기만 하고 저장은 하지 않는다 (사용자가 화면에서 확인 · 고친 뒤 PUT 으로 저장). 사진은 남기지 않는다.
모델 순서와 붐빌 때 넘기는 규칙은 상자 사진 읽기(ai/vision.py)와 같고, 사용량은 'ing_' 로 따로 적는다"""
import asyncio
import json

from google.genai import types

from ai import gemini_json, vision
from cosmetics import ingredients

MAX_SIDE = 1600
PROMPT = """사진에 있는 화장품 전성분(성분 목록)을 읽어줘.
적힌 순서대로, 번역하지 말고 사진에 적힌 글자 그대로 성분 이름만 읽어줘.
'전성분', '성분' 같은 제목, 용량, 제조번호, 사용법, 주의사항은 빼줘.
확실하지 않은 글자는 지어내지 말고 그 성분은 빼줘.
전성분이 보이지 않는 사진이면 빈 목록을 보내줘.
JSON 으로 보내줘: {"ingredients": ["정제수", "글리세린"]}
"""


def clean_result(text):
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return []
    items = data.get("ingredients") if isinstance(data, dict) else None
    if not isinstance(items, list):
        return []
    return ingredients.unique(item for item in items if isinstance(item, str))


async def read(image_bytes):
    """성분 이름 목록 (못 찾았으면 빈 목록). 모든 모델이 붐비면 vision.Busy"""
    small = await asyncio.to_thread(vision.shrink, image_bytes, MAX_SIDE)
    image = types.Part.from_bytes(data=small, mime_type="image/jpeg")

    def judge(text):
        names = clean_result(text)
        return names, "ok" if names else "empty"

    names, _ = await gemini_json.ask([image, PROMPT], "ing", judge)
    return names
