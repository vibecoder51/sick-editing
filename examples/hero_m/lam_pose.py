"""lam_pose.py F0 F1 [STEP]: mediapipe pose (heavy) on LaMelo replay frames (lam/full, 59.94 fps).
Picks the pose nearest the previous LaMelo nose (start: largest person). Writes work/pose/pose.json
{frame: {lm: [[x,y,vis],...33], bbox}} and work/pose/m_FFFF.png (person segmentation, full res, 0..255)."""
import sys, json, os, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
S = "/path/to/work"; OUT = f"{S}/heroM/work/pose"
MODEL = f"{S}/models/pose_landmarker_heavy.task"
f0, f1 = int(sys.argv[1]), int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
opts = vision.PoseLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.IMAGE,
                                    num_poses=3, output_segmentation_masks=True,
                                    min_pose_detection_confidence=0.2, min_pose_presence_confidence=0.2)
det = vision.PoseLandmarker.create_from_options(opts)
pj = f"{OUT}/pose.json"; P = json.load(open(pj)) if os.path.exists(pj) else {}
prev = None
for f in range(f0, f1 + 1, st):
    bgr = cv2.imread(f"{S}/v2/N2/lam/full/{f:04d}.jpg"); h, w = bgr.shape[:2]
    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))
    if not r.pose_landmarks: print(f, "none"); continue
    def key(i):
        L = r.pose_landmarks[i]
        if prev is None:
            xs = [p.x for p in L]; ys = [p.y for p in L]; return -(max(xs) - min(xs)) * (max(ys) - min(ys))
        return (L[0].x * w - prev[0]) ** 2 + (L[0].y * h - prev[1]) ** 2
    b = min(range(len(r.pose_landmarks)), key=key); L = r.pose_landmarks[b]
    prev = (L[0].x * w, L[0].y * h)
    m = r.segmentation_masks[b].numpy_view(); m = m[..., 0] if m.ndim == 3 else m
    cv2.imwrite(f"{OUT}/m_{f:04d}.png", (m * 255).clip(0, 255).astype(np.uint8))
    P[str(f)] = {"lm": [[round(p.x * w, 1), round(p.y * h, 1), round(p.visibility, 3)] for p in L]}
    if f % 20 == 0: print(f, flush=True); json.dump(P, open(pj, "w"))
json.dump(P, open(pj, "w")); print("done")
