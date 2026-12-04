# BÁO CÁO SO SÁNH CHI TIẾT: VTM 23.0 GỐC vs DỰ ÁN TỐI ƯU HÓA (AI QTMT + SOBEL FAST INTRA)

> **Tài liệu đối chiếu trực tiếp** giữa mã nguồn gốc chính thức của JVET tại [so_sanh/VVCSoftware_VTM](file:///E:/VVCSoftware_VTM/so_sanh/VVCSoftware_VTM) (`https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM.git`, tag `VTM-23.0`, commit `8fc967501`) và mã nguồn đồ án hiện tại tại [E:\VVCSoftware_VTM](file:///E:/VVCSoftware_VTM).

---

## 1. TỔNG QUAN SO SÁNH (BỨC TRANH TOÀN CẢNH)

Khi đối chiếu từng tệp tin giữa **VTM 23.0 gốc (619 tệp)** và **dự án hiện tại**, toàn bộ thay đổi chỉ tập trung gọn gàng ở phía **Bộ mã hóa (Encoder)** và **hệ sinh thái Python tự động hóa**, hoàn toàn **không đụng chạm** vào bộ giải mã hay chuẩn cú pháp bitstream:

```mermaid
flowchart LR
    subgraph Goc["VTM 23.0 Gốc (Anchor)"]
        A1["Thử đủ 6 nhánh chia khối QTMT<br/>(NoSplit, QT, BTH, BTV, TTH, TTV)"] --> A2["Duyệt đủ 67 góc Intra<br/>(SATD + Mở rộng góc + MPM)"]
    end
    subgraph Moi["Dự án Đồ án (Hợp nhất CLI)"]
        B0["Cờ CLI: --FastAIQTMT & --FastSobelIntra"] --> B1["1. AI RandomForest (12 cây)<br/>Dừng sớm nếu CU phẳng/đồng nhất"]
        B1 -->|"Nếu cần chia tiếp"| B2["2. Sobel 3x3 + Ngưỡng động<br/>Chỉ thử 5-7 góc chính + 6 MPM"]
    end
    Goc -. "0 file CommonLib/DecoderLib bị sửa<br/>Bit-exact khi tắt 2 cờ (=0)" .- Moi
```

### Bảng kiểm kê mọi thay đổi so với VTM 23.0 gốc

| Hạng mục | Số lượng | Chi tiết cụ thể | Ý nghĩa |
| :--- | :---: | :--- | :--- |
| **File C++ sửa đổi** | **7** | `EncApp.cpp`, `EncAppCfg.h`, `EncAppCfg.cpp`, `EncCfg.h`, `EncCu.cpp`, `IntraSearch.h`, `IntraSearch.cpp` | Chỉ sửa đúng phần cấu hình và 2 hàm tìm kiếm nặng nhất của Encoder |
| **File C++ thêm mới** | **1** | [CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h) (`107,323 B`) | Header AI tự sinh, chạy trực tiếp trong C++ không cần thư viện ngoài |
| **Phần lõi chuẩn VVC không sửa** | **100%** | `CommonLib/` (`0` sửa), `DecoderLib/` (`0` sửa), `Utilities/` (`0` sửa), `cfg/` (`0` sửa) | Bảo đảm **100% tương thích chuẩn ITU-T H.266 / VVC** |
| **Cấu hình Git** | **1** | [.gitignore](file:///E:/VVCSoftware_VTM/.gitignore) (`+11/-0` dòng) | Bỏ qua file dữ liệu nặng, thư mục build, `VideoSequences/`, `so_sanh/`, `graphify-out/` |
| **Script chạy nhanh (`.bat`)** | **3** | [build.bat](file:///E:/VVCSoftware_VTM/build.bat), [run_test.bat](file:///E:/VVCSoftware_VTM/run_test.bat), [play_video.bat](file:///E:/VVCSoftware_VTM/play_video.bat) | Biên dịch, kiểm thử nhanh và mở trình xem video chỉ bằng 1 click |
| **Thư mục & công cụ mới** | **4** | [scripts/](file:///E:/VVCSoftware_VTM/scripts) (Python + `hpc/`), [data/](file:///E:/VVCSoftware_VTM/data), [document/](file:///E:/VVCSoftware_VTM/document) (`reports/`, `guides/`, `paper/`, `paper_review/`, `vtm_ref/`), [VideoSequences/](file:///E:/VVCSoftware_VTM/VideoSequences) | Trích xuất dữ liệu, huấn luyện AI, benchmark tự động (local & Slurm HPC) và tài liệu |

---

## 2. GIẢI THÍCH CHI TIẾT & DỄ HIỂU TỪNG THAY ĐỔI C++

Để dễ hình dung, hãy tưởng tượng bộ mã hóa VTM gốc giống như một người thợ mộc quá kỹ tính: với **mỗi ô vuông ảnh**, anh ta đều thử cưa theo **6 cách khác nhau**, rồi ở mỗi mảnh lại thử tô màu theo **67 hướng khác nhau** để xem cách nào đẹp nhất và tốn ít dung lượng nhất. Điều đó giúp nén rất tốt nhưng làm máy chạy chậm gấp 8–10 lần bình thường.

Dự án này giữ nguyên "bộ khung chuẩn" của VTM, chỉ thêm vào **hai bộ lọc thông minh** và **công tắc bật/tắt** cho chúng.

---

### Nhóm 1: Công tắc bật/tắt trực tiếp qua dòng lệnh (`EncCfg`, `EncAppCfg`, `EncApp`)

- **Các file đã sửa (4 file):**
  - [source/Lib/EncoderLib/EncCfg.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCfg.h) (`2951 → 2957` dòng, `+6/-0`)
  - [source/App/EncoderApp/EncAppCfg.h](file:///E:/VVCSoftware_VTM/source/App/EncoderApp/EncAppCfg.h) (`1094 → 1096` dòng, `+2/-0`)
  - [source/App/EncoderApp/EncAppCfg.cpp](file:///E:/VVCSoftware_VTM/source/App/EncoderApp/EncAppCfg.cpp) (`5741 → 5744` dòng, `+3/-0`)
  - [source/App/EncoderApp/EncApp.cpp](file:///E:/VVCSoftware_VTM/source/App/EncoderApp/EncApp.cpp) (`2077 → 2079` dòng, `+2/-0`)
- **VTM gốc làm gì?** Không có hai tham số này; muốn bật/tắt thuật toán thử nghiệm bằng `#define` thì phải sửa code rồi biên dịch lại từ đầu.
- **Dự án đã làm gì?** Đăng ký thêm 3 tham số `m_useFastSobelIntra` (mặc định `true`), `m_useFastAIQTMT` (mặc định `true`), và `m_fastAIQTMTThresh` (mặc định `0.60`, cho phép tinh chỉnh ngưỡng dừng sớm tại runtime) xuyên suốt từ lớp đọc tham số CLI (`EncAppCfg`) → ứng dụng (`EncApp`) → cấu hình lõi encoder (`EncCfg`). Đồng thời `EncAppCfg.cpp` tự động đặt `inputBitDepth = 8` cho đầu vào Y4M 8-bit chuẩn và các script Python hỗ trợ `--bit-depth {8,10}`.
- **Lợi ích dễ hiểu:** Chỉ cần **một file `EncoderApp.exe` duy nhất**, người dùng có thể bật/tắt từng thuật toán ngay khi gõ lệnh:
  - `--FastSobelIntra=0 --FastAIQTMT=0`: chạy y hệt VTM 23.0 gốc (**Anchor**).
  - `--FastSobelIntra=1 --FastAIQTMT=0`: chỉ chạy **Sobel**.
  - `--FastSobelIntra=0 --FastAIQTMT=1`: chỉ chạy **AI QTMT**.
  - `--FastSobelIntra=1 --FastAIQTMT=1` *(mặc định)*: chạy kết hợp cả hai (**Hybrid**).

---

### Nhóm 2: Tăng tốc chọn hướng Intra bằng phân tích biên Sobel (`IntraSearch.h`, `IntraSearch.cpp`)

- **Các file đã sửa (2 file):**
  - [source/Lib/EncoderLib/IntraSearch.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.h) (`511 → 513` dòng, `+2/-0`)
  - [source/Lib/EncoderLib/IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp) (`6374 → 6644` dòng, `+349/-79`)

#### Vấn đề của VTM 23.0 gốc
Trong hàm `IntraSearch::estIntraPredLumaQT`, để tìm hướng dự đoán tốt nhất cho một khối ảnh, VTM gốc chạy 2 vòng quét SATD:
1. Vòng 1 thử toàn bộ các mode chẵn (khoảng 35 chế độ trong 67 chế độ).
2. Vòng 2 tiếp tục thử các mode lẻ nằm cạnh những mode tốt nhất của vòng 1.

#### Cách giải quyết của dự án (dễ hiểu theo từng bước)
Thay vì thử mù hàng chục hướng, hàm mới `deriveSobelIntraModes` **"nhìn" bức ảnh gốc bằng bộ lọc cạnh Sobel $3\times 3$** để đoán trước hướng của nét vẽ/vật thể trong khối đó:

1. **Đo độ phức tạp toàn khung hình (`m_sobelCachedPoc`, `m_sobelFrameAvgGrad`):**
   - Mỗi khung hình mới (POC mới), encoder lấy mẫu nhanh độ tương phản biên trung bình của cả ảnh **1 lần duy nhất** và lưu lại trong biến thành viên của `IntraSearch` (an toàn khi chạy đa luồng, không dùng biến `static` toàn cục).
2. **Tính hướng cạnh bằng bộ lọc Sobel $3\times 3$ & chuẩn hóa 10-bit:**
   - Tính độ biến thiên ngang $G_x$ và dọc $G_y$ tại từng pixel (đã sửa lỗi công thức $G_y$ ở số hạng cuối `rowP1[xp1] - rowM1[xp1]`).
   - Vì VTM xử lý nội bộ ở **10-bit** (`0..1023`, lớn gấp 4 lần 8-bit) và tổng trọng số của mặt nạ Sobel là 4, độ lớn gradient được nhân với `bdScale * 0.25` để đưa về cùng một thước đo 8-bit chuẩn.
3. **Ngưỡng động thích ứng (`sQp`, `sContent`, `thPixel`, `thFlat`):**
   - **Theo QP:** Khi $QP$ cao (nén mạnh, chi tiết nhỏ đằng nào cũng bị mờ), ngưỡng phẳng tăng lên để bỏ qua nhiễu nhỏ.
   - **Theo nội dung video:** Phim hoạt hình nền phẳng hay video nhiều chi tiết sẽ tự điều chỉnh ngưỡng tương ứng.
   - Nếu độ biến thiên trung bình của khối nhỏ hơn `thFlat` (khối trơn/phẳng như bầu trời, bức tường): không cần tính góc nữa, chỉ thử đúng 5 hướng cơ bản `{Planar, DC, Ngang(18), Dọc(50), Chéo(34)}`.
4. **Quy đổi hướng cạnh sang đúng góc VVC (`mapEdgeVectorToVvcIntraMode`):**
   - Thay vì dùng hàm lượng giác `atan2` chậm và chia đều góc tuyến tính (vốn bị lệch ở vùng góc xiên do chuẩn VVC chia khoảng góc phi tuyến), hàm dùng tỷ lệ $\Delta y / \Delta x$ so trực tiếp với bảng góc chuẩn `kAngTable[17]` của VVC để chọn chính xác mode góc chính $M$.
   - Nếu cạnh sắc nét ($R \ge 0.28$), chỉ lấy **3 góc** $\{M, M-1, M+1\}$; nếu vân phức tạp hơn ($R < 0.28$), lấy **5 góc** $\{M, M\pm 1, M\pm 2\}$.
5. **Bảo toàn các mode phổ biến từ khối lân cận (MPM):**
   - Đây là điểm chốt giữ chất lượng nén: ngoài các góc do Sobel tìm ra, code vẫn lấy thêm tối đa 6 **MPM (Most Probable Modes)** thông qua `PU::getIntraMPMs(pu, mpmList)` — vì nếu các khối hàng xóm đều đang nghiêng theo một hướng thì xác suất khối hiện tại cùng hướng đó rất cao và tốn cực ít bit để mã hóa chỉ số mode.
   - Đồng thời tắt vòng quét góc lẻ thứ 2 khi `FastSobelIntra = 1`.

---

### Nhóm 3: Dừng sớm phân chia khối CU bằng AI RandomForest (`EncCu.cpp`, `CuSplitPredictor.h`)

- **Các file thay đổi/thêm mới:**
  - [source/Lib/EncoderLib/EncCu.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCu.cpp) (`4791 → 4883` dòng, `+92/-0`)
  - [source/Lib/EncoderLib/CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h) (File mới, `107,323 B`)

#### Vấn đề của VTM 23.0 gốc
Hàm `EncCu::xCompressCU` chịu trách nhiệm tìm cách chia tối ưu cho từng khối CU theo cấu trúc cây **QTMT** (`NO_SPLIT`, chia tư `QT`, chia đôi ngang/dọc `BTH/BTV`, chia ba ngang/dọc `TTH/TTV`). Ngay cả khi một vùng ảnh $32\times 32$ hay $16\times 16$ rất đồng nhất và phương án không chia (`NO_SPLIT`) đã rất tốt, VTM gốc vẫn phải thử đệ quy hết các nhánh chia nhỏ bên dưới rồi mới kết luận "thôi không chia nữa".

#### Cách giải quyết của dự án (2 phần trong C++)
1. **Hàm thu thập dữ liệu mẫu (`saveCuTrainingData` ở cuối `EncCu::xCompressCU`):**
   - Khi bình thường (`VTM_DUMP_DATASET` không bật), hàm này thoát ngay lập tức (`return;`) không tốn CPU.
   - Khi chạy trích xuất dữ liệu (`VTM_DUMP_DATASET=1`), sau khi VTM gốc tìm xong cách chia tối ưu cho khối CU, hàm sẽ lưu lại vào file CSV (`data/vvc_cu_dataset.csv`): kích thước `(width, height)`, `qp`, nhãn cách chia tốt nhất (`0..5`), và toàn bộ giá trị pixel Luma của khối.
   - *(Đã sửa lỗi kiểm tra thư mục trên Windows bằng `std::filesystem::is_directory("data")` để không ghi nhầm ra thư mục gốc).*
2. **Bộ suy luận AI siêu nhẹ & Dừng sớm (`CuSplitPredictor.h` + nhánh `isModeSplit` trong `EncCu.cpp`):**
   - Khi bật `--FastAIQTMT=1`, ngay sau khi VTM thử xong `NO_SPLIT` và chuẩn bị bước vào các nhánh chia `isModeSplit`:
     - **Chỉ can thiệp vùng an toàn:** Khối Luma kích thước $16\times 16, 16\times 32, 32\times 16, 32\times 32$ và nằm hoàn toàn bên trong biên ảnh (không đụng biên ảnh và giữ nguyên khối $64\times 64$ để tránh xung đột cây tách màu Chroma `DualITree`).
     - **Tính đúng 1 lần cho mỗi CU:** Dùng cờ `aiSplitEvaluated` và `aiEarlyTerminateNoSplit` để tính 16 đặc trưng **chỉ 1 lần duy nhất**, không tính lại khi duyệt qua 5 nhánh `QT, BTH, BTV, TTH, TTV`.
     - **16 đặc trưng đầu vào (`extractFeatures`):** kích thước (`width, height, log2_w, log2_h, aspect_ratio`), mức nén (`qp`), độ sáng & độ nhiễu (`mean_val, var_val, std_val`), cường độ biên ngang/dọc (`mean_gx, mean_gy, grad_ratio, total_grad`), và độ chênh lệch giữa 4 góc phần tư của khối (`diff_horz, diff_vert, quad_var`).
     - **Ra quyết định bằng 12 cây RandomForest (`shouldEarlyTerminateNoSplit`):**
       - Nếu khối phẳng tuyệt đối (`var_val == 0.0f`) → dừng chia ngay.
       - Ngược lại, đưa 16 đặc trưng qua 12 cây quyết định nhị phân viết bằng lệnh `if-else` thuần C++ (`predictNoSplitTree_0..11`), lấy trung bình xác suất `NO_SPLIT`. Nếu xác suất $\ge 0.60$ (`NO_SPLIT_PROB_THRESHOLD`), bỏ qua toàn bộ các nhánh chia nhỏ tiếp theo (`continue;`).

---

## 3. HỆ SINH THÁI PYTHON & TỰ ĐỘNG HÓA (MỚI HOÀN TOÀN SO VỚI VTM GỐC)

VTM 23.0 gốc chỉ là mã nguồn C++ biên dịch thành dòng lệnh. Dự án đã xây dựng trọn vẹn quy trình khép kín từ thu thập dữ liệu → huấn luyện mô hình → sinh code C++ → kiểm thử & trực quan hóa:

```mermaid
flowchart LR
    V["VideoSequences/<br/>(34 video .yuv)"] --> E["scripts/extract_dataset.py<br/>(Chạy Anchor, fs=60, dump CSV)"]
    E --> D["data/vvc_cu_dataset_clean.csv<br/>(180,649 dòng từ 21 chuỗi extra_y4m)"]
    D --> T["scripts/train_cu_model.py<br/>(Lọc sạch 80,000 mẫu cân bằng 4 QP, GroupShuffleSplit)"]
    T --> H["source/Lib/EncoderLib/<br/>CuSplitPredictor.h"]
    H --> B["build.bat<br/>(Biên dịch EncoderApp.exe AVX2)"]
    B --> BM["scripts/benchmark_sobel.py<br/>+ bd_rate.py"]
    V --> BM
    BM --> R["document/reports/PAPER_REVIEW_SUMMARY.md<br/>+ data/paper_review/*.csv"]
```

| Script / Tệp | Chức năng chính (giải thích đơn giản) |
| :--- | :--- |
| [scripts/extract_dataset.py](file:///E:/VVCSoftware_VTM/scripts/extract_dataset.py) | Tự động bật `VTM_DUMP_DATASET=1`, gọi `EncoderApp.exe --FastSobelIntra=0 --FastAIQTMT=0` (bản gốc Anchor) chạy trên các video (mặc định `-fs 60`, `-o ""`) để thu thập đáp án chuẩn vào `data/vvc_cu_dataset.csv`. |
| [scripts/train_cu_model.py](file:///E:/VVCSoftware_VTM/scripts/train_cu_model.py) | Quét toàn bộ 180,649 dòng CSV từ 21 chuỗi `extra_y4m`, lọc bỏ các dòng ngoài miền `16/32`, lấy mẫu đều cho cả **4 mức QP `[22, 27, 32, 37]`** (`80,000` mẫu sạch, chia `GroupShuffleSplit` 14 Train / 3 Val / 4 Test), huấn luyện tập hợp **12 cây RandomForest** (Test Accuracy **79.22%** @0.50; tại ngưỡng `0.60` đạt **Val SPLIT Recall 97.42%** và **NO_SPLIT Precision 82.70%**, biến `qp` đứng thứ 5 về độ quan trọng `0.0587`), rồi tự động viết ra file C++ `CuSplitPredictor.h`. |
| [scripts/benchmark_sobel.py](file:///E:/VVCSoftware_VTM/scripts/benchmark_sobel.py) | Tự động chạy song song Anchor (`0/0`) và bản Fast (`--mode hybrid`, `sobel`, hoặc `ai`) trên toàn bộ video trong `VideoSequences/`, đo thời gian CPU (`[user]`), tính toán độ lệch nén và xuất báo cáo Markdown + CSV (kết quả Track A lưu tại `document/paper_review/` và `data/paper_review/`). |
| [scripts/bd_rate.py](file:///E:/VVCSoftware_VTM/scripts/bd_rate.py) | Cài đặt công thức chuẩn quốc tế Bjontegaard Delta (**BD-Rate** và **BD-PSNR**) theo phương pháp nội suy PCHIP khuyến nghị của JVET. |
| [scripts/play_yuv.py](file:///E:/VVCSoftware_VTM/scripts/play_yuv.py) | Trình phát video raw YUV (`.yuv`) có giao diện đồ họa Tkinter, tự nhận diện độ phân giải/FPS của 34 video và hỗ trợ lưu ảnh PNG. |

---

## 4. SO SÁNH HIỆU NĂNG & KIỂM CHỨNG THỰC TẾ (VTM 23.0 GỐC vs BẢN TỐI ƯU)

### 4.1. Kiểm chứng tính đúng đắn & tương thích chuẩn VVC
- **Kiểm chứng trùng khớp tuyệt đối với VTM 23.0 gốc (Anchor Parity):** Khi tắt cả hai cờ (`--FastSobelIntra=0 --FastAIQTMT=0`), ảnh mẫu `data\test_64x64.yuv` (QP 32) cho **`217 bytes` (`1736 bits`, `Y-PSNR = 44.4306 dB`)** khớp 100%, và job Phase 0 (`227784`) trên HPC đã xác nhận **16/16 trường hợp bit-exact** (`cmp -s` + `SHA-256`) qua 4 chuỗi (`BQSquare`, `BQMall`, `FourPeople`, `Cactus`) $\times$ 4 QP (`22, 27, 32, 37`).
- **Kiểm chứng giải mã chuẩn ITU-T:** Chạy `run_test.bat` với cả hai công cụ bật (`FastSobelIntra:1 FastAIQTMT:1`) rồi giải mã bằng `DecoderApp.exe` hoàn thành trong `0.110 giây` với **0 lỗi**.

### 4.2. Kết quả đối chứng đơn luồng Track A trên toàn bộ 34 chuỗi video (`--workers 1`, 4 mức QP `[22, 27, 32, 37]`, `frame_skip = 60`)

| Tiêu chí so sánh | VTM 23.0 Gốc (`0/0`) | Bản Tối ưu Hybrid (`1/1`) | Giải thích ý nghĩa thực tế |
| :--- | :---: | :---: | :--- |
| **Số video hoàn thành** | 34 / 34 | **34 / 34 (100%)** | Ổn định tuyệt đối trên mọi độ phân giải QCIF, CIF, WQVGA |
| **Thời gian mã hóa TB / video** | `9.98s` | **`9.42s`** | **Giảm trung bình 5.96% thời gian** (`1.06x`; cao nhất **+11.51%** ở `BigBuckBunny_352x288`) |
| **BD-Rate (PCHIP)** | `0.00%` | **`+0.70%`** | Để giữ nguyên chất lượng ảnh như bản gốc, file video chỉ lớn hơn **0.70%** (dưới ngưỡng khắt khe `< 1%` của JVET) |
| **BD-PSNR** | `0.000 dB` | **`-0.052 dB`** | Độ sắc nét giảm cực nhỏ (`0.052 dB`), **mắt người không thể phân biệt** |

#### Kết quả trên các nhóm video & 18 chuỗi JVET CTC + UHD 4K (100% unseen)
- **34 chuỗi theo độ phân giải:** Class D `416x240` (14 video) tiết kiệm **+6.92%** / BD-Rate **+0.90%**; Class CIF `352x288` (9 video) tiết kiệm **+5.64%** / BD-Rate **+0.65%**; Class QCIF `176x144` (11 video) tiết kiệm **+5.02%** / BD-Rate **+0.48%**.
- **JVET CTC 18 chuỗi (`--workers 1`, 100% unseen):** Tiết kiệm trung bình **+8.81%** (`1.10x`), BD-Rate **+0.73%**, BD-PSNR **-0.042 dB**.
- **UHD 4K 2 chuỗi Xiph (`--workers 1`, 100% unseen):** Tiết kiệm trung bình **+6.73%** (`1.07x`), BD-Rate **+0.11%**, BD-PSNR **-0.004 dB**.
- **Kiểm chứng đa frame 16 frame lặp 5 lần ghim lõi (B1, 6 chuỗi, kèm recheck `250841`):** Tiết kiệm trung bình **+9.69% ± 0.48%** (`1.11x`), BD-Rate **+0.98%**, BD-PSNR **-0.060 dB**.
- **Profiling overhead (B3):** Tổng thời gian trích xuất đặc trưng Sobel + suy luận Random Forest chỉ chiếm **0.167%–2.108%** thời gian user.
- **4 video mới (`BUS` & `MOBILE`):** Đều giữ BD-Rate tốt (`+0.22%` đến `+0.77%`), và ở chế độ đơn luồng Track A cả 34/34 chuỗi đều tiết kiệm thời gian dương (`+0.88%` đến `+11.51%`).

> **Đánh giá trung thực điểm mạnh & điểm cần nâng cấp tiếp:**
> - **Điểm mạnh:** Bảo toàn chất lượng nén xuất sắc (`+0.70%` BD-Rate trên 34 chuỗi, `+0.73%` trên 18 chuỗi JVET CTC unseen, `+0.11%` trên UHD 4K), huấn luyện hoàn toàn không rò rỉ dữ liệu (`extra_y4m`), code sạch, tách biệt rõ ràng, không chạm `CommonLib`/`DecoderLib`, bật/tắt tức thời qua 3 cờ CLI.
> - **Điểm hạn chế hiện tại:** Hiện mới tối ưu nhánh `NO_SPLIT` ở khối $16\times 16$–$32\times 32$ trong Intra-only (`AI`). Hướng mở rộng tiếp theo là tỉa hướng chia ngang/dọc (`BTH/TTH` vs `BTV/TTV`), hỗ trợ khối $64\times 64$ CTU, tối ưu SIMD AVX2 cho trích xuất đặc trưng và mở rộng sang Inter-frame (RA/LDB).

Chi tiết bảng số liệu đầy đủ xem tại [document/reports/PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md), [document/paper_review/BENCHMARK_34SEQ_W1.md](file:///E:/VVCSoftware_VTM/document/paper_review/BENCHMARK_34SEQ_W1.md) và [data/paper_review/](file:///E:/VVCSoftware_VTM/data/paper_review).
