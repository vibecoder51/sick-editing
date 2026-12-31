"""SAM 2 player tracker: click a player on the first frame -> per-frame masks for the whole clip (CPU OK).

Usage:
  python3 sam_track.py VIDEO T0 T1 X,Y[,LABEL] [X,Y[,LABEL] ...] OUT_DIR [--width 540] [--fps 30]
                       [--box X0,Y0,X1,Y1] [--spotlight demo.mp4] [--ckpt sam2.1_hiera_tiny.pt]

  X,Y are SOURCE-resolution pixel coords on the first frame (t = T0). LABEL 1 = this player (default),
  0 = NOT this (put 0-clicks on overlapping team-mates to keep the mask off them).
  Tracking runs on a downscaled copy (--width, default 540 px) at --fps (default 30; 0 = native fps);
  masks are upscaled back to source resolution.

Output (OUT_DIR):
  mask_00000.png ...  soft alpha 0-255 (>=128 = player), SOURCE resolution, one per sampled frame
  track.json          {video, t0, t1, fps, src_w, src_h, times[], area[], bbox[], sec_per_frame}
  frames/             the downscaled JPEG frames SAM 2 read (delete if not needed)
  --spotlight X.mp4   optional quick demo at work resolution: background desaturated + dimmed + blurred,
                      player full colour with a soft glow edge.

Setup (cloud container, CPU only):
  pip install --break-system-packages torch torchvision --index-url https://download.pytorch.org/whl/cpu
  SAM2_BUILD_CUDA=0 pip install --break-system-packages sam2==1.1.0
  curl -L -o sam2.1_hiera_tiny.pt https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_tiny.pt
  (or set SAM2_CKPT=/path/to/sam2.1_hiera_tiny.pt). Run heavy jobs with `nice -n 15`.
"""
import argparse, json, os, subprocess, sys, time
import cv2, numpy as np

os.environ.setdefault("OMP_WAIT_POLICY", "PASSIVE")  # shared CPU: do not spin-wait
DEFAULT_CKPT = os.environ.get(
    "SAM2_CKPT", "/path/to/work/toolkit/dl_sam2_ckpt/sam2.1_hiera_tiny.pt")
CFG = "configs/sam2.1/sam2.1_hiera_t.yaml"


def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate", "-of", "json", video],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(num) / float(den)


def extract(video, t0, t1, width, fps, frames_dir):
    os.makedirs(frames_dir, exist_ok=True)
    for f in os.listdir(frames_dir):
        if f.endswith(".jpg"): os.remove(os.path.join(frames_dir, f))
    vf = (f"fps={fps}," if fps else "") + f"scale={width}:-2"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", video,
                    "-vf", vf, "-q:v", "2", "-start_number", "0", f"{frames_dir}/%05d.jpg"], check=True)
    return sorted(f for f in os.listdir(frames_dir) if f.endswith(".jpg"))


def spotlight(bgr, alpha, glow_bgr=(60, 200, 255), dim=0.42, desat=0.85, blur=2.2):
    """alpha float 0..1 (same HxW). Returns the spotlight frame."""
    a = alpha[..., None]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32)
    bg = bgr.astype(np.float32) * (1 - desat) + gray * desat
    bg = cv2.GaussianBlur(bg, (0, 0), blur) * dim
    m8 = (alpha > 0.5).astype(np.uint8)
    k = max(3, int(round(bgr.shape[1] / 90)))
    ring = cv2.dilate(m8, np.ones((k, k), np.uint8)).astype(np.float32)
    ring = cv2.GaussianBlur(ring, (0, 0), k * 0.9)[..., None]
    glow = np.clip(ring * 1.6, 0, 1) * (1 - a)
    out = bg * (1 - glow * 0.85) + np.array(glow_bgr, np.float32) * glow * 0.85
    out = out * (1 - a) + bgr.astype(np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("t0", type=float); ap.add_argument("t1", type=float)
    ap.add_argument("rest", nargs="+", help="X,Y[,LABEL] clicks ... then OUT_DIR")
    ap.add_argument("--width", type=int, default=540)
    ap.add_argument("--fps", type=float, default=30, help="0 = native")
    ap.add_argument("--box", default=None, help="X0,Y0,X1,Y1 source px (optional, with or without clicks)")
    ap.add_argument("--ckpt", default=DEFAULT_CKPT)
    ap.add_argument("--threads", type=int, default=2, help="1-2 on a busy shared box, 4 when idle")
    ap.add_argument("--spotlight", default=None, help="write a quick spotlight demo mp4 (work resolution)")
    a = ap.parse_args()
    *clicks, out_dir = a.rest
    if not clicks and not a.box: sys.exit("need at least one X,Y click or --box")
    if not os.path.exists(a.ckpt): sys.exit(f"checkpoint missing: {a.ckpt} (see setup in --help)")

    import torch
    from sam2.build_sam import build_sam2_video_predictor
    torch.set_num_threads(a.threads)

    sw, sh, sfps = probe(a.video)
    fps = a.fps or sfps
    os.makedirs(out_dir, exist_ok=True)
    frames_dir = os.path.join(out_dir, "frames")
    names = extract(a.video, a.t0, a.t1, a.width, a.fps, frames_dir)
    wh, ww = cv2.imread(os.path.join(frames_dir, names[0])).shape[:2]
    sx, sy = ww / sw, wh / sh

    pts, labs = [], []
    for c in clicks:
        v = [float(t) for t in c.split(",")]
        pts.append([v[0] * sx, v[1] * sy]); labs.append(int(v[2]) if len(v) > 2 else 1)
    box = None
    if a.box:
        b = [float(t) for t in a.box.split(",")]
        box = np.array([b[0] * sx, b[1] * sy, b[2] * sx, b[3] * sy], np.float32)

    T = time.time()
    pred = build_sam2_video_predictor(CFG, a.ckpt, device="cpu")
    t_load = time.time() - T
    with torch.inference_mode():
        T = time.time()
        st = pred.init_state(video_path=frames_dir, offload_video_to_cpu=True, offload_state_to_cpu=True)
        t_init = time.time() - T
        pred.add_new_points_or_box(st, frame_idx=0, obj_id=1,
                                   points=np.array(pts, np.float32) if pts else None,
                                   labels=np.array(labs, np.int32) if pts else None, box=box)
        T = time.time(); logits = {}
        for fi, obj_ids, mlog in pred.propagate_in_video(st):
            logits[fi] = mlog[0, 0].float().numpy()
            print(f"  frame {fi + 1}/{len(names)}  {time.time() - T:.1f}s", end="\r", flush=True)
        t_prop = time.time() - T
    print()

    n = len(names); times, area, bbox = [], [], []
    vw = None
    if a.spotlight:
        vw = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                               "-s", f"{ww}x{wh}", "-r", f"{fps}", "-i", "-", "-c:v", "libx264", "-crf", "17",
                               "-pix_fmt", "yuv420p", a.spotlight], stdin=subprocess.PIPE)
    for i in range(n):
        lg = logits[i]
        big = cv2.resize(lg, (sw, sh), interpolation=cv2.INTER_LINEAR)
        alpha = 1.0 / (1.0 + np.exp(-np.clip(big, -30, 30)))
        cv2.imwrite(os.path.join(out_dir, f"mask_{i:05d}.png"), (alpha * 255).astype(np.uint8))
        m = alpha > 0.5; ys, xs = np.nonzero(m)
        times.append(round(a.t0 + i / fps, 4)); area.append(int(m.sum()))
        bbox.append([int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None)
        if vw:
            fr = cv2.imread(os.path.join(frames_dir, names[i]))
            al = 1.0 / (1.0 + np.exp(-np.clip(lg, -30, 30)))
            vw.stdin.write(spotlight(fr, al.astype(np.float32)).tobytes())
    if vw: vw.stdin.close(); vw.wait()
    info = dict(video=a.video, t0=a.t0, t1=a.t1, fps=fps, n=n, src_w=sw, src_h=sh, work_w=ww, work_h=wh,
                clicks=clicks, box=a.box, times=times, area=area, bbox=bbox,
                load_s=round(t_load, 1), init_s=round(t_init, 1), propagate_s=round(t_prop, 1),
                sec_per_frame=round(t_prop / n, 3))
    json.dump(info, open(os.path.join(out_dir, "track.json"), "w"))
    print(f"{n} masks -> {out_dir}  (load {t_load:.1f}s, init {t_init:.1f}s, propagate {t_prop:.1f}s = "
          f"{t_prop / n:.2f} s/frame); empty frames: {sum(1 for b in bbox if b is None)}")


if __name__ == "__main__":
    main()
