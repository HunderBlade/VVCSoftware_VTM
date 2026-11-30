# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **6 / 6 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=hybrid`, `ai_thresh=0.5`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **5689.0 giây**
- **Mức tiết kiệm thời gian trung bình**: **13.16%** (Tăng tốc **1.16x**)
- **Thời gian mã hóa trung bình**: Anchor **126.68s** → Fast **109.44s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+16.15%** (`Cactus_1920x1080_50.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+1.39%**
- **BD-PSNR trung bình**: **-0.080 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 1 | **+12.56%** | **+1.05%** | -0.055 dB |
| **Class B (1080p)** | 1920x1080 | 1 | **+16.15%** | **+0.78%** | -0.028 dB |
| **Class E (720p)** | 1280x720 | 1 | **+11.92%** | **+0.92%** | -0.050 dB |
| **Class C (WVGA)** | 832x480 | 2 | **+13.45%** | **+1.81%** | -0.090 dB |
| **Class D (WQVGA)** | 416x240 | 1 | **+11.46%** | **+1.95%** | -0.168 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 216.19s | **183.75s** | **+15.00%** |
| **QP 27** | 140.35s | **121.16s** | **+13.68%** |
| **QP 32** | 93.00s | **81.52s** | **+12.34%** |
| **QP 37** | 57.18s | **51.33s** | **+10.24%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (6/6)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.57s | **35.81s** | **+15.87%** | **+2.72%** | -0.130 dB |
| 2 | **BQMall_832x480_60.yuv** | 832x480 | 45.78s | **40.73s** | **+11.02%** | **+0.90%** | -0.050 dB |
| 3 | **BQSquare_416x240_60.yuv** | 416x240 | 14.34s | **12.7s** | **+11.46%** | **+1.95%** | -0.168 dB |
| 4 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 217.86s | **182.68s** | **+16.15%** | **+0.78%** | -0.028 dB |
| 5 | **FourPeople_1280x720_60.yuv** | 1280x720 | 61.72s | **54.36s** | **+11.92%** | **+0.92%** | -0.050 dB |
| 6 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 377.8s | **330.36s** | **+12.56%** | **+1.05%** | -0.055 dB |
