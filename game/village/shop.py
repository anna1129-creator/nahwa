"""씨앗 가게(씨앗 사기 · 창고 물건 팔기)와 밭 넓히기"""
from datetime import datetime

from game import garden, garden_rpg
from game.village import tables
from game.village.buildings import opened
from game.village.rules import GAIN, PLOT_PRICES, SEED_DAILY, SEED_PRICE, item_name, item_value, sell_price


def _shop_open(conn, user_id):
    return opened(tables.buildings_of(conn, user_id), "shop")


def seeds_bought(row, now):
    """오늘 씨앗 가게에서 산 씨앗 수 (날이 바뀌면 0)"""
    return row["seed_bought"] if row["seed_day"] == now.strftime("%Y-%m-%d") else 0


def buy_seed(user_id, now=None):
    """씨앗 가게에서 씨앗 하나를 산다 (하루 SEED_DAILY 개까지)"""
    now = now or datetime.now()
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    row = conn.execute("SELECT seed_day, seed_bought FROM village WHERE user_id=?", (user_id,)).fetchone()
    bought = seeds_bought(row, now)
    ok = _shop_open(conn, user_id) and bought < SEED_DAILY and tables.spend(conn, user_id, SEED_PRICE)
    if ok:
        conn.execute("UPDATE village SET seed_day=?, seed_bought=? WHERE user_id=?", (now.strftime("%Y-%m-%d"), bought + 1, user_id))
    conn.commit()
    conn.close()
    if not ok:
        return []
    garden.add_seeds(user_id, 1, now)
    return [{"type": "bought", "item": "seed", "name": "씨앗", "spent": SEED_PRICE}]


def sell(user_id, item, now=None):
    """창고에 있는 것 하나를 씨앗 가게에 판다"""
    now = now or datetime.now()
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    ok = _shop_open(conn, user_id) and item_value(item) > 0 and tables.take_items(conn, user_id, {item: 1})
    if ok:
        tables.earn(conn, user_id, sell_price(item))
    conn.commit()
    conn.close()
    return [{"type": "sold", "item": item, "name": item_name(item), "honey": sell_price(item)}] if ok else []


def next_plot(plots, level):
    """다음에 넓힐 밭 칸의 값과 레벨. 다 넓혔으면 None"""
    extra = plots - garden.SLOTS
    if extra >= len(PLOT_PRICES):
        return None
    cost, need = PLOT_PRICES[extra]
    return {"cost": cost, "unlock": need, "locked": level < need}


def buy_plot(user_id, now=None):
    """밭을 한 칸 넓힌다 (칸마다 값과 정원사 레벨이 정해져 있다)"""
    now = now or datetime.now()
    plot = next_plot(len(garden.load(user_id, now)["plots"]), garden_rpg.level(user_id, now))
    if plot is None or plot["locked"]:
        return []
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    ok = tables.spend(conn, user_id, plot["cost"])
    conn.commit()
    conn.close()
    if not ok:
        return []
    if not garden.add_slot(user_id, now):
        conn = tables.connect()
        tables.earn(conn, user_id, plot["cost"])
        conn.commit()
        conn.close()
        return []
    events = [{"type": "bought", "item": "plot", "name": "밭 한 칸", "spent": plot["cost"]}]
    return events + garden_rpg.record(user_id, "plot", exp=GAIN["plot"], now=now)
