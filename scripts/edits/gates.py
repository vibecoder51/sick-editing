"""Scripted quality gates for a rendered draft (adapted from motionmaxxing's look.py gates G0/G2/G3 + our craft laws).

Usage: python3 gates.py draft.mp4 [--expect 12.5]
Prints numbers; a FAIL is fixed, never argued.

G0  render exists: decodes, not blank, picture moves, length as planned, audio present and not silent.
G2  no empty frame: no run of > 3 consecutive near-identical frames OUTSIDE designed freezes (reported with times;
    a freeze must have a living element: Ken Burns creep / glow pulse -> it will not read as flat).
G3  end hold <= 1.4 s of perceptually still picture.
END our craft law: the last 1.0 s must contain the completed action -> printed as motion in the last 1.5 s
    (look at the sheet to confirm the ball is through the net / the defender is down).
MOTION band (a question, not a gate): mean frame-to-frame luma motion; human films median 6.8 (IQR 4.4-9.8).
"""
import json, subprocess, sys
import numpy as np


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height,r_frame_rate',
                          '-of', 'json', path], capture_output=True, text=True).stdout
    return json.loads(out)


def frames(path, w=90, h=160, fps=30):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={fps},scale={w}:{h},format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def audio_rms(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if a.size == 0:
        return None, None
    win = 800
    n = a.size // win
    r = np.sqrt((a[:n * win].reshape(n, win) ** 2).mean(1)) if n else np.array([0.0])
    return float(20 * np.log10(r.mean() + 1e-9)), float(20 * np.log10(r.max() + 1e-9))


def main():
    path = sys.argv[1]
    expect = float(sys.argv[sys.argv.index('--expect') + 1]) if '--expect' in sys.argv else None
    info = probe(path); fps = 30
    dur = float(info['format']['duration'])
    has_audio = any(s['codec_type'] == 'audio' for s in info['streams'])
    F = frames(path, fps=fps)
    diff = np.abs(np.diff(F, axis=0)).mean((1, 2)) if len(F) > 1 else np.array([0.0])
    still = diff < 0.35
    res = {}
    blank = float(F.std()) < 2
    res['G0'] = {'duration_s': round(dur, 2), 'frames': int(len(F)), 'blank': blank, 'moves': bool(diff.max() > 1),
                 'audio': has_audio}
    if has_audio:
        mean_db, peak_db = audio_rms(path)
        res['G0']['audio_mean_db'] = round(mean_db, 1); res['G0']['audio_peak_db'] = round(peak_db, 1)
        res['G0']['audio_silent'] = mean_db < -50
    g0 = (not blank) and diff.max() > 1 and has_audio and not res['G0'].get('audio_silent', True)
    if expect:
        res['G0']['expected_s'] = expect; g0 = g0 and abs(dur - expect) < 0.5
    res['G0']['pass'] = bool(g0)
    runs, start = [], None
    for i, s in enumerate(list(still) + [False]):
        if s and start is None:
            start = i
        if not s and start is not None:
            if i - start > 3:
                runs.append((round(start / fps, 2), round(i / fps, 2), i - start))
            start = None
    res['G2'] = {'flat_runs_gt3f': runs, 'pass': not any(r for r in runs if r[1] < dur - 0.05)}
    tail = 0
    for s in still[::-1]:
        if not s:
            break
        tail += 1
    res['G3'] = {'end_still_s': round(tail / fps, 2), 'pass': tail / fps <= 1.4}
    last = diff[-int(1.5 * fps):] if len(diff) > 45 else diff
    res['END'] = {'motion_last_1.5s': round(float(last.mean()), 2),
                  'note': 'confirm on the sheet: completed action (make / defender down) inside the last 1.0 s'}
    res['MOTION'] = {'mean': round(float(diff.mean()), 2), 'human_band': '4.4-9.8 (median 6.8)'}
    verdict = all(res[k]['pass'] for k in ('G0', 'G2', 'G3'))
    print(json.dumps(res, indent=1))
    print('GATES:', 'PASS' if verdict else 'FAIL')


if __name__ == '__main__':
    main()
