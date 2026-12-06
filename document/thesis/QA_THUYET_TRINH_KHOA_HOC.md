# BỘ CÂU HỎI & TRẢ LỜI PHẢN BIỆN KHOA HỌC (Q&A THUYẾT TRÌNH)

> **Đề tài:** Tối ưu hóa độ phức tạp tính toán bộ mã hóa video VVC/H.266 (VTM 23.0) All-Intra dựa trên phân tích biên Sobel thích ứng và Random Forest  
> **Nguồn đối chiếu:** Bộ 18 slide bảo vệ đồ án tốt nghiệp và Bài báo cáo khoa học (*Framework Mã hóa All-Intra Nhanh Kết hợp Sobel Gradient và Random Forest cho Reference Software VVC VTM 23.0*)  
> **Nguyên tắc biên soạn:** Tập trung hoàn toàn vào bản chất thuật toán, toán học, thiết kế thực nghiệm, phân tích số liệu và đóng góp khoa học; không đề cập chi tiết cài đặt mã nguồn.

---

## BẢNG TỔNG HỢP SỐ LIỆU BỎ TÚI (TRA CỨU NHANH)

### 1. Thông số Thuật toán & Mô hình Học máy
| Hạng mục | Giá trị chốt theo Slide & Bài báo khoa học |
| :--- | :--- |
| **Chuẩn & Cấu hình** | VVC/H.266 (VTM 23.0), All-Intra, độ sâu bit nội bộ 10-bit, cây phân hoạch tách biệt Luma/Chroma (Dual-Tree), CTU 128×128, 4 mức QP ∈ {22, 27, 32, 37} |
| **Nền tảng đối chứng** | VTM 23.0 gốc bật sẵn 7 công cụ tăng tốc mặc định |
| **Tầng 1 — Sobel thích ứng** | Mặt nạ Sobel 3×3 chuẩn hóa 10-bit về 8-bit (`0,25 × 2^(8−B)`), bộ đệm trung bình gradient theo khung hình, ngưỡng động theo QP và nội dung, tỉ số sắc nét biên `R = 0,28`, bảo toàn tối đa 6 MPM |
| **Dữ liệu huấn luyện AI** | 21 chuỗi độc lập → 180.649 bản ghi thô → 80.000 mẫu sạch cân bằng 4 mức QP (20.000 mẫu/QP) ở miền khối trung gian 16×16 đến 32×32 |
| **Phân chia chống rò rỉ** | Tách cứng theo tên chuỗi video: 14 chuỗi Train (54.824 mẫu), 3 chuỗi Validation (10.160 mẫu), 4 chuỗi Held-out Test (15.016 mẫu) |
| **Tầng 2 — Random Forest** | 12 cây quyết định, độ sâu tối đa 6, tối thiểu 30 mẫu/lá, 16 đặc trưng không gian nhẹ tính trong một lượt duyệt pixel |
| **Chất lượng phân loại** | Held-out Test tại ngưỡng 0,50: Accuracy **79,22%**, AUC = **0,8524**; tại ngưỡng bất đối xứng **τ = 0,60**: Validation SPLIT Recall **97,42%**, NO_SPLIT Precision **82,70%** (Held-out Test: SPLIT Recall **94,89%**, NO_SPLIT Precision **83,36%**, Accuracy **79,31%**) |

### 2. Kết quả Thực nghiệm Chuẩn (Đơn tiến trình, CPU user time, PCHIP)
| Bộ thực nghiệm | Quy mô | Tiết kiệm thời gian (ΔT) | Tăng tốc | BD-Rate | BD-PSNR |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Kiểm chứng tương thích** | 16 trường hợp | Khớp từng byte 16/16 khi tắt cờ; giải mã chuẩn 0 lỗi | — | — | — |
| **34 chuỗi chuẩn (QCIF, CIF, Class D)** | 34 chuỗi | **+5,96%** (9,98s → 9,42s; 34/34 dương; cực đại +11,51%) | 1,06× | **+0,70%** | −0,052 dB |
| **Modified CTC chưa từng thấy** | 18 chuỗi | **+8,81%** (115,51s → 104,72s; cực đại +14,98%) | 1,10× | **+0,73%** | −0,042 dB |
| **UHD 4K (3840×2160) chưa từng thấy** | 2 chuỗi | **+6,73%** | 1,07× | **+0,11%** | −0,004 dB |
| **Bóc tách — Chỉ Sobel (τ = 0,60)** | 6 chuỗi CTC | +4,07% | 1,04× | +0,64% | −0,040 dB |
| **Bóc tách — Chỉ AI (τ = 0,60)** | 6 chuỗi CTC | +4,15% | 1,04× | +0,18% | −0,009 dB |
| **Bóc tách — Hybrid (τ = 0,60)** | 6 chuỗi CTC | **+8,41%** | 1,09× | **+0,96%** | −0,058 dB |
| **Quét ngưỡng τ (0,50 → 0,70)** | 6 chuỗi CTC | +13,16% → +5,69% | 1,15× → 1,06× | +1,39% → +0,83% | −0,080 → −0,051 dB |
| **Đa khung hình (16 frame, lặp 5 lần)** | 6 chuỗi CTC | **+9,69% ± 0,48%** | 1,11× | **+0,98%** | −0,060 dB |
| **Chi phí phụ trợ (Profiling)** | 4 chuỗi | Tổng **0,17%–2,11%** CPU (riêng RF ≤ **0,065%**) | — | — | — |

---

## NHÓM 1: ĐỘNG LỰC, BỐI CẢNH & CƠ SỞ LÝ THUYẾT VVC ALL-INTRA (SLIDE 3–5)

### Câu 1. Hai nút thắt tính toán lớn nhất trong VVC All-Intra là gì và tại sao chúng làm độ phức tạp tăng gấp 8×–10× so với HEVC?
- **Liên quan:** Slide 3; Mục I (Giới thiệu) của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  VVC tiết kiệm được 30%–50% bitrate so với HEVC ở cùng chất lượng, nhưng độ phức tạp tính toán tăng gấp 8×–10× do hai cải tiến thuật toán cốt lõi trong All-Intra:
  1. **Cấu trúc phân hoạch khối QTMT:** Từ một CTU 128×128, thay vì chỉ chia tư Quadtree như HEVC, VVC cho phép thử đệ quy tới 6 khả năng tại mỗi nút (không chia, chia tư QT, chia đôi ngang/dọc BT, chia ba ngang/dọc TT), lồng tối đa 3 tầng xuống tới kích thước 4×4.
  2. **Dự đoán trong khung hình (Intra Prediction):** Số chế độ tăng từ 35 lên 67 chế độ (Planar, DC và 65 góc), kết hợp thêm các công cụ mới như Multiple Reference Line (MRL) và Intra Sub-Partitions (ISP). Bộ mã hóa phải quét sơ bộ 2 vòng bằng độ đo Hadamard SATD trước khi chạy tối ưu hóa méo-tốc độ toàn phần (Full RDO).
- **Dẫn chứng số liệu:** Trên tập 18 chuỗi Modified CTC, thời gian xử lý trung bình của bộ mã hóa tham chiếu VTM 23.0 gốc lên tới **115,51 giây** dù chỉ lấy mẫu 1 khung hình ở 4 mức QP.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Giữa phân hoạch QTMT và dự đoán 67 chế độ Intra, khâu nào chiếm nhiều thời gian hơn?*  
  → *Hướng đáp:* Phân hoạch QTMT chiếm phần lớn thời gian vì RDO phải duyệt đệ quy qua nhiều tầng cây lồng nhau; tại mỗi nút khối lại phải gọi vòng lặp tìm kiếm 67 chế độ Intra, tạo thành chi phí nhân lên theo cấp số nhân.

### Câu 2. Tại sao đề tài chỉ tập trung tối ưu cấu hình All-Intra mà chưa mở rộng sang Inter-frame (Random Access / Low Delay B)?
- **Liên quan:** Slide 4, 17; Mục I & V của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Có hai lý do khoa học chính:
  1. **Vai trò nền tảng của mã hóa Intra:** Mọi khung hình I định kỳ làm điểm tham chiếu cho các khung hình P/B đều dùng cơ chế Intra, và ngay trong khung hình Inter vẫn có các khối được chọn mã hóa Intra.
  2. **Bản chất không gian 2D của phương pháp:** Cả phân tích hướng biên Sobel lẫn 16 đặc trưng thống kê/gradient của mô hình Random Forest đều khai thác thông tin kết cấu không gian thuần túy trong một khung hình. Thử nghiệm trên All-Intra giúp cô lập hoàn toàn ảnh hưởng từ ước lượng chuyển động (Motion Estimation), đo lường chính xác hiệu quả thuần túy của hai tầng tối ưu trước khi mở rộng sang miền thời gian.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Nếu áp dụng nguyên hai module này vào cấu hình Random Access, mức tiết kiệm thời gian phần trăm sẽ tăng hay giảm?*  
  → *Hướng đáp:* Tỉ lệ phần trăm trên tổng thời gian toàn bộ luồng Random Access sẽ giảm xuống vì phần lớn thời gian của cấu hình Inter nằm ở tìm kiếm chuyển động liên khung, tuy nhiên các khung hình I và các khối Intra bên trong khung P/B vẫn hưởng lợi trực tiếp.

### Câu 3. Việc can thiệp cắt tỉa chế độ dự đoán và dừng sớm phân hoạch khối có nguy cơ làm hỏng chuẩn giải mã H.266/VVC hay không?
- **Liên quan:** Slide 3, 4, 11; Mục I, III.A & IV.B của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  **Hoàn toàn không.** Chuẩn VVC/H.266 chỉ chuẩn hóa cú pháp luồng bit (bitstream) và quy trình giải mã (Decoder). Cách bộ mã hóa tìm kiếm phương án phân hoạch và chế độ dự đoán tối ưu là phần mở (non-normative). Phương pháp đề xuất chỉ thu hẹp không gian tìm kiếm ở phía Encoder, không thay đổi cú pháp bitstream và không chạm vào thành phần giải mã.
- **Dẫn chứng số liệu:** Toàn bộ luồng bit tạo ra đều được bộ giải mã chuẩn giải mã thành công với **0 lỗi**; khi tắt cả hai cơ chế tối ưu, đầu ra khớp từng byte tuyệt đối **16/16 trường hợp** với VTM 23.0 gốc.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Nếu bỏ qua một số nhánh chia hoặc chế độ góc, chất lượng nén giảm đi một chút — vậy chuẩn có quy định giới hạn BD-Rate tối đa cho phép không?*  
  → *Hướng đáp:* Chuẩn không quy định cứng, nhưng trong cộng đồng nghiên cứu nén video, ngưỡng tổn hao BD-Rate chấp nhận được thường là dưới **1%**. Toàn bộ các bộ thử nghiệm của đồ án đều giữ BD-Rate từ **+0,11% đến +0,98%**, đạt đúng mục tiêu đặt ra.

### Câu 4. Tại sao nhóm tác giả kết hợp cả Sobel và Random Forest thay vì chỉ tập trung làm sâu một phương pháp?
- **Liên quan:** Slide 6, 14; Mục IV.D của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Hai phương pháp giải quyết hai tầng độc lập nhưng bổ trợ trực tiếp cho nhau trong chu trình nén:
  - **Tầng 2 (Random Forest)** hoạt động ở cấp độ cây phân hoạch khối (vùng `16×16` đến `32×32`), quyết định dừng sớm `NO_SPLIT` để không phải thử 5 nhánh chia nhỏ hơn (`QT, BT_H, BT_V, TT_H, TT_V`).
  - **Tầng 1 (Sobel)** hoạt động bên trong mỗi khối lá khi tìm kiếm hướng dự đoán trong 67 chế độ.
  Nhờ tác động vào hai khâu khác nhau, khi ghép lại chúng tạo ra hiệu quả tiết kiệm thời gian **gần như cộng tính** (nearly additive) mà vẫn giữ được mức tổn hao BD-Rate dưới 1%.
- **Dẫn chứng số liệu:** Trên 6 chuỗi đại diện (Bảng Ablation), chỉ Sobel giảm **+4,07%**, chỉ AI giảm **+4,15%**, khi kết hợp Hybrid đạt **+8,41%** (lớn hơn tổng rời rạc `4,07% + 4,15% = 8,22%`), BD-Rate ở mức **+0,96%**.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Tại sao mức giảm thời gian gần như cộng tính nhưng BD-Rate của Hybrid (+0,96%) lại cao hơn tổng BD-Rate riêng lẻ (0,64% + 0,18% = 0,82%)?*  
  → *Hướng đáp:* Khi AI dừng sớm một khối `32×32` ở trạng thái `NO_SPLIT`, khối lớn đó lại tiếp tục chịu sự cắt tỉa góc của Sobel; sự sai lệch nhỏ ở cả hai tầng trên cùng một khối có thể cộng hưởng làm tăng nhẹ BD-Rate thêm khoảng 0,14 điểm phần trăm, nhưng vẫn nằm dưới ngưỡng an toàn 1%.

### Câu 5. Tại sao phần mềm tham chiếu VTM 23.0 lại khó tối ưu hơn nhiều so với các phiên bản VTM 2.0–10.0 trước đây?
- **Liên quan:** Slide 4, 16; Mục IV.G của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  VTM 23.0 ở cấu hình All-Intra mặc định **đã bật sẵn 7 công cụ tăng tốc** của chính chuẩn JVET (`LCTUFast`, `PBIntraFast`, `ISPFast`, `FastMIP`, `FastLFNST`, `AMaxBT`, `TransformSkipFast`). Điều này có nghĩa là bản gốc dùng làm đối chứng (Anchor) đã được cắt tỉa sẵn phần lớn các nhánh dư thừa hiển nhiên, nên dư địa tối ưu còn lại hẹp và khắt khe hơn rất nhiều so với các phiên bản VTM 2.0–10.0.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Như vậy có thể hiểu 7 công cụ mặc định của VTM 23.0 đã làm thay phần dễ nhất rồi đúng không?*  
  → *Hướng đáp:* Đúng. Chính vì phần dễ đã được VTM 23.0 xử lý sẵn nên việc đạt thêm từ **+5,96% đến +9,69%** thời gian tiết kiệm với BD-Rate **dưới 1%** mà không phá vỡ 7 công cụ sẵn có là một thách thức kỹ thuật thực sự.

---

## NHÓM 2: PHƯƠNG PHÁP 1 — PHÂN TÍCH BIÊN SOBEL THÍCH ỨNG (SLIDE 5, 7)

### Câu 6. Tại sao chọn toán tử Sobel 3×3 để ước lượng hướng cạnh mà không chọn Canny, Laplacian hay mạng nơ-ron tích chập (CNN)?
- **Liên quan:** Slide 7; Mục III.B của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Mục tiêu của tầng 1 là thay thế hoặc rút gọn phép tính Hadamard SATD vốn đã rất nhẹ, nên bộ lọc tiền xử lý bắt buộc phải có độ phức tạp cực thấp:
  - **Laplacian** là toán tử vô hướng bậc hai, không cho biết hướng cạnh để ánh xạ sang 65 góc Intra.
  - **Canny** gồm nhiều bước tốn kém (làm mượt Gaussian, triệt tiêu cực đại cục bộ, ngưỡng trễ hai mức).
  - **CNN** đòi hỏi chi phí suy luận lớn trên CPU đơn luồng và phụ thuộc thư viện ngoài.
  - **Sobel 3×3** chỉ dùng phép cộng/trừ đơn giản, vừa khử nhiễu nhẹ nhờ trọng số `[1, 2, 1]`, vừa cho trực tiếp cặp thành phần gradient có hướng $(G_x, G_y)$.
- **Dẫn chứng số liệu:** Trong đo đạc chi phí phụ trợ (Profiling), toàn bộ phần tính Sobel và bộ phân loại AI chỉ chiếm tổng cộng **0,17%–2,11%** thời gian CPU.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Tại sao không dùng mặt nạ 5×5 để bắt biên chính xác hơn trên ảnh độ phân giải cao?*  
  → *Hướng đáp:* Mặt nạ 5×5 tăng số phép tính trên mỗi pixel lên gần 3 lần, làm tăng overhead đáng kể trên khối lớn, trong khi hướng cạnh cục bộ trong Intra prediction chủ yếu bám theo biên sắc nét ở lân cận 3×3.

### Câu 7. Tại sao phải chuẩn hóa độ lớn gradient theo công thức 0,25 × 2^(8−B) trong luồng xử lý 10-bit của VTM?
- **Liên quan:** Slide 4, 7; Mục I & III.B của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  VTM 23.0 xử lý nội bộ ở độ sâu màu **10-bit** (dải giá trị `0..1023`, rộng gấp 4 lần thang 8-bit `0..255`), đồng thời tổng trọng số của mặt nạ Sobel `[1, 2, 1]` cũng bằng **4**. Nếu lấy trực tiếp các ngưỡng gradient thiết kế cho ảnh 8-bit áp vào luồng 10-bit mà không nhân hệ số chuẩn hóa `0,25 × 2^(8−B)`, độ lớn biên sẽ bị phóng đại gấp **16 lần** (4 × 4), khiến ngưỡng phân loại khối phẳng bị sai lệch hoàn toàn và bộ mã hóa hầu như không nhận diện được vùng phẳng.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Nếu đầu vào là video 8-bit thì hệ số này có làm sai lệch kết quả không?*  
  → *Hướng đáp:* Dù video đầu vào là 8-bit, cấu hình All-Intra chuẩn của VTM vẫn nâng lên độ sâu bit nội bộ `B = 10` trước khi mã hóa, nên hệ số chuẩn hóa `0,25 × 2^(10−8) = 0,25` luôn nhất quán cho mọi chuỗi đầu vào.

### Câu 8. Tại sao thuật toán ánh xạ hướng biên trực tiếp qua bảng góc chuẩn 17 giá trị của VVC thay vì dùng hàm lượng giác `atan2`?
- **Liên quan:** Slide 4, 5, 7; Mục III.B của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Như minh họa ở Slide 5, phân bố 65 chế độ góc trong VVC **không đều nhau**: mật độ góc rất dày quanh hướng ngang (mode 18) và hướng dọc (mode 50), và thưa dần khi tiến về các góc chéo (mode 2, 34, 66). Nếu dùng hàm `atan2` chia đều góc theo tuyến tính thì sẽ bị **lệch tới 3–4 chế độ** ở các vùng góc xiên. Việc đối chiếu trực tiếp tỉ số độ dốc từ vector hướng cạnh `(-Gy, Gx)` qua bảng tangent chuẩn gồm 17 bước góc chính thức của VVC vừa loại bỏ hoàn toàn sai lệch ánh xạ góc, vừa tránh được chi phí tính toán hàm lượng giác đắt đỏ.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Tại sao vector hướng cạnh lại là `(-Gy, Gx)` chứ không phải `(Gx, Gy)`?*  
  → *Hướng đáp:* Vector `(Gx, Gy)` là hướng gradient (vuông góc với đường biên), trong khi dự đoán Intra cần nội suy dọc theo đường biên — tức là hướng tiếp tuyến vuông góc với gradient, tương ứng với `(-Gy, Gx)`.

### Câu 9. Ý nghĩa của hai hệ số ngưỡng động `s_QP`, `s_content` và cơ chế tính trung bình gradient một lần trên mỗi khung hình là gì?
- **Liên quan:** Slide 7; Mục III.B của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Khái niệm "khối phẳng" mang tính tương đối:
  - Khi **QP lớn** (nén mạnh), các chi tiết mịn sẽ bị lượng tử hóa triệt tiêu, nên hệ số `s_QP` nới rộng ngưỡng phẳng để mạnh dạn rút gọn về 5 mode cơ bản `{Planar, DC, Ngang, Dọc, Chéo}`.
  - Khi **khung hình giàu kết cấu** (gradient trung bình toàn khung hình `G_frame` cao), hệ số `s_content` điều chỉnh ngưỡng nhiễu pixel và ngưỡng phẳng theo nội dung thực tế để tránh cắt tỉa quá tay làm mất chi tiết.
  Ngoài ra, giá trị `G_frame` chỉ được tính đúng **1 lần cho mỗi khung hình** và lưu trong bộ đệm theo thứ tự ảnh (POC) an toàn luồng, giúp chi phí tính toán trên toàn khung hình nhỏ hơn 0,22 ms.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Cơ chế giới hạn (clipping) của `s_QP` trong `[0,7; 1,8]` và `s_content` trong `[0,5; 2,5]` nhằm mục đích gì?*  
  → *Hướng đáp:* Nhằm ngăn ngưỡng bị đẩy lên quá cao trên ảnh cực kỳ nhiều nhiễu/cạnh hoặc tụt xuống quá thấp trên ảnh gần như đơn sắc, giữ cho thuật toán ổn định trên mọi thể loại nội dung.

### Câu 10. Tại sao cần tỉ số sắc nét biên `R = 0,28`, bảo toàn tối đa 6 MPM và bỏ qua vòng tinh chỉnh mode lẻ lần 2?
- **Liên quan:** Slide 4, 7; Mục III.B của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Ba cơ chế này phối hợp để vừa tăng tốc vừa bảo vệ chất lượng nén:
  1. **Tỉ số sắc nét `R`:** Là tỉ trọng năng lượng của góc trội nhất `M*` trên tổng năng lượng 65 góc. Nếu `R ≥ 0,28` (biên sắc nét, rõ hướng), hệ thống chỉ giữ lân cận hẹp `{M*, M*±1}`; nếu `R < 0,28` (kết cấu phức tạp), mở rộng ra `{M*, M*±1, M*±2}` để không bỏ sót hướng phụ.
  2. **Bảo toàn 6 MPM:** Các Most Probable Modes từ khối lân cận có chi phí mã hóa chỉ số (signaling bit) rất thấp. Hợp nhất tối đa 6 MPM đảm bảo ngay cả khi hướng Sobel ước lượng chưa trúng hẳn, các mode tiết kiệm bit nhất vẫn được giữ lại cho Full RDO.
  3. **Bỏ vòng tinh chỉnh mode lẻ lần 2:** Trong VTM gốc, vòng 1 quét các mode chẵn rồi vòng 2 mới tinh chỉnh mode lẻ lân cận. Do Sobel đã trực tiếp xác định sẵn hướng chính `M*` và lân cận `±1, ±2` (bao gồm cả mode lẻ), vòng quét thứ hai trở nên dư thừa.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Các hằng số như `R = 0,28` hay ngưỡng phẳng được tìm bằng cách nào?*  
  → *Hướng đáp:* Như đã nêu rõ trong bài báo, các hằng số cắt tỉa Sobel được hiệu chỉnh theo thực nghiệm định hướng (heuristic) dựa trên phân tích độ nhạy, không phải tìm kiếm vét cạn trên tập kiểm thử.

---

## NHÓM 3: PHƯƠNG PHÁP 2 — DỮ LIỆU SẠCH & RANDOM FOREST DỪNG SỚM QTMT (SLIDE 8–10)

### Câu 11. Tại sao mô hình AI chỉ can thiệp vào các khối Luma kích thước 16×16 đến 32×32 nằm trọn trong biên ảnh mà không áp dụng cho 64×64, 4×4 hay Chroma?
- **Liên quan:** Slide 4, 5, 10; Mục III.C của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Quyết định giới hạn miền can thiệp dựa trên 3 lý do kỹ thuật:
  1. **Điểm rơi phức tạp nhất:** Miền trung gian `{16×16, 16×32, 32×16, 32×32}` là nơi hệ số phân nhánh MTT (`QT, BT_H, BT_V, TT_H, TT_V`) đạt mức cao nhất.
  2. **Bảo toàn chất lượng ở kích thước cực đại:** Với khối `64×64`, nếu dự đoán sai `NO_SPLIT` sẽ làm hỏng cấu trúc của một vùng ảnh quá lớn, gây tăng BD-Rate rất nặng. Ngược lại, khối quá nhỏ (`≤ 8×8`) không còn nhiều tầng chia sâu phía dưới.
  3. **An toàn Dual-Tree và biên ảnh:** Ở cấu hình `DualITree=1`, Luma và Chroma có cây phân hoạch độc lập; giữ nguyên cây Chroma và các khối cắt biên ảnh giúp tránh truy cập ngoài biên và bảo toàn màu sắc.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Việc chỉ đánh giá một lần cho mỗi CU và chỉ đánh giá sau khi nhánh `NO_SPLIT` đã chạy xong có ý nghĩa gì?*  
  → *Hướng đáp:* Đánh giá sau `NO_SPLIT` đảm bảo khối luôn có ít nhất một phương án mã hóa hợp lệ nếu quyết định dừng sớm; còn lưu đệm quyết định cho cả 5 nhánh chia (`QT, BT_H, BT_V, TT_H, TT_V`) giúp không phải tính lại 16 đặc trưng và chạy 12 cây nhiều lần trên cùng một khối.

### Câu 12. Làm thế nào nhóm tác giả đảm bảo mô hình AI hoàn toàn không bị rò rỉ dữ liệu (Data Leakage)?
- **Liên quan:** Slide 4, 8; Mục III.C.1 của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Vấn đề rò rỉ dữ liệu ở các nghiên cứu trước thường xảy ra khi trộn ngẫu nhiên các khối CU của cùng một video vào cả tập Train và Test. Đồ án ngăn chặn triệt để qua **hai lớp cách ly**:
  1. **Cách ly hoàn toàn nguồn dữ liệu:** 21 chuỗi Y4M dùng để trích xuất dữ liệu huấn luyện tách biệt 100% khỏi 34 chuỗi benchmark, 18 chuỗi Modified CTC và 2 chuỗi UHD 4K dùng để đánh giá cuối cùng.
  2. **Tách cứng theo tên chuỗi video (Sequence-Split):** Trong nội bộ 21 chuỗi đó, dữ liệu không chia theo mẫu mà chia cứng theo chuỗi thành **14 chuỗi Train** (54.824 mẫu), **3 chuỗi Validation** (10.160 mẫu) và **4 chuỗi Held-out Test** (15.016 mẫu).
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Tại sao phải lấy mẫu cân bằng đúng 20.000 mẫu cho mỗi mức QP?*  
  → *Hướng đáp:* Vì trong thực tế mã hóa, ở QP thấp (ảnh chi tiết nhiều) bộ mã hóa chia nhỏ nhiều hơn nên sinh ra số lượng bản ghi CU khác hẳn QP cao. Nếu không cân bằng 20.000 mẫu/QP, mô hình sẽ bị thiên lệch theo phân bố của QP thấp.

### Câu 13. Hãy giải thích ý nghĩa vật lý của các đặc trưng quan trọng nhất trong 16 đặc trưng và vai trò của biến QP?
- **Liên quan:** Slide 8, 9; Mục III.C.1 & III.C.2 của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  16 đặc trưng được thiết kế để rút trích chỉ trong **một lượt duyệt pixel tuyến tính**, chia làm 4 nhóm: hình học & QP (6), thống kê độ sáng (3), năng lượng gradient định hướng (4) và sai khác giữa các khối con/góc phần tư (3).
  Kết quả phân tích độ quan trọng đặc trưng (Feature Importance) rất hợp lý về mặt vật lý nén ảnh:
  - **Độ lệch chuẩn (28,44%)** và **phương sai độ sáng (26,49%)** đứng đầu vì một khối có độ phân tán độ sáng càng thấp thì càng đồng nhất và càng nên dừng `NO_SPLIT`.
  - **Tổng năng lượng gradient (17,21%)** và **phương sai 4 góc phần tư (6,80%)** phản ánh sự hiện diện của biên và sự bất đối xứng kết cấu giữa các vùng con — yếu tố trực tiếp kích hoạt chia BT/TT/QT.
  - **Biến QP đứng thứ 5 (5,87%)**, chứng minh quyết định chia khối phụ thuộc rõ rệt vào mức lượng tử hóa, khẳng định việc huấn luyện đa QP cân bằng là thiết yếu.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Tại sao phương sai 4 góc phần tư lại quan trọng hơn hiệu trung bình hai nửa?*  
  → *Hướng đáp:* Vì khối có thể chứa các chi tiết phân bố theo góc chéo hoặc tập trung ở một góc phần tư (ví dụ vật thể nhỏ ở góc khối); sai khác giữa 4 góc phần tư nhạy hơn với các cấu trúc cục bộ cần chia QT hoặc MTT so với chỉ chia đôi.

### Câu 14. Tại sao chọn mô hình Random Forest 12 cây độ sâu tối đa 6 thay vì Deep Learning (CNN/MLP) hay LightGBM lớn hơn?
- **Liên quan:** Slide 9, 10, 16; Mục II & III.C.2 của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Trong tối ưu hóa bộ mã hóa CPU đơn luồng, tốc độ suy luận của mô hình AI phải nhanh hơn nhiều so với thời gian tiết kiệm được từ việc bỏ nhánh RDO:
  - **12 cây độ sâu tối đa 6** (tối thiểu 30 mẫu mỗi lá) cho phép chuyển đổi thành cấu trúc so sánh rẽ nhánh thuần túy với dung lượng gọn nhẹ (**107,3 KB**), không phụ thuộc bất kỳ thư viện runtime AI nào bên ngoài.
  - Mỗi lần dự đoán chỉ tốn tối đa 12 × 6 = 72 phép so sánh đơn giản, nên chi phí suy luận của cả mô hình AI chỉ chiếm **≤ 0,065%** tổng thời gian CPU.
  - Mô hình vẫn đạt **AUC = 0,8524** trên tập Held-out Test tách theo chuỗi, đủ tốt để dẫn hướng cắt tỉa khi kết hợp ngưỡng bất đối xứng.
- **Dẫn chứng số liệu:** Đối chiếu chéo 500 mẫu giữa bản huấn luyện Python và bản suy luận nhúng độc lập cho độ đồng thuận **100%** ở ngưỡng 0,60 (sai số xác suất tối đa 0,000002).
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Nếu tăng lên 50 hoặc 100 cây thì độ chính xác có tăng mạnh và giúp giảm BD-Rate hơn nữa không?*  
  → *Hướng đáp:* Độ chính xác của Random Forest thường bão hòa rất nhanh sau 10–15 cây trên tập 16 đặc trưng dạng bảng, trong khi tăng số cây lên gấp 5–8 lần sẽ làm phình kích thước mô hình và tăng chi phí rẽ nhánh/cache miss trên CPU.

### Câu 15. Độ chính xác trên tập Test ở ngưỡng 0,50 là 79,22% — tại sao tỉ lệ sai ~20% không làm BD-Rate tăng vọt lên trên 1%?
- **Liên quan:** Slide 9, 14; Mục III.C.2 của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Bởi vì bài toán này có **chi phí sai lệch bất đối xứng** (asymmetric error cost):
  - Dự đoán nhầm một khối `NO_SPLIT` thành `SPLIT` (**False Positive của SPLIT**) không gây bất kỳ tổn hao BD-Rate nào — nó chỉ làm bộ mã hóa chạy thêm nhánh chia giống như bản gốc.
  - Chỉ có dự đoán nhầm một khối cần chia thành `NO_SPLIT` (**False Negative của SPLIT**) mới gây tăng BD-Rate.
  Vì vậy, đồ án không dùng ngưỡng đối xứng `0,50` mà thực hiện quét ngưỡng trên tập Validation và chọn **`τ = 0,60`**. Tại điểm này, tỉ lệ giữ lại các phép chia thật (**SPLIT Recall**) đạt **97,42%** trên Validation (và **94,89%** trên Held-out Test), còn độ chính xác khi quyết định dừng sớm (**NO_SPLIT Precision**) đạt **82,70%** trên Validation (và **83,36%** trên Held-out Test). Nhờ chỉ dừng sớm những khối rất chắc chắn (~11,66% số ứng viên trên Validation), tổn hao BD-Rate của riêng module AI chỉ là **+0,18%**.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Nếu muốn tăng tốc mạnh hơn nữa bằng cách hạ ngưỡng `τ` xuống 0,50 thì sao?*  
  → *Hướng đáp:* Thực nghiệm quét ngưỡng cho thấy nếu hạ `τ = 0,50`, mức tiết kiệm thời gian Hybrid tăng lên **+13,16%** (`1,15×`), nhưng BD-Rate vọt lên **+1,39%**, vượt ngưỡng mục tiêu 1%.

---

## NHÓM 4: THIẾT KẾ THỰC NGHIỆM & PHƯƠNG PHÁP ĐÁNH GIÁ (SLIDE 5, 11, 15)

### Câu 16. Tại sao đánh giá hiệu quả nén lại dùng BD-Rate / BD-PSNR theo nội suy PCHIP thay vì chỉ so sánh PSNR ở một mức QP?
- **Liên quan:** Slide 5; Mục IV.A của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  So sánh PSNR ở một mức QP đơn lẻ dễ gây ngộ nhận vì khi cắt tỉa chế độ/phân hoạch, cả **bitrate** lẫn **PSNR** đều có thể thay đổi đồng thời. Chỉ số **Bjøntegaard Delta (BD-Rate / BD-PSNR)** tổng hợp đường cong tốc độ-méo (R-D curve) qua cả 4 mức `QP ∈ {22, 27, 32, 37}` để trả lời câu hỏi: *cùng một chất lượng PSNR, phương pháp mới tốn thêm bao nhiêu % bitrate* (BD-Rate dương nhỏ là tốt). Việc sử dụng nội suy **PCHIP đơn điệu** (Piecewise Cubic Hermite Interpolating Polynomial) tuân thủ đúng khuyến nghị chuẩn JVET nhằm tránh hiện tượng dao động giả (overshoot) của nội suy đa thức bậc cao truyền thống.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Ý nghĩa cụ thể của con số BD-Rate +0,70% và BD-PSNR −0,052 dB trên 34 chuỗi là gì?*  
  → *Hướng đáp:* Nghĩa là ở cùng chất lượng hình ảnh, luồng bit chỉ tăng trung bình 0,70% dung lượng; hoặc tương đương ở cùng dung lượng bitrate, chất lượng chỉ giảm 0,052 dB — mức chênh lệch hoàn toàn không thể nhận biết bằng mắt thường.

### Câu 17. Tại sao toàn bộ thực nghiệm chính thức bắt buộc phải chạy điều phối đơn tiến trình và đo theo thời gian CPU `[user]`?
- **Liên quan:** Slide 11; Mục IV.A của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Bản thân bộ mã hóa tham chiếu VTM hoạt động ở chế độ đơn luồng. Trước đó, khi thử nghiệm chạy song song 4 tiến trình mã hóa cùng lúc trên hệ thống có hyper-threading để lấy kết quả nhanh, sự tranh chấp tài nguyên thực thi và bộ nhớ đệm L3 (L3 cache contention) giữa các tiến trình đã làm **thổi phồng giả tạo** mức tiết kiệm thời gian lên tới `+12,36%`. Việc chuyển sang điều phối **đơn tiến trình** và đo trực tiếp thời gian CPU `[user]` loại bỏ hoàn toàn nhiễu tranh chấp tài nguyên và nhiễu I/O hệ điều hành, đảm bảo số liệu `+5,96%` đến `+9,69%` hoàn toàn trung thực và tái lập được.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Nếu đo trên máy tính cá nhân thay vì cụm tính toán HPC thì có vấn đề gì?*  
  → *Hướng đáp:* Máy tính cá nhân thường có tiến trình nền, cơ chế tự động giảm xung nhịp do nhiệt (thermal throttling) và Turbo Boost không ổn định, dễ làm sai lệch phép đo thời gian nhỏ ở mức 5%–10%.

### Câu 18. Các bộ thử nghiệm lớn (34 chuỗi, 18 chuỗi CTC, 2 chuỗi 4K) chỉ lấy mẫu 1 khung hình tại `FrameSkip = 60` — kết quả này có đại diện cho toàn bộ video nhiều khung hình không?
- **Liên quan:** Slide 15; Mục IV.A & IV.F của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Nhóm tác giả đã nhận diện trước rủi ro này và thực hiện **thực nghiệm kiểm chứng đa khung hình** độc lập trên 6 chuỗi JVET CTC đại diện: chạy **16 khung hình** (`TemporalSubsampleRatio = 8` trên 121 khung nguồn), ghim cố định trên 1 lõi CPU và **lặp lại 5 lần** theo thứ tự xen kẽ Anchor/Fast. Kết quả đạt mức tiết kiệm trung bình **+9,69% ± 0,48%** với BD-Rate **+0,98%**. Độ lệch chuẩn rất nhỏ (`±0,48%`) và mức tăng tốc nhất quán với phép đo 1 khung hình trên chính 6 chuỗi đó (`+8,41%`), khẳng định xu hướng đo 1 khung hình là đáng tin cậy.
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Tại sao mức tiết kiệm ở thực nghiệm 16 khung hình (+9,69%) lại nhỉnh hơn một chút so với 1 khung hình (+8,41%) trên cùng 6 chuỗi?*  
  → *Hướng đáp:* Do ở thử nghiệm đa khung hình, nội dung thay đổi theo thời gian qua 16 khung hình (có cả những khung hình ít chi tiết hoặc chuyển động mượt hơn khung hình đơn tại mốc 60), đồng thời công thức trung bình cộng theo từng mức QP hơi khác với trung bình tổng thời gian 4 QP.

### Câu 19. Trong kiểm chứng ảnh tổng hợp 64×64, tại sao chất lượng PSNR lại bị lệch tới gần 3 dB (~41,47 dB so với 44,43 dB)? Đây có phải lỗi chuẩn hóa 10-bit không?
- **Liên quan:** Slide 11; Mục IV.B của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  **Không phải lỗi chuẩn hóa 10-bit.** Nhóm tác giả đã kiểm chứng bằng cách tách riêng từng thành phần trên chính ảnh 64×64 đó:
  - Khi **chỉ bật AI**: kết quả cho `1.736 bits` và `44,4306 dB` — **trùng khớp hoàn toàn** với bản gốc VTM 23.0.
  - Khi **chỉ bật Sobel**: cho `1.552 bits` và `41,4664 dB` — trùng với chế độ Hybrid.
  Nguyên nhân độ lệch `-2,96 dB` là do ảnh tổng hợp 64×64 chỉ chứa **đúng một CTU đơn lẻ cô lập**, hoàn toàn không có các khối hàng xóm phía trên hay bên trái để cung cấp MPM dự phòng; khi Sobel cắt tỉa góc trên một khối tổng hợp cô lập không có MPM hỗ trợ, sai số cục bộ lớn hơn. Trên video thực tế có nhiều CTU lân cận, BD-PSNR trung bình chỉ lệch từ `-0,004 dB` đến `-0,060 dB`.

---

## NHÓM 5: PHÂN TÍCH KẾT QUẢ, BÓC TÁCH & SO SÁNH SOTA (SLIDE 12–16)

### Câu 20. Tại sao hiệu quả tiết kiệm thời gian tăng rõ rệt từ video nhỏ QCIF (+5,02%) lên HD 1080p (+10,43%), và trên UHD 4K BD-Rate lại cực thấp chỉ +0,11%?
- **Liên quan:** Slide 12, 13; Mục IV.C & IV.E của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Có hai nguyên nhân liên quan trực tiếp đến cấu trúc phân hoạch và đặc trưng độ phân giải:
  1. **Tỉ lệ khối trong miền `16×16`–`32×32`:** Trên khung hình rất nhỏ như QCIF (`176×144`), phần lớn diện tích bị cắt bởi biên ảnh hoặc chia thẳng xuống khối nhỏ hơn `16×16`, nên số lượt kích hoạt bộ phân loại AI rất ít (chỉ `42–463` lượt trên 4 frame, so với `13.444–17.825` lượt chỉ trên 2 frame của 720p). Lên đến HD/Full HD, các vùng nền rộng và biên có hướng xuất hiện nhiều, tạo điều kiện cho cả hai tầng phát huy tối đa (tới `+14,98%` trên `BasketballDrive 1080p`).
  2. **Trên UHD 4K (`3840×2160`):** Mật độ pixel cao khiến mỗi chi tiết vật thể trải rộng trên nhiều khối lớn hơn, biên cạnh rõ ràng và độ tương phản cục bộ trên khối `16×16`–`32×32` mượt hơn, giúp cả Sobel lẫn Random Forest dự đoán chính xác cao, giữ BD-Rate gần như bằng không (**+0,11%**, `-0,004 dB`).
- **Câu hỏi xoáy tiếp theo (Follow-up):** *Trên 2 chuỗi UHD 4K, tại sao `crowd_run` tiết kiệm +8,36% còn `ducks_take_off` chỉ +5,11%?*  
  → *Hướng đáp:* `ducks_take_off` có nhiều gợn sóng nước li ti phức tạp phủ khắp khung hình, khiến mô hình AI thận trọng giữ lại nhiều nhánh `SPLIT` hơn để bảo vệ chất lượng (`+0,08%` BD-Rate), trong khi `crowd_run` có nhiều vùng nền đồng nhất và hướng biên rõ hơn.

### Câu 21. Tại sao mức tiết kiệm thời gian trên 34 chuỗi đạt đỉnh ở vùng QP trung bình (QP 27: +6,20%, QP 32: +6,47%) mà thấp hơn ở QP 22 (+4,70%) và QP 37 (+5,78%)?
- **Liên quan:** Slide 12, 15; Mục IV.C của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  - Ở **QP 22** (chất lượng cao, lượng tử hóa mịn), hình ảnh giữ lại rất nhiều chi tiết kết cấu nhỏ; bộ phân loại Random Forest tự động thiên về xác suất `SPLIT` an toàn vượt ngưỡng `τ = 0,60` để bảo vệ chất lượng ảnh. Kết quả Profiling cũng chứng minh chi phí phụ trợ ở QP 22 thực chất là **thấp nhất** (`0,69%` trung bình so với `1,17%` ở QP 37), nên mức giảm ở QP 22 hoàn toàn là chủ đích an toàn của ngưỡng, không phải do overhead tính toán.
  - Ở **QP 37** (nén mạnh), chính bộ mã hóa VTM 23.0 gốc đã tự động dừng sớm rất nhiều khối lớn nhờ các công cụ mặc định, khiến dư địa tối ưu thêm bị thu hẹp.
  - Do đó, vùng QP trung bình (`27` và `32`) là nơi sự kết hợp giữa Sobel và AI phát huy cân bằng tốt nhất.

### Câu 22. Trong bảng kết quả 34 chuỗi và đa khung hình, tại sao một số chuỗi như `BQSquare` (+1,69% / +1,79%) hay `Vidyo2` (+1,58%) có BD-Rate vượt ngưỡng 1%, trong khi vài chuỗi QCIF lại có BD-Rate âm (−0,24%)?
- **Liên quan:** Slide 12, 15; Mục IV.C & IV.F của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  - **Các chuỗi vượt 1% (`BQSquare`, `Vidyo2`):** Đây là các chuỗi độ phân giải nhỏ/trung bình có **rất nhiều chi tiết nhân tạo sắc nét hoặc kết cấu lặp tần số cao** (mặt nước gợn sóng, gạch lát, chữ/đồ họa nhỏ). Khi cắt tỉa góc hoặc dừng sớm ở kích thước `16×16`–`32×32`, sai số RDO cục bộ trên các kết cấu phức tạp này tích lũy nhiều hơn so với video tự nhiên độ phân giải cao.
  - **Các chuỗi có BD-Rate âm nhẹ** (`BigBuckBunny 176×144` đạt `-0,24%`, `Parkrun 176×144` đạt `-0,03%`): Trong VVC, bước lọc sơ bộ RMD dựa trên độ đo đơn giản Hadamard SATD đôi khi chọn nhầm ứng viên không tối ưu cho RDO toàn phần, hoặc việc dừng sớm một nhánh chia giúp phân bổ lại ngân sách bit hợp lý hơn giữa các khối lân cận, dẫn đến hiệu quả nén vô tình nhỉnh hơn nhẹ so với bản gốc.

### Câu 23. Làm sao chứng minh được việc chọn ngưỡng `τ = 0,60` là khách quan chứ không phải "tinh chỉnh vừa khít theo tập kiểm thử" (overfitting to test set)?
- **Liên quan:** Slide 9, 14; Mục III.C.2 & IV.D của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Ngưỡng `τ = 0,60` được xác định **trước hoàn toàn** bằng cách quét từ `0,50` đến `0,85` trên **tập Validation gồm 3 chuỗi** (`Garden, Husky, SignIrene`), nơi nó đạt cân bằng tốt giữa `SPLIT Recall` (97,42%) và `NO_SPLIT Precision` (82,70%). Sau đó khi đem giá trị cố định `0,60` này chạy thực nghiệm mù trên 6 chuỗi CTC (Ablation), 18 chuỗi Modified CTC và 2 chuỗi UHD 4K hoàn toàn chưa từng thấy, nó tiếp tục giữ đúng BD-Rate dưới 1% (`+0,96%`, `+0,73%`, `+0,11%`). Khi thử quét lại ngưỡng trên 6 chuỗi CTC để kiểm chứng hậu kiểm, `τ = 0,55` cho BD-Rate `+1,11%` (vượt 1%) còn `τ = 0,65` giảm tốc độ xuống còn `+6,38%`, xác nhận lựa chọn `0,60` từ tập Validation là hoàn toàn chính xác.

### Câu 24. Tại sao các nghiên cứu SOTA trước đây giảm được 44%–62% thời gian, trong khi phương pháp đề xuất chỉ đạt ~6%–10%?
- **Liên quan:** Slide 16; Mục IV.G của bài báo. *(Câu hỏi trọng tâm hay bị Hội đồng hỏi xoáy)*
- **Gợi ý trả lời nhanh (30–60 giây):**
  Sự chênh lệch này đến từ **ba yếu tố bản chất** đã được phân tích thẳng thắn trong bài báo:
  1. **Nền tảng đối chứng khác biệt hoàn toàn:** Các công trình trước đo trên **VTM 2.0 đến 10.0**, khi nhiều công cụ tăng tốc mặc định chưa được bật đầy đủ. Đề xuất của đồ án chạy trên **VTM 23.0** — phiên bản đã tích hợp sẵn 7 công cụ tăng tốc mạnh ở mức mặc định.
  2. **Mức độ bảo thủ để giữ BD-Rate dưới 1%:** Các nghiên cứu trước chấp nhận BD-Rate cao hơn, từ **+1,20% đến +1,93%** (thậm chí tới +2,43%), trong khi đồ án ưu tiên chất lượng nén với BD-Rate chỉ **+0,11% đến +0,98%**.
  3. **Phạm vi can thiệp có chủ đích:** Mô hình AI mới chỉ dừng sớm `NO_SPLIT` ở miền `16×16`–`32×32` với ngưỡng bảo thủ `0,60`, chưa tỉa hướng `BT/TT` (chia đôi/chia ba ngang dọc) và chưa can thiệp khối `64×64`.
- **Dẫn chứng số liệu:** Xét về hiệu suất đánh đổi tốc độ/tổn hao (`ΔT / BD-Rate`), đồ án đạt `8,5–12,1` trên nền VTM 23.0 vốn đã rất nhanh, hoàn toàn không dùng mạng CNN nặng hay GPU, và giữ nguyên tương thích tuyệt đối với VTM 23.0.

---

## NHÓM 6: CHI PHÍ PHỤ TRỢ, HẠN CHẾ & HƯỚNG PHÁT TRIỂN (SLIDE 15, 17)

### Câu 25. Trong chi phí phụ trợ (Profiling) từ 0,17% đến 2,11%, thành phần nào tốn thời gian nhất và điều này gợi ý gì cho tối ưu tương lai?
- **Liên quan:** Slide 15, 17; Mục IV.C của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Kết quả đo Profiling trên 4 chuỗi đại diện cho thấy một phát hiện rất thú vị:
  - Bộ phân loại **Random Forest 12 cây** cực kỳ nhẹ, chỉ chiếm tối đa **0,065%** tổng thời gian CPU (tương đương `0,08–25,97 ms`).
  - Phần lớn chi phí phụ trợ (**74,8% đến 98,0%** tổng overhead) lại nằm ở **vòng lặp tính toán Sobel trên từng CU** (`0,24–1.057,84 ms`).
  Điều này chỉ ra trực tiếp hướng tối ưu hiệu năng tiếp theo: nếu vector hóa tính toán Sobel bằng tập lệnh xử lý song song mức dữ liệu (SIMD) hoặc tái sử dụng bản đồ gradient tính một lần ở mức CTU/khung hình thay vì tính lại trên từng CU con, chi phí phụ trợ sẽ giảm xuống gần như bằng không.

### Câu 26. Nếu muốn đẩy mức tiết kiệm thời gian lên 25%–40% mà vẫn giữ kiến trúc nhẹ, hướng đi khả thi nhất là gì?
- **Liên quan:** Slide 17; Mục V của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  Từ phân tích thực nghiệm, có **ba bước nâng cấp** trực tiếp nhất:
  1. **Mở rộng sang tỉa hướng phân hoạch MTT (`BT_H/TT_H` so với `BT_V/TT_V`):** Hiện tại mô hình mới dừng ở quyết định nhị phân `NO_SPLIT` hay `SPLIT`. Khi một khối buộc phải chia, việc dự đoán loại bỏ các nhánh chia ngang hoặc chia dọc không phù hợp sẽ cắt giảm thêm phần lớn cây tìm kiếm.
  2. **Mở rộng phạm vi lên khối `64×64`:** Kết hợp thêm các đặc trưng ngữ cảnh chi phí RDO của các khối lân cận để đảm bảo an toàn khi dừng sớm trên khối lớn.
  3. **Thiết kế ngưỡng thích ứng theo QP (`τ(QP)`):** Thay vì cố định `0,60` cho mọi QP, có thể nới ngưỡng ở QP trung bình/cao và thắt chặt ở QP thấp để tối ưu đường cong đánh đổi R-D.

### Câu 27. Hệ thống có cho phép người dùng tự điều chỉnh mức độ đánh đổi giữa tốc độ và chất lượng nén khi vận hành thực tế mà không cần huấn luyện lại mô hình không?
- **Liên quan:** Slide 6, 14; Mục III.A & IV.D của bài báo.
- **Gợi ý trả lời nhanh (30–60 giây):**
  **Có.** Hệ thống cho phép điều chỉnh linh hoạt ở hai cấp độ ngay tại thời điểm chạy mà không cần huấn luyện lại mô hình Random Forest:
  1. **Bật/tắt độc lập từng tầng:** Có thể chạy riêng tầng AI khi cần bảo toàn chất lượng cực cao (`+4,15%` thời gian, BD-Rate chỉ `+0,18%`), chạy riêng Sobel, hoặc bật Hybrid (`+8,41%` đến `+9,69%` thời gian).
  2. **Điều chỉnh ngưỡng xác suất bất đối xứng `τ`:** Bằng cách thay đổi tham số `τ` trong khoảng `0,50–0,70`, người dùng có thể dịch chuyển trơn tru trên đường cong đánh đổi từ chế độ ưu tiên chất lượng (`τ = 0,65`: giảm `+6,38%` thời gian, BD-Rate `+0,75%`) sang chế độ ưu tiên tốc độ cao (`τ = 0,50`: giảm `+13,16%` thời gian, BD-Rate `+1,39%`).
