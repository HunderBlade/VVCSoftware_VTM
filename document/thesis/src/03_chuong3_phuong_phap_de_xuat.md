# CHƯƠNG 3. PHƯƠNG PHÁP ĐỀ XUẤT

## 3.1. Kiến trúc tổng thể framework lai và điều khiển runtime

Để giải quyết đồng thời hai nút thắt tính toán của bộ mã hóa VVC All-Intra mà vẫn giữ nguyên tính tương thích chuẩn với bộ giải mã `DecoderApp`, đồ án thiết kế một framework lai hai tầng được tích hợp trực tiếp vào phần mềm tham chiếu **VTM 23.0** (Hình 3.1).

![Hình 3.1: Kiến trúc framework mã hóa intra nhanh kết hợp Sobel gradient và Random Forest trong VTM 23.0](figures/fig1_architecture.png)

Luồng xử lý của framework gồm hai giai đoạn phối hợp trong quá trình tìm kiếm RDO:

- **Tầng 1 — Module cắt tỉa chế độ Intra bằng Sobel (`IntraSearch.cpp`):** Khi VTM đánh giá dự đoán luma cho một khối PU, thay vì quét Hadamard SATD toàn bộ 67 chế độ qua 2 vòng, module thực hiện phân tích biên Sobel 3×3 thích ứng bit-depth và nội dung khung hình, ánh xạ vào bảng góc VVC chuẩn để giữ lại tập ứng viên tinh gọn, luôn hợp nhất tối đa 6 Most Probable Modes (MPM) và bỏ qua vòng tinh chỉnh mode lẻ thứ hai.
- **Tầng 2 — Module dừng sớm phân hoạch QTMT bằng Random Forest (`EncCu.cpp` + `CuSplitPredictor.h`):** Sau khi nhánh `NO_SPLIT` được đánh giá xong trên một khối Luma kích thước `16×16` đến `32×32` nằm trọn trong biên ảnh, bộ trích xuất đặc trưng tính 16 đặc trưng nhẹ trong một lượt quét pixel và đưa qua tập hợp 12 cây Random Forest nhị phân. Nếu xác suất `P(NO_SPLIT) ≥ τ` (mặc định `τ = 0,60`) hoặc khối phẳng tuyệt đối (`var_val == 0`), toàn bộ các nhánh chia `QT`, `BT_H`, `BT_V`, `TT_H`, `TT_V` tiếp theo được bỏ qua.

Cả hai module được điều khiển độc lập ngay tại runtime thông qua ba tham số dòng lệnh mới đăng ký trong `EncAppCfg` / `EncCfg`:
- `--FastSobelIntra=1|0` (mặc định `1`): bật/tắt module Sobel Fast Intra.
- `--FastAIQTMT=1|0` (mặc định `1`): bật/tắt module AI Random Forest QTMT.
- `--FastAIQTMTThresh=<float>` (mặc định `0,60`): ngưỡng xác suất dừng sớm `τ` cho `NO_SPLIT`.

Nhờ kiến trúc hợp nhất này, chỉ cần biên dịch **một tệp thực thi `EncoderApp` duy nhất** để chạy cả bốn cấu hình thử nghiệm: **Anchor** (`0/0`), **Sobel-only** (`1/0`), **AI-only** (`0/1`) và **Hybrid** (`1/1`). Khi đặt cả hai cờ nhị phân về `0`, toàn bộ các hook mới đều được bỏ qua và bộ mã hóa xuất ra bitstream trùng khớp từng bit với VTM 23.0 gốc.

## 3.2. Module 1: Sobel Intra Mode Pruning thích ứng bit-depth và nội dung

Module được cài đặt trong hai hàm `mapEdgeVectorToVvcIntraMode` và `deriveSobelIntraModes`, tích hợp vào `IntraSearch::estIntraPredLumaQT` tại tệp `source/Lib/EncoderLib/IntraSearch.cpp`. Hình 3.2 trình bày lưu đồ chi tiết của module này.

![Hình 3.2: Lưu đồ thuật toán rút gọn chế độ Intra dựa trên Sobel thích ứng](figures/f3_2_sobel_flow.png)

### 3.2.1. Toán tử Sobel 3×3 và chuẩn hóa thang 10-bit

Tại mỗi điểm ảnh bên trong `(x, y)` của khối Luma gốc có kích thước `W × H` (với `W ≥ 4, H ≥ 4`, biên được kẹp chỉ số an toàn `clamp`), đáp ứng Sobel theo hai phương ngang và dọc được tính bằng phép cộng trừ số nguyên:

```eq (3.1)
G_x(x,y) = (I_{y-1,x+1} − I_{y-1,x-1}) + 2·(I_{y,x+1} − I_{y,x-1}) + (I_{y+1,x+1} − I_{y+1,x-1})
```

```eq (3.2)
G_y(x,y) = (I_{y+1,x-1} − I_{y-1,x-1}) + 2·(I_{y+1,x} − I_{y-1,x}) + (I_{y+1,x+1} − I_{y-1,x+1})
```

Do VTM 23.0 chạy mặc định ở `InternalBitDepth = 10` (dải giá trị `[0, 1023]`) và tổng trọng số dương của mặt nạ Sobel là `1 + 2 + 1 = 4`, độ lớn gradient cần được quy đổi về thang 8-bit tương đương trước khi so sánh với ngưỡng:

```eq (3.3)
s_bd = 1 / 2^(B − 8) ,    s_sobel = 0,25 · s_bd ,    mag8(x,y) = ( |G_x(x,y)| + |G_y(x,y)| ) · s_sobel
```

Trong đó `B` là internal bit-depth lấy từ `sps.getBitDepth(ChannelType::LUMA)`. Với `B = 10`, `s_bd = 0,25` và `s_sobel = 0,0625`; với `B = 8`, `s_bd = 1,0` và `s_sobel = 0,25`. Nhờ vậy, các ngưỡng phân loại biên giữ nguyên ý nghĩa vật lý bất kể đầu vào là 8-bit hay 10-bit.

### 3.2.2. Bộ đệm gradient mức khung hình theo POC và ngưỡng động

Để tránh việc dùng ngưỡng cứng gây cắt tỉa quá mức trên khung hình giàu kết cấu hoặc thiếu ổn định ở QP cao, module tự điều chỉnh hai ngưỡng động theo `QP` và độ phức tạp trung bình toàn khung hình `G_frame_avg`.

Khi `IntraSearch::estIntraPredLumaQT` xử lý một khung hình mới (`cs.picture->poc != m_sobelCachedPoc`), encoder cập nhật `m_sobelCachedPoc` và lấy mẫu thưa toàn ảnh gốc với bước nhảy `4 × 4` để tính `G_frame_avg` (lưu vào biến thành viên `m_sobelFrameAvgGrad` của đối tượng `IntraSearch`, thay cho biến `static` toàn cục để đảm bảo an toàn luồng):

```eq (3.4)
s_QP = clip( 1,0 + (QP − 22) / 32,0 , 0,7 , 1,8 ) ,    s_content = clip( G_frame_avg / 10,0 , 0,5 , 2,5 )
```

```eq (3.5)
θ_pixel = max( 2,0 , 3,0 · s_content ) ,    θ_flat = 3,5 · s_QP · s_content
```

Gọi `g_CU_avg` là trung bình `mag8(x,y)` trên toàn khối CU. Nếu `g_CU_avg < θ_flat`, khối được phân loại là **khối phẳng (flat block)** và tập ứng viên RMD được rút gọn ngay về 5 chế độ cơ bản: `{0 (Planar), 1 (DC), 18 (Hor), 50 (Ver), 34 (Dia)}`.

### 3.2.3. Ánh xạ chính xác qua bảng góc VVC chuẩn `kAngTable[17]`

Nếu `g_CU_avg ≥ θ_flat`, mọi điểm ảnh có `mag8(x,y) > θ_pixel` được xem là điểm ảnh biên có ý nghĩa và đóng góp trọng số `mag8(x,y)` vào biểu đồ hướng 65 chế độ góc (`mode 2..66`). Thay vì dùng hàm lượng giác `atan2` chậm và chia đều góc tuyến tính, hàm `mapEdgeVectorToVvcIntraMode` lấy vector hướng cạnh `(dx, dy) = (−G_y, G_x)` và so sánh trực tiếp độ dốc chuẩn hóa `× 32` với nửa bảng góc chính thức của VVC:

```eq (3.6)
K_ang = { 0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 23, 26, 29, 32 }
```

- Nếu `|dx| ≥ |dy|` (biên gần phương ngang quanh `HOR_IDX = 18`): tính `slope = (dy / dx) · 32`, tìm chỉ số `k ∈ [0..16]` sao cho `K_ang[k]` gần `|slope|` nhất, suy ra chế độ `18 + k` (nếu `slope ≥ 0`) hoặc `18 − k` (nếu `slope < 0`).
- Ngược lại (`|dy| > |dx|`, biên gần phương dọc quanh `VER_IDX = 50`): tính `slope = (dx / dy) · 32`, tìm `k` gần `|slope|` nhất, suy ra chế độ `50 − k` (nếu `slope ≥ 0`) hoặc `50 + k` (nếu `slope < 0`), rồi kẹp kết quả trong `[2, 66]`.

Sau khi quét hết khối, chế độ góc có tổng trọng số lớn nhất là `M* = argmax_{m∈[2..66]} w_m`, với tỉ số độ sắc nét `R = w_{M*} / Σ mag8`. Nếu `R ≥ 0,28` (biên đơn hướng sắc nét), tập ứng viên là `{0, 1, M*, M* − 1, M* + 1}`; ngược lại (`R < 0,28`, kết cấu đa hướng), tập ứng viên mở rộng thành `{0, 1, M*, M* ± 1, M* ± 2}` (kèm kiểm tra biên hợp lệ `2 ≤ m ≤ 66`).

### 3.2.4. Bảo toàn MPM và loại bỏ vòng lặp SATD lẻ

Trong `IntraSearch::estIntraPredLumaQT`, sau khi `deriveSobelIntraModes` trả về danh sách `testModes`, hệ thống luôn thực hiện ba bước bảo đảm chất lượng và tính đúng đắn:

1. **Hợp nhất MPM:** Gọi `PU::getIntraMPMs(pu, mpmList)` để lấy tối đa 6 Most Probable Modes trên Reference Line 0 và thêm các chế độ chưa có vào `testModes`. Điều này bảo đảm bộ mã hóa không bao giờ đánh mất chế độ có chi phí báo hiệu CABAC thấp nhất.
2. **Đệm dự phòng (Fallback padding):** Nếu số lượng chế độ trong `testModes` vẫn nhỏ hơn `numModesForFullRD`, bổ sung lần lượt từ danh sách cố định `{0, 1, 18, 50, 34, 2, 66, 10, 26, 42, 58}` cho đủ số lượng cần thiết.
3. **Bỏ qua lượt mở rộng mode lẻ thứ hai:** Do tập `testModes` đã chứa trực tiếp các chế độ lân cận `±1` và MPM, khi `FastSobelIntra = 1`, vòng lặp tinh chỉnh odd-mode Hadamard SATD lần 2 của VTM được bỏ qua hoàn toàn.

Thuật toán 3.1 tóm tắt quy trình thực thi của Module 1.

```text
Thuật toán 3.1: Rút gọn chế độ Intra bằng Sobel thích ứng bit-depth và nội dung
Đầu vào: Khối Luma orgBuf (W × H), QP, InternalBitDepth B, số thứ tự ảnh POC
Đầu ra:  Tập ứng viên RMD rút gọn testModes

1:  Nếu POC ≠ m_sobelCachedPoc thì cập nhật m_sobelCachedPoc ← POC và tính m_sobelFrameAvgGrad
2:  Tính s_bd, s_sobel, s_QP, s_content, θ_pixel, θ_flat theo (3.3)–(3.5)
3:  testModes ← {0 (Planar), 1 (DC)}
4:  Quét khối W × H tính G_x, G_y, mag8(x,y) và tổng gradient totalGradient
5:  Nếu totalGradient / (W · H) < θ_flat thì:
6:      Thêm {18 (Hor), 50 (Ver), 34 (Dia)} vào testModes
7:  Ngược lại:
8:      Với mỗi điểm ảnh có mag8(x,y) > θ_pixel:
9:          m ← mapEdgeVectorToVvcIntraMode(G_x, G_y) qua bảng K_ang[17]
10:         modeHist[m] ← modeHist[m] + mag8(x,y)
11:     M* ← argmax_{m∈[2..66]} modeHist[m];  R ← modeHist[M*] / totalGradient
12:     Offsets ← {0, -1, +1} nếu R ≥ 0,28 ngược lại {0, -1, +1, -2, +2}
13:     Với mỗi offset trong Offsets: nếu 2 ≤ M* + offset ≤ 66 thì thêm vào testModes
14: Lấy 6 MPM từ PU::getIntraMPMs(pu, mpmList) và hợp nhất vào testModes
15: Nếu |testModes| < numModesForFullRD thì đệm từ {0,1,18,50,34,2,66,10,26,42,58}
16: Tính chi phí SATD trên testModes, bỏ qua vòng tinh chỉnh mode lẻ, chuyển sang Full RDO
```

## 3.3. Module 2: Random Forest QTMT Early Termination đa QP

Module 2 hướng tới giảm số lần đệ quy chia khối QT/BT/TT trong `EncCu::xCompressCU` trên miền sub-CTU trung gian (`16×16`, `16×32`, `32×16`, `32×32`), nơi chi phí tìm kiếm MTT tập trung cao nhất.

### 3.3.1. Pipeline thu thập dữ liệu sạch và tách tập không rò rỉ (Track A)

Để bảo đảm mô hình học máy phản ánh đúng phân bố tự nhiên của dữ liệu video và **tuyệt đối không xảy ra rò rỉ dữ liệu (data leakage)** sang các tập kiểm thử chuẩn, đồ án xây dựng pipeline tự động hoàn toàn tách biệt (Hình 3.3):

![Hình 3.3: Pipeline tự động hóa từ trích xuất dữ liệu CU đến huấn luyện, sinh mã C++ và benchmark](figures/f3_3_data_pipeline.png)

- **Nguồn dữ liệu huấn luyện độc lập:** Thu thập từ **21 chuỗi video Y4M (`extra_y4m`)** nằm hoàn toàn ngoài 18 chuỗi JVET CTC, 2 chuỗi UHD 4K Xiph và 34 chuỗi benchmark chuẩn.
- **Trích xuất chuẩn Anchor (`scripts/extract_dataset.py`):** Chạy `EncoderApp` ở chế độ Anchor (`--FastSobelIntra=0 --FastAIQTMT=0`) với cờ biên dịch `VTM_DUMP_DATASET=1` tại `FrameSkip = 60` (tránh frame mở đầu đen/trùng lặp) qua đủ 4 mức `QP ∈ {22, 27, 32, 37}`, thu được **180.649 bản ghi CU thô** (`vvc_cu_dataset_clean.csv`).
- **Làm sạch và cân bằng 4 mức QP (`scripts/train_cu_model.py`):** Loại bỏ **2.188 dòng** metadata hoặc ngoài miền kích thước `16/32` (0 mẫu lỗi pixel âm), sau đó lấy mẫu ngẫu nhiên phân tầng đúng **20.000 mẫu cho mỗi mức QP**, tạo thành tập dữ liệu sạch gồm **80.000 mẫu** cân bằng đều theo QP và giữ nguyên tỉ lệ lớp tự nhiên (`NO_SPLIT` vs `SPLIT`).
- **Tách tập theo chuỗi (`GroupShuffleSplit` theo `seq_name`):** Toàn bộ 21 chuỗi được chia theo từng chuỗi (không chia cắt các khối trong cùng một video giữa train và test):
  - **Tập Train (14 chuỗi — 54.824 mẫu):** `Claire`, `Coastguard`, `Container`, `Flower`, `Football`, `Grandma`, `HallMonitor`, `Ice`, `MotherDaughter`, `News`, `Paris`, `Silent`, `Stefan`, `Tempete`.
  - **Tập Validation (3 chuỗi — 10.160 mẫu):** `Garden`, `Husky`, `SignIrene` — dùng để hiệu chỉnh ngưỡng xác suất `τ`.
  - **Tập Held-out Test (4 chuỗi — 15.016 mẫu):** `Akiyo`, `Bowing`, `Deadline`, `Pamphlet` (gồm `9.885` mẫu `SPLIT` và `5.131` mẫu `NO_SPLIT`, tỉ lệ baseline đa số `65,83%`).

### 3.3.2. Thiết kế 16 đặc trưng nhẹ trong một lượt quét pixel

Hàm `CuPredictor::extractFeatures` trong `CuSplitPredictor.h` tính toán 16 đặc trưng không gian và thống kê cho mỗi khối Luma `W × H` chỉ bằng **một vòng lặp duy nhất** qua các điểm ảnh 16-bit (`int16_t`), không dùng phép tính dấu phẩy động phức tạp bên trong vòng lặp. Bảng 3.1 mô tả chi tiết 16 đặc trưng này.

**Bảng 3.1: Danh sách 16 đặc trưng đầu vào của mô hình Random Forest QTMT**

| Nhóm | STT | Tên đặc trưng | Công thức / Ý nghĩa |
| :--- | :---: | :--- | :--- |
| Hình học & QP | 1–2 | `width`, `height` | Chiều rộng `W` và chiều cao `H` của khối CU (`16` hoặc `32`) |
| | 3 | `qp` | Tham số lượng tử hóa `QP` hiện tại của lát cắt |
| | 4–5 | `log2_w`, `log2_h` | `log2(W)` và `log2(H)` |
| | 6 | `aspect_ratio` | Tỉ lệ khung hình `W / H` (`0,5`, `1,0`, hoặc `2,0`) |
| Thống kê độ sáng | 7 | `mean_val` | Giá trị độ sáng trung bình `μ` của khối |
| | 8 | `var_val` | Phương sai độ sáng `σ^2 = max(0, E[I^2] − μ^2)` |
| | 9 | `std_val` | Độ lệch chuẩn độ sáng `σ = sqrt(var_val)` |
| Gradient định hướng | 10–11 | `mean_gx`, `mean_gy` | Trung bình sai phân ngang `|I(x,y) − I(x+1,y)|` và dọc `|I(x,y) − I(x,y+1)|` |
| | 12 | `grad_ratio` | Tỉ lệ định hướng `(mean_gx + 10^-4) / (mean_gy + 10^-4)` |
| | 13 | `total_grad` | Tổng năng lượng biên `mean_gx + mean_gy` |
| Bất đối xứng 4 góc phần tư | 14 | `diff_horz` | Chênh lệch trung bình sáng giữa nửa trên và nửa dưới `|μ_top − μ_bot|` |
| | 15 | `diff_vert` | Chênh lệch trung bình sáng giữa nửa trái và nửa phải `|μ_left − μ_right|` |
| | 16 | `quad_var` | Phương sai của giá trị trung bình 4 góc phần tư `Q1, Q2, Q3, Q4` |

### 3.3.3. Huấn luyện mô hình, phân tích tầm quan trọng đặc trưng và hiệu chỉnh ngưỡng `τ`

Sử dụng thư viện `scikit-learn`, đồ án huấn luyện hai mô hình trên tập Train 54.824 mẫu:
1. **Mô hình chính được nhúng dừng sớm (`RandomForestClassifier` nhị phân `NO_SPLIT` vs `SPLIT`):** Gồm **12 cây**, giới hạn độ sâu `max_depth = 6`, tối thiểu `min_samples_leaf = 30`. Trên tập Held-out Test 15.016 mẫu tại ngưỡng mặc định `0,50`, mô hình đạt **Accuracy 79,22%** (vượt xa baseline đa số `65,83%`) và **AUC-ROC = 0,8524**.
2. **Mô hình bổ trợ (`DecisionTreeClassifier` 6 lớp, `max_depth = 7`):** Đạt Accuracy 43,97% cho 6 nhãn QTMT, được xuất kèm hàm `predictSplitMode` trong header để sẵn sàng cho hướng phát triển tỉa nhánh theo hướng ở giai đoạn sau.

Hình 3.4(a) biểu diễn 8 đặc trưng có tầm quan trọng cao nhất trong mô hình Random Forest 12 cây: `std_val` (**0,2844**), `var_val` (**0,2649**) và `total_grad` (**0,1721**) đóng vai trò chủ đạo (tổng cộng hơn 72%), tiếp theo là `quad_var` (**0,0680**), `qp` (**0,0587** — khẳng định tầm quan trọng của việc huấn luyện cân bằng 4 mức QP), `mean_gx` (**0,0572**), `mean_gy` (**0,0260**) và `grad_ratio` (**0,0213**).

![Hình 3.4: Phân tích Random Forest: (a) Top-8 đặc trưng quan trọng nhất và (b) hiệu chỉnh ngưỡng bất đối xứng trên tập Validation](figures/fig2_rf_analysis.png)

Để kiểm soát chặt chẽ sai số BD-Rate do dừng sớm nhầm các khối phức tạp, đồ án thực hiện quét ngưỡng xác suất bất đối xứng `τ ∈ [0,50..0,85]` trên tập **Validation (10.160 mẫu)** (Bảng 3.2 và Hình 3.4(b)).

**Bảng 3.2: Kết quả hiệu chỉnh ngưỡng xác suất bất đối xứng trên tập Validation (`N_val = 10.160`, tách theo chuỗi)**

| Ngưỡng `τ` | `SPLIT` Recall (%) | `NO_SPLIT` Precision (%) | `NO_SPLIT` Recall (%) | Tỉ lệ dự đoán `NO_SPLIT` (%) |
| :---: | :---: | :---: | :---: | :---: |
| 0,50 | 95,67 | 77,17 | 52,65 | 14,83 |
| 0,55 | 96,54 | 79,48 | 48,21 | 13,19 |
| **0,60\*** | **97,42** | **82,70** | **44,36** | **11,66** |
| 0,65 | 98,58 | 88,46 | 39,20 | 9,64 |
| 0,70 | 99,17 | 91,89 | 33,86 | 8,01 |
| 0,75 | 99,35 | 92,58 | 29,38 | 6,90 |
| 0,80 | 99,46 | 93,05 | 26,08 | 6,09 |
| 0,85 | 99,77 | 96,15 | 20,33 | 4,60 |

*\*Điểm vận hành được chọn mặc định (`NO_SPLIT_PROB_THRESHOLD = 0,60`).*

Việc nâng ngưỡng từ `0,50` lên **`τ = 0,60`** giúp nâng `SPLIT Recall` trên Validation từ `95,67%` lên **`97,42%`** và nâng `NO_SPLIT Precision` từ `77,17%` lên **`82,70%`**, trong khi vẫn giữ tỉ lệ cắt nhánh `NO_SPLIT` đạt `11,66%`. Khi đánh giá lại ngưỡng `τ = 0,60` trên tập **Held-out Test (15.016 mẫu)**, mô hình đạt **Accuracy 79,31%**, **SPLIT Recall 94,89%**, và đối với lớp `NO_SPLIT`: **Precision 83,36%**, **Recall 49,29%**, **F1-score 61,95%**.

### 3.3.4. Sinh mã C++ độc lập, bảo vệ Dual-Tree và cơ chế Single-Pass Cache

Hàm `generate_cpp_header` trong `train_cu_model.py` biên dịch toàn bộ 12 cây Random Forest (`predictNoSplitTree_0..11`) thành các câu lệnh `if-else` thuần C++ trong tệp header duy nhất `source/Lib/EncoderLib/CuSplitPredictor.h` (dung lượng `107.323 B`, `5.532` dòng). Kiểm chứng chéo giữa đầu ra của `CuSplitPredictor.h` (C++) và mô hình `cu_early_split_model.joblib` (Python) trên 500 mẫu ngẫu nhiên cho thấy sai lệch xác suất lớn nhất chỉ là `0,000002` và **độ đồng thuận tại ngưỡng `0,60` đạt 100,00%**.

Khi tích hợp vào `EncCu::xCompressCU` (Hình 3.5), ba cơ chế an toàn được áp dụng nghiêm ngặt:

![Hình 3.5: Lưu đồ tích hợp dừng sớm AI Random Forest trong EncCu::xCompressCU](figures/f3_4_enccu_flow.png)

1. **Bảo vệ Dual-Tree và biên ảnh:** Chỉ kích hoạt suy luận khi `isLuma(partitioner.chType)` đúng, `16 ≤ width, height ≤ 32`, và khối nằm trọn trong biên ảnh (`blk.x + blk.width <= picture->lwidth()` và `blk.y + blk.height <= picture->lheight()`). Các khối biên bắt buộc chia theo chuẩn VVC và cây Chroma độc lập (`DualITree = 1`) được giữ nguyên vẹn.
2. **Đánh giá điều kiện tiền đề:** Chỉ dừng sớm sau khi nhánh `NO_SPLIT` đã chạy xong hợp lệ (`bestCS->cost != MAX_DOUBLE && !bestCS->cus.empty()`).
3. **Single-pass cache (`aiSplitEvaluated` / `aiEarlyTerminateNoSplit`):** Trong `xCompressCU`, vòng lặp thử chế độ duyệt qua tối đa 5 nhánh chia (`QT`, `BT_H`, `BT_V`, `TT_H`, `TT_V`) trên cùng một khối CU. Biến cờ `aiSplitEvaluated` bảo đảm việc trích xuất 16 đặc trưng và suy luận 12 cây chỉ chạy **đúng 1 lần cho mỗi CU**; các nhánh chia tiếp theo đọc trực tiếp kết quả từ `aiEarlyTerminateNoSplit` và nhảy qua bằng `continue;`.
