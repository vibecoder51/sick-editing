"""express_kit.py: the Coach Express joke objects in the Coach Universe comic INK (same look as hero B's ink_kit.py).

    from express_kit import ElevatorPanel, ReturnLabel
    el = ElevatorPanel()                       # steel bezel, 4 screws, black screen, plate "COACH EXPRESS"
    im = el.render("7", arrow=1, prev="6", slide=0.4, flash=0.0)     # PIL RGBA (floor label, arrow +1/-1/0, slide 0..1 from prev)
    lab = ReturnLabel().img                    # inked shipping sticker: RETURN TO SENDER + U-turn arrow + barcode + fine print

ElevatorPanel = generic game UI (a height / jump meter) turned into a real-world object everyone knows: an elevator floor
indicator. The renderer drives its number with the defender's MEASURED height, so the joke is made from the footage.
Everything here is our own drawing (no brand, game or courier marks; the plate reads our fictional "COACH EXPRESS").
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from ink_kit import ink_compose, inked_text, ticks_layer, alpha_mul, BANGERS, ANTON, INK, YEL, CREAM, RED, WHITE, clamp, ease_out

STEEL = (190, 198, 210)
STEEL_L = (226, 231, 238)
SCREEN = (30, 30, 38)
GREEN = (64, 212, 96)
LED = (255, 206, 40)


def _rr(W, H, box, r):
    im = Image.new("L", (W * 2, H * 2), 0)
    ImageDraw.Draw(im).rounded_rectangle([v * 2 for v in box], r * 2, fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255


class ElevatorPanel:
    PW, PH = 360, 250          # bezel size at scale 1

    def __init__(self, seed=41, plate="COACH EXPRESS"):
        self.seed, self.pad = seed, 30
        W, H = self.PW + 2 * self.pad, self.PH + 2 * self.pad
        self.size = (W, H)
        p = self.pad
        bez = _rr(W, H, (p, p, p + self.PW, p + self.PH), 40)
        sx0, sy0, sx1, sy1 = p + 30, p + 28, p + self.PW - 30, p + self.PH - 58
        self.scr = (sx0, sy0, sx1, sy1)
        ring = _rr(W, H, (sx0 - 7, sy0 - 7, sx1 + 7, sy1 + 7), 26)
        scr = _rr(W, H, (sx0, sy0, sx1, sy1), 20)
        screws = np.zeros((H, W), np.float32); sring = np.zeros((H, W), np.float32)
        for x, y in ((p + 16, p + 16), (p + self.PW - 16, p + 16), (p + 16, p + self.PH - 16), (p + self.PW - 16, p + self.PH - 16)):
            cv2.circle(sring, (int(x), int(y)), 9, 1.0, -1, cv2.LINE_AA); cv2.circle(screws, (int(x), int(y)), 5, 1.0, -1, cv2.LINE_AA)
        arr = ink_compose([(bez, STEEL), (sring, INK), (screws, STEEL_L), (ring, INK), (scr, SCREEN)], (H, W), stroke=9,
                          shadow=(10, 13, 0.42), seed=seed, wob=1.5)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        d.line([(p + 44, p + 12), (p + self.PW * 0.55, p + 12)], fill=(255, 255, 255, 170), width=5)    # cel shine on the bezel
        d.line([(p + 12, p + 46), (p + 12, p + self.PH * 0.45)], fill=(255, 255, 255, 120), width=4)
        f = ImageFont.truetype(ANTON, 25)
        d.text((W / 2, p + self.PH - 30), plate, font=f, fill=INK + (215,), anchor="mm")
        self.base = im
        self._num, self._arr, self._ding = {}, {}, None

    def _digits(self, s, col):
        k = (s, col)
        if k not in self._num:
            sx0, sy0, sx1, sy1 = self.scr
            sz = 150 if len(s) == 1 else 128
            self._num[k] = inked_text(s, sz, col, BANGERS, tilt=0, shadow=False, seed=self.seed + len(self._num) % 3)
        return self._num[k]

    def _arrow(self, d, col):
        k = (d, col)
        if k not in self._arr:
            S = 120; m = np.zeros((S, S), np.float32)
            if d > 0: pts = [(S / 2, 14), (S - 14, S / 2 + 6), (S / 2 + 18, S / 2 + 6), (S / 2 + 18, S - 14), (S / 2 - 18, S - 14), (S / 2 - 18, S / 2 + 6), (14, S / 2 + 6)]
            else: pts = [(x, S - y) for x, y in [(S / 2, 14), (S - 14, S / 2 + 6), (S / 2 + 18, S / 2 + 6), (S / 2 + 18, S - 14), (S / 2 - 18, S - 14), (S / 2 - 18, S / 2 + 6), (14, S / 2 + 6)]]
            cv2.fillPoly(m, [np.array(pts, np.int32)], 1.0, cv2.LINE_AA)
            self._arr[k] = Image.fromarray(ink_compose([(m, col)], (S, S), stroke=5, shadow=None, seed=self.seed + 9, wob=0.8), "RGBA")
        return self._arr[k]

    def render(self, label, arrow=0, prev=None, slide=1.0, flash=0.0, arrow_pulse=1.0):
        """label: '7' / 'G'. arrow +1 up (green), -1 down (red), 0 none. prev + slide<1: the old number slides out
        (up when going up) while the new one slides in, clipped to the screen. flash 0..1: the DING (screen goes cream)."""
        im = self.base.copy()
        sx0, sy0, sx1, sy1 = self.scr
        sw, sh = sx1 - sx0, sy1 - sy0
        lay = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        fl = flash > 0.5
        col = RED if fl else LED
        if fl:
            lay.paste(Image.new("RGBA", (sw, sh), CREAM + (255,)), (0, 0))
        ax = 0
        if arrow:
            a = self._arrow(arrow, INK if fl else (GREEN if arrow > 0 else RED))
            if arrow_pulse < 1: a = alpha_mul(a, arrow_pulse)
            lay.alpha_composite(a, (12, (sh - a.height) // 2)); ax = 52
        cx = (sw + ax + (100 if arrow else 0)) / 2 if arrow else sw / 2
        if arrow: cx = 120 + (sw - 120) / 2
        dirn = 1 if arrow >= 0 else -1
        if prev is not None and slide < 1 and prev != label:
            u = ease_out(slide)
            o = self._digits(prev, col); n = self._digits(label, col)
            lay.alpha_composite(o, (int(cx - o.width / 2), int(sh / 2 - o.height / 2 - dirn * u * sh)))
            lay.alpha_composite(n, (int(cx - n.width / 2), int(sh / 2 - n.height / 2 + dirn * (1 - u) * sh)))
        else:
            n = self._digits(label, col)
            lay.alpha_composite(n, (int(cx - n.width / 2), int(sh / 2 - n.height / 2)))
        mask = Image.fromarray((_rr(sw, sh, (0, 0, sw, sh), 20) * 255).astype(np.uint8), "L")
        clip = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); clip.paste(lay, (0, 0), mask)
        # faint LED glow (only on the dark screen)
        if not fl:
            g = clip.getchannel("A").filter(ImageFilter.GaussianBlur(9))
            glow = Image.new("RGBA", (sw, sh), LED + (0,)); glow.putalpha(g.point(lambda v: int(v * 0.35)))
            glow2 = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); glow2.paste(glow, (0, 0), mask)
            im.alpha_composite(glow2, (sx0, sy0))
        im.alpha_composite(clip, (sx0, sy0))
        return im

    def ding_burst(self):
        if self._ding is None:
            b = Image.open("/path/to/sick-editing/assets/props_ink/sfx_ding.png").convert("RGBA")
            self._ding = b.resize((int(b.width * 0.62), int(b.height * 0.62)), Image.LANCZOS)
        return self._ding


class ReturnLabel:
    """Inked shipping sticker that gets slapped onto the blocked dunker: red header RETURN TO SENDER, a big U-turn arrow,
    barcode, fine print for pausers (COACH EXPRESS / TO: THE RIM / REASON: NO PUMP FAKE). -> .img PIL RGBA"""
    def __init__(self, w=560, h=330, seed=57, tilt=-7):
        pad = 40; W, H = w + 2 * pad, h + 2 * pad
        body = _rr(W, H, (pad, pad, pad + w, pad + h), 18)
        hdr = _rr(W, H, (pad + 16, pad + 16, pad + w - 16, pad + 108), 10)
        arr = ink_compose([(body, CREAM), (hdr, RED)], (H, W), stroke=8, shadow=(9, 12, 0.45), seed=seed, wob=1.4)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        f = ImageFont.truetype(BANGERS, 78); t = "RETURN TO SENDER"
        tw = f.getlength(t)
        if tw > w - 60: f = ImageFont.truetype(BANGERS, int(78 * (w - 60) / tw))
        d.text((pad + w / 2, pad + 62), t, font=f, fill=WHITE + (255,), anchor="mm", stroke_width=3, stroke_fill=INK + (255,))
        # U-turn arrow (ink) on the left of the lower part
        A = 150; am = np.zeros((A, A), np.float32)
        cv2.ellipse(am, (A // 2 + 6, A // 2), (44, 40), 0, 180, 360, 1.0, 22, cv2.LINE_AA)       # the bend (top half ring)
        cv2.line(am, (A // 2 + 50, A // 2), (A // 2 + 50, A - 22), 1.0, 22, cv2.LINE_AA)          # right leg going down? no: left leg
        cv2.line(am, (A // 2 - 38, A // 2), (A // 2 - 38, A - 40), 1.0, 22, cv2.LINE_AA)
        tri = np.array([[A // 2 - 70, A - 52], [A // 2 - 6, A - 52], [A // 2 - 38, A - 8]], np.int32)
        cv2.fillPoly(am, [tri], 1.0, cv2.LINE_AA)
        ai = Image.fromarray(ink_compose([(am, RED)], (A, A), stroke=6, shadow=None, seed=seed + 3, wob=1.0), "RGBA")
        im.alpha_composite(ai, (pad + 14, pad + 128))
        # barcode
        rng = np.random.default_rng(seed); x = pad + 190
        while x < pad + w - 30:
            bw = int(rng.choice([4, 4, 7, 10])); d.rectangle((x, pad + 132, x + bw, pad + 212), fill=INK + (255,)); x += bw + int(rng.choice([4, 6, 8]))
        ff = ImageFont.truetype(ANTON, 30)
        d.text((pad + 190, pad + 236), "COACH EXPRESS  ·  TO: THE RIM", font=ff, fill=INK + (255,), anchor="lm")
        d.text((pad + 190, pad + 280), "REFUSED BY RECIPIENT", font=ff, fill=RED + (255,), anchor="lm")
        self.img = im.rotate(tilt, expand=True, resample=Image.BICUBIC)
        self.img = self.img.crop(self.img.getbbox())


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "/path/to/work/heroE/chk/kitE.png"
    el = ElevatorPanel()
    tiles = [el.render("G"), el.render("3", 1), el.render("7", 1, prev="6", slide=0.45), el.render("8", 0, flash=1.0),
             el.render("4", -1), ReturnLabel().img]
    Wt = sum(t.width for t in tiles) + 20 * len(tiles); Ht = max(t.height for t in tiles) + 40
    S = Image.new("RGBA", (Wt, Ht), (70, 150, 110, 255)); x = 10
    for t in tiles: S.alpha_composite(t, (x, 20)); x += t.width + 20
    b = el.ding_burst(); S.alpha_composite(b, (Wt - b.width - 10, 10))
    S.convert("RGB").save(out); print(out)
