#!/usr/bin/env python3
"""
Generate IEEE Conference paper assets (figures, LaTeX Table III injection,
and bilingual IEEE 2-column DOCX files) from verified VTM 23.0 benchmark data.
"""

from pathlib import Path
import re
import zipfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = Path(r"E:\VVCSoftware_VTM")
CSV_PATH = BASE_DIR / "data" / "paper_review" / "benchmark_34seq_w1.csv"
PAPER_DIR = BASE_DIR / "document" / "paper"
FIG_DIR = PAPER_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Exact Verified Project Data Constants
# ---------------------------------------------------------------------------
FEATURE_IMPORTANCES = [
    ("std_val", 0.2844),
    ("var_val", 0.2649),
    ("total_grad", 0.1721),
    ("quad_var", 0.0680),
    ("qp", 0.0587),
    ("mean_gx", 0.0572),
    ("mean_gy", 0.0260),
    ("grad_ratio", 0.0213),
]

THRESH_SWEEP = [
    (0.50, 95.67, 77.17, 52.65, 14.83),
    (0.55, 96.54, 79.48, 48.21, 13.19),
    (0.60, 97.42, 82.70, 44.36, 11.66),
    (0.65, 98.58, 88.46, 39.20, 9.64),
    (0.70, 99.17, 91.89, 33.86, 8.01),
    (0.75, 99.35, 92.58, 29.38, 6.90),
    (0.80, 99.46, 93.05, 26.08, 6.09),
    (0.85, 99.77, 96.15, 20.33, 4.60),
]

REFERENCES = [
    "[1] B. Bross, Y.-K. Wang, Y. Ye, S. Liu, J. Chen, G. J. Sullivan, and J.-R. Ohm, \"Overview of the Versatile Video Coding (VVC) Standard and Its Applications,\" IEEE Trans. Circuits Syst. Video Technol., vol. 31, no. 10, pp. 3736-3764, Oct. 2021.",
    "[2] F. Bossen, J. Boyce, K. Suehring, X. Li, and V. Seregin, \"VTM Common Test Conditions and Software Reference Configurations for SDR Video,\" JVET-T2010, Oct. 2020.",
    "[3] Joint Video Experts Team (JVET), \"VVC Test Model (VTM) Reference Software, Version 23.0,\" Tag VTM-23.0 (commit 8fc967501), 2024. [Online]. Available: https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM",
    "[4] H. Yang, L. Shen, X. Dong, Q. Ding, P. An, and G. Jiang, \"Low-Complexity CTU Partition Structure Decision and Fast Intra Mode Decision for Versatile Video Coding,\" IEEE Trans. Circuits Syst. Video Technol., vol. 30, no. 6, pp. 1668-1682, Jun. 2020.",
    "[5] M. Jamali and S. Coulombe, \"Fast HEVC Intra Mode Decision Based on RDO Cost Prediction,\" IEEE Trans. Broadcast., vol. 65, no. 1, pp. 109-122, Mar. 2019.",
    "[6] T. Fu, H. Zhang, F. Mu, and H. Chen, \"Fast CU Partitioning Algorithm for H.266/VVC Intra-Frame Coding,\" in Proc. IEEE ICME, Jul. 2019, pp. 55-60.",
    "[7] A. Tissier, W. Hamidouche, J. Vanne, F. Galpin, and D. Ménard, \"CNN Oriented Complexity Reduction of VVC Intra Encoder,\" in Proc. IEEE ICIP, Oct. 2020, pp. 3139-3143.",
    "[8] M. Saldanha, G. Sanchez, C. Marcon, and L. Agostini, \"Configurable Fast Block Partitioning for VVC Intra Coding Using Light Gradient Boosting Machine,\" IEEE Trans. Circuits Syst. Video Technol., vol. 32, no. 6, pp. 3947-3960, Jun. 2022.",
    "[9] S.-H. Park and J.-W. Kang, \"Context-Based Ternary Tree Decision Method in Versatile Video Coding for Fast Intra Coding,\" IEEE Access, vol. 7, pp. 172597-172605, 2019.",
    "[10] L. Breiman, \"Random Forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, Oct. 2001.",
    "[11] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" J. Mach. Learn. Res., vol. 12, pp. 2825-2830, 2011.",
    "[12] G. Bjontegaard, \"Calculation of Average PSNR Differences Between RD-Curves,\" ITU-T VCEG-M33, Apr. 2001.",
    "[13] A. Tissier, W. Hamidouche, S. Belhadj Dit Mdalsi, J. Vanne, F. Galpin, and D. Ménard, \"Machine Learning Based Efficient QT-MTT Partitioning Scheme for VVC Intra Encoders,\" IEEE Trans. Circuits Syst. Video Technol., vol. 33, no. 8, pp. 4279-4293, Aug. 2023.",
    "[14] A. Feng, K. Liu, D. Liu, L. Li, and F. Wu, \"Partition Map Prediction for Fast Block Partitioning in VVC Intra-Frame Coding,\" IEEE Trans. Image Process., vol. 32, pp. 2237-2251, 2023.",
    "[15] Y. Song, S. Cheng, M. Wang, and X. Peng, \"Fast CU Partition for VVC Intra-Frame Coding via Texture Complexity,\" IEEE Signal Process. Lett., vol. 31, pp. 959-963, 2024.",
]

SEQUENCE_DISPLAY_NAMES = {
    "S13": "BQSquare_416x240_60",
    "S14": "BlowingBubbles_416x240_50",
    "S15": "RaceHorses_416x240_30",
    "foreman_cif": "Foreman_352x288_30",
}


def format_sequence_name(raw_seq: str) -> str:
    stem = raw_seq.replace(".yuv", "")
    return SEQUENCE_DISPLAY_NAMES.get(stem, stem)


def sort_benchmark_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["DisplayName"] = out["Sequence"].apply(format_sequence_name)
    out["_sort_key"] = out["DisplayName"].str.lower()
    out = out.sort_values("_sort_key", kind="mergesort").drop(columns=["_sort_key"]).reset_index(drop=True)
    return out


def classify_resolution(res_str: str) -> str:
    if res_str == "416x240":
        return "Class D"
    if res_str == "352x288":
        return "Class CIF"
    if res_str == "176x144":
        return "Class QCIF"
    return res_str


# ---------------------------------------------------------------------------
# 2. Figure Generation (Vector PDF + Vector SVG + 300 DPI PNG)
# ---------------------------------------------------------------------------
def configure_matplotlib():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "font.size": 10,
        "axes.titlesize": 10.5,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8.5,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def generate_fig1_architecture():
    fig, ax = plt.subplots(figsize=(6.8, 3.95))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.9)
    ax.axis("off")

    pad = 0.08

    def draw_box(x, y, w, h, title, body, fc="#F4F7FA", ec="#1F4E79", lw=1.4, title_color="#1F4E79"):
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad={pad},rounding_size=0.14",
            facecolor=fc, edgecolor=ec, linewidth=lw
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="top",
                fontsize=9.4, fontweight="bold", color=title_color)
        if body:
            ax.text(x + w / 2, y + h - 0.45, body, ha="center", va="top",
                    fontsize=8.0, color="#222222", linespacing=1.30)

    def arrow(x1, y1, x2, y2, label=""):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.30",
                            color="#333333", lw=1.3, shrinkA=0, shrinkB=0)
        )
        if label:
            ax.text((x1 + x2) / 2 + 0.10, (y1 + y2) / 2, label,
                    fontsize=7.8, color="#444444", va="center")

    # Top CLI / Config block (visual y: 4.67 .. 5.73)
    draw_box(
        0.5, 4.75, 9.0, 0.90,
        "VTM 23.0 EncApp / EncAppCfg / EncCfg",
        r"10-bit YUV Input ($\mathrm{QP} \in \{22, 27, 32, 37\}$)   |   Flags: --FastSobelIntra, --FastAIQTMT, --FastAIQTMTThresh=0.60",
        fc="#EBF2F7", ec="#1F4E79"
    )

    # Left: Sobel Intra Module (visual y: 1.87 .. 4.23)
    draw_box(
        0.5, 1.95, 4.2, 2.20,
        "Stage 1: Sobel Intra Pruning (IntraSearch.cpp)",
        "1) Thread-safe POC Cache $\\rightarrow$ Frame Avg Grad\n"
        "2) $3\\times 3$ Sobel $G_x, G_y$ + 10-bit Scale ($s_{\\mathrm{bd}}=0.25$)\n"
        "3) Dynamic Flat Gate: $\\{0, 1, 18, 50, 34\\}$\n"
        "4) Tangent Map kAngTable[17] $\\rightarrow R \\geq 0.28$: 3/5 modes\n"
        "5) Merge up to 6 MPMs; Skip 2nd Odd-Mode SATD",
        fc="#EEF7F2", ec="#2E7D32", title_color="#1B5E20"
    )

    # Right: RF QTMT Module (visual y: 1.87 .. 4.23)
    draw_box(
        5.3, 1.95, 4.2, 2.20,
        "Stage 2: AI QTMT Early Exit (EncCu.cpp)",
        "1) Dual-Tree & Boundary Guard ($16 \\leq W, H \\leq 32$)\n"
        "2) Single-Pass Cache: aiSplitEvaluated\n"
        "3) 16 Spatial + Gradient + Quadrant Features\n"
        "4) CuSplitPredictor.h: 12-Tree RF (max_depth=6)\n"
        "5) Asymmetric Gate $P$(NO_SPLIT) $\\geq 0.60 \\rightarrow$ Exit",
        fc="#FFF6EB", ec="#B45309", title_color="#92400E"
    )

    # Bottom: RDO + Decoder-Compliant Output (visual y: 0.22 .. 1.38)
    draw_box(
        0.5, 0.30, 9.0, 1.00,
        "VTM 23.0 RDO & Standard Bitstream Output (DecoderApp Compliant)",
        "Pruned Intra RDO + Pruned MTT Search  |  Bit-exact Anchor Parity when Flags=0",
        fc="#F3F4F6", ec="#374151", title_color="#111827"
    )

    arrow(2.6, 4.75 - pad, 2.6, 4.15 + pad, "FastSobelIntra=1")
    arrow(7.4, 4.75 - pad, 7.4, 4.15 + pad, "FastAIQTMT=1")
    arrow(2.6, 1.95 - pad, 2.6, 1.30 + pad, "Pruned RMD Set")
    arrow(7.4, 1.95 - pad, 7.4, 1.30 + pad, "NO_SPLIT / SPLIT")
    # Horizontal coordination arrow
    ax.annotate(
        "", xy=(5.3 - pad, 3.05), xytext=(4.7 + pad, 3.05),
        arrowprops=dict(arrowstyle="<->,head_width=0.18,head_length=0.22",
                        color="#6B7280", lw=1.2, ls="--", shrinkA=0, shrinkB=0)
    )

    fig.tight_layout(pad=0.3)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(FIG_DIR / f"fig1_architecture.{ext}", bbox_inches="tight")
    plt.close(fig)


def generate_fig2_rf_analysis():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.0))

    # Panel (a): Feature Importance
    feats = [f[0] for f in reversed(FEATURE_IMPORTANCES)]
    vals = [f[1] * 100 for f in reversed(FEATURE_IMPORTANCES)]
    colors = ["#9CA3AF"] * 5 + ["#1F4E79"] * 3
    bars = ax1.barh(feats, vals, color=colors, edgecolor="#1F2937", linewidth=0.6)
    ax1.set_xlabel("Importance (%)")
    ax1.set_title("(a) Random Forest Top-8 Feature Importance")
    ax1.set_xlim(0, 33)
    ax1.grid(axis="x", linestyle="--", alpha=0.45)
    for bar, v in zip(bars, vals):
        ax1.text(v + 0.6, bar.get_y() + bar.get_height() / 2,
                 f"{v:.2f}%", va="center", fontsize=8.2)

    # Panel (b): Asymmetric Threshold Sweep
    tau = [r[0] for r in THRESH_SWEEP]
    split_rec = [r[1] for r in THRESH_SWEEP]
    ns_prec = [r[2] for r in THRESH_SWEEP]
    pred_ns = [r[4] for r in THRESH_SWEEP]

    ax2.plot(tau, split_rec, marker="o", ms=4.5, lw=1.8, color="#1F4E79", label="SPLIT Recall (%)")
    ax2.plot(tau, ns_prec, marker="s", ms=4.2, lw=1.8, color="#2E7D32", label="NO_SPLIT Precision (%)")
    ax2.plot(tau, pred_ns, marker="^", ms=4.5, lw=1.8, color="#B45309", ls="--", label="Pred. NO_SPLIT (%)")
    ax2.axvline(0.60, color="#DC2626", ls=":", lw=1.6)
    ax2.annotate(
        r"Selected $\tau = 0.60$" + "\n(97.42% SPLIT Rec.,\n82.70% Prec.)",
        xy=(0.60, 82.70), xytext=(0.635, 65.5),
        fontsize=7.8, color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec="#DC2626", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.0)
    )
    ax2.set_xlabel(r"NO_SPLIT Probability Threshold ($\tau$)")
    ax2.set_ylabel("Percentage (%)")
    ax2.set_title(r"(b) Threshold Calibration ($N_{\mathrm{val}}=10{,}160$)")
    ax2.set_ylim(0, 105)
    ax2.set_xlim(0.48, 0.87)
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.legend(loc="center right", bbox_to_anchor=(0.99, 0.39), frameon=True, facecolor="white", framealpha=0.92)

    fig.tight_layout(w_pad=2.0)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(FIG_DIR / f"fig2_rf_analysis.{ext}", bbox_inches="tight")
    plt.close(fig)


def generate_fig3_benchmark(df: pd.DataFrame):
    df = df.copy()
    df["Class"] = df["Resolution"].apply(classify_resolution)

    # Compute exact class & QP time savings from CSV
    cls_order = ["Class D", "Class CIF", "Class QCIF"]
    cls_ts = []
    for c in cls_order:
        sub = df[df["Class"] == c]
        cls_ts.append(sub["Time_Saving_Pct"].mean())

    qps = [22, 27, 32, 37]
    qp_ts = []
    for q in qps:
        a_sum = df[f"Anchor_T_Q{q}"].sum()
        f_sum = df[f"Fast_T_Q{q}"].sum()
        qp_ts.append((a_sum - f_sum) / a_sum * 100.0)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.2))

    # Panel (a): Grouped Class + QP Time Saving Bars
    labels = ["Class D\n(14)", "CIF\n(9)", "QCIF\n(11)", "QP 22", "QP 27", "QP 32", "QP 37"]
    values = cls_ts + qp_ts
    colors = ["#1F4E79", "#2B6CB0", "#4A90E2", "#D97706", "#B45309", "#B45309", "#F59E0B"]
    x = np.arange(len(labels))
    bars = ax1.bar(x, values, color=colors, edgecolor="#1F2937", linewidth=0.6, width=0.64)
    ax1.axvline(2.5, color="#6B7280", ls="--", lw=1.0)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=7.8)
    ax1.set_ylabel("Time Saving (%)")
    ax1.set_title("(a) Time Saving by Resolution Class & QP")
    ax1.set_ylim(0, max(values) * 1.25)
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    for bar, v in zip(bars, values):
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 0.25, f"{v:.2f}%",
                 ha="center", va="bottom", fontsize=7.6)

    # Panel (b): 34-sequence Scatter (Time Saving vs BD-Rate)
    markers = {"Class D": "o", "Class CIF": "s", "Class QCIF": "^"}
    palette = {"Class D": "#1F4E79", "Class CIF": "#2E7D32", "Class QCIF": "#B45309"}
    for c in cls_order:
        sub = df[df["Class"] == c]
        ax2.scatter(sub["Time_Saving_Pct"], sub["BD_Rate_Pct"],
                    marker=markers[c], color=palette[c], s=36, alpha=0.88,
                    edgecolors="#111827", linewidths=0.5, label=c)

    mean_ts = df["Time_Saving_Pct"].mean()
    mean_bdr = df["BD_Rate_Pct"].mean()
    ax2.axvline(mean_ts, color="#4B5563", ls="--", lw=1.1, label=f"Mean TS ({mean_ts:.2f}%)")
    ax2.axhline(mean_bdr, color="#DC2626", ls=":", lw=1.2, label=f"Mean BD-Rate ({mean_bdr:.2f}%)")

    # Annotate top sequence in an empty whitespace region to avoid overlapping scatter points
    top_row = df.loc[df["Time_Saving_Pct"].idxmax()]
    short_name = format_sequence_name(top_row["Sequence"]).split("_")[0]
    ax2.annotate(
        f"{short_name}\n({top_row['Time_Saving_Pct']:.2f}%, {top_row['BD_Rate_Pct']:+.2f}%)",
        xy=(top_row["Time_Saving_Pct"], top_row["BD_Rate_Pct"]),
        xytext=(8.6, 0.22),
        ha="center", va="center",
        fontsize=7.3,
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#6B7280", alpha=0.92, lw=0.7),
        arrowprops=dict(arrowstyle="->", color="#111827", lw=0.9, shrinkA=2, shrinkB=4)
    )

    x_min = min(-0.5, df["Time_Saving_Pct"].min() - 1.0)
    x_max = max(13.0, df["Time_Saving_Pct"].max() + 1.5)
    y_min = min(-0.4, df["BD_Rate_Pct"].min() - 0.15)
    y_max = max(2.12, df["BD_Rate_Pct"].max() + 0.43)
    ax2.set_xlim(x_min, x_max)
    ax2.set_ylim(y_min, y_max)
    ax2.set_xlabel("Encoding Time Saving (%)")
    ax2.set_ylabel("BD-Rate (%)")
    ax2.set_title("(b) RD Trade-Off Across 34 Sequences")
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.legend(
        loc="upper left", fontsize=6.8, frameon=True, facecolor="white", framealpha=0.92,
        handlelength=1.5, handletextpad=0.4, borderpad=0.3, labelspacing=0.25
    )

    fig.tight_layout(w_pad=1.8)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(FIG_DIR / f"fig3_benchmark_34seq.{ext}", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 3. Inject Exact 34-Row Table III into LaTeX Sources
# ---------------------------------------------------------------------------
def build_latex_table3_rows(df: pd.DataFrame, lang: str) -> str:
    lines = []
    for _, r in df.iterrows():
        seq_tex = format_sequence_name(r["Sequence"]).replace("_", r"\_")
        cls = classify_resolution(r["Resolution"]).replace("Class ", "")
        res_lbl = f"{cls} ({r['Resolution'].replace('x', r'$\times$')})"
        ts_val = r["Time_Saving_Pct"]
        ts_str = f"{ts_val:+.2f}".replace("+", "$+$").replace("-", "$-$")
        bdr_str = f"{r['BD_Rate_Pct']:+.2f}".replace("+", "$+$").replace("-", "$-$")
        bdp_str = f"{r['BD_PSNR_dB']:+.3f}".replace("+", "$+$").replace("-", "$-$")
        lines.append(
            f"{seq_tex} & {res_lbl} & {r['Anchor_Time_s']:.2f} & {r['Fast_Time_s']:.2f} "
            f"& {ts_str} & {r['Speedup_Ratio']:.2f}$\\times$ & {bdr_str} & {bdp_str} \\\\"
        )
    avg_label = r"\textbf{Average (34 Sequences)}" if lang == "en" else r"\textbf{Overall Mean (34 sequences)}"
    a_avg = df["Anchor_Time_s"].mean()
    f_avg = df["Fast_Time_s"].mean()
    ts_avg = df["Time_Saving_Pct"].mean()
    sp_avg = df["Speedup_Ratio"].mean()
    bdr_avg = df["BD_Rate_Pct"].mean()
    bdp_avg = df["BD_PSNR_dB"].mean()
    ts_sign = r"$\boldsymbol{+}$" if ts_avg >= 0 else r"$\boldsymbol{-}$"
    bdr_sign = r"$\boldsymbol{+}$" if bdr_avg >= 0 else r"$\boldsymbol{-}$"
    bdp_sign = r"$\boldsymbol{+}$" if bdp_avg >= 0 else r"$\boldsymbol{-}$"
    lines.append(r"\midrule")
    lines.append(
        f"{avg_label} & --- & \\textbf{{{a_avg:.2f}}} & \\textbf{{{f_avg:.2f}}} "
        f"& {ts_sign}\\textbf{{{abs(ts_avg):.2f}}} & \\textbf{{{sp_avg:.2f}}}$\\boldsymbol{{\\times}}$ "
        f"& {bdr_sign}\\textbf{{{abs(bdr_avg):.2f}}} & {bdp_sign}\\textbf{{{abs(bdp_avg):.3f}}} \\\\"
    )
    return "\n".join(lines)


def inject_table3_into_tex(tex_path: Path, df: pd.DataFrame, lang: str):
    text = tex_path.read_text(encoding="utf-8")
    rows_tex = build_latex_table3_rows(df, lang)
    pattern = re.compile(r"% BEGIN_TABLE3.*?% END_TABLE3", re.DOTALL)
    replacement = f"% BEGIN_TABLE3\n{rows_tex}\n% END_TABLE3"
    new_text, count = pattern.subn(lambda _m: replacement, text)
    if count != 1:
        raise RuntimeError(f"Expected 1 Table3 block in {tex_path}, found {count}")
    tex_path.write_text(new_text, encoding="utf-8")


def inject_fig3b_coords_into_tex(tex_path: Path, df: pd.DataFrame):
    work = df.copy()
    work["Class"] = work["Resolution"].apply(classify_resolution)
    styles = [
        ("Class D", "mark=*, mark size=1.7pt, blue!65!black"),
        ("Class CIF", "mark=square*, mark size=1.6pt, green!50!black"),
        ("Class QCIF", "mark=triangle*, mark size=1.9pt, orange!75!black"),
    ]
    blocks = []
    for cls_name, style in styles:
        sub = work[work["Class"] == cls_name]
        coords = " ".join(f"({r['Time_Saving_Pct']:.2f},{r['BD_Rate_Pct']:.2f})" for _, r in sub.iterrows())
        blocks.append(f"\\addplot+[only marks, {style}] coordinates {{{coords}}};\n\\addlegendentry{{{cls_name}}}")
    body = "\n".join(blocks)
    text = tex_path.read_text(encoding="utf-8")
    pattern = re.compile(r"% BEGIN_FIG3B_COORDS.*?% END_FIG3B_COORDS", re.DOTALL)
    replacement = f"% BEGIN_FIG3B_COORDS\n{body}\n% END_FIG3B_COORDS"
    new_text, count = pattern.subn(lambda _m: replacement, text)
    if count != 1:
        raise RuntimeError(f"Expected 1 Fig3b block in {tex_path}, found {count}")
    tex_path.write_text(new_text, encoding="utf-8")


def build_overleaf_zips():
    bundles = [
        (PAPER_DIR / "paper_en.tex", PAPER_DIR / "overleaf_paper_en.zip"),
        (PAPER_DIR / "paper_vi.tex", PAPER_DIR / "overleaf_paper_vi.zip"),
    ]
    figs = [
        "figures/fig1_architecture.pdf",
        "figures/fig2_rf_analysis.pdf",
        "figures/fig3_benchmark_34seq.pdf",
    ]
    for tex_src, zip_out in bundles:
        with zipfile.ZipFile(zip_out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(tex_src, arcname="main.tex")
            zf.write(PAPER_DIR / "references.bib", arcname="references.bib")
            for fg in figs:
                zf.write(PAPER_DIR / fg, arcname=fg)


# ---------------------------------------------------------------------------
# 4. IEEE 2-Column DOCX Helpers & Builders
# ---------------------------------------------------------------------------
def set_section_columns(section, num_cols: int, space_twips: int = 360):
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(num_cols))
    cols.set(qn("w:space"), str(space_twips))


def configure_ieee_page(section, num_cols: int = 1):
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.625)
    section.right_margin = Inches(0.625)
    set_section_columns(section, num_cols, 360)


def add_continuous_section(doc: Document, num_cols: int):
    sec = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_ieee_page(sec, num_cols)
    return sec


def style_cell_borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for side, val in [("top", top), ("bottom", bottom), ("left", "none"), ("right", "none")]:
        el = OxmlElement(f"w:{side}")
        if val in (None, "none"):
            el.set(qn("w:val"), "none")
        else:
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(val))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "000000")
        borders.append(el)
    tcPr.append(borders)


def add_ieee_table(doc: Document, headers, rows, col_widths=None, font_pt=8.0, bold_last_row=False):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    all_rows = [headers] + rows
    for r_idx, row_data in enumerate(all_rows):
        row = table.rows[r_idx]
        is_header = r_idx == 0
        is_last = r_idx == len(all_rows) - 1
        top_b = 12 if is_header else (6 if (bold_last_row and is_last) else None)
        bot_b = 6 if is_header else (12 if is_last else None)

        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            if col_widths:
                cell.width = Inches(col_widths[c_idx])
            style_cell_borders(cell, top=top_b, bottom=bot_b)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(font_pt)
            if is_header or (bold_last_row and is_last):
                run.bold = True
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(4)
    return table


def add_heading_1(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text.upper())
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True


def add_heading_2(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True


def add_body_para(doc: Document, text: str, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.08
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.15)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    return p


def add_equation(doc: Document, eq_text: str, eq_num: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(f"{eq_text}      ({eq_num})")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(9.5)
    r1.italic = True


def add_figure_block(doc: Document, img_path: Path, width_in: float, caption: str):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    r = p_cap.add_run(caption)
    r.font.name = "Times New Roman"
    r.font.size = Pt(8.5)


def add_table_caption(doc: Document, title: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.font.name = "Times New Roman"
    r.font.size = Pt(8.5)
    r.bold = True


def build_docx(df: pd.DataFrame, lang: str, out_path: Path):
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)

    # Section 0: 1-Column Title + Author
    configure_ieee_page(doc.sections[0], num_cols=1)

    if lang == "en":
        title_txt = "A Hybrid Sobel Gradient and Random Forest Fast Intra Coding Framework for VVC Reference Software VTM 23.0"
        author_l1 = "Vo Quang Hung"
        author_l2 = "Faculty of Information Technology, University of Information Technology, Vietnam National University Ho Chi Minh City (VNU-HCM), Ho Chi Minh City, Vietnam"
        author_l3 = "Email: 23520583@gm.uit.edu.vn"
        author_l4 = "Advisor: Vo Phuong Binh (Email: binhvp@uit.edu.vn)"
    else:
        title_txt = "Framework Mã hóa All-Intra Nhanh Kết hợp Sobel Gradient và Random Forest cho Reference Software VVC VTM 23.0"
        author_l1 = "Võ Quang Hưng"
        author_l2 = "Khoa Công nghệ Thông tin, Trường Đại học Công nghệ Thông tin – Đại học Quốc gia TP. Hồ Chí Minh"
        author_l3 = "Email: 23520583@gm.uit.edu.vn"
        author_l4 = "Giảng viên hướng dẫn: Võ Phương Bình (Email: binhvp@uit.edu.vn)"

    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(0)
    p_t.paragraph_format.space_after = Pt(8)
    rt = p_t.add_run(title_txt)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(22)
    rt.bold = True

    for line, sz, it in [(author_l1, 11, False), (author_l2, 9.5, True), (author_l3, 9.5, False), (author_l4, 9.5, True)]:
        pa = doc.add_paragraph()
        pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pa.paragraph_format.space_before = Pt(0)
        pa.paragraph_format.space_after = Pt(2)
        ra = pa.add_run(line)
        ra.font.name = "Times New Roman"
        ra.font.size = Pt(sz)
        ra.italic = it

    # Section 1: 2-Column Body
    add_continuous_section(doc, num_cols=2)

    if lang == "en":
        p_abs = doc.add_paragraph()
        p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_abs.paragraph_format.space_before = Pt(6)
        p_abs.paragraph_format.space_after = Pt(4)
        r_al = p_abs.add_run("Abstract—")
        r_al.font.name = "Times New Roman"; r_al.font.size = Pt(9); r_al.bold = True; r_al.italic = True
        r_ab = p_abs.add_run(
            "The Versatile Video Coding (VVC/H.266) standard introduces a flexible Quad-Tree with Nested Multi-Type Tree (QTMT) "
            "block partitioning scheme alongside 67 intra prediction modes, achieving substantial compression gains over HEVC at the "
            "expense of severe encoding complexity. This paper presents a unified, decoder-compliant fast All-Intra optimization framework "
            "integrated directly into the VVC Test Model reference software VTM 23.0. First, a bit-depth- and content-adaptive 3×3 Sobel "
            "directional gradient module prunes the angular intra mode search space in IntraSearch while preserving Most Probable Modes "
            "(MPMs) and eliminating redundant SATD refinement passes. Second, a leakage-free multi-QP Random Forest (RF) classifier trained "
            "on 80,000 balanced sub-CTU samples (16×16 to 32×32 across QP ∈ {22, 27, 32, 37}) from 21 disjoint training sequences performs early NO_SPLIT termination in EncCu "
            "using a zero-dependency C++ header model and an asymmetric confidence threshold (τ = 0.60). Evaluated under single-worker execution (workers=1) across 34 standard video "
            "sequences (Class D, CIF, and QCIF) at four QPs under VTM 23.0 All-Intra configuration, the hybrid framework reduces encoding CPU "
            "time by an average of +5.96% (1.06x speedup, up to +11.51% on BigBuckBunny_352x288_24) with only +0.70% BD-Rate overhead (-0.052 dB BD-PSNR). "
            "Furthermore, evaluation on a Modified CTC Subset (18 unseen sequences, Class A-E, 1-frame sampled) achieves +8.81% average time saving "
            "(1.10x speedup, up to +14.98%) at +0.73% BD-Rate (-0.042 dB BD-PSNR), while two UHD 4K sequences (3840x2160) yield +6.73% "
            "time saving at +0.11% BD-Rate, guaranteeing bit-exact anchor parity when disabled via runtime flags."
        )
        r_ab.font.name = "Times New Roman"; r_ab.font.size = Pt(9); r_ab.bold = True

        p_kw = doc.add_paragraph()
        p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_kw.paragraph_format.space_after = Pt(6)
        r_kl = p_kw.add_run("Index Terms—")
        r_kl.font.name = "Times New Roman"; r_kl.font.size = Pt(9); r_kl.bold = True; r_kl.italic = True
        r_kb = p_kw.add_run("Versatile Video Coding (VVC), VTM 23.0, All-Intra coding, Sobel edge detection, QTMT partitioning, Random Forest, fast intra coding.")
        r_kb.font.name = "Times New Roman"; r_kb.font.size = Pt(9); r_kb.bold = True

        add_heading_1(doc, "I. Introduction")
        add_body_para(doc, "The Joint Video Experts Team (JVET) finalized the Versatile Video Coding (VVC/H.266) standard to support ultra-high-definition, high-dynamic-range, and bandwidth-constrained streaming applications [1]. Compared with High Efficiency Video Coding (HEVC), VVC achieves roughly 30%-50% bitrate savings at equivalent visual quality [1], [2]. However, this coding gain incurs an order-of-magnitude increase in computational complexity, particularly in All-Intra (AI) configurations [3].")
        add_body_para(doc, "Two algorithmic innovations dominate VVC All-Intra encoder complexity: (1) expansion from 35 HEVC intra modes to 67 intra modes (Planar 0, DC 1, and 65 angular modes 2-66) with MRL and ISP [1], and (2) replacement of quadtree-only partitioning with Quad-Tree with Nested Multi-Type Tree (QTMT) supporting QT, horizontal/vertical BT, and horizontal/vertical TT splits inside 128×128 CTUs [1], [4]. Exhaustive RDO evaluation across nested MTT depths accounts for most intra runtime.")
        add_body_para(doc, "Prior fast intra solutions often address either directional mode pruning [5] or CU partitioning [6]-[9] in isolation, or suffer from train/test leakage, single-QP bias, and 8-bit gradient thresholds applied directly to VTM's 10-bit pipeline. In this work, we integrate a unified dual-stage framework directly into VTM 23.0 with runtime CLI toggles (--FastSobelIntra, --FastAIQTMT, and --FastAIQTMTThresh), 10-bit adaptive Sobel mode pruning with MPM retention, and an 80,000-sample leakage-free multi-QP Random Forest (12 trees, depth 6, τ=0.60) compiled into CuSplitPredictor.h (107.3 KB).")

        add_heading_1(doc, "II. Related Work")
        add_body_para(doc, "For intra mode reduction, Jamali and Coulombe [5] exploited spatial gradients for RDO cost prediction, while Yang et al. [4] filtered angular candidates using texture histograms before RMD. However, unscaled 8-bit thresholds misclassify flat vs. textured blocks under 10-bit internal precision ([0, 1023]). For QTMT partition pruning, Fu et al. [6] applied Bayesian early exit, Tissier et al. [7] deployed CNN split predictors, Saldanha et al. [8] trained configurable LightGBM ensembles on VTM 10.0, and Park and Kang [9] modeled ternary split context. More recent VTM 10+ works refine QTMT acceleration via spatial probability maps and texture descriptors: Tissier et al. [13] pair CNN 4x4 edge probabilities with decision-tree split ranking on VTM 10.2, Feng et al. [14] predict partition maps via a Down-Up CNN on VTM 10.0, and Song et al. [15] use directional gradient ratios and sub-block variances. Unlike external CNN runtimes, our design embeds both stages inside native VTM 23.0 C++ with zero third-party dependencies and bit-exact anchor fallback.")

        add_heading_1(doc, "III. Proposed Hybrid Fast Intra Framework")
        add_heading_2(doc, "A. System Architecture and Runtime Control")
        add_body_para(doc, "Fig. 1 depicts the integration across VTM 23.0. Options --FastSobelIntra, --FastAIQTMT, and --FastAIQTMTThresh propagate from EncAppCfg (which sets inputBitDepth=8 for 8-bit Y4M inputs) through EncCfg to IntraSearch and EncCu. Modifications stay isolated to eight files in EncoderApp and EncoderLib, leaving CommonLib, DecoderLib, Utilities, and cfg intact.")
        add_figure_block(doc, FIG_DIR / "fig1_architecture.png", 3.45, "Fig. 1. Architecture of the proposed hybrid Sobel + Random Forest fast intra coding framework inside VTM 23.0.")

        add_heading_2(doc, "B. Bit-Depth- and Content-Adaptive Sobel Intra Pruning")
        add_body_para(doc, "For a luma PU of size W × H at internal bit depth B (B=10 in VTM 23.0), gradient magnitudes are normalized to 8-bit equivalent range via bdScale = 1 / 2^(B-8) and sobelScale = 0.25 * bdScale, producing mag8(x,y) = (|Gx| + |Gy|) * sobelScale.")
        add_equation(doc, "s_QP = clip(1.0 + (QP - 22) / 32, 0.7, 1.8),   s_content = clip(G_frame / 10.0, 0.5, 2.5)", "1")
        add_body_para(doc, "Here G_frame is the thread-safe POC-cached mean frame gradient. Pixel noise threshold th_pixel = max(2.0, 3.0 * s_content) and flat block threshold th_flat = 3.5 * s_QP * s_content dynamically adapt pruning sensitivity. Flat blocks (avg_grad < th_flat) evaluate {0, 1, 18, 50, 34}. Non-flat blocks map (-Gy, Gx) using VVC's official tangent table kAngTable[17] = {0,1,2,3,4,6,8,10,12,14,16,18,20,23,26,29,32}; peak sharpness R = w_max / sum(w) ≥ 0.28 selects {0, 1, M*, M*±1} and R < 0.28 expands to {0, 1, M*, M*±1, M*±2}. Up to six MPMs from PU::getIntraMPMs are always preserved, padded up to numModesForFullRD, and the second odd-mode SATD pass is skipped.")

        add_heading_2(doc, "C. Leakage-Free Multi-QP Random Forest QTMT Pruning")
        add_body_para(doc, "From 180,649 raw CU records extracted across 21 disjoint non-CTC Y4M sequences (vvc_cu_dataset_clean.csv), sanitization rejects 2,188 metadata/out-of-domain rows with zero negative-pixel anomalies, leaving 80,000 clean balanced sub-CTU samples (16×16, 16×32, 32×16, 32×32) evenly distributed across QP ∈ {22, 27, 32, 37} (20,000 per QP). Sequence-level GroupShuffleSplit yields 14 train sequences (54,824 samples: Claire, Coastguard, Container, Flower, Football, Grandma, HallMonitor, Ice, MotherDaughter, News, Paris, Silent, Stefan, Tempete), 3 validation sequences (10,160 samples: Garden, Husky, SignIrene), and 4 held-out test sequences (15,016 samples: Akiyo, Bowing, Deadline, Pamphlet; 9,885 SPLIT / 5,131 NO_SPLIT). Note that the Sobel pruning constants (R=0.28, th_pixel, th_flat, s_QP, s_content) are heuristically calibrated rather than exhaustively grid-searched. Using Scikit-learn [11], a 12-tree Random Forest [10] (max_depth=6, min_samples_leaf=30) trained on 16 spatial/gradient features achieves 79.22% test accuracy (@0.50, vs. 65.83% majority baseline) and 0.8524 AUC-ROC, exporting to CuSplitPredictor.h (107.3 KB) alongside a depth-7 6-class tree (43.97%).")
        add_body_para(doc, "As shown in Table I and Fig. 2, luminance spread (std_val 0.2844, var_val 0.2649) and total_grad (0.1721) dominate split importance, followed by quad_var (0.0680) and qp (0.0587). Selecting asymmetric threshold τ = 0.60 lifts validation SPLIT recall to 97.42% and NO_SPLIT precision to 82.70% while skipping 11.66% of partitions; on the 15,016-sample held-out test set at τ = 0.60, it achieves 79.31% accuracy, 94.89% SPLIT recall, and for NO_SPLIT: 83.36% precision, 49.29% recall, and 61.95% F1. Dual-Tree bounds (16 ≤ W, H ≤ 32, in-picture) and single-pass aiSplitEvaluated caching ensure safety and minimal overhead.")

        add_table_caption(doc, "TABLE I\nRANDOM FOREST THRESHOLD CALIBRATION (10,160 VALIDATION SAMPLES, SEQUENCE-SPLIT)")
        add_ieee_table(
            doc,
            ["Tau", "SPLIT Rec.", "NO_SPLIT Prec.", "NO_SPLIT Rec.", "Pred. NO_SPLIT"],
            [[f"{t[0]:.2f}{'*' if t[0]==0.60 else ''}", f"{t[1]:.2f}%", f"{t[2]:.2f}%", f"{t[3]:.2f}%", f"{t[4]:.2f}%"] for t in THRESH_SWEEP if t[0] in (0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85)],
            col_widths=[0.55, 0.72, 0.80, 0.80, 0.72],
            font_pt=7.5
        )
        add_figure_block(doc, FIG_DIR / "fig2_rf_analysis.png", 3.45, "Fig. 2. Random Forest analysis: (a) feature importance ranking, and (b) threshold calibration justifying τ=0.60.")

        add_heading_1(doc, "IV. Experimental Results and Analysis")
        add_heading_2(doc, "A. Test Conditions and Compliance Verification")
        add_body_para(doc, "Local build, bitstream compliance, and anchor parity verification were compiled in Release mode from VTM 23.0 using MSVC 19.51 x64 on Windows 11 Pro. All 34-sequence, ablation, threshold sweep, Modified CTC Subset, and UHD 4K benchmarks run on an HPC node (h200node01, dual Intel Xeon Platinum 8480C, Ubuntu 24.04, GCC 13.3.0 Release AVX2) with single-process orchestration (--workers 1, preventing concurrent EncoderApp processes since VTM's EncoderApp is single-threaded). The 416x240 versions of BasketballDrive, BQTerrace, Cactus, and Kimono are spatially downsampled from Class B for the 34-sequence corpus. All runs use All-Intra (InternalBitDepth=10, DualITree=1, CTUSize=128) at QP ∈ {22, 27, 32, 37}, FrameSkip=60 (Frames=1, 1-frame sampled), [user] CPU time, and PCHIP BD-Rate [2], [12]. Traffic and PeopleOnStreet (2560x1600) are HEVC Class A sequences, whereas crowd_run_2160p50 and ducks_take_off_2160p50 (3840x2160) come from Xiph Derf. On test_64x64.yuv (QP 32), AI-only matches Anchor (1,736 bits, 44.4306 dB) while Sobel-only matches Hybrid (1,552 bits, 41.4664 dB), showing the -2.96 dB shift comes from Sobel pruning on a single isolated CTU without neighbor MPMs rather than bit-depth mismatch. Byte-by-byte cmp and SHA-256 checks across 4 sequences x 4 QPs (16 cases, 6,454-254,334 bytes) confirm 16/16 bit-exact parity with unmodified VTM 23.0 when both flags are 0.")

        add_heading_2(doc, "B. Class, QP, Profiling Overhead, and 34-Sequence Benchmark")
        add_body_para(doc, "Table II and Fig. 3 summarize class and QP trends across 2,661.1 s total runtime under single-worker execution (workers=1): mean CPU time drops from 9.98 s to 9.42 s (+5.96% time saving, 1.06× speedup, all 34/34 sequences positive and peaking at +11.51% on BigBuckBunny_352x288_24) with only +0.70% BD-Rate (-0.052 dB BD-PSNR). Class D gains +6.92% (+0.90% BD-Rate), Class CIF +5.64% (+0.65%), and Class QCIF +5.02% (+0.48%), while QP 27 (+6.20%) and QP 32 (+6.47%) deliver peak acceleration. QCIF remains bounded at +1.20% BD-Rate, with outliers on BQSquare_416x240_60 (Class D, +1.69%) and Vidyo2_352x288_60 (Class CIF, +1.57%).")
        add_body_para(doc, "Fine-grained profiling on a pinned-core instrumented build across four sequences (QP 22-37, Table II-B) confirms total Sobel + RF hook overhead is only 0.17%-2.11% of user time: CuSplitPredictor takes <=0.065% (0.08-25.97 ms, 42-17,825 calls), while per-CU Sobel accounts for 74.8%-98.0% of hook overhead (0.24-1,057.84 ms). Relative overhead is lowest at QP 22 (0.22%-1.15%, mean 0.69%, vs. 1.17% at QP 37), confirming lower QP 22 savings (+4.70%) stem from conservative tau=0.60 gating rather than predictor cost, while modest QCIF gains (+5.02%) reflect few interior 16x16-32x32 CUs (42-463 RF calls over 4 frames; 0.17%-1.12% overhead).")

        add_table_caption(doc, "TABLE II\nSUMMARY BY RESOLUTION CLASS AND QP (34 SEQUENCES, WORKERS=1)")
        add_ieee_table(
            doc,
            ["Group", "Anchor (s)", "Fast (s)", "TS (%)", "BD-Rate (%)"],
            [
                ["Class D (14)", "12.36", "11.54", "+6.92%", "+0.90%"],
                ["Class CIF (9)", "13.11", "12.50", "+5.64%", "+0.65%"],
                ["Class QCIF (11)", "4.40", "4.20", "+5.02%", "+0.48%"],
                ["QP 22", "13.70", "13.05", "+4.70%", "--"],
                ["QP 27", "10.98", "10.30", "+6.20%", "--"],
                ["QP 32", "8.77", "8.21", "+6.47%", "--"],
                ["QP 37", "6.49", "6.12", "+5.78%", "--"],
                ["Overall Mean", "9.98", "9.42", "+5.96%", "+0.70%"],
            ],
            col_widths=[1.05, 0.62, 0.60, 0.62, 0.70],
            font_pt=7.5,
            bold_last_row=True
        )
        add_table_caption(doc, "TABLE II-B\nINSTRUMENTED SOBEL & RF EXECUTION OVERHEAD (QP 22-37)")
        add_ieee_table(
            doc,
            ["Sequence (Frames)", "User (s)", "AI RF (ms)", "AI Calls", "Sobel (ms)", "Total OH"],
            [
                ["Vidyo1_QCIF (4)", "2.55-4.61", "0.72-0.81", "410-463", "27.82-32.91", "0.70-1.12%"],
                ["Mobcal_QCIF (4)", "0.17-0.26", "0.08-0.12", "42-82", "0.24-0.44", "0.17-0.22%"],
                ["BQSquare (4)", "9.04-18.38", "2.53-2.62", "1,280-1,521", "111.50-129.39", "0.70-1.26%"],
                ["FourPeople (2)", "29.13-94.31", "18.84-25.97", "13,444-17,825", "595.16-1,057.84", "1.15-2.11%"],
            ],
            col_widths=[0.90, 0.56, 0.56, 0.56, 0.60, 0.52],
            font_pt=7.0
        )
        add_figure_block(doc, FIG_DIR / "fig3_benchmark_34seq.png", 3.45, "Fig. 3. 34-sequence benchmark results: (a) time saving by class and QP, (b) BD-Rate vs. time saving scatter.")

        add_heading_2(doc, "C. Ablation, Threshold Sensitivity, Modified CTC Subset, and UHD 4K")
        add_body_para(doc, "Under single-worker execution (workers=1) on dual Xeon 8480C CPUs, the hybrid framework reduces mean CPU time across the Modified CTC Subset (18 unseen sequences, 1-frame sampled) from 115.51 s to 104.72 s (+8.81% time saving, 1.10x speedup, peaking at +14.98% on BasketballDrive_1920x1080_50) at +0.73% BD-Rate (-0.042 dB BD-PSNR): HEVC Class A (+9.29%, +0.61%), Class B (+10.43%, +0.53%), Class E (+10.21%, +0.75%), Class C (+6.85%, +0.79%), and Class D (+7.44%, +0.97%). On two unseen UHD 4K Xiph sequences, it achieves +6.73% time saving (1.07x) at +0.11% BD-Rate (-0.004 dB). Ablation on 6 sequences (workers=1) confirms Sobel-only (+4.07%, +0.64% BD-Rate) and AI-only (+4.15%, +0.18% BD-Rate) combine nearly additively into Hybrid (+8.41%, +0.96% BD-Rate) with cross-module RDO interaction. Sensitivity across τ ∈ {0.70, 0.65, 0.60, 0.55, 0.50} yields +5.69% (+0.83%), +6.38% (+0.75%), +8.41% (+0.96%, validation-selected default), +9.65% (+1.11%), and +13.16% (+1.39%). Compared against earlier VTM 2.0-10.0 works (ratio ΔT/BD-Rate ~32-43 vs. 8.5-12.1 here), we note as a limitation that direct same-baseline benchmarking on identical VTM versions was not performed.")
        add_table_caption(doc, "TABLE II-C\nRUNTIME THRESHOLD SENSITIVITY (HYBRID, 6 SEQUENCES, WORKERS=1)")
        add_ieee_table(
            doc,
            ["Tau", "TS (%)", "Speedup", "BD-Rate (%)", "BD-PSNR (dB)"],
            [
                ["0.70", "+5.69", "1.06x", "+0.83", "-0.051"],
                ["0.65", "+6.38", "1.07x", "+0.75", "-0.047"],
                ["0.60 (Default)", "+8.41", "1.09x", "+0.96", "-0.058"],
                ["0.55", "+9.65", "1.11x", "+1.11", "-0.066"],
                ["0.50", "+13.16", "1.15x", "+1.39", "-0.080"],
            ],
            col_widths=[0.85, 0.65, 0.65, 0.70, 0.74],
            font_pt=7.5
        )
        add_body_para(doc, "A 16-frame repeated-timing validation (TemporalSubsampleRatio=8, 5 alternating Anchor/Fast repetitions pinned to one core) across the six representative sequences confirms +9.69% +/- 0.48% overall time saving (reps: 10.07%, 9.31%, 10.05%, 9.05%, 9.98%), closely matching the 1-frame 6-sequence result (+8.41%) with tight variance across all six sequences (Traffic 10.19 +/- 0.53%, Cactus 11.13 +/- 0.61%, FourPeople 9.86 +/- 0.23%, BQSquare 8.00 +/- 0.45%).")

    else:
        p_abs = doc.add_paragraph()
        p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_abs.paragraph_format.space_before = Pt(6)
        p_abs.paragraph_format.space_after = Pt(4)
        r_al = p_abs.add_run("Tóm tắt—")
        r_al.font.name = "Times New Roman"; r_al.font.size = Pt(9); r_al.bold = True; r_al.italic = True
        r_ab = p_abs.add_run(
            "Chuẩn mã hóa video đa năng VVC/H.266 giới thiệu cấu trúc phân hoạch Quad-Tree with Nested Multi-Type Tree (QTMT) cùng 67 intra "
            "prediction modes, mang lại hiệu quả nén vượt trội so với HEVC nhưng làm độ phức tạp của encoder tăng lên đáng kể. Bài báo này đề xuất "
            "một framework tối ưu hóa All-Intra nhanh, tương thích hoàn toàn với chuẩn decoder, tích hợp trực tiếp vào reference software VTM 23.0. "
            "Thứ nhất, module phân tích hướng biên Sobel 3×3 thích ứng theo internal bit-depth và nội dung khung hình giúp rút gọn không gian tìm kiếm "
            "angular mode trong IntraSearch, đồng thời bảo toàn các Most Probable Modes (MPM) và loại bỏ lượt tinh chỉnh odd-mode Hadamard SATD dư thừa. "
            "Thứ hai, bộ phân loại binary classification Random Forest (RF) đa QP không data leakage được huấn luyện trên 80,000 mẫu sub-CTU "
            "class-balanced (16×16 đến 32×32 tại QP ∈ {22, 27, 32, 37}) từ 21 chuỗi huấn luyện tách biệt hoàn toàn, thực hiện early termination NO_SPLIT trong EncCu thông qua một header C++ "
            "độc lập và asymmetric probability threshold (τ = 0.60). Đánh giá với điều phối đơn tiến trình (workers=1) trên 34 sequences thuộc các resolution class chuẩn (Class D, Class CIF "
            "và Class QCIF) tại 4 mức QP theo cấu hình VTM 23.0 All-Intra, framework lai đạt Time Saving trung bình +5.96% tính theo thời gian CPU "
            "(1.06x, cực đại +11.51% trên BigBuckBunny_352x288_24) với mức tăng BD-Rate chỉ +0.70% (-0.052 dB BD-PSNR). Ngoài ra, thử nghiệm "
            "trên tập Modified CTC Subset (18 chuỗi chưa từng thấy, Class A-E, lấy mẫu 1 frame) đạt +8.81% Time Saving (1.10x, cực đại +14.98%) với BD-Rate +0.73% (-0.042 dB), còn 2 chuỗi UHD 4K "
            "(3840x2160) đạt +6.73% với BD-Rate +0.11%, đảm bảo bit-exact parity với anchor khi tắt các CLI flags."
        )
        r_ab.font.name = "Times New Roman"; r_ab.font.size = Pt(9); r_ab.bold = True

        p_kw = doc.add_paragraph()
        p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_kw.paragraph_format.space_after = Pt(6)
        r_kl = p_kw.add_run("Từ khóa—")
        r_kl.font.name = "Times New Roman"; r_kl.font.size = Pt(9); r_kl.bold = True; r_kl.italic = True
        r_kb = p_kw.add_run("Versatile Video Coding (VVC), VTM 23.0, All-Intra coding, Sobel edge detection, QTMT partitioning, Random Forest, fast intra coding.")
        r_kb.font.name = "Times New Roman"; r_kb.font.size = Pt(9); r_kb.bold = True

        add_heading_1(doc, "I. Giới thiệu")
        add_body_para(doc, "Nhóm chuyên gia JVET hoàn thiện chuẩn Versatile Video Coding (VVC/H.266) nhằm phục vụ video độ phân giải siêu cao và dải động cao [1]. So với HEVC, VVC giảm khoảng 30%-50% bitrate ở cùng chất lượng cảm nhận [1], [2], nhưng kéo theo độ phức tạp tính toán tăng gấp nhiều lần của encoder trong cấu hình All-Intra (AI) [3].")
        add_body_para(doc, "Hai nhân tố chi phối runtime của VVC All-Intra encoder gồm: (1) mở rộng từ 35 lên 67 intra modes (Planar 0, DC 1 và 65 angular modes 2-66) cùng MRL và ISP [1], và (2) cấu trúc QTMT kết hợp QT, BT và TT trong phạm vi CTU 128×128 [1], [4]. Việc duyệt RDO toàn phần qua nhiều tầng MTT chiếm phần lớn thời gian thực thi.")
        add_body_para(doc, "Các giải pháp trước đây thường tối ưu riêng rẽ intra mode decision [5] hoặc QTMT partitioning [6]-[9], hoặc dùng ngưỡng 8-bit thiếu chuẩn hóa trên luồng 10-bit của VTM. Bài báo tích hợp framework lai hai tầng ngay trong VTM 23.0 với CLI flags (--FastSobelIntra, --FastAIQTMT, --FastAIQTMTThresh), Sobel gradient thích ứng 10-bit bảo toàn MPM và Random Forest 12 cây (max_depth=6, τ=0.60, 80,000 mẫu không data leakage) đóng gói trong header C++ CuSplitPredictor.h (107.3 KB).")

        add_heading_1(doc, "II. Các Nghiên cứu Liên quan")
        add_body_para(doc, "Ở hướng giảm intra mode, Jamali và Coulombe [5] dự đoán chi phí RDO từ spatial gradient, còn Yang và cộng sự [4] lọc angular mode bằng biểu đồ hướng kết cấu trước bước RMD. Tuy nhiên ngưỡng cố định 8-bit dễ sai lệch dưới internal bit-depth 10-bit ([0, 1023]). Ở hướng QTMT partitioning, Fu và cộng sự [6] dùng Bayesian early termination, Tissier và cộng sự [7] dùng mạng CNN tốn chi phí floating-point, Saldanha và cộng sự [8] dùng LightGBM trên VTM 10.0, còn Park và Kang [9] khai thác Ternary Tree (TT) context. Gần đây hơn, các công trình trên VTM 10+ như Tissier và cộng sự [13] (VTM 10.2, CNN kết hợp decision tree), Feng và cộng sự [14] (VTM 10.0, Down-Up CNN dự đoán partition map) và Song và cộng sự [15] (độ phức tạp kết cấu qua tỉ lệ gradient và phương sai khối con) tiếp tục nâng cao độ chính xác cắt tỉa. Khác với các mô hình cần runtime ngoài, giải pháp đề xuất nhúng thuần C++ vào VTM 23.0 và giữ bit-exact parity với anchor khi tắt flag.")

        add_heading_1(doc, "III. Framework Đề xuất")
        add_heading_2(doc, "A. Kiến trúc Hệ thống và Điều khiển Runtime")
        add_body_para(doc, "Hình 1 minh họa luồng xử lý trong VTM 23.0. Các CLI flags --FastSobelIntra, --FastAIQTMT và --FastAIQTMTThresh được cấu hình qua EncAppCfg (đồng thời đặt inputBitDepth=8 cho Y4M 8-bit) tới IntraSearch và EncCu. Mọi chỉnh sửa chỉ nằm trong 8 tệp thuộc EncoderApp và EncoderLib, giữ nguyên CommonLib, DecoderLib, Utilities và cfg.")
        add_figure_block(doc, FIG_DIR / "fig1_architecture.png", 3.45, "Hình 1. Kiến trúc framework mã hóa intra nhanh kết hợp Sobel gradient và Random Forest trong VTM 23.0.")

        add_heading_2(doc, "B. Sobel Intra Mode Pruning Thích ứng Bit-Depth và Nội dung")
        add_body_para(doc, "Trên luma PU kích thước W × H ở internal bit-depth B (B=10), đáp ứng Sobel 3×3 được chuẩn hóa về thang 8-bit qua bdScale = 1 / 2^(B-8) và sobelScale = 0.25 * bdScale, cho độ lớn mag8 = (|Gx| + |Gy|) * sobelScale.")
        add_equation(doc, "s_QP = clip(1.0 + (QP - 22) / 32, 0.7, 1.8),   s_content = clip(G_frame / 10.0, 0.5, 2.5)", "1")
        add_body_para(doc, "Với G_frame lưu trong thread-safe POC cache, ngưỡng nhiễu th_pixel = max(2.0, 3.0 * s_content) và ngưỡng flat block th_flat = 3.5 * s_QP * s_content tự thích ứng nội dung. Flat block chọn 5 base modes {0, 1, 18, 50, 34}; khối có hướng ánh xạ (-Gy, Gx) qua tangent lookup table kAngTable[17] và giữ 3 angular modes nếu sharpness ratio R ≥ 0.28 hoặc 5 angular modes nếu R < 0.28, bảo toàn tới 6 MPM từ PU::getIntraMPMs (reference line 0) và bỏ qua odd-mode Hadamard SATD lần thứ hai.")

        add_heading_2(doc, "C. Random Forest QTMT Early Termination Đa QP")
        add_body_para(doc, "Từ 180,649 dòng thô trích xuất trên 21 chuỗi Y4M tách biệt (vvc_cu_dataset_clean.csv), bước làm sạch loại bỏ 2,188 dòng metadata/ngoài miền với 0 mẫu pixel âm, thu được 80,000 mẫu sub-CTU (16×16..32×32) cân bằng đều 4 QP ∈ {22, 27, 32, 37} (20,000 mẫu/QP), chia theo GroupShuffleSplit: 14 chuỗi train (54,824 mẫu), 3 chuỗi validation (10,160 mẫu) và 4 chuỗi held-out test (15,016 mẫu: 9,885 SPLIT / 5,131 NO_SPLIT). Các hằng số Sobel (R=0.28, th_pixel, th_flat, s_QP, s_content) được hiệu chỉnh theo heuristic. Random Forest 12 cây [10], [11] (max_depth=6, min_samples_leaf=30) trên 16 features đạt accuracy 79.22% (@0.50, so với majority baseline 65.83%), AUC-ROC 0.8524 và xuất thành header C++ CuSplitPredictor.h (107.3 KB), kèm single decision tree 6 lớp (43.97%).")
        add_body_para(doc, "Bảng I và Hình 2 cho thấy feature importance đứng đầu gồm std_val (0.2844), var_val (0.2649) và total_grad (0.1721), theo sau là quad_var (0.0680) và qp (0.0587). Threshold sweep trên tập validation với điểm chọn τ = 0.60 nâng SPLIT recall lên 97.42% và NO_SPLIT precision lên 82.70% với Pred. NO_SPLIT 11.66% (trên held-out test đạt accuracy 79.31%, SPLIT recall 94.89%, NO_SPLIT precision 83.36%, recall 49.29%, F1 61.95%), kết hợp bảo vệ Dual-Tree (16 ≤ W, H ≤ 32) và single-pass cache aiSplitEvaluated.")

        add_table_caption(doc, "BẢNG I\nTHÔNG SỐ THRESHOLD SWEEP CỦA RANDOM FOREST (10,160 MẪU VALIDATION, SEQUENCE-SPLIT)")
        add_ieee_table(
            doc,
            ["Threshold", "SPLIT Rec.", "NO_SPLIT Prec.", "NO_SPLIT Rec.", "Pred. NO_SPLIT"],
            [[f"{t[0]:.2f}{'*' if t[0]==0.60 else ''}", f"{t[1]:.2f}%", f"{t[2]:.2f}%", f"{t[3]:.2f}%", f"{t[4]:.2f}%"] for t in THRESH_SWEEP if t[0] in (0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85)],
            col_widths=[0.60, 0.72, 0.80, 0.78, 0.74],
            font_pt=7.5
        )
        add_figure_block(doc, FIG_DIR / "fig2_rf_analysis.png", 3.45, "Hình 2. Phân tích Random Forest: (a) feature importance ranking, (b) threshold sweep tại điểm chọn τ=0.60.")

        add_heading_1(doc, "IV. Kết quả Thực nghiệm và Phân tích")
        add_heading_2(doc, "A. Điều kiện Thử nghiệm và Kiểm tra Bitstream")
        add_body_para(doc, "Kiểm thử biên dịch cục bộ, tương thích bitstream và anchor parity thực hiện trên VTM 23.0 biên dịch Release bằng MSVC 19.51 x64 trên Windows 11 Pro. Toàn bộ benchmark 34 chuỗi, bóc tách, quét ngưỡng, tập Modified CTC Subset và UHD 4K chạy trên node HPC (h200node01, 2x Intel Xeon Platinum 8480C, Ubuntu 24.04, GCC 13.3.0 Release AVX2) với điều phối đơn tiến trình (--workers 1). Các bản 416x240 của BasketballDrive, BQTerrace, Cactus và Kimono được downsample từ Class B cho bộ 34 chuỗi. Tất cả chạy All-Intra (InternalBitDepth=10, DualITree=1, CTUSize=128) tại QP ∈ {22, 27, 32, 37}, FrameSkip=60 (Frames=1), thời gian CPU [user], PCHIP BD-Rate [2], [12]. Traffic và PeopleOnStreet (2560x1600) là HEVC Class A, còn crowd_run_2160p50 và ducks_take_off_2160p50 (3840x2160) tải từ Xiph Derf. Trên test_64x64.yuv (QP 32), AI-only trùng Anchor (1,736 bits, 44.4306 dB) còn Sobel-only trùng Hybrid (1,552 bits, 41.4664 dB), xác nhận chênh -2.96 dB do Sobel pruning trên 1 CTU đơn lẻ không có MPM lân cận. Đối chiếu cmp/SHA-256 trên 4 chuỗi x 4 QP (16 trường hợp, 6,454-254,334 bytes) xác nhận bit-exact parity 16/16 khi tắt cả hai flag.")

        add_heading_2(doc, "B. Hiệu năng theo Class, QP, Profiling Overhead và 34 Sequences")
        add_body_para(doc, "Bảng II và Hình 3 tổng hợp kết quả đơn luồng (workers=1) qua 2,661.1 s chạy thử nghiệm: thời gian CPU trung bình giảm từ 9.98 s xuống 9.42 s (+5.96% Time Saving, Speedup 1.06×, toàn bộ 34/34 chuỗi đều dương và cực đại +11.51% trên BigBuckBunny_352x288_24) với BD-Rate chỉ +0.70% (-0.052 dB BD-PSNR). Class D đạt +6.92% (+0.90% BD-Rate), Class CIF đạt +5.64% (+0.65%) và Class QCIF đạt +5.02% (+0.48%), trong khi QP 27 (+6.20%) và QP 32 (+6.47%) đạt Speedup cao nhất. QCIF có BD-Rate tối đa chỉ +1.20%, còn các ngoại lệ +1.69% và +1.57% rơi vào BQSquare_416x240_60 (Class D) và Vidyo2_352x288_60 (Class CIF).")
        add_body_para(doc, "Đo profiling riêng trên bản gắn bộ đếm thời gian (ghim 1 lõi, QP 22-37, Bảng II-B) cho thấy tổng overhead Sobel + RF chỉ chiếm 0.17%-2.11% thời gian user: CuSplitPredictor chỉ tốn <=0.065% (0.08-25.97 ms qua 42-17,825 lượt), trong khi Sobel theo CU chiếm 74.8%-98.0% tổng overhead (0.24-1,057.84 ms). Ở QP 22, tỉ lệ overhead thực tế thấp nhất (0.22%-1.15%, TB 0.69% so với 1.17% ở QP 37), chứng tỏ mức giảm ở QP 22 (+4.70%) đến từ ngưỡng bảo toàn tau=0.60 chứ không phải chi phí suy luận; còn ở QCIF (+5.02%), overhead chỉ 0.17%-1.12% với vỏn vẹn 42-463 lượt gọi RF trên 4 frame do có ít sub-CTU 16x16-32x32 nằm trọn trong ảnh.")

        add_table_caption(doc, "BẢNG II\nTỔNG HỢP TIME SAVING VÀ BD-RATE THEO RESOLUTION CLASS VÀ QP (34 SEQUENCES, WORKERS=1)")
        add_ieee_table(
            doc,
            ["Group", "Anchor (s)", "Fast (s)", "TS (%)", "BD-Rate (%)"],
            [
                ["Class D (14)", "12.36", "11.54", "+6.92%", "+0.90%"],
                ["Class CIF (9)", "13.11", "12.50", "+5.64%", "+0.65%"],
                ["Class QCIF (11)", "4.40", "4.20", "+5.02%", "+0.48%"],
                ["QP 22", "13.70", "13.05", "+4.70%", "--"],
                ["QP 27", "10.98", "10.30", "+6.20%", "--"],
                ["QP 32", "8.77", "8.21", "+6.47%", "--"],
                ["QP 37", "6.49", "6.12", "+5.78%", "--"],
                ["Overall Mean", "9.98", "9.42", "+5.96%", "+0.70%"],
            ],
            col_widths=[1.05, 0.62, 0.60, 0.62, 0.70],
            font_pt=7.5,
            bold_last_row=True
        )
        add_table_caption(doc, "BẢNG II-B\nCHI PHÍ THỰC THI RIÊNG CỦA SOBEL & RF (QP 22-37)")
        add_ieee_table(
            doc,
            ["Chuỗi (Frames)", "User (s)", "AI RF (ms)", "Lượt AI", "Sobel (ms)", "Tổng OH"],
            [
                ["Vidyo1_QCIF (4)", "2.55-4.61", "0.72-0.81", "410-463", "27.82-32.91", "0.70-1.12%"],
                ["Mobcal_QCIF (4)", "0.17-0.26", "0.08-0.12", "42-82", "0.24-0.44", "0.17-0.22%"],
                ["BQSquare (4)", "9.04-18.38", "2.53-2.62", "1,280-1,521", "111.50-129.39", "0.70-1.26%"],
                ["FourPeople (2)", "29.13-94.31", "18.84-25.97", "13,444-17,825", "595.16-1,057.84", "1.15-2.11%"],
            ],
            col_widths=[0.90, 0.56, 0.56, 0.56, 0.60, 0.52],
            font_pt=7.0
        )
        add_figure_block(doc, FIG_DIR / "fig3_benchmark_34seq.png", 3.45, "Hình 3. Kết quả benchmark 34 sequences: (a) Time Saving theo class & QP, (b) RD trade-off trên 34 sequences.")

        add_heading_2(doc, "C. Bóc tách, Quét Ngưỡng, Modified CTC Subset và UHD 4K")
        add_body_para(doc, "Ở chế độ đơn luồng (workers=1) trên 2x Xeon 8480C, framework lai giảm thời gian CPU trung bình trên tập Modified CTC Subset (18 chuỗi chưa từng thấy, lấy mẫu 1 frame) từ 115.51 s xuống 104.72 s (+8.81% Time Saving, 1.10x, cực đại +14.98% trên BasketballDrive_1920x1080_50) với BD-Rate +0.73% (-0.042 dB BD-PSNR): HEVC Class A (+9.29%, +0.61%), Class B (+10.43%, +0.53%), Class E (+10.21%, +0.75%), Class C (+6.85%, +0.79%) và Class D (+7.44%, +0.97%). Trên 2 chuỗi UHD 4K Xiph, hệ thống đạt +6.73% Time Saving (1.07x) với BD-Rate +0.11% (-0.004 dB). Thực nghiệm bóc tách trên 6 chuỗi (workers=1) xác nhận Sobel (+4.07%, +0.64%) và AI (+4.15%, +0.18%) kết hợp gần cộng tính thành Hybrid (+8.41%, +0.96%) kèm tương tác RDO chéo. Khảo sát độ nhạy qua τ ∈ {0.70, 0.65, 0.60, 0.55, 0.50} đạt +5.69% (+0.83%), +6.38% (+0.75%), +8.41% (+0.96%, điểm chọn trên validation), +9.65% (+1.11%) và +13.16% (+1.39%). So với các công trình cũ trên VTM 2.0-10.0 (ΔT/BD-Rate ~32-43 so với 8.5-12.1), bài báo ghi nhận hạn chế là chưa chạy đối chứng trực tiếp trên cùng phiên bản VTM baseline.")
        add_table_caption(doc, "BẢNG II-C\nĐỘ NHẠY ENCODER THEO NGƯỠNG τ (HYBRID, 6 CHUỖI, WORKERS=1)")
        add_ieee_table(
            doc,
            ["Ngưỡng τ", "TS (%)", "Speedup", "BD-Rate (%)", "BD-PSNR (dB)"],
            [
                ["0.70", "+5.69", "1.06x", "+0.83", "-0.051"],
                ["0.65", "+6.38", "1.07x", "+0.75", "-0.047"],
                ["0.60 (Mặc định)", "+8.41", "1.09x", "+0.96", "-0.058"],
                ["0.55", "+9.65", "1.11x", "+1.11", "-0.066"],
                ["0.50", "+13.16", "1.15x", "+1.39", "-0.080"],
            ],
            col_widths=[0.95, 0.62, 0.62, 0.68, 0.72],
            font_pt=7.5
        )
        add_body_para(doc, "Kiểm chứng đa frame lặp 5 lần (16 frame, TemporalSubsampleRatio=8, đảo thứ tự Anchor/Fast trên cùng 1 lõi CPU ghim cố định) qua 6 chuỗi đại diện đạt +9.69% +/- 0.48% Time Saving (các rep: 10.07%, 9.31%, 10.05%, 9.05%, 9.98%), nhất quán với kết quả 1 frame trên 6 chuỗi (+8.41%) và độ lệch chuẩn rất thấp trên cả 6 chuỗi (Traffic 10.19 +/- 0.53%, Cactus 11.13 +/- 0.61%, FourPeople 9.86 +/- 0.23%, BQSquare 8.00 +/- 0.45%).")

    # Section 2: Full-width 1-Column Table III (all 34 sequences)
    add_continuous_section(doc, num_cols=1)
    t3_cap = "TABLE III\nDETAILED PER-SEQUENCE BENCHMARK ACROSS ALL 34 SEQUENCES" if lang == "en" else "BẢNG III\nKẾT QUẢ BENCHMARK CHI TIẾT TRÊN 34 SEQUENCES"
    add_table_caption(doc, t3_cap)

    t3_headers = (
        ["Sequence", "Class (Res.)", "Anchor (s)", "Fast (s)", "TS (%)", "Speedup", "BD-Rate (%)", "BD-PSNR (dB)"]
        if lang == "en" else
        ["Sequence", "Class (Resolution)", "Anchor (s)", "Fast (s)", "TS (%)", "Speedup", "BD-Rate (%)", "BD-PSNR (dB)"]
    )
    t3_rows = []
    for _, r in df.iterrows():
        seq_clean = format_sequence_name(r["Sequence"])
        cls = f"{classify_resolution(r['Resolution']).replace('Class ', '')} ({r['Resolution']})"
        t3_rows.append([
            seq_clean, cls, f"{r['Anchor_Time_s']:.2f}", f"{r['Fast_Time_s']:.2f}",
            f"{r['Time_Saving_Pct']:+.2f}%", f"{r['Speedup_Ratio']:.2f}×",
            f"{r['BD_Rate_Pct']:+.2f}%", f"{r['BD_PSNR_dB']:+.3f}"
        ])
    t3_rows.append([
        "Average (34 Sequences)" if lang == "en" else "Overall Mean (34 sequences)", "--",
        f"{df['Anchor_Time_s'].mean():.2f}", f"{df['Fast_Time_s'].mean():.2f}",
        f"{df['Time_Saving_Pct'].mean():+.2f}%", f"{df['Speedup_Ratio'].mean():.2f}×",
        f"{df['BD_Rate_Pct'].mean():+.2f}%", f"{df['BD_PSNR_dB'].mean():+.3f}"
    ])
    add_ieee_table(
        doc, t3_headers, t3_rows,
        col_widths=[1.85, 1.15, 0.72, 0.72, 0.72, 0.68, 0.72, 0.72],
        font_pt=7.5, bold_last_row=True
    )

    # Section 3: Back to 2-Column for Conclusion & References
    add_continuous_section(doc, num_cols=2)
    if lang == "en":
        add_heading_1(doc, "V. Conclusion and Future Work")
        add_body_para(doc, "This paper presented a hybrid fast All-Intra coding framework combining bit-depth- and content-adaptive Sobel intra mode pruning with a leakage-free multi-QP Random Forest QTMT classifier inside VTM 23.0. Validated under single-worker execution across 34 standard sequences (+5.96% at +0.70% BD-Rate), a Modified CTC Subset (18 unseen sequences, 1-frame sampled; +8.81%, 1.10x at +0.73% BD-Rate), and two unseen UHD 4K sequences (+6.73% at +0.11% BD-Rate), it maintains full decoder compliance and bit-exact runtime switchability. Future work will extend ML pruning to 64x64 CTUs, asymmetric 64x32/32x64 partitions, QP-adaptive probability thresholds, and Inter-frame (RA/LDB) configurations.")
        add_heading_1(doc, "References")
    else:
        add_heading_1(doc, "V. Kết luận và Hướng Phát triển")
        add_body_para(doc, "Bài báo đã trình bày framework All-Intra coding nhanh kết hợp Sobel intra mode pruning thích ứng bit-depth và nội dung với mô hình Random Forest QTMT đa QP không data leakage trực tiếp trong VTM 23.0. Kiểm chứng đơn luồng trên 34 sequences chuẩn (+5.96% với +0.70% BD-Rate), tập Modified CTC Subset (18 chuỗi chưa từng thấy, lấy mẫu 1 frame; +8.81%, 1.10x với +0.73% BD-Rate) và 2 chuỗi UHD 4K (+6.73% với +0.11% BD-Rate) cho thấy hệ thống đảm bảo tương thích chuẩn decoder và bit-exact parity khi tắt CLI flags ở runtime. Hướng phát triển tiếp theo sẽ mở rộng tree ensemble cho CTU 64x64, nhánh MTT bất đối xứng 64x32/32x64, ngưỡng động theo QP và cấu hình Inter-frame (RA/LDB).")
        add_heading_1(doc, "Tài liệu tham khảo")

    for ref in REFERENCES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Inches(0.22)
        p.paragraph_format.first_line_indent = Inches(-0.22)
        r = p.add_run(ref)
        r.font.name = "Times New Roman"
        r.font.size = Pt(8.0)

    doc.save(str(out_path))


def main():
    df = pd.read_csv(CSV_PATH)
    if len(df) != 34:
        raise RuntimeError(f"Expected 34 rows in {CSV_PATH}, got {len(df)}")
    df = sort_benchmark_df(df)

    configure_matplotlib()
    generate_fig1_architecture()
    generate_fig2_rf_analysis()
    generate_fig3_benchmark(df)

    inject_table3_into_tex(PAPER_DIR / "paper_en.tex", df, "en")
    inject_table3_into_tex(PAPER_DIR / "paper_vi.tex", df, "vi")
    inject_fig3b_coords_into_tex(PAPER_DIR / "paper_en.tex", df)
    inject_fig3b_coords_into_tex(PAPER_DIR / "paper_vi.tex", df)
    build_overleaf_zips()

    build_docx(df, "en", PAPER_DIR / "paper_en.docx")
    build_docx(df, "vi", PAPER_DIR / "paper_vi.docx")

    print("Generated all paper assets successfully:")
    print(f"  Mean TS: {df['Time_Saving_Pct'].mean():+.2f}% | Mean BD-Rate: {df['BD_Rate_Pct'].mean():+.2f}% | Mean BD-PSNR: {df['BD_PSNR_dB'].mean():+.3f} dB")


if __name__ == "__main__":
    main()
