# KỊCH BẢN THUYẾT TRÌNH BẢO VỆ ĐỒ ÁN TỐT NGHIỆP

- **Slide đi kèm:** [SLIDE_BAO_VE_DO_AN.pptx](SLIDE_BAO_VE_DO_AN.pptx) (`18` slide, tỉ lệ 16:9)
- **Thời lượng mục tiêu:** **15 – 17 phút** (tốc độ nói vừa phải ~130–140 từ/phút, chừa 10–15 phút cho phần hỏi đáp của Hội đồng).
- **Tài liệu dự phòng Q&A:** [QA_BAO_VE_DO_AN.md](../guides/QA_BAO_VE_DO_AN.md) (38 câu hỏi & cheat-sheet số liệu).

---

## Bảng phân bổ thời gian

| Nhóm nội dung | Slide | Thời lượng | Mốc thời gian |
| :--- | :---: | :---: | :---: |
| Mở đầu & Agenda | 1 – 2 | 1 phút 00 giây | 00:00 – 01:00 |
| Phần 1: Đặt vấn đề, Mục tiêu & Cơ sở lý thuyết | 3 – 5 | 2 phút 45 giây | 01:00 – 03:45 |
| Phần 2: Kiến trúc & Phương pháp đề xuất (Sobel + RF) | 6 – 10 | 4 phút 45 giây | 03:45 – 08:30 |
| Phần 3: Môi trường, Kiểm chứng & Kết quả thực nghiệm | 11 – 16 | 5 phút 45 giây | 08:30 – 14:15 |
| Phần 4: Kết luận, Hạn chế, Hướng phát triển & Cảm ơn | 17 – 18 | 1 phút 30 giây | 14:15 – 15:45 |

---

## Slide 1 — Trang bìa *(00:00 – 00:35 | ~35 giây)*

**Chỉ dẫn:** Đứng thẳng, nhìn bao quát Hội đồng, giữ giọng rõ ràng và tự tin.

> "Kính thưa Quý Thầy Cô trong Hội đồng chấm đồ án tốt nghiệp. Em tên là **[Họ và tên sinh viên]**, mã số sinh viên **[MSSV]**. Dưới sự hướng dẫn của **[Học hàm, học vị, họ tên GVHD]**, hôm nay em xin phép trình bày báo cáo đồ án tốt nghiệp với đề tài: **'Tối ưu hóa độ phức tạp tính toán bộ mã hóa video VVC/H.266 (VTM 23.0) All-Intra dựa trên phân tích biên Sobel thích ứng và Random Forest'**."

---

## Slide 2 — Nội dung trình bày *(00:35 – 01:00 | ~25 giây)*

**Chỉ dẫn:** Lướt tay/laser nhanh theo 5 khối thẻ từ 1 đến 5.

> "Bài trình bày của em gồm 5 phần chính:
> Thứ nhất là đặt vấn đề, mục tiêu và khoảng trống nghiên cứu.
> Thứ hai là cơ sở lý thuyết về chuẩn VVC và các chỉ số đánh giá.
> Thứ ba là phương pháp lai đề xuất kết hợp Sobel và Random Forest trên VTM 23.0.
> Thứ tư là triển khai hệ thống và chuỗi thực nghiệm kiểm chứng trên cụm tính toán hiệu năng cao HPC.
> Và cuối cùng là kết luận, hạn chế cũng như hướng phát triển tiếp theo."

---

## Slide 3 — Đặt vấn đề & Hai nút thắt tính toán VVC All-Intra *(01:00 – 02:00 | ~60 giây)*

**Chỉ dẫn:** Nhấn mạnh 2 con số KPI ở góc trên trái (`30%–50%` và `8×–10×`), sau đó chỉ sang hình 6 kiểu chia QTMT bên phải.

> "Thưa Quý Thầy Cô, chuẩn mã hóa video mới nhất VVC/H.266 giúp tiết kiệm từ **30% đến 50% bitrate** so với chuẩn tiền nhiệm HEVC ở cùng chất lượng hình ảnh. Tuy nhiên, cái giá phải trả là độ phức tạp tính toán của bộ mã hóa tham chiếu VTM tăng lên gấp **8 đến 10 lần**.
>
> Trong cấu hình **All-Intra** — tức mọi khung hình được mã hóa độc lập như ảnh tĩnh — chi phí tính toán dồn vào hai nút thắt lớn:
> - **Thứ nhất là cấu trúc phân hoạch khối QTMT:** Như hình bên phải, từ một CTU 128×128, VVC cho phép thử đệ quy tới 6 khả năng ở mỗi nút: không chia, chia tư QT, chia đôi ngang/dọc BT, và chia ba ngang/dọc TT, lồng tối đa 3 tầng xuống tới kích thước 4×4.
> - **Thứ hai là dự đoán trong khung hình:** VVC mở rộng từ 35 lên **67 chế độ**, và VTM phải quét 2 vòng Hadamard SATD trước khi chạy Full RDO.
>
> Vì vậy, bài toán đặt ra là làm sao giảm được thời gian mã hóa nhưng vẫn giữ **BD-Rate tăng dưới 1%** và đảm bảo tương thích tuyệt đối với bộ giải mã chuẩn."

---

## Slide 4 — Mục tiêu, Phạm vi & Khoảng trống nghiên cứu *(02:00 – 02:55 | ~55 giây)*

**Chỉ dẫn:** Đọc cột trái (Mục tiêu & Phạm vi) trước, rồi đối chiếu sang cột phải (Khoảng trống).

> "Đồ án đặt ra ba mục tiêu cốt lõi: giữ BD-Rate trung bình **dưới 1%**; kết hợp hai module gọn nhẹ trên cả hai nút thắt; và tích hợp sạch bằng C++ thuần trong **VTM 23.0**, không phụ thuộc thư viện ngoài và không đụng chạm vào `CommonLib` hay `DecoderLib`. Phạm vi tập trung vào cấu hình All-Intra chuẩn (`10-bit`, `DualITree=1`), 4 mức `QP ∈ {22, 27, 32, 37}`, và mô hình AI can thiệp vào vùng khối trung gian `16×16` đến `32×32`.
>
> Ở cột bên phải, khi khảo sát các nghiên cứu trước, em nhận thấy bốn vấn đề kỹ thuật cần khắc phục: thứ nhất là lấy ngưỡng gradient 8-bit áp thẳng vào luồng xử lý **10-bit** của VTM gây sai lệch; thứ hai là dùng hàm `atan2` tuyến tính làm lệch **3–4 chế độ** ở vùng góc xiên; thứ ba là cắt tỉa quá tay làm mất các **MPM** có chi phí bit thấp; và thứ tư là tình trạng **rò rỉ dữ liệu** khi chia tập train/test theo mẫu thay vì theo chuỗi video. Đặc biệt, VTM 23.0 đã bật sẵn **7 công cụ tăng tốc mặc định**, nên dư địa tối ưu hẹp và khắt khe hơn nhiều so với các bản VTM cũ."

---

## Slide 5 — Cơ sở lý thuyết: Bộ mã hóa lai VVC & Dự đoán Intra *(02:55 – 03:45 | ~50 giây)*

**Chỉ dẫn:** Chỉ hình sơ đồ khối bên trái (lưu ý nhánh Inter mờ đi trong All-Intra), rồi chỉ hình vòng tròn 67 chế độ bên phải.

> "Về cơ sở lý thuyết, hình bên trái là sơ đồ khối bộ mã hóa lai VVC, trong đó ở chế độ All-Intra nhánh dự đoán liên khung được bỏ qua. Tại mỗi nút, VTM tối ưu hàm chi phí `J = D + λ·R`.
>
> Hình bên phải minh họa phân bố **67 chế độ intra luma**: mode 0 là Planar, mode 1 là DC, và 65 chế độ góc từ 2 đến 66. Điểm cần chú ý là mật độ các góc **không đều nhau** — dày quanh hướng ngang (18) và dọc (50), thưa dần về các góc chéo — đây là lý do ở Chương 3 em ánh xạ trực tiếp qua bảng góc chuẩn của VVC.
>
> Ngoài ra, cấu hình `DualITree=1` tách riêng cây phân hoạch Luma và Chroma, và toàn bộ hiệu quả nén trong đồ án được đo bằng **BD-Rate / BD-PSNR theo nội suy đơn điệu PCHIP** chuẩn JVET."

---

## Slide 6 — Kiến trúc tổng thể Framework lai trên VTM 23.0 *(03:45 – 04:30 | ~45 giây)*

**Chỉ dẫn:** Chỉ sơ đồ kiến trúc bên trái từ trên xuống dưới (EncAppCfg → Stage 1 & Stage 2 → Bitstream).

> "Bước sang phần phương pháp đề xuất, đây là kiến trúc tổng thể được tích hợp vào VTM 23.0.
>
> Phía trên là tầng cấu hình với ba cờ dòng lệnh mới: `--FastSobelIntra`, `--FastAIQTMT` và `--FastAIQTMTThresh` mặc định `0,60`. Nhờ vậy, chỉ cần **một file thực thi `EncoderApp` duy nhất** để chạy cả 4 chế độ từ Anchor, Sobel-only, AI-only đến Hybrid.
>
> Ở tầng giữa, luồng xử lý đi qua hai module độc lập: Tầng 1 cắt tỉa tập chế độ intra trong `IntraSearch.cpp`; Tầng 2 dừng sớm phân hoạch QTMT trong `EncCu.cpp`. Toàn bộ thay đổi chỉ gói gọn trong **7 tệp C++ sửa đổi và 1 tệp header mới**, giữ nguyên `CommonLib` và `DecoderLib`."

---

## Slide 7 — Phương pháp 1: Sobel Fast Intra thích ứng 10-bit *(04:30 – 05:35 | ~65 giây)*

**Chỉ dẫn:** Đi tuần tự theo 5 bước ở cột trái và đối chiếu nhanh sang lưu đồ bên phải.

> "Ở Phương pháp 1 trong `IntraSearch.cpp`, thay vì quét 67 chế độ bằng SATD, thuật toán dùng toán tử Sobel 3×3 qua 5 cơ chế chính như trên slide:
> 1. **Chuẩn hóa 10-bit:** Độ lớn gradient được nhân với `0,25 × 2^(8−B)` để đưa từ thang 10-bit của VTM về thang 8-bit chuẩn.
> 2. **Bộ đệm POC an toàn luồng:** Trung bình gradient toàn khung hình chỉ tính 1 lần cho mỗi ảnh và lưu vào biến thành viên của `IntraSearch`, không dùng biến `static`.
> 3. **Ngưỡng động thích ứng (`sQp`, `sContent`, `thPixel`, `thFlat`):** Thay vì một ngưỡng cứng dễ cắt nhầm ở cảnh đơn giản hoặc kém hiệu quả ở cảnh nhiễu, các ngưỡng tự co giãn theo cả mức nén `QP` lẫn độ phức tạp của khung hình; khối phẳng được rút gọn ngay về 5 chế độ cơ bản.
> 4. **Ánh xạ chính xác qua `kAngTable[17]`:** Do VVC chia 65 góc theo độ dốc phi tuyến chứ không đều theo độ, thuật toán tra trực tiếp tỷ lệ cạnh trên bảng chuẩn `kAngTable[17]` thay vì `atan2()` chậm và bị lệch góc. Khi hướng chính `M*` chiếm từ `28%` tổng năng lượng trở lên (`rSharpness ≥ 0,28`), chỉ giữ 3 góc `{M*, M* ± 1}`; ngược lại khi vân phức tạp thì mở rộng ra 5 góc `{M*, M* ± 1, M* ± 2}`.
> 5. **Bảo toàn MPM:** Luôn hợp nhất tối đa **6 chế độ MPM** từ Reference Line 0, bù dự phòng nếu thiếu, và bỏ qua vòng tinh chỉnh mode lẻ lần 2."

---

## Slide 8 — Phương pháp 2: Pipeline dữ liệu sạch không rò rỉ (Track A) *(05:35 – 06:30 | ~55 giây)*

**Chỉ dẫn:** Chỉ dải pipeline phía trên từ trái sang phải, sau đó đọc nhanh 4 ô KPI ở giữa.

> "Chuyển sang Phương pháp 2 là module AI dừng sớm QTMT. Để đảm bảo mô hình hoàn toàn khách quan và không bị rò rỉ dữ liệu, em xây dựng một pipeline tự động khép kín như hình trên.
>
> Nguồn dữ liệu huấn luyện được trích xuất từ **21 chuỗi `extra_y4m` hoàn toàn độc lập**, không trùng bất kỳ video nào trong tập 18 chuỗi JVET CTC, 2 chuỗi 4K hay 34 chuỗi benchmark. Từ **180.649 bản ghi thô**, bước làm sạch giữ đúng miền kích thước `16×16` đến `32×32` và lấy mẫu cân bằng đúng **20.000 mẫu cho mỗi mức QP** — tổng cộng **80.000 mẫu sạch**.
>
> Sau đó, dùng `GroupShuffleSplit` tách cứng theo tên chuỗi video thành **14 chuỗi Train, 3 chuỗi Validation và 4 chuỗi Held-out Test**. Mỗi khối CU được rút trích **16 đặc trưng nhẹ** chỉ trong một lượt quét pixel."

---

## Slide 9 — Mô hình Random Forest 12 cây & Ngưỡng bất đối xứng τ = 0,60 *(06:30 – 07:35 | ~65 giây)*

**Chỉ dẫn:** Chỉ biểu đồ (a) bên trái nêu 3 đặc trưng đầu, rồi chỉ biểu đồ (b) và đường đứt đỏ tại `τ = 0,60`.

> "Trên tập dữ liệu sạch đó, em huấn luyện mô hình **Random Forest gồm 12 cây**, độ sâu tối đa 6.
>
> Ở biểu đồ (a), ba đặc trưng đóng góp nhiều nhất là độ lệch chuẩn (`28,4%`), phương sai (`26,5%`) và tổng gradient (`17,2%`); đặc biệt biến **`qp` đứng thứ 5 (`5,9%`)**, chứng tỏ việc cân bằng 4 mức QP là thực sự cần thiết. Tại ngưỡng mặc định `0,50`, mô hình đạt Test Accuracy **79,22%** và **AUC = 0,8524**.
>
> Một câu hỏi quan trọng là: sai ~20% ở ngưỡng `0,50` tại sao không làm BD-Rate tăng vọt? Lý do là encoder thực tế **không chạy ở `0,50`**, và hai loại lỗi có tác động trái ngược nhau: đoán nhầm `NO_SPLIT` thành `SPLIT` gây `0%` tổn hao BD-Rate, chỉ có cắt nhầm `SPLIT` thành `NO_SPLIT` mới làm tăng bitrate. Vì vậy, như biểu đồ (b), em quét ngưỡng bất đối xứng trên tập Validation và chọn điểm **`τ = 0,60`**: chỉ dừng sớm khi mô hình chắc chắn từ `60%` trở lên. Nhờ đó, tỉ lệ giữ lại các phép chia thật (`SPLIT Recall`) tăng lên **97,42%** — tức chỉ còn vài phần trăm khối ranh giới sát nút bị cắt nhầm — còn độ chính xác dừng sớm (`NO_SPLIT Precision`) đạt **82,70%** trên Validation và **83,36%** trên Held-out Test."

---

## Slide 10 — Tích hợp C++ Zero-Dependency & Cơ chế an toàn *(07:35 – 08:30 | ~55 giây)*

**Chỉ dẫn:** Chỉ lưu đồ `EncCu::xCompressCU` bên trái, nhấn mạnh nhánh `aiSplitEvaluated`.

> "Mô hình 12 cây sau khi huấn luyện được sinh tự động thành tệp header thuần C++ `CuSplitPredictor.h` dung lượng **107,3 KB**, đối chiếu trên 500 mẫu cho độ đồng thuận **100%** với mô hình Python và không cần thư viện ngoài khi chạy.
>
> Khi nhúng vào `EncCu::xCompressCU` ở hình bên trái, để đảm bảo mô hình AI không bao giờ gây lỗi cấu trúc hay phình bitrate, em đặt ba cơ chế an toàn cốt lõi:
> - **Bảo vệ Dual-Tree và biên ảnh:** Chỉ kích hoạt cho khối **Luma** kích thước `16×16` đến `32×32` nằm trọn bên trong biên ảnh; giữ nguyên hoàn toàn cây Chroma của `DualITree` và các khối chạm biên.
> - **Đánh giá sau `NO_SPLIT`:** Chỉ chạy suy luận sau khi nhánh `NO_SPLIT` đã hoàn tất hợp lệ, bảo đảm luôn có ứng viên R-D an toàn trước khi quyết định cắt các nhánh chia tiếp theo.
> - **Single-pass cache (`aiSplitEvaluated`) và xử lý biên số học:** Dùng cờ `aiSplitEvaluated` để trích xuất 16 đặc trưng và suy luận 12 cây **đúng 1 lần cho mỗi CU**, dùng chung cho cả 5 nhánh chia `QT, BT_H, BT_V, TT_H, TT_V`; đồng thời dừng chia ngay nếu khối phẳng tuyệt đối (`var_val == 0`), kẹp `var_val ≥ 0` chống sai số dấu phẩy động và sửa công thức `Gy` của Sobel."

---

## Slide 11 — Môi trường thực nghiệm & Kiểm chứng tính đúng đắn *(08:30 – 09:30 | ~60 giây)*

**Chỉ dẫn:** Chỉ bảng môi trường phía trên, sau đó nhấn mạnh hai thẻ xanh/navy phía dưới (`16/16` và `--workers 1`).

> "Để đảm bảo kết quả đo thời gian chính xác và loại bỏ nhiễu của máy tính cá nhân, toàn bộ thực nghiệm chính thức đều được chạy trên cụm tính toán **HPC Slurm** dùng chip **Intel Xeon Platinum 8480C**, biên dịch Release AVX2 bằng GCC 13.3.0.
>
> Một lưu ý rất quan trọng về phương pháp đo là em bắt buộc chạy điều phối **đơn tiến trình (`--workers 1`)** và đo theo thời gian CPU `[user]`. Trước đó khi chạy song song 4 worker trên cùng 4 vCPU, sự tranh chấp hyper-threading và cache L3 đã làm thổi phồng mức tiết kiệm lên +12,36%, nên việc chuyển sang `--workers 1` giúp số liệu hoàn toàn trung thực.
>
> Trước khi benchmark, em đã kiểm chứng hai điều kiện tiên quyết:
> 1. **Bit-exact Parity (Phase 0):** So sánh từng byte bằng `cmp` và `SHA-256` giữa VTM 23.0 gốc và bản tích hợp khi tắt cả hai cờ trên 16 trường hợp cho kết quả **khớp tuyệt đối 16/16**.
> 2. **Giải mã chuẩn:** Bitstream sinh ra giải mã bằng `DecoderApp` với **0 lỗi**."

---

## Slide 12 — Kết quả Benchmark trên 34 chuỗi chuẩn *(09:30 – 10:25 | ~55 giây)*

**Chỉ dẫn:** Chỉ 4 ô KPI bên phải trước, rồi chỉ hình phân bố 34 điểm (b) bên trái.

> "Kết quả đầu tiên trên bộ **34 chuỗi chuẩn** gồm 3 lớp độ phân giải thấp (`QCIF`, `CIF` và `Class D`): framework lai giảm thời gian mã hóa trung bình từ `9,98` giây xuống `9,42` giây, đạt tiết kiệm trung bình **`+5,96%`** với tổn hao BD-Rate chỉ **`+0,70%`** (`-0,052 dB` BD-PSNR).
>
> Điểm đáng ghi nhận là **100% — tức toàn bộ 34/34 chuỗi đều tiết kiệm thời gian dương**, đỉnh cao nhất đạt **`+11,51%`**. Xét theo **lớp độ phân giải**, Class D (`416×240`) tiết kiệm tốt hơn (`+6,92%`) so với QCIF (`+5,02%`) vì ở khung hình quá nhỏ như QCIF số lượng khối `16/32` nằm trọn trong ảnh rất ít. Còn xét theo **4 mức nén QP chuẩn** (`22, 27, 32, 37`) chạy trên mỗi chuỗi, hiệu quả đạt đỉnh ở vùng QP trung bình `27` và `32` (`+6,2%` đến `+6,5%`)."

---

## Slide 13 — Đánh giá tổng quát hóa: 18 chuỗi Modified CTC & UHD 4K *(10:25 – 11:25 | ~60 giây)*

**Chỉ dẫn:** Chỉ hình cột + đường cam bên trái, rồi đọc các ô KPI bên phải.

> "Để kiểm chứng khả năng tổng quát hóa trên video độ phân giải cao **100% chưa từng thấy** khi huấn luyện, em đánh giá trên tập **18 chuỗi Modified CTC** (gồm các lớp độ phân giải `Class A, B, C, E`) và **2 chuỗi UHD 4K**.
>
> Trên 18 chuỗi Modified CTC, mức tiết kiệm thời gian tăng lên **`+8,81%`** (tăng tốc `1,10×`, cực đại **`+14,98%`** trên `BasketballDrive` thuộc `Class B 1080p`), trong khi BD-Rate vẫn giữ ở mức rất thấp là **`+0,73%`**. Đặc biệt, nhóm `Class B 1080p` (`+10,43%`) và `Class E 720p` (`+10,21%`) đều đạt mức giảm thời gian trên **`10%`**.
>
> Trên 2 chuỗi **UHD 4K (3840×2160)**, hệ thống tiết kiệm trung bình **`+6,73%`** thời gian với tổn hao BD-Rate gần như không đáng kể, chỉ **`+0,11%`**."

---

## Slide 14 — Thực nghiệm bóc tách (Ablation) & Quét ngưỡng τ *(11:25 – 12:25 | ~60 giây)*

**Chỉ dẫn:** Chỉ biểu đồ cột (a)/(b) bên trái cho Ablation, sau đó chỉ đường cong đánh đổi bên phải tại điểm khoanh đỏ `τ = 0,60`.

> "Để tách bạch đóng góp của từng thành phần, thực nghiệm bóc tách trên 6 chuỗi JVET CTC đại diện ở bên trái cho thấy: bật riêng **Sobel** giảm **`+4,07%`** thời gian (BD-Rate `+0,64%`), bật riêng **AI** giảm **`+4,15%`** với BD-Rate cực thấp chỉ `+0,18%`. Khi kết hợp **Hybrid**, mức giảm đạt **`+8,41%`** — thể hiện tính gần cộng tính rất rõ giữa hai module — và BD-Rate là **`+0,96%`**.
>
> Ở biểu đồ bên phải, khi quét ngưỡng `τ` từ `0,70` xuống `0,50`, nếu hạ xuống `0,50` tốc độ tăng lên **`+13,16%`** nhưng BD-Rate vượt ngưỡng lên `+1,39%`. Điểm **`τ = 0,60`** được chọn sẵn từ tập Validation tiếp tục chứng tỏ là điểm cân bằng hợp lý nhất để giữ BD-Rate dưới `1%`."

---

## Slide 15 — Kiểm chứng đa frame (B1) & Profiling Overhead (B3) *(12:25 – 13:25 | ~60 giây)*

**Chỉ dẫn:** Chỉ biểu đồ thanh sai số B1 bên trái (`9,69%`), rồi chỉ biểu đồ cột B3 bên phải (`≤ 2,11%`).

> "Do các bộ lớn lấy mẫu 1 frame ở `FrameSkip = 60`, em thực hiện thêm hai kiểm chứng sâu:
> - **Bên trái là thực nghiệm đa frame B1:** Chạy **16 frame**, ghim cố định 1 lõi CPU và lặp **5 lần** xen kẽ trên 6 chuỗi đại diện (`120/120` tác vụ hoàn tất). Kết quả đạt trung bình **`+9,69% ± 0,48%`** với BD-Rate **`+0,98%`**, độ lệch chuẩn rất nhỏ, khẳng định xu hướng nhất quán với đo 1 frame.
> - **Bên phải là đo Profiling B3:** Tổng chi phí thực thi của chính hai module chỉ chiếm từ **`0,17%` đến `2,11%`** thời gian CPU. Riêng 12 cây Random Forest chỉ tốn tối đa **`0,065%`** (`0,08–25,97 ms`), còn phần lớn overhead nằm ở vòng lặp Sobel trên từng CU."

---

## Slide 16 — So sánh với các nghiên cứu tiên tiến (SOTA) & Thảo luận *(13:25 – 14:15 | ~50 giây)*

**Chỉ dẫn:** Chỉ dòng tô cam cuối bảng (`VTM 23.0`), sau đó tóm tắt 2 ý thảo luận bên dưới.

> "Khi đối chiếu với các công trình tiêu biểu trên bảng, có thể thấy các nghiên cứu trước đạt mức giảm 44%–62%, nhưng đều đo trên các phiên bản **VTM cũ từ 2.0 đến 10.0** với mức BD-Rate khoảng `1,2%–1,9%`.
>
> Trên **VTM 23.0**, bộ mã hóa gốc đã bật sẵn 7 fast tools mặc định, và mô hình AI của em hiện mới dừng sớm `NO_SPLIT` ở dải khối `16×16`–`32×32` với ngưỡng bảo thủ `0,60`. Đổi lại, giải pháp của đồ án giữ được **BD-Rate rất thấp (`+0,11%` đến `+0,98%`)**, không cần CNN hay GPU, không phụ thuộc thư viện ngoài và đạt bit-exact parity với VTM 23.0 gốc."

---

## Slide 17 — Kết luận, Hạn chế & Hướng phát triển *(14:15 – 15:15 | ~60 giây)*

**Chỉ dẫn:** Tóm gọn cột trái (Kết quả) trong 20 giây, dành 40 giây nói rõ Hạn chế và Hướng phát triển (Hội đồng thường đánh giá rất cao sự nhìn nhận khách quan).

> "Tổng kết lại, đồ án đã hoàn thành tích hợp sạch hai module Sobel 10-bit và Random Forest 12 cây vào VTM 23.0, đạt giảm thời gian **`+5,96%` đến `+9,69%`** trên các tập thử nghiệm khác nhau với **BD-Rate luôn dưới `1%`** và **16/16 bit-exact parity**.
>
> Về hạn chế, mô hình hiện mới dừng sớm `NO_SPLIT` ở khối `16×16`–`32×32`, ngưỡng `τ` còn cố định, vòng lặp Sobel chưa vector hóa AVX2 và mới chỉ xử lý All-Intra.
>
> Từ đó, ba hướng phát triển tiếp theo là: (1) bổ sung bộ phân loại tỉa hướng ngang/dọc MTT (`BT_H/TT_H` vs `BT_V/TT_V`) và mở rộng lên khối `64×64` để đẩy mức tiết kiệm lên `25%–40%`; (2) thiết kế ngưỡng thích ứng theo `QP` kết hợp ngữ cảnh chi phí RDO; và (3) viết lại vòng lặp Sobel/RF bằng tập lệnh **SIMD AVX2** cũng như mở rộng sang cấu hình Inter-frame."

---

## Slide 18 — Trân trọng cảm ơn & Hỏi đáp *(15:15 – 15:45 | ~30 giây)*

**Chỉ dẫn:** Cúi nhẹ chào Hội đồng, giữ kết nối mắt và sẵn sàng lắng nghe câu hỏi.

> "Phần trình bày của em đến đây là kết thúc. Em xin chân thành cảm ơn Quý Thầy Cô đã lắng nghe và rất mong nhận được những ý kiến đóng góp cũng như câu hỏi từ Hội đồng để đồ án được hoàn thiện hơn ạ."

---

## Mẹo trả lời nhanh khi Hội đồng hỏi xoáy

1. **Tại sao chỉ tiết kiệm ~6%–10% chứ không phải 40%–50% như một số bài báo?**
   - Thứ nhất: VTM 23.0 đã bật sẵn 7 fast tools mặc định (`LCTUFast`, `PBIntraFast`, `ISPFast`, `FastMIP`, `FastLFNST`, `AMaxBT`, `TransformSkipFast`), nên baseline nhanh hơn nhiều so với VTM 2.0–10.0.
   - Thứ hai: đồ án chọn ngưỡng bảo thủ `τ = 0,60` và chỉ dừng sớm `NO_SPLIT` ở `16×16`–`32×32` để giữ BD-Rate **< 1%** (`+0,70%` trên 34 chuỗi, `+0,11%` trên 4K). Nếu hạ `τ = 0,50`, mức tiết kiệm tăng lên `+13,16%` (BD-Rate `+1,39%`), và nếu thêm tỉa hướng BT/TT sẽ đạt 25%–40%.
2. **Tại sao không dùng Deep Learning / CNN?**
   - CNN tuy chính xác nhưng kéo theo phụ thuộc runtime ngoài (PyTorch/ONNX) và overhead suy luận cao trên CPU đơn luồng; Random Forest 12 cây xuất thẳng thành `if-else` C++ thuần chỉ tốn **≤ 0,065%** thời gian CPU.
3. **Làm sao chắc chắn không bị data leakage khi train AI?**
   - 21 chuỗi `extra_y4m` tách biệt hoàn toàn với 18 chuỗi CTC, 2 chuỗi 4K và 34 chuỗi benchmark; đồng thời bên trong 21 chuỗi còn dùng `GroupShuffleSplit` theo `seq_name` (14 Train / 3 Val / 4 Test), không để các khối của cùng một video lọt sang tập test.
4. **Tại sao `test_64x64.yuv` lại lệch ~3 dB so với Anchor?**
   - Đã kiểm chứng thực nghiệm tách cờ: `AI-only` khớp hệt Anchor (`44,4306 dB`), chỉ `Sobel-only` cho `41,4664 dB` vì ảnh tổng hợp 64×64 chỉ có đúng 1 CTU cô lập nên không có MPM từ các khối hàng xóm lân cận. Trên video thực nhiều CTU và qua 16/16 test Phase 0, hệ thống hoàn toàn ổn định (`BD-Rate < 1%` và `16/16 bit-exact` khi tắt cờ).
5. **Tại sao Test Accuracy `79,22%` (@0,50) không làm BD-Rate tăng vọt?**
   - Thực tế encoder chạy ở ngưỡng bất đối xứng `τ = 0,60` chứ không chạy ở `0,50`. Tại `τ = 0,60`, `SPLIT Recall` đạt `97,42%` (chỉ vài phần trăm khối ranh giới sát nút bị cắt nhầm), còn lỗi đoán nhầm `NO_SPLIT → SPLIT` gây `0%` tổn hao BD-Rate.
6. **Cơ sở nào chọn ngưỡng sắc nét Sobel `rSharpness = 0,28`?**
   - Ngoài ý nghĩa trực giác (1 góc chiếm ≥ 28% tổng năng lượng 65 góc), kết quả quét vét cạn cục bộ qua 6 ngưỡng `0,15 → 0,40` trên 2 chuỗi Class D (`BQSquare`, `BasketballPass`, 4 QP) cho thấy `0,28` là điểm gãy cân bằng: BD-Rate giảm từ `+1,627%` (`0,15`) xuống `+1,222%` (`0,28`) trong khi vẫn tăng tốc dương (`+3,87%`), còn từ `0,32` trở đi tốc độ tụt xuống âm (`-4,93%` đến `-10,62%`).
