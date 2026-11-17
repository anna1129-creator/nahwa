"""나화몬 실행 기록: 한 번 말할 때마다 어떤 도구를 몇 바퀴 불렀고, 얼마나 걸렸고, 토큰을 얼마나 썼고, 실패했는지. 사용자가 적은 글은 남기지 않는다"""
import json
from datetime import datetime

from db.sql import prefix_range


STATUS_NAME = {"ok": "답함", "too_long": "바퀴 수 초과", "busy": "붐빔", "error": "오류"}


def add(conn, user_id, status, rounds=0, tools=(), cards=0, links=0, ms=0, error="", model="", tokens_in=0, tokens_out=0):
    conn.execute(
        "INSERT INTO agent_runs (user_id, status, rounds, tools, cards, links, ms, error, model, tokens_in, tokens_out, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (user_id, status, rounds, json.dumps(list(tools)), cards, links, ms, error[:200], model, tokens_in, tokens_out,
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()


def summary(conn, day):
    """그날의 횟수 · 결과별 횟수 · 평균 시간(밀리초) · 평균 토큰(입력+출력) · 도구별 횟수"""
    rows = conn.execute("SELECT status, tools, ms, tokens_in, tokens_out FROM agent_runs WHERE created_at >= ? AND created_at < ?",
                        prefix_range(day)).fetchall()
    by_status, tools = {}, {}
    for row in rows:
        by_status[row["status"]] = by_status.get(row["status"], 0) + 1
        for name in json.loads(row["tools"]):
            tools[name] = tools.get(name, 0) + 1
    total = len(rows)
    return {
        "total": total,
        "failed": total - by_status.get("ok", 0),
        "avg_ms": round(sum(row["ms"] for row in rows) / total) if total else 0,
        "avg_tokens": round(sum(row["tokens_in"] + row["tokens_out"] for row in rows) / total) if total else 0,
        "by_status": by_status,
        "tools": sorted(tools.items(), key=lambda item: -item[1]),
    }


def failures(conn, limit=20):
    rows = conn.execute("SELECT status, rounds, tools, ms, error, created_at FROM agent_runs WHERE status <> 'ok' "
                        "ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [{"status": STATUS_NAME.get(row["status"], row["status"]), "rounds": row["rounds"], "tools": json.loads(row["tools"]),
             "ms": row["ms"], "error": row["error"], "created_at": row["created_at"]} for row in rows]
