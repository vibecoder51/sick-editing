# PIPELINE: from raw clip to finished short

## 0. Ingest
- Put footage in a project folder OUTSIDE the repo (footage is never committed). Extract frames: `ffmpeg -i clip.mp4 frames/%05d.png`.
- Audio: keep the original mix as a WAV.

## 1. Understand the clip
- Words with timestamps: `scripts/edits/transcribe_words.py` (faster-whisper, numpy input).
- Beats/downbeats for cuts: `scripts/edits/beats.py`.
- Contact sheets/x-rays to find the moments: `scripts/sheet.py`, `scripts/xray.py`, `scripts/pose_scan.py`.
- Write the EVENT LIST by hand first (contact frame, foot plants, jump apex, fall, swish, key words). Automate later.

## 2. Clean
- Burned-in text: `lama_erase.py` (LaMa, CPU), `temporal_fill.py` (moving camera: borrow real background from
  neighbour frames, ORB+RANSAC homography, per-pixel median), `pill_unblend_erase.py` (translucent pills), `delabel.py`.

## 3. Track (the "made from the footage" layer)
- Players: `sam_track.py` (SAM 2 tiny, click a player → per-frame masks). Masks let effects go BEHIND players and power
  glows, outlines, ghosts and chalk.
- Floor: `court_lock.py` → per-frame homography to a reference frame (players masked, ECC re-anchored). ±1 px on
  broadcast replays. Check the error before trusting it on handheld footage.
- Simple floor-pinned props: `floor_track.py`. Pinned HTML props: `props_v2/pin_track.py`.

## 4. Design the beats (FORMULA.md)
- One universe. A beat sheet: time → effect → its cause in the footage → its SFX. Chain the beats.

## 5. Build the layers
- Floor layer: `scripts/vfx/floor_fx.py` (FloorLayer, tape_decal, chalk_outline from a real mask, plant() cones,
  ghost() freezes through the floor plane).
- Ink joke objects: `examples/hero_b/ink_kit.py` (BoneBar, SheriffBadge, Chalk, ink_tag, ink look).
- Anime/game force: `scripts/vfx/sakuga_v2/effects.py` (pin_code, rate_this, step_counter, damage_bar, speedometer,
  defender_brain, ground_slam, sneaker_smoke), manga impact frames (see hero_b/hero_l renderers).
- Inked SFX words: `scripts/vfx/lettering.py`. Ink prop PNGs: `assets/props_ink/` (+ `props_v3/cutout.py` for new GPT art).
- HTML/GSAP props: `scripts/vfx/props_v2/render.js` → `prop_layer.PropSeq` (never frame 0).
- Motion feel: `scripts/edits/eases.py` (12 measured pro eases).

## 6. Render
- A renderer is one Python file: loop over output frames, compose footage + masks + layers in numpy/PIL, pipe raw
  frames to ffmpeg (libx264, AAC, +faststart). Support `--still t1,t2` previews and `--out X.mp4`.
  Template: `examples/hero_b/harden_b_render.py` + `make_final.sh` (render → SFX → checks → 720p + poster).
- Iterate on stills; max 3–4 full renders.

## 7. Sound
- `scripts/edits/add_sfx.py VIDEO OUT name:hit_ms:frame:gain_dB …` (audio-only pass, picture copied, −14 LUFS).
  Hit points per file: `scripts/vfx/sfx/README.md`.

## 8. Check (LAWS.md)
- gates.py, flash_scan.py, 10 fps strips around each effect (`scripts/qa/strip.py`), final-mix transcript, loudness.

## 9. Review
- Publish 720p versions to the reels app (`tools/reels/index.html` + `videos.json`): vertical feed, scrubber,
  ‹1f / 1f› steps, ½× speed, ⏱+ stamps the time into the note, Keep/Fix/Kill. Notes drive the next fix list.
- Fix by size (CLAUDE.md budget rules).
