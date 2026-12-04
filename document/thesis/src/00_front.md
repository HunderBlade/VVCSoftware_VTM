#! LỜI CẢM ƠN

Trong suốt quá trình thực hiện đồ án, em đã nhận được rất nhiều sự giúp đỡ, động viên và hỗ trợ quý báu.

Trước hết, em xin bày tỏ lòng biết ơn sâu sắc đến **[Học hàm, học vị và họ tên giảng viên hướng dẫn]**, người đã tận tình định hướng đề tài, góp ý về phương pháp nghiên cứu, cách tổ chức thực nghiệm và hỗ trợ em tiếp cận hạ tầng tính toán hiệu năng cao (HPC) để hoàn thành các thí nghiệm có quy mô lớn trong đồ án này.

Em xin chân thành cảm ơn quý thầy cô **[Khoa / Bộ môn]**, **[Tên trường]** đã truyền đạt những kiến thức nền tảng về xử lý ảnh, xử lý tín hiệu số, học máy và kỹ thuật phần mềm, giúp em có đủ hành trang để thực hiện một đề tài gắn liền với phần mềm tham chiếu của một chuẩn nén video quốc tế.

Em cũng xin gửi lời cảm ơn đến nhóm chuyên gia JVET (Joint Video Experts Team) và cộng đồng phát triển phần mềm VTM đã công bố mã nguồn mở, tài liệu kỹ thuật và các điều kiện thử nghiệm chung, là nền tảng để đồ án có thể được xây dựng và đánh giá một cách khách quan.

Cuối cùng, em xin cảm ơn gia đình và bạn bè đã luôn động viên, tạo điều kiện tốt nhất để em hoàn thành đồ án.

Mặc dù đã rất cố gắng, đồ án chắc chắn không tránh khỏi những thiếu sót. Em rất mong nhận được những ý kiến đóng góp của quý thầy cô để đề tài được hoàn thiện hơn.

*[Địa điểm], ngày ... tháng ... năm 20...*

*Sinh viên thực hiện*

**[Họ và tên sinh viên]**

#! NHẬN XÉT CỦA GIẢNG VIÊN HƯỚNG DẪN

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

#! TÓM TẮT ĐỒ ÁN

Chuẩn mã hóa video đa năng VVC/H.266 đạt hiệu quả nén cao hơn đáng kể so với HEVC/H.265 nhờ cấu trúc phân hoạch khối Quad-Tree with nested Multi-Type Tree (QTMT) và 67 chế độ dự đoán trong khung hình (intra). Tuy nhiên, cái giá phải trả là độ phức tạp tính toán của bộ mã hóa tăng rất mạnh, đặc biệt ở cấu hình All-Intra, nơi bộ mã hóa phải tối ưu tỉ lệ – méo (Rate-Distortion Optimization, RDO) đệ quy qua nhiều tầng phân hoạch và nhiều chế độ dự đoán.

Đồ án này thiết kế, cài đặt và đánh giá một **framework mã hóa All-Intra nhanh** được tích hợp trực tiếp vào phần mềm tham chiếu **VTM 23.0**. Framework gồm hai module bổ trợ nhau: (1) **module cắt tỉa chế độ intra dựa trên phân tích biên Sobel 3×3**, được chuẩn hóa theo độ sâu bit nội bộ 10-bit, thích ứng theo QP và độ phức tạp nội dung khung hình, ánh xạ hướng biên sang đúng bảng góc của VVC, đồng thời luôn bảo toàn các Most Probable Modes (MPM); và (2) **module dừng sớm phân hoạch QTMT bằng Random Forest** gồm 12 cây độ sâu 6, được huấn luyện trên 80.000 mẫu CU kích thước 16×16 đến 32×32 cân bằng theo bốn mức QP {22, 27, 32, 37} và tách tập theo chuỗi video để tránh rò rỉ dữ liệu. Mô hình được biên dịch tự động thành một tệp header C++ độc lập (107,3 KB) và quyết định dừng sớm `NO_SPLIT` với ngưỡng xác suất bất đối xứng τ = 0,60 được hiệu chỉnh trên tập validation. Hai module được điều khiển bằng ba tham số dòng lệnh mới (`--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`); khi tắt cả hai, bitstream trùng khớp từng bit với VTM 23.0 gốc.

Kết quả đo đơn tiến trình trên hệ thống HPC cho thấy framework giảm trung bình **5,96%** thời gian mã hóa trên 34 chuỗi video chuẩn với mức tăng BD-Rate chỉ **+0,70%**, giảm **8,81%** trên tập 18 chuỗi JVET CTC chưa từng xuất hiện trong huấn luyện (BD-Rate **+0,73%**) và **6,73%** trên hai chuỗi UHD 4K (BD-Rate **+0,11%**). Thực nghiệm kiểm chứng 16 frame lặp 5 lần trên lõi CPU cố định đạt **9,69% ± 0,48%** với BD-Rate **+0,98%**. Đo profiling cho thấy chi phí thực thi của hai module chỉ chiếm 0,17%–2,11% thời gian mã hóa. Bitstream sinh ra luôn được giải mã đúng bằng `DecoderApp` chuẩn.

**Từ khóa:** VVC/H.266, VTM 23.0, mã hóa All-Intra, phân hoạch QTMT, toán tử Sobel, Random Forest, giảm độ phức tạp bộ mã hóa.

#! ABSTRACT

The Versatile Video Coding (VVC/H.266) standard significantly improves compression efficiency over HEVC by introducing the Quad-Tree with nested Multi-Type Tree (QTMT) partitioning structure and 67 intra prediction modes, at the cost of a drastic increase in encoder complexity, especially in the All-Intra configuration.

This project designs, implements and evaluates a fast All-Intra encoding framework integrated directly into the VTM 23.0 reference software. The framework combines (1) a 3×3 Sobel edge-analysis module that prunes the intra mode candidate list, normalized to the 10-bit internal bit-depth, adaptive to QP and frame content, mapped onto the exact VVC angular table and always preserving the Most Probable Modes; and (2) a QTMT early-termination module based on a 12-tree, depth-6 Random Forest trained on 80,000 QP-balanced sub-CTU samples (16×16 to 32×32) with a sequence-level train/validation/test split to prevent data leakage. The model is exported as a dependency-free C++ header and terminates the split search when P(NO_SPLIT) ≥ τ = 0.60. Three new command-line options control the tools at runtime; with both tools disabled the encoder is bit-exact with the original VTM 23.0.

Single-process measurements show average encoding-time savings of 5.96% on 34 test sequences (+0.70% BD-Rate), 8.81% on 18 unseen JVET CTC sequences (+0.73% BD-Rate) and 6.73% on two UHD 4K sequences (+0.11% BD-Rate). A 16-frame, five-repetition core-pinned validation yields 9.69% ± 0.48% time saving (+0.98% BD-Rate), while profiling shows that both modules together cost only 0.17%–2.11% of encoder time.

**Keywords:** VVC/H.266, VTM 23.0, All-Intra coding, QTMT partitioning, Sobel operator, Random Forest, encoder complexity reduction.

#! MỤC LỤC

<!-- toc -->

#! DANH MỤC HÌNH VẼ

<!-- lof -->

#! DANH MỤC BẢNG BIỂU

<!-- lot -->

#! DANH MỤC TỪ VIẾT TẮT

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
