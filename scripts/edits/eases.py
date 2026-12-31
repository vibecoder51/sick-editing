"""The 12 measured eases (motionmaxxing, ~4,300 pro moves from 53 frame-accurate moments) as numpy functions.

Source: github.com/Tejashmakwana/motionmaxxing references/motion.md §2 (Apache-2.0). Shapes are fitted to the
published anchor points (% of travel done at t = 10/25/50/75 %). Every function maps t in [0,1] -> progress
(1.0 = on the mark; overshoot eases go above 1). Works on floats and numpy arrays.

| ease        | % done @10/25/50/75 | frames@30 p25/med/p75 | use it for                                              |
|-------------|---------------------|-----------------------|---------------------------------------------------------|
| cruise      | 10/25/50/75         | 6 / 9 / 16            | drift, Ken Burns creep, counters, fades                 |
| glide       | 16/39/69/91         | 7 / 10 / 18           | all-purpose lands, camera push                          |
| softInOut   | 4/17/50/83          | 6 / 9 / 16            | opacity/blur ramps, colour ramps                        |
| softLand    | 30/59/85/95         | 6 / 12 / 21           | text rises, labels, panels (85% are entries)            |
| gentleIn    | 1/6/24/55           | 6 / 9 / 17            | exits, blur-out starts, slow push into a cut            |
| snapSettle  | 54/84/96/98         | 6 / 11 / 29           | HERO entries (hook word, verdict), end question         |
| whip        | 23/52/83/97         | 8 / 13 / 21           | big fast moves; whip entry half (7-8 f)                 |
| accelExit   | 0/3/16/47           | 9 / 13 / 19           | leaving; whip departing half, ends at peak speed on cut |
| crashOut    | 0/0/6/32            | 11 / 17 / 31          | camera pull-off that ends in a hard cut at full speed   |
| popOver     | 10/46/96/108        | 11 / 15 / 27          | small late lean past the mark (peak 1.08 @ t .72)       |
| crashIn     | 91/118/110/103      | 9 / 10 / 27           | SLAM: touches the mark at once, passes, relaxes         |
| bounceHard  | 13/62/138/139       | 11 / 22 / 28          | big overshoot, <1% of pro moves: once per film max      |

Rules of thumb (motion.md R1.1-R1.11): entries 12 f (0.40 s), opacity 6 f, blur 7 f, exits 13-14 f.
Land = ease-out, leave = ease-in. Overshoot on <9% of moves. ONE visible spring per film.
"""
import numpy as np

_E34 = 1.0 - np.exp(-3.4)


def _c(t):
    return np.clip(np.asarray(t, dtype=float), 0.0, 1.0)


def cruise(t):
    return _c(t)


def glide(t):
    return 1.0 - (1.0 - _c(t)) ** 1.7


def softInOut(t, p=1.56):
    t = _c(t)
    return np.where(t < 0.5, 0.5 * (2 * t) ** p, 1.0 - 0.5 * (2 * (1 - t)) ** p)


def softLand(t):
    return (1.0 - np.exp(-3.4 * _c(t))) / _E34


def gentleIn(t):
    return _c(t) ** 2.07


def snapSettle(t):
    t = _c(t)
    return 0.9 * (1.0 - np.exp(-9.0 * t)) / (1.0 - np.exp(-9.0)) + 0.1 * t


def whip(t):
    return 1.0 - (1.0 - _c(t)) ** 2.5


def accelExit(t):
    return _c(t) ** 2.6


def crashOut(t):
    return _c(t) ** 4.0


def _pchip(xs, ys):
    """Monotone cubic (Fritsch-Carlson) through anchor points -> function."""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    h = np.diff(xs); d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = d[0]; m[-1] = d[-1]

    def f(t):
        t = _c(t); scalar = t.ndim == 0; t = np.atleast_1d(t)
        k = np.clip(np.searchsorted(xs, t, side='right') - 1, 0, len(xs) - 2)
        x0 = xs[k]; hk = h[k]; s = (t - x0) / hk
        h00 = 2 * s**3 - 3 * s**2 + 1; h10 = s**3 - 2 * s**2 + s
        h01 = -2 * s**3 + 3 * s**2; h11 = s**3 - s**2
        y = h00 * ys[k] + h10 * hk * m[k] + h01 * ys[k + 1] + h11 * hk * m[k + 1]
        return y[0] if scalar else y
    return f


popOver = _pchip([0, .10, .25, .50, .72, .85, 1.0], [0, .10, .46, .96, 1.08, 1.045, 1.0])
crashIn = _pchip([0, .10, .27, .50, .75, .90, 1.0], [0, .91, 1.18, 1.10, 1.03, 1.0, 1.0])
bounceHard = _pchip([0, .10, .25, .50, .62, .75, 1.0], [0, .13, .62, 1.38, 1.48, 1.39, 1.0])

EASES = dict(cruise=cruise, glide=glide, softInOut=softInOut, softLand=softLand, gentleIn=gentleIn,
             snapSettle=snapSettle, whip=whip, accelExit=accelExit, crashOut=crashOut,
             popOver=popOver, crashIn=crashIn, bounceHard=bounceHard)

# median durations in seconds (frames@30 / 30) — scale by fps when building per-frame tracks
DUR = dict(cruise=.30, glide=.33, softInOut=.30, softLand=.40, gentleIn=.30, snapSettle=.37, whip=.43,
           accelExit=.43, crashOut=.57, popOver=.50, crashIn=.33, bounceHard=.73)


def tween(t_now, t_start, dur, a, b, ease='softLand'):
    """Value at time t_now of a move from a to b starting at t_start lasting dur seconds."""
    p = EASES[ease]((np.asarray(t_now, float) - t_start) / max(dur, 1e-6))
    return a + (b - a) * p


if __name__ == '__main__':
    for n, f in EASES.items():
        print(f"{n:11s}", ' '.join(f"{float(f(x))*100:5.0f}" for x in (.1, .25, .5, .75, 1.0)))
