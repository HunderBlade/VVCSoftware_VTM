# BÁO CÁO ĐỒ ÁN NGHIÊN CỨU & PHÁT TRIỂN

## ĐỀ TÀI: TỐI ƯU HÓA ĐỘ PHỨC TẠP TÍNH TOÁN BỘ MÃ HÓA VIDEO VVC/H.266 (VTM 23.0) DỰA TRÊN PHÂN TÍCH BIÊN CẠNH SOBEL NGƯỠNG ĐỘNG & HỌC MÁY (MACHINE LEARNING)

---

### MỤC LỤC
1. [Tổng quan đề tài & Tính cấp thiết](#1-tổng-quan-đề-tài--tính-cấp-thiết)
2. [Cấu trúc hệ thống phần mềm & Quy chuẩn dự án](#2-cấu-trúc-hệ-thống-phần-mềm--quy-chuẩn-dự-án)
3. [Phương pháp 1: Sobel Fast Intra với Ngưỡng động & Bảng góc VVC chuẩn](#3-phương-pháp-1-sobel-fast-intra-với-ngưỡng-động--bảng-góc-vvc-chuẩn)
4. [Phương pháp 2: AI Fast QTMT CU Partitioning (Dữ liệu sạch 4-QP & 12-Tree RandomForest)](#4-phương-pháp-2-ai-fast-qtmt-cu-partitioning-dữ-liệu-sạch-4-qp--12-tree-randomforest)
5. [Tích hợp C++ Zero-Dependency & Điều khiển CLI hợp nhất](#5-tích-hợp-c-zero-dependency--điều-khiển-cli-hợp-nhất)
6. [Kiểm thử hệ thống, Toàn vẹn Bitstream, Anchor Parity & Benchmark 34 Video](#6-kiểm-thử-hệ-thống-toàn-vẹn-bitstream-anchor-parity--benchmark-34-video)
7. [Hướng dẫn vận hành tóm tắt](#7-hướng-dẫn-vận-hành-tóm-tắt)
8. [Kết luận & Hướng phát triển tiếp theo](#8-kết-luận--hướng-phát-triển-tiếp-theo)

---

## 1. TỔNG QUAN ĐỀ TÀI & TÍNH CẤP THIẾT

### 1.1. Chuẩn nén video Versatile Video Coding (VVC / H.266)
Tiêu chuẩn mã hóa video **VVC (Versatile Video Coding — ITU-T H.266 / ISO/IEC 23090-3)** do nhóm chuyên gia chung **JVET (Joint Video Experts Team)** phát triển giúp tiết kiệm xấp xỉ **50% bitrate** ở cùng mức chất lượng cảm nhận so với thế hệ tiền nhiệm HEVC/H.265. Tuy nhiên, bộ mã hóa tham chiếu **VTM (VVC Test Model 23.0)** có độ phức tạp tính toán tăng khoảng **8–10 lần** do mở rộng không gian tìm kiếm RDO (Rate-Distortion Optimization).

### 1.2. Hai nút thắt tính toán chính trong VVC All-Intra

```mermaid
flowchart TD
    subgraph Bottlenecks["Hai Nút Thắt Tính Toán Chính Trong VTM All-Intra RDO"]
        B1["1. Phân chia cây khối QTMT<br/>(Quadtree + Multi-type Tree)"]
        B2["2. Dự đoán góc trong khung hình<br/>(Intra Prediction: 67 chế độ)"]
    end
    B1 --> C1["Thử đệ quy tối đa 6 nhánh:<br/>NoSplit, QT, BTH, BTV, TTH, TTV<br/>trong EncCu::xCompressCU"]
    B2 --> C2["Duyệt tìm kiếm 67 chế độ<br/>(Planar, DC, 65 góc) qua SATD/HAD<br/>trong IntraSearch::estIntraPredLumaQT"]
```

### 1.3. Mục tiêu nghiên cứu & Chuẩn hóa kỹ thuật (Giai đoạn 1)
1. **Triển khai Sobel Fast Intra với Ngưỡng động chuẩn hóa**:
   - Sử dụng bộ lọc Sobel $3\times 3$ trên khối Luma gốc, chuẩn hóa theo `InternalBitDepth` (10-bit về thang 8-bit), ánh xạ chính xác sang 65 góc VVC thông qua bảng `kAngTable[17]`.
   - Tự điều chỉnh ngưỡng theo $QP$ và độ phức tạp khung hình, đồng thời **bảo toàn toàn bộ các chế độ MPM** trên Reference Line 0 để không làm suy hao hiệu quả nén.
2. **Xây dựng mô hình Học máy Fast QTMT cân bằng 4 mức QP**:
   - Làm sạch dữ liệu trên toàn bộ `545,965` mẫu CU gốc từ `data/vvc_cu_dataset.csv` (loại bỏ các mẫu lỗi tràn bit-depth hoặc ngoài miền suy luận).
   - Lấy mẫu phân tầng cân bằng cả 4 mức `QP = [22, 27, 32, 37]`, huấn luyện tập hợp **12 cây RandomForest nhị phân (`max_depth=6`)** và sinh mã C++ header-only tự động vào [CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h).
3. **Kiến trúc một bản build hợp nhất & Benchmark chuẩn xác**:
   - Hợp nhất các chế độ Anchor / Sobel-only / AI-only / Hybrid vào một file thực thi [EncoderApp.exe](file:///E:/VVCSoftware_VTM/bin/vs18/msvc-19.51/x86_64/release/EncoderApp.exe) duy nhất thông qua hai cờ dòng lệnh `--FastSobelIntra` và `--FastAIQTMT`.
   - Đánh giá đối chứng toàn diện trên **34 chuỗi video** (30 chuỗi gốc + 4 chuỗi mới `BUS` và `MOBILE`) tại `frame_skip = 60` nhằm loại bỏ hoàn toàn sai số từ frame mở đầu đen hoặc trùng lặp.

---

## 2. CẤU TRÚC HỆ THỐNG PHẦN MỀM & QUY CHUẨN DỰ ÁN

Dự án đã được dọn dẹp và tổ chức gọn gàng, loại bỏ toàn bộ file trùng lặp và mã thực thi dư thừa:

```text
E:\VVCSoftware_VTM\
│
├── bin/vs18/msvc-19.51/x86_64/release/   # Bộ thực thi Release x64 (MSVC 19.51, SIMD=AVX2)
│   ├── EncoderApp.exe                    # Trình mã hóa VTM hợp nhất (--FastSobelIntra / --FastAIQTMT)
│   ├── DecoderApp.exe                    # Trình giải mã VVC chuẩn ITU-T
│   └── BitstreamExtractorApp.exe, ...    # Các công cụ xử lý bitstream chuẩn VTM
│
├── build/                                # CMake build cache & Visual Studio 2026 Solution
├── cfg/                                  # File cấu hình chuẩn JVET (encoder_intra_vtm.cfg, ...)
│
├── data/                                 # Dữ liệu, mô hình và kết quả đo
│   ├── vvc_cu_dataset.csv                # Tập dữ liệu CU thô (545,965 dòng, 927 MB)
│   ├── test_64x64.yuv                    # Ảnh mẫu 64x64 phục vụ kiểm thử nhanh
│   ├── benchmark_results.csv             # Kết quả benchmark chi tiết 34 chuỗi video (4 QP)
│   └── models/                           # Mô hình scikit-learn đã lưu (.joblib)
│       ├── cu_early_split_model.joblib
│       └── cu_qtmt_multiclass_model.joblib
│
├── document/                             # Toàn bộ tài liệu dự án & tham chiếu VTM
│   ├── README.md                         # Trang chỉ mục tài liệu
│   ├── reports/                          # Báo cáo tổng hợp (BAO_CAO_DO_AN, BAO_CAO_SO_SANH_VTM, PAPER_REVIEW_SUMMARY)
│   ├── guides/                           # Hướng dẫn dự án, nhật ký HPC & tài liệu kết nối HPC
│   ├── paper/                            # Mã nguồn LaTeX (EN/VI), figures, generate_paper_assets.py
│   ├── paper_review/                     # Báo cáo thực nghiệm chi tiết Track A, B1, B2, B3
│   └── vtm_ref/                          # Tài liệu tham chiếu chính thức từ JVET VTM (trước đây là doc/)
│
├── scripts/                              # 5 module Python tự động hóa
│   ├── extract_dataset.py                # Trích xuất dữ liệu CU chuẩn Anchor (auto env + -fs 60)
│   ├── train_cu_model.py                 # Làm sạch 4-QP, huấn luyện & sinh CuSplitPredictor.h
│   ├── benchmark_sobel.py                # Chạy benchmark đa QP & tính BD-Rate/BD-PSNR tự động
│   ├── bd_rate.py                        # Module tính BD-Rate / BD-PSNR chuẩn JVET (PCHIP/Poly3)
│   └── play_yuv.py                       # Trình phát raw YUV Player GUI (Tkinter)
│
├── source/                               # Mã nguồn C++ VTM 23.0
│   ├── App/EncoderApp/
│   │   ├── EncApp.cpp                    # Truyền cờ FastSobelIntra & FastAIQTMT xuống EncLib
│   │   ├── EncAppCfg.h / EncAppCfg.cpp   # Đăng ký tùy chọn CLI --FastSobelIntra, --FastAIQTMT
│   └── Lib/EncoderLib/
│       ├── EncCfg.h                      # Lưu trữ & getter/setter cấu hình Fast tools
│       ├── CuSplitPredictor.h            # Header suy luận C++ tự sinh (12-tree RF + 6-class tree)
│       ├── EncCu.cpp                     # Tích hợp AI Early Termination (cache 1 lần/CU) & dump CSV
│       └── IntraSearch.h / IntraSearch.cpp # Tích hợp Sobel Fast Intra & bảo toàn MPM
│
├── VideoSequences/                       # 34 chuỗi video raw YUV hợp lệ + Code List.txt
├── build.bat                             # Script biên dịch Release 1-click
├── run_test.bat                          # Script kiểm thử nhanh (64x64, QP 32)
└── play_video.bat                        # Shortcut khởi chạy YUV Player GUI
```

---

## 3. PHƯƠNG PHÁP 1: SOBEL FAST INTRA VỚI NGƯỠNG ĐỘNG & BẢNG GÓC VVC CHUẨN

Thuật toán được cài đặt trong `deriveSobelIntraModes` và `IntraSearch::estIntraPredLumaQT` tại [IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp).

### 3.1. Toán tử Sobel $3\times 3$ & Chuẩn hóa thang Bit-Depth
Với từng điểm ảnh trong khối Luma gốc (kích thước tối thiểu $4\times 4$), tính đạo hàm không gian theo hai phương:
$$G_x = (I_{y-1,x+1} - I_{y-1,x-1}) + 2(I_{y,x+1} - I_{y,x-1}) + (I_{y+1,x+1} - I_{y+1,x-1})$$
$$G_y = (I_{y+1,x-1} - I_{y-1,x-1}) + 2(I_{y+1,x} - I_{y-1,x}) + (I_{y+1,x+1} - I_{y-1,x+1})$$

Do VTM chạy mặc định ở `InternalBitDepth = 10` (dải giá trị `[0, 1023]`) và tổng trọng số mỗi nhánh Sobel là $4$, độ lớn gradient được chuẩn hóa về thang 8-bit tương đương:
$$\text{bdScale} = \frac{1}{2^{\text{bitDepth}-8}}, \qquad \text{sobelScale} = \text{bdScale} \times 0.25, \qquad \text{mag}_8 = (|G_x| + |G_y|) \times \text{sobelScale}$$

> **Khắc phục lỗi Giai đoạn 1:** Đã sửa lỗi gõ nhầm `(rowP1[xp1] - rowP1[xp1])` ở số hạng thứ 3 của $G_y$ thành `(rowP1[xp1] - rowM1[xp1])` và chuẩn hóa bit-depth đồng bộ giữa `m_sobelFrameAvgGrad` (biến thành viên thread-safe thay cho `static`) và `mag8`.

### 3.2. Ánh xạ chính xác hướng cạnh sang góc VVC (`mapEdgeVectorToVvcIntraMode`)
Thay vì dùng phép tính `atan2` kèm ánh xạ tuyến tính (gây sai số 3–4 mode ở vùng góc xiên do bảng góc VVC chia phi tuyến), thuật toán sử dụng trực tiếp vector cạnh vuông góc với gradient $(\Delta x, \Delta y) = (-G_y, G_x)$ và đối chiếu hệ số góc $\times 32$ vào nửa bảng chuẩn VVC:
$$\text{kAngTable}[17] = \{0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 23, 26, 29, 32\}$$
- Nếu $|\Delta x| \ge |\Delta y|$ (cạnh gần ngang quanh `HOR_IDX = 18`): chọn $k \in [0, 16]$ gần $|32 \cdot \Delta y / \Delta x|$ nhất, suy ra mode $18 \pm k$.
- Ngược lại (cạnh gần dọc quanh `VER_IDX = 50`): chọn $k \in [0, 16]$ gần $|32 \cdot \Delta x / \Delta y|$ nhất, suy ra mode $50 \mp k$.

### 3.3. Ngưỡng động & Bảo toàn tập ứng viên MPM
1. **Hệ số QP & Nội dung khung hình:**
   $$S_{QP} = \text{clip}\left(1.0 + \frac{QP - 22}{32.0}, 0.7, 1.8\right), \quad S_{\text{content}} = \text{clip}\left(\frac{\overline{G}_{\text{frame}}}{10.0}, 0.5, 2.5\right)$$
   $$Th_{\text{pixel}} = \max(2.0, 3.0 \cdot S_{\text{content}}), \quad Th_{\text{flat}} = 3.5 \cdot S_{QP} \cdot S_{\text{content}}$$
2. **Chọn ứng viên góc:**
   - Khối phẳng ($\overline{G}_{\text{block}} < Th_{\text{flat}}$): `{Planar(0), DC(1), Hor(18), Ver(50), Dia(34)}`.
   - Khối sắc nét ($R = \text{MaxHist} / \text{TotalGrad} \ge 0.28$): `{Planar, DC, M, M±1}`.
   - Khối phức tạp ($R < 0.28$): `{Planar, DC, M, M±1, M±2}`.
3. **Bảo toàn MPM & Đảm bảo số lượng Full-RD:** Trong `estIntraPredLumaQT`, danh sách ứng viên luôn được bổ sung thêm tối đa 6 **Most Probable Modes (MPM)** từ `PU::getIntraMPMs(pu, mpmList)` trên Reference Line 0 (không trùng lặp) và đệm dự phòng nếu nhỏ hơn `numModesForFullRD`, đồng thời bỏ qua vòng mở rộng SATD thứ 2 khi `FastSobelIntra = 1`.

---

## 4. PHƯƠNG PHÁP 2: AI FAST QTMT CU PARTITIONING (DỮ LIỆU SẠCH 4-QP & 12-TREE RANDOMFOREST)

### 4.1. Làm sạch tập dữ liệu & Tách theo chuỗi không rò rỉ (Track A)
Script [train_cu_model.py](file:///E:/VVCSoftware_VTM/scripts/train_cu_model.py) quét toàn bộ **180,649 dòng** trích xuất từ **21 chuỗi `extra_y4m`** (tách biệt hoàn toàn khỏi 18 chuỗi JVET CTC, 2 chuỗi UHD 4K, và 34 chuỗi benchmark):
- Chỉ giữ các khối thuộc đúng miền suy luận trong `EncCu.cpp`: kích thước $16\times 16, 16\times 32, 32\times 16, 32\times 32$ và thuộc 4 QP chuẩn `[22, 27, 32, 37]` (loại `2,188` dòng meta/ngoài miền, `0` mẫu lỗi biên pixel).
- Thực hiện lấy mẫu cân bằng đúng **20,000 mẫu/QP** → Tổng cộng **80,000 mẫu sạch**.
- Dùng `GroupShuffleSplit` theo `seq_name`: **Train `14` chuỗi (`54,824` mẫu)** / **Validation `3` chuỗi (`10,160` mẫu)** / **Held-out Test `4` chuỗi (`15,016` mẫu)**, chọn ngưỡng $\tau$ trên Validation.

### 4.2. Vector 16 đặc trưng & Độ quan trọng (Feature Importance)
Mỗi khối CU được rút trích 16 đặc trưng tính toán nhanh bằng một lượt quét pixel:
- **Hình học & QP:** `width`, `height`, `qp`, `log2_w`, `log2_h`, `aspect_ratio`.
- **Thống kê cường độ Luma:** `mean_val`, `var_val`, `std_val`.
- **Gradient định hướng:** `mean_gx`, `mean_gy`, `grad_ratio`, `total_grad`.
- **Bất đối xứng 4 góc phần tư ($Q_1..Q_4$):** `diff_horz`, `diff_vert`, `quad_var`.

Trên tập huấn luyện sạch Track A, `RandomForestClassifier` (12 cây, `max_depth=6`, `min_samples_leaf=30`) ghi nhận phân bố độ quan trọng thực tế:
- `std_val` (`0.2844`), `var_val` (`0.2649`), `total_grad` (`0.1721`), `quad_var` (`0.0680`), `qp` (`0.0587`), `mean_gx` (`0.0572`), `mean_gy` (`0.0260`), `grad_ratio` (`0.0213`).

### 4.3. Đánh giá mô hình xuất ra C++ thực tế
Hệ thống xuất thẳng toàn bộ **12 cây RandomForest nhị phân** (`predictNoSplitTree_0..11`) vào [CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h) (`107,323 B`) và chọn ngưỡng xác suất `NO_SPLIT_PROB_THRESHOLD = 0.60f` trên tập Validation:

| Mô hình | Mục tiêu | Độ chính xác (@0.50) | SPLIT Recall | NO_SPLIT Precision | NO_SPLIT Recall | Trạng thái |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **12-Tree Binary RandomForest** | `NO_SPLIT` vs `SPLIT` | **79.22%** | **97.42%** (Val) / **95%** (Test) | **82.70%** (Val) / **83%** (Test) | **44.36%** (Val) / **49%** (Test) | **Đang nhúng trực tiếp trong C++** |
| **6-Class DecisionTree (`depth=7`)** | 6 nhãn QTMT | **43.97%** | — | — | — | Nhúng hàm `predictSplitMode` (tỉa nhánh dư) |

---

## 5. TÍCH HỢP C++ ZERO-DEPENDENCY & ĐIỀU KHIỂN CLI HỢP NHẤT

### 5.1. Suy luận 1 lần/CU & An toàn cây phân vùng
Trong `EncCu::xCompressCU` ([EncCu.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCu.cpp)):
- Kết quả `CuPredictor::extractFeatures(...)` và `CuPredictor::shouldEarlyTerminateNoSplit(feats)` được **cache vào `aiSplitEvaluated` / `aiEarlyTerminateNoSplit`** trước vòng lặp chế độ để chỉ tính **đúng 1 lần cho mỗi CU** (khắc phục lỗi tính lặp tối đa 5 lần qua các nhánh `QT, BTH, BTV, TTH, TTV` trước đây).
- Giữ nguyên ràng buộc an toàn: chỉ can thiệp khối Luma sub-CTU ($16 \le w, h \le 32$) nằm hoàn toàn trong biên ảnh (`blk.x + blk.width <= lwidth()` và `blk.y + blk.height <= lheight()`), tránh vi phạm Dual-Tree Chroma ($32\times 32$) và lỗi truy cập bộ nhớ ở biên.
- Sửa `saveCuTrainingData` dùng `std::filesystem::is_directory("data")` (thay cho `std::ifstream("data")` vốn luôn `false` trên Windows MSVC) và fallback QP an toàn về `32`.

### 5.2. Gắn tham số CLI qua `EncCfg` / `EncAppCfg`
Ba cờ mới được đăng ký chuẩn vào hệ thống cấu hình VTM ([EncCfg.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCfg.h), [EncAppCfg.h](file:///E:/VVCSoftware_VTM/source/App/EncoderApp/EncAppCfg.h), [EncAppCfg.cpp](file:///E:/VVCSoftware_VTM/source/App/EncoderApp/EncAppCfg.cpp), [EncApp.cpp](file:///E:/VVCSoftware_VTM/source/App/EncoderApp/EncApp.cpp)):
- `--FastSobelIntra=1|0` *(mặc định `1`)*
- `--FastAIQTMT=1|0` *(mặc định `1`)*
- `--FastAIQTMTThresh=<float>` *(mặc định `0.60`)*

Đồng thời `EncAppCfg.cpp` đặt `inputBitDepth = 8` cho đầu vào Y4M 8-bit chuẩn và các script Python hỗ trợ `--bit-depth {8,10}`. Nhờ đó chỉ cần **một file `EncoderApp.exe` duy nhất** để chạy cả 4 cấu hình: Anchor (`0/0`), Sobel-only (`1/0`), AI-only (`0/1`), và Hybrid (`1/1`).

---

## 6. KIỂM THỬ HỆ THỐNG, TOÀN VẸN BITSTREAM, ANCHOR PARITY & BENCHMARK 34 VIDEO

### 6.1. Biên dịch, Quick Test & Kiểm tra đối chứng Anchor
1. **Biên dịch (`build.bat`):** Clean build với Visual Studio 18 (2026) MSVC 19.51 x64 Release (`SIMD=AVX2`) thành công 100% không lỗi.
2. **Quick Test (`run_test.bat` + `DecoderApp.exe`):**
   - Mã hóa `data\test_64x64.yuv` (QP 32, 1 frame): log `FAST TOOL CFG` hiển thị `FastSobelIntra:1 FastAIQTMT:1`, kết quả `1552 bits [Y 41.4664 dB]` trong `1.045 sec.`.
   - Giải mã `DecoderApp.exe -b .\data\test.vvc -o .\data\test_dec.yuv`: hoàn thành trong `0.110 sec.` với **0 lỗi**.
3. **Anchor Parity Test (`data\test_64x64.yuv`, QP 32):**
   - Bản Anchor gốc và `EncoderApp.exe --FastSobelIntra=0 --FastAIQTMT=0` cho kết quả khớp tuyệt đối: **`1736 bits`**, **`Y 44.4306 dB`**, kích thước bitstream **`217 bytes`**.

### 6.2. Benchmark đơn luồng Track A (`--workers 1`, `--mode hybrid`)
- **Cấu hình:** `EncoderAppStatic` bản Anchor (`0/0`) vs bản Hybrid (`1/1`) trên **18 chuỗi JVET CTC (100% unseen)**, **2 chuỗi UHD 4K Xiph (100% unseen)**, **34 chuỗi benchmark**, và **6 chuỗi Ablation / Threshold Sweep**, 4 mức QP `[22, 27, 32, 37]`, `--frame_skip 60`, `--frames 1`, `--workers 1`, đo theo `[user]` CPU time, tính BD-Rate/BD-PSNR bằng PCHIP ([benchmark_sobel.py](file:///E:/VVCSoftware_VTM/scripts/benchmark_sobel.py)).
- **Nguồn dữ liệu:** [data/paper_review/](file:///E:/VVCSoftware_VTM/data/paper_review), [document/reports/PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md) và [document/paper_review/BENCHMARK_34SEQ_W1.md](file:///E:/VVCSoftware_VTM/document/paper_review/BENCHMARK_34SEQ_W1.md).

#### Tổng hợp kết quả Track A (`--workers 1`)
| Bộ thử nghiệm | Số chuỗi | Tiết kiệm thời gian TB | Tăng tốc | **BD-Rate TB** | **BD-PSNR TB** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **JVET CTC (Class A–E, unseen)** | 18 | **+8.81%** | **1.10x** | **+0.73%** | -0.042 dB |
| **UHD 4K (Xiph 3840x2160, unseen)** | 2 | **+6.73%** | **1.07x** | **+0.11%** | -0.004 dB |
| **34 chuỗi (CIF/QCIF/WQVGA)** | 34 | **+5.96%** | **1.06x** | **+0.70%** | -0.052 dB |
| **Ablation: Chỉ Sobel (6 chuỗi)** | 6 | **+4.07%** | 1.04x | +0.64% | -0.040 dB |
| **Ablation: Chỉ AI T=0.60 (6 chuỗi)** | 6 | **+4.15%** | 1.04x | +0.18% | -0.009 dB |
| **Ablation: Hybrid T=0.60 (6 chuỗi)** | 6 | **+8.41%** | 1.09x | +0.96% | -0.058 dB |
| **Threshold Sweep: Hybrid T=0.70** | 6 | **+5.69%** | 1.07x | +0.83% | -0.051 dB |
| **Threshold Sweep: Hybrid T=0.65** | 6 | **+6.38%** | 1.08x | +0.75% | -0.047 dB |
| **Threshold Sweep: Hybrid T=0.55** | 6 | **+9.65%** | 1.11x | +1.11% | -0.066 dB |
| **Threshold Sweep: Hybrid T=0.50** | 6 | **+13.16%** | 1.15x | +1.39% | -0.080 dB |
| **Multi-frame 16f (B1, 5 reps, pinned core)** | 6 | **+9.69% ± 0.48%** | **1.11x** | +0.98% | -0.060 dB |
| **Profiling Overhead (B3, `b3_profiling.csv`)** | 4 | **0.167%–2.108%** *(overhead)* | — | — | — |

#### Phân tích bộ 34 chuỗi (`--workers 1`) theo nhóm độ phân giải & mức QP
| Nhóm / QP | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :---: | :---: | :---: | :---: |
| **Class D (`416x240`)** | 14 | **+6.92%** | **+0.90%** | -0.064 dB |
| **Class CIF (`352x288`)** | 9 | **+5.64%** | **+0.65%** | -0.049 dB |
| **Class QCIF (`176x144`)** | 11 | **+5.02%** | **+0.48%** | -0.039 dB |
| **QP 22** | 34 | **+4.70%** *(agg)* | — | — |
| **QP 27** | 34 | **+6.20%** *(agg)* | — | — |
| **QP 32** | 34 | **+6.47%** *(agg)* | — | — |
| **QP 37** | 34 | **+5.78%** *(agg)* | — | — |

#### Bảng kết quả chi tiết 34 chuỗi video (Anchor vs Fast Hybrid, `--workers 1`)
| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | % Tiết kiệm | **BD-Rate (%)** | **BD-PSNR (dB)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `BasketballDrill_416x240_50.yuv` | 416x240 | 12.70s | 12.18s | +4.08% | +0.74% | -0.049 dB |
| 2 | `BasketballDrive_416x240_50.yuv` | 416x240 | 11.89s | 11.16s | +6.13% | +0.92% | -0.058 dB |
| 3 | `BasketballPass_416x240_50.yuv` | 416x240 | 8.01s | 7.12s | **+11.16%** | +0.56% | -0.036 dB |
| 4 | `BigBuckBunny_176x144_12.yuv` | 176x144 | 3.06s | 3.01s | +1.53% | +0.57% | -0.050 dB |
| 5 | `BigBuckBunny_176x144_24.yuv` | 176x144 | 1.92s | 1.73s | +10.06% | **-0.24%** | +0.021 dB |
| 6 | `BigBuckBunny_352x288_24.yuv` | 352x288 | 4.27s | 3.78s | **+11.51%** | +0.18% | -0.013 dB |
| 7 | `BlowingBubbles_416x240_50.yuv` | 416x240 | 17.41s | 16.34s | +6.14% | +0.83% | -0.052 dB |
| 8 | `BQMall_416x240_60.yuv` | 416x240 | 13.57s | 12.68s | +6.56% | +1.06% | -0.079 dB |
| 9 | `BQSquare_416x240_60.yuv` | 416x240 | 14.32s | 13.46s | +6.04% | +1.69% | -0.148 dB |
| 10 | `BQTerrace_416x240_50.yuv` | 416x240 | 12.06s | 11.26s | +6.70% | +0.87% | -0.067 dB |
| 11 | `BUS_176x144_15_orig_01.yuv` | 176x144 | 4.39s | 4.11s | +6.31% | +0.67% | -0.053 dB |
| 12 | `BUS_352x288_30_orig_01.yuv` | 352x288 | 16.50s | 15.85s | +3.94% | +0.39% | -0.030 dB |
| 13 | `Cactus_416x240_60.yuv` | 416x240 | 14.25s | 13.27s | +6.90% | +0.81% | -0.055 dB |
| 14 | `Foreman_352x288_30.yuv` | 352x288 | 10.71s | 10.35s | +3.33% | +0.53% | -0.026 dB |
| 15 | `Kimono_416x240_24.yuv` | 416x240 | 13.20s | 12.25s | +7.17% | +0.77% | -0.048 dB |
| 16 | `Mobcal_176x144_25.yuv` | 176x144 | 5.41s | 5.29s | +2.16% | +0.50% | -0.041 dB |
| 17 | `Mobcal_176x144_50.yuv` | 176x144 | 5.82s | 5.59s | +3.94% | +0.63% | -0.048 dB |
| 18 | `Mobcal_352x288_50.yuv` | 352x288 | 19.01s | 18.46s | +2.90% | +0.21% | -0.016 dB |
| 19 | `MOBILE_176x144_15_orig_01.yuv` | 176x144 | 5.53s | 5.48s | +0.88% | +0.22% | -0.026 dB |
| 20 | `MOBILE_352x288_30_orig_01.yuv` | 352x288 | 19.47s | 18.55s | +4.76% | +0.77% | -0.079 dB |
| 21 | `Parkrun_176x144_25.yuv` | 176x144 | 5.78s | 5.43s | +6.14% | +0.11% | -0.009 dB |
| 22 | `Parkrun_176x144_50.yuv` | 176x144 | 5.56s | 5.28s | +5.04% | **-0.03%** | +0.001 dB |
| 23 | `Parkrun_352x288_50.yuv` | 352x288 | 20.16s | 19.62s | +2.71% | +0.20% | -0.018 dB |
| 24 | `ParkScene_416x240_24.yuv` | 416x240 | 14.81s | 14.11s | +4.71% | +0.25% | -0.014 dB |
| 25 | `RaceHorses_416x240_30.yuv` | 416x240 | 14.16s | 13.27s | +6.29% | +0.81% | -0.054 dB |
| 26 | `Vidyo1_176x144_60.yuv` | 176x144 | 3.73s | 3.45s | +7.43% | +0.65% | -0.056 dB |
| 27 | `Vidyo1_352x288_60.yuv` | 352x288 | 9.19s | 8.72s | +5.14% | +1.23% | -0.092 dB |
| 28 | `Vidyo1_416x240_60.yuv` | 416x240 | 8.87s | 8.14s | +8.30% | +1.13% | -0.086 dB |
| 29 | `Vidyo2_176x144_60.yuv` | 176x144 | 3.47s | 3.30s | +4.96% | +1.20% | -0.088 dB |
| 30 | `Vidyo2_352x288_60.yuv` | 352x288 | 9.15s | 8.37s | +8.59% | +1.57% | -0.113 dB |
| 31 | `Vidyo2_416x240_60.yuv` | 416x240 | 8.81s | 7.88s | **+10.50%** | +1.58% | -0.113 dB |
| 32 | `Vidyo3_176x144_60.yuv` | 176x144 | 3.74s | 3.49s | +6.74% | +1.05% | -0.085 dB |
| 33 | `Vidyo3_352x288_60.yuv` | 352x288 | 9.57s | 8.82s | +7.84% | +0.77% | -0.052 dB |
| 34 | `Vidyo3_416x240_60.yuv` | 416x240 | 8.99s | 8.44s | +6.15% | +0.53% | -0.037 dB |

> **Nhận xét kỹ thuật:** Với bộ lọc MPM + mô hình Track A không rò rỉ dữ liệu (`extra_y4m`, ngưỡng AI `0.60`), bản Hybrid đạt **+8.81%** tiết kiệm trên 18 chuỗi Modified CTC unseen (**+0.73%** BD-Rate), **+5.96%** trên 34 chuỗi (**+0.70%** BD-Rate, toàn bộ 34/34 chuỗi đều tiết kiệm thời gian dương từ `+0.88%` đến `+11.51%`), và **+9.69% ± 0.48%** (**+0.98%** BD-Rate) trong kiểm chứng đa frame 16 frame lặp 5 lần ghim lõi (B1, kèm recheck `250841`). Ngoài ra, Phase 0 (`227784`) đã xác nhận **16/16 trường hợp bit-exact** (`cmp -s` + `SHA-256`) khi tắt cả hai cờ, và B3 profiling xác nhận tổng overhead Sobel + RF chỉ chiếm **0.167%–2.108%** thời gian user. Bảng chi tiết xem tại [document/paper_review/BENCHMARK_34SEQ_W1.md](file:///E:/VVCSoftware_VTM/document/paper_review/BENCHMARK_34SEQ_W1.md) và [document/paper_review/B1_MULTIFRAME.md](file:///E:/VVCSoftware_VTM/document/paper_review/B1_MULTIFRAME.md).

---

## 7. HƯỚNG DẪN VẬN HÀNH TÓM TẮT

Xem chi tiết tại [document/guides/HUONG_DAN_DU_AN.md](file:///E:/VVCSoftware_VTM/document/guides/HUONG_DAN_DU_AN.md). Các lệnh cốt lõi:
- **Biên dịch Release:** `build.bat`
- **Quick test & kiểm tra giải mã:** `run_test.bat`
- **Huấn luyện lại mô hình & cập nhật C++ header:** `python scripts\train_cu_model.py`
- **Trích xuất thêm dữ liệu chuẩn Anchor:** `python scripts\extract_dataset.py --frames 1 --frame_skip 60 --qp 22 27 32 37`
- **Benchmark toàn bộ 34 video:** `python scripts\benchmark_sobel.py --mode hybrid --workers 3 --frame_skip 60 --frames 1 --qps 22 27 32 37 --update_report`
- **Xem video raw YUV:** `play_video.bat`

---

## 8. KẾT LUẬN & HƯỚNG PHÁT TRIỂN TIẾP THEO

### 8.1. Kết quả đạt được sau Giai đoạn 1
- Làm sạch cấu trúc thư mục dự án, hợp nhất một file `EncoderApp.exe` điều khiển linh hoạt qua `--FastSobelIntra` và `--FastAIQTMT`.
- Sửa triệt để các lỗi trong `IntraSearch.cpp`, `EncCu.cpp`, `train_cu_model.py`, `extract_dataset.py`, và `benchmark_sobel.py`.
- Chuẩn hóa bộ dữ liệu sạch cân bằng 4 QP (`80,000` mẫu từ 21 chuỗi `extra_y4m` tách biệt theo `GroupShuffleSplit`) và nhúng thành công tập hợp 12 cây RandomForest C++ (Test Acc **79.22%** @0.50, Val SPLIT Recall **97.42%** @0.60, `qp` importance **0.0587**).
- Đạt **+0.70% BD-Rate** (`-0.052 dB` BD-PSNR) và **+5.96%** tiết kiệm thời gian trung bình (đỉnh **+11.51%**) trên **34/34 chuỗi video** (`--workers 1`), **+8.81%** (`+0.73%` BD-Rate) trên **18 chuỗi JVET CTC**, **+6.73%** (`+0.11%` BD-Rate) trên **2 chuỗi UHD 4K**, và **+9.69% ± 0.48%** (`+0.98%` BD-Rate) trong kiểm chứng đa frame 16 frame lặp 5 lần ghim lõi (B1).

### 8.2. Hướng phát triển (Giai đoạn 2 & 3)
1. **Tỉa hướng phân chia MTT (`BTH/TTH` vs `BTV/TTV`):** Khai thác mô hình đa lớp để loại bỏ sớm nhánh chia ngang hoặc chia dọc khi xác suất hướng đối nghịch thấp — chìa khóa đẩy mức tiết kiệm thời gian lên **25–45%** ngay cả trên các chuỗi kết cấu dày (`MOBILE`, `BUS`) mà vẫn giữ BD-Rate quanh **1.5–2.0%**.
2. **Bổ sung đặc trưng ngữ cảnh RD & khối lân cận:** Tận dụng `bestCS->cost` (sau bước `NO_SPLIT` đã tính sẵn), `qtDepth`, `btDepth`, và độ sâu khối trái/trên (chi phí gần như bằng 0) để nâng độ chính xác dự đoán.
3. **Vector hóa AVX2:** Viết lại `CuPredictor::extractFeatures` và vòng lọc Sobel bằng tập lệnh SIMD AVX2 (tương tự `source/Lib/CommonLib/x86`) để xóa bỏ overhead khi khối không được dừng sớm.
4. **Mở rộng cấu hình Inter (RA / LDB) & 10-bit Viewer:** Bổ sung mô hình cho P/B-slice và nâng cấp `play_yuv.py` đọc trực tiếp file tái tạo `10-bit` của VTM.
