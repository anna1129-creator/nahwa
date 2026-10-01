import sqlite3
import os
import storage
import usage
import report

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

print("테이블을 만들었습니다.")
print("push_subscriptions 칸:", [c[1] for c in conn.execute("PRAGMA table_info(push_subscriptions)")])
conn.commit()
conn.close()


