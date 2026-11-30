# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **2 / 2 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=1`, `mode=hybrid`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **16749.4 giây**
- **Mức tiết kiệm thời gian trung bình**: **6.73%** (Tăng tốc **1.07x**)
- **Thời gian mã hóa trung bình**: Anchor **1078.71s** → Fast **1009.46s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+8.36%** (`crowd_run_2160p50.y4m`)
- **BD-Rate trung bình (PCHIP)**: **+0.11%**
- **BD-PSNR trung bình**: **-0.004 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (UHD 4K)** | 3840x2160 | 2 | **+6.73%** | **+0.11%** | -0.004 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 1969.12s | **1851.70s** | **+5.96%** |
| **QP 27** | 1292.20s | **1199.59s** | **+7.17%** |
| **QP 32** | 732.79s | **691.60s** | **+5.62%** |
| **QP 37** | 320.74s | **294.92s** | **+8.05%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (2/2)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **crowd_run_2160p50.y4m** | 3840x2160 | 871.82s | **798.97s** | **+8.36%** | **+0.14%** | -0.005 dB |
| 2 | **ducks_take_off_2160p50.y4m** | 3840x2160 | 1285.61s | **1219.94s** | **+5.11%** | **+0.08%** | -0.003 dB |
