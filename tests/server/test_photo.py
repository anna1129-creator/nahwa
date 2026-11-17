from ai import vision
from server.routes import photo
from tests.server.helpers import guest, login


def 사진_보내기(client):
    return client.post("/api/photo", files={"photo": ("box.jpg", b"jpeg-bytes", "image/jpeg")})


def test_읽은_결과가_옴(app, monkeypatch):
    받은 = []

    async def 가짜_읽기(data):
        받은.append(data)
        return {"brand": "라운드랩", "name": "독도 토너", "pao_month": 12}

    monkeypatch.setattr(vision, "read_photo", 가짜_읽기)
    response = 사진_보내기(login(app))
    assert response.status_code == 200
    assert response.json() == {"read": {"brand": "라운드랩", "name": "독도 토너", "pao_month": 12}}
    assert 받은 == [b"jpeg-bytes"]


def test_붐비면_503(app, monkeypatch):
    async def 붐빔(data):
        raise vision.Busy()

    monkeypatch.setattr(vision, "read_photo", 붐빔)
    response = 사진_보내기(login(app))
    assert response.status_code == 503
    assert "붐벼요" in response.json()["error"]


def test_다른_오류는_500(app, monkeypatch):
    async def 고장(data):
        raise RuntimeError("boom")

    monkeypatch.setattr(vision, "read_photo", 고장)
    assert 사진_보내기(login(app)).status_code == 500


def test_사진이_없으면_400(app):
    assert login(app).post("/api/photo").status_code == 400


def test_둘러보기는_3번까지_서버에_세서_예전_쿠키를_다시_써도_못_넘김(app, monkeypatch):
    async def 가짜_읽기(data):
        return {"brand": "라운드랩", "name": "독도 토너", "pao_month": 12}

    monkeypatch.setattr(vision, "read_photo", 가짜_읽기)
    client = guest(app)
    client.get("/demo")
    first_cookie = client.cookies.get("session")
    assert [사진_보내기(client).status_code for _ in range(4)] == [200, 200, 200, 403]
    client.cookies.set("session", first_cookie, domain="testserver.local")
    assert 사진_보내기(client).status_code == 403


def test_로그인하면_하루_DAILY_PHOTOS번까지(app, monkeypatch):
    async def 가짜_읽기(data):
        return {"brand": "라운드랩", "name": "독도 토너", "pao_month": 12}

    monkeypatch.setattr(vision, "read_photo", 가짜_읽기)
    monkeypatch.setattr(photo, "DAILY_PHOTOS", 2)
    client = login(app)
    assert [사진_보내기(client).status_code for _ in range(3)] == [200, 200, 429]
    assert "2번" in 사진_보내기(client).json()["error"]


def test_쿠키를_지워도_하루_횟수는_그대로(app, monkeypatch):
    async def 가짜_읽기(data):
        return {"brand": "라운드랩", "name": "독도 토너", "pao_month": 12}

    monkeypatch.setattr(vision, "read_photo", 가짜_읽기)
    monkeypatch.setattr(photo, "DAILY_PHOTOS", 1)
    assert 사진_보내기(login(app)).status_code == 200
    assert 사진_보내기(login(app)).status_code == 429


def test_너무_큰_사진은_413_이고_Gemini_를_부르지_않음(app, monkeypatch):
    불림 = []

    async def 가짜_읽기(data):
        불림.append(len(data))
        return {}

    monkeypatch.setattr(vision, "read_photo", 가짜_읽기)
    monkeypatch.setattr(photo, "MAX_BYTES", 10)
    response = login(app).post("/api/photo", files={"photo": ("box.jpg", b"x" * 11, "image/jpeg")})
    assert response.status_code == 413
    assert 불림 == []
