"""등록 · 빼기 · 고치기 확인 카드: 모델이 부른 값을 검사해 카드로 만들고, 사용자가 확인하면 그때 실행한다 (등록 · 빼기는 ai/tools.py)"""
import secrets
from datetime import date

from itsdangerous import BadSignature, URLSafeTimedSerializer

from ai import tools
from ai.agent.spec import REASONS, SMALL_CATEGORIES
from cosmetics import date_utils
from cosmetics.category import guess_pao

CARD_SECONDS = 30 * 60
REASON_NAME = {"used_up": "다 썼어요", "expired": "기한이 지났어요", "not_suitable": "안 맞았어요", "mistake": "잘못 등록했어요"}


def _signer(secret):
    return URLSafeTimedSerializer(secret, salt="nahwa-chat-card")


def make_token(secret, user_id, tool, args):
    return _signer(secret).dumps({"u": user_id, "t": tool, "a": args, "n": secrets.token_hex(8)})


def read_token(secret, token):
    try:
        data = _signer(secret).loads(token, max_age=CARD_SECONDS)
    except (BadSignature, ValueError):
        return None
    if not isinstance(data, dict) or not {"u", "t", "a", "n"} <= set(data):
        return None
    return data


def _text(value, limit=60):
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())[:limit]


def _whole(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, int):
        return value
    return None


def plan_insert(today, args):
    """(카드, 실행할 값) 또는 (None, 모델에게 돌려줄 오류)"""
    brand, name = _text(args.get("brand")), _text(args.get("name"))
    if not brand or not name:
        return None, {"error": "Ask the user for both the brand and the product name."}
    category = args.get("category") if args.get("category") in SMALL_CATEGORIES else None
    pao = _whole(args.get("pao_month"))
    if args.get("pao_month") is not None and (pao is None or not 1 <= pao <= 60):
        return None, {"error": "pao_month must be a whole number of months from 1 to 60."}
    guessed = pao is None
    month = guess_pao(category) if guessed else pao
    if month is None:
        return None, {"error": "Ask the user for the period after opening (like 12M on the box) or the kind of product."}
    days_ago = _whole(args.get("days_ago"))
    if args.get("days_ago") is not None:
        if days_ago is None or not 0 <= days_ago <= 3650:
            return None, {"error": "days_ago must be a whole number of days from 0."}
        opened = date_utils.day_ago(days_ago, today)
    else:
        try:
            opened = date_utils.to_date(args.get("open_date"))
        except (AttributeError, IndexError, TypeError, ValueError):
            return None, {"error": "Ask the user when they opened it, then send open_date as YYYY-MM-DD or days_ago."}
    expiry = date_utils.add_month(opened, month)
    run = {"brand": brand, "name": name, "category": category, "pao_month": None if guessed else month, "open_date": str(opened)}
    lines = [
        f"{brand} {name}",
        f"종류 {category or '고르지 않음'}",
        f"개봉일 {opened}",
        f"사용기간 {month}개월" + (" (종류로 예상)" if guessed else ""),
        f"{expiry}까지 쓸 수 있어요",
    ]
    return {"kind": "insert", "title": "이대로 등록할까요?", "lines": lines}, run


def plan_delete(conn, user_id, args):
    cos_id = _whole(args.get("cos_id"))
    reason = args.get("reason")
    if reason not in REASONS:
        return None, {"error": "reason must be one of: " + ", ".join(REASONS)}
    row = None
    if cos_id is not None:
        row = conn.execute("SELECT brand, name FROM cosmetics WHERE user_id = ? AND id = ?", (user_id, cos_id)).fetchone()
    if row is None:
        return None, {"error": "This cos_id is not on the user's shelf. Call my_cosmetic_list to find the id."}
    lines = [f"{row['brand']} {row['name']}", f"이유: {REASON_NAME[reason]}"]
    return {"kind": "delete", "title": "화장대에서 뺄까요?", "lines": lines}, {"cos_id": cos_id, "reason": reason}


FIELDS = {"brand": "브랜드", "name": "이름", "open_date": "개봉일", "pao_month": "사용기간", "category": "종류"}


def _shown(field, value):
    if field == "pao_month":
        return f"{value}개월"
    if field == "category" and not value:
        return "고르지 않음"
    return str(value)


def _new_value(field, value, today):
    """(바꿀 값, None) 또는 (None, 모델에게 돌려줄 오류)"""
    if field in ("brand", "name"):
        text = _text(value)
        return (text, None) if text else (None, {"error": f"Send the new {field} as text."})
    if field == "category":
        if value in SMALL_CATEGORIES:
            return value, None
        return None, {"error": "category must be one of: " + ", ".join(SMALL_CATEGORIES)}
    if field == "pao_month":
        try:
            month = int(str(value).strip())
        except ValueError:
            month = 0
        if not 1 <= month <= 60:
            return None, {"error": "pao_month must be a whole number of months from 1 to 60."}
        return month, None
    try:
        opened = date_utils.to_date(str(value).strip())
    except (AttributeError, IndexError, TypeError, ValueError):
        return None, {"error": "Send open_date as YYYY-MM-DD."}
    if opened > today:
        return None, {"error": "open_date cannot be in the future."}
    return str(opened), None


UPDATABLE = set(FIELDS) | {"pao_guessed", "pao_expiry"}


def _changes(row, field, value):
    """고칠 칸들. 사람이 사용기간을 고치면 "종류로 예상" 표시를 지우고,
    사용기간을 종류로 예상해 둔 화장품의 종류를 바꾸면 사용기간도 새 종류로 다시 예상한다. 마지막 날은 늘 다시 계산"""
    changes = {field: value}
    if field == "pao_month":
        changes["pao_guessed"] = 0
    if field == "category" and row["pao_guessed"]:
        guessed = guess_pao(value)
        if guessed and guessed != row["pao_month"]:
            changes["pao_month"] = guessed
    open_date = changes.get("open_date", row["open_date"])
    pao = changes.get("pao_month", row["pao_month"])
    changes["pao_expiry"] = str(date_utils.add_month(date_utils.to_date(open_date), pao))
    return changes


def plan_update(conn, user_id, today, args):
    cos_id = _whole(args.get("cos_id"))
    field = args.get("field")
    if field not in FIELDS:
        return None, {"error": "field must be one of: " + ", ".join(FIELDS)}
    row = None
    if cos_id is not None:
        row = conn.execute("SELECT * FROM cosmetics WHERE user_id = ? AND id = ?", (user_id, cos_id)).fetchone()
    if row is None:
        return None, {"error": "This cos_id is not on the user's shelf. Call my_cosmetic_list or search_cos to find the id."}
    value, problem = _new_value(field, args.get("value"), today)
    if problem is not None:
        return None, problem
    if str(row[field]) == str(value):
        return None, {"error": "That is already the current value. Ask the user what they want to change."}
    changes = _changes(row, field, value)
    lines = [f"{row['brand']} {row['name']}", f"{FIELDS[field]}: {_shown(field, row[field])} → {_shown(field, value)}"]
    if field != "pao_month" and "pao_month" in changes:
        lines.append(f"사용기간도 새 종류로 다시 예상: {row['pao_month']}개월 → {changes['pao_month']}개월")
    lines.append(f"{changes['pao_expiry']}까지 쓸 수 있어요")
    return {"kind": "update", "title": "이렇게 고칠까요?", "lines": lines}, {"cos_id": cos_id, "field": field, "value": value}


def plan(conn, user_id, today, tool, args):
    if tool == "insert_cos":
        return plan_insert(today, args)
    if tool == "update_cos":
        return plan_update(conn, user_id, today, args)
    return plan_delete(conn, user_id, args)


KEEP = ("brand", "name", "open_date", "pao_month", "pao_expiry", "category", "pao_guessed")


def execute(conn, user_id, today: date, tool, run):
    """확인을 누른 뒤. 사용자에게 보여 줄 {"text", "undo": (되돌리는 일, 값)} 또는 {"error"}"""
    if tool == "insert_cos":
        result = tools.insert_cos(conn, user_id, today, run["brand"], run["name"], pao_month=run["pao_month"],
                                  open_date=run["open_date"], category=run["category"])
        if "error" in result:
            return {"error": "등록하지 못했어요. 다시 말해 주세요."}
        return {"text": f"등록했어요. {run['brand']} {run['name']}, {result['pao_expiry']}까지예요.",
                "undo": ("undo_insert", {"cos_id": result["id"], "label": f"{run['brand']} {run['name']}"})}
    if tool == "delete_cos":
        row = conn.execute("SELECT * FROM cosmetics WHERE user_id = ? AND id = ?", (user_id, run["cos_id"])).fetchone()
        result = tools.delete_cos(conn, user_id, today, run["cos_id"], run["reason"])
        if row is None or "error" in result:
            return {"error": "이미 빠졌거나 없는 화장품이에요."}
        deleted_id = result.get("deleted_id") or conn.execute(
            "SELECT id FROM deleted WHERE user_id = ? AND reason = ? AND brand = ? AND name = ? AND created_at = ? AND days_open = ? "
            "ORDER BY id DESC LIMIT 1",
            (user_id, run["reason"], row["brand"], row["name"], str(today), result["days_open"])).fetchone()[0]
        conn.execute("UPDATE deleted SET cosmetic_id = ? WHERE user_id = ? AND id = ?", (row["id"], user_id, deleted_id))
        conn.commit()
        saved = {key: row[key] for key in ("id",) + KEEP}
        return {"text": f"화장대에서 뺐어요. {row['brand']} {row['name']}",
                "undo": ("undo_delete", {"row": saved, "deleted_id": deleted_id})}
    if tool == "update_cos" and run.get("field") in FIELDS:
        row = conn.execute("SELECT * FROM cosmetics WHERE user_id = ? AND id = ?", (user_id, run["cos_id"])).fetchone()
        if row is None:
            return {"error": "이미 빠졌거나 없는 화장품이에요."}
        field, value = run["field"], run["value"]
        changes = _changes(row, field, value)
        _set(conn, user_id, run["cos_id"], changes)
        conn.commit()
        label = f"{value if field == 'brand' else row['brand']} {value if field == 'name' else row['name']}"
        before = {"columns": {column: row[column] for column in changes}}
        return {"text": f"고쳤어요. {label}, {FIELDS[field]} {_shown(field, value)}",
                "undo": ("undo_update", {"cos_id": run["cos_id"], "before": before, "label": label})}
    return {"error": "할 수 없는 일이에요."}


def _set(conn, user_id, cos_id, columns):
    """칸 이름은 UPDATABLE 안에서만 오므로 SQL 에 바로 넣어도 된다. 바뀐 줄 수를 돌려준다"""
    assignments = ", ".join(f"{column} = ?" for column in columns)
    return conn.execute(f"UPDATE cosmetics SET {assignments} WHERE user_id = ? AND id = ?",
                        (*columns.values(), user_id, cos_id)).rowcount


def undo(conn, user_id, kind, args):
    """되돌리기. 등록은 흔적 없이 지우고, 빼기는 같은 번호로 화장대에 다시 넣고 뺀 기록도 지우고, 고치기는 고치기 전 값으로 돌린다"""
    if kind == "undo_insert":
        gone = conn.execute("DELETE FROM cosmetics WHERE user_id = ? AND id = ?", (user_id, args["cos_id"])).rowcount
        conn.execute("DELETE FROM cosmetic_ingredients WHERE user_id = ? AND cosmetic_id = ?", (user_id, args["cos_id"]))
        conn.commit()
        if gone == 0:
            return {"error": "이미 빠졌거나 없는 화장품이에요."}
        return {"text": f"등록을 되돌렸어요. {args['label']}"}
    if kind == "undo_delete":
        row = args["row"]
        keys = (("id",) if "id" in row else ()) + KEEP
        conn.execute(f"INSERT INTO cosmetics ({', '.join(keys)}, user_id) VALUES ({', '.join('?' * (len(keys) + 1))})",
                     tuple(row[key] for key in keys) + (user_id,))
        conn.execute("DELETE FROM deleted WHERE user_id = ? AND id = ?", (user_id, args["deleted_id"]))
        conn.commit()
        return {"text": f"화장대에 다시 넣었어요. {row['brand']} {row['name']}"}
    if kind == "undo_update":
        before = args["before"]
        columns = before.get("columns") or {before["field"]: before["value"], "pao_expiry": before["pao_expiry"],
                                            "pao_guessed": before["pao_guessed"]}
        if not set(columns) <= UPDATABLE:
            return {"error": "할 수 없는 일이에요."}
        gone = _set(conn, user_id, args["cos_id"], columns)
        conn.commit()
        if gone == 0:
            return {"error": "이미 빠졌거나 없는 화장품이에요."}
        return {"text": f"고친 것을 되돌렸어요. {args['label']}"}
    return {"error": "할 수 없는 일이에요."}


UNDO_SECONDS = 10 * 60


def _undo_signer(secret):
    return URLSafeTimedSerializer(secret, salt="nahwa-chat-undo")


def make_undo_token(secret, user_id, kind, args):
    return _undo_signer(secret).dumps({"u": user_id, "k": kind, "a": args, "n": secrets.token_hex(8)})


def read_undo_token(secret, token):
    try:
        data = _undo_signer(secret).loads(token, max_age=UNDO_SECONDS)
    except (BadSignature, ValueError):
        return None
    if not isinstance(data, dict) or not {"u", "k", "a", "n"} <= set(data):
        return None
    return data
