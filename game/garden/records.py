"""딴 꽃의 기록: 꽃다발 통 · 도감"""
from game.garden import tables
from game.garden.rules import KINDS


def picks(user_id):
    """꽃다발 통에 든 꽃. 최근에 딴 것부터 (종류, 딴 시각) 목록과, 기록이 생기기 전에 딴 꽃 수를 돌려준다."""
    conn = tables.connect()
    rows = conn.execute("SELECT kind, picked_at FROM garden_picks WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()
    stats = conn.execute("SELECT picked FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    found = [(r["kind"], tables.to_time(r["picked_at"])) for r in rows if r["kind"] in KINDS]
    total = stats["picked"] if stats is not None else 0
    return found, max(0, total - len(rows))


def pick_log(user_id):
    """꽃다발 통에 든 꽃을 최근에 딴 것부터 [{"kind", "when", "rare"}] 로 돌려준다 (희귀 꽃까지 보여 줄 때 씀)."""
    conn = tables.connect()
    rows = conn.execute("SELECT kind, picked_at, rare FROM garden_picks WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()
    conn.close()
    return [{"kind": r["kind"], "when": tables.to_time(r["picked_at"]), "rare": r["rare"]} for r in rows if r["kind"] in KINDS]


def dex(user_id):
    """도감: 한 번이라도 딴 (꽃 종류, 희귀 이름) 묶음"""
    conn = tables.connect()
    rows = conn.execute("SELECT DISTINCT kind, rare FROM garden_picks WHERE user_id=?", (user_id,)).fetchall()
    conn.close()
    return {(r["kind"], r["rare"]) for r in rows if r["kind"] in KINDS}
