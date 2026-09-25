from storage import connect
from datetime import datetime, date, timedelta


def add_record(reason, days_open, pao_month, brand, name):
    conn = connect()
    conn.execute(
        "INSERT INTO deleted (reason, days_open, pao_month, brand, name, created_at)"
         "VALUES (?,?,?,?,?,?)",
        (reason, days_open, pao_month, brand, name,
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def load_record():
    conn = connect()
    rows = conn.execute('SELECT * FROM deleted').fetchall()
    conn.close()
    return [dict(r) for r in rows]

def summary(user_id):
    conn = connect()
    today = str(date.today())
    week_later = str(date.today() + timedelta(days=7))
    expired = conn.execute(
        "SELECT COUNT(*) FROM cosmetics WHERE user_id = ? AND pao_expiry < ?",
        (user_id,today)
    ).fetchone()[0]

    soon = conn.execute(
        "SELECT COUNT(*) FROM cosmetics "
        "WHERE user_id =? AND pao_expiry >=? AND pao_expiry <=?",
        (user_id, today, week_later)
    ).fetchone()[0]

    conn.close()
    return {"지남":expired, "임박": soon}