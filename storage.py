"""
storage — 화장품 목록 저장 · 불러오기

나화의 "내 화장대" 가 실제로 사는 곳.
순수 파이썬이라 아이패드(Codespaces)에서 만들고 시험할 수 있다.
"""
import json
import os


# ══════════════════════════════════════════════════════════
#  저장 위치
# ══════════════════════════════════════════════════════════
#
#   data/cosmetics.json
#
#   data/ 는 .gitignore 에 들어 있다. 사용자의 화장대는 저장소에 올라가면 안 된다.
#   data 폴더가 아직 없을 수 있다 → 저장하기 전에 만들어야 한다.
#
#   자료)  os.makedirs("폴더이름", exist_ok=True)
#          폴더가 없으면 만들고, 이미 있으면 아무 일도 안 한다.
#          exist_ok=True 를 빼면 두 번째부터 에러가 난다.


# ══════════════════════════════════════════════════════════
#  저장할 한 개의 모양
# ══════════════════════════════════════════════════════════
#
#   {"name": "토너", "open": "2026-01-15", "pao_month": 12}
#
#   ★ "open" 은 date 가 아니라 글자로 저장한다.
#     JSON 에는 날짜 자료형이 없다. date 를 넣으면 TypeError.
#     (json_reference.md 에서 봤던 "JSON 6가지 값" 참고)
#     꺼내서 계산할 때 date_utils.to_date 로 바꾼다.
#
#   ★ 만료일·남은 일수는 저장하지 않는다.
#     개봉일과 PAO 만 있으면 언제든 계산된다. 저장하면 날이 지날수록 틀린 값이 된다.
#     → 데이터에는 사실만.


# ══════════════════════════════════════════════════════════
#  만들 함수 3개
# ══════════════════════════════════════════════════════════
#
# def load_all(path):
#     try:
#         with open ("cosmetic.json", "r", encoding="utf_8") as f:
#            names = json.load(f)
#            print(path)
#     except FileNotFoundError:
#         print("파일이 존재하지 않습니다")

#     n = input("이름을 입력하세요: ")
#     path.append(n)
#     print(path)

#     with open("cosmetic.json", "w", encoding="utf_8") as f:
#        json.dump(path, f, ensure_ascii=False)
#  ① load_all(path)
#       파일을 읽어 리스트를 돌려준다.
#       파일이 없으면 → 에러 내지 말고 빈 리스트 [] 
#       (처음 앱을 켠 사람은 파일이 없다. 그게 정상이다)
def load_all(path="data/cosmetics.json"):
    try:
        with open(path, "r", encoding="utf_8") as f:
            reads = json.load(f)
    except FileNotFoundError:
        reads = []
    return reads

#  ② save_all(items, path)
#       리스트를 통째로 파일에 쓴다.
#       data 폴더가 없으면 먼저 만든다.
#       한글이 \uXXXX 로 안 깨지게 저장한다.
def save_all(items, path="data/cosmetics.json"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf_8") as f:
        json.dump(items, f, ensure_ascii=False)
#  ③ add_item(item, path)
#       하나를 추가한다.
#       ★ "a" 모드로 붙이면 안 된다. JSON 이 {...}{...} 가 되어 깨진다.
#         읽고 → 고치고 → 통째로 쓰기. (day11_build.py 에서 한 그것)
#       ①과 ②를 안에서 부르면 된다.
def add_item(item,path="data/cosmetics.json"):
    reads = load_all(path)
    reads.append(item)
    save_all(reads,path)



#  ★ path 를 매개변수로 받는 이유
#    테스트할 때 진짜 화장대 파일을 건드리지 않고
#    "data/test_cosmetics.json" 같은 다른 파일로 시험하기 위해서.
#    기본값을 주면 평소에는 안 적어도 된다.
#
#    자료)  def 함수(a, path="data/cosmetics.json"):
#           함수(a)                     → 기본 경로 사용
#           함수(a, "data/test.json")   → 다른 경로 사용


# ══════════════════════════════════════════════════════════
#  확인 (파일 맨 아래에서)
# ══════════════════════════════════════════════════════════
#
#   1. 테스트 경로로 load_all  →  []                       (파일 없음)
#   2. add_item 으로 토너 추가  →  load_all 하면 1개
#   3. add_item 으로 세럼 추가  →  load_all 하면 2개, 토너가 안 사라졌는지
#   4. 파일을 VS Code 로 열어서 한글이 제대로 보이는지
#   5. 확인 끝나면 테스트 파일 지우기  (자료: os.remove(경로))
#
#   ※ 파일 맨 아래 확인 코드는
#     if __name__ == "__main__":
#     아래에 넣으세요. 이 줄 아래는 python storage.py 로 직접 돌릴 때만 실행되고,
#     main.py 가 import storage 할 때는 실행되지 않습니다.

# 여기에 작성 ↓
