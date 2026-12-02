#!/bin/bash
#SBATCH --job-name=VoQuangHung_b1_recheck
#SBATCH --output=/datastore/binhvp/VoQuangHung/logs/b1_recheck_%j.out
#SBATCH --error=/datastore/binhvp/VoQuangHung/logs/b1_recheck_%j.err
#SBATCH --account=uit
#SBATCH --partition=small
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --gres=gpu:1g.18gb:1
# Re-run B1 timing for BQSquare QP37 (5 reps) with a single worker, so no other
# encoder of ours runs at the same time. The other 3 reserved cores stay idle.
# All non-QP37 BQSquare results are pre-seeded so the worker only runs QP37.

set -euo pipefail
export TMPDIR=/tmp/VoQuangHung_b1r_${SLURM_JOB_ID:-$$}
mkdir -p "$TMPDIR"
trap 'rm -rf "$TMPDIR"' EXIT
source /datastore/binhvp/VoQuangHung/venv/bin/activate

BASE=/datastore/binhvp/VoQuangHung
QDIR="$BASE/b1_recheck_bqsq37"
mkdir -p "$QDIR/results" "$QDIR/locks"
for f in "$BASE"/b1_queue/results/BQSquare_q{22,27,32}_r*.json; do
  cp -n "$f" "$QDIR/results/"
done

echo "Node: $(hostname)  Cores: $(python3 -c 'import os; print(sorted(os.sched_getaffinity(0)))')"
lscpu | grep -E "MHz|Model name" || true

python3 "$BASE/hpc_scripts/b1_worker.py" \
  --anchor "$BASE/VTM23_orig/bin/EncoderAppStatic" \
  --fast "$BASE/VVCSoftware_VTM/bin/EncoderAppStatic" \
  --cfg "$BASE/VVCSoftware_VTM/cfg/encoder_intra_vtm.cfg" \
  --video-dir "$BASE/VVCSoftware_VTM/VideoSequences/jvet_ctc_mf" \
  --queue-dir "$QDIR" --reps 5 --span 121 --ratio 8 --frames 16 --skip 0 \
  --seqs BQSquare

echo "=== B1 recheck BQSquare QP37 done ==="
date
