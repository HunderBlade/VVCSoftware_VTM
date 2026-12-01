#!/usr/bin/env python3
"""B1 worker: repeated, multi-frame, core-pinned, interleaved Anchor/Fast timing.

Work queue: one task = (sequence, QP, repetition). Several Slurm jobs may run this
script at the same time; tasks are claimed atomically via mkdir on a shared
directory. Each task encodes the sequence with the Anchor and the Fast encoder
back-to-back on the same pinned core (order alternates with repetition parity),
and stores one JSON file with user-CPU time, bitrate and Y-PSNR.
"""
import argparse, json, os, re, socket, subprocess, sys, time

QPS = (22, 27, 32, 37)
QP_COST = {22: 1.6, 27: 1.1, 32: 0.9, 37: 0.7}
# name -> (file, width, height, fps)
SEQS = {
    "Traffic": ("Traffic_2560x1600_30_crop.yuv", 2560, 1600, 30),
    "Cactus": ("Cactus_1920x1080_50.yuv", 1920, 1080, 50),
    "FourPeople": ("FourPeople_1280x720_60.yuv", 1280, 720, 60),
    "BQMall": ("BQMall_832x480_60.yuv", 832, 480, 60),
    "BasketballDrill": ("BasketballDrill_832x480_50.yuv", 832, 480, 50),
    "BQSquare": ("BQSquare_416x240_60.yuv", 416, 240, 60),
    "Vidyo1_QCIF": ("Vidyo1_176x144_60.yuv", 176, 144, 60),
    "Mobcal_QCIF": ("Mobcal_176x144_25.yuv", 176, 144, 25),
}


def parse(output, expect_frames):
    mu = re.search(r"Total Time:\s+([\d.]+)\s+sec\.\s+\[user\]\s+([\d.]+)\s+sec\.\s+\[elapsed\]", output)
    ms = re.search(r"^\s*(\d+)\s+a\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", output, re.M)
    if not mu or not ms:
        raise RuntimeError("cannot parse encoder output:\n" + output[-600:])
    nframes = int(ms.group(1))
    if nframes != expect_frames:
        raise RuntimeError(f"encoded {nframes} frames, expected {expect_frames}")
    res = {"user": float(mu.group(1)), "elapsed": float(mu.group(2)), "frames": nframes,
           "kbps": float(ms.group(2)), "y_psnr": float(ms.group(3))}
    mp = re.search(r"PROF ai_ns=(\d+) ai_calls=(\d+) sobel_ns=(\d+) sobel_calls=(\d+) sobel_frame_ns=(\d+)", output)
    if mp:
        res["prof"] = dict(zip(("ai_ns", "ai_calls", "sobel_ns", "sobel_calls", "sobel_frame_ns"), map(int, mp.groups())))
    return res


def run_one(exe, extra, args, name, qp, tag, core, tmpdir):
    fname, w, h, fps = SEQS[name]
    bs = os.path.join(tmpdir, f"b1_{os.getpid()}_{tag}_{name}_{qp}.vvc")
    cmd = ["taskset", "-c", str(core), exe, "-c", args.cfg, "-i", os.path.join(args.video_dir, fname),
           "-wdt", str(w), "-hgt", str(h), "-fr", str(fps), "-fs", str(args.skip), "-f", str(args.span),
           "--TemporalSubsampleRatio=%d" % args.ratio, "--TemporalFilter=0",
           "-q", str(qp), "-b", bs, "-o", ""] + extra
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
    finally:
        if os.path.exists(bs):
            os.remove(bs)
    return parse(p.stdout, args.frames)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anchor", required=True)
    ap.add_argument("--fast", required=True)
    ap.add_argument("--fast-flags", default="", help="extra flags for the fast encoder, space separated")
    ap.add_argument("--anchor-flags", default="")
    ap.add_argument("--cfg", required=True)
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--queue-dir", required=True)
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--span", type=int, default=121, help="-f value (source frames)")
    ap.add_argument("--ratio", type=int, default=8)
    ap.add_argument("--skip", type=int, default=0, help="-fs value")
    ap.add_argument("--frames", type=int, default=16, help="expected number of encoded frames")
    ap.add_argument("--seqs", nargs="*", default=list(SEQS))
    ap.add_argument("--tmpdir", default=os.environ.get("TMPDIR", "/tmp"))
    ap.add_argument("--max-tasks", type=int, default=10 ** 9)
    args = ap.parse_args()

    os.makedirs(os.path.join(args.queue_dir, "locks"), exist_ok=True)
    os.makedirs(os.path.join(args.queue_dir, "results"), exist_ok=True)
    core = sorted(os.sched_getaffinity(0))[0]
    host = socket.gethostname()
    jobid = os.environ.get("SLURM_JOB_ID", "local")

    tasks = []
    for n in args.seqs:
        _, w, h, _ = SEQS[n]
        for qp in QPS:
            for rep in range(1, args.reps + 1):
                tasks.append((w * h * QP_COST[qp], rep, n, qp))
    tasks.sort(key=lambda t: (-t[0], t[1]))

    done = 0
    for _, rep, n, qp in tasks:
        if done >= args.max_tasks:
            break
        tid = f"{n}_q{qp}_r{rep}"
        res = os.path.join(args.queue_dir, "results", tid + ".json")
        if os.path.exists(res):
            continue
        try:
            os.mkdir(os.path.join(args.queue_dir, "locks", tid))
        except FileExistsError:
            continue
        with open(os.path.join(args.queue_dir, "locks", tid, "owner"), "w") as f:
            f.write(f"{jobid} {host} {time.ctime()}\n")
        order = ["anchor", "fast"] if rep % 2 == 1 else ["fast", "anchor"]
        out = {"seq": n, "qp": qp, "rep": rep, "order": order, "host": host, "job": jobid, "core": core,
               "span": args.span, "ratio": args.ratio}
        t0 = time.time()
        for tag in order:
            exe = args.anchor if tag == "anchor" else args.fast
            flags = (args.anchor_flags if tag == "anchor" else args.fast_flags).split()
            out[tag] = run_one(exe, flags, args, n, qp, tag, core, args.tmpdir)
        out["wall"] = time.time() - t0
        tmp = res + ".tmp"
        with open(tmp, "w") as f:
            json.dump(out, f)
        os.replace(tmp, res)
        dt = 100.0 * (out["anchor"]["user"] - out["fast"]["user"]) / out["anchor"]["user"]
        print(f"[{jobid}] {tid}: anchor {out['anchor']['user']:.1f}s fast {out['fast']['user']:.1f}s dT={dt:.2f}% "
              f"({out['wall'] / 60:.1f} min)", flush=True)
        done += 1
    print(f"[{jobid}] no more tasks (ran {done})", flush=True)


if __name__ == "__main__":
    main()
