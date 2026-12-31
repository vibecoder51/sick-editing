"""Motion-graphics remaster of Coach's 3.3M '3 Legal Layups' (the ladder). Ends AFTER the ball goes in."""
import sys, json, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/path/to/work/scripts")
import vidkit as vk

S = "/path/to/work"; L = f"{S}/lad"
SRCV = f"{S}/coach/anatomy/vids/VIDEO_ID.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{S}/deliverables/vids/B_ladder_mograph.mp4"
PREVIEW = "--preview" in sys.argv
W, H, FPS, SFPS = 1080, 1920, 30, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL, PUR, WHT = (255, 214, 10), (150, 40, 230), (255, 255, 255)
T = {k: {int(f): b for f, b in v.items()} for k, v in json.load(open(f"{L}/tracks.json")).items() if not k.startswith("R3_")}

def src(f):
    f = int(max(0, min(264, f))); return cv2.imread(f"{L}/src/c{f:04d}.jpg")

SLOW = 0.467
SEGS = [("play", 0, 70, 1.0), ("play", 71, 152, 1.0), ("play", 153, 200, 1.0), ("play", 200, 236, SLOW),
        ("play", 236, 262, 1.0), ("freeze", 262, 1.8)]
segT = []; t = 0.0
for s in SEGS:
    d = s[2] if s[0] == "freeze" else (s[2] - s[1]) / SFPS / s[3]
    segT.append((t, t + d)); t += d
TOTAL = t; CUTS = [segT[1][0], segT[2][0]]; FZ = segT[5]
def frame_at(tt):
    for i, (s, (a, b)) in enumerate(zip(SEGS, segT)):
        if a <= tt < b or i == len(SEGS) - 1:
            return (s[1], i, tt - a) if s[0] == "freeze" else (s[1] + (tt - a) * SFPS * s[3], i, tt - a)
def out_t(f):
    for s, (a, b) in zip(SEGS, segT):
        if s[0] == "play" and s[1] <= f <= s[2]: return a + (f - s[1]) / SFPS / s[3]
def rung_of(i): return 0 if i == 0 else 1 if i == 1 else 2
def spring(age, k=14.0, w=20.0): return 0.0 if age <= 0 else 1 - math.exp(-k * age) * math.cos(w * age)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

# ---- final freeze mask (Coach) + ball spotlight
P = json.load(open(f"{L}/pose/pose.json")); m = np.zeros((H, W), bool)
for i in range(len(P["262"])): m |= np.load(f"{L}/pose/mask_0262_{i}.npy")
MASK = cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8)).astype(np.float32), (0, 0), 2)
fr262 = cv2.imread(f"{L}/src/0262.jpg"); hsv = cv2.cvtColor(fr262, cv2.COLOR_BGR2HSV)
ball = ((hsv[..., 0] >= 0) & (hsv[..., 0] <= 15) & (hsv[..., 1] > 120) & (hsv[..., 2] > 80)).astype(np.uint8); ball[900:] = 0
n_, lab, st, cen = cv2.connectedComponentsWithStats(cv2.morphologyEx(ball, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])) if n_ > 1 else None
BALL = (cen[k][0], cen[k][1], max(st[k][2], st[k][3])) if k else (W / 2, 250, 150)
yy, xx = np.mgrid[0:H, 0:W]
BALLM = np.clip(1.5 - np.hypot(xx - BALL[0], (yy - BALL[1] + 120) * 0.8) / 330, 0, 1).astype(np.float32)

# ---- graphics
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def card(lines, style="plain", bg="purple"): return vk.card_img({"lines": lines, "style": style, "bg": bg}, 1.0)
def paste(fr, im, cx, cy, a=1.0, sc=1.0, rot=0.0):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if abs(rot) > 0.2: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pill(text1, text2, col, tcol1=(0, 0, 0)):
    def mk():
        f1 = ImageFont.truetype(FB, 62); w1 = f1.getbbox(text1)[2]
        f2 = ImageFont.truetype(FB, 52) if text2 else None; w2 = f2.getbbox(text2)[2] if text2 else 0
        w = max(w1, w2) + 70; h = 96 + (64 if text2 else 0)
        im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 20, 20 + w, 20 + h], 36, fill=col + (255,))
        d.text((20 + w / 2, 20 + 50), text1, font=f1, fill=tcol1 + (255,), anchor="mm")
        if text2: d.text((20 + w / 2, 20 + 118), text2, font=f2, fill=(255, 255, 255, 255), anchor="mm")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: int(v * .55)))
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (4, 8)); o.alpha_composite(im); return o
    return cached(("pill", text1, text2, col), mk)
def chip(num):
    def mk():
        im = Image.new("RGBA", (190, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 20, 170, 190], 20, fill=(255, 255, 255, 255))
        d.text((95, 107), num, font=ImageFont.truetype(FB, 118), fill=(0, 0, 0, 255), anchor="mm")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: int(v * .55)))
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (4, 8)); o.alpha_composite(im); return o
    return cached(("chip", num), mk)
FIRST = {k: min(v) for k, v in T.items()}

def render(n):
    tt = n / FPS; f, si, local = frame_at(tt); fi = int(round(f)); kind = SEGS[si][0]
    img = src(fi).astype(np.float32)
    if kind == "freeze":
        dim = ease(local / 0.2)
        gray = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None].repeat(3, 2)
        bg = (img * (1 - 0.7 * dim) + gray * 0.7 * dim) * (1 - 0.5 * dim); bg = cv2.GaussianBlur(bg, (0, 0), 1 + 4 * dim)
        keep = np.clip(MASK + BALLM, 0, 1)
        glow = np.clip(cv2.GaussianBlur(cv2.dilate(MASK, np.ones((25, 25), np.uint8)), (0, 0), 18) * 1.6 * dim, 0, 1)
        bg = bg * (1 - glow[..., None]) + np.array(YEL[::-1], np.float32) * glow[..., None]
        img = bg * (1 - keep[..., None]) + img * keep[..., None]
        z = 1 + 0.08 * ease(local / FZ[1] if False else local / (FZ[1] - FZ[0]))
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    for c in CUTS:
        d = tt - c
        if -0.13 < d < 0.13:
            k = int(90 * (1 - abs(d) / 0.13)) | 1
            if k > 3: img = cv2.blur(img, (k, 1))
            if abs(d) < 0.04: img = img * 0.5 + 127
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
    # frosted header hides his old 'Beginner/FIBA/NBA + 3 4 5 steps'
    if si <= 3:
        top = fr.crop((0, 0, W, 700)).filter(ImageFilter.GaussianBlur(48)).filter(ImageFilter.GaussianBlur(30))
        dk = Image.new("RGBA", top.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
        for y in range(700):
            core = 1.0 if 200 <= y <= 600 else max(0.0, 1 - min(abs(y - 200), abs(y - 600)) / 120)
            dd.line([(0, y), (W, y)], fill=(8, 14, 32, int(165 + 75 * core)))
        top.alpha_composite(dk); msk = Image.new("L", top.size, 255); md = ImageDraw.Draw(msk)
        for y in range(600, 700): md.line([(0, y), (W, y)], fill=int(255 * (1 - (y - 600) / 100)))
        fr.paste(top, (0, 0), msk)
    # re-animated labels (his originals erased) at their exact spots
    for k, v in T.items():
        if fi not in v or kind == "freeze": continue
        x, y, w, h = v[fi]; cx, cy = x + w / 2, y + h / 2; age = tt - (out_t(FIRST[k]) or 0)
        sc = max(0, spring(age, 13, 18))
        if k.endswith("DRIB"): paste(fr, pill("DRIBBLE", "", YEL), cx, cy, sc=sc * 0.95)
        elif k.endswith("PICK"): paste(fr, pill("PICK UP", "0 step", PUR, YEL), cx, cy, sc=sc * 0.95)
        elif k.endswith("N1") or k.endswith("N2"):
            num = "1" if k.endswith("N1") else "2"; paste(fr, chip(num), cx, cy, sc=sc * 0.8, rot=(1 - min(1, age / .3)) * -12)
            a = age / 0.5
            if 0 <= a < 1:
                ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov); r = ease(a)
                fx, fy = cx - 30, cy + 70
                for sc2 in (1.0, 0.6):
                    rx, ry = (70 + 160 * r) * sc2, (20 + 45 * r) * sc2
                    od.ellipse([fx - rx, fy - ry, fx + rx, fy + ry], outline=WHT + (int(255 * (1 - r)),), width=int(9 - 5 * r))
                fr.alpha_composite(ov)
    # header text
    def slam(key, lines, cy, t0, big=0.7):
        a = tt - t0
        if a < 0: return
        im = cached(key, lambda: card(lines)); paste(fr, im, W / 2, cy, a=min(1, a / 0.08), sc=1 + big * (1 - ease(a / 0.18)))
    if si == 0:
        if tt < 1.15:
            slam("h1", [[[["HOW MANY ", "white"], ["STEPS", "yellow"]], 118]], 240, 0.0)
            slam("h2", [[[["are legal? 🤔", "white"]], 96]], 400, 0.25)
        else:
            slam("r1", [[[["3", "yellow"], [" STEPS", "white"]], 170]], 300, 1.15)
            if tt > out_t(62): slam("ok1", [[[["✅ clean", "white"]], 80]], 470, out_t(62))
    elif si == 1:
        slam("r2", [[[["4", "yellow"], [" STEPS", "white"]], 170]], 300, segT[1][0] + 0.05)
        if tt > out_t(140): slam("ok2", [[[["✅ still clean", "white"]], 80]], 470, out_t(140))
    elif si == 4:
        pass
    elif si in (2, 3):
        slam("r3", [[[["5", "yellow"], [" STEPS", "white"]], 170]], 300, segT[2][0] + 0.05)
        if si >= 3: slam("q3", [[[["still legal? 😳", "white"]], 80]], 470, segT[3][0])
        if si == 3:
            tag = cached("slow", lambda: card([[[["◀◀ 0.5x", "white"]], 40]], style="pill", bg="black")); fr.alpha_composite(tag, (24, 24))
    else:
        band = fr.crop((0, 1180, W, 1640)).filter(ImageFilter.GaussianBlur(30))
        band.alpha_composite(Image.new("RGBA", band.size, (8, 14, 32, 175)))
        bm = Image.new("L", band.size, 255); bmd = ImageDraw.Draw(bm)
        for y in range(band.height):
            e = min(y, band.height - 1 - y); bmd.line([(0, y), (W, y)], fill=int(255 * min(1, e / 50)))
        fr.paste(band, (0, 1180), bm)
        slam("f1", [[[["5 STEPS.", "white"]], 150]], 1310, FZ[0])
        slam("f2", [[[["CLEAN ✅ or ", "white"], ["TRAVEL", "yellow"], [" ❌?", "white"]], 96]], 1490, FZ[0] + 0.25)
        if local > 0.6:
            im = cached("down", lambda: card([[[["👇", "white"]], 130]])); paste(fr, im, W / 2, 1730 + 20 * math.sin((local - 0.6) * 9), a=min(1, (local - .6) / .15))
    return np.asarray(fr.convert("RGB"))

SR = 44100
def audio(path):
    """His original audio, untouched, extended with a beat-aligned 8-beat loop."""
    sw = f"{L}/audio_st.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRCV, "-vn", "-ac", "2", "-ar", str(SR), sw], check=True)
    with wave.open(sw) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32)
    beat = 0.395; jump = int(8 * beat * SR); need = int((TOTAL + 0.05) * SR); xf = int(0.05 * SR); out = x.copy()
    while len(out) < need:
        seg = out[len(out) - jump:].copy(); fade = np.linspace(0, 1, xf)[:, None]
        out[-xf:] = out[-xf:] * (1 - fade) + seg[:xf] * fade; out = np.concatenate([out, seg[xf:]])
    out = out[:need].astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())

if __name__ == "__main__":
    N = int(round(TOTAL * FPS)); print("total", round(TOTAL, 2), "segs", [(round(a, 2), round(b, 2)) for a, b in segT], "ball", [int(v) for v in BALL])
    if PREVIEW:
        for ts in [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]:
            cv2.imwrite(f"{L}/test/pv_{ts:.2f}.jpg", render(int(ts * FPS))[..., ::-1])
        sys.exit()
    wav = f"{L}/out.wav"; audio(wav); vid = f"{L}/out_v.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for n in range(N): enc.stdin.write(render(n).tobytes())
    enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
    print("done", OUT)
