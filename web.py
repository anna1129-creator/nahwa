from flask import Flask
import storage

app = Flask(__name__)

@app.route("/")
def home():
    return "나화에 오신 것을 환영합니다"
@app.route("/list")
def cos_list():
    items = storage.load_all()
    return str(items)
app.run(debug=True)
