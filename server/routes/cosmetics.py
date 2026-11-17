"""화장대: 종류 목록 · 목록 · 한 개 보기 · 등록 · 수정 · 버리기"""
from typing import Optional, Union

from fastapi import APIRouter
from pydantic import BaseModel

from cosmetics import category, date_utils, report
from db import storage
from server.deps import Uid, error
from server.shapes import cosmetic

router = APIRouter(prefix="/api")

REASONS = ("used_up", "expired", "not_suitable", "mistake")


class CosmeticForm(BaseModel):
    """등록 · 수정 화면에서 보내는 칸. 검사는 read_form 이 한다 (화면에 보여 줄 말을 정하려고)"""
    brand: Optional[str] = None
    name: Optional[str] = None
    open_date: Optional[str] = None
    category: Optional[str] = None
    pao_month: Union[int, str, None] = None


class Reason(BaseModel):
    reason: Optional[str] = None


def read_form(form: CosmeticForm):
    """보낸 칸을 저장할 모양으로 바꾼다. (자료, 문제) 중 하나는 None"""
    item = {
        "brand": (form.brand or "").strip(),
        "name": (form.name or "").strip(),
        "open_date": form.open_date or "",
        "category": form.category or None,
    }
    if item["brand"] == "" or item["name"] == "":
        return None, "브랜드와 제품명을 적어 주세요."
    try:
        date_utils.to_date(item["open_date"])
    except (ValueError, IndexError):
        return None, "개봉일을 다시 확인해주세요."
    pao = form.pao_month
    if pao in (None, ""):
        item["pao_month"] = category.guess_pao(item["category"])
        item["pao_guessed"] = 1
        if item["pao_month"] is None:
            return None, "종류를 고르거나 개봉 후 사용기간을 입력해주세요."
        return item, None
    try:
        item["pao_month"] = int(pao)
    except (TypeError, ValueError):
        return None, "개봉 후 사용기간은 숫자로 입력해주세요."
    if item["pao_month"] <= 0:
        return None, "개봉 후 사용기간은 1 이상이어야 해요."
    item["pao_guessed"] = 0
    return item, None


@router.get("/categories")
def categories():
    groups = [{"name": big, "icon": category.FRIEND.get(big, "nahwamon"), "smalls": smalls}
              for big, smalls in category.CATEGORIES.items()]
    return {"groups": groups}


@router.get("/cosmetics")
def list_cosmetics(uid: Uid):
    items = [cosmetic(row) for row in storage.load_all(uid)]
    items.sort(key=lambda c: c["left"])
    return {"items": items}


@router.get("/cosmetics/{cid}")
def get_cosmetic(cid: int, uid: Uid):
    row = storage.get_item(cid, uid)
    if row is None:
        return error("없는 화장품이에요.", 404)
    return cosmetic(row)


@router.post("/cosmetics")
def add_cosmetic(form: CosmeticForm, uid: Uid):
    item, problem = read_form(form)
    if problem:
        return error(problem)
    storage.add_item(item, uid)
    return {"ok": True}


@router.put("/cosmetics/{cid}")
def edit_cosmetic(cid: int, form: CosmeticForm, uid: Uid):
    row = storage.get_item(cid, uid)
    if row is None:
        return error("없는 화장품이에요.", 404)
    item, problem = read_form(form)
    if problem:
        return error(problem)
    row.update(item)
    storage.update_item(row, uid)
    return {"ok": True}


@router.post("/cosmetics/{cid}/delete")
def delete_cosmetic(cid: int, body: Reason, uid: Uid):
    row = storage.get_item(cid, uid)
    if row is None:
        return error("없는 화장품이에요.", 404)
    if body.reason not in REASONS:
        return error("버리는 이유를 골라 주세요.")
    report.add_record(body.reason, date_utils.days_open(row["open_date"]), row["pao_month"],
                      row["brand"], row["name"], row["category"], uid, cid)
    storage.delete_item(cid, uid)
    return {"ok": True}
