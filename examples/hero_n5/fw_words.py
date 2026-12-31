"""fw_words.py VIDEO OUT.json --split T [--model small]: faster-whisper word timestamps on the FINAL mix, transcribed in two
windows ([0,T] = broadcast, [T,end] = Coach) and merged on one clock. Why: on the whole mix, whisper returned the booth's
sentence and then nothing for Coach's part (it treated his voice-over + music as no speech after the long first segment).
Audio is passed as a numpy array (this container's PyAV breaks faster-whisper's decode_audio). Same JSON format as
scripts/edits/transcribe_words.py, so add_sfx.py --words reads it."""
import sys, json, subprocess, tempfile, os, wave
import numpy as np
from faster_whisper import WhisperModel
v, out = sys.argv[1], sys.argv[2]
split = float(sys.argv[sys.argv.index("--split") + 1])
name = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "small"
wav = tempfile.mktemp(suffix=".wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-ac", "1", "-ar", "16000", wav], check=True)
with wave.open(wav) as w: aud = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
os.remove(wav)
m = WhisperModel(name, device="cpu", compute_type="int8")
res = []
for a, b in ((0.0, split), (split, len(aud) / 16000)):
    segs, _ = m.transcribe(aud[int(a * 16000):int(b * 16000)], word_timestamps=True, language="en", vad_filter=False)
    for s in segs:
        ws = [{"w": x.word, "s": round(x.start + a, 2), "e": round(x.end + a, 2), "p": round(x.probability, 2)} for x in s.words]
        res.append({"s": round(s.start + a, 2), "e": round(s.end + a, 2), "text": s.text.strip(), "words": ws})
        print(f"{s.start + a:6.2f}-{s.end + a:6.2f}  {s.text.strip()}")
        print("        " + " ".join(f"{x['w'].strip()}[{x['s']}-{x['e']}]" for x in ws))
json.dump(res, open(out, "w"), indent=1)
