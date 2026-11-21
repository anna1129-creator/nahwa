"""나 (로그인한 사람의 기본 정보) · 앱으로 열었다는 기록 · 둘러보기 견본 넣기 · 계정 삭제"""
from datetime import date

from fastapi import APIRouter

from cosmetics import demo
from db import stats, storage
from game import garden
from server import settings
from server.deps import Session, Uid, error

router = APIRouter(prefix="/api")


@router.get("/me")
def me(uid: Uid, session: Session):
    return {
        "guest": bool(session.get("guest")),
        "seeds": garden.seeds(uid),
        "admin": stats.is_admin(storage.get_sub(uid), settings.admin_sub()),
        "vapid_key": settings.vapid_public_key(),
    }


@router.post("/app-open")
def app_open(uid: Uid, session: Session):
    """Play 에서 받은 앱 안에서 열렸다고 화면이 알려 주면 하루 한 번 적는다. 체험 계정은 세지 않는다"""
    today = str(date.today())
    if not session.get("guest") and session.get("app_day") != today:
        conn = storage.connect()
        stats.record_app_open(conn, uid, today)
        conn.close()
        session["app_day"] = today
    return {"ok": True}


@router.post("/demo/sample")
def demo_sample(uid: Uid, session: Session):
    if not session.get("guest"):
        return error("예시 화장품은 둘러보기에서만 넣을 수 있어요.", 403)
    for item in demo.sample_items(date.today()):
        storage.add_item(item, uid)
    return {"ok": True}


@router.post("/account/delete")
def delete_account(uid: Uid, session: Session):
    storage.delete_user(uid)
    session.clear()
    return {"ok": True}
