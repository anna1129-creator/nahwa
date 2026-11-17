"""사진 읽기: 상자 사진을 Gemini 로 읽어 브랜드 · 제품명 · 사용기간을 돌려준다 (사진은 남기지 않는다)"""
import asyncio
import logging
from contextlib import closing
from datetime import date
from typing import Optional

from fastapi import APIRouter, File, UploadFile

from ai import usage, vision
from ai.agent import quota
from db import storage
from server.deps import Session, Uid, error

router = APIRouter(prefix="/api")
log = logging.getLogger("nahwa")

GUEST_PHOTOS = 3   # 둘러보기 손님이 써 볼 수 있는 횟수 (상자 · 전성분 사진을 합쳐서)
DAILY_PHOTOS = 30
MAX_MB = 10
MAX_BYTES = MAX_MB * 1024 * 1024


def _count(uid, is_guest, instead):
    """사진 읽기 횟수를 서버 DB 에 센다 (나화몬 말하기와 같은 표, 키 끝에 :photo). 넘었으면 돌려줄 오류"""
    with closing(storage.connect()) as conn:
        if is_guest:
            if not quota.take(conn, uid, f"{quota.EVER}:photo", GUEST_PHOTOS):
                return error(f"둘러보기에서는 사진 인식을 {GUEST_PHOTOS}번까지 써 볼 수 있어요. {instead} 보세요.", 403)
        elif not quota.take(conn, uid, f"{date.today()}:photo", DAILY_PHOTOS):
            return error(f"오늘은 사진 읽기를 {DAILY_PHOTOS}번 다 썼어요. {instead} 주세요.", 429)
    return None


async def take(photo, uid, session, instead):
    """사진을 받아 크기 · 예산 · 횟수를 본다. (사진 바이트, None) 또는 (None, 돌려줄 오류).
    instead 는 사진 대신 할 일 ("직접 입력해", "전성분을 붙여 넣어")"""
    if photo is None:
        return None, error("사진이 없어요.")
    data = await photo.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        return None, error(f"사진이 너무 커요. {MAX_MB}MB 아래로 보내 주세요.", 413)
    if await asyncio.to_thread(usage.over_budget):
        return None, error(f"이번 달 예산을 다 썼어요. {instead} 주세요.", 503)
    limited = await asyncio.to_thread(_count, uid, bool(session.get("guest")), instead)
    return (None, limited) if limited else (data, None)


@router.post("/photo")
async def read_photo(uid: Uid, session: Session, photo: Optional[UploadFile] = File(None)):
    data, problem = await take(photo, uid, session, "직접 입력해")
    if problem:
        return problem
    try:
        read = await vision.read_photo(data)
    except vision.Busy:
        return error("지금 사진 읽기가 붐벼요. 잠시 뒤 다시 찍거나 직접 입력해 주세요.", 503)
    except Exception:
        log.exception("photo")
        return error("사진을 못 읽었어요. 직접 입력해 주세요.", 500)
    return {"read": read}
