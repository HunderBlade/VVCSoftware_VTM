import os
import re
import sys
import time
import subprocess
import concurrent.futures
import threading
import csv
import argparse
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bd_rate import calc_bd_rate, calc_bd_psnr

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNIFIED_EXE = (
    os.path.join(ROOT_DIR, "bin", "vs18", "msvc-19.51", "x86_64", "release", "EncoderApp.exe")
    if os.name == "nt"
    else os.path.join(ROOT_DIR, "bin", "EncoderAppStatic")
)
CONFIG_CFG = os.path.join(ROOT_DIR, "cfg", "encoder_intra_vtm.cfg")
OUTPUT_CSV = os.path.join(ROOT_DIR, "data", "benchmark_results.csv")
AUTO_REPORT_MD = os.path.join(ROOT_DIR, "document", "BENCHMARK_REPORT_AUTO.md")
REPORT_MD = os.path.join(ROOT_DIR, "document", "BENCHMARK_REPORT.md")

KNOWN_MAPPINGS = {
    'foreman_cif.yuv': (352, 288, 30),
    'S13.yuv': (416, 240, 60),
    'S14.yuv': (416, 240, 50),
    'S15.yuv': (416, 240, 30),
}


def parse_y4m_header(path):
    """Parse YUV4MPEG2 header and return (w, h, fps_int, hdr_len, chroma_mult, bps)."""
    with open(path, "rb") as f:
        raw = f.read(300)
    if not raw.startswith(b"YUV4MPEG2 "):
        raise ValueError(f"Invalid Y4M signature: {path}")
    nl = raw.find(b"\n")
    if nl == -1:
        raise ValueError(f"Invalid Y4M header length: {path}")
    hdr = raw[:nl].decode("ascii", errors="replace")
    w = h = None
    fps_int = 30
    chroma = "420"
    for tok in hdr.split()[1:]:
        if tok.startswith("W"):
            w = int(tok[1:])
        elif tok.startswith("H"):
            h = int(tok[1:])
        elif tok.startswith("F") and ":" in tok[1:]:
            num, den = tok[1:].split(":", 1)
            if int(den) != 0:
                fps_int = max(1, round(int(num) / int(den)))
        elif tok.startswith("C"):
            chroma = tok[1:]
    if w is None or h is None:
        raise ValueError(f"Missing W/H in Y4M header: {path}")
    chroma_mult = 1.5
    if chroma.startswith("422"):
        chroma_mult = 2.0
    elif chroma.startswith("444"):
        chroma_mult = 3.0
    elif chroma.startswith("mono"):
        chroma_mult = 1.0
    bps = 2 if any(x in chroma for x in ("p9", "p10", "p12", "p16", "mono9", "mono10", "mono12")) else 1
    return w, h, fps_int, nl + 1, chroma_mult, bps


def get_video_sequences(folder=None):
    if folder is None:
        default_bench = os.path.join(ROOT_DIR, "VideoSequences", "benchmark_34seq")
        folder = default_bench if os.path.isdir(default_bench) else os.path.join(ROOT_DIR, "VideoSequences")
    elif not os.path.isabs(folder):
        folder = os.path.join(ROOT_DIR, folder)
    sequences = []
    if not os.path.isdir(folder):
        return sequences

    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames.sort(key=str.lower)
        for f in sorted(filenames, key=str.lower):
            ext = os.path.splitext(f)[1].lower()
            if ext not in (".yuv", ".y4m"):
                continue
            path = os.path.join(dirpath, f)
            if os.path.getsize(path) == 0:
                continue
            if ext == ".y4m":
                try:
                    w, h, fps, _, _, _ = parse_y4m_header(path)
                    sequences.append((f, path, w, h, fps))
                except Exception as e:
                    print(f"Skipping invalid Y4M '{path}': {e}", flush=True)
            elif f in KNOWN_MAPPINGS:
                w, h, fps = KNOWN_MAPPINGS[f]
                sequences.append((f, path, w, h, fps))
            else:
                m = re.search(r'_(\d+)x(\d+)_(\d+)(?:_[^.]+)?\.yuv$', f, re.IGNORECASE)
                if m:
                    w, h, fps = int(m.group(1)), int(m.group(2)), int(m.group(3))
                    sequences.append((f, path, w, h, fps))
    sequences.sort(key=lambda item: item[0].lower())
    return sequences


def mode_cli_flags(mode, ai_thresh=None):
    if mode == "sobel":
        return ["--FastSobelIntra=1", "--FastAIQTMT=0"]
    if mode == "ai":
        flags = ["--FastSobelIntra=0", "--FastAIQTMT=1"]
        if ai_thresh is not None:
            flags.append(f"--FastAIQTMTThresh={ai_thresh}")
        return flags
    flags = ["--FastSobelIntra=1", "--FastAIQTMT=1"]
    if ai_thresh is not None:
        flags.append(f"--FastAIQTMTThresh={ai_thresh}")
    return flags


def resolve_yuv_bps(name, bit_depth=None):
    if bit_depth is not None:
        return 2 if bit_depth == 10 else 1
    if re.search(r'(?:10bit|p10)', name, re.IGNORECASE):
        print(f"WARNING: Heuristic detected 10-bit YUV from filename '{name}'; pass --bit-depth 10 explicitly.", flush=True)
        return 2
    return 1


def run_single_encode(exe_path, video_info, qp=32, frames=1, frame_skip=60, tag="anchor", extra_flags=None, bit_depth=None):
    name, path, w, h, fps = video_info
    is_y4m = path.lower().endswith(".y4m")
    if is_y4m:
        yw, yh, _, hdr_len, chroma_mult, bps = parse_y4m_header(path)
        frame_bytes = int(yw * yh * chroma_mult * bps) + 6
        total_frames = max(0, (os.path.getsize(path) - hdr_len) // frame_bytes)
    else:
        bps = resolve_yuv_bps(name, bit_depth=bit_depth)
        frame_bytes = (w * h * 3 // 2) * bps
        total_frames = os.path.getsize(path) // frame_bytes
    fs = frame_skip if (frame_skip + frames <= total_frames) else 0

    temp_bitstream = os.path.join(ROOT_DIR, "data", f"temp_{os.getpid()}_{threading.get_ident()}_{tag}_{name}_q{qp}.vvc")
    cmd = [
        exe_path,
        "-c", CONFIG_CFG,
        "-i", path,
        "-b", temp_bitstream,
        "-o", "",
        "-fs", str(fs),
        "-f", str(frames),
        "-q", str(qp),
    ]
    if not is_y4m:
        cmd.extend(["-wdt", str(w), "-hgt", str(h), "-fr", str(fps)])
        if bps == 2:
            cmd.append("--InputBitDepth=10")
    if extra_flags:
        cmd.extend(extra_flags)

    t0 = time.time()
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
        wall_time = time.time() - t0
        output = proc.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error encoding {name} ({tag}, QP {qp}): {e.stdout[-300:]}", flush=True)
        return None
    finally:
        if os.path.exists(temp_bitstream):
            try:
                os.remove(temp_bitstream)
            except OSError:
                pass

    # Parse [user] CPU time so parallel workers measure per-process compute accurately
    m_user = re.search(r'Total Time:\s+([\d\.]+)\s+sec\.\s+\[user\]', output)
    if m_user:
        elapsed = float(m_user.group(1))
    else:
        m_elap = re.search(r'Total Time:\s+[\d\.]+\s+sec\.\s+\[user\]\s+([\d\.]+)\s+sec\.\s+\[elapsed\]', output)
        elapsed = float(m_elap.group(1)) if m_elap else wall_time

    m_stat = re.search(r'\d+\s+[a-z]\s+([\d\.]+)\s+([\d\.]+)', output)
    bitrate = float(m_stat.group(1)) if m_stat else 0.0
    y_psnr = float(m_stat.group(2)) if m_stat else 0.0

    return {
        'name': name,
        'res': f"{w}x{h}",
        'fps': fps,
        'qp': qp,
        'time': elapsed,
        'bitrate': bitrate,
        'y_psnr': y_psnr,
    }


def benchmark_sequence(video_info, qps=[32], frames=1, frame_skip=60, mode="hybrid", method='pchip',
                       completed_counter=None, counter_lock=None, total_count=30,
                       anchor_exe=None, fast_exe=None, ai_thresh=None, bit_depth=None):
    anchor_flags = ["--FastSobelIntra=0", "--FastAIQTMT=0"] if anchor_exe is None else None
    fast_flags = mode_cli_flags(mode, ai_thresh=ai_thresh) if fast_exe is None else None
    if anchor_exe is None:
        anchor_exe = UNIFIED_EXE
    if fast_exe is None:
        fast_exe = UNIFIED_EXE

    name = video_info[0]
    anchor_runs = {}
    fast_runs = {}

    for qp in qps:
        res_a = run_single_encode(anchor_exe, video_info, qp=qp, frames=frames, frame_skip=frame_skip,
                                  tag="anchor", extra_flags=anchor_flags, bit_depth=bit_depth)
        res_s = run_single_encode(fast_exe, video_info, qp=qp, frames=frames, frame_skip=frame_skip,
                                  tag=f"fast_{mode}", extra_flags=fast_flags, bit_depth=bit_depth)
        if not res_a or not res_s:
            return None
        anchor_runs[qp] = res_a
        fast_runs[qp] = res_s

    total_anchor_time = sum(anchor_runs[qp]['time'] for qp in qps)
    total_fast_time = sum(fast_runs[qp]['time'] for qp in qps)
    avg_anchor_time = total_anchor_time / len(qps)
    avg_fast_time = total_fast_time / len(qps)
    time_saving_pct = ((total_anchor_time - total_fast_time) / total_anchor_time) * 100.0 if total_anchor_time > 0 else 0.0
    speedup_ratio = total_anchor_time / total_fast_time if total_fast_time > 0 else 1.0

    r1 = [anchor_runs[qp]['bitrate'] for qp in qps]
    d1 = [anchor_runs[qp]['y_psnr'] for qp in qps]
    r2 = [fast_runs[qp]['bitrate'] for qp in qps]
    d2 = [fast_runs[qp]['y_psnr'] for qp in qps]

    has_multi_qp = len(qps) >= 2
    if has_multi_qp:
        bd_rate = calc_bd_rate(r1, d1, r2, d2, method=method)
        bd_psnr = calc_bd_psnr(r1, d1, r2, d2, method=method)
    else:
        bd_rate = ((r2[0] - r1[0]) / r1[0] * 100.0) if r1[0] > 0 else 0.0
        bd_psnr = d2[0] - d1[0]

    if completed_counter is not None:
        if counter_lock is not None:
            with counter_lock:
                completed_counter['count'] += 1
                cur_idx = completed_counter['count']
        else:
            completed_counter['count'] += 1
            cur_idx = completed_counter['count']
        count_str = f"[{cur_idx}/{total_count}]"
    else:
        count_str = "[*]"

    metric_label = "BD-Rate" if has_multi_qp else "ΔBR"
    psnr_label = "BD-PSNR" if has_multi_qp else "ΔPSNR"
    print(f"{count_str} {name:<28} | Anchor: {avg_anchor_time:5.2f}s | Fast: {avg_fast_time:5.2f}s | Tiết kiệm: {time_saving_pct:+5.1f}% | {metric_label}: {bd_rate:+5.2f}% | {psnr_label}: {bd_psnr:+5.3f}dB", flush=True)

    result_item = {
        'Sequence': name,
        'Resolution': f"{video_info[2]}x{video_info[3]}",
        'Width': video_info[2],
        'Height': video_info[3],
        'FPS': video_info[4],
        'QPs': " ".join(str(q) for q in qps),
        'Anchor_Time_s': round(avg_anchor_time, 2),
        'Fast_Time_s': round(avg_fast_time, 2),
        'Time_Saving_Pct': round(time_saving_pct, 2),
        'Speedup_Ratio': round(speedup_ratio, 2),
        'BD_Rate_Pct': round(bd_rate, 2),
        'BD_PSNR_dB': round(bd_psnr, 3),
        'Anchor_PSNR_Avg': round(sum(d1) / len(d1), 2),
        'Fast_PSNR_Avg': round(sum(d2) / len(d2), 2),
        'Anchor_BR_Avg': round(sum(r1) / len(r1), 2),
        'Fast_BR_Avg': round(sum(r2) / len(r2), 2),
    }

    for qp in qps:
        result_item[f'Anchor_T_Q{qp}'] = round(anchor_runs[qp]['time'], 2)
        result_item[f'Fast_T_Q{qp}'] = round(fast_runs[qp]['time'], 2)
        result_item[f'Anchor_BR_Q{qp}'] = round(anchor_runs[qp]['bitrate'], 2)
        result_item[f'Fast_BR_Q{qp}'] = round(fast_runs[qp]['bitrate'], 2)
        result_item[f'Anchor_PSNR_Q{qp}'] = round(anchor_runs[qp]['y_psnr'], 2)
        result_item[f'Fast_PSNR_Q{qp}'] = round(fast_runs[qp]['y_psnr'], 2)

    return result_item


def save_reports(results, total_seqs, total_elapsed, args, is_bd_rate_mode, report_path, output_csv=OUTPUT_CSV):
    if not results:
        return
    sorted_results = sorted(results, key=lambda x: x['Sequence'].lower())
    keys = sorted_results[0].keys()
    csv_dir = os.path.dirname(os.path.abspath(output_csv))
    if csv_dir:
        os.makedirs(csv_dir, exist_ok=True)
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(sorted_results)

    n = len(sorted_results)
    avg_anchor_time = sum(r['Anchor_Time_s'] for r in sorted_results) / n
    avg_fast_time = sum(r['Fast_Time_s'] for r in sorted_results) / n
    avg_saving = sum(r['Time_Saving_Pct'] for r in sorted_results) / n
    avg_speedup = avg_anchor_time / avg_fast_time if avg_fast_time > 0 else 1.0
    avg_bd_rate = sum(r['BD_Rate_Pct'] for r in sorted_results) / n
    avg_bd_psnr = sum(r['BD_PSNR_dB'] for r in sorted_results) / n
    best_row = max(sorted_results, key=lambda x: x['Time_Saving_Pct'])

    rep_dir = os.path.dirname(os.path.abspath(report_path))
    if rep_dir:
        os.makedirs(rep_dir, exist_ok=True)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# BÁO CÁO ĐÁNH GIÁ HIỆU NĂNG VTM 23.0 (ANCHOR vs FAST [{args.mode.upper()}])\n\n")
        f.write("## 1. TỔNG QUAN KẾT QUẢ THỰC NGHIỆM\n\n")
        f.write(f"- **Tỷ lệ hoàn thành**: **{n} / {total_seqs} chuỗi video** (**{(n/total_seqs)*100:.1f}%**)\n")
        thresh_note = f", `ai_thresh={args.ai_thresh}`" if getattr(args, "ai_thresh", None) is not None else ""
        f.write(f"- **Cấu hình benchmark**: `qps={args.qps}`, `frames={args.frames}`, `frame_skip={args.frame_skip}`, `workers={args.workers}`, `mode={args.mode}`{thresh_note}, thời gian đo theo `[user]` CPU time\n")
        f.write(f"- **Tổng thời gian benchmark**: **{total_elapsed:.1f} giây**\n")
        f.write(f"- **Mức tiết kiệm thời gian trung bình**: **{avg_saving:.2f}%** (Tăng tốc **{avg_speedup:.2f}x**)\n")
        f.write(f"- **Thời gian mã hóa trung bình**: Anchor **{avg_anchor_time:.2f}s** → Fast **{avg_fast_time:.2f}s** / video\n")
        f.write(f"- **Mức tiết kiệm thời gian cao nhất**: **{best_row['Time_Saving_Pct']:+.2f}%** (`{best_row['Sequence']}`)\n")
        if is_bd_rate_mode:
            f.write(f"- **BD-Rate trung bình ({args.method.upper()})**: **{avg_bd_rate:+.2f}%**\n")
            f.write(f"- **BD-PSNR trung bình**: **{avg_bd_psnr:+.3f} dB**\n\n")
        else:
            f.write(f"- **Δ Bitrate trung bình**: **{avg_bd_rate:+.2f}%**\n")
            f.write(f"- **Δ Y-PSNR trung bình**: **{avg_bd_psnr:+.3f} dB**\n\n")

        # 2. Breakdown by resolution class
        by_res = defaultdict(list)
        for r in sorted_results:
            by_res[r['Resolution']].append(r)
        res_label_map = {
            '3840x2160': 'Class A (UHD 4K)',
            '2560x1600': 'Class A (WQXGA)',
            '1920x1080': 'Class B (1080p)',
            '1280x720': 'Class E (720p)',
            '832x480': 'Class C (WVGA)',
            '854x480': 'SD 480p',
            '704x576': 'Class 4CIF',
            '416x240': 'Class D (WQVGA)',
            '352x288': 'Class CIF',
            '176x144': 'Class QCIF',
        }

        f.write("## 2. PHÂN TÍCH HIỆU NĂNG THEO NHÓM ĐỘ PHÂN GIẢI\n\n")
        f.write("| Nhóm | Độ phân giải | Số video | Tiết kiệm thời gian TB | BD-Rate TB (%) | BD-PSNR TB (dB) |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: | :---: |\n")
        for res_key in sorted(by_res.keys(), key=lambda s: int(s.split('x')[0]) * int(s.split('x')[1]), reverse=True):
            grp = by_res[res_key]
            g_sav = sum(x['Time_Saving_Pct'] for x in grp) / len(grp)
            g_bdr = sum(x['BD_Rate_Pct'] for x in grp) / len(grp)
            g_bdp = sum(x['BD_PSNR_dB'] for x in grp) / len(grp)
            f.write(f"| **{res_label_map.get(res_key, res_key)}** | {res_key} | {len(grp)} | **{g_sav:+.2f}%** | **{g_bdr:+.2f}%** | {g_bdp:+.3f} dB |\n")
        f.write("\n")

        # 3. Breakdown by QP
        f.write("## 3. PHÂN TÍCH HIỆU NĂNG THEO MỨC LƯỢNG TỬ HÓA (QP)\n\n")
        f.write("| Mức QP | Thời gian Anchor TB | Thời gian Fast TB | Tiết kiệm thời gian |\n")
        f.write("| :---: | :---: | :---: | :---: |\n")
        for qp in args.qps:
            a_key, f_key = f'Anchor_T_Q{qp}', f'Fast_T_Q{qp}'
            if a_key in sorted_results[0]:
                qa = sum(x[a_key] for x in sorted_results) / n
                qf = sum(x[f_key] for x in sorted_results) / n
                qsav = ((qa - qf) / qa * 100.0) if qa > 0 else 0.0
                f.write(f"| **QP {qp}** | {qa:.2f}s | **{qf:.2f}s** | **{qsav:+.2f}%** |\n")
        f.write("\n")

        # 4. Full table sorted by sequence name
        f.write(f"## 4. BẢNG KẾT QUẢ CHI TIẾT TỪNG CHUỖI VIDEO ({n}/{total_seqs})\n\n")
        metric_col = "**BD-Rate (%)**" if is_bd_rate_mode else "Δ Bitrate (%)"
        psnr_col = "**BD-PSNR (dB)**" if is_bd_rate_mode else "Δ Y-PSNR (dB)"
        f.write(f"| STT | Tên Video | Độ phân giải | Thời gian Anchor | Thời gian Fast | Tăng tốc (% tiết kiệm) | {metric_col} | {psnr_col} |\n")
        f.write("| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |\n")
        for i, r in enumerate(sorted_results):
            f.write(f"| {i+1} | **{r['Sequence']}** | {r['Resolution']} | {r['Anchor_Time_s']}s | **{r['Fast_Time_s']}s** | **{r['Time_Saving_Pct']:+.2f}%** | **{r['BD_Rate_Pct']:+.2f}%** | {r['BD_PSNR_dB']:+.3f} dB |\n")


def main():
    parser = argparse.ArgumentParser(description="Đánh giá VTM: Anchor vs Fast Encoder (AI QTMT + Sobel)")
    parser.add_argument("--qps", type=int, nargs="+", default=[32], help="Danh sách QP (mặc định: [32]; chuẩn JVET: 22 27 32 37)")
    parser.add_argument("--frames", "-f", type=int, default=1, help="Số khung hình mã hóa mỗi video (mặc định: 1)")
    parser.add_argument("--frame_skip", "-fs", type=int, default=60, help="Số khung hình bỏ qua ở đầu video (mặc định: 60)")
    parser.add_argument("--workers", "-w", type=int, default=1, help="Số luồng chạy song song (mặc định: 1)")
    parser.add_argument("--max_seq", "-m", type=int, default=None, help="Giới hạn số video chạy thử nghiệm")
    parser.add_argument("--seq", type=str, nargs="+", default=None, help="Chạy các sequence khớp tên")
    parser.add_argument("--mode", choices=["hybrid", "sobel", "ai"], default="hybrid", help="Chế độ Fast: hybrid | sobel | ai")
    parser.add_argument("--method", choices=['pchip', 'poly'], default='pchip', help="Phương pháp tính BD-Rate ('pchip' hoặc 'poly')")
    parser.add_argument("--folder", type=str, default=os.path.join("VideoSequences", "benchmark_34seq"), help="Thư mục chứa video YUV/Y4M (mặc định: VideoSequences/benchmark_34seq)")
    parser.add_argument("--fast_exe", type=str, default=None, help="Đường dẫn file EncoderApp tối ưu")
    parser.add_argument("--anchor_exe", type=str, default=None, help="Đường dẫn file EncoderApp Anchor")
    parser.add_argument("--ai_thresh", type=float, default=None, help="Ngưỡng xác suất NO_SPLIT cho FastAIQTMT (ví dụ 0.50, 0.55, 0.60)")
    parser.add_argument("--output_csv", type=str, default=OUTPUT_CSV, help="Đường dẫn file CSV đầu ra")
    parser.add_argument("--report_md", type=str, default=None, help="Đường dẫn file báo cáo Markdown đầu ra")
    parser.add_argument("--bit-depth", type=int, choices=[8, 10], default=None, help="Input YUV bit depth (8 or 10; auto-detected for Y4M, defaults to 8 for YUV)")
    parser.add_argument("--update_report", action="store_true", help="Ghi đè document/BENCHMARK_REPORT.md thay vì BENCHMARK_REPORT_AUTO.md")
    args = parser.parse_args()

    seqs = get_video_sequences(args.folder)
    if args.seq:
        patterns = [p.lower() for p in args.seq]
        seqs = [s for s in seqs if any(p in s[0].lower() for p in patterns)]
    if args.max_seq:
        seqs = seqs[:args.max_seq]

    total_seqs = len(seqs)
    if total_seqs == 0:
        print("Không tìm thấy chuỗi video nào phù hợp!")
        return

    is_bd_rate_mode = len(args.qps) >= 2
    report_path = args.report_md if args.report_md else (REPORT_MD if args.update_report else AUTO_REPORT_MD)

    print("=" * 105, flush=True)
    print(f"ĐÁNH GIÁ HIỆU NĂNG VTM 23.0: ANCHOR vs FAST [{args.mode.upper()}]", flush=True)
    print(f"Tổng số chuỗi video: {total_seqs} | QPs: {args.qps} | Frames: {args.frames} | FrameSkip: {args.frame_skip} | Workers: {args.workers} | AI Thresh: {args.ai_thresh}", flush=True)
    print(f"Chế độ tính toán: {'BD-Rate & BD-PSNR (' + args.method.upper() + ')' if is_bd_rate_mode else 'Đơn điểm QP'}", flush=True)
    print("=" * 105, flush=True)

    start_total = time.time()
    results = []
    completed_counter = {'count': 0}
    counter_lock = threading.Lock()

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_to_seq = {
            executor.submit(
                benchmark_sequence,
                s,
                qps=args.qps,
                frames=args.frames,
                frame_skip=args.frame_skip,
                mode=args.mode,
                method=args.method,
                completed_counter=completed_counter,
                counter_lock=counter_lock,
                total_count=total_seqs,
                anchor_exe=args.anchor_exe,
                fast_exe=args.fast_exe,
                ai_thresh=args.ai_thresh,
                bit_depth=args.bit_depth,
            ): s
            for s in seqs
        }
        for future in concurrent.futures.as_completed(future_to_seq):
            res = future.result()
            if res:
                results.append(res)
                save_reports(results, total_seqs, time.time() - start_total, args, is_bd_rate_mode, report_path, output_csv=args.output_csv)

    total_elapsed = time.time() - start_total
    save_reports(results, total_seqs, total_elapsed, args, is_bd_rate_mode, report_path, output_csv=args.output_csv)

    if not results:
        print("Không có kết quả hợp lệ nào!")
        return

    sorted_results = sorted(results, key=lambda x: x['Sequence'].lower())
    avg_anchor_time = sum(r['Anchor_Time_s'] for r in sorted_results) / len(sorted_results)
    avg_fast_time = sum(r['Fast_Time_s'] for r in sorted_results) / len(sorted_results)
    avg_saving = sum(r['Time_Saving_Pct'] for r in sorted_results) / len(sorted_results)
    avg_speedup = avg_anchor_time / avg_fast_time if avg_fast_time > 0 else 1.0
    avg_bd_rate = sum(r['BD_Rate_Pct'] for r in sorted_results) / len(sorted_results)
    avg_bd_psnr = sum(r['BD_PSNR_dB'] for r in sorted_results) / len(sorted_results)

    print("=" * 105, flush=True)
    print(f"TỔNG KẾT ({len(results)}/{total_seqs} videos hoàn thành trong {total_elapsed:.1f}s):", flush=True)
    print(f" - Tiết kiệm thời gian trung bình : {avg_saving:.2f}% (Tăng tốc {avg_speedup:.2f}x)", flush=True)
    if is_bd_rate_mode:
        print(f" - BD-Rate trung bình ({args.method.upper()}) : {avg_bd_rate:+.2f}%", flush=True)
        print(f" - BD-PSNR trung bình             : {avg_bd_psnr:+.3f} dB", flush=True)
    else:
        print(f" - Δ Bitrate trung bình           : {avg_bd_rate:+.2f}%", flush=True)
        print(f" - Δ Y-PSNR trung bình            : {avg_bd_psnr:+.3f} dB", flush=True)
    print(f"Báo cáo chi tiết đã cập nhật tại: {report_path}", flush=True)
    print(f"Dữ liệu CSV đã lưu tại: {args.output_csv}", flush=True)
    print("=" * 105, flush=True)


if __name__ == "__main__":
    main()
