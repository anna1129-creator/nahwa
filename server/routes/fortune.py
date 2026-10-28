"""포춘쿠키: 오늘의 쿠키 · 쿠폰으로 하나 더"""
from datetime import date

from fastapi import APIRouter

from content import fortune
from game import garden
from server.deps import Uid

router = APIRouter(prefix="/api")


@router.get("/fortune")
def today_fortune(uid: Uid):
    extra = garden.extra_today(uid)
    day = str(date.today())
    if extra > 0:
        day = f"{day}-{extra}"
    return {
        "say": fortune.pick(uid, date.today(), extra),
        "day": day,
        "extra": extra > 0,
        "coupons": garden.coupon_count(uid),
    }


@router.post("/fortune/more")
def one_more(uid: Uid):
    garden.use_coupon(uid)
    return today_fortune(uid)
