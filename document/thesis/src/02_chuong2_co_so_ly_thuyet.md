# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT

## 2.1. Kiến trúc bộ mã hóa lai VVC/H.266

Giống như các chuẩn nén video hiện đại trước đó (H.264/AVC và H.265/HEVC), VVC/H.266 tuân theo mô hình **mã hóa lai dựa trên khối (block-based hybrid video coding)**, kết hợp giữa dự đoán không gian/thời gian, biến đổi trực giao, lượng tử hóa, lọc vòng lặp trong vòng phản hồi và mã hóa entropy không mất mát. Hình 2.1 minh họa sơ đồ khối tổng quát của bộ mã hóa VVC.

![Hình 2.1: Sơ đồ khối bộ mã hóa lai dựa trên khối trong VVC/H.266](figures/f2_1_hybrid_encoder.png)

Trong cấu hình **All-Intra (AI)**, nhánh dự đoán liên khung (Inter Prediction) không được sử dụng; mỗi khung hình được chia thành các đơn vị cây mã hóa (**Coding Tree Unit — CTU**) kích thước tối đa 128×128 điểm ảnh luma và xử lý hoàn toàn độc lập dựa trên dữ liệu đã tái tạo ở các khối lân cận phía trên và bên trái trong cùng khung hình. Luồng xử lý đối với một khối ảnh gồm các bước chính:

1. **Phân hoạch khối (Block Partitioning):** Mỗi CTU được chia đệ quy thành các Coding Unit (CU) có kích thước phù hợp với độ phức tạp kết cấu cục bộ.
2. **Dự đoán trong khung (Intra Prediction):** Tạo khối dự đoán từ các điểm ảnh biên tham chiếu đã tái tạo bằng một trong 67 chế độ luma hoặc các công cụ bổ trợ (MRL, ISP, MIP, CCLM cho chroma).
3. **Tính phần dư, biến đổi và lượng tử hóa:** Phần dư (hiệu giữa khối gốc và khối dự đoán) đi qua khối biến đổi chính (DCT-II, DST-VII, DCT-VIII qua cơ chế Multiple Transform Selection — MTS) và biến đổi thứ cấp không tách rời (LFNST), sau đó được lượng tử hóa theo tham số `QP`.
4. **Vòng tái tạo cục bộ và bộ lọc vòng:** Các hệ số lượng tử hóa được giải lượng tử hóa và biến đổi ngược để tạo ảnh tái tạo phục vụ dự đoán cho các khối kế tiếp. Toàn bộ khung hình tái tạo đi qua ba bộ lọc vòng nối tiếp: Deblocking Filter (DBF), Sample Adaptive Offset (SAO) và Adaptive Loop Filter (ALF).
5. **Mã hóa entropy:** Toàn bộ cú pháp phân hoạch, chỉ số chế độ dự đoán và hệ số biến đổi được nén bằng bộ mã hóa số học nhị phân thích ứng ngữ cảnh **CABAC**.

Toàn bộ quá trình chọn cấu trúc phân hoạch và chế độ dự đoán chịu sự điều phối của khối **RDO (Rate-Distortion Optimization)** nhằm tối thiểu hóa chi phí hàm mục tiêu liên kết giữa độ méo tái tạo và số bit tiêu thụ.

## 2.2. Cấu trúc phân hoạch khối QTMT và Dual-Tree

### 2.2.1. Từ Quad-Tree (HEVC) đến QTMT (VVC)

Trong HEVC, một CTU tối đa 64×64 chỉ có thể chia đệ quy theo cấu trúc cây tứ phân (Quad-Tree — QT), tức mỗi khối vuông luôn chia thành bốn khối vuông bằng nhau; khối dự đoán (PU) và khối biến đổi (TU) mới hỗ trợ chia hình chữ nhật ở mức lá. Hạn chế của cấu trúc này là thiếu linh hoạt đối với các vật thể có biên nằm ngang hoặc nằm dọc kéo dài.

VVC khắc phục hạn chế đó bằng cấu trúc **QTMT (Quad-Tree with nested Multi-Type Tree)**, đồng nhất khái niệm CU, PU và TU (ngoại trừ một số trường hợp đặc biệt như ISP hoặc khối vượt kích thước biến đổi tối đa 64×64). Trong QTMT, một nút có thể trải qua:

- **Không chia (`NO_SPLIT`):** Khối hiện tại là nút lá và được mã hóa trực tiếp.
- **Chia tứ phân (`QT`):** Chia khối `W × H` thành 4 khối con `(W/2) × (H/2)`. Một khi đã chuyển xuống nhánh MTT (BT hoặc TT), không được quay lại chia QT.
- **Chia nhị phân (`BT_H`, `BT_V`):** Chia đôi khối theo phương ngang thành hai khối `W × (H/2)` hoặc theo phương dọc thành hai khối `(W/2) × H`.
- **Chia tam phân (`TT_H`, `TT_V`):** Chia ba khối theo tỉ lệ `1 : 2 : 1` theo phương ngang (`W × H/4`, `W × H/2`, `W × H/4`) hoặc theo phương dọc (`W/4 × H`, `W/2 × H`, `W/4 × H`).

Hình 2.2 minh họa sáu khả năng phân hoạch tại một nút CU cùng một ví dụ phân hoạch CTU 128×128 thực tế.

![Hình 2.2: Sáu khả năng phân hoạch QTMT của một CU và ví dụ cây phân hoạch CTU 128×128](figures/f2_2_qtmt_splits.png)

### 2.2.2. Dual-Tree Intra và cấu hình chuẩn trong VTM 23.0

Trong lát cắt I-slice (`All-Intra`), VTM 23.0 bật mặc định chế độ **Dual-Tree (`DualITree = 1`)**, cho phép thành phần độ sáng (Luma — Y) và hai thành phần sắc độ (Chroma — Cb, Cr) có cây phân hoạch hoàn toàn độc lập từ cấp CTU/64×64 trở xuống. Lý do là vùng sắc độ thường mịn hơn độ sáng và có thể dùng khối lớn hơn mà vẫn giữ chất lượng thị giác.

Các tham số phân hoạch mặc định trong `cfg/encoder_intra_vtm.cfg` của VTM 23.0 gồm:
- `CTUSize = 128`: kích thước CTU 128×128 (hỗ trợ nút gốc 128×128 và các khối con từ 64×64 xuống 4×4).
- `MinQTLumaISlice = 8`, `MinQTChromaISliceInChromaSamples = 4`: kích thước lá QT tối thiểu là 8×8 đối với Luma.
- `MaxMTTHierarchyDepth = 3`, `MaxMTTHierarchyDepthISliceL = 3`, `MaxMTTHierarchyDepthISliceC = 3`: độ sâu lồng nhau tối đa của cây MTT (BT/TT) là 3 tầng.
- `InternalBitDepth = 10`: mọi phép tính dự đoán, biến đổi và lọc nội bộ đều thực hiện ở độ sâu 10-bit (dải `[0, 1023]`), kể cả khi video đầu vào là 8-bit.

Sự kết hợp giữa 6 kiểu chia tại mỗi nút và tối đa 3 tầng MTT lồng nhau khiến số lượng cấu trúc phân hoạch ứng viên trong một CTU tăng theo cấp số nhân. Đặc biệt, các khối trung gian kích thước `16×16`, `16×32`, `32×16` và `32×32` xuất hiện với mật độ rất cao trong khung hình và có đầy đủ các nhánh MTT khả dụng, tạo thành trọng tâm của bài toán tăng tốc phân hoạch.

## 2.3. Dự đoán Intra 67 chế độ và quy trình tìm kiếm trong VTM 23.0

### 2.3.1. Không gian 67 chế độ dự đoán góc

VVC mở rộng tập chế độ dự đoán intra cho Luma từ 35 chế độ của HEVC lên **67 chế độ** nhằm mô hình hóa mịn hơn các hướng cạnh tự nhiên trong ảnh độ phân giải cao (Hình 2.3):

- **Mode 0 (`PLANAR_IDX`):** Nội suy song tuyến mượt từ các mẫu biên trên và trái, phù hợp cho vùng chuyển sắc êm.
- **Mode 1 (`DC_IDX`):** Dự đoán bằng giá trị trung bình của các mẫu tham chiếu, phù hợp cho vùng đồng nhất phẳng.
- **Modes 2–66 (65 chế độ góc):** Trải từ góc chéo dưới-trái (`mode 2`), qua góc ngang chính xác (`HOR_IDX = 18`), góc chéo chính (`DIA_IDX = 34`), góc dọc chính xác (`VER_IDX = 50`) tới góc chéo trên-phải (`mode 66`).

![Hình 2.3: Phân bố 67 chế độ dự đoán intra luma trong VVC](figures/f2_3_intra_modes.png)

Một đặc điểm kỹ thuật quan trọng của VVC là **bảng khoảng cách góc phi tuyến**. Độ dốc của mỗi chế độ góc được định nghĩa bằng số nguyên chia cho 32 dựa trên nửa bảng độ lệch `kAngTable[17] = {0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 23, 26, 29, 32}`. Khoảng cách giữa hai góc liên tiếp nhỏ nhất (1/32) quanh hai trục ngang (`18`) và dọc (`50`) và thưa dần (3/32) về phía đường chéo (`2`, `34`, `66`). Do đó, mọi thuật toán ước lượng hướng cạnh bằng gradient cần ánh xạ qua đúng bảng `kAngTable` này thay vì chia tuyến tính góc `atan2`.

### 2.3.2. Quy trình tìm kiếm RMD 2 vòng, bảo toàn MPM và các Fast Tools mặc định

Do chi phí chạy biến đổi, lượng tử hóa và CABAC đầy đủ (Full RDO) cho cả 67 chế độ là quá lớn, hàm `IntraSearch::estIntraPredLumaQT` trong VTM 23.0 sử dụng chiến lược hai giai đoạn:

1. **Giai đoạn 1 — Rough Mode Decision (RMD):**
   - *Vòng 1 (mode chẵn):* Tính chi phí gần đúng `J_RMD = min(2·SAD, HAD) + λ · R_mode` bằng biến đổi Hadamard SATD (hoặc SAD) trên tập các chế độ chẵn `{0, 1, 2, 4, ..., 66}` để chọn ra danh sách các chế độ triển vọng nhất.
   - *Vòng 2 (tinh chỉnh mode lẻ):* Xung quanh các chế độ góc tốt nhất ở vòng 1, VTM kiểm tra bổ sung các chế độ lẻ lân cận `±1` để thu được danh sách ứng viên cuối cùng có độ dài `numModesForFullRD`.
   - *Hợp nhất MPM:* VTM luôn trích xuất danh sách **6 Most Probable Modes (MPM)** từ các khối lân cận trên và trái (`PU::getIntraMPMs`) và đưa vào tập ứng viên Full RDO (vì chi phí bit báo hiệu một chế độ nằm trong danh sách MPM thấp hơn đáng kể so với non-MPM).
2. **Giai đoạn 2 — Full RDO:** Trên tập ứng viên đã thu gọn (kèm các công cụ phụ trợ như MRL, ISP, MIP khi bật), encoder thực hiện dự đoán, biến đổi, lượng tử hóa và mã hóa CABAC đầy đủ để chọn chế độ có chi phí `J_RD` nhỏ nhất.

Ngoài ra, trong `encoder_intra_vtm.cfg`, VTM 23.0 đã bật sẵn các heuristic tăng tốc chuẩn của JVET gồm: `LCTUFast` (dừng sớm ở CTU lớn), `PBIntraFast`, `ISPFast`, `FastMIP`, `FastLFNST`, `AMaxBT` và `TransformSkipFast`. Mọi thuật toán đề xuất trong đồ án phải chạy **trên nền tảng đã bật đầy đủ các công cụ này**.

## 2.4. Tối ưu tỉ lệ – méo (RDO) và các chỉ số đánh giá chuẩn JVET

### 2.4.1. Hàm chi phí Rate-Distortion và PSNR

Tại mỗi nút phân hoạch và mỗi chế độ dự đoán, VTM lựa chọn phương án tối ưu bằng cách cực tiểu hóa hàm chi phí Lagrange:

```eq (2.1)
J = D + λ · R
```

trong đó `D` là độ méo giữa khối gốc và khối tái tạo (thường đo bằng tổng bình phương sai số SSE trong Full RDO hoặc SATD trong bước RMD), `R` là tổng số bit ước lượng bởi CABAC để mã hóa khối (gồm cờ chia khối, chỉ số chế độ và hệ số biến đổi), và `λ` là nhân tử Lagrange phụ thuộc vào tham số lượng tử hóa `QP`.

Chất lượng ảnh tái tạo trên từng thành phần màu (chủ yếu xét kênh độ sáng Y) được đo bằng chỉ số **PSNR (Peak Signal-to-Noise Ratio)** tính theo dB:

```eq (2.2)
PSNR_Y = 10 · log10( (2^B − 1)^2 / MSE_Y )
```

với `B` là độ sâu bit của chuỗi đầu vào và `MSE_Y` là trung bình bình phương sai số trên toàn bộ điểm ảnh luma.

### 2.4.2. Chỉ số BD-Rate, BD-PSNR (nội suy PCHIP) và Time Saving

Để đánh giá khách quan sự đánh đổi giữa bitrate và chất lượng nén qua 4 mức `QP ∈ {22, 27, 32, 37}`, chuẩn JVET sử dụng chỉ số **BD-Rate (Bjøntegaard Delta Rate)** và **BD-PSNR**. BD-Rate biểu thị phần trăm chênh lệch bitrate trung bình giữa bộ mã hóa thử nghiệm và bộ mã hóa gốc (Anchor) tại cùng một mức PSNR trong khoảng giao nhau của hai đường cong RD (Hình 2.4). Giá trị `BD-Rate > 0` nghĩa là bộ mã hóa thử nghiệm cần nhiều bitrate hơn ở cùng chất lượng (suy giảm hiệu quả nén); giá trị nhỏ hơn `+1,0%` thường được xem là mức đánh đổi tốt cho các thuật toán tăng tốc.

```eq (2.3)
BD-Rate = ( 1 / (D_max − D_min) ) · ∫[D_min..D_max] ( R_fast(D) − R_anchor(D) ) dD
```

Trong báo cáo này, việc nội suy đường cong `log(Bitrate)` theo `PSNR` được thực hiện bằng phương pháp **PCHIP (Piecewise Cubic Hermite Interpolating Polynomial)** theo khuyến nghị JVET-H0030 thay cho đa thức bậc 3 truyền thống, giúp bảo toàn tính đơn điệu và tránh dao động giả khi các điểm RD cách không đều.

![Hình 2.4: Minh họa đường cong RD và vùng tích phân tính BD-Rate qua 4 mức QP](figures/f2_4_rd_bdrate.png)

Mức tiết kiệm thời gian mã hóa (**Time Saving**, ký hiệu `ΔT`) và hệ số tăng tốc (**Speedup**) trên một chuỗi video qua tập `Q = {22, 27, 32, 37}` được tính dựa trên thời gian CPU `[user]` của tiến trình mã hóa:

```eq (2.4)
ΔT_i = ( Σ_{q∈Q} T_anchor,i(q) − Σ_{q∈Q} T_fast,i(q) ) / ( Σ_{q∈Q} T_anchor,i(q) ) × 100%
```

```eq (2.5)
Speedup_i = ( Σ_{q∈Q} T_anchor,i(q) ) / ( Σ_{q∈Q} T_fast,i(q) )
```

Mức tiết kiệm trung bình trên một tập gồm `N` chuỗi video được tính theo trung bình cộng không trọng số `ΔT_avg = (1/N) · Σ ΔT_i` để tránh các chuỗi độ phân giải lớn chi phối hoàn toàn kết quả của các chuỗi nhỏ.

## 2.5. Toán tử Sobel và mô hình Random Forest

### 2.5.1. Toán tử Sobel 3×3 phát hiện biên

Toán tử Sobel 3×3 ước lượng xấp xỉ đạo hàm không gian bậc nhất của cường độ sáng `I(x, y)` theo hai phương ngang và dọc bằng tích chập với hai nhân lọc:

```eq (2.6)
K_x = [ −1  0  +1 ;  −2  0  +2 ;  −1  0  +1 ] ,    K_y = [ −1  −2  −1 ;  0  0  0 ;  +1  +2  +1 ]
```

So với bộ lọc sai phân đơn giản `[−1, 0, +1]`, nhân trọng số `[1, 2, 1]` theo phương vuông góc giúp làm trơn nhiễu điểm ảnh nhẹ trước khi lấy đạo hàm, rất phù hợp với ảnh video tự nhiên. Tại mỗi điểm ảnh `(x, y)`, vector gradient là `(G_x, G_y)`, còn **vector hướng cạnh** tiếp tuyến với biên (vuông góc với gradient) có tọa độ `(dx, dy) = (−G_y, G_x)`. Hướng của vector `(dx, dy)` tương ứng trực tiếp với hướng dự đoán góc trong VVC.

### 2.5.2. Mô hình Random Forest và ngưỡng quyết định bất đối xứng

**Random Forest (RF)** là thuật toán học máy tập hợp (ensemble learning) gồm `T` cây quyết định phân loại (CART) độc lập được huấn luyện bằng phương pháp lấy mẫu có hoàn lại (Bootstrap Aggregating — Bagging) và chọn ngẫu nhiên tập con đặc trưng tại mỗi nút chia. Tại mỗi nút, thuật toán tìm ngưỡng tách tối ưu để giảm tối đa độ bất thuần **Gini**:

```eq (2.7)
Gini(p) = 1 − Σ_{c} p_c^2
```

Khi suy luận trên một mẫu đặc trưng `x`, mỗi cây `t` trả về xác suất thực nghiệm của lớp `NO_SPLIT` tại nút lá chứa `x`, và xác suất tổng hợp của toàn rừng là trung bình cộng:

```eq (2.8)
P(NO_SPLIT | x) = (1 / T) · Σ_{t=1..T} P_t(NO_SPLIT | x)
```

Ưu điểm vượt trội của Random Forest trong bài toán nhúng vào bộ mã hóa C++ thời gian thực là: (1) một rừng gồm ít cây độ sâu nhỏ (ví dụ 12 cây, `max_depth = 6`) có thể chuyển đổi trực tiếp thành các nhánh rẽ `if-else` thuần C++ với thời gian suy luận cỡ vài trăm nano-giây và không cần thư viện ngoài; (2) mô hình trả về xác suất liên tục trong `[0, 1]`, cho phép áp dụng **ngưỡng quyết định bất đối xứng `τ > 0,50`** (`P(NO_SPLIT | x) ≥ τ`). Trong bài toán dừng sớm QTMT, lỗi dự đoán nhầm một khối cần chia thành `NO_SPLIT` (False Positive đối với lớp `NO_SPLIT`) gây tổn hao BD-Rate nặng hơn nhiều so với việc bỏ lỡ một cơ hội dừng sớm; do đó, việc nâng ngưỡng `τ` lên trên `0,50` giúp tăng mạnh độ chính xác `NO_SPLIT Precision` và tỉ lệ giữ lại các phép chia thật (`SPLIT Recall`), kiểm soát chặt chẽ độ suy giảm chất lượng nén.
