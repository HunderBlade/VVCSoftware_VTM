# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **6 / 6 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=hybrid`, `ai_thresh=0.65`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **5867.6 giây**
- **Mức tiết kiệm thời gian trung bình**: **6.38%** (Tăng tốc **1.08x**)
- **Thời gian mã hóa trung bình**: Anchor **126.32s** → Fast **117.26s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+8.00%** (`FourPeople_1280x720_60.yuv`)
- **BD-Rate trung bình (PCHIP)**: **+0.75%**
- **BD-PSNR trung bình**: **-0.047 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (WQXGA)** | 2560x1600 | 1 | **+7.36%** | **+0.46%** | -0.024 dB |
| **Class B (1080p)** | 1920x1080 | 1 | **+7.19%** | **+0.44%** | -0.016 dB |
| **Class E (720p)** | 1280x720 | 1 | **+8.00%** | **+0.77%** | -0.042 dB |
| **Class C (WVGA)** | 832x480 | 2 | **+6.45%** | **+0.67%** | -0.034 dB |
| **Class D (WQVGA)** | 416x240 | 1 | **+2.80%** | **+1.50%** | -0.130 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 215.88s | **202.42s** | **+6.24%** |
| **QP 27** | 139.78s | **128.09s** | **+8.36%** |
| **QP 32** | 92.59s | **85.95s** | **+7.17%** |
| **QP 37** | 57.01s | **52.56s** | **+7.81%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (6/6)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **BasketballDrill_832x480_50.yuv** | 832x480 | 42.52s | **39.68s** | **+6.69%** | **+0.97%** | -0.047 dB |
| 2 | **BQMall_832x480_60.yuv** | 832x480 | 45.58s | **42.75s** | **+6.21%** | **+0.36%** | -0.020 dB |
| 3 | **BQSquare_416x240_60.yuv** | 416x240 | 14.19s | **13.79s** | **+2.80%** | **+1.50%** | -0.130 dB |
| 4 | **Cactus_1920x1080_50.yuv** | 1920x1080 | 217.04s | **201.43s** | **+7.19%** | **+0.44%** | -0.016 dB |
| 5 | **FourPeople_1280x720_60.yuv** | 1280x720 | 61.51s | **56.58s** | **+8.00%** | **+0.77%** | -0.042 dB |
| 6 | **Traffic_2560x1600_30_crop.yuv** | 2560x1600 | 377.06s | **349.31s** | **+7.36%** | **+0.46%** | -0.024 dB |
