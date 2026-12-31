"""Prove "Coach is never cut mid-sentence": transcribe the FINAL mix (faster-whisper medium, int8, word timestamps).
Usage: transcribe_words.py video.mp4 out.json   (prints segments + per-word times)
Audio is passed as a numpy array: this container's PyAV is too old for faster-whisper's decode_audio (metadata_errors).
small mishears short phrases ("did someone lose a shoe" -> "that someone loses shoes"); before quoting speech on screen,
cross-check that phrase with WhisperModel("medium")."""
import sys, json, subprocess, os, tempfile
from faster_whisper import WhisperModel
v, out = sys.argv[1], sys.argv[2]
wav = tempfile.mktemp(suffix=".wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-ac", "1", "-ar", "16000", wav], check=True)
m = WhisperModel("medium", device="cpu", compute_type="int8")
import wave, numpy as np
with wave.open(wav) as w: aud = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(aud, word_timestamps=True, language="en", vad_filter=False)
res = []
for s in segs:
    ws = [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2), "p": round(w.probability, 2)} for w in s.words]
    res.append({"s": round(s.start, 2), "e": round(s.end, 2), "text": s.text.strip(), "words": ws})
    print(f"{s.start:6.2f}-{s.end:6.2f}  {s.text.strip()}")
    print("        " + " ".join(f"{w['w'].strip()}[{w['s']}-{w['e']}]" for w in ws))
json.dump(res, open(out, "w"), indent=1); os.remove(wav)
