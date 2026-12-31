import json
W = "/path/to/work/ship_work/03crime"
T_F1 = 5.552380952380945; T_U = 7.733333333333333; F2_0 = T_U + 1.5833333333333335; A_OUT_T = 10.433333333333334
# P1: the 02c prop, unchanged, held 7 frames longer (to the whip at T_U); its ECC track extended by the freeze's own zoom
p = json.load(open(f"{W}/p02c.json"))
z1 = lambda t: 1.04 + 0.13 * min(1, max(0, (t - T_F1) / (T_U - T_F1)))
a, b, tx, ty = p["track"][107]; t107 = (117 + 107) / 30
for k in range(108, 115):
    r = z1((117 + k) / 30) / z1(t107)
    p["track"].append([round(r * a, 5), round(r * b, 5), round(r * tx + 880 * (1 - r), 2), round(r * ty + 1250 * (1 - r), 2)])
json.dump(p, open(f"{W}/p1_crime.json", "w"))
# P2: Simon's freeze (F2): the same chalk outline + evidence markers, no tape, no report. Exact track = the freeze zoom.
ch = json.load(open(f"{W}/simon_chalk.json"))["chalk"]
pts = []
for seg in ch.strip("MZ ").split("L"):
    x, y = map(float, seg.split())
    if x >= 1075: x = 1130
    if y >= 1915: y = 1975
    pts.append((x, y))
chalk = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + " Z"
N0 = 280; n = 313 - N0
z2 = lambda t: 1.04 + 0.09 * min(1, max(0, (t - F2_0) / (A_OUT_T - F2_0)))
track = []
for k in range(n):
    zz = z2((N0 + k) / 30); track.append([round(zz, 5), 0, round(330 * (1 - zz), 2), round(1640 * (1 - zz), 2)])
json.dump({"tapes": 0, "report": 0, "chalk": chalk, "chalkDur": 0.42, "tChalk": 0.06, "tM": 0.40,
           "m1x": 95, "m1y": 1585, "m2x": 470, "m2y": 1350, "track": track}, open(f"{W}/p2_simon.json", "w"))
print("P2 frames", n)
# P3: the ending: the same report comes back for Simon (top right, clear of Coach + the ball), stamp CASE CLOSED on "shoe"
json.dump({"tapes": 0, "chalk": "", "markers": 0, "report": 1, "rpX": 585, "rpY": 215, "rpScale": 0.72,
           "caseNo": "33-14", "suspect": "Coach", "weapon": "3-step cross", "witnesses": "1 phone",
           "fine": 'Witness statement: "Did someone lose a shoe?" Case reviewed in slow motion.',
           "tIn": 0.09, "tStamp": 16.333333 - 470 / 30, "stamp": "CASE|CLOSED", "stampW": 250, "stampH": 150, "stampSize": 60,
           "stampX": 250, "stampY": 285}, open(f"{W}/p3_end.json", "w"))
