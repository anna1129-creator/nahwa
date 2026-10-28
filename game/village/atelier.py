"""꽃 공방: 창고의 꽃으로 토너 · 크림 · 오일 · 틴트 · 향수를 만들고, 다 되면 꺼내 창고에 넣는다"""
from datetime import datetime, timedelta

from game import garden, garden_rpg
from game.village import tables
from game.village.buildings import status
from game.village.rules import ATELIER_SPEED, RECIPES


def flowers(level):
    """이 레벨에서 심을 수 있는 꽃"""
    return [kind for kind in garden.KINDS if level >= garden_rpg.UNLOCK.get(kind, 1)]


def products(level, rows):
    """지금 공방에서 만들 수 있는 것 (공방을 다 지었고, 공방 레벨과 재료 꽃이 맞는 것)"""
    atelier = rows.get("atelier")
    if atelier is None or not atelier["opened"]:
        return []
    can = flowers(level)
    return [rid for rid, spec in RECIPES.items()
            if atelier["level"] >= spec["atelier"] and all(f in can for f in spec["needs"])]


def craft(user_id, recipe, now=None):
    """공방에서 만들기 시작한다. 재료 꽃은 창고에서 바로 꺼낸다"""
    now = now or datetime.now()
    spec = RECIPES.get(recipe)
    if spec is None:
        return []
    level = garden_rpg.level(user_id, now)
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    rows = tables.buildings_of(conn, user_id)
    row = rows.get("atelier")
    ok = (status(row, now) == "done" and row["job"] is None and recipe in products(level, rows)
          and tables.take_items(conn, user_id, spec["needs"]))
    if ok:
        minutes = spec["minutes"] * ATELIER_SPEED[row["level"] - 1]
        conn.execute("UPDATE village_buildings SET job=?, job_end=? WHERE user_id=? AND kind='atelier'",
                     (recipe, tables.time_text(now + timedelta(minutes=minutes)), user_id))
    conn.commit()
    conn.close()
    return [{"type": "crafting", "recipe": recipe, "name": spec["name"]}] if ok else []


def take(user_id, now=None):
    """공방에서 다 만든 것을 꺼내 창고에 넣는다"""
    now = now or datetime.now()
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    row = tables.buildings_of(conn, user_id).get("atelier")
    recipe = row["job"] if row is not None else None
    ok = recipe in RECIPES and tables.parse_time(row["job_end"]) <= now
    if ok:
        conn.execute("UPDATE village_buildings SET job=NULL, job_end=NULL WHERE user_id=? AND kind='atelier'", (user_id,))
        tables.add_items(conn, user_id, recipe, 1)
    conn.commit()
    conn.close()
    if not ok:
        return []
    events = [{"type": "crafted", "recipe": recipe, "name": RECIPES[recipe]["name"]}]
    return events + garden_rpg.record(user_id, "craft", exp=RECIPES[recipe]["value"] // 6, now=now)
