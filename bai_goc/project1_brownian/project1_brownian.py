"""
Dự án 1: Mô phỏng chuyển động Brown của các hạt bụi trong hộp đóng kín (3D).

- NumPy: tính toán chuyển động (bước ngẫu nhiên Gauss + phản xạ ở thành hộp).
- Matplotlib FuncAnimation: dựng video (mp4 hoặc gif).
- Có vệt quỹ đạo mờ dần cho từng hạt, 3 hình chiếu xy / yz / xz
  và tọa độ hiện tại của các hạt, giống video mẫu.

Chạy trên Colab: dán nguyên file vào 1 ô code, hoặc `%run project1_brownian.py`.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")  # không cần màn hình, hợp cho Colab và server
import matplotlib.pyplot as plt
from matplotlib import animation
from matplotlib.collections import LineCollection
from mpl_toolkits.mplot3d.art3d import Line3DCollection

# ----------------------------- Tham số -----------------------------
N_PARTICLES = 6      # số hạt bụi
N_STEPS = 300        # số bước thời gian (= số khung hình)
BOX = 5.0            # hộp là khối lập phương [-BOX, BOX]^3
SIGMA = 0.35         # độ lệch chuẩn của mỗi bước (theo từng trục)
TRAIL = 60           # số bước gần nhất được vẽ thành vệt
FPS = 30
SEED = 42


# ------------------------ Phần mô phỏng (NumPy) ---------------------
def reflect(pos, lo=-BOX, hi=BOX):
    """Phản xạ ở thành hộp: hạt vượt ra ngoài thì bật ngược lại vào trong."""
    width = hi - lo
    p = (pos - lo) % (2 * width)           # gập theo chu kỳ 2*width
    p = np.where(p > width, 2 * width - p, p)
    return p + lo


def simulate(n_particles=N_PARTICLES, n_steps=N_STEPS, sigma=SIGMA, seed=SEED):
    """Trả về mảng quỹ đạo có shape (n_steps + 1, n_particles, 3).

    S_n = S_{n-1} + X_n, với X_n ~ N(0, sigma^2) độc lập trên mỗi trục
    (bước ngẫu nhiên Gauss, xấp xỉ rời rạc của quá trình Wiener).
    Tất cả hạt xuất phát gần gốc tọa độ.
    """
    rng = np.random.default_rng(seed)
    traj = np.zeros((n_steps + 1, n_particles, 3))
    traj[0] = rng.normal(0, 0.1, size=(n_particles, 3))
    for n in range(1, n_steps + 1):
        step = rng.normal(0, sigma, size=(n_particles, 3))
        traj[n] = reflect(traj[n - 1] + step)
    return traj


# --------------------------- Phần dựng video ------------------------
def make_animation(traj, out_file="brownian.mp4", fps=FPS, trail=TRAIL):
    n_frames, n_p, _ = traj.shape
    cmap_names = ["Blues", "Oranges", "Greens", "Reds", "Purples", "Greys"]
    colors = [plt.get_cmap(cmap_names[i % len(cmap_names)])(0.85) for i in range(n_p)]

    fig = plt.figure(figsize=(10, 6), dpi=100)
    ax3d = fig.add_axes([0.02, 0.08, 0.62, 0.88], projection="3d")
    ax_xy = fig.add_axes([0.72, 0.70, 0.24, 0.24])
    ax_yz = fig.add_axes([0.72, 0.38, 0.24, 0.24])
    ax_xz = fig.add_axes([0.72, 0.06, 0.24, 0.24])

    # Hộp 3D
    ax3d.set_xlim(-BOX, BOX); ax3d.set_ylim(-BOX, BOX); ax3d.set_zlim(-BOX, BOX)
    ax3d.set_xlabel("x"); ax3d.set_ylabel("y"); ax3d.set_zlabel("z")
    ax3d.set_box_aspect((1, 1, 1))
    ax3d.set_xticks([]); ax3d.set_yticks([]); ax3d.set_zticks([])

    # 3 hình chiếu
    projs = [(ax_xy, 0, 1, "xy"), (ax_yz, 1, 2, "yz"), (ax_xz, 0, 2, "xz")]
    for ax, _, _, name in projs:
        ax.set_xlim(-BOX, BOX); ax.set_ylim(-BOX, BOX)
        ax.set_aspect("equal"); ax.grid(True, ls=":")
        ax.set_title(name, fontsize=10, pad=2)

    # Đối tượng vẽ: mỗi hạt có 1 vệt 3D + 3 vệt 2D + 1 chấm đầu
    lines3d, lines2d, heads3d, heads2d = [], [], [], []
    for i in range(n_p):
        lc3 = Line3DCollection([[(0, 0, 0), (0, 0, 0)]], linewidths=2.5)
        ax3d.add_collection3d(lc3)
        lines3d.append(lc3)
        h3, = ax3d.plot([], [], [], "o", color=colors[i], ms=7)
        heads3d.append(h3)
        l2, h2 = [], []
        for ax, _, _, _ in projs:
            lc = LineCollection([], linewidths=2)
            ax.add_collection(lc)
            l2.append(lc)
            h, = ax.plot([], [], "o", color=colors[i], ms=4)
            h2.append(h)
        lines2d.append(l2)
        heads2d.append(h2)

    # Nhãn tọa độ hiện tại (hiển thị ở 3 hạt đầu như video mẫu)
    n_labels = min(n_p, 3)
    label_pos = [(0.03, 0.90), (0.03, 0.10), (0.38, 0.10)]
    labels = []
    for i in range(n_labels):
        x, y = label_pos[i]
        fig.text(x, y, "●", color=colors[i], fontsize=14, ha="left", va="center")
        t = fig.text(x + 0.025, y, "", fontsize=12, ha="left", va="center")
        labels.append(t)

    def segments(pts, dims):
        p = pts[:, list(dims)]
        return np.stack([p[:-1], p[1:]], axis=1)

    def update(f):
        lo = max(0, f - trail)
        for i in range(n_p):
            pts = traj[lo:f + 1, i, :]
            k = len(pts) - 1
            if k >= 1:
                # alpha tăng dần từ đuôi đến đầu -> vệt mờ dần
                alpha = np.linspace(0.05, 0.9, k)
                rgba = np.tile(matplotlib.colors.to_rgba(colors[i]), (k, 1))
                rgba[:, 3] = alpha
                lines3d[i].set_segments(segments(pts, (0, 1, 2)))
                lines3d[i].set_color(rgba)
                for j, (_, a, b, _) in enumerate(projs):
                    lines2d[i][j].set_segments(segments(pts, (a, b)))
                    lines2d[i][j].set_color(rgba)
            cur = traj[f, i]
            heads3d[i].set_data([cur[0]], [cur[1]])
            heads3d[i].set_3d_properties([cur[2]])
            for j, (_, a, b, _) in enumerate(projs):
                heads2d[i][j].set_data([cur[a]], [cur[b]])
        for i in range(n_labels):
            c = traj[f, i]
            labels[i].set_text(f"({c[0]:.2f},{c[1]:.2f},{c[2]:.2f})")
        ax3d.view_init(elev=22, azim=-60 + 0.15 * f)  # xoay nhẹ cho dễ nhìn
        return []

    anim = animation.FuncAnimation(fig, update, frames=n_frames,
                                   interval=1000 / fps, blit=False)
    if out_file.endswith(".gif"):
        anim.save(out_file, writer=animation.PillowWriter(fps=fps))
    else:
        anim.save(out_file, writer=animation.FFMpegWriter(fps=fps, bitrate=3000))
    plt.close(fig)
    return out_file


if __name__ == "__main__":
    traj = simulate()
    # Kiểm tra điều kiện biên: không hạt nào ra khỏi hộp
    assert np.all(np.abs(traj) <= BOX + 1e-9), "Có hạt bay ra khỏi hộp!"
    print("Đã mô phỏng", traj.shape, "- mọi hạt đều nằm trong hộp.")
    print("Đã lưu:", make_animation(traj, "brownian.mp4"))