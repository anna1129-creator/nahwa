"""조건으로 화장대 찾기 (search_cos). 모델이 고른 조건을 SQL 로 바꾸되, 값은 모두 ? 로 넘긴다"""
from datetime import timedelta

from cosmetics import date_utils

LIMIT = 50


def _like(text):
    """사용자가 적은 % _ 가 와일드카드로 읽히지 않게"""
    return "%" + text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def search(conn, user_id, today, args):
    where, params = ["user_id = ?"], [user_id]
    for column in ("brand", "name"):
        value = args.get(column)
        if isinstance(value, str) and value.strip():
            where.append(f"{column} LIKE ? ESCAPE '\\'")
            params.append(_like(value.strip()))
    category = args.get("category")
    if isinstance(category, str) and category:
        where.append("category = ?")
        params.append(category)
    days = args.get("max_days_left")
    if isinstance(days, (int, float)) and not isinstance(days, bool):
        where.append("pao_expiry <= ?")
        params.append(str(today + timedelta(days=int(days))))
    rows = conn.execute(f"SELECT id, brand, name, category, pao_expiry FROM cosmetics WHERE {' AND '.join(where)} "
                        f"ORDER BY pao_expiry LIMIT {LIMIT}", params).fetchall()
    items = [{"id": row["id"], "brand": row["brand"], "name": row["name"], "category": row["category"],
              "pao_expiry": row["pao_expiry"], "days_left": (date_utils.to_date(row["pao_expiry"]) - today).days} for row in rows]
    return {"count": len(items), "items": items}
