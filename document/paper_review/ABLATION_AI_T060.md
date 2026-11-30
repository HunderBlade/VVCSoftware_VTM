# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [AI])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **6 / 6 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=ai`, `ai_thresh=0.6`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **5956.0 giây**
- **Mức tiết kiệm thời gian trung bình**: **4.15%** (Tăng tốc **1.05x**)
- **Thời gian mã hóa trung bình**: Anchor **126.72s** → Fast **120.59s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+5.43%** (`BasketballDrill_832x480_50.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+0.18%**
- **BD-PSNR trung bình**: **-0.009 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 1 | **+5.02%** | **+0.19%** | -0.010 dB |
| **Class B (1080p)** | 1920x1080 | 1 | **+5.03%** | **+0.09%** | -0.003 dB |
| **Class E (720p)** | 1280x720 | 1 | **+4.55%** | **+0.02%** | -0.001 dB |
| **Class C (WVGA)** | 832x480 | 2 | **+4.35%** | **+0.34%** | -0.017 dB |
| **Class D (WQVGA)** | 416x240 | 1 | **+1.61%** | **+0.11%** | -0.009 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 216.64s | **205.22s** | **+5.27%** |
| **QP 27** | 140.19s | **133.45s** | **+4.81%** |
| **QP 32** | 92.92s | **89.07s** | **+4.15%** |
| **QP 37** | 57.12s | **54.63s** | **+4.35%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (6/6)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.79s | **40.47s** | **+5.43%** | **+0.58%** | -0.028 dB |
| 2 | **BQMall_832x480_60.yuv** | 832x480 | 45.88s | **44.38s** | **+3.27%** | **+0.10%** | -0.005 dB |
| 3 | **BQSquare_416x240_60.yuv** | 416x240 | 14.26s | **14.03s** | **+1.61%** | **+0.11%** | -0.009 dB |
| 4 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 217.74s | **206.79s** | **+5.03%** | **+0.09%** | -0.003 dB |
| 5 | **FourPeople_1280x720_60.yuv** | 1280x720 | 61.92s | **59.11s** | **+4.55%** | **+0.02%** | -0.001 dB |
| 6 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 377.73s | **358.77s** | **+5.02%** | **+0.19%** | -0.010 dB |
