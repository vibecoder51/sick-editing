"""measure_coach.py: Coach's body box per frame (mediapipe pose, heavy) for the ladder clip -> work/ug_pose.json"""
import json, cv2, mediapipe as mp, glob
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
S = "/path/to/work"; D = f"{S}/heroN5/work/ug"
det = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=f"{S}/models/pose_landmarker_heavy.task"), running_mode=vision.RunningMode.IMAGE,
    num_poses=1, min_pose_detection_confidence=0.3, min_pose_presence_confidence=0.3))
out = {}
for p in sorted(glob.glob(f"{D}/*.jpg")):
    i = int(p[-8:-4]) - 1
    im = cv2.imread(p); r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
    if r.pose_landmarks:
        lm = r.pose_landmarks[0]; xs = [q.x * 1080 for q in lm]; ys = [q.y * 1920 for q in lm]
        out[i] = [min(xs), min(ys), max(xs), max(ys)]
json.dump(out, open(f"{S}/heroN5/work/ug_pose.json", "w")); print(len(out))
