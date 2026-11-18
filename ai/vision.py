import asyncio
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors
from ai import usage, usage_writer
from PIL import Image
import io
import re

load_dotenv()
MODEL=os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
MODELS = list(dict.fromkeys([MODEL, "gemini-3.5-flash-lite", "gemini-3.7-flash", "gemini-3.8-flash"]))
BUSY_TRIES = 2

class Busy(Exception):
    pass

#v2 (제품명에 브랜드명과 중복해서 날아옴)
프롬프트="""
사진에 있는 글자를 읽어줘.
브랜드명, 제품명, 개봉 후 사용기한(유통기한 아님)을 읽어올 거야.
제품명에는 브랜드명을 제외하고 읽어줘.
사용기한은 12M, 6M 등 작은 숫자와 단위로 나타나 있어. 그중 숫자만 읽어줘 (12M -> 12).
글자는 번역하지 말고 사진에 적힌 그대로 읽어줘.
확실하지 않은 건 지어내지 말고, 읽지 못한 항목은 반드시 null 로 보내줘.
JSON 으로 보내줘. 형식은 다음과 같아.
{"brand": "...", "name": "...", "pao_month": 12}
"""
async def record(model, input_tokens, output_tokens, result):
    await usage_writer.write(model, input_tokens, output_tokens, result)

async def ask_ai(image_bytes):
    img = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")
    busy = 0
    async with genai.Client(api_key=os.getenv("GEMINI_API_KEY")).aio as client:
        for model in MODELS:
            try:
                response = await client.models.generate_content(
                    model = model,
                    contents=[img, 프롬프트],
                    config=types.GenerateContentConfig(response_mime_type="application/json"),
                )
            except errors.APIError as e:
                if e.code == 429:
                    continue
                if e.code == 503:
                    busy += 1
                    if busy < BUSY_TRIES:
                        continue
                    break
                await record(model,0,0,"error")
                raise
            except Exception:
                await record(model,0,0,"error")
                raise
            ai_read = clean_result(response.text)
            if ai_read.get("pao_month") is None:
                result="unreadable"
            else:
                result="success"
            await record(model,response.usage_metadata.prompt_token_count,
                         response.usage_metadata.candidates_token_count,result)
            return ai_read
    await record(MODEL,0,0,"busy")
    raise Busy()

async def read_photo(image_bytes):
    small = await asyncio.to_thread(shrink, image_bytes)
    return await ask_ai(small)

def clean_result(text):
    try:
        f = json.loads(text)
        if not isinstance(f, dict) :
            f = {'brand': None, 'name': None, 'pao_month': None}
            return f
        f1 = {
                 "brand" : f.get("brand"),
                 "name": f.get("name"),
                 "pao_month": to_month(f.get("pao_month"))
                  }
        return f1
    except json.JSONDecodeError:
        f = {'brand': None, 'name': None, 'pao_month': None}
        return f

def to_month(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, str):
        found = re.fullmatch(r"\s*(\d{1,2})\s*(M|m|개월)?\s*", value)
        if found is None:
            return None
        value = int(found.group(1))
    if isinstance(value, int) and 1 <= value <= 60:
        return value
    return None

def shrink(image_bytes, max_side=1024):
    img = Image.open(io.BytesIO(image_bytes))
    if img.format == "JPEG" and max(img.size) <= max_side:
        return image_bytes
    img.thumbnail((max_side, max_side))
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=85)
    result = out.getvalue()
    if len(result) >= len(image_bytes):
        return image_bytes
    return result

def merge_read(old,new):
    return{"brand": old["brand"] or new["brand"], "name": old["name"] or new["name"], "pao_month":old["pao_month"] or new["pao_month"]}

def missing_fields(read):
    return []

if __name__ == "__main__":
    # ai_read = read_photo("samples/test.jpg")
    # print(ai_read)
    정상 = '{"brand": "토너", "name": "수분 토너", "pao_month": 12}'
    비정상 = '{"brand": "토너", "name": "수분'
    글자숫자 = '{"brand": "토너", "name": "수분 토너", "pao_month": "12M"}'
    a = clean_result(비정상)
    print(a)

    with open("samples/test1.jpg", "rb")as f:
        결과 = asyncio.run(read_photo(f.read()))
    기록 = usage.load_usage()
    print("기록 건수:", len(기록))
    print("마지막 기록:", 기록[-1])
    print("이번 달 비용:", usage.month_cost(), "원")
    print("예산 초과:", usage.over_budget())