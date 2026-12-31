"""HERO N4: "Carry or clean?" with the Harden hero-B formula (2026-12-13).

ONE STORY: the Professor breaks his defender, and the defender APPEALS FROM THE FLOOR ("CARRY!", an ink courtroom-game shout
bubble). The replay is the evidence: three GHOSTS of the hand + ball (1 / 2 / 3, evidence-photo shutters) show the hand on TOP,
and the appeal deflates one step per ghost (CARRY! -> CARRY? -> carry?). Then Coach's own post, in his own order, with his own
labels: "then my move / GATHER + 2 / is LEGAL because.. -> Hand on the side". The biter gets the red flashing outline. The end is
the replay of HIS make (punched in on the rim): the limp little appeal floats back in and POPS as the ball drops through the
net, and the verdict stamp lands: CLEAN (his word: "Makes it Clean").
Sources (60 fps, frames already extracted by the old N4 builds): @theprofessor VIDEO_ID (f417-516),
@coachhandle VIDEO_ID (raw frames, his labels kept).
Usage: python3 -I carry_render.py [--still t1,t2,...] [--out path] [--from_t a --to_t b] [--half] [--noaudio]"""
import sys, os, math, json, argparse, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/path/to/sick-editing/scripts"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, R, f"{R}/edits", f"{R}/vfx"]
import vidkit as vk
from eases import EASES
from composite import impact_bw
from ink_kit import ink_compose, inked_text, ticks_layer, alpha_mul, back_out, ease_out, BANGERS, INK, CREAM
from carry_kit import AppealBubble, ghost, num_badge, InkRing, clean_stamp, sweat_drop

S = "/path/to/work"; N4 = f"{S}/sonnet/N4"; HN = f"{S}/heroN4"; OUTD = f"{HN}/work"
PV_MP4 = f"{N4}/dl_world/VIDEO_ID.mp4"; UG_MP4 = f"{N4}/dl_coach/VIDEO_ID.mp4"
W, H, FPS, SFPS = 1080, 1920, 30, 60
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL = (255, 214, 10)
def ease(name, x): return float(EASES[name](min(1.0, max(0.0, x))))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, u): return a + (b - a) * u

# ======================================================================= timeline (output seconds)
F_A, F_B = 417, 516                 # the Professor, real speed: the cross (hand on top) -> defender down -> bench stands
T1 = (F_B - F_A) / SFPS             # 1.65
F_HIT = 440                         # the defender's seat hits the asphalt (f440, read frame by frame)
T_HIT = (F_HIT - F_A) / SFPS
REW = 0.30; T2 = T1 + REW           # rewind smear back to the cross
SLOW_V = 0.25; F_FRZ = 429          # replay at 25 %: the hand stays on top, the ball leaves it downward
T3 = T2 + (F_FRZ - F_A) / SFPS / SLOW_V
GH = [419, 423, 427]                # ghost frames (SAM 2 masks of forearm + hand + ball)
T_GH = [T2 + (g - F_A) / SFPS / SLOW_V for g in GH]
FRZ_D = 1.25; T_U = T3 + FRZ_D      # whip to Coach
T_SWEAT = T3 + 0.55                 # the appeal starts sweating
U_A, U_FZ = 84, 382                 # his post at real speed, his order, his labels, his track
T_UF = T_U + (U_FZ - U_A) / SFPS
UF_D = 0.70; T_E = T_UF + UF_D      # freeze on his hand on the side, then whip to the replay of his make
E_A, E_B, E_V = 287, 300, 0.32      # replay of his make (label LaMa-erased on these frames; the ball is already at the rim)
E_PRE = 0.55                        # held on the ball sitting on the rim while the limp appeal floats in (the moment of truth)
T_EP = T_E + E_PRE
T_EH = T_EP + (E_B - E_A) / SFPS / E_V
E_HOLD = 0.50; TOTAL = round((T_EH + E_HOLD) * FPS) / FPS
F_SWISH = 291.5                     # the ball drops through the rim
T_SWISH = T_EP + (F_SWISH - E_A) / SFPS / E_V
T_POP = T_SWISH + 0.03; T_STAMP = T_POP + 0.16
F_BITE0, F_BITE1 = 158, 190         # the biter: take-off -> landing (red flashing outline)

def shot(t):
    """-> (src, frame_float, kind, local)"""
    if t < T1: return "P", F_A + t * SFPS, "live", t
    if t < T2:
        u = ease("softInOut", (t - T1) / REW); return "P", F_B + (F_A - F_B) * u, "rew", t - T1
    if t < T3: return "P", F_A + (t - T2) * SFPS * SLOW_V, "slow", t - T2
    if t < T_U: return "P", float(F_FRZ), "F1", t - T3
    if t < T_UF: return "U", U_A + (t - T_U) * SFPS, "ug", t - T_U
    if t < T_E: return "U", float(U_FZ), "F2", t - T_UF
    if t < T_EP: return "E", float(E_A), "endpre", t - T_E
    return "E", min(E_B, E_A + (t - T_EP) * SFPS * E_V), "end", t - T_E

# ======================================================================= frames
_img = {}
def raw(src, f):
    f = int(f); key = (src, f)
    if key not in _img:
        p = {"P": f"{N4}/work/prof/{f:04d}.jpg", "U": f"{N4}/work/u1/{f:04d}.jpg", "E": f"{OUTD}/lama_end/{f:04d}.jpg"}[src]
        _img[key] = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)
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
def frame(src, fl, interp):
    f0 = int(math.floor(fl + 1e-6)); x = fl - f0
    if not interp or x < 0.08: return raw(src, f0)
    if x > 0.92: return raw(src, f0 + 1)
    I0, I1 = raw(src, f0), raw(src, f0 + 1); f01, f10 = flows(src, f0)
    ft0 = -x * (1 - x) * f01 + x * x * f10; ft1 = (1 - x) ** 2 * f01 - x * (1 - x) * f10
    h, w = I0.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    w0 = cv2.remap(I0, gx + ft0[..., 0], gy + ft0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w1 = cv2.remap(I1, gx + ft1[..., 0], gy + ft1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return w0 * (1 - x) + w1 * x

# ======================================================================= camera: centre c goes to screen centre, zoom z
def cam_M(z, c):
    hw, hh = W / (2 * z), H / (2 * z)
    cx, cy = min(max(c[0], hw), W - hw), min(max(c[1], hh), H - hh)
    return np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
def warp(img, M):
    if abs(M[0, 0] - 1) < 1e-4 and abs(M[0, 2]) < 0.5 and abs(M[1, 2]) < 0.5: return img
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def mp(M, p): return (float(M[0, 0] * p[0] + M[0, 2]), float(M[1, 1] * p[1] + M[1, 2]))

C_LIVE = (540, 1010); Z_F, C_F = 2.10, (690, 1085)
# rim (centre x, top y) per replay frame, measured on the orange bracket (the camera pans + tilts): the replay camera LOCKS on it
_E_RIM = [(287, 384, 640), (289, 382, 648), (291, 412, 648), (293, 440, 645), (295, 468, 641), (297, 496, 637), (299, 526, 632),
          (301, 559, 624), (303, 599, 612), (304, 622, 607), (305, 646, 604), (306, 670, 588)]
def rim_at(fl):
    fs = [a for a, _, _ in _E_RIM]
    return float(np.interp(fl, fs, [b for _, b, _ in _E_RIM])), float(np.interp(fl, fs, [c for _, _, c in _E_RIM]))
def camera(kind, t, local, fl):
    if kind == "live": return 1.55 + 0.07 * ease("glide", t / T1), C_LIVE
    if kind == "rew": return 1.62, C_LIVE
    if kind == "slow":
        u = ease("softInOut", local / (T3 - T2)); return lerp(1.62, Z_F, u), (lerp(C_LIVE[0], C_F[0], u), lerp(C_LIVE[1], C_F[1], u))
    if kind == "F1": return Z_F * (1 + 0.04 * ease("cruise", local / FRZ_D)), C_F
    if kind == "ug": return 1.0, (W / 2, H / 2)
    if kind == "F2": return 1.0 + 0.06 * ease("glide", local / UF_D), (420, 940)
    if kind in ("endpre", "end"):
        rx, ry = rim_at(fl); return 1.32 + 0.05 * ease("glide", (t - T_EH) / E_HOLD) * (t > T_EH), (rx, ry + 350)
    return 1.0, (W / 2, H / 2)

# ======================================================================= masks + measured points
def _m(p): return (cv2.imread(p, 0).astype(np.float32) / 255)
GH_BALL = {419: (745, 1015), 423: (736, 1089), 427: (668, 1202)}            # ball centres (source px, read on a 25 px grid)
def _ghost_mask(g, r0=118, r1=150):
    """SAM 2 mask -> largest piece, holes filled, trimmed to a hand + ball icon (radial fade from the ball centre)."""
    m = (_m(f"{OUTD}/masks/hb{g}.png") > 0.5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = np.zeros_like(m); cv2.drawContours(m, cs, -1, 1, -1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); bx, by = GH_BALL[g]
    rad = np.clip((r1 - np.hypot(xx - bx, yy - by)) / (r1 - r0), 0, 1)
    return cv2.GaussianBlur(m.astype(np.float32) * rad, (0, 0), 1.2)
GH_M = {g: _ghost_mask(g) for g in GH}
_HEAD = [(417, 645, 870), (430, 650, 885), (436, 735, 930), (440, 730, 950), (444, 740, 990), (450, 775, 1050),
         (470, 800, 1050), (500, 702, 1080), (516, 675, 1095)]                # the defender's head (source px)
def head_at(fl):
    fs = [h[0] for h in _HEAD]
    return float(np.interp(fl, fs, [h[1] for h in _HEAD])), float(np.interp(fl, fs, [h[2] for h in _HEAD]))
HIT_C = (680, 1130)                                                          # speed lines converge where his back lands
# the biter's SAM 2 track (Coach f155-189) -> mask per source frame
_JD = f"{OUTD}/sam_jumper2"
M_JUMP = {}
if os.path.exists(f"{_JD}/track.json"):
    _tr = json.load(open(f"{_JD}/track.json"))
    for i, tt in enumerate(_tr["times"]):
        M_JUMP[int(round(tt * SFPS))] = _m(f"{_JD}/mask_{i:05d}.png")
LBL_GATHER = np.load(f"{N4}/work/masks/text_gather.npy").astype(np.float32)   # his "GATHER + 2" letters + shadow (static)
LBL_GATHER = cv2.GaussianBlur(LBL_GATHER, (0, 0), 1.0)
M_U382 = cv2.GaussianBlur(np.clip(np.load(f"{N4}/work/masks/u382_0.npy"), 0, 1).astype(np.float32), (0, 0), 1.5)
HAND_U = (282, 850)                                                          # centre of his hand + ball, f382 (ring goes round both)
def _label_mask(f, y0, y1):
    """his burned label on one frame: white letters + their thick dark outline (so effects can sit UNDER his text)."""
    from lama_erase import textness, finish_mask, dark_of
    bgr = cv2.cvtColor(raw("U", f).astype(np.uint8), cv2.COLOR_RGB2BGR); band = np.zeros(bgr.shape[:2], np.uint8); band[y0:y1] = 1
    m = finish_mask(textness(bgr, 3) & band, 3, dark_of(bgr))           # r=3: tight (letters + their black rim only)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
LBL_SIDE = _label_mask(U_FZ, 985, 1160)

def red_outline(img, m, on, label=None, src_img=None):
    mb = (m > 0.5).astype(np.uint8)
    e = cv2.morphologyEx(mb, cv2.MORPH_GRADIENT, np.ones((9, 9), np.uint8)).astype(np.float32)
    e = cv2.GaussianBlur(e, (0, 0), 1.0)
    glow = np.clip(cv2.GaussianBlur(cv2.dilate(mb, np.ones((15, 15), np.uint8)).astype(np.float32), (0, 0), 12) - mb, 0, 1) * 0.55
    k = 1.0 if on else 0.35
    out = img * (1 - glow[..., None] * k) + np.float32((255, 40, 40)) * glow[..., None] * k
    out = out * (1 - e[..., None] * k) + np.float32((255, 36, 36)) * e[..., None] * k
    if label is not None:                      # his burned label stays ON TOP of our effect (it is on top in his post)
        out = out * (1 - label[..., None]) + src_img * label[..., None]
    return out

def iso_glow(img, m, p, local):
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    bg = (img * (1 - 0.45 * p) + gray * 0.45 * p) * (1 - 0.18 * p)
    pulse = 1.0 + 0.20 * math.sin(local * 2 * math.pi * 1.6)
    glow = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((21, 21), np.uint8)), (0, 0), 15) * 1.5 * p * pulse, 0, 1)
    bg = bg * (1 - glow[..., None]) + np.float32(YEL) * glow[..., None]
    return bg * (1 - m[..., None]) + img * m[..., None]

def mild_dim(img, p):
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    return (img * (1 - 0.35 * p) + gray * 0.35 * p) * (1 - 0.10 * p)

# ======================================================================= type (v6 lines, as in hero B)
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

# ======================================================================= whips (hero B)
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
WHIPS = [T_U, T_E]

# ======================================================================= the joke objects
BUB = AppealBubble(t_in=T_HIT + 3 / FPS,
                   steps=[(T_GH[0] + 0.10, 0.86, 0.22, "CARRY!"), (T_GH[1] + 0.10, 0.76, 0.12, "CARRY?"), (T_GH[2] + 0.12, 0.66, 0.0, "carry?")],
                   t_cb=T_E + 0.08, t_pop=T_POP, base_w=362)   # 362: clear of his raised feet on the wide
BUB_LIVE = (835, 575)                       # screen: over the fence/bench, clear of both players
BUB_F1 = (800, 520)
BUB_END = (868, 520)                        # replay: right of the rim, on the backboard/wall, clear of the ball's path
STAMP = clean_stamp("CLEAN", w=400)
RING = InkRing(T_UF + 0.08, r=188, dur=0.30, width=12, t_out=T_E - 0.2)
BADGE_OFF = (118, -6)                       # number badge: right of each ghost ball (screen px)

def shake_at(tt):
    for t0, amp, d in ((T_HIT + 2 / FPS, 11, 0.28), (T_STAMP, 8, 0.28)):
        a = tt - t0
        if 0 <= a < d: return (amp * math.sin(a * 40) * (1 - a / d), amp * 0.7 * math.sin(a * 33) * (1 - a / d))
    return (0, 0)

# ======================================================================= render one frame
def render(n):
    tt = n / FPS
    src, fl, kind, local = shot(tt)
    if kind == "rew":                                  # rewind smear: trail copies along the travel
        f0 = int(round(fl)); img = raw(src, f0) * 0.6 + raw(src, min(F_B, f0 + 4)) * 0.25 + raw(src, min(F_B, f0 + 8)) * 0.15
    elif kind in ("F1", "F2", "endpre"): img = raw(src, fl)
    else: img = frame(src, fl, kind in ("slow", "end"))
    src_img = img
    # ---- footage-level effects (in source px, before the camera)
    if kind == "ug":
        fi = int(round(fl))
        if F_BITE0 <= fi <= F_BITE1 and fi in M_JUMP:
            on = (n // 2) % 2 == 0                      # ~7.5 Hz red flash on the guy who bit
            img = red_outline(img, M_JUMP[fi], on, LBL_GATHER, src_img)
    if kind == "F1":
        img = mild_dim(img, clamp(local / 0.3))
    if kind == "F2":
        img = iso_glow(img, M_U382, clamp(local / 0.25), local)
        img = img * (1 - LBL_SIDE[..., None]) + src_img * LBL_SIDE[..., None]      # his label stays on top
    z, c = camera(kind, tt, local, fl)
    M = cam_M(z, c)
    out = warp(img, M)
    # ---- ghosts (screen space through the current camera)
    if src == "P" and kind in ("slow", "F1"):
        for g, tg in zip(GH, T_GH):
            if tt >= tg:
                out = ghost(out, raw("P", g), GH_M[g], M, alpha=0.80, wash=0.22, birth=(tt - tg) / 0.22)
    # ---- impact frames on the floor hit (2 real frames, computed from themselves)
    nh = int(round(T_HIT * FPS))
    if kind == "live" and n in (nh, nh + 1):
        out = impact_bw(out, phase=0 if n == nh else 1, center=mp(M, HIT_C), seed=5 + n - nh)
    fr = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
    # ---- evidence numbers
    if src == "P" and kind in ("slow", "F1"):
        for i, (g, tg) in enumerate(zip(GH, T_GH)):
            a = tt - tg - 0.04
            if a >= 0:
                bx, by = mp(M, GH_BALL[g]); bim = num_badge(i + 1, 86)
                sc = back_out(clamp(a / 0.16), 2.4)
                paste(fr, bim, bx + BADGE_OFF[0] * z / Z_F, by + BADGE_OFF[1], sc=max(0.05, sc))
    # ---- the appeal bubble (screen space; tail follows the defender's head)
    if src == "P" or src == "E":
        if src == "P":
            hx, hy = mp(M, head_at(F_FRZ if kind == "F1" else fl))
            anc = BUB_LIVE if kind in ("live", "rew") else (lerp(BUB_LIVE[0], BUB_F1[0], clamp(local / 0.6)) if kind == "slow" else BUB_F1[0],
                                                            lerp(BUB_LIVE[1], BUB_F1[1], clamp(local / 0.6)) if kind == "slow" else BUB_F1[1])
            im, xy = BUB.layer(tt, anc, (hx, hy + 30))
        else:
            im, xy = BUB.layer(tt, BUB_END, (BUB_END[0] - 60, BUB_END[1] + 120), callback_anchor=BUB_END)
        if im is not None: fr.alpha_composite(im, xy)
        if kind == "F1" and tt >= T_SWEAT and im is not None:          # the appeal gets nervous: one sweat drop slides down
            a = tt - T_SWEAT; sd = sweat_drop(76)
            sag = 26 * ease_out((tt - BUB.steps[-1][0]) / 0.8)
            paste(fr, sd, BUB_F1[0] + 112, BUB_F1[1] - 48 + sag + 50 * ease_out(a / 0.6), sc=back_out(clamp(a / 0.14), 2.0))
    # ---- Coach: ink ring round his hand on the side (freeze)
    if kind == "F2":
        rx, ry = mp(M, HAND_U); im, xy = RING.layer(tt, rx, ry)
        if im is not None: fr.alpha_composite(im, xy)
    # ---- verdict stamp on his make
    if src == "E" and tt >= T_STAMP - 3 / FPS:
        k = (tt - (T_STAMP - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        paste(fr, STAMP, 872, 842, sc=sc)
    # ---- shake (smooth, damped, reflected edges)
    sh = shake_at(tt)
    if sh != (0, 0):
        fr = Image.fromarray(cv2.warpAffine(np.asarray(fr), np.float32([[1, 0, sh[0]], [0, 1, sh[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
    # ---- words
    phrase(fr, [[("He's appealing", 104, "white")], [("from the ", 104, "white"), ("FLOOR.", 104, "yellow")]],
           2 / FPS, T1 - 0.12, tt, 250, hero_k=2, exit_d=0.14)
    phrase(fr, [[("Hand on ", 112, "white"), ("TOP.", 112, "yellow")]], T3 + 0.12, T_U, tt, 300, hero_k=1)
    o = np.asarray(fr.convert("RGB")).astype(np.float32)
    for cw in WHIPS:
        dx, k = whip_amount(tt, cw)
        if dx or k > 2: o = apply_whip(o, dx, k)
    return np.clip(o, 0, 255).astype(np.uint8)

# ======================================================================= audio (real sound only; SFX added after)
SR = 48000
def load(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def build_audio(path):
    import soundfile as sf
    pv, ug = load(PV_MP4), load(UG_MP4)
    n = int(round(TOTAL * SR)); out = np.zeros((n, 2), np.float32)
    def put(buf, s0, s1, t0, gain=1.0, fi=0.02, fo=0.02):
        seg = buf[int(s0 * SR):int(s1 * SR)].copy() * gain
        a, b = int(fi * SR), int(fo * SR)
        if a: seg[:a] *= np.linspace(0, 1, a)[:, None]
        if b: seg[-b:] *= np.linspace(1, 0, b)[:, None]
        i0 = int(round(t0 * SR)); i1 = min(n, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
    def rms(x): return float(np.sqrt((x ** 2).mean()) + 1e-9)
    g = rms(ug[int(1.4 * SR):int(6.4 * SR)]) / rms(pv[int(6.95 * SR):int(8.6 * SR)]) * 0.95
    put(pv, F_A / SFPS, F_B / SFPS + 0.02, 0.0, g, fi=0.03, fo=0.10)                  # live: his own crowd, real time
    # replay + freeze: the room drains away (silence before Coach's hit); the crowd tail very low, gone 0.35 s before the whip
    tail = pv[int(8.62 * SR):int((8.62 + (T_U - T2)) * SR)].copy() * g * 0.22
    env = np.interp(np.arange(len(tail)) / SR, [0, 0.4, T_U - T2 - 0.45, T_U - T2 - 0.35], [0.0, 1.0, 0.5, 0.0]).astype(np.float32)
    i0 = int(round(T2 * SR)); out[i0:i0 + len(tail)] += (tail * env[:, None])[:n - i0]
    put(ug, U_A / SFPS, U_FZ / SFPS + UF_D + 0.02, T_U, 1.0, fi=0.012, fo=0.03)       # his post, his track, real time
    s0 = 4.40 - (T_SWISH - T_E)                                                       # his drop lands on the replayed make
    put(ug, s0, s0 + (TOTAL - T_E), T_E, 1.0, fi=0.03, fo=0.12)
    sf.write(path, out, SR)

TIMES = dict(T_HIT=T_HIT, T1=T1, T2=T2, T_GH1=T_GH[0], T_GH2=T_GH[1], T_GH3=T_GH[2], T3=T3, T_U=T_U, T_UF=T_UF, T_E=T_E,
             T_SWISH=T_SWISH, T_POP=T_POP, T_STAMP=T_STAMP, TOTAL=TOTAL,
             T_BITE0=T_U + (F_BITE0 - U_A) / SFPS, T_BITE1=T_U + (F_BITE1 - U_A) / SFPS)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--still", default=""); ap.add_argument("--out", default=f"{OUTD}/carry.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--half", action="store_true"); ap.add_argument("--sheet", default=f"{HN}/chk/stills.jpg")
    ap.add_argument("--noaudio", action="store_true"); ap.add_argument("--full_stills", action="store_true")
    A = ap.parse_args()
    print(" ".join(f"{k} {v:.2f}" for k, v in TIMES.items()), flush=True)
    if A.still:
        ims = []
        for t in [float(x) for x in A.still.split(",")]:
            im = Image.fromarray(render(int(round(t * FPS))))
            if A.full_stills: im.save(f"{HN}/chk/full_{t:05.2f}.jpg", quality=90)
            im = im.resize((360, 640)); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (360 * cols, 640 * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * 360, (i // cols) * 640))
        S_.save(A.sheet); sys.exit()
    wav = f"{OUTD}/carry_audio.wav"
    if not A.noaudio: build_audio(wav)
    json.dump(TIMES, open(f"{OUTD}/times.json", "w"), indent=1)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    ow, oh = (540, 960) if A.half else (W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if not A.noaudio: cmd += ["-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav]
    cmd += ["-vf", f"scale={ow}:{oh}", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    if not A.noaudio: cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n0, n1):
        p.stdin.write(render(k).tobytes())
        if k % 30 == 0: print(k, flush=True)
    p.stdin.close(); p.wait(); print("done", A.out)
