"""
PythonAnywhere Web 탭(WSGI)에서 FastAPI 를 돌리는 입구.
PythonAnywhere 의 ASGI(uvicorn) 지원은 아직 시험판이라, 그 전까지는 a2wsgi 로 감싸서 WSGI 로 돌린다.
WSGI 설정 파일에 적을 것:  from server.wsgi import application
"""
from a2wsgi import ASGIMiddleware

from server.main import app

application = ASGIMiddleware(app)
