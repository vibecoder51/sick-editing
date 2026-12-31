"""n5_kit.py: the "BALL STUCK -> RESCUE LADDER" ink objects for N5 "Don't be him" (hero N5, 2026-12-13).
Same ink language as hero B (ink_kit.py, copied unchanged): thick wobbly black brush outline, flat yellow/cream/red, one soft shadow.

  num_tag(n)                 inked yellow number disc (ghost markers 1·2·3)
  HelpBubble                 comic speech bubble "HELP!" that pops from the stuck ball (tail points at it)
  sweat_drop()               one inked sweat drop
  EmptySlot                  dashed "missing item" ball outline (game inventory slot) drawn on in his empty palms
  RescueLadder               the game LEVEL-PROGRESS bar turned into an inked rescue ladder: rungs BEGINNER / FIBA / NBA fill
                             on Coach's real makes; the stuck ball sits on top as the goal and gets a check at the end
  stamp_rescued()            green ink stamp "RESCUED ✓" (same family as the kit's DELIVERED ✓ / CASE CLOSED)
  qmark()                    inked "?"
Every object: arrival -> reaction -> exit, times in timeline seconds."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from ink_kit import (ink_compose, inked_text, text_mask, ticks_layer, alpha_mul, clamp, ease_out, ease_in, back_out,
                     BANGERS, ANTON, INK, YEL, CREAM, RED, WHITE, FPS)
GREEN = (28, 150, 62)


def _disc(r, pad):
    S = 2 * (r + pad); m = np.zeros((S, S), np.float32); cv2.circle(m, (S // 2, S // 2), r, 1.0, -1, cv2.LINE_AA); return m


_tagc = {}
def num_tag(n, r=40, fill=YEL, seed=40):
    key = (n, r, fill)
    if key in _tagc: return _tagc[key]
    pad = 30; m = _disc(r, pad); S = m.shape[0]
    arr = ink_compose([(m, fill)], (S, S), stroke=7, shadow=(5, 8, 0.45), seed=seed + n, wob=1.2)
    im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(BANGERS, int(r * 1.55))
    d.text((S / 2 + 1, S / 2 + 3), str(n), font=f, fill=INK + (255,), anchor="mm")
    _tagc[key] = im
    return im


def qmark(size=150, seed=44):
    return inked_text("?", size, YEL, BANGERS, tilt=-8, seed=seed)


def sweat_drop(h=56, seed=46):
    w = int(h * 0.62); pad = 24; W, H = w + 2 * pad, h + 2 * pad
    im = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(im)
    cx, r = W, w * 0.5 * 2
    d.ellipse((cx - r, (pad + h) * 2 - 2 * r, cx + r, (pad + h) * 2), fill=255)
    d.polygon([(cx - r * 0.86, (pad + h) * 2 - r * 1.3), (cx, pad * 2), (cx + r * 0.86, (pad + h) * 2 - r * 1.3)], fill=255)
    m = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
    arr = ink_compose([(m, (205, 238, 255))], (H, W), stroke=5, shadow=None, seed=seed, wob=0.8)
    o = Image.fromarray(arr, "RGBA"); ImageDraw.Draw(o).ellipse((W / 2 - w * 0.12, H - pad - h * 0.42, W / 2 + w * 0.02, H - pad - h * 0.26), fill=(255, 255, 255, 230))
    return o


class HelpBubble:
    """'HELP!' speech bubble. tail_to = (dx, dy) from the bubble centre to the point the tail touches (the ball's edge)."""
    def __init__(self, t_in, text="HELP!", w=330, h=190, tail_to=(150, -150), seed=50, t_out=None):
        self.t_in, self.t_out = t_in, t_out
        pad = 60; W, H = w + 2 * pad + abs(tail_to[0]) * 2, h + 2 * pad + abs(tail_to[1]) * 2
        cx, cy = W / 2, H / 2
        im = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(im)
        d.ellipse(((cx - w / 2) * 2, (cy - h / 2) * 2, (cx + w / 2) * 2, (cy + h / 2) * 2), fill=255)
        tx, ty = cx + tail_to[0], cy + tail_to[1]
        ang = math.atan2(ty - cy, tx - cx); px, py = -math.sin(ang), math.cos(ang)
        bx, by = cx + math.cos(ang) * w * 0.30, cy + math.sin(ang) * h * 0.30
        d.polygon([((bx + px * 36) * 2, (by + py * 36) * 2), (tx * 2, ty * 2), ((bx - px * 16) * 2, (by - py * 16) * 2)], fill=255)
        m = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
        arr = ink_compose([(m, CREAM)], (H, W), stroke=9, shadow=(8, 12, 0.42), seed=seed, wob=1.8)
        b = Image.fromarray(arr, "RGBA")
        txt = inked_text(text, 112, RED, BANGERS, tilt=-6, seed=seed + 1, shadow=False)
        b.alpha_composite(txt, (int(cx - txt.width / 2), int(cy - txt.height / 2 + 4)))
        self.img, self.anchor = b, (tx, ty)          # anchor = tail tip in image px
    def layer(self, t, tip_xy):
        """-> (RGBA, top-left) with the tail tip at tip_xy, or (None, None). Pops from the tip (scale 0 -> 1.12 -> 1) with ticks."""
        if t < self.t_in: return None, None
        age = t - self.t_in
        u = clamp(age / 0.16); sc = back_out(u, 2.6) if u < 1 else 1.0
        sc = max(0.05, sc) * (1 + 0.025 * math.sin(max(0, age - 0.25) * 6.0))      # breathing (never a dead frame)
        a = clamp(age / (2 / FPS))
        if self.t_out is not None and t >= self.t_out:
            v = clamp((t - self.t_out) / 0.18); sc *= 1 - 0.6 * ease_in(v); a *= 1 - v
            if v >= 1: return None, None
        im = self.img.resize((max(1, int(self.img.width * sc)), max(1, int(self.img.height * sc))), Image.BICUBIC)
        im = alpha_mul(im, a)
        ax, ay = self.anchor[0] * sc, self.anchor[1] * sc
        return im, (int(tip_xy[0] - ax), int(tip_xy[1] - ay))


class EmptySlot:
    """The game's empty inventory slot, in ink: a dashed white ball silhouette (with dashed seams) drawn on clockwise where
    the ball SHOULD be (in his cupped palms). Dark edge so it reads on the black jersey."""
    def __init__(self, t0, r=165, dur=0.40, seed=52, t_out=None):
        self.t0, self.r, self.dur, self.t_out, self.seed = t0, r, dur, t_out, seed
    def layer(self, t, c, size):
        if t < self.t0: return None
        p = ease_out((t - self.t0) / self.dur)
        a_all = 1.0
        if self.t_out is not None and t >= self.t_out:
            a_all = 1 - clamp((t - self.t_out) / 0.2)
            if a_all <= 0: return None
        W, H = size; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
        r = self.r * (1 + 0.012 * math.sin((t - self.t0) * 7))
        cx, cy = c; n = 26
        for i in range(int(n * p)):                     # dashes round the outline, clockwise from the top
            a0 = -math.pi / 2 + i * 2 * math.pi / n; a1 = a0 + 2 * math.pi / n * 0.58
            d.arc((cx - r, cy - r, cx + r, cy + r), math.degrees(a0), math.degrees(a1), fill=255, width=13)
        if p > 0.55:                                    # seams: one vertical curve + one horizontal curve, dashed
            q = clamp((p - 0.55) / 0.45)
            for k in range(int(9 * q)):
                a0 = -60 + k * 13.5; d.arc((cx - r * 0.45, cy - r, cx + r * 0.45, cy + r), a0, a0 + 8, fill=255, width=9)
                d.arc((cx - r, cy - r * 0.32, cx + r, cy + r * 0.32), 180 + 30 + k * 13.5, 180 + 38 + k * 13.5, fill=255, width=9)
        m = np.asarray(im, np.float32) / 255
        edge = cv2.dilate(m, np.ones((7, 7), np.uint8)) - m
        rgb = np.full((H, W, 3), 252, np.float32)
        rgb = rgb * (1 - edge[..., None]) + np.array([16, 14, 20], np.float32) * edge[..., None]
        a = np.maximum(m * 0.96, edge * 0.55) * a_all
        return np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8)


def _ball_icon(r=44, seed=60):
    pad = 26; m = _disc(r, pad); S = m.shape[0]
    arr = ink_compose([(m, (236, 120, 36))], (S, S), stroke=7, shadow=(5, 8, 0.4), seed=seed, wob=1.0)
    im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im); c = S / 2
    d.arc((c - r * 0.55, c - r, c + r * 0.55, c + r), -90, 90, fill=INK + (255,), width=5)
    d.arc((c - r * 0.55, c - r, c + r * 0.55, c + r), 90, 270, fill=INK + (255,), width=5)
    d.line([(c - r + 3, c), (c + r - 3, c)], fill=INK + (255,), width=5)
    d.arc((c - r * 0.75, c - r * 0.75, c + r * 0.75, c + r * 0.75), 200, 340, fill=(255, 255, 255, 140), width=4)
    return im


def _check_mask(w, h, x, y, s):
    im = Image.new("L", (w * 2, h * 2), 0); d = ImageDraw.Draw(im)
    d.line([((x - 0.5 * s) * 2, (y) * 2), ((x - 0.12 * s) * 2, (y + 0.38 * s) * 2), ((x + 0.6 * s) * 2, (y - 0.45 * s) * 2)], fill=255, width=int(s * 0.30), joint="curve")
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


class RescueLadder:
    """Level-progress bar -> inked rescue ladder (vertical, right edge). levels bottom->top. fills = [(t, level_index)].
    Arrives at t_in (drops from above, squash on landing). Each fill: the rung plate flashes white, fills yellow, ink ticks,
    a small hop. done_t: the stuck ball on top gets a green check."""
    def __init__(self, t_in, fills, done_t, levels=("BEGINNER", "FIBA", "NBA"), w=176, rung_gap=212, seed=70, drop=0.20):
        self.t_in, self.fills, self.done_t, self.levels, self.seed, self.drop = t_in, fills, done_t, levels, seed, drop
        self.w, self.gap = w, rung_gap
        n = len(levels); self.H = int(rung_gap * (n + 0.35)) + 40; self.W = w + 80
        self._base = self._draw_rails()
        self._plates = {}
        self.ball = _ball_icon()
        self._chk = None

    def _rung_y(self, i): return self.H - 40 - int(self.gap * (i + 0.62))

    def _draw_rails(self):
        W, H, w = self.W, self.H, self.w
        x0, x1 = (W - w) / 2, (W + w) / 2
        im = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(im)
        for x in (x0, x1):
            d.rounded_rectangle(((x - 11) * 2, 18 * 2, (x + 11) * 2, (H - 22) * 2), 18, fill=255)
        m = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
        arr = ink_compose([(m, RED)], (H, W), stroke=6, shadow=(7, 10, 0.42), seed=self.seed, wob=1.2)
        o = Image.fromarray(arr, "RGBA"); dd = ImageDraw.Draw(o)
        for x in (x0, x1): dd.line([(x - 4, 40), (x - 4, H - 50)], fill=(255, 255, 255, 120), width=3)
        return o

    def _plate(self, i, state):
        key = (i, state)
        if key in self._plates: return self._plates[key]
        w, h = self.w + 10, 64; pad = 24; W, H = w + 2 * pad, h + 2 * pad
        im = Image.new("L", (W * 2, H * 2), 0)
        ImageDraw.Draw(im).rounded_rectangle((pad * 2, pad * 2, (pad + w) * 2, (pad + h) * 2), 18, fill=255)
        m = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
        fill = {"empty": (238, 232, 218), "flash": WHITE, "full": YEL}[state]
        arr = ink_compose([(m, fill)], (H, W), stroke=6, shadow=(5, 7, 0.40), seed=self.seed + 3 + i, wob=1.0)
        o = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(o)
        lab = self.levels[i]; f = ImageFont.truetype(ANTON, 40)
        tw = f.getlength(lab)
        if tw > w - 30: f = ImageFont.truetype(ANTON, int(40 * (w - 30) / tw))
        col = (150, 140, 128, 255) if state == "empty" else INK + (255,)
        d.text((W / 2, H / 2 + 1), lab, font=f, fill=col, anchor="mm")
        if state == "empty":                                 # dashed inner line = not built yet
            for x in range(pad + 14, pad + w - 14, 22): d.line([(x, pad + h - 9), (x + 10, pad + h - 9)], fill=(150, 140, 128, 200), width=3)
        self._plates[key] = o
        return o

    def state(self, t, i):
        for tf, k in self.fills:
            if k == i and t >= tf: return "flash" if t - tf < 2 / FPS else "full", t - tf
        return "empty", None

    def layer(self, t, x_right, y_bottom):
        """-> (RGBA, top-left) anchored at its bottom-right, or (None, None)"""
        if t < self.t_in: return None, None
        age = t - self.t_in
        u = clamp(age / self.drop); dy = -520 * (1 - ease_out(u))
        sq = 1.0
        if self.drop <= age < self.drop + 0.16: sq = 1 - 0.07 * math.sin((age - self.drop) / 0.16 * math.pi)
        canvas = Image.new("RGBA", (self.W + 120, self.H + 170), (0, 0, 0, 0))
        ox, oy = 60, 150
        canvas.alpha_composite(self._base, (ox, oy))
        hop = 0.0
        for i in range(len(self.levels)):
            st, a = self.state(t, i)
            pl = self._plate(i, st)
            y = oy + self._rung_y(i)
            sc = 1.0
            if a is not None and a < 0.20: sc = 1 + 0.22 * math.sin(a / 0.20 * math.pi); hop = max(hop, 10 * math.sin(a / 0.20 * math.pi))
            p2 = pl.resize((int(pl.width * sc), int(pl.height * sc)), Image.BICUBIC) if sc != 1 else pl
            canvas.alpha_composite(p2, (int(ox + self.W / 2 - p2.width / 2), int(y - p2.height / 2)))
            if a is not None and 0 <= a < 0.24:
                tk = ticks_layer((300, 300), n=10, r0=0.55, r1=0.95, width=16, seed=self.seed + i, phase=ease_out(a / 0.09))
                tk = alpha_mul(tk, 1 - clamp((a - 0.12) / 0.12))
                canvas.alpha_composite(tk, (int(ox + self.W / 2 - 150), int(y - 150)))
        # the stuck ball on top (the goal); sweat drop until it's rescued, then a green check
        bx, by = ox + self.W / 2, oy + 4
        wob = 3 * math.sin(age * 9) if t < self.done_t else 0
        b = self.ball
        canvas.alpha_composite(b, (int(bx - b.width / 2 + wob), int(by - b.height / 2 - 26)))
        if t < self.done_t:
            dr = sweat_drop(40, seed=self.seed + 9)
            canvas.alpha_composite(dr, (int(bx + 30), int(by - 92 + 4 * math.sin(age * 5))))
        else:
            a = t - self.done_t
            if self._chk is None:
                S = 150; m = _check_mask(S, S, S / 2, S / 2, 70)
                self._chk = Image.fromarray(ink_compose([(m, (60, 200, 90))], (S, S), stroke=6, shadow=(4, 6, 0.4), seed=self.seed + 8, wob=0.8), "RGBA")
            sc = back_out(clamp(a / 0.16), 2.4)
            c = self._chk.resize((max(1, int(150 * sc)), max(1, int(150 * sc))), Image.BICUBIC)
            canvas.alpha_composite(c, (int(bx + 18 - c.width / 2), int(by - 70 - c.height / 2)))
        if sq != 1.0: canvas = canvas.resize((canvas.width, int(canvas.height * sq)), Image.BICUBIC)
        canvas = alpha_mul(canvas, clamp(age / (3 / FPS)))
        return canvas, (int(x_right - canvas.width + 40), int(y_bottom - canvas.height + dy + hop * 0))


def stamp_rescued(w=430, seed=80):
    """green rubber stamp 'RESCUED ✓', distressed, same family as the kit's DELIVERED ✓"""
    h = int(w * 0.40); pad = 30; W, H = w + 2 * pad, h + 2 * pad
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), 22, fill=CREAM + (235,), outline=GREEN + (255,), width=13)
    d.rounded_rectangle((pad + 20, pad + 20, pad + w - 20, pad + h - 20), 12, outline=GREEN + (255,), width=4)
    txt = "RESCUED"; cs = h * 0.46; room = w - 2 * 44 - cs * 1.05          # inner margin 44 px each side: box > text, always
    fs = int(h * 0.58)
    while ImageFont.truetype(ANTON, fs).getlength(txt) > room: fs -= 2
    f = ImageFont.truetype(ANTON, fs); tw = f.getlength(txt)
    x0 = pad + (w - tw - cs * 1.05) / 2
    d.text((x0, pad + h / 2 + 2), txt, font=f, fill=GREEN + (255,), anchor="lm")
    cm = _check_mask(W, H, x0 + tw + cs * 0.55, pad + h / 2 - 2, cs)
    a = np.asarray(im).astype(np.float32)
    a[..., :3] = a[..., :3] * (1 - cm[..., None]) + np.array(GREEN, np.float32) * cm[..., None]
    a[..., 3] = np.maximum(a[..., 3], cm * 255)
    rng = np.random.default_rng(seed)                      # distress: speckle holes in the green ink only
    noise = cv2.GaussianBlur(cv2.resize(rng.uniform(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 1.2)
    greenish = (a[..., 1] > a[..., 0] + 40) & (a[..., 3] > 100)
    holes = greenish & (noise > 0.66)
    a[holes, :3] = np.array(CREAM, np.float32) * 0.9 + a[holes, :3] * 0.1
    o = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    sh = Image.new("RGBA", o.size, (0, 0, 0, 0)); sh.putalpha(o.getchannel("A").point(lambda v: int(v * 0.4)))
    out = Image.new("RGBA", (W + 20, H + 20), (0, 0, 0, 0)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (8, 12)); out.alpha_composite(o)
    return out.rotate(-7, expand=True, resample=Image.BICUBIC)
