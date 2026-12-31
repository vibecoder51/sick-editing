# 04 — X-ray ("ghost") frame — PARKED until raw footage

**What it is:** one picture that shows every foot plant of a move at once, like a long-exposure photo:
the real shoes frozen where they landed, numbered in Coach's colours (yellow = dribble steps,
purple = gather 0, white = steps after). Use: the proof frame in a replay, and a cover image.

**Status:** pipeline works (`scripts/pose_scan.py` = person masks + ankle/heel/toe tracking with
MediaPipe Pose Landmarker heavy; `scripts/xray.py` = frame-to-frame camera alignment (ORB + RANSAC
homography, chained) + ghost feet + labels). Tested on his posted 1.38M video: not clean, because his
labels are burned in, the angles cut, and dribble steps land almost on the same spot.

**Needs:** one RAW clip, fixed side camera, the whole move in one angle. Model file:
https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task
(MediaPipe needs `apt-get install -y libegl1 libgles2 libgl1` in the container.)
