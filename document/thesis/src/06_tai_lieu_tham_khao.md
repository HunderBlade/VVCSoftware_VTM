#! TÀI LIỆU THAM KHẢO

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

#! PHỤ LỤC A. HƯỚNG DẪN BIÊN DỊCH VÀ TÁI LẬP THỰC NGHIỆM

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
