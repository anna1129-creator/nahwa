"""마을 표 만들기와 여러 파일이 같이 쓰는 읽기 · 쓰기: 시간 글자 · 꿀 · 건물 줄 · 창고"""
from datetime import datetime
import math

from db import storage
from game import garden
from game.village.rules import ORDER_BASE, START_HONEY

FMT = garden.FMT


def parse_time(text):
    return None if text is None else datetime.strptime(text, FMT)


def time_text(when):
    return when.strftime(FMT)


def seconds_left(end, now):
    """end 까지 남은 초 (지났으면 0)"""
    return max(0, math.ceil((end - now).total_seconds()))


def connect():
    conn = storage.connect()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS village(
        user_id INTEGER PRIMARY KEY,
        honey INTEGER NOT NULL DEFAULT 0,
        seed_day TEXT,
        seed_bought INTEGER NOT NULL DEFAULT 0
    )""")
    # 건물 하나에 한 줄. work_end 는 짓기 · 레벨 올리기가 끝나는 때 (없으면 쉬는 중), opened 는 처음 다 지은 뒤 열어 봤는지
    # made_at 은 꿀벌집이 꿀을 모으기 시작한 때, job · job_end 는 공방에서 만드는 것과 끝나는 때
    conn.execute("""
    CREATE TABLE IF NOT EXISTS village_buildings(
        user_id INTEGER NOT NULL,
        kind TEXT NOT NULL,
        level INTEGER NOT NULL DEFAULT 1,
        opened INTEGER NOT NULL DEFAULT 0,
        work_end TEXT,
        made_at TEXT,
        job TEXT,
        job_end TEXT,
        PRIMARY KEY(user_id, kind)
    )""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS village_items(
        user_id INTEGER NOT NULL,
        item TEXT NOT NULL,
        count INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(user_id, item)
    )""")
    # 부탁 칸 하나에 한 줄. wants 가 비어 있으면 ready_at 에 새 부탁이 온다
    conn.execute("""
    CREATE TABLE IF NOT EXISTS village_orders(
        user_id INTEGER NOT NULL,
        slot INTEGER NOT NULL,
        who TEXT NOT NULL DEFAULT '',
        wants TEXT NOT NULL DEFAULT '',
        honey INTEGER NOT NULL DEFAULT 0,
        exp INTEGER NOT NULL DEFAULT 0,
        gift TEXT NOT NULL DEFAULT '',
        ready_at TEXT NOT NULL,
        PRIMARY KEY(user_id, slot)
    )""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS village_decor(
        user_id INTEGER NOT NULL,
        spot INTEGER NOT NULL,
        kind TEXT NOT NULL,
        PRIMARY KEY(user_id, spot)
    )""")
    return conn


def ensure(conn, user_id, now):
    """처음 온 사람의 마을을 만든다: 꿀 조금 + 부탁 칸 두 개"""
    if conn.execute("SELECT 1 FROM village WHERE user_id=?", (user_id,)).fetchone() is None:
        conn.execute("INSERT INTO village (user_id, honey) VALUES (?,?)", (user_id, START_HONEY))
        for slot in range(ORDER_BASE):
            conn.execute("INSERT OR IGNORE INTO village_orders (user_id, slot, ready_at) VALUES (?,?,?)", (user_id, slot, time_text(now)))


def honey_of(conn, user_id):
    return conn.execute("SELECT honey FROM village WHERE user_id=?", (user_id,)).fetchone()["honey"]


def spend(conn, user_id, amount):
    """꿀을 쓴다. 모자라면 아무 일도 하지 않고 False"""
    cur = conn.execute("UPDATE village SET honey = honey - ? WHERE user_id=? AND honey >= ?", (amount, user_id, amount))
    return cur.rowcount == 1


def earn(conn, user_id, amount):
    """꿀을 받는다"""
    conn.execute("UPDATE village SET honey = honey + ? WHERE user_id=?", (amount, user_id))


def buildings_of(conn, user_id):
    """지은 건물 줄들 {kind: 줄}"""
    return {r["kind"]: r for r in conn.execute("SELECT * FROM village_buildings WHERE user_id=?", (user_id,))}


def items_of(conn, user_id):
    """창고에 있는 것 {item: 개수}"""
    return {r["item"]: r["count"] for r in conn.execute("SELECT item, count FROM village_items WHERE user_id=? AND count > 0", (user_id,))}


def add_items(conn, user_id, item, count):
    conn.execute("INSERT OR IGNORE INTO village_items (user_id, item, count) VALUES (?,?,0)", (user_id, item))
    conn.execute("UPDATE village_items SET count = count + ? WHERE user_id=? AND item=?", (count, user_id, item))


def take_items(conn, user_id, needs):
    """needs 만큼 창고에서 꺼낸다. 하나라도 모자라면 아무것도 꺼내지 않고 False"""
    have = items_of(conn, user_id)
    if any(have.get(item, 0) < count for item, count in needs.items()):
        return False
    for item, count in needs.items():
        conn.execute("UPDATE village_items SET count = count - ? WHERE user_id=? AND item=?", (count, user_id, item))
    return True


def honey(user_id, now=None):
    """가진 꿀"""
    conn = connect()
    ensure(conn, user_id, now or datetime.now())
    conn.commit()
    have = honey_of(conn, user_id)
    conn.close()
    return have


def add_item(user_id, item, count=1, now=None):
    """창고에 넣는다 (정원에서 꽃을 따면 부른다)"""
    conn = connect()
    ensure(conn, user_id, now or datetime.now())
    add_items(conn, user_id, item, count)
    conn.commit()
    conn.close()
