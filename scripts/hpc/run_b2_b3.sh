#!/bin/bash
#SBATCH --job-name=VoQuangHung_b2_b3
#SBATCH --output=/datastore/binhvp/VoQuangHung/logs/b2_b3_%j.out
#SBATCH --error=/datastore/binhvp/VoQuangHung/logs/b2_b3_%j.err
#SBATCH --account=uit
#SBATCH --partition=small
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=04:00:00
#SBATCH --gres=gpu:1g.18gb:1

set -euo pipefail
export TMPDIR=/datastore/binhvp/VoQuangHung/.tmp
mkdir -p "$TMPDIR"
source /datastore/binhvp/VoQuangHung/venv/bin/activate

BASE=/datastore/binhvp/VoQuangHung
cd "$BASE/VVCSoftware_VTM"
mkdir -p data/paper_review document/paper_review

SEQS=(Traffic_2560x1600 Cactus_1920x1080 FourPeople_1280x720 BQMall_832x480 BasketballDrill_832x480 BQSquare_416x240)

echo "=== [B2 1/2] Threshold Sweep: Hybrid T=0.65 (--workers 1) ==="
python3 scripts/benchmark_sobel.py \
  --qps 22 27 32 37 --frames 1 --frame_skip 60 --workers 1 \
  --mode hybrid --ai_thresh 0.65 --folder VideoSequences/jvet_ctc --seq "${SEQS[@]}" \
  --output_csv data/paper_review/thresh_hybrid_t065.csv \
  --report_md document/paper_review/THRESH_HYBRID_T065.md

echo "=== [B2 2/2] Threshold Sweep: Hybrid T=0.70 (--workers 1) ==="
python3 scripts/benchmark_sobel.py \
  --qps 22 27 32 37 --frames 1 --frame_skip 60 --workers 1 \
  --mode hybrid --ai_thresh 0.70 --folder VideoSequences/jvet_ctc --seq "${SEQS[@]}" \
  --output_csv data/paper_review/thresh_hybrid_t070.csv \
  --report_md document/paper_review/THRESH_HYBRID_T070.md

echo "=== [B3] Sobel & RF Overhead Profiling ==="
python3 - << 'PYEOF'
import os, re, subprocess, csv

exe = "/datastore/binhvp/VoQuangHung/VTM_prof/bin/EncoderAppStatic"
cfg = "/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/cfg/encoder_intra_vtm.cfg"
vdir = "/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/VideoSequences/jvet_ctc_mf"
core = sorted(os.sched_getaffinity(0))[0]

cases = [
    ("Vidyo1_QCIF", "Vidyo1_176x144_60.yuv", 176, 144, 60, 4),
    ("Mobcal_QCIF", "Mobcal_176x144_25.yuv", 176, 144, 25, 4),
    ("BQSquare",    "BQSquare_416x240_60.yuv", 416, 240, 60, 4),
    ("FourPeople",  "FourPeople_1280x720_60.yuv", 1280, 720, 60, 2),
]
qps = (22, 27, 32, 37)

rows = []
for name, fname, w, h, fr, nf in cases:
    for qp in qps:
        bs = f"/datastore/binhvp/VoQuangHung/.tmp/prof_{name}_q{qp}.vvc"
        cmd = ["taskset", "-c", str(core), exe, "-c", cfg, "-i", os.path.join(vdir, fname),
               "-wdt", str(w), "-hgt", str(h), "-fr", str(fr), "-f", str(nf),
               "-q", str(qp), "-b", bs, "-o", ""]
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
        if os.path.exists(bs):
            os.remove(bs)
        mu = re.search(r"Total Time:\s+([\d.]+)\s+sec\.\s+\[user\]", p.stdout)
        mp = re.search(r"PROF ai_ns=(\d+) ai_calls=(\d+) sobel_ns=(\d+) sobel_calls=(\d+) sobel_frame_ns=(\d+)", p.stdout)
        if not mu or not mp:
            raise RuntimeError(f"Parse failed for {name} QP={qp}:\n" + p.stdout[-500:])
        user_s = float(mu.group(1))
        ai_ns, ai_calls, sobel_ns, sobel_calls, sobel_frame_ns = map(int, mp.groups())
        ai_ms = ai_ns / 1e6
        sobel_ms = (sobel_ns + sobel_frame_ns) / 1e6
        total_oh_ms = ai_ms + sobel_ms
        pct_oh = 100.0 * (total_oh_ms / 1000.0) / user_s if user_s > 0 else 0.0
        rows.append({
            "seq": name, "qp": qp, "frames": nf, "user_s": f"{user_s:.4f}",
            "ai_ms": f"{ai_ms:.3f}", "ai_calls": ai_calls,
            "sobel_ms": f"{sobel_ms:.3f}", "sobel_calls": sobel_calls,
            "sobel_frame_ms": f"{sobel_frame_ns/1e6:.3f}",
            "total_oh_ms": f"{total_oh_ms:.3f}", "oh_pct_of_user": f"{pct_oh:.4f}"
        })
        print(f"{name:12s} QP={qp} user={user_s:.3f}s | ai={ai_ms:.2f}ms ({ai_calls} calls) | sobel={sobel_ms:.2f}ms ({sobel_calls} calls) | total_oh={pct_oh:.3f}%", flush=True)

out_csv = "data/paper_review/b3_profiling.csv"
with open(out_csv, "w", newline="") as f:
    w_csv = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w_csv.writeheader()
    w_csv.writerows(rows)

md = ["# B3 - Sobel & RF Overhead Profiling", "",
      "| Sequence | QP | Frames | User Time (s) | AI RF (ms) | AI Calls | Sobel (ms) | Sobel Calls | Total Overhead (%) |",
      "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for r in rows:
    md.append(f"| {r['seq']} | {r['qp']} | {r['frames']} | {r['user_s']} | {r['ai_ms']} | {r['ai_calls']} | {r['sobel_ms']} | {r['sobel_calls']} | {r['oh_pct_of_user']}% |")
open("document/paper_review/B3_PROFILING.md", "w").write("\n".join(md) + "\n")
print("Saved B3 profiling results.")
PYEOF

echo "=== B2 & B3 Complete ==="
date
