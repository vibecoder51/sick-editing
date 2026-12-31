"""harden_hero_render.py — Harden "ankle crime scene" HERO, builder A: THE FOOTAGE ENGINE (2026-12-13).

Rule for every effect: the basketball triggers it, it is MADE FROM measured footage (court lock homographies, SAM 2
silhouettes, measured foot plants, measured contact frames), and it delivers the joke. Nothing a CapCut template could do.

Story (same cut, same lines, same audio as v6 y5_render.py; only the replays and the Simon freeze are rebuilt):
  wide (hook "His ankles filed a police report.") -> baseline replay at 88 % so Johnson's legs split ON "Down goes-JOHNSON"
  -> 2-frame manga impact computed from that real frame (speed lines from his sliding ankle) -> overhead replay, COURT-LOCKED:
  crime tape unrolls ON the real floor (4.50, the clipboard's timing), each moment of Johnson's collapse leaves a ghost
  freeze on the court (chronophotography from his real silhouettes, evidence-photo flash) with a numbered evidence cone
  at his real foot/hand contact, the key ghost (the ankle slip) highlighted -> freeze on "Too": chalk traced from his REAL
  fallen silhouette -> replay resumes: Johnson slides out of his own outline while the scene stays glued to the court ->
  "sauce": CASE OPEN stamped INTO the floor -> whip -> Coach "Cross it with THREE STEPS." -> Simon falls -> freeze: the
  same chalk traced from Simon's REAL silhouette (repeat offense) -> his lesson (his own 1·2·3 / Pap) -> his replay ->
  "did someone lose a SHOE?" -> CASE CLOSED.
Floor layer ONLY on the overhead replay: court lock ECC rho 0.84-0.93, court lines coincide across a 400 px pan. Every Coach
shot is handheld (take A wide-angle + camera moving with the fall; outdoor drifting/rotating), so no moving floor layer
there; Simon's chalk sits on a FREEZE frame (static by construction).

Usage: python3 -I harden_hero_render.py [--still t1,t2,...] [--out path] [--from_t T --to_t T] [--half]
Footage paths are scratchpad-only (never in git). Court lock: court_lock.py over the overhead f338-387, ref f368.
"""
import sys, os, math, json, argparse, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/path/to/sick-editing/scripts"
sys.path[:0] = [R, f"{R}/edits", f"{R}/vfx"]
import vidkit as vk
from eases import EASES
from composite import impact_bw
from court_lock import load as load_lock
from floor_fx import FloorLayer, tape_decal, chalk_outline, plant

S = "/path/to/work"; WD = f"{S}/blind/Y2"; N1 = f"{S}/v2/N1"; HW = f"{S}/hero/work"
OD = f"{S}/hero"
W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL = (255, 214, 10)
KIT = "/path/to/sick-editing/assets/props_ink"
def ease(name, x): return float(EASES[name](min(1.0, max(0.0, x))))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ======================================================================= time maps
class Ramp:
    """src(t): starts at src0 with speed v0, ramps linearly to v1 over [r0, r0+rd] (local s); ends when src hits src1."""
    def __init__(s, src0, src1, v0=1.0, v1=1.0, r0=0.0, rd=0.0):
        s.src0, s.src1, s.v0, s.v1, s.r0, s.rd = src0, src1, v0, v1, r0, rd
        lo, hi = 0.0, 60.0
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (m, hi) if s._src(m) < src1 else (lo, m)
        s.dur = hi
    def _src(s, t):
        if t <= s.r0: return s.src0 + s.v0 * t
        x = s.src0 + s.v0 * s.r0
        if s.rd > 0:
            u = min(t - s.r0, s.rd); x += s.v0 * u + (s.v1 - s.v0) * u * u / (2 * s.rd)
            if t - s.r0 <= s.rd: return x
        return x + s.v1 * (t - s.r0 - s.rd)
    def __call__(s, t): return min(s.src1, s._src(t))
    def t_of(s, src):
        lo, hi = 0.0, s.dur
        for _ in range(50):
            m = (lo + hi) / 2; lo, hi = (m, hi) if s._src(m) < src else (lo, m)
        return hi
def solve(make, target, lo=0.05, hi=2.0):
    """bisection on the last speed so the ramp lasts `target` s (longer duration <-> slower)."""
    for _ in range(50):
        m = (lo + hi) / 2; lo, hi = (m, hi) if make(m).dur > target else (lo, m)
    return make(hi)

# ---- hook (source = @nba clip, 30 fps)
H1 = Ramp(0.10, 3.20)                                   # wide, real speed
T_H2 = H1.dur
HK_AUD = [(0.10, 3.20), (13.00, 17.62)]                 # the hook's audio (unchanged from v6)
T_U = round(sum(b - a for a, b in HK_AUD) * FPS) / FPS  # whip to Coach (7.73)
# baseline replay: 88 % so Johnson's legs split (f407) exactly on "Down goes-JOHNSON" (word starts 3.82)
F_SPLIT = 407
T_IMP = 3.82
_v0 = (F_SPLIT - 388) / 30 / (T_IMP - T_H2)             # = 0.88
H2 = Ramp(388 / 30, 413 / 30, _v0, 0.50, (F_SPLIT + 2 - 388) / 30 / _v0, 0.12)
T_H3 = T_H2 + H2.dur
# overhead replay: src f338 -> f368 ramping to slow-mo, freeze lands on "Too" (5.82)
T_F1 = 5.82
H3 = solve(lambda v: Ramp(340 / 30, 368 / 30, 1.0, v, 0.22, 0.40), T_F1 - T_H3)   # f338-339 still carry the burned pill
T_RS = 6.40                                             # resume after the chalk is traced
H4 = solve(lambda v: Ramp(368 / 30, 387.4 / 30, 0.08, v, 0.0, 0.30), T_U - T_RS)
T_OPEN = 6.82                                           # "sauce" -> CASE OPEN stamped into the floor
# ---- Coach (source = his post, 30 fps; a = his audio clock, 0 at T_U)  [unchanged from v6]
U1 = Ramp(12 / 30, 36 / 30)
U2 = Ramp(36 / 30, 50 / 30, 1.0, 0.5, 0.0, 0.30)
A_P = U1.dur + U2.dur
INS = 0.50
A_OUT = 2.20
A_REP = 193 / 30
T_RES = T_U + A_P + INS
def a2t(a): return T_U + a if a <= A_P else T_RES + (a - A_P)
A_END = 9.00
def _u5(v1): return Ramp(16 / 30, 53.9 / 30, 0.70, v1, 20 / 30 / 0.70, 0.35)
_lo, _hi = 0.1, 1.0
for _ in range(40):
    _m = (_lo + _hi) / 2; _lo, _hi = (_m, _hi) if _u5(_m).dur > A_END - A_REP else (_lo, _m)
U5 = _u5(_hi)
TOTAL = a2t(A_END)
T_F2 = T_U + A_P
assert 1.46 <= A_P <= 1.85, A_P

def shot(t):
    """-> (src, frame_float, kind, local)"""
    if t < T_H2: return "hk", H1(t) * 30, "play", t
    if t < T_H3: return "hk", H2(t - T_H2) * 30, "base", t - T_H2
    if t < T_F1: return "hk", H3(t - T_H3) * 30, "over", t - T_H3
    if t < T_RS: return "hk", 368.0, "over", t - T_H3
    if t < T_U: return "hk", H4(t - T_RS) * 30, "over", t - T_H3
    a_t = t - T_U
    if a_t < U1.dur: return "ug", U1(a_t) * 30, "play", a_t
    if a_t < A_P: return "ug", U2(a_t - U1.dur) * 30, "slow", a_t - U1.dur
    if t < a2t(A_OUT): return "ug", 50.0, "F2", t - T_F2
    a = A_P + (t - T_RES)
    if a < A_REP: return "ug", a * 30, "lesson", a
    return "ug", U5(a - A_REP) * 30, "end", a - A_REP

# ======================================================================= frames
_img = {}
def raw(src, f):
    key = (src, f)
    if key not in _img:
        if src == "hk": p = f"{S}/ship_work/03crime/hk_clean/{f:04d}.jpg"   # "James Harden • 2018" LaMa-erased (v4)
        elif 12 <= f <= 38: p = f"{N1}/ugc/{f:04d}.jpg"            # "3 step Crossover" title patched out (v2 N1)
        elif 80 <= f <= 131: p = f"{N1}/work/cardL/{f:04d}.png"     # profile card LaMa-erased, his digits kept
        else: p = f"{N1}/ug/{f:04d}.jpg"
        im = cv2.imread(p)
        if src == "ug": im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        _img[key] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
        if len(_img) > 40: _img.pop(next(iter(_img)))
    return _img[key]
_flow = {}; DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flows(src, f):
    key = (src, f)
    if key not in _flow:
        a = cv2.cvtColor(raw(src, f).astype(np.uint8), cv2.COLOR_RGB2GRAY); b = cv2.cvtColor(raw(src, f + 1).astype(np.uint8), cv2.COLOR_RGB2GRAY)
        a2, b2 = cv2.resize(a, None, fx=.5, fy=.5), cv2.resize(b, None, fx=.5, fy=.5)
        f01 = cv2.resize(DIS.calc(a2, b2, None), (a.shape[1], a.shape[0])) * 2
        f10 = cv2.resize(DIS.calc(b2, a2, None), (a.shape[1], a.shape[0])) * 2
        _flow[key] = (f01, f10)
        if len(_flow) > 4: _flow.pop(next(iter(_flow)))
    return _flow[key]
_grid = None
def interp(I0, I1, f01, f10, x):
    global _grid
    if _grid is None: _grid = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    gx, gy = _grid
    ft0 = -x * (1 - x) * f01 + x * x * f10; ft1 = (1 - x) ** 2 * f01 - x * (1 - x) * f10
    w0 = cv2.remap(I0, gx + ft0[..., 0], gy + ft0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w1 = cv2.remap(I1, gx + ft1[..., 0], gy + ft1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return w0 * (1 - x) + w1 * x
def frame(src, fl, use_interp, mask_fn=None):
    """-> (image, live-player mask or None). Slow-mo frames are flow-interpolated; the masks ride the same flow."""
    f0 = int(math.floor(fl + 1e-6)); x = fl - f0
    if not use_interp or x < 0.08 or x > 0.92:
        f = f0 if x <= 0.92 else f0 + 1
        return raw(src, f), (mask_fn(f) if mask_fn else None)
    I0, I1 = raw(src, f0), raw(src, f0 + 1); f01, f10 = flows(src, f0)
    img = interp(I0, I1, f01, f10, x)
    m = None
    if mask_fn:
        m0, m1 = mask_fn(f0), mask_fn(f0 + 1)
        if m0 is not None and m1 is not None:
            m = np.clip(interp(np.dstack([m0] * 3), np.dstack([m1] * 3), f01, f10, x)[..., 0], 0, 1)
        else: m = m0 if x < 0.5 else m1
    return img, m

def zoom_img(img, z, c):
    if abs(z - 1) < 1e-3: return img
    return cv2.warpAffine(img, cv2.getRotationMatrix2D(c, 0, z), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def cam_img(img, z, c):
    """virtual camera: a zoom-z window centred on source point c, clamped inside the frame (no border ever shows)."""
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(c[0], hw), W - hw); cy = min(max(c[1], hh), H - hh)
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
# the wide: follow the measured centre of Harden + Johnson (source px, read on f3/48/63/73/83/93) so the crossover and
# the fall read on a phone. Keyframes in output s (= (f - 3) / 30).
WIDE_KEYS = [(0.0, 300, 830), (1.5, 320, 820), (2.0, 600, 800), (2.33, 670, 795), (2.67, 690, 795), (3.1, 650, 795)]
# (y sits above the players' centre so the action is mid-screen and the HOU score bug, src y >= ~1650, never enters)
def wide_cam(t):
    ts = [k[0] for k in WIDE_KEYS]; u = np.clip(t, 0, ts[-1])
    i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, u, side="right") - 1)))
    a = (u - ts[i]) / (ts[i + 1] - ts[i]); a = a * a * (3 - 2 * a)            # smoothstep per segment: no jerks
    cx = WIDE_KEYS[i][1] + (WIDE_KEYS[i + 1][1] - WIDE_KEYS[i][1]) * a
    cy = WIDE_KEYS[i][2] + (WIDE_KEYS[i + 1][2] - WIDE_KEYS[i][2]) * a
    z = 1.18 + 0.14 * ease("softInOut", t / 1.2)
    return z, (cx, cy)
def sharpen(img, k=0.55, sig=1.6):
    return np.clip(img * (1 + k) - cv2.GaussianBlur(img, (0, 0), sig) * k, 0, 255)

# ======================================================================= court lock + masks (overhead f338-387, ref f368)
LOCK, _ = load_lock(f"{HW}/over_H.json")
REF = 368
def H_at(fl):
    """floor homography (frame -> ref) at a fractional source frame: blend the two neighbours (normalised)."""
    f0 = int(math.floor(fl)); x = fl - f0
    A = LOCK[min(max(f0, 338), 387)]; B = LOCK[min(max(f0 + 1, 338), 387)]
    M = A * (1 - x) + B * x
    return M / M[2, 2]
_mk = {}
def _mask_file(p):
    if p not in _mk:
        m = cv2.imread(p, 0); _mk[p] = None if m is None else cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)
        if len(_mk) > 120: _mk.pop(next(iter(_mk)))
    return _mk[p]
def jo_mask(f):
    m = _mask_file(f"{S}/hero/sam/jo_over3/mask_{min(f, 386) - 346:05d}.png") if 346 <= f <= 387 else None
    if 366 <= f <= 374:                                   # Y2's full-body masks: union (they hold his arms best)
        o = _mask_file(f"{WD}/sam_jo/mask_{f - 366:05d}.png"); m = o if m is None else np.maximum(m, o)
    return m
def ha_mask(f):
    """Harden = union of three SAM 2 tracks (overlap-safe for occlusion): reverse track f356->346 (he is behind Johnson there),
    the first track from f356 on (before that it held Johnson's head), and a partial track of his visible patches."""
    if not 346 <= f <= 387: return None
    f = min(f, 386); ms = []
    if f <= 356: ms.append(_mask_file(f"{S}/hero/sam/ha_rev/mask_{356 - f:05d}.png"))
    if f >= 356: ms.append(_mask_file(f"{S}/hero/sam/ha_over/mask_{f - 346:05d}.png"))
    ms.append(_mask_file(f"{S}/hero/sam/ha_over3/mask_{f - 346:05d}.png"))
    ms = [m for m in ms if m is not None]
    return np.maximum.reduce(ms) if ms else None
def live_mask(f):
    a, b = jo_mask(f), ha_mask(f)
    if a is None and b is None: return None
    return np.clip((a if a is not None else 0) + (b if b is not None else 0), 0, 1)

# ======================================================================= the crime scene ON the court (ref-frame px)
u_ft = np.float32([0.969, -0.248])                      # free-throw-line direction in the ref view (left -> right)
TAPES = [  # (centre, length back, length fwd, width, t_in)
    (np.float32([600, 400]), 1100, 900, 100, 4.50),     # upper tape, between the half-court logo and Harden
    (np.float32([760, 1275]), 1100, 900, 100, 4.62),    # lower tape, across the lane under Johnson's feet
]
TAPE_DUR = 0.34
# ghost freezes of Johnson's collapse (source frame, key). Key = the slip.
GHOSTS = [(346, False), (354, True), (362, False)]
# evidence cones: (number, floor point in ref px, cause frame). Measured by red-shoe detection inside his SAM mask, mapped
# through the court lock: right shoe planted (506,897) @f346 -> slid to (648,1045) @f354 -> (875,1220) @f368; left shoe +
# hand hit the floor at the lane corner (656,1184) @f366. Cones stand BESIDE each contact (never on the shoe).
# Each cone drops only after that foot has LEFT its spot (f350 / f358 / the hand at f366), never under a live shoe, timed into
# the gaps between the ghost flashes so one thing lands at a time: ghost 4.32, tape 4.50/4.62, key ghost 4.66, cone 1 5.02,
# ghost 5.32, cone 2 5.55, chalk on "Too" 5.82, cone 3 on "much" 6.22, CASE OPEN on "sauce" 6.82.
CONES = [(1, (438, 957), 5.02), (2, (588, 1017), 5.55), (3, (604, 1212), 6.22)]   # spots chosen by an occupancy search (no live player over them after the drop)
def t_of_src(f):
    """output time at which the overhead replay shows source frame f (H3 part)."""
    return T_H3 + H3.t_of(f / 30)
_gh = {}
def clean_mask(m, keep=0.05):
    """drop stray specks: keep connected components >= `keep` x the largest (SAM leaves crumbs near other players)."""
    b = (m > 0.4).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n <= 2: return m
    big = st[1:, 4].max(); ok = np.zeros(n, bool); ok[1:] = st[1:, 4] >= keep * big
    return m * cv2.dilate(ok[lab].astype(np.uint8), np.ones((5, 5), np.uint8))
def ghost_src(f):
    if f not in _gh: _gh[f] = (raw("hk", f).copy(), clean_mask(jo_mask(f)), LOCK[f])
    return _gh[f]
JO_REF = None
CHALK_DUR = 0.42
STAMP_OPEN = Image.open(f"{KIT}/stamp_case_open.png").convert("RGBA")
OPEN_C, OPEN_W, OPEN_ROT = (492, 606), 310, 11         # where CASE OPEN is stamped into the floor (ref px), width, angle
_tape = {}; _chalk = {}
def floor_layer(tt):
    global JO_REF
    if JO_REF is None: JO_REF = jo_mask(REF)
    L = FloorLayer((W, H)); any_ = False
    for k, (c, back, fwd, wd, t0) in enumerate(TAPES):
        if tt < t0: continue
        r = round(ease("softLand", (tt - t0) / TAPE_DUR), 3)
        if (k, r) not in _tape:
            _tape[(k, r)] = tape_decal(f"{KIT}/tape_crime_scene.png", c - back * u_ft, c + fwd * u_ft, wd, reveal=r)
            if len(_tape) > 8: _tape.pop(next(iter(_tape)))
        L.add(_tape[(k, r)]); any_ = True
    if tt >= T_F1:
        r = round(ease("softInOut", (tt - T_F1) / CHALK_DUR), 3)
        if r > 0.01:
            if r not in _chalk:
                _chalk[r] = chalk_outline(JO_REF, grow=16, width=17, reveal=r, start=0.62, grain=0.2)
                if len(_chalk) > 4: _chalk.pop(next(iter(_chalk)))
            L.add(_chalk[r]); any_ = True
    if tt >= T_OPEN - 3 / FPS:
        k = (tt - (T_OPEN - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        w = int(OPEN_W * sc); im = STAMP_OPEN.resize((w, int(STAMP_OPEN.height * w / STAMP_OPEN.width)), Image.LANCZOS)
        im = im.rotate(OPEN_ROT, expand=True, resample=Image.BICUBIC)
        a = np.asarray(im, np.float32) / 255; a[..., 3] *= 0.93          # ink in the floor, not a sticker on top
        dec = np.zeros((H, W, 4), np.float32); x0 = int(OPEN_C[0] - im.width / 2); y0 = int(OPEN_C[1] - im.height / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + im.width), min(H, y0 + im.height)
        dec[ya:yb, xa:xb] = a[ya - y0:yb - y0, xa - x0:xb - x0]
        L.add(dec); any_ = True
    return L if any_ else None
def ghost_look(rgb, key):
    """an evidence-photo ghost: desaturated, cool and pale; the key one keeps some colour."""
    g = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    if key: return g * 0.55 + np.float32([255, 236, 150]) * 0.45      # the slip: same afterimage, warm + a yellow edge
    return g * 0.55 + np.float32([225, 236, 255]) * 0.45
def overhead(img, fl, tt, mlive):
    """composite the court-locked crime scene onto an overhead source frame (before zoom)."""
    Hc = H_at(fl); orig = img.copy(); out = img
    L = floor_layer(tt)
    if L is not None: out = L.over(out, Hc)
    for gf, key in GHOSTS:                               # ghost freezes peel off the live player as the replay passes them
        tg = t_of_src(gf)
        if tt < tg: continue
        age = tt - tg
        src_rgb, gm, Hg = ghost_src(gf)
        M = np.linalg.inv(Hc) @ Hg
        rgb = cv2.warpPerspective(src_rgb, M, (W, H), flags=cv2.INTER_LINEAR)
        m = cv2.warpPerspective(gm, M, (W, H), flags=cv2.INTER_LINEAR)
        flash = clamp(1 - age / (3 / FPS))               # evidence-photo flash: 3 frames bright, then the ghost settles
        look = ghost_look(rgb, key); look = look * (1 - flash) + 255 * flash
        alpha = 0.70 if key else 0.62
        a = np.clip(m, 0, 1)[..., None] * (alpha + (1 - alpha) * flash)
        out = look * a + out * (1 - a)
        edge = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((7, 7) if key else (5, 5), np.uint8)).astype(np.float32)
        e = cv2.GaussianBlur(edge, (0, 0), 1.0)[..., None] * (0.95 if key else 0.7)
        col = np.float32(YEL) if key else np.float32([24, 22, 30])
        out = col * e + out * (1 - e)
    for num, cpt, cf in CONES:                           # numbered evidence cone beside the real contact point
        tc = cf
        if tt < tc: continue
        d = 1 - ease("softLand", (tt - tc) / (6 / FPS))
        out = plant(out, f"{KIT}/cone_{num}.png", Hc, cpt, height_ref=112, drop=d)
    if mlive is not None:                                # live players stand ON the scene
        out = out * (1 - mlive[..., None]) + orig * mlive[..., None]
    return out
def over_zoom(tt):
    """push in to the freeze framing (window x 300-1080, y 182-1568 of the ref view = z 1.385 about (1079, 655))."""
    if tt < T_F1: return 1.12 + (1.385 - 1.12) * ease("softInOut", (tt - T_H3) / (T_F1 - T_H3)), (1079, 655)
    return 1.385 + 0.04 * ease("glide", (tt - T_F1) / (T_U - T_F1)), (1079, 655)

# ======================================================================= Simon's freeze: chalk from his REAL silhouette
M_SI50 = cv2.resize(cv2.imread(f"{N1}/work/sam_simon/mask_00007.png", 0), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
def f2_zoom(local): return 1.04 + 0.09 * clamp(local / (a2t(A_OUT) - T_F2)), (330, 1640)
_simon_chalk = {}
def simon_chalk(r):
    key = round(r, 3)
    if key not in _simon_chalk:
        dec = chalk_outline(M_SI50, grow=14, width=17, reveal=r, start=0.0, seed=9, grain=0.2)
        b = np.zeros((H, W), np.float32); b[:34] = 1; b[-34:] = 1; b[:, :34] = 1; b[:, -34:] = 1
        dec[..., 3] *= 1 - b                              # no chalk along the picture edges (the body continues off-screen)
        _simon_chalk[key] = dec
        if len(_simon_chalk) > 4: _simon_chalk.pop(next(iter(_simon_chalk)))
    return _simon_chalk[key]

# ======================================================================= type (unchanged from v6)
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def word(text, size, color="white", stroke=0):
    def run_txt(txt):
        col = vk.COL.get(color, vk.COL["white"]); f = ImageFont.truetype(FB, size); bb = f.getbbox(txt, stroke_width=stroke)
        im = Image.new("RGBA", (bb[2] + 2 * stroke + 4, int(size * 1.25) + 2 * stroke), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((stroke, stroke + int(size * 0.05)), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        return im
    def mk():
        runs, buf = [], ""
        for ch in text:
            if ord(ch) in (0xFE0F, 0x200D): continue
            if vk.is_emoji(ch):
                if buf.strip(): runs.append(run_txt(buf.rstrip()))
                buf = ""; runs += vk.run_imgs(ch, size, (255, 255, 255, 255))
            else: buf += ch
        if buf.strip(): runs.append(run_txt(buf))
        gap = int(size * 0.18); w = sum(r.width for r in runs) + gap * (len(runs) - 1); h = max(r.height for r in runs)
        im = Image.new("RGBA", (w + 48, h + 48), (0, 0, 0, 0)); x = 24
        for r in runs: im.alpha_composite(r, (x, 24 + (h - r.height) // 2)); x += r.width + gap
        sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(im.split()[3].point(lambda v: int(v * 0.65)))
        o = Image.new("RGBA", (im.width + 16, im.height + 16), (0, 0, 0, 0))
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (6, 10)); o.alpha_composite(im, (0, 0)); return o
    return cached(("w", text, size, color, stroke), mk)
def paste(fr, im, cx, cy, a=1.0, sc=1.0):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def line_words(words, gap=-44, maxw=1000, stroke=0):
    ims = [word(t, s, c, stroke) for t, s, c in words]
    tot = sum(i.width for i in ims) + gap * (len(ims) - 1); k = min(1.0, maxw / tot)
    if k < 0.999: ims = [i.resize((max(1, int(i.width * k)), max(1, int(i.height * k))), Image.LANCZOS) for i in ims]; gap *= k
    tot = sum(i.width for i in ims) + gap * (len(ims) - 1); x = -tot / 2; xs = []
    for i in ims: xs.append(x + i.width / 2); x += i.width + gap
    return ims, xs
def phrase(fr, lines, t_in, t_out, tt, y0, cx=W / 2, maxw=1000, stroke=7, hero_k=None, exit_d=0.0):
    if not (t_in <= tt < t_out + exit_d): return
    dy_out = 0.0; a_out = 1.0
    if tt >= t_out:
        q = ease("accelExit", (tt - t_out) / exit_d); dy_out = -140 * q; a_out = 1 - q
    y = y0; k = 0
    for ln in lines:
        ims, xs = cached(("ph", str(ln), stroke, maxw), lambda: line_words(ln, gap=-50, maxw=maxw, stroke=stroke))
        for im, x in zip(ims, xs):
            age = tt - t_in - (k * 3) / FPS
            if age >= 0:
                p = ease("snapSettle" if k == hero_k else "softLand", age / (12 / FPS))
                paste(fr, im, cx + x, y + 40 * (1 - p) + dy_out, a=(0.2 + 0.8 * clamp(age / (5 / FPS))) * a_out)
            k += 1
        y += int(ln[0][1] * 1.13)

# ======================================================================= whips
def whip_amount(tt, c, out_d=0.2, in_d=0.27):
    if c - out_d <= tt < c:
        p = ease("accelExit", (tt - (c - out_d)) / out_d); return -p * W * 0.18, 3 + p * 135
    if c <= tt < c + in_d:
        q = ease("whip", (tt - c) / in_d); return (1 - q) * W * 0.18, (1 - q) * 140
    return 0.0, 0.0
def apply_whip(img, dx, k):
    if abs(dx) < 0.5 and k < 2: return img
    img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    k = int(k) | 1
    return cv2.blur(img, (k, 1)) if k > 2 else img
WHIPS = [T_U, a2t(A_OUT)]

# ======================================================================= CASE CLOSED (unchanged from v6: ink stamp on "shoe")
T_STAMP = a2t(8.10)
_STAMP = Image.open(f"{KIT}/stamp_case_closed.png").convert("RGBA")
_STAMP = _STAMP.resize((460, int(_STAMP.height * 460 / _STAMP.width)), Image.LANCZOS)
def end_props(fr, tt):
    shake = (0, 0)
    if tt >= T_STAMP - 3 / FPS:
        k = (tt - (T_STAMP - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        im = _STAMP.resize((int(_STAMP.width * sc), int(_STAMP.height * sc)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
        cx, cy = 820, 440
        fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        age = tt - T_STAMP
        if 0 <= age < 0.25: shake = (int(9 * math.sin(age * 90) * (1 - age / 0.25)), int(6 * math.cos(age * 77) * (1 - age / 0.25)))
    return shake

# ======================================================================= render one frame
IMP_CENTRE = (520, 1180)                                 # Johnson's sliding left ankle at f407-408 (source px)
def render(n):
    tt = n / FPS
    src, fl, kind, local = shot(tt)
    shake = (0, 0)
    z, zc = 1.0, (W / 2, H / 2)
    if src == "hk" and kind == "over":
        img, ml = frame("hk", fl, True, live_mask)
        img = overhead(img, fl, tt, ml)
        z, zc = over_zoom(tt)
        img = sharpen(zoom_img(img, z, zc), 0.45)
        age = tt - T_OPEN
        if 0 <= age < 0.22: shake = (int(8 * math.sin(age * 90) * (1 - age / 0.22)), int(5 * math.cos(age * 77) * (1 - age / 0.22)))
    elif src == "hk" and kind == "base":
        img, _ = frame("hk", fl, True)
        if F_SPLIT - 0.5 <= fl < F_SPLIT + 1.5:            # the 2 impact frames, computed from THIS real frame (f407, f408)
            fi = F_SPLIT if fl < F_SPLIT + 0.5 else F_SPLIT + 1
            img = impact_bw(raw("hk", fi), phase=fi - F_SPLIT, center=IMP_CENTRE)
        age = tt - (T_H2 + H2.t_of((F_SPLIT + 1.5) / 30))
        if 0 <= age < 0.2: k = 1 - age / 0.2; shake = (int(14 * k * (-1) ** n), int(9 * k * (-1) ** (n // 2)))
    elif src == "hk":
        img = raw("hk", int(round(fl)))
        z, zc = wide_cam(tt)
        img = sharpen(cam_img(img, z, zc), 0.35)
    else:
        if kind == "F2":
            img = raw("ug", 50)
            r = ease("softInOut", (local - 0.06) / 0.40)
            if r > 0.01:
                L = FloorLayer((W, H)); L.add(simon_chalk(r))
                img = L.over(img, np.eye(3))              # a freeze frame: no lock needed, static by construction
            z, zc = f2_zoom(local)
        else:
            img, _ = frame("ug", fl, kind in ("slow", "end"))
            if kind == "slow": z, zc = 1.0 + 0.04 * ease("softInOut", local / U2.dur), (420, 1400)
            if kind == "end": z, zc = 1.0 + 0.05 * ease("glide", local / (A_END - A_REP)), (600, 1350)
        img = zoom_img(img, z, zc)
    for c in WHIPS:
        dx, k = whip_amount(tt, c)
        if dx or k > 2: img = apply_whip(img, dx, k)
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    sh2 = end_props(fr, tt)
    if sh2 != (0, 0): shake = sh2
    if shake != (0, 0):                                   # shift with reflected borders (np.roll wrapped the lane onto the top edge)
        a = np.asarray(fr)
        fr = Image.fromarray(cv2.warpAffine(a, np.float32([[1, 0, shake[0]], [0, 1, shake[1]]]), (W, H), borderMode=cv2.BORDER_REFLECT))
    # ---- words (unchanged lines and timing)
    phrase(fr, [[("His ankles filed", 104, "white")], [("a ", 104, "white"), ("police report.", 104, "yellow")]],
           2 / FPS, 1.95, tt, 330, hero_k=2)
    phrase(fr, [[("Cross it with", 112, "white")]], a2t(0.02), a2t(0.62), tt, 400)
    phrase(fr, [[("THREE STEPS.", 132, "yellow")]], a2t(0.62), a2t(A_OUT) - 0.12, tt, 400, hero_k=0, exit_d=0.12)
    phrase(fr, [[("did someone", 84, "white")], [("lose a ", 84, "white"), ("SHOE?", 84, "yellow")]],
           a2t(7.10), TOTAL + 1, tt, 345, cx=300, maxw=520)
    return np.asarray(fr.convert("RGB"))

# ======================================================================= audio (unchanged from v6)
def build_audio(path):
    import soundfile as sf
    hk, sr = sf.read(f"{WD}/hk48.wav", dtype="float32"); ug, sr2 = sf.read(f"{WD}/ug48.wav", dtype="float32")
    assert sr == sr2 == 48000
    n = int(round(TOTAL * sr)); out = np.zeros((n, 2), np.float32)
    def put(buf, s0, s1, t0, gain=1.0, fade=0.03):
        seg = buf[int(s0 * sr):int(s1 * sr)].copy() * gain
        f = int(fade * sr); r = np.linspace(0, 1, f)[:, None]
        seg[:f] *= r; seg[-f:] *= r[::-1]
        i0 = int(round(t0 * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
    def rms(x): return float(np.sqrt((x ** 2).mean()))
    g_hk = rms(ug[:int(8.6 * sr)]) / rms(hk[int(3 * sr):int(15 * sr)]) * 0.9
    t = 0.0
    for a, b in HK_AUD: put(hk, a, b, t, g_hk); t += b - a
    seg = ug[:int(A_P * sr)].copy(); d0 = int((A_P - 0.26) * sr)
    if A_P - 0.26 < 1.44: d0 = int(1.46 * sr)
    env = np.ones(len(seg), np.float32); k = len(seg) - d0
    if k > 0: env[d0:] = np.interp(np.arange(k), [0, int(0.05 * sr), k], [1, 0.32, 0.32])
    seg *= env[:, None]
    f = int(0.01 * sr); seg[-f:] *= np.linspace(1, 0, f)[:, None]
    i0 = int(round(T_U * sr)); out[i0:i0 + len(seg)] += seg
    put(hk, 14.50, 14.50 + INS + 0.06, T_U + A_P, g_hk * 1.3, fade=0.02)
    seg = ug[int(A_P * sr):].copy(); f = int(0.04 * sr); seg[:f] *= np.linspace(0, 1, f)[:, None]
    i0 = int(round(T_RES * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
    c0 = a2t(8.20); seg = hk[int(14.50 * sr):int((14.50 + TOTAL - c0) * sr)].copy() * g_hk
    env = np.interp(np.arange(len(seg)) / sr, [0, T_STAMP - c0, TOTAL - c0], [0.0, 1.0, 0.8]).astype(np.float32)
    i0 = int(round(c0 * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += (seg * env[:, None])[:i1 - i0]
    f = int(0.12 * sr); out[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(path, out, sr)

def timeline():
    d = dict(T_H2=T_H2, T_IMP=T_IMP, T_H3=T_H3, H3_v1=H3.v1, T_F1=T_F1, T_RS=T_RS, H4_v1=H4.v1, T_OPEN=T_OPEN, T_U=T_U,
             T_F2=T_F2, F2_end=a2t(A_OUT), T_SHOE=a2t(7.10), T_STAMP=T_STAMP, TOTAL=TOTAL)
    d.update({f"ghost_{gf}": t_of_src(gf) for gf, _ in GHOSTS}); d.update({f"cone{n}": cf for n, _, cf in CONES})
    return d

# ======================================================================= main
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--still", default=""); ap.add_argument("--out", default=f"{OD}/hero_draft.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--half", action="store_true"); ap.add_argument("--sheet", default=f"{OD}/stills.jpg")
    ap.add_argument("--wav", default=f"{OD}/hero_audio.wav")
    A = ap.parse_args()
    print(" ".join(f"{k} {v:.3f}" for k, v in timeline().items()), flush=True)
    if A.still:
        ims = []
        for t in [float(x) for x in A.still.split(",")]:
            im = Image.fromarray(render(int(round(t * FPS)))).resize((360, 640)); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (360 * cols, 640 * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * 360, (i // cols) * 640))
        S_.save(A.sheet); print(A.sheet); sys.exit()
    build_audio(A.wav)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    ow, oh = (540, 960) if A.half else (W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", A.wav, "-vf", f"scale={ow}:{oh}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-shortest", "-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(render(n).tobytes())
        if n % 60 == 0: print(n, flush=True)
    p.stdin.close(); p.wait(); print("done", A.out)
