"""
로그인 쿠키(session). 쿠키 안에 {"user_id": 3, "guest": True ...} 같은 작은 사전을 서명해서 넣는다.
Flask 의 세션 쿠키와 똑같은 모양(itsdangerous · salt "cookie-session" · sha1)이라서
Flask 에서 FastAPI 로 바꿔도 테스터들의 로그인이 그대로 이어진다
"""
import hashlib
import json
from http.cookies import SimpleCookie

from itsdangerous import BadSignature, URLSafeTimedSerializer

from server import settings

COOKIE = "session"
MAX_AGE = int(settings.SESSION_LIFETIME.total_seconds())


class _Json:
    """Flask 가 쓰는 것처럼 빈칸 없는 JSON"""

    @staticmethod
    def dumps(value):
        return json.dumps(value, separators=(",", ":"), ensure_ascii=False)

    @staticmethod
    def loads(text):
        return json.loads(text)


def _signer(secret):
    return URLSafeTimedSerializer(secret, salt="cookie-session", serializer=_Json,
                                  signer_kwargs={"key_derivation": "hmac", "digest_method": hashlib.sha1})


def encode(data, secret=None):
    """사전 → 서명한 쿠키 값"""
    return _signer(secret or settings.SECRET_KEY).dumps(data)


def decode(value, secret=None):
    """쿠키 값 → 사전. 서명이 틀리거나 1년이 지났으면 빈 사전"""
    try:
        data = _signer(secret or settings.SECRET_KEY).loads(value, max_age=MAX_AGE)
    except (BadSignature, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


class SessionMiddleware:
    """요청마다 쿠키를 읽어 request.session 에 넣고, 응답을 보낼 때 다시 굽는다 (비었으면 지운다)"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return
        had = False
        scope["session"] = {}
        for name, value in scope.get("headers", []):
            if name == b"cookie":
                jar = SimpleCookie(value.decode("latin-1"))
                if COOKIE in jar:
                    had = True
                    scope["session"] = decode(jar[COOKIE].value)

        async def send_with_cookie(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                session = scope["session"]
                if session:
                    cookie = f"{COOKIE}={encode(session)}; Max-Age={MAX_AGE}; Path=/; HttpOnly; SameSite=Lax"
                    headers.append((b"set-cookie", cookie.encode("latin-1")))
                elif had:
                    headers.append((b"set-cookie", f"{COOKIE}=; Max-Age=0; Path=/; HttpOnly; SameSite=Lax".encode("latin-1")))
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_with_cookie)
