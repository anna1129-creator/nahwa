from flask import Flask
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
app.run(debug=True)
