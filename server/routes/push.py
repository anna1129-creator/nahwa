"""알림 구독 · 구독 끊기 · 하루 한 번 알림 보내기(크론이 부름)"""
import hmac

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from db import storage
from notify import push
from server import settings
from server.deps import Uid

router = APIRouter(include_in_schema=False)


class Keys(BaseModel):
    p256dh: str
    auth: str


class Subscription(BaseModel):
    endpoint: str
    keys: Keys


class Endpoint(BaseModel):
    endpoint: str


@router.post("/subscribe")
def subscribe(uid: Uid, sub: Subscription):
    storage.save_subscription(uid, sub.endpoint, sub.keys.p256dh, sub.keys.auth)
    return {"ok": True}


@router.post("/unsubscribe")
def unsubscribe(uid: Uid, sub: Endpoint):
    storage.delete_subscription(uid, sub.endpoint)
    return {"ok": True}


@router.get("/cron/send")
def cron_send(request: Request):
    """열쇠(X-Cron-Key)가 맞을 때만 보낸다. 틀리면 없는 주소처럼 404"""
    key = settings.cron_key()
    given = request.headers.get("X-Cron-Key", "")
    if key == "" or not hmac.compare_digest(key.encode(), given.encode()):
        return JSONResponse({"ok": False}, status_code=404)
    return {"ok": True, "sent": push.send_all()}
