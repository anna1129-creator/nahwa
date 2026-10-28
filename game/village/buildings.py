"""건물: 짓기 · 레벨 올리기 · 다 지은 건물 열기 · 영양제로 바로 끝내기 · 꿀벌집 꿀 · 분수와 온실 효과"""
from datetime import datetime, timedelta
import math

from game import garden_rpg
from game.village import tables
from game.village.rules import BUILDINGS, FOUNTAIN_PEST, GAIN, GREENHOUSE_LUCK, HIVE_CAP, HIVE_EVERY, HIVE_HONEY, VILLAGERS


def status(row, now):
    """건물 상태. empty: 빈 터 / building: 짓는 중 / upgrading: 레벨 올리는 중 / ready: 다 돼서 눌러 열기만 남음 / done: 쓰는 중"""
    if row is None:
        return "empty"
    end = tables.parse_time(row["work_end"])
    if end is None:
        return "done"
    if end > now:
        return "upgrading" if row["opened"] else "building"
    return "ready"


def opened(rows, kind):
    """그 건물을 다 지어서 열어 봤는지"""
    row = rows.get(kind)
    return row is not None and row["opened"] == 1


def hive(row, now):
    """꿀벌집에 쌓인 횟수와 다음 꿀까지 남은 초. 아직 다 짓지 않았으면 (0, 0)"""
    if row is None or not row["opened"] or row["made_at"] is None:
        return 0, 0
    every = HIVE_EVERY * 60
    passed = max(0.0, (now - tables.parse_time(row["made_at"])).total_seconds())
    batches = min(HIVE_CAP, int(passed // every))
    left = 0 if batches >= HIVE_CAP else math.ceil(every - passed % every)
    return batches, left


def present(rows):
    """마을에 사는 나화몬들 (나화몬 · 나와몬 + 집을 다 지어 이사 온 이웃)"""
    who = ["nahwa", "nawa"]
    for kind, spec in BUILDINGS.items():
        if "who" in spec and opened(rows, kind):
            who.append(spec["who"])
    return who


def pest_chance(user_id):
    """물을 줄 때 벌레가 붙을 확률. 분수를 다 지었으면 낮아진다 (없으면 None: 정원 기본값)"""
    conn = tables.connect()
    rows = tables.buildings_of(conn, user_id)
    conn.close()
    return FOUNTAIN_PEST if opened(rows, "fountain") else None


def luck(user_id):
    """희귀 꽃 확률에 곱하는 수. 온실을 다 지었으면 커진다"""
    conn = tables.connect()
    rows = tables.buildings_of(conn, user_id)
    conn.close()
    return GREENHOUSE_LUCK if opened(rows, "greenhouse") else 1.0


def build(user_id, kind, now=None):
    """빈 터에 건물을 짓기 시작한다. 레벨이 모자라거나 꿀이 모자라면 아무 일도 하지 않는다"""
    now = now or datetime.now()
    spec = BUILDINGS.get(kind)
    if spec is None or garden_rpg.level(user_id, now) < spec["level"]:
        return []
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    ok = kind not in tables.buildings_of(conn, user_id) and tables.spend(conn, user_id, spec["cost"])
    if ok:
        conn.execute("INSERT INTO village_buildings (user_id, kind, work_end) VALUES (?,?,?)",
                     (user_id, kind, tables.time_text(now + timedelta(minutes=spec["minutes"]))))
    conn.commit()
    conn.close()
    return [{"type": "built", "kind": kind, "name": spec["name"], "spent": spec["cost"]}] if ok else []


def upgrade(user_id, kind, now=None):
    """다 지은 건물의 레벨을 올리기 시작한다 (공방은 만드는 중이 아닐 때만)"""
    now = now or datetime.now()
    spec = BUILDINGS.get(kind)
    if spec is None:
        return []
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    row = tables.buildings_of(conn, user_id).get(kind)
    events = []
    if status(row, now) == "done" and row["level"] <= len(spec["ups"]) and row["job"] is None:
        cost, minutes = spec["ups"][row["level"] - 1]
        if tables.spend(conn, user_id, cost):
            conn.execute("UPDATE village_buildings SET work_end=? WHERE user_id=? AND kind=?",
                         (tables.time_text(now + timedelta(minutes=minutes)), user_id, kind))
            events = [{"type": "upgrading", "kind": kind, "name": spec["name"], "level": row["level"] + 1, "spent": cost}]
    conn.commit()
    conn.close()
    return events


def open_building(user_id, kind, now=None):
    """다 지은 건물(또는 레벨 올리기가 끝난 건물)을 눌러 연다. 이웃 집이면 이웃이 이사 오고 부탁 칸이 는다"""
    now = now or datetime.now()
    spec = BUILDINGS.get(kind)
    if spec is None:
        return []
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    row = tables.buildings_of(conn, user_id).get(kind)
    events, exp = [], 0
    if status(row, now) == "ready" and not row["opened"]:
        conn.execute("UPDATE village_buildings SET opened=1, work_end=NULL, made_at=? WHERE user_id=? AND kind=?",
                     (tables.time_text(now), user_id, kind))
        events.append({"type": "opened", "kind": kind, "name": spec["name"], "level": 1})
        exp = GAIN["open"]
        if "who" in spec:
            slot = conn.execute("SELECT COALESCE(MAX(slot), -1) + 1 AS n FROM village_orders WHERE user_id=?", (user_id,)).fetchone()["n"]
            conn.execute("INSERT INTO village_orders (user_id, slot, ready_at) VALUES (?,?,?)", (user_id, slot, tables.time_text(now)))
            events.append({"type": "movein", "who": spec["who"], "name": VILLAGERS[spec["who"]]})
            exp = GAIN["house"]
    elif status(row, now) == "ready":
        if kind == "hive":
            # 레벨이 오르기 전까지 모은 꿀은 그 레벨 값으로 먼저 담아 둔다
            batches, _ = hive(row, now)
            if batches:
                tables.earn(conn, user_id, batches * HIVE_HONEY[row["level"] - 1])
                events.append({"type": "honey", "amount": batches * HIVE_HONEY[row["level"] - 1]})
            conn.execute("UPDATE village_buildings SET made_at=? WHERE user_id=? AND kind=?", (tables.time_text(now), user_id, kind))
        conn.execute("UPDATE village_buildings SET level = level + 1, work_end=NULL WHERE user_id=? AND kind=?", (user_id, kind))
        events.append({"type": "opened", "kind": kind, "name": spec["name"], "level": row["level"] + 1})
        exp = GAIN["upgrade"]
    conn.commit()
    conn.close()
    if exp:
        events += garden_rpg.record(user_id, "build", exp=exp, now=now)
    return events


def rush(user_id, kind, now=None):
    """영양제 하나로 짓기 · 레벨 올리기 · 공방 일을 바로 끝낸다"""
    now = now or datetime.now()
    if kind not in BUILDINGS or garden_rpg.tonics(user_id) <= 0:
        return []
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    row = tables.buildings_of(conn, user_id).get(kind)
    state = status(row, now)
    done = False
    if state in ("building", "upgrading"):
        conn.execute("UPDATE village_buildings SET work_end=? WHERE user_id=? AND kind=?", (tables.time_text(now), user_id, kind))
        done = True
    elif state == "done" and row["job"] is not None and tables.parse_time(row["job_end"]) > now:
        conn.execute("UPDATE village_buildings SET job_end=? WHERE user_id=? AND kind=?", (tables.time_text(now), user_id, kind))
        done = True
    conn.commit()
    conn.close()
    if done and garden_rpg.use_tonic(user_id):
        return [{"type": "rush", "kind": kind, "name": BUILDINGS[kind]["name"]}]
    return []


def collect(user_id, now=None):
    """꿀벌집에 모인 꿀을 가져간다"""
    now = now or datetime.now()
    conn = tables.connect()
    tables.ensure(conn, user_id, now)
    row = tables.buildings_of(conn, user_id).get("hive")
    batches, _ = hive(row, now)
    events = []
    if batches:
        got = batches * HIVE_HONEY[row["level"] - 1]
        made = now if batches >= HIVE_CAP else tables.parse_time(row["made_at"]) + timedelta(minutes=HIVE_EVERY * batches)
        conn.execute("UPDATE village_buildings SET made_at=? WHERE user_id=? AND kind='hive'", (tables.time_text(made), user_id))
        tables.earn(conn, user_id, got)
        events = [{"type": "honey", "amount": got}]
    conn.commit()
    conn.close()
    if batches:
        events += garden_rpg.record(user_id, "collect", exp=batches, now=now)
    return events
