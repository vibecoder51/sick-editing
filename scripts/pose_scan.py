import sys, json, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
frames_dir, model, out_json, start, end, step = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
opts = vision.PoseLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=model),
        running_mode=vision.RunningMode.IMAGE, num_poses=3, output_segmentation_masks=True,
        min_pose_detection_confidence=0.3, min_pose_presence_confidence=0.3)
det = vision.PoseLandmarker.create_from_options(opts)
res = {}
for f in range(start, end+1, step):
    bgr = cv2.imread(f"{frames_dir}/{f:04d}.png"); h, w = bgr.shape[:2]
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    r = det.detect(img)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    people = []
    for i, lm in enumerate(r.pose_landmarks):
        m = r.segmentation_masks[i].numpy_view()
        m = (m[..., 0] if m.ndim == 3 else m) > 0.5
        # torso hue: pixels in mask between shoulders and hips
        ys = [lm[k].y*h for k in (11,12,23,24)]; xs = [lm[k].x*w for k in (11,12,23,24)]
        y0, y1 = int(max(0,min(ys))), int(min(h,max(ys))); x0, x1 = int(max(0,min(xs))), int(min(w,max(xs)))
        tm = np.zeros_like(m); tm[y0:y1, x0:x1] = True; tm &= m
        hue = float(np.median(hsv[..., 0][tm])) if tm.sum() > 50 else -1
        sat = float(np.median(hsv[..., 1][tm])) if tm.sum() > 50 else -1
        people.append(dict(hue=hue, sat=sat, area=int(m.sum()),
            la=[lm[27].x*w, lm[27].y*h], ra=[lm[28].x*w, lm[28].y*h],
            lh=[lm[29].x*w, lm[29].y*h], rh=[lm[30].x*w, lm[30].y*h],
            lt=[lm[31].x*w, lm[31].y*h], rt=[lm[32].x*w, lm[32].y*h]))
        np.save(f"{frames_dir}/mask_{f:04d}_{i}.npy", m)
    res[f] = people
    print(f, [(round(p['hue']), round(p['sat']), p['area']) for p in people], flush=True)
json.dump(res, open(out_json, "w"))
