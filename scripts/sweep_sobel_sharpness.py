import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bd_rate import calc_bd_psnr, calc_bd_rate
from benchmark_sobel import UNIFIED_EXE, run_single_encode

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_SEQUENCES = [
    (
        "BQSquare_416x240_60.yuv",
        os.path.join(ROOT_DIR, "VideoSequences", "benchmark_34seq", "ClassD_416x240", "BQSquare_416x240_60.yuv"),
        416,
        240,
        60,
    ),
    (
        "BasketballPass_416x240_50.yuv",
        os.path.join(ROOT_DIR, "VideoSequences", "benchmark_34seq", "ClassD_416x240", "BasketballPass_416x240_50.yuv"),
        416,
        240,
        50,
    ),
]


def main():
    parser = argparse.ArgumentParser(description="Grid search for Sobel rSharpness threshold (--SobelSharpnessThresh)")
    parser.add_argument("--thresholds", type=float, nargs="+", default=[0.15, 0.20, 0.25, 0.28, 0.32, 0.40])
    parser.add_argument("--qps", type=int, nargs="+", default=[22, 27, 32, 37])
    parser.add_argument("--frames", type=int, default=1)
    parser.add_argument("--frame-skip", type=int, default=0)
    parser.add_argument("--hybrid", action="store_true", help="Also enable FastAIQTMT=1 instead of Sobel-only")
    parser.add_argument("--csv-out", default=os.path.join(ROOT_DIR, "data", "sobel_sharpness_sweep.csv"))
    args = parser.parse_args()

    if not os.path.exists(UNIFIED_EXE):
        print(f"ERROR: Encoder binary not found: {UNIFIED_EXE}", file=sys.stderr)
        sys.exit(1)

    sequences = DEFAULT_SEQUENCES
    qps = args.qps
    fast_ai_flag = "--FastAIQTMT=1" if args.hybrid else "--FastAIQTMT=0"

    print(f"Binary: {UNIFIED_EXE}", flush=True)
    print(f"Sequences ({len(sequences)}): {[s[0] for s in sequences]}", flush=True)
    print(f"QPs: {qps} | Frames: {args.frames} | Hybrid: {args.hybrid}", flush=True)
    print(f"Thresholds: {args.thresholds}\n", flush=True)

    # 1. Run Anchor once per sequence x QP
    anchor_data = {}
    for seq in sequences:
        name = seq[0]
        anchor_data[name] = {}
        for qp in qps:
            res = run_single_encode(
                UNIFIED_EXE,
                seq,
                qp=qp,
                frames=args.frames,
                frame_skip=args.frame_skip,
                tag="anchor",
                extra_flags=["--FastSobelIntra=0", "--FastAIQTMT=0"],
            )
            if not res:
                sys.exit(1)
            anchor_data[name][qp] = res
            print(f"[Anchor] {name:<28} QP={qp} | {res['time']:.2f}s | {res['bitrate']:.2f} kbps | {res['y_psnr']:.3f} dB", flush=True)

    # 2. Sweep each threshold
    rows = []
    summary = []
    for thresh in args.thresholds:
        seq_dts = []
        seq_bdrs = []
        seq_bdpsnrs = []
        for seq in sequences:
            name = seq[0]
            fast_runs = {}
            for qp in qps:
                res = run_single_encode(
                    UNIFIED_EXE,
                    seq,
                    qp=qp,
                    frames=args.frames,
                    frame_skip=args.frame_skip,
                    tag=f"th_{thresh:.2f}",
                    extra_flags=["--FastSobelIntra=1", fast_ai_flag, f"--SobelSharpnessThresh={thresh:.4f}"],
                )
                if not res:
                    sys.exit(1)
                fast_runs[qp] = res

            t_anc = sum(anchor_data[name][q]["time"] for q in qps)
            t_fst = sum(fast_runs[q]["time"] for q in qps)
            dt_pct = ((t_anc - t_fst) / t_anc * 100.0) if t_anc > 0 else 0.0

            r1 = [anchor_data[name][q]["bitrate"] for q in qps]
            d1 = [anchor_data[name][q]["y_psnr"] for q in qps]
            r2 = [fast_runs[q]["bitrate"] for q in qps]
            d2 = [fast_runs[q]["y_psnr"] for q in qps]
            bd_rate = calc_bd_rate(r1, d1, r2, d2, method="pchip")
            bd_psnr = calc_bd_psnr(r1, d1, r2, d2, method="pchip")

            seq_dts.append(dt_pct)
            seq_bdrs.append(bd_rate)
            seq_bdpsnrs.append(bd_psnr)
            rows.append({
                "threshold": thresh,
                "sequence": name,
                "anchor_time_s": round(t_anc, 4),
                "fast_time_s": round(t_fst, 4),
                "delta_t_pct": round(dt_pct, 4),
                "bd_rate_pct": round(bd_rate, 4),
                "bd_psnr_db": round(bd_psnr, 4),
            })

        avg_dt = sum(seq_dts) / len(seq_dts)
        avg_bdr = sum(seq_bdrs) / len(seq_bdrs)
        avg_bdp = sum(seq_bdpsnrs) / len(seq_bdpsnrs)
        summary.append((thresh, avg_dt, avg_bdr, avg_bdp))
        print(
            f"[Thresh={thresh:.2f}] Avg ΔT={avg_dt:+6.2f}% | Avg BD-Rate={avg_bdr:+6.3f}% | Avg BD-PSNR={avg_bdp:+6.4f} dB",
            flush=True,
        )

    os.makedirs(os.path.dirname(args.csv_out), exist_ok=True)
    with open(args.csv_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["threshold", "sequence", "anchor_time_s", "fast_time_s", "delta_t_pct", "bd_rate_pct", "bd_psnr_db"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print("\n=== SUMMARY (Sobel rSharpness Grid Search) ===")
    print(f"{'Thresh':>8} | {'Avg ΔT (%)':>11} | {'Avg BD-Rate (%)':>15} | {'Avg BD-PSNR (dB)':>16}")
    print("-" * 60)
    for thresh, avg_dt, avg_bdr, avg_bdp in summary:
        print(f"{thresh:8.2f} | {avg_dt:+11.2f} | {avg_bdr:+15.3f} | {avg_bdp:+16.4f}")
    print(f"\nSaved CSV: {args.csv_out}", flush=True)


if __name__ == "__main__":
    main()
