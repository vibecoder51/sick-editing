"""strip.py: contact strip of a capture_v2.js capture -> one PNG (catalog image).

Effects: sakuga-vfx by Justin Finkelman, MIT License (c) 2026 (captured, not copied). Strip layout is ours.
Picks n frames spread over the capture (plus each logged SFX frame), crops all of them to the union of non-transparent
pixels, and lays them on a mid-grey court-ish backdrop so white AND dark parts both read. Frame number + English SFX under each.

python3 -I strip.py CAPDIR OUT.png [--n 8] [--h 300] [--title "dial"]
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Inter-Bold.otf")


def _font(px):
    try: return ImageFont.truetype(FONT, px)
    except OSError: return ImageFont.load_default()


def union_bbox(paths, thr=8, pad=16):
    box = None
    for p in paths:
        a = np.asarray(Image.open(p).getchannel("A"))
        ys, xs = np.nonzero(a > thr)
        if len(xs) == 0: continue
        b = [xs.min(), ys.min(), xs.max(), ys.max()]
        box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
    if box is None: return None
    W, H = Image.open(paths[0]).size
    return [max(0, box[0] - pad), max(0, box[1] - pad), min(W, box[2] + pad), min(H, box[3] + pad)]


def make_strip(capdir, out, n=8, h=300, title=None):
    meta = json.load(open(os.path.join(capdir, "meta.json")))
    frames = sorted(f for f in os.listdir(capdir) if f.startswith("f") and f.endswith(".png"))
    N = len(frames)
    pick = set(int(round(i * (N - 1) / (n - 1))) for i in range(n))
    sfx = {}
    for s in meta.get("sfx", []):
        f = min(N - 1, s["f"] + 3)          # the word is visible a few frames after the call
        sfx.setdefault(f, []).append(s["word"]); pick.add(f)
    pick = sorted(pick)[: n + 4]
    paths = [os.path.join(capdir, frames[i]) for i in pick]
    box = union_bbox([os.path.join(capdir, f) for f in frames])
    if box is None: raise SystemExit("empty capture")
    cw, ch = box[2] - box[0], box[3] - box[1]
    sc = h / ch; tw = max(1, int(cw * sc))
    lab = 34; head = 46 if title else 0
    W = len(paths) * (tw + 8) + 8; H = head + h + lab + 8
    im = Image.new("RGB", (W, H), (58, 60, 68))
    d = ImageDraw.Draw(im)
    if title: d.text((12, 8), title, fill=(255, 255, 255), font=_font(28))
    for k, (i, p) in enumerate(zip(pick, paths)):
        x0 = 8 + k * (tw + 8)
        bg = Image.new("RGB", (tw, h), (96, 100, 110))
        # light checker so transparency reads
        cd = ImageDraw.Draw(bg); s = 20
        for yy in range(0, h, s):
            for xx in range(0, tw, s):
                if (xx // s + yy // s) % 2: cd.rectangle([xx, yy, xx + s - 1, yy + s - 1], fill=(86, 90, 100))
        fr = Image.open(p).crop(box).resize((tw, h), Image.LANCZOS)
        bg.paste(fr, (0, 0), fr)
        im.paste(bg, (x0, head))
        t = f"f{i}" + (" · " + ",".join(sfx[i]) if i in sfx else "")
        d.text((x0 + 4, head + h + 4), t, fill=(230, 230, 240), font=_font(20))
    im.save(out, optimize=True)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    kw = {}
    while len(a) > 2:
        k, v = a.pop(2), a.pop(2)
        kw[k.lstrip("-")] = v if k == "--title" else int(v)
    print(make_strip(a[0], a[1], **kw))
