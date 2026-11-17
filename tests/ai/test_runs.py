import sqlite3

from ai.agent import runs
from db import schema


def make_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    schema.migrate(conn)
    return conn


def test_그날의_횟수와_도구를_셈():
    conn = make_db()
    runs.add(conn, 1, "ok", 2, ["my_cosmetic_list"], ms=1000)
    runs.add(conn, 1, "ok", 3, ["my_cosmetic_list", "delete_cos"], cards=1, ms=3000)
    runs.add(conn, 2, "busy", 1, [], ms=500)
    conn.execute("UPDATE agent_runs SET created_at = '2026-11-01 10:00:00' WHERE status = 'busy'")
    today = conn.execute("SELECT substr(created_at, 1, 10) FROM agent_runs WHERE status = 'ok'").fetchone()[0]
    day = runs.summary(conn, today)
    assert (day["total"], day["failed"], day["avg_ms"]) == (2, 0, 2000)
    assert day["tools"] == [("my_cosmetic_list", 2), ("delete_cos", 1)]


def test_실패만_골라_최근_것부터():
    conn = make_db()
    runs.add(conn, 1, "ok", 1, [])
    runs.add(conn, 1, "busy", 1, ["my_cosmetic_list"], ms=700)
    runs.add(conn, 1, "error", 2, ["insert_cos"], error="ValueError")
    rows = runs.failures(conn)
    assert [row["status"] for row in rows] == ["오류", "붐빔"]
    assert rows[0]["tools"] == ["insert_cos"] and rows[0]["error"] == "ValueError"


def test_아무_기록이_없어도_0():
    assert runs.summary(make_db(), "2026-11-12") == {"total": 0, "failed": 0, "avg_ms": 0, "avg_tokens": 0, "by_status": {}, "tools": []}


def test_한_번_말할_때_쓴_토큰의_평균():
    conn = make_db()
    runs.add(conn, 1, "ok", 2, ["my_cosmetic_list"], ms=1000, model="gemini-3.5-flash-lite", tokens_in=3000, tokens_out=200)
    runs.add(conn, 1, "ok", 1, [], ms=500, model="gemini-3.5-flash-lite", tokens_in=1000, tokens_out=0)
    today = conn.execute("SELECT substr(created_at, 1, 10) FROM agent_runs").fetchone()[0]
    assert runs.summary(conn, today)["avg_tokens"] == 2100
    assert conn.execute("SELECT model FROM agent_runs").fetchone()[0] == "gemini-3.5-flash-lite"
