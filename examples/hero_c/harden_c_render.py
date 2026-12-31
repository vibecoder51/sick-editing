"""HERO C — Harden "ankle crime scene" = B's video (the spine) + A's GHOST 1·2·3 on the floor-locked overhead (2026-12-13).

B (Kai: "INSTA send") stays as built: hook, sneaker smoke, close baseline replay, manga impact on the contact, the ANKLES bone
bar that drains on the real stumble and SNAPS, freeze, tape at 4.50 / 4.62 (Kai's clipboard timing), CASE OPEN on "sauce",
Coach "Cross it with THREE STEPS.", ground slam behind Simon, ANKLE ASSASSIN sheriff badge, his lesson untouched, tape returns +
CASE CLOSED on "shoe". Same lines, same fixes, same SFX.
A (Kai: "IN-SANE") is grafted in as the evidence: after the snap and the tape, a short whip to the OVERHEAD replay, court-locked
(court_lock.py, about ±1 px). The tape now lies ON the court (the same scene seen from above), the world is dimmed (B's freeze
look) so the evidence is the only bright thing, and Johnson's collapse leaves 3 GHOST FREEZES of his real silhouette, each one
followed by its numbered evidence cone at his real foot/hand contact: 1 ... 2 ... 3. Freeze on "Too": chalk from his real
silhouette; cone 3 on "much"; the replay resumes and he slides OUT of his own outline; CASE OPEN on "sauce".
Room for it: 0.6 s of the SAME arena crowd repeated inside the pause after "Johnson" (no word touched), so every later beat of
B (Coach, badge, CASE CLOSED) is shifted by exactly +0.6 s and keeps its own timing. Cut from B: the baseline chalk + cone 1 (the
overhead's chalk and cones replace them) and the WITNESS tag (builder-added filler; the ghosts fill that second with evidence).
Props on the overhead are drawn in OUTPUT space (floor homography x zoom), so tape, chalk and cones are crisp on a soft plate.
Usage: python3 -I harden_c_render.py [--still t1,t2,...] [--out path] [--from_t a --to_t b] [--half]"""
import sys, os, math, json, argparse, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/path/to/sick-editing/scripts"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, R, f"{R}/edits", f"{R}/vfx", f"{R}/vfx/sakuga_v2"]
S = "/path/to/work"
HC = f"{S}/heroC"; OUTD = f"{HC}/work"
os.environ.setdefault("SAKUGA_DIR", f"{S}/sk2/repo")
os.environ.setdefault("SAKUGA_V2_CACHE", f"{HC}/work/skcache")            # a COPY of B's capture cache (never B's own dir)
import vidkit as vk
from eases import EASES
from composite import impact_bw
from fx import Sakuga
from ink_kit import BoneBar, SheriffBadge
from court_lock import load as load_lock
from floor_fx import plant, outline_points, warp_rgba, tape_tile, _band

WD = f"{S}/blind/Y2"; N1 = f"{S}/v2/N1"
W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL = (255, 214, 10)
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

# ---- hook (source = @nba clip, 30 fps)  [B, unchanged up to the freeze]
H1 = Ramp(0.10, 3.20)                                   # wide, real speed: the cross, Johnson goes down
T_H2 = H1.dur                                           # 3.10: cut to the close baseline replay
R0 = 392                                                # replay picture starts here (0.5 s before the contact)
F_HIT = 407                                             # the contact: ball crossed, Johnson's ankle rolls
T_HIT = T_H2 + (F_HIT - R0) / FPS                       # 3.60 (commentator: "Down goes ...")
HIT_N = 3                                               # manga impact: 3 held B/W frames (hit-stop)
T_SLOW = T_HIT + HIT_N / FPS
SLOW_V = 0.25                                           # the stumble at 25 %
F_FRZ = 412                                             # Johnson going down, hand to the floor, fully lit
T_FRZ = T_SLOW + (F_FRZ - F_HIT) / FPS / SLOW_V         # ~4.37
# hook audio = B's two pieces, plus 0.6 s of the SAME arena crowd repeated inside the pause after "Johnson" (src 14.20-15.72 is
# crowd only, steady -27..-30 dB): (src0, src1, t0). The repeat is crossfaded over XF s, so no word is touched.
XF = 0.08                                               # seam at src 15.12 -> 14.52 (crowd level within 0.9 dB), output 5.22 (under ghost 1's shutter)
HK_AUD = [(0.10, 3.20, 0.0), (13.00, 15.12 + XF / 2, 3.10), (14.52 - XF / 2, 17.62, 3.10 + 2.12 - XF / 2)]
def hk_t(src): return HK_AUD[2][2] + (src - HK_AUD[2][0])  # output time of a hook-audio source time in the last piece
T_U = round((HK_AUD[2][2] + HK_AUD[2][1] - HK_AUD[2][0]) * FPS) / FPS     # 8.333 (B: 7.733) -> whip to Coach
T_U_B = 232 / 30                                        # B's whip time (B's own freeze push keeps B's exact speed)
T_TOO, T_MUCH = hk_t(15.72), hk_t(16.32)              # 6.42 / 7.02: the shared transcript's word times (B: 5.82 / 6.42), kept for A's beats
T_SAUCE = hk_t(16.94)                                   # 7.64: the MEASURED "s" of "sauce" (sibilant 3-8 kHz onset at src 16.94; whisper
                                                        # medium agrees). The shared transcript (16.72) runs ~0.25 s early, so B's stamp hit "much".
# ---- the overhead (A's ghosts), all inside the hook audio
T_CUT = 4.93                                            # short whip: baseline freeze -> overhead replay (snap done 4.67)
T_F1 = T_TOO                                            # freeze f368 on "Too": chalk from his real silhouette
CHALK_DUR = 0.42
T_CONE3 = T_MUCH                                        # cone 3 on "much"
T_RS = 7.20                                             # replay resumes: he slides out of his own outline
T_OPEN = T_SAUCE                                        # CASE OPEN on "sauce" (B's stamp, B's place)
T_OUT = T_U - 0.23; OUT_D = 0.20                        # CASE OPEN holds ~0.46 s, then leaves just ahead of the whip (B: 0.58 s, 0.26 s exit)
OV1 = solve(lambda v: Ramp(340 / 30, 368 / 30, 0.55, v, 0.25, 0.30), T_F1 - T_CUT)   # ghost/cone every ~0.21 s after the whip settles
F_END = 386
OV2 = solve(lambda v: Ramp(368 / 30, F_END / 30, 0.08, v, 0.0, 0.30), T_U - T_RS)
# ---- Coach (unchanged from B / v6; everything is relative to T_U)
U1 = Ramp(12 / 30, 36 / 30)
U2 = Ramp(36 / 30, 50 / 30, 1.0, 0.5, 0.0, 0.30)
A_P = U1.dur + U2.dur
INS = 0.80                                              # NBA crowd roar on Simon's freeze (B) -> the badge gets ~1 s to read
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
T_F2 = T_U + A_P                                        # Simon freeze
T_SLAM = T_U + U1.dur + U2.t_of(43.5 / 30)              # Simon's hips hit the floor (take A f43-44)
assert 1.46 <= A_P <= 1.85, A_P

def shot(t):
    """-> (src, frame_float, kind, local)"""
    if t < T_H2: return "hk", H1(t) * 30, "wide", t
    if t < T_HIT: return "hk", R0 + (t - T_H2) * FPS, "replay", t - T_H2
    if t < T_SLOW: return "hk", float(F_HIT), "impact", t - T_HIT
    if t < T_FRZ: return "hk", F_HIT + (t - T_SLOW) * FPS * SLOW_V, "slowhk", t - T_SLOW
    if t < T_CUT: return "hk", float(F_FRZ), "F1", t - T_FRZ
    if t < T_F1: return "hk", OV1(t - T_CUT) * 30, "over", t - T_CUT
    if t < T_RS: return "hk", 368.0, "over", t - T_CUT
    if t < T_U: return "hk", OV2(t - T_RS) * 30, "over", t - T_CUT
    a_t = t - T_U
    if a_t < U1.dur: return "ug", U1(a_t) * 30, "play", a_t
    if a_t < A_P: return "ug", U2(a_t - U1.dur) * 30, "slow", a_t - U1.dur
    if t < a2t(A_OUT): return "ug", 50.0, "F2", t - T_F2
    a = A_P + (t - T_RES)
    if a < A_REP: return "ug", max(a * 30, 74.0), "lesson", a          # hold the first OUTDOOR frame under the whip-in (B fix)
    return "ug", min(U5(a - A_REP) * 30, 53.0), "end", a - A_REP   # never blend f54 (its emoji stickers ghosted in v6; B fix)

# ======================================================================= frames
_img = {}
def raw(src, f):
    key = (src, f)
    if key not in _img:
        if src == "hk": p = f"{S}/ship_work/03crime/hk_clean/{f:04d}.jpg"
        elif 12 <= f <= 38: p = f"{N1}/ugc/{f:04d}.jpg"
        elif 80 <= f <= 131: p = f"{N1}/work/cardL/{f:04d}.png"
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
    x = float(x); ft0 = -x * (1 - x) * f01 + x * x * f10; ft1 = (1 - x) ** 2 * f01 - x * (1 - x) * f10
    w0 = cv2.remap(I0, gx + ft0[..., 0], gy + ft0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w1 = cv2.remap(I1, gx + ft1[..., 0], gy + ft1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return w0 * (1 - x) + w1 * x
def frame(src, fl, use_interp):
    f0 = int(math.floor(fl + 1e-6)); x = fl - f0
    if not use_interp or x < 0.08: return raw(src, f0)
    if x > 0.92: return raw(src, f0 + 1)
    return interp(raw(src, f0), raw(src, f0 + 1), *flows(src, f0), x)

def zoom_img(img, z, c):
    if abs(z - 1) < 1e-3: return img
    return cv2.warpAffine(img, cv2.getRotationMatrix2D(c, 0, z), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def zoom3(z, c): return np.vstack([cv2.getRotationMatrix2D(c, 0, z), [0, 0, 1]])
def zpt(p, z, c): return (c[0] + (p[0] - c[0]) * z, c[1] + (p[1] - c[1]) * z)
def sharpen(img, k=0.55, sig=1.6): return np.clip(img * (1 + k) - cv2.GaussianBlur(img, (0, 0), sig) * k, 0, 255)

# ======================================================================= masks (B)
def load_masks(d, key0, scale=1.0):
    tr = json.load(open(f"{d}/track.json")); out = {}
    for i in range(len(tr["times"])):
        m = cv2.imread(f"{d}/mask_{i:05d}.png", 0).astype(np.float32) / 255
        if scale != 1.0: m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        out[key0 + i] = cv2.GaussianBlur(m, (0, 0), 1.5)
    return out
M_SI = load_masks(f"{N1}/work/sam_simon", 43, 1.5)        # Coach frames 43..51 (Simon), SAM 2 (existing)
_jo = cv2.imread(f"{OUTD}/jo412_mask.png", 0).astype(np.float32) / 255     # Johnson @ f412 (B's make_freeze_mask.py, re-run here)
_jo = (cv2.GaussianBlur(_jo, (0, 0), 3) > 0.5).astype(np.float32)
_jo = cv2.morphologyEx(_jo, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
M_JO412 = cv2.GaussianBlur(_jo, (0, 0), 1.5)

def spotlight(img, m, p, local, glow_k=1.0):
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    bg = (img * (1 - 0.72 * p) + gray * 0.72 * p) * (1 - 0.45 * p)
    bg = cv2.GaussianBlur(bg, (0, 0), 0.7 + 4.0 * p)
    if glow_k > 0:
        pulse = 1.0 + 0.22 * math.sin(local * 2 * math.pi * 1.6)
        glow = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((23, 23), np.uint8)), (0, 0), 17) * 1.5 * p * pulse * glow_k, 0, 1)
        bg = bg * (1 - glow[..., None]) + np.array(YEL, np.float32) * glow[..., None]
    return bg * (1 - m[..., None]) + img * m[..., None]

# ======================================================================= the OVERHEAD: court lock + SAM masks (A's caches, read-only)
LOCK, _ = load_lock(f"{S}/hero/work/over_H.json")         # frame -> ref (f368) floor homographies, f338-387, ECC rho 0.89-1.0
REF = 368
def H_at(fl):
    f0 = int(math.floor(fl)); x = fl - f0
    A = LOCK[min(max(f0, 338), 387)]; B = LOCK[min(max(f0 + 1, 338), 387)]
    M = A * (1 - x) + B * x
    return M / M[2, 2]
_mk = {}
def _mask_file(p):
    if p not in _mk:
        m = cv2.imread(p, 0); _mk[p] = None if m is None else cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)
        if len(_mk) > 160: _mk.pop(next(iter(_mk)))
    return _mk[p]
def jo_mask(f):
    if 340 <= f <= 345: return _mask_file(f"{HC}/work/sam/jo_pre/mask_{f - 340:05d}.png")   # C's own SAM 2 run (A's track starts at 346)
    m = _mask_file(f"{S}/hero/sam/jo_over3/mask_{min(f, 386) - 346:05d}.png") if 346 <= f <= 387 else None
    if 366 <= f <= 374:                                   # Y2's full-body masks: union (they hold his arms best)  [A]
        o = _mask_file(f"{WD}/sam_jo/mask_{f - 366:05d}.png"); m = o if m is None else np.maximum(m, o)
    return m
def ha_mask(f):
    """Harden = union of A's three SAM 2 tracks (one click had landed on Johnson's head; A caught it)."""
    if not 346 <= f <= 387: return None
    f = min(f, 386); ms = []
    if f <= 356: ms.append(_mask_file(f"{S}/hero/sam/ha_rev/mask_{356 - f:05d}.png"))
    if f >= 356: ms.append(_mask_file(f"{S}/hero/sam/ha_over/mask_{f - 346:05d}.png"))
    ms.append(_mask_file(f"{S}/hero/sam/ha_over3/mask_{f - 346:05d}.png"))
    ms = [m for m in ms if m is not None]
    return np.maximum.reduce(ms) if ms else None
_Z = np.zeros((H, W), np.float32)
def masks3(f):
    j, h = jo_mask(f), ha_mask(f)
    return np.dstack([j if j is not None else _Z, h if h is not None else _Z, _Z])
def frame_over(fl):
    """overhead plate + live masks (Johnson, Harden); slow-mo frames are flow-interpolated and the masks ride the same flow."""
    f0 = int(math.floor(fl + 1e-6)); x = fl - f0
    if x < 0.08 or x > 0.92:
        f = f0 if x <= 0.92 else f0 + 1; m = masks3(f); return raw("hk", f), m[..., 0], m[..., 1]
    f01, f10 = flows("hk", f0)
    img = interp(raw("hk", f0), raw("hk", f0 + 1), f01, f10, x)
    m = np.clip(interp(masks3(f0), masks3(f0 + 1), f01, f10, x), 0, 1)
    return img, m[..., 0], m[..., 1]
def clean_mask(m, keep=0.05):
    """drop stray specks: keep connected components >= `keep` x the largest  [A]"""
    b = (m > 0.4).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n <= 2: return m
    big = st[1:, 4].max(); ok = np.zeros(n, bool); ok[1:] = st[1:, 4] >= keep * big
    return m * cv2.dilate(ok[lab].astype(np.uint8), np.ones((5, 5), np.uint8))

# ---- the evidence (ref-frame px, A's measurements): ghosts of Johnson's collapse + the numbered cone beside each real contact
GHOSTS = [(346, False), (354, True), (362, False)]      # f346 right foot planted · f354 THE SLIP (key) · f362 knees buckle
CONES = [(1, (438, 957), 350), (2, (588, 1017), 358), (3, (604, 1212), None)]   # cone n drops after that foot LEFT its spot
def t_over(f): return T_CUT + OV1.t_of(f / 30)          # output time at which the overhead shows source frame f
T_GHOST = [t_over(gf) for gf, _ in GHOSTS]
T_CONE = [t_over(cf) if cf else T_CONE3 for _, _, cf in CONES]
_gh = {}
def ghost_src(f):
    if f not in _gh:
        m = clean_mask(jo_mask(f))
        # the broadcast frame cut Johnson at its right edge at f353-359: fade the ghost into that cut (no hard sliced edge)
        ramp = np.clip((W - 1 - np.arange(W, dtype=np.float32)) / 26.0, 0, 1)[None, :]
        _gh[f] = (raw("hk", f).copy(), m, m * ramp, LOCK[f])
    return _gh[f]
def ghost_look(rgb, key):
    """an evidence-photo afterimage: desaturated and pale; the key one (the slip) warm with a yellow edge  [A]"""
    g = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    if key: return g * 0.50 + np.float32([255, 236, 150]) * 0.50
    return g * 0.50 + np.float32([232, 240, 255]) * 0.50
# crime tape lying ON the court (ref px): A's band direction (free-throw-line), placed at the frame's top and bottom like B's bands
u_ft = np.float32([0.969, -0.248])
TAPES = [(np.float32([600, 370]), 1100, 900, 100), (np.float32([760, 1330]), 1100, 900, 100)]
_TT = tape_tile(f"/path/to/sick-editing/assets/props_ink/tape_crime_scene.png")
TEX_K = 2.0                                             # texture px per ref px (the tape is drawn straight to output: crisp)
def _tape_strip(L, wd):
    th = int(wd * TEX_K); tw = int(_TT.width * th / _TT.height)
    tex = np.asarray(_TT.resize((tw, th), Image.LANCZOS), np.float32) / 255
    n = int(math.ceil(L * TEX_K / tw)); return np.ascontiguousarray(np.concatenate([tex] * n, axis=1)[:, :int(L * TEX_K)])
TAPE_GEO = []
for c, back, fwd, wd in TAPES:
    quad, L = _band(c - back * u_ft, c + fwd * u_ft, wd, (W, H)); strip = _tape_strip(L, wd)
    M1 = cv2.getPerspectiveTransform(np.float32([[0, 0], [strip.shape[1], 0], [strip.shape[1], strip.shape[0]], [0, strip.shape[0]]]), quad)
    TAPE_GEO.append((strip, M1))
def tapes_over(out, M_ro):
    for strip, M1 in TAPE_GEO:
        lay = warp_rgba(strip, M_ro @ M1, (W, H)); a = lay[..., 3:4]
        out = lay[..., :3] * 255 * a + out * (1 - a)
    return out
# chalk traced from Johnson's REAL f368 silhouette, drawn in a 2x ref-space crop and warped straight to output  [A's idea]
CH_K, CH_X0, CH_Y0, CH_W, CH_H = 2.0, 540, 760, 620, 640
_chalk_pts = None; _chalk_c = {}
def chalk_alpha(r):
    global _chalk_pts
    if _chalk_pts is None:
        m = np.maximum(jo_mask(368), 0)
        _chalk_pts = outline_points(m, grow=16)
    key = round(r, 3)
    if key not in _chalk_c:
        pts = _chalk_pts; seg = np.hypot(*np.diff(np.vstack([pts, pts[:1]]), axis=0).T); tot = seg.sum(); cum = np.concatenate([[0], np.cumsum(seg)])
        rng = np.random.default_rng(5)
        jit = cv2.GaussianBlur(rng.normal(0, 2.0, (len(pts) + 1, 2)).astype(np.float32), (1, 0), 3)[:len(pts)]
        pj = (pts + jit - [CH_X0, CH_Y0]) * CH_K
        cv = np.zeros((int(CH_H * CH_K), int(CH_W * CH_K)), np.float32)
        k0 = 0.62 * tot; k1 = k0 + r * tot
        def inside(x): return (k0 <= x <= k1) or (k1 > tot and x <= k1 - tot)
        for i in range(len(pts)):
            if inside(cum[i]) or inside(cum[i + 1]):
                p, q = pj[i], pj[(i + 1) % len(pts)]
                cv2.line(cv, tuple(np.round(p * 4).astype(int)), tuple(np.round(q * 4).astype(int)), 1.0, int(11 * CH_K), cv2.LINE_AA, shift=2)
        noise = np.random.default_rng(7).random((cv.shape[0] // 3 + 1, cv.shape[1] // 3 + 1)).astype(np.float32)
        noise = cv2.resize(noise, (cv.shape[1], cv.shape[0]), interpolation=cv2.INTER_NEAREST)
        _chalk_c[key] = np.clip(cv2.GaussianBlur(cv, (0, 0), 1.0) * (0.78 + 0.22 * (noise > 0.2)), 0, 1) * 0.97
        if len(_chalk_c) > 6: _chalk_c.pop(next(iter(_chalk_c)))
    return _chalk_c[key]
CH_M = np.float64([[1 / CH_K, 0, CH_X0], [0, 1 / CH_K, CH_Y0], [0, 0, 1]])      # crop px -> ref px
def chalk_over(out, M_ro, tt):
    if tt < T_F1: return out
    r = ease("softInOut", (tt - T_F1) / CHALK_DUR)
    if r < 0.01: return out
    a = cv2.warpPerspective(chalk_alpha(r), M_ro @ CH_M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    return np.float32([246, 245, 238]) * a + out * (1 - a)
def over_zoom(tt):
    """push in toward the evidence (A's window, anchored at the right edge where Johnson falls)"""
    if tt < T_F1: return 1.14 + (1.36 - 1.14) * ease("softInOut", (tt - T_CUT) / (T_F1 - T_CUT)), (1079, 655)
    return 1.36 + 0.04 * ease("glide", (tt - T_F1) / (T_U - T_F1)), (1079, 655)
def over_mats(fl, tt):
    """-> (frame->output, ref->output, output->ref, frame->ref). From the resume on, the picture is STABILISED to the court
    (frame -> ref first, then the zoom): the broadcast camera tilts up after Harden, but the floor, the tape, the ghosts, the cones
    and the chalk stay still on screen and only Johnson moves, sliding out of his outline. (The window stays inside the source:
    checked f372-386, at most 2 px over the right edge at f386, reflected.)"""
    z, zc = over_zoom(tt); Z3 = zoom3(z, zc); Hc = H_at(fl)
    Mfr = Z3 @ Hc if tt >= T_RS else Z3
    M_ro = Mfr @ np.linalg.inv(Hc)
    return Mfr, M_ro, np.linalg.inv(M_ro), Hc
def dim_plate(img, p):
    """B's crime-scene look, lighter and without blur (the overhead is already soft): the world goes grey, the evidence stays lit."""
    if p <= 0: return img
    g = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None]
    return (img * (1 - 0.66 * p) + g * 0.66 * p) * (1 - 0.34 * p)
def overhead(fl, tt):
    """one overhead output frame (already zoomed): dimmed court + tape on the floor + chalk + ghosts + cones, live players on top."""
    img, mj, mh = frame_over(fl)
    Mfr, M_ro, H_out, Hc = over_mats(fl, tt)
    def wp(a): return cv2.warpPerspective(a, Mfr, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    plate = sharpen(wp(img), 0.45); mj = wp(mj); mh = wp(mh)
    flash = 0.0                                          # evidence-photo flash: the live Johnson is lit for 3 frames at each ghost birth
    for tg in T_GHOST:
        if 0 <= tt - tg < 3 / FPS: flash = max(flash, 1 - (tt - tg) / (3 / FPS))
    if flash > 0: plate = plate * (1 - mj[..., None] * 0.55 * flash) + 255 * mj[..., None] * 0.55 * flash
    dim = dim_plate(plate, 1.0)
    out = tapes_over(dim, M_ro)
    out = chalk_over(out, M_ro, tt)
    for (gf, key), tg in zip(GHOSTS, T_GHOST):           # ghost freezes peel off the live player as the replay passes them
        if tt < tg: continue
        age = tt - tg
        src_rgb, gm, gm_cut, Hg = ghost_src(gf)
        M = M_ro @ Hg
        rgb = cv2.warpPerspective(src_rgb, M, (W, H), flags=cv2.INTER_LINEAR)
        m = cv2.warpPerspective(gm_cut, M, (W, H), flags=cv2.INTER_LINEAR)
        mfull = cv2.warpPerspective(gm, M, (W, H), flags=cv2.INTER_NEAREST)
        gfl = clamp(1 - age / (3 / FPS))                 # 3 bright frames, then the afterimage settles
        look = ghost_look(rgb, key); look = look * (1 - gfl) + 255 * gfl
        alpha = 0.80 if key else 0.72
        a = np.clip(m, 0, 1)[..., None] * (alpha + (1 - alpha) * gfl)
        out = look * a + out * (1 - a)
        edge = cv2.morphologyEx((mfull > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((7, 7) if key else (5, 5), np.uint8)).astype(np.float32)
        e = cv2.GaussianBlur(edge * np.clip(m * 2.2, 0, 1), (0, 0), 1.0)[..., None] * (0.95 if key else 0.75)
        col = np.float32(YEL) if key else np.float32([24, 22, 30])
        out = col * e + out * (1 - e)
    for (num, cpt, _), tc in zip(CONES, T_CONE):         # the numbered evidence cone beside each real contact
        if tt < tc: continue
        d = 1 - ease("softLand", (tt - tc) / (6 / FPS))
        out = plant(out, f"/path/to/sick-editing/assets/props_ink/cone_{num}.png", H_out, cpt, height_ref=104, drop=d)
    out = out * (1 - mh[..., None]) + dim_plate(plate, 0.45) * mh[..., None]   # Harden stands on the scene, half grey (fully grey, the
                                                                                # motion-blurred suspect read as a black smear over ghost 2)
    out = out * (1 - mj[..., None]) + plate * mj[..., None]     # Johnson, the victim: full colour, on top of his own evidence
    return out

# ======================================================================= type (v6, unchanged)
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

# ======================================================================= whips (v6)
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
WHIPS = [(T_CUT, 0.12, 0.24), (T_U, 0.2, 0.27), (a2t(A_OUT), 0.2, 0.27)]   # + C's short replay-to-replay whip

# ======================================================================= VFX layers (B)
KIT = "/path/to/sick-editing/assets/props_ink"
def _shadow(im, off=10, blur=10, a=0.45):
    sh = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    al = im.split()[3].point(lambda v: int(v * a))
    sh.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (2 * blur, 2 * blur), al)
    return sh.filter(ImageFilter.GaussianBlur(blur)), 2 * blur - off
def amul(im, a):
    if a >= 0.999: return im
    return Image.fromarray((np.asarray(im).astype(np.float32) * [1, 1, 1, max(0.0, a)]).astype(np.uint8), "RGBA")

# (1) sneaker smoke off Harden's explosive first step in the live wide (B)
T_SMOKE = 1.60
SMOKE_SRC = (320, 1003)
SMOKE = Sakuga("fx-puffs", theme="ink", x=0, y=0, scale=0.60, t_in=T_SMOKE, words=False, set={"dir": 1})
SMOKE.anchor = (200 * 3, 400 * 3)
def wide_zoom(tt): return 1.16 + 0.10 * ease("glide", tt / T_H2), (260, 980)

# (2) manga impact on the contact + the ANKLES bone bar that drains on real stumble frames and SNAPS (B)
IMPACT_C = (700, 1220)
T_HIT2 = T_SLOW + (409 - F_HIT) / FPS / SLOW_V          # knee buckles
T_HIT3 = T_SLOW + (411 - F_HIT) / FPS / SLOW_V          # hand goes to the floor
T_SNAP = T_FRZ - 0.02
BAR = BoneBar(hits=[(T_HIT, 0.45), (T_HIT2, 0.85), (T_HIT3, 1.0)], t_in=T_H2 + 0.12, snap_t=T_SNAP, scale=0.86)
_HEAD = [(392, 775, 590), (395, 751, 579), (399, 772, 633), (401, 799, 669), (405, 812, 684), (407, 830, 680),
         (409, 865, 682), (411, 905, 684), (412, 933, 714)]   # Johnson's nose (mediapipe), source px
def head_at(fl):
    fs = [h[0] for h in _HEAD]
    return float(np.interp(fl, fs, [h[1] for h in _HEAD])), float(np.interp(fl, fs, [h[2] for h in _HEAD]))
def bar_pos(fl):
    hx, hy = head_at(fl)
    return min(hx - 10, 850), hy - 228

# (3) the crime scene: B's tape bands at 4.50 / 4.62 on the baseline freeze (drawn INTO the picture, so they leave with it on the
#     whip; from above, the same tape lies on the court) -> overhead evidence (above) -> CASE OPEN on "sauce" (B's stamp, B's spot)
T_IN = 4.50
_tape = Image.open(f"{KIT}/tape_crime_scene.png").convert("RGBA"); _tape = _tape.resize((int(_tape.width * 126 / _tape.height), 126), Image.LANCZOS)
TAPE_TOP = _tape.rotate(6.2, expand=True, resample=Image.BICUBIC)
TAPE_BOT = _tape.rotate(4.8, expand=True, resample=Image.BICUBIC)
_open = Image.open(f"{KIT}/stamp_case_open.png").convert("RGBA"); OPEN = _open.resize((380, int(_open.height * 380 / _open.width)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
_STAMP = Image.open(f"{KIT}/stamp_case_closed.png").convert("RGBA")
_STAMP = _STAMP.resize((460, int(_STAMP.height * 460 / _STAMP.width)), Image.LANCZOS)
T_TAPE1, T_TAPE2 = T_IN, T_IN + 0.12
OPEN_XY = (874, 318)                                    # occupancy.py: the only spot no player/ghost/cone/chalk touches from "sauce" to its exit (380 px, B: 440)
def f1_zoom(tt): return 1.0 + 0.08 * ease("cruise", (tt - T_FRZ) / (T_U_B - T_FRZ)), (1040, 980)   # B's push, B's speed
def out_k(tt): return ease("accelExit", clamp((tt - T_OUT) / OUT_D))

def baseline_tapes(img, tt):
    """B's two tape bands slide in on the baseline freeze (drawn into the picture, before the whip)"""
    if tt < T_TAPE1: return img
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    for t0, band, y in ((T_TAPE1, TAPE_TOP, 185), (T_TAPE2, TAPE_BOT, 1640)):
        if tt < t0: continue
        q = ease("softLand", clamp((tt - t0) / 0.30))
        x = int((-band.width - 40) * (1 - q) + (W / 2 - band.width / 2) * q)
        sh, d = _shadow(band, 8, 8, 0.35); yy = int(y - band.height / 2)
        fr.alpha_composite(sh, (x - d, yy - d + 8)); fr.alpha_composite(band, (x, yy))
    return np.asarray(fr.convert("RGB")).astype(np.float32)

def open_stamp(fr, tt):
    """CASE OPEN slams on "sauce" (B's crash-in + damped shake) and leaves before the whip"""
    shake = (0, 0)
    if not (T_OPEN - 3 / FPS <= tt < T_OUT + OUT_D): return shake
    ok = out_k(tt)
    k = (tt - (T_OPEN - 3 / FPS)) / (3 / FPS)
    sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
    im = OPEN.resize((int(OPEN.width * sc), int(OPEN.height * sc)), Image.LANCZOS)
    x = int(OPEN_XY[0] - im.width / 2 + (W + 80 - OPEN_XY[0] + im.width / 2) * ok)
    fr.alpha_composite(im, (x, int(OPEN_XY[1] - im.height / 2)))
    age = tt - T_OPEN
    if 0 <= age < 0.30: shake = (9 * math.sin(age * 40) * (1 - age / 0.30), 6 * math.sin(age * 33) * (1 - age / 0.30))
    return shake

# (4) Simon hits the floor: ground slam (B)
SLAM_SRC = (455, 1735)
SLAM = Sakuga("fx-slam", theme="ink", x=0, y=0, scale=0.80, t_in=T_SLAM, words=False, set={"k": 0.62})
SLAM.anchor = (180 * 3, 400 * 3)
# (5) the badge Coach earns (B)
T_BADGE = T_F2 + 0.06
BADGE = SheriffBadge("ANKLE ASSASSIN", t_in=T_BADGE, t_out=a2t(A_OUT) - 0.36, scale=0.74)
BADGE_XY = (540, 395)

# (6) the end: tape returns + CASE CLOSED on "shoe" (B)
T_STAMP = a2t(8.18)
T_SIMON2 = a2t(A_REP) + U5.t_of(42.5 / 30)
T_TAPE_END = T_SIMON2
def end_props(fr, tt):
    shake = (0, 0)
    if tt >= T_TAPE_END:
        q = ease("softLand", clamp((tt - T_TAPE_END) / 0.30))
        band = TAPE_TOP; x = int((-band.width - 40) * (1 - q) + (W / 2 - band.width / 2) * q)
        sh, d = _shadow(band, 8, 8, 0.35); yy = int(185 - band.height / 2)
        fr.alpha_composite(sh, (x - d, yy - d + 8)); fr.alpha_composite(band, (x, yy))
    if tt >= T_STAMP - 3 / FPS:
        k = (tt - (T_STAMP - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        im = _STAMP.resize((int(_STAMP.width * sc), int(_STAMP.height * sc)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
        cx, cy = 820, 440
        fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        age = tt - T_STAMP
        if 0 <= age < 0.30: shake = (9 * math.sin(age * 40) * (1 - age / 0.30), 6 * math.sin(age * 33) * (1 - age / 0.30))
    return shake

# ======================================================================= render one frame
def render(n):
    tt = n / FPS
    src, fl, kind, local = shot(tt)
    z, zc = 1.0, (W / 2, H / 2)
    shake = (0, 0)
    if kind == "over":
        img = overhead(fl, tt)                           # zoomed inside (props are drawn in output space)
    else:
        interp_ = kind in ("slow", "end", "slowhk")
        img = frame(src, fl, interp_) if kind not in ("F1", "F2", "impact") else raw(src, int(round(fl)))
        if kind == "wide":
            z, zc = wide_zoom(tt)
        if kind == "impact":                               # 3 held frames: inverted -> stark -> stark + punch
            ph = int(round(local * FPS))
            img = impact_bw(img, phase=0 if ph == 0 else 1, center=IMPACT_C, seed=3 + ph)
            z, zc = (1.0, (W / 2, H / 2)) if ph == 0 else (1.03 + 0.02 * ph, IMPACT_C)
        if kind == "slowhk":
            z, zc = 1.0 + 0.03 * ease("softInOut", local / (T_FRZ - T_SLOW)), (860, 960)
            if local < 0.30: shake = (10 * math.sin(local * 38) * (1 - local / 0.30), 7 * math.sin(local * 31) * (1 - local / 0.30))
        if kind == "F1":
            p = clamp(local / 0.35)
            img = spotlight(img, M_JO412, p, local, glow_k=0.0)
            z, zc = f1_zoom(tt); z *= 1.03
        if kind == "slow" and src == "ug":
            z = 1.0 + 0.04 * ease("softInOut", local / U2.dur); zc = (420, 1400)
        if kind == "F2":
            z = 1.04 + 0.09 * clamp(local / (a2t(A_OUT) - T_F2)); zc = (330, 1640)
            img = spotlight(img, M_SI[50], clamp(local / 0.30), local)
        if kind == "end":
            z = 1.0 + 0.05 * ease("glide", local / (A_END - A_REP)); zc = (600, 1350)
        img = zoom_img(img, z, zc)
        if kind == "F1": img = baseline_tapes(img, tt)
    for c, od, idur in WHIPS:
        dx, k = whip_amount(tt, c, od, idur)
        if dx or k > 2: img = apply_whip(img, dx, k)
    # ---- VFX attached to positions in the picture (after zoom, positions mapped through it)  [B]
    if kind == "wide" and SMOKE.index(tt) is not None:
        sx, sy = zpt(SMOKE_SRC, z, zc); SMOKE.x, SMOKE.y = sx, sy; SMOKE.scale = 0.60 * z / 1.2
        img = SMOKE.over(img, tt)
    if src == "ug" and kind in ("play", "slow", "F2") and SLAM.index(tt) is not None:
        sx, sy = zpt(SLAM_SRC, z, zc); SLAM.x, SLAM.y = sx, sy
        SLAM.opacity = 1 - clamp((tt - (T_F2 - 0.10)) / 0.22)
        base = img.copy(); img = SLAM.over(img, tt)
        k = int(round(min(max(fl, 43), 51)))
        mz = zoom_img(M_SI[k], z, zc)[..., None]
        img = img * (1 - mz) + base * mz
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    # ---- the ANKLES bone bar rides above Johnson's head from the replay cut to the snap  [B]
    if T_H2 <= tt < T_CUT:
        bfl = fl if kind != "F1" else float(F_FRZ)
        bx, by = bar_pos(bfl)
        if kind in ("F1", "slowhk", "impact"): bx, by = zpt((bx, by), z, zc)
        im, xy = BAR.layer(tt, bx, by)
        if im is not None: fr.alpha_composite(im, xy)
    sh1 = open_stamp(fr, tt)
    if sh1 != (0, 0): shake = sh1
    im, xy = BADGE.layer(tt, *BADGE_XY)
    if im is not None: fr.alpha_composite(im, xy)
    sh2 = end_props(fr, tt)
    if sh2 != (0, 0): shake = sh2
    if shake != (0, 0):                                  # smooth damped shake (~6 Hz, never a 1-frame jolt), edges reflected
        a = cv2.warpAffine(np.asarray(fr), np.float32([[1, 0, shake[0]], [0, 1, shake[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = Image.fromarray(a)
    # ---- words (B's lines, unchanged)
    phrase(fr, [[("His ankles filed", 104, "white")], [("a ", 104, "white"), ("police report.", 104, "yellow")]],
           2 / FPS, 1.95, tt, 330, hero_k=2)
    phrase(fr, [[("Cross it with", 112, "white")]], a2t(0.02), a2t(0.62), tt, 400)
    phrase(fr, [[("THREE STEPS.", 132, "yellow")]], a2t(0.62), T_F2 - 0.12, tt, 400, hero_k=0, exit_d=0.12)
    phrase(fr, [[("did someone", 84, "white")], [("lose a ", 84, "white"), ("SHOE?", 84, "yellow")]],
           a2t(7.10), TOTAL + 1, tt, 345, cx=300, maxw=520)
    return np.asarray(fr.convert("RGB"))

# ======================================================================= audio (B / v6, + the crowd repeat in the hook)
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
    put(hk, *HK_AUD[0][:2], HK_AUD[0][2], g_hk)                         # B: the wide's own sound, 30 ms fades
    f, x = int(0.03 * sr), int(XF * sr)
    for k_, (s0, s1, t0) in enumerate(HK_AUD[1:]):      # B's "Down goes Johnson ... Too much sauce." split inside the crowd pause:
        seg = hk[int(s0 * sr):int(s1 * sr)].copy() * g_hk   # the two pieces overlap by XF with linear fades = a crowd crossfade
        if k_ == 0: seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-x:] *= np.cos(np.linspace(0, np.pi / 2, x))[:, None]   # equal-power
        else: seg[:x] *= np.sin(np.linspace(0, np.pi / 2, x))[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]   # crowd crossfade
        i0 = int(round(t0 * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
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

TIMES = dict(T_H2=T_H2, T_HIT=T_HIT, T_HIT2=T_HIT2, T_HIT3=T_HIT3, T_FRZ=T_FRZ, T_SNAP=T_SNAP, T_TAPE1=T_TAPE1, T_TAPE2=T_TAPE2,
             T_CUT=T_CUT, G1=T_GHOST[0], C1=T_CONE[0], G2=T_GHOST[1], C2=T_CONE[1], G3=T_GHOST[2], T_F1=T_F1, C3=T_CONE[2],
             T_RS=T_RS, T_OPEN=T_OPEN, T_OUT=T_OUT, T_U=T_U, T_SLAM=T_SLAM, T_F2=T_F2, T_BADGE=T_BADGE, T_OUT2=a2t(A_OUT),
             T_SIMON2=T_SIMON2, T_STAMP=T_STAMP, TOTAL=TOTAL, T_SMOKE=T_SMOKE, OV1_v1=OV1.v1, OV2_v1=OV2.v1)

# ======================================================================= main
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--still", default=""); ap.add_argument("--out", default=f"{OUTD}/hc.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--half", action="store_true"); ap.add_argument("--sheet", default=f"{HC}/chk/stills.jpg")
    ap.add_argument("--full", default="", help="dir: also save each still at full 1080x1920")
    ap.add_argument("--noaudio", action="store_true")
    A = ap.parse_args()
    print(" ".join(f"{k} {v:.2f}" for k, v in TIMES.items()), flush=True)
    if A.still:
        ims = []
        for t in [float(x) for x in A.still.split(",")]:
            full = Image.fromarray(render(int(round(t * FPS))))
            if A.full: os.makedirs(A.full, exist_ok=True); full.save(f"{A.full}/s_{t:05.2f}.png")
            im = full.resize((360, 640)); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (360 * cols, 640 * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * 360, (i // cols) * 640))
        S_.save(A.sheet); sys.exit()
    wav = f"{OUTD}/hc_audio.wav"; build_audio(wav)
    json.dump(TIMES, open(f"{OUTD}/times.json", "w"), indent=1)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    ow, oh = (540, 960) if A.half else (W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if not A.noaudio: cmd += ["-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav]
    cmd += ["-vf", f"scale={ow}:{oh}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
    if not A.noaudio: cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(render(n).tobytes())
        if n % 60 == 0: print(n, flush=True)
    p.stdin.close(); p.wait(); print("done", A.out)
