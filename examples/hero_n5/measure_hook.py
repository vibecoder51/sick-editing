"""measure_hook.py: camera motion (similarity, background only) + Reed's pose box + ball for the N5 hook frames.
Writes work/hook_meas.json. Source frames: night/N5/work/hk/%04d.jpg (shaq.mp4 @ 203.8 s, 59.94 fps, 1920x1080)."""
import json, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
S = "/path/to/work"; HK = f"{S}/night/N5/work/hk"; OUT = f"{S}/heroN5/work/hook_meas.json"
STROBE = {173: (172, 174), 203: (202, 204), 238: (237, 240), 239: (237, 240)}
def load(i):
    if i in STROBE:
        a, b = STROBE[i]; A = cv2.imread(f"{HK}/{a:04d}.jpg").astype(np.float32); B = cv2.imread(f"{HK}/{b:04d}.jpg").astype(np.float32)
        w = (i - a) / (b - a); return np.clip(A * (1 - w) + B * w, 0, 255).astype(np.uint8)
    return cv2.imread(f"{HK}/{i:04d}.jpg")
det = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=f"{S}/models/pose_landmarker_heavy.task"), running_mode=vision.RunningMode.IMAGE,
    num_poses=2, min_pose_detection_confidence=0.3, min_pose_presence_confidence=0.3))
BT = {int(k): v for k, v in json.load(open(f"{S}/night/N5/work/ball_track.json")).items()}
res = {"pose": {}, "T": {}, "ball": {}}
orb = cv2.ORB_create(3000)
prev = None; prev_kp = None
F0, F1 = 56, 560
for i in range(F0, F1):
    im = load(i); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if i % 2 == 0 or i in range(140, 330):
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
        best = None
        for lm in r.pose_landmarks:
            xs = [p.x * 1920 for p in lm]; ys = [p.y * 1080 for p in lm]
            box = (min(xs), min(ys), max(xs), max(ys)); area = (box[2] - box[0]) * (box[3] - box[1])
            if best is None or area > best[0]:
                best = (area, box, {k: (lm[k].x * 1920, lm[k].y * 1080, lm[k].visibility) for k in (0, 15, 16, 19, 20, 27, 28)})
        if best: res["pose"][i] = {"box": best[1], "pts": best[2]}
    # background mask: drop the player's box (grown) and the ball
    m = np.full(g.shape, 255, np.uint8)
    if i in res["pose"]:
        x0, y0, x1, y1 = res["pose"][i]["box"]; cv2.rectangle(m, (int(x0 - 80), int(y0 - 120)), (int(x1 + 80), int(y1 + 80)), 0, -1)
    if i in BT: cv2.circle(m, (int(BT[i][0]), int(BT[i][1])), 60, 0, -1)
    m[:120, :260] = 0; m[:140, 1700:] = 0                    # broadcast bugs (GO, NBA Playmakers) do not move with the scene
    kp, ds = orb.detectAndCompute(g, m)
    if prev is not None and ds is not None and prev_ds is not None:
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True); mt = bf.match(prev_ds, ds)
        if len(mt) >= 12:
            p0 = np.float32([prev_kp[x.queryIdx].pt for x in mt]); p1 = np.float32([kp[x.trainIdx].pt for x in mt])
            M, inl = cv2.estimateAffinePartial2D(p0, p1, method=cv2.RANSAC, ransacReprojThreshold=2.0, maxIters=4000)
            res["T"][i] = {"M": M.tolist() if M is not None else None, "inl": int(inl.sum()) if inl is not None else 0, "n": len(mt)}
    prev, prev_kp, prev_ds = g, kp, ds
    if i % 40 == 0: print(i, flush=True)
json.dump(res, open(OUT, "w"))
print("done")
