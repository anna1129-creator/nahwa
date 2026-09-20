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
    html = "<h1>내 화장대</h1><table border='1'>"
    html += f"<tr><th>브랜드</th><th>제품명</th><th>개봉일</th><th>만료일</th><th>남은 일수</th></tr>"
    for c in items:
        cos = from_dict(c)
        if cos.is_expired:
            left_text = f"{abs(cos.left)}일 지남"
        else:
            left_text = f"{cos.left}일 남음"
        html+= f"<tr><td>{c['brand']}</td><td>{c['name']}</td><td>{c['open']}</td><td>{cos.expiry}</td><td>{left_text}</td></tr>"
    html += "</table>"
    return html
app.run(debug=True)
