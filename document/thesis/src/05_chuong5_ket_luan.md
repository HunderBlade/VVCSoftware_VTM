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
