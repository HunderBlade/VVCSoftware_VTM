# TÀI LIỆU HƯỚNG DẪN DỰ ÁN VVC SOFTWARE (VTM 23.0) & TỐI ƯU HÓA HỌC MÁY

## 1. Tổng quan dự án & Môi trường phát triển

- **Hệ thống phần mềm:** VVC Test Model (**VTM 23.0**) tham chiếu tiêu chuẩn quốc tế ITU-T H.266 / ISO/IEC 23090-3 (Versatile Video Coding).
- **Môi trường đã cấu hình:** Windows 11 x64, Visual Studio 18 (2026) MSVC Toolset 19.51 (`SIMD=AVX2`), CMake (`C++17`), Python 3.14 (`numpy 2.4.6`, `scipy 1.17.1`, `pandas 3.1.1`, `scikit-learn 1.9.1`, `joblib 1.6.0`).
- **Hai công cụ tối ưu hóa tích hợp trong bản Release:**
  1. **Sobel Fast Intra (`--FastSobelIntra`):** Phân tích biên cạnh Sobel $3\times 3$ chuẩn hóa thang 8-bit, ánh xạ bảng góc VVC `kAngTable[17]`, ngưỡng động theo QP và độ phức tạp khung hình, kết hợp bảo toàn MPM trên Reference Line 0.
  2. **AI Fast QTMT (`--FastAIQTMT`):** Rút trích 16 đặc trưng kết cấu/gradient/QP (cache 1 lần/CU), suy luận qua tập hợp **12 cây RandomForest nhị phân** được sinh tự động thành C++ header-only tại [source/Lib/EncoderLib/CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h).

---

## 2. Cấu trúc thư mục chuẩn (sau dọn dẹp)

```text
E:\VVCSoftware_VTM\
│
├── bin/vs18/msvc-19.51/x86_64/release/   # Các file thực thi Release x64 (AVX2)
│   ├── EncoderApp.exe                    # Trình mã hóa VTM hợp nhất (bật/tắt tool qua CLI)
│   ├── DecoderApp.exe                    # Trình giải mã VVC chuẩn ITU-T
│   └── ...                               # BitstreamExtractorApp, StreamMergeApp, parcat, ...
│
├── build/                                # CMake cache & Visual Studio Solution (NextSoftware.slnx)
├── cfg/                                  # File cấu hình chuẩn JVET (encoder_intra_vtm.cfg, ...)
│
├── data/                                 # Tập dữ liệu, mô hình và kết quả benchmark
│   ├── vvc_cu_dataset.csv                # Tập dữ liệu CU thô (545,965 dòng, 927 MB)
│   ├── test_64x64.yuv                    # Frame YUV mẫu 64x64 cho quick test
│   ├── benchmark_results.csv             # Số liệu đo chi tiết 34 video x 4 QP
│   └── models/                           # Mô hình scikit-learn đã lưu (.joblib)
│
├── document/                             # Toàn bộ tài liệu báo cáo, hướng dẫn, paper & tham chiếu VTM
│   ├── README.md                         # Trang chỉ mục tài liệu
│   ├── reports/                          # Báo cáo tổng hợp
│   │   ├── BAO_CAO_DO_AN.md              # Báo cáo đồ án đầy đủ
│   │   ├── BAO_CAO_SO_SANH_VTM.md        # Báo cáo so sánh chi tiết với VTM 23.0 gốc
│   │   └── PAPER_REVIEW_SUMMARY.md       # Tổng hợp kết quả thực nghiệm (Track A, B1, B2, B3)
│   ├── guides/                           # Tài liệu hướng dẫn & nhật ký
│   │   ├── HUONG_DAN_DU_AN.md            # Tài liệu hướng dẫn vận hành (file này)
│   │   ├── HPC_SESSION_LOG.md            # Nhật ký thực nghiệm trên Slurm HPC
│   │   └── HUONG_DAN_KET_NOI_HPC.pdf     # Tài liệu hướng dẫn kết nối HPC
│   ├── paper/                            # Mã nguồn LaTeX (EN/VI), figures, generate_paper_assets.py
│   ├── paper_review/                     # 12 báo cáo thực nghiệm chi tiết (Track A, B1, B2, B3)
│   └── vtm_ref/                          # Tài liệu kỹ thuật gốc của VTM / JVET (trước đây là doc/)
│
├── scripts/                              # Bộ script Python & Slurm HPC
│   ├── extract_dataset.py                # Trích xuất dữ liệu CU chuẩn Anchor
│   ├── train_cu_model.py                 # Làm sạch 4-QP, GroupShuffleSplit & sinh CuSplitPredictor.h
│   ├── benchmark_sobel.py                # Chạy benchmark đối chứng & xuất báo cáo
│   ├── bd_rate.py                        # Tính BD-Rate / BD-PSNR (PCHIP & Poly3)
│   ├── play_yuv.py                       # Trình phát raw YUV Player GUI (Tkinter)
│   └── hpc/                              # Script Slurm cho Phase 0 parity, B1, B2, B3 profiling
│
├── source/                               # Mã nguồn C++ VTM 23.0
│   ├── App/EncoderApp/
│   │   ├── EncApp.cpp                    # Truyền tham số FastSobelIntra & FastAIQTMT
│   │   └── EncAppCfg.h / EncAppCfg.cpp   # Đăng ký cờ CLI --FastSobelIntra, --FastAIQTMT
│   └── Lib/EncoderLib/
│       ├── EncCfg.h                      # Biến cấu hình & getter/setter Fast tools
│       ├── CuSplitPredictor.h            # Header C++ tự sinh (12-Tree RF + 6-Class Tree)
│       ├── EncCu.cpp                     # AI Early Termination (cache 1 lần/CU) & dump CSV
│       └── IntraSearch.h / IntraSearch.cpp # Sobel Fast Intra, bảng góc VVC & bảo toàn MPM
│
├── VideoSequences/                       # 34 file video raw YUV (.yuv) + Code List.txt
├── build.bat                             # Biên dịch Release 1-click
├── run_test.bat                          # Chạy test nhanh 64x64 (QP 32)
└── play_video.bat                        # Mở GUI xem video YUV
```

---

## 3. Kiến trúc cấu hình & Điều khiển CLI

[EncoderApp.exe](file:///E:/VVCSoftware_VTM/bin/vs18/msvc-19.51/x86_64/release/EncoderApp.exe) hỗ trợ bật/tắt độc lập hai thuật toán ngay tại dòng lệnh mà **không cần biên dịch lại**:

| Chế độ chạy | Tham số CLI truyền thêm | Mô tả |
| :--- | :--- | :--- |
| **Hybrid (Mặc định)** | `--FastSobelIntra=1 --FastAIQTMT=1` | Bật đồng thời Sobel Fast Intra + AI Fast QTMT (ngưỡng mặc định `--FastAIQTMTThresh=0.60`) |
| **Anchor (VTM 23.0 gốc)** | `--FastSobelIntra=0 --FastAIQTMT=0` | Tắt cả 2 fast tool, cho kết quả bit-exact với VTM gốc |
| **Chỉ Sobel Intra** | `--FastSobelIntra=1 --FastAIQTMT=0` | Chỉ bật rút gọn góc Intra bằng Sobel |
| **Chỉ AI QTMT** | `--FastSobelIntra=0 --FastAIQTMT=1` | Chỉ bật dừng sớm phân chia CU bằng RandomForest (tùy chỉnh thêm `--FastAIQTMTThresh=<0.50..0.85>`) |

### Nguyên lý ngắn gọn của từng công cụ
1. **Sobel Fast Intra ([IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp)):**
   - Tính Sobel $3\times 3$ trên khối Luma gốc, chuẩn hóa gradient theo `sps.getBitDepth(ChannelType::LUMA)` (`bdScale * 0.25`) và tính `m_sobelFrameAvgGrad` một lần cho mỗi `poc`.
   - Ánh xạ chính xác vector cạnh sang mode góc VVC bằng `mapEdgeVectorToVvcIntraMode` (`kAngTable[17]`).
   - Dùng ngưỡng động ($S_{QP}, S_{\text{content}}, Th_{\text{pixel}}, Th_{\text{flat}}$) chọn 5 mode cho khối phẳng hoặc 5–7 mode cho khối có cạnh/kết cấu, **luôn bổ sung tối đa 6 MPM** từ `PU::getIntraMPMs`.
2. **AI Fast QTMT ([EncCu.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCu.cpp), [CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h)):**
   - Tính `extractFeatures` và `shouldEarlyTerminateNoSplit` **đúng 1 lần/CU** (`aiSplitEvaluated`) cho khối Luma $16 \le w, h \le 32$ nằm hoàn toàn trong biên ảnh.
   - Đánh giá xác suất trung bình `predictNoSplitProb(f)` từ 12 cây RandomForest; nếu `f.var_val == 0.0f` hoặc xác suất `>= NO_SPLIT_PROB_THRESHOLD (0.60f)`, bỏ qua các nhánh split tiếp theo.

---

## 4. Quy chuẩn thêm Video Test mới

Đặt toàn bộ file video test mới vào thư mục **[VideoSequences/](file:///E:/VVCSoftware_VTM/VideoSequences)**.

1. **Định dạng:** Raw **YUV 4:2:0 planar 8-bit** (đuôi `.yuv`).
   - Nếu là video nén (`.mp4`, `.mkv`, `.y4m`, ...), chuyển đổi trước bằng `ffmpeg`:
     ```cmd
     ffmpeg -i input.mp4 -pix_fmt yuv420p VideoSequences\TenVideo_352x288_30.yuv
     ```
2. **Quy tắc đặt tên để script tự nhận diện:**
   - Mẫu regex được hỗ trợ: `_<Width>x<Height>_<FPS>[_hau_to].yuv` (ví dụ: `BUS_352x288_30_orig_01.yuv`, `RaceHorses_416x240_30.yuv`).
   - Các tên đặc biệt đã ánh xạ sẵn trong `KNOWN_MAPPINGS`: `foreman_cif.yuv`, `S13.yuv`, `S14.yuv`, `S15.yuv`.

---

## 5. Hướng dẫn vận hành từng bước

### 5.1. Biên dịch dự án
```cmd
build.bat
```
*(Tự tạo thư mục `build/` nếu chưa có với generator `"Visual Studio 18 2026" -A x64`, sau đó chạy `cmake --build build --config Release --parallel`).*

### 5.2. Chạy kiểm thử nhanh & Kiểm tra giải mã
```cmd
run_test.bat
.\bin\vs18\msvc-19.51\x86_64\release\DecoderApp.exe -b .\data\test.vvc -o .\data\test_dec.yuv
```
Xác nhận log encoder in `FastSobelIntra:1 FastAIQTMT:1` trong dòng `FAST TOOL CFG:` và `DecoderApp.exe` giải mã với `0` lỗi.

### 5.3. Trích xuất dữ liệu huấn luyện CU (Ground Truth từ Anchor)
```cmd
# Trích xuất thử 2 video đầu ở QP 32 (bỏ qua 60 frame đầu)
python scripts\extract_dataset.py --frames 1 --frame_skip 60 --qp 32 --max_seq 2

# Trích xuất đầy đủ ở 4 QP chuẩn JVET
python scripts\extract_dataset.py --frames 1 --frame_skip 60 --qp 22 27 32 37
```
*(Script tự động bật `VTM_DUMP_DATASET=1`, trỏ `VTM_DATASET_PATH` tới `data\vvc_cu_dataset.csv`, ép `--FastSobelIntra=0 --FastAIQTMT=0`, và truyền `-o ""` để không sinh file `rec.yuv` rác).*

### 5.4. Làm sạch dữ liệu, Huấn luyện AI & Cập nhật `CuSplitPredictor.h`
```cmd
python scripts\train_cu_model.py
```
Quy trình tự động thực hiện:
1. Quét toàn bộ `data/vvc_cu_dataset.csv`, lọc giữ khối `16/32` thuộc `QP ∈ {22, 27, 32, 37}` và loại bỏ các dòng pixel hỏng ngoài `[0, 1023]`.
2. Lấy mẫu phân tầng cân bằng 4 mức QP (mục tiêu `20,000` mẫu/QP) và tính 16 đặc trưng.
3. Huấn luyện `RandomForestClassifier` (12 cây, `max_depth=6`), chọn ngưỡng bảo toàn `SPLIT Recall >= 95%` (`0.60`), huấn luyện cây 6 lớp tham chiếu, lưu `.joblib` vào `data/models/`, và xuất thẳng mã C++ vào [source/Lib/EncoderLib/CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h).
4. **Lưu ý:** Sau khi chạy `train_cu_model.py`, cần chạy lại `build.bat` để biên dịch header mới vào `EncoderApp.exe`.

### 5.5. Chạy Benchmark đối chứng & Tính BD-Rate
```cmd
# Chạy toàn bộ video trong VideoSequences ở 4 mức QP (chế độ Hybrid, 3 workers)
python scripts\benchmark_sobel.py --mode hybrid --workers 3 --frame_skip 60 --frames 1 --qps 22 27 32 37 --update_report

# So sánh riêng chế độ Sobel-only hoặc AI-only trên một vài chuỗi cụ thể
python scripts\benchmark_sobel.py --mode sobel --workers 1 --frame_skip 60 --qps 22 27 32 37 --seq BQMall BUS MOBILE
python scripts\benchmark_sobel.py --mode ai --workers 1 --frame_skip 60 --qps 22 27 32 37 --seq BQMall BUS MOBILE
```
- Mặc định không truyền `--update_report`, script sẽ xuất bảng Markdown sang `document/BENCHMARK_REPORT_AUTO.md` để tránh ghi đè báo cáo tổng hợp.
- Dữ liệu chi tiết từng QP luôn được lưu tại [data/benchmark_results.csv](file:///E:/VVCSoftware_VTM/data/benchmark_results.csv).
- Thời gian trong benchmark được lấy theo `[user]` CPU time của VTM và truyền `-o ""` để giữ thư mục gốc sạch sẽ.

### 5.6. Xem video YUV trực quan
```cmd
play_video.bat
```
Hỗ trợ tự động quét danh sách 34 video trong `VideoSequences/`, tua từng frame, phóng to `100%–300%` và xuất frame sang PNG *(hiện hỗ trợ raw YUV 8-bit 4:2:0)*.

---

## 6. Thống kê tập dữ liệu & Hiệu năng đã kiểm chứng

### 6.1. Tập dữ liệu huấn luyện sau làm sạch (`train_cu_model.py`, Track A không leakage)
- **Nguồn dữ liệu:** 21 chuỗi `extra_y4m` tách biệt hoàn toàn khỏi JVET CTC 18 chuỗi, UHD 4K, và 34 chuỗi benchmark (`180,649` dòng quét).
- **Bộ mẫu sạch lấy cân bằng 4 QP (`80,000` mẫu sub-CTU `16x16 / 16x32 / 32x16 / 32x32`):**
  - `QP 22 / 27 / 32 / 37`: mỗi QP đúng `20,000` mẫu (`0` mẫu lỗi biên).
  - Chia theo `seq_name` bằng `GroupShuffleSplit`: Train `14` chuỗi (`54,824`), Validation `3` chuỗi (`10,160`), Held-out Test `4` chuỗi (`15,016`).
- **Chất lượng mô hình 12-Tree RF nhúng trong `CuSplitPredictor.h` (`107,323 B`):**
  - Accuracy trên Held-out Test (@0.50): **79.22%** | Trọng số `std_val`: **0.2844**, `var_val`: **0.2649**, `total_grad`: **0.1721**, `qp`: **0.0587**.
  - Tại ngưỡng `NO_SPLIT_PROB_THRESHOLD = 0.60f` (chọn trên Validation): **SPLIT Recall = 97.42%** (Val) / **95%** (Test), **NO_SPLIT Precision = 82.70%** (Val) / **83%** (Test).

### 6.2. Kết quả Benchmark đơn luồng Track A (`--workers 1`, 4 QP `[22, 27, 32, 37]`, `fs=60`)
- **JVET CTC 18 chuỗi (100% unseen):** Tiết kiệm **+8.81%** (**1.10x**), BD-Rate **+0.73%**, BD-PSNR **-0.042 dB**.
- **UHD 4K Xiph (2 chuỗi, 100% unseen):** Tiết kiệm **+6.73%** (**1.07x**), BD-Rate **+0.11%**, BD-PSNR **-0.004 dB**.
- **Bộ 34 chuỗi (CIF/QCIF/WQVGA):** Tiết kiệm **+5.96%** (**1.06x**), BD-Rate **+0.70%**, BD-PSNR **-0.052 dB**.
- **Kiểm chứng đa frame (B1, 16 frame, 5 reps ghim lõi, 6 chuỗi):** Tiết kiệm **+9.69% ± 0.48%** (**1.11x**), BD-Rate **+0.98%**, BD-PSNR **-0.060 dB**; overhead Sobel + RF (B3): **0.167%–2.108%**.
- Chi tiết xem tại [document/reports/PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md), [document/paper_review/BENCHMARK_34SEQ_W1.md](file:///E:/VVCSoftware_VTM/document/paper_review/BENCHMARK_34SEQ_W1.md) và [document/reports/BAO_CAO_DO_AN.md](file:///E:/VVCSoftware_VTM/document/reports/BAO_CAO_DO_AN.md).
