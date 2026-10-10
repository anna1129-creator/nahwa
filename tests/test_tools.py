import sqlite3
from datetime import date
import tools

def make_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cosmetics (id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, name TEXT NOT NULL, open_date TEXT NOT NULL, pao_month INTEGER NOT NULL, pao_expiry TEXT, category TEXT, user_id INTEGER)")
    conn.row_factory = sqlite3.Row
    return conn


def test_화장품넣기():
    conn = make_db()
    conn.execute("""INSERT INTO cosmetics
                VALUES (1, '나화', '토너', '2026-04-20', 6, '2026-10-20', '토너',1)
    """)
    rows = conn.execute("SELECT * FROM cosmetics").fetchall()
    assert len(rows) ==1
    result = tools.my_cosmetic_list(conn, 1, date(2026, 10, 10))
    assert result == [{"id":1,"brand":'나화',"name":'토너',"category":'토너',"pao_expiry":'2026-10-20',"days_left":10}]

def test_화장품넣기2():
    conn = make_db()
    conn.execute("""INSERT INTO cosmetics
                    VALUES (1, '나화', '토너', '2026-04-20', 6, '2026-10-20', '토너',1)
        """)
    conn.execute("""INSERT INTO cosmetics
                VALUES (2, '나화', '크림', '2026-04-20', 6, '2026-10-20', '토너', 2)
    """)
    conn.execute("SELECT * FROM cosmetics").fetchall()
    result = tools.my_cosmetic_list(conn, 1, date(2026, 10, 10))
    assert len(result) == 1
    assert result[0]["name"]=='토너'


def test_화장품없으면():
    conn = make_db()
    rows = conn.execute("SELECT * FROM cosmetics").fetchall()
    result = tools.my_cosmetic_list(conn, 1, date(2026, 10, 10))
    assert result == []

def test_급한순서():
    conn = make_db()
    rows = conn.execute("""INSERT INTO cosmetics VALUES
            (1, '나화', '토너', '2026-04-20', 6, '2026-10-20', '토너', 1),
            (2, '나화', '크림', '2026-04-07', 6, '2026-10-07', '크림', 1),
            (3, '나화', '쿠션', '2026-05-19', 6, '2026-11-19', '쿠션', 1)
    """)
    result = tools.priority_order_cosmetic(conn, 1, date(2026, 10, 10))
    assert len(result) == 3
    assert result[0]["name"] == "크림"
    assert result[1]["name"] == "토너"
    assert result[2]["name"] == "쿠션"