"""
나화몬 정원 RPG: 정원사 레벨 · 오늘의 퀘스트 · 영양제 · 도감
밭에서 일어나는 일(심기 · 물 · 뽑기 · 벌레)은 game/garden/ 이 맡고, 여기서는 그 위에 쌓이는 성장을 맡는다
"""
from datetime import datetime
import random
from game import garden
from db import storage

GAIN = {"plant": 4, "water": 3, "shoo": 6}   # 할 때마다 받는 경험치 (뽑기는 꽃 점수에 따라 pick_exp)
LEVEL_SEEDS = 2                               # 레벨이 오를 때마다 받는 씨앗. 짝수 레벨에는 영양제도 하나
START_TONICS = 1                              # 처음 받는 영양제
DROP_TONIC = 0.35                             # 벌레를 쫓으면 영양제가 떨어질 확률
TITLES = ((1, "씨앗 정원사"), (2, "새싹 정원사"), (4, "꽃봉오리 정원사"), (6, "꽃밭 정원사"), (9, "꽃의 마법사"), (12, "전설의 정원사"))
UNLOCK = {"sunflower": 3}                     # 정원사 레벨이 이만큼 되어야 심을 수 있는 꽃

# 오늘의 퀘스트: (이름, 보여 줄 말, 채울 횟수, 보상). 넷을 다 받으면 보물상자가 열린다
QUESTS = (
    ("water", "물 3번 주기", 3, {"seeds": 1, "exp": 10}),
    ("plant", "씨앗 2개 심기", 2, {"exp": 15}),
    ("pick", "꽃 1송이 뽑기", 1, {"tonics": 1}),
    ("deliver", "이웃 부탁 1개 들어주기", 1, {"seeds": 1, "exp": 10}),
)
QUEST_IDS = tuple(q[0] for q in QUESTS)
CHEST = {"seeds": 2, "exp": 20}
CHEST_TONIC = 0.4                             # 보물상자에서 영양제가 하나 더 나올 확률

roll = random.random  # 0 이상 1 미만의 운. 테스트에서는 정해 둔 값으로 바꿔 끼운다


def need(level):
    """이 레벨에서 다음 레벨까지 모아야 하는 경험치"""
    return 20 + 15 * (level - 1)


def level_of(exp):
    """쌓인 경험치로 (레벨, 이번 레벨에서 모은 경험치, 다음 레벨까지 필요한 경험치)를 돌려준다"""
    level = 1
    while exp >= need(level):
        exp -= need(level)
        level += 1
    return level, exp, need(level)


def title(level):
    """레벨에 맞는 칭호"""
    name = TITLES[0][1]
    for at, text in TITLES:
        if level >= at:
            name = text
    return name


def pick_exp(points):
    """꽃을 뽑으면 받는 경험치. 점수가 큰 꽃(희귀 꽃 포함)일수록 많이 받는다"""
    return points // 2 + 5


def _connect():
    conn = storage.connect()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS garden_rpg(
        user_id INTEGER PRIMARY KEY,
        exp INTEGER NOT NULL DEFAULT 0,
        tonics INTEGER NOT NULL DEFAULT 0,
        quest_day TEXT,
        q_water INTEGER NOT NULL DEFAULT 0,
        q_plant INTEGER NOT NULL DEFAULT 0,
        q_pick INTEGER NOT NULL DEFAULT 0,
        q_deliver INTEGER NOT NULL DEFAULT 0,
        q_claimed TEXT NOT NULL DEFAULT ''
    )""")
    # 마을 부탁 퀘스트가 생기기 전에 만들어진 표에도 칸을 붙인다
    if "q_deliver" not in [c[1] for c in conn.execute("PRAGMA table_info(garden_rpg)")]:
        conn.execute("ALTER TABLE garden_rpg ADD COLUMN q_deliver INTEGER NOT NULL DEFAULT 0")
    return conn


def _row(conn, user_id, now):
    """이 사람의 RPG 줄. 처음이면 만든다 (그동안 딴 꽃 한 송이에 경험치 10). 날이 바뀌었으면 퀘스트를 새로 시작한다"""
    today = now.strftime("%Y-%m-%d")
    row = conn.execute("SELECT * FROM garden_rpg WHERE user_id=?", (user_id,)).fetchone()
    if row is None:
        stats = conn.execute("SELECT picked FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
        start = (stats["picked"] if stats is not None else 0) * 10
        conn.execute("INSERT INTO garden_rpg (user_id, exp, tonics, quest_day) VALUES (?,?,?,?)", (user_id, start, START_TONICS, today))
    elif row["quest_day"] != today:
        conn.execute("UPDATE garden_rpg SET quest_day=?, q_water=0, q_plant=0, q_pick=0, q_deliver=0, q_claimed='' WHERE user_id=?", (today, user_id))
    conn.commit()
    return conn.execute("SELECT * FROM garden_rpg WHERE user_id=?", (user_id,)).fetchone()


def _add(conn, user_id, exp=0, seeds=0, tonics=0):
    """경험치 · 씨앗 · 영양제를 더한다. 레벨이 오르면 레벨 보상(씨앗, 짝수 레벨 영양제, 새 꽃)까지 준다. 일어난 일을 목록으로 돌려준다"""
    events = [{"type": "exp", "amount": exp}] if exp else []
    have = conn.execute("SELECT exp FROM garden_rpg WHERE user_id=?", (user_id,)).fetchone()["exp"]
    before, after = level_of(have)[0], level_of(have + exp)[0]
    for level in range(before + 1, after + 1):
        rewards = {"seeds": LEVEL_SEEDS}
        if level % 2 == 0:
            rewards["tonics"] = 1
        seeds += LEVEL_SEEDS
        tonics += rewards.get("tonics", 0)
        opened = [garden.KINDS[kind][0] for kind, at in UNLOCK.items() if at == level]
        events.append({"type": "level", "level": level, "title": title(level), "rewards": rewards, "unlocked": opened})
    conn.execute("UPDATE garden_rpg SET exp = exp + ?, tonics = tonics + ? WHERE user_id=?", (exp, tonics, user_id))
    if seeds:
        conn.execute("UPDATE garden_stats SET seeds = seeds + ? WHERE user_id=?", (seeds, user_id))
    return events


def record(user_id, action, exp=None, now=None):
    """심기 · 물 주기 · 뽑기 · 벌레 쫓기 · 마을 일을 한 뒤에 부른다. 경험치를 주고 오늘의 퀘스트를 한 칸 채운다.
    벌레를 쫓으면 가끔 영양제가 떨어진다. 일어난 일을 목록으로 돌려준다"""
    now = now or datetime.now()
    conn = _connect()
    _row(conn, user_id, now)
    if action in QUEST_IDS:
        conn.execute(f"UPDATE garden_rpg SET q_{action} = q_{action} + 1 WHERE user_id=?", (user_id,))
    events = _add(conn, user_id, exp=GAIN.get(action, 0) if exp is None else exp)
    if action == "shoo" and roll() < DROP_TONIC:
        conn.execute("UPDATE garden_rpg SET tonics = tonics + 1 WHERE user_id=?", (user_id,))
        events.append({"type": "drop", "item": "tonic"})
    conn.commit()
    conn.close()
    return events


def give(user_id, exp=0, seeds=0, tonics=0, now=None):
    """경험치 · 씨앗 · 영양제 묶음을 준다 (마을 부탁 선물 같은 것). 레벨이 오르면 레벨 보상까지. 일어난 일을 목록으로 돌려준다"""
    conn = _connect()
    _row(conn, user_id, now or datetime.now())
    events = _add(conn, user_id, exp=exp, seeds=seeds, tonics=tonics)
    conn.commit()
    conn.close()
    return events


def claim(user_id, quest, now=None):
    """다 채운 퀘스트의 보상을 받는다 (하루에 한 번씩). "chest" 는 퀘스트를 모두 받은 뒤에 열린다"""
    now = now or datetime.now()
    conn = _connect()
    row = _row(conn, user_id, now)
    claimed = set(filter(None, row["q_claimed"].split(",")))
    found = next((q for q in QUESTS if q[0] == quest), None)
    if quest in claimed:
        ok, reward = False, {}
    elif quest == "chest":
        ok = all(q[0] in claimed for q in QUESTS)
        reward = dict(CHEST)
        if ok and roll() < CHEST_TONIC:
            reward["tonics"] = 1
    else:
        ok = found is not None and row[f"q_{quest}"] >= found[2]
        reward = dict(found[3]) if found else {}
    events = []
    if ok:
        claimed.add(quest)
        conn.execute("UPDATE garden_rpg SET q_claimed=? WHERE user_id=?", (",".join(sorted(claimed)), user_id))
        events = [{"type": "reward", "quest": quest, "reward": reward}] + _add(conn, user_id, **reward)
        conn.commit()
    conn.close()
    return events


def level(user_id, now=None):
    """지금 정원사 레벨"""
    conn = _connect()
    row = _row(conn, user_id, now or datetime.now())
    conn.close()
    return level_of(row["exp"])[0]


def can_plant(user_id, kind):
    """이 꽃을 심을 수 있는 레벨인가"""
    return kind in garden.KINDS and level(user_id) >= UNLOCK.get(kind, 1)


def tonics(user_id):
    """가진 영양제 수"""
    conn = _connect()
    row = _row(conn, user_id, datetime.now())
    conn.close()
    return row["tonics"]


def use_tonic(user_id):
    """영양제 하나를 쓴다. 없으면 False"""
    conn = _connect()
    _row(conn, user_id, datetime.now())
    cur = conn.execute("UPDATE garden_rpg SET tonics = tonics - 1 WHERE user_id=? AND tonics > 0", (user_id,))
    conn.commit()
    conn.close()
    return cur.rowcount == 1


def state(user_id, now=None):
    """정원 화면 위쪽(정원사 카드 · 퀘스트 · 도감)에 필요한 것 전부"""
    now = now or datetime.now()
    conn = _connect()
    row = _row(conn, user_id, now)
    conn.close()
    lv, into, goal = level_of(row["exp"])
    claimed = set(filter(None, row["q_claimed"].split(",")))
    quests = [{"id": qid, "label": label, "goal": count, "done": min(row[f"q_{qid}"], count), "claimed": qid in claimed, "reward": reward}
              for qid, label, count, reward in QUESTS]
    found = garden.dex(user_id)
    book = [{"kind": kind, "rare": rare, "name": (garden.RARE_NAMES[rare] + " " + garden.KINDS[kind][0]).strip(), "found": (kind, rare) in found}
            for kind in garden.KINDS for rare in ("", "shiny", "rainbow")]
    return {
        "level": lv,
        "title": title(lv),
        "exp": into,
        "need": goal,
        "tonics": row["tonics"],
        "quests": quests,
        "chest": {"ready": all(q["claimed"] for q in quests), "claimed": "chest" in claimed},
        "dex": book,
    }
