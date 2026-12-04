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
