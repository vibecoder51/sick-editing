"""demos.py: 3-5 s test renders of the TOP 8 sakuga-vfx V2 ports over Coach's own TikTok clips (real audio, no added sound).

Effects: sakuga-vfx by Justin Finkelman, MIT License (c) 2026 (captured, not copied). Footage is NOT in git: fetch it with
    python3 -m yt_dlp -f "best[ext=mp4]/best" -o "coach_%(id)s.%(ext)s" https://www.tiktok.com/@coachhandle/video/<ID>
IDs: VIDEO_ID (3 legal layups ladder), VIDEO_ID (Simon crossover), VIDEO_ID (back step cross).

python3 demos.py FOOTAGE_DIR OUT_DIR [name ...]      -> OUT_DIR/sakuga_<name>.mp4 + _sheet.jpg, then run scripts/edits/gates.py
Timings were read frame by frame from 10 fps tiles (see research/sakuga-v2-catalog.md "Demos").
"""
import os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from composite import read_frames, Writer           # noqa: E402
import effects as E                                 # noqa: E402

LADDER, SIMON, BACKSTEP = "coach_VIDEO_ID.mp4", "coach_VIDEO_ID.mp4", "coach_VIDEO_ID.mp4"

# name: (clip, ss, to, builder(ss) -> Group)   all effect times below are SOURCE seconds; the builder shifts them by -ss
DEMOS = {
    # Beginner rung: "1" lands 1.30, "2" 1.70, shot 2.2, ball in 2.4. Counter right side over the wall (the rim only enters
    # that side at 2.1), under the burned "3 4 5 steps" header; leaves before the shot.
    "step_counter": (LADDER, 0.0, 3.00, lambda: E.step_counter([1.30, 1.70], x=820, y=1080, scale=1.0, t_show=0.25, t_out=2.0)),
    # FIBA rung: explosive dribble 3.1-3.5 -> needle Calm -> Turbo -> MAX on the burst; left, on the floor above the TikTok
    # bottom-UI zone (last 380 px); exits 4.3, before the layup.
    "speedometer": (LADDER, 2.45, 5.45, lambda: E.speedometer(3.05, x=240, y=1380, scale=0.5, t_out=4.3)),
    # NBA rung: gather 6.75 ("0"), step 1 7.10, step 2 7.50, release 7.80 ("✓" + finisher), dunk 8.2, ball in 8.7.
    # PIN on the free floor bottom-right (his legs stay left of x 650); leaves at 7.95, before the dunk.
    "pin_code": (LADDER, 5.40, 8.80, lambda: E.pin_code("012✓", [6.75, 7.10, 7.50, 7.80], x=790, y=1440, scale=0.62,
                                                        ask="COUNT THE STEPS", t_show=5.9, t_out=7.95)),
    # Simon crossover: lunge 1.2, body hits the floor 1.45 (floor under him ~ x 490, y 1570). Ends on him down + Coach away.
    "ground_slam": (SIMON, 0.0, 3.00, lambda: E.ground_slam(1.45, x=390, y=1650, scale=0.38, word="TIMBER!", word_xy=(300, 1180))),
    # Simon replay: fill from 6.0, 100% exactly as he goes down (7.3), burst + "Ankles: gone ✓"; top band; leaves 8.2.
    "damage_bar": (SIMON, 5.60, 8.60, lambda: E.damage_bar(6.0, 7.30, x=540, y=330, scale=0.62, t_out=8.2)),
    # Back step cross: thinking during the hesi, lightning on the cross (1.1), ✕ ERROR as his leg goes (1.55). Above his head.
    "defender_brain": (BACKSTEP, 0.0, 3.00, lambda: E.defender_brain([("thinking", 0.30), ("tool", 1.10), ("done", 1.55)],
                                                                     x=330, y=400, scale=0.9, t_out=2.25)),
    # same clip: he is on the floor at 1.6 -> ask the crowd to rate it; stars across the ceiling, gleam on 5.
    "rate_this": (BACKSTEP, 0.0, 3.00, lambda: E.rate_this(1.70, x=540, y=360, scale=0.9)),
    # Learn the move: back-step plant 5.75 (shoe ~420,1360), explosive first step 7.10 (rear shoe ~240,1400).
    # Smoke sits BEHIND / beside the shoe, never on it (the footwork is the lesson).
    "sneaker_smoke": (BACKSTEP, 4.65, 7.68, lambda: E.Group(E.sneaker_smoke(5.75, 250, 1480, scale=0.5, direction=-1),
                                                            E.sneaker_smoke(7.10, 180, 1440, scale=0.55, direction=1))),
}


class Shift:
    """Run a group built in source seconds on an output timeline that starts at ss."""
    def __init__(self, g, ss): self.g, self.ss = g, ss
    def over(self, fr, t): return self.g.over(fr, t + self.ss)


def render(name, footage, outdir):
    clip, ss, to, build = DEMOS[name]
    src = os.path.join(footage, clip)
    g = Shift(build(), ss)
    out = os.path.join(outdir, f"sakuga_{name}.mp4")
    w = Writer(out, audio=src, audio_ss=ss, audio_dur=to - ss)
    sheet = []
    n_total = int(round((to - ss) * 30))
    for i, fr in enumerate(read_frames(src, ss=ss, to=to)):
        if i >= n_total: break
        fr = g.over(fr, i / 30)
        w.write(fr)
        if i % 6 == 0: sheet.append(Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).resize((216, 384)))
    w.close()
    cols = 8; rows = (len(sheet) + cols - 1) // cols
    m = Image.new("RGB", (cols * 216, rows * 384))
    for k, im in enumerate(sheet): m.paste(im, ((k % cols) * 216, (k // cols) * 384))
    m.save(out.replace(".mp4", "_sheet.jpg"), quality=82)
    return out


if __name__ == "__main__":
    footage, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    names = sys.argv[3:] or list(DEMOS)
    gates = os.path.join(HERE, "..", "..", "edits", "gates.py")
    for n in names:
        out = render(n, footage, outdir)
        r = subprocess.run([sys.executable, gates, out], capture_output=True, text=True).stdout
        print(n, "->", out, "|", [l for l in r.splitlines() if l.startswith("GATES")])
