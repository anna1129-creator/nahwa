import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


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
def read_photo(photo_path):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    with open (photo_path , "rb")as f:
        reads = f.read()
        사진 = types.Part.from_bytes(data=reads, mime_type="image/jpeg")
    response = client.models.generate_content(
              model="gemini-3.6-flash",
              contents=[사진, 프롬프트],
              config=types.GenerateContentConfig(response_mime_type="application/json"),
          )
    ai_read = clean_result(response.text)
    return ai_read
def clean_result(text):
    try:
        f = json.loads(text)
        if not isinstance(f, dict) :
            f = {'brand': None, 'name': None, 'pao_month': None}
            return f
        f1 = {
                 "brand" : f.get("brand"),
                 "name": f.get("name"),
                 "pao_month": f.get("pao_month")      
                  }
        if isinstance(f1["pao_month"], int) and not isinstance(f1["pao_month"], bool) :
            return f1 
        else:
            f1["pao_month"] = None
            return f1
    except json.JSONDecodeError:
        f = {'brand': None, 'name': None, 'pao_month': None}
        return f

if __name__ == "__main__":
    # ai_read = read_photo("samples/test.jpg")
    # print(ai_read)
    정상 = '{"brand": "토너", "name": "수분 토너", "pao_month": 12}'
    비정상 = '{"brand": "토너", "name": "수분'
    글자숫자 = '{"brand": "토너", "name": "수분 토너", "pao_month": "12M"}'
    a = clean_result(비정상)
    print(a)


