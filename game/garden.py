"""
나화몬 정원 (작은 게임)
씨앗 심기 → 1단계 기다리기 → 물 주기 → 2단계 기다리기 → 물 주기 → 3단계 기다리기 → 다 핀 꽃을 뽑아 꽃다발 통에 넣으면 점수
시간은 전부 서버 시각으로 잰다 (폰 시계를 바꿔도 빨리 자라지 않게)
"""
from datetime import datetime, timedelta
import math
import random
from db import storage

FMT = "%Y-%m-%d %H:%M:%S"
SLOTS = 6            # 처음 밭 칸 수
MAX_SLOTS = 12       # 마을에서 밭을 넓히면 여기까지 늘어난다
START_SEEDS = 6      # 처음 받는 씨앗
DAILY_SEEDS = 2      # 하루에 한 번 정원에 오면 받는 씨앗 (게시판이 생기면 글·답글로 받게 바꿀 것)
COUPON_EVERY = 100   # 점수 100점을 뽑기 쿠폰(포춘쿠키 하나 더)이나 테스트 티켓(심리테스트 한 번) 한 장으로 바꿀 수 있다. 쿠폰은 나중에 게시판에서도 쓸 것

# 꽃 종류: (이름, 1·2·3단계에 기다리는 분, 점수). 오래 걸리는 꽃일수록 점수가 높다
KINDS = {
    "daisy": ("데이지", (5, 20, 60), 5),             # 5분 → 20분 → 1시간
    "tulip": ("튤립", (30, 360, 1440), 25),          # 30분 → 6시간 → 하루
    "rose": ("장미", (360, 1440, 4320), 70),         # 6시간 → 하루 → 3일
    "sunflower": ("해바라기", (120, 720, 2880), 45),  # 2시간 → 12시간 → 2일 (정원사 3레벨부터 심을 수 있다)
}

PEST_CHANCE = 0.25   # 물을 줄 때 벌레가 붙을 확률. 벌레가 있으면 쫓기 전까지 물도 못 주고 뽑지도 못한다
PEST_HP = {"daisy": 3, "tulip": 4, "sunflower": 5, "rose": 6}   # 벌레를 쫓으려면 몇 번 눌러야 하나 (오래 걸리는 꽃일수록 질긴 벌레)
RARES = (("rainbow", 0.03, 3), ("shiny", 0.12, 2))             # 뽑을 때 가끔 나오는 희귀 꽃: (이름, 나올 확률, 점수 배수)
RARE_NAMES = {"": "", "shiny": "빛나는", "rainbow": "무지개"}

roll = random.random  # 0 이상 1 미만의 운. 테스트에서는 정해 둔 값으로 바꿔 끼운다


def stage(kind, planted_at, watered_at, watered2_at, now):
    """지금 단계와 다음 단계까지 남은 초를 돌려준다.
    seed: 1단계를 기다리는 씨앗 / water: 첫 물을 줄 수 있음
    sprout: 2단계를 기다리는 새싹 / water2: 두 번째 물을 줄 수 있음
    bud: 3단계를 기다리는 꽃봉오리 / bloom: 다 핌"""
    waits = KINDS[kind][1]
    if watered_at is None:
        start, minutes, waiting, done = planted_at, waits[0], "seed", "water"
    elif watered2_at is None:
        start, minutes, waiting, done = watered_at, waits[1], "sprout", "water2"
    else:
        start, minutes, waiting, done = watered2_at, waits[2], "bud", "bloom"
    left = (start + timedelta(minutes=minutes) - now).total_seconds()
    if left > 0:
        return (waiting, math.ceil(left))
    return (done, 0)


def clock(seconds):
    """남은 초를 3:12, 1:02:05, 2일 5시간 처럼 보여 준다"""
    d, rest = divmod(seconds, 86400)
    h, rest = divmod(rest, 3600)
    m, s = divmod(rest, 60)
    if d:
        if h:
            return f"{d}일 {h}시간"
        return f"{d}일"
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def wait_text(minutes):
    """기다리는 분을 5분, 6시간, 하루, 3일 처럼 짧게 적는다"""
    if minutes < 60:
        return f"{minutes}분"
    if minutes < 1440:
        return f"{minutes // 60}시간"
    if minutes == 1440:
        return "하루"
    return f"{minutes // 1440}일"


def points(score, made):
    """지금 가진 점수. 꽃으로 쌓은 점수에서 쿠폰·티켓으로 바꾼 만큼(한 장에 100점)을 뺀다. made 는 바꾼 장수"""
    return score - made * COUPON_EVERY


def can_make(score, made):
    """쿠폰이나 티켓 한 장으로 바꿀 만큼 점수가 모였나"""
    return points(score, made) >= COUPON_EVERY


def coupons(made, used):
    """쓸 수 있는 뽑기 쿠폰 수. 바꾼 것에서 쓴 것을 뺀다."""
    return max(0, made - used)


def _connect():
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


def _made(row):
    """쿠폰과 티켓으로 바꾼 장수를 합친 것"""
    return row["coupons_made"] + row["tickets_made"]


def slot_count(stats):
    """이 사람의 밭 칸 수 (처음 여섯 칸 + 마을에서 넓힌 칸)"""
    return min(MAX_SLOTS, SLOTS + (stats["extra_slots"] if stats is not None else 0))


def _to_time(text):
    if text is None:
        return None
    return datetime.strptime(text, FMT)


def _plot(conn, user_id, slot):
    return conn.execute("SELECT * FROM garden_plots WHERE user_id=? AND slot=?", (user_id, slot)).fetchone()


def _stage_of(row, now):
    return stage(row["kind"], _to_time(row["planted_at"]), _to_time(row["watered_at"]), _to_time(row["watered2_at"]), now)


def load(user_id, now=None):
    """정원 화면에 필요한 것 전부. 처음 온 사람에게는 씨앗을 주고, 하루에 한 번 씨앗을 더 준다."""
    now = now or datetime.now()
    today = now.strftime("%Y-%m-%d")
    conn = _connect()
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
    plots = [None] * slot_count(stats)
    for r in conn.execute("SELECT * FROM garden_plots WHERE user_id=?", (user_id,)):
        if 0 <= r["slot"] < len(plots):
            step, left = _stage_of(r, now)
            plots[r["slot"]] = {"kind": r["kind"], "stage": step, "left": left, "pest": r["pest"]}
    conn.close()
    return {"seeds": stats["seeds"], "score": points(stats["score"], _made(stats)), "picked": stats["picked"],
            "gift": gift, "plots": plots,
            "coupons": coupons(stats["coupons_made"], stats["coupons_used"]),
            "can_make": can_make(stats["score"], _made(stats))}


def score(user_id):
    """지금 가진 점수만 본다. load 와 달리 씨앗을 주지 않는다 (나화몬 방에서 점수만 보여 줄 때 씀)."""
    conn = _connect()
    row = conn.execute("SELECT score, coupons_made, tickets_made FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return 0
    return points(row["score"], _made(row))


def seeds(user_id):
    """지금 가진 씨앗 수만 본다. load 와 달리 씨앗을 주지 않는다 (모든 화면의 머리글에서 씀).
    정원에 한 번도 안 온 사람은 처음 오면 받을 씨앗 수를 보여 준다."""
    conn = _connect()
    row = conn.execute("SELECT seeds FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return START_SEEDS
    return row["seeds"]


def picks(user_id):
    """꽃다발 통에 든 꽃. 최근에 딴 것부터 (종류, 딴 시각) 목록과, 기록이 생기기 전에 딴 꽃 수를 돌려준다."""
    conn = _connect()
    rows = conn.execute("SELECT kind, picked_at FROM garden_picks WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()
    stats = conn.execute("SELECT picked FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    found = [(r["kind"], _to_time(r["picked_at"])) for r in rows if r["kind"] in KINDS]
    total = stats["picked"] if stats is not None else 0
    return found, max(0, total - len(rows))


def coupon_count(user_id):
    """쓸 수 있는 뽑기 쿠폰 수 (포춘쿠키 화면에서 씀). load 와 달리 씨앗을 주지 않는다."""
    conn = _connect()
    row = conn.execute("SELECT coupons_made, coupons_used FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return 0
    return coupons(row["coupons_made"], row["coupons_used"])


def _exchange(user_id, column):
    """점수 100점을 쿠폰(coupons_made)이나 티켓(tickets_made) 한 장으로 바꾼다. 점수가 모자라면 아무 일도 하지 않는다."""
    conn = _connect()
    row = conn.execute("SELECT score, coupons_made, tickets_made FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    ok = row is not None and can_make(row["score"], _made(row))
    if ok:
        conn.execute(f"UPDATE garden_stats SET {column} = {column} + 1 WHERE user_id=?", (user_id,))
        conn.commit()
    conn.close()
    return ok


def add_seeds(user_id, count, now=None):
    """씨앗을 더한다 (마을 씨앗 가게 · 부탁 선물). 정원에 처음 온 사람이면 정원부터 만든다"""
    load(user_id, now)
    conn = _connect()
    conn.execute("UPDATE garden_stats SET seeds = seeds + ? WHERE user_id=?", (count, user_id))
    conn.commit()
    conn.close()


def add_slot(user_id, now=None):
    """밭을 한 칸 넓힌다. 이미 MAX_SLOTS 칸이면 False"""
    load(user_id, now)
    conn = _connect()
    cur = conn.execute("UPDATE garden_stats SET extra_slots = extra_slots + 1 WHERE user_id=? AND extra_slots < ?",
                       (user_id, MAX_SLOTS - SLOTS))
    conn.commit()
    conn.close()
    return cur.rowcount == 1


def make_coupon(user_id):
    """점수 100점을 뽑기 쿠폰 한 장으로 바꾼다."""
    return _exchange(user_id, "coupons_made")


def make_ticket(user_id):
    """점수 100점을 테스트 티켓 한 장으로 바꾼다."""
    return _exchange(user_id, "tickets_made")


def tickets_made(user_id):
    """정원에서 바꾼 테스트 티켓 수 (쓴 수는 quiz.py 가 센다)"""
    conn = _connect()
    row = conn.execute("SELECT tickets_made FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return 0
    return row["tickets_made"]


def use_coupon(user_id, now=None):
    """뽑기 쿠폰 한 장을 쓴다. 오늘 쿠폰으로 연 것이 몇 번째인지 돌려준다. 쿠폰이 없으면 0."""
    now = now or datetime.now()
    today = now.strftime("%Y-%m-%d")
    conn = _connect()
    row = conn.execute("SELECT * FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    count = 0
    if row is not None and coupons(row["coupons_made"], row["coupons_used"]) > 0:
        count = 1
        if row["coupon_day"] == today:
            count = row["coupon_today"] + 1
        conn.execute("UPDATE garden_stats SET coupons_used = coupons_used + 1, coupon_day = ?, coupon_today = ? WHERE user_id=?",
                     (today, count, user_id))
        conn.commit()
    conn.close()
    return count


def extra_today(user_id, now=None):
    """오늘 쿠폰으로 더 연 수. 날이 바뀌면 0 으로 돌아간다."""
    now = now or datetime.now()
    conn = _connect()
    row = conn.execute("SELECT coupon_day, coupon_today FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None or row["coupon_day"] != now.strftime("%Y-%m-%d"):
        return 0
    return row["coupon_today"]


def plant(user_id, slot, kind, now=None):
    """빈 칸에 씨앗을 심는다. 씨앗이 없거나 칸이 차 있으면 아무 일도 하지 않는다."""
    now = now or datetime.now()
    if kind not in KINDS:
        return False
    load(user_id, now)
    conn = _connect()
    stats = conn.execute("SELECT seeds, extra_slots FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    ok = 0 <= slot < slot_count(stats) and stats["seeds"] > 0 and _plot(conn, user_id, slot) is None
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
    conn = _connect()
    r = _plot(conn, user_id, slot)
    step = _stage_of(r, now)[0] if r is not None else ""
    ok = step in ("water", "water2") and not r["pest"]
    if ok:
        column = "watered_at" if step == "water" else "watered2_at"
        pest = PEST_HP[r["kind"]] if roll() < chance else 0
        conn.execute(f"UPDATE garden_plots SET {column}=?, pest=? WHERE id=?", (now.strftime(FMT), pest, r["id"]))
    conn.commit()
    conn.close()
    return ok


def shoo(user_id, slot):
    """칸에 붙은 벌레를 쫓는다. 벌레가 없으면 아무 일도 하지 않는다."""
    conn = _connect()
    r = _plot(conn, user_id, slot)
    ok = r is not None and r["pest"] > 0
    if ok:
        conn.execute("UPDATE garden_plots SET pest=0 WHERE id=?", (r["id"],))
        conn.commit()
    conn.close()
    return ok


def tonic(user_id, slot, now=None):
    """영양제: 자라는 중인 칸(씨앗 · 새싹 · 꽃봉오리)의 지금 단계를 바로 끝낸다. 기다리는 칸이 아니면 아무 일도 하지 않는다."""
    now = now or datetime.now()
    conn = _connect()
    r = _plot(conn, user_id, slot)
    step = _stage_of(r, now)[0] if r is not None else ""
    starts = {"seed": 0, "sprout": 1, "bud": 2}
    ok = step in starts
    if ok:
        column = ("planted_at", "watered_at", "watered2_at")[starts[step]]
        start = now - timedelta(minutes=KINDS[r["kind"]][1][starts[step]])
        conn.execute(f"UPDATE garden_plots SET {column}=? WHERE id=?", (start.strftime(FMT), r["id"]))
        conn.commit()
    conn.close()
    return ok


def _rare(luck=1.0):
    """뽑을 때 운을 굴려 (희귀 이름, 점수 배수)를 돌려준다. 보통 꽃이면 ("", 1). luck 은 희귀 꽃이 나올 확률에 곱하는 수 (마을의 유리 온실)"""
    dice = roll()
    edge = 0
    for name, chance, times in RARES:
        edge += chance * luck
        if dice < edge:
            return name, times
    return "", 1


def harvest(user_id, slot, now=None, luck=1.0):
    """다 핀 꽃을 뽑아 꽃다발 통에 넣는다. 가끔 희귀 꽃이 나와 점수가 몇 배가 된다.
    {"points": 받은 점수, "kind": 꽃 종류, "rare": 희귀 이름}을 돌려준다. 아직 안 폈거나 벌레가 있으면 점수 0."""
    now = now or datetime.now()
    conn = _connect()
    r = _plot(conn, user_id, slot)
    got = {"points": 0, "kind": None, "rare": ""}
    if r is not None and not r["pest"] and _stage_of(r, now)[0] == "bloom":
        rare, times = _rare(luck)
        points = KINDS[r["kind"]][2] * times
        conn.execute("DELETE FROM garden_plots WHERE id=?", (r["id"],))
        conn.execute("UPDATE garden_stats SET score = score + ?, picked = picked + 1 WHERE user_id=?", (points, user_id))
        conn.execute("INSERT INTO garden_picks (user_id, kind, picked_at, rare) VALUES (?,?,?,?)",
                     (user_id, r["kind"], now.strftime(FMT), rare))
        conn.commit()
        got = {"points": points, "kind": r["kind"], "rare": rare}
    conn.close()
    return got


def pick(user_id, slot, now=None):
    """다 핀 꽃을 뽑아 꽃다발 통에 넣고, 받은 점수를 돌려준다. 아직 안 폈으면 0."""
    return harvest(user_id, slot, now)["points"]


def pick_log(user_id):
    """꽃다발 통에 든 꽃을 최근에 딴 것부터 [{"kind", "when", "rare"}] 로 돌려준다 (희귀 꽃까지 보여 줄 때 씀)."""
    conn = _connect()
    rows = conn.execute("SELECT kind, picked_at, rare FROM garden_picks WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()
    conn.close()
    return [{"kind": r["kind"], "when": _to_time(r["picked_at"]), "rare": r["rare"]} for r in rows if r["kind"] in KINDS]


def dex(user_id):
    """도감: 한 번이라도 딴 (꽃 종류, 희귀 이름) 묶음"""
    conn = _connect()
    rows = conn.execute("SELECT DISTINCT kind, rare FROM garden_picks WHERE user_id=?", (user_id,)).fetchall()
    conn.close()
    return {(r["kind"], r["rare"]) for r in rows if r["kind"] in KINDS}
