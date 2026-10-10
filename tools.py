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

def count_mistakes(conn,user_id):
    """실수로 지운 화장품 세는 함수"""
    row = conn.execute("""
            SELECT COUNT(*) FROM deleted 
            WHERE reason = 'mistake' AND user_id = ?
    """,(user_id,)).fetchone()
    return row[0]

def count_by_reason(conn,user_id,reason):
    """지운 이유별로 화장품 세는 함수"""
    row = conn.execute("""
            SELECT COUNT(*) FROM deleted 
            WHERE reason = ? AND user_id = ?
    """,(reason,user_id,)).fetchone()
    return row[0]

def count_deleted(conn,user_id):
    """실수를 제외한 삭제한 화장품 세는 함수"""
    row = conn.execute("""
            SELECT COUNT(*) FROM deleted
            WHERE user_id=? AND reason <> 'mistake'""",(user_id,)).fetchone()
    return row[0]

def count_by_category(conn,user_id):
    """
    지운 화장품 종류별 횟수
    """
    rows = conn.execute("SELECT category, COUNT(*) AS count FROM deleted WHERE reason <> 'mistake' AND user_id = ? GROUP BY category ORDER BY count DESC",(user_id,)).fetchall()
    result = []
    for row in rows:
        result.append({"category": row["category"] or "미정","count": row["count"]})
    return result

def my_deleted_summary(conn,user_id):
    """
    지운 화장품의 전체, 이유별, 종류별 개수 세는 함수
    """
    total = count_deleted(conn,user_id)
    mistakes = count_mistakes(conn,user_id)
    by_reason = {
        "used_up": count_by_reason(conn, user_id, "used_up"),
        "expired" : count_by_reason(conn,user_id, "expired"),
        "not_suitable" : count_by_reason(conn, user_id ,'not_suitable')
    }
    by_category = count_by_category(conn,user_id)
    return {"total":total,"mistakes":mistakes, "by_reason" :by_reason, "by_category" : by_category}
