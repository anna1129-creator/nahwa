import asyncio
import sqlite3
import threading
from contextlib import nullcontext
from datetime import date

from google.genai import types

from ai import tools
from ai.agent import actions, loop
from cosmetics import ingredients
from db import schema

오늘 = date(2026, 11, 11)


def make_db():
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    schema.migrate(conn)
    return conn


def 부름(도구, **args):
    call = types.FunctionCall(id=f"call-{도구}", name=도구, args=args)
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part(function_call=call)]))])


def 글(text):
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part.from_text(text=text)]))])


def 가짜_모델(답들, 받은_대화):
    async def ask(contents):
        받은_대화.append(list(contents))
        return 답들.pop(0)
    return ask


def 돌리기(ask, conn, *rest):
    return asyncio.run(loop.run(ask, lambda: nullcontext(conn), *rest))


def 표_만들기(만든_표):
    def sign(tool, run):
        만든_표.append((tool, run))
        return f"token-{len(만든_표)}"
    return sign


def 돌려준_결과(대화):
    return [part.function_response.response["result"] for part in 대화[-1].parts]


def test_목록_도구는_바로_실행해서_결과를_돌려줌():
    conn = make_db()
    tools.insert_cos(conn, 1, 오늘, "라운드랩", "독도 토너", pao_month=6, open_date="2026-05-14")
    받은 = []
    ask = 가짜_모델([부름("my_cosmetic_list"), 글("독도 토너가 3일 남았어요.")], 받은)
    turn = 돌리기(ask, conn, 1, 오늘, [], "곧 끝나는 거 있어?", 표_만들기([]))
    assert turn.reply == "독도 토너가 3일 남았어요."
    assert turn.used == ["my_cosmetic_list"]
    결과 = 돌려준_결과(받은[1])
    assert 결과[0][0]["name"] == "독도 토너"
    assert 결과[0][0]["days_left"] == 3


def test_등록은_카드만_만들고_저장하지_않음():
    conn = make_db()
    만든_표 = []
    ask = 가짜_모델([부름("insert_cos", brand="라운드랩", name="독도 토너", category="토너·스킨", days_ago=1),
                   글("아래 카드를 확인해 주세요.")], [])
    turn = 돌리기(ask, conn, 1, 오늘, [], "라운드랩 독도 토너 어제 깠어", 표_만들기(만든_표))
    assert len(turn.cards) == 1
    assert turn.cards[0]["token"] == "token-1"
    assert "개봉일 2026-11-10" in turn.cards[0]["lines"]
    assert "사용기간 6개월 (종류로 예상)" in turn.cards[0]["lines"]
    assert 만든_표 == [("insert_cos", {"brand": "라운드랩", "name": "독도 토너", "category": "토너·스킨",
                                    "pao_month": None, "open_date": "2026-11-10"})]
    assert tools.my_cosmetic_list(conn, 1, 오늘) == []


def test_확인을_누르면_그때_저장():
    conn = make_db()
    run = {"brand": "라운드랩", "name": "독도 토너", "category": "토너·스킨", "pao_month": None, "open_date": "2026-11-10"}
    result = actions.execute(conn, 1, 오늘, "insert_cos", run)
    assert result["text"] == "등록했어요. 라운드랩 독도 토너, 2027-05-10까지예요."
    saved = conn.execute("SELECT pao_month, pao_guessed FROM cosmetics").fetchone()
    assert (saved["pao_month"], saved["pao_guessed"]) == (6, 1)


def test_기간도_종류도_없으면_카드없이_되묻게():
    conn = make_db()
    받은 = []
    ask = 가짜_모델([부름("insert_cos", brand="에스트라", name="크림", days_ago=0), 글("사용기간을 알려 주세요.")], 받은)
    turn = 돌리기(ask, conn, 1, 오늘, [], "에스트라 크림 오늘 뜯었어", 표_만들기([]))
    assert turn.cards == []
    assert "error" in 돌려준_결과(받은[1])[0]


def test_날짜가_없으면_카드없이_되묻게():
    card, run = actions.plan_insert(오늘, {"brand": "에스트라", "name": "크림", "pao_month": 12})
    assert card is None
    assert "error" in run


def test_사용기간이_범위를_넘으면_카드없음():
    card, run = actions.plan_insert(오늘, {"brand": "에스트라", "name": "크림", "pao_month": 120, "days_ago": 0})
    assert card is None


def test_빼기는_카드를_확인한_뒤에_빠짐():
    conn = make_db()
    added = tools.insert_cos(conn, 1, 오늘, "라운드랩", "독도 토너", pao_month=6, open_date="2026-05-14")
    만든_표 = []
    ask = 가짜_모델([부름("delete_cos", cos_id=added["id"], reason="used_up"), 글("아래 카드를 확인해 주세요.")], [])
    turn = 돌리기(ask, conn, 1, 오늘, [], "독도 토너 다 썼어", 표_만들기(만든_표))
    assert turn.cards[0]["lines"] == ["라운드랩 독도 토너", "이유: 다 썼어요"]
    assert len(tools.my_cosmetic_list(conn, 1, 오늘)) == 1
    tool, run = 만든_표[0]
    assert actions.execute(conn, 1, 오늘, tool, run)["text"] == "화장대에서 뺐어요. 라운드랩 독도 토너"
    assert tools.my_cosmetic_list(conn, 1, 오늘) == []
    assert tools.my_deleted_summary(conn, 1)["by_reason"]["used_up"] == 1


def test_남의_화장품은_카드를_안_만듦():
    conn = make_db()
    added = tools.insert_cos(conn, 2, 오늘, "라운드랩", "독도 토너", pao_month=6, open_date="2026-05-14")
    받은 = []
    ask = 가짜_모델([부름("delete_cos", cos_id=added["id"], reason="used_up"), 글("없는 화장품이에요.")], 받은)
    turn = 돌리기(ask, conn, 1, 오늘, [], "독도 토너 다 썼어", 표_만들기([]))
    assert turn.cards == []
    assert "error" in 돌려준_결과(받은[1])[0]
    assert len(tools.my_cosmetic_list(conn, 2, 오늘)) == 1


def test_이미_빠진_화장품을_다시_확인하면_오류():
    conn = make_db()
    added = tools.insert_cos(conn, 1, 오늘, "라운드랩", "독도 토너", pao_month=6, open_date="2026-05-14")
    run = {"cos_id": added["id"], "reason": "used_up"}
    actions.execute(conn, 1, 오늘, "delete_cos", run)
    assert actions.execute(conn, 1, 오늘, "delete_cos", run) == {"error": "이미 삭제했거나 없는 화장품이에요."}


def test_모르는_도구는_오류를_돌려줌():
    conn = make_db()
    받은 = []
    ask = 가짜_모델([부름("drop_table"), 글("할 수 없어요.")], 받은)
    돌리기(ask, conn, 1, 오늘, [], "다 지워", 표_만들기([]))
    assert "error" in 돌려준_결과(받은[1])[0]


def test_도구만_계속_부르면_정해진_횟수에서_멈춤():
    conn = make_db()
    받은 = []
    ask = 가짜_모델([부름("my_cosmetic_list") for _ in range(loop.MAX_ROUNDS + 3)], 받은)
    turn = 돌리기(ask, conn, 1, 오늘, [], "목록", 표_만들기([]))
    assert len(받은) == loop.MAX_ROUNDS
    assert turn.reply == loop.TOO_LONG


def test_글이_비었는데_카드가_있으면_카드_안내():
    conn = make_db()
    ask = 가짜_모델([부름("insert_cos", brand="라운드랩", name="독도 토너", pao_month=12, days_ago=0), 글("")], [])
    turn = 돌리기(ask, conn, 1, 오늘, [], "라운드랩 독도 토너 오늘 뜯었어 12M", 표_만들기([]))
    assert turn.reply == loop.CARDS_READY


def test_카드가_없는데_카드를_확인하라고_하면_한번_더_물어서_도구를_부르게():
    conn = make_db()
    added = tools.insert_cos(conn, 1, 오늘, "라운드랩", "1025 독도 토너", pao_month=12, open_date="2026-02-10")
    받은 = []
    ask = 가짜_모델([부름("my_cosmetic_list"), 글("1025 독도 토너를 다 쓰셨네요.\n아래 카드를 확인해 주세요."),
                    부름("delete_cos", cos_id=added["id"], reason="used_up"), 글("아래 카드를 확인해 주세요.")], 받은)
    turn = 돌리기(ask, conn, 1, 오늘, [], "토너 다 썼어", 표_만들기([]))
    assert len(turn.cards) == 1
    assert 받은[2][-1].parts[0].text == loop.NO_CARD_NUDGE
    assert turn.reply == "아래 카드를 확인해 주세요."


def test_다시_물어도_카드가_없으면_있다고_말하지_않음():
    받은 = []
    ask = 가짜_모델([글("아래에 확인 카드를 띄워 드렸어요. 카드를 눌러 주세요."), 글("아래 카드를 확인해 주세요.")], 받은)
    turn = 돌리기(ask, make_db(), 1, 오늘, [], "토너 다 썼어", 표_만들기([]))
    assert turn.cards == []
    assert turn.reply == loop.NO_CARD
    assert len(받은) == 2


def test_다시_물었을_때_카드_이야기를_빼고_답하면_그_답을_씀():
    ask = 가짜_모델([글("아래 카드를 확인해 주세요."), 글("어떤 토너를 다 쓰셨어요?")], [])
    turn = 돌리기(ask, make_db(), 1, 오늘, [], "토너 다 썼어", 표_만들기([]))
    assert turn.reply == "어떤 토너를 다 쓰셨어요?"


def test_카드_이야기가_없으면_다시_묻지_않음():
    받은 = []
    ask = 가짜_모델([글("확인 카드는 등록 · 빼기 · 고치기를 말하면 생겨요.")], 받은)
    turn = 돌리기(ask, make_db(), 1, 오늘, [], "카드가 뭐야?", 표_만들기([]))
    assert turn.reply == "확인 카드는 등록 · 빼기 · 고치기를 말하면 생겨요."
    assert len(받은) == 1


def test_확인_창이_없는데_확인_창을_누르라고_하면_한번_더_물음():
    받은 = []
    ask = 가짜_모델([글("아래 확인 창에서 확인을 눌러 주세요."), 글("어떤 토너를 다 쓰셨어요?")], 받은)
    turn = 돌리기(ask, make_db(), 1, 오늘, [], "토너 다 썼어", 표_만들기([]))
    assert 받은[1][-1].parts[0].text == loop.NO_CARD_NUDGE
    assert turn.reply == "어떤 토너를 다 쓰셨어요?"


def test_확인_창을_설명만_하면_다시_묻지_않음():
    받은 = []
    ask = 가짜_모델([글("확인 창은 등록 · 빼기 · 고치기를 말하면 떠요.")], 받은)
    turn = 돌리기(ask, make_db(), 1, 오늘, [], "확인 창이 뭐야?", 표_만들기([]))
    assert turn.reply == "확인 창은 등록 · 빼기 · 고치기를 말하면 떠요."
    assert len(받은) == 1


def test_대화_기록은_최근_것만_역할을_바꿔서():
    history = [{"role": "user" if i % 2 == 0 else "bot", "text": f"말{i}"} for i in range(14)]
    contents = loop.history_contents(history)
    assert len(contents) == loop.HISTORY_TURNS
    assert contents[0].parts[0].text == "말4"
    assert [c.role for c in contents[:2]] == ["user", "model"]


def test_카드_표는_서명이_맞아야_읽힘():
    token = actions.make_token("secret", 1, "insert_cos", {"brand": "a"})
    card = actions.read_token("secret", token)
    assert (card["u"], card["t"], card["a"]) == (1, "insert_cos", {"brand": "a"})
    assert actions.read_token("other", token) is None
    assert actions.read_token("secret", token[:-2] + "xx") is None


def test_카드_표는_시간이_지나면_못_씀(monkeypatch):
    token = actions.make_token("secret", 1, "insert_cos", {"brand": "a"})
    monkeypatch.setattr(actions, "CARD_SECONDS", -1)
    assert actions.read_token("secret", token) is None


def test_도구는_이벤트_루프_밖에서_DB를_읽음(monkeypatch):
    conn = make_db()
    도구_스레드 = []
    루프_스레드 = []
    원래_목록 = tools.my_cosmetic_list

    def 재는_목록(*args):
        도구_스레드.append(threading.current_thread().name)
        return 원래_목록(*args)

    monkeypatch.setattr(tools, "my_cosmetic_list", 재는_목록)
    답들 = [부름("my_cosmetic_list"), 글("없어요.")]

    async def ask(contents):
        루프_스레드.append(threading.current_thread().name)
        return 답들.pop(0)

    돌리기(ask, conn, 1, 오늘, [], "목록", 표_만들기([]))
    assert 도구_스레드 and 도구_스레드[0] != 루프_스레드[0]

def test_정원게임하자고_하면_정원_단추():
    conn = make_db()
    받은 = []
    ask = 가짜_모델([부름("open_screen", screen="garden"), 글("좋아요, 정원으로 가요!")], 받은)
    turn = 돌리기(ask, conn, 1, 오늘, [], "정원게임할래!", 표_만들기([]))
    assert turn.links == [{"to": "/garden", "label": "나화몬 정원"}]
    assert turn.cards == []
    assert 돌려준_결과(받은[1])[0]["status"] == "button shown to the user"


def test_없는_화면은_단추없이_오류():
    conn = make_db()
    받은 = []
    ask = 가짜_모델([부름("open_screen", screen="casino"), 글("그런 곳은 없어요.")], 받은)
    turn = 돌리기(ask, conn, 1, 오늘, [], "카지노 가자", 표_만들기([]))
    assert turn.links == []
    assert "error" in 돌려준_결과(받은[1])[0]

def test_중간에_실패해도_어디까지_갔는지_남음():
    conn = make_db()
    trace = {}

    async def ask(contents):
        if len(contents) > 1:
            raise RuntimeError("model down")
        return 부름("my_cosmetic_list")

    try:
        asyncio.run(loop.run(ask, lambda: nullcontext(conn), 1, 오늘, [], "목록", 표_만들기([]), trace))
    except RuntimeError:
        pass
    assert trace["rounds"] == 2
    assert trace["used"] == ["my_cosmetic_list"]


def test_끝까지_돌면_멈췄다고_표시():
    conn = make_db()
    ask = 가짜_모델([부름("my_cosmetic_list") for _ in range(loop.MAX_ROUNDS)], [])
    turn = 돌리기(ask, conn, 1, 오늘, [], "목록", 표_만들기([]))
    assert turn.stopped and turn.rounds == loop.MAX_ROUNDS

def test_등록을_되돌리면_흔적없이_빠짐():
    conn = make_db()
    run = {"brand": "라운드랩", "name": "독도 토너", "category": "토너·스킨", "pao_month": None, "open_date": "2026-11-10"}
    kind, args = actions.execute(conn, 1, 오늘, "insert_cos", run)["undo"]
    assert actions.undo(conn, 1, kind, args) == {"text": "등록을 되돌렸어요. 라운드랩 독도 토너"}
    assert tools.my_cosmetic_list(conn, 1, 오늘) == []
    assert tools.my_deleted_summary(conn, 1)["mistakes"] == 0


def test_빼기를_되돌리면_다시_화장대로():
    conn = make_db()
    added = tools.insert_cos(conn, 1, 오늘, "라운드랩", "독도 토너", pao_month=6, open_date="2026-05-14", category="토너·스킨")
    kind, args = actions.execute(conn, 1, 오늘, "delete_cos", {"cos_id": added["id"], "reason": "used_up"})["undo"]
    assert actions.undo(conn, 1, kind, args) == {"text": "화장대에 다시 넣었어요. 라운드랩 독도 토너"}
    back = tools.my_cosmetic_list(conn, 1, 오늘)
    assert [(item["name"], item["pao_expiry"], item["category"]) for item in back] == [("독도 토너", "2026-11-14", "토너·스킨")]
    assert tools.my_deleted_summary(conn, 1)["total"] == 0


def test_남의_등록은_되돌릴_수_없음():
    conn = make_db()
    added = tools.insert_cos(conn, 2, 오늘, "라운드랩", "독도 토너", pao_month=6, open_date="2026-05-14")
    assert "error" in actions.undo(conn, 1, "undo_insert", {"cos_id": added["id"], "label": "x"})
    assert len(tools.my_cosmetic_list(conn, 2, 오늘)) == 1


def test_되돌리기_표는_서명과_시간을_확인(monkeypatch):
    token = actions.make_undo_token("secret", 1, "undo_insert", {"cos_id": 3, "label": "x"})
    assert actions.read_undo_token("secret", token)["k"] == "undo_insert"
    assert actions.read_undo_token("other", token) is None
    assert actions.read_token("secret", token) is None
    monkeypatch.setattr(actions, "UNDO_SECONDS", -1)
    assert actions.read_undo_token("secret", token) is None

def test_빼기와_같은_때_다른_빼기가_끼어들어도_내_기록을_되돌림(monkeypatch):
    conn = make_db()
    today = date(2026, 11, 18)
    conn.execute("INSERT INTO cosmetics (brand, name, open_date, pao_month, pao_expiry, user_id) VALUES ('라운드랩', '독도 토너', '2026-05-14', 6, '2026-11-14', 1)")
    conn.commit()
    cos_id = conn.execute("SELECT id FROM cosmetics").fetchone()[0]
    original = tools.delete_cos

    def 동시에_다른_빼기(conn, user_id, today, cos_id, reason):
        result = original(conn, user_id, today, cos_id, reason)
        conn.execute("INSERT INTO deleted (reason, days_open, pao_month, brand, name, created_at, user_id) "
                     "VALUES ('used_up', 3, 12, '에스트라', '아토베리어 크림', ?, 1)", (str(today),))
        conn.commit()
        return result

    monkeypatch.setattr(actions.tools, "delete_cos", 동시에_다른_빼기)
    done = actions.execute(conn, 1, today, "delete_cos", {"cos_id": cos_id, "reason": "expired"})
    actions.undo(conn, 1, *done["undo"])
    left = [row["name"] for row in conn.execute("SELECT name FROM deleted")]
    assert left == ["아토베리어 크림"]
    assert [row["name"] for row in conn.execute("SELECT name FROM cosmetics")] == ["독도 토너"]


def 화장대_하나(conn):
    conn.execute("INSERT INTO cosmetics (brand, name, open_date, pao_month, pao_expiry, category, pao_guessed, user_id) "
                 "VALUES ('라운드랩', '독도 토너', '2026-05-14', 6, '2026-11-14', '토너·스킨', 1, 1)")
    conn.commit()
    return conn.execute("SELECT id FROM cosmetics").fetchone()[0]


def test_고치기는_카드만_만들고_기한을_다시_계산해_보여줌():
    conn = make_db()
    cos_id = 화장대_하나(conn)
    card, run = actions.plan(conn, 1, date(2026, 11, 18), "update_cos", {"cos_id": cos_id, "field": "pao_month", "value": "12"})
    assert card["kind"] == "update"
    assert card["lines"] == ["라운드랩 독도 토너", "사용기간: 6개월 → 12개월", "2027-05-14까지 쓸 수 있어요"]
    assert run == {"cos_id": cos_id, "field": "pao_month", "value": 12}
    assert conn.execute("SELECT pao_month FROM cosmetics").fetchone()[0] == 6


def test_고치기_값이_이상하면_카드없이_모델에게_되돌려줌():
    conn = make_db()
    cos_id = 화장대_하나(conn)
    today = date(2026, 11, 18)
    for args in ({"cos_id": cos_id, "field": "pao_month", "value": "100"},
                 {"cos_id": cos_id, "field": "open_date", "value": "2027-01-01"},
                 {"cos_id": cos_id, "field": "user_id", "value": "2"},
                 {"cos_id": 999, "field": "name", "value": "어성초 토너"},
                 {"cos_id": cos_id, "field": "name", "value": "독도 토너"}):
        card, problem = actions.plan(conn, 1, today, "update_cos", args)
        assert card is None and "error" in problem


def test_고치기를_확인하면_바뀌고_되돌리면_원래대로():
    conn = make_db()
    cos_id = 화장대_하나(conn)
    today = date(2026, 11, 18)
    _, run = actions.plan(conn, 1, today, "update_cos", {"cos_id": cos_id, "field": "open_date", "value": "2026-06-01"})
    done = actions.execute(conn, 1, today, "update_cos", run)
    assert done["text"] == "고쳤어요. 라운드랩 독도 토너, 개봉일 2026-06-01"
    row = conn.execute("SELECT open_date, pao_expiry, pao_guessed FROM cosmetics").fetchone()
    assert tuple(row) == ("2026-06-01", "2026-12-01", 1)
    assert actions.undo(conn, 1, *done["undo"])["text"] == "고친 것을 되돌렸어요. 라운드랩 독도 토너"
    assert tuple(conn.execute("SELECT open_date, pao_expiry, pao_guessed FROM cosmetics").fetchone()) == ("2026-05-14", "2026-11-14", 1)


def test_사용기간을_사람이_고치면_종류로_예상한_표시를_지움():
    conn = make_db()
    cos_id = 화장대_하나(conn)
    today = date(2026, 11, 18)
    _, run = actions.plan(conn, 1, today, "update_cos", {"cos_id": cos_id, "field": "pao_month", "value": "12"})
    actions.execute(conn, 1, today, "update_cos", run)
    assert conn.execute("SELECT pao_guessed FROM cosmetics").fetchone()[0] == 0


def test_종류로_예상한_사용기간은_종류를_바꾸면_다시_예상하고_되돌리면_원래대로():
    conn = make_db()
    conn.execute("INSERT INTO cosmetics (brand, name, open_date, pao_month, pao_expiry, category, pao_guessed, user_id) "
                 "VALUES ('클리오', '프로 아이 팔레트', '2026-05-01', 3, '2026-08-01', '기타', 1, 1)")
    conn.commit()
    cos_id = conn.execute("SELECT id FROM cosmetics").fetchone()[0]
    today = date(2026, 11, 18)
    card, run = actions.plan(conn, 1, today, "update_cos", {"cos_id": cos_id, "field": "category", "value": "섀도우"})
    assert card["lines"][1:] == ["종류: 기타 → 섀도우", "사용기간도 새 종류로 다시 예상: 3개월 → 12개월", "2027-05-01까지 쓸 수 있어요"]
    done = actions.execute(conn, 1, today, "update_cos", run)
    assert tuple(conn.execute("SELECT category, pao_month, pao_expiry, pao_guessed FROM cosmetics").fetchone()) == ("섀도우", 12, "2027-05-01", 1)
    actions.undo(conn, 1, *done["undo"])
    assert tuple(conn.execute("SELECT category, pao_month, pao_expiry, pao_guessed FROM cosmetics").fetchone()) == ("기타", 3, "2026-08-01", 1)


def test_예전_모양의_되돌리기_표도_받아_줌():
    conn = make_db()
    cos_id = 화장대_하나(conn)
    old_ticket = {"cos_id": cos_id, "label": "라운드랩 독도 토너",
                  "before": {"field": "name", "value": "독도 토너", "pao_expiry": "2026-11-14", "pao_guessed": 1}}
    conn.execute("UPDATE cosmetics SET name = '어성초 토너'")
    assert actions.undo(conn, 1, "undo_update", old_ticket)["text"] == "고친 것을 되돌렸어요. 라운드랩 독도 토너"
    assert conn.execute("SELECT name FROM cosmetics").fetchone()[0] == "독도 토너"


def test_하는_일로_성분을_찾는_도구():
    conn = make_db()
    cos_id = 화장대_하나(conn)
    ingredients.save(conn, 1, cos_id, ["정제수", "판테놀"])
    conn.execute("UPDATE ingredients SET role = '진정' WHERE name = '판테놀'")
    result, card = loop.tool_in_thread(lambda: nullcontext(conn), 1, 오늘, "find_by_ingredient", {"role": "진정"}, None)
    assert card is None
    assert [item["matched"] for item in result["items"]] == [["판테놀"]]
    assert (result["roles"], result["not_classified_yet"]) == ({"판테놀": "진정"}, 1)
