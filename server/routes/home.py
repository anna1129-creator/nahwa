"""홈 화면: 오늘 날짜 · 곧 지나는 수 · 지난 수 · 가장 급한 화장품"""
from datetime import date

from fastapi import APIRouter

from cosmetics import report
from db import storage
from server.deps import Uid
from server.shapes import cosmetic

router = APIRouter(prefix="/api")


@router.get("/home")
def home(uid: Uid):
    counts = report.summary(uid)
    items = [cosmetic(row) for row in storage.load_all(uid)]
    waiting = [c for c in items if c["left"] >= 0]
    today = date.today()
    return {
        "today": {"month": today.month, "day": today.day, "weekday": "월화수목금토일"[today.weekday()]},
        "soon": counts["임박"],
        "gone": counts["지남"],
        "count": len(items),
        "hurry": min(waiting, key=lambda c: c["left"]) if waiting else None,
    }
