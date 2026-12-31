"""cam_motion.py: handheld camera motion between consecutive frames from background-only regions (LK on corners,
RANSAC similarity), accumulated to an offset of each frame vs F_REF. Output JSON {f: [dx, dy, s]} (point in frame f
maps to ref by (p - (dx,dy)) roughly; used only to compensate the defender's measured height)."""
import sys, json, numpy as np, cv2
src, f0, f1, fref, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
def g(f): return cv2.cvtColor(cv2.imread(f"{src}/{f:04d}.jpg"), cv2.COLOR_BGR2GRAY)
H, W = g(f0).shape
mask = np.zeros((H, W), np.uint8); mask[:430, :] = 255; mask[1720:, :] = 255
T = {f0: np.eye(3)}
for f in range(f0, f1):
    a, b = g(f), g(f + 1)
    p = cv2.goodFeaturesToTrack(a, 600, 0.01, 12, mask=mask)
    q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(31, 31), maxLevel=3)
    ok = st[:, 0] == 1
    M, inl = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=2.0)
    T[f + 1] = np.vstack([M, [0, 0, 1]]) @ T[f]
    print(f, f + 1, "inliers", int(inl.sum()), "of", int(ok.sum()), "dx %.1f dy %.1f s %.4f" % (M[0, 2], M[1, 2], np.hypot(M[0, 0], M[1, 0])))
R = np.linalg.inv(T[fref])
res = {}
for f in T:
    A = T[f] @ R          # ref -> f
    res[f] = A.tolist()
json.dump(res, open(out, "w")); print("done")
