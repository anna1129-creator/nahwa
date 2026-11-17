import sqlite3
from datetime import datetime, timedelta

from ai.agent import claims
from db import schema


def make_db():
    conn = sqlite3.connect(":memory:")
    schema.migrate(conn)
    return conn


def test_같은_카드는_처음_한_번만_적힘():
    conn = make_db()
    assert claims.claim(conn, "card", "n1", 1) is True
    assert claims.claim(conn, "card", "n1", 1) is False
    assert claims.claim(conn, "undo", "n1", 1) is True


def test_실행이_실패해_지우면_다시_누를_수_있음():
    conn = make_db()
    claims.claim(conn, "card", "n1", 1)
    claims.release(conn, "card", "n1")
    assert claims.claim(conn, "card", "n1", 1) is True


def test_하루_지난_줄은_지움():
    conn = make_db()
    now = datetime(2026, 11, 18, 12, 0, 0)
    claims.claim(conn, "card", "old", 1, now - timedelta(days=2))
    claims.claim(conn, "card", "new", 1, now)
    assert [row[0] for row in conn.execute("SELECT nonce FROM chat_cards")] == ["new"]
