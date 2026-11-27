"""Ứng dụng Flask gộp 4 dự án. Chạy thử:  python main.py   |   Deploy: gunicorn main:app"""
from flask import Flask, render_template, request

from projects.project1 import bp as p1
from projects.project2 import bp as p2
from projects.project3 import bp as p3
from projects.project4 import bp as p4

app = Flask(__name__)
app.json.ensure_ascii = False  # giữ tiếng Việt có dấu trong JSON

app.register_blueprint(p1, url_prefix="/project1")
app.register_blueprint(p2, url_prefix="/project2")
app.register_blueprint(p3, url_prefix="/project3")
app.register_blueprint(p4, url_prefix="/project4")

PROJECTS = [
    ("project1.index", "1. Chuyển động Brown"),
    ("project2.index", "2. Bảng điều khiển cổ phiếu"),
    ("project3.index", "3. Hồi quy tuyến tính"),
    ("project4.index", "4. Lạm phát và GDP"),
]


@app.context_processor
def inject_nav():
    return {"nav": PROJECTS, "current": request.endpoint}


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
