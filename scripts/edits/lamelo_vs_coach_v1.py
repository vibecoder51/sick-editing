"""Prototype v1: "How many steps did LaMelo take? ... What about mine?"
Usage: python3 compose_v1.py <lamelo.mp4> <coach.mp4> <workdir> <out.mp4>
"""
import sys, subprocess, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

LAM, UG, WD, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
os.makedirs(WD, exist_ok=True)
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL = (255, 214, 10, 255); WHT = (255, 255, 255, 255)

# ---------- 1. segments (video only) ----------
SEGS = [  # name, src, start, end, speed
    ("A", LAM, 1.80, 9.60, 3.25),   # LaMelo close-up, near game speed
    ("B", LAM, 10.00, 11.40, 1.0),  # wide: the shot goes in
    ("C", LAM, 2.80, 9.60, 2.40),   # LaMelo replay, slowed
    ("D", UG, 5.40, 7.45, 1.0),     # Coach game speed
    ("E", UG, 2.20, 5.30, 1.70),    # Coach slow pass
]
parts = []
for n, src, a, b, sp in SEGS:
    p = f"{WD}/seg_{n}.mp4"
    vf = f"setpts=(PTS-STARTPTS)/{sp},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src, "-an", "-vf", vf,
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", p], check=True)
    parts.append(p)
lst = f"{WD}/list.txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
base = f"{WD}/base.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base], check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base],
                           capture_output=True, text=True).stdout)
seg_len = [(b - a) / sp for _, _, a, b, sp in SEGS]
t0 = np.cumsum([0] + seg_len)  # segment start times
print("segment starts:", [round(x, 2) for x in t0], "total", round(dur, 2))

# ---------- 2. text rendering (Inter Black stand-in for Uninsta-Hv; emoji via Noto) ----------
def is_emoji(ch): return ord(ch) > 0x2190 and ch not in "·"
_emo = ImageFont.truetype(EMO, 109)
def run_img(text, size, color):
    f = ImageFont.truetype(FB, size)
    pieces = []
    for ch in text:
        if is_emoji(ch) or ord(ch) in (0xFE0F,):
            if ord(ch) == 0xFE0F: continue
            im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, 0), ch, font=_emo, embedded_color=True)
            im = im.crop(im.getbbox() or (0, 0, 1, 1)); s = size / 110
            pieces.append(im.resize((max(1, int(im.width * s)), max(1, int(im.height * s)))))
        else:
            if pieces and isinstance(pieces[-1], str): pieces[-1] += ch
            else: pieces.append(ch)
    imgs = []
    for p in pieces:
        if isinstance(p, str):
            bb = f.getbbox(p); im = Image.new("RGBA", (bb[2] + 4, int(size * 1.25)), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, int(size * 0.05)), p, font=f, fill=color); imgs.append(im)
        else: imgs.append(p)
    return imgs

def line_img(spans, size):
    """spans = [(text, color), ...] -> one RGBA line image, emojis inline."""
    ims = []
    for t, c in spans: ims += run_img(t, size, c)
    w = sum(i.width for i in ims) + 6 * (len(ims) - 1); h = int(size * 1.3)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for i in ims:
        out.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + 6
    return out

def card(lines, scale=1.0):
    """lines = [([(text,color),...], size), ...] -> centered block with soft shadow (CapCut 'first shade' look)."""
    li = [line_img(sp, int(sz * scale)) for sp, sz in lines]
    w = max(i.width for i in li) + 40; h = sum(i.height for i in li) + 30
    blk = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 15
    for i in li: blk.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height
    sh = Image.new("RGBA", blk.size, (0, 0, 0, 0)); a = blk.split()[3]
    sh.putalpha(a.point(lambda v: int(v * 0.75)))
    sh = Image.composite(Image.new("RGBA", blk.size, (0, 0, 0, 255)), Image.new("RGBA", blk.size, (0, 0, 0, 0)), sh.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    out = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); out.alpha_composite(sh, (8, 12)); out.alpha_composite(blk, (0, 0))
    maxw = W - 70
    if out.width > maxw:
        r = maxw / out.width; out = out.resize((maxw, int(out.height * r)), Image.LANCZOS)
    return out

CARDS = [  # start, end, center_y, lines, cover_burned_text
    (t0[0], t0[1], 480, [([("How many steps", WHT)], 112), ([("did ", WHT), ("LaMelo", YEL), (" take? 👀", WHT)], 112)], False),
    (t0[1], t0[2], 480, [([("His team called it", WHT)], 96), ([("CLEAN", YEL), (" ✅", WHT)], 150)], False),
    (t0[2], t0[3], 480, [([("Refs' union:", WHT)], 100), ([("4", YEL), (" steps ❌", WHT)], 150), ([("after the gather (2 allowed)", WHT)], 66)], False),
    (t0[3], t0[4], 480, [([("What about", WHT)], 112), ([("mine", YEL), ("? 👀", WHT)], 150)], True),
    (t0[4], dur + 1, 480, [([("Travel ❌ or ", WHT), ("Clean", YEL), (" ✅?", WHT)], 100), ([("👇 count my steps", WHT)], 70)], True),
]
card_cache = {}

# ---------- 3. frame pass ----------
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
vid = f"{WD}/overlay.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
i = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = i / FPS; i += 1
    fr = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)).convert("RGBA")
    for k, (a, b, cy, lines, cover) in enumerate(CARDS):
        if not (a <= t < b): continue
        if cover:  # hide Coach's old burned-in top text: blur + darken a strip
            y0, y1 = 300, 680
            strip = fr.crop((0, y0, W, y1)).filter(ImageFilter.GaussianBlur(30))
            strip.alpha_composite(Image.new("RGBA", strip.size, (8, 14, 30, 120)))
            m = Image.new("L", strip.size, 0); md = ImageDraw.Draw(m)
            for yy in range(strip.height):
                e = min(yy, strip.height - 1 - yy); md.line([(0, yy), (W, yy)], fill=int(255 * min(1, e / 60)))
            fr.paste(strip, (0, y0), m)
        age = t - a
        pop = 1.0 if age > 0.14 else 0.82 + 0.18 * (age / 0.14) + (0.06 * np.sin(age / 0.14 * np.pi))
        key = (k, round(pop, 2))
        if key not in card_cache: card_cache[key] = card(lines, pop)
        c = card_cache[key]
        fr.alpha_composite(c, ((W - c.width) // 2, int(cy - c.height / 2)))
    enc.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
enc.stdin.close(); enc.wait(); dec.wait()

# ---------- 4. audio: LaMelo's real arena sound for his part; silence under Coach (his source has music) ----------
lam_end = t0[3]
af = (f"[0:a]atrim=6.0:{6.0 + seg_len[0]},asetpts=PTS-STARTPTS,volume=0.9[a1];"
      f"[0:a]atrim=10.0:11.4,asetpts=PTS-STARTPTS,volume=1.1[a2];"
      f"[0:a]atrim=0.0:{seg_len[2]},asetpts=PTS-STARTPTS,volume=0.45[a3];"
      f"anullsrc=r=44100:cl=stereo,atrim=0:{dur - lam_end + 0.2}[a4];"
      f"[a1][a2][a3][a4]concat=n=4:v=0:a=1,afade=t=out:st={lam_end - 0.25}:d=0.25[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", LAM, "-i", vid, "-filter_complex", af, "-map", "1:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("done", OUT)
