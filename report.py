from storage import connect
from datetime import datetime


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