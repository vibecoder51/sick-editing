"""sfx_hits.py: print the add_sfx.py hit list (name:hit_ms:frame:gain_dB) from the renderer's own event times.
Every SFX is a real CC0 recording from scripts/vfx/sfx (hit_ms from its README), placed ON the frame of its cause."""
import sys, os
sys.argv = [sys.argv[0], "--still", ""]          # import the renderer without running it
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n5_render as R
F = lambda t: int(round(t * R.FPS))
hits = [   # (name, hit_ms, frame, gain_dB, max_ms or None): max_ms cuts the real recording (50 ms fade) so no tail reaches a word
    ("whoosh_1", 100, F(R.t_of_src(150)), -12, None), # the self-lob leaves his hands
    ("paper_slap_3", 10, F(R.T_IMP), -2, 320),        # manga impact: his hands hit the empty rim
    ("notif_pop_1", 5, F(R.T_HELP), -4, None),        # HELP! pops from the stuck ball (before the booth's "did you wrong")
    ("chalk_scratch_2", 142, F(R.T_SLOT + 0.14), -6, None), # the dashed empty slot draws itself in his palms
    ("whoosh_1", 100, F(R.T_U - 0.04), -12, 320),     # whip to Coach (the short swish: the airy whoosh_3 trailed into "Dribble")
    ("clamp_clack_1", 3, F(R.T_LAD + 0.14), -5, 240), # the metal rescue ladder lands; its ring is cut before his first word
    ("clamp_clack_3", 16, F(R.u2t(R.F_R1 / 30)), -8, 330), # rung BEGINNER fills: his first finish (two clicks, ring cut)
    ("clamp_clack_3", 16, F(R.u2t(R.F_R2 / 30)), -8, 330), # rung FIBA
    ("clamp_clack_3", 16, F(R.u2t(R.F_R3 / 30)), -8, 330), # rung NBA
    ("stamp_thud_2", 8, F(R.T_STAMP), 1, None),      # RESCUED: the ball is through the net
]
ug0, ug1 = R.T_U + 0.45, R.T_U + 7.9                # his speech span on the timeline
print(f"--coach {ug0:.2f}-{ug1:.2f} " + " ".join(f"{n}:{h}:{f}:{g}" + (f":{m}" if m else "") for n, h, f, g, m in hits))
