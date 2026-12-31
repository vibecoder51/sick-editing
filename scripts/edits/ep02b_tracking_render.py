"""N8 v2 'Never get blocked' (ANTIDOTE) — Opus build.
HOOK (let it land): @nba VIDEO_ID full drive -> block -> flip -> landing at REAL speed with the broadcast call
("...rejected by Antetokounmpo") -> ramp into the reaction (blocker standing over him) -> rewind -> slow-mo replay ->
spotlight FREEZE on the blocker just before impact ("Nobody faked him 👀") -> duck -> impact on the music downbeat.
PAYOFF: Coach (TikTok VIDEO_ID, music only, no speech) pump fake -> SAME freeze on #9 ("He bit 👀") ->
step-through (50%) -> the make on camera; the move name rides down onto the card and stays (v2.1: fewer words,
no send line; the two-camp question lives in the caption + pinned comment).
02b VARIANT (2026-12-13, GPT consult V2 "tracking test"; the KEEP original 02 is untouched): the info-dense shipping
label is replaced by ONE live parcel-tracking card (comic-INK kit, props_v3/tracking_card) frame-locked to the action:
OUT FOR DELIVERY (replay) -> DELIVERY FAILED / Reason: giant defender ON the replay's block contact -> (whips out) ->
back on Coach's shot, flips DELIVERED on the frame the ball enters the net, and exits up as the stamp slams (one DELIVERED). Final stamp = the kit's DELIVERED ✓
("SUCCESSFULLY" cut). Everything else is the ship renderer unchanged.
"""
import sys, json, math, subprocess, wave, os
sys.path.insert(0, "/path/to/sick-editing/scripts"); sys.path.insert(0, "/path/to/sick-editing/scripts/edits")
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import vidkit as vk
sys.path.insert(0, "/path/to/sick-editing/scripts/vfx")
from doc_cards import shipping_label, stamp, GREEN
from composite import impact_bw
from eases import crashIn
from eases import snapSettle, softLand, glide, cruise, accelExit, whip, popOver, softInOut

N8 = "/path/to/work/v2/N8_opus"; WK = f"{N8}/work"
SHIPW = "/path/to/work/ship_work/n8"; WWFILL = os.environ.get("WWFILL", f"{SHIPW}/ww_med")
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else \
    "/path/to/work/deliverables/ship/02b_express_returns_tracking.mp4"
PREVIEW = "--preview" in sys.argv
LOWRES = "--low" in sys.argv
W, H, FPS = 1080, 1920, 30
YEL, RED, NAVY = (255, 214, 10), (255, 59, 48), (8, 14, 32)
GI = 59.94 / 30.0                     # broadcast real speed in source frames per output frame

# ---------------------------------------------------------------- timeline
# ("play", clip, a, b, v0, v1): source a->b, speed (src frames / out frame) ramps v0->v1 with source progress
# ("freeze", clip, f, n) ; ("rew", clip, a, b, n): rewind scrub
SEGS = [
    ("play", "gi", 0, 118, GI, GI, "H1"),         # drive -> block -> flip -> landing, REAL speed, real call
    ("play", "gi", 118, 127, GI, 0.70, "H2"),     # ramp 100% -> 35%
    ("play", "gi", 127, 152, 0.70, 0.70, "H2b"),  # reaction: he's on the floor, the blocker stands over him
    ("rew", "gi", 152, 38, 8, "H3r"),             # rewind scrub (replay signifier, no HUD tag)
    ("play", "gi", 38, 58, 1.00, 0.55, "H3"),     # replay slow-mo into the freeze
    ("freeze", "gi", 58, 40, "H4"),               # FREEZE just before impact: "Reason: no pump fake."
    ("play", "gi", 58, 74, 0.62, 0.62, "H5"),     # impact at ~31% (hit = music downbeat)
    ("play", "gi", 74, 108, 0.62, 1.90, "H5b"),   # the flip, ramping back to real speed -> whip out on motion
    ("play", "ug", 42, 70, 1.0, 1.0, "U1"),       # Coach drives (real speed)
    ("play", "ug", 70, 75, 1.0, 0.38, "U2"),      # ramp into the pump fake
    ("play", "ug", 75, 82, 0.38, 0.38, "U2b"),
    ("freeze", "ug", 82, 42, "U3"),               # SAME freeze: #9 in the air, "He bit 👀"
    ("play", "ug", 82, 104, 0.524, 0.524, "U4"),  # step-through under him at ~50% (the lesson move gets time)
    ("play", "ug", 104, 120, 1.0, 1.0, "U5"),     # rise + release
    ("play", "ug", 120, 140, 0.75, 0.75, "U6"),   # ball flight -> through the net
    ("freeze", "ug", 140, 41, "U7"),              # glow hold after the make (1.33 s)
]
FR = []          # per output frame: (seg index, clip, fpos)
SEGF = []
for si, s in enumerate(SEGS):
    a0 = len(FR)
    if s[0] == "play":
        _, clip, a, b, v0, v1, _ = s; pos = float(a)
        while pos < b - 1e-6:
            FR.append((si, clip, pos)); pos += v0 + (v1 - v0) * (pos - a) / (b - a)
    elif s[0] == "freeze":
        _, clip, f, n, _ = s
        for k in range(n): FR.append((si, clip, float(f)))
    else:
        _, clip, a, b, n, _ = s
        for k in range(n): FR.append((si, clip, a + (b - a) * float(softInOut((k + 1) / n))))
    SEGF.append((a0, len(FR)))
NF = len(FR); TOTAL = NF / FPS
TAG = {s[-1]: i for i, s in enumerate(SEGS)}
def T(tag, end=False): return SEGF[TAG[tag]][1 if end else 0] / FPS
CUT = SEGF[TAG["U1"]][0]
T_IMP = T("H5")                       # unfreeze = impact replay (music downbeat)
T_BIT = T("U4")                       # unfreeze of the "He bit" freeze

# ---------------------------------------------------------------- sources (+ optical-flow slow motion)
_img = {}
def raw(clip, f):
    if clip == "gi":
        f = int(max(0, min(301, f)))
        p = f"{WK}/gi_clean/{f:04d}.jpg"
        if not os.path.exists(p): p = f"{WK}/gi/{f:04d}.jpg"
    else:
        f = int(max(0, min(294, f)))
        # SHIP pass: no blur bands. 'Clean WORLDWIDE' (F42-77) = temporal fill (real fence from neighbour frames);
        # his 'Reverse Step Through' label (F104-139) stays visible (his own move name); the make freeze F140 = filled.
        p = f"{WWFILL}/{f:04d}.jpg" if 42 <= f <= 77 else f"{SHIPW}/rst_fill/0140.jpg" if f == 140 else ""
        if not os.path.exists(p): p = f"{WK}/ug/{f:04d}.jpg"
    if (clip, f) not in _img:
        if len(_img) > 40: _img.clear()
        _img[(clip, f)] = cv2.imread(p)
    return _img[(clip, f)]
_dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _flow = {}
def flow(clip, a, b):
    k = (clip, a, b)
    if k not in _flow:
        if len(_flow) > 8: _flow.clear()
        ga = cv2.resize(cv2.cvtColor(raw(clip, a), cv2.COLOR_BGR2GRAY), (540, 960))
        gb = cv2.resize(cv2.cvtColor(raw(clip, b), cv2.COLOR_BGR2GRAY), (540, 960))
        _flow[k] = cv2.resize(_dis.calc(ga, gb, None), (W, H)) * 2.0
    return _flow[k]
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def frame(clip, fpos, interp=True):
    i = int(math.floor(fpos)); p = fpos - i
    if p < 0.1 or not interp: return raw(clip, i + (1 if p > 0.5 else 0)).astype(np.float32)
    if p > 0.9: return raw(clip, i + 1).astype(np.float32)
    Ff, Fb = flow(clip, i, i + 1), flow(clip, i + 1, i)
    A = cv2.remap(raw(clip, i), GX - p * Ff[..., 0], GY - p * Ff[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    B = cv2.remap(raw(clip, i + 1), GX - (1 - p) * Fb[..., 0], GY - (1 - p) * Fb[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return A.astype(np.float32) * (1 - p) + B.astype(np.float32) * p

# ---------------------------------------------------------------- masks (SAM 2 for the broadcast, MediaPipe v1 for Coach)
def soft(m):
    m = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)
def load_npy(tag, idx):
    m = np.zeros((H, W), np.float32)
    for i in idx: m = np.maximum(m, np.load(f"{WK}/masks/{tag}_{i}.npy").astype(np.float32))
    return soft(m)
def load_png(p): return soft(cv2.imread(p, 0).astype(np.float32) / 255)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def radial(cx, cy, r): return np.clip(1.6 - np.hypot(XX - cx, YY - cy) / r, 0, 1)
M_GIA = load_png(f"{WK}/sam_gi58/mask_00000.png"); M_DUNK = load_png(f"{WK}/sam_dk58/mask_00000.png")
K_GIA = np.clip(M_GIA + M_DUNK + radial(400, 345, 120), 0, 1)
M_D9 = load_npy("ug82", [0]); M_UG82 = load_npy("ug82", [3]); K_BIT = np.clip(M_D9 + M_UG82, 0, 1)
M_UG140 = load_npy("ug140", [0]); K_END = np.clip(M_UG140 + radial(598, 640, 190), 0, 1)
def glow_of(m): return cv2.GaussianBlur(cv2.dilate(m, np.ones((25, 25), np.uint8)), (0, 0), 16)
G_GIA, G_BIT, G_END = glow_of(M_GIA), glow_of(M_D9), glow_of(M_UG140)

def spotlight(img, keep, glow, col, age, ramp=0.6):
    """rack-focus freeze: bg desaturate+dim+blur ramps; ONE glow edge on the chosen player, pulsing."""
    d = float(softInOut(min(1.0, age / ramp)))
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    bg = img * (1 - 0.72 * d) + gray * 0.72 * d; bg *= (1 - 0.52 * d)
    bg = cv2.GaussianBlur(bg, (0, 0), 0.7 + 9.3 * d)
    pulse = 1.0 + 0.40 * math.sin(age * 2 * math.pi * 1.6)
    g = np.clip(glow * 1.7 * d * pulse, 0, 1)[..., None]
    bg = bg * (1 - g) + np.array(col[::-1], np.float32) * g
    k = keep[..., None]
    return bg * (1 - k) + img * k
def unspot(img, keep, glow, col, age, dur=0.25):
    """release: the spotlight falls away fast (accelExit) as the play resumes."""
    r = 1 - float(accelExit(min(1.0, age / dur)))
    if r <= 0.01: return img
    return img * (1 - r) + spotlight(img, keep, glow, col, 9.0) * r

def cam(img, z, cx, cy):
    if abs(z - 1) < 1e-4: return img
    M = np.float32([[z, 0, (1 - z) * cx], [0, z, (1 - z) * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def cam_pt(x, y, z, cx, cy): return (cx + (x - cx) * z, cy + (y - cy) * z)

# ---------------------------------------------------------------- graphics
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def text_img(spans, size):
    """plain type with a dark outline + soft shadow (readable on footage without a band)."""
    li = vk.line_img(spans, size); pad = 26
    o = Image.new("RGBA", (li.width + 2 * pad, li.height + 2 * pad), (0, 0, 0, 0)); o.alpha_composite(li, (pad, pad))
    a = np.asarray(o.split()[3]).astype(np.uint8)
    st = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    sh = cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9), np.uint8)), (0, 0), 9)
    base = np.zeros((o.height, o.width, 4), np.uint8)
    base[..., 3] = np.clip(sh * 0.75 + st * 0.0, 0, 255).astype(np.uint8)
    out = Image.fromarray(base, "RGBA")
    stroke = Image.new("RGBA", o.size, (0, 0, 0, 0)); stroke.putalpha(Image.fromarray((st * 0.85).astype(np.uint8)))
    out.alpha_composite(stroke); out.alpha_composite(o)
    if out.width > W - 40: r = (W - 40) / out.width; out = out.resize((W - 40, int(out.height * r)), Image.LANCZOS)
    return out
def paste(fr, im, cx, cy, a=1.0, sc=1.0, blur=0.0):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if blur > 0.4: im = im.filter(ImageFilter.GaussianBlur(blur))
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def frost_band(fr, y0, y1, feather=55, core=(0, 0), a_lo=150, a_hi=215):
    """frosted glass band (blur + navy tint, darker core over old text, feathered edges) — never a solid bar."""
    y0 = int(y0); y1 = int(y1)
    if y1 <= 0 or y0 >= H: return
    yy0, yy1 = max(0, y0), min(H, y1)
    reg = fr.crop((0, yy0, W, yy1)); sw, sh = W // 6, max(1, (yy1 - yy0) // 6)
    reg = reg.resize((sw, sh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7)).resize((W, yy1 - yy0), Image.BICUBIC)
    tint = np.zeros((yy1 - yy0, 1), np.float32)
    for j in range(yy1 - yy0):
        y = yy0 + j; c = 1.0 if core[0] <= y <= core[1] else max(0.0, 1 - min(abs(y - core[0]), abs(y - core[1])) / 90)
        tint[j] = a_lo + (a_hi - a_lo) * c
    ov = Image.fromarray(np.concatenate([np.broadcast_to(np.array(NAVY, np.uint8), (yy1 - yy0, W, 3)),
                                         np.broadcast_to(tint.astype(np.uint8)[:, :, None], (yy1 - yy0, W, 1))], 2), "RGBA")
    reg = reg.convert("RGBA"); reg.alpha_composite(ov)
    m = np.ones((yy1 - yy0,), np.float32)
    for j in range(yy1 - yy0):
        y = yy0 + j; e = min(y - y0, y1 - 1 - y); m[j] = min(1.0, e / feather)
    mask = Image.fromarray(np.broadcast_to((m * 255).astype(np.uint8)[:, None], (yy1 - yy0, W)).copy(), "L")
    fr.paste(reg, (0, yy0), mask)

def glass_card(bgr, x0, y0, x1, y1, r=46):
    """rounded frosted card drawn into a BGR float frame (source space)."""
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    reg = bgr[y0:y1, x0:x1]
    sm = cv2.resize(reg, ((x1 - x0) // 6, (y1 - y0) // 6), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 3.5); bl = cv2.resize(sm, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
    bl = bl * 0.50 + np.array(NAVY[::-1], np.float32) * 0.50
    m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, x1 - x0 - 1, y1 - y0 - 1], r, fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    bgr[y0:y1, x0:x1] = reg * (1 - m) + bl * m

def rgb_split(im, amp):
    if amp < 0.5: return im
    a = im.split()[3]; o = Image.new("RGBA", (im.width + 40, im.height), (0, 0, 0, 0))
    cy_ = Image.new("RGBA", im.size, (0, 230, 255, 0)); cy_.putalpha(a.point(lambda v: int(v * 0.75)))
    ye = Image.new("RGBA", im.size, (255, 214, 10, 0)); ye.putalpha(a.point(lambda v: int(v * 0.75)))
    o.alpha_composite(cy_, (int(20 - amp), 0)); o.alpha_composite(ye, (int(20 + amp), 0)); o.alpha_composite(im, (20, 0))
    return o
def pill_box(text):
    return cached(("pill", text), lambda: vk.card_img({"lines": [[[[text, "black"]], 84]], "style": "pill", "bg": "yellow"}, 1.0))
def pill(fr, text, tx, ty, age, out_age=None, up=False):
    """the rhyme device: identical yellow pill for BOTH defenders in the air; the pointer always hits the target
    (tx, ty) even when the box is clamped to the frame. snapSettle from 1.5x on the freeze; accelExit on release."""
    box = pill_box(text); bw, bh = box.width, box.height
    if out_age is None:
        p = float(snapSettle(age / 0.37)); sc = 1.5 - 0.5 * p; al = min(1.0, 0.25 + 0.75 * age / (4 / FPS)); dy = 0
    else:
        q = float(accelExit(out_age / 0.25)); sc = 1.0; al = 1 - q; dy = -80 * q
    ph = 40 * sc
    cy = (ty + ph + bh * sc / 2 - 12) if up else (ty - ph - bh * sc / 2 + 12)
    cx = min(max(tx, bw * sc / 2 + 16), W - bw * sc / 2 - 16)
    layer = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    paste(layer, box, cx, cy + dy, a=1.0, sc=sc)
    d = ImageDraw.Draw(layer); px = min(max(tx, cx - bw * sc / 2 + 50), cx + bw * sc / 2 - 50)
    yb = cy + dy + (-bh * sc / 2 + 14 if up else bh * sc / 2 - 22)
    tip = yb - ph if up else yb + ph
    d.polygon([(px - 26 * sc, yb), (px + 26 * sc, yb), (px, tip)], fill=vk.COL["yellow"])
    if al < 1: layer.putalpha(layer.split()[3].point(lambda v: int(v * al)))
    fr.alpha_composite(layer)

def word(fr, key, spans, size, cx, cy, t, t0, t_out=None, dy=46, hero=False, sc0=2.3, exit_dur=0.2, exit_dy=-70):
    """entry: offset + softLand (hero: snapSettle from oversize + RGB split), 4-frame opacity helper, smear blur."""
    a = t - t0
    if a < 0: return
    if t_out is not None and t >= t_out + exit_dur: return
    im = cached(key, lambda: text_img(spans, size))
    if hero:
        p = float(snapSettle(a / 0.37)); sc = sc0 + (1 - sc0) * p; y = cy
        fi = int(round(a * FPS)); amp = 0 if fi > 8 else [6, 10, 10, 10, 10, 8, 5, 3, 1][fi]
        im = rgb_split(im, amp)
    else:
        p = float(softLand(a / 0.40)); sc = 1.0; y = cy + dy * (1 - p)
    al = min(1.0, 0.25 + 0.75 * a / (4 / FPS)); bl = 10 * 0.5 ** (a * FPS) if a * FPS < 4 else 0
    if t_out is not None and t >= t_out:
        q = float(accelExit((t - t_out) / exit_dur)); y += exit_dy * q; al *= (1 - q)
    paste(fr, im, cx, y, a=al, sc=sc, blur=bl)

def _comp(fr, im, xy):
    x, y = xy; im = im.convert("RGBA")
    x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x0 < x1 and y0 < y1: fr.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))
def read_s(nw): return nw / 3.5 + 0.4           # house rule: min hold per card

# ---------------------------------------------------------------- text plan (time, card) — printed into the .md
TXT = {}
TXT["out"] = (0.0, 1.42)                                      # Out for delivery 📦 (3 words: >= 1.26 s)
TXT["addr"] = (2.47, 3.62)                                    # Wrong address. (after the "rejected" call ends 2.42)
TXT["reason"] = (T("H4"), T_IMP + 0.25)                       # pill on the blocker
TXT["up"] = (CUT / FPS + 0.30, T("U3") - 0.267)               # Send him upstairs.
TXT["bit"] = (T("U3"), T_BIT + 0.25)
TXT["step"] = (T("U4") + 0.25, T("U7"))                       # Stay downstairs. -> glides onto the card
TXT["deliv"] = (T("U7"), TOTAL)                               # green DELIVERED stamp on the make
# the COACH EXPRESS label: in on the impact replay, RETURNED slams on a beat of Coach's track (track 1.08 s)
T_STAMP = T_IMP + (1.08 - 0.14) - 1.0 / FPS
# 02b: the live tracking card (props v3) replaces the label. Event frames come from the timeline itself:
N_BLOCK = next(n for n in range(SEGF[TAG["H5"]][0], NF) if FR[n][2] >= 68)     # replay contact (hook contact = gi 68, frames 34-35)
N_MAKE = next(n for n in range(NF) if FR[n][1] == "ug" and FR[n][2] >= 139)    # ball enters the net (ug F139)
C1_N0 = SEGF[TAG["H3"]][0]                     # card 1: in at the replay start, whips out with the picture at CUT
C2_N0 = SEGF[TAG["U6"]][0]                     # card 2: back on the ball flight, top-left (clear of ball/rim/his label)
TXT["track1"] = (C1_N0 / FPS + 0.05, CUT / FPS); TXT["track2"] = (C2_N0 / FPS, TOTAL)
PV3 = "/path/to/work/ship_work/v3_02b"; KIT = "/path/to/sick-editing/assets/props_ink"
def make_cards():
    env = {**os.environ, "PROP_ASSETS": KIT}; R2 = "/path/to/sick-editing/scripts/vfx/props_v2"; os.makedirs(PV3, exist_ok=True)
    A, B, C = "/assets/track_out_for_delivery.png", "/assets/track_delivery_failed.png", "/assets/track_delivered.png"
    for name, n0, n1, prm in (
        ("card1", C1_N0, CUT, {"states": [[A, 0, "pop"], [B, (N_BLOCK - C1_N0) / FPS, "fail"]], "x": 40, "y": 1345, "w": 420,
                               "from": "left", "tIn": 0.05}),
        ("card2", C2_N0, NF, {"states": [[B, 0, "pop"], [C, (N_MAKE - C2_N0) / FPS, "win"]], "x": 40, "y": 190, "w": 420,
                              "from": "top", "tIn": 0.0, "inDur": 0.24,
                              "tOut": (N_MAKE + 1 - C2_N0) / FPS})):   # exits (accelerating up, ~8 f) AS the DELIVERED stamp slams
        json.dump(prm, open(f"{PV3}/{name}.json", "w"))
        subprocess.run(["node", "render.js", "--dir", "../props_v3/tracking_card", "--prop", "tracking_card", "--params", f"{PV3}/{name}.json",
                        "--out", f"{PV3}/{name}", "--dur", f"{(n1 - n0) / FPS:.4f}"], cwd=R2, env=env, check=True)
if "--props" in sys.argv or not os.path.exists(f"{PV3}/card2/meta.json"): make_cards()
sys.path.insert(0, "/path/to/sick-editing/scripts/vfx/props_v2")
from prop_layer import PropSeq, stack
CARDS = [PropSeq(f"{PV3}/card1", C1_N0), PropSeq(f"{PV3}/card2", C2_N0)]
# the final stamp = the kit's DELIVERED ✓ (ink), same size class + crashIn motion as before
_sd = Image.open(f"{KIT}/stamp_delivered.png").convert("RGBA"); STAMP_D = _sd.resize((600, int(600 * _sd.height / _sd.width)), Image.LANCZOS)
STEP_G0, STEP_G1 = T("U5") - 0.24, T("U5")

# ---------------------------------------------------------------- frame render
def render(n):
    t = n / FPS; si, clip, fpos = FR[n]; tag = SEGS[si][-1]; a0, a1 = SEGF[si]; age = (n - a0) / FPS
    img = frame(clip, fpos, interp=(SEGS[si][0] == "play"))
    z, cx, cy = 1.0, W / 2, H / 2
    if tag == "H4":   # the blocker: punch-in snap + softLand tail + creep, spotlight ramps
        img = spotlight(img, K_GIA, G_GIA, RED, age)
        z = 1.22 - 0.10 * float(softLand(age / 0.47)) + 0.05 * age; cx, cy = 690, 560
    elif tag == "H5" and age < 0.3:
        img = unspot(img, K_GIA, G_GIA, RED, age)
        z0 = 1.12 + 0.05 * (36 / FPS); z = z0 + (1.0 - z0) * float(accelExit(age / 0.3)); cx, cy = 690, 560
    elif tag == "H3":  # slow push into the replay
        z = 1.0 + 0.04 * float(cruise(age / (SEGF[si][1] - a0) * FPS)); cx, cy = 690, 560
    elif tag == "U3":  # SAME treatment on #9
        img = spotlight(img, K_BIT, G_BIT, RED, age)
        z = 1.22 - 0.10 * float(softLand(age / 0.47)) + 0.05 * age; cx, cy = 450, 760
    elif tag == "U4" and age < 0.3:
        img = unspot(img, K_BIT, G_BIT, RED, age)
        z0 = 1.12 + 0.05 * (33 / FPS); z = z0 + (1.0 - z0) * float(accelExit(age / 0.3)); cx, cy = 450, 760
    elif tag in ("U5", "U6"):  # slow push toward the rim during the shot
        tt = (n - SEGF[TAG["U5"]][0]) / (SEGF[TAG["U6"]][1] - SEGF[TAG["U5"]][0])
        z = 1.0 + 0.15 * float(cruise(tt)); cx, cy = 590, 820
    elif tag == "U7":  # the make: ONE spring (popOver push) + creep; yellow spotlight on Coach, rim+ball stay lit
        img = spotlight(img, K_END, G_END, YEL, age, ramp=0.5)
        z = 1.15 + 0.06 * float(glide(age / 0.5)) + 0.04 * age; cx, cy = 590, 820
    elif tag == "H2b":  # reaction: gentle creep in on the blocker over the fallen dunker
        z = 1.0 + 0.06 * float(cruise(age / ((a1 - a0) / FPS))); cx, cy = 600, 900
    img = cam(img, z, cx, cy)
    if n in (34, 35):   # 2-frame B/W manga impact on the contact (frames replaced, no hit-stop)
        img = impact_bw(img[..., ::-1], phase=n - 34, center=(440, 300))[..., ::-1].astype(np.float32)
    if clip == "ug" and tag in ("U1", "U2", "U2b"):   # frosted top band over his (erased) 'Clean ✅ WORLDWIDE' area;
        u = t - T("U3"); off = -560 * float(accelExit((u + 0.267) / 0.267)) if u > -0.267 else 0.0   # exits up ON the freeze
        pim = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
        pass   # SHIP: frosted band removed (old text is erased by temporal fill now)
        img = np.asarray(pim.convert("RGB"))[..., ::-1].astype(np.float32)
    # ---- rewind scrub: vertical smear + slight desat (replay signifier)
    if tag == "H3r":
        k = n - a0; L = int(30 + 60 * math.sin(math.pi * (k + 0.5) / (a1 - a0)))
        img = cv2.blur(img, (1, L | 1)); g = img.mean(2, keepdims=True); img = img * 0.6 + g * 0.4
    img = stack(img[..., ::-1], n, CARDS)[..., ::-1]      # 02b: tracking card (+ its camera jolt), under the words
    # ---- whip to Coach: departing accelExit (smear to 120 px ON the cut), arriving 'whip' resolving over 8 f
    dx = 0.0; L = 0
    if CUT - 7 <= n < CUT:
        p = (n - (CUT - 7) + 1) / 7; dx = 320 * float(accelExit(p)); L = int(3 + 117 * float(accelExit(p)))
    elif CUT <= n < CUT + 8:
        p = (n - CUT) / 8; r = 1 - float(whip(p)); dx = -320 * r; L = int(120 * r)
    if abs(dx) > 0.5:
        img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if L > 2: img = cv2.blur(img, (L | 1, 1))
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")

    # ---- words
    s, e = TXT["out"]
    word(fr, "out", [["Out for ", "white"], ["delivery", "yellow"], [" 📦", "white"]], 118, W / 2, 1400, t, s, e, hero=True, sc0=1.9)
    s, e = TXT["addr"]
    word(fr, "addr", [["Wrong address.", "white"]], 124, W / 2, 400, t, s, e, dy=-46, exit_dy=-70)
    if tag == "H4":
        hx, hy = cam_pt(900, 1060, z, cx, cy); pill(fr, "Reason: no pump fake.", hx, hy, age, up=True)
    elif tag == "H5" and age < 0.25:
        hx, hy = cam_pt(900, 1060, 1.0, cx, cy); pill(fr, "Reason: no pump fake.", hx, hy, 1.0, out_age=age, up=True)
    s, e = TXT["up"]
    word(fr, "up", [["Send him ", "white"], ["upstairs.", "yellow"]], 132, W / 2, 535, t, s, e, dy=40, exit_dy=-560, exit_dur=0.267)
    if tag == "U3":
        hx, hy = cam_pt(380, 470, z, cx, cy); pill(fr, "He bit 👀", hx, hy, age)
    elif tag == "U4" and age < 0.25:
        hx, hy = cam_pt(380, 470, 1.0, cx, cy); pill(fr, "He bit 👀", hx, hy, 1.0, out_age=age)
    s, e = TXT["step"]
    SD = [["Stay ", "white"], ["downstairs.", "yellow"]]
    if t < STEP_G0:
        word(fr, "stay", SD, 132, W / 2, 535, t, s, None, dy=40)
    elif t < STEP_G1:   # SHIP: leaves up (accelExit) as his own 'Reverse Step Through' label cuts in at U5
        q = float(accelExit(min(1.0, (t - STEP_G0) / (STEP_G1 - STEP_G0))))
        paste(fr, cached("stay", lambda: text_img(SD, 132)), W / 2, 535 - 640 * q)
    s, e = TXT["deliv"]
    if t >= s:   # hard swap on the make: the green stamp slams onto the card (crashIn: 1.8x ghost -> 0.86 -> 1.0)
        u = (t - s) / 0.33; sc = 1.8 - 0.8 * float(crashIn(min(1.0, u)))
        tx, ty = cam_pt(541, 930, z, cx, cy)
        paste(fr, STAMP_D, tx, ty, a=min(1.0, 0.35 + 0.65 * u * 3), sc=sc * 0.95)
    arr = np.asarray(fr.convert("RGB")).astype(np.float32)

    return np.clip(arr, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- audio
SR = 44100
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
def rms(x): return float(np.sqrt((x ** 2).mean()) + 1e-9)
def db(x): return 10 ** (x / 20)
TRACK_DOWNBEAT = 0.14                 # beat_this downbeat in Coach's track that lands on the replay impact
def env(times, vals, n):
    tt = np.arange(n) / SR; return np.interp(tt, times, vals).astype(np.float32)
def audio(path):
    hk, ug = rd(f"{WK}/gi_audio.wav"), rd(f"{WK}/ug_audio.wav")
    need = int(TOTAL * SR) + 1
    out = np.zeros((need, 2), np.float32)
    # broadcast: real time from 0 (H1 is real speed, so the call stays in sync); it simply runs on under the replay
    tail = hk[int(4.82 * SR):]; pp = np.concatenate([tail, tail[::-1]])
    h = hk.copy()
    while len(h) < int((T_IMP + 0.05) * SR):
        xf = int(0.03 * SR); seg = pp.copy()
        h = np.concatenate([h[:-xf], h[-xf:] * np.linspace(1, 0, xf)[:, None] + seg[:xf] * np.linspace(0, 1, xf)[:, None], seg[xf:]])
    h = h[:int((T_IMP + 0.05) * SR)].copy()
    gain = rms(ug[int(2.0 * SR):int(8.0 * SR)]) / rms(hk) * 0.80
    h *= gain
    he = env([0, 0.03, T("H4") + 0.35, T_IMP - 0.32, T_IMP - 0.30, 10], [0, 1, 1, db(-6), db(-12), db(-12)], len(h))
    he[-int(0.06 * SR):] *= np.linspace(1, 0, int(0.06 * SR))
    out[:len(h)] += h * he[:, None]
    # Coach's track: pre-lap under the freeze (quiet), duck before the hit, FULL on the impact downbeat
    t_start = T_IMP - 0.10                       # the track's first hit (0.14 s) lands ON the replay impact
    off = TRACK_DOWNBEAT - (T_IMP - t_start)     # track time at t_start
    u = ug[int(off * SR):]
    ln = need - int(t_start * SR)
    if len(u) < ln:                              # extend with an 8-beat crossfaded loop (beat 0.46 s)
        lp0, lp1 = int(5.74 * SR), int((5.74 + 8 * 0.46) * SR); loop = ug[lp0:lp1]; xf = int(0.05 * SR)
        while len(u) < ln:
            tail = u[-xf:] * np.linspace(1, 0, xf)[:, None] + loop[:xf] * np.linspace(0, 1, xf)[:, None]
            u = np.concatenate([u[:-xf], tail, loop[xf:]])
    u = u[:ln].copy()
    tl = np.arange(ln) / SR + t_start
    # the "He bit" freeze starts on a downbeat (track 3.88) and is timed so the track's own break (4.85-5.25, ~12 dB
    # under) is the silence before the unfreeze; the step-through lands on the next hit (5.28)
    ue = np.ones(ln, np.float32)
    out[int(t_start * SR):int(t_start * SR) + ln] += u * ue[:, None]
    out[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
    out = np.tanh(out * 1.05) / np.tanh(1.05)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    print("audio: broadcast gain x%.2f; track off %.3f at t %.2f; downbeat on impact %.2f" % (gain, off, t_start, T_IMP))

def plan():
    print("total %.3f s, %d frames; cut %d (%.2f s)" % (TOTAL, NF, CUT, CUT / FPS))
    for i, s in enumerate(SEGS):
        a, b = SEGF[i]; print("  %-4s %5.2f-%5.2f  (%d f)  %s" % (s[-1], a / FPS, b / FPS, b - a, s[:-1]))
    tb = TRACK_DOWNBEAT - T_IMP
    print("track time at: U3 unfreeze %.2f, make (ug F139) %.2f, end %.2f" % (T_BIT + tb, next(n for n in range(NF) if FR[n][1] == 'ug' and FR[n][2] >= 139) / FPS + tb, TOTAL + tb))
    for k, (s, e) in TXT.items(): print("  text %-8s %5.2f -> %5.2f (%.2f s)" % (k, s, e, e - s))

if __name__ == "__main__":
    plan()
    if "--plan" in sys.argv: sys.exit()
    if PREVIEW:
        os.makedirs(f"{N8}/test", exist_ok=True)
        for ts in [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]:
            cv2.imwrite(f"{N8}/test/pv_{ts:.2f}.jpg", cv2.resize(render(min(NF - 1, int(round(ts * FPS))))[..., ::-1], (540, 960))); print("pv", ts, flush=True)
        sys.exit()
    wav = f"{WK}/out.wav"; audio(wav); vid = f"{WK}/out_v.mp4"
    sz = "540x960" if LOWRES else f"{W}x{H}"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-vf", f"scale={sz}", "-c:v", "libx264", "-crf", "16" if not LOWRES else "22", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for n in range(NF):
        enc.stdin.write(render(n).tobytes())
        if n % 30 == 0: print("frame", n, flush=True)
    enc.stdin.close(); enc.wait()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    import re
    ml = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ml)[-1]); g = -14.0 - I; print("integrated %.1f LUFS -> gain %.1f dB" % (I, g))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", f"volume={g:.2f}dB", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
    print("done", OUT)
