**English** | [Tiếng Việt](README.vi.md)

# Fast All-Intra VVC Encoder (VTM 23.0) — Hybrid Sobel Gradient & Random Forest

[![Base](https://img.shields.io/badge/Base-VTM%2023.0-blue.svg)](https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM)
[![Standard](https://img.shields.io/badge/Standard-VVC%20%2F%20H.266-informational.svg)](https://www.itu.int/rec/T-REC-H.266)
[![License](https://img.shields.io/badge/License-BSD--3--Clause-green.svg)](COPYING)
[![Parity](https://img.shields.io/badge/Parity-Bit--Exact%20Verified-brightgreen.svg)](document/reports/PAPER_REVIEW_SUMMARY.md)

A hybrid **fast All-Intra optimization framework** integrated directly into the **VVC Test Model reference software (VTM 23.0)** (`Rec. ITU-T H.266 | ISO/IEC 23090-3`). By combining a **bit-depth- and content-adaptive 3×3 Sobel intra mode pruning module** with a **leakage-free Random Forest QTMT early-termination module**, the framework reduces All-Intra encoding time by **8.81%** on the 18-sequence JVET CTC subset with only **+0.73% BD-Rate** (`-0.042 dB` BD-PSNR), while preserving **100% bit-exact parity** with unmodified VTM 23.0 when disabled.

---

## Key Contributions

- **Modular VTM 23.0 Integration:** Confined strictly to `source/Lib/EncoderLib/` and `source/App/EncoderApp/`. The common library (`CommonLib`), decoder (`DecoderApp`), and standard configuration files remain untouched.
- **Module 1 — Adaptive 3×3 Sobel Intra Mode Pruning ([`IntraSearch.cpp`](source/Lib/EncoderLib/IntraSearch.cpp)):**
  - Computes 3×3 Sobel directional gradients normalized to VTM's **10-bit internal bit-depth**.
  - Adapts candidate list size (`3` vs `5` angular modes via `--SobelSharpnessThresh`, default `0.28`) based on QP and frame-level gradient complexity.
  - Maps dominant edge orientation onto the exact **VVC 65-angular mode table** (modes 2–66), always preserving **Most Probable Modes (MPMs)** and skipping redundant odd-mode Hadamard SATD passes.
- **Module 2 — Random Forest QTMT Early Termination ([`CuSplitPredictor.h`](source/Lib/EncoderLib/CuSplitPredictor.h), [`EncCu.cpp`](source/Lib/EncoderLib/EncCu.cpp)):**
  - **12-tree, depth-6 Random Forest** trained on **80,000 QP-balanced sub-CTU samples** (`16×16` to `32×32` across `QP ∈ {22, 27, 32, 37}`) extracted from **21 disjoint `extra_y4m` sequences** (sequence-level train/val/test split, zero overlap with JVET CTC or 4K test sets).
  - Exported as a dependency-free **107.3 KB C++ header** (`CuSplitPredictor.h`) matching `cu_early_split_model.joblib` within `max diff = 0.000002` (`100.00%` agreement at `τ = 0.60`).
  - Performs early `NO_SPLIT` termination when `P(NO_SPLIT) ≥ τ` (`--FastAIQTMTThresh`, default `0.60`), with Dual-Tree safeguards.
- **Bit-Exact Parity Verified:** Disabling both runtime flags (`--FastSobelIntra=0 --FastAIQTMT=0`) produces bitstreams **bit-exact** (`cmp -s` + `SHA-256` verified across 16 test cases) to unmodified VTM 23.0.

---

## Architecture

![Hybrid Sobel + Random Forest Framework Architecture](document/paper/figures/fig1_architecture.png)

---

## Experimental Results

All main benchmarks were measured in **single-process execution (`--workers 1`)** on an HPC node (`2× Intel Xeon Platinum 8480C`, Ubuntu 24.04, GCC 13.3.0 Release, AVX2, All-Intra, `QP ∈ {22, 27, 32, 37}`, BD-Rate via PCHIP) with **zero train/test overlap** (Track A).

### Overall Benchmark Summary (Track A & B1 Multi-Frame)

| Test Set | Sequences | Time Saving | Speedup | BD-Rate | BD-PSNR | Mode |
|---|---:|---:|---:|---:|---:|---|
| **JVET CTC (100% unseen)** | 18 | **-8.81%** | 1.10× | **+0.73%** | -0.042 dB | 1-frame, `--workers 1` |
| **UHD 4K Xiph (100% unseen)** | 2 | **-6.73%** | 1.07× | **+0.11%** | -0.004 dB | 1-frame, `--workers 1` |
| **Standard Set (CIF/QCIF/WQVGA)** | 34 | **-5.96%** | 1.06× | **+0.70%** | -0.052 dB | 1-frame, `--workers 1` |
| **B1 Multi-Frame (5-rep pinned core)** | 6 | **-9.69% ± 0.48%** | 1.11× | **+0.98%** | — | 16 frames, `taskset` |

### Ablation Study (6 Representative Sequences, `--workers 1`)

Sequences: `Traffic`, `Cactus`, `FourPeople`, `BQMall`, `BasketballDrill`, `BQSquare`.

| Configuration | Avg Time Saving | Speedup | Avg BD-Rate | Avg BD-PSNR |
|---|---:|---:|---:|---:|
| Sobel Only (`--FastAIQTMT=0`) | -4.07% | 1.04× | +0.64% | -0.040 dB |
| AI Only (`--FastSobelIntra=0`, `T=0.60`) | -4.15% | 1.04× | +0.18% | -0.009 dB |
| **Hybrid (`T=0.60`)** | **-8.41%** | **1.09×** | **+0.96%** | **-0.058 dB** |

> **Runtime Overhead (B3 Profiling):** Combined execution overhead of the Sobel + Random Forest modules accounts for only **0.167%–2.108%** of total encoder CPU user time. Full per-sequence tables, threshold sweeps (`T ∈ [0.50, 0.70]`), and profiling logs are available in [PAPER_REVIEW_SUMMARY.md](document/reports/PAPER_REVIEW_SUMMARY.md) and [`document/paper_review/`](document/paper_review/).

![34-Sequence Benchmark Results](document/paper/figures/fig3_benchmark_34seq.png)

---

## Runtime CLI Options

Four encoder CLI parameters are added in [`EncAppCfg.cpp`](source/App/EncoderApp/EncAppCfg.cpp) and [`EncCfg.h`](source/Lib/EncoderLib/EncCfg.h):

| Option | Type | Default | Description |
|---|---|---|---|
| `--FastSobelIntra` | `bool` | `true` (`1`) | Enable 3×3 Sobel edge-analysis fast intra mode pruning |
| `--SobelSharpnessThresh` | `double` | `0.28` | Sharpness ratio threshold for selecting 3 vs 5 Sobel angular modes |
| `--FastAIQTMT` | `bool` | `true` (`1`) | Enable Random Forest fast QTMT early `NO_SPLIT` termination |
| `--FastAIQTMTThresh` | `double` | `0.60` | `P(NO_SPLIT)` probability threshold for QTMT early termination |

---

## Quick Start (Build & Run)

### 1. Clone the Repository

```bash
git clone https://github.com/HunderBlade/VVCSoftware_VTM.git
cd VVCSoftware_VTM
```

### 2. Build (64-bit Release)

**Linux / macOS (CMake + GCC/Clang):**

```bash
mkdir -p build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
```

**Windows (Visual Studio 2022, 64-bit):**

```powershell
mkdir build; cd build
cmake .. -G "Visual Studio 17 2022" -A x64
cmake --build . --config Release --parallel
```

The compiled binaries (`EncoderApp` / `EncoderAppStatic` and `DecoderApp`) are placed in `bin/`.

### 3. Run the Encoder

```bash
# Hybrid Fast Mode (Sobel + AI QTMT, default settings)
./bin/EncoderAppStatic -c cfg/encoder_intra_vtm.cfg \
  -i input.yuv -wdt 1920 -hgt 1080 -fr 50 -f 16 -q 32 -b str_fast.bin

# Custom QTMT threshold (more aggressive speed-up)
./bin/EncoderAppStatic -c cfg/encoder_intra_vtm.cfg \
  -i input.yuv -wdt 1920 -hgt 1080 -fr 50 -f 16 -q 32 \
  --FastAIQTMTThresh=0.55 -b str_fast_t055.bin

# Bit-Exact Anchor Mode (identical to unmodified VTM 23.0)
./bin/EncoderAppStatic -c cfg/encoder_intra_vtm.cfg \
  -i input.yuv -wdt 1920 -hgt 1080 -fr 50 -f 16 -q 32 \
  --FastSobelIntra=0 --FastAIQTMT=0 -b str_anchor.bin

# Verify bitstream decoding with standard VTM DecoderApp
./bin/DecoderAppStatic -b str_fast.bin -o rec_fast.yuv
```

<details>
<summary>Original VTM 23.0 Build Instructions (CMake, Make, Xcode, MSYS2/MinGW)</summary>

Although CMake may be able to generate 32-bit binaries, **it is strongly recommended to build 64-bit binaries** (32-bit binaries cannot access >2 GB RAM).

- **macOS Xcode:** `mkdir build && cd build && cmake .. -G "Xcode"`
- **Custom GCC on macOS/Linux:** `cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-9 -DCMAKE_CXX_COMPILER=g++-9`
- **Make wrapper (Linux/macOS):** `make all` in the repository root
- **MSYS2 / MinGW (Windows):** `make all toolset=gcc` (requires `mingw-w64-x86_64-toolchain` and `mingw-w64-x86_64-cmake`)
- **Upstream VTM manual:** see [`document/vtm_ref/software-manual.pdf`](document/vtm_ref/software-manual.pdf)

</details>

---

## ML Training & Benchmark Pipeline

Python and Slurm scripts for dataset extraction, leakage-free RF training, parameter sweeps, and BD-Rate evaluation are located in [`scripts/`](scripts/):

| Script | Purpose |
|---|---|
| [`scripts/extract_dataset.py`](scripts/extract_dataset.py) | Extract CU features & split labels from encoder runs |
| [`scripts/train_cu_model.py`](scripts/train_cu_model.py) | Train 12-tree depth-6 Random Forest and export `CuSplitPredictor.h` |
| [`scripts/benchmark_sobel.py`](scripts/benchmark_sobel.py) | Run local Sobel/Hybrid benchmarks and compute BD-Rate |
| [`scripts/sweep_sobel_sharpness.py`](scripts/sweep_sobel_sharpness.py) | Sweep `--SobelSharpnessThresh` values |
| [`scripts/bd_rate.py`](scripts/bd_rate.py) | PCHIP-based Bjontegaard Delta Rate (BD-Rate / BD-PSNR) calculator |
| [`scripts/hpc/`](scripts/hpc/) | Slurm HPC scripts for Phase 0 parity, Track A, B1 multi-frame, and B3 profiling |

---

## Repository Structure & Documentation

```text
VVCSoftware_VTM/
├── source/
│   ├── App/EncoderApp/            # CLI options (--FastSobelIntra, --SobelSharpnessThresh, --FastAIQTMT*)
│   └── Lib/EncoderLib/            # IntraSearch.cpp (Sobel), EncCu.cpp & CuSplitPredictor.h (RF QTMT)
├── scripts/                       # Dataset extraction, RF training, BD-Rate, sweeps, HPC Slurm scripts
├── data/
│   ├── models/                    # Trained joblib models (cu_early_split_model.joblib)
│   └── paper_review/              # Raw CSV benchmark logs (Track A, B1, B3, ablations, sweeps)
├── document/
│   ├── README.md                  # Full documentation index
│   ├── paper/                     # IEEE LaTeX manuscripts (paper_en.pdf, paper_vi.pdf) & figures
│   ├── paper_review/              # 12 detailed experimental reports
│   ├── reports/                   # Summary reports (PAPER_REVIEW_SUMMARY.md, BAO_CAO_DO_AN.md)
│   ├── thesis/                    # Graduation thesis (.docx/.md), 18-slide defense deck, script & Q&A
│   ├── guides/                    # Setup guides, 38-question defense Q&A, terminology glossary
│   └── vtm_ref/                   # Official JVET VTM 23.0 software manual & DTrace docs
├── cfg/                           # Standard VTM encoder configurations
├── README.md                      # English README (this file)
└── README.vi.md                   # Vietnamese README
```

For the complete documentation index (including Vietnamese graduation thesis, defense slides, Q&A guides, and IEEE papers), see [`document/README.md`](document/README.md).

---

## Author & Citation

**Vo Quang Hung**  
Faculty of Information Technology, University of Information Technology — Vietnam National University Ho Chi Minh City (UIT, VNU-HCM)  
GitHub: [@HunderBlade](https://github.com/HunderBlade)

If you use this codebase or experimental results in your research, please cite:

```bibtex
@misc{vo2026hybridvtm,
  author       = {Vo, Quang Hung},
  title        = {A Hybrid Sobel Gradient and Random Forest Fast Intra Coding Framework for VVC Reference Software VTM 23.0},
  year         = {2026},
  howpublished = {\url{https://github.com/HunderBlade/VVCSoftware_VTM}},
  note         = {Faculty of Information Technology, University of Information Technology, VNU-HCM}
}
```

---

## License & Acknowledgements

This project is built upon **JVET VVC Test Model (VTM 23.0)** ([`https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM`](https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM)) developed jointly by ITU-T VCEG and ISO/IEC MPEG. All source code is distributed under the **BSD-3-Clause License** — see [`COPYING`](COPYING) for details.
