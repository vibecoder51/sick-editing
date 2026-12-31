"""lettering.py: inked comic/anime sound-effect lettering in ENGLISH (basketball onomatopoeia) -> RGBA frames.

Look modelled on the katakana SFX of aura-clash-ui / sakuga-vfx (both MIT, (c) 2026 Justin Finkelman): staggered letters,
first letter bigger, thick ink outline, white paper rim, vertical gradient fill, offset halftone drop shadow, skew + tilt,
squash-and-stretch pop on the hit, trembling hold, thrown-away exit. Their lettering is NOT used: this is our own drawing.
Font: Bangers (SIL OFL 1.1, fonts/Bangers-Regular.ttf + fonts/Bangers-OFL.txt); fallback Inter Black.

Python:
    from lettering import word_image, word_frames, WORDS
    im = word_image("DENIED!", style="impact", size=230)               # one still RGBA PIL image
    frames = word_frames("DENIED!", 30, style="impact", size=230)      # list of RGBA images, all the same canvas size,
                                                                       # word centred: paste centre at your anchor point
CLI:
    python3 lettering.py WORD OUTDIR [--frames 30] [--style impact] [--size 230] [--tilt -8] [--hold-exit 5]
    -> OUTDIR/f0000.png ... (same layout as capture.js output, so composite.py can lay it over footage)
Styles: inkyellow (flat yellow, black ink: the Coach Universe ink prop kit, e.g. CLACK!), impact (white->yellow->red, ink shadow), gold (white->yellow->orange), ice (white->cyan->blue),
        denied (white->red->dark red), hype (white->magenta->violet), ink (white fill, ink shadow; manga hollow look).
Moment -> word (Kai 2026-12-10): block DENIED!/REJECTED!, ankle-break SNAP!/CRACK!, crossover SKRRT!, dunk BOOM!/SLAM!,
swish SWISH!, power-up rumble RUMBLE.../LOADING...
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Bangers-Regular.ttf")
FALLBACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
INK = (17, 12, 28)
STYLES = {  # top, mid, bottom of the fill gradient, shadow colour
    "impact": ((255, 255, 255), (255, 222, 60), (255, 40, 74), (17, 12, 28)),
    "gold":   ((255, 255, 240), (255, 214, 10), (255, 120, 20), (120, 30, 10)),
    "ice":    ((255, 255, 255), (120, 240, 255), (30, 120, 255), (12, 24, 60)),
    "denied": ((255, 250, 250), (255, 80, 70), (150, 0, 20), (17, 12, 28)),
    "hype":   ((255, 255, 255), (245, 140, 255), (120, 34, 232), (40, 10, 70)),
    "ink":    ((255, 255, 255), (255, 255, 255), (230, 228, 245), (17, 12, 28)),
    "inkyellow": ((255, 212, 0), (255, 212, 0), (255, 212, 0), (17, 12, 28)),   # Coach Universe ink kit: flat yellow, black ink
}
FLAT = {"inkyellow"}   # flat fill: no gradient highlight band
WORDS = {"block": ["DENIED!", "REJECTED!"], "ankles": ["SNAP!", "CRACK!"], "crossover": ["SKRRT!"],
         "dunk": ["BOOM!", "SLAM!"], "swish": ["SWISH!"], "powerup": ["RUMBLE...", "LOADING..."]}


def _font(px):
    try: return ImageFont.truetype(FONT, int(px))
    except OSError: return ImageFont.truetype(FALLBACK, int(px))


def _layout(word, size):
    """Staggered letters like the inked SFX: first letter 1.15x, '!' taller, alternate letters up/down."""
    items, x = [], 0.0
    for i, ch in enumerate(word):
        bang = ch in "!?"; dot = ch == "."
        px = size * (1.15 if i == 0 else 1.0) * (1.12 if bang else 1.0) * (0.8 if dot else 1.0)
        f = _font(px)
        dy = (-0.05 if i % 2 == 0 else 0.04) * size - (0.05 * size if bang else 0)
        adv = f.getlength(ch)
        items.append((ch, f, x, dy, px))
        x += adv * (1.6 if dot else 1.0) + size * 0.015
    return items, x


def word_image(word, style="impact", size=230, tilt=-8.0, skew=-12.0, rim=True, halftone=True):
    """One still: RGBA PIL image, tightly padded. size = cap height-ish in px."""
    top, mid, bot, shade = STYLES.get(style, STYLES["impact"])
    items, width = _layout(word, size)
    ink_w = max(3, int(size * 0.075)); rim_w = int(size * 0.045) if rim else 0
    pad = int(size * 0.5)
    W, H = int(width + pad * 2), int(size * 1.6 + pad * 2)
    base_y = pad + size * 0.15
    fill_m = Image.new("L", (W, H), 0); ink_m = Image.new("L", (W, H), 0); rim_m = Image.new("L", (W, H), 0)
    df, di, dr = ImageDraw.Draw(fill_m), ImageDraw.Draw(ink_m), ImageDraw.Draw(rim_m)
    for ch, f, x, dy, px in items:
        y = base_y + dy - (px - size) * 0.85
        pos = (pad + x, y)
        if rim_w: dr.text(pos, ch, font=f, fill=255, stroke_width=ink_w + rim_w, stroke_fill=255)
        di.text(pos, ch, font=f, fill=255, stroke_width=ink_w, stroke_fill=255)
        df.text(pos, ch, font=f, fill=255)
    # gradient fill over the letters' vertical extent
    ys = np.nonzero(np.array(fill_m).max(1))[0]; y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, H)
    t = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    grad = np.zeros((H, W, 3), np.float32)
    for c in range(3):
        g = np.where(t < 0.5, top[c] + (mid[c] - top[c]) * (t / 0.5), mid[c] + (bot[c] - mid[c]) * ((t - 0.5) / 0.5))
        grad[..., c] = np.broadcast_to(g, (H, W))
    # a hard white highlight band on the upper third (cel look)
    hl = (t < 0.22).astype(np.float32) * (0.0 if style in FLAT else 0.35)
    grad = grad * (1 - hl[..., None] * 0) + (255 - grad) * hl[..., None] * 0.6
    F = np.array(fill_m, np.float32)[..., None] / 255; I = np.array(ink_m, np.float32)[..., None] / 255
    R = np.array(rim_m, np.float32)[..., None] / 255
    # shadow: the ink silhouette offset down-right, halftone dots in the shadow colour
    off = (int(size * 0.07), int(size * 0.08))
    S = np.zeros_like(I); S[off[1]:, off[0]:] = np.maximum(I, R)[:H - off[1], :W - off[0]]
    rgb = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W, 1), np.float32)
    sh_rgb = np.array(shade, np.float32)
    if halftone:
        yy, xx = np.mgrid[0:H, 0:W]; per = max(6, int(size * 0.06))
        dots = ((((xx + yy) % per - per / 2) ** 2 + (((xx - yy) % per) - per / 2) ** 2) < (per * 0.32) ** 2).astype(np.float32)[..., None]
        sh_col = sh_rgb * (1 - dots * 0.55) + np.array(mid, np.float32) * dots * 0.55
    else: sh_col = np.broadcast_to(sh_rgb, (H, W, 3))
    def over(col, alpha):
        nonlocal rgb, a
        rgb = col * alpha + rgb * (1 - alpha); a = alpha + a * (1 - alpha)
    over(np.broadcast_to(np.array(INK, np.float32), (H, W, 3)), S * 0.95)   # shadow outline in ink
    S_in = np.zeros_like(F); S_in[off[1]:, off[0]:] = F[:H - off[1], :W - off[0]]
    over(sh_col, S_in * 0.95)
    if rim_w: over(np.full((H, W, 3), 255, np.float32), R)                     # paper rim
    over(np.broadcast_to(np.array(INK, np.float32), (H, W, 3)), I)            # ink outline
    over(grad, F)                                                              # gradient letters
    im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
    # skew then tilt (around centre)
    k = math.tan(math.radians(-skew))
    im = im.transform(im.size, Image.AFFINE, (1, k, -k * H / 2, 0, 1, 0), resample=Image.BICUBIC)
    im = im.rotate(-tilt, resample=Image.BICUBIC, expand=True)
    return im.crop(im.getbbox()) if im.getbbox() else im


def _lerp(a, b, t): return a + (b - a) * t


# squash-and-stretch pop (frames at 30 fps): (frame, sx, sy, dy as fraction of size, alpha)
POP = [(0, 0.35, 1.55, 0.06, 1.0), (2, 1.18, 0.88, -0.02, 1.0), (4, 0.97, 1.04, 0.0, 1.0), (6, 1.0, 1.0, 0.0, 1.0)]


def word_frames(word, n, style="impact", size=230, tilt=-8.0, skew=-12.0, exit_frames=5, tremble=0.012, delay=0, still=None):
    """n RGBA frames on one canvas (word centred). Pop in over 6 f, tremble on twos while held, thrown up + out over
    exit_frames (ease-in), then empty. delay = empty frames first. still = a precomputed word_image to reuse."""
    im = still or word_image(word, style, size, tilt, skew)
    w, h = im.size; CW, CH = int(w * 1.35) + 8, int(h * 1.75) + 8
    frames = []
    for f in range(n):
        canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); g = f - delay
        if g < 0: frames.append(canvas); continue
        hold_end = n - delay - exit_frames
        if g >= n - delay: frames.append(canvas); continue
        if g <= POP[-1][0]:
            for (fa, *A), (fb, *B) in zip(POP, POP[1:]):
                if fa <= g <= fb:
                    u = (g - fa) / (fb - fa); sx, sy, dy, al = [_lerp(p, q, u) for p, q in zip(A, B)]; break
        else: sx = sy = 1.0; dy = 0.0; al = 1.0
        jx = jy = 0.0
        if g > POP[-1][0] and g < hold_end:     # tremble on twos (2-frame steps)
            s = (g // 2) % 4; jx, jy = [(-1, -0.6), (1, 0.5), (-0.6, 0.7), (0.8, -0.5)][s]
            jx *= tremble * size; jy *= tremble * size
        if g >= hold_end:                       # accelerating exit: up, wider-flatter, fading helper at the end
            u = (g - hold_end + 1) / exit_frames; e = u * u * u
            sx, sy, dy, al = 1 + 0.12 * e, 1 - 0.14 * e, -0.10 * e, 1 - e
        tw, th = max(1, int(w * sx)), max(1, int(h * sy))
        piece = im.resize((tw, th), Image.BICUBIC)
        if al < 1: piece.putalpha(piece.getchannel("A").point(lambda v: int(v * al)))
        canvas.alpha_composite(piece, (int(CW / 2 - tw / 2 + jx), int(CH / 2 - th * 0.6 + dy * size + jy + h * 0.1)))
        frames.append(canvas)
    return frames


def write_frames(frames, outdir):
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        if f.startswith("f") and f.endswith(".png"): os.remove(os.path.join(outdir, f))
    for i, fr in enumerate(frames): fr.save(os.path.join(outdir, f"f{i:04d}.png"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(1)
    word, out = a[0], a[1]
    kw = dict(zip([x[2:] for x in a[2::2]], a[3::2]))
    fr = word_frames(word, int(kw.get("frames", 30)), kw.get("style", "impact"), int(kw.get("size", 230)),
                     float(kw.get("tilt", -8)), exit_frames=int(kw.get("hold-exit", 5)))
    write_frames(fr, out); print(f"{word}: {len(fr)} frames {fr[0].size} -> {out}")
