"""Dựng lại video dự án 1 (chạy trên máy bạn, không chạy trên server)."""
import numpy as np
from projects.brownian_sim import simulate, make_animation, BOX

traj = simulate()
assert np.all(np.abs(traj) <= BOX + 1e-9), "Có hạt bay ra khỏi hộp!"
print("Đã lưu:", make_animation(traj, "static/project1/brownian.mp4"))
