"""나화몬과 말한 횟수를 서버 DB 에 센다.
쿠키에 세면 다시 로그인하거나 쿠키를 지울 때마다 0으로 돌아가서, 무료 한도를 지키는 장치가 되지 못했다"""
from datetime import date, timedelta

KEEP_DAYS = 7
EVER = "all"


def take(conn, user_id, key, limit, today=None):
    """한 번 더 말할 수 있으면 세고 True, 이미 limit 번을 썼으면 False.
    INSERT … ON CONFLICT DO UPDATE … WHERE 한 문장이라, 같은 사람이 동시에 보내도 limit 을 넘지 않는다"""
    today = today or date.today()
    conn.execute("DELETE FROM chat_quota WHERE day <> ? AND day < ?", (EVER, str(today - timedelta(days=KEEP_DAYS))))
    cur = conn.execute(
        "INSERT INTO chat_quota (user_id, day, count) VALUES (?, ?, 1) "
        "ON CONFLICT(user_id, day) DO UPDATE SET count = count + 1 WHERE count < ?",
        (user_id, key, limit))
    conn.commit()
    return cur.rowcount == 1


def used(conn, user_id, key):
    row = conn.execute("SELECT count FROM chat_quota WHERE user_id = ? AND day = ?", (user_id, key)).fetchone()
    return row[0] if row else 0
