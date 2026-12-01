#!/bin/bash
#SBATCH --job-name=VoQuangHung_b1_w
#SBATCH --output=/datastore/binhvp/VoQuangHung/logs/b1_w_%j.out
#SBATCH --error=/datastore/binhvp/VoQuangHung/logs/b1_w_%j.err
#SBATCH --account=uit
#SBATCH --partition=small
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=24:00:00
#SBATCH --gres=gpu:1g.18gb:1

set -euo pipefail
export TMPDIR=/tmp/VoQuangHung_b1_${SLURM_JOB_ID:-$$}
mkdir -p "$TMPDIR"
trap 'rm -rf "$TMPDIR"' EXIT
source /datastore/binhvp/VoQuangHung/venv/bin/activate

BASE=/datastore/binhvp/VoQuangHung
ANCHOR="$BASE/VTM23_orig/bin/EncoderAppStatic"
FAST="$BASE/VVCSoftware_VTM/bin/EncoderAppStatic"
CFG="$BASE/VVCSoftware_VTM/cfg/encoder_intra_vtm.cfg"
VDIR="$BASE/VVCSoftware_VTM/VideoSequences/jvet_ctc_mf"
QDIR="$BASE/b1_queue"
mkdir -p "$QDIR" "$BASE/VVCSoftware_VTM/data/paper_review" "$BASE/VVCSoftware_VTM/document/paper_review"

CORES=($(python3 -c "import os; print(' '.join(map(str, sorted(os.sched_getaffinity(0)))))"))
echo "Allocated cores: ${CORES[*]}"

PIDS=()
for c in "${CORES[@]}"; do
  taskset -c "$c" python3 "$BASE/hpc_scripts/b1_worker.py" \
    --anchor "$ANCHOR" --fast "$FAST" --cfg "$CFG" --video-dir "$VDIR" \
    --queue-dir "$QDIR" --reps 5 --span 121 --ratio 8 --frames 16 --skip 0 \
    --seqs Traffic Cactus FourPeople BQMall BasketballDrill BQSquare &
  PIDS+=($!)
done

FAIL=0
for pid in "${PIDS[@]}"; do
  if ! wait "$pid"; then
    FAIL=1
  fi
done
if [ "$FAIL" -ne 0 ]; then
  echo "One or more B1 workers failed!"
  exit 1
fi

DONE_COUNT=$(ls -1 "$QDIR/results"/*.json 2>/dev/null | wc -l)
echo "Worker job finished. Results count: $DONE_COUNT / 120"
if [ "$DONE_COUNT" -eq 120 ] && mkdir "$QDIR/agg.lock" 2>/dev/null; then
  python3 "$BASE/hpc_scripts/b1_aggregate.py" \
    --queue-dir "$QDIR" \
    --out-csv "$BASE/VVCSoftware_VTM/data/paper_review/b1_multiframe.csv" \
    --out-md  "$BASE/VVCSoftware_VTM/document/paper_review/B1_MULTIFRAME.md"
  echo "=== B1 Aggregate Complete ==="
fi
date
