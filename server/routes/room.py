"""나화몬 방: 정원 점수 · 심리테스트 수"""
from fastapi import APIRouter

from content import quiz
from game import garden
from server.deps import Uid

router = APIRouter(prefix="/api")


@router.get("/room")
def room(uid: Uid):
    return {"score": garden.score(uid), "tests": len(quiz.TESTS)}
