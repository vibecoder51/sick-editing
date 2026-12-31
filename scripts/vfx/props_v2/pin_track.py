"""pin_track.py: make footage-pinned prop params for Props v2.

1) TRACK a (near-)frozen plate (spotlight freeze with a slow push-in) against a reference frame with ECC, so props can
   stick to the picture (chalk outline, evidence markers): per prop-frame similarity [a, b, tx, ty] mapping reference px
   -> frame px (use with U.pin(el, P.track)).
2) OUTLINE a player from a mask (or from the yellow SAM isolation glow already burned into the plate) and write it as an
   SVG path, offset outwards by --pad px (a chalk outline around a body).

    python3 -I pin_track.py --plate ankle_plate_v.mp4 --ref 100 --f0 15 --n 109 --from 66 --to 124 \
        [--glow | --mask mask.png] --pad 22 --out params.json [--crop x0,y0,x1,y1 --crop-out polaroid.jpg]
Output JSON: {"track": [[a,b,tx,ty]...], "outline": "M...Z", "outline_box": [x0,y0,x1,y1]} (merge it into --params).
"""
import argparse, json
import numpy as np, cv2


def read_frames(path, idx):
    cap = cv2.VideoCapture(path); out = {}; i = 0; want = set(idx)
    while want:
        ok, f = cap.read()
        if not ok: break
        if i in want: out[i] = f; want.discard(i)
        i += 1
    return out


def ecc(ref, img, scale=0.5):
    g0 = cv2.cvtColor(cv2.resize(ref, None, fx=scale, fy=scale), cv2.COLOR_BGR2GRAY).astype(np.float32)
    g1 = cv2.cvtColor(cv2.resize(img, None, fx=scale, fy=scale), cv2.COLOR_BGR2GRAY).astype(np.float32)
    g0 = cv2.GaussianBlur(g0, (0, 0), 1.5); g1 = cv2.GaussianBlur(g1, (0, 0), 1.5)
    M = np.eye(2, 3, dtype=np.float32)
    try:
        _, M = cv2.findTransformECC(g0, g1, M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    except cv2.error:
        pass
    M[:, 2] /= scale                                    # ref px -> frame px at full res
    a = (M[0, 0] + M[1, 1]) / 2; b = (M[1, 0] - M[0, 1]) / 2
    return [round(float(a), 5), round(float(b), 5), round(float(M[0, 2]), 2), round(float(M[1, 2]), 2)]


def glow_mask(img):
    b, g, r = [img[..., i].astype(int) for i in range(3)]
    ring = ((r > 170) & (g > 140) & (b < 110) & (r - b > 90)).astype(np.uint8) * 255
    ring = cv2.morphologyEx(ring, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cs, _ = cv2.findContours(ring, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = np.zeros(ring.shape, np.uint8)
    if cs: cv2.drawContours(m, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    return m


def outline_path(mask, pad, eps=2.2):
    m = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * pad + 1, 2 * pad + 1))) if pad > 0 else mask
    m = cv2.GaussianBlur(m, (0, 0), 6); m = (m > 127).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, eps, True)[:, 0, :]
    d = "M" + " L".join(f"{x} {y}" for x, y in c) + " Z"
    x, y, w, h = cv2.boundingRect(c)
    return d, [int(x), int(y), int(x + w), int(y + h)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", required=True); ap.add_argument("--ref", type=int, required=True)
    ap.add_argument("--f0", type=int, default=0, help="plate frame of prop frame 0")
    ap.add_argument("--n", type=int, required=True, help="prop frames")
    ap.add_argument("--from", dest="fr", type=int, default=None); ap.add_argument("--to", type=int, default=None)
    ap.add_argument("--glow", action="store_true"); ap.add_argument("--mask"); ap.add_argument("--pad", type=int, default=20)
    ap.add_argument("--crop"); ap.add_argument("--crop-out"); ap.add_argument("--out", required=True)
    A = ap.parse_args()
    lo = A.fr if A.fr is not None else A.f0; hi = A.to if A.to is not None else A.f0 + A.n - 1
    idx = sorted(set([A.ref] + list(range(lo, hi + 1))))
    F = read_frames(A.plate, idx); ref = F[A.ref]
    T = {i: ecc(ref, F[i]) for i in range(lo, hi + 1) if i in F}
    track = [T[min(max(A.f0 + k, lo), hi)] for k in range(A.n)]
    out = {"track": track}
    if A.glow or A.mask:
        m = glow_mask(ref) if A.glow else (cv2.imread(A.mask, 0) > 127).astype(np.uint8) * 255
        out["outline"], out["outline_box"] = outline_path(m, A.pad)
    if A.crop and A.crop_out:
        x0, y0, x1, y1 = map(int, A.crop.split(",")); cv2.imwrite(A.crop_out, ref[y0:y1, x0:x1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    json.dump(out, open(A.out, "w"))
    print("track", len(track), "first", track[0], "last", track[-1], "outline box", out.get("outline_box"))


if __name__ == "__main__":
    main()
