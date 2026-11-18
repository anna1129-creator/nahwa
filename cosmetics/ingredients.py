"""전성분: 글자를 성분 이름 목록으로 나누고, 화장품마다 적힌 순서대로 저장 · 읽기.
성분 이름은 ingredients 표에 한 번만 두고(정규화), 화장품과는 cosmetic_ingredients 로 잇는다 (N:M).
화장품을 화장대에서 빼도 이어 둔 줄은 남겨서, 뺀 이유(deleted.cosmetic_id)와 성분을 함께 볼 수 있게 한다"""
import re
import unicodedata

from db.sql import like_pattern

MAX_ITEMS = 150
MAX_NAME = 60
# 성분이 화장품에서 주로 하는 일 (ai/ingredient_roles.py 가 이 안에서만 고르게 한다)
ROLES = ["보습", "진정", "미백", "주름 개선", "자외선 차단", "세정", "각질 케어", "유화·제형", "보존", "향", "색소", "용제·베이스", "기타"]
SEPARATOR = re.compile(r",(?!\d)|(?<!\d),|[;\n]+")
LABEL = re.compile(r"^\s*\[?\s*(전\s*성\s*분|성\s*분|ingredients?)\s*\]?\s*[:：]?\s*", re.IGNORECASE)


def clean(name):
    """앞뒤 빈칸 · 점 · 별표를 떼고, 전각 글자를 보통 글자로. 빈 이름이면 ''"""
    text = unicodedata.normalize("NFKC", str(name))
    text = re.sub(r"\s+", " ", text).strip(" .·•*-\t")
    return text[:MAX_NAME]


def unique(names):
    """순서를 지키며 빈 것 · 겹치는 것(대소문자 무시)을 빼고 MAX_ITEMS 개까지"""
    seen, result = set(), []
    for name in names:
        name = clean(name)
        key = name.casefold()
        if name and key not in seen:
            seen.add(key)
            result.append(name)
    return result[:MAX_ITEMS]


def parse(text):
    """'전성분: 정제수, 글리세린, 1,2-헥산다이올' → ['정제수', '글리세린', '1,2-헥산다이올']
    숫자 사이의 쉼표(1,2-헥산다이올)는 이름의 일부라 나누지 않는다"""
    body = LABEL.sub("", unicodedata.normalize("NFKC", text or ""), count=1)
    return unique(SEPARATOR.split(body))


def owns(conn, user_id, cosmetic_id):
    """이 사람의 화장대에 있는 화장품인지"""
    return conn.execute("SELECT 1 FROM cosmetics WHERE user_id = ? AND id = ?", (user_id, cosmetic_id)).fetchone() is not None


def save(conn, user_id, cosmetic_id, names):
    """이 화장품의 전성분을 통째로 바꾼다 (빈 목록이면 지운다). 저장한 이름 목록을 돌려준다"""
    names = unique(names)
    conn.execute("DELETE FROM cosmetic_ingredients WHERE user_id = ? AND cosmetic_id = ?", (user_id, cosmetic_id))
    if names:
        conn.executemany("INSERT OR IGNORE INTO ingredients (name) VALUES (?)", [(name,) for name in names])
        rows = conn.execute(f"SELECT name, id FROM ingredients WHERE name IN ({_marks(names)})", names).fetchall()
        ids = {row[0]: row[1] for row in rows}
        conn.executemany("INSERT INTO cosmetic_ingredients (user_id, cosmetic_id, ingredient_id, position) VALUES (?, ?, ?, ?)",
                         [(user_id, cosmetic_id, ids[name], position) for position, name in enumerate(names, start=1)])
    conn.commit()
    return names


def _marks(names):
    return ", ".join("?" * len(names))


# 이 사람에게 보이는 분류: 두 사람의 답이 같아 정한 role, 아니면 이 사람 묶음에서 나온 짐작. 남이 혼자 낸 짐작은 안 보인다
SHOWN = "COALESCE({t}role, CASE WHEN {t}guess_from = {uid} THEN {t}guess END)"


def to_ask(conn, user_id, names, now):
    """이 사람의 묶음으로 Gemini 에 물을 성분 (받은 순서대로): 아직 정하지 않았고, 이 사람이 낸 짐작이 아니고, 다시 물을 때가 된 것"""
    if not names:
        return []
    rows = conn.execute(
        "SELECT name FROM ingredients WHERE role IS NULL AND (guess IS NULL OR guess_from IS NOT ?) "
        f"AND (retry_after IS NULL OR retry_after <= ?) AND name IN ({_marks(names)})", (user_id, now, *names))
    todo = {row[0] for row in rows}
    return [name for name in names if name in todo]


def roles_of(conn, user_id, names):
    """{이름: 하는 일} 이 사람에게 보이는 것만 (SHOWN)"""
    if not names:
        return {}
    rows = conn.execute(f"SELECT name, {SHOWN.format(t='', uid='?')} FROM ingredients WHERE name IN ({_marks(names)})", (user_id, *names))
    return {row[0]: row[1] for row in rows if row[1]}


def load(conn, user_id, cosmetic_id):
    rows = conn.execute(
        "SELECT i.name FROM cosmetic_ingredients ci JOIN ingredients i ON i.id = ci.ingredient_id "
        "WHERE ci.user_id = ? AND ci.cosmetic_id = ? ORDER BY ci.position", (user_id, cosmetic_id)).fetchall()
    return [row[0] for row in rows]


MIN_BAD = 2
GONE = """
WITH gone AS (
    SELECT d.cosmetic_id, d.reason
    FROM deleted d
    WHERE d.user_id = :uid AND d.reason IN ('not_suitable', 'used_up')
      AND EXISTS (SELECT 1 FROM cosmetic_ingredients ci WHERE ci.user_id = :uid AND ci.cosmetic_id = d.cosmetic_id)
),
totals AS (
    SELECT COALESCE(SUM(reason = 'not_suitable'), 0) AS bad_n, COALESCE(SUM(reason = 'used_up'), 0) AS good_n FROM gone
)
"""
SUSPECTS = GONE + """,
per AS (
    SELECT ci.ingredient_id, SUM(g.reason = 'not_suitable') AS bad, SUM(g.reason = 'used_up') AS good
    FROM gone g JOIN cosmetic_ingredients ci ON ci.user_id = :uid AND ci.cosmetic_id = g.cosmetic_id
    GROUP BY ci.ingredient_id
)
SELECT i.name, p.bad, p.good, 1.0 * p.bad / t.bad_n - 1.0 * p.good / MAX(t.good_n, 1) AS gap, """ + SHOWN.format(t="i.", uid=":uid") + """
FROM per p
JOIN ingredients i ON i.id = p.ingredient_id
CROSS JOIN totals t
WHERE t.bad_n > 0 AND p.bad >= :min_bad AND 1.0 * p.bad / t.bad_n > 1.0 * p.good / MAX(t.good_n, 1)
ORDER BY gap DESC, p.bad DESC, i.name
LIMIT :limit
"""


def suspects(conn, user_id, min_bad=MIN_BAD, limit=10):
    """"안 맞았어요"로 뺀 제품에 "다 썼어요" 제품보다 자주 들어 있던 성분.
    전성분을 저장한 제품만 센다. 두 제품 이상에서 겹친 것만 보여 준다 (한 번은 우연일 수 있어서). 진단이 아니라 기록상 겹침이다"""
    bad_n, good_n = conn.execute(GONE + "SELECT bad_n, good_n FROM totals", {"uid": user_id}).fetchone()
    rows = conn.execute(SUSPECTS, {"uid": user_id, "min_bad": min_bad, "limit": limit}).fetchall()
    items = [{"name": row[0], "bad": row[1], "good": row[2], "gap": round(row[3], 2), "role": row[4]} for row in rows]
    return {"bad_total": bad_n, "good_total": good_n, "min_bad": min_bad, "items": items}


def flagged(conn, user_id, names):
    """이 목록 중 suspects 에 오른 성분 (적힌 순서대로). 화면이 전성분을 보여 줄 때 같이 표시한다"""
    if not names:
        return []
    mine = {item["name"] for item in suspects(conn, user_id, limit=MAX_ITEMS)["items"]}
    return [name for name in names if name in mine]


def of_cosmetic(conn, user_id, cosmetic_id):
    """나화몬 도구: 화장대에 있는 화장품 한 개의 전성분"""
    if isinstance(cosmetic_id, float) and cosmetic_id.is_integer():
        cosmetic_id = int(cosmetic_id)
    row = None
    if isinstance(cosmetic_id, int) and not isinstance(cosmetic_id, bool):
        row = conn.execute("SELECT brand, name FROM cosmetics WHERE user_id = ? AND id = ?", (user_id, cosmetic_id)).fetchone()
    if row is None:
        return {"error": "This cos_id is not on the user's shelf. Call my_cosmetic_list or search_cos to find the id."}
    names = load(conn, user_id, cosmetic_id)
    return {"brand": row[0], "name": row[1], "saved": bool(names), "ingredients": names, "roles": roles_of(conn, user_id, names)}


def find(conn, user_id, text=None, role=None):
    """나화몬 도구: 화장대에 있는 화장품 중 이 성분(이름 일부) · 이 일(role)을 하는 성분이 들어 있는 것.
    전성분을 저장하지 않은 화장품 수, role 로 찾을 때는 아직 분류하지 않은 성분 수도 같이 알려 준다 (답이 모자랄 수 있어서)"""
    text = clean(text) if isinstance(text, str) else ""
    role = role if role in ROLES else None
    if not text and not role:
        return {"error": "Send part of an ingredient name, or a role."}
    shown = SHOWN.format(t="i.", uid="?")
    where, params = ["c.user_id = ?"], [user_id, user_id]
    if text:
        where.append("i.name LIKE ? ESCAPE '\\'")
        params.append(like_pattern(text))
    if role:
        where.append(f"{shown} = ?")
        params += [user_id, role]
    rows = conn.execute(
        f"SELECT c.id, c.brand, c.name, c.pao_expiry, i.name, {shown} FROM cosmetics c "
        "JOIN cosmetic_ingredients ci ON ci.user_id = c.user_id AND ci.cosmetic_id = c.id "
        f"JOIN ingredients i ON i.id = ci.ingredient_id WHERE {' AND '.join(where)} "
        "ORDER BY c.pao_expiry, c.id, ci.position", params).fetchall()
    items, roles = {}, {}
    for cosmetic_id, brand, name, expiry, matched, matched_role in rows:
        item = items.setdefault(cosmetic_id, {"id": cosmetic_id, "brand": brand, "name": name, "pao_expiry": expiry, "matched": []})
        item["matched"].append(matched)
        if matched_role:
            roles[matched] = matched_role
    unsaved = conn.execute(
        "SELECT COUNT(*) FROM cosmetics c WHERE c.user_id = ? AND NOT EXISTS "
        "(SELECT 1 FROM cosmetic_ingredients ci WHERE ci.user_id = c.user_id AND ci.cosmetic_id = c.id)", (user_id,)).fetchone()[0]
    result = {"count": len(items), "items": list(items.values()), "roles": roles, "without_ingredient_list": unsaved}
    if role:
        result["not_classified_yet"] = conn.execute(
            "SELECT COUNT(DISTINCT ci.ingredient_id) FROM cosmetics c "
            "JOIN cosmetic_ingredients ci ON ci.user_id = c.user_id AND ci.cosmetic_id = c.id "
            f"JOIN ingredients i ON i.id = ci.ingredient_id WHERE c.user_id = ? AND {shown} IS NULL", (user_id, user_id)).fetchone()[0]
    return result
