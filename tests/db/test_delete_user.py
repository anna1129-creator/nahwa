import os

import pytest

from db import storage


@pytest.fixture
def 임시_DB(tmp_path, monkeypatch):
    os.makedirs(tmp_path / "data")
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "data" / "nahwa.db"))


def 줄_수(conn, table, user_id):
    return conn.execute(f"SELECT COUNT(*) FROM {table} WHERE user_id = ?", (user_id,)).fetchone()[0]


def test_탈퇴하면_user_id_가_있는_모든_표에서_지움_새로_생긴_표까지(임시_DB):
    leaving = storage.get_or_create_user("leaving")
    staying = storage.get_or_create_user("staying")
    conn = storage.connect()
    conn.execute("CREATE TABLE future_feature(user_id INTEGER NOT NULL, note TEXT)")
    for uid in (leaving, staying):
        conn.execute("INSERT INTO cosmetics (brand, name, open_date, pao_month, user_id) VALUES ('b', 'n', '2026-11-01', 12, ?)", (uid,))
        conn.execute("INSERT INTO chat_quota (user_id, day, count) VALUES (?, '2026-11-18', 1)", (uid,))
        conn.execute("INSERT INTO agent_runs (user_id, status, created_at) VALUES (?, 'ok', '2026-11-18 10:00:00')", (uid,))
        conn.execute("INSERT INTO future_feature (user_id, note) VALUES (?, 'x')", (uid,))
    conn.commit()
    conn.close()
    storage.delete_user(leaving)
    conn = storage.connect()
    for table in ("cosmetics", "chat_quota", "agent_runs", "future_feature"):
        assert 줄_수(conn, table, leaving) == 0
        assert 줄_수(conn, table, staying) == 1
    assert conn.execute("SELECT COUNT(*) FROM users WHERE id = ?", (leaving,)).fetchone()[0] == 0
    conn.close()


def test_탈퇴하면_성분_줄은_남기고_누가_낸_짐작인지만_지움(임시_DB):
    leaving = storage.get_or_create_user("leaving")
    staying = storage.get_or_create_user("staying")
    conn = storage.connect()
    conn.execute("INSERT INTO ingredients (name, guess, guess_from) VALUES ('정제수', '용제·베이스', ?), ('향료', '향', ?)", (leaving, staying))
    conn.commit()
    conn.close()
    storage.delete_user(leaving)
    conn = storage.connect()
    rows = conn.execute("SELECT name, guess, guess_from FROM ingredients ORDER BY name").fetchall()
    assert [tuple(row) for row in rows] == [("정제수", "용제·베이스", None), ("향료", "향", staying)]
    conn.close()
