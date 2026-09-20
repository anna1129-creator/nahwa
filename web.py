from flask import Flask, request, redirect
import storage
from cosmetic import from_dict

app = Flask(__name__)

@app.route("/")
def home():
    return "나화에 오신 것을 환영합니다"
@app.route("/list")
def cos_list():
    items = storage.load_all()
    objs = []
    for c in items:
        objs.append(from_dict(c))
    objs = sorted(objs, key= lambda x:x.left)
    html = """
    <style>
        :root {
        --butter: #FFEDA8;
        --butter-light: #FFF7DC;
        --butter-deep: #E0C05A;
        --ink: #3A3226;
        }
        body { background: var(--butter-light); color: var(--ink); font-family: sans-serif; }
        table { border-collapse: collapse;}
        th { background: var(--butter);}
        th, td{border: 1px solid var(--butter-deep); padding: 8px 12px;}

        td:nth-child(3), td:nth_child(4) {text-align: center;}
        td:nth-child(5) {text-align: right;}
    </style>
      <h1>내 화장대</h1>
      <table>
      """
    html += f"<tr><th>브랜드</th><th>제품명</th><th>개봉일</th><th>만료일</th><th>남은 일수</th></tr>"
    for cos in objs:
        if cos.is_expired:
            left_text = f"{abs(cos.left)}일 지남"
        else:
            left_text = f"{cos.left}일 남음"
        html+= f"<tr><td>{cos.brand}</td><td>{cos.name}</td><td>{cos.dating}</td><td>{cos.expiry}</td><td>{left_text}</td></tr>"
    html += "</table>"
    return html

@app.route("/add", methods=["GET", "POST"])
def add_form():
    if request.method == "POST":
        item = {}
        item["brand"]= request.form["brand"]
        item["name"] = request.form["name"]
        item["open"] = request.form["open"]
        item["pao_month"] = int(request.form["pao_month"])
        storage.add_item(item)
        return redirect("/list")
    return """
    <form method = "post" action = "/add">
        <label>브랜드 <input name="brand"></label><br>
        <label>제품명 <input name="name"></label><br>
        <label>개봉일 <input name="open" type="date"></label><br>
        <label>사용기한 <input name="pao_month" type="number"> 개월</label>
        <button type="submit">저장</button>
    </form>
"""

app.run(debug=True)
