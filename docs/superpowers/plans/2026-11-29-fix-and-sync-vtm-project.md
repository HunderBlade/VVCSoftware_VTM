# VTM 23.0 Code Fixes & Project-Wide Documentation Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix non-breaking C++/Python bugs with bit-exact anchor verification, execute leakage-free re-training and `--workers 1` re-benchmarking on HPC (Track A), and synchronize all project reports, logs, checklists, LaTeX papers, and DOCX/Overleaf assets to a single verified source of truth.

**Architecture:** Execute in four sequential phases: (1) safe C++/Python bug fixes verified with anchor bitstream SHA-256 parity and `CuSplitPredictor.h` diff check, (2) Track A leakage-free re-train + `--workers 1` Slurm job submission on HPC (only inside `/datastore/binhvp/VoQuangHung`, stopping agy execution immediately after job submission to avoid polling tokens), (3) one-pass synchronization of all Markdown and LaTeX documentation with automated CSV-to-doc cross-check, and (4) updating `generate_paper_assets.py` and regenerating `.docx`, `.pdf` (checking for `??` / undefined references), and Overleaf `.zip` outputs.

**Tech Stack:** C++17 (VTM 23.0, MSVC 19.51 / GCC 13.3.0), Python 3 (NumPy, SciPy, scikit-learn, pandas, python-docx, matplotlib), Slurm HPC (`binhvp@10.204.2.109`), LaTeX (`pdflatex` + IEEEtran).

## Global Constraints

- Never touch `source/Lib/CommonLib/`, `source/Lib/DecoderLib/`, `source/App/DecoderApp/`, or `cfg/` (preserve 100% VVC decoder compliance and bit-exact anchor parity when `--FastSobelIntra=0 --FastAIQTMT=0`).
- **HPC Sandbox Rule:** All remote work on `binhvp@10.204.2.109` MUST stay strictly inside `/datastore/binhvp/VoQuangHung` (never write to `/home/binhvp` or other user folders; always prefix jobs with `--job-name=VoQuangHung_...` and max 4 CPUs on partition `small`).
- **No Polling Rule:** Once HPC Slurm jobs are submitted, DO NOT poll every 20 minutes; report the submitted Job IDs and stop so the user can resume when jobs finish.
- All runtime numbers in papers and reports must match `data/benchmark_results.csv` and `data/paper_review/*.csv` verbatim.
- Do not run `document/paper/generate_paper_assets.py` until `paper_en.tex` and `paper_vi.tex` are finalized in Phase 3.
- Commit on branch `agent/2026-11-29-fix-sync-vtm` (never on `main`/`master` or detached `HEAD`). After code modifications, run `graphify update .`.

## Review Focus

- **Bit-exact anchor parity after Phase 1 C++ edits:** Capture SHA-256 of anchor `.vvc` bitstream (`--FastSobelIntra=0 --FastAIQTMT=0`) BEFORE Phase 1 edits and verify exact hash match AFTER rebuild.
- **Double-source-of-truth for `CuSplitPredictor.h`:** After updating `train_cu_model.py`, run it on existing `data/vvc_cu_dataset.csv` (`random_state=42`) to a temp header and `diff` against `source/Lib/EncoderLib/CuSplitPredictor.h`—ensure ONLY `var_val` clamping and the 2-arg `shouldEarlyTerminateNoSplit` signature differ.
- **10-bit `.yuv` inputs in Python scripts:** Add explicit `--bit-depth` CLI flag (default auto-detect 8, with filename heuristic fallback + `WARNING:` log) instead of fragile regex alone; verify no other 8-bit assumptions (PSNR/clamping is handled by VTM).
- **Lossless `cu.qp == 0` in `IntraSearch.cpp`:** `cu.qp ? ...` treats `0` as falsy; fix to `(cu.qp >= 0) ? cu.qp : ...`.
- **Sequence-level split & unseen 18-seq JVET CTC (Track A):** Explicitly tag `seq_name` in dataset extraction, exclude all 18 JVET CTC & 2 UHD 4K sequences from training/validation, split the remaining non-CTC sequences into Train / Validation / Test by sequence, and select `tau` on Validation only.

---

## Phase 1: Safe Code & Script Fixes (Zero Impact on Existing 8-bit Results)

### Task 0: Create Working Branch & Capture Baseline Anchor Bitstream Hash

**Files:**
- Baseline binary: `bin/vs18/msvc-19.51/x86_64/release/EncoderApp.exe`
- Test input: `data/test_64x64.yuv`

- [ ] **Step 1: Create `agent/2026-11-29-fix-sync-vtm` branch**
  Run: `git checkout -b agent/2026-11-29-fix-sync-vtm`
  Expected: Switched to new branch `agent/2026-11-29-fix-sync-vtm`.

- [ ] **Step 2: Capture pre-edit anchor bitstream SHA-256**
  Run `EncoderApp.exe -c cfg/encoder_intra_vtm.cfg -i data/test_64x64.yuv -wdt 64 -hgt 64 -fr 30 -f 1 -q 32 -b data/anchor_pre_fix.vvc -o "" --FastSobelIntra=0 --FastAIQTMT=0` and record `(Get-FileHash data/anchor_pre_fix.vvc -Algorithm SHA256).Hash`.

---

### Task 1: Fix `CuSplitPredictor.h` `var_val` clamping & `train_cu_model.py` 2-arg header generator

**Files:**
- Modify: `source/Lib/EncoderLib/CuSplitPredictor.h` (around `var_val` computation)
- Modify: `scripts/train_cu_model.py` (embedded C++ `extractFeatures` & `shouldEarlyTerminateNoSplit`)

- [ ] **Step 1: Clamp `f.var_val` in `CuSplitPredictor.h`**
  Change `f.var_val = (float)((sumSq / totalPix) - (f.mean_val * f.mean_val));` to:
  `f.var_val = std::max(0.0f, (float)((sumSq / totalPix) - (f.mean_val * f.mean_val)));`

- [ ] **Step 2: Update `generate_cpp_header` template in `scripts/train_cu_model.py`**
  1. Clamp `f.var_val` with `std::max(0.0f, ...)` in the embedded `extractFeatures` template.
  2. Change `shouldEarlyTerminateNoSplit(const CuFeatures& f)` to:
     ```cpp
     inline bool shouldEarlyTerminateNoSplit(const CuFeatures& f, float threshold = NO_SPLIT_PROB_THRESHOLD)
     {
       if (f.var_val == 0.0f) return true;
       return predictNoSplitProb(f) >= threshold;
     }
     ```

- [ ] **Step 3: Verify generator parity (no double-source-of-truth drift)**
  Run `python -m py_compile scripts/train_cu_model.py`, and diff a freshly generated header (to a scratch path) against `source/Lib/EncoderLib/CuSplitPredictor.h` to verify no unintended diffs exist outside `var_val` clamp and the 2-arg `shouldEarlyTerminateNoSplit`.

---

### Task 2: Fix `QP = 0` fallback in `IntraSearch.cpp` and verify Bit-Exact Anchor Parity

**Files:**
- Modify: `source/Lib/EncoderLib/IntraSearch.cpp` (around `int qp = cu.qp ? ...`)

- [ ] **Step 1: Fix `cu.qp == 0` falsy check in `IntraSearch.cpp`**
  Change `int qp = cu.qp ? cu.qp : (cu.slice ? cu.slice->getSliceQp() : 32);` to:
  `int qp = (cu.qp >= 0) ? cu.qp : (cu.slice ? cu.slice->getSliceQp() : 32);`

- [ ] **Step 2: Rebuild Release binary and verify bit-exact anchor parity**
  Run `.\build.bat`, `.\run_test.bat`, and re-encode `data/test_64x64.yuv` with `--FastSobelIntra=0 --FastAIQTMT=0` to `data/anchor_post_fix.vvc`.
  Assert `(Get-FileHash data/anchor_post_fix.vvc).Hash == <pre-edit hash>`, then delete the temporary `.vvc` files.

- [ ] **Step 3: Commit Phase 1 C++ & generator fixes**
  ```bash
  git add source/Lib/EncoderLib/CuSplitPredictor.h source/Lib/EncoderLib/IntraSearch.cpp scripts/train_cu_model.py
  git commit -m "fix: clamp var_val, handle qp=0 in IntraSearch, and sync 2-arg threshold in train_cu_model.py"
  ```

---

### Task 3: Add `--bit-depth` CLI flag and 10-bit `.yuv` support in Python scripts

**Files:**
- Modify: `scripts/benchmark_sobel.py`
- Modify: `scripts/extract_dataset.py`

- [ ] **Step 1: Add `--bit-depth` CLI argument (`type=int, choices=[8, 10], default=None`)**
  In both `scripts/benchmark_sobel.py` and `scripts/extract_dataset.py`:
  - If `--bit-depth` is provided, use it explicitly (`bps = 2 if bit_depth == 10 else 1`).
  - If omitted on `.y4m`, parse `bps` from Y4M header.
  - If omitted on `.yuv`, default to `8` (`bps = 1`), unless filename matches `r'(?:10bit|p10)'` in which case set `bps = 2` and print a `WARNING:` log recommending `--bit-depth 10`.
  - Compute `frame_bytes = w * h * 3 // 2 * bps`. Pass `-ibd` / `--InputBitDepth` if needed when `bps == 2` for raw `.yuv` (verified: VTM computes PSNR/clamping internally).

- [ ] **Step 2: Verify syntax & commit**
  Run: `python -m py_compile scripts/benchmark_sobel.py scripts/extract_dataset.py`
  ```bash
  git add scripts/benchmark_sobel.py scripts/extract_dataset.py
  git commit -m "fix: add --bit-depth flag and 10-bit yuv frame size handling"
  ```

---

## Phase 2: Track A — Leakage-Free Re-Train & `--workers 1` Re-Benchmark on HPC

### Quantitative Budget & Fallback Criteria
- **Estimated HPC Time (Partition `small`, max 4 CPUs):**
  - Sync code + rebuild `EncoderAppStatic` (GCC 13.3.0 Release): ~5 min
  - Re-extract non-CTC dataset (23+ sequences, 1 frame x 4 QPs): ~15 min
  - Re-train RF model (`train_cu_model.py` sequence-split) + rebuild `EncoderAppStatic`: ~5 min
  - Slurm jobs (`--workers 1`): `jvet_ctc_w1` (~4.5h), `jvet_4k_w1` (~4.7h), `ablation` (~8h), `34seq_w1` (~1.5h).
- **Fallback Criterion:** If HPC queue/runtime exceeds **24 hours** or misses the user's deadline, fall back to **Track B** (keep existing numbers + add explicit leakage/1-frame/3-worker disclaimers).

### Task 4A: Update Extraction & Training Pipeline for Sequence-Level Split (Unseen CTC + Val Set)

**Files:**
- Modify: `source/Lib/EncoderLib/EncCu.cpp` (`saveCuTrainingData` — prepend `VTM_SEQ_NAME` env var if set, or keep compatible)
- Modify: `scripts/extract_dataset.py` (pass `VTM_SEQ_NAME` per sequence & support `--exclude-ctc` or `--folder`)
- Modify: `scripts/train_cu_model.py` (group-split by `seq_name` into Train / Val / Test; select `NO_SPLIT_PROB_THRESHOLD` on **Val** instead of `X_test`)

- [ ] **Step 1: Define Exact Split Protocol**
  - **18 JVET CTC + 2 UHD 4K sequences:** Strictly **0% in Train/Val/Test** (100% unseen).
  - **Remaining sequences** (non-CTC sequences from `benchmark_34seq`, i.e., excluding `BasketballPass`, `BQSquare`, `BlowingBubbles`, `RaceHorses_416x240`): split by `seq_name` into **Train (~70%) / Validation (~15%) / Held-out Test (~15%)**.
  - Select `tau` on **Validation**; report model accuracy/recall on **Held-out Test**.

- [ ] **Step 2: Implement sequence-tagged extraction & group-split training, verify locally on sample data, and commit**
  Run `python -m py_compile scripts/extract_dataset.py scripts/train_cu_model.py` and rebuild `EncoderApp.exe` locally to verify `EncCu.cpp` compiles cleanly.

### Task 4B: Sync Local Code to HPC (`/datastore/binhvp/VoQuangHung`), Rebuild, and Submit Slurm Jobs (Then STOP)

**Files:**
- Remote: `/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/` (strictly inside `/datastore/binhvp/VoQuangHung`)

- [ ] **Step 1: Sync updated C++ & Python files to HPC**
  Use `scp` to copy modified `source/`, `scripts/` to `/datastore/binhvp/VoQuangHung/VVCSoftware_VTM/` and rebuild `bin/EncoderAppStatic` (Release, AVX2).

- [ ] **Step 2: Run leakage-free extraction & training on HPC, rebuild `EncoderAppStatic`, and submit `--workers 1` Slurm jobs**
  Submit Slurm jobs (`--job-name=VoQuangHung_...`, `--cpus-per-task=4` max) for `ablation`, `jvet_ctc_w1`, `jvet_4k_w1`, and `34seq_w1`.
  **CRITICAL:** Verify jobs are `PD` or `R` in `squeue -u binhvp`, report the Job IDs to the user, and **STOP immediately** (do NOT poll).

---

## Phase 3: Synchronize All Documentation (Execute After HPC Jobs Complete)

### Task 5: Update HPC Logs, Checklists, and Deprecate Stale Multi-Worker Reports

**Files:**
- Modify: `document/HPC_SESSION_LOG.md`
- Modify: `document/POST_HPC_CHECKLIST.md`
- Modify: `document/paper_review/BENCHMARK_JVET_CTC_18SEQ.md`
- Modify: `document/paper_review/BENCHMARK_JVET_4K.md`
- Modify: `document/paper_review/PAPER_REVIEW_SUMMARY.md`

- [ ] **Step 1: Pull final HPC `*.csv` / `*.md` results and verify Job IDs via `sacct`**
  Verify exact Job IDs (`192566` CANCELLED, `192712` COMPLETED, `193208` COMPLETED, `193209` COMPLETED, `193210` COMPLETED, `198448` COMPLETED, `198449` COMPLETED, plus new Track A Job IDs).
- [ ] **Step 2: Update `HPC_SESSION_LOG.md`, `POST_HPC_CHECKLIST.md`, `PAPER_REVIEW_SUMMARY.md`**
  Mark completed jobs, reconcile RAM spec (`32 GB` cgroup / `56 GB` node), remove broken `BENCHMARK_REPORT_HPC.md` link, and add `> [!WARNING]` deprecation banners to old 4-w/2-w reports.

---

### Task 6: Update Project Reports (`BAO_CAO_DO_AN.md`, `BAO_CAO_SO_SANH_VTM.md`, `HUONG_DAN_DU_AN.md`, `BENCHMARK_REPORT.md`)

- [ ] **Step 1:** Document all **3 CLI flags** (`--FastSobelIntra`, `--FastAIQTMT`, `--FastAIQTMTThresh`), `EncAppCfg.cpp` Y4M `inputBitDepth = 8`, accurate `CuSplitPredictor.h` byte size, and full `document/` directory tree.
- [ ] **Step 2:** Update `BAO_CAO_DO_AN.md` & `BENCHMARK_REPORT.md` with the final `--workers 1` 34-seq, 18-seq JVET CTC, UHD 4K, Ablation, and Threshold Sweep results.

---

### Task 7: Update `paper_en.tex` and `paper_vi.tex` + Automated CSV Cross-Check

**Files:**
- Modify: `document/paper/paper_en.tex`
- Modify: `document/paper/paper_vi.tex`

- [ ] **Step 1: Search-and-update by exact pattern (NOT hardcoded line numbers)**
  - Search `FastSobelIntra` / `FastAIQTMT`: add `--FastAIQTMTThresh` and `EncAppCfg.cpp` Y4M `inputBitDepth = 8`.
  - Search `Test Conditions` / `Điều kiện Thử nghiệm`: explicitly state `--workers` count, sequence-level split (Track A), and alias mapping (`Foreman`, `BQSquare`, `BlowingBubbles`, `RaceHorses`).
  - Search `\label{eq:timesaving}`: align $\Delta T$ formula with unweighted per-sequence mean $\overline{\Delta T} = \frac{1}{N}\sum_{i=1}^N \Delta T_i$ (matching `benchmark_sobel.py`) and unify Class D (`8.32%`).

- [ ] **Step 2: Run automated CSV-to-Doc cross-check script**
  Run a Python verification script comparing every summary number in `paper_en.tex`, `paper_vi.tex`, `BAO_CAO_DO_AN.md`, and `PAPER_REVIEW_SUMMARY.md` against `data/benchmark_results.csv` and `data/paper_review/*.csv`.
  Expected: 0 mismatches.

---

## Phase 4: Sync `generate_paper_assets.py` & Regenerate Outputs

### Task 8: Update `generate_paper_assets.py` and Rebuild `.docx`, `.pdf`, and Overleaf `.zip`

**Files:**
- Modify: `document/paper/generate_paper_assets.py`

- [ ] **Step 1:** Update `generate_paper_assets.py` constants (`8.32%`, `--FastAIQTMTThresh`, Track A results) and add Ablation, Threshold Sweep, JVET CTC + 4K, and SOTA tables to `build_docx()`.
- [ ] **Step 2:** Run `python document/paper/generate_paper_assets.py` and compile `paper_en.tex` & `paper_vi.tex` with `pdflatex` (2 passes each).
- [ ] **Step 3: Check `pdflatex` logs & PDF page counts**
  Grep `paper_en.log` and `paper_vi.log` for `Warning: Reference`, `undefined`, `multiply-defined`, or `??`; verify page counts match expected layout, then clean `*.aux`, `*.log`, `*.out`.
- [ ] **Step 4: Run `graphify update .` and final commit.**
