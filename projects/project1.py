"""Dự án 1: chuyển động Brown. Video đã dựng sẵn trong static/project1/brownian.mp4
(chạy `python make_video.py` nếu muốn dựng lại)."""
import inspect

from flask import Blueprint, render_template

from . import brownian_sim as sim

bp = Blueprint("project1", __name__)


@bp.route("/")
def index():
    params = {
        "Số hạt": sim.N_PARTICLES,
        "Số bước thời gian": sim.N_STEPS,
        "Kích thước hộp": f"[-{sim.BOX:g}, {sim.BOX:g}]³",
        "Độ lệch chuẩn mỗi bước (σ)": sim.SIGMA,
        "Độ dài vệt (bước)": sim.TRAIL,
        "Khung hình/giây": sim.FPS,
    }
    code = inspect.getsource(sim.reflect) + "\n\n" + inspect.getsource(sim.simulate)
    return render_template("project1/index.html", params=params, code=code)
