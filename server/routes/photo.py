"""사진 읽기: 상자 사진을 Gemini 로 읽어 브랜드 · 제품명 · 사용기간을 돌려준다 (사진은 남기지 않는다)"""
import asyncio
import logging
from typing import Optional

from fastapi import APIRouter, File, UploadFile

from ai import usage, vision
from server.deps import Session, error

router = APIRouter(prefix="/api")
log = logging.getLogger("nahwa")

GUEST_PHOTOS = 3   # 둘러보기 손님이 써 볼 수 있는 횟수


@router.post("/photo")
async def read_photo(session: Session, photo: Optional[UploadFile] = File(None)):
    if photo is None:
        return error("사진이 없어요.")
    data = await photo.read()
    if await asyncio.to_thread(usage.over_budget):
        return error("이번 달 예산을 다 썼어요. 직접 입력해 주세요.", 503)
    if session.get("guest"):
        if session.get("photo_count", 0) >= GUEST_PHOTOS:
            return error(f"둘러보기에서는 사진 인식을 {GUEST_PHOTOS}번까지 써 볼 수 있어요. 직접 입력해 보세요.", 403)
        session["photo_count"] = session.get("photo_count", 0) + 1
    try:
        read = await vision.read_photo(data)
    except vision.Busy:
        return error("지금 사진 읽기가 붐벼요. 잠시 뒤 다시 찍거나 직접 입력해 주세요.", 503)
    except Exception:
        log.exception("photo")
        return error("사진을 못 읽었어요. 직접 입력해 주세요.", 500)
    return {"read": read}
