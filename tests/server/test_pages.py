"""로그인 검사 · 화면 주소 · 로그인 없이 여는 주소 · 관리자"""
import httpx
from authlib.integrations.base_client.errors import OAuthError
from fastapi.responses import RedirectResponse

from db import storage
from server import settings
from server.routes import login as login_routes
from tests.server.helpers import guest, login


def test_구글에서_돌아올_주소는_바깥_주소로(app, monkeypatch):
    """PythonAnywhere 의 ASGI 사이트는 https 로 받아도 앱에는 http 로 보인다 → .env 의 PUBLIC_URL 로 만든다"""
    async def 구글로(request, redirect_uri, **kwargs):
        return RedirectResponse(redirect_uri)

    monkeypatch.setattr(login_routes.oauth.google, "authorize_redirect", 구글로)
    client = guest(app)
    monkeypatch.delenv("PUBLIC_URL", raising=False)
    assert client.get("/login/google").headers["location"] == "http://testserver/callback"
    monkeypatch.setenv("PUBLIC_URL", "https://nahwa.pythonanywhere.com/")
    assert client.get("/login/google").headers["location"] == "https://nahwa.pythonanywhere.com/callback"


def test_구글_로그인이_실패하면_로그인_화면에_안내(app, monkeypatch):
    """구글에서 취소했을 때(OAuthError)와 서버가 구글에 못 닿았을 때(httpx.ConnectError)"""
    for problem in (OAuthError(error="access_denied"), httpx.ConnectError("All connection attempts failed")):
        async def 실패(request, **kwargs):
            raise problem

        monkeypatch.setattr(login_routes.oauth.google, "authorize_access_token", 실패)
        response = guest(app).get("/callback?state=x&code=y")
        assert (response.status_code, response.headers["location"]) == (302, "/login?fail=1"), type(problem).__name__


def test_로그인_화면은_로그인하면_홈으로(app):
    assert guest(app).get("/login").status_code == 200
    response = login(app).get("/login")
    assert (response.status_code, response.headers["location"]) == (302, "/")


def test_방침과_서비스워커는_로그인_없이(app):
    client = guest(app)
    for path in ("/privacy", "/api/privacy", "/sw.js", "/.well-known/assetlinks.json", "/static/manifest.json"):
        assert client.get(path).status_code == 200, path
    assert set(client.get("/api/privacy").json()) == {"contact"}


def test_둘러보기는_손님_계정을_만들고_처음_만화로(app):
    client = guest(app)
    response = client.get("/demo")
    assert (response.status_code, response.headers["location"]) == (302, "/welcome")
    assert client.get("/api/me").json()["guest"] is True


def test_지워진_손님_계정이면_로그인이_풀린다(app):
    client = guest(app)
    client.get("/demo")
    uid = storage.connect().execute("SELECT id FROM users ORDER BY id DESC").fetchone()["id"]
    storage.delete_user(uid)
    assert client.get("/api/home").status_code == 401
    assert client.get("/api/home").status_code == 401


def test_로그아웃하면_다시_401(app):
    client = login(app)
    assert client.get("/api/home").status_code == 200
    assert client.get("/logout").headers["location"] == "/login"
    assert client.get("/api/home").status_code == 401


def test_관리자가_아니면_관리자_화면과_숫자는_없는_주소(app, monkeypatch):
    monkeypatch.setattr(settings, "admin_sub", lambda: "boss")
    assert login(app, "someone").get("/admin").status_code == 404
    assert login(app, "someone").get("/api/admin").status_code == 404
    boss = login(app, "boss")
    assert boss.get("/admin").status_code == 200
    numbers = boss.get("/api/admin").json()
    assert {"users", "today_visit", "rate", "kinds", "reasons"} <= set(numbers)


def test_크론_열쇠가_틀리면_없는_주소(app, monkeypatch):
    monkeypatch.setattr(settings, "cron_key", lambda: "right")
    client = guest(app)
    assert client.get("/cron/send", headers={"X-Cron-Key": "wrong"}).status_code == 404
    assert client.get("/cron/send").status_code == 404


def test_보낸_값의_모양이_틀리면_400과_안내(app):
    response = login(app).post("/api/quiz/beauty", json={"answers": ["A"]})
    assert response.status_code == 400 and response.json()["error"]


def test_만화는_HTML_없이_조각으로(app):
    client = login(app)
    cover = client.get("/api/story").json()["episodes"][1]["cover"]
    cut = client.get("/api/story/meet").json()["cuts"][0]
    assert cover[0]["t"] == "actor" and cut["picture"]["t"] == "stage"
    assert "<" not in repr(cut)


def test_포트폴리오와_시연_영상은_로그인_없이(app):
    client = guest(app)
    page = client.get("/portfolio")
    assert page.status_code == 200
    assert "조안나 포트폴리오" in page.text
    video = client.get("/static/portfolio/nahwa_demo.mp4", headers={"Range": "bytes=0-99"})
    assert (video.status_code, len(video.content)) == (206, 100)
    data = client.get("/portfolio/data")
    assert data.status_code == 200
    assert "데이터 리서치 포트폴리오" in data.text
    shot = client.get("/static/portfolio/data/assets/service_high.jpg")
    assert shot.status_code == 200
    for name, word in (("nahwa", "나화몬"), ("mart", "DBE Control Center"), ("dl", "DistilBERT"), ("svs", "Science Visual Studio")):
        sub = client.get(f"/portfolio/{name}")
        assert (sub.status_code, word in sub.text) == (200, True), name
    assert client.get("/portfolio/secret").status_code == 404


def test_지운_직무별_포트폴리오_주소는_메인으로_보낸다(app, tmp_path, monkeypatch):
    (tmp_path / "dx").mkdir()
    (tmp_path / "dx" / "index.html").write_text("예전 직무 페이지", encoding="utf-8")
    monkeypatch.setenv("PORTFOLIO_DIR", str(tmp_path))
    client = guest(app)
    for name in ("acct", "biz", "buy", "dx", "entry", "hr", "pm", "sales", "scm"):
        page = client.get(f"/portfolio/{name}", follow_redirects=False)
        assert (page.status_code, page.headers["location"]) == (302, "/portfolio"), name
    data = client.get("/portfolio/fin", follow_redirects=False)
    assert (data.status_code, data.headers["location"]) == (302, "/portfolio/mart")


def test_포트폴리오_하위_페이지는_저장소_밖_폴더를_먼저_본다(app, tmp_path, monkeypatch):
    (tmp_path / "sample").mkdir()
    (tmp_path / "sample" / "index.html").write_text("밖에 둔 페이지", encoding="utf-8")
    (tmp_path / "nahwa").mkdir()
    (tmp_path / "nahwa" / "index.html").write_text("밖에 둔 나화", encoding="utf-8")
    monkeypatch.setenv("PORTFOLIO_DIR", str(tmp_path))
    client = guest(app)
    assert client.get("/portfolio/sample").text == "밖에 둔 페이지"
    assert client.get("/portfolio/nahwa").text == "밖에 둔 나화"
    assert client.get("/portfolio/data").status_code == 200
    for bad in ("_print", "Sample", "reel", "..%2Fapp"):
        assert client.get(f"/portfolio/{bad}").status_code == 404, bad
