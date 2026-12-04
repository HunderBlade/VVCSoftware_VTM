# Thư mục Tài liệu Dự án (`document/`)

Toàn bộ tài liệu dự án, báo cáo thực nghiệm, hướng dẫn vận hành, bài báo khoa học và tài liệu tham chiếu gốc của JVET VTM 23.0 được tập trung quản lý tại đây.

## Cấu trúc thư mục

```text
document/
├── README.md                          # Trang chỉ mục tài liệu (file này)
├── thesis/                            # Báo cáo đồ án tốt nghiệp hoàn chỉnh (.docx, .md, figures/)
├── reports/                           # Báo cáo tổng hợp & kết quả đồ án
├── guides/                            # Hướng dẫn vận hành dự án & nhật ký HPC
├── paper/                             # Mã nguồn LaTeX (EN/VI), hình vẽ, script sinh asset
├── paper_review/                      # 12 báo cáo thực nghiệm chi tiết (Track A, B1, B2, B3)
└── vtm_ref/                           # Tài liệu kỹ thuật gốc từ JVET VTM 23.0 (trước đây là doc/)
```

## Danh mục tài liệu chính

### 1. Báo cáo (`reports/` & `thesis/`)
- [BAO_CAO_DO_AN_TOT_NGHIEP.docx](thesis/BAO_CAO_DO_AN_TOT_NGHIEP.docx) / [BAO_CAO_DO_AN_TOT_NGHIEP.md](thesis/BAO_CAO_DO_AN_TOT_NGHIEP.md) — Báo cáo đồ án tốt nghiệp đầy đủ (5 chương, chuẩn khuôn Word + Markdown nguồn).
- [SLIDE_BAO_VE_DO_AN.pptx](thesis/SLIDE_BAO_VE_DO_AN.pptx) — Slide thuyết trình bảo vệ đồ án tốt nghiệp (18 slide 16:9 kèm Speaker Notes).
- [KICH_BAN_THUYET_TRINH.md](thesis/KICH_BAN_THUYET_TRINH.md) — Kịch bản thuyết trình chi tiết cho 18 slide (~15–17 phút, kèm mẹo trả lời nhanh).
- [BAO_CAO_DO_AN.md](reports/BAO_CAO_DO_AN.md) — Báo cáo đồ án tóm tắt kỹ thuật.
- [BAO_CAO_SO_SANH_VTM.md](reports/BAO_CAO_SO_SANH_VTM.md) — Báo cáo so sánh chi tiết với VTM 23.0 gốc.
- [PAPER_REVIEW_SUMMARY.md](reports/PAPER_REVIEW_SUMMARY.md) — Tổng hợp kết quả thực nghiệm (Track A, Phase 0, B1, B2, B3).

### 2. Hướng dẫn & Nhật ký (`guides/`)
- [HUONG_DAN_DU_AN.md](guides/HUONG_DAN_DU_AN.md) — Hướng dẫn cài đặt, biên dịch và vận hành dự án.
- [QA_BAO_VE_DO_AN.md](guides/QA_BAO_VE_DO_AN.md) — Bộ 38 câu hỏi & trả lời bảo vệ đồ án tốt nghiệp (kèm Cheat-sheet số liệu).
- [HPC_SESSION_LOG.md](guides/HPC_SESSION_LOG.md) — Nhật ký thực nghiệm trên cụm Slurm HPC.
- [HUONG_DAN_KET_NOI_HPC.pdf](guides/HUONG_DAN_KET_NOI_HPC.pdf) — Tài liệu hướng dẫn kết nối HPC.

### 3. Bài báo khoa học (`paper/`)
- [paper_en.tex](paper/paper_en.tex) / [paper_en.pdf](paper/paper_en.pdf) / [paper_en.docx](paper/paper_en.docx) — Bản thảo tiếng Anh.
- [paper_vi.tex](paper/paper_vi.tex) / [paper_vi.pdf](paper/paper_vi.pdf) / [paper_vi.docx](paper/paper_vi.docx) — Bản thảo tiếng Việt.
- [generate_paper_assets.py](paper/generate_paper_assets.py) — Script sinh hình vẽ (`paper/figures/`), bảng LaTeX và DOCX.

### 4. Báo cáo thực nghiệm chi tiết (`paper_review/`)
- Benchmark: [BENCHMARK_34SEQ_W1.md](paper_review/BENCHMARK_34SEQ_W1.md), [BENCHMARK_JVET_CTC_18SEQ_W1.md](paper_review/BENCHMARK_JVET_CTC_18SEQ_W1.md), [BENCHMARK_JVET_4K_W1.md](paper_review/BENCHMARK_JVET_4K_W1.md)
- Ablation & Thresholds: [ABLATION_AI_T060.md](paper_review/ABLATION_AI_T060.md), [ABLATION_HYBRID_T060.md](paper_review/ABLATION_HYBRID_T060.md), [ABLATION_SOBEL.md](paper_review/ABLATION_SOBEL.md), [THRESH_HYBRID_T050.md](paper_review/THRESH_HYBRID_T050.md), [THRESH_HYBRID_T055.md](paper_review/THRESH_HYBRID_T055.md), [THRESH_HYBRID_T065.md](paper_review/THRESH_HYBRID_T065.md), [THRESH_HYBRID_T070.md](paper_review/THRESH_HYBRID_T070.md)
- Multi-frame & Profiling: [B1_MULTIFRAME.md](paper_review/B1_MULTIFRAME.md), [B3_PROFILING.md](paper_review/B3_PROFILING.md)

### 5. Tài liệu tham chiếu VTM gốc (`vtm_ref/`)
- [software-manual.pdf](vtm_ref/software-manual.pdf) / [software-manual.tex](vtm_ref/software-manual.tex) — Sổ tay phần mềm VTM chính thức của JVET.
- [DTrace for NextSoftware.pdf](vtm_ref/DTrace%20for%20NextSoftware.pdf), [NextSoftware-Data Structures.pdf](vtm_ref/NextSoftware-Data%20Structures.pdf), [pyuv_format.pdf](vtm_ref/pyuv_format.pdf).
