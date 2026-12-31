"""splice_frames.py IN.mp4 OUT.mp4 a-b [c-d ...]: re-render only the listed output frame ranges with carry_render.render(n),
keep every other frame from IN (decoded), copy IN's audio. Used after render 3 for a local fix (bubble size/placement),
so the 3-full-render budget is kept."""
import sys, subprocess, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry_render as cr
src, out = sys.argv[1], sys.argv[2]
rngs = [tuple(map(int, r.split("-"))) for r in sys.argv[3:]]
W, H = cr.W, cr.H
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                        "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    if any(a <= n <= b for a, b in rngs): buf = cr.render(n).tobytes()
    enc.stdin.write(buf); n += 1
enc.stdin.close(); enc.wait(); dec.wait(); print("frames", n, "->", out)
