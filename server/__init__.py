"""
나화 FastAPI 서버
  main.py      앱 조립 (로그인 쿠키 → 로그인 검사 → 주소들 → /static)
  wsgi.py      PythonAnywhere Web 탭(WSGI)에서 돌릴 때 쓰는 입구
  settings.py  환경 변수와 서버 시각
  session.py   로그인 쿠키
  guard.py     로그인 검사
  deps.py      주소 함수들이 같이 쓰는 것 (로그인한 사람 번호, 오류 모양)
  shapes.py    화면에 보내는 화장품 모양
  pages.py     화면 주소 (React index.html) · sw.js · assetlinks · /static
  routes/      자료 주소. 기능마다 한 파일
"""
