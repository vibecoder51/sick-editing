"""Demo C: gamer layer on Coach's 3-step crossover (Simon post VIDEO_ID).
Outdoor lesson (src 2.47-4.77 s): OUR combo-input HUD logs each step (covers the burned profile card), the crossover
gets SKRRT!. Cut to the indoor replay (src 6.0-7.6 s): Simon's ankles go -> aura-clash crystal shatter + SNAP!, he hits
the floor -> "BADGE UNLOCKED" card (our own design, no 2K/EA logos), end freeze 1.0 s kept alive (push + light sweep).
Inputs: real NBA 2K right-stick (Pro Stick) crossover = RS up-left, quick release (2K26/2K27 guides, see research/vfx-lab.md);
footsteps use fighting-game arrows as parody. Badge name "Ankle Assassin" = a real 2K26/2K27 badge (verified, cited).
Real audio of the post (two segments, 30 ms fades). Shatter: aura-clash-ui (MIT, Justin Finkelman) via ../capture.js.
Run: nice -n 15 python3 demo_C_gamer_layer.py [out.mp4]
"""
import sys, os, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "edits"))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from composite import Layer, overlay, punch
from lettering import word_frames, FONT, INK
from eases import softLand, snapSettle, cruise

S = "/path/to/work"
SRC = f"{S}/coach/anatomy/vids/VIDEO_ID.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{S}/deliverables/vfx/demo_C_gamer_layer.mp4"
W, H = 1080, 1920
A0, A1 = 74, 143          # outdoor lesson, src frames (30 fps): 2.467 -> 4.767 s (cut on the ball flying at camera)
B0, B1 = 180, 228         # indoor replay 6.0 -> 7.6 s ("Simon's shoe" overlay starts at 7.667 s)
HOLD = 30                 # end freeze on B1, 1.0 s, alive
STEPS = [(87, "dl", "STEP 1"), (102, "dr", "STEP 2"), (120, "dl", "STEP 3"), (130, "ul", "CROSSOVER")]  # src frames
CROSS = 130               # ball crosses (src 4.33 s)
ANKLES, FLOOR = 216, 219  # src 7.2 s legs give, 7.3 s on the floor

# ------------------------------------------------------------------------------------------- source frames
cap = cv2.VideoCapture(SRC); src = {}
need = set(range(A0, A1 + 1)) | set(range(B0, B1 + 1)); i = 0
while True:
    ok, f = cap.read()
    if not ok or i > B1: break
    if i in need: src[i] = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    i += 1
def frame(i): return cv2.cvtColor(src[i], cv2.COLOR_BGR2RGB).astype(np.float32)

# ------------------------------------------------------------------------------------------- combo HUD (ours)
PX, PY, PW, PH = 40, 1205, 580, 330
f_head, f_row, f_num, f_small = (ImageFont.truetype(FONT, s) for s in (46, 50, 92, 34))
DIRS = {"dl": (-1, 1), "dr": (1, 1), "ul": (-1, -1)}
ARROW = {"dl": "\u2199", "dr": "\u2198", "ul": "\u2196"}
f_arrow = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
def stick(d, cx, cy, col, rs=False):
    """fighting-game input cap: rounded square with an arrow (footstep); round cap + 'RS' = the right stick."""
    r = 21
    if rs:
        D.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 24, 50, 255), outline=col, width=4)
        D.text((cx - r - 8, cy), "RS", font=f_small, fill=col, stroke_width=3, stroke_fill=INK, anchor="rm")
    else:
        D.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), 9, fill=(20, 24, 50, 255), outline=col, width=4)
    D.text((cx, cy + 1), ARROW[d], font=f_arrow, fill=col, anchor="mm")

def hud(fr, s, k):
    """s = current src frame, k = frames since segment start."""
    global D
    slide = -(PW + 60) * (1 - softLand(min(1.0, k / 6)))
    x0 = int(PX + slide)
    if x0 + PW <= 0: return fr
    # frosted glass under the panel
    xa, xb = max(0, x0), min(W, x0 + PW)
    reg = fr[PY:PY + PH, xa:xb]
    glass = cv2.GaussianBlur(reg, (0, 0), 16) * 0.42 + np.array([8, 12, 30], np.float32) * 0.58
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); D = ImageDraw.Draw(im)
    mask = Image.new("L", (PW, PH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, PW - 1, PH - 1), 26, fill=255)
    m = np.asarray(mask, np.float32)[:, xa - x0:xb - x0, None] / 255
    fr[PY:PY + PH, xa:xb] = reg * (1 - m) + glass * m
    D.rounded_rectangle((2, 2, PW - 3, PH - 3), 26, outline=(56, 228, 255, 230), width=4)
    D.text((26, 16), "COMBO INPUT", font=f_head, fill=(150, 236, 255, 255))
    hits = sum(1 for st in STEPS[:3] if s >= st[0])
    if hits:
        last = max(st[0] for st in STEPS[:3] if s >= st[0]); u = min(1.0, (s - last) / 8)
        sc = 1 + 0.45 * (1 - snapSettle(u))
        fn = ImageFont.truetype(FONT, int(92 * sc))
        D.text((PW - 150, 46), str(hits), font=fn, fill=(255, 214, 10, 255), stroke_width=6, stroke_fill=INK, anchor="rm")
        D.text((PW - 140, 30), "HIT", font=f_head, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=INK)
        if hits == 3: D.text((PW - 140, 68), "COMBO!", font=f_small, fill=(255, 214, 10, 255), stroke_width=3, stroke_fill=INK)
    for j, (sf, d, label) in enumerate(STEPS):
        if s < sf: continue
        u = min(1.0, (s - sf) / 8); dx = -50 * (1 - softLand(u))
        gold = label == "CROSSOVER"
        fresh = s - sf < 5
        col = (255, 214, 10, 255) if (fresh or gold) else (255, 255, 255, 255)
        y = 118 + j * 52
        stick(d, 100 + dx, y + 4, col, rs=gold)
        D.text((138 + dx, y - 24), label, font=f_row, fill=col, stroke_width=4, stroke_fill=INK)
    return overlay(fr, np.asarray(im, np.float32) / 255, x0 + PW / 2, PY + PH / 2)

# ------------------------------------------------------------------------------------------- badge card (ours)
def badge_card():
    w, h = 940, 250
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((26, 30, w + 26, h + 30), 34, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((20, 20, w + 20, h + 20), 34, fill=(12, 14, 34, 238), outline=(255, 196, 40, 255), width=6)
    d.rounded_rectangle((32, 32, w + 8, h + 8), 26, outline=(255, 238, 160, 120), width=2)
    # medal: hexagon, gold gradient, then the 🏅 emoji on it
    cx, cy, R = 150, 20 + h // 2, 96
    hexp = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for k in range(R * 2, 0, -2):
        t = k / (R * 2); col = (int(255 - 60 * t), int(220 - 120 * t), int(90 - 70 * t), 255)
        gd.ellipse((cx - k, cy - k, cx + k, cy + k), fill=col)
    hm = Image.new("L", im.size, 0); ImageDraw.Draw(hm).polygon(hexp, fill=255)
    im.paste(g, (0, 0), hm); d.polygon(hexp, outline=INK, width=6)
    try:
        ef = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
        e = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(e).text((4, 4), "🏅", font=ef, embedded_color=True)
        e = e.resize((112, 112), Image.LANCZOS); im.alpha_composite(e, (cx - 56, cy - 52))
    except Exception as ex: print("emoji:", ex)
    d.text((280, 44), "BADGE UNLOCKED", font=ImageFont.truetype(FONT, 54), fill=(255, 214, 10, 255), stroke_width=4, stroke_fill=INK)
    d.text((276, 98), "ANKLE ASSASSIN", font=ImageFont.truetype(FONT, 104), fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=INK)
    d.rounded_rectangle((782, 50, 936, 96), 14, fill=(150, 60, 255, 255), outline=INK, width=3)
    d.text((859, 74), "LEGEND", font=ImageFont.truetype(FONT, 38), fill=(255, 255, 255, 255), anchor="mm")
    return im
BADGE = np.asarray(badge_card(), np.float32) / 255
def sweep(card, u):
    """diagonal light sweep across the card, u in 0..1"""
    h, w = card.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    pos = -200 + u * (w + 400); band = np.clip(1 - np.abs((xx + yy * 0.6) - pos) / 60, 0, 1)[..., None] * 0.55
    out = card.copy(); out[..., :3] = out[..., :3] + (1 - out[..., :3]) * band * (card[..., 3:4] > 0.9)
    return out

# ------------------------------------------------------------------------------------------- effect layers
skrrt = word_frames("SKRRT!", A1 - CROSS + 1, style="ice", size=170, tilt=-10, exit_frames=4)
snap = word_frames("SNAP!", B1 - ANKLES + 1, style="impact", size=170, tilt=-12, exit_frames=4)
shatter = Layer(f"{S}/vfx/cap/aura-shatter")       # trigger at its f2 (the hex guard is visible f0-f2)
SH0 = 2
# shatter anchor = centre of the effect in the capture (alpha centroid of its burst frame)
a = shatter.get(4)[..., 3]; ys, xs = np.nonzero(a > 0.05); SH_ANCH = (float(xs.mean()), float(ys.mean()))

# ------------------------------------------------------------------------------------------- render
os.makedirs(os.path.dirname(OUT), exist_ok=True)
tmp = OUT + ".v.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
n = 0
plan = [("A", s) for s in range(A0, A1 + 1)] + [("B", s) for s in range(B0, B1 + 1)] + [("H", B1)] * HOLD
for seg, s in plan:
    fr = frame(s)
    if seg == "A":
        fr = hud(fr, s, s - A0)
        wi = s - CROSS
        if wi >= 0: fr = overlay(fr, np.asarray(skrrt[wi], np.float32) / 255, 560, 330)
    else:
        h = n - (len(plan) - HOLD)                          # frames into the end hold (<0 = still playing)
        if h >= 0: fr = punch(fr, 1.0 + 0.035 * cruise(min(1.0, h / HOLD)), 540, 1300)   # alive freeze: slow push
        li = s - ANKLES + SH0 if (h < 0 and s >= ANKLES) else -1   # skip their pre-shatter hex guard
        if li >= 0: fr = overlay(fr, shatter.get(li), 330, 1620, scale=1.15, mode="over", anchor=SH_ANCH)
        wi = s - ANKLES if h < 0 else -1
        if 0 <= wi < len(snap): fr = overlay(fr, np.asarray(snap[wi], np.float32) / 255, 330, 600)
        bi = (s - FLOOR) if h < 0 else (B1 - FLOOR + h)
        if bi >= 0:
            yy = 280 - 380 * (1 - snapSettle(min(1.0, bi / 11)))     # hero arrival from above
            card = BADGE if bi < 8 else sweep(BADGE, ((bi - 8) % 26) / 26)
            fr = overlay(fr, card, 540, yy)
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes()); n += 1
p.stdin.close(); p.wait()
# audio: the post's real sound, same two segments, 30 ms fades at the cut
la, lb = (A1 - A0 + 1) / 30, (B1 - B0 + 1 + HOLD) / 30
fc = (f"[1:a]atrim={A0/30:.4f}:{A0/30+la:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={la-0.03:.4f}:d=0.03[a];"
      f"[1:a]atrim={B0/30:.4f}:{B0/30+lb:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={lb-0.03:.4f}:d=0.03[b];"
      f"[a][b]concat=n=2:v=0:a=1[out]")
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", SRC, "-filter_complex", fc, "-map", "0:v", "-map", "[out]",
                       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT])
os.remove(tmp)
print(OUT, n, "frames")
