"""vidkit — render a 9:16 short from a JSON timeline spec.

Usage:  python3 vidkit.py spec.json
Spec (all times in seconds of the OUTPUT unless noted):
{
  "out": "/abs/path/out.mp4",
  "work": "/abs/path/workdir",
  "segments": [                       # played back to back
    {"src": "/abs/clip.mp4", "start": 1.2, "end": 3.4,     # source times
     "speed": 1.0,                    # 2.0 = twice as fast, 0.5 = slow-mo
     "zoom": 1.0, "cx": 0.5, "cy": 0.5,                    # punch-in: crop window centred at (cx,cy) of source
     "reverse": false,
     "freeze_end": 0.0,               # hold the last frame for N seconds
     "cover": [330, 640] or [[330,640],[960,1060]],  # blur+darken y band(s) to hide old burned-in text (output px; re-check after zoom/stack)
     "audio": "mute" | "keep", "volume": 1.0,
     "stack": {"src": ..., "start": ..., "end": ..., "speed": ..., "cx": .., "cy": ..}   # optional: split screen, this = bottom half
    }
  ],
  "cards": [                          # text, Coach style: white + soft shadow, one keyword yellow
    {"start": 0.0, "end": 2.5, "y": 480,
     "lines": [ [ ["How many ", "white"], ["steps", "yellow"] , ["? 👀", "white"] ], 110 ],   # list of [spans, size]
     "style": "plain" | "pill" | "box",    # pill = coloured rounded box, box = yellow square (step counter)
     "bg": "purple" | "yellow" | "red" | "green" | "black",
     "x": null,                        # optional centre x (default centre of screen)
     "pop": true}
  ],
  "pips": [                           # picture-in-picture (e.g. Coach face reaction)
    {"start": 3.0, "end": 5.0, "src": "/abs/clip.mp4", "src_start": 0.5, "speed": 1.0,
     "x": 60, "y": 1250, "w": 420, "crop": [x0, y0, x1, y1] (source px, optional), "border": "white"}
  ],
  "sfx": [ {"t": 2.4, "type": "pop" | "whoosh" | "ding" | "buzz" | "boom", "vol": 1.0} ]
}
Colours: white, yellow, red, green, purple, black, cyan. Emoji render in colour (Noto).
"""
import sys, json, os, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
COL = {"white": (255, 255, 255, 255), "yellow": (255, 214, 10, 255), "red": (255, 59, 48, 255),
       "green": (52, 199, 89, 255), "purple": (150, 40, 230, 255), "black": (0, 0, 0, 255), "cyan": (40, 200, 255, 255)}

def sh(cmd): subprocess.run(cmd, check=True)
def probe_dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())
def has_audio(p):
    return "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", p],
                                     capture_output=True, text=True).stdout

def vchain(sg, w, h):
    sp = sg.get("speed", 1.0); z = sg.get("zoom", 1.0); cx = sg.get("cx", 0.5); cy = sg.get("cy", 0.5)
    f = []
    if sg.get("reverse"): f.append("reverse")
    f.append(f"setpts=(PTS-STARTPTS)/{sp}")
    # cover-fit to w:h, then punch-in crop
    f.append(f"scale={w}*{z}:{h}*{z}:force_original_aspect_ratio=increase")
    f.append(f"crop={w}:{h}:'min(max(0,iw*{cx}-{w}/2),iw-{w})':'min(max(0,ih*{cy}-{h}/2),ih-{h})'")
    f.append(f"fps={FPS}")
    if sg.get("freeze_end", 0) > 0: f.append(f"tpad=stop_mode=clone:stop_duration={sg['freeze_end']}")
    return ",".join(f)

def atempo_chain(sp):
    parts = []
    while sp > 2.0: parts.append("atempo=2.0"); sp /= 2.0
    while sp < 0.5: parts.append("atempo=0.5"); sp /= 0.5
    parts.append(f"atempo={sp:.4f}"); return ",".join(parts)

def build_segment(i, sg, work):
    out = f"{work}/seg{i:02d}.mp4"
    dur = (sg["end"] - sg["start"]) / sg.get("speed", 1.0) + sg.get("freeze_end", 0)
    if "stack" in sg:
        st = sg["stack"]
        sh(["ffmpeg", "-v", "error", "-y", "-ss", str(sg["start"]), "-to", str(sg["end"]), "-i", sg["src"],
            "-ss", str(st["start"]), "-to", str(st["end"]), "-i", st["src"], "-filter_complex",
            f"[0:v]{vchain(sg, W, H // 2)}[a];[1:v]{vchain(st, W, H // 2)}[b];[a][b]vstack=inputs=2,trim=0:{dur},setpts=PTS-STARTPTS[v]",
            "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", out])
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-ss", str(sg["start"]), "-to", str(sg["end"]), "-i", sg["src"], "-an",
            "-vf", vchain(sg, W, H), "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", out])
    d = probe_dur(out)
    wav = f"{work}/seg{i:02d}.wav"
    if sg.get("audio", "mute") == "keep" and has_audio(sg["src"]):
        af = ("areverse," if sg.get("reverse") else "") + atempo_chain(sg.get("speed", 1.0)) + f",volume={sg.get('volume', 1.0)}"
        af += f",apad,atrim=0:{d}"
        sh(["ffmpeg", "-v", "error", "-y", "-ss", str(sg["start"]), "-to", str(sg["end"]), "-i", sg["src"], "-vn",
            "-af", af, "-ar", "44100", "-ac", "2", wav])
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{d}", wav])
    return out, wav, d

# ---------- text ----------
_emo = None
def is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or 0x2B00 <= o <= 0x2BFF or 0x23E9 <= o <= 0x23FA or o in (0x231A, 0x231B, 0x2190, 0x2194)
def run_imgs(text, size, color):
    global _emo
    if _emo is None: _emo = ImageFont.truetype(EMO, 109)
    f = ImageFont.truetype(FB, size); out = []; buf = ""
    def flush():
        nonlocal buf
        if buf:
            bb = f.getbbox(buf); im = Image.new("RGBA", (max(1, bb[2] + 4), int(size * 1.25)), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, int(size * 0.05)), buf, font=f, fill=color); out.append(im); buf = ""
    for ch in text:
        if ord(ch) in (0xFE0F, 0x200D): continue
        if is_emoji(ch):
            flush(); im = Image.new("RGBA", (140, 130), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, 0), ch, font=_emo, embedded_color=True)
            bb = im.getbbox() or (0, 0, 1, 1); im = im.crop(bb); s = size / 112
            out.append(im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS))
        else: buf += ch
    flush(); return out

def line_img(spans, size):
    ims = []
    for t, c in spans: ims += run_imgs(t, size, COL.get(c, COL["white"]))
    if not ims: return Image.new("RGBA", (1, 1))
    w = sum(i.width for i in ims) + 4 * (len(ims) - 1); h = int(size * 1.3)
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for i in ims: o.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + 4
    return o

def card_img(c, scale=1.0):
    lines = [line_img(sp, int(sz * scale)) for sp, sz in c["lines"]]
    w = max(i.width for i in lines); h = sum(i.height for i in lines)
    style = c.get("style", "plain")
    pad = 28 if style != "plain" else 20
    blk = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); y = pad
    if style in ("pill", "box"):
        bg = COL.get(c.get("bg", "purple" if style == "pill" else "yellow"))
        ImageDraw.Draw(blk).rounded_rectangle([0, 0, blk.width - 1, blk.height - 1], radius=(34 if style == "pill" else 10), fill=bg)
    for i in lines: blk.alpha_composite(i, ((blk.width - i.width) // 2, y)); y += i.height
    a = blk.split()[3].point(lambda v: int(v * 0.7))
    shadow = Image.new("RGBA", blk.size, (0, 0, 0, 255)); shadow.putalpha(a); shadow = shadow.filter(ImageFilter.GaussianBlur(7))
    o = Image.new("RGBA", (blk.width + 20, blk.height + 20), (0, 0, 0, 0)); o.alpha_composite(shadow, (8, 12)); o.alpha_composite(blk, (0, 0))
    if o.width > W - 60: r = (W - 60) / o.width; o = o.resize((W - 60, int(o.height * r)), Image.LANCZOS)
    return o

# ---------- sfx ----------
def sfx_wav(kind, path):
    src = {"pop": "sine=f=900:d=0.09", "ding": "sine=f=1320:d=0.45", "buzz": "sine=f=150:d=0.38",
           "boom": "sine=f=60:d=0.5", "whoosh": "anoisesrc=d=0.38:c=pink:a=0.6"}[kind]
    af = {"pop": "afade=t=out:st=0.0:d=0.09,volume=0.6", "ding": "afade=t=out:st=0.05:d=0.4,volume=0.45",
          "buzz": "aeval=sgn(val(0))*0.35,afade=t=out:st=0.25:d=0.13", "boom": "afade=t=out:st=0.05:d=0.45,volume=1.2",
          "whoosh": "bandpass=f=1800:w=1600,afade=t=in:d=0.18,afade=t=out:st=0.18:d=0.2,volume=0.9"}[kind]
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-af", af, "-ar", "44100", "-ac", "2", path])

def main(spec_path):
    S = json.load(open(spec_path)); work = S["work"]; os.makedirs(work, exist_ok=True)
    segs = S["segments"]; built = [build_segment(i, sg, work) for i, sg in enumerate(segs)]
    starts = np.cumsum([0] + [b[2] for b in built]); total = float(starts[-1])
    lst = f"{work}/v.txt"; open(lst, "w").write("".join(f"file '{b[0]}'\n" for b in built))
    base = f"{work}/base.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", base])
    alst = f"{work}/a.txt"; open(alst, "w").write("".join(f"file '{b[1]}'\n" for b in built))
    awav = f"{work}/base.wav"; sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", alst, awav])
    covers = []
    for i, sg in enumerate(segs):
        cv = sg.get("cover")
        if not cv: continue
        bands = cv if isinstance(cv[0], (list, tuple)) else [cv]
        for bnd in bands: covers.append((starts[i], starts[i + 1], bnd))
    cards = S.get("cards", []); cache = {}
    # pip frames
    pips = []
    for k, p in enumerate(S.get("pips", [])):
        pdir = f"{work}/pip{k}"; os.makedirs(pdir, exist_ok=True)
        dur = p["end"] - p["start"]; sp = p.get("speed", 1.0)
        crop = p.get("crop"); cf = f"crop={crop[2]-crop[0]}:{crop[3]-crop[1]}:{crop[0]}:{crop[1]}," if crop else ""
        sh(["ffmpeg", "-v", "error", "-y", "-ss", str(p["src_start"]), "-t", str(dur * sp + 0.1), "-i", p["src"],
            "-vf", f"{cf}setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={p['w']}:-2", f"{pdir}/%04d.png"])
        frames = sorted(os.listdir(pdir)); pips.append((p, pdir, frames))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    vid = f"{work}/ov.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    n = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = n / FPS; n += 1
        fr = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)).convert("RGBA")
        for a, b, (y0, y1) in covers:
            if a <= t < b:
                st = fr.crop((0, y0, W, y1)).filter(ImageFilter.GaussianBlur(30))
                st.alpha_composite(Image.new("RGBA", st.size, (8, 14, 30, 120)))
                m = Image.new("L", st.size, 0); md = ImageDraw.Draw(m)
                for yy in range(st.height):
                    e = min(yy, st.height - 1 - yy); md.line([(0, yy), (W, yy)], fill=int(255 * min(1, e / 50)))
                fr.paste(st, (0, y0), m)
        for p, pdir, frames in pips:
            if p["start"] <= t < p["end"] and frames:
                idx = min(len(frames) - 1, int((t - p["start"]) * FPS))
                im = Image.open(f"{pdir}/{frames[idx]}").convert("RGBA")
                bw = 8; box = Image.new("RGBA", (im.width + 2 * bw, im.height + 2 * bw), COL.get(p.get("border", "white")))
                box.alpha_composite(im, (bw, bw)); fr.alpha_composite(box, (int(p["x"]), int(p["y"])))
        for k, c in enumerate(cards):
            if not (c["start"] <= t < c["end"]): continue
            age = t - c["start"]
            pop = 1.0 if (not c.get("pop", True) or age > 0.15) else 0.8 + 0.2 * (age / 0.15) + 0.07 * math.sin(age / 0.15 * math.pi)
            key = (k, round(pop, 2))
            if key not in cache: cache[key] = card_img(c, pop)
            im = cache[key]; cx = c.get("x") or W // 2
            fr.alpha_composite(im, (int(cx - im.width / 2), int(c["y"] - im.height / 2)))
        enc.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    # sfx mix
    inputs = ["-i", awav]; fc = []; labels = ["[0:a]"]
    for k, s in enumerate(S.get("sfx", [])):
        p = f"{work}/sfx{k}.wav"; sfx_wav(s["type"], p); inputs += ["-i", p]
        d = int(s["t"] * 1000); fc.append(f"[{k+1}:a]adelay={d}|{d},volume={s.get('vol', 1.0)}[s{k}]"); labels.append(f"[s{k}]")
    fc.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first[mix]")
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-i", vid, "-filter_complex", ";".join(fc),
        "-map", f"{len(labels)}:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", S["out"]])
    print(f"done {S['out']} ({total:.2f}s) segment starts: {[round(float(x), 2) for x in starts]}")

if __name__ == "__main__":
    main(sys.argv[1])
