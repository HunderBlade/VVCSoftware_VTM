[English](README.md) | **Tiếng Việt**

# Bộ mã hóa VVC All-Intra nhanh (VTM 23.0) — Kết hợp Sobel Gradient & Random Forest

[![Base](https://img.shields.io/badge/Base-VTM%2023.0-blue.svg)](https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM)
[![Standard](https://img.shields.io/badge/Standard-VVC%20%2F%20H.266-informational.svg)](https://www.itu.int/rec/T-REC-H.266)
[![License](https://img.shields.io/badge/License-BSD--3--Clause-green.svg)](COPYING)
[![Parity](https://img.shields.io/badge/Parity-Bit--Exact%20Verified-brightgreen.svg)](document/reports/PAPER_REVIEW_SUMMARY.md)

Framework **tối ưu tốc độ mã hóa All-Intra** được tích hợp trực tiếp vào phần mềm tham chiếu **VVC Test Model (VTM 23.0)** (`Rec. ITU-T H.266 | ISO/IEC 23090-3`). Bằng cách kết hợp **module cắt tỉa chế độ intra bằng toán tử biên Sobel 3×3 thích ứng** và **module dừng sớm phân hoạch QTMT bằng Random Forest không rò rỉ dữ liệu**, framework giảm **8,81%** thời gian mã hóa trên tập 18 chuỗi JVET CTC với mức tăng **BD-Rate chỉ +0,73%** (`-0,042 dB` BD-PSNR), đồng thời đảm bảo **trùng khớp từng bit (bit-exact)** với VTM 23.0 gốc khi tắt các cờ tối ưu.

---

## Đóng góp chính

- **Tích hợp dạng module vào VTM 23.0:** Chỉ chỉnh sửa trong `source/Lib/EncoderLib/` và `source/App/EncoderApp/`. Thư viện dùng chung (`CommonLib`), bộ giải mã (`DecoderApp`) và các file cấu hình chuẩn được giữ nguyên hoàn toàn.
- **Module 1 — Cắt tỉa chế độ Intra bằng Sobel 3×3 thích ứng ([`IntraSearch.cpp`](source/Lib/EncoderLib/IntraSearch.cpp)):**
  - Tính gradient hướng Sobel 3×3 chuẩn hóa theo **độ sâu bit nội bộ 10-bit** của VTM.
  - Thích ứng số lượng ứng viên góc (`3` hoặc `5` mode qua tham số `--SobelSharpnessThresh`, mặc định `0.28`) theo QP và độ phức tạp biên của khung hình.
  - Ánh xạ hướng biên chủ đạo sang đúng **bảng 65 chế độ góc VVC** (mode 2–66), luôn bảo toàn các **Most Probable Modes (MPMs)** và bỏ qua bước tinh chỉnh SATD Hadamard dư thừa cho mode lẻ.
- **Module 2 — Dừng sớm phân hoạch QTMT bằng Random Forest ([`CuSplitPredictor.h`](source/Lib/EncoderLib/CuSplitPredictor.h), [`EncCu.cpp`](source/Lib/EncoderLib/EncCu.cpp)):**
  - Mô hình **Random Forest 12 cây, độ sâu 6** huấn luyện trên **80.000 mẫu sub-CTU cân bằng theo QP** (`16×16` đến `32×32` ở `QP ∈ {22, 27, 32, 37}`) từ **21 chuỗi `extra_y4m` độc lập** (chia tập Train/Val/Test theo cấp chuỗi video, tách biệt 100% khỏi tập JVET CTC và UHD 4K).
  - Xuất tự động thành tệp header C++ độc lập **107,3 KB** (`CuSplitPredictor.h`), khớp với `cu_early_split_model.joblib` với `max diff = 0.000002` (đồng thuận `100,00%` tại `τ = 0.60`).
  - Thực hiện dừng sớm `NO_SPLIT` khi `P(NO_SPLIT) ≥ τ` (`--FastAIQTMTThresh`, mặc định `0.60`), kèm cơ chế bảo vệ Dual-Tree.
- **Kiểm chứng Bit-Exact Parity:** Khi tắt cả hai cờ (`--FastSobelIntra=0 --FastAIQTMT=0`), bitstream đầu ra trùng khớp từng bit (`cmp -s` + `SHA-256` trên 16 kịch bản) với VTM 23.0 gốc.

---

## Kiến trúc hệ thống

![Kiến trúc Framework Hybrid Sobel + Random Forest](document/paper/figures/fig1_architecture.png)

---

## Kết quả thực nghiệm

Toàn bộ benchmark chính được đo ở **chế độ đơn tiến trình (`--workers 1`)** trên hệ thống HPC (`2× Intel Xeon Platinum 8480C`, Ubuntu 24.04, GCC 13.3.0 Release, AVX2, All-Intra, `QP ∈ {22, 27, 32, 37}`, BD-Rate tính theo PCHIP) với dữ liệu kiểm thử **hoàn toàn chưa từng xuất hiện khi huấn luyện** (Track A).

### Tổng hợp kết quả Benchmark (Track A & B1 Multi-Frame)

| Bộ kiểm thử | Số chuỗi | Tiết kiệm thời gian | Tăng tốc | BD-Rate | BD-PSNR | Chế độ đo |
|---|---:|---:|---:|---:|---:|---|
| **JVET CTC (100% unseen)** | 18 | **-8,81%** | 1,10× | **+0,73%** | -0,042 dB | 1 frame, `--workers 1` |
| **UHD 4K Xiph (100% unseen)** | 2 | **-6,73%** | 1,07× | **+0,11%** | -0,004 dB | 1 frame, `--workers 1` |
| **34 chuỗi chuẩn (CIF/QCIF/WQVGA)** | 34 | **-5,96%** | 1,06× | **+0,70%** | -0,052 dB | 1 frame, `--workers 1` |
| **B1 Multi-Frame (lặp 5 lần, ghim lõi)** | 6 | **-9,69% ± 0,48%** | 1,11× | **+0,98%** | — | 16 frame, `taskset` |

### Thử nghiệm bóc tách Ablation (6 chuỗi đại diện, `--workers 1`)

Các chuỗi: `Traffic`, `Cactus`, `FourPeople`, `BQMall`, `BasketballDrill`, `BQSquare`.

| Cấu hình | Tiết kiệm TB | Tăng tốc | BD-Rate TB | BD-PSNR TB |
|---|---:|---:|---:|---:|
| Chỉ Sobel (`--FastAIQTMT=0`) | -4,07% | 1,04× | +0,64% | -0,040 dB |
| Chỉ AI (`--FastSobelIntra=0`, `T=0.60`) | -4,15% | 1,04× | +0,18% | -0,009 dB |
| **Hybrid (`T=0.60`)** | **-8,41%** | **1,09×** | **+0,96%** | **-0,058 dB** |

> **Chi phí thực thi (Profiling B3):** Tổng overhead của hai module Sobel + Random Forest chỉ chiếm **0,167%–2,108%** thời gian CPU user của bộ mã hóa. Xem chi tiết từng chuỗi, khảo sát ngưỡng (`T ∈ [0.50, 0.70]`) và log profiling tại [PAPER_REVIEW_SUMMARY.md](document/reports/PAPER_REVIEW_SUMMARY.md) và [`document/paper_review/`](document/paper_review/).

![Kết quả Benchmark trên 34 chuỗi](document/paper/figures/fig3_benchmark_34seq.png)

---

## Tham số dòng lệnh (CLI Options)

Bốn tham số điều khiển khi chạy được khai báo trong [`EncAppCfg.cpp`](source/App/EncoderApp/EncAppCfg.cpp) và [`EncCfg.h`](source/Lib/EncoderLib/EncCfg.h):

| Tham số | Kiểu | Mặc định | Mô tả |
|---|---|---|---|
| `--FastSobelIntra` | `bool` | `true` (`1`) | Bật/tắt cắt tỉa chế độ intra nhanh bằng phân tích biên Sobel 3×3 |
| `--SobelSharpnessThresh` | `double` | `0.28` | Ngưỡng tỉ số độ sắc nét chọn 3 hoặc 5 mode góc Sobel |
| `--FastAIQTMT` | `bool` | `true` (`1`) | Bật/tắt dừng sớm phân hoạch QTMT (`NO_SPLIT`) bằng Random Forest |
| `--FastAIQTMTThresh` | `double` | `0.60` | Ngưỡng xác suất `P(NO_SPLIT)` để dừng sớm phân hoạch QTMT |

---

## Hướng dẫn cài đặt & chạy nhanh (Quick Start)

### 1. Clone mã nguồn

```bash
git clone https://github.com/HunderBlade/VVCSoftware_VTM.git
cd VVCSoftware_VTM
```

### 2. Biên dịch (64-bit Release)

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

Các file thực thi (`EncoderApp` / `EncoderAppStatic` và `DecoderApp`) sẽ nằm trong thư mục `bin/`.

### 3. Chạy bộ mã hóa

```bash
# Chế độ Hybrid Fast (Sobel + AI QTMT, cấu hình mặc định)
./bin/EncoderAppStatic -c cfg/encoder_intra_vtm.cfg \
  -i input.yuv -wdt 1920 -hgt 1080 -fr 50 -f 16 -q 32 -b str_fast.bin

# Tùy chỉnh ngưỡng dừng sớm QTMT (tăng tốc mạnh hơn)
./bin/EncoderAppStatic -c cfg/encoder_intra_vtm.cfg \
  -i input.yuv -wdt 1920 -hgt 1080 -fr 50 -f 16 -q 32 \
  --FastAIQTMTThresh=0.55 -b str_fast_t055.bin

# Chế độ Anchor Bit-Exact (trùng khớp tuyệt đối với VTM 23.0 gốc)
./bin/EncoderAppStatic -c cfg/encoder_intra_vtm.cfg \
  -i input.yuv -wdt 1920 -hgt 1080 -fr 50 -f 16 -q 32 \
  --FastSobelIntra=0 --FastAIQTMT=0 -b str_anchor.bin

# Kiểm tra giải mã bitstream bằng DecoderApp chuẩn của VTM
./bin/DecoderAppStatic -b str_fast.bin -o rec_fast.yuv
```

<details>
<summary>Hướng dẫn biên dịch VTM 23.0 gốc (CMake, Make, Xcode, MSYS2/MinGW)</summary>

Nên biên dịch **phiên bản 64-bit** (bản 32-bit bị giới hạn 2 GB RAM, không đủ cho video độ phân giải cao).

- **macOS Xcode:** `mkdir build && cd build && cmake .. -G "Xcode"`
- **GCC tùy chọn trên macOS/Linux:** `cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-9 -DCMAKE_CXX_COMPILER=g++-9`
- **Make wrapper (Linux/macOS):** `make all` tại thư mục gốc
- **MSYS2 / MinGW (Windows):** `make all toolset=gcc` (cần `mingw-w64-x86_64-toolchain` và `mingw-w64-x86_64-cmake`)
- **Sổ tay VTM gốc:** xem [`document/vtm_ref/software-manual.pdf`](document/vtm_ref/software-manual.pdf)

</details>

---

## Pipeline huấn luyện ML & Benchmark

Các script Python và Slurm phục vụ trích xuất dữ liệu, huấn luyện Random Forest không rò rỉ, khảo sát tham số và tính BD-Rate nằm trong [`scripts/`](scripts/):

| Script | Chức năng |
|---|---|
| [`scripts/extract_dataset.py`](scripts/extract_dataset.py) | Trích xuất đặc trưng CU & nhãn phân hoạch từ encoder |
| [`scripts/train_cu_model.py`](scripts/train_cu_model.py) | Huấn luyện Random Forest 12 cây độ sâu 6 và xuất `CuSplitPredictor.h` |
| [`scripts/benchmark_sobel.py`](scripts/benchmark_sobel.py) | Chạy benchmark cục bộ (Sobel/Hybrid) và tính BD-Rate |
| [`scripts/sweep_sobel_sharpness.py`](scripts/sweep_sobel_sharpness.py) | Khảo sát tham số `--SobelSharpnessThresh` |
| [`scripts/bd_rate.py`](scripts/bd_rate.py) | Tính Bjontegaard Delta Rate (BD-Rate / BD-PSNR) bằng nội suy PCHIP |
| [`scripts/hpc/`](scripts/hpc/) | Script Slurm HPC cho Phase 0 parity, Track A, B1 multi-frame và B3 profiling |

---

## Cấu trúc thư mục & Tài liệu

```text
VVCSoftware_VTM/
├── source/
│   ├── App/EncoderApp/            # Tham số CLI (--FastSobelIntra, --SobelSharpnessThresh, --FastAIQTMT*)
│   └── Lib/EncoderLib/            # IntraSearch.cpp (Sobel), EncCu.cpp & CuSplitPredictor.h (RF QTMT)
├── scripts/                       # Trích xuất dữ liệu, huấn luyện RF, BD-Rate, sweep, script Slurm HPC
├── data/
│   ├── models/                    # Mô hình joblib đã huấn luyện (cu_early_split_model.joblib)
│   └── paper_review/              # Dữ liệu CSV benchmark gốc (Track A, B1, B3, ablation, sweep)
├── document/
│   ├── README.md                  # Trang chỉ mục toàn bộ tài liệu
│   ├── paper/                     # Bài báo IEEE LaTeX (paper_en.pdf, paper_vi.pdf) & hình vẽ
│   ├── paper_review/              # 12 báo cáo thực nghiệm chi tiết
│   ├── reports/                   # Báo cáo tổng hợp (PAPER_REVIEW_SUMMARY.md, BAO_CAO_DO_AN.md)
│   ├── thesis/                    # Báo cáo đồ án tốt nghiệp (.docx/.md), slide 18 trang, kịch bản & Q&A
│   ├── guides/                    # Hướng dẫn cài đặt, 38 câu hỏi bảo vệ, từ điển thuật ngữ
│   └── vtm_ref/                   # Tài liệu kỹ thuật gốc JVET VTM 23.0 & DTrace
├── cfg/                           # Cấu hình chuẩn của VTM encoder
├── README.md                      # README tiếng Anh
└── README.vi.md                   # README tiếng Việt (file này)
```

Xem danh mục tài liệu đầy đủ (bao gồm Báo cáo đồ án tốt nghiệp, Slide thuyết trình, Kịch bản bảo vệ, Bộ câu hỏi Q&A, Từ điển thuật ngữ và Bài báo IEEE) tại [`document/README.md`](document/README.md).

---

## Tác giả & Trích dẫn

**Võ Quang Hưng (Vo Quang Hung)**  
Khoa Công nghệ Thông tin, Trường Đại học Công nghệ Thông tin — Đại học Quốc gia TP.HCM (UIT, VNU-HCM)  
GitHub: [@HunderBlade](https://github.com/HunderBlade)

Nếu bạn sử dụng mã nguồn hoặc kết quả thực nghiệm này cho nghiên cứu, vui lòng trích dẫn:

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

## Giấy phép & Ghi nhận

Dự án được phát triển dựa trên phần mềm tham chiếu **JVET VVC Test Model (VTM 23.0)** ([`https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM`](https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM)) của ITU-T VCEG và ISO/IEC MPEG. Mã nguồn được phát hành theo giấy phép **BSD-3-Clause License** — xem chi tiết trong [`COPYING`](COPYING).
