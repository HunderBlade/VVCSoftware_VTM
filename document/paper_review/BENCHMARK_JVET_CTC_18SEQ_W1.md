# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **18 / 18 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=hybrid`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **15917.0 giây**
- **Mức tiết kiệm thời gian trung bình**: **8.81%** (Tăng tốc **1.10x**)
- **Thời gian mã hóa trung bình**: Anchor **115.51s** → Fast **104.72s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+14.98%** (`BasketballDrive_1920x1080_50.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+0.73%**
- **BD-PSNR trung bình**: **-0.042 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 2 | **+9.29%** | **+0.61%** | -0.033 dB |
| **Class B (1080p)** | 1920x1080 | 5 | **+10.43%** | **+0.53%** | -0.021 dB |
| **Class E (720p)** | 1280x720 | 3 | **+10.21%** | **+0.75%** | -0.035 dB |
| **Class C (WVGA)** | 832x480 | 4 | **+6.85%** | **+0.79%** | -0.045 dB |
| **Class D (WQVGA)** | 416x240 | 4 | **+7.44%** | **+0.97%** | -0.072 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 192.99s | **175.56s** | **+9.03%** |
| **QP 27** | 129.94s | **116.81s** | **+10.10%** |
| **QP 32** | 86.16s | **78.36s** | **+9.06%** |
| **QP 37** | 52.95s | **48.14s** | **+9.09%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (18/18)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.75s | **39.37s** | **+7.90%** | **+1.66%** | -0.081 dB |
| 2 | **BasketballDrive_1920x1080_50.yuv** | 1920x1080 | 167.44s | **142.37s** | **+14.98%** | **+0.87%** | -0.025 dB |
| 3 | **BasketballPass_416x240_50.yuv** | 416x240 | 8.03s | **7.12s** | **+11.34%** | **+0.56%** | -0.036 dB |
| 4 | **BlowingBubbles_416x240_50.yuv** | 416x240 | 17.45s | **16.37s** | **+6.16%** | **+0.83%** | -0.052 dB |
| 5 | **BQMall_832x480_60.yuv** | 832x480 | 45.93s | **42.04s** | **+8.46%** | **+0.51%** | -0.028 dB |
| 6 | **BQSquare_416x240_60.yuv** | 416x240 | 14.31s | **13.45s** | **+5.99%** | **+1.69%** | -0.148 dB |
| 7 | **BQTerrace_1920x1080_60.yuv** | 1920x1080 | 200.96s | **188.52s** | **+6.19%** | **+0.72%** | -0.039 dB |
| 8 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 219.14s | **198.54s** | **+9.40%** | **+0.56%** | -0.021 dB |
| 9 | **FourPeople_1280x720_60.yuv** | 1280x720 | 62.07s | **56.41s** | **+9.12%** | **+0.65%** | -0.035 dB |
| 10 | **Johnny_1280x720_60.yuv** | 1280x720 | 43.97s | **39.54s** | **+10.09%** | **+0.63%** | -0.024 dB |
| 11 | **Kimono1_1920x1080_24.yuv** | 1920x1080 | 98.76s | **87.17s** | **+11.74%** | **+0.24%** | -0.009 dB |
| 12 | **KristenAndSara_1280x720_60.yuv** | 1280x720 | 46.49s | **41.18s** | **+11.41%** | **+0.97%** | -0.047 dB |
| 13 | **ParkScene_1920x1080_24.yuv** | 1920x1080 | 216.87s | **195.52s** | **+9.84%** | **+0.24%** | -0.011 dB |
| 14 | **PartyScene_832x480_50.yuv** | 832x480 | 68.73s | **67.06s** | **+2.43%** | **+0.45%** | -0.035 dB |
| 15 | **PeopleOnStreet_2560x1600_30_crop.yuv** | 2560x1600 | 383.84s | **347.07s** | **+9.58%** | **+0.57%** | -0.032 dB |
| 16 | **RaceHorses_416x240_30.yuv** | 416x240 | 14.04s | **13.16s** | **+6.27%** | **+0.81%** | -0.054 dB |
| 17 | **RaceHorses_832x480_30.yuv** | 832x480 | 49.25s | **45.01s** | **+8.60%** | **+0.54%** | -0.036 dB |
| 18 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 379.16s | **344.98s** | **+9.01%** | **+0.66%** | -0.034 dB |
