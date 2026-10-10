import date_utils
def my_cosmetic_list(conn, user_id, today):
    """
    내 화장대 목록
    """
    rows = conn.execute("SELECT * FROM cosmetics WHERE user_id = ?", (user_id,)).fetchall()
    result = []
    for row in rows:
        days_left = (date_utils.to_date(row["pao_expiry"]) - today).days
        result.append({"id": row["id"],"brand": row["brand"],"name": row["name"],"category":row["category"],"pao_expiry":row["pao_expiry"],"days_left":days_left})
    return result

def by_days_left(item):
    """
    남은 날 기준 정렬 함수
    """
    return item["days_left"]

def priority_order_cosmetic(conn, user_id, today):
    """
    남은 날로 정렬된 딕셔너리를 돌려주는 함수
    """
    items = my_cosmetic_list(conn, user_id, today)
    return sorted(items, key= by_days_left)
    


