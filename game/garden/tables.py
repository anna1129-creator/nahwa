"""정원 표 만들기(예전 표에 없는 칸 붙이기 포함)와 여러 파일이 같이 쓰는 줄 읽기"""
from datetime import datetime

from db import storage
from game.garden.rules import FMT, MAX_SLOTS, SLOTS
from game.garden.timing import stage


def connect():
    conn = storage.connect()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS garden_plots(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        slot INTEGER NOT NULL,
        kind TEXT NOT NULL,
        planted_at TEXT NOT NULL,
        watered_at TEXT,
        watered2_at TEXT,
        pest INTEGER NOT NULL DEFAULT 0,
        UNIQUE(user_id, slot)
    )""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS garden_stats(
        user_id INTEGER PRIMARY KEY,
        seeds INTEGER NOT NULL,
        score INTEGER NOT NULL DEFAULT 0,
        picked INTEGER NOT NULL DEFAULT 0,
        gift_day TEXT,
        coupons_made INTEGER NOT NULL DEFAULT 0,
        coupons_used INTEGER NOT NULL DEFAULT 0,
        coupon_day TEXT,
        coupon_today INTEGER NOT NULL DEFAULT 0,
        tickets_made INTEGER NOT NULL DEFAULT 0,
        extra_slots INTEGER NOT NULL DEFAULT 0
    )""")
    # 딴 꽃 하나하나의 기록 (꽃다발 통에서 무슨 꽃을 땄는지 보여 줄 때 씀). 이 표가 생기기 전에 딴 꽃은 picked 수에만 있다
    conn.execute("""
    CREATE TABLE IF NOT EXISTS garden_picks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        kind TEXT NOT NULL,
        picked_at TEXT NOT NULL,
        rare TEXT NOT NULL DEFAULT ''
    )""")
    # 쿠폰이 생기기 전에 만들어진 표에는 쿠폰 칸이 없다. 없는 칸만 붙인다
    columns = [c[1] for c in conn.execute("PRAGMA table_info(garden_stats)")]
    for name, kind in (("coupons_used", "INTEGER NOT NULL DEFAULT 0"), ("coupon_day", "TEXT"), ("coupon_today", "INTEGER NOT NULL DEFAULT 0"),
                       ("tickets_made", "INTEGER NOT NULL DEFAULT 0"), ("extra_slots", "INTEGER NOT NULL DEFAULT 0")):
        if name not in columns:
            conn.execute(f"ALTER TABLE garden_stats ADD COLUMN {name} {kind}")
    if "coupons_made" not in columns:
        # 바꾼 수를 세기 전에 이미 쓴 쿠폰이 있으면, 그만큼은 바꾼 것으로 친다
        conn.execute("ALTER TABLE garden_stats ADD COLUMN coupons_made INTEGER NOT NULL DEFAULT 0")
        conn.execute("UPDATE garden_stats SET coupons_made = coupons_used")
    # 벌레 · 희귀 꽃이 생기기 전에 만들어진 표에도 칸을 붙인다
    if "pest" not in [c[1] for c in conn.execute("PRAGMA table_info(garden_plots)")]:
        conn.execute("ALTER TABLE garden_plots ADD COLUMN pest INTEGER NOT NULL DEFAULT 0")
    if "rare" not in [c[1] for c in conn.execute("PRAGMA table_info(garden_picks)")]:
        conn.execute("ALTER TABLE garden_picks ADD COLUMN rare TEXT NOT NULL DEFAULT ''")
    return conn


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
