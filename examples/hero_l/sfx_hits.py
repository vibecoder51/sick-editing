"""sfx_hits.py: the real CC0 SFX list for hero L, computed from the renderer's beat times (work/times.json).
Each hit lands its loudest moment ON the event frame (add_sfx.py uses the README hit_ms). Prints name:hit_ms:frame:gain_dB ..."""
import json, math
T = json.load(open("/path/to/work/heroL/work/times.json"))
def f(t): return int(round(t * 30))
HITS = [
    ("jar_rattle_1", 32, f(T["T_N_LAND"]), -6),      # LeBron's swish -> the jar under his net lands: empty glass rattle
    ("paper_slap_3", 10, math.ceil(T["T_FRZ"] * 30 - 1e-6), -2),         # manga impact on the replay's release (bed only, before "Long")
    ("whoosh_1", 100, f(T["T_JIN"] + 0.12), -15),    # the freeze jar slides in
    ("clamp_clack_1", 3, f(T["T_CROWN"] + 0.14), -13),  # the ink crown lands on "King" (kept low under the booth word)
    ("jar_rattle_1", 32, f(T["T_BEG"] + 0.05), -4),  # the jar begs, harder
    # Coach's impact (12.89) has NO sound: it sits inside his word "importantly"
    ("jar_rattle_1", 32, f(T["T_U_LAND"]), -2),      # his swish -> the jar lands: still empty (after "will." ends)
    ("stamp_thud_2", 8, f(T["T_STAMP"]), 1),         # STILL UNPAID
]
print(" ".join(f"{n}:{h}:{fr}:{g}" for n, h, fr, g in HITS))
