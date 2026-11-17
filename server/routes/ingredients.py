"""전성분: 화장품 한 개의 전성분 보기 · 저장 · 사진으로 읽기, 나에게 안 맞았던 성분"""
import asyncio
import logging
from contextlib import closing
from typing import Optional

from fastapi import APIRouter, File, UploadFile
from pydantic import BaseModel, Field

from ai import ingredient_reader, usage, vision
from cosmetics import ingredients
from db import storage
from server.deps import Session, Uid, error
from server.routes.photo import GUEST_PHOTOS

router = APIRouter(prefix="/api")
log = logging.getLogger("nahwa")


class IngredientBody(BaseModel):
    """붙여 넣은 글자(text) 또는 이미 나눈 목록(names) 중 하나"""
    text: Optional[str] = Field(default=None, max_length=8000)
    names: Optional[list[str]] = Field(default=None, max_length=ingredients.MAX_ITEMS)


NOT_MINE = "없는 화장품이에요."


@router.get("/cosmetics/{cid}/ingredients")
def get_ingredients(cid: int, uid: Uid):
    with closing(storage.connect()) as conn:
        if not ingredients.owns(conn, uid, cid):
            return error(NOT_MINE, 404)
        return {"names": ingredients.load(conn, uid, cid)}


@router.put("/cosmetics/{cid}/ingredients")
def save_ingredients(cid: int, body: IngredientBody, uid: Uid):
    names = body.names if body.names is not None else ingredients.parse(body.text or "")
    with closing(storage.connect()) as conn:
        if not ingredients.owns(conn, uid, cid):
            return error(NOT_MINE, 404)
        return {"names": ingredients.save(conn, uid, cid, names)}


@router.post("/cosmetics/{cid}/ingredients/photo")
async def read_ingredient_photo(cid: int, uid: Uid, session: Session, photo: Optional[UploadFile] = File(None)):
    """사진에서 읽은 목록만 돌려준다. 저장은 화면에서 확인한 뒤 PUT 으로"""
    if photo is None:
        return error("사진이 없어요.")
    if not await asyncio.to_thread(_owns, uid, cid):
        return error(NOT_MINE, 404)
    data = await photo.read()
    if await asyncio.to_thread(usage.over_budget):
        return error("이번 달 예산을 다 썼어요. 전성분을 붙여 넣어 주세요.", 503)
    if session.get("guest"):
        if session.get("photo_count", 0) >= GUEST_PHOTOS:
            return error(f"둘러보기에서는 사진 인식을 {GUEST_PHOTOS}번까지 써 볼 수 있어요. 전성분을 붙여 넣어 보세요.", 403)
        session["photo_count"] = session.get("photo_count", 0) + 1
    try:
        names = await ingredient_reader.read(data)
    except vision.Busy:
        return error("지금 사진 읽기가 붐벼요. 잠시 뒤 다시 찍거나 전성분을 붙여 넣어 주세요.", 503)
    except Exception:
        log.exception("ingredient photo")
        return error("사진을 못 읽었어요. 전성분을 붙여 넣어 주세요.", 500)
    if not names:
        return error("전성분을 찾지 못했어요. 성분 목록이 잘 보이게 가까이 찍어 주세요.", 422)
    return {"names": names}


def _owns(uid, cid):
    with closing(storage.connect()) as conn:
        return ingredients.owns(conn, uid, cid)


@router.get("/ingredients/suspects")
def get_suspects(uid: Uid):
    with closing(storage.connect()) as conn:
        return ingredients.suspects(conn, uid)
