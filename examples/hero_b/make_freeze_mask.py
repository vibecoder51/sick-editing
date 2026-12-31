"""make_freeze_mask.py: one person mask for ONE freeze frame, without SAM 2 (mediapipe pose segmentation, CPU, <2 s).
Used for Johnson at @nba f412 (the B freeze): picks the pose whose nose is nearest NOSE_XY and writes a 0..255 PNG.
    python3 -I make_freeze_mask.py FRAME.jpg OUT.png NOSE_X NOSE_Y
    (B: hk_clean/0412.jpg -> work/jo412_mask.png 933 714)"""
import sys, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
MODEL = "/path/to/work/models/pose_landmarker_heavy.task"
src, out, nx, ny = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
opts = vision.PoseLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.IMAGE,
                                    num_poses=4, output_segmentation_masks=True,
                                    min_pose_detection_confidence=0.2, min_pose_presence_confidence=0.2)
det = vision.PoseLandmarker.create_from_options(opts)
bgr = cv2.imread(src); h, w = bgr.shape[:2]
r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))
best = min(range(len(r.pose_landmarks)), key=lambda i: (r.pose_landmarks[i][0].x * w - nx) ** 2 + (r.pose_landmarks[i][0].y * h - ny) ** 2)
m = r.segmentation_masks[best].numpy_view(); m = m[..., 0] if m.ndim == 3 else m
cv2.imwrite(out, (m * 255).clip(0, 255).astype(np.uint8)); print(out, "pose", best, "area", int((m > 0.5).sum()))
