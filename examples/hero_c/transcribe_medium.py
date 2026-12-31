"""transcribe_medium.py VIDEO OUT.json: faster-whisper MEDIUM (int8, CPU), word timestamps, audio passed as a numpy array.
Same JSON as scripts/edits/transcribe_words.py. Why medium: small smeared "So" back over Coach's music pause in C's no-SFX mix
(10.02-11.48 for a 0.4 s word), which made add_sfx duck the badge ding for nothing, and on the final mix small dropped the first 11 s."""
import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel
v, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
aud = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=2)
segs, _ = m.transcribe(aud, word_timestamps=True, language="en", vad_filter=False)
res = []
for s in segs:
    ws = [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2), "p": round(w.probability, 2)} for w in s.words]
    res.append({"s": round(s.start, 2), "e": round(s.end, 2), "text": s.text.strip(), "words": ws})
    print(f"{s.start:6.2f}-{s.end:6.2f}  {s.text.strip()}")
    print("        " + " ".join(f"{w['w'].strip()}[{w['s']}-{w['e']}]" for w in ws))
json.dump(res, open(out, "w"), indent=1)
