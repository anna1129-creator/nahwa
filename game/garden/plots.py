"""밭: 정원 화면에 줄 것 · 심기 · 물 주기 · 벌레 쫓기 · 영양제 · 뽑기 · 밭 넓히기"""
from datetime import datetime, timedelta

from game.garden import luck as dice
from game.garden import tables
from game.garden.exchange import can_make, coupons, points
from game.garden.rules import DAILY_SEEDS, FMT, KINDS, MAX_SLOTS, PEST_CHANCE, PEST_HP, SLOTS, START_SEEDS


def load(user_id, now=None):
    """정원 화면에 필요한 것 전부. 처음 온 사람에게는 씨앗을 주고, 하루에 한 번 씨앗을 더 준다."""
    now = now or datetime.now()
    today = now.strftime("%Y-%m-%d")
    conn = tables.connect()
    row = conn.execute("SELECT * FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    gift = 0
    if row is None:
        conn.execute("INSERT INTO garden_stats (user_id, seeds, gift_day) VALUES (?,?,?)", (user_id, START_SEEDS, today))
        gift = START_SEEDS
    elif row["gift_day"] != today:
        conn.execute("UPDATE garden_stats SET seeds = seeds + ?, gift_day = ? WHERE user_id=?", (DAILY_SEEDS, today, user_id))
        gift = DAILY_SEEDS
    conn.commit()
    stats = dict(conn.execute("SELECT * FROM garden_stats WHERE user_id=?", (user_id,)).fetchone())
    plots = [None] * tables.slot_count(stats)
    for r in conn.execute("SELECT * FROM garden_plots WHERE user_id=?", (user_id,)):
        if 0 <= r["slot"] < len(plots):
            step, left = tables.stage_of(r, now)
            plots[r["slot"]] = {"kind": r["kind"], "stage": step, "left": left, "pest": r["pest"]}
    conn.close()
    return {"seeds": stats["seeds"], "score": points(stats["score"], tables.made(stats)), "picked": stats["picked"],
            "gift": gift, "plots": plots,
            "coupons": coupons(stats["coupons_made"], stats["coupons_used"]),
            "can_make": can_make(stats["score"], tables.made(stats))}


def plant(user_id, slot, kind, now=None):
    """빈 칸에 씨앗을 심는다. 씨앗이 없거나 칸이 차 있으면 아무 일도 하지 않는다."""
    now = now or datetime.now()
    if kind not in KINDS:
        return False
    load(user_id, now)
    conn = tables.connect()
    stats = conn.execute("SELECT seeds, extra_slots FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    ok = 0 <= slot < tables.slot_count(stats) and stats["seeds"] > 0 and tables.plot_row(conn, user_id, slot) is None
    if ok:
        conn.execute("INSERT INTO garden_plots (user_id, slot, kind, planted_at) VALUES (?,?,?,?)",
                     (user_id, slot, kind, now.strftime(FMT)))
        conn.execute("UPDATE garden_stats SET seeds = seeds - 1 WHERE user_id=?", (user_id,))
        conn.commit()
    conn.close()
    return ok


def water(user_id, slot, now=None, pest_chance=None):
    """물 줄 때가 된 칸에만 물을 준다. 첫 물은 씨앗에, 두 번째 물은 새싹에 준다.
    벌레가 붙어 있으면 주지 않는다. 물을 주고 나면 가끔 벌레가 붙는다 (마을에 분수가 있으면 덜 붙는다: pest_chance)."""
    now = now or datetime.now()
    chance = PEST_CHANCE if pest_chance is None else pest_chance
    conn = tables.connect()
    r = tables.plot_row(conn, user_id, slot)
    step = tables.stage_of(r, now)[0] if r is not None else ""
    ok = step in ("water", "water2") and not r["pest"]
    if ok:
        column = "watered_at" if step == "water" else "watered2_at"
        pest = PEST_HP[r["kind"]] if dice.roll() < chance else 0
        conn.execute(f"UPDATE garden_plots SET {column}=?, pest=? WHERE id=?", (now.strftime(FMT), pest, r["id"]))
    conn.commit()
    conn.close()
    return ok


def shoo(user_id, slot):
    """칸에 붙은 벌레를 쫓는다. 벌레가 없으면 아무 일도 하지 않는다."""
    conn = tables.connect()
    r = tables.plot_row(conn, user_id, slot)
    ok = r is not None and r["pest"] > 0
    if ok:
        conn.execute("UPDATE garden_plots SET pest=0 WHERE id=?", (r["id"],))
        conn.commit()
    conn.close()
    return ok


def tonic(user_id, slot, now=None):
    """영양제: 자라는 중인 칸(씨앗 · 새싹 · 꽃봉오리)의 지금 단계를 바로 끝낸다. 기다리는 칸이 아니면 아무 일도 하지 않는다."""
    now = now or datetime.now()
    conn = tables.connect()
    r = tables.plot_row(conn, user_id, slot)
    step = tables.stage_of(r, now)[0] if r is not None else ""
    starts = {"seed": 0, "sprout": 1, "bud": 2}
    ok = step in starts
    if ok:
        column = ("planted_at", "watered_at", "watered2_at")[starts[step]]
        start = now - timedelta(minutes=KINDS[r["kind"]][1][starts[step]])
        conn.execute(f"UPDATE garden_plots SET {column}=? WHERE id=?", (start.strftime(FMT), r["id"]))
        conn.commit()
    conn.close()
    return ok


def harvest(user_id, slot, now=None, luck=1.0):
    """다 핀 꽃을 뽑아 꽃다발 통에 넣는다. 가끔 희귀 꽃이 나와 점수가 몇 배가 된다 (luck: 마을의 유리 온실).
    {"points": 받은 점수, "kind": 꽃 종류, "rare": 희귀 이름}을 돌려준다. 아직 안 폈거나 벌레가 있으면 점수 0."""
    now = now or datetime.now()
    conn = tables.connect()
    r = tables.plot_row(conn, user_id, slot)
    got = {"points": 0, "kind": None, "rare": ""}
    if r is not None and not r["pest"] and tables.stage_of(r, now)[0] == "bloom":
        rare, times = dice.rare(luck)
        gained = KINDS[r["kind"]][2] * times
        conn.execute("DELETE FROM garden_plots WHERE id=?", (r["id"],))
        conn.execute("UPDATE garden_stats SET score = score + ?, picked = picked + 1 WHERE user_id=?", (gained, user_id))
        conn.execute("INSERT INTO garden_picks (user_id, kind, picked_at, rare) VALUES (?,?,?,?)",
                     (user_id, r["kind"], now.strftime(FMT), rare))
        conn.commit()
        got = {"points": gained, "kind": r["kind"], "rare": rare}
    conn.close()
    return got


def pick(user_id, slot, now=None):
    """다 핀 꽃을 뽑아 꽃다발 통에 넣고, 받은 점수를 돌려준다. 아직 안 폈으면 0."""
    return harvest(user_id, slot, now)["points"]


def add_slot(user_id, now=None):
    """밭을 한 칸 넓힌다. 이미 MAX_SLOTS 칸이면 False"""
    load(user_id, now)
    conn = tables.connect()
    cur = conn.execute("UPDATE garden_stats SET extra_slots = extra_slots + 1 WHERE user_id=? AND extra_slots < ?",
                       (user_id, MAX_SLOTS - SLOTS))
    conn.commit()
    conn.close()
    return cur.rowcount == 1
