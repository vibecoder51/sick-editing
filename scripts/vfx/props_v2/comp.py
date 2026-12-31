"""comp.py: composite a Props v2 RGBA frame sequence over a footage plate, apply the prop's camera (shake / punch
zoom / flash from meta.json) to the WHOLE picture, add the plate's real audio, write 1080x1920 + a 720p preview + a poster.

    python3 -I comp.py --plate plate.mp4 --wav plate.wav --frames DIR --out clip.mp4 [--start 0.2] [--poster-t 3.2]
                       [--preview clip_720.mp4] [--poster clip_poster.jpg] [--max-mb 3]

Real sound only: the audio is the plate's own mix (trimmed to the window). Nothing synthetic is added.
Run with python3 -I when the plate comes from downloaded footage.
"""
import argparse, json, os, subprocess, sys
import numpy as np, cv2

W, H, FPS = 1080, 1920, 30


def frames_of(path, start, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-i", path, "-frames:v", str(n), "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-"], stdout=subprocess.PIPE)
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()


def camera(img, c):
    x, y, r, z, fl = c
    if x or y or r or abs(z - 1) > 1e-4:
        z = max(z, 1 + 2.2 * max(abs(x), abs(y)) / W + abs(r) * 0.035)       # never show an edge while shaking
        M = cv2.getRotationMatrix2D((W / 2, H / 2), -r, z); M[0, 2] += x; M[1, 2] += y
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
    if fl > 0: img = img + (255 - img) * fl
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", required=True); ap.add_argument("--wav", required=True); ap.add_argument("--frames", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--preview"); ap.add_argument("--poster"); ap.add_argument("--poster-t", type=float, default=None)
    ap.add_argument("--max-mb", type=float, default=3.0)
    A = ap.parse_args()
    meta = json.load(open(os.path.join(A.frames, "meta.json")))
    n = meta["frames"]; cam = meta["cam"]
    raw = A.out + ".v.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", raw], stdin=subprocess.PIPE)
    poster_f = int(round((A.poster_t if A.poster_t is not None else meta["dur"] - 0.3) * FPS))
    poster = None
    for f, bg in enumerate(frames_of(A.plate, A.start, n)):
        fg = cv2.imread(os.path.join(A.frames, f"f{f:04d}.png"), cv2.IMREAD_UNCHANGED)
        fg = cv2.cvtColor(fg, cv2.COLOR_BGRA2RGBA).astype(np.float32)
        a = fg[..., 3:4] / 255.0
        img = bg.astype(np.float32) * (1 - a) + fg[..., :3] * a
        img = np.clip(camera(img, cam[f]), 0, 255).astype(np.uint8)
        enc.stdin.write(img.tobytes())
        if f == poster_f: poster = img
    enc.stdin.close(); enc.wait()
    dur = n / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{A.start:.4f}", "-t", f"{dur:.4f}", "-i", A.wav,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", A.out], check=True)
    os.remove(raw)
    if A.preview:
        kbps = int(A.max_mb * 8 * 1024 * 0.92 / dur) - 128          # video budget so the file stays under max-mb
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", A.out, "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "slow",
                        "-crf", "19", "-maxrate", f"{min(kbps, 9000)}k", "-bufsize", f"{min(kbps, 9000) * 2}k", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", A.preview], check=True)
    if A.poster and poster is not None:
        cv2.imwrite(A.poster, cv2.cvtColor(cv2.resize(poster, (720, 1280), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print("comp", A.out, f"{dur:.2f}s", A.preview or "", A.poster or "")


if __name__ == "__main__":
    main()
