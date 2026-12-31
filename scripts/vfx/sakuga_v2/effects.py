"""effects.py: the TOP 8 sakuga-vfx V2 pieces, ported as reusable basketball effects (Python-callable RGBA layers).

Credit: sakuga-vfx by Justin Finkelman, MIT License (c) 2026, https://github.com/finktheartist/sakuga-vfx — captured with
capture_v2.js (virtual time, network blocked, katakana off). Their code is not copied; our part is the trigger scripts,
the basketball labels, the recolour themes, the English SFX and the placement API.

Every function returns a Group; in your render loop:  fr = group.over(fr, t)   (fr float32 RGB 0..255, t = timeline s)
All times are timeline seconds. x, y = where the control's centre lands. Keep them OFF the action:
small, to the side, gone (t_out) before the make. One English word on screen at a time.

  rate_this(t_in, x, y, ask="RATE THIS CROSSOVER")           star-rating: hover charge, Z-slash, cross-nova gleam on 5
  pin_code(code, at, x, y, ask="COUNT THE STEPS")             otp: each cell stamps on a real footfall, finisher on the 4th
  step_counter(steps, x, y, start=0)                          stepper: digits roll up on afterimages at each footfall
  speedometer(t_in, x, y)                                     dial: Calm -> Turbo -> 2.0 MAX Overdrive burst + redline shake
  damage_bar(t_in, t_full, x, y, text="Ankle damage")         progress: storm cloud rides the fill, burst + "done" label
  defender_brain(plan, x, y, error=True)                      agent-status: Thinking... -> lightning -> ✕ ERROR
  ground_slam(t_in, x, y)                                     groundSlamSmoke + yutaponCubes + impactRays (a body hits the floor)
  sneaker_smoke(t_in, x, y, direction=1)                      brakeDust + puffs + smokePlume (first step / plant foot)
"""
from fx import Sakuga, Word, label, pop_in

FPS = 30


class Group:
    def __init__(self, *items): self.items = [i for i in items if i is not None]
    def over(self, fr, t):
        for it in self.items: fr = it.over(fr, t)
        return fr


class Label:
    """Question caption that lands by moving and leaves accelerating."""
    def __init__(self, text, t_in, x, y, t_out=None, size=48):
        self.rgba, self.t_in, self.y, self.t_out = label(text, size=size), t_in, y, t_out
        w = self.rgba.shape[1]
        self.x = min(max(x, 48 + w / 2), 1080 - 56 - w / 2)          # keep inside the safe margins
    def over(self, fr, t): return pop_in(fr, self.rgba, self.x, self.y, t, self.t_in, self.t_out)


def _cf(t, t_in, trigger=2):
    """timeline second -> capture frame index for a scene whose frame `trigger` sits at t_in."""
    return int(round((t - t_in) * FPS)) + trigger


def rate_this(t_in, x=540, y=330, scale=0.9, ask="RATE THIS CROSSOVER", t_out=None, theme="gold", n=5, words=False):
    fx = Sakuga("star-rating", theme=theme, x=x, y=y, scale=scale, t_in=t_in, t_out=t_out, hold_last=True, pop=True,
                set={"n": n}, frames=60, words={"kiraan": "BLING!"} if words else False, only={"kiraan"}, word_dy=-0.9)
    cap = Label(ask, t_in - 0.12, x, y - 120 * scale / 0.9, t_out=t_out, size=52) if ask else None
    return Group(fx, cap)


def pin_code(code, at, x=540, y=600, scale=0.45, ask="COUNT THE STEPS", t_show=None, t_out=None, theme="court", words=True):
    """code: 4 chars (digits or ✓), at: 4 timeline seconds (one per cell)."""
    t_show = at[0] - 0.6 if t_show is None else t_show
    frames = [_cf(t, t_show) for t in at]
    fx = Sakuga("otp", theme=theme, x=x, y=y, scale=scale, t_in=t_show, t_out=t_out, hold_last=True, pop=True,
                set={"code": code, "at": ",".join(map(str, frames))}, frames=frames[-1] + 40,
                words={"don": "LEGAL!"} if words else False, only={"don"}, word_size=130, word_dy=-1.2)
    cap = Label(ask, t_show, x, y - 130 * scale / 0.45, t_out=t_out, size=40) if ask else None
    return Group(fx, cap)


def step_counter(steps, x=250, y=640, scale=0.5, start=0, t_show=None, t_out=None, theme="ice", words=False):
    t_show = steps[0] - 0.8 if t_show is None else t_show
    frames = [_cf(t, t_show) for t in steps]
    fx = Sakuga("stepper", theme=theme, x=x, y=y, scale=scale, t_in=t_show, t_out=t_out, hold_last=True, pop=True,
                set={"value": start, "steps": ",".join(map(str, frames))}, frames=frames[-1] + 24, words=words)
    return Group(fx)


def speedometer(t_in, x=300, y=1540, scale=0.5, t_out=None, theme="fire", word="max"):
    """the needle starts moving at t_in; Turbo ~0.3 s later, 2.0 MAX Overdrive burst ~0.43 s after t_in."""
    only = {"dododo"} if word == "max" else ({"buon"} if word == "turbo" else set())
    fx = Sakuga("dial", theme=theme, x=x, y=y, scale=scale, t_in=t_in, t_out=t_out, hold_last=True, pop=True,
                words=True, only=only, word_size=140, word_dy=-1.05)
    return Group(fx)


def damage_bar(t_in, t_full, x=540, y=300, scale=0.62, text="Ankle damage", done="Ankles: gone ✓", to=1.0, t_out=None,
               theme="court", words=True, ask="ANKLE DAMAGE"):
    f1 = _cf(t_full, t_in)
    fx = Sakuga("progress", theme=theme, x=x, y=y, scale=scale, t_in=t_in, t_out=t_out, hold_last=True, pop=True,
                set={"text": text, "done": done, "f1": f1, "to": to}, frames=f1 + 40,
                words={"don": "GONE!"} if words else False, only={"don"}, word_size=130, word_dy=-0.2, word_dx=330)
    cap = Label(ask, t_in, x - 120, y - 70 * scale / 0.62, t_out=t_out, size=44) if ask else None   # the control shows no label
    return Group(fx, cap)


def defender_brain(plan, x=330, y=380, scale=0.9, error=True, labels=None, t_out=None, theme="ink", words=False, ask="DEFENDER.EXE"):
    """plan: [(state, timeline s)], states idle | thinking | tool | streaming | done (done + error=True -> red ✕ label)."""
    t_show = plan[0][1] - 0.1
    lab = {"thinking": "Thinking...", "tool": "Processing...", "streaming": "Loading ankles...", "done": "ERROR"}
    lab.update(labels or {})
    spec = ",".join(f"{s}@{_cf(t, t_show)}" for s, t in plan)
    fx = Sakuga("agent-status", theme=theme, x=x, y=y, scale=scale, t_in=t_show, t_out=t_out, hold_last=True, pop=True,
                set=dict(lab, plan=spec, error=int(error)), frames=_cf(plan[-1][1], t_show) + 40, words=words)
    cap = Label(ask, t_show, x, y - 105 * scale / 0.9, t_out=t_out, size=40) if ask else None
    return Group(fx, cap)


def ground_slam(t_in, x, y, scale=0.5, theme="ink", word="TIMBER!", word_xy=None):
    fx = Sakuga("fx-slam", theme=theme, x=x, y=y, scale=scale, t_in=t_in, words=False)
    fx.anchor = (180 * 3, 400 * 3)          # the slam origin in the capture (scene params x=180, y=400 css px)
    w = Word(word, t_in + 0.03, *(word_xy or (x, y - 330 * scale / 0.5)), style="impact", size=150) if word else None
    return Group(fx, w)


def sneaker_smoke(t_in, x, y, scale=0.5, direction=1, theme="ink", word=None):
    fx = Sakuga("fx-puffs", theme=theme, x=x, y=y, scale=scale, t_in=t_in, words=False, set={"dir": direction})
    fx.anchor = (200 * 3, 400 * 3)          # the foot point in the capture (scene params x=200, y=400 css px)
    w = Word(word, t_in + 0.03, x, y - 260, style="hype", size=130) if word else None
    return Group(fx, w)
