"""전성분: 화장품 한 개의 전성분 보기 · 저장 · 사진으로 읽기, 나에게 안 맞았던 성분"""
import asyncio
import logging
from contextlib import closing
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, File, UploadFile
from pydantic import BaseModel, Field

from ai import ingredient_reader, ingredient_roles, vision
from cosmetics import ingredients
from db import storage
from server.deps import Session, Uid, error
from server.routes import photo as photo_gate

router = APIRouter(prefix="/api")
log = logging.getLogger("nahwa")


class IngredientBody(BaseModel):
    """붙여 넣은 글자(text) 또는 이미 나눈 목록(names) 중 하나"""
    text: Optional[str] = Field(default=None, max_length=8000)
    names: Optional[list[str]] = Field(default=None, max_length=ingredients.MAX_ITEMS)


NOT_MINE = "없는 화장품이에요."


def _listed(conn, uid, names, background, is_guest):
    """화면이 받는 모양: 성분 목록, 그중 예전에 안 맞았던 제품에 자주 있던 성분, 성분마다 하는 일(AI 분류).
    이 사람의 묶음으로 물을 성분이 있으면 응답을 보낸 뒤 뒤에서 분류한다 (다음에 볼 때 보인다).
    둘러보기 손님은 묻지 않는다: 누르기만 하면 생기는 계정이라, 손님 둘이면 혼자서 "두 사람 확인"을 만들 수 있어서"""
    if not is_guest and ingredients.to_ask(conn, uid, names, datetime.now().strftime(ingredient_roles.STAMP)):
        background.add_task(ingredient_roles.fill, names, uid)
    return {"names": names, "suspects": ingredients.flagged(conn, uid, names), "roles": ingredients.roles_of(conn, uid, names)}


@router.get("/cosmetics/{cid}/ingredients")
def get_ingredients(cid: int, uid: Uid, session: Session, background: BackgroundTasks):
    with closing(storage.connect()) as conn:
        if not ingredients.owns(conn, uid, cid):
            return error(NOT_MINE, 404)
        return _listed(conn, uid, ingredients.load(conn, uid, cid), background, bool(session.get("guest")))


@router.put("/cosmetics/{cid}/ingredients")
def save_ingredients(cid: int, body: IngredientBody, uid: Uid, session: Session, background: BackgroundTasks):
    names = body.names if body.names is not None else ingredients.parse(body.text or "")
    with closing(storage.connect()) as conn:
        if not ingredients.owns(conn, uid, cid):
            return error(NOT_MINE, 404)
        return _listed(conn, uid, ingredients.save(conn, uid, cid, names), background, bool(session.get("guest")))


@router.post("/cosmetics/{cid}/ingredients/photo")
async def read_ingredient_photo(cid: int, uid: Uid, session: Session, photo: Optional[UploadFile] = File(None)):
    """사진에서 읽은 목록만 돌려준다. 저장은 화면에서 확인한 뒤 PUT 으로"""
    if photo is not None and not await asyncio.to_thread(_owns, uid, cid):
        return error(NOT_MINE, 404)
    data, problem = await photo_gate.take(photo, uid, session, "전성분을 붙여 넣어")
    if problem:
        return problem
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
