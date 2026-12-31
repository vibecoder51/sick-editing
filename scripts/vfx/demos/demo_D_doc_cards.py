"""Demo D: the three Coach Universe document cards (../doc_cards.py) over Coach's own footage (ladder rung, frames
c0153-c0264 at 30 fps = 3.73 s, ends on the make; real audio of the same span). The cards leave (accelExit) before the
ball reaches the rim, so the completed action stays clean.
Run: nice -n 15 python3 demo_D_doc_cards.py [pass|label|claim|all] [OUTDIR]
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import numpy as np
from PIL import Image
from composite import Writer
from doc_cards import boarding_pass, shipping_label, claim_form

S = "/path/to/work"
SRC = f"{S}/lad/src/c%04d.jpg"; AUDIO = f"{S}/lad/audio.wav"
F0, F1 = 153, 264
which = sys.argv[1] if len(sys.argv) > 1 else "all"
OUT = sys.argv[2] if len(sys.argv) > 2 else f"{S}/deliverables/doccards"

CARDS = {
    # EP01 Travel Agency: route draws 3PT -> RIM while he gathers
    "card_boarding_pass": lambda: boarding_pass(frm="3PT", to="RIM", traveler="LaMelo", package="Extended stay",
                                                status="Breakfast included", gate="1", corner="bl", scale=0.92,
                                                t_in=0.20, t_route=0.62, t_out=2.72),
    # EP02 Express Returns: the RETURNED stamp is the film's one spring
    "card_returns_label": lambda: shipping_label(item="Two points", delivery="Unsuccessful", reason="No pump fake",
                                                 corner="br", t_in=0.20, t_stamp=1.10, t_out=2.72),
    # EP03 Ankle Insurance
    "card_ankle_insurance": lambda: claim_form(incident="Crossover", excuse='"I slipped."', evidence="Replay available",
                                               corner="bl", t_in=0.20, t_stamp=1.15, t_out=2.72),
}
pick = {"pass": ["card_boarding_pass"], "label": ["card_returns_label"], "claim": ["card_ankle_insurance"]}.get(
    which, list(CARDS))
os.makedirs(OUT, exist_ok=True)
for name in pick:
    card = CARDS[name]()
    out = os.path.join(OUT, name + ".mp4")
    wr = Writer(out, audio=AUDIO, audio_ss=F0 / 30)
    for i, f in enumerate(range(F0, F1 + 1)):
        fr = np.asarray(Image.open(SRC % f).convert("RGB"), np.float32)
        wr.write(card.over(fr, i / 30))
    wr.close(); print(out, wr.n, "frames")
