"""srcsheet.py DIR PATTERN F0 F1 STEP OUT [W]: contact sheet of numbered source frames, labelled with frame numbers."""
import sys, os
from PIL import Image, ImageDraw
d, pat, f0, f1, st, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
w = int(sys.argv[7]) if len(sys.argv) > 7 else 160
ims = []
for f in range(f0, f1 + 1, st):
    p = os.path.join(d, pat % f)
    if not os.path.exists(p): continue
    im = Image.open(p); im = im.resize((w, int(im.height * w / im.width))); ims.append((f, im))
cols = 10; h = ims[0][1].height
S = Image.new("RGB", (w * cols, (h + 16) * ((len(ims) + cols - 1) // cols)), "white"); dr = ImageDraw.Draw(S)
for i, (f, im) in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * (h + 16); S.paste(im, (x, y + 16)); dr.text((x + 3, y + 2), f"f{f}", fill="black")
S.save(out, quality=82)
