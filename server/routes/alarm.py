"""알림 화면: 앞으로 올 알림 다섯 개"""
from datetime import date, timedelta

from fastapi import APIRouter

from cosmetics.cosmetic import from_dict
from db import storage
from notify import message
from server.deps import Uid

router = APIRouter(prefix="/api")


@router.get("/alarm")
def coming_alarms(uid: Uid):
    today = date.today()
    coming = []
    for row in storage.load_all(uid):
        cos = from_dict(row)
        nxt = message.next_alarm(cos.left)
        if nxt is not None:
            coming.append((nxt[0], cos.name, nxt[1]))
    coming.sort(key=lambda x: x[0])
    rows = []
    for days, name, text in coming[:5]:
        day = today + timedelta(days=days)
        when = "오늘" if days == 0 else f"{day.month}월 {day.day}일"
        rows.append({"when": when, "name": name, "text": text})
    return {"coming": rows}
