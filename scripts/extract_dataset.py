import os
import re
import subprocess
import argparse
import time

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_ENCODER_EXE = os.path.join(ROOT_DIR, "bin", "vs18", "msvc-19.51", "x86_64", "release", "EncoderApp.exe")
ANCHOR_ENCODER_EXE = os.path.join(ROOT_DIR, "bin", "vs18", "msvc-19.51", "x86_64", "release", "EncoderApp_Anchor.exe")
CONFIG_CFG = os.path.join(ROOT_DIR, "cfg", "encoder_intra_vtm.cfg")
OUTPUT_CSV = os.path.join(ROOT_DIR, "data", "vvc_cu_dataset.csv")


def find_encoder_executable(custom_path=None):
    if custom_path and os.path.exists(custom_path):
        return os.path.abspath(custom_path)
    candidates = [
        DEFAULT_ENCODER_EXE,
        ANCHOR_ENCODER_EXE,
        os.path.join(ROOT_DIR, "bin", "Release", "EncoderApp.exe"),
        os.path.join(ROOT_DIR, "bin", "EncoderApp.exe"),
        os.path.join(ROOT_DIR, "bin", "EncoderAppStatic.exe"),
        os.path.join(ROOT_DIR, "bin", "EncoderAppStatic"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    bin_dir = os.path.join(ROOT_DIR, "bin")
    if os.path.exists(bin_dir):
        for root, _, files in os.walk(bin_dir):
            for f in files:
                if f.lower() in ["encoderapp.exe", "encoderappstatic.exe"]:
                    return os.path.abspath(os.path.join(root, f))
    return DEFAULT_ENCODER_EXE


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
        print(f"Error: Folder '{folder}' does not exist.")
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
                    print(f"Skipping invalid Y4M '{path}': {e}")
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


def resolve_yuv_bps(name, bit_depth=None):
    if bit_depth is not None:
        return 2 if bit_depth == 10 else 1
    if re.search(r'(?:10bit|p10)', name, re.IGNORECASE):
        print(f"WARNING: Heuristic detected 10-bit YUV from filename '{name}'; pass --bit-depth 10 explicitly.")
        return 2
    return 1


def run_extraction(sequences, frames=1, frame_skip=60, qps=[32], max_seq=None, encoder_path=None, bit_depth=None, output_csv=OUTPUT_CSV, overwrite=False):
    encoder_exe = find_encoder_executable(encoder_path)
    if not os.path.exists(encoder_exe):
        print(f"Error: Encoder executable not found at: {encoder_exe}")
        print("Please build the project first using 'build.bat'.")
        return

    if max_seq:
        sequences = sequences[:max_seq]

    os.makedirs(os.path.dirname(os.path.abspath(output_csv)), exist_ok=True)
    if overwrite and os.path.exists(output_csv):
        os.remove(output_csv)
    env = os.environ.copy()
    env["VTM_DUMP_DATASET"] = "1"
    env["VTM_DATASET_PATH"] = output_csv

    total_tasks = len(sequences) * len(qps)
    task_idx = 0
    start_time = time.time()

    print("=" * 70)
    print(f"VVC CTC Data Extraction: {len(sequences)} sequences, {frames} frame(s), fs={frame_skip}, QPs={qps}")
    print(f"Encoder: {encoder_exe} (FastSobelIntra=0, FastAIQTMT=0)")
    print(f"Output CSV: {output_csv}")
    print("=" * 70)

    for name, path, w, h, fps in sequences:
        env["VTM_SEQ_NAME"] = name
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

        for qp in qps:
            task_idx += 1
            temp_bitstream = os.path.join(ROOT_DIR, "data", f"temp_extract_{name}_q{qp}.vvc")
            print(f"[{task_idx}/{total_tasks}] Encoding: {name} (res: {w}x{h}, fps: {fps}, qp: {qp}, fs: {fs}, frames: {frames})...")

            cmd = [
                encoder_exe,
                "-c", CONFIG_CFG,
                "-i", path,
                "-b", temp_bitstream,
                "-o", "",
                "-fs", str(fs),
                "-f", str(frames),
                "-q", str(qp),
                "--FastSobelIntra=0",
                "--FastAIQTMT=0",
            ]
            if not is_y4m:
                cmd.extend(["-wdt", str(w), "-hgt", str(h), "-fr", str(fps)])
                if bps == 2:
                    cmd.append("--InputBitDepth=10")

            t0 = time.time()
            try:
                subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True, env=env)
                elapsed = time.time() - t0
                print(f"    Finished in {elapsed:.1f}s")
            except subprocess.CalledProcessError as e:
                print(f"    Error encoding {name}: {e.stdout[-500:]}")
            finally:
                if os.path.exists(temp_bitstream):
                    try:
                        os.remove(temp_bitstream)
                    except OSError:
                        pass

    total_elapsed = time.time() - start_time
    print("=" * 70)
    print(f"All done in {total_elapsed:.1f}s!")
    if os.path.exists(output_csv):
        with open(output_csv, "r") as f:
            lines = sum(1 for _ in f)
        size_mb = os.path.getsize(output_csv) / (1024 * 1024)
        print(f"Dataset total samples: {lines} rows ({size_mb:.2f} MB)")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract VVC Anchor CU Dataset from VideoSequences")
    parser.add_argument("--frames", "-f", type=int, default=1, help="Number of frames to encode per video (default: 1)")
    parser.add_argument("--frame_skip", "-fs", type=int, default=60, help="Frames to skip at start (default: 60)")
    parser.add_argument("--qp", "-q", type=int, nargs="+", default=[32], help="QP values to encode (default: 32)")
    parser.add_argument("--max_seq", "-m", type=int, default=None, help="Limit number of sequences to process")
    parser.add_argument("--folder", type=str, default=os.path.join("VideoSequences", "benchmark_34seq"), help="Folder containing .yuv/.y4m sequences")
    parser.add_argument("--encoder", "-e", type=str, default=None, help="Path to EncoderApp.exe executable")
    parser.add_argument("--bit-depth", type=int, choices=[8, 10], default=None, help="Input YUV bit depth (8 or 10; auto-detected for Y4M, defaults to 8 for YUV)")
    parser.add_argument("--output", type=str, default=OUTPUT_CSV, help="Output CSV path")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output CSV before extraction")

    args = parser.parse_args()
    seqs = get_video_sequences(args.folder)
    print(f"Found {len(seqs)} valid sequences in '{args.folder}'")
    run_extraction(seqs, frames=args.frames, frame_skip=args.frame_skip, qps=args.qp, max_seq=args.max_seq, encoder_path=args.encoder, bit_depth=args.bit_depth, output_csv=args.output, overwrite=args.overwrite)
