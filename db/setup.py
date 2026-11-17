"""표를 만들거나 최신 모양으로 바꾼다: python -m db.setup
표 모양은 db/schema.py 한 곳에 있고, 서버도 처음 연결할 때 같은 일을 하므로 따로 돌리지 않아도 된다"""
import os

from db import schema, storage

os.makedirs(os.path.dirname(storage.DB_PATH), exist_ok=True)
conn = storage.connect()
print("DB 버전:", schema.version(conn), "/", schema.LATEST)
print("표:", [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")])
conn.close()
