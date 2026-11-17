"""전성분: 글자를 성분 이름 목록으로 나누고, 화장품마다 적힌 순서대로 저장 · 읽기.
성분 이름은 ingredients 표에 한 번만 두고(정규화), 화장품과는 cosmetic_ingredients 로 잇는다 (N:M).
화장품을 화장대에서 빼도 이어 둔 줄은 남겨서, 뺀 이유(deleted.cosmetic_id)와 성분을 함께 볼 수 있게 한다"""
import re
import unicodedata

MAX_ITEMS = 150
MAX_NAME = 60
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


def save(conn, user_id, cosmetic_id, names):
    """이 화장품의 전성분을 통째로 바꾼다 (빈 목록이면 지운다). 저장한 이름 목록을 돌려준다"""
    names = unique(names)
    conn.execute("DELETE FROM cosmetic_ingredients WHERE user_id = ? AND cosmetic_id = ?", (user_id, cosmetic_id))
    for position, name in enumerate(names, start=1):
        conn.execute("INSERT OR IGNORE INTO ingredients (name) VALUES (?)", (name,))
        ingredient_id = conn.execute("SELECT id FROM ingredients WHERE name = ?", (name,)).fetchone()[0]
        conn.execute("INSERT OR IGNORE INTO cosmetic_ingredients (user_id, cosmetic_id, ingredient_id, position) VALUES (?, ?, ?, ?)",
                     (user_id, cosmetic_id, ingredient_id, position))
    conn.commit()
    return names


def load(conn, user_id, cosmetic_id):
    rows = conn.execute(
        "SELECT i.name FROM cosmetic_ingredients ci JOIN ingredients i ON i.id = ci.ingredient_id "
        "WHERE ci.user_id = ? AND ci.cosmetic_id = ? ORDER BY ci.position", (user_id, cosmetic_id)).fetchall()
    return [row[0] for row in rows]
