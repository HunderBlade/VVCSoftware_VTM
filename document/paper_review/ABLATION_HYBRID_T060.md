# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **6 / 6 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=hybrid`, `ai_thresh=0.6`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **5845.0 giây**
- **Mức tiết kiệm thời gian trung bình**: **8.41%** (Tăng tốc **1.10x**)
- **Thời gian mã hóa trung bình**: Anchor **127.11s** → Fast **115.57s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+10.01%** (`Cactus_1920x1080_50.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+0.96%**
- **BD-PSNR trung bình**: **-0.058 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 1 | **+8.83%** | **+0.66%** | -0.034 dB |
| **Class B (1080p)** | 1920x1080 | 1 | **+10.01%** | **+0.56%** | -0.021 dB |
| **Class E (720p)** | 1280x720 | 1 | **+9.23%** | **+0.65%** | -0.035 dB |
| **Class C (WVGA)** | 832x480 | 2 | **+8.16%** | **+1.08%** | -0.054 dB |
| **Class D (WQVGA)** | 416x240 | 1 | **+6.05%** | **+1.69%** | -0.148 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 217.79s | **198.26s** | **+8.97%** |
| **QP 27** | 140.52s | **127.70s** | **+9.12%** |
| **QP 32** | 93.02s | **84.36s** | **+9.31%** |
| **QP 37** | 57.08s | **51.95s** | **+9.00%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (6/6)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.53s | **39.2s** | **+7.85%** | **+1.66%** | -0.081 dB |
| 2 | **BQMall_832x480_60.yuv** | 832x480 | 45.77s | **41.89s** | **+8.48%** | **+0.51%** | -0.028 dB |
| 3 | **BQSquare_416x240_60.yuv** | 416x240 | 14.25s | **13.39s** | **+6.05%** | **+1.69%** | -0.148 dB |
| 4 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 220.53s | **198.46s** | **+10.01%** | **+0.56%** | -0.021 dB |
| 5 | **FourPeople_1280x720_60.yuv** | 1280x720 | 61.82s | **56.11s** | **+9.23%** | **+0.65%** | -0.035 dB |
| 6 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 377.73s | **344.37s** | **+8.83%** | **+0.66%** | -0.034 dB |
