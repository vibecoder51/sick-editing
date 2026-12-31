"""Motion-graphics edit of Coach's 1.38M gather video: 'COUNT HIS STEPS'."""
import sys, json, math, subprocess, wave, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/path/to/work/scripts")
import vidkit as vk

S = "/path/to/work"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{S}/deliverables/vids/A_count_his_steps_mograph.mp4"
PREVIEW = "--preview" in sys.argv
W, H, FPS, SFPS = 1080, 1920, 30, 60
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL, PUR, WHT, RED = (255, 214, 10), (150, 40, 230), (255, 255, 255), (255, 59, 48)
T = {k: {int(f): b for f, b in v.items()} for k, v in json.load(open(f"{S}/mg/tracks_full.json")).items()}

def src(f):
    f = int(max(0, min(435, f)))
    p = f"{S}/mg/src/c{f:04d}.jpg" if f >= 130 else f"{S}/mg/src/{f:04d}.jpg"
    return cv2.imread(p)

# ---------------- timeline ----------------
# cuts snapped to the music grid (115 bpm, beat 0.522 s, first beat 0.26 s):
# CUT1 1.30 · FZ1 4.43 · CUT2 6.00 · FZ2 9.65
SEGS = [("play", 0, 78, 1.0), ("play", 130, 146, 1.0), ("play", 146, 212, 0.385), ("freeze", 212, 1.15),
        ("play", 212, 256, 1.75), ("play", 258, 300, 1.6), ("play", 300, 400, 0.557), ("play", 400, 413, 1.0),
        ("freeze", 413, 1.7)]
segT = []; t = 0.0
for s in SEGS:
    d = s[2] if s[0] == "freeze" else (s[2] - s[1]) / SFPS / s[3]
    segT.append((t, t + d)); t += d
TOTAL = t
CUT1, CUT2 = segT[1][0], segT[5][0]          # angle1->2, angle2->3
FZ1, FZ2 = segT[3], segT[8]

def frame_at(tt):
    for i, (s, (a, b)) in enumerate(zip(SEGS, segT)):
        if a <= tt < b or i == len(SEGS) - 1:
            if s[0] == "freeze": return s[1], i, tt - a
            return s[1] + (tt - a) * SFPS * s[3], i, tt - a
    return 413, len(SEGS) - 1, 0

def out_time_of_src(f):
    for s, (a, b) in zip(SEGS, segT):
        if s[0] == "play" and s[1] <= f <= s[2]: return a + (f - s[1]) / SFPS / s[3]
    return None

# ---------------- easing / springs ----------------
def spring(age, k=14.0, w=20.0):
    if age <= 0: return 0.0
    return 1 - math.exp(-k * age) * math.cos(w * age)
def ease_out(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

# ---------------- masks for spotlight freezes ----------------
def coach_mask(f, maskdir, posej):
    P = json.load(open(posej)); n = len(P.get(str(f), []))
    img = cv2.imread(f"{S}/mg/src/{f:04d}.jpg"); hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    u = np.zeros(img.shape[:2], bool)
    for i in range(n): u |= np.load(f"{maskdir}/mask_{f:04d}_{i}.npy")
    turq = (hsv[..., 0] > 90) & (hsv[..., 0] < 110) & (hsv[..., 1] > 140)
    nl, lab = cv2.connectedComponents(u.astype(np.uint8)); keep = np.zeros_like(u)
    for k in range(1, nl):
        c = lab == k
        if (turq & c).sum() > 1500: keep |= c
    ball = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 18) & (hsv[..., 1] > 140) & (hsv[..., 2] > 110)
    near = cv2.dilate(keep.astype(np.uint8), np.ones((81, 81), np.uint8)).astype(bool)
    keep |= ball & near
    keep = cv2.morphologyEx(keep.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    return cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2.0)
MASK1 = coach_mask(212, f"{S}/coach/full", f"{S}/coach/pose_A.json")
MASK2 = coach_mask(413, f"{S}/mg/p3", f"{S}/mg/pose_3.json")

def bbox(m):
    ys, xs = np.where(m > 0.5); return xs.min(), ys.min(), xs.max(), ys.max()

# ---------------- text helpers ----------------
def word_img(text, size, color, stroke=0):
    return vk.card_img({"lines": [[[[text, color]], size]], "style": "plain"}, 1.0)
def card(lines, scale=1.0, style="plain", bg="purple"):
    return vk.card_img({"lines": lines, "style": style, "bg": bg}, scale)
_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def paste_center(fr, im, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    if scale <= 0.02 or alpha <= 0.01: return
    if abs(scale - 1) > 0.01: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if abs(rot) > 0.2: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def chip(num, kind):
    def mk():
        if kind == "Y":
            im = Image.new("RGBA", (150, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([8, 8, 142, 162], 18, fill=YEL + (255,)); f = ImageFont.truetype(FB, 112)
            d.text((75, 88), num, font=f, fill=(0, 0, 0, 255), anchor="mm")
        else:
            im = Image.new("RGBA", (150, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([8, 8, 142, 162], 18, fill=(255, 255, 255, 255)); f = ImageFont.truetype(FB, 112)
            d.text((75, 88), num, font=f, fill=(0, 0, 0, 255), anchor="mm")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: int(v * .6)))
        sh = sh.filter(ImageFilter.GaussianBlur(8)); o = Image.new("RGBA", (190, 210), (0, 0, 0, 0))
        o.alpha_composite(sh, (24, 30)); o.alpha_composite(im, (20, 20)); return o
    return cached(("chip", num, kind), mk)

def pill_gather():
    def mk():
        im = Image.new("RGBA", (460, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([10, 10, 450, 220], 46, fill=PUR + (255,))
        d.text((230, 82), "(GATHER)", font=ImageFont.truetype(FB, 76), fill=YEL + (255,), anchor="mm")
        d.text((230, 160), "0 step", font=ImageFont.truetype(FB, 72), fill=(255, 255, 255, 255), anchor="mm")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: int(v * .6)))
        sh = sh.filter(ImageFilter.GaussianBlur(10)); o = Image.new("RGBA", (500, 270), (0, 0, 0, 0))
        o.alpha_composite(sh, (24, 30)); o.alpha_composite(im, (20, 20)); return o
    return cached("pill", mk)

PLANTS = [("Y1", 152), ("Y2", 170), ("G", 204), ("W1", 304), ("W2", 375)]
PLANT_T = {k: out_time_of_src(f) for k, f in PLANTS}

# ---------------- frame render ----------------
def render(n):
    tt = n / FPS; f, si, local = frame_at(tt); fi = int(round(f))
    img = src(fi).astype(np.float32)
    kind = SEGS[si][0]
    # --- freeze spotlight
    if kind == "freeze":
        m = MASK1 if si == 3 else MASK2; glowc = PUR if si == 3 else YEL
        dur = SEGS[si][2]; p = local / dur
        gray = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None].repeat(3, 2)
        dim = ease_out(local / 0.18)
        bg = img * (1 - 0.75 * dim) + gray * (0.75 * dim); bg = bg * (1 - 0.55 * dim)
        bg = cv2.GaussianBlur(bg, (0, 0), 1 + 5 * dim)
        glow = cv2.GaussianBlur(cv2.dilate(m, np.ones((25, 25), np.uint8)), (0, 0), 18) * dim * 1.6
        gcol = np.array(glowc[::-1], np.float32)
        bg = bg * (1 - np.clip(glow, 0, 1)[..., None]) + gcol * np.clip(glow, 0, 1)[..., None]
        img = bg * (1 - m[..., None]) + img * m[..., None]
        # ken burns push toward Coach
        x0, y0, x1, y1 = bbox(m); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        z = 1.0 + 0.10 * ease_out(p)
        M = cv2.getRotationMatrix2D((cx, cy), 0, z); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    # --- camera shake on impacts
    shake_ts = [0.0, FZ1[0], FZ2[0]] + [v for v in PLANT_T.values() if v]
    amp = 0
    for st in shake_ts:
        a = tt - st
        if 0 <= a < 0.16: amp = max(amp, (16 if st in (0.0, FZ1[0], FZ2[0]) else 7) * (1 - a / 0.16))
    if amp > 0:
        rng = np.random.default_rng(n); dx, dy = rng.uniform(-amp, amp, 2)
        img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    # --- whip transitions
    for c in (CUT1, CUT2):
        d = tt - c
        if -0.13 < d < 0.13:
            k = int(90 * (1 - abs(d) / 0.13)) | 1
            if k > 3: img = cv2.blur(img, (k, 1))
            if abs(d) < 0.04: img = img * 0.5 + 255 * 0.5
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
    d = ImageDraw.Draw(fr)
    # --- hide old top text (angle 1 + 2): designed top gradient
    if fi <= 257 and kind != "freeze" or (kind == "freeze" and si == 3):
        top = fr.crop((0, 0, W, 700)).filter(ImageFilter.GaussianBlur(48))
        top = top.filter(ImageFilter.GaussianBlur(30))
        dk = Image.new("RGBA", top.size, (0, 0, 0, 0)); dkd = ImageDraw.Draw(dk)
        for y in range(700):
            core = 1.0 if 250 <= y <= 600 else max(0.0, 1 - min(abs(y - 250), abs(y - 600)) / 120)
            dkd.line([(0, y), (W, y)], fill=(8, 14, 32, int(170 + 70 * core)))
        top.alpha_composite(dk)
        msk = Image.new("L", top.size, 255); md = ImageDraw.Draw(msk)
        for y in range(600, 700): md.line([(0, y), (W, y)], fill=int(255 * (1 - (y - 600) / 100)))
        fr.paste(top, (0, 0), msk)
    # --- floor shockwave rings at plants
    for k, pf in PLANTS:
        pt = PLANT_T.get(k)
        if pt is None: continue
        a = tt - pt
        if 0 <= a < 0.55 and k in T and fi in T[k]:
            x, y, w, h = T[k][fi]
            cx = x + w / 2 - (w * 0.9 if k[0] != "G" else 0); cy = y + h + 18
            r = ease_out(a / 0.55); col = YEL if k[0] == "Y" else (PUR if k == "G" else WHT)
            ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            for j, sc in enumerate((1.0, 0.65)):
                rx, ry = (90 + 190 * r) * sc, (26 + 55 * r) * sc
                od.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=col + (int(255 * (1 - r)),), width=int(10 - 6 * r))
            fr.alpha_composite(ov)
    # --- tracked chips (spring in, follow the feet)
    for k, lab_, kind_ in (("Y1", "1", "Y"), ("Y2", "2", "Y"), ("W1", "1", "W"), ("W2", "2", "W")):
        if k in T and fi in T[k]:
            x, y, w, h = T[k][fi]; age = tt - (PLANT_T[k] or 0)
            sc = spring(age) * 1.0
            paste_center(fr, chip(lab_, kind_), x + w / 2, y + h / 2, scale=max(0, sc), rot=(1 - min(1, age / 0.3)) * -12)
            # strike the dribble chips during freeze 1
            if kind_ == "Y" and si == 3:
                pr = ease_out((local - 0.25) / 0.3)
                if pr > 0:
                    cx, cy = x + w / 2, y + h / 2
                    d.line([(cx - 80, cy + 70), (cx - 80 + 160 * pr, cy + 70 - 140 * pr)], fill=RED + (255,), width=16)
    if "G" in T and fi in T["G"]:
        x, y, w, h = T["G"][fi]; age = tt - PLANT_T["G"]
        pulse = 1 + (0.06 * math.sin((local) * 9) if si == 3 else 0)
        paste_center(fr, pill_gather(), x + w / 2, y + h / 2, scale=max(0, spring(age, 12, 17)) * pulse * 0.95)
    # --- replay HUD bar (angle 3) hides the old mid text
    if fi >= 257 or si == 8:
        bar_y0, bar_y1 = 960, 1092
        strip = fr.crop((0, bar_y0, W, bar_y1)).filter(ImageFilter.GaussianBlur(26))
        strip.alpha_composite(Image.new("RGBA", strip.size, (8, 12, 28, 205)))
        sd = ImageDraw.Draw(strip); sd.rectangle([0, 0, W, 5], fill=YEL + (255,)); sd.rectangle([0, strip.height - 6, W, strip.height], fill=YEL + (255,))
        fr.alpha_composite(strip, (0, bar_y0))
        lab = cached("hudlab", lambda: word_img("AFTER THE GATHER", 46, "white"))
        fr.alpha_composite(lab, (40, bar_y0 + (bar_y1 - bar_y0 - lab.height) // 2))
        lit = [True, tt >= (PLANT_T["W1"] or 99), tt >= (PLANT_T["W2"] or 99)]
        for j, num in enumerate(("0", "1", "2")):
            cx = 700 + j * 130; cy = (bar_y0 + bar_y1) // 2
            on = lit[j]; col = (YEL if j else PUR) if on else (70, 78, 100)
            age = tt - ({1: PLANT_T["W1"], 2: PLANT_T["W2"]}.get(j, segT[5][0]) or 0)
            rr = 46 * (spring(age, 16, 22) if on and j else 1)
            d2 = ImageDraw.Draw(fr); d2.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (255,))
            d2.text((cx, cy + 2), num, font=ImageFont.truetype(FB, 58), fill=((0, 0, 0) if on and j else WHT) + (255,), anchor="mm")
    # --- REPLAY tag / speed tag
    if si in (2,):
        tag = cached("slow", lambda: card([[[["◀◀ 0.4x", "white"]], 40]], style="pill", bg="black"))
        fr.alpha_composite(tag, (24, 24))
    if 5 <= si <= 7:
        tag = cached("replay", lambda: card([[[["● REPLAY", "white"]], 42]], style="pill", bg="red"))
        fr.alpha_composite(tag, (30, 120))
    # --- kinetic text
    def slam(word_key, text, size, color, cx, cy, t0, dur=0.18):
        a = tt - t0
        if a < 0: return
        im = cached((word_key, size), lambda: word_img(text, size, color))
        sc = 1.0 + 0.7 * (1 - ease_out(a / dur)); al = min(1, a / 0.08)
        paste_center(fr, im, cx, cy, alpha=al, scale=sc)
    if tt < CUT1 + 0.1:
        out_a = 1.0
        wc = cached(("count", 150), lambda: word_img("COUNT", 150, "white")); wh = cached(("his", 150), lambda: word_img("HIS", 150, "white"))
        tot = wc.width + wh.width - 30; x0 = (W - tot) / 2
        slam("count", "COUNT", 150, "white", x0 + wc.width / 2, 175, 0.0)
        slam("his", "HIS", 150, "white", x0 + wc.width - 30 + wh.width / 2, 175, 0.16)
        slam("steps", "STEPS", 210, "yellow", W // 2, 360, 0.32)
        if tt > 0.65:
            sub = cached("sub", lambda: card([[[["most people say ", "white"], ["3", "yellow"], [" 🤓", "white"]], 70]]))
            a = ease_out((tt - 0.65) / 0.2); paste_center(fr, sub, W // 2, 530 + 30 * (1 - a), alpha=a)
    elif si in (1, 2):
        im = cached("watch", lambda: card([[[["WATCH HIS ", "white"], ["FEET", "yellow"], [" 👀", "white"]], 104]]))
        a = ease_out((tt - CUT1) / 0.25); paste_center(fr, im, W // 2, 230 - 40 * (1 - a), alpha=a)
    elif si == 3:
        l1 = cached("free", lambda: card([[[["dribble steps = ", "white"], ["FREE", "yellow"]], 76]]))
        l2 = cached("g0", lambda: card([[[["GATHER = ", "white"], ["0", "yellow"]], 150]]))
        a1 = ease_out(local / 0.2); paste_center(fr, l1, W // 2, 150, alpha=a1)
        if local > 0.35:
            a = local - 0.35; paste_center(fr, l2, W // 2, 330, scale=1 + 0.7 * (1 - ease_out(a / 0.18)), alpha=min(1, a / 0.08))
    elif si == 4:
        pass
    elif 5 <= si <= 7:
        im = cached("now", lambda: card([[[["NOW COUNT ", "white"], ["AFTER", "yellow"], [" IT 👇", "white"]], 92]]))
        a = ease_out((tt - segT[5][0]) / 0.25); paste_center(fr, im, W // 2, 330 - 30 * (1 - a), alpha=a)
    elif si == 8:
        l1 = cached("q1", lambda: card([[[["CLEAN ✅", "white"]], 140]]))
        l2 = cached("q2", lambda: card([[[["or ", "white"], ["TRAVEL", "yellow"], [" ❌?", "white"]], 118]]))
        l3 = cached("q3", lambda: card([[[["👇", "white"]], 120]]))
        slam("q1", "CLEAN ✅", 140, "white", 0, 0, 99)  # (noop, keeps cache warm)
        a = local
        paste_center(fr, l1, W // 2, 210, scale=1 + 0.7 * (1 - ease_out(a / 0.18)), alpha=min(1, a / 0.08))
        if a > 0.22: b = a - 0.22; paste_center(fr, l2, W // 2, 380, scale=1 + 0.7 * (1 - ease_out(b / 0.18)), alpha=min(1, b / 0.08))
        if a > 0.6: paste_center(fr, l3, W // 2, 1560 + 18 * math.sin((a - 0.6) * 10), alpha=min(1, (a - 0.6) / 0.15))
    return np.asarray(fr.convert("RGB"))

# ---------------- audio (synth sound design) ----------------
SR = 44100
def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-t / r); return e
def tone(f0, dur, r=0.2, f1=None, vol=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 if f1 is None else f0 + (f1 - f0) * t / dur
    ph = 2 * np.pi * np.cumsum(np.full(n, 1.0) * f) / SR
    return np.sin(ph) * env(n, 0.003, r) * vol
def noise(dur, r=0.1, vol=0.3, lp=None):
    n = int(dur * SR); x = np.random.default_rng(1).standard_normal(n)
    if lp: k = int(SR / lp); x = np.convolve(x, np.ones(k) / k, "same")
    return x * env(n, 0.002, r) * vol
def whoosh(dur=0.32, vol=0.35):
    n = int(dur * SR); x = np.random.default_rng(2).standard_normal(n)
    x = np.convolve(x, np.ones(6) / 6, "same"); t = np.linspace(0, 1, n)
    return x * np.sin(np.pi * t) ** 2 * vol
def riser(dur=0.5, vol=0.25): return tone(180, dur, 9.0, 900, vol) * np.linspace(0, 1, int(dur * SR))
def audio(path):
    """Coach's original audio, untouched, extended with a beat-aligned 2-bar loop (no synthetic sounds)."""
    src_wav = f"{S}/mg/src_audio_st.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/coach/tt_gather_1.38M.mp4", "-vn", "-ac", "2", "-ar", str(SR), src_wav], check=True)
    with wave.open(src_wav) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32)
    beat = 0.522; jump = 8 * beat; need = int((TOTAL + 0.05) * SR); xf = int(0.06 * SR)
    out = x.copy()
    while len(out) < need:
        start = len(out) - int(jump * SR)            # same musical position, 2 bars earlier
        tail = x[start - xf if start - xf > 0 else 0:]
        seg = x[start:].copy()
        fade = np.linspace(0, 1, xf)[:, None]
        out[-xf:] = out[-xf:] * (1 - fade) + seg[:xf] * fade
        out = np.concatenate([out, seg[xf:]])
        x = out
    out = out[:need].astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())

if __name__ == "__main__":
    nframes = int(round(TOTAL * FPS))
    print("total", round(TOTAL, 2), "s", nframes, "frames; segs", [(round(a, 2), round(b, 2)) for a, b in segT])
    if PREVIEW:
        for tsec in [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]:
            cv2.imwrite(f"{S}/mg/test/pv_{tsec:.2f}.jpg", render(int(tsec * FPS))[..., ::-1]); print("pv", tsec)
        sys.exit()
    wav = f"{S}/mg/audio.wav"; audio(wav); vid = f"{S}/mg/video_noaudio.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for n in range(nframes): enc.stdin.write(render(n).tobytes())
    enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
    print("done", OUT)
