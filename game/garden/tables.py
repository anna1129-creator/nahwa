"""정원 여러 파일이 같이 쓰는 연결과 줄 읽기 (표 모양은 db/schema.py)"""
from datetime import datetime

from db import storage
from game.garden.rules import FMT, MAX_SLOTS, SLOTS
from game.garden.timing import stage


def connect():
    return storage.connect()


def made(row):
    """쿠폰과 티켓으로 바꾼 장수를 합친 것"""
    return row["coupons_made"] + row["tickets_made"]


def slot_count(stats):
    """이 사람의 밭 칸 수 (처음 여섯 칸 + 마을에서 넓힌 칸)"""
    return min(MAX_SLOTS, SLOTS + (stats["extra_slots"] if stats is not None else 0))


def to_time(text):
    if text is None:
        return None
    return datetime.strptime(text, FMT)


def plot_row(conn, user_id, slot):
    return conn.execute("SELECT * FROM garden_plots WHERE user_id=? AND slot=?", (user_id, slot)).fetchone()


def stage_of(row, now):
    return stage(row["kind"], to_time(row["planted_at"]), to_time(row["watered_at"]), to_time(row["watered2_at"]), now)
