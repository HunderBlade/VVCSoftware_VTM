# Nhật ký phiên làm việc HPC (VTM benchmark cho paper review)

Cập nhật lần cuối: 2026-11-30 14:30 (+07)
Conversation ID: `87de00c0-715f-456b-bb00-90aa916f7100`

## 1. Kết nối và quy định

- SSH: `ssh binhvp@10.204.2.109` (node `login01`, đăng nhập bằng key, không cần mật khẩu)
- **Chỉ làm việc trong `/datastore/binhvp/VoQuangHung`.** Không đụng thư mục khác, không ghi vào `/home/binhvp` (giới hạn 10 GB dùng chung).
- Tài khoản `binhvp` dùng chung cho cả nhóm → luôn đặt `--job-name=VoQuangHung_...`, kiểm tra kỹ JOB_ID trước khi `scancel`.

### Lưu ý kỹ thuật khi dùng SSH không tương tác
- Slurm không có trong PATH khi chạy `ssh ... "lệnh"`. Phải dùng:
  ```bash
  SLURM_CONF=/cm/shared/apps/slurm/etc/slurm/slurm.conf /cm/local/apps/slurm/current/bin/sbatch ...
  ```
  (tương tự cho `squeue`, `sacct`, `scancel`, `scontrol`). Đăng nhập tương tác thì gõ `sbatch` bình thường.
- Python hệ thống thiếu `ensurepip`; venv được tạo từ `/cm/local/apps/python3/bin/python3`.

### Giới hạn thực tế (khác file hướng dẫn)
- Partition `small` gắn QoS `mig1-18`: **tối đa 4 CPU**, cgroup job 32 GB RAM (node `h200node01` có 2.0 TiB RAM vật lý; QoS cho phép tới 56 GB khi khai báo `--mem`), `--gres=gpu:1g.18gb:1`, tối đa 3 ngày.
  (Mức 12 CPU / 40 GB trong file hướng dẫn là QoS `mig1-18-unlimited`, tài khoản `binhvp` không có quyền.)
- Xin quá 4 CPU → job bị treo `PD (QOSMaxCpuPerJobLimit)`.
- **Quota ổ đĩa `/datastore/binhvp` ~15 GB dùng chung.** Vượt là báo `Disk quota exceeded`.

## 2. Những gì đã có trên HPC

```
/datastore/binhvp/VoQuangHung/
├── venv/                      # Python 3.12: cmake 3.31.10, ninja, numpy, scipy
├── logs/                      # log của mọi job Slurm
├── train.sh                   # mẫu job train (đã sửa về 4 CPU)
├── build_and_benchmark.sh     # build VTM + benchmark_34seq (đã chạy xong)
├── run_jvet_ctc.sh            # 18 chuỗi JVET CTC
├── run_ablation_and_thresh.sh # Ablation + Threshold Sweep (đơn luồng)
├── run_jvet_4k.sh             # 2 chuỗi UHD 4K
└── VVCSoftware_VTM/
    ├── bin/EncoderAppStatic   # VTM 23.0, GCC 13.3, AVX2 (đã build)
    ├── scripts/benchmark_sobel.py   # bản HPC, đã sửa (xem mục 2.1)
    ├── VideoSequences/jvet_ctc/     # 18 chuỗi Class A/B/C/D/E
    ├── VideoSequences/jvet_ctc_4k/  # 2 chuỗi 3840x2160
    ├── data/paper_review/*.csv      # kết quả CSV
    └── document/paper_review/*.md   # báo cáo Markdown
```

Dung lượng hiện tại: **4.1 GB**.

### 2.1. Các sửa đổi chỉ có trên HPC (bản local chưa sửa)
- `scripts/benchmark_sobel.py`:
  - `UNIFIED_EXE` tự dùng `bin/EncoderAppStatic` khi chạy Linux.
  - Tên file bitstream tạm có thêm `pid` + `thread id` để các job chạy song song không ghi đè nhau.

### 2.2. Dữ liệu video: chỉ giữ 65 frame đầu
Do hết quota ổ đĩa, mỗi chuỗi trên HPC chỉ giữ **frame 0..64**. Benchmark dùng `--frame_skip 60 --frames 1` nên chỉ đọc frame 60 → kết quả giống hệt file đầy đủ. File gốc trên máy local giữ nguyên.

| Class | Độ phân giải | Chuỗi |
|---|---|---|
| A (UHD 4K) | 3840x2160 | crowd_run_2160p50, ducks_take_off_2160p50 (Y4M, tải từ Xiph Derf) |
| A | 2560x1600 | PeopleOnStreet, Traffic |
| B | 1920x1080 | BasketballDrive, BQTerrace, Cactus, Kimono1, ParkScene |
| C | 832x480 | BasketballDrill, BQMall, PartyScene, RaceHorses |
| D | 416x240 | BasketballPass, BlowingBubbles, BQSquare, RaceHorses |
| E | 1280x720 | FourPeople, Johnny, KristenAndSara |

Bộ `benchmark_34seq` đã bị xóa khỏi HPC sau khi chạy xong (để lấy chỗ).

## 3. Các job Slurm

Cấu hình chung: `qps=[22,27,32,37]`, `frames=1`, `frame_skip=60`, thời gian đo theo `[user]` CPU time, BD-Rate theo PCHIP.

| Job ID | Tên | Trạng thái (21:58) | Nội dung |
|---|---|---|---|
| 192712 | VoQuangHung_vtm_bench | COMPLETED (21:58 phút) | build VTM + 34 chuỗi cũ, hybrid, 4 workers |
| 193208 | VoQuangHung_jvet_ctc | COMPLETED (2:08:10) | 18 chuỗi JVET CTC, hybrid, 4 workers |
| 193210 | VoQuangHung_jvet_4k | COMPLETED (2:48:36) | 2 chuỗi 4K, hybrid, 2 workers |
| **193209** | VoQuangHung_ablation | **RUNNING** (~4:36) | 6 chuỗi, `--workers 1`, 5 cấu hình (xem dưới) |
| 192566 | VoQuangHung_train | PD | job train cũ xin 8 CPU, sẽ không bao giờ chạy. Có thể `scancel 192566` |

Job 193209 dùng 6 chuỗi: Traffic, Cactus, FourPeople, BQMall, BasketballDrill, BQSquare.
Thứ tự 5 cấu hình, mỗi cái ~1.5 giờ:
1. `sobel` → xong
2. `ai`, T=0.60 → xong
3. `hybrid`, T=0.60 → đang chạy chuỗi 6/6 (Traffic) lúc 21:58
4. `hybrid`, T=0.55 → chưa chạy
5. `hybrid`, T=0.50 → chưa chạy

Dự kiến xong khoảng 01:00 ngày 2026-11-29.

## 4. Kết quả đã có

### 4.1. JVET CTC 18 chuỗi (job 193208)
- Tiết kiệm thời gian TB **+12.36%** (1.19x), BD-Rate **+0.74%**, BD-PSNR **-0.042 dB**
- Cao nhất +31.78% (Traffic_2560x1600). Cả 18 chuỗi đều nhanh hơn anchor.

| Class | Số chuỗi | Tiết kiệm TB | BD-Rate TB | BD-PSNR TB |
|---|---|---|---|---|
| A 2560x1600 | 2 | +24.93% | +0.66% | -0.036 dB |
| B 1920x1080 | 5 | +13.48% | +0.49% | -0.019 dB |
| E 1280x720 | 3 | +14.79% | +0.98% | -0.046 dB |
| C 832x480 | 4 | +7.69% | +0.71% | -0.042 dB |
| D 416x240 | 4 | +7.53% | +0.95% | -0.070 dB |

| QP | Tiết kiệm |
|---|---|
| 22 | +20.92% |
| 27 | +12.61% |
| 32 | +11.91% |
| 37 | +8.46% |

### 4.2. UHD 4K (job 193210)
- crowd_run: +5.77%, BD-Rate +0.14%, BD-PSNR -0.005 dB
- ducks_take_off: +4.2%, BD-Rate +0.07%, BD-PSNR -0.002 dB
- TB: **+4.96%**, BD-Rate **+0.11%**, BD-PSNR **-0.004 dB**

### 4.3. Ablation (job 193209, đơn luồng, 6 chuỗi)
| Cấu hình | Tiết kiệm TB | BD-Rate TB | BD-PSNR TB |
|---|---|---|---|
| Chỉ Sobel | +4.05% | +0.64% | -0.040 dB |
| Chỉ AI (T=0.60) | +4.18% | +0.12% | -0.006 dB |
| Hybrid T=0.60 | đang chạy (5/6 chuỗi: 7.6%, 8.0%, 3.2%, 9.4%, 10.8%) | | |
| Hybrid T=0.55 | chưa chạy | | |
| Hybrid T=0.50 | chưa chạy | | |

### 4.4. Benchmark cũ 34 chuỗi (job 192712)
- Tiết kiệm TB +7.94% (1.08x), BD-Rate +0.80%, BD-PSNR -0.059 dB (đã được thay thế bởi kết quả Track A `--workers 1` bên dưới).

## 4.5. Cập nhật 2026-11-29 01:50 (conversation `f5680c2d-3b1b-4d34-911a-29803bf70d8b`)

- Job 193209 COMPLETED (8:09:10). Hybrid T=0.60: +8.02% / BD-Rate +0.90% / -0.055 dB; T=0.55: +8.21% / +1.01% / -0.059 dB; T=0.50: +9.32% / +1.10% / -0.065 dB.
- Đã kéo `paper_review/` (csv + md) về local và viết bản tổng hợp `document/reports/PAPER_REVIEW_SUMMARY.md` (trước đây đặt tại `document/paper_review/`). Bản HPC của `benchmark_sobel.py` được lưu ở local thành `scripts/benchmark_sobel_hpc.py`.
- Đã `scancel 192566` (job train cũ bị treo).
- **Phát hiện:** chạy 4 workers làm thời gian CPU tăng khoảng 1.85 lần và thổi phồng % tiết kiệm (Traffic: 31.78% khi chạy 4w so với 9.06% khi chạy 1w; BD-Rate không đổi). Vì vậy đã submit chạy lại ở chế độ đơn luồng:
  - **198448** `VoQuangHung_jvet_ctc_w1`: 18 chuỗi, `--workers 1` → `benchmark_jvet_ctc_18seq_w1.csv`, `BENCHMARK_JVET_CTC_18SEQ_W1.md`, log `logs/jvet_ctc_w1_198448.out`. Dự kiến mất khoảng 4-5 giờ.
  - **198449** `VoQuangHung_jvet_4k_w1`: 2 chuỗi 4K, `--workers 1` → `benchmark_jvet_4k_w1.csv`, `BENCHMARK_JVET_4K_W1.md`, log `logs/jvet_4k_w1_198449.out`.
## 4.6. Cập nhật 2026-11-30 14:30 — Track A (Leakage-free RF + `--workers 1`) hoàn tất

Tất cả các job Track A đã chạy xong với `ExitCode 0:0`:

| Job ID | Tên job | Trạng thái | Elapsed | Kết quả chính |
|---|---|---|---|---|
| `208214` | `VoQuangHung_trackA_train` | `COMPLETED` | `00:00:28` | Train RF từ 21 chuỗi `extra_y4m` (Train=14 / Val=3 / Test=4, 80,000 mẫu), Test Acc 79.22%, `tau=0.60`, rebuild `EncoderAppStatic` |
| `208215` | `VoQuangHung_34seq_w1` | `COMPLETED` | `00:44:22` | 34/34 chuỗi: **+5.96%** (1.06x), BD-Rate **+0.70%**, BD-PSNR **-0.052 dB** |
| `208216` | `VoQuangHung_jvet_ctc_w1` | `COMPLETED` | `04:25:19` | 18/18 chuỗi (100% unseen): **+8.81%** (1.10x), BD-Rate **+0.73%**, BD-PSNR **-0.042 dB** |
| `208217` | `VoQuangHung_jvet_4k_w1` | `COMPLETED` | `04:39:11` | 2/2 chuỗi 4K (100% unseen): **+6.73%** (1.07x), BD-Rate **+0.11%**, BD-PSNR **-0.004 dB** |
| `208218` | `VoQuangHung_ablation` | `COMPLETED` | `08:07:32` | Sobel +4.07% (+0.64%), AI +4.15% (+0.18%), Hybrid T=0.60 +8.41% (+0.96%), T=0.55 +9.65% (+1.11%), T=0.50 +13.16% (+1.39%) |

Đã kéo `CuSplitPredictor.h`, `data/models/*.joblib`, `data/paper_review/*.csv`, và `document/paper_review/*.md` về local.

## 4.7. Cập nhật 2026-12-02 — Phase 0, B1, B2, B3 hoàn tất

| Job ID | Tên job | Trạng thái | Elapsed | Kết quả chính |
|---|---|---|---|---|
| `223327` | `VoQuangHung_build_orig` | `COMPLETED` | `00:01:46` | Build bản VTM 23.0 gốc (`VTM23_orig`) |
| `223684` | `VoQuangHung_build_prof` | `COMPLETED` | `00:01:46` | Build bản profiling (`ProfTimer.h`) |
| `223756` | `VoQuangHung_b2_b3` | `COMPLETED` | `03:21:00` | B2 (`T=0.65`: `+6.38%`, BD-Rate `+0.75%`; `T=0.70`: `+5.69%`, `+0.83%`) & B3 (`0.167%–2.108%` overhead) |
| `227784` | `VoQuangHung_parity` | `COMPLETED` | `00:46:27` | `PARITY_RESULT=PASS (all 16 cases bit-exact)` (`cmp -s` + `SHA-256`) |
| `227785` | `VoQuangHung_b1` | `TIMEOUT` | `1-00:00:09` | Đã hoàn thành phần lớn, còn 4 lock mồ côi đã được dọn |
| `232977` | `VoQuangHung_b1_w2` | `COMPLETED` | `18:20:21` | Hoàn tất hàng đợi `b1_queue` (`ExitCode 0:0`) |
| `232978` | `VoQuangHung_b1_w3` | `COMPLETED` | `18:19:44` | Hoàn tất hàng đợi `b1_queue` (`ExitCode 0:0`) |
| `243262` | `VoQuangHung_b1` | `COMPLETED` | `01:07:17` | Đạt `120/120`, tổng hợp `b1_multiframe.csv` & `B1_MULTIFRAME.md`: `+9.94% ± 1.06%` (còn nhiễu ở `BQSquare` QP37) |
| `250841` | `VoQuangHung_b1_recheck` | `COMPLETED` | `~00:25:00` | Chạy lại đơn tiến trình `BQSquare` QP37 (5 reps, `core 84`): `6.08% ± 0.10%` → cập nhật `BQSquare` **`8.00% ± 0.45%`**, Overall B1 **`+9.69% ± 0.48%`** |

## 5. Việc cần làm tiếp

1. ~~Theo dõi `232977`, `232978`, `243262` đến khi `b1_queue/results` đạt `120 / 120`~~ → Đã hoàn tất (`120/120`).
2. ~~Kéo kết quả B1 về local (`data/paper_review/` và `document/paper_review/`).~~ → Đã kéo [b1_multiframe.csv](file:///E:/VVCSoftware_VTM/data/paper_review/b1_multiframe.csv), [b1_recheck_bqsq37/](file:///E:/VVCSoftware_VTM/data/paper_review/b1_recheck_bqsq37/) và cập nhật [B1_MULTIFRAME.md](file:///E:/VVCSoftware_VTM/document/paper_review/B1_MULTIFRAME.md).
3. ~~Cập nhật số liệu B1 vào [paper_en.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_en.tex), [paper_vi.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_vi.tex), và chạy [generate_paper_assets.py](file:///E:/VVCSoftware_VTM/document/paper/generate_paper_assets.py).~~ → Đã đồng bộ số liệu B1 mới nhất (`+9.69% ± 0.48%`) vào toàn bộ tài liệu trong `document/`. (Lưu ý: biên dịch lại `paper_en.pdf` / `paper_vi.pdf` cần thực hiện trên Overleaf hoặc môi trường có `pdflatex`.)

## 6. Lệnh hay dùng

Đăng nhập tương tác:
```bash
ssh binhvp@10.204.2.109
cd /datastore/binhvp/VoQuangHung
squeue -u binhvp
sacct -j 193208,193209,193210 -X --format=JobID,JobName%24,State,Elapsed
tail -f logs/ablation_193209.out
ls -lh VVCSoftware_VTM/document/paper_review/
```

Từ PowerShell trên máy local (không đăng nhập):
```powershell
ssh binhvp@10.204.2.109 "SLURM_CONF=/cm/shared/apps/slurm/etc/slurm/slurm.conf /cm/local/apps/slurm/current/bin/sacct -j 193209 -X --format=JobID,State,Elapsed"
ssh binhvp@10.204.2.109 "tail -n 20 /datastore/binhvp/VoQuangHung/logs/ablation_193209.out"
```
