# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **6 / 6 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=hybrid`, `ai_thresh=0.55`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **5765.2 giây**
- **Mức tiết kiệm thời gian trung bình**: **9.64%** (Tăng tốc **1.12x**)
- **Thời gian mã hóa trung bình**: Anchor **126.47s** → Fast **112.85s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+12.41%** (`Cactus_1920x1080_50.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+1.11%**
- **BD-PSNR trung bình**: **-0.066 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 1 | **+10.27%** | **+0.75%** | -0.039 dB |
| **Class B (1080p)** | 1920x1080 | 1 | **+12.41%** | **+0.60%** | -0.022 dB |
| **Class E (720p)** | 1280x720 | 1 | **+10.38%** | **+0.79%** | -0.042 dB |
| **Class C (WVGA)** | 832x480 | 2 | **+10.13%** | **+1.40%** | -0.071 dB |
| **Class D (WQVGA)** | 416x240 | 1 | **+4.55%** | **+1.71%** | -0.149 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 216.25s | **192.59s** | **+10.94%** |
| **QP 27** | 139.95s | **124.31s** | **+11.18%** |
| **QP 32** | 92.67s | **83.12s** | **+10.31%** |
| **QP 37** | 57.01s | **51.39s** | **+9.86%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (6/6)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.49s | **38.01s** | **+10.56%** | **+1.97%** | -0.095 dB |
| 2 | **BQMall_832x480_60.yuv** | 832x480 | 45.73s | **41.29s** | **+9.70%** | **+0.83%** | -0.046 dB |
| 3 | **BQSquare_416x240_60.yuv** | 416x240 | 14.21s | **13.56s** | **+4.55%** | **+1.71%** | -0.149 dB |
| 4 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 217.76s | **190.74s** | **+12.41%** | **+0.60%** | -0.022 dB |
| 5 | **FourPeople_1280x720_60.yuv** | 1280x720 | 61.53s | **55.14s** | **+10.38%** | **+0.79%** | -0.042 dB |
| 6 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 377.12s | **338.38s** | **+10.27%** | **+0.75%** | -0.039 dB |
