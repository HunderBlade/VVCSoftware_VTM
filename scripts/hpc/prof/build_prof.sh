#!/bin/bash
#SBATCH --job-name=VoQuangHung_build_prof
#SBATCH --output=/datastore/binhvp/VoQuangHung/logs/build_prof_%j.out
#SBATCH --error=/datastore/binhvp/VoQuangHung/logs/build_prof_%j.err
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
source /datastore/binhvp/VoQuangHung/venv/bin/activate
cd /datastore/binhvp/VoQuangHung
rm -rf VTM_prof && mkdir VTM_prof
(cd VVCSoftware_VTM && tar cf - source cmake CMakeLists.txt cfg 2>/dev/null) | tar xf - -C VTM_prof || true
ls VVCSoftware_VTM
cp hpc_scripts/ProfTimer.h VTM_prof/source/Lib/EncoderLib/ProfTimer.h
python3 hpc_scripts/patch_prof.py VTM_prof
cd VTM_prof
cmake -S . -B build_linux -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS="-Wno-error"
cmake --build build_linux --target EncoderApp -j 4
ls -lh bin/EncoderAppStatic
rm -rf build_linux
echo DONE
