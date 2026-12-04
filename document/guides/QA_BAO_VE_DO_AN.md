# BỘ CÂU HỎI & TRẢ LỜI BẢO VỆ ĐỒ ÁN TỐT NGHIỆP (Q&A)

> **Đề tài:** Tối ưu hóa tốc độ mã hóa Intra trong chuẩn VVC (VTM 23.0) bằng kết hợp bộ lọc biên **Sobel** và học máy **Random Forest** (`--FastSobelIntra` + `--FastAIQTMT`).  
> **Cấu trúc mỗi câu:** (1) **Trả lời nhanh 30–60s** để nói miệng trước hội đồng → (2) **Giải thích kỹ thuật & dẫn chứng** (công thức, file code, số liệu đo thực tế) → (3) **Câu hỏi xoáy tiếp theo (Follow-up)**.

---

## BẢNG SỐ LIỆU BỎ TÚI (CHEAT-SHEET 1 TRANG)

### 1. Thông số hệ thống & Mô hình
| Hạng mục | Giá trị chốt (đã kiểm chứng) |
| :--- | :--- |
| **Nền tảng mã nguồn** | **VTM 23.0** (`All-Intra`), sửa **7 file C++** + thêm **1 header** (`CuSplitPredictor.h`, `107,323 B`) |
| **Môi trường Build** | Local: Windows 11 x64, VS 18 (2026) MSVC 19.51, `AVX2` · HPC: Ubuntu 24.04, 2x Xeon 8480C, GCC 13.3.0, `AVX2` |
| **Thuật toán 1 (Sobel)** | Sobel $3\times 3$ chuẩn hóa 8-bit (`bdScale * 0.25`), bảng góc `kAngTable[17]`, ngưỡng động `sQp`/`sContent`, bảo toàn **6 MPM**, tắt vòng quét lẻ 2 |
| **Thuật toán 2 (AI QTMT)** | **12 cây Random Forest** (`max_depth=6`, `min_samples_leaf=30`), **16 đặc trưng** (cache 1 lần/CU), chỉ can thiệp Luma `16x16..32x32` trong biên ảnh |
| **Dữ liệu huấn luyện** | **21 chuỗi `extra_y4m`** (100% tách biệt khỏi test) → `180,649` dòng → lấy cân bằng **80,000 mẫu** (20,000/QP × 4 QP `22,27,32,37`), chia `GroupShuffleSplit` **14 Train / 3 Val / 4 Test** |
| **Chất lượng mô hình** | Test Accuracy `@0.50`: **79.22%** · Tại ngưỡng mặc định **`0.60`**: Val SPLIT Recall **97.42%**, NO_SPLIT Precision **82.70%** (`Test ~95% / 83%`) |
| **Tương đương C++/Python** | Kiểm tra 500 mẫu: `max diff = 0.000002`, đồng thuận `@0.60 = 100.00%` |
| **Bit-exact Parity (`0/0`)** | Job `227784` (Phase 0): **16/16 trường hợp bit-exact** (`cmp -s` + `SHA-256`) |

### 2. Số liệu thực nghiệm chuẩn Track A (Đơn luồng `--workers 1`, CPU `[user]` time, BD-Rate PCHIP)
| Bộ thử nghiệm | Số chuỗi | Tiết kiệm thời gian TB | Tăng tốc | **BD-Rate TB** | **BD-PSNR TB** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **JVET CTC (Class A–E, 100% unseen)** | 18 | **+8.81%** | **1.10x** | **+0.73%** | -0.042 dB |
| **UHD 4K (Xiph 3840x2160, 100% unseen)** | 2 | **+6.73%** | **1.07x** | **+0.11%** | -0.004 dB |
| **34 chuỗi benchmark (CIF/QCIF/WQVGA)** | 34 | **+5.96%** | **1.06x** | **+0.70%** | -0.052 dB |
| **B1 Multi-frame (16f, 5 reps, `taskset`)** | 6 | **+9.69% ± 0.48%** | **1.11x** | **+0.98%** | -0.060 dB |
| **Ablation: Chỉ Sobel (6 chuỗi)** | 6 | +4.07% | 1.04x | +0.64% | -0.040 dB |
| **Ablation: Chỉ AI `T=0.60` (6 chuỗi)** | 6 | +4.15% | 1.04x | +0.18% | -0.009 dB |
| **Ablation: Hybrid `T=0.60` (6 chuỗi)** | 6 | **+8.41%** | **1.09x** | **+0.96%** | -0.058 dB |
| **Threshold Sweep: `T=0.50` .. `T=0.70`** | 6 | `+13.16%` .. `+5.69%` | `1.15x` .. `1.07x` | `+1.39%` .. `+0.83%` | `-0.080` .. `-0.051 dB` |
| **B3 Profiling Overhead** | 4 | **0.167% – 2.108%** *(chi phí phụ trợ)* | — | — | — |

---

## NHÓM 1: TỔNG QUAN, BỐI CẢNH VVC/VTM & ĐỘNG LỰC ĐỀ TÀI

### Q1. Tại sao em chọn tối ưu chuẩn VVC (VTM 23.0) thay vì H.264/AVC hay HEVC? Điểm nghẽn lớn nhất của VVC là gì?
- **Trả lời nhanh (30–60s):** Em chọn VVC (H.266) vì đây là chuẩn nén video thế hệ mới nhất của ITU-T/MPEG, giảm được khoảng 50% bitrate so với HEVC ở cùng chất lượng, nhưng cái giá phải trả là độ phức tạp tính toán tăng gấp nhiều lần. Điểm nghẽn lớn nhất ở chế độ Intra nằm ở hai khâu đệ quy brute-force: (1) cấu trúc phân chia khối **QTMT** (Quadtree + Multi-Type Tree) và (2) tìm kiếm **67 chế độ dự đoán góc Intra** (so với 35 của HEVC).
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Trong VTM 23.0 gốc, hàm `EncCu::xCompressCU` ([EncCu.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCu.cpp)) phải thử vét cạn tới 6 nhánh (`NO_SPLIT`, `QT`, `BTH`, `BTV`, `TTH`, `TTV`) cho mỗi CU để tìm RD-Cost nhỏ nhất.
  - Ở mỗi CU lá, hàm `IntraSearch::estIntraPredLumaQT` ([IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp)) phải chạy 2 vòng quét SATD trên không gian **67 mode** (2 non-angular: Planar/DC + 65 angular mode từ `2..66`).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* VVenC của Fraunhofer cũng là bộ mã hóa VVC nhanh, tại sao không làm trên VVenC mà làm trên VTM 23.0?
  - *Đáp:* VTM 23.0 là phần mềm tham chiếu chuẩn (Reference Software) giữ đầy đủ các công cụ chuẩn mực của JVET để đối chứng khoa học công bằng (Anchor Parity). VVenC là encoder tối ưu thương mại đã tích hợp sẵn nhiều heuristic nên khó tách bạch đánh giá từng thuật toán thuần túy.

### Q2. Tại sao em kết hợp cả hai thuật toán (Sobel Fast Intra + AI Fast QTMT) thay vì chỉ làm một cái?
- **Trả lời nhanh (30–60s):** Vì hai thuật toán giải quyết hai tầng độc lập nhưng bổ trợ trực tiếp cho nhau trong quá trình nén: **AI Fast QTMT** tỉa bớt cây phân chia khối ở tầng trên (giảm số CU con phải xét), còn **Sobel Fast Intra** rút gọn số hướng góc phải thử bên trong mỗi CU ở tầng dưới. Khi ghép lại, hiệu quả tiết kiệm thời gian cộng dồn gần như tuyến tính mà vẫn giữ BD-Rate dưới 1%.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Kết quả Ablation trên 6 chuỗi đại diện ([PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L24-L34)):
    - Chỉ Sobel: **+4.07%** thời gian, BD-Rate **+0.64%**.
    - Chỉ AI (`T=0.60`): **+4.15%** thời gian, BD-Rate **+0.18%**.
    - Kết hợp Hybrid (`T=0.60`): **+8.41%** thời gian (`4.07% + 4.15% = 8.22%` — cộng dồn đầy đủ), BD-Rate **+0.96%** (dưới ngưỡng 1%).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tại sao BD-Rate của Hybrid (`+0.96%`) lại lớn hơn tổng `0.64% + 0.18% = 0.82%` một chút?
  - *Đáp:* Vì khi AI dừng sớm một khối `32x32` ở trạng thái `NO_SPLIT`, bên trong khối lớn đó Sobel lại tiếp tục cắt bớt góc thử của chính khối `32x32` đó (nếu bị sai nhẹ ở cả hai tầng sẽ cộng hưởng mất mát nhẹ ~0.14%), nhưng vẫn nằm trong ngưỡng an toàn `< 1%`.

### Q3. Sự khác biệt cốt lõi giữa hệ thống của em và VTM 23.0 gốc là gì? Có làm hỏng chuẩn giải mã ITU-T H.266 không?
- **Trả lời nhanh (30–60s):** Hệ thống của em **100% tương thích chuẩn ITU-T H.266 / VVC**. Em chỉ can thiệp vào chiến lược tìm kiếm (Encoder Search) để bỏ qua các nhánh/góc ít khả năng tối ưu, hoàn toàn không thay đổi cú pháp bitstream, không sửa bộ giải mã (`DecoderLib`), không sửa thư viện lõi (`CommonLib`). Mọi file `.vvc` sinh ra đều được `DecoderApp.exe` giải mã bình thường với 0 lỗi.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Chỉ sửa **7 file** ở `EncoderApp` / `EncoderLib` và thêm `CuSplitPredictor.h` ([BAO_CAO_SO_SANH_VTM.md](file:///E:/VVCSoftware_VTM/document/reports/BAO_CAO_SO_SANH_VTM.md#L25-L33)).
  - Khi chạy `run_test.bat` ở chế độ Hybrid (`1/1`), `DecoderApp.exe` giải mã `data/test.vvc` trong `0.110s` với 0 lỗi; khi tắt cờ (`0/0`), kết quả trùng khớp **16/16 bit-exact** với VTM gốc.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Trong chuẩn nén video, tại sao sửa Encoder lại không ảnh hưởng đến Decoder?
  - *Đáp:* Vì chuẩn VVC chỉ chuẩn hóa **cú pháp bitstream và quá trình giải mã (Decoder)** để đảm bảo mọi decoder đều đọc được. Cách Encoder tìm mode/partition tối ưu là phần mở (non-normative), cho phép nghiên cứu tối ưu tốc độ tự do miễn bitstream hợp lệ.

### Q4. Tại sao đề tài chỉ tập trung vào cấu hình All-Intra (AI) mà chưa làm Inter-frame (RA/LDB)?
- **Trả lời nhanh (30–60s):** Vì trong mã hóa video, **Intra-frame là nền tảng bắt buộc** (frame I xuất hiện định kỳ làm điểm tham chiếu cho các frame P/B, và các khối Intra cũng xuất hiện trong frame Inter). Ngoài ra, thuật toán Sobel (phân tích biên không gian) và đặc trưng kết cấu không gian của AI QTMT bản chất là bài toán không gian 2D (spatial), phù hợp nhất để nghiên cứu triệt để trên All-Intra trước khi mở rộng sang miền thời gian (temporal).
- **Giải thích kỹ thuật & Dẫn chứng:**
  - All-Intra (`cfg/encoder_intra_vtm.cfg`) loại bỏ nhiễu từ Motion Estimation (ME) và tham chiếu liên khung, giúp đo chính xác tác động thuần túy của việc tỉa QTMT + góc Intra lên BD-Rate và thời gian.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Nếu đưa vào cấu hình Random Access (RA) thì tỷ lệ % tiết kiệm thời gian sẽ đổi ra sao?
  - *Đáp:* Tỷ lệ % tiết kiệm trên tổng thời gian RA sẽ giảm đi vì phần lớn thời gian của RA nằm ở Motion Estimation (Inter search), nhưng các frame I và các khối Intra bên trong frame P/B vẫn hưởng lợi trực tiếp.

### Q5. Đóng góp kỹ thuật thực tế của đồ án này là gì?
- **Trả lời nhanh (30–60s):** Đồ án đóng góp 3 điểm thực tế: (1) **Kiến trúc Hybrid 2 tầng** (Sobel ngưỡng động + Random Forest C++ header-only) chạy trực tiếp trong VTM 23.0 không phụ thuộc thư viện AI ngoài; (2) **Bộ cờ CLI điều khiển runtime** (`--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`) cho phép chuyển tức thời giữa Anchor / Sobel / AI / Hybrid không cần biên dịch lại; (3) **Quy trình thực nghiệm khép kín & sạch rò rỉ dữ liệu** (đã kiểm chứng Bit-exact Parity, C++/Python equivalence, 18 chuỗi JVET CTC unseen, UHD 4K, 34 chuỗi, B1 đa frame và B3 profiling).
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Bộ công cụ tự động hóa nằm tại [scripts/](file:///E:/VVCSoftware_VTM/scripts) (`extract_dataset.py`, `train_cu_model.py`, `benchmark_sobel.py`, `bd_rate.py`, `hpc/`).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* So với việc gán cứng `#define` trong C++, thiết kế 3 cờ CLI runtime có lợi ích gì khi làm nghiên cứu?
  - *Đáp:* Chỉ cần biên dịch **1 file `EncoderApp.exe` duy nhất**, đảm bảo Anchor và Fast chạy cùng một binary, cùng cờ compiler, loại bỏ hoàn toàn sai số do build khác nhau khi benchmark đối chứng.

---

## NHÓM 2: THUẬT TOÁN SOBEL FAST INTRA (`--FastSobelIntra`)

### Q6. Tại sao dùng bộ lọc cạnh Sobel $3\times 3$ mà không dùng Canny, Laplacian hay mạng nơ-ron (CNN) để dự đoán hướng Intra?
- **Trả lời nhanh (30–60s):** Vì bộ lọc Sobel $3\times 3$ có chi phí tính toán cực thấp (chỉ dùng phép cộng/trừ và dịch bit nguyên, không dùng phép nhân phức tạp hay lượng giác), đồng thời cho trực tiếp vector gradient có hướng $(G_x, G_y)$ giúp suy ra đúng góc cạnh. Trong khi đó, Laplacian vô hướng (không biết góc), Canny quá nặng (làm mượt Gaussian + non-max suppression + hysteresis), còn CNN tạo overhead lớn làm mất lợi thế tăng tốc trên CPU.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Trong B3 profiling ([PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L48-L49)), tổng overhead của cả Sobel + RF chỉ chiếm **0.167%–2.108%** thời gian user.
  - Công thức Sobel trong `deriveSobelIntraModes` ([IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp#L166-L167)):
    - $G_x = (p_{y-1,x+1}-p_{y-1,x-1}) + 2(p_{y,x+1}-p_{y,x-1}) + (p_{y+1,x+1}-p_{y+1,x-1})$
    - $G_y = (p_{y+1,x-1}-p_{y-1,x-1}) + 2(p_{y+1,x}-p_{y-1,x}) + (p_{y+1,x+1}-p_{y-1,x+1})$
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tại sao không dùng Scharr hay Prewitt?
  - *Đáp:* Trọng số `[1, 2, 1]` của Sobel giúp hệ số nhân `2` tối ưu thành dịch bit và tổng trọng số bằng `4` (chia 4 rất gọn), cân bằng giữa khả năng khử nhiễu nhẹ và tốc độ thực thi.

### Q7. Tại sao trong `deriveSobelIntraModes` lại phải nhân `bdScale * 0.25` (chuẩn hóa 10-bit về 8-bit)?
- **Trả lời nhanh (30–60s):** Vì VTM xử lý nội bộ ở độ sâu màu **10-bit** (dải giá trị `0..1023`, lớn gấp 4 lần 8-bit `0..255`), và tổng trọng số của mặt nạ Sobel `[1, 2, 1]` cũng bằng **4**. Nếu không nhân `bdScale * 0.25`, độ lớn gradient `mag8` sẽ bị phóng đại gấp 16 lần so với thang 8-bit chuẩn, làm hỏng toàn bộ các ngưỡng `thPixel` và `thFlat`.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Code tại [IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp#L132-L133):
    ```cpp
    const double bdScale    = (bitDepth > 8) ? (1.0 / double(1 << (bitDepth - 8))) : 1.0;
    const double sobelScale = bdScale * 0.25;
    ```
  - Nhờ chuẩn hóa này, một bộ ngưỡng duy nhất hoạt động nhất quán cho cả video đầu vào 8-bit (như Y4M/CIF/QCIF) và 10-bit (như JVET CTC Class A/B).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Nếu không chuẩn hóa `bdScale`, chuyện gì xảy ra với video 10-bit?
  - *Đáp:* `avgGrad` luôn lớn hơn `thFlat`, hệ thống sẽ không bao giờ nhận ra vùng phẳng để đi đường tắt 5 mode cơ bản, làm giảm hiệu quả tăng tốc trên video 10-bit.

### Q8. Tại sao dùng ngưỡng động (`sQp`, `sContent`, `thPixel`, `thFlat`) thay vì một ngưỡng cố định?
- **Trả lời nhanh (30–60s):** Vì một khối ảnh có thể được coi là "phẳng" hay "có cạnh rõ" phụ thuộc mạnh vào hai yếu tố: **mức nén QP** và **độ phức tạp của cả khung hình**. Khi QP cao (nén mạnh), chi tiết nhỏ đằng nào cũng bị lượng tử hóa mất nên cần tăng ngưỡng phẳng; ngược lại với video hoạt hình/màn hình nền trơn, ngưỡng cần hạ xuống để không bỏ sót cạnh mảnh.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Công thức tại [IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp#L136-L147):
    - `sQp = clamp(1.0 + (qp - 22.0) / 32.0, 0.7, 1.8)` → QP tăng từ 22 lên 37 thì `sQp` tăng từ `1.0` lên `1.47`.
    - `sContent = clamp(frameAvgGrad / 10.0, 0.5, 2.5)` → đo một lần mỗi khung hình (POC) làm thước đo độ phức tạp nội dung.
    - `thPixel = max(2.0, 3.0 * sContent)` (lọc nhiễu pixel yếu trước khi cộng histogram).
    - `thFlat = 3.5 * sQp * sContent` (nếu `avgGrad < thFlat` → chỉ thử `{Planar, DC, 18, 50, 34}`).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* `frameAvgGrad` được tính lúc nào và có tốn thời gian không?
  - *Đáp:* Chỉ tính **1 lần duy nhất cho mỗi POC** bằng cách lấy mẫu (stride) trên ảnh gốc của frame và lưu vào biến thành viên `m_sobelFrameAvgGrad` của `IntraSearch`, nên chi phí gần như bằng 0.

### Q9. Tại sao lại ánh xạ hướng cạnh qua bảng `kAngTable[17]` thay vì dùng `atan2()`, và tại sao dùng `rSharpness >= 0.28` để chọn 3 hay 5 mode?
- **Trả lời nhanh (30–60s):** Thứ nhất, chuẩn VVC chia 65 góc dự đoán **không đều (phi tuyến)** — mật độ góc dày ở gần ngang/dọc và thưa dần ở góc chéo 45°, nên dùng `atan2()` chia tuyến tính sẽ bị lệch góc; tra trực tiếp tỷ lệ `|gy/gx|` trên bảng `kAngTable[17]` vừa chính xác theo chuẩn VVC vừa tránh hàm lượng giác chậm. Thứ hai, `rSharpness = maxWeight / totalGradient` đo độ tập trung của hướng cạnh: nếu cạnh sắc nét (`>= 0.28`), chỉ cần thử **3 góc** `{M, M±1}`; nếu vân phức tạp (`< 0.28`), mở rộng ra **5 góc** `{M, M±1, M±2}` để giữ chất lượng nén.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Bảng `kAngTable[17] = { 0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 23, 26, 29, 32 }` ([IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp#L75)), khớp với bảng góc VVC (mức dịch `0..32` tương ứng `0°..45°`).
  - Có kiểm tra biên `if (m >= 2 && m <= 66)` ở [IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp#L215) để không bao giờ truy cập ngoài dải angular mode.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Lưu ý gì về dấu của $(G_x, G_y)$ khi ánh xạ sang hướng dự đoán VVC?
  - *Đáp:* Hướng dự đoán Intra song song với đường biên (tức **vuông góc** với vector gradient $(G_x, G_y)$). Vì vậy hàm `mapEdgeVectorToVvcIntraMode` ánh xạ tỷ lệ cạnh theo hướng trực giao với gradient để ra đúng mode `2..66` (18 = Ngang, 50 = Dọc, 34 = Chéo).

### Q10. Tại sao bắt buộc phải bảo toàn MPM (Most Probable Modes) từ `PU::getIntraMPMs` và tắt vòng quét góc lẻ thứ 2?
- **Trả lời nhanh (30–60s):** MPM là 6 chế độ có xác suất xuất hiện cao nhất suy ra từ các khối lân cận (trên, trái) và tốn rất ít bit để mã hóa chỉ số mode trong entropy coding (CABAC). Nếu chỉ dùng Sobel mà vứt MPM, khi cạnh yếu hoặc nhiễu làm Sobel đoán lệch, encoder sẽ mất cơ hội chọn đúng mode rẻ bit nhất, gây tăng vọt BD-Rate. Còn việc tắt vòng quét góc lẻ thứ 2 là để đảm bảo các mode không nằm trong danh sách Sobel + MPM thực sự bị cắt bỏ, tạo ra mức tăng tốc thực tế.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Khi tắt MPM trên 1 CTU đơn lẻ không có hàng xóm (`test_64x64.yuv`), PSNR giảm ~3 dB; ngược lại trên ảnh thật có đầy đủ lân cận, bảo toàn 6 MPM giúp giữ BD-Rate của Sobel-only chỉ ở mức **+0.64%** ([PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L30)).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tổng số mode tối đa đưa vào RDO sau lọc Sobel + MPM là bao nhiêu so với 67 mode gốc?
  - *Đáp:* Chỉ khoảng **8–13 mode** (2 Planar/DC + 3–5 góc Sobel + tối đa 6 MPM sau khi lọc trùng), giảm mạnh so với ~35+ mode ở vòng 1 + vòng 2 của VTM gốc.

---

## NHÓM 3: THUẬT TOÁN AI FAST QTMT, DATASET & HUẤN LUYỆN (`--FastAIQTMT`)

### Q11. Tại sao chọn Random Forest (12 cây, `max_depth=6`, `min_samples_leaf=30`) thay vì CNN, MLP hay LightGBM/XGBoost?
- **Trả lời nhanh (30–60s):** Vì bộ suy luận AI nằm ngay trong vòng lặp nóng `EncCu::xCompressCU`, được gọi hàng chục nghìn lần cho mỗi khung hình trên CPU. Random Forest độ sâu nông (`max_depth=6`, 12 cây) dịch sang mã C++ thuần chỉ gồm các lệnh so sánh `if-else` siêu nhẹ, mất nano-giây cho mỗi CU và **không cần thư viện ngoài**, trong khi CNN/MLP cần nhân ma trận nặng còn LightGBM/XGBoost phụ thuộc runtime thư viện C++ bên thứ ba.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Cấu hình trong [train_cu_model.py](file:///E:/VVCSoftware_VTM/scripts/train_cu_model.py#L256-L262): `n_estimators=12`, `max_depth=6`, `min_samples_leaf=30` (chống overfitting vào nhiễu).
  - Sinh ra [CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h) dung lượng `107,323 B`; B3 profiling chứng minh AI RF chỉ tốn **0.077–25.969 ms** cho cả chuỗi test (chiếm phần nhỏ trong tổng `0.167%–2.108%` overhead).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tại sao không tăng lên 100 cây hay `max_depth=12` để tăng độ chính xác từ 79.22% lên cao hơn?
  - *Đáp:* Khi tăng số cây và độ sâu, file `CuSplitPredictor.h` phình to lên hàng MB, gây tràn L1/L2 instruction cache (I-cache miss) của CPU trong vòng lặp nóng, làm chậm thời gian suy luận và giảm lợi ích tăng tốc.

### Q12. Giải thích 16 đặc trưng đầu vào (`extractFeatures`) — tại sao `std_val`, `var_val`, `total_grad` và `qp` lại quan trọng nhất?
- **Trả lời nhanh (30–60s):** Em thiết kế 16 đặc trưng nhẹ trích xuất trực tiếp từ pixel Luma của CU và QP gồm 4 nhóm: (1) kích thước/tỷ lệ khối (`width, height, log2_w, log2_h, aspect_ratio`), (2) mức nén `qp`, (3) thống kê độ sáng/độ đồng nhất (`mean_val, var_val, std_val`), và (4) cấu trúc biên & độ chênh 4 góc phần tư (`mean_gx, mean_gy, grad_ratio, total_grad, diff_horz, diff_vert, quad_var`). Ba đặc trưng đứng đầu (`std_val` `0.2844`, `var_val` `0.2649`, `total_grad` `0.1721`) chiếm >72% trọng số vì bản chất quyết định `NO_SPLIT` phụ thuộc vào việc khối có đồng nhất/phẳng hay có chi tiết biên bên trong.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Top Feature Importances từ [generate_paper_assets.py](file:///E:/VVCSoftware_VTM/document/paper/generate_paper_assets.py#L37-L46) & [HUONG_DAN_DU_AN.md](file:///E:/VVCSoftware_VTM/document/guides/HUONG_DAN_DU_AN.md#L170):
    1. `std_val`: `0.2844`
    2. `var_val`: `0.2649`
    3. `total_grad`: `0.1721`
    4. `quad_var`: `0.0680`
    5. `qp`: `0.0587`
    6. `mean_gx`: `0.0572`
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* `var_val` và `std_val` là hàm đơn điệu của nhau (`std = sqrt(var)`), tại sao đưa cả hai vào?
  - *Đáp:* Về mặt lý thuyết cây quyết định đơn biến, `var` và `std` cắt ngưỡng tương đương, nhưng việc giữ cả hai giúp nhất quán thang đo với `mean_val`/`quad_var` và không gây tốn thêm chi phí tính toán vì chỉ tính `sqrt` 1 lần/CU.

### Q13. Tại sao lại tách riêng bộ 21 chuỗi `extra_y4m` để huấn luyện và chia bằng `GroupShuffleSplit` theo `seq_name`? Nếu chia ngẫu nhiên theo CU (`train_test_split`) thì sao?
- **Trả lời nhanh (30–60s):** Nếu dùng `train_test_split` ngẫu nhiên theo từng khối CU, các khối nằm cạnh nhau trong **cùng một khung hình** sẽ vừa nằm ở tập Train vừa nằm ở tập Test, gây **rò rỉ dữ liệu (data leakage)** làm độ chính xác ảo tăng cao nhưng ra video lạ bị tụt chất lượng. Vì vậy em tách hẳn **21 chuỗi `extra_y4m` độc lập 100%** với 18 chuỗi JVET CTC, 2 chuỗi 4K và 34 chuỗi benchmark, đồng thời dùng `GroupShuffleSplit` theo `seq_name` (14 chuỗi Train / 3 Val / 4 Test) để mọi frame của cùng một video luôn nằm trọn trong một tập.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Trong [train_cu_model.py](file:///E:/VVCSoftware_VTM/scripts/train_cu_model.py#L228-L234): `GroupShuffleSplit` chia `groups=seq_names` thành 14 Train (`54,824` mẫu), 3 Val (`10,160` mẫu), 4 Test (`15,016` mẫu).
  - Tập kiểm thử JVET CTC 18 chuỗi và UHD 4K là **100% unseen** (chưa từng xuất hiện trong quá trình huấn luyện hay chọn ngưỡng).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Số liệu đánh giá trên tập 4 chuỗi Test held-out là bao nhiêu?
  - *Đáp:* Accuracy `@0.50` đạt **79.22%**; tại ngưỡng chọn trên Validation `T=0.60`, SPLIT Recall trên Val là **97.42%** (trên Test ~**95%**) và NO_SPLIT Precision trên Val là **82.70%** (trên Test ~**83%**).

### Q14. Tại sao phải lấy mẫu cân bằng đúng 20,000 mẫu cho mỗi mức QP (`22, 27, 32, 37`, tổng 80,000 mẫu)?
- **Trả lời nhanh (30–60s):** Vì ở QP thấp (`22`), encoder chia khối rất nhỏ nên sinh ra cực nhiều mẫu CU, còn ở QP cao (`37`) khối thường giữ nguyên (`NO_SPLIT`) nên số mẫu ít hơn hẳn. Nếu lấy thẳng toàn bộ CSV thô không cân bằng QP, mô hình sẽ bị thiên lệch nặng về QP 22 và bỏ qua vai trò của biến `qp`, dẫn đến dự đoán sai ở QP 32/37.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Bộ dữ liệu sạch lọc từ `180,649` dòng quét `extra_y4m` về đúng **20,000 mẫu/QP × 4 QP = 80,000 mẫu**, 0 mẫu lỗi biên ([HUONG_DAN_DU_AN.md](file:///E:/VVCSoftware_VTM/document/guides/HUONG_DAN_DU_AN.md#L166-L167)).
  - Nhờ cân bằng 4 QP, biến `qp` giữ vai trò rõ rệt đứng thứ 5 trong Top Feature Importances (`0.0587`).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Với những mức QP lẻ không nằm trong `{22, 27, 32, 37}` (ví dụ QP 25 hoặc QP 30) thì mô hình có chạy được không?
  - *Đáp:* Có, vì `qp` được đưa vào như một đặc trưng số liên tục (`float`), cây quyết định sẽ tự nội suy vào khoảng QP gần nhất (`<= 24.5`, `<= 29.5`, v.v.).

### Q15. Tại sao chọn ngưỡng mặc định `NO_SPLIT_PROB_THRESHOLD = 0.60` thay vì `0.50` hay `0.70`?
- **Trả lời nhanh (30–60s):** Vì trong nén video, **sai lầm dừng sớm (`NO_SPLIT` nhầm cho một khối đáng lẽ phải `SPLIT`) gây hỏng chất lượng (tăng BD-Rate) nặng hơn nhiều** so với việc không dừng sớm (chỉ mất chút thời gian). Ngưỡng `0.50` hơi mạo hiểm (BD-Rate lên tới `+1.39%`), ngưỡng `0.70` quá an toàn (tiết kiệm giảm còn `+5.69%`), còn **`0.60` là điểm cân bằng tối ưu** (được chọn trên tập Validation để đạt `SPLIT Recall >= 95%`), giữ BD-Rate dưới `1%` (`+0.96%` trên 6 chuỗi, `+0.73%` trên JVET CTC).
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Bảng Threshold Sweep trên 6 chuỗi ([PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L36-L46)):
    - `T=0.70`: `+5.69%` / BD-Rate `+0.83%`
    - `T=0.65`: `+6.38%` / BD-Rate `+0.75%`
    - **`T=0.60`**: **`+8.41%` / BD-Rate `+0.96%`**
    - `T=0.55`: `+9.65%` / BD-Rate `+1.11%`
    - `T=0.50`: `+13.16%` / BD-Rate `+1.39%`
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Người dùng có thể thay đổi ngưỡng này nếu ứng dụng của họ ưu tiên tốc độ hơn chất lượng không?
  - *Đáp:* Có, qua tham số `--FastAIQTMTThresh=0.50` (hoặc `0.55`, `0.65`, `0.70`) ngay lúc chạy dòng lệnh mà không cần biên dịch lại.

### Q16. Trong `train_cu_model.py` có huấn luyện cả cây 6-class (`max_depth=7`) và `HistGradientBoosting` tham chiếu, tại sao khi chạy C++ chỉ dùng mô hình nhị phân `NO_SPLIT` vs `SPLIT`?
- **Trả lời nhanh (30–60s):** Vì `HistGradientBoosting` quá nặng để nhúng thủ công sang C++ (chỉ dùng làm mốc tham chiếu trần accuracy khi train), còn bài toán 6-class (`NO_SPLIT, QT, BTH, BTV, TTH, TTV`) có độ chính xác phân tách giữa 5 kiểu chia con thấp hơn nhiều so với bài toán nhị phân `NO_SPLIT` vs `SPLIT`. Nếu dự đoán nhầm kiểu chia trong 5 nhánh đó sẽ làm tăng BD-Rate mạnh, nên bản runtime C++ chỉ dùng mô hình nhị phân để dừng sớm an toàn tại `NO_SPLIT`.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Trong [train_cu_model.py](file:///E:/VVCSoftware_VTM/scripts/train_cu_model.py#L254-L294), Phase 1 xuất 12-tree Binary RF cho `shouldEarlyTerminateNoSplit()`, Phase 2 xuất 6-class tree giữ tương thích API `predictSplitMode()`, Phase 3 lưu `.joblib` tham chiếu.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Vậy hướng mở rộng lên tỉa từng hướng chia (`BTH/TTH` vs `BTV/TTV`) sẽ làm thế nào?
  - *Đáp:* Thay vì phân lớp 6 nhãn một lần, nên tách thành các bộ phân loại nhị phân phân cấp (hierarchical binary classifiers), ví dụ: ngang (`BTH/TTH`) vs dọc (`BTV/TTV`) dựa trên tỷ lệ `mean_gx / mean_gy`.

---

## NHÓM 4: KIẾN TRÚC TÍCH HỢP C++ VÀO VTM 23.0

### Q17. Cụ thể em đã sửa những file C++ nào trong VTM 23.0? Tại sao chỉ sửa 7 file + thêm 1 header mà không chạm `CommonLib`/`DecoderLib`?
- **Trả lời nhanh (30–60s):** Em chỉ sửa đúng **7 file** thuộc tầng ứng dụng và tầng mã hóa Encoder (`EncApp.cpp`, `EncAppCfg.h`, `EncAppCfg.cpp`, `EncCfg.h`, `EncCu.cpp`, `IntraSearch.h`, `IntraSearch.cpp`) và thêm **1 file header** `CuSplitPredictor.h`. Em tuyệt đối không sửa `CommonLib`, `DecoderLib` hay `Utilities` để cô lập hoàn toàn phần tối ưu vào chiến lược tìm kiếm của Encoder, đảm bảo **0 rủi ro** phá vỡ cú pháp bitstream hay trình giải mã chuẩn VVC.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Nhóm cấu hình CLI (4 file): `EncAppCfg.h/cpp` → `EncApp.cpp` → `EncCfg.h`.
  - Nhóm tìm kiếm & dự đoán (3 file sửa + 1 file mới): `IntraSearch.h/cpp` (Sobel), `EncCu.cpp` + `CuSplitPredictor.h` (AI QTMT & dump dataset).
  - Xem bảng tổng hợp thay đổi chi tiết tại [BAO_CAO_SO_SANH_VTM.md](file:///E:/VVCSoftware_VTM/document/reports/BAO_CAO_SO_SANH_VTM.md#L25-L33).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Nếu sau này JVET nâng cấp từ VTM 23.0 lên VTM 23.x, việc port code của em sang phiên bản mới có khó không?
  - *Đáp:* Rất dễ, vì toàn bộ logic cốt lõi nằm gọn trong 2 hàm tĩnh ở `IntraSearch.cpp`, khối `isModeSplit` ở `EncCu.cpp`, và 1 file header `CuSplitPredictor.h` độc lập.

### Q18. Tại sao biên dịch mô hình AI thành file header C++ thuần `CuSplitPredictor.h` (if-else) thay vì gọi Python/ONNX Runtime/libtorch từ C++?
- **Trả lời nhanh (30–60s):** Vì gọi Python qua IPC/pybind11 hay nạp ONNX Runtime/libtorch sẽ tạo ra chi phí gọi hàm (invocation overhead) hàng mili-giây hoặc micro-giây cho mỗi lần suy luận, lớn hơn cả thời gian tiết kiệm được của một khối CU `16x16`. Chuyển thẳng 12 cây Random Forest sang mã `if-else` C++ thuần giúp **tốc độ suy luận đạt mức nano-giây**, biên dịch nội tuyến (inline) với cờ `-O2`/`AVX2`, và **không cần bất kỳ thư viện ngoài nào** khi chạy trên Windows hay HPC Linux.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - `train_cu_model.py` tự động sinh toàn bộ [CuSplitPredictor.h](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/CuSplitPredictor.h) (`107,323 B`) mỗi khi train lại mô hình.
  - B3 profiling xác nhận tổng thời gian suy luận AI RF trên cả chuỗi test chỉ là **0.077–25.969 ms**.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Nhược điểm của cách hardcode `if-else` vào header C++ là gì?
  - *Đáp:* Mỗi lần thay đổi bộ trọng số/cây mới sau khi train lại, bắt buộc phải biên dịch lại `EncoderApp` (mất ~1 phút với `build.bat`). Tuy nhiên với ngưỡng quyết định `T`, em đã tách ra thành tham số CLI `--FastAIQTMTThresh` nên không cần build lại.

### Q19. Giải thích cơ chế cache 1 lần/CU (`aiSplitEvaluated`, `aiEarlyTerminateNoSplit`) và các điều kiện an toàn trong `EncCu.cpp`.
- **Trả lời nhanh (30–60s):** Trong `EncCu::xCompressCU`, vòng lặp thử chế độ sẽ lần lượt đi qua 5 nhánh chia (`QT`, `BTH`, `BTV`, `TTH`, `TTV`). Để tránh tính lại 16 đặc trưng và chạy 12 cây Random Forest tới 5 lần cho cùng một CU, em dùng cặp biến cờ `aiSplitEvaluated` và `aiEarlyTerminateNoSplit`: chỉ tính đúng **1 lần duy nhất** khi gặp nhánh `isModeSplit` đầu tiên, rồi tái sử dụng kết quả `continue;` để bỏ qua toàn bộ các nhánh chia còn lại.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Code tại [EncCu.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCu.cpp#L937-L962):
    - Điều kiện kiểm tra: `m_pcEncCfg->getUseFastAIQTMT()`, `isLuma(partitioner.chType)`, `bestCS->cost != MAX_DOUBLE`, `!bestCS->cus.empty()` (đảm bảo đã có nghiệm `NO_SPLIT` hợp lệ trước khi dám dừng sớm).
    - Nếu `aiEarlyTerminateNoSplit == true`, thực hiện `continue;` bỏ qua nhánh chia một cách an toàn mà không làm lệch trạng thái `partitioner`.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Điều kiện `bestCS->cost != MAX_DOUBLE && !bestCS->cus.empty()` có ý nghĩa gì?
  - *Đáp:* Đây là chốt an toàn: nếu vì lý do nào đó nhánh `NO_SPLIT` không hợp lệ (chưa có `bestCS` khả thi, ví dụ khối bắt buộc phải chia), tuyệt đối không được phép dừng sớm, tránh crash encoder hoặc hỏng bitstream.

### Q20. Tại sao tuyệt đối không can thiệp tại biên ảnh và không can thiệp khối `64x64`?
- **Trả lời nhanh (30–60s):** Có 2 lý do chuẩn mực của VVC: (1) **Tại biên ảnh**, các khối CU vượt ra ngoài kích thước khung hình (`blk.x + blk.width > lwidth()` hoặc `blk.y + blk.height > lheight()`) **bắt buộc phải chia nhỏ** theo quy tắc phân vùng chuẩn của VVC (forced boundary split) chứ không được phép `NO_SPLIT`; (2) **Với khối `64x64`**, trong cấu hình Intra sử dụng `DualITree` (tách cây Luma và Chroma), việc ép `NO_SPLIT` sớm ở cấp `64x64` rất dễ gây xung đột cấu trúc cây hoặc mất mát chất lượng lớn vì khối `64x64` hiếm khi đồng nhất hoàn toàn ở QP thấp/trung bình.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Guard tại [EncCu.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/EncCu.cpp#L948-L950):
    ```cpp
    if (blk.width <= 32 && blk.height <= 32 && blk.width >= 16 && blk.height >= 16 &&
        blk.x + blk.width <= bestCS->picture->lwidth() &&
        blk.y + blk.height <= bestCS->picture->lheight())
    ```
  - Điều này giới hạn vùng can thiệp sạch vào đúng 4 kích thước sub-CTU: `16x16`, `16x32`, `32x16`, `32x32`.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Còn các khối nhỏ hơn như `8x8` hoặc `4x8` thì sao?
  - *Đáp:* Không can thiệp vào khối `< 16` vì chi phí trích xuất đặc trưng + chạy 12 cây RF cho khối quá nhỏ có thể tiệm cận chi phí thử chia con, đồng thời khối nhỏ nằm ở tầng sâu dễ nhạy cảm với BD-Rate.

### Q21. Cơ chế đảm bảo thread-safety (`m_sobelCachedPoc`, `m_sobelFrameAvgGrad`) và bộ cờ CLI runtime hoạt động thế nào?
- **Trả lời nhanh (30–60s):** Trong phiên bản đầu, việc dùng biến `static` toàn cục để cache độ phức tạp khung hình có thể gây **race condition** khi chạy đa luồng (WPP/FPP). Em đã chuyển `m_sobelCachedPoc` và `m_sobelFrameAvgGrad` thành **biến thành viên (member variables)** của từng đối tượng `IntraSearch`, nên mỗi luồng encoder có bản sao độc lập hoàn toàn. Còn bộ 3 cờ CLI (`--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`) được đăng ký trong `EncAppCfg` và truyền xuống `EncCfg` trước khi khởi tạo encoder.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Khai báo trong `IntraSearch.h`, reset/cập nhật khi `poc != m_sobelCachedPoc`.
  - Bộ 4 chế độ chạy không cần build lại: Anchor (`0/0`), Sobel-only (`1/0`), AI-only (`0/1`), Hybrid (`1/1`, mặc định `Thresh=0.60`).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Nếu người dùng truyền `--FastAIQTMTThresh=0.55` nhưng lại đặt `--FastAIQTMT=0` thì sao?
  - *Đáp:* Cờ `m_useFastAIQTMT == false` sẽ bỏ qua toàn bộ khối `shouldEarlyTerminateNoSplit` trong `EncCu.cpp`, nên ngưỡng `0.55` không có tác dụng và vẫn giữ nguyên bit-exact Anchor nếu `FastSobelIntra=0`.

---

## NHÓM 5: PHƯƠNG PHÁP THỰC NGHIỆM, BD-RATE & CHẠY TRÊN HPC

### Q22. BD-Rate và BD-PSNR là gì? Tại sao em dùng nội suy PCHIP thay vì đa thức bậc 3 (Poly3)?
- **Trả lời nhanh (30–60s):** **BD-Rate** (Bjontegaard Delta Rate) là chuẩn quốc tế của ITU-T/JVET để so sánh hiệu quả nén giữa hai bộ mã hóa trên 4 điểm QP (`22, 27, 32, 37`): nó đo **% thay đổi dung lượng (bitrate)** của bản tối ưu để đạt **cùng chất lượng ảnh PSNR** với bản gốc (BD-Rate `+0.73%` nghĩa là file tăng 0.73% dung lượng ở cùng chất lượng; âm là tốt hơn, dương nhỏ `< 1%` là đạt chuẩn). Em dùng nội suy **PCHIP** (Piecewise Cubic Hermite Interpolating Polynomial) vì đây là phương pháp **khuyến nghị mới của JVET**, tránh được hiện tượng dao động méo đường cong (Runge/overshoot) khi 4 điểm RD có độ dốc gắt như đa thức bậc 3 Poly3 cổ điển.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Cài đặt chuẩn tại [bd_rate.py](file:///E:/VVCSoftware_VTM/scripts/bd_rate.py) dùng `scipy.interpolate.PchipInterpolator`.
  - Toàn bộ 3 bộ benchmark lớn của dự án đều giữ BD-Rate dưới ngưỡng 1%: JVET CTC **+0.73%**, UHD 4K **+0.11%**, 34 chuỗi **+0.70%**.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tại sao trên một vài video đơn lẻ (như `BigBuckBunny_176x144_24` `-0.24%` hay `Parkrun_176x144_50` `-0.03%`) BD-Rate lại âm (tốt hơn cả VTM gốc)?
  - *Đáp:* Vì quyết định RDO ở VTM là tối ưu cục bộ (greedy theo từng khối) dựa trên ước lượng SATD/QP, không phải tối ưu toàn cục. Đôi khi việc bỏ qua một nhánh chia hoặc góc nhiễu lại giúp các khối kế tiếp tham chiếu sạch hơn, vô tình cho RD-Cost tổng thể tốt hơn nhẹ.

### Q23. Tại sao phải đo theo thời gian CPU `[user]` và chạy đơn luồng (`--workers 1`)? Chuyện gì đã xảy ra khi chạy 4 workers (`193208`)?
- **Trả lời nhanh (30–60s):** Trên máy chủ HPC dùng chung tài nguyên hoặc CPU bật Hyper-Threading, thời gian đồng hồ (`wall-clock`) bị nhiễu mạnh bởi I/O đĩa và lập lịch hệ điều hành, còn thời gian CPU `[user]` đo đúng số chu kỳ tính toán thực tế của tiến trình. Trước đây khi em chạy 4 tiến trình song song (`--workers 4`, job `193208`), các tiến trình bị **tranh chấp Hyper-Threading và băng thông bộ nhớ/L3 cache**, làm thời gian Anchor bị chậm giả tạo và **thổi phồng % tiết kiệm lên +12.36%**. Khi phát hiện bất thường đó, em đã chạy lại toàn bộ ở chế độ **đơn luồng `--workers 1` (Track A)** để có số liệu trung thực tuyệt đối: **+8.81%** trên JVET CTC.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Ghi chú đối chiếu minh bạch trong [PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L86-L88) và nhật ký [HPC_SESSION_LOG.md](file:///E:/VVCSoftware_VTM/document/guides/HPC_SESSION_LOG.md#L132-L134) (ví dụ chuỗi `Traffic` bị thổi phồng từ `9.06%` lên `31.78%` khi chạy 4w).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Việc tự phát hiện và bỏ số liệu `+12.36%` để lấy số liệu `+8.81%` thấp hơn có ý nghĩa gì về mặt khoa học?
  - *Đáp:* Thể hiện tính trung thực khoa học và kiểm soát biến nhiễu phần cứng (hardware contention), đảm bảo số liệu báo cáo có thể tái lập (reproducible) trên bất kỳ máy đơn nhân nào.

### Q24. Giải thích ý nghĩa của Phase 0 Bit-exact Parity (`227784`), Ablation và B3 Profiling Overhead.
- **Trả lời nhanh (30–60s):** Đây là 3 bài kiểm chứng chặt chẽ để chứng minh tính đúng đắn của hệ thống: (1) **Phase 0 Parity** chứng minh khi tắt 2 cờ (`0/0`), binary của em tạo ra bitstream **trùng khớp từng bit** với VTM 23.0 gốc (`16/16` ca pass `cmp -s` + `SHA-256`); (2) **Ablation** tách riêng Sobel-only (`+4.07%`), AI-only (`+4.15%`) và Hybrid (`+8.41%`) để chứng minh **cả 2 mô-đun đều có đóng góp thực chất**; (3) **B3 Profiling** đo trực tiếp thời gian chạy của hàm Sobel và AI RF, chứng minh chi phí phụ trợ chỉ **0.167%–2.108%**, hoàn toàn không gây nghẽn cổ chai.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Chi tiết tại [PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L5-L10) và [B3_PROFILING.md](file:///E:/VVCSoftware_VTM/document/paper_review/B3_PROFILING.md).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Trong B3 Profiling, phần nào tốn nhiều thời gian hơn: Sobel hay AI Random Forest?
  - *Đáp:* Sobel tốn nhiều hơn (`0.244–1057.838 ms`) do phải duyệt pixel để tính gradient góc trên từng khối; còn AI RF chỉ tốn `0.077–25.969 ms` vì chỉ chạy tối đa 1 lần cho mỗi CU kích thước `16/32`.

### Q25. Tại sao cần thực nghiệm B1 Multi-frame (16 frames, 5 reps, `taskset`, đảo thứ tự `af`/`fa`)? Số liệu `+9.69% ± 0.48%` nói lên điều gì?
- **Trả lời nhanh (30–60s):** Thực nghiệm Track A chạy 1 frame (`frame 60`) có thể bị hội đồng nghi ngờ là "chỉ đúng trên 1 frame đơn lẻ" hoặc "bị nhiễu nhiệt/cache CPU". Vì vậy trong B1, em chạy trên **16 frame liên tiếp** (`TemporalSubsampleRatio=8`), **lặp 5 lần**, ghim cố định vào **1 lõi CPU (`taskset`)**, và **đảo thứ tự chạy Anchor-trước/Fast-sau (`af`/`fa`)** theo chẵn lẻ. Kết quả đạt **+9.69% ± 0.48%** (độ lệch chuẩn dưới 0.5%, BD-Rate **+0.98%**) — chứng minh tốc độ tăng ổn định trên chuỗi dài và không phải do may rủi phần cứng.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Hoàn tất `120 / 120` task qua các job `232977`, `232978`, `243262` và recheck `250841` ([B1_MULTIFRAME.md](file:///E:/VVCSoftware_VTM/document/paper_review/B1_MULTIFRAME.md)).
  - 5 lần lặp cho kết quả rất đều: `10.07%`, `9.31%`, `10.05%`, `9.05%`, `9.98%`.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tại sao lại phải đảo thứ tự `af`/`fa` giữa các lần lặp?
  - *Đáp:* Để triệt tiêu sai số hệ thống do hiệu ứng làm ấm L3 cache hoặc tăng/giảm xung nhịp Turbo Boost theo thời gian giữa tiến trình chạy trước và tiến trình chạy sau.

### Q26. Tại sao % tiết kiệm thời gian trên Class B 1080p (`+10.43%`) và Class E 720p (`+10.21%`) cao hơn trên QCIF (`+5.02%`) và UHD 4K (`+6.73%`)?
- **Trả lời nhanh (30–60s):** Trên độ phân giải quá nhỏ như QCIF (`176x144`), số lượng khối CU `16x16..32x32` ít và tỷ lệ khối nằm ở biên ảnh (nơi AI không can thiệp) cao, đồng thời phần chi phí cố định (khởi tạo encoder, I/O) chiếm tỷ trọng lớn hơn nên % tiết kiệm chỉ đạt `+5.02%`. Ngược lại, HD/Full-HD (`720p/1080p`, đặc biệt Class E hội nghị truyền hình có nền phẳng nhiều) có rất nhiều vùng đồng nhất để AI dừng sớm và Sobel cắt góc, giúp đạt >10%. Còn trên 4K (`+6.73%`), nhiều vùng chuyển sang dùng khối `64x64` (vốn ngoài phạm vi AI hiện tại), nhưng bù lại BD-Rate cực đẹp chỉ **+0.11%**.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Bảng phân tích theo Class tại [PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L66-L75).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Vậy nếu mở rộng AI lên cả khối `64x64`, nhóm độ phân giải nào sẽ hưởng lợi nhiều nhất?
  - *Đáp:* Chính là **UHD 4K và Class A (`2560x1600`)**, vì video độ phân giải siêu cao có rất nhiều vùng nền trời/tường kích thước `64x64` đồng nhất.

---

## NHÓM 6: PHẢN BIỆN KHÓ, ĐIỂM YẾU & "CÂU HỎI BẪY" CỦA HỘI ĐỒNG

### Q27. Nhiều bài báo CNN/LightGBM công bố tiết kiệm 30–50% thời gian VVC, tại sao đề tài của em chỉ đạt ~6–10%? Có quá thấp không?
- **Trả lời nhanh (30–60s):** Con số 30–50% ở các bài báo đó thường đến từ hai yếu tố: (1) họ can thiệp sâu ở cấp `64x64` và tỉa cả 5 hướng chia `QT/BTH/BTV/TTH/TTV` (thường đánh đổi BD-Rate lên tới `1.5%–3.0%`), hoặc (2) một số bài báo chạy bằng Python/GPU riêng hoặc đo wall-clock đa luồng chưa trừ chi phí truyền dữ liệu. Đề tài của em chọn hướng **an toàn tuyệt đối cho chất lượng** (BD-Rate chỉ **+0.73%** trên JVET CTC và **+0.11%** trên 4K, dưới chuẩn khắt khe 1%), chỉ dừng sớm `NO_SPLIT` ở `16x16..32x32` và bảo toàn toàn bộ 6 MPM. Mức **~9–10%** là con số thực chất, đo đơn luồng nghiêm ngặt, tích hợp thuần C++ không cần GPU.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Nếu hạ ngưỡng `T` từ `0.60` xuống `0.50`, tốc độ tăng ngay lên **+13.16%** (`1.15x`) với BD-Rate `+1.39%` — vẫn thấp hơn ngưỡng 1.5%–2% của nhiều công trình khác.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Với mức 10% hiện tại, có xứng đáng với công sức tích hợp vào VTM không?
  - *Đáp:* Có, vì trong thực tế mã hóa video quy mô lớn (streaming/cloud), giảm ~10% CPU time với tổn thất gần như bằng 0 (`0.73%` BD-Rate, `0.042 dB` PSNR) giúp tiết kiệm trực tiếp 10% chi phí máy chủ mà không làm giảm trải nghiệm người xem.

### Q28. Tại sao khi chạy `run_test.bat` trên `test_64x64.yuv` PSNR giảm ~3 dB (`44.43 dB` → `41.47 dB`), có phải code bị lỗi không?
- **Trả lời nhanh (30–60s):** Hoàn toàn **không phải lỗi code** hay lỗi bit-depth (`InputBitDepth`). Nguyên nhân là `test_64x64.yuv` chỉ là **1 CTU đơn lẻ (`64x64` duy nhất)** nên nó **không có bất kỳ khối lân cận nào (trên/trái) để sinh MPM chuẩn xác**, khiến bộ lọc Sobel cắt tỉa hơi gắt trên khối duy nhất đó. Khi chạy trên ảnh kích thước thực có đầy đủ lân cận MPM (như 18 chuỗi JVET CTC hay 34 chuỗi benchmark), mức giảm PSNR trung bình chỉ là **-0.042 dB** đến **-0.052 dB** (mắt người không thể phân biệt).
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Đã kiểm chứng tách riêng tại [PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L8):
    - `AI-only` trên `test_64x64.yuv` cho `1,736 bits / 44.4306 dB` (trùng khít Anchor).
    - `Sobel-only` cho `1,552 bits / 41.4664 dB` (trùng Hybrid).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Vậy tại sao vẫn giữ `test_64x64.yuv` làm `run_test.bat`?
  - *Đáp:* Vì `run_test.bat` chỉ là smoke-test chạy trong ~1 giây để kiểm tra nhanh `EncoderApp.exe` có bật đúng cờ `FastSobelIntra:1 FastAIQTMT:1` và `DecoderApp.exe` giải mã không lỗi sau khi build.

### Q29. Tại sao trên một số chuỗi như `BQSquare` (`+1.69%` / `+1.79%`) hoặc `Vidyo2` (`+1.58%`) BD-Rate lại vượt ngưỡng 1%?
- **Trả lời nhanh (30–60s):** Vì `BQSquare` (`416x240`) là chuỗi có rất nhiều chi tiết lặp mảnh (mái ngói, bàn ghế, hoa văn nhỏ dày đặc trên nền nước), còn `Vidyo2` có nhiều cạnh nghiêng nhỏ ở người nói trên nền phẳng. Khi Sobel gặp các họa tiết lưới lặp lại dày đặc trong một CU, histogram cạnh bị phân tán nhiều hướng hoặc AI thấy phương sai cục bộ trung bình nên dừng sớm ở `16x16` thay vì chia nhỏ xuống `8x8`/`4x4`, làm tốn thêm ~1.6–1.7% bit.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - `BQSquare`: `+1.69%` (1 frame Track A) / `+1.79%` (16 frames B1), nhưng bù lại các chuỗi khác như `Traffic` (`+0.64%`), `Cactus` (`+0.62%`), `Parkrun` (`-0.03%`) và UHD 4K (`+0.11%`) kéo mức trung bình toàn bộ xuống rất thấp (`+0.70%` / `+0.73%`).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Làm sao khắc phục riêng cho dạng nội dung nhiều họa tiết nhỏ như `BQSquare`?
  - *Đáp:* Có thể thêm đặc trưng mật độ cực trị cục bộ (high-frequency energy / DCT-AC) vào Random Forest hoặc tăng nhẹ `T` lên `0.65` cho video độ phân giải thấp (`<= 240p`).

### Q30. Tại sao trên HPC có GPU NVIDIA H200 mà lại không dùng GPU khi mã hóa?
- **Trả lời nhanh (30–60s):** Vì VTM 23.0 là bộ mã hóa chuẩn viết hoàn toàn bằng **C++ chạy tuần tự/đệ quy trên CPU** (cây QTMT và RDO/CABAC phụ thuộc chặt vào trạng thái các khối đã mã hóa trước đó). Việc đẩy từng khối CU `16x16` từ CPU sang GPU NVIDIA H200 qua PCIe để chạy 12 cây quyết định nhỏ xíu sẽ tốn thời gian truyền dữ liệu lớn gấp hàng nghìn lần thời gian tính toán, làm encoder **chậm đi chứ không nhanh lên**. Do đó GPU H200 hoàn toàn không được dùng khi mã hóa.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Ghi nhận rõ trong bảng môi trường thực nghiệm ([PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L20)): `GPU NVIDIA H200 (MIG 1g.18gb), không dùng khi mã hóa`.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Khi nào thì mới nên dùng GPU cho bài toán này?
  - *Đáp:* Chỉ khi dùng một mạng CNN sâu dự đoán **bản đồ phân vùng (Partition Map) cho toàn bộ khung hình hoặc cả CTU `128x128` một lần theo batch** trước khi CPU chạy vòng lặp RDO.

### Q31. Làm sao chứng minh file C++ `CuSplitPredictor.h` dự đoán giống hệt mô hình Python `cu_early_split_model.joblib` và không bị sai số khi chuyển đổi?
- **Trả lời nhanh (30–60s):** Em đã viết kiểm chứng đối chiếu trực tiếp đầu ra xác suất giữa mã C++ (`CuSplitPredictor.h`) và mô hình `scikit-learn` (`cu_early_split_model.joblib`) trên cùng **500 mẫu kiểm thử**. Kết quả cho thấy sai lệch xác suất lớn nhất chỉ là **`0.000002`** (do làm tròn `float` 32-bit so với `double` 64-bit), và tỷ lệ đồng thuận quyết định tại ngưỡng mặc định `0.60` đạt **100.00%**.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Số liệu kiểm chứng ghi nhận tại [PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L9).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Ngoài cây quyết định, hàm `extractFeatures` trong C++ và Python có tính cùng một công thức không?
  - *Đáp:* Khi trích xuất dữ liệu huấn luyện, dữ liệu pixel thô được dump từ chính VTM C++ (`saveCuTrainingData`), sau đó `train_cu_model.py` tính 16 đặc trưng theo đúng công thức khớp 1-1 với `CuPredictor::extractFeatures` trong C++ (Sobel/quadrant/variance).

### Q32. Nếu tắt cả 2 công cụ (`0/0`), làm sao chắc chắn encoder của em không làm thay đổi bất kỳ bit nào so với VTM 23.0 gốc?
- **Trả lời nhanh (30–60s):** Em đã chạy thực nghiệm kiểm chứng **Phase 0 Bit-exact Parity** (job `227784` trên HPC): biên dịch riêng một bản VTM 23.0 gốc chưa sửa bất kỳ dòng nào (`build_orig.sh`) và đối chiếu với bản hợp nhất của em chạy ở chế độ `--FastSobelIntra=0 --FastAIQTMT=0` qua **4 chuỗi × 4 mức QP (16 trường hợp)**. Kết quả kiểm tra bằng cả lệnh `cmp -s` lẫn mã băm `SHA-256` xác nhận **16/16 trường hợp trùng khớp từng bit (bit-exact)**.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Script đối chứng tại [phase0_parity.sh](file:///E:/VVCSoftware_VTM/scripts/hpc/phase0_parity.sh) và kết quả tại [PAPER_REVIEW_SUMMARY.md](file:///E:/VVCSoftware_VTM/document/reports/PAPER_REVIEW_SUMMARY.md#L7).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tại sao kiểm chứng Bit-exact Parity lại quan trọng trước khi benchmark?
  - *Đáp:* Vì nó chứng minh khi tắt cờ, phần code thêm vào (như `EncAppCfg`, `EncCfg`, các biến cờ trong `EncCu`) không gây bất kỳ tác dụng phụ nào lên quá trình RDO chuẩn của VTM.

---

## NHÓM 7: DEMO THỰC TẾ, VẬN HÀNH & ĐỌC HIỂU QUY TRÌNH

### Q33. Trình bày quy trình khép kín của toàn bộ dự án từ video thô đến khi ra báo cáo, và các lệnh demo trực tiếp trước hội đồng.
- **Trả lời nhanh (30–60s):** Quy trình gồm 5 bước khép kín: (1) Dùng `scripts/extract_dataset.py` chạy VTM Anchor (`VTM_DUMP_DATASET=1`) để thu thập dữ liệu CU thô; (2) Dùng `scripts/train_cu_model.py` lọc cân bằng 4 QP, chia `GroupShuffleSplit`, huấn luyện 12-tree RF và tự động xuất `CuSplitPredictor.h`; (3) Chạy `build.bat` biên dịch `EncoderApp.exe` bản Release AVX2; (4) Chạy `run_test.bat` hoặc `scripts/benchmark_sobel.py` để đối chứng Anchor vs Fast và tính BD-Rate bằng `bd_rate.py`; (5) Xem trực quan video gốc/giải mã bằng `play_video.bat`.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Các lệnh demo nhanh tại chỗ ([HUONG_DAN_DU_AN.md](file:///E:/VVCSoftware_VTM/document/guides/HUONG_DAN_DU_AN.md)):
    - Biên dịch: `build.bat`
    - Test nhanh 64x64: `run_test.bat`
    - Giải mã kiểm chứng: `.\bin\vs18\msvc-19.51\x86_64\release\DecoderApp.exe -b .\data\test.vvc -o .\data\test_dec.yuv`
    - Mở GUI xem video YUV: `play_video.bat`
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Khi chạy `extract_dataset.py`, tại sao phải tắt hai công cụ (`--FastSobelIntra=0 --FastAIQTMT=0`)?
  - *Đáp:* Vì ta cần thu thập nhãn đáp án tối ưu chuẩn xác của VTM gốc (Ground Truth) để dạy cho AI, nếu bật fast tool khi thu thập dữ liệu thì AI sẽ học theo quyết định đã bị cắt tỉa.

### Q34. Nếu tại buổi bảo vệ, giảng viên muốn đổi ngưỡng `T` (ví dụ `0.50` để nhanh hơn hoặc `0.70` để nét hơn) thì làm thế nào? Có cần build lại C++ không?
- **Trả lời nhanh (30–60s):** Không cần build lại C++. Em chỉ cần truyền thêm tham số `--FastAIQTMTThresh=0.50` (hoặc `0.70`) trực tiếp vào dòng lệnh `EncoderApp.exe`, vì giá trị ngưỡng được đọc runtime từ `EncAppCfg` và truyền thẳng vào `CuPredictor::shouldEarlyTerminateNoSplit(feats, threshold)`.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Ví dụ lệnh chạy ngay:
    `.\bin\vs18\msvc-19.51\x86_64\release\EncoderApp.exe -c .\cfg\encoder_intra_vtm.cfg -i .\data\test_64x64.yuv -wdt 64 -hgt 64 -fr 30 -f 1 -q 32 --FastSobelIntra=1 --FastAIQTMT=1 --FastAIQTMTThresh=0.50 -b .\data\test.vvc`
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Nếu muốn chạy chế độ chỉ có AI hoặc chỉ có Sobel ngay lúc demo thì gõ thế nào?
  - *Đáp:* Chỉ Sobel: `--FastSobelIntra=1 --FastAIQTMT=0`; Chỉ AI: `--FastSobelIntra=0 --FastAIQTMT=1`.

### Q35. Làm sao kiểm chứng nhanh bitstream `.vvc` sinh ra từ bản tối ưu giải mã chuẩn xác và xem chất lượng ảnh trực quan?
- **Trả lời nhanh (30–60s):** Em chạy `DecoderApp.exe` giải mã file `.vvc` ra file `.yuv` tái tạo (`test_dec.yuv`), kiểm tra log không có cảnh báo/lỗi giải mã và đối chiếu PSNR báo cáo của Encoder với Decoder, sau đó có thể mở trực tiếp bằng công cụ `play_video.bat` (GUI Python Tkinter tự viết) để quan sát trực quan.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - `run_test.bat` xuất `data\test.vvc` và `data\test_rec.yuv`; `scripts/play_yuv.py` hỗ trợ tự nhận diện độ phân giải/FPS của 34 chuỗi video và lưu ảnh PNG để so sánh.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Nếu một bitstream bị lỗi cú pháp do sửa nhầm code Encoder thì `DecoderApp.exe` sẽ phản ứng thế nào?
  - *Đáp:* `DecoderApp.exe` sẽ báo lỗi giải mã CABAC/hash mismatch ngay lập tức hoặc dừng chương trình với exit code khác 0.

---

## NHÓM 8: HẠN CHẾ HIỆN TẠI & HƯỚNG PHÁT TRIỂN TƯƠNG LAI

### Q36. Những hạn chế lớn nhất hiện tại của đề tài là gì?
- **Trả lời nhanh (30–60s):** Đề tài hiện có 4 hạn chế rõ ràng mà em đã đánh giá trung thực trong báo cáo: (1) Mới chỉ dừng sớm nhánh `NO_SPLIT`, chưa tỉa được hướng chia ngang/dọc (`BTH/TTH` vs `BTV/TTV`) khi khối vẫn phải chia; (2) Chưa hỗ trợ khối `64x64` (CTU lớn rất phổ biến ở video 4K); (3) Trích xuất 16 đặc trưng C++ hiện viết bằng vòng lặp scalar chưa tối ưu bằng tập lệnh **SIMD AVX2**; (4) Mới áp dụng cho cấu hình **All-Intra**, chưa mở rộng sang **Inter-frame (RA/LDB)**.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Đã ghi nhận minh bạch tại mục đánh giá hạn chế trong [BAO_CAO_SO_SANH_VTM.md](file:///E:/VVCSoftware_VTM/document/reports/BAO_CAO_SO_SANH_VTM.md#L167-L169).
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Trong 4 hạn chế trên, hạn chế nào nếu khắc phục sẽ mang lại mức tăng tốc lớn nhất mà ít rủi ro BD-Rate nhất?
  - *Đáp:* Tỉa hướng chia ngang/dọc (`BTH/TTH` vs `BTV/TTV`) dựa trên tỷ lệ gradient `mean_gx / mean_gy` và cấu trúc QTMT.

### Q37. Nếu có thêm 3–6 tháng phát triển tiếp, em sẽ cải tiến gì để tăng tốc từ ~10% lên 25–40% mà vẫn giữ BD-Rate thấp?
- **Trả lời nhanh (30–60s):** Em sẽ triển khai theo 3 bước: (1) Bổ sung **bộ phân loại phân cấp tỉa hướng chia ngang/dọc (`BTH/TTH` vs `BTV/TTV`)** và **bỏ qua `QT` khi kết cấu định hướng mạnh** (mỗi nhánh MTT bỏ qua giúp tiết kiệm nhiều RDO hơn hẳn chỉ dừng `NO_SPLIT`); (2) Mở rộng mô hình riêng cho khối **`64x64`** (đặc biệt hiệu quả cho 1080p và 4K); (3) Vector hóa hàm `extractFeatures` và Sobel bằng **SIMD AVX2** để hạ overhead xuống dưới 0.5%.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Trong `train_cu_model.py` hiện đã có sẵn khung trích xuất đặc trưng hướng (`mean_gx`, `mean_gy`, `grad_ratio`, `diff_horz`, `diff_vert`) làm nền tảng trực tiếp cho bài toán phân biệt chia ngang vs chia dọc.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Tại sao tỉa hướng ngang/dọc lại cần thêm thông tin gì ngoài 16 đặc trưng hiện tại?
  - *Đáp:* Cần bổ sung **RD-Cost của nhánh `NO_SPLIT` hoặc `QT` vừa tính xong** (ví dụ tỷ lệ RD-Cost/pixel) kết hợp với đặc trưng hình học biên để quyết định chính xác hơn.

### Q38. Có thể mở rộng phương pháp này sang Inter-frame (Random Access / Low-Delay B) không? Khó khăn lớn nhất là gì?
- **Trả lời nhanh (30–60s):** Hoàn toàn có thể, nhưng khó khăn lớn nhất là trong Inter-frame, quyết định chia khối phụ thuộc mạnh vào **chuyển động theo thời gian (Motion Vector, độ lệch khung hình tham chiếu, Skip/Merge mode)** chứ không chỉ dựa vào kết cấu không gian của một ảnh tĩnh. Nếu chỉ dùng 16 đặc trưng không gian hiện tại cho Inter-frame, mô hình sẽ không biết khối đó đang đứng yên hay chuyển động nhanh.
- **Giải thích kỹ thuật & Dẫn chứng:**
  - Khi mở rộng sang Inter-frame, phải bổ sung đặc trưng **Temporal** (như độ sai khác giữa khung hiện tại và khung tham chiếu `SAD/MSE`, `Skip RD-Cost`, và thông tin `MV` lân cận) vào tập feature của Random Forest.
- **Câu hỏi xoáy tiếp theo (Follow-up):**
  - *Hỏi:* Vậy ngay lúc này, nếu bật 2 công cụ hiện tại khi chạy cấu hình Random Access thì có lỗi gì không?
  - *Đáp:* Không lỗi về mặt kỹ thuật, các I-frame và các khối Intra trong P/B-frame vẫn được tăng tốc bình thường; tuy nhiên để tối ưu toàn diện Inter-frame thì cần train thêm mô hình cho khối Inter.
