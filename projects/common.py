"""Hàm dùng chung: đường dẫn dữ liệu, tạo hình matplotlib (an toàn khi chạy nhiều luồng)."""
import base64
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # server không có màn hình
from matplotlib.figure import Figure

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def new_fig(w, h):
    """Dùng Figure trực tiếp (không dùng pyplot) để tránh lỗi khi nhiều request cùng lúc."""
    return Figure(figsize=(w, h), dpi=100, layout="constrained")


def fig_to_b64(fig):
    """Chuyển Figure thành chuỗi base64 để nhúng thẳng vào <img src="data:image/png;base64,...">."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    return base64.b64encode(buf.getvalue()).decode("ascii")
