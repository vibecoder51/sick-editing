"""sam_frames.py: SAM 2 (tiny, CPU) on a short range of already-extracted frames (exact frame indices, no re-decode).
Usage: python3 -I sam_frames.py SRC_DIR F0 F1 OUT_DIR X,Y[,L] ... [--width 540] [--threads 2]
  clicks are SOURCE px on frame F0 (L=1 this player, 0 = not this). Writes OUT_DIR/m_####.png (source res, soft 0-255,
  named by the SOURCE frame index) + track.json {frames, bbox, area}. Based on scripts/edits/sam_track.py."""
import sys, os, json, time, shutil
os.environ.setdefault("OMP_WAIT_POLICY", "PASSIVE")
import numpy as np, cv2
CKPT = "/path/to/work/toolkit/dl_sam2_ckpt/sam2.1_hiera_tiny.pt"
CFG = "configs/sam2.1/sam2.1_hiera_t.yaml"
a = sys.argv[1:]
width, threads = 540, 2
if "--width" in a: i = a.index("--width"); width = int(a[i + 1]); del a[i:i + 2]
if "--threads" in a: i = a.index("--threads"); threads = int(a[i + 1]); del a[i:i + 2]
src, f0, f1, out = a[0], int(a[1]), int(a[2]), a[3]; clicks = a[4:]
os.makedirs(out, exist_ok=True); fd = os.path.join(out, "frames"); shutil.rmtree(fd, ignore_errors=True); os.makedirs(fd)
sw = sh = None
for k, f in enumerate(range(f0, f1 + 1)):
    im = cv2.imread(f"{src}/{f:04d}.jpg"); sh, sw = im.shape[:2]
    cv2.imwrite(f"{fd}/{k:05d}.jpg", cv2.resize(im, (width, int(sh * width / sw)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 95])
s = width / sw
pts = [[float(c.split(",")[0]) * s, float(c.split(",")[1]) * s] for c in clicks]
labs = [int(c.split(",")[2]) if len(c.split(",")) > 2 else 1 for c in clicks]
import torch
from sam2.build_sam import build_sam2_video_predictor
torch.set_num_threads(threads)
pred = build_sam2_video_predictor(CFG, CKPT, device="cpu"); T = time.time()
with torch.inference_mode():
    st = pred.init_state(video_path=fd, offload_video_to_cpu=True, offload_state_to_cpu=True)
    pred.add_new_points_or_box(st, frame_idx=0, obj_id=1, points=np.array(pts, np.float32), labels=np.array(labs, np.int32))
    logits = {}
    for fi, _, ml in pred.propagate_in_video(st):
        logits[fi] = ml[0, 0].float().numpy(); print(f"frame {fi} {time.time() - T:.1f}s", flush=True)
meta = {"frames": [], "bbox": [], "area": []}
for k, f in enumerate(range(f0, f1 + 1)):
    big = cv2.resize(logits[k], (sw, sh), interpolation=cv2.INTER_LINEAR)
    al = 1 / (1 + np.exp(-np.clip(big, -30, 30)))
    cv2.imwrite(f"{out}/m_{f:04d}.png", (al * 255).astype(np.uint8))
    m = al > 0.5; ys, xs = np.nonzero(m)
    meta["frames"].append(f); meta["area"].append(int(m.sum()))
    meta["bbox"].append([int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None)
json.dump(meta, open(f"{out}/track.json", "w")); shutil.rmtree(fd); print("done", out)
