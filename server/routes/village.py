"""나화 마을: 건물 짓기 · 열기 · 레벨 올리기 · 바로 끝내기 · 꿀 · 공방 · 부탁 · 가게 · 밭 넓히기 · 꾸미기.
정원과 같은 /api/garden/... 아래에 있고, 정원 전체를 돌려준다"""
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from game import village
from server.deps import Spot, Uid
from server.routes.garden import Slot, state

router = APIRouter(prefix="/api/garden")


class Kind(BaseModel):
    kind: str = ""


class Recipe(BaseModel):
    recipe: str = ""


class Item(BaseModel):
    item: str = ""


class Decor(BaseModel):
    spot: Spot = -1
    kind: Optional[str] = None   # 비우면 그 자리의 꾸미기를 치운다


@router.post("/build")
def build(body: Kind, uid: Uid):
    return state(uid, events=village.build(uid, body.kind))


@router.post("/open")
def open_building(body: Kind, uid: Uid):
    return state(uid, events=village.open_building(uid, body.kind))


@router.post("/upgrade")
def upgrade(body: Kind, uid: Uid):
    return state(uid, events=village.upgrade(uid, body.kind))


@router.post("/rush")
def rush(body: Kind, uid: Uid):
    return state(uid, events=village.rush(uid, body.kind))


@router.post("/collect")
def collect(uid: Uid):
    return state(uid, events=village.collect(uid))


@router.post("/craft")
def craft(body: Recipe, uid: Uid):
    return state(uid, events=village.craft(uid, body.recipe))


@router.post("/take")
def take(uid: Uid):
    return state(uid, events=village.take(uid))


@router.post("/deliver")
def deliver(body: Slot, uid: Uid):
    return state(uid, events=village.deliver(uid, body.slot))


@router.post("/skip")
def skip(body: Slot, uid: Uid):
    return state(uid, events=village.skip(uid, body.slot))


@router.post("/seed")
def buy_seed(uid: Uid):
    return state(uid, events=village.buy_seed(uid))


@router.post("/sell")
def sell(body: Item, uid: Uid):
    return state(uid, events=village.sell(uid, body.item))


@router.post("/plot")
def buy_plot(uid: Uid):
    return state(uid, events=village.buy_plot(uid))


@router.post("/decor")
def place_decor(body: Decor, uid: Uid):
    if body.kind is None:
        return state(uid, events=village.clear(uid, body.spot))
    return state(uid, events=village.place(uid, body.spot, body.kind))
