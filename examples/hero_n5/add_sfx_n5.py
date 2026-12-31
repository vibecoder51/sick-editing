"""add_sfx_n5.py (hero N5 copy of scripts/edits/add_sfx.py; shared file untouched). Adds an optional 5th field max_ms:
the real recording is cut at max_ms with a 50 ms fade, so a ringing clank or an airy whoosh never trails into Coach's next word,
and the word guard uses the sound's REAL length (capped) instead of a fixed 0.22 s body.

add_sfx.py: lay REAL recorded prop SFX (scripts/vfx/sfx, CC0) onto a finished video's mix, frame-locked, audio-only pass.

The picture stream is copied untouched. Each hit: (file, frame, gain_dB). The sound starts at frame/fps - hit_ms/1000 so its
loudest moment lands ON the prop's event frame (hit_ms from scripts/vfx/sfx/README.md). Then the whole mix is brought back to
-14 LUFS integrated with a soft ceiling, iterated, and true peak must be <= -1 dBTP.

Never over Coach's words: with --words fw.json (fw_words.py on the no-SFX file) --coach T0-T1 (his speech span), a hit whose
body (its first SFX_BODY s around the hit) touches one of his words is first moved up to +-2 frames to clear it; if it still
touches, it stays on the event frame and is ducked DUCK_DB.

    python3 -I add_sfx.py IN.mp4 OUT.mp4 [--words fw.json --coach 7.7-17.4] clamp_clack_1:3:321:-6 stamp_thud_2:8:552:-4 ...
            (name:hit_ms:frame:gain_dB)
"""
import sys, os, subprocess, tempfile, re
import numpy as np

SFX = "/path/to/sick-editing/scripts/vfx/sfx"
SR, FPS = 48000, 30
SFX_BODY, DUCK_DB = 0.22, -8.0
import json

def dec(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()

def lufs(x):
    with tempfile.NamedTemporaryFile(suffix=".f32") as f:
        x.astype(np.float32).tofile(f.name)
        e = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f.name, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])

def main(a):
    words, span = [], None
    if "--words" in a:
        i = a.index("--words"); words = [w for seg in json.load(open(a[i + 1])) for w in seg["words"]]; del a[i:i + 2]
    if "--coach" in a:
        i = a.index("--coach"); span = tuple(map(float, a[i + 1].split("-"))); del a[i:i + 2]
    ug = [(w["s"], w["e"]) for w in words if span and span[0] <= w["s"] <= span[1]]
    def touches(t_hit, hit_ms, body=SFX_BODY):
        b0, b1 = t_hit - hit_ms / 1000, t_hit - hit_ms / 1000 + body
        return any(s < b1 and e > b0 for s, e in ug)
    src, out, hits = a[0], a[1], a[2:]
    mix = dec(src)
    for h in hits:
        parts = h.split(":"); name, hit_ms, frame, g = parts[:4]; frame, hit_ms, g = int(frame), float(hit_ms), float(g); note = ""
        s = dec(os.path.join(SFX, name + ".ogg"))
        if len(parts) > 4:                                          # cap the real recording + 50 ms fade-out
            m = int(float(parts[4]) / 1000 * SR); s = s[:m].copy(); f = min(len(s), int(0.05 * SR)); s[-f:] *= np.linspace(1, 0, f)[:, None]
        body = len(s) / SR
        if touches(frame / FPS, hit_ms, body):
            for d in (1, -1, 2, -2):
                if not touches((frame + d) / FPS, hit_ms, body): frame += d; note = "moved %+d f off a word" % d; break
            else: g += DUCK_DB; note = "ducked %.0f dB under his words" % DUCK_DB
        s = s * 10 ** (g / 20)
        t0 = int(round((frame / FPS - hit_ms / 1000) * SR))
        a0 = max(0, t0); s = s[a0 - t0:]; n = min(len(s), len(mix) - a0)
        if n > 0: mix[a0:a0 + n] += s[:n]
        print("hit %-16s frame %4d (%.2f s) %+.1f dB len %.2f s %s" % (name, frame, frame / FPS, g, body, note))
    I0, _ = lufs(mix); base = mix.copy(); gain = -14.0 - I0; k = 0.97
    for _ in range(4):   # soft ceiling, then re-aim: the tanh shaves peaks, so iterate the linear gain
        mix = k * np.tanh(base * 10 ** (gain / 20) / k); I2, tp = lufs(mix)
        if abs(I2 + 14.0) < 0.1: break
        gain += -14.0 - I2
    print("LUFS %.1f -> %.1f, true peak %.1f dBTP%s" % (I0, I2, tp, "" if tp <= -1.0 else "  ** OVER -1 **"))
    with tempfile.NamedTemporaryFile(suffix=".f32", delete=False) as f: mix.astype(np.float32).tofile(f.name); raw = f.name
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(raw); print("done", out)

if __name__ == "__main__": main(sys.argv[1:])
