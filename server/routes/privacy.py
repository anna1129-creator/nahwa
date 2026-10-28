"""개인정보처리방침에 적는 연락처 (로그인 없이 볼 수 있다). 본문은 화면 쪽 features/privacy/PolicyText.tsx 에 있다"""
import os

from fastapi import APIRouter

router = APIRouter(prefix="/api")


@router.get("/privacy")
def privacy():
    return {"contact": os.getenv("VAPID_SUBJECT", "").replace("mailto:", "")}
