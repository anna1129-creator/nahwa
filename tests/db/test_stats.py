import sqlite3
from db import stats

def make_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cosmetics (id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, name TEXT NOT NULL, open_date TEXT NOT NULL, pao_month INTEGER NOT NULL, category TEXT, user_id INTEGER)")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, google_sub TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL)")
    conn.execute("CREATE TABLE deleted (id INTEGER PRIMARY KEY AUTOINCREMENT, reason TEXT NOT NULL, created_at TEXT NOT NULL, user_id INTEGER)")
    conn.execute("CREATE TABLE usage (id INTEGER PRIMARY KEY AUTOINCREMENT, model TEXT NOT NULL, input_tokens INTEGER NOT NULL, output_tokens INTEGER NOT NULL, result TEXT NOT NULL, created_at TEXT NOT NULL)")
    conn.execute("CREATE TABLE push_subscriptions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, endpoint TEXT NOT NULL UNIQUE, p256dh TEXT NOT NULL, auth TEXT NOT NULL, created_at TEXT NOT NULL)")
    conn.execute("CREATE TABLE visits (user_id INTEGER NOT NULL, day TEXT NOT NULL, UNIQUE(user_id, day))")
    conn.execute("CREATE TABLE app_opens (user_id INTEGER NOT NULL, day TEXT NOT NULL, UNIQUE(user_id, day))")
    return conn

def add_cosmetic(conn, category):
    conn.execute("INSERT INTO cosmetics (brand, name, open_date, pao_month, category) VALUES ('나화', '크림', '2026-10-01', 12, ?)", (category,))

def add_deleted(conn, reason):
    conn.execute("INSERT INTO deleted (reason, created_at) VALUES (?, '2026-10-01 09:00:00')", (reason,))

def add_usage(conn, result):
    conn.execute("INSERT INTO usage (model, input_tokens, output_tokens, result, created_at) VALUES ('m', 100, 20, ?, '2026-10-01 09:00:00')", (result,))

def add_subscription(conn, user_id, endpoint):
    conn.execute("INSERT INTO push_subscriptions (user_id, endpoint, p256dh, auth, created_at) VALUES (?, ?, 'k', 'a', '2026-10-01 09:00:00')", (user_id, endpoint))

def add_tokens(conn, created_at, input_tokens, output_tokens):
    conn.execute("INSERT INTO usage (model, input_tokens, output_tokens, result, created_at) VALUES ('m', ?, ?, 'success', ?)", (input_tokens, output_tokens, created_at))

def test_가입자가없으면():
    conn = make_db()
    assert stats.count_users(conn) == 0

def test_가입자수세기():
    conn = make_db()
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('a','2026-10-01 09:00:00')")
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('b', '2026-10-02 09:00:00')")
    assert stats.count_users(conn)== 2

def test_체험계정은넘김():
    conn = make_db()
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('a', '2026-10-01 09:00:00')")
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('guest:1234abcd', '2026-10-02 09:00:00')")
    assert stats.count_users(conn) == 1

def test_날짜별가입수():
    conn = make_db()
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('a', '2026-10-01 09:00:00')")
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('b', '2026-10-01 21:30:00')")
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('c', '2026-10-02 08:00:00')")
    conn.execute("INSERT INTO users (google_sub, created_at) VALUES ('guest:1234abcd', '2026-10-02 10:00:00')")
    assert stats.users_by_day(conn) == [("2026-10-01", 2), ("2026-10-02", 1)]

def test_종류별화장품수():
    conn = make_db()
    add_cosmetic(conn, "립")
    add_cosmetic(conn, "립")
    add_cosmetic(conn, "쿠션")
    add_cosmetic(conn, None)
    assert stats.cosmetics_by_category(conn) == [("립", 2), ("미분류", 1), ("쿠션",1)]

def test_삭제이유별수():
    conn = make_db()
    add_deleted(conn, "used_up")
    add_deleted(conn, "expired")
    add_deleted(conn, "used_up")
    add_deleted(conn, "used_up")
    assert stats.deleted_by_reason(conn) == [("used_up", 3), ("expired", 1)]

def test_사진인식횟수():
    conn = make_db()
    add_usage(conn, "success")
    add_usage(conn, "success")
    add_usage(conn, "unreadable")
    add_usage(conn, "error")
    assert stats.photo_counts(conn) == (4, 2)

def test_사진인식이없으면():
    conn = make_db()
    assert stats.photo_counts(conn) == (0, 0)

def test_나화몬_대화는_사진_횟수에_안_셈():
    conn = make_db()
    add_usage(conn, "success")
    add_usage(conn, "chat")
    add_usage(conn, "chat_busy")
    assert stats.photo_counts(conn) == (1, 1)

def test_전성분_사진과_성분_분류도_상자_사진_횟수에_안_셈():
    conn = make_db()
    add_usage(conn, "busy")
    for result in ("ing_ok", "ing_busy", "role_ok", "role_empty", "role_error"):
        add_usage(conn, result)
    assert stats.photo_counts(conn) == (1, 0)

def test_성공률():
    assert stats.success_rate(4, 3) == 75
    assert stats.success_rate(3, 1) == 33
    assert stats.success_rate(0, 0) == 0

def test_알림켠사람수():
    conn = make_db()
    add_subscription(conn, 1, "폰")
    add_subscription(conn, 1, "컴퓨터")
    add_subscription(conn, 2, "다른사람폰")
    assert stats.count_alarm_users(conn) == 2

def test_관리자확인():
    assert stats.is_admin("abc", "abc") == True
    assert stats.is_admin("abc", "xyz") == False
    assert stats.is_admin("abc", "") == False
    assert stats.is_admin("", "") == False

def test_토큰사용량():
    conn = make_db()
    add_tokens(conn, "2026-10-05 09:00:00", 100, 10)
    add_tokens(conn, "2026-10-06 09:00:00", 200, 20)
    add_tokens(conn, "2026-10-06 21:00:00", 300, 30)
    add_tokens(conn, "2026-09-30 09:00:00", 1000, 100)
    assert stats.token_usage(conn, "2026-10-06") == (500, 50)
    assert stats.token_usage(conn, "2026-10") == (600, 60)
    assert stats.token_usage(conn, "2026-11") == (0, 0)

def test_같은날여러번와도한줄():
    conn = make_db()
    stats.record_visit(conn, 1, "2026-10-06")
    stats.record_visit(conn, 1, "2026-10-06")
    row = conn.execute("SELECT COUNT(*) FROM visits").fetchone()
    assert row[0] == 1

def test_방문자수():
    conn = make_db()
    stats.record_visit(conn, 1, "2026-10-05")
    stats.record_visit(conn, 1, "2026-10-06")
    stats.record_visit(conn, 2, "2026-10-06")
    stats.record_visit(conn, 3, "2026-09-30")
    assert stats.count_visitors(conn, "2026-10-06") == 2
    assert stats.count_visitors(conn, "2026-10") == 2
    assert stats.count_visitors(conn, "2026-11") == 0

def test_막대길이():
    rows = [("토너",4),("크림",2),("립",1)]
    assert stats.with_percent(rows) == [("토너", 4, 100), ("크림", 2, 50), ("립",1,25) ]

def test_막대길이_빈목록():
    assert stats.with_percent([]) == []