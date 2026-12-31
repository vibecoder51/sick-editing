"""carry_kit.py: the N4 "Carry or clean?" joke objects, drawn in the Coach Universe comic-INK look (extends ink_kit.py).

  AppealBubble   the defender's "CARRY!" shout from the floor (a courtroom-game OBJECTION bubble, redrawn in our ink).
                 It bursts on the real floor hit, DEFLATES one step per piece of evidence (each ghost of the hand),
                 "!" turns into "?", and it comes back at Coach's make, where it POPS.
  ghost()        screen-space chronophotography: the masked hand + ball from one real frame left on screen ("evidence photo").
  num_badge()    yellow ink evidence number 1 / 2 / 3.
  InkRing        a hand-drawn ink circle drawn on around a point (Coach's hand on the side).
  clean_stamp()  the verdict stamp in the kit's rubber-stamp look: CLEAN + check, green (his own word: "Makes it Clean").
Everything is our own drawing. Times are timeline seconds; positions are screen px (1080x1920)."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from ink_kit import (ink_compose, inked_text, ticks_layer, alpha_mul, clamp, ease_out, ease_in, back_out, wobble_mask,
                     BANGERS, ANTON, INK, YEL, CREAM, RED, WHITE, FPS)

GREEN = (28, 140, 58)


# ======================================================================================= the appeal bubble
def _bubble_mask(W, H, cx, cy, rx, ry, spikes, n=13, seed=3):
    """jagged shout balloon: ellipse with n spikes of relative height `spikes` (0 = smooth, limp balloon)."""
    rng = np.random.default_rng(seed)
    pts = []
    N = n * 2
    jit = rng.uniform(0.75, 1.25, N)
    for i in range(N):
        a = 2 * math.pi * i / N - math.pi / 2
        k = 1.0 + (spikes * jit[i] if i % 2 == 0 else -0.10 * spikes)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    im = Image.new("L", (W * 2, H * 2), 0)
    if spikes > 0.02:
        ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in pts], fill=255)
    else:
        ImageDraw.Draw(im).ellipse(((cx - rx) * 2, (cy - ry) * 2, (cx + rx) * 2, (cy + ry) * 2), fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255


def _tail_mask(W, H, base, tip, width):
    bx, by = base; tx, ty = tip
    ang = math.atan2(ty - by, tx - bx); px, py = -math.sin(ang), math.cos(ang)
    pts = [(bx + px * width / 2, by + py * width / 2), (tx, ty), (bx - px * width / 2, by - py * width / 2)]
    im = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in pts], fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255


class AppealBubble:
    """states: t_in burst (rattle) -> deflate steps [(t, scale, spikes, text)] -> exit (rides the whip) ->
    callback: back in at t_cb (small, limp) -> POP at t_pop (ink ticks, gone)."""
    def __init__(self, t_in, steps, t_out=None, t_cb=None, t_pop=None, base_w=470, seed=7):
        self.t_in, self.steps, self.t_out, self.t_cb, self.t_pop = t_in, steps, t_out, t_cb, t_pop
        self.bw, self.seed = base_w, seed
        self._cache = {}

    def state(self, t):
        """-> (scale, spikes, text, droop_deg, step_age) at time t (before the callback)"""
        sc, sp, tx, dr = 1.0, 0.34, "CARRY!", 0.0
        age_step = None
        prev = (sc, sp)
        for i, (ts, s2, p2, t2) in enumerate(self.steps):
            if t >= ts:
                prev = (sc, sp); sc, sp, tx = s2, p2, t2; dr = -5.0 * (i + 1); age_step = t - ts
        if age_step is not None and age_step < 0.22:       # "psst": overshoot shrink then settle (air leaving)
            u = age_step / 0.22
            k = 1 - math.exp(-u * 5) * math.cos(u * 11)
            sc = prev[0] + (sc - prev[0]) * k
            sp = prev[1] + (sp - prev[1]) * min(1, u * 1.6)
        return sc, sp, tx, dr, age_step

    def _render(self, sc, sp, text, tail_vec, red=True):
        key = (round(sc, 2), round(sp, 2), text, (int(tail_vec[0] / 12), int(tail_vec[1] / 12)), red)
        if key in self._cache: return self._cache[key]
        bw = self.bw * sc; bh = bw * 0.56
        tvx, tvy = tail_vec
        tl = math.hypot(tvx, tvy) + 1e-6
        tail_len = min(tl, 120 * max(0.55, sc))
        pad = int(60 + tail_len)
        W, H = int(bw + 2 * pad), int(bh + 2 * pad)
        cx, cy = W / 2, H / 2
        body = _bubble_mask(W, H, cx, cy, bw / 2, bh / 2, sp, seed=self.seed)
        ux, uy = tvx / tl, tvy / tl
        base = (cx + ux * bw * 0.30, cy + uy * bh * 0.30)
        tip = (cx + ux * (bw * 0.30 + tail_len + bh * 0.25), cy + uy * (bh * 0.30 + tail_len + bh * 0.25))
        tail = _tail_mask(W, H, base, tip, bh * 0.42)
        m = np.maximum(body, tail)
        arr = ink_compose([(m, CREAM)], (H, W), stroke=max(6, int(9 * sc)), shadow=(9, 13, 0.42), seed=self.seed, wob=1.8)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        fs = int(bh * (0.62 if text.isupper() or text.endswith("!") else 0.50))
        f = ImageFont.truetype(BANGERS, max(10, fs))
        while f.getlength(text) > bw * 0.78 and fs > 10:
            fs -= 4; f = ImageFont.truetype(BANGERS, fs)
        d.text((cx + 2, cy + 2), text, font=f, fill=RED + (255,) if red else INK + (255,), anchor="mm",
               stroke_width=max(2, fs // 16), stroke_fill=INK + (255,))
        # cel shine on the upper-left rim
        d.arc((cx - bw * 0.44, cy - bh * 0.42, cx + bw * 0.1, cy + bh * 0.2), 200, 250, fill=(255, 255, 255, 200), width=max(3, int(7 * sc)))
        if len(self._cache) > 120: self._cache.clear()
        self._cache[key] = im
        return im

    def layer(self, t, anchor, target, callback_anchor=None, k=1.0):
        """anchor = bubble centre (screen); target = the speaker's head (tail points there).
        -> (PIL RGBA, (x, y)) or (None, None)."""
        if self.t_cb is not None and t >= self.t_cb:
            return self._callback(t, callback_anchor or anchor)
        if t < self.t_in: return None, None
        age = t - self.t_in
        sc, sp, text, droop, _ = self.state(t)
        sc *= k
        pop = back_out(clamp(age / 0.16), 2.6) if age < 0.16 else 1.0
        sc_draw = sc * max(0.05, pop)
        tv = (target[0] - anchor[0], target[1] - anchor[1])
        im = self._render(sc_draw if age >= 0.16 else round(sc_draw, 1), sp, text, tv)
        rot = droop
        if age < 0.45: rot += 7 * math.sin(age * 55) * (1 - age / 0.45)             # rattle on the burst
        if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        out = Image.new("RGBA", (im.width + 300, im.height + 300), (0, 0, 0, 0))
        if 0.03 <= age < 0.30:                                                        # ink action ticks, once
            tk = upper_ticks((int(im.width * 1.05), int(im.width * 1.05)), n=7, r0=0.62, r1=0.84, width=16, seed=self.seed,
                             phase=ease_out((age - 0.03) / 0.10))
            tk = alpha_mul(tk, 1 - clamp((age - 0.18) / 0.12))
            out.alpha_composite(tk, ((out.width - tk.width) // 2, (out.height - tk.height) // 2))
        out.alpha_composite(im, ((out.width - im.width) // 2, (out.height - im.height) // 2))
        y_sag = 0.0
        if len(self.steps) and t >= self.steps[-1][0]: y_sag = 26 * ease_out((t - self.steps[-1][0]) / 0.8)
        return out, (int(anchor[0] - out.width / 2), int(anchor[1] - out.height / 2 + y_sag))

    def _callback(self, t, anchor):
        """the limp little bubble drifts back in (from the right edge), hovers, then POPS at t_pop."""
        sc, sp, text = self.steps[-1][1], self.steps[-1][2], self.steps[-1][3]
        age = t - self.t_cb
        if self.t_pop is not None and t >= self.t_pop:
            pa = t - self.t_pop
            if pa >= 0.26: return None, None
            size = int(self.bw * sc * 1.9)
            out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            tk = ticks_layer((size, size), n=12, r0=0.30 + 0.25 * ease_out(pa / 0.2), r1=0.62 + 0.30 * ease_out(pa / 0.2),
                             width=18, seed=self.seed + 5, phase=1.0)
            out.alpha_composite(alpha_mul(tk, 1 - clamp((pa - 0.10) / 0.16)))
            if pa < 0.07:                                                             # the skin rips: two frames of shreds
                im = self._render(sc * (1 + 1.6 * pa), sp, text, (0, 60))
                im = alpha_mul(im, 1 - pa / 0.07)
                out.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
            return out, (int(anchor[0] - size / 2), int(anchor[1] - size / 2))
        u = ease_out(clamp(age / 0.45))
        x = anchor[0] + (1 - u) * 520
        y = anchor[1] + 10 * math.sin(age * 5.0)
        im = self._render(sc, sp, text, (-60, 70))
        im = im.rotate(-12 + 5 * math.sin(age * 3.2), resample=Image.BICUBIC, expand=True)
        return im, (int(x - im.width / 2), int(y - im.height / 2))


def upper_ticks(size, n=7, r0=0.62, r1=0.84, width=16, seed=4, phase=1.0):
    """ink action ticks on the UPPER arc only (-160..-20 deg): nothing flies down onto the players below the bubble."""
    W, H = size; cx, cy = W / 2, H / 2; R = min(W, H) / 2
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for i in range(n):
        ang = math.radians(-160 + 140 * i / max(1, n - 1)) + rng.uniform(-0.08, 0.08)
        a0 = R * (r0 + rng.uniform(-0.04, 0.04)); a1 = R * (r1 + rng.uniform(-0.06, 0.02))
        a1 = a0 + (a1 - a0) * clamp(phase)
        wd = width * rng.uniform(0.75, 1.1)
        ca, sa = math.cos(ang), math.sin(ang); px, py = -sa, ca
        p0 = (cx + ca * a0, cy + sa * a0); p1 = (cx + ca * a1, cy + sa * a1)
        d.polygon([(p0[0] + px * 2, p0[1] + py * 2), (p1[0] + px * wd / 2, p1[1] + py * wd / 2), (p1[0] + ca * wd * 0.4, p1[1] + sa * wd * 0.4),
                   (p1[0] - px * wd / 2, p1[1] - py * wd / 2), (p0[0] - px * 2, p0[1] - py * 2)], fill=INK + (255,))
    return im


# ======================================================================================= ghosts + evidence numbers
def ghost(fr, src_rgb, mask, M, alpha=0.60, wash=0.42, edge=(255, 255, 255), edge_w=5, birth=None):
    """lay the masked region of src_rgb (source px) into the screen frame `fr` (float RGB) through affine M (2x3).
    wash: blend toward cream so the ghost reads as a ghost; edge: thin outline colour; birth 0..1 = peel-off flash."""
    h, w = fr.shape[:2]
    rgb = cv2.warpAffine(src_rgb.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    m = cv2.warpAffine(mask.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    rgb = rgb * (1 - wash) + np.float32(CREAM) * wash
    a_g = alpha
    if birth is not None and birth < 1:                     # at birth it is the real frame (opaque), then it settles
        a_g = 1.0 - (1.0 - alpha) * ease_out(birth)
    a = np.clip(m, 0, 1)[..., None] * a_g
    out = rgb * a + fr * (1 - a)
    if edge is not None:
        mb = (m > 0.5).astype(np.uint8)
        e = cv2.morphologyEx(mb, cv2.MORPH_GRADIENT, np.ones((edge_w, edge_w), np.uint8)).astype(np.float32)
        e = cv2.GaussianBlur(e, (0, 0), 0.9)
        ea = min(1.0, 0.95 if birth is None or birth >= 1 else 0.95 + 0.05 * (1 - birth))
        e = e[..., None] * ea
        out = np.float32(edge) * e + out * (1 - e)
    return out


_badges = {}
def num_badge(n, size=84, fill=YEL):
    key = (n, size, fill)
    if key not in _badges:
        S = size + 60
        disc = np.zeros((S, S), np.float32); cv2.circle(disc, (S // 2, S // 2), size // 2, 1.0, -1, cv2.LINE_AA)
        arr = ink_compose([(disc, fill)], (S, S), stroke=6, shadow=(5, 7, 0.45), seed=40 + n, wob=1.0)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        d.text((S / 2 + 1, S / 2 + 3), str(n), font=ImageFont.truetype(BANGERS, int(size * 0.80)), fill=INK + (255,), anchor="mm")
        _badges[key] = im.crop(im.getbbox())
    return _badges[key]


# ======================================================================================= ink ring (drawn on)
class InkRing:
    def __init__(self, t0, r=150, dur=0.32, width=13, col=YEL, seed=12, t_out=None):
        self.t0, self.r, self.dur, self.w, self.col, self.seed, self.t_out = t0, r, dur, width, col, seed, t_out
        rng = np.random.default_rng(seed)
        n = 120; self.n = n
        a0 = -2.2
        self.pts = []
        for i in range(int(n * 1.12)):                       # a bit more than a full turn, like a quick marker circle
            a = a0 + 2 * math.pi * i / n
            rr = r * (1 + 0.035 * math.sin(i * 0.105 + 1.3) + 0.015 * math.sin(i * 0.31 + 0.4))
            self.pts.append((math.cos(a) * rr * 1.06, math.sin(a) * rr * 0.94))

    def layer(self, t, cx, cy):
        if t < self.t0: return None, None
        p = ease_out((t - self.t0) / self.dur)
        a = 1.0
        if self.t_out is not None and t >= self.t_out: a = 1 - clamp((t - self.t_out) / 0.15)
        if a <= 0: return None, None
        S = int(self.r * 2.6); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        k = max(2, int(len(self.pts) * p))
        P = [(S / 2 + x, S / 2 + y) for x, y in self.pts[:k]]
        d.line(P, fill=INK + (255,), width=self.w + 10, joint="curve")
        d.line(P, fill=self.col + (255,), width=self.w, joint="curve")
        im = alpha_mul(im, a)
        return im, (int(cx - S / 2), int(cy - S / 2))


# ======================================================================================= verdict stamp
def clean_stamp(text="CLEAN", w=500, col=GREEN, seed=8, tilt=-7):
    """rubber stamp like the kit's DELIVERED / CASE CLOSED: cream plate, rough double border, distressed ink, check."""
    f = ImageFont.truetype(BANGERS, 150)
    tw = f.getlength(text)
    chk_w = 120
    W = int(tw + chk_w + 120); H = 210
    pad = 40
    big = Image.new("RGBA", (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(250, 244, 228, 255))
    ink = Image.new("L", big.size, 0); di = ImageDraw.Draw(ink)
    di.rounded_rectangle((x0 + 6, y0 + 6, x1 - 6, y1 - 6), 22, outline=255, width=14)
    di.rounded_rectangle((x0 + 30, y0 + 30, x1 - 30, y1 - 30), 14, outline=255, width=5)
    di.text((x0 + 50 + tw / 2, (y0 + y1) / 2 + 6), text, font=f, fill=255, anchor="mm")
    cx0 = x0 + 60 + tw + 6
    di.line([(cx0, (y0 + y1) / 2 + 4), (cx0 + 36, (y0 + y1) / 2 + 44), (cx0 + 104, y0 + 46)], fill=255, width=26, joint="curve")
    m = np.asarray(ink, np.float32) / 255
    rng = np.random.default_rng(seed)                       # distressed: speckle + a few dry streaks
    noise = cv2.resize(rng.uniform(0, 1, (big.size[1] // 3, big.size[0] // 3)).astype(np.float32), big.size, interpolation=cv2.INTER_LINEAR)
    fine = rng.uniform(0, 1, (big.size[1], big.size[0])).astype(np.float32)
    m = m * (noise > 0.16) * (fine > 0.07)
    m = wobble_mask(m, 1.3, seed)
    col_a = np.dstack([np.full(m.shape, c, np.float32) for c in col] + [m * 255])
    big.alpha_composite(Image.fromarray(col_a.clip(0, 255).astype(np.uint8), "RGBA"))
    # plate edge: thin dark rim so it reads on a bright backboard, plus one soft shadow
    a = np.asarray(big.getchannel("A"), np.float32) / 255
    rim = cv2.dilate((a > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32) - (a > 0.5)
    full = Image.new("RGBA", (big.width + 40, big.height + 40), (0, 0, 0, 0))
    sh = np.zeros((full.height, full.width), np.float32); sh[22:22 + big.height, 16:16 + big.width] = (a > 0.5)
    sh = cv2.GaussianBlur(sh, (0, 0), 8) * 0.40
    full.alpha_composite(Image.fromarray(np.dstack([np.zeros_like(sh)] * 3 + [sh * 255]).astype(np.uint8), "RGBA"))
    rim_im = np.dstack([np.full(rim.shape, v, np.float32) for v in (60, 50, 40)] + [rim * 150])
    big.alpha_composite(Image.fromarray(rim_im.astype(np.uint8), "RGBA"))
    full.alpha_composite(big, (8, 8))
    out = full.rotate(tilt, resample=Image.BICUBIC, expand=True)
    out = out.crop(out.getbbox())
    k = w / out.width
    return out.resize((int(out.width * k), int(out.height * k)), Image.LANCZOS)


# ======================================================================================= sweat drop (the appeal gets nervous)
_sweat = {}
def sweat_drop(size=70, seed=51):
    """inked cartoon sweat drop: light-blue teardrop, black brush outline, white shine."""
    if size not in _sweat:
        S = int(size * 2.2); m = Image.new("L", (S * 2, S * 2), 0); d = ImageDraw.Draw(m)
        cx, cy, r = S, S * 1.25, size * 0.62
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
        d.polygon([(cx - r * 0.86, cy - r * 0.5), (cx, cy - size * 1.35), (cx + r * 0.86, cy - r * 0.5)], fill=255)
        mk = np.asarray(m.resize((S, S), Image.LANCZOS), np.float32) / 255
        arr = ink_compose([(mk, (150, 215, 255))], (S, S), stroke=5, shadow=(4, 6, 0.4), seed=seed, wob=0.8)
        im = Image.fromarray(arr, "RGBA"); dd = ImageDraw.Draw(im)
        dd.ellipse((S * 0.5 - r * 0.45, S * 0.62 - r * 0.25, S * 0.5 - r * 0.15, S * 0.62 + r * 0.15), fill=(255, 255, 255, 230))
        _sweat[size] = im.crop(im.getbbox())
    return _sweat[size]
