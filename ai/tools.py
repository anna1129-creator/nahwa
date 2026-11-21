from cosmetics import date_utils
from cosmetics.category import guess_pao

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

def insert_cos(conn,user_id,today,brand,name,pao_month=None,open_date=None,days_ago=None,category=None):
    """화장품 등록 함수"""
    pao_guessed = 0
    if pao_month is None:
        pao_month = guess_pao(category)
        pao_guessed = 1
    if pao_month is None:
        return {"error": "Send pao_month, or send category exactly as named in the app (e.g. '토너·스킨')."}
    if pao_month <= 0 :
        return {"error": "pao_month must be greater than 0"}
    if days_ago is not None:
        open_date = str(date_utils.day_ago(days_ago,today))
    try:
        pao_expiry = str(date_utils.add_month(date_utils.to_date(open_date),pao_month))
    except:
        return {"error":"The date should be like '2026-10-10', and if you know how many days ago it is, send it in the format days_ago=1"}
    cur = conn.execute("""INSERT INTO cosmetics (brand,name,open_date,pao_month,pao_expiry,category,user_id,pao_guessed)
    VALUES (?,?,?,?,?,?,?,?)""",(brand,name,open_date,pao_month,pao_expiry,category,user_id,pao_guessed))                        
    conn.commit()
    return {"id":cur.lastrowid, "open_date":open_date,"pao_expiry":pao_expiry,"pao_month":pao_month}

def delete_cos(conn,user_id,today,cos_id,reason):
    """화장품 지우는 함수"""
    if reason not in ("used_up", "expired", "not_suitable", "mistake"):
        return {"error":'reason must be one of: used_up, expired, not_suitable, mistake'}
    row = conn.execute("SELECT * FROM cosmetics WHERE user_id = ? AND id = ?",(user_id,cos_id)).fetchone()
    if row is None:
        return {"error":"cos_id not registered"}
    days_open = (today - date_utils.to_date(row["open_date"])).days
    cur = conn.execute("""INSERT INTO deleted (reason , days_open, pao_month, brand, name, created_at , user_id, category)
            VALUES (?,?,?,?,?,?,?,?)""",(reason, days_open ,row['pao_month'],row['brand'],row['name'],str(today),user_id,row['category']))
    conn.execute("""
                    DELETE FROM cosmetics WHERE user_id = ? AND id = ?
        """,(user_id,cos_id))
    conn.commit()
    return {"days_open":days_open, "deleted_id":cur.lastrowid}

def update_cos(conn,user_id,cos_id,column,value):
    """화장품 정보를 변경하는 함수"""
    columns = ['brand', 'name', 'open_date', 'pao_month', 'category']
    if column not in columns:
        return {"error":"column must be one of: brand, name, open_date, pao_month, category"}
    row = conn.execute("SELECT * FROM cosmetics WHERE id=? AND user_id=?",(cos_id,user_id)).fetchone()
    if row is None:
        return {"error":"cos_id not registered"}
    if column == 'pao_month' and (not isinstance(value,int) or value <= 0):
        return {"error":"pao_month must be greater than 0"}
    changes = {column:value}
    if column == 'pao_month':
        changes['pao_guessed'] = 0
    if column == 'category' and row['pao_guessed']:
        guessed = guess_pao(value)
        if guessed and guessed != row['pao_month']:
            changes['pao_month'] = guessed
    open_date = changes.get('open_date',row['open_date'])
    pao_month = changes.get('pao_month',row['pao_month'])
    try:
        changes['pao_expiry'] = str(date_utils.add_month(date_utils.to_date(open_date),pao_month))
    except (AttributeError, IndexError, TypeError, ValueError):
        return {"error":"The date should be like '2026-10-10'"}
    before = {key:row[key] for key in changes}
    sets = ", ".join(f"{key} = ?" for key in changes)
    conn.execute(f"UPDATE cosmetics SET {sets} WHERE id = ? AND user_id = ?",(*changes.values(),cos_id,user_id))
    conn.commit()
    new = conn.execute("SELECT * FROM cosmetics WHERE id=? AND user_id=?",(cos_id,user_id)).fetchone()
    return {"id":cos_id,"brand":new["brand"],"name":new["name"],"open_date":new["open_date"],"pao_month":new["pao_month"],
            "pao_expiry":new["pao_expiry"],"category":new["category"],"before":before}
