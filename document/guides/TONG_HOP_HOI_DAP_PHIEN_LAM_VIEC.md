# TỔNG HỢP CHI TIẾT HỎI ĐÁP TRONG PHIÊN LÀM VIỆC

Tài liệu ghi lại đầy đủ toàn bộ các câu hỏi và phần giải thích chi tiết đã trao đổi trong phiên làm việc về đồ án **"Tối ưu hóa độ phức tạp tính toán bộ mã hóa video VVC/H.266 (VTM 23.0) All-Intra dựa trên phân tích biên Sobel thích ứng và Random Forest"**.

---

## Phần 1. Đẩy dự án lên GitHub Private
**Câu hỏi:** *Push dự án lên Git và để chế độ private.*
- **Kết quả thực hiện:**
  - Đổi remote gốc thành `upstream` (`https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM.git`) để giữ liên kết với kho JVET gốc.
  - Tạo repository private trên GitHub: `https://github.com/HunderBlade/VVCSoftware_VTM` (`visibility: PRIVATE`).
  - Push nhánh `agent/2026-11-29-fix-sync-vtm` (đặt làm default branch, commit `5604936d1`) và nhánh `master` (`051e5e721`) lên `origin`.
  - File `document/guides/HuongDan_VideoCoding.pdf` được giữ nguyên ở trạng thái untracked (chưa commit).

---

## Phần 2. Khái niệm nền tảng VVC/H.266 & Dữ liệu

### 2.1. Phân hoạch khối QTMT và Dự đoán Intra 67 chế độ để làm gì?
- **Phân hoạch khối QTMT (Quadtree + Multi-Type Tree) để làm gì?**
  - **Mục đích:** Chia bức ảnh (từ khối gốc CTU `128×128`) thành các mảnh lớn/nhỏ, vuông/chữ nhật **ôm sát theo độ chi tiết của từng vùng ảnh**.
  - **Cách hoạt động trực quan:**
    - Vùng trơn phẳng (bầu trời, tường trắng): giữ nguyên **khối to** (`64×64`, `32×32`) để tốn ít bit mô tả.
    - Vùng nhiều chi tiết hoặc cạnh dài (cành cây, mái nhà, hàng chữ): dùng QTMT cắt thành **khối vuông nhỏ (`QT`)** hoặc **hình chữ nhật ngang/dọc (`BT`, `TT`)** cho khớp hình dạng vật thể.
  - **Vấn đề:** Thử hết 6 kiểu (`NO_SPLIT, QT, BT_H, BT_V, TT_H, TT_V`) lồng nhau rất chậm → **Random Forest** giúp **dừng chia sớm** ở các khối đã đủ đồng nhất.
- **Dự đoán Intra 67 chế độ để làm gì?**
  - **Mục đích:** Sau khi cắt ra được một khối CU, thay vì lưu nguyên gốc toàn bộ điểm ảnh, VVC **mượn hàng pixel viền bên trên và bên trái đã mã hóa trước đó để "vẽ đoán" nội dung bên trong khối**, rồi chỉ lưu phần sai số nhỏ còn dư.
  - **67 chế độ gồm:** `Mode 0 (Planar)` (chuyển màu mượt), `Mode 1 (DC)` (phẳng đồng màu), và `65 chế độ góc (2..66)` (kéo pixel viền theo 65 góc nghiêng khác nhau). Cạnh vật thể nghiêng theo góc nào thì chọn đúng mode góc đó để sai số gần bằng 0 → file nén cực nhẹ.
  - **Vấn đề:** Thử hết 67 hướng quá chậm → **Sobel** nhìn nhanh hướng cạnh, chỉ giữ lại vài góc đúng hướng.
- **Tóm gọn 1 câu:** *QTMT lo việc **"cắt bức ảnh thành từng mảnh vừa vặn nhất"**, còn 67 chế độ Intra lo việc **"đoán nội dung bên trong từng mảnh theo hướng khớp nhất"**.*

### 2.2. Inter-frame là gì?
- **Định nghĩa:** Kỹ thuật dự đoán **liên khung hình** — dự đoán khối điểm ảnh của khung hình hiện tại dựa trên **các khung hình khác** (trước hoặc sau nó) để khử **dư thừa theo thời gian** (*temporal redundancy*).
- **Cơ chế:**
  1. *Motion Estimation:* Tìm vùng ảnh khớp nhất trong khung hình tham chiếu, tính ra **Motion Vector (MV)**.
  2. *Motion Compensation:* Dịch vùng tham chiếu theo MV để tạo khối dự đoán, chỉ gửi **MV** và phần sai khác (**residual**).
- **So sánh nhanh với Intra-frame:**
  - **Intra-frame (All-Intra / I-frame):** Chỉ dùng pixel lân cận **trong cùng 1 khung hình** (khử dư thừa không gian).
  - **Inter-frame (P/B-frame — Random Access, Low Delay):** Dùng dữ liệu từ **khung hình khác**, nén cao hơn nhiều nhưng phụ thuộc khung tham chiếu.

### 2.3. Tại sao dữ liệu đặt là Class A, B, C, E nhưng trong slide lại ghi QP 22/27/32/37?
- Đây là **hai khái niệm hoàn toàn khác nhau**:
  - **Class A, B, C, D, E, CIF, QCIF** là phân loại theo **độ phân giải video**:
    - Tập `VideoSequences/jvet_ctc/` (`Class A, B, C, E`) được trình bày ở **Slide 13** (*18 chuỗi Modified CTC & 2 UHD 4K*, trong đó `Class B 1080p` đạt `+10,43%`, `Class E 720p` đạt `+10,21%`).
    - Tập `VideoSequences/benchmark_34seq/` (`Class D 416×240`, `Class CIF 352×288`, `Class QCIF 176×144`) được trình bày ở **Slide 12**.
  - **QP 22 / 27 / 32 / 37** là **4 mức Tham số Lượng tử hóa (Quantization Parameter)** bắt buộc theo chuẩn JVET CTC để tính **BD-Rate / BD-PSNR**. Mọi chuỗi video ở bất kỳ Class nào đều phải chạy ở cả 4 mức QP này; bảng trên Slide 12 tách 3 dòng đầu theo lớp độ phân giải và dòng cuối gom trung bình 34 chuỗi theo từng mức QP.

### 2.4. POC là gì?
- **POC (Picture Order Count):** Số thứ tự hiển thị của mỗi khung hình (`0, 1, 2, ...`).
- **Vai trò trong đồ án (Slide 7, `IntraSearch.cpp`):** Thuật toán Sobel cần gradient trung bình toàn khung hình ($\bar{G}_{\text{frame}}$) để tính `sContent`. Biến thành viên `m_sobelCachedPoc` lưu lại `POC` vừa tính:
  - Nếu `picture->poc != m_sobelCachedPoc` (sang **frame mới**): tính $\bar{G}_{\text{frame}}$ **1 lần duy nhất** rồi lưu lại.
  - Nếu `picture->poc == m_sobelCachedPoc` (cùng **1 frame**): dùng lại kết quả cũ, không quét lại toàn ảnh.
  - Lưu theo biến thành viên của từng đối tượng `IntraSearch` (không dùng `static`) giúp **an toàn đa luồng**.

---

## Phần 3. Sobel vs Random Forest & Thứ tự xử lý
- **Sobel cho Intra hay QTMT?**
  - **Sobel (`--FastSobelIntra` trong `IntraSearch.cpp`) → cho Intra:** Lọc 67 chế độ Intra Luma.
  - **Random Forest (`--FastAIQTMT` trong `EncCu.cpp`) → cho QTMT:** Dừng sớm chia khối (`NO_SPLIT`) ở Luma `16×16`–`32×32`.
- **Cái nào xử lý trước?**
  - Trên cùng một khối CU (`16×16` – `32×32`), **Sobel chạy trước, Random Forest chạy sau**:
    1. Trong `EncCu::xCompressCU`, VTM luôn chạy nhánh **`NO_SPLIT`** trước bằng cách gọi `IntraSearch` → **Sobel chạy tại đây** để lọc 67 mode và tính ra chi phí `bestCS` cho phương án không chia.
    2. Chỉ sau khi `NO_SPLIT` xong hợp lệ, vòng lặp mới bước sang nhánh `isModeSplit` (`QT, BT_H, BT_V, TT_H, TT_V`) → **Random Forest chạy tại đây** (đúng 1 lần/CU nhờ `aiSplitEvaluated`) để quyết định dừng sớm hay cho phép chia tiếp xuống các khối con.

---

## Phần 4. Chi tiết Slide 7 (Sobel Fast Intra thích ứng 10-bit)

### 4.1. Tại sao dùng ngưỡng động (`sQp`, `sContent`, `thPixel`, `thFlat`) thay vì 1 ngưỡng cố định?
Một ngưỡng cứng duy nhất sẽ lúc quá chặt (không tăng tốc được), lúc quá lỏng (cắt nhầm cạnh làm mờ ảnh). Trong `IntraSearch.cpp`:
1. **`sQp = clamp(1.0 + (qp - 22.0)/32.0, 0.7, 1.8)` — Hệ số theo mức nén (QP):**
   - QP thấp (ảnh nét): `sQp` nhỏ (`1.0`) → giữ ngưỡng chặt để bảo toàn chi tiết.
   - QP cao (nén mạnh, chi tiết mảnh đã mờ): `sQp` lớn (tối đa `1.8`) → nới lỏng ngưỡng để tăng tốc nhiều hơn.
2. **`sContent = clamp(frameAvgGrad / 10.0, 0.5, 2.5)` — Hệ số theo độ phức tạp khung hình:**
   - Cảnh đơn giản (bầu trời, tường trơn): `sContent` nhỏ (tối thiểu `0.5`) → hạ ngưỡng để không bỏ sót cạnh mảnh.
   - Cảnh rối/nhiều nhiễu (cỏ cây, đám đông): `sContent` lớn (tối đa `2.5`) → nâng ngưỡng để lọc nhiễu nền.
3. **`thPixel = max(2.0, 3.0 * sContent)`:** Ngưỡng lọc pixel — chỉ điểm ảnh có `mag8 > thPixel` mới được tính là cạnh thật để bỏ phiếu hướng.
4. **`thFlat = 3.5 * sQp * sContent`:** Ngưỡng khối phẳng — nếu gradient TB của khối `< thFlat`, khối được xem là phẳng (chỉ giữ 5 mode `{0, 1, 18, 50, 34}`).

### 4.2. Tại sao ánh xạ hướng cạnh qua `kAngTable[17]` thay vì `atan2()`?
- **VVC chia 65 góc không đều (phi tuyến):** Giữa `0°` (mode 18) và `45°` (mode 34) có 16 nấc `k = 0..16`.
  - Nếu dùng `atan2()` chia đều `45° / 16 = 2,8125°` mỗi nấc.
  - Nhưng VVC định nghĩa góc bằng **độ dốc** `kAngTable[17] / 32` với `kAngTable = {0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 23, 26, 29, 32}`: gần ngang (`0/32 → 1/32`) chỉ nhích `1,79°` (rất khít), còn gần chéo (`20/32 → 23/32`) nhảy tới `3,71°`.
- **Ví dụ lệch mode:** Cạnh có độ dốc `20/32` (`≈ 32,0°`) theo VVC là **mode `30`** (`k=12`), nhưng chia đều bằng `atan2()` (`32,0 / 2,8125 = 11,38`) sẽ làm tròn thành `k=11` (**mode `29`**) → **lệch 1 mode**. Ngoài ra `atan2()` tính lượng giác chậm hơn nhiều so với chia và so sánh trên 17 số nguyên.

### 4.3. Giải thích 8 bước trong lưu đồ Slide 7 (`f3_2_sobel_flow.png`)
1. **Bước 1 (Đầu vào):** Nhận khối Luma `W × H`, `QP`, bit-depth `B`, `POC`.
2. **Bước 2 (Kiểm tra bộ đệm POC):** Nếu sang frame mới (`POC ≠ POC đã lưu`), tính $\bar{G}_{\text{frame}}$ (lấy mẫu bước 4) rồi cache; nếu cùng frame thì dùng lại.
3. **Bước 3 (Tính ngưỡng động):** Tính `s_QP`, `s_content` → `θ_pixel`, `θ_flat`. *(Phải tính bước này trước thì Bước 4 mới có `θ_pixel` để lọc pixel và Bước 5 mới có `θ_flat` để kiểm tra phẳng).*
4. **Bước 4 (Sobel 3×3):** Tính `(Gx, Gy)` và chuẩn hóa `mag8 = (|Gx| + |Gy|) · 0,25 · 2^(8−B)`.
5. **Bước 5 (Kiểm tra khối phẳng `ḡ_CU < θ_flat`):** Nếu phẳng → chốt `C = {0, 1, 18, 50, 34}` rồi nhảy thẳng xuống Bước 8; nếu không → sang Bước 6.
6. **Bước 6 (2 khối nối tiếp — Lập histogram & tìm đỉnh):**
   - *Khối 6a ("Bỏ phiếu"):* Tạo 65 thùng phiếu `modeHist[2..66]`. Pixel có `mag8 ≤ θ_pixel` bị loại; pixel có `mag8 > θ_pixel` được quy đổi qua `kAngTable[17]` sang mode $m$ và cộng trọng số: `modeHist[m] += mag8`.
   - *Khối 6b ("Kiểm phiếu"):* Quét `2..66` tìm mode điểm cao nhất **`M*`** (trọng số `maxWeight`) và tính độ sắc nét **`R = maxWeight / totalGradient`**.
   - *Ví dụ:* `totalGradient = 1000`. Nếu `mode = 50` đạt `420` → `R = 0,42 ≥ 0,28` (biên dọc sắc nét → 3 góc). Nếu cao nhất chỉ đạt `180` → `R = 0,18 < 0,28` (vân rối → 5 góc).
7. **Bước 7 (Chọn 3 hay 5 góc theo `R ≥ 0,28`):** `R ≥ 0,28` → `{0, 1, M*, M* ± 1}`; `R < 0,28` → `{0, 1, M*, M* ± 1, M* ± 2}`.
8. **Bước 8 (Bước cuối — Hợp nhất & RDO):**
   - Hợp nhất tối đa **6 MPM** (trên Reference Line 0) vào `testModes` để không mất mode rẻ bit CABAC.
   - Bù từ `kFallbackModes` nếu chưa đủ `numModesForFullRD`.
   - Chạy **SATD → Full RDO** chỉ trên danh sách rút gọn.
   - **Tắt vòng tinh chỉnh mode lẻ lần 2** (`!m_pcEncCfg->getUseFastSobelIntra()`) vì Sobel đã chọn trực tiếp cả mode chẵn lẫn lẻ từ đầu.

### 4.4. Thực nghiệm vét cạn chứng minh ngưỡng `rSharpness = 0,28`
- **Cơ sở ban đầu:** `0,28` là hằng số heuristic (ảnh thật luôn có làm mượt cạnh và nhiễu nền nên 1 góc chiếm `≥ 28%` tổng năng lượng cả 65 góc đã là đỉnh áp đảo). Nếu chọn nhỏ quá (`0,10–0,15`) thì ép hầu hết xuống 3 góc làm tăng BD-Rate; nếu lớn quá (`0,45–0,60`) thì đẩy hết sang 5 góc làm mất tốc độ.
- **Kết quả vét cạn thực tế (`scripts/sweep_sobel_sharpness.py`, 2 chuỗi Class D `BQSquare` & `BasketballPass` × 4 QP `22, 27, 32, 37`, cô lập Sobel `--FastSobelIntra=1 --FastAIQTMT=0`):**

| Ngưỡng (`rSharpness`) | Avg ΔT (%) | Avg BD-Rate (%) | Avg BD-PSNR (dB) | Nhận xét |
| :---: | :---: | :---: | :---: | :--- |
| `0.15` | `+1.95%` | `+1.627%` | `-0.1267` | Cắt quá gắt → BD-Rate cao nhất |
| `0.20` | `+5.66%` | `+1.540%` | `-0.1178` | Tăng tốc cao nhưng BD-Rate còn cao |
| `0.25` | `+4.79%` | `+1.404%` | `-0.1090` | Cân bằng khá, BD-Rate vẫn cao hơn `0.28` |
| **`0.28`** | **`+3.87%`** | **`+1.222%`** | **`-0.0975`** | **Điểm gãy (Pareto knee): BD-Rate thấp nhất trong nhóm còn ΔT dương** |
| `0.32` | `-4.93%` | `+1.135%` | `-0.0914` | Mở rộng 5 mode quá nhiều → mất lợi thế tốc độ (âm) |
| `0.40` | `-10.62%` | `+1.147%` | `-0.0904` | Chậm hơn rõ rệt so với Anchor |

*(File dữ liệu: `data/sobel_sharpness_sweep.csv`; CLI mới: `--SobelSharpnessThresh`.)*

---

## Phần 5. Chi tiết Slide 8 & Slide 9 (Pipeline dữ liệu & Random Forest)

### 5.1. Giải thích Slide 8 (Pipeline dữ liệu sạch không rò rỉ)
- **Pipeline 7 bước:** `21 chuỗi extra_y4m` → `extract_dataset.py` (`VTM_DUMP_DATASET=1`) → `vvc_cu_dataset.csv` (`180.649` bản ghi thô) → `train_cu_model.py` (làm sạch còn `80.000` mẫu, `GroupShuffleSplit`, train RF) → `CuSplitPredictor.h` (`107,3 KB`) → `build.bat/CMake` → `benchmark_sobel.py + bd_rate.py`.
- **4 KPI:** `21 chuỗi` độc lập (0 trùng CTC & 4K); `80.000 mẫu` (cân bằng `20.000/QP`); tách `14 Train (54.824) / 3 Val (10.160) / 4 Test (15.016)` theo **tên chuỗi video** để chống **Data Leakage**; `16 đặc trưng` tính trong 1 lượt quét pixel (6 hình học/QP + 3 độ sáng + 4 biên + 3 cấu trúc 4 góc phần tư).

### 5.2. Giải thích Slide 9 & 4 chỉ số KPI
- **Biểu đồ `(a)`:** Top-8 đặc trưng quan trọng nhất: `std_val` (`28,4%`), `var_val` (`26,5%`), `total_grad` (`17,2%`), `quad_var` (`6,8%`), `qp` (`5,9%`).
- **Biểu đồ `(b)` (`Threshold Calibration`):** Đã kiểm chứng vẽ **đúng tỉ lệ tuyến tính** (trục Y từ `0–100%` không cắt gốc, trục X cách đều `0,50..0,85`), các điểm tại `τ = 0,60` khớp đúng `97,42%`, `82,70%`, `11,66%`.
- **Tại sao `Test Acc = 79,22%` (`@0,50`, sai ~20%) không làm BD-Rate tăng vọt trên 1%?**
  1. Encoder **không chạy ở `0,50`** mà chạy ở ngưỡng bất đối xứng **`τ = 0,60`** (chỉ dừng khi chắc chắn `≥ 60%`).
  2. Hai loại lỗi khác hẳn nhau: đoán nhầm `NO_SPLIT → SPLIT` gây **`0%` tổn hao BD-Rate**; chỉ đoán nhầm `SPLIT → NO_SPLIT` mới tăng BD-Rate — và ở `τ = 0,60`, `SPLIT Recall` đạt **`97,42%`** nên chỉ còn ~`2,6%–5%` khối ranh giới sát nút bị cắt nhầm.
  3. Toàn bộ Chroma, khối `64×64`/`128×128`, khối biên và các khối không dừng vẫn chạy full RDO chuẩn VTM.
- **Sự khác biệt giữa 4 KPI (đặc biệt KPI 2 vs KPI 3):**
  1. **`79,22%` (`Test Acc @0,50`, `AUC 0,8524`):** Đo trên tập **Test** ở ngưỡng mặc định `0,50` (sức mạnh gốc tổng thể).
  2. **`97,42%` (`Val SPLIT Recall @0,60`):** Hỏi cho **phe Cần Chia (`SPLIT`)** — *"Trong 100 khối thật sự cần chia, giữ lại được bao nhiêu?"* → `97,42` khối (bảo vệ chất lượng ảnh).
  3. **`82,70%` (`Val NO_SPLIT Precision @0,60`):** Hỏi cho **phe Dừng Sớm (`NO_SPLIT`)** — *"Trong 100 khối AI ra lệnh dừng (chiếm 11,66% nhánh), có bao nhiêu khối dừng đúng thật?"* → `82,70` khối (đo độ tin cậy của lệnh dừng).
  4. **`83,36%` (`Test NO_SPLIT Precision @0,60`, `Acc 79,31%`):** Chính là KPI 3 nhưng kiểm chứng lại trên **4 video Test mới hoàn toàn** để chứng minh không overfitting.

---

## Phần 6. Chi tiết Slide 10 (Tích hợp C++ Zero-Dependency & Cơ chế an toàn)

### 6.1. Lưu đồ bên trái (`EncCu::xCompressCU`)
1. **Bước 1:** Luôn chạy nhánh `NO_SPLIT` (Intra RDO) trước để có `bestCS` an toàn.
2. **Bước 2 (Kiểm tra 5 nhánh chia `QT → BT_H → BT_V → TT_H → TT_V`):**
   - Kiểm tra bật `FastAIQTMT=1`, là kênh **Luma**, và đã chấm điểm CU này chưa (`aiSplitEvaluated`).
   - Lượt 1 (`QT`, `aiSplitEvaluated == false`): kiểm tra `16 ≤ W, H ≤ 32` và nằm trọn trong ảnh → chạy `extractFeatures` + 12 cây **đúng 1 lần** → lưu vào `aiEarlyTerminateNoSplit` và bật `aiSplitEvaluated = true`.
   - Lượt 2–5 (`BT_H, BT_V, TT_H, TT_V`): dùng lại ngay kết quả đã lưu, không tính lại.
3. **Bước 3 & "Chia tiếp từ đoạn nào?":**
   - Nếu `P(NO_SPLIT) ≥ 0,60` hoặc `var == 0` → `continue` (bỏ qua chia).
   - Ngược lại, **"chia tiếp"** nghĩa là không `continue` nữa mà đi xuống **đệ quy RDO nhánh split ngay từ chính khối CU hiện tại** (ví dụ chặt `32×32` thành 4 khối `16×16` ở `QT`, rồi đệ quy `EncCu::xCompressCU` cho từng khối con; xong quay lại chặt `BT_H`, `BT_V`, `TT_H`, `TT_V`).

### 6.2. Thẻ trên bên phải — `CuSplitPredictor.h`
- **`107,3 KB` (`5.532` dòng) thuần C++ (zero-dependency):** 12 cây được xuất thành `if-else` thuần C++, biên dịch thành mã máy chạy mất **≤ 0,065%** thời gian CPU, không cần Python/PyTorch/ONNX.
- **Khớp Python 100% (500 mẫu):** Sai lệch xác suất tối đa `0,000002` (do `float` 32-bit vs `double` 64-bit) và **đồng thuận 100,00%** tại ngưỡng `τ = 0,60`.
- **`var_val == 0`:** Khối phẳng tuyệt đối dừng chia ngay lập tức.

### 6.3. Thẻ dưới bên phải — Ba chốt bảo vệ an toàn
1. **Bảo vệ `DualITree` & biên ảnh:** `isLuma(...)` giữ nguyên cây màu Chroma; `blk.x + blk.width <= lwidth && blk.y + blk.height <= lheight` không đụng khối chạm biên (vốn bắt buộc chia theo chuẩn VVC); khóa đúng miền `16 ≤ W, H ≤ 32`.
2. **Single-pass cache (`aiSplitEvaluated`):** Chống chạy lặp 5 lần trên cùng 1 CU qua 5 nhánh `QT/BT/TT`.
3. **Sửa 3 lỗi nền:** Sửa công thức `Gy` Sobel (`rowP1 - rowM1`); kẹp `var_val ≥ 0` chống `NaN` khi `sqrt()` số âm li ti do sai số dấu phẩy động; sửa kiểm tra thư mục trên Windows.

---

## Phần 7. Danh sách các tệp đã tạo / cập nhật trong phiên
- Kịch bản thuyết trình mới: `document/thesis/KICH_BAN_THUYET_TRINH.md`
- Từ điển thuật ngữ (Markdown & PDF): `document/guides/TU_DIEN_THUAT_NGU_DO_AN.md`, `document/guides/TU_DIEN_THUAT_NGU_DO_AN.pdf`
- Thêm cờ `--SobelSharpnessThresh` & script vét cạn: `source/Lib/EncoderLib/EncCfg.h`, `source/App/EncoderApp/EncAppCfg.h`, `source/App/EncoderApp/EncAppCfg.cpp`, `source/App/EncoderApp/EncApp.cpp`, `source/Lib/EncoderLib/IntraSearch.cpp`, `scripts/sweep_sobel_sharpness.py`, `data/sobel_sharpness_sweep.csv`
- Tài liệu tổng hợp chi tiết này: `document/guides/TONG_HOP_HOI_DAP_PHIEN_LAM_VIEC.md`
