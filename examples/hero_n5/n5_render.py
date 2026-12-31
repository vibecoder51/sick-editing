"""HERO N5 — "Don't be him": BALL STUCK -> the RESCUE LADDER (2026-12-13, hero-B formula).

ONE STORY: the NBA part is the incident (a breakaway self-lob flies over the backboard and lodges on top of it, beside the
shot clock; he hangs on an empty rim). Coach's part is the rescue: his 3 legal layups (Beginner -> FIBA -> NBA) build the
ladder the hook asked for, and RESCUED closes it the moment his ball drops through the net.
  hook "He needed a / LADDER."  -> toss: GHOST BALLS 1·2·3 peel off the real ball (camera-locked chronophotography) + dotted
  flight trail -> rim grab: 3-frame manga impact -> "?" -> camera finds the ball STUCK -> freeze: red ring, HELP! bubble,
  sweat -> his empty cupped palms: the dashed EMPTY SLOT (game inventory silhouette) -> whip -> the inked RESCUE LADDER
  (level-progress bar) lands; each rung fills on his real finish -> his make -> ladder top ball gets a check + RESCUED stamp.
Sources: hook = Kai's blooper compilation shaq.mp4 @ 203.8 s (frames night/N5/work/hk, 59.94 fps, 1920x1080; strobe flashes
blended out); Coach = "3 Legal Layups" VIDEO_ID.mp4 (his own labels, header and voice, untouched).
Usage: python3 -I n5_render.py [--still t1,t2,..] [--sheet path] [--out path] [--from_t a --to_t b] [--noaudio]"""
import sys, os, math, json, argparse, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
R = "/path/to/sick-editing/scripts"
sys.path[:0] = [HERE, R, f"{R}/edits", f"{R}/vfx"]
import vidkit as vk
from eases import EASES
from composite import impact_bw
import cam
from ink_kit import ticks_layer, alpha_mul
from n5_kit import num_tag, qmark, sweat_drop, HelpBubble, EmptySlot, RescueLadder, stamp_rescued

S = "/path/to/work"; HK = f"{S}/night/N5/work/hk"; WK = f"{S}/heroN5/work"
SHAQ = f"{S}/coach/shaq/shaq.mp4"; HK_T0 = 203.8; LADV = f"{S}/coach/anatomy/vids/VIDEO_ID.mp4"
W, H, FPS, HFPS = 1080, 1920, 30, 60000 / 1001
SC = H / 1080.0                                           # 9:16 crop of the 1080p broadcast: 607.5 x 1080 src px -> 1080 x 1920
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL = (255, 214, 10); REDC = (232, 32, 42)
def ease(name, x): return float(EASES[name](min(1.0, max(0.0, x))))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ======================================================================= time maps
class Ramp:
    """src(t) in SOURCE FRAMES: starts at src0 with speed v0 (x real time), ramps linearly to v1 over [r0, r0+rd]; ends at src1."""
    def __init__(s, src0, src1, v0=1.0, v1=1.0, r0=0.0, rd=0.0, fps=HFPS):
        s.src0, s.src1, s.v0, s.v1, s.r0, s.rd, s.fps = src0, src1, v0, v1, r0, rd, fps
        lo, hi = 0.0, 60.0
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (m, hi) if s._src(m) < src1 else (lo, m)
        s.dur = hi
    def _src(s, t):
        f = s.fps
        if t <= s.r0: return s.src0 + s.v0 * t * f
        x = s.src0 + s.v0 * s.r0 * f
        if s.rd > 0:
            u = min(t - s.r0, s.rd); x += (s.v0 * u + (s.v1 - s.v0) * u * u / (2 * s.rd)) * f
            if t - s.r0 <= s.rd: return x
        return x + s.v1 * (t - s.r0 - s.rd) * f
    def __call__(s, t): return min(s.src1, s._src(t))
    def t_of(s, src):
        lo, hi = 0.0, s.dur
        for _ in range(50):
            m = (lo + hi) / 2; lo, hi = (m, hi) if s._src(m) < src else (lo, m)
        return hi

SRC_A0 = 50                                               # Reed dribbling up the floor on the break (audio clock starts here; the booth's previous clip ends 0.1 s before)
SEG_A = Ramp(SRC_A0, 146)                                 # approach, real speed
SEG_B = Ramp(146, 206, 1.0, 0.45, 0.0, 0.30)              # the toss: speed ramp to 45 % while the ball climbs over the board
F_GRAB = 206                                              # his hands hit the EMPTY rim
IMP_N = 3                                                 # manga impact: 3 held B/W frames
SEG_E = Ramp(206, 306)                                    # hang on the rim + the broadcast camera tilts up and finds the ball
F_STUCK = 306                                             # freeze: the ball lodged on top beside the shot clock + the empty rim below
FZ_D = 1.30                                               # cut to his hands right after the booth's "...did you wrong."
SEG_G = Ramp(414, 488)                                    # his reaction: staring into his empty cupped hands
T_B = SEG_A.dur; T_IMP = T_B + SEG_B.dur; T_E = T_IMP + IMP_N / FPS; T_FZ = T_E + SEG_E.dur
T_G = T_FZ + FZ_D; T_U = round((T_G + SEG_G.dur) * FPS) / FPS          # whip to Coach
U0 = 0.0                                                  # Coach clip from his f0 (his first word "Dribble" is at 0.50 s: room for the ladder's clank)
U_END = 264 / 30                                          # his last frame: the ball through the net
HOLD = 0.35
def u2t(u): return T_U + (u - U0)
T_HOLD = u2t(U_END); TOTAL = round((T_HOLD + HOLD) * FPS) / FPS

def shot(t):
    """-> (src, frame_float, kind, local)"""
    if t < T_B: return "hk", SEG_A(t), "approach", t
    if t < T_IMP: return "hk", SEG_B(t - T_B), "toss", t - T_B
    if t < T_E: return "hk", float(F_GRAB), "impact", t - T_IMP
    if t < T_FZ: return "hk", SEG_E(t - T_E), "hang", t - T_E
    if t < T_G: return "hk", float(F_STUCK), "stuck", t - T_FZ
    if t < T_U: return "hk", SEG_G(t - T_G), "hands", t - T_G
    u = U0 + (t - T_U)
    if u < U_END: return "ug", u * 30, "coach", u
    return "ug", 264.0, "hold", t - T_HOLD
def t_of_src(f):
    """output time at which the hook reaches source frame f (first pass only, approach/toss/hang)"""
    if f <= 146: return SEG_A.t_of(f)
    if f <= 206: return T_B + SEG_B.t_of(f)
    return T_E + SEG_E.t_of(f)

# ======================================================================= frames
STROBE = {173: (172, 174), 203: (202, 204), 238: (237, 240), 239: (237, 240)}    # arena photo flashes -> blended
_img = {}
def raw_hk(i):
    i = int(max(0, min(719, i)))
    if i not in _img:
        if i in STROBE:
            a, b = STROBE[i]; A = cv2.imread(f"{HK}/{a:04d}.jpg").astype(np.float32); B = cv2.imread(f"{HK}/{b:04d}.jpg").astype(np.float32)
            w = (i - a) / (b - a); im = A * (1 - w) + B * w
        else: im = cv2.imread(f"{HK}/{i:04d}.jpg").astype(np.float32)
        _img[i] = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2RGB).astype(np.float32)
        if len(_img) > 24: _img.pop(next(iter(_img)))
    return _img[i]
_ug = {}
def raw_ug(f):
    f = int(max(0, min(264, f)))
    if f not in _ug:
        _ug[f] = cv2.cvtColor(cv2.imread(f"{WK}/ug/{f + 1:04d}.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
        if len(_ug) > 8: _ug.pop(next(iter(_ug)))
    return _ug[f]
_flow = {}; DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def hk_at(fl, interp):
    f0 = int(math.floor(fl + 1e-6)); x = fl - f0
    if not interp or x < 0.08: return raw_hk(f0)
    if x > 0.92: return raw_hk(f0 + 1)
    if f0 not in _flow:
        a = cv2.cvtColor(raw_hk(f0).astype(np.uint8), cv2.COLOR_RGB2GRAY); b = cv2.cvtColor(raw_hk(f0 + 1).astype(np.uint8), cv2.COLOR_RGB2GRAY)
        a2, b2 = cv2.resize(a, None, fx=.5, fy=.5), cv2.resize(b, None, fx=.5, fy=.5)
        _flow[f0] = (cv2.resize(DIS.calc(a2, b2, None), (a.shape[1], a.shape[0])) * 2, cv2.resize(DIS.calc(b2, a2, None), (a.shape[1], a.shape[0])) * 2)
        if len(_flow) > 3: _flow.pop(next(iter(_flow)))
    f01, f10 = _flow[f0]; I0, I1 = raw_hk(f0), raw_hk(f0 + 1)
    ft0 = -x * (1 - x) * f01 + x * x * f10; ft1 = (1 - x) ** 2 * f01 - x * (1 - x) * f10
    h, w = I0.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    w0 = cv2.remap(I0, gx + ft0[..., 0], gy + ft0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w1 = cv2.remap(I1, gx + ft1[..., 0], gy + ft1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return w0 * (1 - x) + w1 * x

# virtual 9:16 camera on the broadcast: keyframes (src frame, crop centre x in src px)
CXK = [(50, 905), (66, 900), (100, 862), (130, 842), (160, 842), (190, 848), (206, 845), (240, 822), (270, 790), (306, 742)]
def crop_cx(fl):
    if fl >= 400: return 975.0                            # the hands shot (nose 956-995)
    return float(np.interp(fl, [a for a, _ in CXK], [b for _, b in CXK]))
def crop(img, fl):
    x0 = crop_cx(fl) - (W / SC) / 2
    M = np.float32([[SC, 0, -x0 * SC], [0, SC, 0]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), x0
def s2o(p, x0): return ((p[0] - x0) * SC, p[1] * SC)
def zoom_img(img, z, c):
    if abs(z - 1) < 1e-4: return img
    return cv2.warpAffine(img, cv2.getRotationMatrix2D(c, 0, z), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def zpt(p, z, c): return (c[0] + (p[0] - c[0]) * z, c[1] + (p[1] - c[1]) * z)

# ======================================================================= (1) ghost balls 1·2·3 + dotted flight trail (camera-locked)
BT = {int(k): v for k, v in json.load(open(f"{S}/night/N5/work/ball_track.json")).items() if v[2] >= 60}
BK = sorted(BT)
def ball_src(f):
    f = min(max(f, BK[0]), BK[-1]); return (float(np.interp(f, BK, [BT[k][0] for k in BK])), float(np.interp(f, BK, [BT[k][1] for k in BK])))
BALL_R = 39.0                                             # ball radius in src px during the climb (measured 150-190)
GHOSTS = [(1, 154), (2, 171), (3, 188)]                   # ball just out of his fingers / passing the rim / at the top corner of the board
T_GHOST = {n: t_of_src(f) for n, f in GHOSTS}
F_TRAIL0, F_TRAIL1 = 152, 198                             # 198: the ball leaves the top of the broadcast frame
F_FADE0, F_FADE1 = 248, 270                               # ghosts + trail leave as the camera tilts up to find the ball
_ghost_patch = {}
def ghost_patch(f):
    if f not in _ghost_patch:
        img = raw_hk(f); bx, by = ball_src(f); r = int(BALL_R * 1.25)
        x0, y0 = int(bx) - r, int(by) - r
        P = np.zeros((2 * r, 2 * r, 3), np.float32)
        ys, xs = max(0, y0), max(0, x0); ye, xe = min(1080, y0 + 2 * r), min(1920, x0 + 2 * r)
        P[ys - y0:ye - y0, xs - x0:xe - x0] = img[ys:ye, xs:xe]
        m = np.zeros((2 * r, 2 * r), np.float32); cv2.circle(m, (r, r), int(BALL_R), 1.0, -1, cv2.LINE_AA)
        if y0 < 0: m[:-y0] = 0                              # ball cut by the frame top: keep only real pixels
        _ghost_patch[f] = (P, cv2.GaussianBlur(m, (0, 0), 1.2), (bx - x0, by - y0))
    return _ghost_patch[f]
def scene_pt(p, f_from, f_cur): return cam.mp(cam.to_ref(int(round(f_from)), int(round(f_cur))), p)
def draw_ghosts(img, fl, x0, tt):
    """composite onto the cropped output image (float RGB). Returns the list of tag draws for the PIL pass."""
    tags = []
    if fl < F_TRAIL0 or fl > F_FADE1: return img, tags
    fade = 1 - clamp((fl - F_FADE0) / (F_FADE1 - F_FADE0))
    # dotted trail from the first ghost to the live ball (or to where it left the frame)
    pts = []
    for k in np.arange(F_TRAIL0, min(fl, F_TRAIL1) + 0.01, 1.5):
        q = s2o(scene_pt(ball_src(k), k, fl), x0); pts.append(q)
    if len(pts) > 1:
        ov = np.zeros((H, W), np.float32); edge = np.zeros((H, W), np.float32)
        acc = 0.0; last = pts[0]
        for q in pts[1:]:
            acc += math.hypot(q[0] - last[0], q[1] - last[1]); last = q
            if acc >= 30: acc = 0.0; cv2.circle(edge, (int(q[0]), int(q[1])), 11, 1.0, -1, cv2.LINE_AA); cv2.circle(ov, (int(q[0]), int(q[1])), 7, 1.0, -1, cv2.LINE_AA)
        e = (edge * 0.75 * fade)[..., None]; o = (ov * fade)[..., None]
        img = img * (1 - e) + np.float32([18, 16, 22]) * e
        img = img * (1 - o) + np.float32([255, 255, 255]) * o
    for n, f in GHOSTS:
        tb = T_GHOST[n]
        if tt < tb: continue
        age = tt - tb
        P, m, (cx, cy) = ghost_patch(f)
        k = SC * math.hypot(*cam.to_ref(f, int(round(fl)))[:2, 0])
        c = s2o(scene_pt(ball_src(f), f, fl), x0)
        Pk = cv2.resize(P, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR); mk = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
        gx0, gy0 = int(c[0] - cx * k), int(c[1] - cy * k)
        hh, ww = mk.shape
        ys, xs = max(0, gy0), max(0, gx0); ye, xe = min(H, gy0 + hh), min(W, gx0 + ww)
        if ye <= ys or xe <= xs: continue
        mm = mk[ys - gy0:ye - gy0, xs - gx0:xe - gx0]; pp = Pk[ys - gy0:ye - gy0, xs - gx0:xe - gx0]
        birth = clamp(age / 0.10)
        a = (0.92 * fade * birth) * mm[..., None]
        reg = img[ys:ye, xs:xe]
        flash = max(0.0, 1 - age / 0.12)                   # birth: a white pop on the copy
        pp2 = pp * (1 - 0.6 * flash) + 255 * 0.6 * flash
        reg = reg * (1 - a) + pp2 * a
        # yellow ink ring (key-ghost edge) round the copy
        ring = np.zeros_like(mm); rr = int(BALL_R * k + 6)
        cv2.circle(ring, (int(c[0] - xs), int(c[1] - ys)), rr, 1.0, 7, cv2.LINE_AA)
        ringk = np.zeros_like(mm); cv2.circle(ringk, (int(c[0] - xs), int(c[1] - ys)), rr, 1.0, 13, cv2.LINE_AA)
        reg = reg * (1 - (ringk * 0.8 * fade * birth)[..., None]) + np.float32([18, 16, 22]) * (ringk * 0.8 * fade * birth)[..., None]
        reg = reg * (1 - (ring * fade * birth)[..., None]) + np.float32(YEL) * (ring * fade * birth)[..., None]
        img[ys:ye, xs:xe] = reg
        tags.append((n, (c[0] - BALL_R * k - 62, c[1] + 6), age, fade))
    return img, tags
def draw_tags(fr, tags):
    for n, (x, y), age, fade in tags:
        im = num_tag(n, r=38)
        sc = max(0.05, ease("popOver", age / 0.22)) if age < 0.22 else 1.0
        if sc != 1.0: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
        fr.alpha_composite(alpha_mul(im, fade * clamp(age / (2 / FPS))), (int(x - im.width / 2), int(y - im.height / 2)))

# ======================================================================= (2) rim grab: impact + "?"
HANDS_206 = (860, 272)                                    # his hands on the empty rim at f206 (src px)
Q_SRC, F_Q = (1012, 236), 206                             # "?" right of his hands (the ghosts own the left), locked to the scene from f206
T_Q = t_of_src(224)                                       # pops while he hangs on the rim
F_Q_OUT = 262
QIM = qmark(150)

# ======================================================================= (3) the freeze: ball STUCK
BALL306, R306 = (946.0, 132.0), 49.0                      # measured on f306 (src px)
T_RING = T_FZ; T_HELP = T_FZ + 0.17; T_SWEAT = (T_FZ + 0.52, T_FZ + 0.74)
HELP = HelpBubble(T_HELP, w=380, h=200, tail_to=(275, -300))     # bubble sits on the arena sign below the clock; the frozen clock (1:27 / 21) stays visible
DROP = sweat_drop(54, seed=47)
def fz_zoom(local): return 1.0 + 0.065 * ease("cruise", local / FZ_D)

# ======================================================================= (4) his empty hands: the dashed EMPTY SLOT
T_SLOT = T_G + 0.16
SLOT = EmptySlot(T_SLOT, r=165, dur=0.42, t_out=T_U - 0.10)
_wr = {}
for _i, _p in cam.POSE.items():
    if 404 <= _i <= 520 and _p["pts"]["15"][2] > 0.5 and _p["pts"]["16"][2] > 0.5:
        _wr[_i] = ((_p["pts"]["15"][0] + _p["pts"]["16"][0]) / 2, (_p["pts"]["15"][1] + _p["pts"]["16"][1]) / 2)
_WK = sorted(_wr)
def palms(fl):
    xs = np.array([_wr[k][0] for k in _WK]); ys = np.array([_wr[k][1] for k in _WK])
    ker = np.ones(5) / 5; xs = np.convolve(np.pad(xs, 2, mode="edge"), ker, "valid"); ys = np.convolve(np.pad(ys, 2, mode="edge"), ker, "valid")
    return float(np.interp(fl, _WK, xs)), float(np.interp(fl, _WK, ys))

# ======================================================================= (5) Coach: the rescue ladder + RESCUED
F_R1, F_R2, F_R3 = 66, 142, 238                           # his finishes: Beginner / FIBA / NBA (ball leaves his hands at the rim)
F_NET = 258                                               # the ball drops into the net -> the ladder's top ball gets its check
F_THRU = 262                                              # the ball is through the net -> RESCUED
T_LAD = T_U + 0.08
LADDER = RescueLadder(T_LAD, drop=0.14, fills=[(u2t(F_R1 / 30), 0), (u2t(F_R2 / 30), 1), (u2t(F_R3 / 30), 2)], done_t=u2t(F_NET / 30), w=166)
LAD_XR, LAD_YB = 1118, 1712                                # rails ~x 905-1062; top ball clears his "Coach @CoachPro" credit (y 685-758)
T_STAMP = u2t(F_THRU / 30)
STAMP = stamp_rescued(350)
STAMP_XY = (858, 330)                                     # top-right: from f262 on the rim + net sit at x <= 618 (measured), credit is at y 685-758

# ======================================================================= type (v6 look: Inter Black, white + one yellow word)
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def word(text, size, color="white", stroke=7):
    def mk():
        col = vk.COL.get(color, vk.COL["white"]); f = ImageFont.truetype(FB, size); bb = f.getbbox(text, stroke_width=stroke)
        im = Image.new("RGBA", (bb[2] + 2 * stroke + 4, int(size * 1.25) + 2 * stroke), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((stroke, stroke + int(size * 0.05)), text, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        im = im.crop(im.getbbox()); pad = 24
        o0 = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); o0.alpha_composite(im, (pad, pad))
        sh = Image.new("RGBA", o0.size, (0, 0, 0, 255)); sh.putalpha(o0.split()[3].point(lambda v: int(v * 0.65)))
        o = Image.new("RGBA", (o0.width + 16, o0.height + 16), (0, 0, 0, 0))
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (6, 10)); o.alpha_composite(o0, (0, 0)); return o
    return cached(("w", text, size, color, stroke), mk)
def paste(fr, im, x, y, a=1.0, sc=1.0, anchor="lm"):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if a < 1: im = alpha_mul(im, a)
    if anchor == "lm": fr.alpha_composite(im, (int(x - 24), int(y - im.height / 2)))
    else: fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
HOOK = [("He needed a", "white", 0), ("LADDER.", "yellow", 1)]
T_HOOK0, T_HOOK1 = 2 / FPS, T_B - 0.06                    # gone before ghost 1 is born (and the ball rises through the top third)
HOOK_X, HOOK_Y = 40, (296, 404)
def hook_text(fr, tt):
    if not (T_HOOK0 <= tt < T_HOOK1 + 0.14): return
    q = ease("accelExit", (tt - T_HOOK1) / 0.14) if tt >= T_HOOK1 else 0.0
    for k, (txt, col, hero) in enumerate(HOOK):
        im = word(txt, 94 if hero == 0 else 118, col)
        age = tt - T_HOOK0 - k * 4 / FPS
        if age < 0: continue
        p = ease("snapSettle" if hero else "softLand", age / (12 / FPS))
        sc = (1.6 - 0.6 * p) if hero else 1.0
        paste(fr, im, HOOK_X, HOOK_Y[k] + 40 * (1 - p) - 120 * q, a=(0.2 + 0.8 * clamp(age / (5 / FPS))) * (1 - q), sc=sc)

# ======================================================================= whip (v6)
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
def damped(age, d=0.28, ax=10, ay=7):
    if not (0 <= age < d): return (0.0, 0.0)
    return (ax * math.sin(age * 38) * (1 - age / d), ay * math.sin(age * 31) * (1 - age / d))

# ======================================================================= render one frame
def render(n):
    tt = n / FPS
    src, fl, kind, local = shot(tt)
    shake = (0.0, 0.0)
    if src == "hk":
        img = hk_at(fl, kind == "toss") if kind not in ("impact", "stuck") else raw_hk(int(round(fl)))
        img, x0 = crop(img, fl)
        img, tags = draw_ghosts(img, fl, x0, tt)
        z, zc = 1.0, (W / 2, H / 2)
        if kind == "impact":                                  # 3 held frames: inverted -> stark -> stark + punch
            ph = int(round(local * FPS)); hc = s2o(HANDS_206, x0)
            img = impact_bw(img, phase=0 if ph == 0 else 1, center=hc, seed=5 + ph)
            z, zc = (1.0 if ph == 0 else 1.03 + 0.02 * ph), hc
        if kind == "hang": shake = damped(local, 0.30, 10, 7)
        bo = s2o(BALL306, x0) if kind == "stuck" else None
        if kind == "stuck": z, zc = fz_zoom(local), bo
        if kind == "hands": z, zc = 1.0 + 0.035 * ease("softInOut", local / SEG_G.dur), (540, 960)
        img = zoom_img(img, z, zc)
    else:
        img = raw_ug(fl).copy(); x0 = 0.0; tags = []; z, zc = 1.0, (W / 2, H / 2)
        if kind == "hold": z, zc = 1.0 + 0.03 * ease("glide", local / HOLD), (560, 420); img = zoom_img(img, z, zc)
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    if src == "hk":
        if kind in ("toss", "hang", "approach"): draw_tags(fr, tags)
        if kind == "hang" and T_Q <= tt and fl < F_Q_OUT + 8:     # "?" where the ball should have been
            q = s2o(scene_pt(Q_SRC, F_Q, fl), x0); age = tt - T_Q
            sc = ease("popOver", age / 0.22) if age < 0.22 else 1 + 0.03 * math.sin(age * 8)
            a = 1 - clamp((fl - F_Q_OUT) / 8)
            im = QIM.rotate(6 * math.sin(age * 5), resample=Image.BICUBIC, expand=True)
            paste(fr, im, q[0], q[1], a=a * clamp(age / (2 / FPS)), sc=max(0.05, sc), anchor="mm")
        if kind == "stuck":                                   # red isolation ring (pulse) + HELP! + sweat drops, all on the ball
            r = R306 * SC * z + 22; age = tt - T_RING
            pr = 1 + 0.06 * math.sin(age * 2 * math.pi * 1.8); grow = ease("popOver", age / 0.20) if age < 0.20 else 1.0
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); rr = r * pr * grow
            d.ellipse((bo[0] - rr - 4, bo[1] - rr - 4, bo[0] + rr + 4, bo[1] + rr + 4), outline=(18, 16, 22, 210), width=20)
            d.ellipse((bo[0] - rr, bo[1] - rr, bo[0] + rr, bo[1] + rr), outline=REDC + (255,), width=12)
            fr.alpha_composite(ov)
            tip = (bo[0] - R306 * SC * z * 0.78, bo[1] + R306 * SC * z * 0.70)
            im, xy = HELP.layer(tt, tip)
            if im is not None: fr.alpha_composite(im, xy)
            for j, t0 in enumerate(T_SWEAT):
                a2 = tt - t0
                if 0 <= a2 < 0.55:
                    sgn = 1 if j == 0 else -1
                    px = bo[0] + sgn * (R306 * SC * 0.9 + 140 * a2); py = bo[1] - R306 * SC * 0.6 - 260 * a2 + 520 * a2 * a2
                    dr = DROP.rotate(-sgn * 25, expand=True, resample=Image.BICUBIC)
                    paste(fr, dr, px, py, a=1 - clamp((a2 - 0.35) / 0.2), anchor="mm")
        if kind == "hands":
            p = palms(fl); c = zpt(s2o(p, x0), z, zc); c = (c[0], c[1] - 175)
            lay = SLOT.layer(tt, c, (W, H))
            if lay is not None: fr.alpha_composite(Image.fromarray(lay, "RGBA"))
        hook_text(fr, tt)
    else:
        im, xy = LADDER.layer(tt, LAD_XR, LAD_YB)
        if im is not None: fr.alpha_composite(im, xy)
        if tt >= T_STAMP - 3 / FPS:                            # the stamp drops in at full size (never scaled up over the rim), squash on landing
            kk = (tt - (T_STAMP - 3 / FPS)) / (3 / FPS)
            dy = -260 * (1 - ease("crashIn", clamp(kk))) if kk < 1 else 0.0
            sq = 1.0 - 0.08 * math.sin(clamp((tt - T_STAMP) / 0.12) * math.pi) if tt >= T_STAMP else 1.0
            st = STAMP if sq == 1.0 else STAMP.resize((int(STAMP.width * (2 - sq)), int(STAMP.height * sq)), Image.LANCZOS)
            fr.alpha_composite(alpha_mul(st, clamp(0.4 + kk)), (int(STAMP_XY[0] - st.width / 2), int(STAMP_XY[1] - st.height / 2 + dy)))
            shake = damped(tt - T_STAMP, 0.30, 9, 6)
    out = np.asarray(fr.convert("RGB")).astype(np.float32)
    dx, k = whip_amount(tt, T_U)                              # whip AFTER the overlays: the slot and the ladder travel with the picture
    if dx or k > 2: out = apply_whip(out, dx, k)
    if shake != (0.0, 0.0):
        out = cv2.warpAffine(out, np.float32([[1, 0, shake[0]], [0, 1, shake[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return np.clip(out, 0, 255).astype(np.uint8)

# ======================================================================= audio: real sound only (broadcast, then Coach's own track)
SR = 48000
def rd(path, t0, dur):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-t", f"{dur:.4f}", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def build_audio(path):
    import soundfile as sf
    n = int(round(TOTAL * SR)); out = np.zeros((n, 2), np.float32)
    hk = rd(SHAQ, HK_T0 + SRC_A0 / HFPS, T_U + 0.05)          # broadcast, continuous from the first frame (crowd + the booth's line)
    ug = rd(LADV, U0, U_END - U0 + 0.2)
    def rms(x): return float(np.sqrt((x ** 2).mean() + 1e-12))
    g = rms(ug) / rms(hk[int(1.4 * SR):int(6.6 * SR)]) * 0.95
    m = min(len(hk), int(T_U * SR)); seg = hk[:m] * g
    f0 = int(0.03 * SR); seg[:f0] *= np.linspace(0, 1, f0)[:, None]
    fo = int(0.22 * SR); seg[-fo:] *= np.linspace(1, 0, fo)[:, None]    # out before the booth's next sentence
    out[:m] += seg
    i0 = int(round(T_U * SR)) - int(0.02 * SR); m2 = min(len(ug), n - i0); s2 = ug[:m2].copy()
    f1 = int(0.03 * SR); s2[:f1] *= np.linspace(0, 1, f1)[:, None]
    out[i0:i0 + m2] += s2
    fo = int(0.15 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    sf.write(path, out, SR)

TIMES = dict(T_B=T_B, T_G1=T_GHOST[1], T_G2=T_GHOST[2], T_G3=T_GHOST[3], T_IMP=T_IMP, T_E=T_E, T_Q=T_Q, T_FZ=T_FZ, T_HELP=T_HELP,
             T_G=T_G, T_SLOT=T_SLOT, T_U=T_U, T_LAD=T_LAD, T_R1=u2t(F_R1 / 30), T_R2=u2t(F_R2 / 30), T_R3=u2t(F_R3 / 30),
             T_STAMP=T_STAMP, T_HOLD=T_HOLD, TOTAL=TOTAL)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--still", default=""); ap.add_argument("--out", default=f"{WK}/n5_nosfx.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--sheet", default=f"{S}/heroN5/chk/stills.jpg"); ap.add_argument("--noaudio", action="store_true")
    ap.add_argument("--full", action="store_true", help="stills at full size, one file each")
    A = ap.parse_args()
    print(" ".join(f"{k} {v:.2f}" for k, v in TIMES.items()), flush=True)
    if A.still:
        ts = [float(x) for x in A.still.split(",")]
        if A.full:
            for t in ts: Image.fromarray(render(int(round(t * FPS)))).save(f"{S}/heroN5/chk/full_{t:.2f}.jpg", quality=90)
            sys.exit()
        ims = []
        for t in ts:
            im = Image.fromarray(render(int(round(t * FPS)))).resize((360, 640)); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (360 * cols, 640 * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * 360, (i // cols) * 640))
        S_.save(A.sheet, quality=88); sys.exit()
    wav = f"{WK}/n5_audio.wav"
    if not A.noaudio: build_audio(wav)
    json.dump(TIMES, open(f"{WK}/times.json", "w"), indent=1)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if not A.noaudio: cmd += ["-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"]
    if not A.noaudio: cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n0, n1):
        p.stdin.write(render(k).tobytes())
        if k % 60 == 0: print(k, flush=True)
    p.stdin.close(); p.wait(); print("done", A.out)
