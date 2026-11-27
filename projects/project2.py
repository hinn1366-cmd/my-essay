"""Dự án 2: bảng điều khiển phân tích biến động giá một mã cổ phiếu.
Giao diện là HTML + JavaScript (IpyWidgets không chạy được trên web); mọi tính toán vẫn bằng pandas."""
import numpy as np
import pandas as pd
from flask import Blueprint, jsonify, render_template, request

from .common import DATA_DIR, fig_to_b64, new_fig

bp = Blueprint("project2", __name__)

PRICE_COLS = [f"Giá {i}" for i in range(1, 7)] + ["Giá 7 (đóng cửa)"]
CLOSE = PRICE_COLS[-1]
GIA_BAN_DAU = 10000.0
ROW_CHOICES = [15, 30, 50, 100, 0]  # 0 = tất cả


def _load():
    df = pd.read_csv(DATA_DIR / "abc-6.csv", header=None)  # file không có tiêu đề
    df.columns = PRICE_COLS
    df.index = range(1, len(df) + 1)
    df.index.name = "Ngày"
    df["Tham chiếu"] = [GIA_BAN_DAU] + list(df[CLOSE].iloc[:-1])
    df["Sàn"] = df["Tham chiếu"] * 0.9
    df["Trần"] = df["Tham chiếu"] * 1.1
    return df


DF = _load()
N_DAYS = len(DF)


def _close(a, b):
    return np.isclose(a, b, rtol=0, atol=1e-6)


def build_summary(sub, col):
    s = sub[col]
    first, last = s.iloc[0], s.iloc[-1]
    return {
        "Mức giá": col,
        "Thấp nhất": f"{s.min():.2f}",
        "Cao nhất": f"{s.max():.2f}",
        "Trung bình": f"{s.mean():.2f}",
        "Độ lệch chuẩn": f"{s.std():.2f}" if len(s) > 1 else "-",
        "Thay đổi cả kỳ (%)": f"{(last / first - 1) * 100:.2f}",
        "Số lần chạm trần": int(_close(s, sub["Trần"]).sum()),
        "Số lần chạm sàn": int(_close(s, sub["Sàn"]).sum()),
    }


def build_table(sub, rows):
    body = sub if rows == 0 else sub.head(rows)
    head = ["Ngày"] + PRICE_COLS + ["Tham chiếu", "Sàn", "Trần"]
    out = ["<table class='tbl price'><thead><tr>"]
    out += [f"<th>{h}</th>" for h in head]
    out.append("</tr></thead><tbody>")
    for day, r in body.iterrows():
        out.append(f"<tr><th>{day}</th>")
        for c in PRICE_COLS:
            v, tc = r[c], r["Tham chiếu"]
            if _close(v, r["Trần"]):
                cls = "ceil"
            elif _close(v, r["Sàn"]):
                cls = "floor"
            elif v > tc:
                cls = "up"
            elif v < tc:
                cls = "down"
            else:
                cls = ""
            out.append(f"<td class='{cls}'>{v:,.2f}</td>")
        out.append(f"<td class='ref'>{r['Tham chiếu']:,.2f}</td>"
                   f"<td class='floor'>{r['Sàn']:,.2f}</td>"
                   f"<td class='ceil'>{r['Trần']:,.2f}</td></tr>")
    out.append("</tbody></table>")
    return "".join(out)


def build_chart(sub, col, start, end, ma, show_ma, show_ref):
    fig = new_fig(11, 5)
    ax = fig.subplots()
    x = sub.index
    if show_ref:
        ax.plot(x, sub["Trần"], color="tab:purple", lw=1, label="Giá trần")
        ax.plot(x, sub["Tham chiếu"], color="tab:orange", lw=1, label="Giá tham chiếu")
        ax.plot(x, sub["Sàn"], color="tab:blue", lw=1, label="Giá sàn")
    ax.plot(x, sub[col], color="black", lw=2, label=col)
    if show_ma:
        ax.plot(x, sub[col].rolling(ma, min_periods=1).mean(), color="tab:red",
                ls="--", lw=1.8, label=f"MA {ma} ngày")
    ax.set_title(f"Biến động giá - {col} (ngày {start} đến {end})")
    ax.set_xlabel("Ngày")
    ax.set_ylabel("Giá")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right")
    return fig_to_b64(fig)


@bp.route("/")
def index():
    return render_template("project2/index.html", cols=PRICE_COLS, close=CLOSE,
                           n_days=N_DAYS, row_choices=ROW_CHOICES)


@bp.route("/api")
def api():
    try:
        col = request.args.get("col", CLOSE)
        if col not in PRICE_COLS:
            col = CLOSE
        start = min(max(int(request.args.get("start", 1)), 1), N_DAYS)
        end = min(max(int(request.args.get("end", N_DAYS)), 1), N_DAYS)
        if start > end:
            start, end = end, start
        ma = min(max(int(request.args.get("ma", 20)), 2), 100)
        rows = int(request.args.get("rows", 15))
        if rows not in ROW_CHOICES:
            rows = 15
    except ValueError:
        return jsonify(error="Tham số không hợp lệ"), 400
    show_ma = request.args.get("show_ma", "1") == "1"
    show_ref = request.args.get("show_ref", "1") == "1"

    sub = DF.loc[start:end]
    return jsonify(
        summary=build_summary(sub, col),
        table=build_table(sub, rows),
        chart=build_chart(sub, col, start, end, ma, show_ma, show_ref),
        n_rows=len(sub),
    )
