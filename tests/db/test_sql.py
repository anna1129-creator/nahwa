import sqlite3

from db.sql import like_pattern, prefix_range


def test_와일드카드_글자는_글자_그대로_찾음():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE t(name TEXT)")
    conn.executemany("INSERT INTO t VALUES (?)", [("100%퓨어",), ("1000퓨어",), ("a_b",), ("acb",)])
    find = lambda text: [row[0] for row in conn.execute("SELECT name FROM t WHERE name LIKE ? ESCAPE '\\' ORDER BY name", (like_pattern(text),))]
    assert find("100%") == ["100%퓨어"]
    assert find("a_b") == ["a_b"]


def test_앞부분_범위는_그날_그달만():
    start, end = prefix_range("2026-11")
    assert start <= "2026-11-30 23:59:59" < end
    assert not (start <= "2026-12-01" < end)
    assert not (start <= "2026-10-31 23:00:00" < end)
