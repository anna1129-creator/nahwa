"""나화몬에게 말하기: 말하기 · 카드 확인 · 답변 신고"""
import asyncio
import logging
import time
from contextlib import closing
from datetime import date
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from ai import usage
from ai.agent import actions, gemini, loop, reports, runs
from db import storage
from server import settings
from server.deps import Session, Uid, error

router = APIRouter(prefix="/api")
log = logging.getLogger("nahwa")

GUEST_CHATS = 5
DAILY_CHATS = 40
KEEP_DONE = 20


class Said(BaseModel):
    role: Literal["user", "bot"]
    text: str = Field(max_length=2000)


class ChatBody(BaseModel):
    message: str = Field(min_length=1, max_length=300)
    history: list[Said] = Field(default_factory=list, max_length=20)


class CardBody(BaseModel):
    token: str = Field(min_length=1, max_length=3000)


class ReportBody(BaseModel):
    question: str = Field(default="", max_length=2000)
    answer: str = Field(min_length=1, max_length=4000)
    reason: str = Field(default="", max_length=300)


def _db():
    """도구가 다른 스레드에서 `with _db() as conn` 으로 연다 (끝나면 닫힌다)"""
    return closing(storage.connect())


def _count(session):
    """하루 · 둘러보기 횟수를 넘었으면 돌려줄 오류, 아니면 None (센다)"""
    if session.get("guest"):
        if session.get("chat_total", 0) >= GUEST_CHATS:
            return error(f"둘러보기에서는 나화몬과 {GUEST_CHATS}번까지 이야기할 수 있어요.", 403)
        session["chat_total"] = session.get("chat_total", 0) + 1
        return None
    today = str(date.today())
    if session.get("chat_day") != today:
        session["chat_day"] = today
        session["chat_count"] = 0
    if session["chat_count"] >= DAILY_CHATS:
        return error("오늘은 나화몬이 많이 이야기해서 쉬고 있어요. 내일 다시 와 주세요.", 429)
    session["chat_count"] += 1
    return None


@router.post("/chat")
async def chat(body: ChatBody, uid: Uid, session: Session):
    message = body.message.strip()
    if message == "":
        return error("할 말을 적어 주세요.")
    if await asyncio.to_thread(usage.over_budget):
        return error("이번 달 예산을 다 써서 나화몬이 쉬고 있어요.", 503)
    limited = _count(session)
    if limited is not None:
        return limited
    today = date.today()
    history = [said.model_dump() for said in body.history]
    trace = {}
    started = time.perf_counter()
    try:
        async with gemini.asker(today) as ask:
            turn = await loop.run(ask, _db, uid, today, history, message,
                                  lambda tool, run: actions.make_token(settings.SECRET_KEY, uid, tool, run), trace)
    except gemini.Busy:
        await _log_run(uid, "busy", trace, started)
        return error("지금 나화몬이 붐벼요. 잠시 뒤 다시 말해 주세요.", 503)
    except Exception as e:
        log.exception("chat")
        await _log_run(uid, "error", trace, started, type(e).__name__)
        return error("답을 만들지 못했어요. 잠시 뒤 다시 말해 주세요.", 500)
    await _log_run(uid, "too_long" if turn.stopped else "ok", trace, started, cards=len(turn.cards), links=len(turn.links))
    return {"reply": turn.reply, "cards": turn.cards, "links": turn.links}


async def _log_run(uid, status, trace, started, error_name="", cards=0, links=0):
    """실행 기록을 다른 스레드에서 쓴다. 기록이 실패해도 답은 그대로 보낸다"""
    ms = round((time.perf_counter() - started) * 1000)

    def write():
        with _db() as conn:
            runs.add(conn, uid, status, trace.get("rounds", 0), trace.get("used", []), cards, links, ms, error_name)

    try:
        await asyncio.to_thread(write)
    except Exception:
        log.exception("agent run log")


@router.post("/chat/confirm")
def confirm(body: CardBody, uid: Uid, session: Session):
    card = actions.read_token(settings.SECRET_KEY, body.token)
    if card is None or card["u"] != uid:
        return error("확인할 시간이 지났어요. 다시 말해 주세요.")
    done = session.get("chat_done", [])
    if card["n"] in done:
        return error("이미 처리한 카드예요.", 409)
    conn = storage.connect()
    try:
        result = actions.execute(conn, uid, date.today(), card["t"], card["a"])
    finally:
        conn.close()
    if "error" in result:
        return error(result["error"])
    session["chat_done"] = (done + [card["n"]])[-KEEP_DONE:]
    kind, args = result["undo"]
    return {"done": result["text"], "undo": actions.make_undo_token(settings.SECRET_KEY, uid, kind, args)}


@router.post("/chat/undo")
def undo(body: CardBody, uid: Uid, session: Session):
    ticket = actions.read_undo_token(settings.SECRET_KEY, body.token)
    if ticket is None or ticket["u"] != uid:
        return error("되돌릴 수 있는 시간(10분)이 지났어요.")
    undone = session.get("chat_undone", [])
    if ticket["n"] in undone:
        return error("이미 되돌렸어요.", 409)
    conn = storage.connect()
    try:
        result = actions.undo(conn, uid, ticket["k"], ticket["a"])
    finally:
        conn.close()
    if "error" in result:
        return error(result["error"])
    session["chat_undone"] = (undone + [ticket["n"]])[-KEEP_DONE:]
    return {"done": result["text"]}


@router.post("/chat/report")
def report(body: ReportBody, uid: Uid):
    conn = storage.connect()
    try:
        reports.add(conn, uid, body.question.strip(), body.answer.strip(), body.reason.strip())
    finally:
        conn.close()
    return {"ok": True}
