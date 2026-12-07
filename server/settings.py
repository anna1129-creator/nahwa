"""환경 변수(.env)와 서버 시각. 서버 어디서나 값은 여기서 읽는다"""
import os
import time
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()
os.environ["TZ"] = "Asia/Seoul"
if hasattr(time, "tzset"):
    time.tzset()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
APP_INDEX = os.path.join(STATIC, "app", "index.html")


def portfolio_dirs():
    """포트폴리오 하위 페이지를 찾는 폴더. 저장소 밖 폴더(PORTFOLIO_DIR, 기본은 저장소 옆 nahwa_portfolio)를 먼저 본다"""
    outside = os.getenv("PORTFOLIO_DIR") or os.path.join(os.path.dirname(ROOT), "nahwa_portfolio")
    return outside, os.path.join(STATIC, "portfolio")

# 로그인 쿠키에 서명하는 열쇠. Flask 때 이름(FLASK_SECRET_KEY)도 읽어서, 바꿔도 로그인이 풀리지 않는다
SECRET_KEY = os.getenv("SECRET_KEY") or os.getenv("FLASK_SECRET_KEY") or ""
SESSION_LIFETIME = timedelta(days=365)

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_METADATA = "https://accounts.google.com/.well-known/openid-configuration"


def admin_sub():
    return os.getenv("ADMIN_SUB", "")


def cron_key():
    return os.getenv("CRON_KEY", "")


def public_url():
    """바깥에서 보이는 주소 (예: https://nahwa.pythonanywhere.com). 비어 있으면 들어온 요청의 주소를 그대로 쓴다.
    PythonAnywhere 의 ASGI 사이트는 https 로 받았다는 것을 앱에 알려 주지 않아서, 구글 로그인에서 돌아올 주소를 이걸로 만든다"""
    return os.getenv("PUBLIC_URL", "").rstrip("/")


def vapid_public_key():
    return os.getenv("VAPID_PUBLIC_KEY", "")
