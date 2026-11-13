import sqlite3
import os
from db import storage
from ai import usage
from ai.agent import reports, runs
from cosmetics import report

DB_PATH = os.path.join(storage.base_dir, "data", "nahwa.db")

conn = sqlite3.connect(DB_PATH)
conn.execute("""
CREATE TABLE IF NOT EXISTS cosmetics(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand TEXT NOT NULL,
    name TEXT NOT NULL,
    open_date TEXT NOT NULL,
    pao_month INTEGER NOT NULL,
    exp TEXT
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    google_sub TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS push_subscriptions(
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id     INTEGER NOT NULL,
  endpoint    TEXT NOT NULL UNIQUE,
  p256dh      TEXT NOT NULL,
  auth        TEXT NOT NULL,
  created_at  TEXT NOT NULL
  )
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS deleted(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reason TEXT NOT NULL,
    days_open INTEGER,
    pao_month INTEGER,
    brand TEXT,
    name TEXT,
    created_at TEXT NOT NULL
) """)

for t in ["cosmetics", "deleted"]:
    try:
        conn.execute(f"ALTER TABLE {t} ADD COLUMN user_id INTEGER")
    except sqlite3.OperationalError:
        pass      

try:
    conn.execute("ALTER TABLE cosmetics ADD COLUMN pao_expiry TEXT")
except sqlite3.OperationalError:
    pass
print("cosmetics 칸:", [c[1] for c in conn.execute("PRAGMA table_info(cosmetics)")])

try:
    conn.execute("ALTER TABLE cosmetics ADD COLUMN category TEXT")
except sqlite3.OperationalError:
    pass
print("cosmetics 칸:", [c[1] for c in conn.execute("PRAGMA table_info(cosmetics)")])

try:
    conn.execute("ALTER TABLE cosmetics ADD COLUMN pao_guessed INTEGER DEFAULT 0")
except sqlite3.OperationalError:
    pass
print("cosmetics 칸:", [c[1] for c in conn.execute("PRAGMA table_info(cosmetics)")])

try:
    conn.execute("ALTER TABLE deleted ADD COLUMN category TEXT")
except sqlite3.OperationalError:
    pass
print("deleted 칸:", [c[1] for c in conn.execute("PRAGMA table_info(deleted)")])


conn.execute("""
CREATE TABLE IF NOT EXISTS usage(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model TEXT NOT NULL,
    input_tokens INTEGER NOT NULL,
    output_tokens INTEGER NOT NULL,
    result TEXT NOT NULL,
    created_at TEXT NOT NULL
)
""")

# 나화몬 정원 (game/garden/tables.py 도 처음 열 때 같은 표를 만든다)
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
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS garden_picks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    kind TEXT NOT NULL,
    picked_at TEXT NOT NULL,
    rare TEXT NOT NULL DEFAULT ''
)
""")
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
)
""")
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
)
""")

# 나화 마을 (game/village/tables.py 도 처음 열 때 같은 표를 만든다)
conn.execute("""
CREATE TABLE IF NOT EXISTS village(
    user_id INTEGER PRIMARY KEY,
    honey INTEGER NOT NULL DEFAULT 0,
    seed_day TEXT,
    seed_bought INTEGER NOT NULL DEFAULT 0
)
""")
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
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS village_items(
    user_id INTEGER NOT NULL,
    item TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY(user_id, item)
)
""")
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
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS village_decor(
    user_id INTEGER NOT NULL,
    spot INTEGER NOT NULL,
    kind TEXT NOT NULL,
    PRIMARY KEY(user_id, spot)
)
""")

# 심리테스트 (quiz.py 도 처음 열 때 같은 표를 만든다)
conn.execute("""
CREATE TABLE IF NOT EXISTS quiz_state(
    user_id INTEGER PRIMARY KEY,
    gift INTEGER NOT NULL DEFAULT 0,
    used INTEGER NOT NULL DEFAULT 0
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS quiz_results(
    user_id INTEGER NOT NULL,
    quiz TEXT NOT NULL,
    result TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(user_id, quiz)
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS visits (user_id INTEGER NOT NULL, day TEXT NOT NULL, UNIQUE(user_id, day))
""")

# 나화몬 답변 신고 · 실행 기록 (ai/agent/reports.py · runs.py 도 처음 쓸 때 같은 표를 만든다)
conn.execute(reports.TABLE)
conn.execute(runs.TABLE)

# Play 에서 받은 앱으로 연 날 (visits 는 브라우저로 들어온 날도 세므로 따로 둔다)
conn.execute("""
CREATE TABLE IF NOT EXISTS app_opens (user_id INTEGER NOT NULL, day TEXT NOT NULL, UNIQUE(user_id, day))
""")

print("테이블을 만들었습니다.")
print("push_subscriptions 칸:", [c[1] for c in conn.execute("PRAGMA table_info(push_subscriptions)")])
conn.commit()
conn.close()


