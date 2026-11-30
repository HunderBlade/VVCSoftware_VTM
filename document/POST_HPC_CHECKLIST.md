# Checklist việc cần làm sau khi HPC chạy xong

Cập nhật: 2026-11-30 14:30 (+07) — **ĐÃ HOÀN TẤT (Track A jobs 208214–208218)**.

## 1. Trạng thái server HPC

Các job Track A (Leakage-free RF + `--workers 1`) đã `COMPLETED` (`ExitCode 0:0`):
- `208214` (`VoQuangHung_trackA_train`, 00:00:28)
- `208215` (`VoQuangHung_34seq_w1`, 00:44:22)
- `208216` (`VoQuangHung_jvet_ctc_w1`, 04:25:19)
- `208217` (`VoQuangHung_jvet_4k_w1`, 04:39:11)
- `208218` (`VoQuangHung_ablation`, 08:07:32)

Kiểm tra trạng thái từ PowerShell trên máy local:

```powershell
ssh binhvp@10.204.2.109 "SLURM_CONF=/cm/shared/apps/slurm/etc/slurm/slurm.conf /cm/local/apps/slurm/current/bin/sacct -j 198448,198449 -X --format=JobID,JobName%26,State,Elapsed"
```

Xem tiến độ log:

```powershell
ssh binhvp@10.204.2.109 "tail -n 20 /datastore/binhvp/VoQuangHung/logs/jvet_ctc_w1_198448.out /datastore/binhvp/VoQuangHung/logs/jvet_4k_w1_198449.out"
```

## 2. Kéo kết quả đơn luồng về máy local

Khi cả `198448` và `198449` báo `COMPLETED`, chạy các lệnh sau để tải CSV và Markdown về local:

```powershell
scp binhvp@10.204.2.109:/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/data/paper_review/*_w1.csv E:\VVCSoftware_VTM\data\paper_review\
scp binhvp@10.204.2.109:/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/document/paper_review/*_W1.md E:\VVCSoftware_VTM\document\paper_review\
```

## 3. Cập nhật báo cáo và bài báo (theo thứ tự)

1. **Cập nhật báo cáo tổng hợp nội bộ:**
   - Mở `document/paper_review/PAPER_REVIEW_SUMMARY.md`, thay mục 4 bằng số liệu đơn luồng từ `BENCHMARK_JVET_CTC_18SEQ_W1.md` và `BENCHMARK_JVET_4K_W1.md` (xóa phần số 4-worker/2-worker hoặc giữ làm chú thích đối chiếu).

2. **Cập nhật `document/paper/paper_en.tex` và `document/paper/paper_vi.tex`:**
   - **Section IV-A (Test Conditions):** bổ sung hoặc cập nhật cấu hình phần cứng HPC cho thí nghiệm JVET CTC & 4K (2x Intel Xeon Platinum 8480C, GCC 13.3.0 Release AVX2, Ubuntu 24.04, VTM 23.0, `--workers 1`).
   - **Bảng kết quả JVET CTC 18 chuỗi + UHD 4K:** thêm bảng tổng hợp theo Class (A 2560x1600, B 1080p, C WVGA, D WQVGA, E 720p, và 4K Xiph 3840x2160) và theo QP (22/27/32/37), kèm bảng chi tiết 18+2 chuỗi nếu cần.
   - **Ghi rõ nguồn dữ liệu một cách minh bạch:**
     - `Traffic` và `PeopleOnStreet` (2560x1600) là chuỗi Class A của HEVC/VVC test set.
     - `crowd_run_2160p50` và `ducks_take_off_2160p50` (3840x2160) tải từ kho Xiph Derf (thay thế cho JVET Class A1/A2 gốc), và được đánh giá với `FrameSkip=60, Frames=1`.
   - **Cập nhật bảng SOTA (`tab:sota`):** thêm hoặc thay dòng `Proposed (18-Seq JVET CTC, 1-w)` với giá trị ΔT và BD-Rate đơn luồng mới đo được.
   - **Cập nhật Abstract, Contributions (#4), và Conclusion & Future Work:**
     - Đưa số liệu JVET CTC 18 chuỗi (+ 4K) vào Abstract và Contributions.
     - Trong mục Future Work, bỏ ý *"benchmark Class A/B/C HD and UHD sequences"* (vì đã thực hiện xong), chỉ giữ lại các hướng mở rộng như $64\times 64$ CTU, MTT $64\times 32$/$32\times 64$, ngưỡng $\tau(\text{QP})$, và Inter-frame (RA/LDB).

3. **Đồng bộ script sinh tài sản bài báo & xuất lại PDF/DOCX/Overleaf:**
   - Cập nhật `document/paper/generate_paper_assets.py` (nếu dùng để tạo `.docx`, biểu đồ vector `figures/*.pdf`, và `overleaf_paper_en.zip` / `overleaf_paper_vi.zip`).
   - Chạy lại `pdflatex` (2 pass) cho `paper_en.tex` và `paper_vi.tex` để tạo `paper_en.pdf` và `paper_vi.pdf` hoàn chỉnh.
   - Chạy `python document/paper/generate_paper_assets.py` (nếu đã cập nhật) để làm mới `paper_en.docx`, `paper_vi.docx`, và 2 file zip Overleaf.
   - Xóa file tạm LaTeX (`*.aux`, `*.log`, `*.out`) sau khi biên dịch xong.

4. **Kiểm tra cuối và dọn dẹp trên HPC (tùy chọn):**
   - Chạy `git status --short` trên local để kiểm tra toàn bộ thay đổi sạch sẽ.
   - Nếu cần giải phóng dung lượng trên HPC: kiểm tra `du -sh /datastore/binhvp/VoQuangHung` và xóa các file tạm `temp_*.vvc` (nếu còn sót) trong `VVCSoftware_VTM/data/`.
