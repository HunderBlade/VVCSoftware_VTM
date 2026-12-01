# Checklist & Kế hoạch Chỉnh sửa Bài báo theo Phản biện

Cập nhật: 2026-11-30  
Áp dụng cho: [paper_en.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_en.tex), [paper_vi.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_vi.tex), [generate_paper_assets.py](file:///E:/VVCSoftware_VTM/document/paper/generate_paper_assets.py)

---

## Phần 1: Checklist Các Mục Cần Sửa

### 0. Giai đoạn 0 — Kiểm tra Đúng/Sai Kỹ thuật Trước Mọi Thứ (Bắt buộc trước B1–B3)

- [ ] **0.1. Điều tra nguyên nhân chênh ~3 dB trên `test_64x64.yuv` (Mục IV.B):**
  - **Không** thay `test_64x64.yuv` bằng frame khác khi chưa rõ nguyên nhân (`1,552 bits / 41.4664 dB` ở Hybrid vs `1,736 bits / 44.4306 dB` khi tắt flag).
  - Kiểm tra `inputBitDepth` trước (Mục III.A nêu `EncAppCfg` *"tự đặt `inputBitDepth=8`"*) để xác minh hai cấu hình có đang đọc input khác nhau hay không.
  - So sánh trực tiếp các dòng cấu hình trong log encoder giữa `anchor` và `hybrid`, cả trên `test_64x64.yuv` lẫn trên các chuỗi benchmark.
- [ ] **0.2. Chứng minh Bit-Exact Parity ở mức từng byte:**
  - Chạy **VTM 23.0 Anchor gốc (chưa sửa code)** và **bản sửa với `--FastSobelIntra=0 --FastAIQTMT=0`** trên nhiều chuỗi và **đủ 4 QP (`22, 27, 32, 37`)**.
  - So sánh bitstream từng byte bằng `cmp` / `fc /b` / `sha256sum` (chỉ trùng số bit và PSNR là chưa đủ).
- [ ] **0.3. Kiểm tra xử lý biên `M* ± 2` trong Sobel:**
  - Đọc [IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp) để kiểm tra khi `M*` nằm sát biên angular mode (`2` hoặc `66`), `M* ± 1` và `M* ± 2` được clamp, bỏ qua hay wrap-around như thế nào.
- [ ] **0.4. Đối chiếu Python và C++ (`CuSplitPredictor.h` vs `.joblib`):**
  - Kiểm tra dự đoán của `CuSplitPredictor.h` khớp 100% với `cu_early_split_model.joblib` trên tập test.
  - Xác nhận thang bit-depth của feature lúc huấn luyện (từ CSV) khớp với thang pixel lúc encode trong `EncCu.cpp` / `CuSplitPredictor.h`.
- [ ] **0.5. Nguyên tắc chốt Giai đoạn 0:** Nếu phát hiện lỗi ở bit-depth, xử lý biên `M* ± 2` hoặc thang feature, phải **sửa code xong ở đây** rồi mới chạy `B1`–`B3`, đồng thời chạy lại toàn bộ các bảng bị ảnh hưởng.

---

### A. Nhóm sửa trong LaTeX / Tài liệu (Sau khi Giai đoạn 0 sạch)

- [ ] **A1. Định danh lại tập benchmark & nguồn chuỗi:**
  - Đổi *"18 JVET CTC sequences"* $\to$ *"Modified CTC Subset (18 sequences, 1-frame sampled)"* trong Abstract, Section IV, bảng và Conclusion.
  - Ghi rõ `Traffic` và `PeopleOnStreet` ($2560\times 1600$) là **HEVC Class A** (không phải VVC Class A1/A2), và nhấn mạnh giới hạn chỉ lấy mẫu 1 frame (`FrameSkip=60, Frames=1`).
  - **Bộ 34 chuỗi:** giải thích rõ nguồn gốc các bản `416x240` của `BasketballDrive`, `BQTerrace`, `Cactus`, `Kimono` (downsampled từ bản gốc để đưa vào tập 34 chuỗi nhỏ/trung bình).
- [ ] **A2. Chuẩn hóa Bảng VII (`tab:sota`) & lập luận VTM 23.0:**
  - Sửa `Saldanha et al.` từ `VTM 7.0` $\to$ **VTM 10.0**, đồng thời sửa câu dẫn *"VTM 2.0--7.0"* trong Section IV.F.
  - Kiểm tra lại bài gốc của `Park & Kang` (2019): xác minh số `25.29–73.98%` là toàn encoder hay chỉ phần thời gian **TT (Ternary Tree)** (tóm tắt bài gốc nêu giảm tới ~66% thời gian TT).
  - Sửa khoảng tỉ số tham chiếu $\Delta T / \text{BD-Rate}$ của SOTA thành **$\approx 32\text{--}43$** cho các điểm đại diện (Yang `62.46/1.93 ≈ 32.4`, Tissier `51.0/1.20 = 42.5`, Saldanha trung bình `44.65/1.32 ≈ 33.8`; hai đầu dải của Saldanha khoảng `25–77`), so với `≈ 8.5–12.1` của đề xuất.
  - **Làm nhẹ lập luận *"VTM 23.0 đã có sẵn heuristic"*:** vì chưa có thực nghiệm chứng minh trực tiếp trên cùng baseline, cần viết nhẹ lại hoặc nêu rõ đây là **hạn chế (limitation)** của việc so sánh gián tiếp khác phiên bản VTM.
  - Bổ sung 2–3 công trình VVC trên **VTM $\ge 10$** (2022–2025) vào *Related Work* (Section II).
- [ ] **A3. Cập nhật Mục IV.B theo kết quả Giai đoạn 0:**
  - Trình bày đầy đủ kết quả so sánh `cmp` / `SHA-256` giữa Anchor gốc và bản sửa khi tắt flag trên nhiều chuỗi và đủ 4 QP.
  - Cập nhật giải thích chính xác cho `test_64x64.yuv` dựa trên nguyên nhân thực tế tìm được ở `0.1`.
- [ ] **A4. Điều chỉnh nhận định Ablation (Section IV.D):**
  - Bỏ từ *"cộng hưởng (synergistic)"*, viết là **"gần cộng tính (nearly additive)"** và chờ kết quả lặp từ `B1` (chưa quy kết `8.41%` vs `8.22%` là nhiễu đo khi chưa có độ lệch chuẩn).
  - Với BD-Rate kết hợp (`+0.96%` cao hơn tổng hai module `+0.82%`): không xem là nhiễu thời gian, mà mô tả là **tương tác giữa hai module** (Sobel pruning và RF early exit ảnh hưởng chéo lên quyết định RDO).
  - Bổ sung phân tích **trade-off Sobel vs AI**: AI-only (`+4.15%`, `+0.18%` BD-Rate) hiệu quả nén tốt hơn Sobel-only (`+4.07%`, `+0.64%` BD-Rate), nhưng Sobel đóng góp gần nửa mức tăng tốc.
- [ ] **A5. Bổ sung số liệu ML & Tính tái lập (Section III):**
  - Tái lập chính xác **accuracy `79.22%`** trên tập test trước, rồi báo cáo thêm **majority-class baseline** (`9,885 / 15,016 = 65.83%`), **AUC-ROC**, **F1-score**, **Precision** và **Recall** tại $\tau = 0.60$.
  - Liệt kê cụ thể tên **21 chuỗi `extra_y4m`** (14 Train / 3 Val / 4 Test).
  - Với các hằng số Sobel (`R=0.28`, $\theta_{\text{pixel}}$, $\theta_{\text{flat}}$, $s_{\text{QP}}$, $s_{\text{content}}$): nếu là **heuristic** thì ghi đúng là heuristic (hoặc làm phân tích độ nhạy); tuyệt đối không mô tả thành grid search nếu chưa thực hiện.
  - Giải thích rõ `--workers 1` là tham số của script điều phối (tránh chạy song song nhiều tiến trình `EncoderApp`), vì bản thân `EncoderApp` của VTM là đơn luồng.
- [ ] **A6. Sửa hình thức nhỏ (Minor):**
  - Dịch `Index Terms` trong [paper_vi.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_vi.tex) sang tiếng Việt (`Từ khóa`).
  - Hình 3(b): trục đã có đơn vị, chỉ cần chỉnh vị trí chú thích để **không đè lên điểm dữ liệu**; lưu ý trong phân tích rằng QCIF cao nhất chỉ `+1.20%` BD-Rate, còn các điểm `1.57–1.69%` là `BQSquare` (Class D) và `Vidyo2` (D, CIF).
  - Kiểm tra hiển thị trực tiếp của Bảng VI (`tab:jvet_ctc`) trên [paper_en.pdf](file:///E:/VVCSoftware_VTM/document/paper/paper_en.pdf) và [paper_vi.pdf](file:///E:/VVCSoftware_VTM/document/paper/paper_vi.pdf).

---

### B. Nhóm thực nghiệm bổ sung (Chạy sau khi hoàn tất Giai đoạn 0)

- [ ] **B1. Thực nghiệm lặp & Đa frame có Mean ± Std (Ưu tiên cao nhất):**
  - *Ước tính chi phí:* theo Bảng VI, 1 lượt 18 chuỗi $\times$ 4 QP $\times$ 2 encoder $\times$ 1 frame mất $\approx 4.4$ giờ CPU (5 lần lặp $\approx 22$ giờ; 16 frame $\approx 70$ giờ; 32 frame $\approx 141$ giờ).
  - **Phương án khả thi:** chạy trên **6 chuỗi đại diện** (tập Ablation trải đều Class A–E) với:
    - **5 lần lặp** (lấy **mean ± std** của $\Delta T$ theo từng cặp).
    - **16–32 frame** rải đều toàn chuỗi bằng **`TemporalSubsampleRatio=8`** (không dùng mốc "1–2 giây" vì 16 frame ở 60 fps chỉ $\approx 0.27$s).
  - **Quy trình đo thời gian chuẩn:** ghim lõi (`taskset`), chạy trên node độc quyền/rảnh, **xen kẽ thứ tự** (`Anchor` $\to$ `Fast` $\to$ `Anchor` $\to$ `Fast`...) cho từng cặp, tính **mean ± std của $\Delta T$ theo từng cặp**.
- [ ] **B2. Mở rộng Threshold Sweep runtime (`tab:thresh_runtime`):**
  - Chạy thêm `--FastAIQTMTThresh=0.65` và `0.70` trên 6 chuỗi để **báo cáo độ nhạy** (sensitivity).
  - **Giữ nguyên $\tau = 0.60$** đã chọn trên tập validation; không dùng `0.65`/`0.70` để chọn lại ngưỡng theo tập test và **bỏ chữ "tối ưu"** nếu có.
- [ ] **B3. Đo riêng Overhead của Sobel & RF (Profiling):**
  - Đo chi phí thời gian của `extractFeatures()` + suy luận 12 cây RF và vòng lọc Sobel (đặc biệt trên **QCIF** và **QP 22**) để định lượng nguyên nhân mức tiết kiệm thấp ở QP 22 (`+4.70%`) và QCIF (`+5.02%`).

---

## Phần 2: Kế hoạch Thực hiện Chi tiết (Theo Thứ tự)

### Giai đoạn 0: Kiểm chứng Đúng/Sai Kỹ thuật (Local, ưu tiên số 1)
1. Kiểm tra `inputBitDepth` trong `EncAppCfg.cpp` và so dòng cấu hình trong log của `anchor` vs `hybrid` trên `test_64x64.yuv` và các chuỗi benchmark.
2. Chạy Anchor gốc (chưa sửa code) và bản sửa (`--FastSobelIntra=0 --FastAIQTMT=0`) trên một vài chuỗi + đủ 4 QP (`22, 27, 32, 37`), dùng `cmp` / `sha256sum` kiểm tra bit-exact parity.
3. Đọc `IntraSearch.cpp` kiểm tra xử lý biên `M* ± 2` quanh mode `2` và `66`.
4. Chạy script đối chiếu dự đoán `CuSplitPredictor.h` vs `cu_early_split_model.joblib` và kiểm tra thang bit-depth của feature lúc train vs lúc encode.
5. Nếu có bug kỹ thuật $\to$ sửa code, rebuild, và chạy lại các bảng bị ảnh hưởng trước khi sang B1–B3.

### Giai đoạn 1: Kiểm chứng số liệu ML & Tài liệu tham khảo (Local)
1. Tái lập `79.22%` accuracy từ `cu_early_split_model.joblib` + dataset split, xuất thêm AUC, F1, Precision, Recall tại $\tau = 0.60$, và liệt kê tên 21 chuỗi `extra_y4m` (14/3/4).
2. Xác minh nguồn gốc 4 chuỗi `416x240` (`BasketballDrive`, `BQTerrace`, `Cactus`, `Kimono`) trong bộ 34 chuỗi.
3. Kiểm tra lại thông tin gốc của `Park & Kang` (2019), `Saldanha et al.` (2022, VTM 10.0) và chọn 2–3 bài báo VVC mới (2022–2025).

### Giai đoạn 2: Chạy thực nghiệm bổ sung (HPC / Local)
1. Chạy **B1**: 5 lần lặp xen kẽ Anchor/Fast (ghim lõi, node rảnh) + 16–32 frame (`TemporalSubsampleRatio=8`) trên 6 chuỗi đại diện $\to$ tính mean ± std theo từng cặp.
2. Chạy **B2**: `--FastAIQTMTThresh=0.65` và `0.70` trên 6 chuỗi (chỉ để báo cáo độ nhạy).
3. Chạy **B3**: Profiling overhead `extractFeatures + RF` và Sobel ở QP 22 và QCIF.

### Giai đoạn 3: Cập nhật Bài báo, Tài sản & Commit
1. Cập nhật toàn bộ `A1`–`A6` và mọi con số mới (Abstract, Section III, IV, Kết luận) vào [paper_en.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_en.tex) và [paper_vi.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_vi.tex).
2. Đồng bộ [generate_paper_assets.py](file:///E:/VVCSoftware_VTM/document/paper/generate_paper_assets.py), chạy lại để xuất `figures/*`, `.docx`, và Overleaf `.zip`.
3. Biên dịch `pdflatex` (2 pass + `bibtex`), kiểm tra trực quan `paper_en.pdf` và `paper_vi.pdf`.
4. Chạy `graphify update .` và commit trên nhánh làm việc.
