# Tổng hợp kết quả benchmark HPC cho paper review

Cập nhật: 2026-12-03 — **Track A (Leakage-free RF + `--workers 1`) + Phase 0 + B1 (kèm recheck `250841`) + B2 + B3**. Dữ liệu gốc nằm trong `data/paper_review/*.csv` và `document/paper_review/*.md`.

## 0. Kiểm chứng kỹ thuật (Giai đoạn 0 — Hoàn tất)

- **Bit-exact Parity (`227784` `VoQuangHung_parity`)**: `COMPLETED` (`ExitCode 0:0`), `PARITY_RESULT=PASS (all 16 cases bit-exact)` khi tắt cả hai cờ (`--FastSobelIntra=0 --FastAIQTMT=0`), đối chiếu `cmp -s` + `SHA-256` trên `BQSquare`, `BQMall`, `FourPeople`, `Cactus` $\times$ 4 QP (`22, 27, 32, 37`).
- **`test_64x64.yuv` (~3 dB trên 1 CTU đơn lẻ)**: Đã xác minh không phải lỗi `InputBitDepth`; `AI-only` cho `1,736 bits / 44.4306 dB` (trùng Anchor), `Sobel-only` cho `1,552 bits / 41.4664 dB` (trùng Hybrid) do Sobel cắt tỉa mode trên 1 CTU đơn lẻ không có MPM lân cận.
- **Biên `M* ± 2` & Tương đương C++/Python**: Đã xác minh `IntraSearch.cpp` kiểm tra `if (m >= 2 && m <= 66)` hợp lệ; `CuSplitPredictor.h` khớp `cu_early_split_model.joblib` trên 500 mẫu (`max diff = 0.000002`, đồng thuận `@0.60 = 100.00%`).

## 1. Môi trường thực nghiệm

| Mục | Giá trị |
|---|---|
| Node | h200node01 (Slurm, partition `small`, 4 vCPU, cgroup 32 GB / node 2.0 TiB) |
| CPU | 2x Intel Xeon Platinum 8480C (56 nhân/socket, 2 luồng/nhân, L3 210 MiB) |
| OS | Ubuntu 24.04, Linux 6.8.0-106 |
| Compiler | GCC 13.3.0, build Release, AVX2 |
| Encoder | VTM 23.0 (`EncoderAppStatic`), All-Intra |
| GPU | NVIDIA H200 (MIG 1g.18gb), **không dùng khi mã hóa** |
| Huấn luyện RF (Track A) | 21 chuỗi `extra_y4m` (tách theo `seq_name`: 14 Train / 3 Val / 4 Test, 80,000 mẫu cân bằng 4 QP), 100% tách biệt khỏi JVET CTC & 4K |
| Cấu hình | QP 22/27/32/37, 1 frame (frame 60), thời gian = CPU `[user]` time, BD-Rate theo PCHIP |

## 2. Ablation (6 chuỗi, chạy đơn luồng `--workers 1`)

Chuỗi: Traffic, Cactus, FourPeople, BQMall, BasketballDrill, BQSquare.

| Cấu hình | Tiết kiệm TB | Tăng tốc | BD-Rate TB | BD-PSNR TB |
|---|---|---|---|---|
| Chỉ Sobel | +4.07% | 1.04x | +0.64% | -0.040 dB |
| Chỉ AI (T=0.60) | +4.15% | 1.04x | +0.18% | -0.009 dB |
| **Hybrid (T=0.60)** | **+8.41%** | 1.09x | +0.96% | -0.058 dB |

Hai thành phần cộng dồn hiệu quả: 4.07% + 4.15% = 8.22% so với 8.41% khi kết hợp.

## 3. Threshold Sweep (Hybrid, 6 chuỗi, đơn luồng `--workers 1`)

| Ngưỡng T | Tiết kiệm TB | Tăng tốc | BD-Rate TB | BD-PSNR TB |
|---|---|---|---|---|
| 0.70 | +5.69% | 1.07x | +0.83% | -0.051 dB |
| 0.65 | +6.38% | 1.08x | +0.75% | -0.047 dB |
| **0.60** | **+8.41%** | **1.09x** | **+0.96%** | **-0.058 dB** |
| 0.55 | +9.65% | 1.11x | +1.11% | -0.066 dB |
| 0.50 | +13.16% | 1.15x | +1.39% | -0.080 dB |

Hạ ngưỡng từ `0.60` xuống `0.50` tăng tiết kiệm thời gian lên `+13.16%` nhưng BD-Rate tăng lên `+1.39%`; nâng ngưỡng lên `0.65`/`0.70` giảm tiết kiệm xuống `+6.38%`/`+5.69%` với BD-Rate `+0.75%`/`+0.83%`. Điểm vận hành `T = 0.60` giữ BD-Rate dưới `1%` với tỉ lệ đánh đổi cân bằng nhất. Chi tiết: [THRESH_HYBRID_T050.md](THRESH_HYBRID_T050.md), [THRESH_HYBRID_T055.md](THRESH_HYBRID_T055.md), [THRESH_HYBRID_T065.md](THRESH_HYBRID_T065.md), [THRESH_HYBRID_T070.md](THRESH_HYBRID_T070.md).

### Profiling Overhead (B3 — `b3_profiling.csv`)
Đo trên `Vidyo1_QCIF`, `Mobcal_QCIF`, `BQSquare` (4 frames), và `FourPeople` (2 frames) qua 4 QP (`22, 27, 32, 37`): tổng overhead của Sobel + Random Forest chiếm **`0.167%–2.108%`** thời gian user (`AI RF`: `0.077–25.969 ms`; `Sobel`: `0.244–1057.838 ms`). Chi tiết: [B3_PROFILING.md](B3_PROFILING.md).

### Thực nghiệm B1 (Multi-frame & 5-rep — `b1_multiframe.csv`)
Chạy lặp 5 lần xen kẽ Anchor/Fast (ghim 1 lõi `taskset`, đảo thứ tự `af`/`fa` theo chẵn lẻ rep) trên **16 frame** (`TemporalSubsampleRatio=8`, `-f 121`) qua 6 chuỗi đại diện (`120 / 120` task hoàn tất qua `232977`, `232978`, `243262`, và recheck đơn tiến trình `BQSquare` QP 37 qua `250841`):
- **Overall (TB 6 chuỗi, per-rep):** **`+9.69% ± 0.48%`** (các rep: `10.07%`, `9.31%`, `10.05%`, `9.05%`, `9.98%`).
- Theo từng chuỗi (mean ± std qua 5 rep): `Traffic` `10.19 ± 0.53%` (`+0.64%` BD-Rate), `Cactus` `11.13 ± 0.61%` (`+0.62%`), `FourPeople` `9.86 ± 0.23%` (`+0.78%`), `BQMall` `9.33 ± 1.22%` (`+0.74%`), `BasketballDrill` `9.67 ± 0.94%` (`+1.33%`), `BQSquare` `8.00 ± 0.45%` (`+1.79%`). Chi tiết: [B1_MULTIFRAME.md](B1_MULTIFRAME.md).

## 4. JVET CTC 18 chuỗi, UHD 4K và 34 chuỗi (chạy đơn luồng `--workers 1`)

| Bộ | Tiết kiệm TB | Tăng tốc | BD-Rate TB | BD-PSNR TB | Workers |
|---|---|---|---|---|---|
| JVET CTC 18 chuỗi (100% unseen) | +8.81% | 1.10x | +0.73% | -0.042 dB | 1 |
| UHD 4K (2 chuỗi Xiph, 100% unseen) | +6.73% | 1.07x | +0.11% | -0.004 dB | 1 |
| 34 chuỗi (CIF/QCIF/WQVGA) | +5.96% | 1.06x | +0.70% | -0.052 dB | 1 |

Chi tiết theo Class/QP: xem [BENCHMARK_JVET_CTC_18SEQ_W1.md](BENCHMARK_JVET_CTC_18SEQ_W1.md), [BENCHMARK_JVET_4K_W1.md](BENCHMARK_JVET_4K_W1.md), và [BENCHMARK_34SEQ_W1.md](BENCHMARK_34SEQ_W1.md).

### Theo nhóm độ phân giải (JVET CTC 18 chuỗi + 4K, đơn luồng)

| Class | Độ phân giải | Số chuỗi | Tiết kiệm TB | BD-Rate TB | BD-PSNR TB |
|---|---|---|---|---|---|
| UHD 4K (Xiph) | 3840x2160 | 2 | +6.73% | +0.11% | -0.004 dB |
| Class A (WQXGA) | 2560x1600 | 2 | +9.29% | +0.61% | -0.033 dB |
| Class B (1080p) | 1920x1080 | 5 | +10.43% | +0.53% | -0.021 dB |
| Class E (720p) | 1280x720 | 3 | +10.21% | +0.75% | -0.035 dB |
| Class C (WVGA) | 832x480 | 4 | +6.85% | +0.79% | -0.045 dB |
| Class D (WQVGA) | 416x240 | 4 | +7.44% | +0.97% | -0.072 dB |

### Theo mức QP (JVET CTC 18 chuỗi, đơn luồng)

| QP | Anchor TB | Fast TB | Tiết kiệm TB (mean per-seq) |
|---|---|---|---|
| 22 | 192.99s | 175.56s | +7.60% |
| 27 | 129.94s | 116.81s | +9.82% |
| 32 | 86.16s | 78.36s | +8.89% |
| 37 | 52.95s | 48.14s | +9.16% |

> [!NOTE]
> **Ghi chú đối chiếu với các lần chạy cũ:**
> Lần chạy 4 workers trước đó (`193208`) bị tranh chấp hyper-threading trên 4 vCPU, thổi phồng tiết kiệm thời gian lên +12.36%. Lần chạy đơn luồng Track A (`208214`–`208218`, mô hình RF huấn luyện tách biệt hoàn toàn trên 21 chuỗi `extra_y4m`) cho kết quả chuẩn xác **+8.81%** (BD-Rate **+0.73%**, BD-PSNR **-0.042 dB**) trên 18 chuỗi JVET CTC, **+6.73%** (BD-Rate **+0.11%**) trên UHD 4K, và **+5.96%** (BD-Rate **+0.70%**) trên 34 chuỗi. Mọi số liệu đưa vào paper và báo cáo đều dùng bộ kết quả Track A đơn luồng này.
