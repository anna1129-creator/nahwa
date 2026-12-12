"""
화면 주소: 어느 화면이든 React 의 index.html 한 장을 돌려주면 React 가 주소를 보고 화면을 그린다.
그 밖에 서비스 워커(sw.js), 앱 연결 확인(assetlinks.json), 그림 · CSS · JS(/static) 를 보낸다
"""
import os
import re

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from db import stats, storage
from server import settings
from server.deps import error

router = APIRouter()

SCREENS = ["/", "/list", "/add", "/edit/{cid}", "/delete/{cid}", "/photo", "/chat", "/alarm",
           "/fortune", "/welcome", "/room", "/garden", "/story", "/story/{key}",
           "/quiz", "/quiz/{key}", "/quiz/{key}/result", "/account/delete", "/privacy"]


def react():
    return FileResponse(settings.APP_INDEX, media_type="text/html", headers={"Cache-Control": "no-cache"})


def _screen():
    return react()


for path in SCREENS:
    router.add_api_route(path, _screen, methods=["GET"], include_in_schema=False)


@router.get("/login", include_in_schema=False)
def login_page(request: Request):
    if request.session.get("user_id") is not None:
        return RedirectResponse("/", status_code=302)
    return react()


@router.get("/admin", include_in_schema=False)
def admin_page(request: Request):
    if not stats.is_admin(storage.get_sub(request.session["user_id"]), settings.admin_sub()):
        return error("없는 화면이에요.", 404)
    return react()


@router.get("/portfolio", include_in_schema=False)
def portfolio():
    return FileResponse(os.path.join(settings.STATIC, "portfolio", "index.html"), media_type="text/html",
                        headers={"Cache-Control": "no-cache"})


MOVED_PORTFOLIOS = dict.fromkeys(("acct", "biz", "buy", "dx", "entry", "hr", "pm", "sales", "scm"), "/portfolio")
MOVED_PORTFOLIOS["fin"] = "/portfolio/mart"


@router.get("/portfolio/{name}", include_in_schema=False)
def portfolio_page(name: str):
    if name in MOVED_PORTFOLIOS:
        return RedirectResponse(MOVED_PORTFOLIOS[name], status_code=302)
    if re.fullmatch(r"[a-z]+", name):
        for folder in settings.portfolio_dirs():
            page = os.path.join(folder, name, "index.html")
            if os.path.isfile(page):
                return FileResponse(page, media_type="text/html", headers={"Cache-Control": "no-cache"})
    return error("없는 화면이에요.", 404)


@router.get("/sw.js", include_in_schema=False)
def service_worker():
    return FileResponse(os.path.join(settings.STATIC, "sw.js"), media_type="text/javascript")


@router.get("/.well-known/assetlinks.json", include_in_schema=False)
def assetlinks():
    return FileResponse(os.path.join(settings.STATIC, "assetlinks.json"), media_type="application/json")


class Static(StaticFiles):
    """빌드한 화면 조각(app/assets)과 ?v= 가 붙은 파일은 1년 동안 다시 받지 않게 한다"""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if path.startswith("app/assets/") or b"v=" in scope.get("query_string", b""):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response


static = Static(directory=settings.STATIC)
