import sys, json, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
fdir, posej, out = sys.argv[1], sys.argv[2], sys.argv[3]
P = json.load(open(posej))
REF = 228
FRAMES = list(range(132, 229, 2))
GHOSTS = [(154, "ra", "1", "dribble"), (172, "la", "2", "dribble"), (208, "ra", "0", "gather")]
H, W = 1920, 1080

def load(f): return cv2.imread(f"{fdir}/{f:04d}.png")
def person_mask(f, img):
    n = len(P[str(f)]); u = np.zeros((H, W), bool)
    for i in range(n): u |= np.load(f"{fdir}/mask_{f:04d}_{i}.npy")
    return u
def coach_mask(f, img):
    u = person_mask(f, img).astype(np.uint8)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    turq = ((hsv[..., 0] > 92) & (hsv[..., 0] < 108) & (hsv[..., 1] > 150)).astype(np.uint8)
    nl, lab = cv2.connectedComponents(u)
    keep = np.zeros_like(u)
    for k in range(1, nl):
        comp = lab == k
        if (turq[comp]).sum() > 2000: keep[comp] = 1
    # add orange ball pixels close to the body
    ball = ((hsv[..., 0] >= 5) & (hsv[..., 0] <= 18) & (hsv[..., 1] > 150) & (hsv[..., 2] > 120)).astype(np.uint8)
    near = cv2.dilate(keep, np.ones((61, 61), np.uint8))
    keep = keep | (ball & near)
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return keep.astype(bool)
def static_mask(f, img):
    # pixels usable for alignment / clean plate: not people, not burned-in text or labels
    m = cv2.dilate(person_mask(f, img).astype(np.uint8), np.ones((51, 51), np.uint8)).astype(bool)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lab = (((hsv[..., 0] > 120) & (hsv[..., 0] < 155) & (hsv[..., 1] > 110)) |
           ((hsv[..., 0] > 20) & (hsv[..., 0] < 35) & (hsv[..., 1] > 160) & (hsv[..., 2] > 200)))
    lab = cv2.dilate(lab.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)
    bad = m | lab
    bad[:560, :] = True   # title text band
    return ~bad

ref = load(REF); orb = cv2.ORB_create(8000)
gref = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
kr, dr = orb.detectAndCompute(gref, static_mask(REF, ref).astype(np.uint8) * 255)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
Hs = {REF: np.eye(3)}
def feats(f):
    img = load(f); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return orb.detectAndCompute(g, static_mask(f, img).astype(np.uint8) * 255)
cache = {}
def F(f):
    if f not in cache: cache[f] = feats(f)
    return cache[f]
seq = sorted(FRAMES)
for a, b in zip(reversed(seq[:-1]), reversed(seq[1:])):   # a -> b, b already linked to REF
    if b not in Hs: continue
    ka, da = F(a); kb, db = F(b)
    knn = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(da, db, k=2)
    good = [m for m, n in knn if m.distance < 0.75 * n.distance]
    src = np.float32([ka[m.queryIdx].pt for m in good]); dst = np.float32([kb[m.trainIdx].pt for m in good])
    Hab, inl = cv2.findHomography(src, dst, cv2.RANSAC, 2.5)
    Hs[a] = Hs[b] @ Hab
    if a in (130, 154, 172, 208): print("frame", a, "->", b, "inliers", int(inl.sum()), "of", len(good))

def warp_pt(f, pt):
    v = np.array([pt[0], pt[1], 1.0]); w = Hs[f] @ v; return (w[0] / w[2], w[1] / w[2])
base = ref.astype(np.float32)
YEL = np.array((10, 214, 255), np.float32)  # BGR
ring_layer = np.zeros((H, W, 3), np.float32); ring_a = np.zeros((H, W), np.float32)
ghost_info = []
for (f, foot, num, kind) in GHOSTS:
    if kind != "dribble": continue
    img = load(f); um = coach_mask(f, img) & np.load(f'{fdir}/mask_{f:04d}_0.npy')
    p = P[str(f)][0]; side = foot[0]  # 'r' or 'l'
    ank, heel, toe = p[side + "a"], p[side + "h"], p[side + "t"]
    xs = [ank[0], heel[0], toe[0]]; ys = [ank[1], heel[1], toe[1]]
    box = np.zeros((H, W), np.uint8)
    x0, x1 = int(min(xs) - 45), int(max(xs) + 45); y0, y1 = int(min(ys) - 70), int(max(ys) + 30)
    cv2.ellipse(box, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1, -1)
    m = (um & box.astype(bool)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 2.0)
    wi = cv2.warpPerspective(img, Hs[f], (W, H)).astype(np.float32)
    wm = cv2.warpPerspective(m, Hs[f], (W, H))
    cx, cy = warp_pt(f, ((heel[0] + toe[0]) / 2, max(heel[1], toe[1])))
    ghost_info.append((wi, wm, (cx, cy), num, warp_pt(f, ank)))
# floor rings first
for wi, wm, (cx, cy), num, ank in ghost_info:
    rl = np.zeros((H, W), np.uint8)
    cv2.ellipse(rl, (int(cx), int(cy)), (120, 36), 0, 0, 360, 255, 7, cv2.LINE_AA)
    a = cv2.GaussianBlur(rl.astype(np.float32) / 255, (0, 0), 1.2)
    base = base * (1 - a[..., None] * 0.95) + YEL * (a[..., None] * 0.95)
# ghost feet
for wi, wm, (cx, cy), num, ank in ghost_info:
    edge = np.clip(cv2.dilate(wm, np.ones((9, 9), np.uint8)) - cv2.erode(wm, np.ones((5, 5), np.uint8)), 0, 1)
    edge = cv2.GaussianBlur(edge, (0, 0), 1.8)
    base = base * (1 - wm[..., None] * 0.82) + wi * (wm[..., None] * 0.82)
    base = base * (1 - edge[..., None] * 0.85) + YEL * (edge[..., None] * 0.85)
canvas = np.clip(base, 0, 255).astype(np.uint8)
# find the burned-in purple pill near the feet in the ref frame, to cover it with ours
hsv = cv2.cvtColor(ref, cv2.COLOR_BGR2HSV)
pur = ((hsv[..., 0] > 120) & (hsv[..., 0] < 155) & (hsv[..., 1] > 110)); pur[:900, :] = False
ys, xs = np.where(pur)
pill_c = (int(np.median(xs)), int(np.median(ys))) if len(xs) > 500 else None
pm = cv2.morphologyEx(pur.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
nl, lab, st, cen = cv2.connectedComponentsWithStats(pm)
k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
pill_bb = (st[k, 0], st[k, 1], st[k, 0] + st[k, 2], st[k, 1] + st[k, 3])
print("pill bbox", pill_bb)
print("burned pill center", pill_c)

im = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)).convert("RGBA")
band = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
for y in range(0, 700):
    a = 255 if y < 590 else int(255 * (1 - (y - 590) / 110))
    bd.line([(0, y), (W, y)], fill=(10, 22, 48, a))
im = Image.alpha_composite(im, band)
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def shadow_text(draw_im, xy, text, font, fill, anchor="mm"):
    sh = Image.new("RGBA", draw_im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.text((xy[0] + 5, xy[1] + 7), text, font=font, fill=(0, 0, 0, 210), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(6)); draw_im.alpha_composite(sh)
    ImageDraw.Draw(draw_im).text(xy, text, font=font, fill=fill, anchor=anchor)
shadow_text(im, (W // 2, 330), "Every step.", ImageFont.truetype(FB, 112), (255, 255, 255, 255))
shadow_text(im, (W // 2, 470), "One frame.", ImageFont.truetype(FB, 124), (255, 214, 10, 255))
d = ImageDraw.Draw(im); lf = ImageFont.truetype(FB, 66); pf = ImageFont.truetype(FB, 46)
for wi, wm, (cx, cy), num, ank in ghost_info:
    bx, by = cx - 150 if num == "2" else cx + 150, cy - 10
    d.rectangle([bx - 36, by - 46, bx + 36, by + 46], fill=(255, 214, 10, 255))
    d.text((bx, by), num, font=lf, fill=(0, 0, 0, 255), anchor="mm")
if pill_c:
    x0b, y0b, x1b, y1b = pill_bb; bx, by = (x0b + x1b) // 2, (y0b + y1b) // 2
    hw, hh = max(175, (x1b - x0b) // 2 + 16), max(70, (y1b - y0b) // 2 + 16)
    d.rounded_rectangle([bx - hw, by - hh, bx + hw, by + hh], radius=26, fill=(150, 40, 230, 255))
    d.text((bx, by - 23), "(GATHER)", font=pf, fill=(255, 214, 10, 255), anchor="mm")
    d.text((bx, by + 27), "0 step", font=pf, fill=(255, 255, 255, 255), anchor="mm")
lg = ImageFont.truetype(FB, 46)
shadow_text(im, (W // 2, 560), "Yellow = dribble steps. They don't count.", ImageFont.truetype(FB, 40), (255, 255, 255, 235))
im.convert("RGB").save(out); im.convert("RGB").resize((540, 960)).save(out.replace(".png", "_s.jpg"), quality=85)
print("saved", out)
