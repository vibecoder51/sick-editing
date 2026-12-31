"""Demo B: Coach's gather ladder, rung 3 (TikTok VIDEO_ID, cleaned frames) as a fighting-game power-up.
PICK UP (0 step) F201 -> LV.1, STEP 1 F213 -> LV.2, STEP 2 F224 -> LV.3 MAX, then the make (ball through F256-262).
His own track, real audio. Meter: aura-clash-ui <aura-meter> (MIT, Justin Finkelman), captured with
  node ../capture.js --scene aura-meter --out cap/meter_B --frames 75 --set t1=12 --set t2=24 --set t3=35
(layer frame 0 = ladder F190). Lettering (RUMBLE..., SWISH!) and step chips are ours (../lettering.py).
Run: nice -n 15 python3 demo_B_power_up.py [out.mp4]
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "edits"))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from composite import Layer, overlay, Writer
from lettering import word_frames, FONT, INK
from eases import softLand, snapSettle, accelExit

S = "/path/to/work"
SRC = f"{S}/lad/src"; AUD = f"{S}/lad/audio.wav"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{S}/deliverables/vfx/demo_B_power_up.mp4"
F0, F1 = 153, 264                     # rung 3 start -> last frame (ball dropping through the net)
L0 = 190                              # meter layer frame 0
LV = [201, 213, 224]                  # pick up (0 step), step 1, step 2
EXIT = 240                            # meter + band leave (the make camera looks up at the rim)
MX, MY = 540, 470                     # meter bar centre on screen (over his burned "NBA / 3 4 5 steps" header)
ANCH = (537, 1245)                    # bar centre in the capture
SEGX = [243, 536, 829]                # segment centres in the capture (x)

meter = Layer(f"{S}/vfx/cap/meter_B")
rumble = word_frames("RUMBLE...", LV[2] - LV[1] + 2, style="hype", size=86, tilt=-7, exit_frames=3)
swish = word_frames("SWISH!", F1 - 256 + 1, style="gold", size=128, tilt=-10, exit_frames=0)

def chip(text, on, k=1.0):
    f = ImageFont.truetype(FONT, int(46 * k)); w = int(f.getlength(text)) + 30; h = int(70 * k)
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.text((15, 6), text, font=f, fill=(255, 214, 10, 255) if on else (235, 235, 245, 150),
           stroke_width=5, stroke_fill=INK + ((255,) if on else (150,)))
    return np.asarray(im, np.float32) / 255
CHIPS = ["0 STEP", "STEP 1", "STEP 2"]
chip_off = [chip(t, False) for t in CHIPS]

def frosted(fr, y0, y1, dy=0):
    y0, y1 = y0 + dy, y1 + dy
    a, b = max(0, y0 - 40), min(fr.shape[0], y1 + 40)
    if b <= a: return fr
    band = fr[a:b]; blur = cv2.GaussianBlur(band, (0, 0), 34) * 0.6 + np.array([8, 14, 32], np.float32) * 0.4
    ys = np.arange(a, b); m = np.clip(np.minimum(ys - (y0 - 40), (y1 + 40) - ys) / 40, 0, 1)
    fr[a:b] = band * (1 - m[:, None, None]) + blur * m[:, None, None]
    return fr

os.makedirs(os.path.dirname(OUT), exist_ok=True)
N = F1 - F0 + 1
wr = Writer(OUT, audio=AUD, audio_ss=F0 / 30, audio_dur=N / 30)
for F in range(F0, F1 + 1):
    fr = cv2.cvtColor(cv2.imread(f"{SRC}/c{F:04d}.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
    # whole HUD (band + meter + chips) arrives from above (softLand 12 f) and leaves up (accelExit 10 f)
    dy = -260 * (1 - softLand(min(1.0, (F - F0) / 12)))
    if F >= EXIT: dy = -900 * accelExit(min(1.0, (F - EXIT) / 10))
    if dy > -880:
        fr = frosted(fr, 150, 650, int(dy))
        fr = overlay(fr, meter.get(max(0, F - L0)), MX, MY + dy, scale=1.0, mode="over", anchor=ANCH)
        for i, x in enumerate(SEGX):                      # our step chips under each segment
            cx = MX + (x - ANCH[0]); cy = MY + 78 + dy
            if F < LV[i]: fr = overlay(fr, chip_off[i], cx, cy)
            else:
                k = 1.0 + 0.35 * (1 - snapSettle(min(1.0, (F - LV[i]) / 8)))   # lands from oversize
                fr = overlay(fr, chip(CHIPS[i], True, k), cx, cy)
        ri = F - LV[1]
        if 0 <= ri < len(rumble):
            fr = overlay(fr, np.asarray(rumble[ri], np.float32) / 255, 800, MY - 150 + dy)
    si = F - 256
    if 0 <= si < len(swish):
        fr = overlay(fr, np.asarray(swish[si], np.float32) / 255, 255, 300)
    wr.write(fr)
wr.close()
print(OUT, wr.n, "frames")
