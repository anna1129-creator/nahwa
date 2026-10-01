from flask import Flask, request, redirect, send_from_directory
import storage
from cosmetic import from_dict
import report
import date_utils
import usage
import vision
import os
from flask import session
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from flask import url_for
from markupsafe import escape
import category


load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

oauth = OAuth(app)
google = oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope":"openid"},

)
@app.before_request
def require_login():
    open_address = ("/login", "/callback", "/static", "/sw.js")
    if request.path.startswith(open_address):
        return None
    if session.get("user_id")is None:
        return redirect("/login")
def page(title, body, menu=True):
    menu_html = """
    <a href="/">홈</a>
    <input type="checkbox" id="menu-toggle" hidden>
    <label for="menu-toggle" class="hamburger">☰</label>
    <nav class="menu">
            <a href="/list">내 화장대</a>
            <a href="/photo">사진으로 등록</a>
            <a href="/add">직접 입력</a>
            <a href="/logout">로그아웃</a>
            <a href="/account/delete">계정 삭제</a>
        </nav>
        """
    if not menu:
        menu_html = ""
    return f"""
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link rel= "manifest" href="/static/manifest.json">
    <link rel="apple-touch-icon" href="/static/icon-192.png">
    <link rel="stylesheet" href="/static/style.css">
    <script src="/static/app.js" defer></script>
    {menu_html}
    <h1>{title}</h1>
    {body}
"""
def oops(message, back="/list"):
    return page("oopsy! 잠시만요", f"<p>{message}</p><a href='{back}'>돌아가기</a>")

def category_html(selected=""):
    html = ""
    for big, smalls in category.CATEGORIES.items():
        html += f"<details><summary>{big}</summary>"
        for small in smalls:
            checked = "checked" if small == selected else ""
            html += f'<label><input type="radio" name = "category" value="{small}" {checked}> {small}</label>'
        html += "</details>"
    return html

FLOWER = {"bloom": "🌸", "tilt": "🌼", "wilt": "🥀", "fallen": "🍂"}
def form_html(item=None, action="/add", title="화장품 등록"):
    if item is None:
        item = {"brand": "", "name": "", "open_date": "", "pao_month": ""}
    return page(title, f"""
    <form method="post" action="{action}">
        <label>브랜드 <input name="brand" value="{escape(item.get('brand') or '')}" required></label><br>
        <label>제품명 <input name="name" value="{escape(item.get('name') or '')}" required></label><br>
        <label>개봉일 <input name="open_date" type="date" value="{escape(item.get('open_date') or '')}" required></label><br>
        <label>개봉 후 사용기간 <input name="pao_month" type="number" min="1" value="{escape(item.get('pao_month') or '')}"> 개월</label>
        <p>종류</p>
        {category_html(item.get('category') or '')}
        <button type="submit">저장</button>
    </form>
""")
@app.route("/login")
def login():
    if session.get("user_id") is not None:
        return redirect("/")
    body ="""<a href="/login/google">Google로 로그인</a>
            <p>공용 컴퓨터라면 사용 후 구글 계정에서도 로그아웃하세요</p>"""
    return page("로그인 하세요",body,menu=False)
@app.route("/login/google")
def login_google():
    return google.authorize_redirect(url_for("callback", _external=True),prompt="select_account")

@app.route("/callback")
def callback():
    token = google.authorize_access_token()
    sub = token["userinfo"]["sub"]
    session["user_id"]= storage.get_or_create_user(sub)
    return redirect("/")

@app.route("/")
def home():
    uid = session["user_id"]
    s = report.summary(uid)
    body = f"""
    <button id = "notify-btn">알림 받기</button>
    <p> 🌼 곧 지나요 {s['임박']}개 </p>
    <p> 🍂 지났어요 {s['지남']}개 </p>
    <a href = "/photo"> 등록</a>
    <a href = "/list"> 내 화장대</a>
"""
    return page("나화",body)

@app.route("/subscribe", methods=["POST"])
def subscribe():
    uid = session["user_id"]
    sub = request.get_json()
    if not sub or "endpoint" not in sub or "keys" not in sub or "p256dh" not in sub['keys'] or "auth" not in sub["keys"]:
        return {"ok": False}, 400
    storage.save_subscription(uid, sub["endpoint"], 
                                  sub["keys"]["p256dh"], 
                                  sub["keys"]["auth"])
    
    return {"ok": True}
    
@app.route("/list")
def cos_list():
    uid = session["user_id"]
    items = storage.load_all(uid)
    objs = []
    for c in items:
        objs.append(from_dict(c))
    objs = sorted(objs, key= lambda x:x.left)
    html = "<table>"
    html += "<tr><th></th><th>브랜드</th><th>제품명</th><th>개봉일</th><th>만료일</th><th>남은 일수</th><th></th><th></th></tr>"
    for cos in objs:
        if cos.is_expired:
            left_text = f"{abs(cos.left)}일 지남"
        else:
            left_text = f"{cos.left}일 남음"
        html+= f"<tr><td>{FLOWER[cos.flower]}</td><td>{escape(cos.brand)}</td><td>{escape(cos.name)}</td><td>{cos.dating}</td><td>{cos.use_by}</td><td>{left_text}</td><td><a href='/edit/{cos.id}'>수정</a></td><td><a href='/delete/{cos.id}'>삭제</a></td></tr>"
    html += "</table>"
    return page("내 화장대", html) 

@app.route("/add", methods=["GET", "POST"])
def add_form():
    uid = session["user_id"]
    if request.method == "POST":
        item = {}
        item["brand"]= request.form["brand"]
        item["name"] = request.form["name"]
        item["open_date"] = request.form["open_date"]
        item["category"] = request.form.get("category")
        try:
            date_utils.to_date(item['open_date'])
        except (ValueError, IndexError):
            return oops("개봉일을 다시 확인해주세요.", "/add")
        if request.form["pao_month"] == "":
            item["pao_month"] = category.guess_pao(item["category"])
            item["pao_guessed"] = 1
            if item["pao_month"] is None:
                return oops("종류를 고르거나 개봉 후 사용기간을 입력해주세요.", "/list")
        else:
            item["pao_guessed"] = 0
            try:
                item["pao_month"] = int(request.form["pao_month"])
            except ValueError:
                return oops("개봉 후 사용기간은 숫자로 입력해주세요.", "/add")
        if item["pao_month"] <=0:
            return oops("개봉 후 사용기간은 1 이상이어야 해요.", "/add")
        storage.add_item(item,uid)
        return redirect("/list")
    return form_html()

@app.route("/delete/<int:cid>", methods=["GET", "POST"])
def delete(cid):
    uid = session["user_id"]
    cos = storage.get_item(cid, uid)
    if cos is None:
        return oops("없는 화장품이에요.", '/list')
    if request.method == "POST":
        report.add_record(
            request.form["reason"],
            date_utils.days_open(cos["open_date"]),
            cos["pao_month"],
            cos["brand"],
            cos["name"],
            uid)
        storage.delete_item(cid, uid)
        return redirect("/list")
    return page(f"{escape(cos['name'])}을 버릴까요?", 
        f"""
    <form method="post">
      <button name="reason" value="used_up">다 썼어요</button>
      <button name="reason" value="expired">기한이 지나서</button>
      <button name="reason" value="not_suitable">안 맞아서</button>
      <button name="reason" value="mistake">잘못 등록했어요</button>
    </form>
    <a href="/list">취소</a>
    """)
@app.route("/photo", methods=["GET","POST"])
def photo_form():
    if request.method == "POST":
        data = request.files["photo"].read()
        if usage.over_budget():
            return oops("이번 달 예산을 다 썼어요", "/add")
        try:
            ai = vision.read_photo(data)
        except Exception:
            return oops("사진을 못 읽었어요. 직접 입력해주세요", "/add")
        return form_html(ai)
    return page("사진으로 등록","""
    <form method="post" enctype="multipart/form-data"
        onsubmit="this.querySelector('button').disabled =true;
                  this.querySelector('button').textContent = '인식 중...';">
      <input type="file" name="photo" accept="image/*">
      <button type="submit">인식하기</button>
    </form>
    <a href="/add">사진 없이 직접 입력할게요</a>
    <a href="/list">취소</a>
    """)
@app.route("/edit/<int:cid>", methods=["GET","POST"])
def edit(cid):
    uid = session["user_id"]
    cos = storage.get_item(cid,uid)
    if cos is None:
        return oops("없는 화장품이에요.", "/list")
    if request.method == "POST":
        cos["brand"] = request.form["brand"]
        cos["name"] = request.form["name"]
        cos["open_date"] = request.form["open_date"]
        cos["category"] = request.form.get("category")
        try: 
            date_utils.to_date(cos['open_date'])
        except (ValueError, IndexError):
            return oops("개봉일을 다시 확인해주세요.", "/list")
        if request.form["pao_month"] == "":
            cos["pao_month"] = category.guess_pao(cos["category"])
            cos["pao_guessed"] = 1
            if cos["pao_month"] is None:
                return oops("종류를 고르거나 개봉 후 사용기간을 입력해주세요.", "/list")
        else:
            cos["pao_guessed"] = 0
            try:
                cos["pao_month"] = int(request.form["pao_month"])
            except ValueError:
                return oops("개봉 후 사용기간은 숫자로 입력해주세요.", "/list")

        if cos["pao_month"] <=0:
            return oops("개봉 후 사용기간은 1 이상이어야 해요.", '/list')
        storage.update_item(cos, uid)
        return redirect("/list")
    return form_html(cos, f"/edit/{cid}", "화장품 수정")

@app.route("/sw.js")
def service_worker():
    return send_from_directory("static", "sw.js")
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/unsubscribe", methods=["POST"])
def unsubscribe():
    uid= session["user_id"]
    sub = request.get_json()
    if not sub or 'endpoint' not in sub:
        return {"ok":False}, 400
    storage.delete_subscription(uid,sub["endpoint"])
    return {"ok":True}

@app.route("/account/delete", methods=["GET", "POST"])
def delete_account():
    uid = session["user_id"]
    if request.method == "POST":
        storage.delete_user(uid)
        return logout()
    return page("나화 계정을 지울까요?", 
            """
        <p>계정을 삭제하면 아래 정보가 바로 지워지고 되돌릴 수 없어요</p>
        <ul>
         <li>내 화장대에 등록한 화장품</li>
         <li>버린 화장품 기록</li>
         <li>알림 설정</li>
        </ul>
        <p>구글 계정은 그대로 남아요. 따로 보관하는 정보는 없어요.</p>
        <form method="post">
          <button>계정 삭제</button>
        </form>
        <a href="/">취소</a>
        """)


if __name__ == "__main__":
    app.run(debug=True)