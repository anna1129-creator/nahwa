"""
정원: 밭(심기 · 물 · 뽑기 · 벌레 · 영양제) · 오늘의 퀘스트 · 점수 바꾸기.
무엇을 누르든 바뀐 정원 전체(마을 포함)와 그때 일어난 일(events)을 돌려준다
"""
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from content import quiz
from game import garden, garden_rpg, village
from server.deps import Spot, Uid

router = APIRouter(prefix="/api/garden")

RARE_FLOWERS = {"": 1, "shiny": 2, "rainbow": 3}   # 희귀 꽃을 따면 창고에 들어가는 송이 수


class Slot(BaseModel):
    slot: Spot = -1


class Plant(BaseModel):
    slot: Spot = -1
    kind: Optional[str] = None


class QuestId(BaseModel):
    id: str = ""


def _kinds(level):
    rows = []
    for kind, (name, waits, points) in garden.KINDS.items():
        unlock = garden_rpg.UNLOCK.get(kind, 1)
        rows.append({"kind": kind, "name": name, "times": " → ".join(garden.wait_text(m) for m in waits),
                     "points": points, "level": unlock, "locked": level < unlock})
    return rows


def _picks(uid):
    return [{"kind": p["kind"], "name": (garden.RARE_NAMES[p["rare"]] + " " + garden.KINDS[p["kind"]][0]).strip(),
             "rare": p["rare"], "month": p["when"].month, "day": p["when"].day}
            for p in garden.pick_log(uid)]


def state(uid, reward=None, events=None):
    """정원 화면에 필요한 것 전부"""
    g = garden.load(uid)
    rpg = garden_rpg.state(uid)
    picks = _picks(uid)
    return {
        "seeds": g["seeds"],
        "score": g["score"],
        "picked": g["picked"],
        "gift": g["gift"],
        "coupons": g["coupons"],
        "tickets": quiz.ticket_count(uid),
        "can_make": g["can_make"],
        "plots": g["plots"],
        "kinds": _kinds(rpg["level"]),
        "picks": picks,
        "older_picks": max(0, g["picked"] - len(picks)),
        "reward": reward,
        "rpg": rpg,
        "village": village.state(uid, plots=len(g["plots"])),
        "events": events or [],
        "rules": {"daily_seeds": garden.DAILY_SEEDS, "coupon_every": garden.COUPON_EVERY, "pest_hp": garden.PEST_HP},
    }


@router.get("")
def garden_state(uid: Uid):
    return state(uid)


@router.post("/plant")
def plant(body: Plant, uid: Uid):
    events = []
    if garden_rpg.can_plant(uid, body.kind) and garden.plant(uid, body.slot, body.kind):
        events = garden_rpg.record(uid, "plant")
    return state(uid, events=events)


@router.post("/water")
def water(body: Slot, uid: Uid):
    events = []
    if garden.water(uid, body.slot, pest_chance=village.pest_chance(uid)):
        events = garden_rpg.record(uid, "water")
        plot = garden.load(uid)["plots"][body.slot]
        if plot and plot["pest"]:
            events.append({"type": "pest", "slot": body.slot})
    return state(uid, events=events)


@router.post("/pick")
def pick(body: Slot, uid: Uid):
    got = garden.harvest(uid, body.slot, luck=village.luck(uid))
    events = []
    if got["points"]:
        flowers = RARE_FLOWERS.get(got["rare"], 1)
        village.add_item(uid, got["kind"], flowers)
        events = [{"type": "pick", **got}, {"type": "flower", "kind": got["kind"], "count": flowers}]
        events += garden_rpg.record(uid, "pick", exp=garden_rpg.pick_exp(got["points"]))
    return state(uid, events=events)


@router.post("/shoo")
def shoo(body: Slot, uid: Uid):
    events = []
    if garden.shoo(uid, body.slot):
        events = [{"type": "shoo", "slot": body.slot}] + garden_rpg.record(uid, "shoo")
    return state(uid, events=events)


@router.post("/tonic")
def tonic(body: Slot, uid: Uid):
    events = []
    if garden_rpg.tonics(uid) > 0 and garden.tonic(uid, body.slot) and garden_rpg.use_tonic(uid):
        events = [{"type": "tonic", "slot": body.slot}]
    return state(uid, events=events)


@router.post("/quest")
def quest(body: QuestId, uid: Uid):
    return state(uid, events=garden_rpg.claim(uid, body.id))


@router.post("/coupon")
def make_coupon(uid: Uid):
    return state(uid, "coupon" if garden.make_coupon(uid) else None)


@router.post("/ticket")
def make_ticket(uid: Uid):
    return state(uid, "ticket" if garden.make_ticket(uid) else None)
