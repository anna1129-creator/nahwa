"""
파일을 읽고
추가하고 저장하는 코드
"""
import sqlite3
import os
from datetime import datetime, timedelta
from cosmetics import date_utils
from db import schema
import secrets

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(base_dir, "data", "nahwa.db")
# JSON 에는 날짜 자료형이 없어서 글자로 저장
# left는 매일 달라지기 때문에 저장하지 않음 
# 대가로(add_item/update_item)을 동시에 고쳐야 함
# pao_expiry는 개봉일과 pao로 fix되는 거라 저장
# 목록 보기·알림·꽃 상태처럼 읽기만 필요한 곳이 많아서
# 함수를 따로 나눔. 테스트할 때 진짜 화장대를 건드리지 않기 위해 경로 따로 받음
# sql문으로 전환=동시 쓰기로 데이터가 사라지는 문제 해결을 위해 
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    schema.migrate(conn)
    return conn

def load_all(user_id):
    conn = connect()
    rows = conn.execute("SELECT * FROM cosmetics WHERE user_id = ?", (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_item(item, user_id):
    conn = connect()
    conn.execute(
        "INSERT INTO cosmetics (brand, name, open_date, pao_month, exp, pao_expiry, category, pao_guessed,user_id)"
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (item["brand"],
         item["name"],
         item["open_date"],
         item["pao_month"],
         item.get("exp"),
         str(date_utils.add_month(date_utils.to_date(item["open_date"]),item["pao_month"])),
         item.get("category"),
         item.get("pao_guessed" ,0),
         user_id)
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
        "UPDATE cosmetics SET brand=?, name=?, open_date=?, pao_month=?, exp=? ,pao_expiry=? ,category=?, pao_guessed=? WHERE id=? AND user_id=?",
        (item["brand"],
          item["name"], 
         item["open_date"],
         item["pao_month"], 
         item.get("exp"),
         str(date_utils.add_month(date_utils.to_date(item["open_date"]),item["pao_month"])),
         item.get("category"),
         item.get("pao_guessed",0),
         item["id"],
         user_id))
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

def save_subscription(user_id, endpoint, p256dh, auth):
    conn = connect()
    conn.execute(
        "INSERT OR REPLACE INTO push_subscriptions (user_id, endpoint, p256dh, auth, created_at) VALUES (?,?,?,?,?)", 
        (user_id, endpoint, p256dh, auth, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def load_subscriptions(user_id):
    conn = connect()
    rows = conn.execute(
        "SELECT endpoint, p256dh, auth FROM push_subscriptions "
        "WHERE user_id = ?",(user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def subscribed_users():
    conn = connect()
    rows = conn.execute("SELECT DISTINCT user_id FROM push_subscriptions").fetchall()
    conn.close()
    return [r["user_id"] for r in rows]

def delete_subscription(user_id, endpoint):
    conn = connect()
    conn.execute("DELETE FROM push_subscriptions WHERE user_id=? AND endpoint=?" ,
                 (user_id,endpoint))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = connect()
    conn.execute("DELETE FROM cosmetics WHERE user_id=?",(user_id,))
    conn.execute("DELETE FROM deleted WHERE user_id=?",(user_id,))
    conn.execute("DELETE FROM push_subscriptions WHERE user_id=?",(user_id,))
    # 정원과 심리테스트 표는 한 번이라도 열어야 생기므로, 있을 때만 지운다
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    for t in ("garden_plots", "garden_stats", "garden_picks", "garden_rpg", "village", "village_buildings", "village_items",
              "village_orders", "village_decor", "quiz_state", "quiz_results", "visits", "app_opens", "chat_reports", "agent_runs"):
        if t in tables:
            conn.execute(f"DELETE FROM {t} WHERE user_id=?", (user_id,))
    conn.execute("DELETE FROM users WHERE id=?",(user_id, ))
    conn.commit()
    conn.close()

def find_user(google_sub):
    conn = connect()
    row = conn.execute("SELECT id FROM users WHERE google_sub = ?", (google_sub,)).fetchone()
    conn.close()
    if row is None:
        return None
    return row["id"]

def create_guest():
    conn = connect()
    sub = "guest:" + secrets.token_hex(8)
    cur = conn.execute(
        "INSERT INTO users (google_sub, created_at) VALUES (?, ?)",
        (sub, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    uid = cur.lastrowid
    conn.commit()
    conn.close()
    return uid

def get_sub(user_id):
    conn = connect()
    row = conn.execute("SELECT google_sub FROM users where id =?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return None
    return row["google_sub"]

def delete_old_guests(days=7):
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    conn = connect()
    rows = conn.execute(
        "SELECT id FROM users WHERE google_sub LIKE ? AND created_at < ?",
        ("guest:%", cutoff)).fetchall()
    conn.close()
    for r in rows:
        delete_user(r["id"])
    return len(rows)