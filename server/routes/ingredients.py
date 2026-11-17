"""전성분: 화장품 한 개의 전성분 보기 · 저장"""
from contextlib import closing
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

from cosmetics import ingredients
from db import storage
from server.deps import Uid, error

router = APIRouter(prefix="/api")


class IngredientBody(BaseModel):
    """붙여 넣은 글자(text) 또는 이미 나눈 목록(names) 중 하나"""
    text: Optional[str] = Field(default=None, max_length=8000)
    names: Optional[list[str]] = Field(default=None, max_length=ingredients.MAX_ITEMS)


@router.get("/cosmetics/{cid}/ingredients")
def get_ingredients(cid: int, uid: Uid):
    if storage.get_item(cid, uid) is None:
        return error("없는 화장품이에요.", 404)
    with closing(storage.connect()) as conn:
        return {"names": ingredients.load(conn, uid, cid)}


@router.put("/cosmetics/{cid}/ingredients")
def save_ingredients(cid: int, body: IngredientBody, uid: Uid):
    if storage.get_item(cid, uid) is None:
        return error("없는 화장품이에요.", 404)
    names = body.names if body.names is not None else ingredients.parse(body.text or "")
    with closing(storage.connect()) as conn:
        return {"names": ingredients.save(conn, uid, cid, names)}
