import sqlite3
from datetime import date, timedelta

from ai.agent import quota
from db import schema


def make_db():
    conn = sqlite3.connect(":memory:")
    schema.migrate(conn)
    return conn


def test_정한_횟수까지만_셈():
    conn = make_db()
    today = date(2026, 11, 18)
    assert [quota.take(conn, 1, str(today), 3, today) for _ in range(4)] == [True, True, True, False]
    assert quota.used(conn, 1, str(today)) == 3
    assert quota.take(conn, 2, str(today), 3, today) is True


def test_일주일_지난_날짜는_지우고_둘러보기_줄은_남김():
    conn = make_db()
    today = date(2026, 11, 18)
    quota.take(conn, 1, str(today - timedelta(days=10)), 40, today)
    quota.take(conn, 1, quota.EVER, 5, today)
    quota.take(conn, 1, str(today), 40, today)
    assert sorted(row[0] for row in conn.execute("SELECT day FROM chat_quota")) == ["2026-11-18", "all"]
