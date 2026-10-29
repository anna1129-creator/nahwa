"""
나화 서버 (FastAPI). 요청은 바깥부터 이 순서로 지난다:
https 였는지 읽기 → 로그인 쿠키 읽기(session.py) → 로그인 검사(guard.py) → 주소(routes/ · pages.py) → /static 파일
내 컴퓨터에서: python -m uvicorn server.main:app --reload --port 5000
PythonAnywhere 에서는 ASGI 사이트(시험판)로 uvicorn 이 이 app 을 바로 돌린다 (README 의 배포)
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from server import pages
from server.deps import error
from server.guard import LoginGuard
from server.routes import ROUTERS
from server.session import SessionMiddleware

app = FastAPI(title="나화", docs_url=None, redoc_url=None, openapi_url=None)

for router in ROUTERS:
    app.include_router(router)
app.include_router(pages.router)
app.mount("/static", pages.static, name="static")

app.add_middleware(LoginGuard)
app.add_middleware(SessionMiddleware)   # 나중에 넣은 것이 바깥이라, 쿠키를 먼저 읽고 나서 로그인을 검사한다
# PythonAnywhere 는 https 로 받은 요청을 http 로 넘기고 X-Forwarded-Proto 에 https 라고 적는다.
# 이걸 읽지 않으면 구글 로그인에서 돌아올 주소가 http:// 로 만들어져 구글이 받지 않는다
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts="*")


@app.exception_handler(RequestValidationError)
async def bad_body(request: Request, exc: RequestValidationError):
    """보낸 값의 모양이 틀리면 다른 오류와 같은 {"error": ...} 모양으로"""
    return error("보낸 값이 이상해요. 다시 해 주세요.", 400)
