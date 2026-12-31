"""Demo A: the block (@nba VIDEO_ID, N8 hook) with a 2-frame B/W impact frame + aura-clash burst + DENIED!.
Real time, real broadcast audio, picture and sound stay in sync (no hit-stop: the impact frames REPLACE frames).
Effects: aura-clash-ui (MIT, Justin Finkelman) captured by ../capture.js --scene aura-impact; lettering ../lettering.py.
Run: nice -n 15 python3 demo_A_block_impact.py [out.mp4]
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, cv2
from composite import Layer, overlay, impact_bw, shake, Writer
from lettering import word_frames

S = "/path/to/work"
GI = f"{S}/night/N8/work/gi"                                  # 60 fps frames of the hook, 1080x1920
SRC = f"{S}/night/N8/dl_VIDEO_ID/VIDEO_ID.mp4"
CAP = f"{S}/vfx/cap/aura-impact"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{S}/deliverables/vfx/demo_A_block_impact.mp4"
N, HIT = 90, 34                 # 3.0 s; output frame 34 = gi F69 = the blocker's hand on the ball
CX, CY = 440, 300               # contact point (ball) on F69
G0 = 1                          # gi index = 2 n + G0  (60 -> 30 fps, lands exactly on F69 at n = 34)

burst = Layer(CAP)              # their f8 = release = impact frame 1
REL = 8
denied = word_frames("DENIED!", 46, style="denied", size=200, tilt=-9, exit_frames=6)

def frosted(fr, y0, y1):
    """Frosted band over the burned caption: blur + navy tint, feathered edges."""
    band = fr[y0 - 40:y1 + 40]
    b = cv2.GaussianBlur(band, (0, 0), 30)
    b = b * 0.62 + np.array([8, 14, 32], np.float32) * 0.38
    m = np.ones(band.shape[0], np.float32); r = np.arange(40) / 40
    m[:40] = r; m[-40:] = r[::-1]
    fr[y0 - 40:y1 + 40] = band * (1 - m[:, None, None]) + b * m[:, None, None]
    return fr

os.makedirs(os.path.dirname(OUT), exist_ok=True)
wr = Writer(OUT, audio=SRC, audio_ss=G0 / 59.94, audio_dur=N / 30)
for n in range(N):
    fr = cv2.cvtColor(cv2.imread(f"{GI}/{2 * n + G0:04d}.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
    fr = frosted(fr, 1300, 1460)
    if n in (HIT, HIT + 1):                                    # the 2-frame manga impact on the footage itself
        fr = impact_bw(fr, phase=n - HIT, center=(CX, CY))
    li = n - HIT + REL                                         # their pressure rings close in before contact
    if li >= 0:
        if li <= REL + 1:                                      # rings + the B/W disk: full strength
            fr = overlay(fr, burst.get(li), CX, CY, scale=0.9, mode="over" if li >= REL else "glow", anchor=(540, 883))
        else:                                                  # the flare must not hide the block: screen + fade out
            op = max(0.0, 1 - (li - REL - 2) / 8) ** 1.5
            fr = overlay(fr, burst.get(li), CX, CY, scale=0.8, mode="screen", opacity=op, anchor=(540, 883))
    if HIT + 2 <= n <= HIT + 8:                                # decaying camera shake after the hit
        k = (HIT + 9 - n) / 7; fr = shake(fr, 14 * k * (-1) ** n, 9 * k * (-1) ** (n // 2))
    wi = n - (HIT + 1)
    if 0 <= wi < len(denied):
        fr = overlay(fr, np.asarray(denied[wi], np.float32) / 255, 560, 1395, mode="over")   # on the frosted band
    wr.write(fr)
wr.close()
print(OUT, wr.n, "frames")
