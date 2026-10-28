"""서버 시험에서 같이 쓰는 것: 로그인 안 한 사람 · 로그인한 사람"""
from datetime import date

from fastapi.testclient import TestClient

from db import storage
from server import session


def guest(app):
    """로그인하지 않은 사람 (옮겨 가는 주소를 따라가지 않는다)"""
    return TestClient(app, follow_redirects=False)


def login(app, sub="test-user"):
    """구글로 로그인한 사람. 로그인 쿠키를 직접 구워 넣는다"""
    client = guest(app)
    uid = storage.get_or_create_user(sub)
    client.cookies.set("session", session.encode({"user_id": uid, "seen_day": str(date.today())}), domain="testserver.local")
    return client
