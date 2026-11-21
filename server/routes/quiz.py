"""심리테스트: 목록 · 문항 · 답 보내기 · 결과"""
from fastapi import APIRouter
from pydantic import BaseModel

from content import quiz
from game import garden
from server.deps import Uid, error

router = APIRouter(prefix="/api")


class Answers(BaseModel):
    answers: str = ""


def last_of(uid, key, results):
    name = quiz.last_result(uid, key)
    if name is None:
        return None
    return {"name": name, "title": results[name][0]}


@router.get("/quiz")
def tests(uid: Uid):
    first = quiz.enter(uid)
    rows = []
    for key, (title, tag, questions, results, cover) in quiz.TESTS.items():
        rows.append({"key": key, "title": title, "tag": tag, "count": len(questions),
                     "cover": list(cover), "last": last_of(uid, key, results)})
    return {"first": first, "tickets": quiz.ticket_count(uid), "tests": rows,
            "coupon_every": garden.COUPON_EVERY}


@router.get("/quiz/{key}")
def questions(key: str, uid: Uid):
    if key not in quiz.TESTS:
        return error("없는 테스트예요.", 404)
    title, tag, asks, results, cover = quiz.TESTS[key]
    return {"title": title, "tag": tag, "tickets": quiz.ticket_count(uid),
            "questions": [{"ask": ask, "a": a, "b": b} for ask, a, b in asks]}


@router.post("/quiz/{key}")
def finish(key: str, body: Answers, uid: Uid):
    if key not in quiz.TESTS:
        return error("없는 테스트예요.", 404)
    name = quiz.finish(uid, key, body.answers)
    if name is None:
        return error("티켓이 없거나 답이 올바르지 않아요.")
    return {"result": name}


@router.get("/quiz/{key}/result")
def result(key: str, uid: Uid):
    if key not in quiz.TESTS:
        return error("없는 테스트예요.", 404)
    name = quiz.last_result(uid, key)
    if name is None:
        return error("아직 결과가 없어요.", 404)
    title, tag, asks, results, cover = quiz.TESTS[key]
    info = results[name]
    if key == "beauty":
        full, one, lean, trait, match = info
        rows = [["성향", lean], ["특징", trait]]
        pair = {"name": match, "title": results[match][0]}
    else:
        full, one, trait, style = info
        rows = [["특징", trait], ["추천 스타일", style]]
        pair = None
    return {"tag": tag, "name": name, "full": full, "one": one, "rows": rows, "match": pair}
