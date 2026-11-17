from contextlib import asynccontextmanager
from datetime import date

from google.genai import types

from ai.agent import gemini
from db import storage
from server import session
from tests.server.helpers import guest, login


def 부름(도구, **args):
    call = types.FunctionCall(id="call-1", name=도구, args=args)
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part(function_call=call)]))])


def 글(text):
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part.from_text(text=text)]))])


def 가짜_나화몬(monkeypatch, 답들):
    @asynccontextmanager
    async def asker(today):
        async def ask(contents):
            return 답들.pop(0)
        yield ask
    monkeypatch.setattr(gemini, "asker", asker)


def 등록_카드_받기(client, monkeypatch):
    가짜_나화몬(monkeypatch, [부름("insert_cos", brand="라운드랩", name="독도 토너", pao_month=12, days_ago=0), 글("아래 카드를 확인해 주세요.")])
    response = client.post("/api/chat", json={"message": "라운드랩 독도 토너 오늘 뜯었어 12M", "history": []})
    assert response.status_code == 200
    return response.json()


def test_말하면_답과_카드가_옴(app, monkeypatch):
    client = login(app)
    data = 등록_카드_받기(client, monkeypatch)
    assert data["reply"] == "아래 카드를 확인해 주세요."
    assert data["cards"][0]["kind"] == "insert"
    assert client.get("/api/cosmetics").json()["items"] == []


def test_카드를_확인하면_등록되고_두_번은_안_됨(app, monkeypatch):
    client = login(app)
    token = 등록_카드_받기(client, monkeypatch)["cards"][0]["token"]
    response = client.post("/api/chat/confirm", json={"token": token})
    assert response.status_code == 200
    assert response.json()["done"].startswith("등록했어요. 라운드랩 독도 토너")
    assert len(client.get("/api/cosmetics").json()["items"]) == 1
    assert client.post("/api/chat/confirm", json={"token": token}).status_code == 409
    assert len(client.get("/api/cosmetics").json()["items"]) == 1


def test_다른_사람의_카드는_못_씀(app, monkeypatch):
    token = 등록_카드_받기(login(app, "a"), monkeypatch)["cards"][0]["token"]
    other = login(app, "b")
    assert other.post("/api/chat/confirm", json={"token": token}).status_code == 400
    assert other.get("/api/cosmetics").json()["items"] == []


def test_고친_카드는_못_씀(app, monkeypatch):
    client = login(app)
    token = 등록_카드_받기(client, monkeypatch)["cards"][0]["token"]
    assert client.post("/api/chat/confirm", json={"token": token[:-3] + "abc"}).status_code == 400


def test_붐비면_503(app, monkeypatch):
    @asynccontextmanager
    async def asker(today):
        async def ask(contents):
            raise gemini.Busy()
        yield ask
    monkeypatch.setattr(gemini, "asker", asker)
    response = login(app).post("/api/chat", json={"message": "안녕"})
    assert response.status_code == 503
    assert "붐벼요" in response.json()["error"]


def test_빈_말은_안_받음(app):
    client = login(app)
    assert client.post("/api/chat", json={"message": "   "}).status_code == 400
    assert client.post("/api/chat", json={"message": ""}).status_code == 400


def test_로그인해야_말할_수_있음(app):
    assert guest(app).post("/api/chat", json={"message": "안녕"}).status_code == 401


def test_둘러보기는_정해진_횟수까지(app, monkeypatch):
    가짜_나화몬(monkeypatch, [글("안녕하세요.") for _ in range(10)])
    client = guest(app)
    uid = storage.get_or_create_user("guest-1")
    client.cookies.set("session", session.encode({"user_id": uid, "guest": True, "seen_day": str(date.today())}),
                       domain="testserver.local")
    codes = [client.post("/api/chat", json={"message": "안녕"}).status_code for _ in range(6)]
    assert codes == [200, 200, 200, 200, 200, 403]


def test_신고하면_남음(app):
    client = login(app)
    response = client.post("/api/chat/report", json={"question": "토너 언제까지야?", "answer": "이상한 답", "reason": ""})
    assert response.status_code == 200
    conn = storage.connect()
    rows = conn.execute("SELECT question, answer FROM chat_reports").fetchall()
    conn.close()
    assert [tuple(row) for row in rows] == [("토너 언제까지야?", "이상한 답")]


def test_정원_단추가_답에_실려_옴(app, monkeypatch):
    가짜_나화몬(monkeypatch, [부름("open_screen", screen="garden"), 글("정원으로 가요!")])
    response = login(app).post("/api/chat", json={"message": "정원게임할래!"})
    assert response.status_code == 200
    assert response.json()["links"] == [{"to": "/garden", "label": "나화몬 정원"}]

def 기록들():
    conn = storage.connect()
    rows = conn.execute("SELECT status, rounds, tools, cards FROM agent_runs ORDER BY id").fetchall()
    conn.close()
    return [tuple(row) for row in rows]


def test_말할_때마다_실행_기록이_남음(app, monkeypatch):
    등록_카드_받기(login(app), monkeypatch)
    assert 기록들() == [("ok", 2, '["insert_cos"]', 1)]


def test_붐빈_것도_기록에_남음(app, monkeypatch):
    @asynccontextmanager
    async def asker(today):
        async def ask(contents):
            raise gemini.Busy()
        yield ask
    monkeypatch.setattr(gemini, "asker", asker)
    login(app).post("/api/chat", json={"message": "안녕"})
    assert 기록들() == [("busy", 1, "[]", 0)]

def test_확인한_등록을_되돌리고_두_번은_안_됨(app, monkeypatch):
    client = login(app)
    token = 등록_카드_받기(client, monkeypatch)["cards"][0]["token"]
    undo = client.post("/api/chat/confirm", json={"token": token}).json()["undo"]
    response = client.post("/api/chat/undo", json={"token": undo})
    assert response.status_code == 200
    assert response.json()["done"].startswith("등록을 되돌렸어요")
    assert client.get("/api/cosmetics").json()["items"] == []
    assert client.post("/api/chat/undo", json={"token": undo}).status_code == 409


def test_남의_되돌리기_표는_못_씀(app, monkeypatch):
    client = login(app, "a")
    token = 등록_카드_받기(client, monkeypatch)["cards"][0]["token"]
    undo = client.post("/api/chat/confirm", json={"token": token}).json()["undo"]
    assert login(app, "b").post("/api/chat/undo", json={"token": undo}).status_code == 400
    assert len(client.get("/api/cosmetics").json()["items"]) == 1

def test_확인_전_쿠키로_한_번_더_보내도_한_번만_등록됨(app, monkeypatch):
    client = login(app)
    token = 등록_카드_받기(client, monkeypatch)["cards"][0]["token"]
    before = client.cookies.get("session")
    assert client.post("/api/chat/confirm", json={"token": token}).status_code == 200
    same_tap = guest(app)
    same_tap.cookies.set("session", before, domain="testserver.local")
    assert same_tap.post("/api/chat/confirm", json={"token": token}).status_code == 409
    assert len(client.get("/api/cosmetics").json()["items"]) == 1


def test_되돌리기도_확인_전_쿠키로_두_번은_안_됨(app, monkeypatch):
    client = login(app)
    token = 등록_카드_받기(client, monkeypatch)["cards"][0]["token"]
    undo = client.post("/api/chat/confirm", json={"token": token}).json()["undo"]
    before = client.cookies.get("session")
    assert client.post("/api/chat/undo", json={"token": undo}).status_code == 200
    same_tap = guest(app)
    same_tap.cookies.set("session", before, domain="testserver.local")
    assert same_tap.post("/api/chat/undo", json={"token": undo}).status_code == 409


def test_하루_횟수는_다시_로그인해도_이어서_셈(app, monkeypatch):
    from server.routes import chat as chat_route
    monkeypatch.setattr(chat_route, "DAILY_CHATS", 3)
    가짜_나화몬(monkeypatch, [글("안녕하세요.") for _ in range(10)])
    first = login(app, "same-person")
    assert [first.post("/api/chat", json={"message": "안녕"}).status_code for _ in range(2)] == [200, 200]
    again = login(app, "same-person")
    assert [again.post("/api/chat", json={"message": "안녕"}).status_code for _ in range(2)] == [200, 429]


def test_둘러보기_횟수는_쿠키를_처음_것으로_바꿔도_이어서_셈(app, monkeypatch):
    가짜_나화몬(monkeypatch, [글("안녕하세요.") for _ in range(10)])
    uid = storage.get_or_create_user("guest-2")
    fresh = session.encode({"user_id": uid, "guest": True, "seen_day": str(date.today())})
    codes = []
    for _ in range(6):
        client = guest(app)
        client.cookies.set("session", fresh, domain="testserver.local")
        codes.append(client.post("/api/chat", json={"message": "안녕"}).status_code)
    assert codes == [200, 200, 200, 200, 200, 403]


def test_실행_기록에_모델과_토큰이_같이_남음(app, monkeypatch):
    @asynccontextmanager
    async def asker(today):
        async def ask(contents):
            ask.spent["model"] = "gemini-3.5-flash-lite"
            ask.spent["tokens_in"] += 900
            ask.spent["tokens_out"] += 40
            return 글("안녕하세요.")
        ask.spent = {"model": "", "tokens_in": 0, "tokens_out": 0}
        yield ask
    monkeypatch.setattr(gemini, "asker", asker)
    client = login(app)
    assert client.post("/api/chat", json={"message": "안녕"}).status_code == 200
    conn = storage.connect()
    row = conn.execute("SELECT model, tokens_in, tokens_out FROM agent_runs").fetchone()
    conn.close()
    assert tuple(row) == ("gemini-3.5-flash-lite", 900, 40)


def test_조건으로_찾고_고치기_카드를_확인하면_바뀜(app, monkeypatch):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    items = client.get("/api/cosmetics").json()["items"]
    cos_id = items[0]["id"]
    가짜_나화몬(monkeypatch, [부름("search_cos", brand="라운드"), 부름("update_cos", cos_id=cos_id, field="pao_month", value="12"),
                         글("아래 카드를 확인해 주세요.")])
    data = client.post("/api/chat", json={"message": "라운드랩 토너 사용기간 12개월로 고쳐 줘", "history": []}).json()
    assert data["cards"][0]["kind"] == "update"
    assert client.post("/api/chat/confirm", json={"token": data["cards"][0]["token"]}).status_code == 200
    assert client.get("/api/cosmetics").json()["items"][0]["pao_month"] == 12


def test_빼기를_되돌리면_같은_번호로_돌아오고_뺀_기록은_원래_화장품을_가리킴(app, monkeypatch):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    cos_id = client.get("/api/cosmetics").json()["items"][0]["id"]
    가짜_나화몬(monkeypatch, [부름("delete_cos", cos_id=cos_id, reason="not_suitable"), 글("아래 카드를 확인해 주세요.")])
    token = client.post("/api/chat", json={"message": "독도 토너 안 맞았어", "history": []}).json()["cards"][0]["token"]
    undo = client.post("/api/chat/confirm", json={"token": token}).json()["undo"]
    conn = storage.connect()
    assert conn.execute("SELECT cosmetic_id FROM deleted").fetchone()[0] == cos_id
    conn.close()
    assert client.post("/api/chat/undo", json={"token": undo}).status_code == 200
    assert client.get("/api/cosmetics").json()["items"][0]["id"] == cos_id


def test_화장대에서_뺀_기록도_원래_화장품을_가리킴(app):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "에스트라", "name": "아토베리어 크림", "open_date": "2026-11-01", "pao_month": 12})
    cos_id = client.get("/api/cosmetics").json()["items"][0]["id"]
    assert client.post(f"/api/cosmetics/{cos_id}/delete", json={"reason": "used_up"}).status_code == 200
    conn = storage.connect()
    assert conn.execute("SELECT cosmetic_id FROM deleted").fetchone()[0] == cos_id
    conn.close()


def test_나화몬이_성분으로_찾아서_답함(app, monkeypatch):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    cid = client.get("/api/cosmetics").json()["items"][0]["id"]
    client.put(f"/api/cosmetics/{cid}/ingredients", json={"text": "정제수, 향료"})
    받은 = []

    @asynccontextmanager
    async def asker(today):
        answers = [부름("find_by_ingredient", ingredient="향료"), 글("독도 토너에 향료가 들어 있어요.")]

        async def ask(contents):
            받은.append(contents)
            return answers.pop(0)
        yield ask
    monkeypatch.setattr(gemini, "asker", asker)
    data = client.post("/api/chat", json={"message": "향료 들어간 거 있어?", "history": []}).json()
    assert data["reply"] == "독도 토너에 향료가 들어 있어요."
    tool_result = 받은[1][-1].parts[0].function_response.response["result"]
    assert tool_result["items"][0]["name"] == "독도 토너" and tool_result["without_ingredient_list"] == 0
