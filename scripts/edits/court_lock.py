"""court_lock.py: lock to the FLOOR PLANE through a shot (per-frame homography frame -> reference frame).

Players are masked out (SAM 2 mask dirs and/or boxes), corners are found only on the floor (below a horizon, outside burned
UI), tracked frame to frame with LK + a forward-backward check, a RANSAC homography is fitted per step and chained, and each
chained estimate is re-anchored to the reference frame with ECC (MOTION_HOMOGRAPHY) on the floor mask, so it does not drift.
Result: H[t] maps frame-t pixels -> reference pixels (full resolution). Anything drawn on the floor in the reference frame
(tape, chalk, cones, a court grid) goes into frame t with inv(H[t]).

  python3 -I court_lock.py 'frames/%04d.jpg' F0 F1 REF out.json [--horizon Y] [--scale 0.5] [--resize WxH]
         [--masks DIR:KEY0 ...] [--box x0,y0,x1,y1 ...] [--check strip.jpg] [--step 3] [--no-ecc]
  --masks  SAM 2 dirs (sam_track.py output: mask_00000.png = frame KEY0); dilated and excluded from the floor
  --box    static exclusions (scoreboard, burned caption) in full-res px
  --model  homography (broadcast floor) | affine | similarity (handheld, low-texture painted courts)
  --check  a strip with a floor grid (drawn in REF coords) warped into every --step-th frame: if the grid sticks to the
           court lines, the lock is good
Also importable: track(...) -> dict(H={f: 3x3}, stats={f: (inliers, ecc_rho)}), floor_to_frame(H, pts), grid_overlay(...).

Measured (Harden, 2026-12-13): overhead replay f338-374 and baseline replay f388-430 lock with ECC rho >= 0.9; see
research/vfx-lab.md "Court lock".
"""
import argparse, json, os
import numpy as np, cv2


def _load(pattern, f, resize=None):
    im = cv2.imread(pattern % f)
    if im is None: raise FileNotFoundError(pattern % f)
    if resize: im = cv2.resize(im, resize, interpolation=cv2.INTER_AREA)
    return im


def floor_mask(shape, horizon=0, boxes=(), player=None, grow=25):
    h, w = shape[:2]
    m = np.zeros((h, w), np.uint8); m[int(horizon):] = 255
    for x0, y0, x1, y1 in boxes: m[int(y0):int(y1), int(x0):int(x1)] = 0
    if player is not None:
        p = cv2.dilate((player > 0.3).astype(np.uint8), np.ones((grow, grow), np.uint8))
        m[p > 0] = 0
    return m


def _masks(spec, shape):
    """'DIR:KEY0' -> {frame: float mask at `shape`}"""
    d, k0 = spec.rsplit(":", 1); k0 = int(k0); out = {}
    for name in sorted(os.listdir(d)):
        if name.startswith("mask_") and name.endswith(".png"):
            i = int(name[5:10]); m = cv2.imread(os.path.join(d, name), 0).astype(np.float32) / 255
            out[k0 + i] = cv2.resize(m, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)
    return out


def _fit(p, q, model):
    if model == "homography":
        H, inl = cv2.findHomography(p, q, cv2.RANSAC, 1.5)
    else:
        fn = cv2.estimateAffine2D if model == "affine" else cv2.estimateAffinePartial2D
        A, inl = fn(p, q, method=cv2.RANSAC, ransacReprojThreshold=1.5)
        H = None if A is None else np.vstack([A, [0, 0, 1]])
    return H, inl


def _step_h(a, b, ma, n=600, model="homography"):
    p = cv2.goodFeaturesToTrack(a, n, 0.005, 9, mask=ma, blockSize=7)
    if p is None or len(p) < 12: return None, 0
    q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(25, 25), maxLevel=4)
    r, st2, _ = cv2.calcOpticalFlowPyrLK(b, a, q, None, winSize=(25, 25), maxLevel=4)
    ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm((r - p)[:, 0], axis=1) < 1.0)
    if ok.sum() < 10: return None, int(ok.sum())
    H, inl = _fit(p[ok], q[ok], model)
    return H, int(inl.sum()) if inl is not None else 0


MOTION = {"homography": cv2.MOTION_HOMOGRAPHY, "affine": cv2.MOTION_AFFINE, "similarity": cv2.MOTION_EUCLIDEAN}


def _ecc(ref, img, H0, m, iters=60, model="homography"):
    """refine H0 (img -> ref) so that warp(img) matches ref on mask m. returns (H, rho)."""
    W = np.linalg.inv(H0).astype(np.float32)          # ECC wants ref -> img
    if model != "homography": W = W[:2]
    try:
        rho, W = cv2.findTransformECC(ref, img, W, MOTION[model],
                                      (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, iters, 1e-5), m, 5)
        if W.shape[0] == 2: W = np.vstack([W, [0, 0, 1]])
        return np.linalg.inv(W), float(rho)
    except cv2.error:
        return H0, float("nan")


def track(pattern, f0, f1, ref, horizon=0, boxes=(), masks=(), scale=0.5, resize=None, ecc=True, log=print, model="homography"):
    first = _load(pattern, ref, resize); FH, FW = first.shape[:2]
    sh = (int(FH * scale), int(FW * scale))
    pm = {}
    for spec in masks: pm.update(_masks(spec, sh))
    S = np.diag([scale, scale, 1.0]); Si = np.linalg.inv(S)
    def g(f):
        im = cv2.cvtColor(_load(pattern, f, resize), cv2.COLOR_BGR2GRAY)
        return cv2.GaussianBlur(cv2.resize(im, (sh[1], sh[0]), interpolation=cv2.INTER_AREA), (0, 0), 0.8)
    def fm(f): return floor_mask(sh, horizon * scale, [[v * scale for v in b] for b in boxes], pm.get(f), grow=max(5, int(50 * scale)))
    G = {ref: g(ref)}; Hs = {ref: np.eye(3)}; stats = {ref: (0, 1.0)}
    refm = fm(ref)
    for d in (1, -1):
        f = ref
        while (d == 1 and f < f1) or (d == -1 and f > f0):
            nf = f + d
            if nf not in G: G[nf] = g(nf)
            Hstep, inl = _step_h(G[f], G[nf], fm(f), model=model)          # f -> nf (scaled px)
            Hc = Hs[f] @ (np.linalg.inv(Hstep) if Hstep is not None else np.eye(3))   # nf -> ref (scaled)
            rho = float("nan")
            if ecc: Hc, rho = _ecc(G[ref], G[nf], Hc, cv2.bitwise_and(refm, fm(nf)), model=model)
            Hs[nf] = Hc / Hc[2, 2]; stats[nf] = (inl, rho)
            if log: log(f"{nf}: inliers {inl:4d}  rho {rho:.3f}")
            if abs(nf - ref) > 2: G.pop(nf - 2 * d, None)
            f = nf
    full = {f: Si @ H @ S for f, H in Hs.items()}
    return dict(H={f: full[f] / full[f][2, 2] for f in sorted(full)}, stats=stats, size=(FW, FH))


def floor_to_frame(H, pts):
    """points in REF px -> frame px (H maps frame -> ref)."""
    p = np.asarray(pts, np.float64).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(p, np.linalg.inv(H)).reshape(-1, 2)


def frame_to_ref(H, pts):
    p = np.asarray(pts, np.float64).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(p, H).reshape(-1, 2)


def grid_overlay(img, H, x0, y0, x1, y1, step=80, col=(0, 255, 255), th=3):
    """draw a grid laid on the floor in REF coords into frame img (BGR uint8, in place)."""
    for x in np.arange(x0, x1 + 1, step):
        a = floor_to_frame(H, [(x, y) for y in np.linspace(y0, y1, 24)]).astype(np.int32)
        cv2.polylines(img, [a], False, col, th, cv2.LINE_AA)
    for y in np.arange(y0, y1 + 1, step):
        a = floor_to_frame(H, [(x, y) for x in np.linspace(x0, x1, 24)]).astype(np.int32)
        cv2.polylines(img, [a], False, col, th, cv2.LINE_AA)
    return img


def save(res, path):
    json.dump({"size": res["size"], "H": {str(f): np.round(H, 8).tolist() for f, H in res["H"].items()},
               "stats": {str(f): [s[0], None if s[1] != s[1] else round(s[1], 4)] for f, s in res["stats"].items()}},
              open(path, "w"))


def load(path):
    d = json.load(open(path))
    return {int(f): np.array(H) for f, H in d["H"].items()}, d


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern"); ap.add_argument("f0", type=int); ap.add_argument("f1", type=int); ap.add_argument("ref", type=int)
    ap.add_argument("out"); ap.add_argument("--horizon", type=float, default=0); ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--resize", default=None); ap.add_argument("--masks", nargs="*", default=[])
    ap.add_argument("--box", nargs="*", default=[]); ap.add_argument("--check", default=None); ap.add_argument("--step", type=int, default=3)
    ap.add_argument("--grid", default=None, help="x0,y0,x1,y1,step in REF px"); ap.add_argument("--no-ecc", action="store_true")
    ap.add_argument("--model", default="homography", choices=["homography", "affine", "similarity"],
                    help="handheld low-texture shots: similarity/affine are steadier than a full homography")
    A = ap.parse_args()
    rs = tuple(int(v) for v in A.resize.split("x")) if A.resize else None
    boxes = [tuple(float(v) for v in b.split(",")) for b in A.box]
    res = track(A.pattern, A.f0, A.f1, A.ref, A.horizon, boxes, A.masks, A.scale, rs, not A.no_ecc, model=A.model)
    save(res, A.out)
    rhos = [s[1] for f, s in res["stats"].items() if f != A.ref and s[1] == s[1]]
    print(f"ECC rho: min {min(rhos):.3f} median {np.median(rhos):.3f}" if rhos else "no ECC")
    if A.check:
        W, Hh = res["size"]
        gx0, gy0, gx1, gy1, gs = [float(v) for v in A.grid.split(",")] if A.grid else (0, A.horizon, W, Hh, 120)
        tiles = []
        for f in range(A.f0, A.f1 + 1, A.step):
            im = _load(A.pattern, f, rs).copy(); grid_overlay(im, res["H"][f], gx0, gy0, gx1, gy1, gs, th=max(2, W // 300))
            cv2.putText(im, str(f), (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (0, 255, 0), 5)
            tiles.append(cv2.resize(im, (240, int(240 * Hh / W))))
        cols = 8; rows = (len(tiles) + cols - 1) // cols; th_, tw = tiles[0].shape[:2]
        S = np.zeros((rows * th_, cols * tw, 3), np.uint8)
        for i, t in enumerate(tiles): S[(i // cols) * th_:(i // cols + 1) * th_, (i % cols) * tw:(i % cols + 1) * tw] = t
        cv2.imwrite(A.check, S, [cv2.IMWRITE_JPEG_QUALITY, 85])
        print("check ->", A.check)
