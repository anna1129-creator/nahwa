"""한 번 말할 때 도는 루프: 모델에게 묻기 → 도구를 부르면 실행해서 결과를 돌려주기 → 글로 답할 때까지 (최대 MAX_ROUNDS 번)"""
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


def call_tool(conn, user_id, today, call, cards, sign):
    name = call.name
    args = dict(call.args or {})
    if name == "my_cosmetic_list":
        return tools.my_cosmetic_list(conn, user_id, today)
    if name == "my_deleted_summary":
        return tools.my_deleted_summary(conn, user_id)
    if name in WRITE_TOOLS:
        if len(cards) >= MAX_CARDS:
            return {"error": f"Only {MAX_CARDS} cards at a time. Ask the user to confirm these first."}
        card, run = actions.plan(conn, user_id, today, name, args)
        if card is None:
            return run
        cards.append({**card, "token": sign(name, run)})
        return WAITING
    return {"error": "Unknown tool. Use only " + ", ".join(sorted(READ_TOOLS | WRITE_TOOLS))}


async def run(ask, conn, user_id, today, history, message, sign):
    """await ask(contents) 는 모델 응답을 돌려주는 비동기 함수, sign(tool, run) 은 카드 표를 만드는 함수 (테스트에서 가짜로 바꾼다).
    도구(SQLite)는 한 사람의 짧은 읽기 · 쓰기라 그대로 부른다 (연결은 만든 스레드에서만 쓸 수 있다)"""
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
            result = call_tool(conn, user_id, today, call, cards, sign)
            reply = types.FunctionResponse(id=call.id, name=call.name, response={"result": result})
            parts.append(types.Part(function_response=reply))
        contents.append(types.Content(role="user", parts=parts))
    return Turn(reply=CARDS_READY if cards else TOO_LONG, cards=cards, used=used)
