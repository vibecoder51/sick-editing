"""apply_layout.py: apply a layout made in the VFX playground page to our 1080x1920 frames, exactly as the page shows it.

Kai places the overlays himself in the playground (drag / size / time / entrance) and presses "Copy settings". That JSON:
    {"clip": {...}, "frame": {"w": 1080, "h": 1920, "fps": 30},
     "layers": [{"asset": "badge", "x_center_frac": .5, "y_center_frac": .12, "width_frac": .55, "opacity": 1,
                 "rotation_deg": 0, "t_start": 5.07, "t_end": 5.40, "entrance": "pop"}, ...]}
x/y = where the overlay's CENTRE sits (fraction of frame width / height), width_frac = overlay width / frame width,
rotation clockwise, times in seconds from the start of the clip, entrance pop | slide | fade | none.

The overlays are the SAME PNGs the page uses, drawn by our code (badge card + combo panel from demo_C_gamer_layer.py,
SFX words from lettering.py). build_assets() makes them; the page's site/assets/ was made with it.

CLI:
    python3 apply_layout.py layout.json base.mp4 out.mp4 [--ss SEC] [--assets DIR]
        base.mp4 = the clip the layout was made on (layout times start at 0). Give the long source instead with --ss
        (or let it read clip.src_in when base is clip.source). Real audio of the base is kept.
    python3 apply_layout.py --build-assets DIR          # (re)draw the PNGs + assets.json (native sizes, masks)
Library (inside a render loop; frames float32 RGB 0..255, H x W x 3):
    from apply_layout import LayoutRenderer
    R = LayoutRenderer(json.load(open("layout.json")))
    fr = R.apply(fr, n)            # n = output frame number on the layout's clock (t = n / fps)

Timing / entrance spec (shared with the page's JS, keep both in step):
    n0 = round(t_start*fps), n1 = round(t_end*fps); the layer shows on frames n0 <= n < n1; k = n - n0, r = n1 - 1 - n.
    pop   : 6 f squash-and-stretch (lettering.POP: 0.35x1.55 -> 1.18x0.88 -> 0.97x1.04 -> 1), dy = POP dy * height
    slide : 8 f softLand in from the nearer side edge (starts fully off-frame)
    fade  : 6 f alpha 0 -> 1 (ease-out quad)
    none  : hard in, hard out
    exit (all but none): last 4 f alpha *= 1 - e, scale *= 1 + 0.1 e, rise 0.1*height*e, e = (u)^3, u = (4 - r) / 5
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from composite import overlay, read_frames, Writer
from lettering import word_image, FONT, INK, POP

DEFAULT_ASSETS = os.path.join(HERE, "playground_assets")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
ARROWF = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ------------------------------------------------------------------------------------------- the overlays
def badge_card():
    """BADGE UNLOCKED / ANKLE ASSASSIN card, drawn exactly as demo_C_gamer_layer.badge_card (980x290 at 1080 scale)."""
    w, h = 940, 250
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((26, 30, w + 26, h + 30), 34, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((20, 20, w + 20, h + 20), 34, fill=(12, 14, 34, 238), outline=(255, 196, 40, 255), width=6)
    d.rounded_rectangle((32, 32, w + 8, h + 8), 26, outline=(255, 238, 160, 120), width=2)
    cx, cy, R = 150, 20 + h // 2, 96
    hexp = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for k in range(R * 2, 0, -2):
        t = k / (R * 2); col = (int(255 - 60 * t), int(220 - 120 * t), int(90 - 70 * t), 255)
        gd.ellipse((cx - k, cy - k, cx + k, cy + k), fill=col)
    hm = Image.new("L", im.size, 0); ImageDraw.Draw(hm).polygon(hexp, fill=255)
    im.paste(g, (0, 0), hm); d.polygon(hexp, outline=INK, width=6)
    try:
        ef = ImageFont.truetype(EMOJI, 109)
        e = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(e).text((4, 4), "\U0001F3C5", font=ef, embedded_color=True)
        e = e.resize((112, 112), Image.LANCZOS); im.alpha_composite(e, (cx - 56, cy - 52))
    except Exception as ex: print("emoji:", ex)
    d.text((280, 44), "BADGE UNLOCKED", font=ImageFont.truetype(FONT, 54), fill=(255, 214, 10, 255), stroke_width=4, stroke_fill=INK)
    d.text((276, 98), "ANKLE ASSASSIN", font=ImageFont.truetype(FONT, 104), fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=INK)
    d.rounded_rectangle((782, 50, 936, 96), 14, fill=(150, 60, 255, 255), outline=INK, width=3)
    d.text((859, 74), "LEGEND", font=ImageFont.truetype(FONT, 38), fill=(255, 255, 255, 255), anchor="mm")
    return im


def combo_panel():
    """COMBO INPUT panel in its final state (STEP 1-3 + RS CROSSOVER logged, 3 HIT COMBO!), drawn as demo C's hud().
    Demo C frosts the footage under the panel; a PNG can't, so the glass is a 74% navy fill of the same tint."""
    PW, PH = 580, 330
    f_head, f_row, f_num, f_small = (ImageFont.truetype(FONT, s) for s in (46, 50, 92, 34))
    f_arrow = ImageFont.truetype(ARROWF, 34)
    ARROW = {"dl": "↙", "dr": "↘", "ul": "↖"}
    STEPS = [("dl", "STEP 1"), ("dr", "STEP 2"), ("dl", "STEP 3"), ("ul", "CROSSOVER")]
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); D = ImageDraw.Draw(im)
    D.rounded_rectangle((0, 0, PW - 1, PH - 1), 26, fill=(10, 14, 34, 188))
    D.rounded_rectangle((2, 2, PW - 3, PH - 3), 26, outline=(56, 228, 255, 230), width=4)
    D.text((26, 16), "COMBO INPUT", font=f_head, fill=(150, 236, 255, 255))
    D.text((PW - 150, 46), "3", font=f_num, fill=(255, 214, 10, 255), stroke_width=6, stroke_fill=INK, anchor="rm")
    D.text((PW - 140, 30), "HIT", font=f_head, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=INK)
    D.text((PW - 140, 68), "COMBO!", font=f_small, fill=(255, 214, 10, 255), stroke_width=3, stroke_fill=INK)
    for j, (d, label) in enumerate(STEPS):
        gold = label == "CROSSOVER"; col = (255, 214, 10, 255) if gold else (255, 255, 255, 255)
        y = 118 + j * 52; cx, cy, r = 100, y + 4, 21
        if gold:
            D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 24, 50, 255), outline=col, width=4)
            D.text((cx - r - 8, cy), "RS", font=f_small, fill=col, stroke_width=3, stroke_fill=INK, anchor="rm")
        else:
            D.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), 9, fill=(20, 24, 50, 255), outline=col, width=4)
        D.text((cx, cy + 1), ARROW[d], font=f_arrow, fill=col, anchor="mm")
        D.text((138, y - 24), label, font=f_row, fill=col, stroke_width=4, stroke_fill=INK)
    return im


# asset id -> (label, maker). SFX words at demo C's size (170) and tilts; styles per lettering.py's moment table.
ASSETS = {
    "badge":  ("Badge card: ANKLE ASSASSIN", badge_card),
    "combo":  ("Combo panel (3 HIT)", combo_panel),
    "skrrt":  ("SKRRT! (crossover)", lambda: word_image("SKRRT!", "ice", 170, -10)),
    "snap":   ("SNAP! (ankles)", lambda: word_image("SNAP!", "impact", 170, -12)),
    "denied": ("DENIED! (block)", lambda: word_image("DENIED!", "denied", 170, -9)),
    "swish":  ("SWISH! (make)", lambda: word_image("SWISH!", "gold", 170, -8)),
    "boom":   ("BOOM! (dunk)", lambda: word_image("BOOM!", "hype", 170, -8)),
}


def _mask_rows(im, cols=36):
    """coarse coverage mask for the page's coverage meter: hex string per row, cell = 1 where alpha > 0.2 on >= 40%."""
    a = np.asarray(im.getchannel("A"), np.float32) / 255
    h, w = a.shape; rows = max(1, round(cols * h / w))
    cells = cv2.resize((a > 0.2).astype(np.float32), (cols, rows), interpolation=cv2.INTER_AREA) >= 0.4
    return ["".join("1" if c else "0" for c in r) for r in cells]


def build_assets(outdir=DEFAULT_ASSETS):
    os.makedirs(outdir, exist_ok=True); man = {}
    for aid, (label, make) in ASSETS.items():
        im = make(); im.save(os.path.join(outdir, f"{aid}.png"), optimize=True)
        man[aid] = {"file": f"{aid}.png", "label": label, "w": im.width, "h": im.height, "mask": _mask_rows(im)}
        print(f"{aid:7s} {im.width}x{im.height}")
    json.dump(man, open(os.path.join(outdir, "assets.json"), "w"), indent=1)
    return man


# ------------------------------------------------------------------------------------------- the renderer
def _soft_land(t): t = min(1.0, max(0.0, t)); return (1 - math.exp(-3.4 * t)) / (1 - math.exp(-3.4))


def _pop(k):
    for (fa, *A), (fb, *B) in zip(POP, POP[1:]):
        if fa <= k <= fb:
            u = (k - fa) / (fb - fa); return [p + (q - p) * u for p, q in zip(A, B)]
    return [1.0, 1.0, 0.0, 1.0]


def layer_state(L, n, fps=30, W=1080, H=1920, native=(100, 100)):
    """-> None if hidden at frame n, else dict(cx, cy, w, h, sx, sy, rot, alpha) in frame px (same math as the page)."""
    n0, n1 = round(L["t_start"] * fps), round(L["t_end"] * fps)
    if not (n0 <= n < n1) or L.get("visible", True) is False: return None
    k, r = n - n0, n1 - 1 - n
    w = L["width_frac"] * W; h = w * native[1] / native[0]
    cx, cy = L["x_center_frac"] * W, L["y_center_frac"] * H
    sx = sy = 1.0; al = float(L.get("opacity", 1.0)); ent = L.get("entrance", "pop")
    if ent == "pop" and k < 6:
        sx, sy, dy, _ = _pop(k); cy += dy * h
    elif ent == "slide" and k < 8:
        e = _soft_land(k / 8); left = L["x_center_frac"] < 0.5
        dist = (cx + w / 2 + 20) if left else (W - cx + w / 2 + 20)
        cx += (-dist if left else dist) * (1 - e)
    elif ent == "fade" and k < 6:
        u = k / 6; al *= 1 - (1 - u) ** 2
    if ent != "none" and r < 4:
        e = ((4 - r) / 5) ** 3; al *= 1 - e; sx *= 1 + 0.1 * e; sy *= 1 + 0.1 * e; cy -= 0.1 * h * e
    return dict(cx=cx, cy=cy, w=w, h=h, sx=sx, sy=sy, rot=float(L.get("rotation_deg", 0)), alpha=al)


class LayoutRenderer:
    def __init__(self, layout, assets_dir=DEFAULT_ASSETS):
        if not os.path.exists(os.path.join(assets_dir, "assets.json")): build_assets(assets_dir)
        fr = layout.get("frame", {}); self.W, self.H, self.fps = fr.get("w", 1080), fr.get("h", 1920), fr.get("fps", 30)
        self.layers = [L for L in layout["layers"] if L.get("asset") in ASSETS]
        self.img = {}
        for L in self.layers:
            a = L["asset"]
            if a not in self.img:
                im = Image.open(os.path.join(assets_dir, f"{a}.png")).convert("RGBA")
                pm = np.asarray(im, np.float32) / 255; pm[..., :3] *= pm[..., 3:4]      # premultiplied for clean resizes
                self.img[a] = (pm, im.size)

    def apply(self, frame, n):
        sW, sH = frame.shape[1] / self.W, frame.shape[0] / self.H       # frames of another size: scale the layout
        for L in self.layers:                                            # list order = bottom to top (as on the page)
            pm, native = self.img[L["asset"]]
            st = layer_state(L, n, self.fps, self.W, self.H, native)
            if st is None or st["alpha"] <= 0: continue
            tw = max(1, int(round(st["w"] * st["sx"] * sW))); th = max(1, int(round(st["h"] * st["sy"] * sH)))
            p = cv2.resize(pm, (tw, th), interpolation=cv2.INTER_AREA if tw < pm.shape[1] else cv2.INTER_CUBIC)
            if st["rot"]:
                M = cv2.getRotationMatrix2D((tw / 2, th / 2), -st["rot"], 1.0)        # page: clockwise positive
                c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(th * s + tw * c) + 2, int(th * c + tw * s) + 2
                M[0, 2] += nw / 2 - tw / 2; M[1, 2] += nh / 2 - th / 2
                p = cv2.warpAffine(p, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
            p = np.clip(p, 0, 1); a = p[..., 3:4]
            rgba = np.dstack([np.where(a > 1e-4, p[..., :3] / np.maximum(a, 1e-4), 0), a[..., 0]])
            frame = overlay(frame, rgba, st["cx"] * sW, st["cy"] * sH, 1.0, "over", min(1.0, st["alpha"]))
        return frame


def main(a):
    if a and a[0] == "--build-assets":
        build_assets(a[1] if len(a) > 1 else DEFAULT_ASSETS); return
    if len(a) < 3: print(__doc__); sys.exit(1)
    lay_p, base, out = a[:3]; opts = dict(zip(a[3::2], a[4::2]))
    layout = json.load(open(lay_p)); clip = layout.get("clip") or {}
    ss = float(opts["--ss"]) if "--ss" in opts else (
        float(clip.get("src_in", 0)) if isinstance(clip, dict) and os.path.basename(base) == clip.get("source") else 0.0)
    if ss > 0: ss = max(0.0, ss - 0.001)          # a hair early so the first frame (pts == src_in) is kept
    R = LayoutRenderer(layout, opts.get("--assets", DEFAULT_ASSETS))
    dur = float(clip.get("duration", 0)) if isinstance(clip, dict) else 0
    wr = Writer(out, fps=R.fps, size=(R.W, R.H), audio=base, audio_ss=ss)
    for n, fr in enumerate(read_frames(base, ss, ss + dur if dur else None, fps=R.fps, size=(R.W, R.H))):
        wr.write(R.apply(fr, n))
    wr.close(R.fps); print(out, wr.n, "frames")


if __name__ == "__main__":
    main(sys.argv[1:])
