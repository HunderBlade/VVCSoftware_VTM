# TỪ ĐIỂN THUẬT NGỮ, KÝ HIỆU & BIẾN SỐ TRONG ĐỒ ÁN VVC/VTM 23.0

Tài liệu tổng hợp toàn bộ thuật ngữ chuyên ngành, ký hiệu toán học, tên biến trong mã nguồn C++/Python và các chỉ số đánh giá được sử dụng trong đồ án **"Tối ưu hóa độ phức tạp tính toán bộ mã hóa video VVC/H.266 (VTM 23.0) All-Intra dựa trên phân tích biên Sobel thích ứng và Random Forest"**.

---

## 1. Khái niệm nền tảng VVC / H.266 & Nén video

| Thuật ngữ / Ký hiệu | Tên đầy đủ / Ý nghĩa | Giải thích đơn giản trong đồ án |
| :--- | :--- | :--- |
| **VVC / H.266** | Versatile Video Coding | Chuẩn nén video thế hệ mới nhất, giảm ~30–50% dung lượng so với HEVC nhưng chậm hơn 8–10 lần. |
| **VTM 23.0** | VVC Test Model 23.0 | Phần mềm mã hóa/giải mã tham chiếu chuẩn của VVC (đã bật sẵn 7 công cụ tăng tốc mặc định). |
| **CTU** | Coding Tree Unit | Khối cây mã hóa gốc kích thước lớn nhất (`128×128` pixel) trước khi chia nhỏ. |
| **CU** | Coding Unit | Khối đơn vị mã hóa con được cắt ra từ CTU (ví dụ `64×64`, `32×32`, `16×16`, `16×32`, `8×8`...). |
| **QTMT** | Quadtree plus Multi-Type Tree | Cấu trúc chia khối của VVC gồm 6 lựa chọn: `NO_SPLIT` (giữ nguyên), `QT` (chia 4 vuông), `BT_H`/`BT_V` (chia 2 ngang/dọc), `TT_H`/`TT_V` (chia 3 ngang/dọc). |
| **All-Intra (AI)** | Mã hóa nội khung toàn bộ | Mọi khung hình được nén độc lập như ảnh tĩnh, không tham chiếu sang khung hình khác. |
| **Inter-frame** | Mã hóa liên khung hình | Dự đoán khối dựa vào các khung hình trước/sau (cấu hình `RA`, `LDB`, `LDP`) bằng vector chuyển động (MV). |
| **DualITree** | Dual Intra Tree (`DualITree=1`) | Trong All-Intra, kênh sáng (**Luma**) và kênh màu (**Chroma**) có hai cây chia khối riêng biệt. |
| **Luma / Chroma** | Kênh độ sáng ($Y$) / Kênh màu ($Cb, Cr$) | Luma chứa thông tin chi tiết sáng tối; Chroma chứa màu sắc. Đồ án chỉ can thiệp lên **Luma**, giữ nguyên Chroma. |
| **QP** | Quantization Parameter | Tham số lượng tử hóa quyết định độ nén mạnh/nhẹ. Chuẩn thử nghiệm dùng 4 mức: **`22, 27, 32, 37`** (QP càng cao nén càng mạnh, ảnh càng mờ). |
| **Bit-depth ($B$)** | Độ sâu bit điểm ảnh | Số bit biểu diễn 1 pixel: `8-bit` (`0..255`) hoặc `10-bit` (`0..1023`). Cấu hình chuẩn CTC dùng `10-bit`. |
| **POC** | Picture Order Count | Số thứ tự hiển thị của từng khung hình (`0, 1, 2, ...`), dùng để nhận biết khi encoder chuyển sang frame mới. |
| **Class A, B, C, D, E, CIF, QCIF** | Nhóm độ phân giải video | Phân loại kích thước khung hình theo chuẩn JVET: `Class A` (2560×1600), `Class B` (1080p), `Class C` (832×480), `Class D` (416×240), `Class E` (720p), `CIF` (352×288), `QCIF` (176×144). |

---

## 2. Dự đoán Intra & Bộ lọc Sobel (`IntraSearch.cpp`)

### 2.1. Các khái niệm Intra VVC
| Thuật ngữ / Ký hiệu | Ý nghĩa | Giải thích đơn giản |
| :--- | :--- | :--- |
| **67 Intra Modes** | 67 chế độ dự đoán nội khung | Gồm `0` (Planar - chuyển màu mượt), `1` (DC - trung bình phẳng) và `2..66` (65 hướng góc; trong đó `18` = Ngang `HOR_IDX`, `34` = Chéo `DIA_IDX`, `50` = Dọc `VER_IDX`). |
| **MPM** | Most Probable Modes | **6 chế độ** có xác suất xuất hiện cao nhất suy từ các khối lân cận (trên, trái); tốn rất ít bit khi mã hóa CABAC. |
| **Reference Line 0** | Đường tham chiếu số 0 | Hàng/cột pixel hàng xóm nằm sát mép khối CU nhất dùng để dự đoán vào bên trong khối. |
| **SATD** | Sum of Absolute Transformed Differences | Bước chấm điểm thô nhanh (dùng biến đổi Hadamard) để lọc bớt mode trước khi chạy Full RDO. |
| **Full RDO** | Rate-Distortion Optimization | Bước chấm điểm chính xác nhất ($J = D + \lambda \cdot R$) để chọn 1 mode tối ưu cuối cùng. |
| **Vòng quét mode lẻ 2** | Second round SATD | Lượt SATD thứ hai ở VTM gốc để thử thêm các góc lẻ `±1`. Đồ án tắt vòng này khi bật Sobel để thu tốc độ thực tế. |

### 2.2. Biến & công thức Sobel trong mã nguồn
| Tên biến / Ký hiệu | Công thức / Giá trị | Vai trò |
| :--- | :--- | :--- |
| **$G_x, G_y$** | Mặt nạ Sobel $3\times 3$ | Độ dốc độ sáng theo chiều ngang ($G_x$) và chiều dọc ($G_y$) tại từng pixel. |
| **`bdScale`** | `1.0 / (1 << (B - 8))` | Hệ số đưa chênh lệch pixel từ `10-bit` (`B=10` → chia 4) về tương đương `8-bit`. |
| **`sobelScale`** | `bdScale * 0.25` | Kết hợp chia 4 của tổng trọng số Sobel `[1, 2, 1]` để chuẩn hóa về thang 8-bit. |
| **`mag8`** | `(\|Gx\| + \|Gy\|) * sobelScale` | Độ lớn gradient của 1 pixel trên thang `8-bit` chuẩn. |
| **`frameAvgGrad` ($\bar{G}_{\text{frame}}$)** | Trung bình `mag8` toàn khung hình | Đo độ phức tạp chung của cả bức ảnh (lấy mẫu bước 4 cho nhanh). |
| **`m_sobelCachedPoc`** | Biến thành viên của `IntraSearch` | Lưu `POC` vừa tính $\bar{G}_{\text{frame}}$, giúp chỉ tính 1 lần/khung hình và an toàn đa luồng. |
| **`sQp`** | `clamp(1.0 + (qp - 22.0)/32.0, 0.7, 1.8)` | Hệ số giãn ngưỡng theo mức nén: QP cao → `sQp` lớn → nới lỏng ngưỡng để cắt nhiều hơn. |
| **`sContent`** | `clamp(frameAvgGrad / 10.0, 0.5, 2.5)` | Hệ số giãn ngưỡng theo độ rối của ảnh: ảnh càng rối/nhiễu → `sContent` càng lớn để lọc nhiễu nền. |
| **`thPixel` ($\theta_{\text{pixel}}$)** | `max(2.0, 3.0 * sContent)` | Ngưỡng lọc pixel: chỉ pixel có `mag8 > thPixel` mới được bỏ phiếu vào histogram hướng. |
| **`thFlat` ($\theta_{\text{flat}}$)** | `3.5 * sQp * sContent` | Ngưỡng khối phẳng: nếu gradient TB của khối `< thFlat` → kết luận khối phẳng, chỉ giữ `{0, 1, 18, 50, 34}`. |
| **`kAngTable[17]`** | `{0,1,2,3,4,6,8,10,12,14,16,18,20,23,26,29,32}` | Bảng độ dốc phi tuyến chuẩn VVC (bước `1/32`), giúp ánh xạ đúng góc hơn và nhanh hơn `atan2()`. |
| **`modeHist[2..66]`** | `modeHist[m] += mag8` | Biểu đồ (65 thùng phiếu) cộng dồn trọng số `mag8` theo từng hướng góc VVC. |
| **`M*` (`bestAngularMode`)** | `argmax(modeHist[m])` | Mode góc có tổng trọng số `maxWeight` ($w_{M^*}$) lớn nhất trong khối. |
| **`rSharpness` ($R$)** | `maxWeight / totalGradient` | Đo độ tập trung của hướng cạnh. `R ≥ 0.28` (cạnh sắc nét) → lấy **3 góc** `{M*, M*±1}`; `R < 0.28` (vân rối) → lấy **5 góc** `{M*, M*±1, M*±2}`. |
| **`kFallbackModes`** | `{0,1,18,50,34,2,66,10,26,42,58}` | Danh sách mode dự phòng chèn thêm nếu sau khi gộp MPM vẫn chưa đủ số lượng cho RDO. |

---

## 3. Mô hình Random Forest & 16 Đặc trưng (`EncCu.cpp`, `CuSplitPredictor.h`)

### 3.1. Mô hình, Ngưỡng & Cơ chế an toàn
| Thuật ngữ / Biến | Giá trị / Ý nghĩa | Giải thích đơn giản |
| :--- | :--- | :--- |
| **Random Forest** | 12 cây, `max_depth=6`, `min_samples_leaf=30` | Mô hình gồm 12 cây quyết định bỏ phiếu trung bình xác suất `P(NO_SPLIT)` cho khối Luma `16×16`–`32×32`. |
| **`CuSplitPredictor.h`** | `107.3 KB` (`5.532` dòng C++) | File header xuất thẳng 12 cây thành `if-else` thuần C++, không cần Python/PyTorch khi chạy. |
| **`GroupShuffleSplit`** | Tách theo tên chuỗi (`14 / 3 / 4`) | Chia Train/Val/Test theo từng video để chống **Data Leakage** (rò rỉ dữ liệu). |
| **$\tau$ (`FastAIQTMTThresh`)** | Mặc định **`0.60`** | Ngưỡng bất đối xứng: chỉ dừng sớm khi `P(NO_SPLIT) ≥ 0.60` để bảo vệ phép chia thật. |
| **Test Acc (`@0.50`) / AUC** | `79.22%` / `0.8524` | Độ chính xác tổng thể và diện tích đường cong ROC ở ngưỡng mặc định `0.50`. |
| **Val `SPLIT Recall` (`@0.60`)** | **`97.42%`** | Trong các khối thật sự cần chia, mô hình giữ lại được `97.42%` (chỉ cắt nhầm ~`2.58%`). |
| **Val / Test `NO_SPLIT Precision`** | **`82.70%`** / **`83.36%`** | Trong các khối mô hình ra lệnh dừng sớm, có `82.7%`–`83.4%` là dừng đúng thật. |
| **`var_val == 0`** | Phương sai độ sáng bằng 0 | Khối phẳng tuyệt đối (đồng màu hoàn toàn) → dừng chia ngay lập tức. |
| **`aiSplitEvaluated`** | Single-pass cache (`bool`) | Cờ đảm bảo việc tính 16 đặc trưng và chạy 12 cây chỉ thực hiện **đúng 1 lần/CU**, dùng chung cho cả 5 nhánh `QT, BT_H, BT_V, TT_H, TT_V`. |
| **`aiEarlyTerminateNoSplit`** | Kết quả lưu (`bool`) | Lưu quyết định `true/false` từ nhánh `QT` để 4 nhánh `BT/TT` phía sau dùng lại. |

### 3.2. Đầy đủ 16 đặc trưng đầu vào của Random Forest
| Nhóm | Tên đặc trưng | Ý nghĩa & Vai trò |
| :--- | :--- | :--- |
| **Hình học & Nén (6)** | `width`, `height`, `qp`, `log2_w`, `log2_h`, `aspect_ratio` | Kích thước khối (`16` hoặc `32`), tỉ lệ khung hình (`W/H`) và mức nén `qp` (đứng thứ 5 về tầm quan trọng: `5.9%`). |
| **Độ sáng (3)** | `mean_val`, `var_val`, `std_val` | Trung bình, phương sai (`26.5%`) và độ lệch chuẩn (`28.4%` — quan trọng nhất) độ sáng Luma; kẹp `var_val ≥ 0` chống lỗi `NaN`. |
| **Biên cạnh (4)** | `mean_gx`, `mean_gy`, `grad_ratio`, `total_grad` | Gradient trung bình ngang/dọc, tỉ lệ hướng cạnh và tổng năng lượng biên (`17.2%` — đứng thứ 3). |
| **Cấu trúc 4 góc (3)** | `diff_horz`, `diff_vert`, `quad_var` | Chênh lệch độ sáng nửa trái-phải, nửa trên-dưới và phương sai giữa 4 góc phần tư (`6.8%` — đứng thứ 4, nhận biết khối cần chia BT/TT). |

---

## 4. Cờ dòng lệnh (CLI) & Chỉ số đánh giá thực nghiệm

| Thuật ngữ / Cờ CLI | Ý nghĩa |
| :--- | :--- |
| **`--FastSobelIntra`** | Bật (`1`) / tắt (`0`) thuật toán lọc hướng Sobel ở `IntraSearch.cpp`. |
| **`--SobelSharpnessThresh`** | Ngưỡng độ sắc nét `rSharpness` (mặc định **`0.28`**) quyết định chọn 3 hay 5 góc. |
| **`--FastAIQTMT`** | Bật (`1`) / tắt (`0`) module Random Forest dừng sớm QTMT ở `EncCu.cpp`. |
| **`--FastAIQTMTThresh`** | Ngưỡng xác suất `NO_SPLIT` (mặc định **`0.60`**). |
| **Anchor (`0 / 0`)** | VTM 23.0 gốc (tắt cả Sobel và AI) dùng làm mốc chuẩn so sánh. |
| **`ΔT (%)` (Time Saving)** | Phần trăm thời gian tiết kiệm được: `(T_anchor - T_fast) / T_anchor × 100%` (số dương là nhanh hơn). |
| **BD-Rate / BD-PSNR (PCHIP)** | Độ chênh lệch bitrate trung bình (%) ở cùng chất lượng ảnh (nội suy PCHIP chuẩn JVET); BD-Rate `< +1%` là đạt yêu cầu khắt khe. |
| **Bit-exact Parity (Phase 0)** | Kiểm tra từng byte bằng `cmp` và `SHA-256` khi tắt cả 2 cờ (`0/0`) — khớp **16/16** với VTM 23.0 gốc. |
| **`--workers 1` & `[user]` CPU** | Chạy đơn tiến trình và đo thời gian CPU `[user]` trên cụm HPC Slurm để loại bỏ nhiễu tranh chấp cache L3 / hyper-threading. |
| **Ablation / B1 / B3** | **Ablation**: bóc tách riêng từng module; **B1**: kiểm chứng đa frame (`16 frames × 5 lần`); **B3**: đo overhead CPU thực tế của riêng code Sobel + RF (`≤ 2.11%`). |
