# LỜI CẢM ƠN

Trong suốt quá trình thực hiện đồ án, em đã nhận được rất nhiều sự giúp đỡ, động viên và hỗ trợ quý báu.

Trước hết, em xin bày tỏ lòng biết ơn sâu sắc đến **[Học hàm, học vị và họ tên giảng viên hướng dẫn]**, người đã tận tình định hướng đề tài, góp ý về phương pháp nghiên cứu, cách tổ chức thực nghiệm và hỗ trợ em tiếp cận hạ tầng tính toán hiệu năng cao (HPC) để hoàn thành các thí nghiệm có quy mô lớn trong đồ án này.

Em xin chân thành cảm ơn quý thầy cô **[Khoa / Bộ môn]**, **[Tên trường]** đã truyền đạt những kiến thức nền tảng về xử lý ảnh, xử lý tín hiệu số, học máy và kỹ thuật phần mềm, giúp em có đủ hành trang để thực hiện một đề tài gắn liền với phần mềm tham chiếu của một chuẩn nén video quốc tế.

Em cũng xin gửi lời cảm ơn đến nhóm chuyên gia JVET (Joint Video Experts Team) và cộng đồng phát triển phần mềm VTM đã công bố mã nguồn mở, tài liệu kỹ thuật và các điều kiện thử nghiệm chung, là nền tảng để đồ án có thể được xây dựng và đánh giá một cách khách quan.

Cuối cùng, em xin cảm ơn gia đình và bạn bè đã luôn động viên, tạo điều kiện tốt nhất để em hoàn thành đồ án.

Mặc dù đã rất cố gắng, đồ án chắc chắn không tránh khỏi những thiếu sót. Em rất mong nhận được những ý kiến đóng góp của quý thầy cô để đề tài được hoàn thiện hơn.

*[Địa điểm], ngày ... tháng ... năm 20...*

*Sinh viên thực hiện*

**[Họ và tên sinh viên]**

# NHẬN XÉT CỦA GIẢNG VIÊN HƯỚNG DẪN

................................................................................................................................................

................................................................................................................................................

................................................................................................................................................

................................................................................................................................................

................................................................................................................................................

................................................................................................................................................

................................................................................................................................................

................................................................................................................................................

*[Địa điểm], ngày ... tháng ... năm 20...*

*Giảng viên hướng dẫn (ký và ghi rõ họ tên)*

# TÓM TẮT ĐỒ ÁN

Chuẩn mã hóa video đa năng VVC/H.266 đạt hiệu quả nén cao hơn đáng kể so với HEVC/H.265 nhờ cấu trúc phân hoạch khối Quad-Tree with nested Multi-Type Tree (QTMT) và 67 chế độ dự đoán trong khung hình (intra). Tuy nhiên, cái giá phải trả là độ phức tạp tính toán của bộ mã hóa tăng rất mạnh, đặc biệt ở cấu hình All-Intra, nơi bộ mã hóa phải tối ưu tỉ lệ – méo (Rate-Distortion Optimization, RDO) đệ quy qua nhiều tầng phân hoạch và nhiều chế độ dự đoán.

Đồ án này thiết kế, cài đặt và đánh giá một **framework mã hóa All-Intra nhanh** được tích hợp trực tiếp vào phần mềm tham chiếu **VTM 23.0**. Framework gồm hai module bổ trợ nhau: (1) **module cắt tỉa chế độ intra dựa trên phân tích biên Sobel 3×3**, được chuẩn hóa theo độ sâu bit nội bộ 10-bit, thích ứng theo QP và độ phức tạp nội dung khung hình, ánh xạ hướng biên sang đúng bảng góc của VVC, đồng thời luôn bảo toàn các Most Probable Modes (MPM); và (2) **module dừng sớm phân hoạch QTMT bằng Random Forest** gồm 12 cây độ sâu 6, được huấn luyện trên 80.000 mẫu CU kích thước 16×16 đến 32×32 cân bằng theo bốn mức QP {22, 27, 32, 37} và tách tập theo chuỗi video để tránh rò rỉ dữ liệu. Mô hình được biên dịch tự động thành một tệp header C++ độc lập (107,3 KB) và quyết định dừng sớm `NO_SPLIT` với ngưỡng xác suất bất đối xứng τ = 0,60 được hiệu chỉnh trên tập validation. Hai module được điều khiển bằng ba tham số dòng lệnh mới (`--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`); khi tắt cả hai, bitstream trùng khớp từng bit với VTM 23.0 gốc.

Kết quả đo đơn tiến trình trên hệ thống HPC cho thấy framework giảm trung bình **5,96%** thời gian mã hóa trên 34 chuỗi video chuẩn với mức tăng BD-Rate chỉ **+0,70%**, giảm **8,81%** trên tập 18 chuỗi JVET CTC chưa từng xuất hiện trong huấn luyện (BD-Rate **+0,73%**) và **6,73%** trên hai chuỗi UHD 4K (BD-Rate **+0,11%**). Thực nghiệm kiểm chứng 16 frame lặp 5 lần trên lõi CPU cố định đạt **9,69% ± 0,48%** với BD-Rate **+0,98%**. Đo profiling cho thấy chi phí thực thi của hai module chỉ chiếm 0,17%–2,11% thời gian mã hóa. Bitstream sinh ra luôn được giải mã đúng bằng `DecoderApp` chuẩn.

**Từ khóa:** VVC/H.266, VTM 23.0, mã hóa All-Intra, phân hoạch QTMT, toán tử Sobel, Random Forest, giảm độ phức tạp bộ mã hóa.

# ABSTRACT

The Versatile Video Coding (VVC/H.266) standard significantly improves compression efficiency over HEVC by introducing the Quad-Tree with nested Multi-Type Tree (QTMT) partitioning structure and 67 intra prediction modes, at the cost of a drastic increase in encoder complexity, especially in the All-Intra configuration.

This project designs, implements and evaluates a fast All-Intra encoding framework integrated directly into the VTM 23.0 reference software. The framework combines (1) a 3×3 Sobel edge-analysis module that prunes the intra mode candidate list, normalized to the 10-bit internal bit-depth, adaptive to QP and frame content, mapped onto the exact VVC angular table and always preserving the Most Probable Modes; and (2) a QTMT early-termination module based on a 12-tree, depth-6 Random Forest trained on 80,000 QP-balanced sub-CTU samples (16×16 to 32×32) with a sequence-level train/validation/test split to prevent data leakage. The model is exported as a dependency-free C++ header and terminates the split search when P(NO_SPLIT) ≥ τ = 0.60. Three new command-line options control the tools at runtime; with both tools disabled the encoder is bit-exact with the original VTM 23.0.

Single-process measurements show average encoding-time savings of 5.96% on 34 test sequences (+0.70% BD-Rate), 8.81% on 18 unseen JVET CTC sequences (+0.73% BD-Rate) and 6.73% on two UHD 4K sequences (+0.11% BD-Rate). A 16-frame, five-repetition core-pinned validation yields 9.69% ± 0.48% time saving (+0.98% BD-Rate), while profiling shows that both modules together cost only 0.17%–2.11% of encoder time.

**Keywords:** VVC/H.266, VTM 23.0, All-Intra coding, QTMT partitioning, Sobel operator, Random Forest, encoder complexity reduction.

# MỤC LỤC

<!-- toc -->

# DANH MỤC HÌNH VẼ

<!-- lof -->

# DANH MỤC BẢNG BIỂU

<!-- lot -->

# DANH MỤC TỪ VIẾT TẮT

| Từ viết tắt | Tiếng Anh | Diễn giải tiếng Việt |
| :--- | :--- | :--- |
| AI | All-Intra | Cấu hình mã hóa mọi khung hình bằng dự đoán trong khung |
| AUC | Area Under the ROC Curve | Diện tích dưới đường cong ROC |
| AVX2 | Advanced Vector Extensions 2 | Tập lệnh SIMD 256-bit của CPU x86 |
| BD-Rate | Bjøntegaard Delta Rate | Chênh lệch bitrate trung bình ở cùng chất lượng |
| BD-PSNR | Bjøntegaard Delta PSNR | Chênh lệch PSNR trung bình ở cùng bitrate |
| BT | Binary Tree | Phân hoạch nhị phân |
| CABAC | Context-Adaptive Binary Arithmetic Coding | Mã hóa số học nhị phân thích ứng ngữ cảnh |
| CNN | Convolutional Neural Network | Mạng nơ-ron tích chập |
| CTC | Common Test Conditions | Điều kiện thử nghiệm chung của JVET |
| CTU | Coding Tree Unit | Đơn vị cây mã hóa |
| CU | Coding Unit | Đơn vị mã hóa |
| HEVC | High Efficiency Video Coding | Chuẩn nén video H.265 |
| HPC | High Performance Computing | Tính toán hiệu năng cao |
| ISP | Intra Sub-Partitions | Chia khối con trong dự đoán intra |
| JVET | Joint Video Experts Team | Nhóm chuyên gia video chung ITU-T/ISO-IEC |
| MIP | Matrix-based Intra Prediction | Dự đoán intra dựa trên ma trận |
| MPM | Most Probable Mode | Chế độ dự đoán có xác suất cao nhất |
| MRL | Multiple Reference Line | Dự đoán intra dùng nhiều dòng tham chiếu |
| MTT | Multi-Type Tree | Cây đa kiểu (BT và TT) |
| PCHIP | Piecewise Cubic Hermite Interpolating Polynomial | Nội suy Hermite bậc ba từng đoạn bảo toàn đơn điệu |
| POC | Picture Order Count | Số thứ tự hiển thị của ảnh |
| PSNR | Peak Signal-to-Noise Ratio | Tỉ số tín hiệu đỉnh trên nhiễu |
| PU | Prediction Unit | Đơn vị dự đoán |
| QP | Quantization Parameter | Tham số lượng tử hóa |
| QT | Quad-Tree | Phân hoạch tứ phân |
| QTMT | Quad-Tree with nested Multi-Type Tree | Cây tứ phân lồng cây đa kiểu |
| RD / RDO | Rate-Distortion / RD Optimization | Tỉ lệ – méo / Tối ưu tỉ lệ – méo |
| RF | Random Forest | Rừng ngẫu nhiên |
| RMD | Rough Mode Decision | Quyết định chế độ sơ bộ |
| SATD | Sum of Absolute Transformed Differences | Tổng trị tuyệt đối sai khác sau biến đổi Hadamard |
| TT | Ternary Tree | Phân hoạch tam phân |
| VTM | VVC Test Model | Phần mềm tham chiếu của chuẩn VVC |
| VVC | Versatile Video Coding | Chuẩn mã hóa video đa năng H.266 |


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


# CHƯƠNG 4. TRIỂN KHAI HỆ THỐNG VÀ KẾT QUẢ THỰC NGHIỆM

## 4.1. Cấu trúc mã nguồn và tích hợp vào VTM 23.0

Toàn bộ phần mở rộng C++ được thiết kế theo nguyên tắc **xâm lấn tối thiểu (minimal intrusion)**: không thay đổi cấu trúc thư mục chuẩn của VTM 23.0, không sửa bất kỳ tệp nào trong thư viện dùng chung `CommonLib`, bộ giải mã `DecoderLib`, công cụ `Utilities` hay tệp cấu hình `cfg/`. Bảng 4.1 liệt kê đầy đủ các tệp C++ đã sửa đổi và thêm mới so với VTM 23.0 gốc (619 tệp).

**Bảng 4.1: Thống kê các tệp mã nguồn C++ sửa đổi và thêm mới so với VTM 23.0 gốc**

| Thành phần | Tệp tin | Thay đổi | Vai trò trong hệ thống |
| :--- | :--- | :---: | :--- |
| Cấu hình CLI | `source/App/EncoderApp/EncAppCfg.h` | `+2/-0` | Khai báo biến `m_useFastSobelIntra`, `m_useFastAIQTMT` (cùng `m_fastAIQTMTThresh`) |
| | `source/App/EncoderApp/EncAppCfg.cpp` | `+3/-0` | Đăng ký `--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`, in log `FAST TOOL CFG`, đặt `inputBitDepth = 8` cho Y4M 8-bit |
| | `source/App/EncoderApp/EncApp.cpp` | `+2/-0` | Truyền ba tham số cấu hình xuống `m_cEncLib` |
| | `source/Lib/EncoderLib/EncCfg.h` | `+6/-0` | Lưu trữ và cung cấp hàm getter/setter cho các cờ tăng tốc |
| Module Sobel | `source/Lib/EncoderLib/IntraSearch.h` | `+2/-0` | Khai báo `m_sobelCachedPoc`, `m_sobelFrameAvgGrad` (an toàn đa luồng) |
| | `source/Lib/EncoderLib/IntraSearch.cpp` | `+349/-79` | Cài đặt `mapEdgeVectorToVvcIntraMode`, `deriveSobelIntraModes`, tích hợp trong `estIntraPredLumaQT` |
| Module AI | `source/Lib/EncoderLib/CuSplitPredictor.h` | **Thêm mới** (`107.323 B`) | Namespace `CuPredictor`: cấu trúc `CuFeatures`, `extractFeatures`, 12 cây RF, `predictNoSplitProb`, `shouldEarlyTerminateNoSplit` |
| | `source/Lib/EncoderLib/EncCu.cpp` | `+92/-0` | Tích hợp dừng sớm một lượt (`aiSplitEvaluated`) và hàm `saveCuTrainingData` |
| Thư viện lõi & Giải mã | `CommonLib/`, `DecoderLib/`, `cfg/` | **0 sửa đổi** | Bảo đảm tương thích hoàn toàn với chuẩn bitstream ITU-T H.266 |

Trong quá trình triển khai và kiểm thử Giai đoạn 1, nhóm thực hiện đã phát hiện và xử lý triệt để các lỗi kỹ thuật sau:
- **Sửa công thức thành phần dọc Sobel (`IntraSearch.cpp`):** Sửa lỗi gõ nhầm `(rowP1[xp1] - rowP1[xp1])` ở số hạng thứ ba của `G_y` thành `(rowP1[xp1] - rowM1[xp1])`, khôi phục độ chính xác tính đạo hàm dọc.
- **Đồng bộ chuẩn hóa 10-bit và loại bỏ biến `static`:** Đưa `m_sobelCachedPoc` và `m_sobelFrameAvgGrad` thành biến thành viên của lớp `IntraSearch` và áp dụng `bdScale` đồng nhất giữa ước lượng khung hình và `deriveSobelIntraModes`.
- **Sửa lỗi kiểm tra thư mục và `var_val` trong `CuSplitPredictor.h` / `EncCu.cpp`:** Dùng `std::filesystem::is_directory("data")` trong `saveCuTrainingData` (khắc phục lỗi `std::ifstream("data")` luôn trả về `false` trên Windows MSVC), kẹp `var_val = std::max(0.0f, ...)` tránh sai số dấu phẩy động âm rất nhỏ khi tính `std::sqrt`, và thêm fallback `qp = 32` khi `cu.slice` chưa khởi tạo.

Bên cạnh mã nguồn C++, hệ sinh thái **5 script Python** trong thư mục `scripts/` tự động hóa toàn bộ quy trình nghiên cứu: `extract_dataset.py` (trích xuất dữ liệu Anchor), `train_cu_model.py` (làm sạch, huấn luyện, hiệu chỉnh ngưỡng và sinh `CuSplitPredictor.h`), `benchmark_sobel.py` (chạy đối chứng Anchor vs Fast và xuất báo cáo), `bd_rate.py` (tính BD-Rate/BD-PSNR theo PCHIP), và `play_yuv.py` (trình xem video raw YUV).

## 4.2. Môi trường thực nghiệm và phương pháp đo

### 4.2.1. Môi trường phần cứng và biên dịch

Các phép thử nghiệm được chia tách rõ ràng theo vai trò trên hai môi trường:

1. **Môi trường phát triển cục bộ (Windows 11 Pro):** Biên dịch Release x64 bằng Visual Studio 18 (2026) MSVC 19.51 với tập lệnh `SIMD=AVX2` qua `build.bat`, thực hiện kiểm thử nhanh (`run_test.bat`), kiểm tra giải mã `DecoderApp.exe` và đối chiếu Anchor.
2. **Cụm tính toán hiệu năng cao HPC Slurm (`h200node01`, partition `small`):** Sử dụng cho toàn bộ các bộ benchmark chính thức (34 chuỗi, 18 chuỗi Modified CTC, 2 chuỗi UHD 4K, Ablation, Threshold Sweep, đa frame B1 và Profiling B3) để loại bỏ nhiễu nền của hệ điều hành desktop:
   - **CPU:** 2 × Intel Xeon Platinum 8480C (56 nhân/socket, L3 210 MiB), cấp phát 4 vCPU và 32 GB cgroup RAM.
   - **Hệ điều hành & Trình biên dịch:** Ubuntu 24.04 (Linux 6.8.0-106), GCC 13.3.0, biên dịch `Release` (`AVX2`) thành `EncoderAppStatic`. GPU trên node không được sử dụng trong quá trình mã hóa.

### 4.2.2. Giao thức đo chuẩn hóa (`--workers 1`)

Do `EncoderApp` của VTM chạy đơn luồng, việc chạy song song nhiều tiến trình (`--workers 4`) trên cùng 4 vCPU trong thực nghiệm thử nghiệm trước đây (job `193208`) đã gây tranh chấp hyper-threading và bộ nhớ đệm L3, làm thổi phồng mức tiết kiệm thời gian đo được lên +12,36%. Để loại bỏ hoàn toàn sai số này, toàn bộ số liệu chính thức trong báo cáo (Track A) đều sử dụng điều phối **đơn tiến trình (`--workers 1`)**, đo theo **thời gian CPU `[user]`** của từng tiến trình mã hóa tại 4 mức `QP ∈ {22, 27, 32, 37}`, cấu hình `cfg/encoder_intra_vtm.cfg`, `InternalBitDepth = 10`, `DualITree = 1`, `CTUSize = 128`. Với các bộ đánh giá lớn (34 chuỗi, 18 chuỗi Modified CTC, 2 chuỗi 4K), hệ thống lấy mẫu 1 frame tại `FrameSkip = 60` (`Frames = 1`), và được kiểm chứng chéo lại bằng thực nghiệm đa frame 16 frame lặp 5 lần ghim lõi (B1).

Lưu ý về nguồn dữ liệu: trong bộ 34 chuỗi nhỏ/trung bình, các chuỗi `BasketballDrive`, `BQTerrace`, `Cactus` và `Kimono` bản `416×240` là phiên bản giảm độ phân giải từ Class B gốc; trong tập 18 chuỗi Modified CTC, `Traffic` và `PeopleOnStreet` (`2560×1600`) là các chuỗi HEVC Class A, còn `crowd_run_2160p50` và `ducks_take_off_2160p50` (`3840×2160`) được lấy từ kho Xiph Derf làm đại diện UHD 4K.

## 4.3. Kiểm chứng tương thích bitstream và Bit-exact Anchor Parity

1. **Kiểm tra nhanh và giải mã chuẩn (`data/test_64x64.yuv`, QP 32, 1 frame):**
   - Chạy chế độ Hybrid (`FastSobelIntra=1`, `FastAIQTMT=1`, `FastAIQTMTThresh=0,60`): tạo bitstream `1.552 bits` (`Y-PSNR = 41,4664 dB`) trong `1,045 giây`; giải mã bằng `DecoderApp.exe` hoàn tất trong `0,110 giây` với **0 lỗi**.
   - Tách riêng từng cờ trên ảnh tổng hợp 64×64 chỉ gồm một CTU đơn lẻ này cho thấy: cấu hình `AI-only` (`0/1`) đạt `1.736 bits` / `44,4306 dB` (trùng khít Anchor), còn `Sobel-only` (`1/0`) đạt `1.552 bits` / `41,4664 dB` (trùng khít Hybrid). Kết quả này chứng minh độ lệch `-2,96 dB` trên mẫu 64×64 đơn lẻ xuất phát hoàn toàn từ việc Sobel cắt tỉa chế độ trên một CTU cô lập không có MPM từ các khối lân cận, không phải lỗi sai lệch bit-depth.
2. **Kiểm chứng Bit-exact Anchor Parity (Phase 0, HPC job `227784`):**
   - Đối chiếu từng byte bằng `cmp -s` và hàm băm `SHA-256` giữa bản VTM 23.0 Anchor gốc (chưa sửa mã nguồn) và bản tích hợp đặt `--FastSobelIntra=0 --FastAIQTMT=0` trên 4 chuỗi (`BQSquare`, `BQMall`, `FourPeople`, `Cactus`) × 4 mức QP (`22, 27, 32, 37`).
   - Kết quả: **16/16 trường hợp đạt bit-exact parity tuyệt đối** (kích thước bitstream từ `6.454` đến `254.334 bytes`), khẳng định không có bất kỳ tác dụng phụ nào khi tắt hai công cụ tăng tốc.

## 4.4. Kết quả thực nghiệm trên 34 chuỗi video chuẩn

Trên bộ 34 chuỗi chuẩn (gồm 14 chuỗi Class D `416×240`, 9 chuỗi Class CIF `352×288` và 11 chuỗi Class QCIF `176×144`), tổng thời gian chạy benchmark đơn luồng là `2.661,1 giây`. Framework lai giảm thời gian CPU trung bình mỗi chuỗi từ **`9,98 s` xuống `9,42 s`**, đạt mức tiết kiệm thời gian trung bình không trọng số **`+5,96%`** (tăng tốc **`1,06×`**) với tổn hao BD-Rate chỉ **`+0,70%`** (`-0,052 dB` BD-PSNR). Đặc biệt, **toàn bộ 34/34 chuỗi (100%) đều đạt mức tiết kiệm thời gian dương**, từ `+0,88%` đến tối đa **`+11,51%`** (`BigBuckBunny_352x288_24`).

Bảng 4.2 và Hình 4.1 tổng hợp kết quả theo lớp độ phân giải và mức QP; Bảng 4.3 liệt kê chi tiết toàn bộ 34 chuỗi video.

**Bảng 4.2: Tổng hợp Time Saving và BD-Rate trên 34 chuỗi theo độ phân giải và QP (`--workers 1`)**

| Phân nhóm | Danh mục | Thời gian Anchor TB (s) | Thời gian Fast TB (s) | Tiết kiệm `ΔT` (%) | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Độ phân giải | Class D (416×240, N=14) | 12,36 | 11,54 | +6,92 | +0,90 | -0,064 |
| | Class CIF (352×288, N=9) | 13,11 | 12,50 | +5,64 | +0,65 | -0,049 |
| | Class QCIF (176×144, N=11) | 4,40 | 4,20 | +5,02 | +0,48 | -0,039 |
| Mức QP | QP 22 | 13,70 | 13,05 | +4,70 | — | — |
| | QP 27 | 10,98 | 10,30 | +6,20 | — | — |
| | QP 32 | 8,77 | 8,21 | +6,47 | — | — |
| | QP 37 | 6,49 | 6,12 | +5,78 | — | — |
| **Tổng hợp** | **Trung bình 34 chuỗi** | **9,98** | **9,42** | **+5,96** | **+0,70** | **-0,052** |

![Hình 4.1: Kết quả benchmark trên 34 chuỗi: (a) Time Saving theo Class và QP, (b) phân bố BD-Rate theo Time Saving](figures/fig3_benchmark_34seq.png)

**Bảng 4.3: Kết quả chi tiết từng chuỗi trên toàn bộ 34 chuỗi video (Anchor vs Hybrid `τ = 0,60`, `--workers 1`)**

| STT | Tên chuỗi video | Lớp (Độ phân giải) | Anchor (s) | Fast (s) | `ΔT` (%) | Speedup | BD-Rate (%) | BD-PSNR (dB) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `BasketballDrill_416x240_50` | D (416×240) | 12,70 | 12,18 | +4,08 | 1,04× | +0,74 | -0,049 |
| 2 | `BasketballDrive_416x240_50` | D (416×240) | 11,89 | 11,16 | +6,13 | 1,07× | +0,92 | -0,058 |
| 3 | `BasketballPass_416x240_50` | D (416×240) | 8,01 | 7,12 | +11,16 | 1,13× | +0,56 | -0,036 |
| 4 | `BigBuckBunny_176x144_12` | QCIF (176×144) | 3,06 | 3,01 | +1,53 | 1,02× | +0,57 | -0,050 |
| 5 | `BigBuckBunny_176x144_24` | QCIF (176×144) | 1,92 | 1,73 | +10,06 | 1,11× | -0,24 | +0,021 |
| 6 | `BigBuckBunny_352x288_24` | CIF (352×288) | 4,27 | 3,78 | +11,51 | 1,13× | +0,18 | -0,013 |
| 7 | `BlowingBubbles_416x240_50` | D (416×240) | 17,41 | 16,34 | +6,14 | 1,07× | +0,83 | -0,052 |
| 8 | `BQMall_416x240_60` | D (416×240) | 13,57 | 12,68 | +6,56 | 1,07× | +1,06 | -0,079 |
| 9 | `BQSquare_416x240_60` | D (416×240) | 14,32 | 13,46 | +6,04 | 1,06× | +1,69 | -0,148 |
| 10 | `BQTerrace_416x240_50` | D (416×240) | 12,06 | 11,26 | +6,70 | 1,07× | +0,87 | -0,067 |
| 11 | `BUS_176x144_15_orig_01` | QCIF (176×144) | 4,39 | 4,11 | +6,31 | 1,07× | +0,67 | -0,053 |
| 12 | `BUS_352x288_30_orig_01` | CIF (352×288) | 16,50 | 15,85 | +3,94 | 1,04× | +0,39 | -0,030 |
| 13 | `Cactus_416x240_60` | D (416×240) | 14,25 | 13,27 | +6,90 | 1,07× | +0,81 | -0,055 |
| 14 | `Foreman_352x288_30` | CIF (352×288) | 10,71 | 10,35 | +3,33 | 1,03× | +0,53 | -0,026 |
| 15 | `Kimono_416x240_24` | D (416×240) | 13,20 | 12,25 | +7,17 | 1,08× | +0,77 | -0,048 |
| 16 | `Mobcal_176x144_25` | QCIF (176×144) | 5,41 | 5,29 | +2,16 | 1,02× | +0,50 | -0,041 |
| 17 | `Mobcal_176x144_50` | QCIF (176×144) | 5,82 | 5,59 | +3,94 | 1,04× | +0,63 | -0,048 |
| 18 | `Mobcal_352x288_50` | CIF (352×288) | 19,01 | 18,46 | +2,90 | 1,03× | +0,21 | -0,016 |
| 19 | `MOBILE_176x144_15_orig_01` | QCIF (176×144) | 5,53 | 5,48 | +0,88 | 1,01× | +0,22 | -0,026 |
| 20 | `MOBILE_352x288_30_orig_01` | CIF (352×288) | 19,47 | 18,55 | +4,76 | 1,05× | +0,77 | -0,079 |
| 21 | `Parkrun_176x144_25` | QCIF (176×144) | 5,78 | 5,43 | +6,14 | 1,07× | +0,11 | -0,009 |
| 22 | `Parkrun_176x144_50` | QCIF (176×144) | 5,56 | 5,28 | +5,04 | 1,05× | -0,03 | +0,001 |
| 23 | `Parkrun_352x288_50` | CIF (352×288) | 20,16 | 19,62 | +2,71 | 1,03× | +0,20 | -0,018 |
| 24 | `ParkScene_416x240_24` | D (416×240) | 14,81 | 14,11 | +4,71 | 1,05× | +0,25 | -0,014 |
| 25 | `RaceHorses_416x240_30` | D (416×240) | 14,16 | 13,27 | +6,29 | 1,07× | +0,81 | -0,054 |
| 26 | `Vidyo1_176x144_60` | QCIF (176×144) | 3,73 | 3,45 | +7,43 | 1,08× | +0,65 | -0,056 |
| 27 | `Vidyo1_352x288_60` | CIF (352×288) | 9,19 | 8,72 | +5,14 | 1,05× | +1,23 | -0,092 |
| 28 | `Vidyo1_416x240_60` | D (416×240) | 8,87 | 8,14 | +8,30 | 1,09× | +1,13 | -0,086 |
| 29 | `Vidyo2_176x144_60` | QCIF (176×144) | 3,47 | 3,30 | +4,96 | 1,05× | +1,20 | -0,088 |
| 30 | `Vidyo2_352x288_60` | CIF (352×288) | 9,15 | 8,37 | +8,59 | 1,09× | +1,57 | -0,113 |
| 31 | `Vidyo2_416x240_60` | D (416×240) | 8,81 | 7,88 | +10,50 | 1,12× | +1,58 | -0,113 |
| 32 | `Vidyo3_176x144_60` | QCIF (176×144) | 3,74 | 3,49 | +6,74 | 1,07× | +1,05 | -0,085 |
| 33 | `Vidyo3_352x288_60` | CIF (352×288) | 9,57 | 8,82 | +7,84 | 1,09× | +0,77 | -0,052 |
| 34 | `Vidyo3_416x240_60` | D (416×240) | 8,99 | 8,44 | +6,15 | 1,07× | +0,53 | -0,037 |
| **TB** | **Trung bình toàn bộ 34 chuỗi** | — | **9,98** | **9,42** | **+5,96** | **1,06×** | **+0,70** | **-0,052** |

Hai quy luật chính rút ra từ bộ 34 chuỗi:
1. **Độ nhạy theo QP:** Mức tiết kiệm thời gian đạt đỉnh ở vùng QP trung bình (`QP 32`: `+6,47%`, `QP 27`: `+6,20%`). Ở `QP 22` (`+4,70%`), ảnh giữ nhiều chi tiết mịn nên mô hình Random Forest dự đoán xác suất `SPLIT` an toàn, ít kích hoạt dừng sớm để bảo vệ chất lượng ảnh. Ở `QP 37` (`+5,78%`), bản thân VTM 23.0 gốc đã tự dừng sớm nhiều khối lớn nên dư địa tiết kiệm thêm ít hơn.
2. **Phụ thuộc độ phân giải:** Class D (`416×240`) đạt `+6,92%` (nổi bật `BasketballPass` `+11,16%` tại `+0,56%` BD-Rate), cao hơn Class CIF (`+5,64%`) và QCIF (`+5,02%`). Nguyên nhân là ở khung hình nhỏ như QCIF (`176×144`), số khối sub-CTU `16×16` đến `32×32` nằm trọn trong biên ảnh rất ít (chỉ khoảng 1–2 CTU), khiến mô hình AI có ít cơ hội kích hoạt.

## 4.5. Đánh giá tổng quát hóa trên 18 chuỗi Modified CTC và 2 chuỗi UHD 4K (100% unseen)

Để kiểm chứng khả năng tổng quát hóa trên video độ phân giải cao từ HD đến UHD 4K hoàn toàn chưa từng xuất hiện trong tập huấn luyện, framework được chạy đối chứng đơn luồng (`--workers 1`) trên **18 chuỗi Modified CTC Subset (Class A–E)** và **2 chuỗi UHD 4K Xiph (`3840×2160`)**.

- Trên **18 chuỗi Modified CTC**, thời gian CPU trung bình giảm từ `115,51 s` xuống `104,72 s`, đạt Time Saving trung bình **`+8,81%`** (tăng tốc **`1,10×`**, cực đại **`+14,98%`** trên `BasketballDrive_1920x1080_50`) với BD-Rate chỉ **`+0,73%`** (`-0,042 dB` BD-PSNR).
- Trên **2 chuỗi UHD 4K Xiph**, framework đạt Time Saving trung bình **`+6,73%`** (tăng tốc **`1,07×`**) với BD-Rate cực thấp chỉ **`+0,11%`** (`-0,004 dB` BD-PSNR).

Hình 4.2, Bảng 4.4 và Bảng 4.5 trình bày chi tiết kết quả theo nhóm độ phân giải, theo mức QP và từng chuỗi.

![Hình 4.2: Hiệu năng theo lớp độ phân giải trên 18 chuỗi Modified CTC và 2 chuỗi UHD 4K](figures/f4_2_ctc_class.png)

**Bảng 4.4: Tổng hợp hiệu năng trên 18 chuỗi Modified CTC và 2 chuỗi UHD 4K (`--workers 1`, Hybrid `τ = 0,60`)**

| Phân nhóm | Danh mục | Số chuỗi | `ΔT` TB (%) | Speedup | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Modified CTC | HEVC Class A (2560×1600) | 2 | +9,29 | 1,10× | +0,61 | -0,033 |
| | Class B (1920×1080) | 5 | +10,43 | 1,12× | +0,53 | -0,021 |
| | Class E (1280×720) | 3 | +10,21 | 1,11× | +0,75 | -0,035 |
| | Class C (832×480) | 4 | +6,85 | 1,07× | +0,79 | -0,045 |
| | Class D (416×240) | 4 | +7,44 | 1,08× | +0,97 | -0,072 |
| Theo QP (18 chuỗi) | QP 22 (`192,99s → 175,56s`) | 18 | +7,60 | — | +0,73 (chung) | -0,042 (chung) |
| | QP 27 (`129,94s → 116,81s`) | 18 | +9,82 | — | — | — |
| | QP 32 (`86,16s → 78,36s`) | 18 | +8,89 | — | — | — |
| | QP 37 (`52,95s → 48,14s`) | 18 | +9,16 | — | — | — |
| **Tổng hợp CTC** | **18 chuỗi Modified CTC** | **18** | **+8,81** | **1,10×** | **+0,73** | **-0,042** |
| **UHD 4K** | **UHD 4K Xiph (3840×2160)** | **2** | **+6,73** | **1,07×** | **+0,11** | **-0,004** |

**Bảng 4.5: Kết quả chi tiết từng chuỗi trên 18 chuỗi Modified CTC và 2 chuỗi UHD 4K (`--workers 1`)**

| STT | Tên chuỗi video | Độ phân giải | Anchor (s) | Fast (s) | `ΔT` (%) | BD-Rate (%) | BD-PSNR (dB) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `Traffic_2560x1600_30_crop` | 2560×1600 | 379,16 | 344,98 | +9,01 | +0,66 | -0,034 |
| 2 | `PeopleOnStreet_2560x1600_30_crop` | 2560×1600 | 383,84 | 347,07 | +9,58 | +0,57 | -0,032 |
| 3 | `BasketballDrive_1920x1080_50` | 1920×1080 | 167,44 | 142,37 | +14,98 | +0,87 | -0,025 |
| 4 | `BQTerrace_1920x1080_60` | 1920×1080 | 200,96 | 188,52 | +6,19 | +0,72 | -0,039 |
| 5 | `Cactus_1920x1080_50` | 1920×1080 | 219,14 | 198,54 | +9,40 | +0,56 | -0,021 |
| 6 | `Kimono1_1920x1080_24` | 1920×1080 | 98,76 | 87,17 | +11,74 | +0,24 | -0,009 |
| 7 | `ParkScene_1920x1080_24` | 1920×1080 | 216,87 | 195,52 | +9,84 | +0,24 | -0,011 |
| 8 | `FourPeople_1280x720_60` | 1280×720 | 62,07 | 56,41 | +9,12 | +0,65 | -0,035 |
| 9 | `Johnny_1280x720_60` | 1280×720 | 43,97 | 39,54 | +10,09 | +0,63 | -0,024 |
| 10 | `KristenAndSara_1280x720_60` | 1280×720 | 46,49 | 41,18 | +11,41 | +0,97 | -0,047 |
| 11 | `BasketballDrill_832x480_50` | 832×480 | 42,75 | 39,37 | +7,90 | +1,66 | -0,081 |
| 12 | `BQMall_832x480_60` | 832×480 | 45,93 | 42,04 | +8,46 | +0,51 | -0,028 |
| 13 | `PartyScene_832x480_50` | 832×480 | 68,73 | 67,06 | +2,43 | +0,45 | -0,035 |
| 14 | `RaceHorses_832x480_30` | 832×480 | 49,25 | 45,01 | +8,60 | +0,54 | -0,036 |
| 15 | `BlowingBubbles_416x240_50` | 416×240 | 17,45 | 16,37 | +6,16 | +0,83 | -0,052 |
| 16 | `BQSquare_416x240_60` | 416×240 | 14,31 | 13,45 | +5,99 | +1,69 | -0,148 |
| 17 | `BasketballPass_416x240_50` | 416×240 | 8,03 | 7,12 | +11,34 | +0,56 | -0,036 |
| 18 | `RaceHorses_416x240_30` | 416×240 | 14,04 | 13,16 | +6,27 | +0,81 | -0,054 |
| 4K-1 | `crowd_run_2160p50.y4m` | 3840×2160 | 871,82 | 798,97 | +8,36 | +0,14 | -0,005 |
| 4K-2 | `ducks_take_off_2160p50.y4m` | 3840×2160 | 1285,61 | 1219,94 | +5,11 | +0,08 | -0,003 |

*Ghi chú: Ở Bảng 4.4, hàng theo QP của 18 chuỗi sử dụng trung bình không trọng số từng chuỗi theo tổng thời gian (`+7,60%` tại QP 22) như trong công thức báo cáo chính thức, hơi khác với tỉ lệ tổng hợp trực tiếp `(192,99 − 175,56)/192,99 = +9,03%`.*

Kết quả cho thấy hiệu năng tăng tốc nổi bật nhất ở nhóm video độ phân giải HD (`Class B 1080p`: `+10,43%`, `Class E 720p`: `+10,21%`) và `Class A` (`+9,29%`), nơi khung hình có nhiều vùng đồng nhất rộng giúp Random Forest dừng sớm hiệu quả ở cấp `32×32` và `16×32`, trong khi tỉ lệ overhead của hai hook trở nên không đáng kể.

## 4.6. Thực nghiệm bóc tách (Ablation Study) và quét ngưỡng runtime

Để tách bạch đóng góp riêng của từng module, thực nghiệm bóc tách và quét ngưỡng được thực hiện đơn luồng (`--workers 1`) trên **6 chuỗi JVET CTC đại diện**: `Traffic` (Class A), `Cactus` (Class B), `FourPeople` (Class E), `BQMall` và `BasketballDrill` (Class C), `BQSquare` (Class D).

**Bảng 4.6: Kết quả thực nghiệm bóc tách (Ablation) trên 6 chuỗi JVET CTC (`τ = 0,60`, `--workers 1`)**

| Cấu hình | Cờ CLI | `ΔT` TB (%) | Speedup | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Chỉ Sobel | `--FastSobelIntra=1 --FastAIQTMT=0` | +4,07 | 1,04× | +0,64 | -0,040 |
| Chỉ AI (`τ = 0,60`) | `--FastSobelIntra=0 --FastAIQTMT=1` | +4,15 | 1,04× | +0,18 | -0,009 |
| **Hybrid (Kết hợp)** | `--FastSobelIntra=1 --FastAIQTMT=1` | **+8,41** | **1,09×** | **+0,96** | **-0,058** |

![Hình 4.3: Thực nghiệm bóc tách (Ablation) trên 6 chuỗi đại diện: (a) Time Saving và (b) BD-Rate](figures/f4_3_ablation.png)

Từ Bảng 4.6 và Hình 4.3, có thể thấy hai module đóng góp gần ngang nhau vào tốc độ (`+4,07%` và `+4,15%`), và khi kết hợp ở chế độ Hybrid đạt **`+8,41%`** (gần cộng tính so với tổng `4,07% + 4,15% = 8,22%`). Về mặt chất lượng nén, module AI đạt BD-Rate rất thấp (`+0,18%`), còn module Sobel đóng góp `+0,64%`; khi kết hợp, tương tác chéo giữa hai quyết định RDO tạo ra BD-Rate `+0,96%`, vẫn giữ an toàn dưới ngưỡng `1%`.

Bảng 4.7 và Hình 4.4 khảo sát thêm độ nhạy của encoder theo ngưỡng runtime `--FastAIQTMTThresh` trong dải `τ ∈ {0,70; 0,65; 0,60; 0,55; 0,50}`.

**Bảng 4.7: Độ nhạy của encoder Hybrid theo ngưỡng `τ` trên 6 chuỗi JVET CTC (`--workers 1`)**

| Ngưỡng `τ` | `ΔT` TB (%) | Speedup | BD-Rate TB (%) | BD-PSNR TB (dB) |
| :---: | :---: | :---: | :---: | :---: |
| 0,70 | +5,69 | 1,06× | +0,83 | -0,051 |
| 0,65 | +6,38 | 1,07× | +0,75 | -0,047 |
| **0,60 (Mặc định)** | **+8,41** | **1,09×** | **+0,96** | **-0,058** |
| 0,55 | +9,65 | 1,11× | +1,11 | -0,066 |
| 0,50 | +13,16 | 1,15× | +1,39 | -0,080 |

![Hình 4.4: Đường cong đánh đổi giữa Time Saving và BD-Rate khi thay đổi ngưỡng τ](figures/f4_4_threshold_tradeoff.png)

Khi hạ ngưỡng từ `0,60` xuống `0,50`, mức tiết kiệm thời gian tăng mạnh lên **`+13,16%`** (`1,15×`), nhưng BD-Rate vượt ngưỡng `1%` lên `+1,39%`. Ngược lại, ngưỡng **`τ = 0,60`** (đã được chọn trước trên tập Validation độc lập) cho điểm cân bằng tối ưu với BD-Rate `+0,96% < 1%`.

## 4.7. Kiểm chứng đa frame (B1) và đo Profiling Overhead (B3)

### 4.7.1. Kiểm chứng đa frame lặp 5 lần ghim lõi CPU (B1)

Để xác nhận kết quả lấy mẫu 1 frame không bị sai lệch so với mã hóa nhiều frame liên tiếp và kiểm tra độ ổn định thống kê, thực nghiệm B1 chạy mã hóa **16 frame** (`TemporalSubsampleRatio = 8`, `-f 121`, `FrameSkip = 0`) qua 4 mức QP trên 6 chuỗi đại diện, lặp **5 lần** trên cùng 1 lõi CPU cố định (`taskset`) và đảo xen kẽ thứ tự Anchor/Fast theo từng lượt lặp (`120/120` tác vụ hoàn tất qua các job `232977`, `232978`, `243262` và recheck `250841`). Bảng 4.8 và Hình 4.5 trình bày kết quả.

**Bảng 4.8: Kết quả kiểm chứng đa frame (16 frame, 5 lần lặp ghim lõi) trên 6 chuỗi đại diện**

| Chuỗi video | Độ phân giải | `ΔT` TB ± Độ lệch chuẩn (%) | BD-Rate (%) | BD-PSNR (dB) |
| :--- | :---: | :---: | :---: | :---: |
| `Traffic` | 2560×1600 | +10,19 ± 0,53 | +0,64 | -0,033 |
| `Cactus` | 1920×1080 | +11,13 ± 0,61 | +0,62 | -0,022 |
| `FourPeople` | 1280×720 | +9,86 ± 0,23 | +0,78 | -0,043 |
| `BQMall` | 832×480 | +9,33 ± 1,22 | +0,74 | -0,042 |
| `BasketballDrill` | 832×480 | +9,67 ± 0,94 | +1,33 | -0,063 |
| `BQSquare` | 416×240 | +8,00 ± 0,45 | +1,79 | -0,155 |
| **Trung bình (5 lần lặp, 6 chuỗi)** | — | **+9,69 ± 0,48** | **+0,98** | **-0,060** |

![Hình 4.5: Kiểm chứng đa frame (16 frame, 5 lần lặp ghim lõi) trên 6 chuỗi đại diện](figures/f4_5_b1_multiframe.png)

Năm lần lặp cho kết quả rất nhất quán (`+10,07%`, `+9,31%`, `+10,05%`, `+9,05%`, `+9,98%`), đạt trung bình **`+9,69% ± 0,48%`** (`1,11×` speedup) với BD-Rate **`+0,98%`**, hoàn toàn tương đồng với xu hướng đo 1 frame (`+8,41%` trên cùng 6 chuỗi).

### 4.7.2. Đo chi phí thực thi riêng của hai module (B3 Profiling)

Thực nghiệm B3 gắn bộ đếm thời gian độ phân giải cao trực tiếp quanh hai hook (chạy ghim 1 lõi CPU) trên 4 chuỗi tại `QP ∈ {22, 27, 32, 37}` để định lượng chính xác chi phí phụ thêm (overhead) của chính hai module (Bảng 4.9 và Hình 4.6).

**Bảng 4.9: Kết quả đo Profiling Overhead của hai module Sobel và Random Forest (B3)**

| Chuỗi (Số frame) | QP | Thời gian User (s) | AI RF (ms) | Số lượt AI | Sobel (ms) | Số lượt Sobel | Tổng Overhead (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Vidyo1_QCIF` (4) | 22 | 4,6110 | 0,743 | 410 | 31,616 | 21.898 | 0,7018% |
| | 27 | 4,0500 | 0,807 | 459 | 32,913 | 20.256 | 0,8326% |
| | 32 | 3,1820 | 0,744 | 420 | 29,068 | 17.797 | 0,9369% |
| | 37 | 2,5480 | 0,724 | 463 | 27,817 | 14.929 | 1,1202% |
| `Mobcal_QCIF` (4) | 22 | 0,2570 | 0,125 | 82 | 0,438 | 276 | 0,2192% |
| | 27 | 0,2210 | 0,101 | 58 | 0,300 | 160 | 0,1816% |
| | 32 | 0,2150 | 0,087 | 50 | 0,272 | 141 | 0,1670% |
| | 37 | 0,1730 | 0,077 | 42 | 0,244 | 131 | 0,1859% |
| `BQSquare` (4) | 22 | 18,3790 | 2,544 | 1.280 | 126,583 | 84.683 | 0,7026% |
| | 27 | 15,0400 | 2,618 | 1.503 | 129,385 | 81.697 | 0,8777% |
| | 32 | 11,1550 | 2,591 | 1.505 | 116,914 | 69.711 | 1,0713% |
| | 37 | 9,0350 | 2,527 | 1.521 | 111,496 | 59.924 | 1,2620% |
| `FourPeople` (2) | 22 | 94,3120 | 25,969 | 17.825 | 1.057,838 | 545.898 | 1,1492% |
| | 27 | 59,8770 | 22,568 | 15.008 | 859,090 | 385.329 | 1,4724% |
| | 32 | 42,0530 | 20,086 | 14.283 | 730,866 | 302.558 | 1,7857% |
| | 37 | 29,1250 | 18,837 | 13.444 | 595,164 | 217.831 | 2,1082% |

![Hình 4.6: Tỉ lệ overhead của Sobel và Random Forest theo QP và chuỗi video](figures/f4_6_b3_overhead.png)

Tổng chi phí thực thi của cả hai module chỉ chiếm từ **`0,167%` đến `2,108%`** thời gian CPU `[user]`. Riêng `CuSplitPredictor` tiêu tốn tối đa **`0,065%`** tổng thời gian (`0,077–25,969 ms` qua `42–17.825` lượt gọi), chứng minh việc nhúng 12 cây Random Forest dạng mã C++ thuần gần như không tạo gánh nặng tính toán. Phần lớn overhead (`74,8%–98,0%`) nằm ở vòng lặp Sobel trên từng CU (`0,244–1.057,838 ms`). Kết quả này cũng giải thích rõ hai hiện tượng ở Mục 4.4: ở `QP 22` overhead tỉ lệ thấp (`0,22%–1,15%`) nên mức giảm tốc độ thấp đến từ ngưỡng bảo toàn `τ = 0,60`, còn ở QCIF chỉ có `42–463` lượt gọi AI qua 4 frame nên dư địa cắt tỉa QTMT bị giới hạn bởi số khối `16/32` ít ỏi.

## 4.8. So sánh với các công trình liên quan (SOTA) và thảo luận

Bảng 4.10 đối chiếu kết quả thực nghiệm của đồ án trên VTM 23.0 với các công trình tối ưu VVC All-Intra tiêu biểu đã công bố.

**Bảng 4.10: Đối chiếu với các công trình giảm độ phức tạp VVC All-Intra tiêu biểu**

| Phương pháp | Nền tảng | Kỹ thuật | `ΔT` TB (%) | BD-Rate TB (%) |
| :--- | :--- | :--- | :---: | :---: |
| Park & Kang (2019) | VTM 4.0 | Context-based TT Pruning | 25,29–73,98 | -0,04–+1,93 |
| Yang et al. (2020) | VTM 2.0 | Decision Tree + Gradient | 62,46 | +1,93 |
| Tissier et al. (2020) | VTM 5.0/6.1 | CNN (64×64) | 51,0–51,5 | +1,20–+1,45 |
| Saldanha et al. (2022) | VTM 10.0 | Configurable LightGBM | 44,65 (35,2–61,3) | +1,32 (+0,46–+2,43) |
| **Đề xuất (34 chuỗi, 1-w)** | **VTM 23.0** | **Sobel 10-bit + 12-Tree RF** | **5,96** | **+0,70** |
| **Đề xuất (Modified CTC 18 chuỗi, 1-w)** | **VTM 23.0** | **Sobel 10-bit + 12-Tree RF** | **8,81** | **+0,73** |
| **Đề xuất (UHD 4K Xiph, 1-w)** | **VTM 23.0** | **Sobel 10-bit + 12-Tree RF** | **6,73** | **+0,11** |
| **Đề xuất (B1 16-frame, 5-rep)** | **VTM 23.0** | **Sobel 10-bit + 12-Tree RF** | **9,69 ± 0,48** | **+0,98** |

Một đánh giá trung thực là các công trình trước đạt mức tiết kiệm thời gian tuyệt đối cao hơn (44%–62%, tỉ số `ΔT / BD-Rate` khoảng 32–43 so với 8,5–12,1 của đồ án) vì hai lý do chính: (1) chúng được thử nghiệm trên các phiên bản VTM cũ (VTM 2.0–10.0) vốn ít công cụ tăng tốc mặc định hơn nhiều so với VTM 23.0 (`LCTUFast`, `PBIntraFast`, `ISPFast`, `FastMIP`, `FastLFNST`, `AMaxBT`, `TransformSkipFast` đều đã bật sẵn); và (2) mô hình AI của đồ án hiện mới dừng sớm `NO_SPLIT` trên khối `16×16`–`32×32` với ngưỡng bảo thủ `τ = 0,60` thay vì tỉa cả khối `64×64` hay tỉa hướng MTT (`BT_H/TT_H` vs `BT_V/TT_V`). Đổi lại, framework đề xuất đạt **BD-Rate cực thấp (`+0,11%` đến `+0,98%`)**, hoạt động trực tiếp trong VTM 23.0 không cần thư viện ngoài, bảo toàn hoàn toàn Dual-Tree và đạt bit-exact parity khi tắt cờ.


# CHƯƠNG 5. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 5.1. Kết quả đạt được

Đồ án đã hoàn thành toàn bộ mục tiêu đề ra, xây dựng thành công một **framework mã hóa All-Intra nhanh** tích hợp trực tiếp vào phần mềm tham chiếu chuẩn **VTM 23.0** của chuẩn nén video VVC/H.266. Các kết quả chính đạt được gồm:

1. **Hoàn thiện hai module tối ưu bổ trợ cho hai nút thắt của VTM 23.0 All-Intra:**
   - **Module Sobel Fast Intra (`IntraSearch.cpp`):** Sử dụng toán tử Sobel 3×3 chuẩn hóa theo internal bit-depth 10-bit về thang 8-bit, thích ứng ngưỡng động theo tham số lượng tử hóa `QP` và độ phức tạp khung hình thông qua bộ đệm POC an toàn đa luồng, ánh xạ vector hướng cạnh trực tiếp qua bảng góc chuẩn `kAngTable[17]`, bảo toàn tối đa 6 Most Probable Modes (MPM) và bỏ qua vòng tinh chỉnh mode lẻ Hadamard SATD thứ hai.
   - **Module AI Random Forest QTMT (`EncCu.cpp`, `CuSplitPredictor.h`):** Xây dựng quy trình trích xuất và làm sạch dữ liệu hoàn toàn tách biệt trên 21 chuỗi `extra_y4m` (từ 180.649 bản ghi xuống 80.000 mẫu sạch cân bằng 4 mức `QP ∈ {22, 27, 32, 37}`), tách tập train/validation/test theo chuỗi video (`GroupShuffleSplit` 14/3/4) để loại bỏ hoàn toàn rò rỉ dữ liệu. Mô hình 12 cây Random Forest độ sâu 6 đạt Accuracy 79,22% (AUC-ROC 0,8524) tại `0,50` và được hiệu chỉnh ngưỡng bất đối xứng `τ = 0,60` trên tập validation (SPLIT Recall 97,42%, NO_SPLIT Precision 82,70%), xuất thành header C++ độc lập 107,3 KB với cơ chế bảo vệ Dual-Tree và đánh giá 1 lần cho mỗi CU.
2. **Tích hợp sạch, một bản thực thi duy nhất và bảo toàn tính đúng đắn tuyệt đối:**
   - Toàn bộ thay đổi chỉ gói gọn trong 7 tệp C++ sửa đổi và 1 tệp header mới phía encoder; không sửa bất kỳ tệp nào trong `CommonLib` hay `DecoderLib`.
   - Điều khiển linh hoạt tại runtime qua 3 cờ `--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`; đạt **bit-exact parity 16/16** (`cmp -s` + `SHA-256`) với VTM 23.0 gốc khi tắt cờ và giải mã sạch 0 lỗi bằng `DecoderApp`.
3. **Kết quả thực nghiệm nhất quán trên nhiều tập dữ liệu độc lập (đo đơn luồng HPC):**
   - **34 chuỗi chuẩn (QCIF/CIF/WQVGA):** Giảm trung bình **`+5,96%`** thời gian CPU (`1,06×`, dương trên 34/34 chuỗi, đỉnh `+11,51%`) với BD-Rate **`+0,70%`** (`-0,052 dB`).
   - **18 chuỗi Modified CTC Subset (100% unseen):** Giảm trung bình **`+8,81%`** (`1,10×`, đỉnh `+14,98%` trên `BasketballDrive_1920x1080_50`) với BD-Rate **`+0,73%`** (`-0,042 dB`).
   - **2 chuỗi UHD 4K Xiph (100% unseen):** Giảm trung bình **`+6,73%`** (`1,07×`) với BD-Rate **`+0,11%`** (`-0,004 dB`).
   - **Kiểm chứng đa frame 16 frame lặp 5 lần ghim lõi (B1):** Đạt **`+9,69% ± 0,48%`** (`1,11×`) với BD-Rate **`+0,98%`**.
   - **Đo chi phí thực thi (B3 Profiling):** Tổng overhead của hai module chỉ chiếm **`0,167%–2,108%`** thời gian CPU, trong đó riêng Random Forest chỉ chiếm tối đa `0,065%`.

## 5.2. Hạn chế tồn tại

Bên cạnh những kết quả khả quan, đồ án vẫn còn một số hạn chế cần nhìn nhận khách quan:

1. **Giới hạn phạm vi can thiệp của mô hình AI:** Bộ phân loại Random Forest hiện chỉ áp dụng dừng sớm `NO_SPLIT` trên các khối Luma `16×16`, `16×32`, `32×16`, `32×32`, chưa xử lý nhánh chia ở cấp `64×64` và chưa loại bỏ riêng từng hướng chia MTT (`BT_H/TT_H` so với `BT_V/TT_V`) khi khối vẫn cần chia tiếp. Do đó, tổng mức tiết kiệm thời gian còn khiêm tốn (`~6%–10%`) so với các phương pháp tỉa sâu toàn cây.
2. **Ngưỡng `τ` cố định và hằng số Sobel chỉnh tay:** Ngưỡng xác suất `τ = 0,60` được giữ cố định cho mọi mức QP và độ phân giải, trong khi tại `QP 22` hay chuỗi kết cấu dày đặc (`PartyScene`, `BQSquare`), đặc tính RDO thay đổi đáng kể. Các tham số cắt tỉa Sobel (`R = 0,28`, `θ_pixel`, `θ_flat`) được thiết kế theo heuristic thay vì tối ưu tự động.
3. **Phạm vi lấy mẫu và đối chứng:** Các bộ benchmark quy mô lớn (34 chuỗi, 18 chuỗi CTC, 2 chuỗi 4K) mới lấy mẫu đại diện 1 frame tại `FrameSkip = 60` (dù đã kiểm chứng xu hướng bằng thực nghiệm 16 frame B1); chưa thực hiện benchmark toàn chuỗi đầy đủ theo chuẩn JVET CTC (tất cả frame) cũng như chưa chạy đối chứng trực tiếp trên cùng baseline VTM 23.0 với các thuật toán SOTA khác hoặc các preset tốc độ có sẵn của VTM.
4. **Giới hạn cấu hình All-Intra và chưa vector hóa AVX2:** Vòng lặp Sobel trên từng CU hiện chiếm `74,8%–98,0%` tổng overhead của hai hook do chưa được viết bằng tập lệnh SIMD AVX2. Ngoài ra, framework chưa hỗ trợ cấu hình mã hóa liên khung (Inter-frame: Random Access, Low-Delay B/P).

## 5.3. Hướng phát triển tiếp theo

Từ những kết quả và hạn chế đã phân tích, đề tài có thể mở rộng theo bốn hướng cụ thể sau:

1. **Tỉa hướng phân hoạch MTT (`BT_H/TT_H` vs `BT_V/TT_V`) và mở rộng lên khối `64×64`:** Khai thác mô hình đa lớp (hoặc hai bộ phân loại nhị phân tách biệt: dừng sớm `NO_SPLIT` và chọn hướng ngang/dọc) kết hợp thêm các đặc trưng ngữ cảnh chi phí RDO sẵn có (`bestCS->cost` sau `NO_SPLIT`, `qtDepth`, `btDepth` và độ sâu khối lân cận trái/trên) để nâng mức tiết kiệm thời gian lên `25%–40%` mà vẫn giữ BD-Rate quanh `1,5%`.
2. **Ngưỡng thích ứng theo QP và độ phân giải `τ(QP)`:** Xây dựng hàm ngưỡng động `τ` phụ thuộc vào `QP` (nới nhẹ ở `QP 27/32`, thắt chặt ở `QP 22` hoặc vùng chi tiết cao như `BQSquare`) nhằm cải thiện đường cong đánh đổi RD-Speedup.
3. **Vector hóa SIMD AVX2 cho Sobel và `extractFeatures`:** Chuyển vòng lặp tính Sobel 3×3 và rút trích 16 đặc trưng sang các hàm nội tại AVX2 (tương tự thư mục `source/Lib/CommonLib/x86`) để giảm tối đa phần overhead `0,17%–2,11%`.
4. **Đánh giá toàn chuỗi JVET CTC và mở rộng sang Inter-frame (RA/LDB):** Chạy thực nghiệm toàn chuỗi theo đầy đủ quy chuẩn JVET CTC, vẽ đường cong Pareto so sánh với các tùy chọn tốc độ tích hợp của VTM 23.0, và nghiên cứu mô hình dừng sớm cho P/B-slice dựa trên thông tin vector chuyển động và chi phí Merge/Skip.


# TÀI LIỆU THAM KHẢO

[1] B. Bross, Y.-K. Wang, Y. Ye, S. Liu, J. Chen, G. J. Sullivan, and J.-R. Ohm, "Overview of the Versatile Video Coding (VVC) Standard and Its Applications," *IEEE Transactions on Circuits and Systems for Video Technology*, vol. 31, no. 10, pp. 3736–3764, Oct. 2021, doi: 10.1109/TCSVT.2021.3101953.

[2] Joint Video Experts Team (JVET), "VVC Test Model (VTM) Reference Software, Version 23.0," Tag `VTM-23.0`, commit `8fc967501`, 2024. [Online]. Available: https://vcgit.hhi.fraunhofer.de/jvet/VVCSoftware_VTM

[3] F. Bossen, J. Boyce, K. Suehring, X. Li, and V. Seregin, "VTM Common Test Conditions and Software Reference Configurations for SDR Video," Joint Video Experts Team (JVET), Tech. Rep. JVET-T2010, Oct. 2020.

[4] G. Bjøntegaard, "Calculation of Average PSNR Differences Between RD-Curves," ITU-T VCEG, Tech. Rep. VCEG-M33, Apr. 2001.

[5] A. M. Tourapis, D. Singer, Y. Su, and K. Mammou, "BD-rate/BD-PSNR Excel extensions," Joint Video Experts Team (JVET), Doc. JVET-H0030, Oct. 2017.

[6] F. N. Fritsch and R. E. Carlson, "Monotone Piecewise Cubic Interpolation," *SIAM Journal on Numerical Analysis*, vol. 17, no. 2, pp. 238–246, Apr. 1980.

[7] L. Breiman, "Random Forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, Oct. 2001, doi: 10.1023/A:1010933404324.

[8] F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

[9] M. Jamali and S. Coulombe, "Fast HEVC Intra Mode Decision Based on RDO Cost Prediction," *IEEE Transactions on Broadcasting*, vol. 65, no. 1, pp. 109–122, Mar. 2019, doi: 10.1109/TBC.2018.2847464.

[10] H. Yang, L. Shen, X. Dong, Q. Ding, P. An, and G. Jiang, "Low-Complexity CTU Partition Structure Decision and Fast Intra Mode Decision for Versatile Video Coding," *IEEE Transactions on Circuits and Systems for Video Technology*, vol. 30, no. 6, pp. 1668–1682, Jun. 2020, doi: 10.1109/TCSVT.2019.2904198.

[11] T. Fu, H. Zhang, F. Mu, and H. Chen, "Fast CU Partitioning Algorithm for H.266/VVC Intra-Frame Coding," in *Proc. IEEE International Conference on Multimedia and Expo (ICME)*, Jul. 2019, pp. 55–60, doi: 10.1109/ICME.2019.00018.

[12] S.-H. Park and J.-W. Kang, "Context-Based Ternary Tree Decision Method in Versatile Video Coding for Fast Intra Coding," *IEEE Access*, vol. 7, pp. 172597–172605, 2019, doi: 10.1109/ACCESS.2019.2956196.

[13] A. Tissier, W. Hamidouche, J. Vanne, F. Galpin, and D. Ménard, "CNN Oriented Complexity Reduction of VVC Intra Encoder," in *Proc. IEEE International Conference on Image Processing (ICIP)*, Oct. 2020, pp. 3139–3143, doi: 10.1109/ICIP40778.2020.9190797.

[14] T. Li, M. Xu, R. Tang, Y. Chen, and Q. Xing, "DeepQTMT: A Deep Learning Approach for Fast QTMT-Based CU Partition of Intra-Mode VVC," *IEEE Transactions on Image Processing*, vol. 30, pp. 5377–5390, 2021.

[15] M. Saldanha, G. Sanchez, C. Marcon, and L. Agostini, "Configurable Fast Block Partitioning for VVC Intra Coding Using Light Gradient Boosting Machine," *IEEE Transactions on Circuits and Systems for Video Technology*, vol. 32, no. 6, pp. 3947–3960, Jun. 2022, doi: 10.1109/TCSVT.2021.3108671.

[16] A. Tissier, W. Hamidouche, S. Belhadj Dit Mdalsi, J. Vanne, F. Galpin, and D. Ménard, "Machine Learning Based Efficient QT-MTT Partitioning Scheme for VVC Intra Encoders," *IEEE Transactions on Circuits and Systems for Video Technology*, vol. 33, no. 8, pp. 4279–4293, Aug. 2023, doi: 10.1109/TCSVT.2022.3232385.

[17] A. Feng, K. Liu, D. Liu, L. Li, and F. Wu, "Partition Map Prediction for Fast Block Partitioning in VVC Intra-Frame Coding," *IEEE Transactions on Image Processing*, vol. 32, pp. 2237–2251, 2023, doi: 10.1109/TIP.2023.3266165.

[18] Y. Song, S. Cheng, M. Wang, and X. Peng, "Fast CU Partition for VVC Intra-Frame Coding via Texture Complexity," *IEEE Signal Processing Letters*, vol. 31, pp. 959–963, 2024, doi: 10.1109/LSP.2024.3383282.

# PHỤ LỤC A. HƯỚNG DẪN BIÊN DỊCH VÀ TÁI LẬP THỰC NGHIỆM

## A.1. Cấu trúc thư mục dự án

```text
E:\VVCSoftware_VTM\
├── bin/vs18/msvc-19.51/x86_64/release/   # EncoderApp.exe, DecoderApp.exe (Windows Release AVX2)
├── cfg/                                  # Cấu hình chuẩn JVET (encoder_intra_vtm.cfg)
├── data/                                 # Tập dữ liệu CU, mô hình .joblib, kết quả CSV
├── document/
│   ├── thesis/                           # Báo cáo đồ án tốt nghiệp (.docx, .md, figures/)
│   ├── paper/                            # Bản thảo bài báo khoa học (EN/VI) và script sinh hình
│   ├── paper_review/                     # 12 báo cáo thực nghiệm chi tiết (Track A, B1, B2, B3)
│   ├── reports/                          # Báo cáo tổng hợp (BAO_CAO_DO_AN, BAO_CAO_SO_SANH_VTM, PAPER_REVIEW_SUMMARY)
│   ├── guides/                           # Hướng dẫn vận hành, Q&A bảo vệ và nhật ký HPC
│   └── vtm_ref/                          # Tài liệu tham chiếu chính thức VTM 23.0
├── scripts/                              # extract_dataset.py, train_cu_model.py, benchmark_sobel.py, bd_rate.py, play_yuv.py
└── source/                               # Mã nguồn C++ VTM 23.0 (7 tệp sửa + CuSplitPredictor.h)
```

## A.2. Tham số dòng lệnh mới của `EncoderApp`

- `--FastSobelIntra=1|0` (mặc định `1`): Bật hoặc tắt module cắt tỉa chế độ Intra bằng Sobel thích ứng.
- `--FastAIQTMT=1|0` (mặc định `1`): Bật hoặc tắt module dừng sớm phân hoạch QTMT bằng Random Forest 12 cây.
- `--FastAIQTMTThresh=<float>` (mặc định `0.60`): Ngưỡng xác suất `NO_SPLIT` để kích hoạt dừng sớm.

Ví dụ chạy bốn chế độ từ cùng một tệp thực thi:
- Anchor (trùng từng bit với VTM 23.0 gốc): `--FastSobelIntra=0 --FastAIQTMT=0`
- Chỉ Sobel: `--FastSobelIntra=1 --FastAIQTMT=0`
- Chỉ AI QTMT: `--FastSobelIntra=0 --FastAIQTMT=1`
- Hybrid (mặc định): `--FastSobelIntra=1 --FastAIQTMT=1 --FastAIQTMTThresh=0.60`

## A.3. Các lệnh chính để biên dịch và tái lập thực nghiệm

```text
# 1. Biên dịch bản Release x64 trên Windows (MSVC 19.51, AVX2)
build.bat

# 2. Kiểm thử nhanh mã hóa + giải mã DecoderApp (64x64, QP 32)
run_test.bat

# 3. Trích xuất dữ liệu CU chuẩn Anchor từ tập video độc lập
python scripts/extract_dataset.py --folder VideoSequences/extra_y4m --frames 1 --frame_skip 60 --qp 22 27 32 37

# 4. Làm sạch, cân bằng 4 QP, huấn luyện RF và sinh source/Lib/EncoderLib/CuSplitPredictor.h
python scripts/train_cu_model.py

# 5. Chạy benchmark đơn luồng đối chứng Anchor vs Hybrid trên 34 chuỗi chuẩn
python scripts/benchmark_sobel.py --mode hybrid --workers 1 --frame_skip 60 --frames 1 --qps 22 27 32 37 --update_report
```
