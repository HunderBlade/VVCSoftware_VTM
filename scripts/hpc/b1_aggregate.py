#!/usr/bin/env python3
"""Aggregate B1 results: mean +/- std of DeltaT per pair, plus BD-rate."""
import argparse, glob, json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bd_rate import calc_bd_rate, calc_bd_psnr  # noqa: E402

QPS = (22, 27, 32, 37)


def sd(x):
    return float(np.std(x, ddof=1)) if len(x) > 1 else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue-dir", required=True)
    ap.add_argument("--out-md", required=True)
    ap.add_argument("--out-csv", required=True)
    a = ap.parse_args()
    rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(a.queue_dir, "results", "*.json")))]
    if not rows:
        sys.exit("no results")
    seqs = sorted({r["seq"] for r in rows})
    lines = ["seq,qp,rep,anchor_user,fast_user,dT_pct,anchor_kbps,fast_kbps,anchor_psnr,fast_psnr,order,host"]
    cell = {}
    for r in rows:
        dt = 100.0 * (r["anchor"]["user"] - r["fast"]["user"]) / r["anchor"]["user"]
        cell.setdefault((r["seq"], r["qp"]), {})[r["rep"]] = (dt, r)
        lines.append(",".join(map(str, [r["seq"], r["qp"], r["rep"], r["anchor"]["user"], r["fast"]["user"], f"{dt:.4f}",
                                         r["anchor"]["kbps"], r["fast"]["kbps"], r["anchor"]["y_psnr"], r["fast"]["y_psnr"],
                                         "".join(o[0] for o in r["order"]), r["host"]])))
    open(a.out_csv, "w").write("\n".join(lines) + "\n")

    md = ["# B1 - repeated multi-frame timing (mean +/- std over repetitions)", ""]
    md += ["| Sequence | QP22 | QP27 | QP32 | QP37 | Mean over QP (per-rep, mean +/- std) | BD-Rate % | BD-PSNR dB | reps |",
           "|---|---|---|---|---|---|---|---|---|"]
    all_rep_means = {}
    for s in seqs:
        cells = []
        for qp in QPS:
            d = cell.get((s, qp), {})
            v = [x[0] for x in d.values()]
            cells.append(f"{np.mean(v):.2f} +/- {sd(v):.2f} (n={len(v)})" if v else "-")
        reps = sorted(set.intersection(*[set(cell.get((s, qp), {})) for qp in QPS])) if all((s, qp) in cell for qp in QPS) else []
        rep_means = [float(np.mean([cell[(s, qp)][r][0] for qp in QPS])) for r in reps]
        for r, m in zip(reps, rep_means):
            all_rep_means.setdefault(r, []).append(m)
        bd = bp = None
        if reps:
            rr = reps[0]
            ra = [cell[(s, qp)][rr][1]["anchor"]["kbps"] for qp in QPS]
            da = [cell[(s, qp)][rr][1]["anchor"]["y_psnr"] for qp in QPS]
            rf = [cell[(s, qp)][rr][1]["fast"]["kbps"] for qp in QPS]
            df = [cell[(s, qp)][rr][1]["fast"]["y_psnr"] for qp in QPS]
            bd, bp = calc_bd_rate(ra, da, rf, df), calc_bd_psnr(ra, da, rf, df)
        ms = f"{np.mean(rep_means):.2f} +/- {sd(rep_means):.2f}" if rep_means else "-"
        md.append(f"| {s} | " + " | ".join(cells) + f" | {ms} | " + (f"{bd:+.2f}" if bd is not None else "-") +
                  " | " + (f"{bp:+.3f}" if bp is not None else "-") + f" | {len(reps)} |")
    full = sorted(r for r, v in all_rep_means.items() if len(v) == len(seqs))
    if full:
        tot = [float(np.mean(all_rep_means[r])) for r in full]
        md += ["", f"**Overall (mean over {len(seqs)} sequences, per repetition, {len(full)} complete reps): "
                   f"{np.mean(tot):.2f}% +/- {sd(tot):.2f}**  (reps: " + ", ".join(f"{t:.2f}" for t in tot) + ")"]
    md += ["", "dT = (T_anchor - T_fast) / T_anchor, [user] CPU time, one pinned core, Anchor/Fast interleaved (order alternates by rep)."]
    open(a.out_md, "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
