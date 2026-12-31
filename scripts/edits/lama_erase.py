"""Erase burned-in text/stickers with LaMa (big-lama, CPU) instead of cv2 TELEA.

Usage:
  python3 lama_erase.py VIDEO T0 T1 MASK OUT [--pad 96] [--band Y0,Y1] [--per-frame] [--method lama|telea]
                        [--full] [--save-mask m.png]

  MASK  = a PNG (white = erase, any size; resized to the video) or "auto" (auto text mask, see below).
  OUT   = a folder (writes c0000.png ... per frame of [T0,T1]) or a .mp4 (the window only, or with --full the
          whole video with the window replaced; original audio copied).
  auto  = white text with a dark outline/shadow (Coach's and most TikTok captions): white (V>215, S<50) next to
          dark (V<70), kept only where it is there in >= 60% of the window's frames (static text, the players
          moving underneath are not), grown into the touching static dark outline/shadow, dilated + filled. --per-frame: no static test, mask per frame
          (for moving labels). --band Y0,Y1 limits it to a horizontal band (e.g. the title area).
  Only a crop around the mask (+ --pad px of context) goes through LaMa -> fast and better context.

Setup (cloud container, CPU only):
  pip install --break-system-packages torch torchvision --index-url https://download.pytorch.org/whl/cpu
  pip install --break-system-packages --no-deps simple-lama-inpainting==0.1.2 fire  # --no-deps: it pins numpy<2, pillow<10
  curl -L -o big-lama.pt https://github.com/enesmsahin/simple-lama-inpainting/releases/download/v0.1.0/big-lama.pt
  (or set LAMA_MODEL=/path/to/big-lama.pt). Run with `nice -n 15`.
"""
import argparse, json, os, subprocess, sys, time
import cv2, numpy as np

DEFAULT_MODEL = os.environ.get(
    "LAMA_MODEL", "/path/to/work/toolkit/dl_lama_model/big-lama.pt")


def read_frames(video, t0, t1):
    cap = cv2.VideoCapture(video); fps = cap.get(cv2.CAP_PROP_FPS)
    f0, f1 = int(round(t0 * fps)), int(round(t1 * fps))
    cap.set(cv2.CAP_PROP_POS_FRAMES, f0); out = []
    for _ in range(f0, f1):
        ok, fr = cap.read()
        if not ok: break
        out.append(fr)
    return out, fps, f0


def textness(bgr, r):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV); s, v = hsv[..., 1], hsv[..., 2]
    wh = ((v > 215) & (s < 50)).astype(np.uint8); dk = (v < 70).astype(np.uint8)
    k = np.ones((2 * r + 1, 2 * r + 1), np.uint8)
    return (wh & cv2.dilate(dk, k)) | (dk & cv2.dilate(wh, k))


def dark_of(bgr):
    return (cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[..., 2] < 90).astype(np.uint8)


def finish_mask(m, r, dark=None, min_area=40):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3 * r, 3 * r), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.isin(lab, [k for k in range(1, n) if st[k, 4] >= min_area]).astype(np.uint8)
    if dark is not None:  # grow into the thick dark outline / drop shadow touching the letters (else it bleeds in)
        for _ in range(4 * r):
            keep = cv2.dilate(keep, np.ones((3, 3), np.uint8)) & (keep | dark)
    keep = cv2.dilate(keep, np.ones((4 * r + 1, 4 * r + 1), np.uint8))
    cnts, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(keep, cnts, -1, 1, -1)
    return keep


def auto_masks(frames, per_frame=False, band=None, thresh=0.6):
    H, W = frames[0].shape[:2]; r = max(2, W // 180)
    bandm = np.ones((H, W), np.uint8)
    if band: bandm[:] = 0; bandm[band[0]:band[1]] = 1
    if per_frame:
        return [finish_mask(textness(f, r) & bandm, r, dark_of(f)) for f in frames]
    acc = np.mean([textness(f, r) for f in frames], axis=0)
    dark = (np.mean([dark_of(f) for f in frames], axis=0) >= thresh).astype(np.uint8)
    m = finish_mask((acc >= thresh) & (bandm > 0), r, dark)
    return [m] * len(frames)


class Lama:
    def __init__(self, model_path=DEFAULT_MODEL, threads=4):
        import torch
        torch.set_num_threads(threads)
        if os.path.exists(model_path): os.environ["LAMA_MODEL"] = model_path
        from simple_lama_inpainting import SimpleLama
        self.m = SimpleLama(device=torch.device("cpu"))

    def __call__(self, bgr, mask, pad=96):
        """bgr uint8 HxWx3, mask uint8 HxW (nonzero = erase). Inpaints a crop around the mask only."""
        ys, xs = np.nonzero(mask)
        if len(xs) == 0: return bgr.copy()
        H, W = mask.shape
        x0, y0 = max(0, xs.min() - pad), max(0, ys.min() - pad)
        x1, y1 = min(W, xs.max() + pad + 1), min(H, ys.max() + pad + 1)
        crop = cv2.cvtColor(bgr[y0:y1, x0:x1], cv2.COLOR_BGR2RGB)
        mc = (mask[y0:y1, x0:x1] > 0).astype(np.uint8) * 255
        res = np.array(self.m(crop, mc))[: y1 - y0, : x1 - x0]   # SimpleLama returns the mod-8 padded size
        out = bgr.copy()
        out[y0:y1, x0:x1] = np.where(mc[..., None] > 0, cv2.cvtColor(res, cv2.COLOR_RGB2BGR), bgr[y0:y1, x0:x1])
        return out


def telea(bgr, mask):
    return cv2.inpaint(bgr, (mask > 0).astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("t0", type=float); ap.add_argument("t1", type=float)
    ap.add_argument("mask"); ap.add_argument("out")
    ap.add_argument("--pad", type=int, default=96)
    ap.add_argument("--band", default=None)
    ap.add_argument("--per-frame", action="store_true")
    ap.add_argument("--method", default="lama", choices=["lama", "telea"])
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--save-mask", default=None)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    a = ap.parse_args()

    frames, fps, f0 = read_frames(a.video, a.t0, a.t1)
    H, W = frames[0].shape[:2]
    if a.mask == "auto":
        band = [int(v) for v in a.band.split(",")] if a.band else None
        masks = auto_masks(frames, a.per_frame, band)
    else:
        m = cv2.imread(a.mask, cv2.IMREAD_GRAYSCALE)
        m = (cv2.resize(m, (W, H), interpolation=cv2.INTER_NEAREST) > 127).astype(np.uint8)
        masks = [m] * len(frames)
    if a.save_mask: cv2.imwrite(a.save_mask, masks[0] * 255)
    print(f"{len(frames)} frames from F{f0}, mask {masks[0].mean() * 100:.1f}% of frame")

    eng = Lama(a.model) if a.method == "lama" else None
    T = time.time(); outs = []
    for i, (fr, m) in enumerate(zip(frames, masks)):
        outs.append(eng(fr, m, a.pad) if eng else telea(fr, m))
        print(f"  {i + 1}/{len(frames)}  {time.time() - T:.1f}s", end="\r", flush=True)
    spf = (time.time() - T) / len(frames)
    print(f"\n{a.method}: {spf:.2f} s/frame")

    if a.out.endswith(".mp4"):
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
               "-r", f"{fps}", "-i", "-"]
        if a.full: cmd += ["-i", a.video, "-map", "0:v", "-map", "1:a?", "-c:a", "copy"]
        cmd += ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", a.out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        if a.full:
            cap = cv2.VideoCapture(a.video); k = 0
            while True:
                ok, fr = cap.read()
                if not ok: break
                p.stdin.write((outs[k - f0] if f0 <= k < f0 + len(outs) else fr).tobytes()); k += 1
        else:
            for o in outs: p.stdin.write(o.tobytes())
        p.stdin.close(); p.wait()
    else:
        os.makedirs(a.out, exist_ok=True)
        for i, o in enumerate(outs): cv2.imwrite(os.path.join(a.out, f"c{f0 + i:04d}.png"), o)
    print("->", a.out)


if __name__ == "__main__":
    main()
