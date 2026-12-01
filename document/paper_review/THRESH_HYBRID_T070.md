# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **6 / 6 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=hybrid`, `ai_thresh=0.7`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **5893.1 giây**
- **Mức tiết kiệm thời gian trung bình**: **5.69%** (Tăng tốc **1.07x**)
- **Thời gian mã hóa trung bình**: Anchor **126.27s** → Fast **118.38s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+7.55%** (`FourPeople_1280x720_60.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+0.83%**
- **BD-PSNR trung bình**: **-0.051 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 1 | **+6.54%** | **+0.46%** | -0.024 dB |
| **Class B (1080p)** | 1920x1080 | 1 | **+5.72%** | **+0.49%** | -0.018 dB |
| **Class E (720p)** | 1280x720 | 1 | **+7.55%** | **+0.77%** | -0.041 dB |
| **Class C (WVGA)** | 832x480 | 2 | **+6.08%** | **+0.91%** | -0.047 dB |
| **Class D (WQVGA)** | 416x240 | 1 | **+2.16%** | **+1.46%** | -0.127 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 215.77s | **205.34s** | **+4.83%** |
| **QP 27** | 139.85s | **129.42s** | **+7.46%** |
| **QP 32** | 92.60s | **85.90s** | **+7.24%** |
| **QP 37** | 56.88s | **52.87s** | **+7.06%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (6/6)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.44s | **39.56s** | **+6.79%** | **+1.10%** | -0.054 dB |
| 2 | **BQMall_832x480_60.yuv** | 832x480 | 45.65s | **43.2s** | **+5.37%** | **+0.71%** | -0.040 dB |
| 3 | **BQSquare_416x240_60.yuv** | 416x240 | 14.19s | **13.88s** | **+2.16%** | **+1.46%** | -0.127 dB |
| 4 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 217.03s | **204.61s** | **+5.72%** | **+0.49%** | -0.018 dB |
| 5 | **FourPeople_1280x720_60.yuv** | 1280x720 | 61.6s | **56.95s** | **+7.55%** | **+0.77%** | -0.041 dB |
| 6 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 376.73s | **352.08s** | **+6.54%** | **+0.46%** | -0.024 dB |
