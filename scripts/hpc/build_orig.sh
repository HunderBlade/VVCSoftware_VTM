#!/bin/bash
#SBATCH --job-name=VoQuangHung_build_orig
#SBATCH --output=/datastore/binhvp/VoQuangHung/logs/build_orig_%j.out
#SBATCH --error=/datastore/binhvp/VoQuangHung/logs/build_orig_%j.err
#SBATCH --account=uit
#SBATCH --partition=small
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --gres=gpu:1g.18gb:1
set -euo pipefail
export TMPDIR=/datastore/binhvp/VoQuangHung/.tmp
export CCACHE_DIR=/datastore/binhvp/VoQuangHung/.cache/ccache
mkdir -p "$TMPDIR"
source /datastore/binhvp/VoQuangHung/venv/bin/activate
cd /datastore/binhvp/VoQuangHung
rm -rf VTM23_orig && mkdir VTM23_orig && tar xzf vtm23_src.tar.gz -C VTM23_orig
cd VTM23_orig
cmake -S . -B build_linux -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS="-Wno-error"
cmake --build build_linux --target EncoderApp -j 4
ls -lh bin/EncoderAppStatic
./bin/EncoderAppStatic --version 2>&1 | head -2 || true
rm -rf build_linux
echo DONE
