"""ink_kit.py: the Coach Universe comic-INK look, drawn in code, for VFX that must NOT look like editing templates.

One visual language with the loved ink prop kit (assets/props_ink, research/assets/gpt-refs/INK_*_LOVED.webp):
thick black brush outline that wobbles a little, flat fills (yellow #FFD21F, cream, red, black), one soft shadow,
hand-lettered bold caps (Bangers / Anton), inked action ticks. Everything here is our own drawing (no game/brand UI).

    from ink_kit import BoneBar, SheriffBadge, Chalk, ticks_layer
    bar = BoneBar(hits=[(3.60, 0.45), (3.97, 0.85), (4.23, 1.0)], t_in=3.20, snap_t=4.23)   # damage fraction per hit time
    im, (x, y) = bar.layer(t, cx, cy)        # PIL RGBA + top-left, or (None, None)
    badge = SheriffBadge("ANKLE ASSASSIN", t_in=9.36, t_out=10.25)
    chalk = Chalk(mask01, t0=5.0, dur=0.45)  # outline drawn on from the head, clockwise
All times are timeline seconds; every object has arrival -> reaction -> exit.
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = "/path/to/sick-editing/scripts/vfx/fonts"
BANGERS = f"{FONTS}/Bangers-Regular.ttf"
ANTON = f"{FONTS}/Anton-Regular.ttf"
INK = (17, 14, 20)
YEL = (255, 210, 31)
YEL_D = (222, 160, 0)
CREAM = (255, 244, 220)
RED = (232, 32, 42)
WHITE = (255, 255, 255)
FPS = 30


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def back_out(x, s=2.2):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1


def _noise1(n, seed, smooth=6):
    rng = np.random.default_rng(seed); v = rng.normal(0, 1, n + 2 * smooth)
    k = np.hanning(2 * smooth + 1); k /= k.sum()
    return np.convolve(v, k, mode="same")[smooth:smooth + n]


def wobble_mask(m, amp=2.5, seed=1, scale=40):
    """Hand-drawn wobble: displace a binary/soft mask (float 0..1) with a smooth low-frequency field."""
    h, w = m.shape
    rng = np.random.default_rng(seed)
    gh, gw = max(2, h // scale + 2), max(2, w // scale + 2)
    dx = cv2.resize(rng.normal(0, amp, (gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    dy = cv2.resize(rng.normal(0, amp, (gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(m.astype(np.float32), gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def ink_compose(layers, size, stroke=9, shadow=(10, 14, 0.42), seed=3, wob=2.2, pad=0):
    """layers: list of (mask float HxW 0..1, rgb) drawn bottom->top INSIDE one inked silhouette (union of masks).
    Returns RGBA uint8 array: soft shadow + black brush outline (wobbly, slightly uneven width) + flat fills."""
    h, w = size
    union = np.zeros((h, w), np.float32)
    for m, _ in layers: union = np.maximum(union, m)
    wu = wobble_mask(union, wob, seed)
    k = 2 * stroke + 1
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    outl = cv2.dilate(wu, ker)
    # uneven pen pressure: a second, thinner dilation in places
    rng = np.random.default_rng(seed + 7)
    press = cv2.resize(rng.uniform(0.0, 1.0, (max(2, h // 60), max(2, w // 60))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    thin = cv2.dilate(wu, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, k - 6), max(3, k - 6))))
    outl = np.where(press > 0.62, thin, outl)
    outl = cv2.GaussianBlur(outl, (0, 0), 0.8)
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    if shadow:
        ox, oy, sa = shadow
        sh = np.zeros_like(outl); sh[oy:, ox:] = outl[:h - oy, :w - ox]
        sh = cv2.GaussianBlur(sh, (0, 0), 7) * sa
        a = sh.copy()
    rgb = rgb * (1 - outl[..., None]) + np.array(INK, np.float32) * outl[..., None]
    a = outl + a * (1 - outl)
    for m, col in layers:
        mm = cv2.GaussianBlur(wobble_mask(m, wob, seed), (0, 0), 0.7)
        rgb = rgb * (1 - mm[..., None]) + np.array(col, np.float32) * mm[..., None]
    return np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8)


def text_mask(txt, font, size, canvas, xy, anchor="mm", tilt=0.0):
    im = Image.new("L", canvas, 0); d = ImageDraw.Draw(im)
    d.text(xy, txt, font=ImageFont.truetype(font, size), fill=255, anchor=anchor)
    if tilt: im = im.rotate(tilt, center=xy, resample=Image.BICUBIC)
    return np.asarray(im, np.float32) / 255


def inked_text(txt, size, fill=WHITE, font=BANGERS, stroke=None, tilt=0.0, shadow=True, seed=5):
    """Hand-lettered word: flat fill, wobbly black ink outline, soft shadow. -> PIL RGBA (tight)."""
    f = ImageFont.truetype(font, size)
    bb = f.getbbox(txt); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    stroke = stroke or max(5, size // 9)
    pad = stroke * 3 + 24
    W, H = tw + 2 * pad, th + 2 * pad
    m = text_mask(txt, font, size, (W, H), (W / 2, H / 2), tilt=tilt)
    arr = ink_compose([(m, fill)], (H, W), stroke=stroke, shadow=(6, 9, 0.45) if shadow else None, seed=seed, wob=1.2)
    im = Image.fromarray(arr, "RGBA")
    return im.crop(im.getbbox())


def ticks_layer(size, n=9, r0=0.62, r1=0.98, width=22, seed=4, phase=1.0, gap_dir=None):
    """Inked action ticks (tapered black strokes radiating), like the kit's CLACK!/burst. phase 0..1 = grow."""
    W, H = size; cx, cy = W / 2, H / 2; R = min(W, H) / 2
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for i in range(n):
        ang = (i / n) * 2 * math.pi + rng.uniform(-0.18, 0.18)
        if gap_dir is not None and abs(math.atan2(math.sin(ang - gap_dir), math.cos(ang - gap_dir))) < 0.5: continue
        a0 = R * (r0 + rng.uniform(-0.05, 0.05)); a1 = R * (r1 + rng.uniform(-0.08, 0.02))
        a1 = a0 + (a1 - a0) * clamp(phase)
        wd = width * rng.uniform(0.7, 1.1)
        ca, sa = math.cos(ang), math.sin(ang); px, py = -sa, ca
        p0 = (cx + ca * a0, cy + sa * a0); p1 = (cx + ca * a1, cy + sa * a1)
        poly = [(p0[0] + px * 2, p0[1] + py * 2), (p1[0] + px * wd / 2, p1[1] + py * wd / 2),
                (p1[0] + ca * wd * 0.4, p1[1] + sa * wd * 0.4), (p1[0] - px * wd / 2, p1[1] - py * wd / 2), (p0[0] - px * 2, p0[1] - py * 2)]
        d.polygon(poly, fill=INK + (255,))
    return im


def alpha_mul(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a)))); return im


# ======================================================================================= the ANKLES bone bar
class BoneBar:
    """Johnson's ankles as an inked cartoon BONE that is also the damage bar: the yellow fill drains in chunks on the
    real stumble frames (white flash -> red chip -> drain, fighting-game style), cracks appear at each hit, and at 0 %
    the bone SNAPS in two and the halves fall away. Label ANKLES + a live percentage.
      hits   [(t, damage_total_after_hit 0..1), ...]   snap_t: time of the snap (usually the last hit)"""
    BW, BH = 470, 128          # bone size (px) at scale 1

    def __init__(self, hits, t_in, snap_t, scale=1.0, seed=11, label="ANKLES"):
        self.hits, self.t_in, self.snap_t, self.k, self.seed, self.label = hits, t_in, snap_t, scale, seed, label
        self.pad = 40
        W, H = self.BW + 2 * self.pad, self.BH + 2 * self.pad
        self.size = (W, H)
        self._shape = self._bone_mask(W, H)
        self._lab = inked_text(label, 74, WHITE, BANGERS, tilt=3, seed=seed)
        self._num = {}
        self._cache = {}

    def _bone_mask(self, W, H):
        im = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(im)
        p = self.pad * 2; bw, bh = self.BW * 2, self.BH * 2
        cy = p + bh / 2; r = bh * 0.27; sh = bh * 0.36
        x0, x1 = p + r * 1.15, p + bw - r * 1.15
        d.rectangle((x0, cy - sh / 2, x1, cy + sh / 2), fill=255)
        for x in (x0, x1):
            for s in (-1, 1): d.ellipse((x - r, cy + s * r * 0.82 - r, x + r, cy + s * r * 0.82 + r), fill=255)
        # soft neck so the knobs flow into the shaft
        for x, s in ((x0, 1), (x1, -1)):
            d.ellipse((x + s * r * 0.2 - r * 0.9, cy - r * 0.9, x + s * r * 0.2 + r * 0.9, cy + r * 0.9), fill=255)
        im = im.resize((W, H), Image.LANCZOS)
        return np.asarray(im, np.float32) / 255

    def health(self, t):
        """(shown_fill 0..1, chip_from 0..1 or None, flash 0..1, n_cracks)"""
        dmg, prev, t_hit, n = 0.0, 0.0, None, 0
        for th, d in self.hits:
            if t >= th: prev, dmg, t_hit, n = dmg, d, th, n + 1
        fill = 1 - dmg
        chip = None; flash = 0.0
        if t_hit is not None:
            age = t - t_hit
            if age < 2 / FPS: flash = 1.0
            if age < 0.30:   # red chip shrinks from the old level to the new one
                u = ease_in(clamp((age - 0.10) / 0.20)); chip = (1 - prev) + ((1 - dmg) - (1 - prev)) * u
        return fill, chip, flash, n

    def pct(self, t):
        fill, _, _, _ = self.health(t)
        return int(round(100 * fill))

    def _bar_rgba(self, t):
        W, H = self.size
        fill, chip, flash, ncr = self.health(t)
        m = self._shape
        xs = np.arange(W, dtype=np.float32)[None, :]
        left, right = self.pad + 6, self.pad + self.BW - 6
        xf = left + (right - left) * fill
        low = fill < 0.34
        col = RED if low else YEL
        fillm = m * (xs <= xf)
        layers = [(m, CREAM)]
        if chip is not None:
            xc = left + (right - left) * chip
            layers.append((m * ((xs > xf) & (xs <= xc)), WHITE if flash > 0 else RED))
        layers.append((fillm, WHITE if flash > 0 else col))
        arr = ink_compose(layers, (H, W), stroke=8, shadow=(9, 12, 0.40), seed=self.seed, wob=1.6)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        # highlight stroke (cel shine) on the upper shaft
        cy = self.pad + self.BH / 2
        d.line([(self.pad + 70, cy - 15), (self.pad + self.BW * 0.55, cy - 15)], fill=(255, 255, 255, 150), width=5)
        # cracks at the hit positions (black zigzags across the shaft)
        rng = np.random.default_rng(self.seed + 3)
        for i in range(ncr):
            d_after = self.hits[i][1]
            x = left + (right - left) * (1 - d_after) + 10 + rng.uniform(-12, 12)
            x = min(max(x, self.pad + 90), self.pad + self.BW - 90)
            pts = []; y = cy - self.BH * 0.20
            for j in range(5):
                pts.append((x + (9 if j % 2 else -9) + rng.uniform(-3, 3), y)); y += self.BH * 0.4 / 4
            d.line(pts, fill=INK + (255,), width=6, joint="curve")
        return im

    def _num_img(self, p, red):
        key = (p, red)
        if key not in self._num:
            self._num[key] = inked_text(f"{p}%", 70, RED if red else YEL, BANGERS, tilt=-3, seed=self.seed + 1)
        return self._num[key]

    def layer(self, t, cx, cy):
        """-> (PIL RGBA, (x, y) top-left) for the whole widget centred at (cx, cy), or (None, None)."""
        if t < self.t_in: return None, None
        age = t - self.t_in
        k = self.k
        # arrival: drop in from above with squash (0.22 s)
        u = clamp(age / 0.22)
        dy_in = -140 * (1 - ease_out(u))
        sq = 1.0
        if 0.6 < u < 1.0: sq = 1 + 0.10 * math.sin((u - 0.6) / 0.4 * math.pi)
        a_in = clamp(age / (3 / FPS))
        CW, CH = 760, 520
        canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        ox, oy = CW / 2, CH / 2 + 40
        snapping = t >= self.snap_t
        if not snapping:
            key = ("bar", self.health(t))
            bar = self._cache.get(key)
            if bar is None:
                bar = self._bar_rgba(t)
                if len(self._cache) > 40: self._cache.clear()
                self._cache[key] = bar
            # impact shake on each hit
            shx = shy = 0.0
            for th, _ in self.hits:
                a2 = t - th
                if 0 <= a2 < 0.25: shx += 9 * math.sin(a2 * 95) * (1 - a2 / 0.25); shy += 6 * math.cos(a2 * 71) * (1 - a2 / 0.25)
            b = bar.resize((int(bar.width * sq), int(bar.height / sq)), Image.BICUBIC) if sq != 1 else bar
            canvas.alpha_composite(b, (int(ox - b.width / 2 + shx), int(oy - b.height / 2 + shy)))
            lab = self._lab
            canvas.alpha_composite(lab, (int(ox - self.BW / 2 - 6 + shx), int(oy - self.BH / 2 - lab.height + 22 + shy)))
            p = self.pct(t); num = self._num_img(p, p < 34)
            pop = 1.0
            for th, _ in self.hits:
                a2 = t - th
                if 0 <= a2 < 0.18: pop = 1 + 0.35 * (1 - a2 / 0.18)
            n2 = num.resize((int(num.width * pop), int(num.height * pop)), Image.BICUBIC) if pop != 1 else num
            canvas.alpha_composite(n2, (int(ox + self.BW / 2 - n2.width + 8 + shx), int(oy - self.BH / 2 - n2.height + 26 + shy - (pop - 1) * 20)))
        else:
            # SNAP: split at the last crack, halves hinge apart and fall with gravity (0.42 s), ticks burst once
            st = t - self.snap_t
            if st > 0.32: return None, None
            bar = self._bar_rgba(self.snap_t - 1e-3)
            W, H = bar.size; xs = int(W * 0.52)
            jag = Image.new("L", (W, H), 0); dj = ImageDraw.Draw(jag)
            poly = [(0, 0), (xs - 6, 0)]
            yy = 0
            for j in range(7):
                yy = H * (j + 1) / 7; poly.append((xs + (14 if j % 2 else -14), yy))
            poly += [(0, H)]
            dj.polygon(poly, fill=255)
            L = bar.copy(); L.putalpha(Image.fromarray(np.minimum(np.asarray(bar.getchannel("A")), np.asarray(jag)), "L"))
            Rm = Image.fromarray(np.minimum(np.asarray(bar.getchannel("A")), 255 - np.asarray(jag)), "L")
            R = bar.copy(); R.putalpha(Rm)
            fade = 1 - clamp((st - 0.10) / 0.20)
            drop = 0.5 * 900 * st * st
            for half, sgn, piv in ((L, -1, (xs, H / 2)), (R, 1, (xs, H / 2))):
                ang = sgn * (-24) * ease_out(st / 0.12)
                hr = half.rotate(ang, center=piv, resample=Image.BICUBIC, expand=False)
                hr = alpha_mul(hr, fade)
                canvas.alpha_composite(hr, (int(ox - W / 2 + sgn * 26 * ease_out(st / 0.12)), int(oy - H / 2 + drop - 14 * ease_out(st / 0.10))))
            if st < 0.22:
                tk = ticks_layer((360, 360), n=10, width=20, seed=self.seed, phase=ease_out(st / 0.08))
                tk = alpha_mul(tk, 1 - clamp((st - 0.12) / 0.10))
                canvas.alpha_composite(tk, (int(ox - 180), int(oy - 180)))
            num = self._num_img(0, True)
            canvas.alpha_composite(alpha_mul(num, fade), (int(ox + self.BW / 2 - num.width + 8), int(oy - self.BH / 2 - num.height + 26)))
            canvas.alpha_composite(alpha_mul(self._lab, fade), (int(ox - self.BW / 2 - 6), int(oy - self.BH / 2 - self._lab.height + 22)))
        if k != 1.0: canvas = canvas.resize((int(CW * k), int(CH * k)), Image.LANCZOS)
        canvas = alpha_mul(canvas, a_in)
        return canvas, (int(cx - canvas.width / 2), int(cy - canvas.height / 2 + dy_in))


# ======================================================================================= the badge Coach earns
class SheriffBadge:
    """BADGE UNLOCKED as an inked sheriff star (police universe) that unlocks like a game badge (game layer): one object,
    both worlds. Emblem = the snapped bone (callback to Johnson's ANKLES bar). Ribbon: the badge name.
    Fine print for pausers: the requirement = Coach's own line."""
    def __init__(self, name="ANKLE ASSASSIN", t_in=0.0, t_out=None, scale=1.0, seed=21,
                 header="BADGE UNLOCKED", fine="REQUIREMENT: CROSS IT WITH 3 STEPS"):
        self.t_in, self.t_out, self.k, self.seed = t_in, t_out, scale, seed
        self.img = self._draw(name, header, fine)

    def _star_masks(self, W, H, cx, cy, R):
        def poly_mask(pts):
            im = Image.new("L", (W * 2, H * 2), 0)
            ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in pts], fill=255)
            return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
        def star(Ro, Ri, rot=-90):
            pts = []
            for i in range(12):
                rr = Ro if i % 2 == 0 else Ri; a = math.radians(rot + i * 30)
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            return pts
        outer = poly_mask(star(R, R * 0.56))
        im = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(im)
        for i in range(6):           # ball tips
            a = math.radians(-90 + i * 60); x, y = cx + R * 0.98 * math.cos(a), cy + R * 0.98 * math.sin(a); r = R * 0.12
            d.ellipse(((x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2), fill=255)
        tips = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
        inner = poly_mask(star(R * 0.80, R * 0.45))
        return np.maximum(outer, tips), inner

    def _draw(self, name, header, fine):
        W, H = 760, 700
        cx, cy, R = W / 2, 330, 230
        star, inner = self._star_masks(W, H, cx, cy, R)
        disc = np.zeros((H, W), np.float32); cv2.circle(disc, (int(cx), int(cy)), int(R * 0.40), 1.0, -1, cv2.LINE_AA)
        ring = np.zeros((H, W), np.float32); cv2.circle(ring, (int(cx), int(cy)), int(R * 0.40) + 10, 1.0, -1, cv2.LINE_AA)
        arr = ink_compose([(star, YEL), (inner, (255, 196, 20)), (ring, INK), (disc, CREAM)], (H, W), stroke=11,
                          shadow=(12, 16, 0.45), seed=self.seed, wob=2.0)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        # cel highlights on the star's upper-left arms
        d.line([(cx - R * 0.55, cy - R * 0.18), (cx - R * 0.30, cy - R * 0.40)], fill=(255, 255, 255, 190), width=9)
        d.line([(cx - R * 0.08, cy - R * 0.72), (cx + R * 0.02, cy - R * 0.55)], fill=(255, 255, 255, 190), width=8)
        # emblem: the snapped bone (two inked halves with a zigzag gap)
        eb = Image.new("RGBA", (300, 180), (0, 0, 0, 0))
        bw, bh = 200, 64
        bm = Image.new("L", (300 * 2, 180 * 2), 0); dm = ImageDraw.Draw(bm)
        bx0, by = 150 - bw / 2, 90; r = bh * 0.30
        dm.rectangle(((bx0 + r) * 2, (by - bh * 0.18) * 2, (bx0 + bw - r) * 2, (by + bh * 0.18) * 2), fill=255)
        for x in (bx0 + r, bx0 + bw - r):
            for s in (-1, 1): dm.ellipse(((x - r) * 2, (by + s * r * 0.8 - r) * 2, (x + r) * 2, (by + s * r * 0.8 + r) * 2), fill=255)
        bmk = np.asarray(bm.resize((300, 180), Image.LANCZOS), np.float32) / 255
        gap = np.zeros_like(bmk); pts = np.array([[150 - 5, 40], [160, 70], [140, 90], [160, 110], [150 - 5, 140], [150 + 7, 140], [172, 110], [152, 90], [172, 70], [150 + 7, 40]], np.int32)
        cv2.fillPoly(gap, [pts], 1.0)
        L = bmk * (np.arange(300)[None, :] < 150) * (1 - gap); Rr = bmk * (np.arange(300)[None, :] >= 150) * (1 - gap)
        e = ink_compose([(L, WHITE), (Rr, WHITE)], (180, 300), stroke=6, shadow=None, seed=self.seed + 2, wob=1.0)
        eim = Image.fromarray(e, "RGBA").rotate(-18, resample=Image.BICUBIC)
        im.alpha_composite(eim, (int(cx - 150), int(cy - 90)))
        # ribbon banner across the lower star
        rw, rh, ry = 640, 104, cy + R * 0.52
        rib = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(rib)
        dr.polygon([(cx - rw / 2, ry - rh / 2), (cx + rw / 2, ry - rh / 2), (cx + rw / 2 - 26, ry), (cx + rw / 2, ry + rh / 2),
                    (cx - rw / 2, ry + rh / 2), (cx - rw / 2 + 26, ry)], fill=255)
        ribm = np.asarray(rib, np.float32) / 255
        ra = ink_compose([(ribm, CREAM)], (H, W), stroke=8, shadow=(8, 11, 0.40), seed=self.seed + 4, wob=1.4)
        im.alpha_composite(Image.fromarray(ra, "RGBA"))
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(BANGERS, 86)
        tw = f.getlength(name)
        if tw > rw - 90: f = ImageFont.truetype(BANGERS, int(86 * (rw - 90) / tw))
        d.text((cx, ry + 3), name, font=f, fill=INK + (255,), anchor="mm")
        # header tag above the star
        hdr = inked_text(header, 64, YEL, BANGERS, tilt=4, seed=self.seed + 5)
        tag_w, tag_h = hdr.width + 50, hdr.height + 6
        tag = Image.new("L", (tag_w + 40, tag_h + 40), 0)
        ImageDraw.Draw(tag).rounded_rectangle((20, 20, 20 + tag_w, 20 + tag_h), 22, fill=255)
        tm = np.asarray(tag.rotate(4, resample=Image.BICUBIC), np.float32) / 255
        ta = Image.fromarray(ink_compose([(tm, INK)], tm.shape, stroke=5, shadow=(7, 9, 0.4), seed=self.seed + 6, wob=1.0), "RGBA")
        full = Image.new("RGBA", (W, H + 120), (0, 0, 0, 0))
        full.alpha_composite(im, (0, 120))
        full.alpha_composite(ta, (int(cx - ta.width / 2), 34))
        full.alpha_composite(hdr, (int(cx - hdr.width / 2), 34 + (ta.height - hdr.height) // 2))
        # fine print under the ribbon (pause bait)
        if fine:
            ff = ImageFont.truetype(ANTON, 30)
            fw = int(ff.getlength(fine)) + 30
            yb = int(120 + ry + rh / 2 + 22)
            strip = Image.new("RGBA", (fw, 46), INK + (235,))
            ImageDraw.Draw(strip).text((fw / 2, 23), fine, font=ff, fill=CREAM + (255,), anchor="mm")
            full.alpha_composite(strip, (int(cx - fw / 2), yb))
        return full.crop(full.getbbox())

    def layer(self, t, cx, cy):
        if t < self.t_in: return None, None
        age = t - self.t_in
        im = self.img
        # arrival: crash in from above, squash on landing, ticks burst; hold floats; exit accelerates up
        u = clamp(age / 0.20)
        y = cy - 420 * (1 - ease_out(u))
        sx = sy = 1.0
        if 0.20 <= age < 0.36:
            v = (age - 0.20) / 0.16; sx = 1 + 0.12 * math.sin(v * math.pi); sy = 1 - 0.10 * math.sin(v * math.pi)
        if age >= 0.36: y += 5 * math.sin((age - 0.36) * 4.0)
        a = clamp(age / (3 / FPS))
        if self.t_out is not None and t >= self.t_out:
            v = (t - self.t_out) / 0.28
            if v >= 1: return None, None
            y -= 520 * ease_in(v); a *= 1 - ease_in(v) * 0.7
        k = self.k
        w, h = int(im.width * k * sx), int(im.height * k * sy)
        out = im.resize((w, h), Image.LANCZOS)
        if 0.30 <= age < 0.75:                  # light sweep across the star (ink-world shine: a white band)
            v = (age - 0.30) / 0.45
            arr = np.asarray(out).copy().astype(np.float32)
            yy, xx = np.mgrid[0:h, 0:w]
            pos = -0.3 * w + v * 1.6 * w
            band = np.clip(1 - np.abs((xx + yy * 0.5) - pos) / 40, 0, 1) * 0.55 * (arr[..., 3] > 200)
            arr[..., :3] += (255 - arr[..., :3]) * band[..., None]
            out = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
        canvas_extra = None
        if 0.18 <= age < 0.42:
            ph = (age - 0.18) / 0.24
            tk = ticks_layer((int(w * 1.5), int(w * 1.5)), n=12, r0=0.52, r1=0.80, width=24, seed=self.seed, phase=ease_out(ph / 0.4))
            canvas_extra = alpha_mul(tk, 1 - clamp((ph - 0.5) / 0.5))
        big = Image.new("RGBA", (int(w * 1.5), max(int(w * 1.5), h)), (0, 0, 0, 0))
        bx, by = (big.width - w) // 2, (big.height - h) // 2
        if canvas_extra is not None:
            big.alpha_composite(canvas_extra, ((big.width - canvas_extra.width) // 2, (big.height - canvas_extra.height) // 2 + int(h * 0.06)))
        big.alpha_composite(out, (bx, by))
        big = alpha_mul(big, a)
        return big, (int(cx - big.width / 2), int(y - big.height / 2))


# ======================================================================================= chalk outline (screen space)
class Chalk:
    """Comic chalk outline around a frozen body (screen space, from that frame's person mask). Drawn on from the top,
    clockwise, over `dur` s. Rough white chalk with a faint dark edge so it reads on a light floor. Points on the frame
    border are skipped (no outline along the image edge)."""
    def __init__(self, mask01, t0, dur=0.45, offset=16, width=13, seed=9, edge_margin=8, t_out=None, out_d=0.26):
        self.t0, self.dur, self.t_out, self.out_d = t0, dur, t_out, out_d
        H, W = mask01.shape
        m = (cv2.GaussianBlur(mask01.astype(np.float32), (0, 0), 6) > 0.5).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * offset + 1, 2 * offset + 1)))
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32)
        # smooth + resample by arc length
        k = 9; pad = np.concatenate([c[-k:], c, c[:k]])
        ker = np.ones(k) / k
        c = np.stack([np.convolve(pad[:, 0], ker, "same")[k:-k], np.convolve(pad[:, 1], ker, "same")[k:-k]], 1)
        seg = np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        n = int(L[-1] / 4); s = np.linspace(0, L[-1], n, endpoint=False)
        cc = np.vstack([c, c[:1]])
        P = np.stack([np.interp(s, L, cc[:, 0]), np.interp(s, L, cc[:, 1])], 1)
        # start at the top-most point, go clockwise
        i0 = int(np.argmin(P[:, 1])); P = np.roll(P, -i0, axis=0)
        # hand wobble
        P[:, 0] += _noise1(len(P), seed, 10) * 2.2; P[:, 1] += _noise1(len(P), seed + 1, 10) * 2.2
        border = (P[:, 0] < edge_margin) | (P[:, 0] > W - edge_margin) | (P[:, 1] < edge_margin) | (P[:, 1] > H - edge_margin)
        self.P, self.border, self.W, self.H, self.width, self.seed = P, border, W, H, width, seed
        rng = np.random.default_rng(seed)
        self.tex = (rng.uniform(0.55, 1.0, (H // 4 + 1, W // 4 + 1))).astype(np.float32)

    def layer(self, t):
        """-> RGBA uint8 full-frame array or None"""
        if t < self.t0: return None
        p = ease_out((t - self.t0) / self.dur) if self.dur > 0 else 1.0
        a_all = 1.0
        if self.t_out is not None and t >= self.t_out:
            a_all = 1 - clamp((t - self.t_out) / self.out_d)
            if a_all <= 0: return None
        n = max(2, int(len(self.P) * p))
        im = Image.new("L", (self.W, self.H), 0); d = ImageDraw.Draw(im)
        run = []
        for i in range(n):
            if self.border[i]:
                if len(run) > 1: d.line(run, fill=255, width=self.width, joint="curve")
                run = []
            else: run.append((float(self.P[i, 0]), float(self.P[i, 1])))
        if len(run) > 1: d.line(run, fill=255, width=self.width, joint="curve")
        m = np.asarray(im, np.float32) / 255
        tex = cv2.resize(self.tex, (self.W, self.H), interpolation=cv2.INTER_NEAREST)
        chalk = m * tex
        edge = cv2.dilate(m, np.ones((5, 5), np.uint8)) - m
        rgb = np.full((self.H, self.W, 3), 250, np.float32)
        rgb = rgb * (1 - edge[..., None]) + np.array([20, 20, 24], np.float32) * edge[..., None]
        a = np.maximum(chalk * 0.97, edge * 0.35) * a_all
        return np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8)


# ======================================================================================= evidence tag (inked)
def ink_tag(text, w=300, h=120, seed=31, fill=CREAM, font=ANTON, size=64):
    """Inked luggage/evidence tag: cream body, clipped left corners, a punched hole + string loop, bold black word.
    -> (PIL RGBA, (hole_x, hole_y)) so the caller can hang it from a point."""
    pad = 40; W, H = w + 2 * pad + 40, h + 2 * pad
    body = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(body)
    x0, y0, x1, y1 = (pad + 40) * 2, pad * 2, (pad + 40 + w) * 2, (pad + h) * 2
    c = h * 0.32 * 2
    d.polygon([(x0 + c, y0), (x1, y0), (x1, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)], fill=255)
    bm = np.asarray(body.resize((W, H), Image.LANCZOS), np.float32) / 255
    hx, hy = pad + 40 + h * 0.30, pad + h / 2
    hole = np.zeros_like(bm); cv2.circle(hole, (int(hx), int(hy)), int(h * 0.11), 1.0, -1, cv2.LINE_AA)
    arr = ink_compose([(bm * (1 - hole), fill)], (H, W), stroke=7, shadow=(7, 10, 0.42), seed=seed, wob=1.3)
    im = Image.fromarray(arr, "RGBA"); dr = ImageDraw.Draw(im)
    dr.ellipse((hx - h * 0.11 - 6, hy - h * 0.11 - 6, hx + h * 0.11 + 6, hy + h * 0.11 + 6), outline=INK + (255,), width=6)
    f = ImageFont.truetype(font, size); tw = f.getlength(text)
    room = w - h * 0.55
    if tw > room: f = ImageFont.truetype(font, int(size * room / tw))
    dr.text((pad + 40 + h * 0.55 + room / 2, hy + 2), text, font=f, fill=INK + (255,), anchor="mm")
    return im, (hx, hy)
