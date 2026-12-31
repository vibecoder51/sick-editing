"""cutout.py: Kai's loved GPT ink jar (research/assets/gpt-refs/INK_tip_jar_LOVED.webp) -> transparent jar layer.

  python3 -I cutout.py --kit               -> the INK kit jar (assets/props_ink, used by ship 04) made see-through + kit_*.png
  python3 -I cutout.py [SRC] [OUT_DIR]      -> OUT_DIR/jar_ink.png (jar, glass see-through) + jar_shadow.png (soft shadow) + jar_box.json

1. Background = cream pixels flood-filled from the image border (the black ink outline closes the jar, so the fill stops there).
2. Shadow = the dark ellipse under the jar, outside the jar: becomes black with alpha from its darkness (its own layer, so the
   jar can hop while the shadow stays on the floor).
3. Glass = the pale, unsaturated grey inside the jar: kept, but only GLASS_A opaque, so the footage shows through.
   Ink lines, white highlight strokes, the yellow label and the tape stay opaque.
Output pngs are build products (git ignores pngs): run this once before render.js.
"""
import sys, os, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
SRC = ARGS[0] if ARGS else os.path.join(HERE, "../../../../research/assets/gpt-refs/INK_tip_jar_LOVED.webp")
OUT = ARGS[1] if len(ARGS) > 1 else HERE
GLASS_A = 0.32

def single():
    im = cv2.imread(SRC, cv2.IMREAD_COLOR)
    if im is None:
        from PIL import Image
        im = cv2.cvtColor(np.asarray(Image.open(SRC).convert("RGB")), cv2.COLOR_RGB2BGR)
    h, w = im.shape[:2]
    f = im.astype(np.float32)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    bg_ref = np.median(np.concatenate([f[:8].reshape(-1, 3), f[-8:].reshape(-1, 3), f[:, :8].reshape(-1, 3), f[:, -8:].reshape(-1, 3)]), 0)
    dist = np.linalg.norm(f - bg_ref, axis=2)

    # 1) outside = everything reachable from the border without crossing ink (dark pixels)
    ink = (hsv[..., 2] < 110).astype(np.uint8)
    ink = cv2.dilate(ink, np.ones((3, 3), np.uint8))
    free = (1 - ink).astype(np.uint8)
    n, lab = cv2.connectedComponents(free, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    outside = np.isin(lab, list(border))
    # the jar = not outside; close small gaps, keep the biggest blob
    jar = (~outside).astype(np.uint8)
    jar = cv2.morphologyEx(jar, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab2, st, _ = cv2.connectedComponentsWithStats(jar)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    jar = (lab2 == k)
    # 2) shadow: outside and darker than the background
    dark = np.clip((bg_ref.mean() - f.mean(2)) / 140.0, 0, 1)
    shadow_a = np.where(outside, dark, 0).astype(np.float32)
    shadow_a[shadow_a < 0.06] = 0
    shadow_a = cv2.GaussianBlur(shadow_a, (0, 0), 3) * 0.85
    # 3) alpha inside the jar
    sat, val = hsv[..., 1], hsv[..., 2]
    glass = jar & (sat < 40) & (val > 150) & (val < 236)           # pale grey glass (not ink, not highlight, not label)
    alpha = np.where(jar, 1.0, 0.0).astype(np.float32)
    alpha[glass] = GLASS_A
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    alpha[~jar] = 0
    edge = cv2.GaussianBlur(jar.astype(np.float32), (0, 0), 0.7)  # antialiased outer edge
    alpha = np.minimum(alpha, edge * 1.0 + (alpha > 0) * 0)
    ys, xs = np.where(jar | (shadow_a > 0.02))
    x0, x1, y0, y1 = xs.min() - 6, xs.max() + 7, ys.min() - 6, ys.max() + 7
    rgba = np.dstack([im, (alpha * 255).astype(np.uint8)])[y0:y1, x0:x1]
    sh = np.zeros((h, w, 4), np.uint8); sh[..., 3] = (shadow_a * 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, "jar_ink.png"), rgba)
    cv2.imwrite(os.path.join(OUT, "jar_shadow.png"), sh[y0:y1, x0:x1])
    jy, jx = np.where(jar)
    box = {"w": int(x1 - x0), "h": int(y1 - y0), "jar_x0": int(jx.min() - x0), "jar_x1": int(jx.max() - x0), "jar_y0": int(jy.min() - y0),
           "jar_y1": int(jy.max() - y0)}
    json.dump(box, open(os.path.join(OUT, "jar_box.json"), "w"))
    print("jar_ink.png", box)


def kit(out=OUT):
    """--kit: the coordinator's INK kit (assets/props_ink): jar_lebron_pay_me.png gets the same see-through glass treatment
    (its pale grey glass is opaque in the kit), a soft code ellipse becomes the shadow, and the moth / stamp / badge PNGs are
    copied next to the page as kit_*.png (build products)."""
    import shutil
    K = os.path.join(HERE, "../../../../assets/props_ink")
    a = cv2.imread(os.path.join(K, "jar_lebron_pay_me.png"), cv2.IMREAD_UNCHANGED)
    hsv2 = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32)
    al = a[..., 3].astype(np.float32) / 255
    gl = (al > 0.9) & (hsv2[..., 1] < 40) & (hsv2[..., 2] > 150) & (hsv2[..., 2] < 236)
    gl = cv2.morphologyEx(gl.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    al2 = al.copy(); al2[gl] = GLASS_A
    al2 = np.where(al > 0.9, cv2.GaussianBlur(al2, (0, 0), 0.8), al)
    a[..., 3] = (np.clip(al2, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(os.path.join(out, "jar_ink.png"), a)
    hh, ww = a.shape[:2]
    # a thin white ring OUTSIDE the silhouette, so the black outline reads on dark footage (a CSS drop-shadow would
    # also stack white under the see-through glass and turn it milky)
    sil = (al > 0.1).astype(np.uint8)
    sil = cv2.morphologyEx(sil, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    ring = cv2.dilate(sil, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))) & (1 - sil)
    rg = np.zeros((hh, ww, 4), np.uint8); rg[..., :3] = 255; rg[..., 3] = (cv2.GaussianBlur(ring.astype(np.float32), (0, 0), 0.8) * 235).astype(np.uint8)
    cv2.imwrite(os.path.join(out, "jar_ring.png"), rg)
    ys, xs = np.where(al > 0.1)
    sh = np.zeros((hh, ww, 4), np.uint8)
    e = np.zeros((hh, ww), np.float32)
    cv2.ellipse(e, (int((xs.min() + xs.max()) / 2) + 10, int(ys.max()) - 4), (int((xs.max() - xs.min()) * 0.56), 26), 0, 0, 360, 1, -1)
    sh[..., 3] = (cv2.GaussianBlur(e, (0, 0), 11) * 0.62 * 255).astype(np.uint8)
    cv2.imwrite(os.path.join(out, "jar_shadow.png"), sh)
    box = {"w": ww, "h": hh, "jar_x0": int(xs.min()), "jar_x1": int(xs.max()), "jar_y0": int(ys.min()), "jar_y1": int(ys.max()),
           "mouth_y": 40, "fine_y": 0, "kit": 1}
    json.dump(box, open(os.path.join(out, "jar_box.json"), "w"))
    for f in ("moth_wings_up", "moth_wings_down", "stamp_still_unpaid", "badge_parody"):
        shutil.copy(os.path.join(K, f + ".png"), os.path.join(out, "kit_" + f.split("_", 1)[1] + ".png"))
    print("kit jar_ink.png", box)


if __name__ == "__main__":
    kit() if "--kit" in sys.argv else single()
