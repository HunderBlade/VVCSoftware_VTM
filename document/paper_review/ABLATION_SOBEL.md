# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [SOBEL])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **6 / 6 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=sobel`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **5991.4 giây**
- **Mức tiết kiệm thời gian trung bình**: **4.08%** (Tăng tốc **1.05x**)
- **Thời gian mã hóa trung bình**: Anchor **127.24s** → Fast **121.52s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+5.83%** (`BasketballDrill_832x480_50.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+0.64%**
- **BD-PSNR trung bình**: **-0.040 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 1 | **+4.76%** | **+0.35%** | -0.019 dB |
| **Class B (1080p)** | 1920x1080 | 1 | **+3.99%** | **+0.45%** | -0.016 dB |
| **Class E (720p)** | 1280x720 | 1 | **+4.82%** | **+0.50%** | -0.027 dB |
| **Class C (WVGA)** | 832x480 | 2 | **+4.97%** | **+0.58%** | -0.030 dB |
| **Class D (WQVGA)** | 416x240 | 1 | **+0.93%** | **+1.37%** | -0.119 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 217.59s | **209.37s** | **+3.78%** |
| **QP 27** | 140.87s | **134.31s** | **+4.65%** |
| **QP 32** | 93.13s | **88.31s** | **+5.18%** |
| **QP 37** | 57.34s | **54.09s** | **+5.68%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (6/6)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.73s | **40.24s** | **+5.83%** | **+0.57%** | -0.028 dB |
| 2 | **BQMall_832x480_60.yuv** | 832x480 | 45.81s | **43.92s** | **+4.12%** | **+0.59%** | -0.033 dB |
| 3 | **BQSquare_416x240_60.yuv** | 416x240 | 14.31s | **14.17s** | **+0.93%** | **+1.37%** | -0.119 dB |
| 4 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 218.88s | **210.14s** | **+3.99%** | **+0.45%** | -0.016 dB |
| 5 | **FourPeople_1280x720_60.yuv** | 1280x720 | 62.0s | **59.01s** | **+4.82%** | **+0.50%** | -0.027 dB |
| 6 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 379.69s | **361.63s** | **+4.76%** | **+0.35%** | -0.019 dB |
