"""Erase the @nba TikTok 'James Harden • 2018' translucent red pill from the Y2 hook frames (hk0) -> hk_clean.
Wide shot (frames 0-100, moving floor lettering): un-blend the translucent pill (fitted in = K*bg + M per BGR channel),
then LaMa only the static white letters + the pill's border ring -> the real floor shows through.
Replays (340-425, flat red paint / ref): LaMa the whole pill (cleaner there). Others: copied as-is."""
import sys, os, shutil, cv2, numpy as np
sys.path.insert(0, "/path/to/sick-editing/scripts/edits")
from lama_erase import Lama
D, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
X0, X1, Y0, Y1 = 237, 842, 1514, 1612
K = np.array([0.392, 0.439, 0.45]); M = np.array([43.5, 31.0, 118.0])
box = np.zeros((1920, 1080), np.uint8); cv2.rectangle(box, (X0, Y0), (X1 - 1, Y1 - 1), 1, -1)
ring = cv2.dilate(box, np.ones((9, 9), np.uint8)) - cv2.erode(box, np.ones((9, 9), np.uint8))
smp = [cv2.imread(f"{D}/{f:04d}.jpg") for f in range(0, 540, 9)]
wh = np.mean([(s.min(2) > 200) for s in smp], 0) >= 0.8
L = np.zeros((1920, 1080), np.uint8); L[Y0:Y1, X0:X1] = wh[Y0:Y1, X0:X1]
L = cv2.dilate(L, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
full = cv2.dilate(box, np.ones((9, 9), np.uint8))
eng = Lama()
n = len([f for f in os.listdir(D) if f.endswith(".jpg")])
for f in range(n):
    src, dst = f"{D}/{f:04d}.jpg", f"{O}/{f:04d}.jpg"
    if f <= 100:
        im = cv2.imread(src); u = im.astype(np.float32); u[Y0:Y1, X0:X1] = (u[Y0:Y1, X0:X1] - M) / K
        cv2.imwrite(dst, eng(np.clip(u, 0, 255).astype(np.uint8), L | ring), [cv2.IMWRITE_JPEG_QUALITY, 96])
    elif 340 <= f <= 425:
        cv2.imwrite(dst, eng(cv2.imread(src), full), [cv2.IMWRITE_JPEG_QUALITY, 96])
    else:
        shutil.copyfile(src, dst)
    if f % 20 == 0: print(f, flush=True)
print("done")
