"""마을 화면에 줄 것 전부: 건물 · 레시피 · 창고 · 부탁 · 이웃 · 꾸미기 · 밭 칸 · 가게 · 효과"""
from datetime import datetime

from game import garden, garden_rpg
from game.village import tables
from game.village.atelier import products
from game.village.buildings import hive, opened, present, status
from game.village.decor import bonus, cozy, with_bonus
from game.village.orders import fill_orders, parse_wants
from game.village.rules import (
    ATELIER_SPEED, BUILDINGS, COZY_MAX, DECOR, FOUNTAIN_PEST, GREENHOUSE_LUCK, HIVE_CAP, HIVE_EVERY, HIVE_HONEY,
    RECIPES, SEED_DAILY, SEED_PRICE, SPOTS, VILLAGERS, item_name, item_value, sell_price,
)
from game.village.shop import next_plot, seeds_bought


def _needs(needs, have):
    return [{"item": item, "name": item_name(item), "count": count, "have": have.get(item, 0)} for item, count in needs.items()]


def _building(kind, spec, row, level, now):
    """건물 한 채"""
    state = status(row, now)
    lv = row["level"] if row is not None else 0
    top = 1 + len(spec["ups"])
    up = spec["ups"][lv - 1] if row is not None and lv < top else None
    item = {
        "kind": kind, "name": spec["name"], "about": spec["about"], "state": state, "level": lv, "max": top,
        "opened": bool(row is not None and row["opened"]),
        "cost": spec["cost"], "time": garden.wait_text(spec["minutes"]), "unlock": spec["level"], "locked": level < spec["level"],
        "left": 0, "total": 0, "who": spec.get("who"),
        "next": {"cost": up[0], "time": garden.wait_text(up[1])} if up else None,
        "hive": None, "job": None,
    }
    if state in ("building", "upgrading"):
        item["left"] = tables.seconds_left(tables.parse_time(row["work_end"]), now)
        item["total"] = (spec["minutes"] if state == "building" else spec["ups"][lv - 1][1]) * 60
    if kind == "hive" and row is not None and row["opened"]:
        ready, wait = hive(row, now)
        item["hive"] = {"ready": ready, "cap": HIVE_CAP, "per": HIVE_HONEY[lv - 1], "left": wait, "every": HIVE_EVERY * 60}
    if kind == "atelier" and row is not None and row["job"] in RECIPES:
        job = RECIPES[row["job"]]
        item["job"] = {"recipe": row["job"], "name": job["name"], "left": tables.seconds_left(tables.parse_time(row["job_end"]), now),
                       "total": round(job["minutes"] * ATELIER_SPEED[lv - 1] * 60)}
    return item


def _recipes(level, rows, have):
    made = products(level, rows)
    atelier = rows.get("atelier")
    speed = ATELIER_SPEED[(atelier["level"] if atelier else 1) - 1]
    return [{"id": rid, "name": spec["name"], "needs": _needs(spec["needs"], have),
             "time": garden.wait_text(round(spec["minutes"] * speed)),
             "value": spec["value"], "atelier": spec["atelier"], "open": rid in made,
             "can": rid in made and all(have.get(i, 0) >= c for i, c in spec["needs"].items())}
            for rid, spec in RECIPES.items()]


def _order(o, have, cozy_now, now):
    wants = parse_wants(o["wants"])
    return {
        "slot": o["slot"], "who": o["who"], "name": VILLAGERS.get(o["who"], ""), "wants": _needs(wants, have),
        "honey": with_bonus(o["honey"], cozy_now), "exp": o["exp"], "gift": o["gift"],
        "ready": bool(wants), "left": 0 if wants else tables.seconds_left(tables.parse_time(o["ready_at"]), now),
        "can": bool(wants) and all(have.get(i, 0) >= c for i, c in wants.items()),
    }


def _items(have):
    """창고: 꽃 먼저, 값이 싼 것부터"""
    order = sorted(have.items(), key=lambda p: (p[0] not in garden.KINDS, item_value(p[0])))
    return [{"item": item, "name": item_name(item), "count": count, "sell": sell_price(item),
             "kind": "flower" if item in garden.KINDS else "product"} for item, count in order]


def _decor(placed, level, cozy_now):
    return {
        "spots": [{"spot": spot, "kind": placed.get(spot), "name": DECOR[placed[spot]]["name"] if placed.get(spot) in DECOR else ""}
                  for spot in range(SPOTS)],
        "kinds": [{"id": did, "name": spec["name"], "cost": spec["cost"], "cozy": spec["cozy"], "unlock": spec["level"],
                   "locked": level < spec["level"]} for did, spec in DECOR.items()],
        "cozy": cozy_now,
        "bonus": bonus(cozy_now),
        "max": COZY_MAX,
    }


def state(user_id, plots=None, now=None):
    """마을 화면에 필요한 것 전부. 올 때가 된 부탁도 여기서 채운다. plots 는 지금 밭 칸 수 (모르면 정원에서 읽는다)"""
    now = now or datetime.now()
    level = garden_rpg.level(user_id, now)
    if plots is None:
        plots = len(garden.load(user_id, now)["plots"])
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    rows = tables.buildings_of(conn, user_id)
    fill_orders(conn, user_id, now, level, rows)
    conn.commit()
    have = tables.items_of(conn, user_id)
    cozy_now = cozy(conn, user_id)
    me = conn.execute("SELECT * FROM village WHERE user_id=?", (user_id,)).fetchone()
    orders = conn.execute("SELECT * FROM village_orders WHERE user_id=? ORDER BY slot", (user_id,)).fetchall()
    placed = {r["spot"]: r["kind"] for r in conn.execute("SELECT spot, kind FROM village_decor WHERE user_id=?", (user_id,))}
    conn.close()

    return {
        "honey": me["honey"],
        "buildings": [_building(kind, spec, rows.get(kind), level, now) for kind, spec in BUILDINGS.items()],
        "recipes": _recipes(level, rows, have),
        "items": _items(have),
        "orders": [_order(o, have, cozy_now, now) for o in orders],
        "villagers": [{"id": who, "name": VILLAGERS[who]} for who in present(rows)],
        "decor": _decor(placed, level, cozy_now),
        "plots": {"have": plots, "max": garden.MAX_SLOTS, "next": next_plot(plots, level)},
        "shop": {"seed_price": SEED_PRICE, "seed_left": SEED_DAILY - seeds_bought(me, now)},
        "effects": {"pest": round((FOUNTAIN_PEST if opened(rows, "fountain") else garden.PEST_CHANCE) * 100),
                    "luck": GREENHOUSE_LUCK if opened(rows, "greenhouse") else 1.0},
    }
