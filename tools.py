import date_utils

def by_days_left(item):
    """
    남은 날을 기준으로 정렬하는 함수
    """
    return item["days_left"]

def my_cosmetic_list(conn, user_id, today):
    """
    내 화장대 목록, 급한 순서대로 보여줌
    """
    rows = conn.execute("SELECT * FROM cosmetics WHERE user_id = ?", (user_id,)).fetchall()
    result = []
    for row in rows:
        days_left = (date_utils.to_date(row["pao_expiry"]) - today).days
        result.append({"id": row["id"],"brand": row["brand"],"name": row["name"],"category":row["category"],"pao_expiry":row["pao_expiry"],"days_left":days_left})
    return sorted(result, key= by_days_left)


    


