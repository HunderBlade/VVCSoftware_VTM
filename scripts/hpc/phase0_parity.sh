#!/bin/bash
#SBATCH --job-name=VoQuangHung_parity
#SBATCH --output=/datastore/binhvp/VoQuangHung/logs/parity_%j.out
#SBATCH --error=/datastore/binhvp/VoQuangHung/logs/parity_%j.err
#SBATCH --account=uit
#SBATCH --partition=small
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=01:30:00
#SBATCH --gres=gpu:1g.18gb:1

set -euo pipefail
ORIG=/datastore/binhvp/VoQuangHung/VTM23_orig/bin/EncoderAppStatic
MOD=/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/bin/EncoderAppStatic
CFG=/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/cfg/encoder_intra_vtm.cfg
VDIR=/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/VideoSequences/jvet_ctc_mf
TMP=/tmp/VoQuangHung_parity_$$
mkdir -p "$TMP"
trap 'rm -rf "$TMP"' EXIT

CASES=(
  "BQSquare:BQSquare_416x240_60.yuv:416:240:60:2"
  "BQMall:BQMall_832x480_60.yuv:832:480:60:2"
  "FourPeople:FourPeople_1280x720_60.yuv:1280:720:60:1"
  "Cactus:Cactus_1920x1080_50.yuv:1920:1080:50:1"
)

ALL_OK=1
for c in "${CASES[@]}"; do
  IFS=":" read -r name fname w h fr nf <<< "$c"
  for qp in 22 27 32 37; do
    b_orig="$TMP/${name}_q${qp}_orig.vvc"
    b_mod="$TMP/${name}_q${qp}_mod.vvc"
    "$ORIG" -c "$CFG" -i "$VDIR/$fname" -wdt "$w" -hgt "$h" -fr "$fr" -f "$nf" -q "$qp" -b "$b_orig" -o "" > /dev/null
    "$MOD"  -c "$CFG" -i "$VDIR/$fname" -wdt "$w" -hgt "$h" -fr "$fr" -f "$nf" -q "$qp" --FastSobelIntra=0 --FastAIQTMT=0 -b "$b_mod" -o "" > /dev/null
    h_orig=$(sha256sum "$b_orig" | cut -d' ' -f1)
    h_mod=$(sha256sum "$b_mod" | cut -d' ' -f1)
    sz=$(stat -c%s "$b_orig")
    if cmp -s "$b_orig" "$b_mod"; then
      echo "[MATCH] $name QP=$qp frames=$nf bytes=$sz sha256=$h_orig"
    else
      echo "[MISMATCH] $name QP=$qp frames=$nf orig=$h_orig mod=$h_mod"
      ALL_OK=0
    fi
  done
done

if [ "$ALL_OK" -eq 1 ]; then
  echo "PARITY_RESULT=PASS (all 16 cases bit-exact)"
else
  echo "PARITY_RESULT=FAIL"
  exit 1
fi
