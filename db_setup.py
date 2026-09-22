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

for c in storage.load_all():
    conn.execute(
        "INSERT INTO cosmetics (brand,name,open_date,pao_month) VALUES(?,?,?,?)",
        (c["brand"],c["name"],c["open"],c["pao_month"])
    )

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

for u in usage.load_usage():
    conn.execute(
        "INSERT INTO usage (model, input_tokens, output_tokens, result, created_at) VALUES (?,?,?,?,?)",
        (u["model"],u["input_tokens"],u["output_tokens"],u["result"],u["when"])
    )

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

for d in report.load_record():
    conn.execute(
        "INSERT INTO deleted (reason, days_open, pao_month, brand, name, created_at) VALUES(?,?,?,?,?,?)",
        (d["reason"], d["days_open"],d["pao_month"],d["brand"],d["name"],d["when"])
    )
print("테이블을 만들었습니다.")
conn.commit()
conn.close()
