"""나화 이야기(만화): 편 목록 · 한 편의 컷들. 그림은 조각(사전)으로 보내고 화면이 그린다"""
from fastapi import APIRouter

from content import story
from server.deps import error

router = APIRouter(prefix="/api")


@router.get("/story")
def episodes():
    rows = []
    for number, (href, title, cover) in enumerate(story.episodes(), 1):
        rows.append({"number": number, "key": href.rsplit("/", 1)[-1], "title": title, "cover": cover})
    return {"episodes": rows}


@router.get("/story/{key}")
def episode(key: str):
    if key not in story.STORIES:
        return error("없는 이야기예요.", 404)
    title, cuts = story.STORIES[key]
    return {
        "title": title,
        "cuts": [{"says": says, "picture": picture} for says, picture in cuts],
        "next": story.next_key(key),
    }
