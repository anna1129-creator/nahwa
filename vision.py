"""
vision — 사진 한 장 → 화장품 정보 딕셔너리

💻 PC 전용. .env 의 GEMINI_API_KEY 가 필요하다. 호출할 때마다 돈이 든다.

돌리는 법
  c:/nahwa 에서   python vision.py
"""
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# ══════════════════════════════════════════════════════════
#  만들 것
# ══════════════════════════════════════════════════════════
#
#   read_photo(photo_path)  →  딕셔너리
#
#   {"brand": "이니스프리", "name": "그린티 세럼", "pao_month": 12}
#
#   못 읽은 칸은 None
#   {"brand": "바이더닥터", "name": "...", "pao_month": None}
#
#   ★ 개봉일("open")은 여기서 만들지 않는다.
#     개봉일은 사진에 없다. 사용자가 입력한다. (main.py 의 몫)
#     → vision 은 "사진에 있는 것만" 돌려준다.
#
#   ★ "확인불가" 라는 글자를 그대로 저장하지 말 것.
#     pao_month 칸에 글자가 섞이면 add_month 에서 터진다.
#     (day14 에서 left 칸에 "기한 만료" 를 넣었다가 정렬이 터진 것과 같은 문제)
#     → 못 읽었으면 None.  None 은 JSON 에서 null 로 저장된다.
#
#v1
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
        return f
    except json.JSONDecodeError:
        f = {'brand': None, 'name': None, 'pao_month': None}
        return f

if __name__ == "__main__":
    # ai_read = read_photo("samples/test.jpg")
    # print(ai_read)
    정상 = '{"brand": "토너", "name": "수분 토너", "pao_month": 12}'
    비정상 = '{"brand": "토너", "name": "수분'
    a = clean_result(비정상)
    print(a)

# ══════════════════════════════════════════════════════════
#  day13 과 달라지는 것 세 가지
# ══════════════════════════════════════════════════════════
#
# ① 사진을 업로드하지 않고 바로 넘긴다
#
#    day13 의 client.files.upload() 는 사진을 구글 서버에 올려 48시간 보관한다.
#    나화는 "사진을 저장하지 않는다" 로 정했다 (결정 #34).
#    → 사진을 바이트로 읽어서 요청에 직접 담는다. 요청이 끝나면 남지 않는다.
#
#    자료)  with open(photo_path, "rb") as f:        # "rb" = 글자가 아니라 바이트로 읽기
#               photo_bytes = f.read()
#
#           사진 = types.Part.from_bytes(data=photo_bytes, mime_type="image/jpeg")

# ② 답을 글이 아니라 JSON 으로 받는다
#
#    day13 에서는 "브랜드: 밀크터치 / 제품명: ..." 같은 글로 받았다.
#    글은 사람이 읽기엔 좋지만 코드가 꺼내 쓰기 어렵다. 매번 모양이 조금씩 다르다.
#    → 모델에게 JSON 으로만 답하라고 설정한다.
# response = client.models.generate_content(
#               model="gemini-3.6-flash",
#               contents=["사진", "프롬프트"],
#               config=types.GenerateContentConfig(response_mime_type="application/json"),
#           )
# json.dumps(response)

#           response.text  →  '{"brand": "...", ...}'   ← 아직 글자다
#
#    글자로 된 JSON 을 딕셔너리로 바꾸는 법은 이미 배웠다. (json 4함수 중 s 가 붙은 것)
#
#
# ③ 프롬프트에 "돌려줄 모양" 을 적는다
#
#    JSON 으로 답하라고만 하면 칸 이름을 마음대로 짓는다 ("제품명", "product" ...).
#    프롬프트에 칸 이름과 규칙을 정확히 적어야 한다.
#      - 칸 이름: brand, name, pao_month
#      - pao_month 는 숫자만 (12M 이면 12)
#      - 못 읽으면 null
#      - 없는 정보를 추측하지 말 것   ← day13 에서 "확인불가" 를 정직하게 답하게 만든 문장
#
#
# ══════════════════════════════════════════════════════════
#  모델이 틀릴 수 있다 (결정 #31)
# ══════════════════════════════════════════════════════════
#
#   모델이 규칙을 안 지키는 경우도 막을 것.
#     · pao_month 에 "12M" 처럼 글자를 넣어 보냄   → 숫자가 아니면 None 으로
#     · JSON 이 깨져서 옴                          → 프로그램이 죽지 말고 전부 None 인 딕셔너리로
#
#   자료)  json.loads 에 깨진 글자를 넣으면 json.JSONDecodeError
#          isinstance(값, int)  →  값이 정수인지 True / False
#
#
# ══════════════════════════════════════════════════════════
#  확인 (파일 맨 아래)
# ══════════════════════════════════════════════════════════
#
#   samples/test1.jpg ~ test4.jpg 네 장을 돌려서 결과 딕셔너리를 찍는다.
#   day13 결과와 비교:
#     test.jpg   밀크터치 크림+패드   → 밀크터치 · 12      (제품이 두 개 찍힘 — 어느 이름을 가져오나)
#     test1.jpg  랑콤 UV 엑스퍼트     → LANCOME · 12       (2026-09-13 확인 ✅)
#     test2.jpg  바이더닥터 아토 오일  → 바이더닥터 · null   (사용기한 "별도표기")
#     test3.jpg  이니스프리 비비크림   → 이니스프리 · 확인 필요 (사진이 흐림)
#     test4.jpg  전성분만 찍힌 뒷면    → 전부 null          (뭔가 적어 보내면 지어낸 것)
#
#   ★ 한 번에 네 장을 연달아 부르면 day13 처럼 요청 한도(rate limit)에 걸릴 수 있다.
#     한 장씩 확인하거나, 걸리면 잠깐 기다렸다 다시.
#   ★ 확인 코드는  if __name__ == "__main__":  아래에.
#     main.py 가 import vision 할 때 사진 네 장을 돌리면 돈이 나간다.

# 여기에 작성 ↓
