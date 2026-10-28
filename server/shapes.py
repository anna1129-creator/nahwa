"""화면에 보내는 자료의 모양 (화장품 한 개)"""
from cosmetics import category
from cosmetics.cosmetic import Cosmetic, from_dict


def cosmetic(row):
    cos = from_dict(row)
    return {
        "id": cos.id,
        "brand": cos.brand,
        "name": cos.name,
        "category": row.get("category"),
        "icon": category.friend(row.get("category")),
        "open_date": cos.dating,
        "pao_month": cos.pao_month,
        "pao_guessed": bool(row.get("pao_guessed")),
        "left": cos.left,
        "flower": cos.flower,
        "hot": cos.left <= Cosmetic.WILT_DAYS,
    }
