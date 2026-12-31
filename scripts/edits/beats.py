"""Beat + downbeat finder for a video's audio track (beat_this, CPU; librosa fallback).

Usage:
  python3 beats.py VIDEO [OUT.json] [--ckpt final0.ckpt] [--engine beat_this|librosa] [--dbn]

Writes (and prints) JSON: {video, engine, bpm, beat_s, first_beat, beats[], downbeats[], sec}
  bpm      = 60 / median inter-beat interval (robust to a missed/extra beat)
  beats    = beat times in seconds; downbeats = bar starts ("1" of each bar; beat_this only)

Setup (cloud container, CPU only):
  pip install --break-system-packages torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
  pip install --break-system-packages beat-this==1.1.0
  curl -L -o final0.ckpt https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt
  (or set BEAT_THIS_CKPT; default name "final0" downloads into ~/.cache/torch/hub on first use)
Audio is decoded with ffmpeg (no torchaudio/soundfile I/O needed).
"""
import argparse, json, os, subprocess, sys, time
import numpy as np

DEFAULT_CKPT = os.environ.get(
    "BEAT_THIS_CKPT", "/path/to/work/toolkit/dl_beat_this/final0.ckpt")


def load_audio(video, sr=22050):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64), sr


def run_beat_this(sig, sr, ckpt, dbn=False):
    import torch
    from beat_this.inference import Audio2Beats
    torch.set_num_threads(min(4, torch.get_num_threads()))
    a2b = Audio2Beats(checkpoint_path=ckpt if os.path.exists(ckpt) else "final0", device="cpu", dbn=dbn)
    beats, downbeats = a2b(sig, sr)
    return np.asarray(beats, float), np.asarray(downbeats, float)


def run_librosa(sig, sr):
    import librosa
    tempo, frames = librosa.beat.beat_track(y=sig.astype(np.float32), sr=sr, units="frames")
    return librosa.frames_to_time(frames, sr=sr), np.array([])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("out", nargs="?")
    ap.add_argument("--ckpt", default=DEFAULT_CKPT)
    ap.add_argument("--engine", default="beat_this", choices=["beat_this", "librosa"])
    ap.add_argument("--dbn", action="store_true", help="madmom DBN post-processing (needs madmom)")
    a = ap.parse_args()
    sig, sr = load_audio(a.video)
    T = time.time(); engine = a.engine
    try:
        beats, downs = run_beat_this(sig, sr, a.ckpt, a.dbn) if engine == "beat_this" else run_librosa(sig, sr)
    except Exception as e:
        print(f"[beats] {engine} failed ({e!r}); falling back to librosa", file=sys.stderr)
        engine = "librosa"; beats, downs = run_librosa(sig, sr)
    sec = time.time() - T
    ibi = float(np.median(np.diff(beats))) if len(beats) > 1 else float("nan")
    res = dict(video=a.video, engine=engine, bpm=round(60 / ibi, 2), beat_s=round(ibi, 4),
               first_beat=round(float(beats[0]), 3) if len(beats) else None,
               beats=[round(float(b), 3) for b in beats], downbeats=[round(float(b), 3) for b in downs],
               audio_s=round(len(sig) / sr, 2), sec=round(sec, 2))
    txt = json.dumps(res)
    if a.out:
        with open(a.out, "w") as f: f.write(txt)
    print(txt)


if __name__ == "__main__":
    main()
