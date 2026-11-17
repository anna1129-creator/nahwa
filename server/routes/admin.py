"""관리자 화면의 숫자들 (관리자 계정이 아니면 없는 주소처럼 404)"""
from datetime import date

from fastapi import APIRouter

from ai.agent import reports, runs
from db import stats, storage
from server import settings
from server.deps import Uid, error

router = APIRouter(prefix="/api")

REASON_NAME = {"used_up": "다 씀", "expired": "기한 지남", "not_suitable": "안 맞음", "mistake": "잘못 등록"}


def _bars(rows, names=None):
    return [{"name": (names or {}).get(name, name), "count": count, "percent": percent}
            for name, count, percent in stats.with_percent(rows)]


@router.get("/admin")
def admin(uid: Uid):
    if not stats.is_admin(storage.get_sub(uid), settings.admin_sub()):
        return error("없는 화면이에요.", 404)
    today = str(date.today())
    conn = storage.connect()
    photo_total, photo_ok = stats.photo_counts(conn)
    day_in, day_out = stats.token_usage(conn, today)
    month_in, month_out = stats.token_usage(conn, today[:7])
    numbers = {
        "users": stats.count_users(conn),
        "today_visit": stats.count_visitors(conn, today),
        "month_visit": stats.count_visitors(conn, today[:7]),
        "photo_total": photo_total,
        "photo_ok": photo_ok,
        "rate": stats.success_rate(photo_total, photo_ok),
        "day_tokens": day_in + day_out,
        "month_tokens": month_in + month_out,
        "kinds": _bars(stats.cosmetics_by_category(conn)),
        "reasons": _bars(stats.deleted_by_reason(conn), REASON_NAME),
        "chat_reports": reports.recent(conn),
    }
    run_day = runs.summary(conn, today)
    numbers["agent"] = {
        "total": run_day["total"],
        "failed": run_day["failed"],
        "avg_ms": run_day["avg_ms"],
        "avg_tokens": run_day["avg_tokens"],
        "tools": _bars(run_day["tools"]),
        "failures": runs.failures(conn),
    }
    conn.close()
    return numbers
