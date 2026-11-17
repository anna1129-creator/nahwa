import sqlite3

from db import schema


def 빈_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    return conn


def 표들(conn):
    return {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def test_새_DB는_모든_표를_만들고_최신_버전이_됨():
    conn = 빈_db()
    assert schema.migrate(conn) == schema.LATEST
    assert schema.version(conn) == schema.LATEST
    assert {"users", "cosmetics", "deleted", "garden_stats", "village_orders", "quiz_results", "chat_reports", "agent_runs"} <= 표들(conn)


def test_예전_모양의_DB에는_없는_칸만_붙이고_쿠폰_수를_옮김():
    conn = 빈_db()
    conn.execute("CREATE TABLE cosmetics(id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, name TEXT NOT NULL, "
                 "open_date TEXT NOT NULL, pao_month INTEGER NOT NULL, exp TEXT)")
    conn.execute("INSERT INTO cosmetics (brand, name, open_date, pao_month) VALUES ('라운드랩', '독도 토너', '2026-05-14', 6)")
    conn.execute("CREATE TABLE garden_stats(user_id INTEGER PRIMARY KEY, seeds INTEGER NOT NULL, score INTEGER NOT NULL DEFAULT 0, "
                 "picked INTEGER NOT NULL DEFAULT 0, gift_day TEXT, coupons_used INTEGER NOT NULL DEFAULT 0)")
    conn.execute("INSERT INTO garden_stats (user_id, seeds, coupons_used) VALUES (1, 3, 2)")
    conn.commit()
    schema.migrate(conn)
    assert {"user_id", "pao_expiry", "category", "pao_guessed"} <= schema.columns(conn, "cosmetics")
    assert conn.execute("SELECT brand FROM cosmetics").fetchone()[0] == "라운드랩"
    assert conn.execute("SELECT coupons_made FROM garden_stats WHERE user_id = 1").fetchone()[0] == 2


def 실행_계획(conn, sql, args):
    return " ".join(row[3] for row in conn.execute("EXPLAIN QUERY PLAN " + sql, args))


def test_자주_읽는_곳은_표_전체를_훑지_않고_인덱스로_찾음():
    conn = 빈_db()
    schema.migrate(conn)
    assert "USING INDEX idx_cosmetics_user" in 실행_계획(conn, "SELECT * FROM cosmetics WHERE user_id = ? ORDER BY pao_expiry", (1,))
    assert "idx_runs_created" in 실행_계획(conn, "SELECT * FROM agent_runs WHERE created_at >= ? AND created_at < ?", ("2026-11-18", "2026-11-18~"))
    assert "COVERING INDEX idx_usage_created" in 실행_계획(
        conn, "SELECT SUM(input_tokens), SUM(output_tokens) FROM usage WHERE created_at >= ? AND created_at < ?", ("2026-11", "2026-11~"))


def test_날짜_앞부분으로_찾으면_그날_그달만_셈():
    conn = 빈_db()
    schema.migrate(conn)
    conn.executemany("INSERT INTO visits (user_id, day) VALUES (?, ?)",
                     [(1, "2026-10-31"), (1, "2026-11-01"), (2, "2026-11-30"), (3, "2026-12-01")])
    from db import stats
    assert stats.count_visitors(conn, "2026-11") == 2
    assert stats.count_visitors(conn, "2026-11-01") == 1


def test_이미_최신이면_아무것도_하지_않음():
    conn = 빈_db()
    schema.migrate(conn)
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('a', '2026-11-18 10:00:00')")
    conn.commit()
    assert schema.migrate(conn) == schema.LATEST
    assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 1
