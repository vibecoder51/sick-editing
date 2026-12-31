"""composite.py: lay captured VFX frames (capture.js / lettering.py PNG sequences) over our footage.

Effects credited: aura-clash-ui and sakuga-vfx by Justin Finkelman (MIT), captured with capture.js.

Python (inside a numpy render loop; frames are float32 RGB 0..255, H x W x 3):
    from composite import Layer, overlay, impact_bw, punch
    boom = Layer("cap/aura-impact")                  # dir of f0000.png...; or Layer(list_of_PIL_RGBA_images)
    fr = overlay(fr, boom.get(i), x=540, y=900, scale=1.6, mode="screen")   # centre of the layer at (x, y)
    fr = impact_bw(fr, phase=0)                       # full-frame 2-frame manga impact (phase 0 = inverted, 1 = stark)
Modes: "over" (straight-alpha over, for inked art), "screen" and "add" (alpha-weighted, for glow / fire / lightning
captured on transparent or black), "glow" (over + screen of the same layer: keeps ink lines AND lifts the glow).

CLI (keeps the base clip's real audio, no sounds added):
    python3 composite.py base.mp4 out.mp4 [--ss 0 --to 3] --layer DIR@T:X,Y:SCALE:MODE[:OPACITY] ... [--bw T,T]
      DIR   PNG sequence (f####.png), played at its meta.json fps (default 30) starting at output time T (s)
      X,Y   output px where the layer's CENTRE goes; SCALE resize factor; MODE over|screen|add|glow
      --bw  output times (s) of the two B/W impact frames, e.g. --bw 1.50,1.533
"""
import glob, json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image


class Layer:
    """A PNG sequence (dir) or list of PIL RGBA images. get(i) -> float32 RGBA (0..1) or None past the end."""
    def __init__(self, src, cache=64):
        if isinstance(src, (list, tuple)):
            self.items = list(src); self.fps = 30
        else:
            self.items = sorted(glob.glob(os.path.join(src, "f*.png")))
            meta = os.path.join(src, "meta.json")
            self.fps = json.load(open(meta)).get("fps", 30) if os.path.exists(meta) else 30
        self._c = {}; self._n = cache

    def __len__(self): return len(self.items)

    def get(self, i):
        i = int(i)
        if i < 0 or i >= len(self.items): return None
        if i not in self._c:
            if len(self._c) > self._n: self._c.clear()
            it = self.items[i]
            im = it if isinstance(it, Image.Image) else Image.open(it)
            self._c[i] = np.asarray(im.convert("RGBA"), np.float32) / 255.0
        return self._c[i]


def _bbox(rgba, thr=0.004):
    a = rgba[..., 3] > thr
    if not a.any(): return None
    ys = np.nonzero(a.any(1))[0]; xs = np.nonzero(a.any(0))[0]
    return ys[0], ys[-1] + 1, xs[0], xs[-1] + 1


def overlay(frame, rgba, x, y, scale=1.0, mode="over", opacity=1.0, rotate=0.0, anchor=None):
    """Blend RGBA (float 0..1, straight alpha) onto frame (float RGB 0..255). The layer point `anchor` (layer px,
    default its centre) goes to output (x, y)."""
    if rgba is None or opacity <= 0: return frame
    H, W = frame.shape[:2]; h, w = rgba.shape[:2]
    bb = _bbox(rgba)
    if bb is None: return frame
    y0, y1, x0, x1 = bb
    piece = rgba[y0:y1, x0:x1]
    # where this crop's top-left lands relative to the centre
    ax, ay = anchor if anchor else (w / 2, h / 2)
    ox, oy = (x0 - ax) * scale, (y0 - ay) * scale
    if scale != 1.0:
        nw, nh = max(1, int(round(piece.shape[1] * scale))), max(1, int(round(piece.shape[0] * scale)))
        # premultiply before resampling so edges don't pick up the transparent pixels' colour
        pm = piece.copy(); pm[..., :3] *= pm[..., 3:4]
        pm = cv2.resize(pm, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
        pm = np.clip(pm, 0, 1); a = pm[..., 3:4]
        piece = np.dstack([np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0), a[..., 0]])
    if rotate:
        ph, pw = piece.shape[:2]; M = cv2.getRotationMatrix2D((pw / 2, ph / 2), rotate, 1.0)
        piece = cv2.warpAffine(piece, M, (pw, ph), flags=cv2.INTER_LINEAR)
    px, py = int(round(x + ox)), int(round(y + oy))
    ph, pw = piece.shape[:2]
    fx0, fy0, fx1, fy1 = max(0, px), max(0, py), min(W, px + pw), min(H, py + ph)
    if fx0 >= fx1 or fy0 >= fy1: return frame
    src = piece[fy0 - py:fy1 - py, fx0 - px:fx1 - px]
    a = np.clip(src[..., 3:4] * opacity, 0, 1); c = src[..., :3] * 255.0
    dst = frame[fy0:fy1, fx0:fx1]
    if mode == "over":
        out = c * a + dst * (1 - a)
    elif mode == "screen":
        out = dst + (255.0 - dst) * (c / 255.0) * a
    elif mode == "add":
        out = np.minimum(255.0, dst + c * a)
    elif mode == "glow":
        o = c * a + dst * (1 - a)
        out = o + (255.0 - o) * (c / 255.0) * a * 0.5
    else:
        raise ValueError(mode)
    frame[fy0:fy1, fx0:fx1] = out
    return frame


def impact_bw(frame, phase=0, center=None, lines=True, seed=3):
    """Full-frame 2-frame manga impact (after aura-clash's impactFrame, done on the footage itself):
    phase 0 = inverted (white ground, black figures), phase 1 = stark B/W. Optional radial speed lines from `center`."""
    g = cv2.cvtColor(np.clip(frame, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    lo, hi = np.percentile(g, 8), np.percentile(g, 92)
    g = np.clip((g - lo) / max(1.0, hi - lo), 0, 1)
    g = 1 / (1 + np.exp(-(g - 0.5) * 9))                       # hard contrast S-curve, still keeps a little tone
    if phase == 0: g = 1 - g
    out = np.repeat((g * 255)[..., None], 3, axis=2)
    if lines:
        H, W = g.shape; cx, cy = center if center else (W / 2, H / 2)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ang = np.arctan2(yy - cy, xx - cx); r = np.hypot(xx - cx, yy - cy)
        rng = np.random.default_rng(seed); n = 90
        k = (ang + np.pi) / (2 * np.pi) * n; idx = np.floor(k).astype(int) % n
        width = rng.uniform(0.05, 0.32, n)[idx]; inner = rng.uniform(0.32, 0.6, n)[idx] * max(W, H) * 0.55
        wedge = (np.abs(k - np.floor(k) - 0.5) < width * np.clip((r - inner) / (0.4 * max(W, H)), 0, 1)) & (r > inner)
        ink = 0.0 if phase == 0 else 255.0
        out[wedge] = ink
    return out


def punch(frame, k, cx=None, cy=None):
    """Zoom the frame by k (>1) around (cx, cy) - a one-frame camera punch."""
    H, W = frame.shape[:2]; cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    M = np.float32([[k, 0, cx - k * cx], [0, k, cy - k * cy]])
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shake(frame, dx, dy):
    H, W = frame.shape[:2]
    return cv2.warpAffine(frame, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------------------------------------- video I/O
def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate", "-of", "json", path])
    s = json.loads(out)["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d)


def read_frames(path, ss=0.0, to=None, fps=30, size=(1080, 1920)):
    """Yield float32 RGB frames resampled to fps and scaled/cropped to size (cover)."""
    W, H = size
    vf = f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-to", str(to)] if to else []) + ["-i", path, "-vf", vf,
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    p.wait()


class Writer:
    """Pipe RGB frames to ffmpeg (H.264 crf 16, 30 fps), with an optional audio source muxed in afterwards."""
    def __init__(self, out, fps=30, size=(1080, 1920), audio=None, audio_ss=0.0, audio_dur=None, crf=16):
        self.out, self.audio, self.ass, self.adur = out, audio, audio_ss, audio_dur
        self.tmp = out + ".v.mp4" if audio else out
        W, H = size
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", self.tmp], stdin=subprocess.PIPE)
        self.n = 0

    def write(self, fr):
        self.p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes()); self.n += 1

    def close(self, fps=30):
        self.p.stdin.close(); self.p.wait()
        if self.audio:
            dur = self.adur or self.n / fps
            subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", self.tmp, "-ss", str(self.ass), "-t", f"{dur:.3f}",
                                   "-i", self.audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                                   "-af", f"afade=t=in:d=0.03,afade=t=out:st={max(0, dur - 0.03):.3f}:d=0.03", "-shortest", self.out])
            os.remove(self.tmp)


def _parse_layer(spec):
    d, rest = spec.split("@", 1)
    parts = rest.split(":")
    t = float(parts[0]); x, y = map(float, parts[1].split(","))
    sc = float(parts[2]) if len(parts) > 2 else 1.0; mode = parts[3] if len(parts) > 3 else "over"
    op = float(parts[4]) if len(parts) > 4 else 1.0
    return Layer(d), t, x, y, sc, mode, op


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(1)
    base, out = a[0], a[1]; layers = []; bw = []; ss, to = 0.0, None
    i = 2
    while i < len(a):
        if a[i] == "--layer": layers.append(_parse_layer(a[i + 1]))
        elif a[i] == "--bw": bw = [float(v) for v in a[i + 1].split(",")]
        elif a[i] == "--ss": ss = float(a[i + 1])
        elif a[i] == "--to": to = float(a[i + 1])
        i += 2
    wr = Writer(out, audio=base, audio_ss=ss)
    for n, fr in enumerate(read_frames(base, ss, to)):
        t = n / 30
        for k, bt in enumerate(bw):
            if abs(t - bt) < 1 / 60: fr = impact_bw(fr, k % 2)
        for L, t0, x, y, sc, mode, op in layers:
            fr = overlay(fr, L.get(round((t - t0) * L.fps)), x, y, sc, mode, op)
        wr.write(fr)
    wr.close(); print(out, wr.n, "frames")
