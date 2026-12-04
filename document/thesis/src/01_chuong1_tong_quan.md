# CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI

## 1.1. Đặt vấn đề và tính cấp thiết

Sự bùng nổ của các dịch vụ truyền phát video trực tuyến độ phân giải cao (Full HD, UHD 4K/8K), hội nghị truyền hình, thực tế ảo và nội dung do người dùng tạo ra đã đặt ra áp lực lớn lên hạ tầng lưu trữ và băng thông mạng toàn cầu. Để đáp ứng nhu cầu truyền tải video chất lượng cao trong giới hạn băng thông, nhóm chuyên gia video chung **JVET (Joint Video Experts Team)** thuộc ITU-T VCEG và ISO/IEC MPEG đã ban hành chuẩn nén video thế hệ mới **VVC (Versatile Video Coding — ITU-T H.266 / ISO/IEC 23090-3)** vào năm 2020. So với chuẩn tiền nhiệm HEVC/H.265, VVC giúp tiết kiệm xấp xỉ **30%–50% bitrate** ở cùng mức chất lượng cảm nhận, đặc biệt hiệu quả trên video độ phân giải siêu cao và nội dung màn hình.

Tuy nhiên, mức tăng hiệu quả nén ấn tượng của VVC đi kèm với sự gia tăng rất lớn về độ phức tạp tính toán ở phía bộ mã hóa (encoder). Trong phần mềm tham chiếu **VTM (VVC Test Model, phiên bản 23.0)**, bộ mã hóa sử dụng cơ chế tối ưu tỉ lệ – méo (**Rate-Distortion Optimization — RDO**) để tìm kiếm cấu trúc phân hoạch khối và chế độ dự đoán tối ưu. Ở cấu hình **All-Intra (AI)** — nơi mọi khung hình đều được mã hóa độc lập như ảnh tĩnh (khung I) để phục vụ lưu trữ, chỉnh sửa video, ảnh tĩnh chất lượng cao hoặc làm khung tham chiếu cho các chuỗi chuyển động nhanh — độ phức tạp tính toán chủ yếu tập trung vào hai nút thắt lớn:

1. **Cấu trúc phân hoạch khối QTMT (Quad-Tree with nested Multi-Type Tree):** Thay vì chỉ dùng cấu trúc Quad-Tree (QT) như HEVC, VVC cho phép mỗi Coding Tree Unit (CTU) kích thước 128×128 tiếp tục chia đệ quy theo 6 khả năng ở mỗi nút: không chia (`NO_SPLIT`), chia tư (`QT`), chia đôi ngang (`BT_H`), chia đôi dọc (`BT_V`), chia ba ngang (`TT_H`) và chia ba dọc (`TT_V`) xuống tới kích thước tối thiểu 4×4. Không gian tìm kiếm RDO đệ quy qua nhiều tầng MTT lồng nhau khiến bài toán phân hoạch Coding Unit (CU) chiếm phần lớn thời gian chạy của encoder.
2. **Dự đoán trong khung hình (Intra Prediction) mở rộng lên 67 chế độ:** VVC nâng số chế độ dự đoán luma từ 35 (trong HEVC) lên 67 chế độ (Planar mode 0, DC mode 1 và 65 chế độ góc từ 2 đến 66), đồng thời bổ sung các công cụ mới như Multiple Reference Line (MRL), Intra Sub-Partitions (ISP) và Matrix-based Intra Prediction (MIP). Dù VTM có sử dụng bước chọn lọc sơ bộ Rough Mode Decision (RMD) dựa trên biến đổi Hadamard SATD, việc đánh giá hàng chục chế độ trên từng kích thước CU vẫn tiêu tốn rất nhiều chu kỳ CPU.

Do hai nút thắt này, bộ mã hóa tham chiếu VTM 23.0 có tốc độ mã hóa chậm hơn nhiều lần so với HEVC/HM, gây trở ngại cho việc nghiên cứu, thử nghiệm quy mô lớn cũng như ứng dụng thực tế trên các hệ thống bị giới hạn tài nguyên tính toán. Vì vậy, việc nghiên cứu các thuật toán **giảm độ phức tạp tính toán cho VVC All-Intra** nhưng vẫn **bảo toàn tối đa hiệu quả nén (BD-Rate)** và **tương thích hoàn toàn với chuẩn bitstream ITU-T H.266** là hướng nghiên cứu có tính cấp thiết cao.

## 1.2. Mục tiêu và phạm vi nghiên cứu

### 1.2.1. Mục tiêu nghiên cứu

Đồ án hướng tới thiết kế, cài đặt và đánh giá một framework tăng tốc mã hóa All-Intra tích hợp trực tiếp vào mã nguồn C++ của phần mềm tham chiếu **VTM 23.0** với các mục tiêu cụ thể sau:

- **Giảm thời gian mã hóa All-Intra đáng kể nhưng bảo toàn chất lượng nén:** Giữ mức tăng BD-Rate trung bình dưới ngưỡng **1,0%** (BD-PSNR giảm không đáng kể, mắt thường không phân biệt được) trên các tập dữ liệu chuẩn và dữ liệu chưa từng thấy (unseen), trong đó có cả video độ phân giải cao HD và UHD 4K.
- **Kết hợp hai phương pháp bổ trợ trên hai nút thắt của VTM 23.0:**
  - *Phương pháp 1 (Rút gọn chế độ Intra):* Xây dựng bộ phân tích hướng biên **Sobel 3×3** chuẩn hóa theo internal bit-depth 10-bit, tự thích ứng ngưỡng theo QP và độ phức tạp khung hình, ánh xạ chính xác vào bảng góc chuẩn VVC và bảo toàn đầy đủ các chế độ MPM (Most Probable Modes).
  - *Phương pháp 2 (Dừng sớm phân hoạch QTMT):* Xây dựng mô hình học máy **Random Forest** nhẹ, huấn luyện trên tập dữ liệu sạch cân bằng theo 4 mức QP `{22, 27, 32, 37}` và tách tập theo chuỗi video để loại bỏ rò rỉ dữ liệu (data leakage), biên dịch thành mã C++ độc lập không cần thư viện ngoài (zero-dependency).
- **Kiến trúc sạch, tương thích chuẩn và tái lập được:** Toàn bộ thay đổi chỉ nằm ở phía encoder, không sửa `CommonLib` hay `DecoderLib`, điều khiển bật/tắt linh hoạt bằng tham số dòng lệnh và đảm bảo trùng khớp từng bit (bit-exact parity) với VTM 23.0 gốc khi tắt cờ.

### 1.2.2. Phạm vi nghiên cứu

- **Nền tảng phần mềm:** VVC Test Model phiên bản **VTM 23.0** (commit `8fc967501`), cấu hình chuẩn `cfg/encoder_intra_vtm.cfg` (`All-Intra`, `CTUSize = 128`, `InternalBitDepth = 10`, `DualITree = 1`, `MaxMTTHierarchyDepth = 3`).
- **Mức lượng tử hóa (QP):** Đánh giá trên 4 mức chuẩn JVET Common Test Conditions (CTC) là `QP ∈ {22, 27, 32, 37}`.
- **Phạm vi can thiệp của mô hình AI:** Tập trung vào các khối Luma vùng sub-CTU trung gian có kích thước `16×16`, `16×32`, `32×16` và `32×32` nằm trọn trong biên ảnh — nơi hệ số phân nhánh MTT đạt cao nhất và không làm ảnh hưởng tới cây phân hoạch Chroma độc lập (Dual-Tree).
- **Không nằm trong phạm vi đồ án:** Cấu hình Inter-frame (Random Access, Low-Delay B/P), các khối CU ở biên ảnh, khối 64×64/128×128 và tối ưu hóa bằng tập lệnh SIMD AVX2 viết tay cho phần trích xuất đặc trưng.

## 1.3. Tổng quan các nghiên cứu liên quan

Các nghiên cứu tăng tốc bộ mã hóa intra cho HEVC và VVC trên thế giới thường đi theo ba hướng tiếp cận chính: (1) dùng thông tin gradient/biên ảnh để rút gọn tập chế độ intra; (2) dùng học máy cổ điển (Decision Tree, LightGBM, SVM, Bayes) để dừng sớm phân hoạch khối QTMT; và (3) dùng mạng nơ-ron tích chập (CNN) để dự đoán bản đồ phân hoạch không gian.

### 1.3.1. Hướng tiếp cận rút gọn chế độ Intra dựa trên Gradient

Nhằm tránh đánh giá vét cạn toàn bộ chế độ góc trong bước RMD, Jamali và Coulombe (2019) đã đề xuất phương pháp lọc hướng biên dựa trên gradient kết hợp dự đoán chi phí RDO cho HEVC, giúp loại bỏ các hướng ít tiềm năng trước khi vào kiểm tra RDO đầy đủ. Trên nền tảng VVC, Yang và cộng sự (2020) khai thác biểu đồ hướng kết cấu (texture orientation histogram) trên VTM 2.0 để thu hẹp danh sách ứng viên từ 67 chế độ xuống một nhóm nhỏ quanh hướng chủ đạo.

Tuy nhiên, khi chuyển các phương pháp gradient từ HEVC (8-bit) hoặc các phiên bản VTM cũ sang **VTM 23.0**, có ba vấn đề kỹ thuật thường gặp:
1. VTM chạy mặc định ở `InternalBitDepth = 10` (dải giá trị `[0, 1023]`), lớn gấp 4 lần thang 8-bit (`[0, 255]`). Nếu áp dụng trực tiếp các ngưỡng gradient chỉnh tay theo thang 8-bit mà không chuẩn hóa bit-depth, bộ phân loại khối phẳng sẽ đánh giá sai, dẫn đến cắt tỉa nhầm các khối có chi tiết tinh.
2. Việc dùng hàm `atan2` kèm chia đều góc tuyến tính gây lệch từ 3 đến 4 chế độ ở vùng góc xiên do bảng góc của VVC phân bố phi tuyến (bước nhảy dày quanh hướng ngang/dọc và thưa dần về hai đường chéo).
3. Nếu cắt tỉa quá mạnh mà không bảo toàn các **Most Probable Modes (MPM)**, encoder dễ bỏ sót chế độ có chi phí mã hóa bit (signaling cost) thấp nhất từ các khối lân cận, làm tăng mạnh BD-Rate.

### 1.3.2. Hướng tiếp cận dừng sớm QTMT bằng Học máy cổ điển

Để giảm độ phức tạp của cây phân hoạch QTMT mà không kéo theo chi phí suy luận lớn trên CPU, nhiều công trình lựa chọn các thuật toán thống kê hoặc cây quyết định gọn nhẹ. Fu và cộng sự (2019) áp dụng phương pháp dừng sớm Bayes dựa trên phương sai các khối con cho VVC intra. Park và Kang (2019) mô hình hóa ngữ cảnh của nhánh Ternary Tree (TT) trên VTM 4.0 để loại bỏ các phép chia tam phân dư thừa, đạt mức giảm thời gian 25,29%–73,98% theo từng cấu hình mức TT với BD-Rate từ -0,04% đến +1,93%. Yang và cộng sự (2020) kết hợp cây quyết định với đặc trưng gradient trên VTM 2.0 đạt 62,46% giảm thời gian tại +1,93% BD-Rate. Saldanha và cộng sự (2022) sử dụng bộ phân loại LightGBM có thể cấu hình trên VTM 10.0 dựa trên đặc trưng phương sai và gradient, đạt trung bình 44,65% giảm thời gian (dải 35,2%–61,3%) với BD-Rate +1,32%.

Các nghiên cứu này cho thấy mô hình cây quyết định hoàn toàn phù hợp để nhúng trực tiếp vào CPU encoder vì chi phí suy luận cực nhỏ. Tuy nhiên, một số cài đặt trong thực tế dễ mắc phải hai lỗ hổng: (a) **rò rỉ dữ liệu (data leakage)** khi chia ngẫu nhiên theo mẫu CU thay vì tách biệt theo chuỗi video, khiến các khối thuộc cùng khung hình xuất hiện ở cả tập huấn luyện và kiểm thử; và (b) **thiên lệch theo một mức QP** hoặc thiếu cơ chế điều chỉnh ngưỡng xác suất bất đối xứng để kiểm soát BD-Rate ở mức dưới 1%.

### 1.3.3. Hướng tiếp cận Học sâu (Deep Learning / CNN)

Một hướng nghiên cứu nổi bật khác là sử dụng mạng nơ-ron tích chập để dự đoán toàn bộ cấu trúc cây phân hoạch trên khối lớn (ví dụ 64×64) trong một lần suy luận. Tissier và cộng sự (2020) đề xuất CNN đánh giá cấu trúc khối 64×64 trên VTM 5.0/6.1, đạt mức giảm thời gian 51,0%–51,5% với BD-Rate +1,20% đến +1,45%. Li và cộng sự (2021) phát triển DeepQTMT (MSE-CNN) dự đoán xác suất phân hoạch đa tầng cây. Gần đây hơn, Tissier và cộng sự (2023) kết hợp xác suất biên 4×4 từ CNN với xếp hạng nhánh bằng decision tree trên VTM 10.2; Feng và cộng sự (2023) đề xuất Down-Up CNN dự đoán toàn bộ partition map trên VTM 10.0; và Song và cộng sự (2024) sử dụng tỉ lệ gradient định hướng kết hợp phương sai khối con để loại bỏ phép chia dư thừa.

Mặc dù các mô hình CNN thường đạt tỉ lệ giảm thời gian cao, chúng đòi hỏi chi phí suy luận lớn hoặc phụ thuộc vào thư viện suy luận ngoài (như PyTorch/ONNX/TensorFlow), gây khó khăn khi tích hợp gọn nhẹ vào bộ mã hóa C++ thuần trên CPU hoặc khi cần bảo đảm độ trễ phụ thêm (overhead) cực thấp.

### 1.3.4. So sánh tổng quan và khoảng trống nghiên cứu

**Bảng 1.1: Tổng hợp các hướng nghiên cứu giảm độ phức tạp VVC All-Intra tiêu biểu**

| Công trình | Nền tảng | Kỹ thuật chính | Thời gian giảm | BD-Rate | Đặc điểm / Hạn chế đối với VTM 23.0 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| Park & Kang (2019) | VTM 4.0 | Context-based TT Pruning | 25,29%–73,98% | -0,04%–+1,93% | Chỉ xử lý nhánh TT; baseline VTM cũ ít fast tools mặc định |
| Yang et al. (2020) | VTM 2.0 | Decision Tree + Gradient | 62,46% | +1,93% | Tổn hao BD-Rate gần 2%; đo trên VTM 2.0 |
| Tissier et al. (2020) | VTM 5.0/6.1 | CNN (64×64) | 51,0%–51,5% | +1,20%–+1,45% | Phụ thuộc suy luận CNN, overhead cao trên CPU thuần |
| Saldanha et al. (2022) | VTM 10.0 | Configurable LightGBM | 44,65% | +1,32% | Đo trên VTM 10.0; tích hợp bộ cây lớn |
| Tissier et al. (2023) | VTM 10.2 | CNN + Decision Tree | ~45%–55% | ~+1,0%–+1,4% | Cần mạng CNN trích xuất bản đồ biên 4×4 |
| Song et al. (2024) | VTM 10+ | Texture & Gradient Ratio | — | — | Tối ưu riêng lẻ nhánh phân hoạch |
| **Đồ án này** | **VTM 23.0** | **Sobel 10-bit + 12-Tree RF** | **5,96%–9,69%** | **+0,11%–+0,98%** | **C++ zero-dependency, giữ BD-Rate < 1%, bit-exact parity** |

Cần nhấn mạnh một điểm quan trọng khi đối chiếu với các công trình cũ: **VTM 23.0** đã tích hợp sẵn hàng loạt công cụ tăng tốc mặc định trong `encoder_intra_vtm.cfg` (`LCTUFast=1`, `PBIntraFast=1`, `ISPFast=1`, `FastMIP=1`, `FastLFNST=1`, `AMaxBT=1`, `TransformSkipFast=1`). Điều này khiến dư địa tối ưu còn lại trên VTM 23.0 hẹp hơn nhiều so với VTM 2.0–10.0, đồng thời đòi hỏi mọi thuật toán bổ sung phải hết sức thận trọng để không phá vỡ chất lượng nén vốn đã được tối ưu chặt chẽ.

## 1.4. Đóng góp chính của đồ án

Trên cơ sở phân tích khoảng trống kỹ thuật trên, đồ án đóng góp một giải pháp trọn vẹn từ lý thuyết, huấn luyện mô hình đến tích hợp C++ và kiểm chứng thực nghiệm:

1. **Tích hợp dạng module sạch, một bản thực thi duy nhất trong VTM 23.0:** Bổ sung ba tham số dòng lệnh (`--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh` mặc định `0,60`) chỉ giới hạn trong 7 tệp C++ sửa đổi và 1 tệp header mới phía encoder. Không sửa bất kỳ tệp nào trong `CommonLib` hay `DecoderLib`, bảo đảm **bit-exact parity 16/16** với VTM 23.0 gốc khi tắt cả hai cờ.
2. **Thuật toán Sobel Fast Intra thích ứng bit-depth và nội dung:** Chuẩn hóa độ lớn gradient về thang 8-bit từ internal bit-depth 10-bit, tính trung bình gradient toàn khung hình một lần theo từng POC (an toàn đa luồng), ánh xạ trực tiếp vector cạnh qua bảng góc chuẩn `kAngTable[17]`, bảo toàn tối đa 6 MPM ở Reference Line 0 và bỏ qua lượt tìm kiếm Hadamard SATD cho các mode lẻ dư thừa.
3. **Bộ phân loại Random Forest QTMT đa QP không rò rỉ dữ liệu:** Xây dựng quy trình tự động trích xuất và làm sạch 180.649 bản ghi từ 21 chuỗi video độc lập (`extra_y4m`), cân bằng đúng 20.000 mẫu mỗi mức QP (tổng 80.000 mẫu), tách tập train/validation/test theo chuỗi video (`GroupShuffleSplit`), huấn luyện 12 cây Random Forest độ sâu 6, hiệu chỉnh ngưỡng xác suất bất đối xứng `τ = 0,60` trên tập validation, và xuất thành header C++ độc lập `CuSplitPredictor.h` (107,3 KB) kèm cơ chế bảo vệ Dual-Tree và lưu đệm đánh giá 1 lần cho mỗi CU.
4. **Quy trình đánh giá thực nghiệm toàn diện và minh bạch:** Kiểm chứng trên 34 chuỗi chuẩn (QCIF/CIF/WQVGA), 18 chuỗi Modified CTC Subset (100% unseen), 2 chuỗi UHD 4K Xiph (100% unseen), thực nghiệm bóc tách (ablation), quét ngưỡng runtime `τ ∈ [0,50..0,70]`, đo profiling overhead của từng module (B3) và thực nghiệm đa frame 16 frame lặp 5 lần ghim lõi CPU (B1) trên cụm tính toán HPC.

## 1.5. Bố cục báo cáo

Ngoài phần mở đầu và phụ lục, nội dung chính của báo cáo được tổ chức thành 5 chương:

- **Chương 1 — Tổng quan đề tài:** Trình bày bối cảnh chuẩn nén VVC/H.266, hai nút thắt tính toán trong All-Intra, tổng quan các nghiên cứu liên quan, mục tiêu, phạm vi và các đóng góp của đồ án.
- **Chương 2 — Cơ sở lý thuyết:** Trình bày kiến trúc bộ mã hóa lai VVC, cấu trúc phân hoạch QTMT và Dual-Tree, cơ chế dự đoán intra 67 chế độ, bài toán RDO và các chỉ số BD-Rate/BD-PSNR, cùng nền tảng lý thuyết về toán tử Sobel và thuật toán Random Forest.
- **Chương 3 — Phương pháp đề xuất:** Trình bày kiến trúc tổng thể của framework lai, chi tiết toán học của module Sobel Fast Intra, quy trình thu thập dữ liệu sạch, huấn luyện và xuất mã C++ cho Random Forest QTMT, cũng như các cơ chế bảo vệ an toàn khi tích hợp.
- **Chương 4 — Triển khai hệ thống và kết quả thực nghiệm:** Mô tả chi tiết các tệp mã nguồn C++/Python, cấu hình môi trường thử nghiệm trên Windows và HPC Slurm, kết quả kiểm chứng bit-exact parity, kết quả benchmark trên các tập video, phân tích ablation, threshold sweep, kiểm chứng đa frame B1, profiling B3 và đối chiếu với các công trình SOTA.
- **Chương 5 — Kết luận và hướng phát triển:** Tổng kết các kết quả đạt được, chỉ ra những hạn chế hiện tại của giải pháp và đề xuất các hướng nghiên cứu mở rộng tiếp theo.
