"""Dự án 3: hồi quy tuyến tính cholesterol theo tuổi và BMI (scikit-learn)."""
import math

import numpy as np
import pandas as pd
from flask import Blueprint, jsonify, render_template, request
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from .common import DATA_DIR, fig_to_b64, new_fig

bp = Blueprint("project3", __name__)

DF = pd.read_csv(DATA_DIR / "health.csv")  # có dòng tiêu đề: age, bmi, chol
Y = DF["chol"]
CASES = {
    "1. chol theo tuổi": ["age"],
    "2. chol theo BMI": ["bmi"],
    "3. chol theo tuổi và BMI": ["age", "bmi"],
}
M3_NAME = "3. chol theo tuổi và BMI"

MODELS, ROWS = {}, []
for _name, _cols in CASES.items():
    _m = LinearRegression().fit(DF[_cols], Y)
    MODELS[_name] = _m
    ROWS.append({
        "name": _name,
        "intercept": f"{_m.intercept_:.4f}",
        "coef": ", ".join(f"{c}: {k:.4f}" for c, k in zip(_cols, _m.coef_)),
        "r2": f"{r2_score(Y, _m.predict(DF[_cols])):.4f}",
    })
M3 = MODELS[M3_NAME]


def tinh_bmi(chieu_cao_cm, can_nang_kg):
    return can_nang_kg / (chieu_cao_cm / 100) ** 2


def phan_loai_bmi(b):
    if b < 18.5: return "Underweight", "Low"
    if b < 25:   return "Normal", "Average"
    if b < 30:   return "Overweight", "Mildly increased"
    if b < 35:   return "Obese class I", "Moderate"
    if b < 40:   return "Obese class II", "Severe"
    return "Obese class III", "Very Severe"


_charts_cache = {}


def charts():
    if _charts_cache:
        return _charts_cache
    # Hai mô hình một biến
    fig = new_fig(11, 4)
    axes = fig.subplots(1, 2)
    for ax, (name, cols) in zip(axes, list(CASES.items())[:2]):
        x = DF[cols[0]]
        xs = np.linspace(x.min(), x.max(), 50)
        ax.scatter(x, Y, label="Dữ liệu")
        ax.plot(xs, MODELS[name].predict(pd.DataFrame({cols[0]: xs})), color="red", label="Đường hồi quy")
        ax.set_xlabel(cols[0]); ax.set_ylabel("chol"); ax.set_title(name)
        ax.legend(); ax.grid(alpha=0.3)
    _charts_cache["single"] = fig_to_b64(fig)
    # Mô hình hai biến: thật và dự đoán
    pred = M3.predict(DF[["age", "bmi"]])
    fig = new_fig(5, 5)
    ax = fig.subplots()
    ax.scatter(Y, pred)
    lim = [min(Y.min(), pred.min()) - 0.2, max(Y.max(), pred.max()) + 0.2]
    ax.plot(lim, lim, "r--")
    ax.set_xlabel("chol thật"); ax.set_ylabel("chol dự đoán")
    ax.set_title("Mô hình 3: thật và dự đoán"); ax.grid(alpha=0.3)
    _charts_cache["two"] = fig_to_b64(fig)
    return _charts_cache


def _num(data, key, upper):
    try:
        v = float(data[key])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Hãy nhập số hợp lệ cho tất cả các ô.")
    if not math.isfinite(v) or v <= 0:
        raise ValueError("Chiều cao, cân nặng và tuổi phải lớn hơn 0.")
    if v > upper:
        raise ValueError("Giá trị nhập quá lớn, hãy kiểm tra lại.")
    return v


@bp.route("/")
def index():
    return render_template(
        "project3/index.html",
        n_rows=DF.shape[0],
        describe=DF.describe().round(2).to_html(classes="tbl", border=0),
        corr=DF.corr().round(3).to_html(classes="tbl", border=0),
        rows=ROWS,
        charts=charts(),
        age_range=(int(DF["age"].min()), int(DF["age"].max())),
        bmi_range=(float(DF["bmi"].min()), float(DF["bmi"].max())),
    )


@bp.route("/api/bmi", methods=["POST"])
def api_bmi():
    data = request.get_json(silent=True) or {}
    try:
        cao, nang = _num(data, "cao", 300), _num(data, "nang", 700)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    b = tinh_bmi(cao, nang)
    cat, risk = phan_loai_bmi(b)
    return jsonify(bmi=round(b, 1), category=cat, risk=risk)


@bp.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json(silent=True) or {}
    try:
        cao, nang, tuoi = _num(data, "cao", 300), _num(data, "nang", 700), _num(data, "tuoi", 130)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    b = tinh_bmi(cao, nang)
    cat, _ = phan_loai_bmi(b)
    chol = float(M3.predict(pd.DataFrame({"age": [tuoi], "bmi": [b]}))[0])
    warnings = []
    if not DF["age"].min() <= tuoi <= DF["age"].max():
        warnings.append(f"tuổi (dữ liệu từ {DF['age'].min()} đến {DF['age'].max()})")
    if not DF["bmi"].min() <= b <= DF["bmi"].max():
        warnings.append(f"BMI (dữ liệu từ {DF['bmi'].min()} đến {DF['bmi'].max()})")
    note = ""
    if warnings:
        note = ("Lưu ý: giá trị nhập nằm ngoài khoảng dữ liệu huấn luyện về "
                + " và ".join(warnings) + ", nên kết quả dự đoán kém tin cậy.")
    return jsonify(bmi=round(b, 1), category=cat, chol=round(chol, 2), note=note)
