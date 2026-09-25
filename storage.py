"""
파일을 읽고
추가하고 저장하는 코드
"""
import sqlite3
import os
from datetime import datetime
base_dir = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(base_dir, "data", "nahwa.db")
# JSON 에는 날짜 자료형이 없어서 글자로 저장
# 만료일과 남은 일수는 개봉일과 PAO 로 언제든 계산되고,
# 저장해두면 날이 지날수록 틀린 값이 되니 저장하지 않음
# 목록 보기·알림·꽃 상태처럼 읽기만 필요한 곳이 많아서
# 함수를 따로 나눔. 테스트할 때 진짜 화장대를 건드리지 않기 위해 경로 따로 받음
# sql문으로 전환=동시 쓰기로 데이터가 사라지는 문제 해결을 위해 
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def load_all(user_id):
    conn = connect()
    rows = conn.execute("SELECT * FROM cosmetics WHERE user_id = ?", (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_item(item, user_id):
    conn = connect()
    conn.execute(
        "INSERT INTO cosmetics (brand, name, open_date, pao_month, exp, user_id) VALUES (?,?,?,?,?,?)",
        (item["brand"],item["name"],item["open_date"],item["pao_month"],item.get("exp"),user_id)
    )
    conn.commit()
    conn.close()

def get_item(cid, user_id):
    conn = connect()
    row = conn.execute("SELECT * FROM cosmetics WHERE id = ? AND user_id = ?", (cid, user_id)).fetchone()
    conn.close()
    return dict(row) if row else None

def update_item(item, user_id):
    conn = connect()
    conn.execute(
        "UPDATE cosmetics SET brand=?, name=?, open_date=?, pao_month=?, exp=? WHERE id=? AND user_id=?",
        (item["brand"], item["name"], item["open_date"],
         item["pao_month"], item.get("exp"), item["id"], user_id))
    conn.commit()
    conn.close()

def delete_item(cid, user_id):
    conn = connect()
    conn.execute("DELETE FROM cosmetics WHERE id = ? AND user_id=?", (cid, user_id))
    conn.commit()
    conn.close()

def get_or_create_user(google_sub):
    conn = connect()
    row = conn.execute("SELECT id FROM users WHERE google_sub = ?", (google_sub,)).fetchone()
    if row is None:
        cur = conn.execute(
            "INSERT INTO users (google_sub, created_at) VALUES (?,?)",
            (google_sub, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        uid = cur.lastrowid
        conn.commit()
    else:
        uid = row["id"]
    conn.close()
    return uid