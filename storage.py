"""
파일을 읽고
추가하고 저장하는 코드
"""
import json
import os
base_dir = os.path.dirname(os.path.abspath(__file__))
data_path = os.path.join(base_dir, "data", "cosmetics.json")
# JSON 에는 날짜 자료형이 없어서 글자로 저장
# 만료일과 남은 일수는 개봉일과 PAO 로 언제든 계산되고,
# 저장해두면 날이 지날수록 틀린 값이 되니 저장하지 않음
# 목록 보기·알림·꽃 상태처럼 읽기만 필요한 곳이 많아서
# 함수를 따로 나눔. 테스트할 때 진짜 화장대를 건드리지 않기 위해 경로 따로 받음

def load_all(path=data_path):
    try:
        with open(path, "r", encoding="utf_8") as f:
            reads = json.load(f)
    except json.JSONDecodeError:
        os.replace(path, path + ".broken")
        reads = []
    except FileNotFoundError:
        reads = []
    return reads

def save_all(items, path=data_path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf_8") as f:
        json.dump(items, f, ensure_ascii=False) #한글 안 깨지게
    os.replace(tmp_path , path)#중간에 오류나 종료되어 파일 없어지는 것을 방지

def add_item(item, path=data_path):
    reads = load_all(path)
    reads.append(item)
    save_all(reads, path)

def next_id(items):
    if not items:
        return 1
    biggest = 0
    for c in items:
        if c["id"]>biggest:
            biggest = c["id"]
    return biggest + 1