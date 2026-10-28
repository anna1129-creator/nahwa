"""이웃 부탁: 빈 칸에 새 부탁 채우기 · 건네기 · 다른 부탁으로 바꾸기"""
from datetime import datetime, timedelta
import random

from game import garden, garden_rpg
from game.village import tables
from game.village.atelier import flowers, products
from game.village.buildings import present
from game.village.decor import cozy, with_bonus
from game.village.rules import FLOWER_COUNT, GIFT_SEED, GIFT_TONIC, ORDER_NEXT, ORDER_SKIP, VILLAGERS, item_value

roll = random.random  # 0 이상 1 미만의 운. 테스트에서는 정해 둔 값으로 바꿔 끼운다


def _pick(seq):
    """운을 굴려 목록에서 하나를 고른다"""
    return seq[min(len(seq) - 1, int(roll() * len(seq)))]


def wants_text(wants):
    """{item: 개수} → 'daisy:3,toner:1' (표에 적는 모양)"""
    return ",".join(f"{item}:{count}" for item, count in wants.items())


def parse_wants(text):
    """'daisy:3,toner:1' → {item: 개수}"""
    found = {}
    for part in filter(None, (text or "").split(",")):
        item, _, count = part.partition(":")
        found[item] = int(count or 0)
    return found


def new_order(level, rows):
    """새 부탁 하나: (누가, 달라는 것, 꿀, 경험치, 덤)"""
    who = _pick(present(rows))
    can_grow, can_make = flowers(level), products(level, rows)
    wants = {}
    for _ in range(2 if roll() < 0.3 else 1):
        if can_make and roll() < 0.45:
            item, count = _pick(can_make), 1
        else:
            item = _pick(can_grow)
            low, high = FLOWER_COUNT[item]
            count = min(high, low + int(roll() * (high - low + 1)))
        wants[item] = wants.get(item, 0) + count
    base = sum(item_value(item) * count for item, count in wants.items())
    luck = roll()
    gift = "seed" if luck < GIFT_SEED else ("tonic" if luck < GIFT_SEED + GIFT_TONIC else "")
    return who, wants, round(base * 1.5) + 4, base // 3 + 2, gift


def fill_orders(conn, user_id, now, level, rows):
    """비어 있고 올 때가 된 부탁 칸에 새 부탁을 넣는다"""
    for r in conn.execute("SELECT slot, ready_at FROM village_orders WHERE user_id=? AND wants=''", (user_id,)).fetchall():
        if tables.parse_time(r["ready_at"]) <= now:
            who, wants, honey, exp, gift = new_order(level, rows)
            conn.execute("UPDATE village_orders SET who=?, wants=?, honey=?, exp=?, gift=? WHERE user_id=? AND slot=?",
                         (who, wants_text(wants), honey, exp, gift, user_id, r["slot"]))


def _empty(conn, user_id, slot, ready_at, only_waiting=False):
    """부탁 칸을 비우고 ready_at 에 새 부탁이 오게 한다"""
    sql = "UPDATE village_orders SET who='', wants='', honey=0, exp=0, gift='', ready_at=? WHERE user_id=? AND slot=?"
    if only_waiting:
        sql += " AND wants != ''"
    return conn.execute(sql, (tables.time_text(ready_at), user_id, slot)).rowcount == 1


def deliver(user_id, slot, now=None):
    """부탁한 것을 창고에서 꺼내 건넨다. 꿀(아늑함 덤까지) · 경험치 · 가끔 덤 선물을 받고, 잠시 뒤 새 부탁이 온다"""
    now = now or datetime.now()
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    order = conn.execute("SELECT * FROM village_orders WHERE user_id=? AND slot=?", (user_id, slot)).fetchone()
    wants = parse_wants(order["wants"]) if order is not None else {}
    ok = bool(wants) and tables.take_items(conn, user_id, wants)
    if ok:
        got = with_bonus(order["honey"], cozy(conn, user_id))
        tables.earn(conn, user_id, got)
        _empty(conn, user_id, slot, now + timedelta(minutes=ORDER_NEXT))
    conn.commit()
    conn.close()
    if not ok:
        return []
    events = [{"type": "order", "who": order["who"], "name": VILLAGERS.get(order["who"], ""), "honey": got, "exp": order["exp"]}]
    events += garden_rpg.record(user_id, "deliver", exp=order["exp"], now=now)
    if order["gift"] == "seed":
        garden.add_seeds(user_id, 1, now)
        events.append({"type": "gift", "item": "seed"})
    elif order["gift"] == "tonic":
        events += garden_rpg.give(user_id, tonics=1, now=now)
        events.append({"type": "gift", "item": "tonic"})
    return events


def skip(user_id, slot, now=None):
    """이 부탁은 넘기고 다른 부탁을 기다린다"""
    now = now or datetime.now()
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    ok = _empty(conn, user_id, slot, now + timedelta(minutes=ORDER_SKIP), only_waiting=True)
    conn.commit()
    conn.close()
    return [{"type": "skip", "slot": slot}] if ok else []
