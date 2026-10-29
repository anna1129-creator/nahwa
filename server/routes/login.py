"""구글 로그인 · 둘러보기(손님 계정) · 로그아웃"""
import logging

import httpx
from authlib.integrations.base_client.errors import OAuthError
from authlib.integrations.starlette_client import OAuth
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from db import storage
from server import settings

router = APIRouter(include_in_schema=False)
log = logging.getLogger("nahwa")

oauth = OAuth()
oauth.register(
    name="google",
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url=settings.GOOGLE_METADATA,
    client_kwargs={"scope": "openid"},
)


def go(path):
    return RedirectResponse(path, status_code=302)


def callback_url(request):
    """구글 로그인 뒤 돌아올 주소. 바깥 주소(PUBLIC_URL)가 정해져 있으면 그 주소로 만든다"""
    base = settings.public_url()
    return base + "/callback" if base else str(request.url_for("callback"))


@router.get("/login/google")
async def login_google(request: Request):
    return await oauth.google.authorize_redirect(request, callback_url(request), prompt="select_account")


@router.get("/callback")
async def callback(request: Request):
    """구글에서 돌아오는 곳. 구글에서 취소했거나 서버가 구글에 못 닿으면 하얀 오류 화면 대신 로그인 화면에 안내를 띄운다
    (무엇이 문제였는지는 서버 오류 기록에 남긴다)"""
    try:
        token = await oauth.google.authorize_access_token(request)
    except (OAuthError, httpx.HTTPError):
        log.exception("login")
        return go("/login?fail=1")
    sub = token["userinfo"]["sub"]
    first_time = storage.find_user(sub) is None
    request.session["user_id"] = storage.get_or_create_user(sub)
    request.session["_permanent"] = True
    return go("/welcome" if first_time else "/")


@router.get("/demo")
def demo_start(request: Request):
    if request.session.get("user_id") is not None:
        return go("/")
    storage.delete_old_guests()
    request.session["user_id"] = storage.create_guest()
    request.session["guest"] = True
    request.session["_permanent"] = True
    return go("/welcome")


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return go("/login")
