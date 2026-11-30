# Tổng hợp kết quả benchmark HPC cho paper review

Cập nhật: 2026-11-30 14:30 (+07) — **Track A (Leakage-free RF + `--workers 1`)**. Dữ liệu gốc nằm trong `data/paper_review/*.csv` và `document/paper_review/*.md`.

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
| 0.60 | +8.41% | 1.09x | +0.96% | -0.058 dB |
| 0.55 | +9.65% | 1.11x | +1.11% | -0.066 dB |
| 0.50 | +13.16% | 1.15x | +1.39% | -0.080 dB |

Hạ ngưỡng từ 0.60 xuống 0.50 tăng tiết kiệm thời gian lên 13.16% nhưng BD-Rate tăng từ +0.96% lên +1.39%. T=0.60 giữ BD-Rate dưới 1% với tỉ lệ đánh đổi cân bằng nhất.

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
