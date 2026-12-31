import sys, json, cv2, numpy as np
S = "/path/to/work"; P = json.load(open(f"{S}/heroM/work/pose/pose.json"))
fs = [int(x) for x in sys.argv[1].split(",")]; out = sys.argv[2]; tiles = []
for f in fs:
    im = cv2.imread(f"{S}/v2/N2/lam/full/{f:04d}.jpg").astype(np.float32)
    m = cv2.imread(f"{S}/heroM/work/pose/m_{f:04d}.png", 0).astype(np.float32)[..., None] / 255
    im = im * (1 - 0.45 * m) + np.array([255, 0, 255], np.float32) * 0.45 * m
    im = im.astype(np.uint8); L = P[str(f)]["lm"]
    for i, c in ((29, (0, 0, 255)), (31, (0, 128, 255)), (30, (255, 0, 0)), (32, (255, 200, 0))):
        cv2.circle(im, (int(L[i][0]), int(L[i][1])), 12, c, -1)
    cv2.putText(im, f"F{f}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 255, 255), 6)
    tiles.append(cv2.resize(im[700:1920], (360, int(1220 * 360 / 1080))))
cv2.imwrite(out, np.hstack(tiles))
