from ai import vision
from tests.server.helpers import login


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
