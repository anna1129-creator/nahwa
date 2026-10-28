"""구글 로그인 · 둘러보기(손님 계정) · 로그아웃"""
from authlib.integrations.starlette_client import OAuth
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from db import storage
from server import settings

router = APIRouter(include_in_schema=False)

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


@router.get("/login/google")
async def login_google(request: Request):
    return await oauth.google.authorize_redirect(request, str(request.url_for("callback")), prompt="select_account")


@router.get("/callback")
async def callback(request: Request):
    token = await oauth.google.authorize_access_token(request)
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
