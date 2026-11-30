# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [HYBRID])

> [!WARNING]
> **BÁO CÁO ĐÃ LỖI THỜI (DEPRECATED):** Bản chạy `--workers 2` này sử dụng mô hình cũ trước Track A. Vui lòng xem kết quả chuẩn đơn luồng (`--workers 1`) không data leakage tại [BENCHMARK_JVET_4K_W1.md](BENCHMARK_JVET_4K_W1.md).

## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM

- **Tỷ lệ hoàn thành**: **2 / 2 chuỗi video** (**100.0%**)
- **Cấu hình benchmark**: `qps=[22, 27, 32, 37]`, `frames=1`, `frame_skip=60`, `workers=2`, `mode=hybrid`, thời gian đo theo `[user]` CPU time
- **Tổng thời gian benchmark**: **10111.5 giây**
- **Mức tiết kiệm thời gian trung bình**: **4.96%** (Tăng tốc **1.05x**)
- **Thời gian mã hóa trung bình**: Anchor **1078.39s** → Fast **1026.54s** / video
- **Mức tiết kiệm thời gian cao nhất**: **+5.77%** (`crowd_run_2160p50.y4m`)
- **BD-Rate trung bình (PCHIP)**: **+0.11%**
- **BD-PSNR trung bình**: **-0.004 dB**

## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI

| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Class A (UHD 4K)** | 3840x2160 | 2 | **+4.96%** | **+0.11%** | -0.004 dB |

## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)

| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |
| :---: | :---: | :---: | :---: |
| **QP 22** | 1961.81s | **1887.64s** | **+3.78%** |
| **QP 27** | 1291.17s | **1234.66s** | **+4.38%** |
| **QP 32** | 739.24s | **684.75s** | **+7.37%** |
| **QP 37** | 321.34s | **299.11s** | **+6.92%** |

## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO (2/2)

| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **crowd_run_2160p50.y4m** | 3840x2160 | 868.83s | **818.68s** | **+5.77%** | **+0.14%** | -0.005 dB |
| 2 | **ducks_take_off_2160p50.y4m** | 3840x2160 | 1287.95s | **1234.4s** | **+4.16%** | **+0.07%** | -0.002 dB |
