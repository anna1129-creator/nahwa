from db.sql import prefix_range


def count_users(conn):
    row = conn.execute("SELECT COUNT(*) FROM users WHERE google_sub NOT LIKE ?",("guest:%",)).fetchone()
    return row[0]

def users_by_day(conn):
    rows = conn.execute(
        "SELECT substr(created_at, 1, 10) AS day, COUNT(*) FROM users "
        "WHERE google_sub NOT LIKE ? "
        "GROUP BY day ORDER BY day", ("guest:%",)).fetchall()
    return rows

def cosmetics_by_category(conn):
    rows = conn.execute(
        "SELECT COALESCE(category, '미분류') AS kind, COUNT(*) FROM cosmetics "
        "GROUP BY kind ORDER BY COUNT(*) DESC, kind").fetchall()
    return rows

def deleted_by_reason(conn):
    rows = conn.execute(
        "SELECT reason, COUNT(*) FROM deleted "
        "GROUP BY reason ORDER BY COUNT(*) DESC").fetchall()
    return rows

def photo_counts(conn):
    row = conn.execute(
        "SELECT COUNT(*), COALESCE(SUM(CASE WHEN result = 'success' THEN 1 ELSE 0 END), 0) "
        "FROM usage WHERE result IN ('success', 'unreadable', 'error', 'busy')").fetchone()
    return (row[0], row[1])

def success_rate(total, success):
    if total == 0:
        return 0
    return round(success / total * 100)

def count_alarm_users(conn):
    row = conn.execute("SELECT COUNT(DISTINCT user_id) FROM push_subscriptions").fetchone()
    return row[0]

def is_admin(google_sub, admin_sub):
    if admin_sub == "":
        return False
    return google_sub == admin_sub

def token_usage(conn, start):
    row = conn.execute(
        "SELECT COALESCE(SUM(input_tokens), 0), COALESCE(SUM(output_tokens), 0) FROM usage "
        "WHERE created_at >= ? AND created_at < ?", prefix_range(start)).fetchone()
    return (row[0], row[1])

def record_visit(conn, user_id, day):
    conn.execute("INSERT OR IGNORE INTO visits (user_id, day) VALUES (?, ?)", (user_id, day))
    conn.commit()

def record_app_open(conn, user_id, day):
    conn.execute("INSERT OR IGNORE INTO app_opens (user_id, day) VALUES (?, ?)", (user_id, day))
    conn.commit()

def count_visitors(conn, start):
    row = conn.execute(
        "SELECT COUNT(DISTINCT user_id) FROM visits WHERE day >= ? AND day < ?", prefix_range(start)).fetchone()
    return row[0]

def with_percent(rows):
    top = 0
    for name, count in rows:
        if count > top:
            top = count
    result = []
    for name, count in rows:
        result.append((name, count, count * 100 // top))
    return result
