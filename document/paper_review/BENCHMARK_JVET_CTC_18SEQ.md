# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

> [!WARNING]
> **BÁO CÁO ĐÃ LỖI THỜI (DEPRECATED):** Bản chạy `--workers 4` này bị tranh chấp hyper-threading trên 4 vCPU và sử dụng mô hình cũ trước Track A. Vui lòng xem kết quả chuẩn đơn luồng (`--workers 1`) không data leakage tại [BENCHMARK_JVET_CTC_18SEQ_W1.md](BENCHMARK_JVET_CTC_18SEQ_W1.md).

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **18 / 18 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=4`, `mode=hybrid`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **7685.8 giây**
- **Mức tiết kiệm thời gian trung bình**: **12.36%** (Tăng tốc **1.19x**)
- **Thời gian mã hóa trung bình**: Anchor **187.92s** → Fast **157.88s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+31.78%** (`Traffic_2560x1600_30_crop.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+0.74%**
- **BD-PSNR trung bình**: **-0.042 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 2 | **+24.93%** | **+0.66%** | -0.036 dB |
| **Class B (1080p)** | 1920x1080 | 5 | **+13.48%** | **+0.49%** | -0.019 dB |
| **Class E (720p)** | 1280x720 | 3 | **+14.79%** | **+0.98%** | -0.046 dB |
| **Class C (WVGA)** | 832x480 | 4 | **+7.69%** | **+0.71%** | -0.042 dB |
| **Class D (WQVGA)** | 416x240 | 4 | **+7.53%** | **+0.95%** | -0.070 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 354.06s | **279.98s** | **+20.92%** |
| **QP 27** | 196.81s | **171.99s** | **+12.61%** |
| **QP 32** | 124.38s | **109.56s** | **+11.91%** |
| **QP 37** | 76.45s | **69.98s** | **+8.46%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (18/18)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 78.96s | **71.77s** | **+9.11%** | **+1.06%** | -0.052 dB |
| 2 | **BasketballDrive_1920x1080_50.yuv** | 1920x1080 | 313.68s | **273.63s** | **+12.77%** | **+0.72%** | -0.021 dB |
| 3 | **BasketballPass_416x240_50.yuv** | 416x240 | 14.67s | **12.81s** | **+12.70%** | **+0.65%** | -0.042 dB |
| 4 | **BlowingBubbles_416x240_50.yuv** | 416x240 | 31.83s | **29.19s** | **+8.30%** | **+0.74%** | -0.047 dB |
| 5 | **BQMall_832x480_60.yuv** | 832x480 | 84.26s | **76.78s** | **+8.88%** | **+0.62%** | -0.035 dB |
| 6 | **BQSquare_416x240_60.yuv** | 416x240 | 26.02s | **24.75s** | **+4.86%** | **+1.54%** | -0.134 dB |
| 7 | **BQTerrace_1920x1080_60.yuv** | 1920x1080 | 371.41s | **336.04s** | **+9.52%** | **+0.68%** | -0.037 dB |
| 8 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 404.74s | **361.46s** | **+10.69%** | **+0.47%** | -0.017 dB |
| 9 | **FourPeople_1280x720_60.yuv** | 1280x720 | 114.47s | **100.32s** | **+12.36%** | **+1.04%** | -0.056 dB |
| 10 | **Johnny_1280x720_60.yuv** | 1280x720 | 81.42s | **67.72s** | **+16.83%** | **+0.92%** | -0.035 dB |
| 11 | **Kimono1_1920x1080_24.yuv** | 1920x1080 | 182.04s | **156.51s** | **+14.03%** | **+0.35%** | -0.010 dB |
| 12 | **KristenAndSara_1280x720_60.yuv** | 1280x720 | 85.35s | **72.4s** | **+15.18%** | **+0.98%** | -0.048 dB |
| 13 | **ParkScene_1920x1080_24.yuv** | 1920x1080 | 330.6s | **263.15s** | **+20.40%** | **+0.24%** | -0.011 dB |
| 14 | **PartyScene_832x480_50.yuv** | 832x480 | 125.64s | **120.51s** | **+4.08%** | **+0.50%** | -0.039 dB |
| 15 | **PeopleOnStreet_2560x1600_30_crop.yuv** | 2560x1600 | 514.35s | **421.36s** | **+18.08%** | **+0.66%** | -0.037 dB |
| 16 | **RaceHorses_416x240_30.yuv** | 416x240 | 26.18s | **25.06s** | **+4.27%** | **+0.86%** | -0.058 dB |
| 17 | **RaceHorses_832x480_30.yuv** | 832x480 | 91.18s | **83.27s** | **+8.67%** | **+0.66%** | -0.044 dB |
| 18 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 505.81s | **345.06s** | **+31.78%** | **+0.65%** | -0.034 dB |
