"""LaMa-erase Coach's burned "is LEGAL because.." label on the replay frames f288-306 (the ball is already at/below the rim,
so it never sits under the letters there). Static label mask from the old N4 build (letters + outline + emoji, dilated).
Writes work/lama_end/{f:04d}.jpg"""
import sys, time, cv2, numpy as np
sys.path.insert(0, "/path/to/sick-editing/scripts/edits")
from lama_erase import Lama
S = "/path/to/work"
P = f"{S}/sonnet/N4/work/u1"; O = f"{S}/heroN4/work/lama_end"
m = np.load(f"{S}/sonnet/N4/work/masks/textbig_legal.npy").astype(np.uint8)
m = cv2.dilate(m, np.ones((7, 7), np.uint8))
eng = Lama(threads=2)
for f in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    T = time.time(); im = cv2.imread(f"{P}/{f:04d}.jpg")
    cv2.imwrite(f"{O}/{f:04d}.jpg", eng(im, m, pad=80), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f, round(time.time() - T, 1), flush=True)
