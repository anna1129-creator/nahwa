"""자료 주소(/api/...)를 실제로 불러 보는 시험"""
from datetime import date, datetime, timedelta

import pytest

from db import storage
from tests.server.helpers import guest, login


def days_ago(n):
    return str(date.today() - timedelta(days=n))


def app_open_count():
    conn = storage.connect()
    count = conn.execute("SELECT COUNT(*) FROM app_opens").fetchone()[0]
    conn.close()
    return count


def test_앱으로_열면_하루에_한_번만_적는다(app):
    client = login(app)
    assert client.post("/api/app-open").json() == {"ok": True}
    client.post("/api/app-open")
    assert app_open_count() == 1


def test_체험_계정은_앱으로_열어도_세지_않는다(app):
    client = guest(app)
    client.get("/demo")
    assert client.post("/api/app-open").json() == {"ok": True}
    assert app_open_count() == 0


def test_계정을_지우면_앱_기록도_지운다(app):
    client = login(app)
    client.post("/api/app-open")
    client.post("/api/account/delete")
    assert app_open_count() == 0


def test_로그인_안_하면_자료_주소는_401(app):
    response = guest(app).get("/api/home")
    assert response.status_code == 401
    assert response.json()["error"]


def test_로그인_안_하면_화면은_로그인으로(app):
    response = guest(app).get("/list")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_화면_주소는_리액트_화면을_돌려줌(app):
    response = login(app).get("/garden")
    assert response.status_code == 200
    assert b'id="root"' in response.content


def test_등록하면_남은_날이_적은_순으로(app):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "토너", "open_date": days_ago(0), "category": "토너·스킨", "pao_month": 12})
    client.post("/api/cosmetics", json={"brand": "롬앤", "name": "틴트", "open_date": days_ago(178), "category": "립", "pao_month": 6})
    items = client.get("/api/cosmetics").json()["items"]
    assert [i["name"] for i in items] == ["틴트", "토너"]
    assert items[0]["hot"] is True
    assert items[0]["icon"] == "f_lip"


def test_사용기간을_모르면_종류로_예상(app):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "a", "name": "b", "open_date": days_ago(1), "category": "클렌저", "pao_month": None})
    item = client.get("/api/cosmetics").json()["items"][0]
    assert item["pao_month"] == 12
    assert item["pao_guessed"] is True


@pytest.mark.parametrize("body, message", [
    ({"brand": "", "name": "b", "open_date": "2026-10-01", "pao_month": 6}, "브랜드와 제품명"),
    ({"brand": "a", "name": "b", "open_date": "어제", "pao_month": 6}, "개봉일"),
    ({"brand": "a", "name": "b", "open_date": "2026-10-01", "pao_month": None}, "종류를 고르거나"),
    ({"brand": "a", "name": "b", "open_date": "2026-10-01", "pao_month": 0}, "1 이상"),
    ({"brand": "a", "name": "b", "open_date": "2026-10-01", "pao_month": "육"}, "숫자로"),
])
def test_등록_내용이_이상하면_400과_안내(app, body, message):
    response = login(app).post("/api/cosmetics", json=body)
    assert response.status_code == 400
    assert message in response.json()["error"]


def test_남의_화장품은_못_보고_못_고치고_못_지움(app):
    owner = login(app, "owner")
    owner.post("/api/cosmetics", json={"brand": "a", "name": "b", "open_date": days_ago(1), "pao_month": 6})
    cid = owner.get("/api/cosmetics").json()["items"][0]["id"]
    other = login(app, "other")
    assert other.get(f"/api/cosmetics/{cid}").status_code == 404
    assert other.put(f"/api/cosmetics/{cid}", json={"brand": "x", "name": "y", "open_date": days_ago(1), "pao_month": 6}).status_code == 404
    assert other.post(f"/api/cosmetics/{cid}/delete", json={"reason": "used_up"}).status_code == 404
    assert owner.get(f"/api/cosmetics/{cid}").json()["name"] == "b"


def test_수정하고_이유를_골라_지움(app):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "a", "name": "b", "open_date": days_ago(1), "pao_month": 6})
    cid = client.get("/api/cosmetics").json()["items"][0]["id"]
    client.put(f"/api/cosmetics/{cid}", json={"brand": "a", "name": "새 이름", "open_date": days_ago(1), "pao_month": 12})
    assert client.get(f"/api/cosmetics/{cid}").json()["pao_month"] == 12
    assert client.post(f"/api/cosmetics/{cid}/delete", json={"reason": "아무거나"}).status_code == 400
    assert client.post(f"/api/cosmetics/{cid}/delete", json={"reason": "used_up"}).json() == {"ok": True}
    assert client.get("/api/cosmetics").json()["items"] == []


def test_홈은_가장_급한_것과_개수를_알려줌(app):
    client = login(app)
    client.post("/api/cosmetics", json={"brand": "a", "name": "여유", "open_date": days_ago(0), "pao_month": 12})
    client.post("/api/cosmetics", json={"brand": "a", "name": "급함", "open_date": days_ago(178), "pao_month": 6})
    client.post("/api/cosmetics", json={"brand": "a", "name": "지남", "open_date": days_ago(400), "pao_month": 6})
    home = client.get("/api/home").json()
    assert home["hurry"]["name"] == "급함"
    assert home["count"] == 3
    assert home["gone"] == 1


def test_정원에_씨앗을_심으면_바로_바뀐_정원을_돌려줌(app):
    client = login(app)
    before = client.get("/api/garden").json()
    assert len(before["plots"]) == 6
    after = client.post("/api/garden/plant", json={"slot": 0, "kind": "daisy"}).json()
    assert after["plots"][0]["kind"] == "daisy"
    assert after["seeds"] == before["seeds"] - 1


def test_심리테스트는_첫_티켓으로_한_번(app):
    client = login(app)
    listing = client.get("/api/quiz").json()
    assert listing["first"] is True
    assert listing["tickets"] == 1
    key = listing["tests"][0]["key"]
    count = listing["tests"][0]["count"]
    assert client.post(f"/api/quiz/{key}", json={"answers": "A"}).status_code == 400
    result = client.post(f"/api/quiz/{key}", json={"answers": "A" * count}).json()["result"]
    assert client.get(f"/api/quiz/{key}/result").json()["name"] == result
    assert client.get("/api/quiz").json()["tickets"] == 0


def test_정원_RPG_정원사와_퀘스트와_도감을_함께_돌려줌(app):
    client = login(app)
    garden = client.get("/api/garden").json()
    rpg = garden["rpg"]
    assert (rpg["level"], rpg["title"]) == (1, "씨앗 정원사")
    assert [q["id"] for q in rpg["quests"]] == ["water", "plant", "pick", "deliver"]
    assert len(rpg["dex"]) == len(garden["kinds"]) * 3
    sunflower = next(k for k in garden["kinds"] if k["kind"] == "sunflower")
    assert sunflower["locked"] is True
    assert client.post("/api/garden/plant", json={"slot": 0, "kind": "sunflower"}).json()["plots"][0] is None
    after = client.post("/api/garden/plant", json={"slot": 0, "kind": "daisy"}).json()
    assert {"type": "exp", "amount": 4} in after["events"]
    assert next(q for q in after["rpg"]["quests"] if q["id"] == "plant")["done"] == 1


def test_정원_RPG_못_하는_일은_아무_일도_없이_돌려줌(app):
    client = login(app)
    client.get("/api/garden")
    for path in ("/api/garden/shoo", "/api/garden/tonic", "/api/garden/water", "/api/garden/pick"):
        response = client.post(path, json={"slot": 0})
        assert response.status_code == 200
        assert response.json()["events"] == []
    assert client.post("/api/garden/quest", json={"id": "pick"}).json()["events"] == []


def test_마을_정원_화면에_마을도_함께_돌려줌(app):
    client = login(app)
    town = client.get("/api/garden").json()["village"]
    assert town["honey"] == 30
    assert len(town["orders"]) == 2
    assert {b["kind"] for b in town["buildings"]} >= {"hive", "shop", "atelier", "house1", "fountain", "greenhouse"}
    after = client.post("/api/garden/build", json={"kind": "hive"}).json()
    assert after["events"][0]["type"] == "built"
    hive = next(b for b in after["village"]["buildings"] if b["kind"] == "hive")
    assert (hive["state"], after["village"]["honey"]) == ("building", 15)


def test_마을_정원에서_딴_꽃은_창고에_들어감(app):
    client = login(app)
    client.post("/api/garden/plant", json={"slot": 0, "kind": "daisy"})
    long_ago = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S")
    conn = storage.connect()
    conn.execute("UPDATE garden_plots SET planted_at=?, watered_at=?, watered2_at=?", (long_ago, long_ago, long_ago))
    conn.commit()
    conn.close()
    after = client.post("/api/garden/pick", json={"slot": 0}).json()
    assert {"type": "flower", "kind": "daisy", "count": 1} in after["events"]
    assert after["village"]["items"] == [{"item": "daisy", "name": "데이지", "count": 1, "sell": 2, "kind": "flower"}]


def test_마을_못_하는_일은_아무_일도_없이_돌려줌(app):
    client = login(app)
    client.get("/api/garden")
    for path, body in (("/api/garden/build", {"kind": "shop"}), ("/api/garden/open", {"kind": "hive"}),
                       ("/api/garden/upgrade", {"kind": "hive"}), ("/api/garden/rush", {"kind": "hive"}),
                       ("/api/garden/collect", {}), ("/api/garden/craft", {"recipe": "toner"}), ("/api/garden/take", {}),
                       ("/api/garden/deliver", {"slot": 0}), ("/api/garden/skip", {"slot": 9}), ("/api/garden/seed", {}),
                       ("/api/garden/sell", {"item": "daisy"}), ("/api/garden/plot", {}),
                       ("/api/garden/decor", {"spot": "x", "kind": "lamp"}), ("/api/garden/decor", {"spot": 0})):
        response = client.post(path, json=body)
        assert response.status_code == 200, path
        assert response.json()["events"] == [], path


def test_마을_꾸미기를_놓고_치움(app):
    client = login(app)
    placed = client.post("/api/garden/decor", json={"spot": 2, "kind": "fence"}).json()
    assert placed["village"]["decor"]["spots"][2]["kind"] == "fence"
    cleared = client.post("/api/garden/decor", json={"spot": 2}).json()
    assert cleared["events"] == [{"type": "cleared", "spot": 2}]
    assert cleared["village"]["decor"]["spots"][2]["kind"] is None


def test_전성분을_붙여_넣어_저장하고_다른_사람은_못_봄(app):
    from tests.server.helpers import login as 로그인
    client = 로그인(app, "ing-owner")
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    cid = client.get("/api/cosmetics").json()["items"][0]["id"]
    saved = client.put(f"/api/cosmetics/{cid}/ingredients", json={"text": "전성분: 정제수, 부틸렌글라이콜, 1,2-헥산다이올"})
    assert saved.json() == {"names": ["정제수", "부틸렌글라이콜", "1,2-헥산다이올"], "suspects": [], "roles": {}}
    assert client.get(f"/api/cosmetics/{cid}/ingredients").json()["names"][2] == "1,2-헥산다이올"
    other = 로그인(app, "ing-other")
    assert other.get(f"/api/cosmetics/{cid}/ingredients").status_code == 404
    assert other.put(f"/api/cosmetics/{cid}/ingredients", json={"names": ["정제수"]}).status_code == 404


def test_전성분_사진은_읽기만_하고_저장은_하지_않음(app, monkeypatch):
    from ai import ingredient_reader
    from tests.server.helpers import login as 로그인

    async def 가짜_읽기(data):
        return ["정제수", "판테놀"]

    monkeypatch.setattr(ingredient_reader, "read", 가짜_읽기)
    client = 로그인(app, "ing-photo")
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    cid = client.get("/api/cosmetics").json()["items"][0]["id"]
    response = client.post(f"/api/cosmetics/{cid}/ingredients/photo", files={"photo": ("a.jpg", b"jpeg", "image/jpeg")})
    assert response.json() == {"names": ["정제수", "판테놀"]}
    assert client.get(f"/api/cosmetics/{cid}/ingredients").json()["names"] == []


def test_전성분을_못_찾으면_다시_찍으라고_함(app, monkeypatch):
    from ai import ingredient_reader
    from tests.server.helpers import login as 로그인

    async def 빈_읽기(data):
        return []

    monkeypatch.setattr(ingredient_reader, "read", 빈_읽기)
    client = 로그인(app, "ing-empty")
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    cid = client.get("/api/cosmetics").json()["items"][0]["id"]
    assert client.post(f"/api/cosmetics/{cid}/ingredients/photo", files={"photo": ("a.jpg", b"jpeg", "image/jpeg")}).status_code == 422


def test_전성분을_저장하면_뒤에서_분류하고_다음에_볼_때_하는_일이_보임(app, monkeypatch):
    from ai import ingredient_roles
    from tests.server.helpers import login as 로그인
    물어본 = []

    async def 가짜_분류(names):
        물어본.append(list(names))
        return {"정제수": ("용제·베이스", "Water"), "판테놀": ("진정", "Panthenol")}, "fake-model"

    monkeypatch.setattr(ingredient_roles, "classify", 가짜_분류)
    client = 로그인(app, "ing-roles")
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    cid = client.get("/api/cosmetics").json()["items"][0]["id"]
    assert client.put(f"/api/cosmetics/{cid}/ingredients", json={"names": ["정제수", "판테놀"]}).json()["roles"] == {}
    assert client.get(f"/api/cosmetics/{cid}/ingredients").json()["roles"] == {"정제수": "용제·베이스", "판테놀": "진정"}
    client.get(f"/api/cosmetics/{cid}/ingredients")
    assert 물어본 == [["정제수", "판테놀"]]


def test_둘러보기_손님은_성분_분류를_묻지_않음(app, monkeypatch):
    from ai import ingredient_roles
    from tests.server.helpers import guest as 손님
    물어본 = []

    async def 가짜_분류(names):
        물어본.append(list(names))
        return {}, "fake"

    monkeypatch.setattr(ingredient_roles, "classify", 가짜_분류)
    client = 손님(app)
    client.get("/demo")
    client.post("/api/cosmetics", json={"brand": "라운드랩", "name": "독도 토너", "open_date": "2026-11-01", "pao_month": 6})
    cid = client.get("/api/cosmetics").json()["items"][0]["id"]
    assert client.put(f"/api/cosmetics/{cid}/ingredients", json={"names": ["정제수"]}).status_code == 200
    client.get(f"/api/cosmetics/{cid}/ingredients")
    assert 물어본 == []
