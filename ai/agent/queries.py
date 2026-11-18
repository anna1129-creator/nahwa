"""조건으로 화장대 찾기 (search_cos). 모델이 고른 조건을 SQL 로 바꾸되, 값은 모두 ? 로 넘긴다"""
from datetime import timedelta

from cosmetics import date_utils
from db.sql import like_pattern

LIMIT = 50


def search(conn, user_id, today, args):
    where, params = ["user_id = ?"], [user_id]
    brand = args.get("brand")
    if isinstance(brand, str) and brand.strip():
        where.append("brand LIKE ? ESCAPE '\\'")
        params.append(like_pattern(brand.strip()))
    name = args.get("name")
    if isinstance(name, str):
        # 모델이 이름 칸에 브랜드를 섞어 넣는 일이 많아서 ('에스트라 크림'), 낱말마다 '브랜드 이름' 어딘가에 있으면 맞게 친다
        for word in name.split():
            where.append("(brand || ' ' || name) LIKE ? ESCAPE '\\'")
            params.append(like_pattern(word))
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
