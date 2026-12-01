# Ghi chú Bàn giao & Việc cần làm Phiên tiếp theo

Cập nhật: 2026-12-01 02:37 (+07)  
Nhánh Git hiện tại: `agent/2026-11-29-fix-sync-vtm`

---

## 1. Những gì đã hoàn tất

### Hạ tầng local (XERJ)
- Đã cài `xerj v1.0.0-rc.105` và index các thư mục `source`, `doc`, `document`, `cfg`, `scripts` với dữ liệu lưu tại `E:\Xerj\data`.
- Khi mở máy lại, nếu cần dùng XERJ hãy chạy:
  ```powershell
  E:\Xerj\start-xerj.ps1
  ```

### Giai đoạn 0 & Giai đoạn 1 (Đã xong 100%)
- **0.1 (`test_64x64.yuv` chênh ~3 dB):** Đã xác minh không phải lỗi `InputBitDepth`. Tách riêng flag cho thấy `AI-only` cho `1,736 bits / 44.4306 dB` (trùng Anchor), còn `Sobel-only` cho `1,552 bits / 41.4664 dB` (trùng Hybrid) do Sobel cắt tỉa mode trên 1 CTU đơn lẻ không có MPM lân cận.
- **0.2 (Bit-exact Parity):** Job `227784` (`VoQuangHung_parity`) đã **`COMPLETED`** với **`PARITY_RESULT=PASS (all 16 cases bit-exact)`** (`cmp -s` + `SHA-256` trùng 16/16 qua `BQSquare`, `BQMall`, `FourPeople`, `Cactus` $\times$ 4 QP).
- **0.3 (Biên `M* ± 2` Sobel):** Đã xác minh trong [IntraSearch.cpp](file:///E:/VVCSoftware_VTM/source/Lib/EncoderLib/IntraSearch.cpp#L212-L222) dùng `if (m >= 2 && m <= 66)` (bỏ qua hợp lệ, không clamp/wrap).
- **0.4 (`CuSplitPredictor.h` vs `.joblib`):** Đã kiểm chứng trên 500 mẫu: sai lệch xác suất max `0.000002`, đồng thuận `@0.60` đạt `100.00%`, cùng thang 10-bit `[0..1023]`.
- **Giai đoạn 1 (ML & Tài liệu):** Tái lập chính xác `79.22%` (`@0.50`) trên `data/vvc_cu_dataset_clean.csv` (HPC), xuất đủ **majority baseline `65.83%`**, **AUC-ROC `0.8524`**, tại `@0.60`: `Acc=79.31%`, `NO_SPLIT` (`P=83.36%`, `R=49.29%`, `F1=61.95%`), `SPLIT Recall=94.89%`; liệt kê đủ 21 chuỗi `extra_y4m` (14/3/4); xác minh 4 chuỗi `416x240` và thông tin `Saldanha et al.` (`VTM 10.0`), `Park & Kang` (TT-level).

### Thực nghiệm bổ sung B2 & B3 (Đã xong & đã tải về local)
- **B2 (`T=0.65`, `T=0.70`):** Đã có tại [thresh_hybrid_t065.csv](file:///E:/VVCSoftware_VTM/data/paper_review/thresh_hybrid_t065.csv) (`+6.38%` time saving, `+0.75%` BD-Rate) và [thresh_hybrid_t070.csv](file:///E:/VVCSoftware_VTM/data/paper_review/thresh_hybrid_t070.csv) (`+5.69%` time saving, `+0.83%` BD-Rate).
- **B3 (Profiling Overhead):** Đã có tại [b3_profiling.csv](file:///E:/VVCSoftware_VTM/data/paper_review/b3_profiling.csv) & [B3_PROFILING.md](file:///E:/VVCSoftware_VTM/document/paper_review/B3_PROFILING.md) (tổng overhead `0.167%–2.108%` thời gian user).

### Chỉnh sửa bài báo (`A1`–`A6`)
- Đã cập nhật toàn bộ **`A1`, `A2`, `A3`, `A4`, `A5`, `A6`** vào [paper_en.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_en.tex) và [paper_vi.tex](file:///E:/VVCSoftware_VTM/document/paper/paper_vi.tex), biên dịch sạch ra `paper_en.pdf` (8 trang) và `paper_vi.pdf` (8 trang).

---

## 2. Việc cần làm khi mở máy lại

### Bước 1: Kiểm tra & thu kết quả Job `227785` (`VoQuangHung_b1`) trên HPC
- SSH kiểm tra tiến độ trên `binhvp@10.204.2.109`:
  ```bash
  SLURM_CONF=/cm/shared/apps/slurm/etc/slurm/slurm.conf /cm/local/apps/slurm/current/bin/squeue -u binhvp
  SLURM_CONF=/cm/shared/apps/slurm/etc/slurm/slurm.conf /cm/local/apps/slurm/current/bin/sacct -j 227785 --format=JobID,State,Elapsed,ExitCode
  ls /datastore/binhvp/VoQuangHung/b1_queue/results | wc -l
  ```
- Tổng số task của B1 là **120** (`6 chuỗi × 4 QP × 5 reps`).
  - **Nếu job bị `TIMEOUT` sau 24h mà chưa đủ 120 file `.json`:** xóa các thư mục lock mồ côi trong `b1_queue/locks/` (những `tid` chưa có file `tid.json` trong `b1_queue/results/`), rồi `sbatch /datastore/binhvp/VoQuangHung/hpc_scripts/run_b1.sh` để chạy tiếp phần còn lại.
  - **Khi đủ 120/120 và có `b1_multiframe.csv` / `B1_MULTIFRAME.md`:** tải về `E:\VVCSoftware_VTM\data\paper_review\` và `E:\VVCSoftware_VTM\document\paper_review\`.

### Bước 2: Đưa số liệu `B1`, `B2`, `B3` vào `paper_en.tex` & `paper_vi.tex`
1. **B1:** Thêm bảng/đoạn kết quả lặp 5 lần (mean $\pm$ std của $\Delta T$ theo từng cặp) và đa frame (16 frame, `TemporalSubsampleRatio=8`) trên 6 chuỗi đại diện.
2. **B2:** Bổ sung 2 dòng `0.65` và `0.70` vào bảng `tab:thresh_runtime` (chỉ để báo cáo độ nhạy, giữ nguyên điểm vận hành $\tau = 0.60$).
3. **B3:** Bổ sung số liệu overhead của Sobel + RF (`b3_profiling.csv`) vào phần phân tích nguyên nhân tại `QP 22` và `QCIF`.
4. *(Tùy chọn `A2`)* Bổ sung thêm 2–3 bài báo VVC trên `VTM >= 10` (2022–2025) vào mục *Related Work*.

### Bước 3: Đồng bộ `generate_paper_assets.py` & Xuất tài sản
- Cập nhật [generate_paper_assets.py](file:///E:/VVCSoftware_VTM/document/paper/generate_paper_assets.py) khớp toàn bộ nội dung mới, chạy để xuất `figures/*`, `.docx` và Overleaf `.zip`.

### Bước 4: Biên dịch cuối, kiểm tra PDF & Commit
- Biên dịch `pdflatex` 2 pass trên `paper_en.tex` và `paper_vi.tex`, kiểm tra trực quan hiển thị bảng `tab:jvet_ctc`, `tab:sota`, Hình 3(b).
- Chạy `graphify update .` (do repo có `graphify-out/`).
- Dọn file build tạm nếu cần và commit trên nhánh `agent/2026-11-29-fix-sync-vtm`.
