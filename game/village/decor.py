"""꾸미기: 자리에 놓기 · 비우기, 놓은 꾸미기로 쌓이는 아늑함과 부탁 꿀 덤"""
from datetime import datetime

from game import garden_rpg
from game.village import tables
from game.village.rules import COZY_MAX, DECOR, GAIN, SPOTS


def cozy(conn, user_id):
    """아늑함 (놓은 꾸미기의 아늑함을 다 더한 것)"""
    rows = conn.execute("SELECT kind FROM village_decor WHERE user_id=?", (user_id,))
    return sum(DECOR[r["kind"]]["cozy"] for r in rows if r["kind"] in DECOR)


def bonus(cozy):
    """아늑함에 따른 부탁 꿀 덤 (퍼센트)"""
    return min(COZY_MAX, cozy)


def with_bonus(honey, cozy):
    """덤까지 더한 부탁 꿀"""
    return honey * (100 + bonus(cozy)) // 100


def place(user_id, spot, kind, now=None):
    """꾸미기 자리에 꾸미기를 놓는다 (이미 있으면 바꾼다)"""
    now = now or datetime.now()
    spec = DECOR.get(kind)
    if spec is None or not 0 <= spot < SPOTS or garden_rpg.level(user_id, now) < spec["level"]:
        return []
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    ok = tables.spend(conn, user_id, spec["cost"])
    if ok:
        conn.execute("INSERT OR REPLACE INTO village_decor (user_id, spot, kind) VALUES (?,?,?)", (user_id, spot, kind))
    conn.commit()
    conn.close()
    if not ok:
        return []
    events = [{"type": "decor", "kind": kind, "name": spec["name"], "spent": spec["cost"]}]
    return events + garden_rpg.record(user_id, "decor", exp=GAIN["decor"], now=now)


def clear(user_id, spot):
    """꾸미기 자리를 비운다 (꿀은 돌려주지 않는다)"""
    conn = tables.connect()
    cur = conn.execute("DELETE FROM village_decor WHERE user_id=? AND spot=?", (user_id, spot))
    conn.commit()
    conn.close()
    return [{"type": "cleared", "spot": spot}] if cur.rowcount == 1 else []
