"""
로그인 검사: 모든 주소가 이 한 곳을 지난다.
로그인이 안 되어 있으면 /api/ 주소는 401, 화면 주소는 /login 으로 보낸다.
둘러보기 손님 계정이 지워졌으면 로그아웃시키고, 로그인한 사람은 하루에 한 번 방문을 센다
"""
from datetime import date

from fastapi.responses import JSONResponse, RedirectResponse

from db import stats, storage

OPEN = ("/login", "/callback", "/static", "/sw.js", "/cron", "/privacy", "/api/privacy", "/.well-known", "/demo", "/portfolio")


def need_login(path):
    if path.startswith("/api/"):
        return JSONResponse({"error": "로그인이 필요해요."}, status_code=401)
    return RedirectResponse("/login", status_code=302)


def check(path, session):
    """막아야 하면 돌려줄 응답, 지나가도 되면 None"""
    if path.startswith(OPEN):
        return None
    if session.get("user_id") is None:
        return need_login(path)
    if session.get("guest") and storage.get_sub(session["user_id"]) is None:
        session.clear()
        return need_login(path)
    today = str(date.today())
    if not session.get("guest") and session.get("seen_day") != today:
        conn = storage.connect()
        stats.record_visit(conn, session["user_id"], today)
        conn.close()
        session["seen_day"] = today
    return None


class LoginGuard:
    """로그인 쿠키(session.py) 안쪽에서 돈다. 요청마다 check 를 부르고, 막히면 그 응답을 바로 보낸다"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            blocked = check(scope["path"], scope["session"])
            if blocked is not None:
                await blocked(scope, receive, send)
                return
        await self.app(scope, receive, send)
