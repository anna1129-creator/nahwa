"""나 (로그인한 사람의 기본 정보) · 둘러보기 견본 넣기 · 계정 삭제"""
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


@router.post("/demo/sample")
def demo_sample(uid: Uid, session: Session):
    if not session.get("guest"):
        return error("둘러보기에서만 넣을 수 있어요.", 403)
    for item in demo.sample_items(date.today()):
        storage.add_item(item, uid)
    return {"ok": True}


@router.post("/account/delete")
def delete_account(uid: Uid, session: Session):
    storage.delete_user(uid)
    session.clear()
    return {"ok": True}
