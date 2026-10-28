import pytest

from server import session

SECRET = "test-only"


def test_넣은_것을_그대로_꺼낸다():
    data = {"user_id": 3, "guest": True, "seen_day": "2026-10-28"}
    assert session.decode(session.encode(data, SECRET), SECRET) == data


def test_서명이_틀리면_빈_세션():
    value = session.encode({"user_id": 3}, SECRET)
    assert session.decode(value, "다른 열쇠") == {}
    assert session.decode(value[:-2] + "xx", SECRET) == {}
    assert session.decode("아무 글자", SECRET) == {}


def test_Flask_가_만든_로그인_쿠키를_읽는다():
    """Flask 에서 FastAPI 로 바꿔도 테스터들의 로그인이 풀리지 않는지"""
    flask = pytest.importorskip("flask")
    app = flask.Flask(__name__)
    app.secret_key = SECRET
    signer = app.session_interface.get_signing_serializer(app)
    data = {"user_id": 7, "_permanent": True, "seen_day": "2026-10-28", "guest": True}
    assert session.decode(signer.dumps(data), SECRET) == data


def test_FastAPI_가_만든_쿠키를_Flask_도_읽는다():
    """문제가 생겨 Flask 판으로 되돌려도 로그인이 이어지는지"""
    flask = pytest.importorskip("flask")
    app = flask.Flask(__name__)
    app.secret_key = SECRET
    signer = app.session_interface.get_signing_serializer(app)
    data = {"user_id": 7, "seen_day": "2026-10-28"}
    assert signer.loads(session.encode(data, SECRET)) == data
