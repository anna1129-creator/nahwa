from flask import Flask, request, redirect, send_from_directory, abort, render_template
from db import storage
from cosmetics.cosmetic import from_dict
from cosmetics import report
from cosmetics import date_utils
from ai import usage
from ai import vision
import os
from flask import session
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from flask import url_for
from markupsafe import escape
from cosmetics import category
from content import fortune
from datetime import date, timedelta
from notify import push
from notify import message
import hmac
import time
from content import privacy
from cosmetics import demo
from game import garden
from content import story
from content import quiz
from db import stats

load_dotenv()
os.environ["TZ"] = "Asia/Seoul"
if hasattr(time, "tzset"):
    time.tzset()
class Nahwa(Flask):
    def get_send_file_max_age(self, filename):
        if request.args.get("v"):
            return 31536000
        return super().get_send_file_max_age(filename)

app = Nahwa(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
app.permanent_session_lifetime = timedelta(days=365)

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
    open_address = ("/login", "/callback", "/static", "/sw.js", "/cron", "/privacy", "/.well-known", "/demo")
    if request.path.startswith(open_address):
        return None
    if session.get("user_id")is None:
        return redirect("/login")
    if session.get("guest") and storage.get_sub(session["user_id"]) is None:
        session.clear()
        return redirect("/login")
    today = str(date.today())
    if not session.get("guest") and session.get("seen_day") != today:
        conn = storage.connect()
        stats.record_visit(conn, session["user_id"], today)
        conn.close()
        session["seen_day"] = today

def img(name, width):
    return f'<img src="/static/img/{name}.svg" width="{width}" alt="">'

def asset(name):
    stamp = int(os.path.getmtime(os.path.join(app.static_folder, name)))
    return f"/static/{name}?v={stamp}"

def tabs_html(center):
    if center == "plus":
        mid = '<a class="fab" href="/photo">+</a>'
    elif center == "camera":
        mid = f'<label class="fab home" for="cam">{img("ic_cam", 38)}</label>'
    else:
        mid = f'<a class="fab home" href="/">{img("ic_home", 38)}</a>'
    return f"""
    <nav class="tabs">
        <a href="/fortune">{img("ic_cookie", 34)}포춘쿠키</a>
        <a href="/list">{img("ic_mirror", 34)}화장대</a>
        {mid}
        <a href="/alarm">{img("ic_bell", 34)}알림</a>
        <label for="menu-toggle">{img("ic_more", 34)}더보기</label>
    </nav>
    """

def sun_html():
    uid = session.get("user_id")
    if uid is None:
        return ""
    seeds = garden.seeds(uid)
    rays = ""
    for i in range(8):
        rays += f'<line x1="20" y1="2.5" x2="20" y2="6.5" transform="rotate({i * 45} 20 20)"/>'
    return f"""
        <span class="seed-n" aria-label="씨앗 {seeds}개">{seeds}</span>
        <a class="sun" href="/garden" aria-label="나화몬 정원"><svg class="sun-rays" viewBox="0 0 40 40" width="40" height="40">{rays}</svg>{img("flower", 22)}</a>"""

def page(title, body, menu=True, tab="home", cls="", sun=False):
    menu_html = f"""
    <input type="checkbox" id="menu-toggle" hidden>
    <div class="top">
        <a class="logo" href="/"><span class="en">nahwa</span><span class="ko">나화</span></a>
        <div class="top-r">{sun_html() if sun else ""}
            <label for="menu-toggle" class="hamburger">{img("ic_more", 30)}</label>
        </div>
    </div>
    <nav class="menu">
        <a href="/list">내 화장대</a>
        <a href="/photo">사진으로 등록</a>
        <a href="/add">직접 입력</a>
        <a href="/story">나화 이야기</a>
        <a href="/garden">나화몬 정원</a>
        <a href="/privacy">개인정보처리방침</a>
        <a href="/logout">로그아웃</a>
        <a href="/account/delete">계정 삭제</a>
    </nav>
    <label for="menu-toggle" class="menu-close"></label>
    """
    tabs = tabs_html(tab)
    if tab == "":
        tabs = ""
    if not menu:
        menu_html = ""
        tabs = ""
    h1 = f"<h1>{title}</h1>"
    if title == "":
        h1 = ""
    banner = ""
    if session.get("guest"):
        banner = '<div class="guest-bar">둘러보기 중이에요, 7일 뒤에 사라져요</div>'
    return f"""<!doctype html>
<html lang="ko">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>나화</title>
    <meta name="vapid-key" content="{os.getenv('VAPID_PUBLIC_KEY', '')}">
    <meta name="theme-color" content="#FFEDA8">
    <style>html, body {{ background: #FFF7DC; }}</style>
    <link rel="manifest" href="/static/manifest.json">
    <link rel="apple-touch-icon" href="/static/icon-192.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Hi+Melody&family=Dongle:wght@400;700&family=Nothing+You+Could+Do&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{asset('style.css')}">
    <script src="{asset('sound.js')}" defer></script>
    <script src="{asset('app.js')}" defer></script>
</head>
<body class="{cls}">
    {menu_html}
    {banner}
    {h1}
    {body}
    {tabs}
</body>
</html>
"""

def oops(message, back="/list"):
    return page("oopsy! 잠시만요", f"<p>{message}</p><a href='{back}'>돌아가기</a>")

def category_html(selected=""):
    bigs = ""
    chips = ""
    for i, (big, smalls) in enumerate(category.CATEGORIES.items()):
        checked = "checked" if selected in smalls else ""
        bigs += f'<input type="radio" name="big" id="big-{i}" hidden {checked}>'
        bigs += f'<label class="bt" for="big-{i}">{img(category.FRIEND.get(big, "nahwamon"), 46)}{big}</label>'
        chips += f'<div class="chips c{i}">'
        for j, small in enumerate(smalls):
            checked = "checked" if small == selected else ""
            chips += f'<input type="radio" name="category" id="cat-{i}-{j}" value="{small}" hidden {checked}>'
            chips += f'<label class="chip" for="cat-{i}-{j}">{small}</label>'
        chips += "</div>"
    return f'<div class="cats">{bigs}{chips}</div>'

def form_html(item=None, action="/add", title="화장품 등록", from_photo=False):
    if item is None:
        item = {"brand": "", "name": "", "open_date": "", "pao_month": ""}

    pao = item.get("pao_month") or ""
    if item.get("pao_guessed") or pao == "":
        pick = "guess"
        pao = ""
    elif str(pao) in ("6", "12"):
        pick = str(pao)
    else:
        pick = "direct"
    jars = ""
    for value, icon, text in [("6", "pao_6", "6개월"), ("12", "pao_12", "12개월"),
                              ("direct", "pao_direct", "직접 입력"), ("guess", "pao_guess", "모르겠어요")]:
        checked = "checked" if value == pick else ""
        jars += f'<input type="radio" name="pao_pick" id="pp-{value}" value="{value}" hidden {checked}>'
        jars += f'<label class="jb" for="pp-{value}">{img(icon, 42)}{text}</label>'

    note = ""
    if from_photo:
        note = f"""
        <div class="note"><div class="tape"></div><div class="row">
            {img("nahwamon_hi", 84)}
            <div class="grow">사진에서 읽어 왔어요.<br><b>점선 칸</b>과 틀린 곳만 고쳐 주세요!</div>
        </div></div>"""

    def box(key):
        if from_photo and not item.get(key):
            return 'class="in miss" placeholder="못 읽었어요. 직접 적어 주세요"'
        return 'class="in"'

    return page(title, f"""
    {note}
    <form method="post" action="{action}">
        <span class="lb">어떤 종류예요?</span>
        {category_html(item.get('category') or '')}
        <label class="lb" for="f-brand">브랜드</label>
        <input id="f-brand" name="brand" value="{escape(item.get('brand') or '')}" {box('brand')} required>
        <label class="lb" for="f-name">제품명</label>
        <input id="f-name" name="name" value="{escape(item.get('name') or '')}" {box('name')} required>
        <label class="lb" for="f-date">개봉일</label>
        <input id="f-date" name="open_date" type="date" value="{escape(item.get('open_date') or '')}" {box('open_date')} required>
        <span class="lb">상자에 어떤 그림이 있어요?</span>
        <div class="jars">
            {jars}
            <div class="direct"><input class="in" name="pao_month" type="number" min="1" value="{pao}"> 개월</div>
        </div>
        <button type="submit" class="save">저장</button>
    </form>
""")

@app.route("/login")
def login():
    if session.get("user_id") is not None:
        return redirect("/")
    body = """
<div class="splash">
    <span class="logo big"><span class="en">nahwa</span><span class="ko">나화</span></span>
    <div class="mean"><b>나</b>만의 <b>화</b>장대</div>
    <a class="btn main" href="/login/google">Google로 로그인</a>
    <p class="small">공용 컴퓨터라면 사용 후<br>구글 계정에서도 로그아웃하세요</p>
    <p class="small"><a href="/privacy">개인정보처리방침</a></p>
</div>"""
    return page("", body, menu=False)

@app.route("/login/google")
def login_google():
    return google.authorize_redirect(url_for("callback", _external=True),prompt="select_account")

@app.route("/callback")
def callback():
    token = google.authorize_access_token()
    sub = token["userinfo"]["sub"]
    first_time = storage.find_user(sub) is None
    session["user_id"]= storage.get_or_create_user(sub)
    session.permanent = True
    if first_time:
        return redirect("/welcome")
    return redirect("/")

@app.route("/demo")
def demo_start():
    if session.get("user_id") is not None:
        return redirect("/")
    storage.delete_old_guests()
    session["user_id"] = storage.create_guest()
    session["guest"] = True
    session.permanent = True
    return redirect("/welcome")

@app.route("/demo/sample", methods=["POST"])
def demo_sample():
    if not session.get("guest"):
        return redirect("/list")
    uid = session["user_id"]
    for item in demo.sample_items(date.today()):
        storage.add_item(item,uid)
    return redirect("/list")

@app.route("/")
def home():
    uid = session["user_id"]
    s = report.summary(uid)
    today = date.today()
    weekday = "월화수목금토일"[today.weekday()]
    hurry = None
    items = storage.load_all(uid)
    for c in items:
        cos = from_dict(c)
        if cos.left >= 0 and (hurry is None or cos.left < hurry.left):
            hurry = cos
            hurry.category = c.get("category")
    tag = ""
    if hurry is not None:
        left_text = f"{hurry.left}일"
        if hurry.left == 0:
            left_text = "오늘"
        tag = f"""
        <a class="tag" href="/list"><div class="row">
            {img(category.friend(hurry.category), 48)}
            <div class="grow"><div class="brand">가장 급해요</div><div class="name">{escape(hurry.name)}</div></div>
            <div class="stamp">{left_text}</div>
        </div></a>"""

    say = f"곧 지나는 화장품이<br><b>{s['임박']}개</b> 있어요!"
    if s['임박'] == 0:
        say = "서둘러 쓸 화장품이<br>없어요. 좋아요!"
    soon = f'<div class="num">{s["임박"]}</div>곧 지나요'
    if s['임박'] == 0:
        soon = f'{img("flower", 30)}<span class="zero">기한 내에<br>사용 중이에요</span>'
    if not items:
        soon = f'{img("flower", 30)}<span class="zero">화장품을<br>등록해보세요!</span>'
    gone = f'<div class="num">{s["지남"]}</div>지났어요'
    if s['지남'] == 0:
        gone = f'{img("flower", 30)}<span class="zero">버릴 화장품이<br>없어요</span>'
    body = f"""
    <div class="date">{today.month}월 {today.day}일 {weekday}요일</div>
    <h1 class="hl">오늘의 화장대</h1>
    <div class="note"><div class="tape"></div><span class="tap" id="mon-tap">눌러 보세요</span><div class="row">
        <button type="button" class="mon" id="mon-btn" aria-label="나화몬 이야기">{img("nahwamon_hi", 104)}</button>
        <div class="grow" id="mon-say">{say}</div>
    </div></div>
    <div class="btns">
        <a class="btn wide" href="/photo">{img("ic_cam", 26)}화장품 등록</a>
        <a class="btn k1" href="/list">내 화장대</a>
        <a class="btn k2" href="/alarm">{img("ic_bell", 22)}알림</a>
        <a class="btn k3" href="/room">나화몬 방</a>
    </div>
    {tag}
    <div class="stk">
        <div class="rnd">{soon}</div>
        <div class="rnd w">{gone}</div>
    </div>
"""
    return page("", body, tab="plus", cls="home", sun=True)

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
    
def garden_html(stages):
    arc = """<svg width="110" height="66" viewBox="0 0 110 66">
        <path id="arc" d="M15 46A46 46 0 0 1 95 46" fill="none"/>
        <text font-family="Dongle" font-weight="700" font-size="27" fill="#8B5E34" letter-spacing="0.5" text-anchor="middle">
        <textPath href="#arc" startOffset="50%">돌아가기</textPath></text></svg>"""
    home_btn = f'<a class="hb" href="/">{arc}{img("nahwamon", 80)}</a>'
    height = 164
    if len(stages) <= 5:
        front = ""
        for stage in stages:
            front += img("fl_pink_" + stage, 60)
        rows = f'<div class="gf" style="bottom:30px;padding:0 12px 0 22px">{front}{home_btn}</div>'
    else:
        per = 6
        front = ""
        for stage in stages[:per]:
            front += img("fl_pink_" + stage, 46)
        rows = f'<div class="gf" style="bottom:28px;padding:0 6px 0 12px">{front}{home_btn}</div>'
        back = stages[per:per + 24]
        line = 0
        for start in range(0, len(back), 8):
            small = ""
            for stage in back[start:start + 8]:
                small += img("fl_pink_" + stage, 32)
            rows = f'<div class="gf" style="bottom:{66 + 16 * line}px;padding:0 120px 0 {14 + 10 * (line % 2)}px">{small}</div>' + rows
            line += 1
        height = 174 + 16 * line
    return f"""
    <div class="garden" style="height:{height}px">
        <div class="gt">내 꽃밭 <small>{len(stages)}송이</small></div>
        <div class="hill" style="left:-40px;width:300px;height:110px"></div>
        <div class="hill" style="right:-60px;width:320px;height:124px"></div>
        {rows}
    </div>"""

@app.route("/list")
def cos_list():
    uid = session["user_id"]
    objs = []
    for c in storage.load_all(uid):
        cos = from_dict(c)
        cos.category = c.get("category")
        cos.pao_guessed = c.get("pao_guessed")
        objs.append(cos)
    objs = sorted(objs, key= lambda x:x.left)
    html = ""
    for cos in objs:
        if cos.left < 0:
            left_text = f"{abs(cos.left)}일 지남"
        elif cos.left == 0:
            left_text = "오늘까지"
        else:
            left_text = f"{cos.left}일"
        hot = "hot" if cos.left <= cos.WILT_DAYS else ""
        kind = f" · {escape(cos.category)}" if cos.category else ""
        guess = '<span class="gs">예상</span>' if cos.pao_guessed else ""
        html += f"""
        <div class="card"><div class="row">
            {img(category.friend(cos.category), 54)}
            <div class="grow">
                <div class="brand">{escape(cos.brand)}{kind}</div>
                <div class="name">{escape(cos.name)}</div>
                <div class="under">{img("pao", 26)}{cos.pao_month}개월 {guess}</div>
                <div class="under"><a href="/edit/{cos.id}">수정</a><a href="/delete/{cos.id}">삭제</a></div>
            </div>
            <div class="rt">{img("fl_pink_" + cos.flower, 52)}<span class="pill {hot}">{left_text}</span></div>
        </div></div>"""
    if not objs:
        html = f"""
        <div class="st">아직 꽃이 없어요</div>
        <div class="gp">
            <div class="hill" style="left:-50px;width:300px;height:120px"></div>
            <div class="hill" style="right:-70px;width:330px;height:136px"></div>
            <div class="hole">여기에<br>첫 꽃이 피어요</div>
            <div class="gp-mon">{img("nahwamon_hi", 96)}</div>
        </div>
        <div class="lead">화장품을 <b>뜯은 날</b>을 적으면 꽃이 피고,<br>사용기간이 끝나 가면 꽃이 시들어요.<br>시들기 전에 알려 드릴게요.</div>
        <a class="save" href="/photo">첫 꽃 심기 (화장품 등록)</a>"""
        if session.get("guest"):
            html += """
        <form method="post" action ="/demo/sample">
            <button type="submit" class="save sub">예시 화장품 넣어 보기</button>
        </form>"""
        return page("내 화장대", html)
    stages = []
    for cos in objs:
        stages.append(cos.flower)
    return page("내 화장대", html + garden_html(stages), tab="", cls="list")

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
            cos["category"],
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
        if session.get("guest"):
            if session.get("photo_count", 0) >= 3:
                return oops("둘러보기에서는 사진 인식을 3번까지 써 볼 수 있어요. 직접 입력해보세요.", "/add")
            session["photo_count"] = session.get("photo_count",0) +1
        try:
            ai = vision.read_photo(data)
        except vision.Busy:
            return oops("지금 사진 읽기가 붐벼요. 잠시 뒤 다시 찍거나 직접 입력해 주세요.", "/add")
        except Exception:
            app.logger.exception("photo")
            return oops("사진을 못 읽었어요. 직접 입력해주세요", "/add")
        return form_html(ai, title="맞게 읽었나요?", from_photo=True)
    send = "document.body.classList.add('reading'); this.form.submit();"
    return page("사진으로 등록", f"""
    <label class="vf" for="cam">
        <s class="c1"></s><s class="c2"></s><s class="c3"></s><s class="c4"></s>
        {img("nahwamon", 108)}
        <span class="ask">상자가 네모 안에<br>들어오게 찍어 주세요</span>
        <span class="wait">읽고 있어요...<br>잠시만 기다려 주세요</span>
    </label>
    <div class="tips">
        <div class="tip">{img("pao_12", 44)}이 그림이<br>보이게</div>
        <div class="tip">{img("f_drop", 44)}글자가<br>또렷하게</div>
        <div class="tip">{img("f_puff", 44)}밝은<br>곳에서</div>
    </div>
    <div class="lk"><label for="album">앨범에서 고르기</label> · <a href="/add">직접 입력</a></div>
    <p class="small ctr">상자만 찍어 주세요. 얼굴이나 주소가 나오지 않게요.</p>
    <form method="post" enctype="multipart/form-data">
        <input type="file" name="photo" id="cam" accept="image/*" capture="environment" hidden onchange="{send}">
    </form>
    <form method="post" enctype="multipart/form-data">
        <input type="file" name="photo" id="album" accept="image/*" hidden onchange="{send}">
    </form>
    """, tab="camera")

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

@app.route("/alarm")
def alarm_page():
    uid = session["user_id"]
    today = date.today()
    coming = []
    for c in storage.load_all(uid):
        cos = from_dict(c)
        nxt = message.next_alarm(cos.left)
        if nxt is not None:
            coming.append((nxt[0], cos.name, nxt[1]))
    coming.sort(key=lambda x: x[0])
    rows = ""
    for days, name, text in coming[:5]:
        day = today + timedelta(days=days)
        when = f"{day.month}월 {day.day}일"
        if days == 0:
            when = "오늘"
        rows += f"""
        <div class="card"><div class="row">
            <span class="pill">{when}</span>
            <div class="grow"><div class="name">{escape(name)}</div><div class="brand">{text}</div></div>
        </div></div>"""
    if rows == "":
        rows = '<p class="small">아직 올 알림이 없어요. 화장품을 등록하면 여기에 보여요.</p>'
    body = f"""
    <p class="small" id="alarm-wait">알림 상태를 확인하고 있어요...</p>
    <div id="alarm-off" hidden>
        <div class="ctr">{img("nahwamon", 110)}</div>
        <div class="lead"><b>알림이 꺼져 있어요</b></div>
        <div class="step"><i>1</i>끝나기 2주 전, 1주 전, 마지막 날에 알려 드려요</div>
        <div class="step"><i>2</i>하루에 한 번, 저녁 8시쯤에만 보내요</div>
        <button type="button" class="save" id="notify-btn">알림 켜기</button>
        <p class="small" id="alarm-msg"></p>
    </div>
    <div id="alarm-on" hidden>
        <div class="card"><div class="row">
            {img("ic_bell", 40)}
            <div class="grow"><div class="name">알림이 켜져 있어요</div><div class="brand">매일 저녁 8시쯤 · 하루에 한 번만</div></div>
            <button type="button" class="ab" id="alarm-off-btn">끄기</button>
        </div></div>
        <h2 class="sec">앞으로 올 알림</h2>
        {rows}
        <p class="small">끝나기 2주 전, 1주 전, 마지막 날에 알려 드려요.</p>
    </div>
    """
    return page("알림", body)

@app.route("/cron/send")
def cron_send():
    key = os.getenv("CRON_KEY", "")
    given = request.headers.get("X-Cron-Key", "")
    if key == "" or not hmac.compare_digest(key.encode(), given.encode()):
        return {"ok": False}, 404
    return {"ok": True, "sent": push.send_all()}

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

@app.route("/fortune")
def fortune_page():
    uid = session["user_id"]
    extra = garden.extra_today(uid)
    say = fortune.pick(uid, date.today(), extra)
    day = str(date.today())
    hint = "병을 눌러 쿠키를 하나 꺼내 보세요"
    if extra > 0:
        day = f"{day}-{extra}"
        hint = "쿠폰으로 하나 더! 병을 눌러 보세요"
    left = garden.coupon_count(uid)
    if left > 0:
        more = f"""<form method="post" action="/fortune/more">
            <button class="fc-btn">뽑기 쿠폰으로 하나 더 열기 ({left}장)</button></form>"""
    else:
        more = '<p class="small">나화몬 정원에서 100점을 모으면 뽑기 쿠폰으로 바꿀 수 있어요. <a href="/garden">정원 가기</a></p>'
    body = f"""
    <div class="fc-hint" id="fc-hint">{hint}</div>
    <div class="fc-stage" id="fc-stage" data-day="{day}">
        <div class="fc-jar">
            <img class="fc-top" src="/static/img/fc_cookie.svg" alt="">
            <img class="fc-glass" src="/static/img/fc_jar.svg" alt="">
            <img class="fc-lid" src="/static/img/fc_lid.svg" alt="">
        </div>
        <div class="fc-cookie">
            <div class="fc-half l"><img src="/static/img/fc_cookie.svg" alt=""></div>
            <div class="fc-half r"><img src="/static/img/fc_cookie.svg" alt=""></div>
        </div>
        <div class="fc-tail"></div>
        <span class="fc-crumb c1"></span><span class="fc-crumb c2"></span><span class="fc-crumb c3"></span>
        <div class="fc-slip"><p>{escape(say)}</p></div>
        <div class="fc-bye">{img("nahwamon_hi", 64)}<span>하루에 하나씩,<br>내일 또 만나요!</span></div>
        <div class="fc-more">{more}</div>
    </div>
    """
    return page("오늘의 포춘쿠키",body)

@app.route("/fortune/more", methods=["POST"])
def fortune_more():
    garden.use_coupon(session["user_id"])
    return redirect("/fortune")

@app.route("/welcome")
def welcome():
    body = f"""
    <div class="top">
        <span class="logo"><span class="en">nahwa</span><span class="ko">나화</span></span>
        <a class="skip" href="/">건너뛰기</a>
    </div>
    <div class="toon">
        <section class="cut" id="cut1">
            <span class="no">1 / 5</span><a class="nx" href="#cut2">넘기기 ›</a>
            <div class="cap">가입을 축하해요!</div>
            <div class="pic">{img("nahwamon_hi", 150)}</div>
            <div class="sb">시작하기 전에<br><b>퀴즈 하나</b>만 풀어 봐요!</div>
        </section>
        <section class="cut" id="cut2">
            <span class="no">2 / 5</span><a class="nx" href="#cut3">넘기기 ›</a>
            <div class="cap">날짜가 두 개 있어요</div>
            <div class="pic">
                {story.product("pao_12")}
                <div class="tags">
                    <div class="tagl">① <b>상자 날짜</b><br>뜯기 전까지</div>
                    <div class="tagl">② <b>통 그림</b><br>뜯은 뒤 12개월</div>
                </div>
            </div>
            <div class="big">상자 아래를 보면 두 가지가<br><b>같이</b> 적혀 있어요.</div>
        </section>
        <section class="cut" id="cut3">
            <span class="no">3 / 5</span><a class="nx" href="#cut4">넘기기 ›</a>
            <div class="cap">더 써도 될까요?</div>
            <div class="pic">{story.product("pao_6", "big")}</div>
            <div class="big">상자 날짜는 <b>2년 남은</b> 크림.<br><b>8개월 전</b>에 뜯었어요.</div>
            <div><a class="pick" href="#cut4">써도 돼요</a><a class="pick" href="#cut4">이제 그만</a></div>
        </section>
        <section class="cut" id="cut4">
            <span class="no">4 / 5</span><a class="nx" href="#cut5">넘기기 ›</a>
            <div class="cap">정답은 "이제 그만"</div>
            <div class="pic">{img("pao_6", 130)}<div class="eq">뜯고<br>6개월</div></div>
            <div class="big">뜯은 뒤에는 상자 날짜가 아니라<br><b>이 그림</b>이 기한이에요.<br>벌써 두 달이 지났어요.</div>
            <div><span class="pick">써도 돼요</span><span class="pick on">이제 그만</span></div>
        </section>
        <section class="cut" id="cut5">
            <span class="no">5 / 5</span>
            <div class="cap">그래서 나화가 있어요</div>
            <div class="pic">{img("ic_bell", 64)}{img("nahwamon_hi", 120)}</div>
            <div class="sb"><b>뜯은 날</b>을 기억했다가<br>지나기 전에 알려 줄게요.</div>
            <a class="go" href="/photo">첫 화장품 등록하기</a>
            <a class="later" href="/">나중에 할게요</a>
        </section>
    </div>
    """
    return page("", body, menu=False, cls="welcome")

def garden_slot():
    """폼으로 받은 칸 번호. 숫자가 아니거나 없으면 -1 (없는 칸)"""
    try:
        return int(request.form.get("slot", ""))
    except ValueError:
        return -1

@app.route("/garden")
def garden_page():
    uid = session["user_id"]
    g = garden.load(uid)
    spots = ""
    for slot, plot in enumerate(g["plots"]):
        if plot is None:
            pic = '<div class="g-none"></div>'
            if g["seeds"] > 0:
                pill = f'<a class="g-pill add" href="/garden?plant={slot}">+ 씨앗 심기</a>'
            else:
                pill = '<span class="g-pill off">씨앗이 없어요</span>'
        else:
            name, waits, points = garden.KINDS[plot["kind"]]
            hidden = f'<input type="hidden" name="slot" value="{slot}">'
            step = plot["stage"]
            if step in ("seed", "water"):
                pic = img("g_seed", 58)
            elif step in ("sprout", "water2"):
                pic = img("g_sprout", 58)
            elif step == "bud":
                pic = img("g_bud", 58)
            else:
                pic = img("g_" + plot["kind"], 58)
            if step in ("water", "water2"):
                pill = f'<form method="post" action="/garden/water">{hidden}<button class="g-pill water">물 주기</button></form>'
            elif step == "bloom":
                pill = f'<form method="post" action="/garden/pick">{hidden}<button class="g-pill go">뽑기 +{points}</button></form>'
            else:
                tail = "뒤 활짝" if step == "bud" else "후 물주기"
                pill = f'<span class="g-pill wait"><span class="g-time" data-left="{plot["left"]}">{garden.clock(plot["left"])}</span><small>{tail}</small></span>'
        spots += f'<div class="g-spot s{slot}">{pic}<div class="g-hole"></div>{pill}</div>'

    sheet = ""
    want = request.args.get("plant", "")
    if want.isdigit() and int(want) < garden.SLOTS and g["plots"][int(want)] is None and g["seeds"] > 0:
        seeds = ""
        for kind, (name, waits, points) in garden.KINDS.items():
            times = " → ".join(garden.wait_text(m) for m in waits)
            seeds += f"""
            <form method="post" action="/garden/plant">
                <input type="hidden" name="slot" value="{want}"><input type="hidden" name="kind" value="{kind}">
                <button class="g-sd">{img("g_" + kind, 40)}<b>{name}</b><span>{times}</span><em>{points}점</em></button>
            </form>"""
        sheet = f"""
        <div class="g-dim"></div>
        <div class="g-sheet">
            <div class="g-h3">어떤 씨앗을 심을까요?</div>
            <div class="g-seeds">{seeds}</div>
            <p class="small">단계마다 기다리는 시간이에요. 오래 걸리는 꽃일수록 점수가 높아요. <a href="/garden">닫기</a></p>
        </div>"""

    gift = ""
    if g["gift"]:
        gift = f'<div class="g-gift">씨앗 {g["gift"]}개를 받았어요!</div>'
    win = ""
    reward = session.pop("reward_new", "")
    if reward == "coupon":
        win = f"""
    <div class="g-win">{img("g_coupon", 92)}
        <div><b>뽑기 쿠폰 1장이 생겼어요!</b><br><a href="/fortune">포춘쿠키 하나 더 열러 가기</a></div>
    </div>"""
    elif reward == "ticket":
        win = f"""
    <div class="g-win">{img("g_ticket", 92)}
        <div><b>테스트 티켓 1장이 생겼어요!</b><br><a href="/quiz">심리테스트 하러 가기</a></div>
    </div>"""
    need = garden.COUPON_EVERY
    fill = min(100, g["score"] * 100 // need)
    if g["can_make"]:
        status = f"<b>{need}점</b>을 모았어요! 무엇으로 바꿀까요?"
        change = f"""
        <div class="g-swap">
            <form method="post" action="/garden/coupon"><button class="g-cp-btn">{img("g_coupon", 50)}뽑기 쿠폰</button></form>
            <form method="post" action="/garden/ticket"><button class="g-cp-btn">{img("g_ticket", 50)}테스트 티켓</button></form>
        </div>"""
    else:
        status = f'바꾸기까지 <b>{g["score"]} / {need}점</b>'
        change = f'<span class="g-cp-wait">{need - g["score"]}점 더 모으면 뽑기 쿠폰이나 테스트 티켓으로 바꿀 수 있어요</span>'
    ready = " ready" if g["can_make"] else ""
    coupon_box = f"""
    <div class="g-cp{ready}">
        <div class="g-cp-top"><span>{status}</span></div>
        <div class="g-bar"><i style="width:{fill}%"></i></div>
        {change}
        <div class="g-have">가진 것: <a href="/fortune">뽑기 쿠폰 <b>{g["coupons"]}</b>장 ›</a><a href="/quiz">테스트 티켓 <b>{quiz.ticket_count(uid)}</b>장 ›</a></div>
    </div>"""
    bucket = "g_bucket" if g["picked"] > 0 else "g_bucket_empty"
    found, older = garden.picks(uid)
    wheel = ""
    for kind, when in found:
        wheel += f'<div class="bq-item" data-cap="{garden.KINDS[kind][0]} · {when.month}월 {when.day}일">{img("g_" + kind, 56)}</div>'
    if older > 0:
        wheel += f'<div class="bq-item" data-cap="기록하기 전에 딴 꽃 {older}송이">{img("g_bucket", 56)}</div>'
    inside = '<p class="bq-none">아직 딴 꽃이 없어요.<br>꽃이 활짝 피면 뽑아서 여기에 모아요.</p>'
    if wheel != "":
        inside = f"""
            <div class="bq-wheel" id="bq-wheel">{wheel}</div>
            <div class="bq-cap" id="bq-cap"></div>"""
    bouquet = f"""
    <div id="bq" hidden>
        <div class="g-dim" data-close></div>
        <div class="g-sheet">
            <div class="bq-count">{g["picked"]}송이</div>
            {inside}
            <p class="small ctr"><a href="#" data-close>닫기</a></p>
        </div>
    </div>"""
    body = f"""
    <div class="g-chips">
        <span class="g-chip">씨앗 <b>{g["seeds"]}</b></span>
        <span class="g-chip">점수 <b>{g["score"]}</b></span>
        <span class="g-chip">꽃다발 <b>{g["picked"]}</b>송이</span>
    </div>
    <div class="g-scene">
        <h1 class="g-title">나화몬 정원</h1>
        {gift}
        <div class="g-hill"></div>
        {spots}
        <div class="g-mon">{img("nahwamon_hi", 86)}{img("g_can", 54)}</div>
        <button type="button" class="g-bucket" id="bq-open">{img(bucket, 78)}꽃다발 통</button>
    </div>
    {win}{coupon_box}
    <p class="small">씨앗 → 새싹 → 꽃봉오리 → 꽃, 세 단계로 자라요. 단계가 끝나면 물을 주고, 꽃이 피면 뽑아서 꽃다발 통에 넣어요.<br>
    씨앗은 하루에 한 번 정원에 오면 {garden.DAILY_SEEDS}개를 받아요.<br>
    점수 {garden.COUPON_EVERY}점을 모으면 뽑기 쿠폰(포춘쿠키 하나 더)이나 테스트 티켓(심리테스트 한 번) 한 장으로 바꿀 수 있어요.</p>
    {sheet}{bouquet}
    """
    return page("", back_head("") + body, cls="bgm")

@app.route("/garden/plant", methods=["POST"])
def garden_plant():
    garden.plant(session["user_id"], garden_slot(), request.form.get("kind", ""))
    return redirect("/garden")

@app.route("/garden/water", methods=["POST"])
def garden_water():
    garden.water(session["user_id"], garden_slot())
    return redirect("/garden")

@app.route("/garden/pick", methods=["POST"])
def garden_pick():
    garden.pick(session["user_id"], garden_slot())
    return redirect("/garden")

@app.route("/garden/coupon", methods=["POST"])
def garden_coupon():
    if garden.make_coupon(session["user_id"]):
        session["reward_new"] = "coupon"
    return redirect("/garden")

@app.route("/garden/ticket", methods=["POST"])
def garden_ticket():
    if garden.make_ticket(session["user_id"]):
        session["reward_new"] = "ticket"
    return redirect("/garden")

def back_head(title, href="/room", label="나화몬 방"):
    """나화몬 방 안쪽 화면의 머리글. 제목 위에 돌아가는 링크를 둔다 (이때 page 의 title 은 비워서 넘긴다)"""
    h1 = f"<h1>{title}</h1>"
    if title == "":
        h1 = ""
    return f'<a class="back" href="{href}">‹ {label}</a>{h1}'

@app.route("/room")
def room():
    score = garden.score(session["user_id"])
    grow = "꽃 키우기"
    if score > 0:
        grow += f" · {score}점"
    body = f"""
    <div class="rm-scene">
        <button type="button" class="rm-sound" id="sound-btn">♪ 소리 켜기</button>
        <div class="rm-frame">{img("g_daisy", 38)}</div>
        <div class="rm-rug"></div>
        <div class="rm-who a"><span class="rm-say">나와몬~ <i>♥</i></span>{img("nahwamon_hi", 126)}<span class="rm-name">나화몬</span></div>
        <div class="rm-who b"><span class="rm-say">…</span>{img("nawamon", 122)}<span class="rm-name">나와몬</span></div>
    </div>
    <a class="rm-card" href="/story"><span class="rm-ic">{img("nawamon", 44)}</span><span class="grow">나화 이야기<small>만화</small></span><span class="rm-go">›</span></a>
    <a class="rm-card" href="/quiz"><span class="rm-ic">{img("q_rabbit", 46)}</span><span class="grow">심리테스트<small>재미로 보는 테스트 {len(quiz.TESTS)}개</small></span><span class="rm-go">›</span></a>
    <a class="rm-card" href="/garden"><span class="rm-ic">{img("g_tulip", 34)}</span><span class="grow">나화몬 정원<small>{grow}</small></span><span class="rm-go">›</span></a>
    <a class="rm-card" href="/fortune"><span class="rm-ic">{img("ic_cookie", 42)}</span><span class="grow">오늘의 포춘쿠키<small>하루에 하나</small></span><span class="rm-go">›</span></a>
    """
    return page("나화몬 방", body, cls="bgm")

@app.route("/story")
def story_list():
    rows = ""
    for number, (href, title, cover) in enumerate(story.episodes(), 1):
        rows += f"""
    <a class="t-ep" href="{href}">
        <div class="t-cv">{cover}</div>
        <div class="t-ept"><span class="t-epn">{number}화</span>{title}</div>
    </a>"""
    return page("", back_head("나화 이야기") + rows, cls="bgm")

@app.route("/story/<key>")
def story_view(key):
    if key not in story.STORIES:
        return redirect("/story")
    title, cuts = story.STORIES[key]
    total = len(cuts)
    sections = ""
    for n, (says, picture) in enumerate(cuts, 1):
        head = ""
        tail = ""
        if n == 1:
            head = f'<div class="cap">{title}</div>'
            tail = '<div class="later">화면을 누르면 다음 컷으로 넘어가요</div>'
        nx = f'<a class="nx" href="#cut{n + 1}">넘기기 ›</a>'
        if n == total:
            nx = ""
            following = story.next_key(key)
            if following is None:
                tail = '<a class="go" href="/story">다른 만화 보기</a>'
            else:
                tail = f'<a class="go" href="/story/{following}">다음 이야기</a><a class="later" href="/story">목록으로</a>'
        sections += f"""
        <section class="cut" id="cut{n}">
            <span class="no">{n} / {total}</span>{nx}
            {head}
            <div class="t-nar"><span>{says}</span></div>
            <div class="pic">{picture}</div>
            {tail}
        </section>"""
    body = f"""
    <div class="top">
        <a class="logo" href="/"><span class="en">nahwa</span><span class="ko">나화</span></a>
        <a class="skip" href="/story">목록</a>
    </div>
    <div class="toon">{sections}
    </div>
    """
    return page("", body, menu=False, cls="welcome story bgm")

@app.route("/quiz")
def quiz_list():
    uid = session["user_id"]
    first = quiz.enter(uid)
    tickets = quiz.ticket_count(uid)
    hello = ""
    if first:
        hello = '<div class="g-gift">처음 오셨네요! 테스트 티켓 1장을 드렸어요</div>'
    cards = ""
    for key, (title, tag, questions, results, cover) in quiz.TESTS.items():
        pics = "".join(img(name, 78) for name in cover)
        if tickets > 0:
            start = f'<a class="qz-start" href="/quiz/{key}">시작하기 <small>티켓 1장</small></a>'
        else:
            start = '<span class="qz-start off">티켓이 없어요</span>'
        again = ""
        last = quiz.last_result(uid, key)
        if last is not None:
            again = f'<a class="qz-last" href="/quiz/{key}/result">지난 결과: {results[last][0]} ›</a>'
        cards += f"""
    <div class="qz-test">
        <div class="qz-cover">{pics}</div>
        <span class="qz-tag">{tag}</span>
        <div class="qz-title">{title}</div>
        <div class="small">질문 {len(questions)}개 · 둘 중 하나를 골라요</div>
        {start}{again}
    </div>"""
    body = f"""
    {hello}
    <div class="qz-have">{img("g_ticket", 62)}
        <div class="grow">테스트 티켓 <b>{tickets}</b>장
            <small>테스트 한 번에 한 장을 써요. 정원에서 {garden.COUPON_EVERY}점을 모으면 한 장으로 바꿀 수 있어요. <a href="/garden">정원 가기 ›</a></small></div>
    </div>
    {cards}
    <p class="small">재미로 보는 테스트예요. 고른 답은 저장하지 않아요.</p>
    """
    return page("", back_head("심리테스트") + body, cls="bgm")

@app.route("/quiz/<key>", methods=["GET", "POST"])
def quiz_play(key):
    uid = session["user_id"]
    if key not in quiz.TESTS:
        return redirect("/quiz")
    if request.method == "POST":
        if quiz.finish(uid, key, request.form.get("answers", "")) is None:
            return redirect("/quiz")
        return redirect(f"/quiz/{key}/result?new=1")
    if quiz.ticket_count(uid) < 1:
        return redirect("/quiz")
    title, tag, questions, results, cover = quiz.TESTS[key]
    total = len(questions)
    sections = ""
    for n, (ask, a, b) in enumerate(questions, 1):
        on = " on" if n == 1 else ""
        sections += f"""
        <section class="qz-q{on}">
            <div class="qz-no">Q{n}<small> / {total}</small></div>
            <div class="qz-ask">{ask}</div>
            <button type="button" class="qz-pick" data-v="A"><b>A</b><span>{a}</span></button>
            <button type="button" class="qz-pick" data-v="B"><b>B</b><span>{b}</span></button>
        </section>"""
    body = f"""
    <div class="top">
        <a class="logo" href="/"><span class="en">nahwa</span><span class="ko">나화</span></a>
        <a class="skip" href="/quiz">그만하기</a>
    </div>
    <form class="qz" id="quiz" method="post" action="/quiz/{key}">
        <input type="hidden" name="answers" id="quiz-answers">
        <div class="qz-head"><span class="qz-tag">{tag}</span> {title}</div>
        <div class="qz-bar"><i></i><span class="qz-walk">{img("nahwamon", 38)}</span></div>
        {sections}
        <div class="qz-wait">{img("nahwamon_happy", 130)}<div>결과 카드를 만드는 중…</div></div>
    </form>
    """
    return page("", body, menu=False, cls="welcome bgm")

@app.route("/quiz/<key>/result")
def quiz_result(key):
    uid = session["user_id"]
    if key not in quiz.TESTS:
        return redirect("/quiz")
    name = quiz.last_result(uid, key)
    if name is None:
        return redirect("/quiz")
    title, tag, questions, results, cover = quiz.TESTS[key]
    info = results[name]
    if key == "beauty":
        full, one, lean, trait, match = info
        rows = f"<dt>성향</dt><dd>{lean}</dd><dt>특징</dt><dd>{trait}</dd>"
        pair = f"""
        <div class="qz-match">{img("q_" + match, 64)}<div><small>찰떡궁합</small>{results[match][0]}</div></div>"""
    else:
        full, one, trait, style = info
        rows = f"<dt>특징</dt><dd>{trait}</dd><dt>추천 스타일</dt><dd>{style}</dd>"
        pair = ""
    new = " new" if request.args.get("new") else ""
    body = f"""
    <div class="qz-card{new}">
        <span class="qz-tag">{tag}</span>
        <div class="qz-pic">{img("q_" + name, 210)}</div>
        <div class="qz-name">{full}</div>
        <div class="qz-one">{one}</div>
        <dl>{rows}</dl>{pair}
    </div>
    <a class="go" href="/quiz">다른 테스트 보기</a>
    <p class="small" style="text-align:center"><a href="/quiz/{key}">다시 하기 (티켓 1장)</a> · <a href="/room">나화몬 방으로</a></p>
    """
    return page("", back_head("나는 어떤 유형?", "/quiz", "심리테스트") + body, cls="bgm")

@app.route("/privacy")
def privacy_page():
    body = privacy.body() + '<p><a href="/">나화로 돌아가기</a></p>'
    return page("개인정보처리방침", body, menu=False)

@app.route("/.well-known/assetlinks.json")
def assetlinks():
    return send_from_directory("static", "assetlinks.json", mimetype="application/json")

REASON_NAME = {"used_up": "다 씀", "expired": "기한 지남", "not_suitable": "안 맞음", "mistake": "잘못 등록"}
@app.route("/admin")
def admin_page():
    sub = storage.get_sub(session["user_id"])
    if not stats.is_admin(sub, os.getenv("ADMIN_SUB", "")):
        abort(404)
    today = str(date.today())
    conn = storage.connect()
    users = stats.count_users(conn)
    today_visit = stats.count_visitors(conn, today)
    month_visit = stats.count_visitors(conn, today[:7])
    photo_total, photo_ok = stats.photo_counts(conn)
    rate = stats.success_rate(photo_total, photo_ok)
    day_in, day_out = stats.token_usage(conn,today)
    month_in, month_out = stats.token_usage(conn,today[:7])
    kinds = stats.with_percent(stats.cosmetics_by_category(conn))
    reasons = []
    for reason, count, percent in stats.with_percent(stats.deleted_by_reason(conn)):
        reasons.append((REASON_NAME.get(reason,reason), count, percent))

    conn.close()
    body = render_template("admin.html", users=users, today_visit=today_visit, month_visit=month_visit,
        photo_total=photo_total, photo_ok=photo_ok, rate=rate,
        day_in=day_in, day_out=day_out, month_in=month_in,reasons=reasons, month_out=month_out, kinds = kinds)
    return page("관리자", body)

if __name__ == "__main__":
    app.run(debug=True)