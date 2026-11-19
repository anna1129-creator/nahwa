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
from ai.agent import actions, claims, gemini, loop, quota, reports, runs
from db import storage
from server import settings
from server.deps import Session, Uid, error

router = APIRouter(prefix="/api")
log = logging.getLogger("nahwa")

GUEST_CHATS = 5
DAILY_CHATS = 40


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


def _count(uid, is_guest):
    """하루 · 둘러보기 횟수를 넘었으면 돌려줄 오류, 아니면 None (서버 DB 에 센다)"""
    with _db() as conn:
        if is_guest:
            if not quota.take(conn, uid, quota.EVER, GUEST_CHATS):
                return error(f"둘러보기에서는 나화몬과 {GUEST_CHATS}번까지 이야기할 수 있어요.", 403)
            return None
        if not quota.take(conn, uid, str(date.today()), DAILY_CHATS):
            return error("오늘은 나화몬이 많이 이야기해서 쉬고 있어요. 내일 다시 와 주세요.", 429)
    return None


@router.post("/chat")
async def chat(body: ChatBody, uid: Uid, session: Session):
    message = body.message.strip()
    if message == "":
        return error("할 말을 적어 주세요.")
    if await asyncio.to_thread(usage.over_budget):
        return error("이번 달 예산을 다 써서 나화몬이 쉬고 있어요.", 503)
    limited = await asyncio.to_thread(_count, uid, bool(session.get("guest")))
    if limited is not None:
        return limited
    today = date.today()
    history = [said.model_dump() for said in body.history]
    trace = {}
    started = time.perf_counter()
    try:
        async with gemini.asker(today) as ask:
            trace["spent"] = getattr(ask, "spent", {})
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

    spent = trace.get("spent", {})

    def write():
        with _db() as conn:
            runs.add(conn, uid, status, trace.get("rounds", 0), trace.get("used", []), cards, links, ms, error_name,
                     spent.get("model", ""), spent.get("tokens_in", 0), spent.get("tokens_out", 0))

    try:
        await asyncio.to_thread(write)
    except Exception:
        log.exception("agent run log")


@router.post("/chat/confirm")
def confirm(body: CardBody, uid: Uid):
    card = actions.read_token(settings.SECRET_KEY, body.token)
    if card is None or card["u"] != uid:
        return error("확인할 시간이 지났어요. 다시 말해 주세요.")
    conn = storage.connect()
    try:
        if not claims.claim(conn, "card", card["n"], uid):
            return error("이미 처리한 확인 창이에요.", 409)
        result = actions.execute(conn, uid, date.today(), card["t"], card["a"])
        if "error" in result:
            claims.release(conn, "card", card["n"])
    finally:
        conn.close()
    if "error" in result:
        return error(result["error"])
    kind, args = result["undo"]
    return {"done": result["text"], "undo": actions.make_undo_token(settings.SECRET_KEY, uid, kind, args)}


@router.post("/chat/undo")
def undo(body: CardBody, uid: Uid):
    ticket = actions.read_undo_token(settings.SECRET_KEY, body.token)
    if ticket is None or ticket["u"] != uid:
        return error("되돌릴 수 있는 시간(10분)이 지났어요.")
    conn = storage.connect()
    try:
        if not claims.claim(conn, "undo", ticket["n"], uid):
            return error("이미 되돌렸어요.", 409)
        result = actions.undo(conn, uid, ticket["k"], ticket["a"])
        if "error" in result:
            claims.release(conn, "undo", ticket["n"])
    finally:
        conn.close()
    if "error" in result:
        return error(result["error"])
    return {"done": result["text"]}


@router.post("/chat/report")
def report(body: ReportBody, uid: Uid):
    conn = storage.connect()
    try:
        reports.add(conn, uid, body.question.strip(), body.answer.strip(), body.reason.strip())
    finally:
        conn.close()
    return {"ok": True}
