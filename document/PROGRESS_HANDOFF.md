# Tiến trình Dự án & Hướng dẫn Tiếp tục Sau khi HPC Chạy Xong

Cập nhật: 2026-11-29 17:39 (+07)  
Nhánh Git hiện tại: `agent/2026-11-29-fix-sync-vtm`  
Kế hoạch tổng thể: `docs/superpowers/plans/2026-11-29-fix-and-sync-vtm-project.md`

---

## 1. Xác nhận tắt máy an toàn
**Có thể tắt máy cá nhân bình thường.** Toàn bộ các job Slurm đang chạy độc lập trên server HPC (`binhvp@10.204.2.109`, thư mục `/datastore/binhvp/VoQuangHung`), không phụ thuộc vào máy Windows ở local.

---

## 2. Những gì đã hoàn thành (Phase 1 & Nộp job Phase 2)

1. **Sửa lỗi code & script (Commit `de96f4118`):**
   - `source/Lib/EncoderLib/CuSplitPredictor.h`: clamp `f.var_val` bằng `std::max(0.0f, ...)` tránh sai số dấu phẩy động âm.
   - `source/Lib/EncoderLib/IntraSearch.cpp`: sửa `cu.qp >= 0` để không bỏ qua trường hợp lossless `QP=0`.
   - `scripts/train_cu_model.py`: đồng bộ template C++ sinh hàm `shouldEarlyTerminateNoSplit` 2 tham số `(const CuFeatures& f, float threshold = NO_SPLIT_PROB_THRESHOLD)` và clamp `var_val`.
   - `scripts/benchmark_sobel.py` & `scripts/extract_dataset.py`: thêm tham số `--bit-depth {8,10}` xử lý chuẩn `.yuv` 10-bit (có fallback cảnh báo).
   - Đã chạy `build.bat`, `run_test.bat`, và kiểm chứng **bit-exact anchor parity** trên `data/test_64x64.yuv` (`--FastSobelIntra=0 --FastAIQTMT=0`, SHA-256: `96ae7411b5cabbc981d2b0b7d39ca3bf35f78032ea7c3690608e768709ec329d`).

2. **Pipeline Train Không Leakage (Commit `b4ae8ee87`):**
   - `source/Lib/EncoderLib/EncCu.cpp`: hỗ trợ gắn nhãn `VTM_SEQ_NAME` khi trích xuất dataset.
   - `scripts/extract_dataset.py`: truyền `VTM_SEQ_NAME`, thêm `--output` và `--overwrite`.
   - `scripts/train_cu_model.py`: dùng `GroupShuffleSplit` theo `seq_name` (Train / Validation / Test tách biệt), chọn ngưỡng $\tau$ trên tập Validation.

3. **Đã đồng bộ lên HPC & Submit Slurm (`/datastore/binhvp/VoQuangHung/`):**
   - Đã tải bộ dữ liệu huấn luyện tách biệt `VideoSequences/extra_y4m` (21 chuỗi 4:2:0, không trùng bất kỳ chuỗi nào trong `benchmark_34seq`, `jvet_ctc`, hay `jvet_ctc_4k`) và `VideoSequences/benchmark_34seq`.
   - Các job đã submit:

| Job ID | Tên job | Nội dung | Trạng thái lúc nộp |
|---|---|---|---|
| `208214` | `VoQuangHung_trackA_train` | Train RF không leakage từ `vvc_cu_dataset_clean.csv` (180,649 mẫu đã trích ở `207953`), sinh `CuSplitPredictor.h`, rebuild `EncoderAppStatic` | `PD` (đang chạy/khởi động) |
| `208215` | `VoQuangHung_34seq_w1` | Benchmark 34 chuỗi (`--workers 1`) | `PD (Dependency: 208214)` |
| `208216` | `VoQuangHung_jvet_ctc_w1` | Benchmark 18 chuỗi JVET CTC (`--workers 1`) | `PD (Dependency: 208214)` |
| `208217` | `VoQuangHung_jvet_4k_w1` | Benchmark 2 chuỗi UHD 4K (`--workers 1`) | `PD (Dependency: 208214)` |
| `208218` | `VoQuangHung_ablation` | Ablation + Threshold Sweep 6 chuỗi (`--workers 1`) | `PD (Dependency: 208214)` |

---

## 3. Việc cần làm tiếp theo khi mở máy lại

### Bước 1: Kiểm tra trạng thái job trên HPC
Mở PowerShell tại `E:\VVCSoftware_VTM` và chạy:
```powershell
ssh binhvp@10.204.2.109 "SLURM_CONF=/cm/shared/apps/slurm/etc/slurm/slurm.conf /cm/local/apps/slurm/current/bin/squeue -u binhvp"
```
Đợi đến khi `squeue` trống, và kiểm tra cuối log trong `/datastore/binhvp/VoQuangHung/logs/` (`trackA_train_208214.out`, `34seq_w1_208215.out`, `jvet_ctc_w1_208216.out`, `jvet_4k_w1_208217.out`, `ablation_208218.out`) để xác nhận tất cả đều hoàn tất không lỗi.

### Bước 2: Gọi Antigravity chạy tiếp Phase 3 & Phase 4
Nhắn cho agent câu sau:
> *"HPC chạy xong rồi, hãy kéo kết quả mới về local và thực thi tiếp Phase 3 (đồng bộ toàn bộ tài liệu + cross-check CSV) và Phase 4 (cập nhật `generate_paper_assets.py`, xuất `.docx`/`.pdf`/`.zip`) theo kế hoạch `docs/superpowers/plans/2026-11-29-fix-and-sync-vtm-project.md`."*

### Checklist nội dung Phase 3 & 4 sẽ thực hiện:
- [ ] Kéo `CuSplitPredictor.h`, `data/models/*.joblib`, `data/paper_review/*.csv`, `document/paper_review/*.md` từ `/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/` về local và rebuild `build.bat` để đồng bộ binary Windows.
- [ ] Đồng bộ `HPC_SESSION_LOG.md`, `POST_HPC_CHECKLIST.md`, `PAPER_REVIEW_SUMMARY.md`, `BAO_CAO_DO_AN.md`, `BAO_CAO_SO_SANH_VTM.md`, `HUONG_DAN_DU_AN.md`, `BENCHMARK_REPORT.md` (đủ 3 cờ CLI `--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`, thông số `inputBitDepth=8`, và kết quả Track A mới nhất).
- [ ] Cập nhật `paper_en.tex` & `paper_vi.tex` (thêm `--FastAIQTMTThresh`, chuẩn hóa công thức $\Delta T$ theo unweighted mean, thống nhất Class D `8.32%`, ghi rõ protocol train `extra_y4m` không leakage + `--workers 1`).
- [ ] Chạy script đối chiếu tự động giữa mọi con số trong `.tex` / `.md` với các file `.csv`.
- [ ] Cập nhật `document/paper/generate_paper_assets.py` (thêm đủ bảng Ablation, Threshold Sweep, JVET CTC + 4K, SOTA vào `build_docx()`), chạy sinh `.docx` / `.zip` Overleaf, biên dịch `pdflatex` 2 pass và kiểm tra log không có `??` / undefined references.
- [ ] Chạy `graphify update .` và commit hoàn tất trên nhánh `agent/2026-11-29-fix-sync-vtm`.
