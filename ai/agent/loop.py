"""한 번 말할 때 도는 루프: 모델에게 묻기 → 도구를 부르면 실행해서 결과를 돌려주기 → 글로 답할 때까지 (최대 MAX_ROUNDS 번)"""
import asyncio
from dataclasses import dataclass, field

from google.genai import types

from ai import tools
from ai.agent import actions, queries
from cosmetics import ingredients
from ai.agent.spec import NAV_TOOLS, READ_TOOLS, SCREENS, WRITE_TOOLS

MAX_ROUNDS = 5
MAX_CARDS = 5
HISTORY_TURNS = 10
HISTORY_CHARS = 600
WAITING = {"status": "confirm card shown to the user", "saved": False}
NO_TEXT = "잘 모르겠어요. 조금 다르게 말해 주세요."
CARDS_READY = "아래 카드를 확인해 주세요."
LINK_READY = "아래 단추를 눌러 주세요."
TOO_LONG = "한 번에 하기엔 일이 많아요. 나눠서 말해 주세요."


@dataclass
class Turn:
    reply: str
    cards: list = field(default_factory=list)
    used: list = field(default_factory=list)
    links: list = field(default_factory=list)
    rounds: int = 0
    stopped: bool = False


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
        if name == "search_cos":
            return queries.search(conn, user_id, today, args), None
        if name == "cosmetic_ingredients":
            return ingredients.of_cosmetic(conn, user_id, args.get("cos_id")), None
        if name == "find_by_ingredient":
            return ingredients.find(conn, user_id, args.get("ingredient"), args.get("role")), None
        if name == "my_suspect_ingredients":
            return ingredients.suspects(conn, user_id), None
        card, run = actions.plan(conn, user_id, today, name, args)
        if card is None:
            return run, None
        return WAITING, {**card, "token": sign(name, run)}


def open_screen(args, links):
    """DB 를 안 쓰는 도구: 화면으로 가는 단추를 답 아래에 붙인다"""
    screen = args.get("screen")
    if screen not in SCREENS:
        return {"error": "screen must be one of: " + ", ".join(SCREENS)}
    to, label = SCREENS[screen]
    if all(link["to"] != to for link in links):
        links.append({"to": to, "label": label})
    return {"status": "button shown to the user", "screen": label}


async def call_tool(db, user_id, today, call, cards, sign, links):
    name = call.name
    if name in NAV_TOOLS:
        return open_screen(dict(call.args or {}), links)
    if name not in READ_TOOLS | WRITE_TOOLS:
        return {"error": "Unknown tool. Use only " + ", ".join(sorted(READ_TOOLS | WRITE_TOOLS | NAV_TOOLS))}
    if name in WRITE_TOOLS and len(cards) >= MAX_CARDS:
        return {"error": f"Only {MAX_CARDS} cards at a time. Ask the user to confirm these first."}
    result, card = await asyncio.to_thread(tool_in_thread, db, user_id, today, name, dict(call.args or {}), sign)
    if card is not None:
        cards.append(card)
    return result


async def run(ask, db, user_id, today, history, message, sign, trace=None):
    """await ask(contents) 는 모델 응답을 돌려주는 비동기 함수, db() 는 `with db() as conn` 으로 쓰는 SQLite 연결,
    sign(tool, run) 은 카드 표를 만드는 함수 (테스트에서 가짜로 바꾼다).
    trace 에 사전을 넘기면 도는 동안 바퀴 수와 부른 도구를 적어 둔다 (중간에 실패해도 어디까지 갔는지 남기려고).
    모델을 기다리는 동안도, 도구가 DB 를 읽는 동안도 이벤트 루프를 붙잡지 않는다"""
    trace = trace if trace is not None else {}
    contents = history_contents(history) + [_said("user", message)]
    cards, used, links = [], [], []
    trace["used"] = used
    for rounds in range(1, MAX_ROUNDS + 1):
        trace["rounds"] = rounds
        response = await ask(contents)
        calls = response.function_calls or []
        if not calls:
            text = (response.text or "").strip()
            fallback = CARDS_READY if cards else (LINK_READY if links else NO_TEXT)
            return Turn(reply=text or fallback, cards=cards, used=used, links=links, rounds=rounds)
        contents.append(response.candidates[0].content)
        parts = []
        for call in calls:
            used.append(call.name)
            result = await call_tool(db, user_id, today, call, cards, sign, links)
            reply = types.FunctionResponse(id=call.id, name=call.name, response={"result": result})
            parts.append(types.Part(function_response=reply))
        contents.append(types.Content(role="user", parts=parts))
    return Turn(reply=CARDS_READY if cards else TOO_LONG, cards=cards, used=used, links=links, rounds=MAX_ROUNDS, stopped=True)
