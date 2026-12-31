"""prep_props.py: the travel-agency ticket in 3 states + our ink props (map pins, plane, NONSTOP stamp) -> work/props/.
  ticket_blank.png      the kit ticket with its printed NO WHISTLE stamp lifted off (stamp area back to the paper colour)
  stamp_no_whistle.png  that red stamp alone (alpha), so it can SLAM onto the ticket on the booth's word
  ticket_step2.png      Coach's re-issued ticket: blank + "TO: Step 2" (the 4 repainted as a 2 in the ticket's sans, same tilt)
  pin_1..4.png          inked map pins (yellow = legal 1/2, red = extra 3/4)
  plane.png             inked plane (top view), nose pointing right
  stamp_nonstop.png     green NONSTOP rubber stamp in the kit's stamp style"""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/path/to/work/heroM/code")
from ink_kit import ink_compose, BANGERS, ANTON, INK, YEL, RED, CREAM, WHITE
K = "/path/to/sick-editing/assets/props_ink"; O = "/path/to/work/heroM/work/props"
INTER = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
tk = np.asarray(Image.open(f"{K}/ticket_travel_agency.png").convert("RGBA")).astype(np.float32)
r, g, b, a = [tk[..., i] for i in range(4)]
box = np.zeros(r.shape, bool); box[200:505, 690:1175] = True
red = box & (r > 120) & (r - g > 60) & (r - b > 60)
redm = cv2.dilate(red.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
# the stamp alone: alpha from "redness", colour = the stamp red
st = np.zeros_like(tk); redness = np.clip((r - (g + b) / 2 - 40) / 120, 0, 1) * box
n_, lab_, sts_, _ = cv2.connectedComponentsWithStats((redness > 0.05).astype(np.uint8)); big = 1 + int(np.argmax(sts_[1:, 4]))
bx0, by0, bw_, bh_ = sts_[big, :4]; keep = np.zeros_like(redness)
keep[max(0, by0 - 6):by0 + bh_ + 6, max(0, bx0 - 6):bx0 + bw_ + 6] = 1; redness = redness * keep
st[..., 0], st[..., 1], st[..., 2] = 205, 28, 30; st[..., 3] = redness * 255 * (a / 255)
sti = Image.fromarray(st.clip(0, 255).astype(np.uint8), "RGBA"); bb = sti.getbbox(); sti.crop(bb).save(f"{O}/stamp_no_whistle.png")
STAMP_BB = bb
# blank ticket: inpaint the red pixels with the paper
bgr = cv2.cvtColor(tk[..., :3].astype(np.uint8), cv2.COLOR_RGB2BGR)
paper = np.array([233, 246, 253], np.uint8)          # BGR of the cream paper
fill = bgr.copy(); fill[redm] = paper
tex = cv2.inpaint(bgr, redm.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
out = np.where(redm[..., None], (0.5 * fill + 0.5 * tex).astype(np.uint8), bgr)
blank = np.dstack([cv2.cvtColor(out, cv2.COLOR_BGR2RGB), a.astype(np.uint8)])
Image.fromarray(blank, "RGBA").save(f"{O}/ticket_blank.png")
# Step 2: erase the "4" (x 502-551, y 384-449) and letter a 2 in Inter SemiBold at the line's tilt
t2 = blank.copy()
cv2.rectangle(t2, (496, 376), (560, 456), (253, 246, 234, 255), -1)
im2 = Image.fromarray(t2, "RGBA")
lay = Image.new("RGBA", im2.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
f = ImageFont.truetype(INTER, 90); d.text((527, 421), "2", font=f, fill=(22, 18, 20, 255), anchor="mm")
lay = lay.rotate(2.0, center=(526, 418), resample=Image.BICUBIC)
im2.alpha_composite(lay); im2.save(f"{O}/ticket_step2.png")

def pin(num, col, size=170, seed=0):
    W, H = int(size * 1.25), int(size * 1.62); cx, cy, R = W / 2, size * 0.58, size * 0.46
    m = Image.new("L", (W * 2, H * 2), 0); dm = ImageDraw.Draw(m)
    dm.ellipse(((cx - R) * 2, (cy - R) * 2, (cx + R) * 2, (cy + R) * 2), fill=255)
    tip = (cx, cy + R * 2.05)
    dm.polygon([((cx - R * 0.80) * 2, (cy + R * 0.58) * 2), ((cx + R * 0.80) * 2, (cy + R * 0.58) * 2), (tip[0] * 2, tip[1] * 2)], fill=255)
    pm = np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255
    disc = np.zeros((H, W), np.float32); cv2.circle(disc, (int(cx), int(cy)), int(R * 0.68), 1.0, -1, cv2.LINE_AA)
    arr = ink_compose([(pm, col), (disc, CREAM)], (H, W), stroke=9, shadow=(8, 11, 0.42), seed=11 + seed, wob=1.6)
    im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
    d.arc((cx - R * 0.82, cy - R * 0.82, cx + R * 0.82, cy + R * 0.82), 200, 250, fill=(255, 255, 255, 200), width=7)   # cel shine
    d.text((cx, cy + 4), num, font=ImageFont.truetype(BANGERS, int(R * 1.30)), fill=INK + (255,), anchor="mm")
    return im.crop(im.getbbox())
for n, col in (("1", YEL), ("2", YEL), ("3", RED), ("4", RED)): pin(n, col, seed=int(n)).save(f"{O}/pin_{n}.png")

def plane(L=150):
    W, H = int(L * 1.3), int(L * 1.3); cx, cy = W / 2, H / 2
    m = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(m); s = 2
    fl = L * 0.5; fw = L * 0.085
    d.rounded_rectangle(((cx - fl) * s, (cy - fw) * s, (cx + fl) * s, (cy + fw) * s), int(fw * s), fill=255)        # fuselage
    d.ellipse(((cx + fl - fw * 2.2) * s, (cy - fw) * s, (cx + fl + fw * 0.4) * s, (cy + fw) * s), fill=255)
    wing = [(cx + L * 0.10, cy), (cx - L * 0.12, cy - L * 0.50), (cx - L * 0.24, cy - L * 0.50), (cx - L * 0.10, cy)]
    for sg in (1, -1): d.polygon([(x * s, (cy + (y - cy) * sg) * s) for x, y in wing], fill=255)
    tail = [(cx - L * 0.36, cy), (cx - L * 0.47, cy - L * 0.20), (cx - L * 0.53, cy - L * 0.20), (cx - L * 0.47, cy)]
    for sg in (1, -1): d.polygon([(x * s, (cy + (y - cy) * sg) * s) for x, y in tail], fill=255)
    pm = np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255
    arr = ink_compose([(pm, WHITE)], (H, W), stroke=7, shadow=(7, 10, 0.45), seed=5, wob=1.0)
    im = Image.fromarray(arr, "RGBA"); dd = ImageDraw.Draw(im)
    for k in range(4): x = cx + L * 0.30 - k * L * 0.13; dd.ellipse((x - 4, cy - 4, x + 4, cy + 4), fill=(60, 140, 230, 255))   # windows
    return im.crop(im.getbbox())
plane().save(f"{O}/plane.png")

def stamp(text, col=(22, 140, 60), w=560, h=200, rot=-7):
    pad = 40; W, H = w + 2 * pad, h + 2 * pad
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), 26, fill=(248, 244, 228, 235), outline=col + (255,), width=16)
    d.rounded_rectangle((pad + 22, pad + 22, pad + w - 22, pad + h - 22), 16, outline=col + (255,), width=5)
    f = ImageFont.truetype(ANTON, 132); tw = f.getlength(text)
    if tw > w - 80: f = ImageFont.truetype(ANTON, int(132 * (w - 80) / tw))
    d.text((W / 2, H / 2 + 4), text, font=f, fill=col + (255,), anchor="mm")
    arr = np.asarray(im).astype(np.float32); rng = np.random.default_rng(3)
    grain = cv2.resize(rng.uniform(0, 1, (H // 6, W // 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    ink = (arr[..., 1] < 200) & (arr[..., 3] > 200)                    # rubber-stamp wear on the green ink only
    arr[..., 3] = np.where(ink & (grain > 0.80), arr[..., 3] * 0.35, arr[..., 3])
    out = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA").rotate(rot, expand=True, resample=Image.BICUBIC)
    return out.crop(out.getbbox())
stamp("NONSTOP").save(f"{O}/stamp_nonstop.png")
print("stamp bbox", STAMP_BB)
