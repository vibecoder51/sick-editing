"""doc_cards.py: animated "document cards" of the Coach Universe (recurring fictional businesses) -> RGBA over time.

One engine, four templates:
    boarding_pass(...)   COACH AIR boarding pass (Travel Agency): FROM/TO + route line with a plane, TRAVELER, PACKAGE,
                         optional GATE/STATUS, perforation + stub with barcode.
    shipping_label(...)  COACH EXPRESS courier label (Express Returns): ITEM / DELIVERY / REASON, tracking barcode,
                         rubber stamp RETURNED slams in (the film's ONE spring).
    claim_form(...)      COACH ANKLE INSURANCE claim form on a clipboard: INCIDENT / CLAIMANT'S EXCUSE / EVIDENCE,
                         stamp CLAIM DENIED.
    receipt(...)         COACH ACCOUNTS RECEIVABLE thermal receipt / invoice (RECEIPT bridge: "Coach taught [star]"):
                         big DATE (yellow highlighter swipe), BILL TO, items, TOTAL, barcode, stamp UNPAID.
    stamp(word, colour)  generic inked rubber stamp still (RGBA PIL), e.g. stamp("DELIVERED ✓", GREEN).
All designs are ours (no real airline / courier / insurer marks). Fonts: Inter (SIL OFL 1.1, fonts/Inter-*.otf +
fonts/Inter-OFL.txt). Motion follows docs/11-motion-design-rules.md: entrance = slide + small turn with softLand
(12 f) and a smear on the fast first frames, exit = accelExit (13 f) ending at full speed, stamp = crashIn + a
decaying shake of the CARD only, holds stay alive (slow creep). No opacity fades except a 4 f helper.

Python (builders):
    from doc_cards import boarding_pass, shipping_label, claim_form, receipt, stamp
    card = boarding_pass(frm="3PT", to="RIM", traveler="LaMelo", package="Extended stay",
                         corner="tl", scale=1.0, t_in=0.2, t_route=0.7, t_out=2.8)
    fr = card.over(fr, t)                 # fr = float32 RGB numpy frame (0..255), t = seconds on YOUR timeline
    im, (x, y) = card.layer(t)            # tight PIL RGBA + top-left on the 1080x1920 frame (None, None = off)
    full = card.frame(t)                  # full-frame PIL RGBA (transparent elsewhere)
    frames = card.frames(n, fps=30)       # list of full-frame RGBA, e.g. composite.Layer(frames)
Placement: corner = tl | tr | bl | br | c (safe margins: left 48, right 56, top 300, bottom 380 px), or x=, y= the
card CENTRE in frame px; scale (1.0 = 470-480 px wide = 44% of 1080); tilt (deg, resting angle);
enter = left | right | up | down (default: from the nearest side); t_out=None keeps it on screen.
Stamp: stamp_word=..., stamp_colour=..., t_stamp=seconds (None = no stamp), stamp_at=(fx, fy) = stamp centre as a
fraction of the card; card.impact_t = the slam frame time (cut / sound hit there).
CLI: python3 doc_cards.py stills OUTDIR      (one still per template + stamps, to eyeball the designs)
"""
import functools, math, os, sys, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "edits"))
from eases import softLand, accelExit, crashIn, softInOut, cruise, glide  # noqa: E402

FW, FH = 1080, 1920
SS = 2                      # supersampling for static drawing (PIL shapes are not antialiased)
FONT_FILES = {"black": "Inter-Black.otf", "xbold": "Inter-ExtraBold.otf", "bold": "Inter-Bold.otf",
              "semi": "Inter-SemiBold.otf", "semi_it": "Inter-SemiBoldItalic.otf"}
SYS_INTER = "/usr/share/fonts/opentype/inter"
RED = (200, 22, 34)
GREEN = (22, 150, 70)
BLUE_INK = (28, 58, 150)
MARGINS = dict(left=48, right=56, top=300, bottom=380)


MONO_FILES = ("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf")


@functools.lru_cache(maxsize=256)
def font(name, px):
    if name == "mono":      # thermal-receipt type (system mono; falls back to Inter Bold if none is installed)
        for p in MONO_FILES:
            if os.path.exists(p): return ImageFont.truetype(p, max(1, int(round(px))))
        name = "bold"
    fn = FONT_FILES.get(name, name)
    for p in (os.path.join(HERE, "fonts", fn), os.path.join(SYS_INTER, fn)):
        if os.path.exists(p): return ImageFont.truetype(p, max(1, int(round(px))))
    return ImageFont.truetype(os.path.join(HERE, "fonts", "Bangers-Regular.ttf"), max(1, int(round(px))))


# ------------------------------------------------------------------------------------------------ text helpers
def _tlen(f, s, tr=0.0):
    return f.getlength(s) + tr * max(0, len(s) - 1)


def _text(d, xy, s, f, fill, tr=0.0, align="left"):
    """Draw s with letter tracking tr (px) from top-left xy ('right' aligns the right edge to xy[0])."""
    x, y = xy
    if align == "right": x -= _tlen(f, s, tr)
    elif align == "center": x -= _tlen(f, s, tr) / 2
    if not tr:
        d.text((x, y), s, font=f, fill=fill); return
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + tr


def _wrap(s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def _fit(s, name, size, min_size, maxw, k, max_lines=2):
    """-> (font, lines, size_units). Shrink on one line down to min_size, else wrap (at size, then shrinking)."""
    for sz in range(int(size), int(min_size) - 1, -1):
        f = font(name, sz * k)
        if f.getlength(s) <= maxw * k: return f, [s], sz
    for sz in range(int(size), int(min_size) - 1, -1):
        f = font(name, sz * k); ln = _wrap(s, f, maxw * k)
        if len(ln) <= max_lines and all(f.getlength(x) <= maxw * k for x in ln): return f, ln, sz
    f = font(name, min_size * k); ln = _wrap(s, f, maxw * k)[:max_lines]
    return f, ln, min_size


# ------------------------------------------------------------------------------------------------ drawing kit
class Sheet:
    """Supersampled drawing surface in DESIGN units (card width ~470). k = scale * SS px per unit."""
    def __init__(self, w, h, scale):
        self.w, self.h, self.scale, self.k = w, h, scale, scale * SS
        self.im = Image.new("RGBA", (int(w * self.k), int(h * self.k)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def u(self, v): return v * self.k

    def box(self, x0, y0, x1, y1, fill=None, outline=None, width=0, r=0):
        k = self.k
        self.d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, fill=fill, outline=outline,
                                 width=int(round(width * k)))

    def ellipse(self, cx, cy, r, fill=None, outline=None, width=0):
        k = self.k
        self.d.ellipse(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), fill=fill, outline=outline,
                       width=int(round(width * k)))

    def poly(self, pts, fill):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=fill)

    def line(self, pts, fill, width):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=fill, width=max(1, int(round(width * self.k))))

    def text(self, x, y, s, name, size, fill, tr=0.0, align="left"):
        f = font(name, size * self.k)
        _text(self.d, (x * self.k, y * self.k), s, f, fill, tr * self.k, align)
        return _tlen(f, s, tr * self.k) / self.k

    def lines(self, x, y, lines, f, fill, lh, align="left"):
        for i, s in enumerate(lines):
            xx = x * self.k
            if align == "right": xx -= f.getlength(s)
            self.d.text((xx, (y + i * lh) * self.k), s, font=f, fill=fill)

    def final(self):
        """Downsample to the real scale -> PIL RGBA."""
        W, H = max(1, int(round(self.w * self.scale))), max(1, int(round(self.h * self.scale)))
        a = np.asarray(self.im, np.float32) / 255.0
        a[..., :3] *= a[..., 3:4]
        a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
        al = a[..., 3:4]; a[..., :3] = np.where(al > 1e-4, a[..., :3] / np.maximum(al, 1e-4), 0)
        return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def _paper_mask(sh, r, notches=()):
    """Rounded-rect mask (L, SS res) with circular notches [(y_units, r_units), ...] cut on both sides."""
    m = Image.new("L", sh.im.size, 0); d = ImageDraw.Draw(m); k = sh.k
    d.rounded_rectangle((0, 0, sh.w * k - 1, sh.h * k - 1), r * k, fill=255)
    for y, nr in notches:
        for cx in (0, sh.w):
            d.ellipse(((cx - nr) * k, (y - nr) * k, (cx + nr) * k, (y + nr) * k), fill=0)
    return m


def _apply_mask(sh, mask):
    a = np.asarray(sh.im).copy(); a[..., 3] = (a[..., 3].astype(np.uint16) * np.asarray(mask) // 255).astype(np.uint8)
    sh.im = Image.fromarray(a, "RGBA"); sh.d = ImageDraw.Draw(sh.im)


def _texture(im, amount=3.5, seed=1, streak=False):
    """Paper / board grain on the final-res image (keeps alpha)."""
    a = np.asarray(im).astype(np.float32); rng = np.random.default_rng(seed)
    h, w = a.shape[:2]
    n = rng.normal(0, amount, (h, w)).astype(np.float32)
    if streak:   # wood-ish horizontal streaks for the clipboard
        s = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=40, sigmaY=1.2)
        n += s / (s.std() + 1e-6) * amount * 2.2
    light = np.linspace(1.03, 0.97, h, dtype=np.float32)[:, None] * np.linspace(1.01, 0.99, w, dtype=np.float32)[None]
    a[..., :3] = a[..., :3] * light[..., None] + n[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def _with_shadow(im, scale, pad):
    """Pad the card by `pad` px and put a soft contact shadow under it (so it reads on bright footage too)."""
    w, h = im.size; out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    al = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    al[pad:pad + h, pad:pad + w] = np.asarray(im)[..., 3] / 255.0
    ox, oy = int(6 * scale), int(14 * scale)
    sh = np.roll(np.roll(al, oy, 0), ox, 1)
    sh = cv2.GaussianBlur(sh, (0, 0), 16 * scale) * 0.55 + cv2.GaussianBlur(sh, (0, 0), 3 * scale) * 0.25
    shadow = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8); shadow[..., :3] = (8, 10, 20)
    shadow[..., 3] = np.clip(sh * 255, 0, 255).astype(np.uint8)
    out = Image.fromarray(shadow, "RGBA"); out.alpha_composite(im, (pad, pad))
    return out


def plane_icon(size_px, colour=(19, 38, 74, 255), outline=None):
    """Top-view airliner pointing RIGHT, drawn in code (no emoji font). -> PIL RGBA size_px square."""
    S = 4; n = size_px * S; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts): return [((x + 1) / 2 * n, (y + 1) / 2 * n) for x, y in pts]
    body = [(1.0, 0), (0.88, -0.1), (0.6, -0.13), (-0.8, -0.1), (-0.95, -0.04), (-0.95, 0.04), (-0.8, 0.1),
            (0.6, 0.13), (0.88, 0.1)]
    wing = [(0.28, 0.08), (-0.22, 0.92), (-0.42, 0.92), (-0.12, 0.08)]
    tail = [(-0.6, 0.06), (-0.84, 0.42), (-0.98, 0.42), (-0.86, 0.04)]
    shapes = [body, wing, [(x, -y) for x, y in wing], tail, [(x, -y) for x, y in tail]]
    if outline:
        ow = int(0.07 * n)
        for s in shapes: d.polygon(P(s), fill=outline, outline=outline, width=ow)
    for s in shapes: d.polygon(P(s), fill=colour)
    return im.resize((size_px, size_px), Image.LANCZOS)


def barcode(sh, x0, y0, x1, y1, seed_text, colour=(15, 15, 18, 255)):
    """Code-128-looking bars (decorative, seeded by text so each episode's code differs but is stable)."""
    rng = np.random.default_rng(zlib.crc32(seed_text.encode()))
    unit = (x1 - x0) / 190.0; x = x0 + unit * 6; bar = True
    sh.box(x0, y0, x0 + unit * 2, y1, fill=colour); sh.box(x0 + unit * 3, y0, x0 + unit * 4, y1, fill=colour)
    while x < x1 - unit * 8:
        w = unit * rng.choice([1, 1, 1, 2, 2, 3, 4])
        if bar: sh.box(x, y0, x + w, y1, fill=colour)
        x += w; bar = not bar
    sh.box(x1 - unit * 4, y0, x1 - unit * 3, y1, fill=colour); sh.box(x1 - unit * 2, y0, x1, y1, fill=colour)


# ------------------------------------------------------------------------------------------------ the stamp
def stamp(word, colour=RED, size=78, width=None, angle=-12.0, border=True, texture=True, seed=None, alpha=0.95,
          halo=0.7, paper=(250, 248, 242)):
    """Inked rubber stamp -> PIL RGBA (rotated, tight). word may hold '\\n': the LAST line is the hero, earlier lines
    are 0.62x; a trailing ✓ is drawn (cap height). size = hero cap size in px; width = target unrotated width in px (overrides size). Inter Black,
    tracked; double border; rough edges, speckle holes, uneven pressure, a few ink flecks. halo = strength of a faint
    paper-coloured edge (keeps the word legible over printed text; 0 = off; paper = its colour)."""
    lines = [s.strip() for s in word.split("\n")]
    ticks = [s.endswith("✓") for s in lines]
    lines = [s.rstrip("✓ ") if tk else s for s, tk in zip(lines, ticks)]
    rel = [0.62] * (len(lines) - 1) + [1.0]
    tr = 0.045
    def line_w(s, r, tk, sz):
        return _tlen(font("black", sz * r), s, tr * sz * r) + (1.08 * sz * r if tk else 0)
    def block_w(sz):
        return max(line_w(s, r, tk, sz) for s, r, tk in zip(lines, rel, ticks))
    if width:
        # border adds 2 * 0.34 * size around the text
        size = width / (block_w(100) / 100 + (0.68 if border else 0.1))
    k = SS; sz = size * k
    bw = block_w(sz); lh = [sz * r * 1.02 for r in rel]; gap = sz * 0.12
    bh = sum(lh) + gap * (len(lines) - 1)
    padb = sz * 0.34 if border else sz * 0.05; outer = sz * 0.6
    W, H = int(bw + 2 * padb + 2 * outer), int(bh + 2 * padb + 2 * outer)
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    x0, y0 = outer, outer
    if border:
        d.rounded_rectangle((x0, y0, W - outer, H - outer), sz * 0.16, outline=255, width=int(sz * 0.085))
        ins = sz * 0.15
        d.rounded_rectangle((x0 + ins, y0 + ins, W - outer - ins, H - outer - ins), sz * 0.08, outline=255,
                            width=max(2, int(sz * 0.032)))
    y = y0 + padb
    for s, r, h, tk in zip(lines, rel, lh, ticks):
        f = font("black", sz * r); bb = f.getbbox(s); top = bb[1]; capH = bb[3] - top
        lw = line_w(s, r, tk, sz); x_l = W / 2 - lw / 2; ty = y - top + (h - capH) / 2
        _text(d, (x_l, ty), s, f, 255, tr * sz * r)
        if tk:   # a drawn check mark, cap height (the font's tick is x-height and thin)
            cx0 = x_l + lw - 0.78 * sz * r; cy1 = ty + top + capH; c = sz * r
            d.line([(cx0, cy1 - 0.42 * c), (cx0 + 0.26 * c, cy1 - 0.12 * c), (cx0 + 0.74 * c, cy1 - 0.86 * c)],
                   fill=255, width=int(0.2 * c), joint="curve")
        y += h + gap
    M = np.asarray(m, np.float32) / 255.0
    if texture:
        rng = np.random.default_rng(seed if seed is not None else zlib.crc32(word.encode()))
        # rough edges: displace by a smooth noise field
        dx = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.03 * sz)
        dy = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.03 * sz)
        dx *= 0.012 * sz / (dx.std() + 1e-6); dy *= 0.012 * sz / (dy.std() + 1e-6)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        M = cv2.remap(M, xx + dx, yy + dy, cv2.INTER_LINEAR)
        # speckle holes (fine grain where the rubber did not take ink)
        g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.016 * sz)
        g /= g.std() + 1e-6
        holes = np.clip((g + 2.1) / 0.45, 0, 1)
        # uneven pressure: big soft blotches + one lighter corner
        p = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.5 * sz)
        p = (p - p.min()) / (p.max() - p.min() + 1e-6)
        ramp = np.clip(1.0 - 0.2 * (xx / W) * (yy / H), 0, 1)
        M = M * holes * (0.84 + 0.16 * p) * ramp
        # ink flecks just outside the border
        for _ in range(14):
            ang = rng.uniform(0, 2 * np.pi); rx, ry = (W - 2 * outer) / 2, (H - 2 * outer) / 2
            ex = W / 2 + np.cos(ang) * (rx + rng.uniform(0.05, 0.35) * sz)
            ey = H / 2 + np.sin(ang) * (ry + rng.uniform(0.05, 0.35) * sz)
            cv2.circle(M, (int(ex), int(ey)), int(rng.uniform(0.012, 0.04) * sz), float(rng.uniform(0.5, 0.9)), -1,
                       cv2.LINE_AA)
    M = np.clip(M * alpha, 0, 1)
    M = cv2.resize(M, (W // k, H // k), interpolation=cv2.INTER_AREA)
    out = np.zeros(M.shape + (4,), np.float32); out[..., :3] = colour; out[..., 3] = M
    if halo:   # a faint paper-coloured edge so the word stays readable where it lands on printed text
        hm = cv2.GaussianBlur(cv2.dilate(M, np.ones((5, 5), np.uint8)), (0, 0), 1.6) * halo
        hm = np.clip(hm, 0, 1)
        a = M + hm * (1 - M)
        out[..., :3] = (np.array(colour, np.float32) * M[..., None] + np.array(paper, np.float32) * (hm * (1 - M))[..., None]) / np.maximum(a, 1e-4)[..., None]
        out[..., 3] = a
    out = np.dstack([out[..., :3], out[..., 3] * 255]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(out, "RGBA").rotate(angle, resample=Image.BICUBIC, expand=True)
    bb = im.getbbox()
    return im.crop(bb) if bb else im


# ------------------------------------------------------------------------------------------------ the engine
class DocCard:
    """A static card image + optional animated pieces (route, stamp) + entrance / hold / exit timing."""
    def __init__(self, card, *, scale=1.0, corner="tl", x=None, y=None, tilt=-2.0, enter=None, exit=None,
                 t_in=0.2, t_out=None, dur_in=0.40, dur_out=0.43, fps=30, dynamic=None, stamp_img=None,
                 stamp_at=(0.5, 0.5), t_stamp=None, dur_stamp=0.33, frame_size=(FW, FH)):
        self.fps = fps; self.scale = scale; self.FW, self.FH = frame_size
        cw, ch = card.size
        self.cw, self.ch = cw, ch
        pad = int(0.42 * max(cw, ch)) + int(40 * scale)
        self.base = np.asarray(_with_shadow(card, scale, pad)).copy()
        self.pad = pad
        self.dynamic = dynamic
        self.stamp_img = stamp_img; self.stamp_at = stamp_at; self.t_stamp = t_stamp; self.dur_stamp = dur_stamp
        self.t_in, self.t_out, self.dur_in, self.dur_out, self.tilt = t_in, t_out, dur_in, dur_out, tilt
        # resting centre on the frame
        m = MARGINS
        if x is None:
            x = {"l": m["left"] + cw / 2, "r": self.FW - m["right"] - cw / 2, "c": self.FW / 2}[
                corner[1] if len(corner) == 2 else "c"]
        if y is None:
            y = {"t": m["top"] + ch / 2, "b": self.FH - m["bottom"] - ch / 2, "c": self.FH / 2}[corner[0]]
        self.cx, self.cy = float(x), float(y)
        if enter is None:
            enter = "left" if self.cx < self.FW / 2 - 5 else ("right" if self.cx > self.FW / 2 + 5 else "up")
        self.enter, self.exit = enter, exit or enter
        self.impact_t = None if t_stamp is None else t_stamp + 1.0 / fps

    # -- motion tracks ----------------------------------------------------------------------------------
    def _off(self, side, entering=False):
        """Offset that puts the card off screen on `side`. Entering: only ~80% off, so frame 1 already shows an
        edge moving in (no empty first frames); exiting: fully off (ends at peak speed on the last frame)."""
        diag = math.hypot(self.cw, self.ch) / 2 + 80
        if entering:
            hx, hy = 0.3 * self.cw, 0.3 * self.ch
            return {"left": (-(self.cx + hx), 0, -9.0), "right": (self.FW - self.cx + hx, 0, 9.0),
                    "up": (0, -(self.cy + hy), -6.0), "down": (0, self.FH - self.cy + hy, 6.0)}[side]
        return {"left": (-(self.cx + diag), 0, -9.0), "right": (self.FW - self.cx + diag, 0, 9.0),
                "up": (0, -(self.cy + diag), -6.0), "down": (0, self.FH - self.cy + diag, 6.0)}[side]

    def _pose(self, t):
        """-> (dx, dy, d_angle, scale_mul, opacity) or None when off screen."""
        if t < self.t_in: return None
        if self.t_out is not None and t >= self.t_out + self.dur_out: return None
        dx = dy = da = 0.0; sm = 1.0; op = 1.0
        u = (t - self.t_in) / self.dur_in
        if u < 1:
            ox, oy, oa = self._off(self.enter, True); p = float(softLand(u))
            dx, dy, da = ox * (1 - p), oy * (1 - p), oa * (1 - p)
            op = min(1.0, 0.3 + 0.7 * (t - self.t_in) * self.fps / 4)   # 4 f helper, never a fade-in
        # living hold: slow creep (rule 22)
        t_land = self.t_in + self.dur_in
        t_end = self.t_out if self.t_out is not None else t_land + 4.0
        c = float(cruise((t - t_land) / max(0.1, t_end - t_land)))
        da += 0.7 * c; sm *= 1.0 + 0.012 * c
        # stamp impact: card dips and shakes (card only)
        if self.impact_t is not None and t >= self.impact_t:
            kf = (t - self.impact_t) * self.fps
            if kf < 12:
                e = math.exp(-kf / 2.6)
                A = 13 * self.scale * e
                dx += A * math.cos(kf * 2.4); dy += A * 0.7 * math.sin(kf * 1.9 + 0.8)
                da += 1.5 * e * math.sin(kf * 2.1 + 0.4)
            sm *= 1.0 - 0.045 * math.exp(-kf / 2.0)
        if self.t_out is not None and t >= self.t_out:
            ox, oy, oa = self._off(self.exit); p = float(accelExit((t - self.t_out) / self.dur_out))
            dx += ox * p; dy += oy * p; da += oa * p
        return dx, dy, da, sm, op

    def _surface(self, t):
        s = self.base.copy(); P = self.pad
        if self.dynamic: self.dynamic(s, t, P)
        if self.stamp_img is not None and self.t_stamp is not None and t >= self.t_stamp:
            u = (t - self.t_stamp) / self.dur_stamp
            p = float(crashIn(min(u, 1.0)))
            sc = 1.8 + (1.0 - 1.8) * p                     # from 1.8x straight down, presses to ~0.86, relaxes to 1
            al = 0.35 if (t - self.t_stamp) * self.fps < 0.5 else 1.0   # first frame: a ghost high above the card
            im = self.stamp_img
            w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc))
            st = np.asarray(im.resize((w, h), Image.BICUBIC)).astype(np.float32)
            cx = P + self.stamp_at[0] * self.cw; cy = P + self.stamp_at[1] * self.ch
            x0, y0 = int(cx - w / 2), int(cy - h / 2)
            H, W = s.shape[:2]
            fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
            src = st[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
            a = src[..., 3:4] / 255.0 * al
            dst = s[fy0:fy1, fx0:fx1].astype(np.float32)
            rgb = src[..., :3] * a + dst[..., :3] * (1 - a)
            aa = a[..., 0] * 255 + dst[..., 3] * (1 - a[..., 0])
            s[fy0:fy1, fx0:fx1] = np.dstack([rgb, aa]).clip(0, 255).astype(np.uint8)
        return s

    def layer(self, t):
        """-> (PIL RGBA tight image, (x, y) top-left on the frame) or (None, None)."""
        pose = self._pose(t)
        if pose is None: return None, None
        dx, dy, da, sm, op = pose
        s = self._surface(t).astype(np.float32) / 255.0
        s[..., :3] *= s[..., 3:4]                                     # premultiply
        H, W = s.shape[:2]
        ang = self.tilt + da
        M = cv2.getRotationMatrix2D((W / 2, H / 2), -ang, sm)       # PIL/cv2: positive = counter-clockwise
        cos, sin = abs(M[0, 0]), abs(M[0, 1])
        nW, nH = int(H * sin + W * cos) + 2, int(H * cos + W * sin) + 2
        M[0, 2] += nW / 2 - W / 2; M[1, 2] += nH / 2 - H / 2
        out = cv2.warpAffine(s, M, (nW, nH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        # smear along the travel on fast frames (rule 20), measured from the previous frame's pose
        prev = self._pose(t - 1.0 / self.fps)
        if prev is not None:
            vx, vy = dx - prev[0], dy - prev[1]; v = math.hypot(vx, vy)
            if v > 8:
                L = int(min(v * 0.55, 0.15 * self.FW)) | 1
                ker = np.zeros((L, L), np.float32); c = L // 2
                cv2.line(ker, (int(c - vx / v * c), int(c - vy / v * c)), (int(c + vx / v * c), int(c + vy / v * c)),
                         1.0, 1, cv2.LINE_AA)
                out = cv2.filter2D(out, -1, ker / ker.sum())
        if op < 1: out *= op
        al = out[..., 3:4]
        out[..., :3] = np.where(al > 1e-4, out[..., :3] / np.maximum(al, 1e-4), 0)
        ys, xs = np.nonzero(out[..., 3] > 0.003)
        if len(ys) == 0: return None, None
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        im = Image.fromarray((np.clip(out[y0:y1, x0:x1], 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
        # where the card centre lands: surface centre (card is centred in its padded surface)
        cx = self.cx + dx; cy = self.cy + dy
        return im, (int(round(cx - nW / 2 + x0)), int(round(cy - nH / 2 + y0)))

    def frame(self, t):
        full = Image.new("RGBA", (self.FW, self.FH), (0, 0, 0, 0))
        im, xy = self.layer(t)
        if im is None: return full
        x, y = xy; cx0, cy0 = max(0, -x), max(0, -y)
        cx1, cy1 = min(im.width, self.FW - x), min(im.height, self.FH - y)
        if cx0 < cx1 and cy0 < cy1: full.alpha_composite(im.crop((cx0, cy0, cx1, cy1)), (x + cx0, y + cy0))
        return full

    def frames(self, n, fps=30, t0=0.0):
        return [self.frame(t0 + i / fps) for i in range(n)]

    def over(self, fr, t):
        """Composite onto a float32 RGB numpy frame (0..255) in place; returns it."""
        im, xy = self.layer(t)
        if im is None: return fr
        a = np.asarray(im, np.float32) / 255.0
        x, y = xy; h, w = a.shape[:2]; H, W = fr.shape[:2]
        fx0, fy0, fx1, fy1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if fx0 >= fx1 or fy0 >= fy1: return fr
        src = a[fy0 - y:fy1 - y, fx0 - x:fx1 - x]; al = src[..., 3:4]
        fr[fy0:fy1, fx0:fx1] = src[..., :3] * 255.0 * al + fr[fy0:fy1, fx0:fx1] * (1 - al)
        return fr


def _place_kw(kw):
    keys = ("corner", "x", "y", "tilt", "enter", "exit", "t_in", "t_out", "dur_in", "dur_out", "fps", "frame_size",
            "stamp_at")
    return {k: kw[k] for k in keys if k in kw}


# ------------------------------------------------------------------------------------------------ 1. COACH AIR
AIR_NAVY, AIR_SKY, AIR_MUTED = (19, 38, 74, 255), (150, 192, 242, 255), (104, 116, 140, 255)
AIR_PAPER, AIR_LINE = (250, 248, 242, 255), (205, 211, 222, 255)


def boarding_pass(frm="3PT", to="RIM", traveler="LaMelo", package="Extended stay", gate=None, status=None,
                  code=None, stub_note="NON-REFUNDABLE", t_route=None, dur_route=0.9, scale=1.0, stamp_word=None,
                  stamp_colour=RED, t_stamp=None, **kw):
    """COACH AIR boarding pass. The route line draws FROM -> TO with a plane (t_route; default t_in + 0.35 s)."""
    W, pad = 470, 28
    k = scale * SS
    # ---- layout pass (heights depend on wrapped text)
    rows = []
    y = 150
    lab_y = y; code_y = y + 36
    fA, lA, szA = _fit(frm, "black", 74, 38, (W - 2 * pad) / 2 - 8, k, 2)     # long names shrink, then wrap
    fB, lB, szB = _fit(to, "black", 74, 38, (W - 2 * pad) / 2 - 8, k, 2)
    code_h = max(szA * (0.78 + 1.0 * (len(lA) - 1)), szB * (0.78 + 1.0 * (len(lB) - 1)))
    route_y = code_y + code_h + 46
    y = route_y + 40
    for lab, val in (("TRAVELER", traveler), ("PACKAGE", package)):
        if val is None: continue
        f, ln, sz = _fit(val, "bold", 44, 36, W - 2 * pad, k, 2)
        rows.append((y, lab, f, ln, sz * 1.18, pad)); y += 38 + sz * 1.18 * len(ln) + 18
    if gate is not None or status is not None:
        gw = 112
        cols = []
        if gate is not None:
            f, ln, sz = _fit(gate, "bold", 44, 36, gw - 10, k, 1); cols.append((pad, "GATE", f, ln, sz * 1.18))
        if status is not None:
            sx = pad + (gw if gate is not None else 0)
            f, ln, sz = _fit(status, "bold", 44, 34, W - pad - sx, k, 2); cols.append((sx, "STATUS", f, ln, sz * 1.18))
        hmax = max(len(c[3]) * c[4] for c in cols)
        for cx_, lab, f, ln, lh in cols: rows.append((y, lab, f, ln, lh, cx_))
        y += 38 + hmax + 18
    perf_y = y + 8
    stub_y = perf_y + 30
    bar_h = 72
    Hc = stub_y + bar_h + 16 + 34 + 26
    sh = Sheet(W, Hc, scale)
    sh.box(0, 0, W, Hc, fill=AIR_PAPER)
    sh.box(0, 0, W, 124, fill=AIR_NAVY)
    ic = plane_icon(int(sh.u(50)), (255, 214, 10, 255)).rotate(28, resample=Image.BICUBIC)
    sh.im.alpha_composite(ic, (int(sh.u(pad - 4)), int(sh.u(14))))
    sh.text(pad + 62, 16, "COACH AIR", "black", 50, (255, 255, 255, 255), tr=1)
    sh.text(pad + 2, 78, "BOARDING PASS", "bold", 30, AIR_SKY, tr=3.5)
    # FROM / TO
    sh.text(pad, lab_y, "FROM", "bold", 30, AIR_MUTED, tr=2.5)
    sh.text(W - pad, lab_y, "TO", "bold", 30, AIR_MUTED, tr=2.5, align="right")
    top = lambda f, s: f.getbbox(s)[1] / k
    sh.lines(pad, code_y - top(fA, lA[0]), lA, fA, AIR_NAVY, szA)
    sh.lines(W - pad, code_y - top(fB, lB[0]), lB, fB, AIR_NAVY, szB, align="right")
    # route: dotted path (static); the travelled part + plane are drawn per frame
    rx0, rx1, bulge = pad + 9, W - pad - 9, 16
    def rpt(q):
        return rx0 + (rx1 - rx0) * q, route_y - bulge * math.sin(math.pi * q)
    for i in range(0, 41):
        qx, qy = rpt(i / 40); sh.ellipse(qx, qy, 2.4, fill=AIR_LINE)
    sh.ellipse(rx0, route_y, 8, fill=AIR_NAVY)
    sh.ellipse(rx1, route_y, 8, fill=AIR_PAPER, outline=AIR_NAVY, width=3.5)
    sh.line([(pad, route_y + 30), (W - pad, route_y + 30)], AIR_LINE, 2)
    for ry, lab, f, ln, lh, x0 in rows:
        sh.text(x0, ry, lab, "bold", 30, AIR_MUTED, tr=2.5)
        sh.lines(x0, ry + 36 - f.getbbox("Ag")[1] / k, ln, f, AIR_NAVY, lh)
    # perforation + stub
    for xx in np.arange(pad, W - pad + 1, 15): sh.ellipse(xx, perf_y, 2.6, fill=AIR_LINE)
    code = code or "UA-" + str(zlib.crc32((frm + to + str(traveler)).encode()) % 9000 + 1000)
    barcode(sh, pad, stub_y, W - pad, stub_y + bar_h, code + str(traveler), AIR_NAVY)
    base_y = (stub_y + bar_h + 14 + 30 * 0.73) * k
    fc = font("bold", 30 * k); sh.d.text((pad * k, base_y), code, font=fc, fill=AIR_MUTED, anchor="ls")
    if stub_note:
        f, ln, sz = _fit(stub_note, "bold", 30, 24, W - 2 * pad - fc.getlength(code) / k - 18, k, 1)
        sh.d.text(((W - pad) * k, base_y), ln[0], font=f, fill=AIR_MUTED, anchor="rs")
    _apply_mask(sh, _paper_mask(sh, 22, notches=[(perf_y, 17)]))
    card = _texture(sh.final(), 3.0, seed=11)

    # ---- per-frame route + plane
    t_in = kw.get("t_in", 0.2)
    tr0 = t_in + 0.35 if t_route is None else t_route
    plane = plane_icon(int(46 * scale), AIR_NAVY, outline=AIR_PAPER)
    S = scale; P0 = None
    def dyn(s, t, P):
        q = float(softInOut((t - tr0) / dur_route)) if t > tr0 else 0.0
        if q <= 0: return
        pts = np.array([rpt(i / 60 * q) for i in range(61)]) * S + P
        cv2.polylines(s, [np.round(pts * 16).astype(np.int32)], False, AIR_NAVY, max(2, int(round(4.5 * S))),
                      cv2.LINE_AA, shift=4)
        if q >= 0.999:   # arrival: destination dot fills, with an oversize ring that lands (softLand)
            ua = (t - tr0 - dur_route) * 30 / 6
            r = 8 * S * (1 + 0.9 * (1 - float(softLand(min(1, ua)))))
            c = tuple(int(v) for v in np.array(rpt(1.0)) * S + P)
            cv2.circle(s, c, int(round(8 * S)), AIR_NAVY, -1, cv2.LINE_AA)
            if ua < 1: cv2.circle(s, c, int(round(r)), AIR_NAVY, max(1, int(3 * S)), cv2.LINE_AA)
        else:
            (x0_, y0_), (x1_, y1_) = rpt(max(0, q - 0.01)), rpt(min(1, q + 0.01))
            ang = math.degrees(math.atan2(y1_ - y0_, x1_ - x0_))
            pl = plane.rotate(-ang, resample=Image.BICUBIC, expand=True)
            hx, hy = np.array(rpt(q)) * S + P
            pa = np.asarray(pl, np.float32)
            x0, y0 = int(hx - pl.width / 2), int(hy - pl.height / 2)
            reg = s[y0:y0 + pl.height, x0:x0 + pl.width].astype(np.float32)
            a = pa[..., 3:4] / 255
            reg[..., :3] = pa[..., :3] * a + reg[..., :3] * (1 - a)
            reg[..., 3] = np.maximum(reg[..., 3], pa[..., 3])
            s[y0:y0 + pl.height, x0:x0 + pl.width] = reg.astype(np.uint8)
    st = stamp(stamp_word, stamp_colour, width=W * 0.78 * scale, angle=9) if stamp_word else None
    kw.setdefault("stamp_at", (0.5, (lab_y + 160) / Hc))
    return DocCard(card, scale=scale, dynamic=dyn, stamp_img=st,
                   t_stamp=t_stamp if stamp_word else None, **_place_kw(kw))


# ------------------------------------------------------------------------------------------------ 2. COACH EXPRESS
EX_INK, EX_PAPER, EX_ORANGE, EX_MUTED = (20, 20, 22, 255), (252, 252, 249, 255), (240, 116, 22, 255), (96, 96, 100, 255)


def shipping_label(item="Two points", delivery="Unsuccessful", reason="No pump fake", banner="RETURN TO SENDER",
                   tracking=None, route_letter="R", scale=1.0, stamp_word="RETURNED", stamp_colour=RED, t_stamp=None,
                   **kw):
    """COACH EXPRESS courier label. stamp_word slams in at t_stamp (default t_in + 0.9 s; None word = no stamp)."""
    W, m, pad = 470, 12, 30
    k = scale * SS
    rows = []; y = m + 124 + 62 + 18
    for lab, val in (("ITEM", item), ("DELIVERY", delivery), ("REASON", reason)):
        if val is None: continue
        f, ln, sz = _fit(val, "xbold", 46, 36, W - 2 * pad, k, 2)
        rows.append((y, lab, f, ln, sz * 1.16)); y += 36 + sz * 1.16 * len(ln) + 22
    fields_top, fields_bot = m + 124 + 62, y
    bar_y = y + 18; bar_h = 84
    Hc = bar_y + bar_h + 14 + 34 + 22 + m
    sh = Sheet(W, Hc, scale)
    sh.box(0, 0, W, Hc, fill=EX_PAPER)
    sh.box(m, m, W - m, Hc - m, outline=EX_INK, width=5, r=8)
    # header: speed bars + wordmark, routing letter box
    for i, (bx, bw) in enumerate(((m + 16, 34), (m + 26, 26), (m + 36, 18))):
        by = m + 34 + i * 18; sh.box(bx, by, bx + bw, by + 9, fill=EX_ORANGE, r=4.5)
    sh.text(m + 62, m + 22, "COACH", "black", 44, EX_INK, tr=1)
    sh.text(m + 62, m + 68, "EXPRESS", "black", 44, EX_ORANGE, tr=1)
    bx1 = W - m - 18; bx0 = bx1 - 96
    sh.box(bx0, m + 14, bx1, m + 110, fill=EX_INK, r=6)
    f = font("black", 76 * k); tb = f.getbbox(route_letter)
    sh.d.text(((bx0 + bx1) / 2 * k - (tb[0] + tb[2]) / 2, (m + 62) * k - (tb[1] + tb[3]) / 2), route_letter, font=f,
              fill=(255, 255, 255, 255))
    sh.box(m, m + 124, W - m, m + 124 + 62, fill=EX_INK)
    fb, lb, szb = _fit(banner, "black", 32, 24, W - 2 * pad, k, 1)
    sh.lines(W / 2 - fb.getlength(lb[0]) / k / 2, m + 124 + 31 - (fb.getbbox(lb[0])[1] + fb.getbbox(lb[0])[3]) / 2 / k,
             lb, fb, EX_PAPER, szb)
    for i, (ry, lab, f, ln, lh) in enumerate(rows):
        if i: sh.line([(m, ry - 12), (W - m, ry - 12)], EX_INK, 3)
        sh.text(pad, ry, lab, "bold", 30, EX_MUTED, tr=2.5)
        sh.lines(pad, ry + 36 - f.getbbox("Ag")[1] / k, ln, f, EX_INK, lh)
    sh.line([(m, bar_y - 12), (W - m, bar_y - 12)], EX_INK, 5)
    tracking = tracking or "UX " + str(zlib.crc32((str(item) + str(reason)).encode()) % 90000000 + 10000000)[:4] + \
        " " + str(zlib.crc32(str(delivery).encode()) % 9000 + 1000) + " RTS"
    barcode(sh, pad, bar_y + 4, W - pad, bar_y + bar_h, tracking, EX_INK)
    sh.text(W / 2, bar_y + bar_h + 12, tracking, "bold", 30, EX_INK, tr=3, align="center")
    _apply_mask(sh, _paper_mask(sh, 10))
    card = _texture(sh.final(), 2.5, seed=21)
    t_in = kw.get("t_in", 0.2)
    st = stamp(stamp_word, stamp_colour, width=W * 0.86 * scale, angle=-13) if stamp_word else None
    kw.setdefault("stamp_at", (0.52, (fields_top + fields_bot) / 2 / Hc + 0.06))
    return DocCard(card, scale=scale, stamp_img=st,
                   t_stamp=(t_in + 0.9 if t_stamp is None else t_stamp) if stamp_word else None, **_place_kw(kw))


# ------------------------------------------------------------------------------------------------ 3. ANKLE INSURANCE
IN_TEAL, IN_INK, IN_MUTED = (0, 122, 104, 255), (24, 30, 36, 255), (108, 114, 120, 255)
IN_PAPER, IN_RULE, IN_BOARD = (252, 251, 246, 255), (196, 212, 232, 255), (156, 104, 58, 255)


def _shield(sh, x, y, s, fill, mark=(255, 255, 255, 255)):
    pts = [(x, y), (x + s, y), (x + s, y + s * 0.55), (x + s / 2, y + s * 1.12), (x, y + s * 0.55)]
    sh.poly(pts, fill)
    sh.line([(x + s * 0.25, y + s * 0.5), (x + s * 0.44, y + s * 0.7), (x + s * 0.77, y + s * 0.28)], mark, s * 0.13)


def claim_form(incident="Crossover", excuse='"I slipped."', evidence="Replay available", note=None,
               claim_no="A-001", scale=1.0, stamp_word="CLAIM\nDENIED", stamp_colour=RED, t_stamp=None, **kw):
    """COACH ANKLE INSURANCE claim form on a clipboard. Values look filled in with a ballpoint (blue, italic)."""
    W, bm, pad = 480, 22, 24          # board margin, paper padding
    k = scale * SS
    px0, px1 = bm, W - bm
    py0 = 64
    y = py0 + 40 + 42 + 50 + 44 + 20
    rows = []
    for lab, val in (("INCIDENT", incident), ("CLAIMANT'S EXCUSE", excuse), ("EVIDENCE", evidence)):
        if val is None: continue
        f, ln, sz = _fit(val, "semi_it", 44, 36, px1 - px0 - 2 * pad, k, 2)
        rows.append((y, lab, f, ln, sz * 1.2)); y += 36 + sz * 1.2 * len(ln) + 22
    fields_top, fields_bot = rows[0][0] if rows else y, y
    if note:
        fn, lnn, szn = _fit(note, "bold", 30, 28, px1 - px0 - 2 * pad, k, 2)
        note_y = y + 6; y = note_y + szn * 1.2 * len(lnn) + 10
    py1 = y + 18
    Hc = py1 + bm + 6
    sh = Sheet(W, Hc, scale)
    sh.box(0, 0, W, Hc, fill=IN_BOARD, r=26)
    sh.box(px0, py0, px1, py1, fill=IN_PAPER, r=6)
    # paper header
    x = px0 + pad; yy = py0 + 38
    _shield(sh, x, yy + 2, 30, IN_TEAL)
    sh.text(x + 42, yy, "COACH", "black", 32, IN_TEAL, tr=4)
    fh, lh_, szh = _fit("ANKLE INSURANCE", "black", 42, 30, px1 - px0 - 2 * pad, k, 1)
    sh.lines(x, yy + 44 - fh.getbbox("A")[1] / k, lh_, fh, IN_INK, szh)
    fc, lc, szc = _fit(f"CLAIM FORM · No. {claim_no}", "bold", 30, 26, px1 - px0 - 2 * pad, k, 1)
    sh.lines(x, yy + 44 + 52 - fc.getbbox("A")[1] / k, lc, fc, IN_MUTED, szc)
    sh.line([(px0 + pad, yy + 44 + 52 + 46), (px1 - pad, yy + 44 + 52 + 46)], IN_TEAL, 4)
    for ry, lab, f, ln, lh in rows:
        sh.text(x, ry, lab, "bold", 30, IN_MUTED, tr=2)
        for i in range(len(ln)):
            ly = ry + 36 + lh * (i + 1) - 4
            sh.line([(x, ly), (px1 - pad, ly)], IN_RULE, 2.5)
        sh.lines(x + 4, ry + 36 - f.getbbox("Ag")[1] / k + 2, ln, f, BLUE_INK + (255,), lh)
    if note:
        sh.lines(x, note_y - fn.getbbox("A")[1] / k, lnn, fn, IN_MUTED, szn * 1.2)
    # clip: steel plate + lever + rivets, sits on the paper's top edge
    cx = W / 2; cw = 210
    sh.box(cx - cw / 2, 10, cx + cw / 2, 88, fill=(120, 126, 136, 255), r=14)
    sh.box(cx - cw / 2 + 5, 13, cx + cw / 2 - 5, 82, fill=(196, 202, 210, 255), r=11)
    sh.box(cx - cw / 2 + 5, 13, cx + cw / 2 - 5, 40, fill=(226, 230, 236, 255), r=11)
    sh.box(cx - 46, 24, cx + 46, 46, fill=(88, 92, 100, 255), r=11)
    for rx in (cx - cw / 2 + 26, cx + cw / 2 - 26): sh.ellipse(rx, 64, 7, fill=(130, 136, 146, 255))
    _apply_mask(sh, _paper_mask(sh, 26))
    card = _texture(sh.final(), 2.6, seed=31)
    # the board gets wood-ish streaks; paper keeps its fine grain (mask by colour distance)
    a = np.asarray(card).astype(np.float32)
    wood = np.asarray(_texture(card, 3.0, seed=32, streak=True)).astype(np.float32)
    isb = (np.abs(a[..., :3] - np.array(IN_BOARD[:3], np.float32)).sum(-1) < 40)[..., None]
    card = Image.fromarray(np.where(isb, wood, a).astype(np.uint8), "RGBA")
    t_in = kw.get("t_in", 0.2)
    st = stamp(stamp_word, stamp_colour, width=(px1 - px0) * 0.80 * scale, angle=-11) if stamp_word else None
    kw.setdefault("stamp_at", (0.53, (fields_top + 2 * fields_bot) / 3 / Hc + 0.02))
    return DocCard(card, scale=scale, stamp_img=st,
                   t_stamp=(t_in + 0.9 if t_stamp is None else t_stamp) if stamp_word else None, **_place_kw(kw))


# ------------------------------------------------------------------------------------------------ 4. ACCOUNTS RECEIVABLE
RC_PAPER, RC_INK, RC_MUTED, RC_RULE = (249, 247, 240, 255), (22, 22, 26, 255), (110, 110, 116, 255), (150, 150, 156, 255)
HILITE = (255, 214, 10, 235)


def _torn_mask(sh, tooth=22, depth=10):
    """Thermal-paper mask: zig-zag torn edges top and bottom (SS res)."""
    m = Image.new("L", sh.im.size, 0); d = ImageDraw.Draw(m); k = sh.k; w, h = sh.w, sh.h
    pts = []
    for x in np.arange(0, w + 0.01, tooth): pts += [(x, depth), (min(w, x + tooth / 2), 0)]
    pts += [(w, depth), (w, h - depth)]
    for x in np.arange(w, -0.01, -tooth): pts += [(x, h - depth), (max(0, x - tooth / 2), h)]
    pts += [(0, h - depth)]
    d.polygon([(x * k, y * k) for x, y in pts], fill=255)
    return m


def receipt(date="NOV 20, 2022", bill_to="LeBron James", items=(("Shooting lesson", "1x"),),
            total=("PAID", "$0.00"), note="@coachhandle · 1.0M views", doc_no="INVOICE No. 0023",
            business="ACCOUNTS RECEIVABLE", t_highlight=None, dur_highlight=0.33, scale=1.0, stamp_word="UNPAID",
            stamp_colour=RED, t_stamp=None, **kw):
    """COACH ACCOUNTS RECEIVABLE thermal receipt / invoice. total=None leaves an empty row for a BIG stamp. The DATE is the hero (big) and gets a yellow highlighter
    swipe at t_highlight (default t_in + 0.45 s); stamp_word (default UNPAID) slams at t_stamp (default t_in + 1.1 s).
    Use a REAL date (the archive post date): the joke is the date, the honesty is that it is true."""
    W, pad = 440, 30
    k = scale * SS

    def dashed(sh, y):
        for xx in np.arange(pad, W - pad, 16): sh.line([(xx, y), (xx + 8, y)], RC_RULE, 2.5)

    # ---- layout
    y = 34; L = {}
    L["head"] = y; y += 62
    L["biz"] = y; y += 40
    L["rule1"] = y; y += 22
    L["doc"] = y; y += 42
    L["rule2"] = y; y += 26
    L["date_lab"] = y; y += 44
    fD, lD, szD = _fit(date, "black", 70, 40, W - 2 * pad - 16, k, 1)
    L["date"] = y; L["date_h"] = szD * 0.98; y += szD * 0.98 + 30
    rows = []
    if bill_to is not None:
        f, ln, sz = _fit(bill_to, "xbold", 40, 30, W - 2 * pad, k, 2)
        L["bill_lab"] = y; y += 32; rows.append((y, f, ln, sz * 1.15)); y += sz * 1.15 * len(ln) + 16
    L["rule3"] = y; y += 22
    item_rows = []
    for desc, qty in items:
        fq = font("mono", 28 * k); qw = fq.getlength(qty) / k
        f, ln, sz = _fit(desc, "mono", 28, 22, W - 2 * pad - qw - 14, k, 2)
        item_rows.append((y, f, ln, sz * 1.25, qty)); y += sz * 1.25 * len(ln) + 10
    L["rule4"] = y + 4; y += 28
    if total is not None:
        L["total"] = y; ft, lt, szt = _fit(total[1], "black", 36, 26, W - 2 * pad - 140, k, 1); y += 74
    else:
        L["total"] = y; y += 118                       # empty zone: the stamp gets the whole row (bigger, readable)
    L["bar"] = y; y += 64 + 12
    L["note"] = y; y += 30 + 26
    Hc = y

    def draw(hl):
        sh = Sheet(W, Hc, scale)
        sh.box(0, 0, W, Hc, fill=RC_PAPER)
        sh.text(W / 2, L["head"], "COACH", "black", 58, RC_INK, tr=6, align="center")
        fb, lb, szb = _fit(business, "bold", 25, 18, W - 2 * pad, k, 1)
        sh.text(W / 2, L["biz"], lb[0], "bold", szb, RC_MUTED, tr=2.5, align="center")
        dashed(sh, L["rule1"])
        sh.text(W / 2, L["doc"], doc_no, "mono", 26, RC_INK, align="center")
        dashed(sh, L["rule2"])
        sh.text(pad, L["date_lab"], "DATE", "mono", 24, RC_MUTED)
        if hl:
            sh.box(pad - 8, L["date"] - 10, W - pad + 8, L["date"] + L["date_h"] + 10, fill=HILITE, r=8)
        tw = fD.getlength(lD[0]) / k
        sh.lines(W / 2 - tw / 2, L["date"] - fD.getbbox(lD[0])[1] / k, lD, fD, RC_INK, szD)
        if bill_to is not None:
            sh.text(pad, L["bill_lab"], "BILL TO", "mono", 24, RC_MUTED)
            for ry, f, ln, lh in rows: sh.lines(pad, ry - f.getbbox("Ag")[1] / k, ln, f, RC_INK, lh)
        dashed(sh, L["rule3"])
        for ry, f, ln, lh, qty in item_rows:
            sh.lines(pad, ry - f.getbbox("Ag")[1] / k, ln, f, RC_INK, lh)
            sh.text(W - pad, ry - font("mono", 28 * k).getbbox("Ag")[1] / k, qty, "mono", 28, RC_INK, align="right")
        dashed(sh, L["rule4"])
        if total is not None:
            sh.text(pad, L["total"], total[0], "black", 34, RC_INK, tr=1)
            sh.text(W - pad, L["total"], lt[0], "black", szt, RC_INK, tr=1, align="right")
        barcode(sh, pad + 20, L["bar"], W - pad - 20, L["bar"] + 64, doc_no + date, RC_INK)
        if note:
            fn, ln_, szn = _fit(note, "mono", 22, 16, W - 2 * pad, k, 1)
            sh.lines(W / 2 - fn.getlength(ln_[0]) / k / 2, L["note"], ln_, fn, RC_MUTED, szn)
        _apply_mask(sh, _torn_mask(sh))
        return _texture(sh.final(), 2.2, seed=41)

    card, card_hl = draw(False), draw(True)
    t_in = kw.get("t_in", 0.2)
    th = t_in + 0.45 if t_highlight is None else t_highlight
    cw, ch = card.size
    padp = int(0.42 * max(cw, ch)) + int(40 * scale)            # same pad as DocCard -> same surface coordinates
    hl_s = np.asarray(_with_shadow(card_hl, scale, padp))
    y0 = int(padp + (L["date"] - 12) * scale); y1 = int(padp + (L["date"] + L["date_h"] + 12) * scale)
    x0 = int(padp + (pad - 10) * scale); x1 = int(padp + (W - pad + 10) * scale)

    def dyn(s, t, P):   # highlighter swipe left -> right under the date (the pen reveals the highlighted copy)
        q = float(softLand((t - th) / dur_highlight)) if t > th else 0.0
        if q <= 0: return
        xe = int(x0 + (x1 - x0) * min(1.0, q))
        s[y0:y1, x0:xe] = hl_s[y0:y1, x0:xe]

    if total is None:     # big stamp in its own row
        st = stamp(stamp_word, stamp_colour, width=W * 0.80 * scale, angle=-8) if stamp_word else None
        kw.setdefault("stamp_at", (0.5, (L["total"] + 50) / Hc))
    else:                 # over the barcode: date, items and total stay readable
        st = stamp(stamp_word, stamp_colour, width=W * 0.64 * scale, angle=-8) if stamp_word else None
        kw.setdefault("stamp_at", (0.52, (L["bar"] + 30) / Hc))
    return DocCard(card, scale=scale, dynamic=dyn, stamp_img=st,
                   t_stamp=(t_in + 1.1 if t_stamp is None else t_stamp) if stamp_word else None, **_place_kw(kw))


TEMPLATES = {"boarding_pass": boarding_pass, "shipping_label": shipping_label, "claim_form": claim_form,
             "receipt": receipt}


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] != "stills": print(__doc__); sys.exit(1)
    out = a[1]; os.makedirs(out, exist_ok=True)
    cards = [boarding_pass(gate="1", status="Breakfast included", t_route=0.0, dur_route=0.5, t_in=0),
             shipping_label(t_in=0, t_stamp=0.5), claim_form(t_in=0, t_stamp=0.5),
             receipt(t_in=0, t_highlight=0.2, t_stamp=0.6)]
    for name, c in zip(("boarding_pass", "shipping_label", "claim_form", "receipt"), cards):
        bg = Image.new("RGBA", (FW, FH), (90, 130, 190, 255)); bg.alpha_composite(c.frame(1.5))
        bg.convert("RGB").save(os.path.join(out, f"still_{name}.jpg"), quality=92)
    for w, col in (("RETURNED", RED), ("CLAIM\nDENIED", RED), ("DELIVERED ✓", GREEN)):
        s = stamp(w, col, size=90); bg = Image.new("RGBA", (s.width + 40, s.height + 40), (250, 248, 242, 255))
        bg.alpha_composite(s, (20, 20)); bg.convert("RGB").save(os.path.join(out, "stamp_" + w.split()[0].split("\n")[0] + ".jpg"))
    print("stills ->", out)
