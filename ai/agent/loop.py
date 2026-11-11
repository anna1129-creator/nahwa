"""한 번 말할 때 도는 루프: 모델에게 묻기 → 도구를 부르면 실행해서 결과를 돌려주기 → 글로 답할 때까지 (최대 MAX_ROUNDS 번)"""
import asyncio
from dataclasses import dataclass, field

from google.genai import types

from ai import tools
from ai.agent import actions
from ai.agent.spec import READ_TOOLS, WRITE_TOOLS

MAX_ROUNDS = 5
MAX_CARDS = 5
HISTORY_TURNS = 10
HISTORY_CHARS = 600
WAITING = {"status": "confirm card shown to the user", "saved": False}
NO_TEXT = "잘 모르겠어요. 조금 다르게 말해 주세요."
CARDS_READY = "아래 카드를 확인해 주세요."
TOO_LONG = "한 번에 하기엔 일이 많아요. 나눠서 말해 주세요."


@dataclass
class Turn:
    reply: str
    cards: list = field(default_factory=list)
    used: list = field(default_factory=list)


def _said(role, text):
    return types.Content(role=role, parts=[types.Part.from_text(text=text)])


def history_contents(history):
    contents = []
    for item in history[-HISTORY_TURNS:]:
        text = str(item.get("text", "")).strip()[:HISTORY_CHARS]
        if text:
            contents.append(_said("user" if item.get("role") == "user" else "model", text))
    return contents


def tool_in_thread(db, user_id, today, name, args, sign):
    """다른 스레드에서 돈다. SQLite 연결은 만든 스레드에서만 쓸 수 있어서 여기서 열고 닫는다. (결과, 카드 또는 None)"""
    with db() as conn:
        if name == "my_cosmetic_list":
            return tools.my_cosmetic_list(conn, user_id, today), None
        if name == "my_deleted_summary":
            return tools.my_deleted_summary(conn, user_id), None
        card, run = actions.plan(conn, user_id, today, name, args)
        if card is None:
            return run, None
        return WAITING, {**card, "token": sign(name, run)}


async def call_tool(db, user_id, today, call, cards, sign):
    name = call.name
    if name not in READ_TOOLS | WRITE_TOOLS:
        return {"error": "Unknown tool. Use only " + ", ".join(sorted(READ_TOOLS | WRITE_TOOLS))}
    if name in WRITE_TOOLS and len(cards) >= MAX_CARDS:
        return {"error": f"Only {MAX_CARDS} cards at a time. Ask the user to confirm these first."}
    result, card = await asyncio.to_thread(tool_in_thread, db, user_id, today, name, dict(call.args or {}), sign)
    if card is not None:
        cards.append(card)
    return result


async def run(ask, db, user_id, today, history, message, sign):
    """await ask(contents) 는 모델 응답을 돌려주는 비동기 함수, db() 는 `with db() as conn` 으로 쓰는 SQLite 연결,
    sign(tool, run) 은 카드 표를 만드는 함수 (테스트에서 가짜로 바꾼다).
    모델을 기다리는 동안도, 도구가 DB 를 읽는 동안도 이벤트 루프를 붙잡지 않는다"""
    contents = history_contents(history) + [_said("user", message)]
    cards, used = [], []
    for _ in range(MAX_ROUNDS):
        response = await ask(contents)
        calls = response.function_calls or []
        if not calls:
            text = (response.text or "").strip()
            return Turn(reply=text or (CARDS_READY if cards else NO_TEXT), cards=cards, used=used)
        contents.append(response.candidates[0].content)
        parts = []
        for call in calls:
            used.append(call.name)
            result = await call_tool(db, user_id, today, call, cards, sign)
            reply = types.FunctionResponse(id=call.id, name=call.name, response={"result": result})
            parts.append(types.Part(function_response=reply))
        contents.append(types.Content(role="user", parts=parts))
    return Turn(reply=CARDS_READY if cards else TOO_LONG, cards=cards, used=used)
