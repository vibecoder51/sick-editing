"""fx.py: sakuga-vfx V2 controls and FX as Python-callable RGBA layers for our numpy render loop.

Credit: the effects are sakuga-vfx by Justin Finkelman, MIT License (c) 2026, https://github.com/finktheartist/sakuga-vfx.
We capture them (capture_v2.js, headless Chromium, virtual time, network blocked); their code is not copied here.
Their katakana SFX are switched off at capture time and logged; we draw ENGLISH words (lettering.py) on the same frames.

    from sakuga_v2.fx import Sakuga
    fx = Sakuga("dial", theme="court", x=860, y=420, scale=0.55, t_in=1.20)      # capture once (cached), place on timeline
    fr = fx.over(fr, t)              # fr: float32 RGB 0..255 (1080x1920), t: seconds on your timeline

Sakuga(scene, theme, x, y, scale, t_in, words=True, word_style=..., word_size=..., word_dx/dy, t_out=None, hold_last=False,
       mode="over", set={...})
  scene      a capture_v2.js scene name (see `node capture_v2.js --list`)
  theme      paper (their lavender) | court | fire | ice | gold | toxic | ink   (scenes.js THEMES)
  x, y       where the CONTROL's centre lands (output px). scale 1 = their 3x capture (a 300 css-px control = 900 px wide)
  t_in       timeline second of the trigger (the frame their action fires: SCENE_TRIGGER, usually capture frame 2)
  t_out      optional: from here an accelerating exit (up + fade helper, 0.3 s; docs/11 accelExit)
  hold_last  keep the last captured frame on screen after the capture ends (until t_out)
  set        extra capture params (labels, code, step frames ...), passed as --set k=v
  words      True: English SFX at every logged katakana moment (KATAKANA_EN); a dict {jp_word: "EN!"} overrides;
             False: none. Kai: max ONE word on screen at once -> `only` keeps just those jp words.
"""
import hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from composite import overlay            # noqa: E402  (our blend, premultiplied resize)
import lettering                          # noqa: E402

CACHE = os.environ.get("SAKUGA_V2_CACHE", os.path.join(HERE, "cache"))   # cache/ is git-ignored media (png)
NODE = os.environ.get("NODE", "node")

# their 38 traced words -> basketball English (we draw them; theirs are never shown)
KATAKANA_EN = {
    "don": "BOOM!", "dogon": "SLAM!", "zudon": "SLAM!", "doon": "LAUNCH!", "zubaan": "BOOM!", "dododo": "MAX!",
    "gogo": "RUMBLE...", "gigigi": "CHARGING...", "byun": "VROOM!", "buon": "TURBO!", "bachi": "ZAP!", "ka": "TAP!",
    "kachi": "CLICK!", "kacha": "CLACK!", "kasha": "SNAP!", "pachin": "SNAP!", "gachan": "LOCKED!", "pon": "POP!",
    "bon": "POP!", "shu": "WHOOSH!", "hyun": "WHOOSH!", "shun": "ZIP!", "shupa": "SLICE!", "supa": "SLICE!",
    "shakin": "SLASH!", "zuza": "SKRRT!", "kyu": "SKRRT!", "basha": "SPLASH!", "basa": "FWOOSH!", "bashi": "SMACK!",
    "shubaba": "ZOOM!", "hyururu": "INCOMING!", "shururu": "UNROLL!", "fuwa": "LIFT!", "patapata": "FLAP!",
    "katakata": "TAP TAP", "kira": "SHINE!", "kiraan": "BLING!",
}
WORD_STYLE = {"MAX!": "denied", "TURBO!": "gold", "SLAM!": "impact", "BOOM!": "impact", "ZAP!": "ice", "BLING!": "gold",
              "SHINE!": "gold", "SKRRT!": "hype", "RUMBLE...": "ink", "CHARGING...": "ink"}


def capture(scene, theme="court", fps=30, seed=7, frames=None, **sets):
    """Run capture_v2.js once per unique (scene, theme, params); returns the capture dir (f####.png + meta.json)."""
    args = {"scene": scene, "theme": theme, "fps": fps, "seed": seed, "frames": frames, **{k: str(v) for k, v in sets.items()}}
    code = b"".join(open(os.path.join(HERE, n), "rb").read() for n in ("scenes.js", "capture_v2.js"))   # scene edits bust the cache
    key = hashlib.sha1(json.dumps(args, sort_keys=True).encode() + code).hexdigest()[:10]
    out = os.path.join(CACHE, f"{scene}-{theme}-{key}")
    if os.path.exists(os.path.join(out, "meta.json")):
        return out
    cmd = [NODE, os.path.join(HERE, "capture_v2.js"), "--scene", scene, "--out", out, "--fps", str(fps), "--seed", str(seed),
           "--set", f"theme={theme}"]
    if frames: cmd += ["--frames", str(frames)]
    for k, v in sets.items(): cmd += ["--set", f"{k}={v}"]
    subprocess.check_call(["nice", "-n", "10"] + cmd)
    return out


SCENE_TRIGGER = 2   # capture frame where the scenes fire their action (fx-* scenes: 1)


class Sakuga:
    def __init__(self, scene, theme="court", x=540, y=960, scale=0.5, t_in=0.0, t_out=None, hold_last=False, mode="over",
                 words=True, only=None, word_size=150, word_dx=0, word_dy=-1.0, word_tilt=-8, fps=30, set=None, frames=None,
                 opacity=1.0, pop=False):
        self.dir = capture(scene, theme, fps=fps, frames=frames, **(set or {}))
        self.meta = json.load(open(os.path.join(self.dir, "meta.json")))
        self.paths = sorted(p for p in os.listdir(self.dir) if p.startswith("f") and p.endswith(".png"))
        self.fps, self.x, self.y, self.scale, self.mode, self.opacity = fps, x, y, scale, mode, opacity
        self.t_out, self.hold_last, self.pop, self.t_in = t_out, hold_last, pop, t_in
        self.trigger = 1 if scene.startswith("fx-") else SCENE_TRIGGER
        self.t0 = t_in - self.trigger / fps            # timeline time of capture frame 0
        self.anchor = tuple(self.meta["anchor"])       # control centre in capture px
        self._cache = {}
        # English SFX: one word per logged katakana call, above the control (word_dy x control height), 18 f on screen
        self.words = []
        if words:
            table = dict(KATAKANA_EN, **(words if isinstance(words, dict) else {}))
            bh = self.meta["box"][3] * scale
            for s in self.meta.get("sfx", []):
                if only is not None and s["word"] not in only: continue
                en = table.get(s["word"])
                if not en: continue
                fr = lettering.word_frames(en, 16, style=WORD_STYLE.get(en, "impact"), size=word_size, tilt=word_tilt, exit_frames=5)
                arr = [np.asarray(f, np.float32) / 255.0 for f in fr]
                self.words.append((self.t0 + s["f"] / fps, arr, (x + word_dx, y + word_dy * max(bh, 120) - 20)))
            # Kai: never two words at once -> each word ends when the next starts
            self.words.sort(key=lambda w: w[0])

    def _rgba(self, i):
        if i not in self._cache:
            if len(self._cache) > 48: self._cache.clear()
            self._cache[i] = np.asarray(Image.open(os.path.join(self.dir, self.paths[i])).convert("RGBA"), np.float32) / 255.0
        return self._cache[i]

    def index(self, t):
        i = int(round((t - self.t0) * self.fps))
        if i < 0: return None
        if i >= len(self.paths): return len(self.paths) - 1 if self.hold_last else None
        return i

    def over(self, fr, t):
        i = self.index(t)
        dy, op, sc = 0.0, self.opacity, self.scale
        if self.pop and i is not None:                            # land by moving: 0.6 -> 1.06 -> 1 over 0.2 s from frame 0
            u = (t - self.t0) / 0.2
            if u < 1: sc *= (0.6 + 0.46 * (1 - (1 - u / 0.75) ** 3)) if u < 0.75 else 1.06 - 0.06 * (u - 0.75) / 0.25
        if self.t_out is not None and t >= self.t_out:          # accelExit: up and away, 0.3 s
            u = (t - self.t_out) / 0.3
            if u >= 1: i = None
            dy, op = -260 * u ** 3, op * (1 - u ** 3 * 0.6)
        if i is not None:
            fr = overlay(fr, self._rgba(i), self.x, self.y + dy, scale=sc, mode=self.mode, opacity=op, anchor=self.anchor)
        if self.t_out is not None and t >= self.t_out + 0.3: return fr      # words leave with the control
        for k, (tw, arr, (wx, wy)) in enumerate(self.words):
            j = int(round((t - tw) * self.fps))
            nxt = self.words[k + 1][0] if k + 1 < len(self.words) else None
            if 0 <= j < len(arr) and (nxt is None or t < nxt):
                fr = overlay(fr, arr[j], wx, wy + dy, scale=1.0, mode="over")
        return fr


class Word:
    """One English SFX word (lettering.py) at (x, y) from t_in for n frames: Word("SLAM!", 1.45, 540, 1300).over(fr, t)."""
    def __init__(self, text, t_in, x, y, style="impact", size=170, n=20, tilt=-8, fps=30):
        self.t_in, self.x, self.y, self.fps = t_in, x, y, fps
        self.arr = [np.asarray(f, np.float32) / 255.0 for f in lettering.word_frames(text, n, style=style, size=size, tilt=tilt)]

    def over(self, fr, t):
        j = int(round((t - self.t_in) * self.fps))
        return overlay(fr, self.arr[j], self.x, self.y) if 0 <= j < len(self.arr) else fr


def label(text, size=46, fill=(255, 255, 255), stroke=(17, 12, 28), sw=7, font="Inter-Black.otf"):
    """A plain bold caption still (RGBA float) for questions like 'RATE THIS CROSSOVER' (Inter Black, ink stroke)."""
    from PIL import ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(HERE, "..", "fonts", font), size)
    w, h = int(f.getlength(text)) + sw * 4, int(size * 1.4) + sw * 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((sw * 2, sw), text, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    return np.asarray(im, np.float32) / 255.0


def pop_in(fr, rgba, x, y, t, t_in, t_out=None, dur=0.18):
    """Land a still by moving (scale 0.6 -> 1.06 -> 1 softLand, 0.18 s), leave accelerating (docs/11)."""
    if t < t_in: return fr
    u = (t - t_in) / dur
    s = 1.0 if u >= 1 else (0.6 + 0.46 * (1 - (1 - u) ** 3)) if u < 0.75 else 1.06 - 0.06 * (u - 0.75) / 0.25
    dy, op = 0.0, min(1.0, u * 4)
    if t_out is not None and t >= t_out:
        v = (t - t_out) / 0.25
        if v >= 1: return fr
        dy, op = -200 * v ** 3, 1 - v ** 3
    return overlay(fr, rgba, x, y + dy, scale=s, opacity=op)
