"""sheet.py DIR_PATTERN f0 f1 step OUT [w] [cols] [crop y0:y1]: contact sheet of numbered source frames."""
import sys, cv2
from PIL import Image, ImageDraw
pat, f0, f1, st, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
w = int(sys.argv[6]) if len(sys.argv) > 6 else 160; cols = int(sys.argv[7]) if len(sys.argv) > 7 else 10
crop = sys.argv[8] if len(sys.argv) > 8 else None
ims = []
for f in range(f0, f1 + 1, st):
    im = cv2.imread(pat % f)
    if im is None: continue
    if crop: a, b = map(int, crop.split(':')); im = im[a:b]
    h = int(im.shape[0] * w / im.shape[1]); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    ims.append((f, Image.fromarray(im[..., ::-1])))
w, h = ims[0][1].size; rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (w * cols, (h + 16) * rows), 'white'); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(ims):
    x, y = (i % cols) * w, (i // cols) * (h + 16); S.paste(im, (x, y + 16)); d.text((x + 3, y + 2), f'F{f}', fill='black')
S.save(out, quality=85)
