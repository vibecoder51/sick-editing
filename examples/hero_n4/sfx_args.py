"""sfx_args.py times.json -> the add_sfx.py hit list (name:hit_ms:frame:gain), every hit locked to its cause frame."""
import json, sys
T = json.load(open(sys.argv[1])); F = lambda t: int(round(t * 30))
hits = [("paper_slap_3", 10, F(T["T_HIT"]) + 1, -4),        # the seat hits the asphalt (impact frames)
        ("whoosh_2", 105, F(T["T1"]) + 2, -12),             # the rewind smear
        ("camera_shutter_1", 42, F(T["T_GH1"]), -5),        # evidence photo 1
        ("camera_shutter_1", 42, F(T["T_GH2"]), -5),        # 2
        ("camera_shutter_1", 42, F(T["T_GH3"]), -5),        # 3
        ("notif_pop_1", 5, F(T["T_POP"]), -1),              # the appeal bubble pops on the make
        ("stamp_thud_2", 8, F(T["T_STAMP"]), 0)]            # CLEAN
print(" ".join(f"{n}:{h}:{f}:{g}" for n, h, f, g in hits))
