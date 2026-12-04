# -*- coding: utf-8 -*-
"""Sinh toàn bộ hình minh họa cho báo cáo đồ án (document/thesis/figures/).

Số liệu được lấy từ các báo cáo thực nghiệm đã kiểm chứng trong
document/paper_review/ và document/reports/PAPER_REVIEW_SUMMARY.md.
Chạy:  python document/thesis/make_figures.py
"""
from pathlib import Path
import shutil

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
PAPER_FIG = HERE.parent / "paper" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "savefig.dpi": 220,
    "savefig.bbox": "tight",
})

BLUE, GREEN, ORANGE, GRAY, RED = "#1F4E79", "#2E7D32", "#E65100", "#555555", "#C62828"


def save(fig, name):
    fig.savefig(FIG / name)
    plt.close(fig)
    print("  ->", name)


# ---------------------------------------------------------------- helpers
def box(ax, x, y, w, h, text, fc="#EEF3F8", ec=BLUE, fs=9, bold=False, style="round,pad=0.02"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=1.3)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", wrap=True)
    return (x, y, w, h)


def diamond(ax, cx, cy, w, h, text, fc="#FFF4E5", ec=ORANGE, fs=8.5):
    xs = [cx, cx + w / 2, cx, cx - w / 2, cx]
    ys = [cy + h / 2, cy, cy - h / 2, cy, cy + h / 2]
    ax.fill(xs, ys, fc=fc, ec=ec, lw=1.3)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)


def arrow(ax, x1, y1, x2, y2, text="", fs=8, color="black", rad=0.0, tx=0.0, ty=0.0):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11,
                        color=color, lw=1.1, connectionstyle=f"arc3,rad={rad}")
    ax.add_patch(a)
    if text:
        ax.text((x1 + x2) / 2 + tx, (y1 + y2) / 2 + ty, text, fontsize=fs, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=0.5))


def canvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


# ---------------------------------------------------------------- Chương 2
def fig_hybrid_encoder():
    fig, ax = canvas(9.8, 4.5, (0, 102), (0, 48))
    box(ax, 1, 30, 11, 8, "Khung hình\nđầu vào", fc="#F5F5F5", ec=GRAY)
    box(ax, 15, 30, 13, 8, "Phân hoạch\nCTU → CU\n(QTMT)", fc="#E8F5E9", ec=GREEN)
    ax.add_patch(plt.Circle((33, 34), 2.2, fc="white", ec="black", lw=1.2))
    ax.text(33, 34, "−", ha="center", va="center", fontsize=14)
    box(ax, 40, 30, 13.5, 8, "Biến đổi\n(DCT/DST, MTS,\nLFNST)")
    box(ax, 57, 30, 12, 8, "Lượng tử hóa\n(QP)")
    box(ax, 73, 30, 13, 8, "Mã hóa entropy\n(CABAC)", fc="#FFF3E0", ec=ORANGE)
    ax.text(94.5, 34, "Bitstream", ha="center", va="center", fontsize=9, fontweight="bold")
    box(ax, 57, 16, 12, 8, "Lượng tử hóa\nngược")
    box(ax, 40, 16, 13.5, 8, "Biến đổi\nngược")
    ax.add_patch(plt.Circle((33, 20), 2.2, fc="white", ec="black", lw=1.2))
    ax.text(33, 20, "+", ha="center", va="center", fontsize=13)
    box(ax, 13, 2, 16, 8, "Bộ lọc vòng\n(DBF, SAO, ALF)")
    box(ax, 34, 2, 15, 8, "Bộ đệm ảnh\ntham chiếu")
    box(ax, 14.5, 16, 13.5, 8, "Dự đoán Intra\n(67 mode, MRL,\nISP, MIP)", fc="#FDECEA", ec=RED)
    box(ax, 55, 2, 17, 8, "Dự đoán Inter\n(ME/MC) – không\ndùng trong All-Intra", fc="#F5F5F5", ec=GRAY, fs=8)
    box(ax, 76, 10, 22, 14, "Điều khiển mã hóa\nRDO: J = D + λ·R\n(chọn phân hoạch\nvà mode tối ưu)", fc="#EDE7F6", ec="#4527A0")
    arrow(ax, 12, 34, 15, 34)
    arrow(ax, 28, 34, 30.8, 34)
    arrow(ax, 35.2, 34, 40, 34, "phần dư", ty=2.5)
    arrow(ax, 53.5, 34, 57, 34)
    arrow(ax, 69, 34, 73, 34)
    arrow(ax, 86, 34, 90, 34)
    arrow(ax, 63, 30, 63, 24)
    arrow(ax, 57, 20, 53.5, 20)
    arrow(ax, 40, 20, 35.2, 20)
    arrow(ax, 33, 17.8, 22.5, 10, rad=-0.2)
    arrow(ax, 29, 6, 34, 6)
    arrow(ax, 21.5, 24, 31.3, 32.4, "tín hiệu dự đoán", tx=5.0, ty=-1.8)
    arrow(ax, 28, 20, 30.8, 20)
    arrow(ax, 87, 24, 79.5, 30, rad=0.0)
    ax.set_title("Hình minh họa sơ đồ khối bộ mã hóa lai dựa trên khối (VVC)", fontsize=10)
    save(fig, "f2_1_hybrid_encoder.png")


def fig_qtmt():
    fig, axes = plt.subplots(1, 7, figsize=(11, 2.4), gridspec_kw={"width_ratios": [1, 1, 1, 1, 1, 1, 1.6]})
    names = ["NO_SPLIT", "QT", "BT_H", "BT_V", "TT_H", "TT_V"]
    for ax, n in zip(axes[:6], names):
        ax.add_patch(Rectangle((0, 0), 1, 1, fc="#EEF3F8", ec=BLUE, lw=1.6))
        if n == "QT":
            ax.plot([0.5, 0.5], [0, 1], color=RED, lw=1.6)
            ax.plot([0, 1], [0.5, 0.5], color=RED, lw=1.6)
        elif n == "BT_H":
            ax.plot([0, 1], [0.5, 0.5], color=RED, lw=1.6)
        elif n == "BT_V":
            ax.plot([0.5, 0.5], [0, 1], color=RED, lw=1.6)
        elif n == "TT_H":
            ax.plot([0, 1], [0.25, 0.25], color=RED, lw=1.6)
            ax.plot([0, 1], [0.75, 0.75], color=RED, lw=1.6)
        elif n == "TT_V":
            ax.plot([0.25, 0.25], [0, 1], color=RED, lw=1.6)
            ax.plot([0.75, 0.75], [0, 1], color=RED, lw=1.6)
        ax.set_xlim(-0.08, 1.08)
        ax.set_ylim(-0.08, 1.08)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(n, fontsize=9.5)
    ax = axes[6]
    ax.add_patch(Rectangle((0, 0), 1, 1, fc="#F7F9FB", ec=BLUE, lw=1.8))
    segs = [((0.5, 0), (0.5, 1)), ((0, 0.5), (1, 0.5)),            # QT cấp 1
            ((0.75, 0.5), (0.75, 1)), ((0.5, 0.75), (0.75, 0.75)),  # QT + BT ở góc trên phải
            ((0.125, 0.5), (0.125, 1)), ((0.375, 0.5), (0.375, 1)),  # TT_V trên trái
            ((0.5, 0.25), (1, 0.25)), ((0.75, 0), (0.75, 0.25)),   # BT_H + BT_V dưới phải
            ((0, 0.125), (0.5, 0.125)), ((0, 0.375), (0.5, 0.375))]  # TT_H dưới trái
    for (x1, y1), (x2, y2) in segs:
        ax.plot([x1, x2], [y1, y2], color=RED, lw=1.2)
    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Ví dụ CTU 128×128", fontsize=9.5)
    fig.suptitle("Sáu khả năng phân hoạch của một CU trong cấu trúc QTMT và ví dụ phân hoạch lồng nhau", fontsize=10, y=1.03)
    save(fig, "f2_2_qtmt_splits.png")


def fig_intra_modes():
    ang = [32, 29, 26, 23, 20, 18, 16, 14, 12, 10, 8, 6, 4, 3, 2, 1, 0,
           -1, -2, -3, -4, -6, -8, -10, -12, -14, -16, -18, -20, -23, -26, -29, -32]
    fig, ax = plt.subplots(figsize=(6.8, 5.4))
    for m in range(2, 67):
        if m <= 34:
            v = np.array([-1.0, -ang[m - 2] / 32.0])
        else:
            a = ang[66 - m]  # m=35 -> -29 (gần (-1,1)), m=66 -> +32 (gần (+1,1))
            v = np.array([a / 32.0, 1.0])
        v = v / np.linalg.norm(v)
        key = m in (2, 18, 34, 50, 66)
        ax.plot([0, v[0]], [0, v[1]], color=RED if key else (BLUE if m % 2 == 0 else "#90A4AE"),
                lw=1.8 if key else 0.8)
        if key or m % 4 == 2:
            ax.text(v[0] * 1.08, v[1] * 1.08, str(m), ha="center", va="center",
                    fontsize=8.5 if key else 7, fontweight="bold" if key else "normal")
    ax.text(-0.78, -0.92, "2: chéo dưới-trái", fontsize=8, color=RED, ha="right")
    ax.text(-1.18, 0.0, "18: ngang (HOR)", fontsize=8, color=RED, ha="right")
    ax.text(-0.92, 0.90, "34: chéo (DIA)", fontsize=8, color=RED, ha="right")
    ax.text(0.0, 1.20, "50: dọc (VER)", fontsize=8, color=RED, ha="center")
    ax.text(0.86, 0.88, "66: chéo trên-phải", fontsize=8, color=RED, ha="left")
    ax.text(0.15, -0.58, "Mode 0: Planar\nMode 1: DC\nMode 2–66: 65 góc\n(xanh đậm: mode chẵn – RMD vòng 1;\n xám: mode lẻ – tinh chỉnh vòng 2)",
            fontsize=8, bbox=dict(fc="#F5F5F5", ec=GRAY))
    ax.set_xlim(-1.72, 1.55)
    ax.set_ylim(-1.08, 1.32)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("67 chế độ dự đoán intra luma trong VVC", fontsize=10)
    save(fig, "f2_3_intra_modes.png")


def fig_bdrate():
    r1 = np.array([400, 750, 1400, 2600])
    p1 = np.array([33.0, 35.6, 38.1, 40.5])
    r2 = r1 * 1.08
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    ax.plot(r1, p1, "o-", color=BLUE, label="Anchor (VTM 23.0 gốc)")
    ax.plot(r2, p1 - 0.05, "s--", color=ORANGE, label="Bộ mã hóa nhanh (đề xuất)")
    offsets = [(8, -10), (-34, 6), (-34, 6), (-36, -12)]
    for (q, x, y), (ox, oy) in zip(zip([37, 32, 27, 22], r1, p1), offsets):
        ax.annotate(f"QP {q}", (x, y), textcoords="offset points", xytext=(ox, oy), fontsize=8)
    ax.fill_betweenx(np.linspace(34, 40, 50), np.interp(np.linspace(34, 40, 50), p1, r1),
                     np.interp(np.linspace(34, 40, 50), p1 - 0.05, r2), color=ORANGE, alpha=0.18,
                     label="Vùng lấy tích phân BD-Rate")
    ax.set_xscale("log")
    ax.set_xlim(340, 3200)
    ax.set_ylim(32.2, 41.3)
    ax.set_xlabel("Bitrate (kbps, thang log)")
    ax.set_ylabel("PSNR-Y (dB)")
    ax.grid(True, ls="--", alpha=0.4)
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Minh họa đường cong RD và cách tính BD-Rate (số liệu minh họa)", fontsize=10)
    save(fig, "f2_4_rd_bdrate.png")


# ---------------------------------------------------------------- Chương 3
def fig_sobel_flow():
    fig, ax = canvas(7.6, 9.8, (0, 100), (0, 128))
    box(ax, 25, 118, 50, 8, "CU luma W×H, QP, bit-depth B, POC", fc="#F5F5F5", ec=GRAY)
    diamond(ax, 50, 107, 46, 9, "POC ≠ POC đã lưu?")
    box(ax, 72, 95, 26, 10, "Tính Ḡ_frame\n(lấy mẫu bước 4)\nlưu vào bộ đệm", fc="#E8F5E9", ec=GREEN, fs=8)
    box(ax, 18, 84, 64, 8, "Tính s_QP, s_content, θ_pixel, θ_flat")
    box(ax, 18, 72, 64, 8, "Sobel 3×3 → G_x, G_y, mag8 = (|G_x|+|G_y|)·0,25·2^(8−B)")
    diamond(ax, 50, 60, 44, 9, "ḡ_CU < θ_flat ?")
    box(ax, 72, 48, 26, 9, "C = {0, 1, 18,\n50, 34}", fc="#FFF3E0", ec=ORANGE, fs=8.5)
    box(ax, 10, 43, 58, 8, "Histogram hướng: mag8 > θ_pixel → mode qua kAngTable", fs=8.5)
    box(ax, 10, 32, 58, 8, "M* = argmax w_m ;  R = w_M* / Σ mag8", fs=8.5)
    diamond(ax, 39, 22, 34, 8, "R ≥ 0,28 ?")
    box(ax, 2, 9.5, 30, 7.5, "C = {0,1,M*,M*±1}", fc="#FFF3E0", ec=ORANGE, fs=8.5)
    box(ax, 46, 9.5, 34, 7.5, "C = {0,1,M*,M*±1,M*±2}", fc="#FFF3E0", ec=ORANGE, fs=8.5)
    box(ax, 12, 0, 76, 6.5, "Hợp nhất ≤ 6 MPM + bù fallback → SATD → full RDO (bỏ vòng mode lẻ)",
        fc="#EDE7F6", ec="#4527A0", fs=8.5)
    arrow(ax, 50, 118, 50, 111.5)
    arrow(ax, 73, 107, 85, 105, "có", tx=0, ty=1.5)
    arrow(ax, 72, 99, 50, 97)
    arrow(ax, 50, 102.5, 50, 92, "không", tx=5.5)
    arrow(ax, 50, 84, 50, 80)
    arrow(ax, 50, 72, 50, 64.5)
    arrow(ax, 72, 60, 85, 57, "có", ty=1.5)
    arrow(ax, 50, 55.5, 39, 51, "không", tx=-6)
    arrow(ax, 39, 43, 39, 40)
    arrow(ax, 39, 32, 39, 26)
    arrow(ax, 22, 22, 17, 17, "có", tx=-3.5)
    arrow(ax, 56, 22, 63, 17, "không", tx=4.5)
    arrow(ax, 17, 9.5, 30, 6.5)
    arrow(ax, 63, 9.5, 55, 6.5)
    arrow(ax, 85, 48, 80, 6.5, rad=-0.12)
    save(fig, "f3_2_sobel_flow.png")


def fig_enccu_flow():
    fig, ax = canvas(7.6, 7.4, (0, 100), (0, 96))
    box(ax, 22, 87, 56, 7, "EncCu::xCompressCU – CU hiện tại", fc="#F5F5F5", ec=GRAY)
    box(ax, 22, 76, 56, 7, "Thử NO_SPLIT (intra RDO) → bestCS")
    diamond(ax, 50, 64, 54, 9, "Mode kế tiếp là split?\n(QT, BT_H, BT_V, TT_H, TT_V)", fs=8)
    diamond(ax, 50, 50, 54, 9, "FastAIQTMT=1, luma,\nđã đánh giá CU này?", fs=8)
    box(ax, 4, 34, 46, 10, "Kiểm tra 16 ≤ W,H ≤ 32 và nằm\ntrọn trong ảnh → extractFeatures\n→ P(NO_SPLIT) từ 12 cây", fc="#E8F5E9", ec=GREEN, fs=8)
    box(ax, 4, 26, 46, 6, "Lưu aiEarlyTerminateNoSplit (1 lần/CU)", fc="#E8F5E9", ec=GREEN, fs=8)
    diamond(ax, 50, 17, 44, 8, "P(NO_SPLIT) ≥ τ (0,60)\nhoặc var = 0 ?", fs=8)
    box(ax, 72, 4, 26, 7, "continue: bỏ qua\nnhánh split", fc="#FFF3E0", ec=ORANGE, fs=8)
    box(ax, 4, 4, 40, 7, "Đệ quy RDO nhánh split\n(như VTM gốc)", fs=8)
    arrow(ax, 50, 87, 50, 83)
    arrow(ax, 50, 76, 50, 68.5)
    arrow(ax, 50, 59.5, 50, 54.5, "có", tx=3)
    arrow(ax, 77, 64, 93, 64, "không → mode khác", ty=2.5)
    arrow(ax, 23, 50, 27, 44, "chưa", tx=-4)
    arrow(ax, 27, 34, 27, 32)
    arrow(ax, 27, 26, 40, 20)
    arrow(ax, 77, 50, 72, 17, "đã có kết quả", tx=10.5, rad=-0.22)
    arrow(ax, 72, 17, 85, 11, "đúng", tx=4)
    arrow(ax, 28, 17, 24, 11, "sai", tx=-3)
    save(fig, "f3_4_enccu_flow.png")


def fig_pipeline():
    fig, ax = canvas(12.2, 3.2, (0, 144), (0, 30))
    items = [
        ("VideoSequences/\n21 chuỗi extra_y4m", "#F5F5F5", GRAY),
        ("extract_dataset.py\nVTM Anchor +\nVTM_DUMP_\nDATASET=1", "#EEF3F8", BLUE),
        ("vvc_cu_dataset.csv\n180.649 bản ghi CU\n(nhãn + pixel)", "#F5F5F5", GRAY),
        ("train_cu_model.py\nlàm sạch, 80.000 mẫu\nGroupShuffleSplit, RF", "#E8F5E9", GREEN),
        ("CuSplitPredictor.h\n12 cây if-else C++\n(107,3 KB)", "#FFF3E0", ORANGE),
        ("build.bat / CMake\nEncoderApp\n(Release, AVX2)", "#EEF3F8", BLUE),
        ("benchmark_sobel.py\n+ bd_rate.py\n→ CSV / Markdown", "#EDE7F6", "#4527A0"),
    ]
    w, gap = 18.0, 2.4
    for i, (t, fc, ec) in enumerate(items):
        x = 1 + i * (w + gap)
        box(ax, x, 7, w, 16, t, fc=fc, ec=ec, fs=7.2)
        if i:
            arrow(ax, x - gap, 15, x, 15)
    save(fig, "f3_3_data_pipeline.png")


# ---------------------------------------------------------------- Chương 4
def fig_ctc_class():
    cls = ["UHD 4K\n3840×2160", "Class A\n2560×1600", "Class B\n1920×1080", "Class E\n1280×720",
           "Class C\n832×480", "Class D\n416×240"]
    ts = [6.73, 9.29, 10.43, 10.21, 6.85, 7.44]
    bd = [0.11, 0.61, 0.53, 0.75, 0.79, 0.97]
    x = np.arange(len(cls))
    fig, ax1 = plt.subplots(figsize=(7.6, 3.8))
    ax1.bar(x, ts, color=BLUE, width=0.55, label="Tiết kiệm thời gian ΔT (%)")
    for xi, v in zip(x, ts):
        ax1.text(xi, v + 0.25, f"{v:.2f}%", ha="center", fontsize=8)
    ax1.set_ylabel("ΔT (%)")
    ax1.set_ylim(0, 13.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cls, fontsize=8)
    ax2 = ax1.twinx()
    ax2.plot(x, bd, "o-", color=ORANGE, label="BD-Rate (%)")
    for xi, v in zip(x, bd):
        ax2.text(xi, v + 0.08, f"+{v:.2f}%", ha="center", fontsize=7.5, color=ORANGE,
                 bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.6))
    ax2.set_ylabel("BD-Rate (%)")
    ax2.set_ylim(0, 2.3)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper right")
    ax1.grid(axis="y", ls="--", alpha=0.4)
    ax1.set_title("Hiệu năng theo lớp độ phân giải: 18 chuỗi Modified CTC + 2 chuỗi UHD 4K", fontsize=10)
    save(fig, "f4_2_ctc_class.png")


def fig_ablation():
    cfg = ["Chỉ Sobel", "Chỉ AI (τ=0,60)", "Hybrid (τ=0,60)"]
    ts = [4.07, 4.15, 8.41]
    bd = [0.64, 0.18, 0.96]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.2))
    axes[0].bar(cfg, ts, color=[GREEN, ORANGE, BLUE], width=0.55)
    for i, v in enumerate(ts):
        axes[0].text(i, v + 0.15, f"{v:.2f}%", ha="center", fontsize=8.5)
    axes[0].axhline(4.07 + 4.15, ls=":", color=RED)
    axes[0].text(-0.35, 8.45, "tổng 2 module: 8,22%", color=RED, fontsize=7.5)
    axes[0].set_ylabel("ΔT (%)")
    axes[0].set_ylim(0, 10.5)
    axes[0].set_title("(a) Tiết kiệm thời gian", fontsize=10)
    axes[1].bar(cfg, bd, color=[GREEN, ORANGE, BLUE], width=0.55)
    for i, v in enumerate(bd):
        axes[1].text(i, v + 0.02, f"+{v:.2f}%", ha="center", fontsize=8.5)
    axes[1].set_ylabel("BD-Rate (%)")
    axes[1].set_ylim(0, 1.25)
    axes[1].set_title("(b) Tổn hao BD-Rate", fontsize=10)
    for a in axes:
        a.tick_params(axis="x", labelsize=8)
        a.grid(axis="y", ls="--", alpha=0.4)
    save(fig, "f4_3_ablation.png")


def fig_threshold_tradeoff():
    tau = [0.70, 0.65, 0.60, 0.55, 0.50]
    ts = [5.69, 6.38, 8.41, 9.65, 13.16]
    bd = [0.83, 0.75, 0.96, 1.11, 1.39]
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(ts, bd, "o-", color=BLUE)
    offs = [(-6, 8), (6, -12), (8, -14), (6, 7), (-46, -4)]
    for (t, x, y), (ox, oy) in zip(zip(tau, ts, bd), offs):
        ax.annotate(f"τ = {t:.2f}".replace(".", ","), (x, y), textcoords="offset points",
                    xytext=(ox, oy), fontsize=8.5,
                    fontweight="bold" if t == 0.60 else "normal", color=RED if t == 0.60 else "black")
    ax.plot([8.41], [0.96], "o", ms=10, mfc="none", mec=RED, mew=1.6)
    ax.axhline(1.0, ls="--", color=GRAY, lw=0.9)
    ax.text(5.3, 1.02, "ngưỡng BD-Rate 1%", fontsize=7.5, color=GRAY)
    ax.set_xlim(5.0, 14.0)
    ax.set_ylim(0.65, 1.48)
    ax.set_xlabel("Tiết kiệm thời gian ΔT (%)")
    ax.set_ylabel("BD-Rate (%)")
    ax.grid(True, ls="--", alpha=0.4)
    ax.set_title("Đánh đổi tốc độ – hiệu quả nén theo ngưỡng τ (Hybrid, 6 chuỗi)", fontsize=10)
    save(fig, "f4_4_threshold_tradeoff.png")


def fig_b1():
    seq = ["Traffic\n2560×1600", "Cactus\n1920×1080", "FourPeople\n1280×720", "BQMall\n832×480",
           "BasketballDrill\n832×480", "BQSquare\n416×240"]
    mean = [10.19, 11.13, 9.86, 9.33, 9.67, 8.00]
    std = [0.53, 0.61, 0.23, 1.22, 0.94, 0.45]
    bd = [0.64, 0.62, 0.78, 0.74, 1.33, 1.79]
    x = np.arange(len(seq))
    fig, ax1 = plt.subplots(figsize=(7.8, 3.6))
    ax1.bar(x, mean, yerr=std, capsize=4, color=BLUE, width=0.55, label="ΔT trung bình ± độ lệch chuẩn (5 lần lặp)")
    for xi, v, s in zip(x, mean, std):
        ax1.text(xi, v + s + 0.25, f"{v:.2f}%", ha="center", fontsize=8)
    ax1.axhline(9.69, ls="--", color=RED, lw=1)
    ax1.text(5.35, 9.85, "TB 9,69%", color=RED, fontsize=8, ha="right")
    ax1.set_ylim(0, 15)
    ax1.set_ylabel("ΔT (%)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(seq, fontsize=7.8)
    ax2 = ax1.twinx()
    ax2.plot(x, bd, "s-", color=ORANGE, label="BD-Rate (%)")
    ax2.set_ylim(0, 2.4)
    ax2.set_ylabel("BD-Rate (%)")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, fontsize=7.8, loc="upper left")
    ax1.grid(axis="y", ls="--", alpha=0.4)
    ax1.set_title("Kiểm chứng đa frame (16 frame, ghim lõi, 5 lần lặp)", fontsize=10)
    save(fig, "f4_5_b1_multiframe.png")


def fig_b3():
    qps = [22, 27, 32, 37]
    data = {
        "Mobcal_QCIF (4 frame)": [0.2192, 0.1816, 0.1670, 0.1859],
        "Vidyo1_QCIF (4 frame)": [0.7018, 0.8326, 0.9369, 1.1202],
        "BQSquare 416×240 (4 frame)": [0.7026, 0.8777, 1.0713, 1.2620],
        "FourPeople 1280×720 (2 frame)": [1.1492, 1.4724, 1.7857, 2.1082],
    }
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    w = 0.2
    colors = [GRAY, GREEN, ORANGE, BLUE]
    for i, (k, v) in enumerate(data.items()):
        ax.bar(np.arange(4) + (i - 1.5) * w, v, w, label=k, color=colors[i])
    ax.set_xticks(np.arange(4))
    ax.set_xticklabels([f"QP {q}" for q in qps])
    ax.set_ylabel("Overhead Sobel + RF (% thời gian user)")
    ax.legend(fontsize=7.8)
    ax.grid(axis="y", ls="--", alpha=0.4)
    ax.set_title("Chi phí thực thi của hai module (đo profiling, ghim 1 lõi)", fontsize=10)
    save(fig, "f4_6_b3_overhead.png")


def copy_paper_figs():
    for name in ["fig1_architecture.png", "fig2_rf_analysis.png", "fig3_benchmark_34seq.png"]:
        src = PAPER_FIG / name
        if src.exists():
            shutil.copy2(src, FIG / name)
            print("  -> copied", name)


if __name__ == "__main__":
    print("Generating thesis figures into", FIG)
    fig_hybrid_encoder()
    fig_qtmt()
    fig_intra_modes()
    fig_bdrate()
    fig_sobel_flow()
    fig_enccu_flow()
    fig_pipeline()
    fig_ctc_class()
    fig_ablation()
    fig_threshold_tradeoff()
    fig_b1()
    fig_b3()
    copy_paper_figs()
    print("Done.")
