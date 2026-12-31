"""occupancy.py: where can CASE OPEN (screen space) sit from "sauce" to its exit without covering a live player, a ghost, a cone,
the chalk or the floor tape? Union of all of them in OUTPUT px over T_OPEN..T_OUT -> best free spot for the stamp's box."""
import sys, numpy as np, cv2
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/path/to/work/heroC/code")
import harden_c_render as C
occ = np.zeros((C.H, C.W), np.float32)
for t in [float(v) for v in np.arange(C.T_OPEN - 0.1, C.T_OUT + 0.05, 1 / 15)]:
    src, fl, kind, local = C.shot(t)
    img, mj, mh = C.frame_over(fl); Mfr, M_ro, H_out, Hc = C.over_mats(fl, t)
    o = np.maximum(cv2.warpPerspective(mj, Mfr, (C.W, C.H)), cv2.warpPerspective(mh, Mfr, (C.W, C.H)))
    for gf, key in C.GHOSTS:
        _, gm, _, Hg = C.ghost_src(gf); o = np.maximum(o, cv2.warpPerspective(gm, M_ro @ Hg, (C.W, C.H)))
    for strip, M1 in C.TAPE_GEO: o = np.maximum(o, 0.5 * C.warp_rgba(strip, M_ro @ M1, (C.W, C.H))[..., 3])   # tape: avoid, but half weight
    o = np.maximum(o, cv2.warpPerspective(C.chalk_alpha(1.0), M_ro @ C.CH_M, (C.W, C.H)))
    for num, cpt, _ in C.CONES:
        (x, y), = C.ref_to_frame(H_out, [cpt]) if hasattr(C, "ref_to_frame") else __import__("floor_fx").ref_to_frame(H_out, [cpt])
        cv2.rectangle(o, (int(x - 70), int(y - 160)), (int(x + 70), int(y + 10)), 1.0, -1)
    occ = np.maximum(occ, np.where(o > 0.6, 1.0, np.where(o > 0.25, 0.5, 0.0)).astype(np.float32))
cv2.imwrite("/path/to/work/heroC/chk/occ4.png", (occ * 255).astype(np.uint8))
bw, bh = C.OPEN.width, C.OPEN.height
ii = cv2.integral(occ); best = []
for cy in range(150, 1500, 10):
    for cx in range(bw // 2 + 10, C.W - bw // 2 - 10, 10):
        x0, y0 = cx - bw // 2, cy - bh // 2
        s = ii[y0 + bh, x0 + bw] - ii[y0, x0 + bw] - ii[y0 + bh, x0] + ii[y0, x0]
        best.append((s, cx, cy))
best.sort(); print("stamp box", bw, bh); print("best (covered px, cx, cy):", best[:12])
