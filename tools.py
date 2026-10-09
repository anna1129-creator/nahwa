import date_utils
def my_cosmetic_list(conn, user_id, today):
    rows = conn.execute("SELECT * FROM cosmetics WHERE user_id = ?", (user_id,)).fetchall()
    result = []
    for row in rows:
        days_left = (date_utils.to_date(row["pao_expiry"]) - today).days
        result.append({"id": row["id"],"brand": row["brand"],"name": row["name"],"category":row["category"],"pao_expiry":row["pao_expiry"],"days_left":days_left})

    return result
