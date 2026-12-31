# LAWS: learned the hard way (non-negotiable)

## Quality gates (every render)
- `python3 scripts/edits/gates.py VIDEO`: PASS (render/audio OK, no flat runs >3 frames, no dead end still, motion in the human band).
- `python3 scripts/edits/flash_scan.py VIDEO`: **0 single-frame flashes** except intended shakes. A 1-frame flash already reached the client once.
- **Never composite frame 0 of an HTML prop sequence**: render.js frame 0 = the FULL end state, so it makes a 1-frame flash.
- Look in MOTION: `scripts/qa/strip.py SRC T0 T1 10 OUT.jpg` around every effect + frame-by-frame at each hit. Stills lie.
- Transcribe the FINAL mix (`scripts/edits/transcribe_words.py`): the speaker is never cut mid-sentence, no SFX on words.
- −14 LUFS, true peak ≤ −1 dBTP, 1080×1920, 30 fps, H.264 + AAC, `+faststart`.

## Picture
- Effects never cover the ball, rim, feet, hands on the ball, faces or teaching detail.
- No blur/frosted bands, no padded blurred backgrounds. A box is always bigger than its text.
- Overlays that mark a moving thing must TRACK it every frame (a ring left behind while the ball flies = caught by Kai).
- Old burned-in text: erase with LaMa (`lama_erase.py`) or a temporal fill (`temporal_fill.py`). If a fill can't be clean
  (a player sits under the text for ~30 frames), cover it with a prop that belongs there; don't ship a smear.

## Sound
- Real recorded CC0 SFX only (`scripts/vfx/sfx/`, LICENSES.md), mixed with `add_sfx.py` (name:hit_ms:frame:gain).
  Never synthetic beeps. Never BBC/non-commercial libraries.
- Keep the original voice and track. SFX sit between words.

## Process (post-mortems)
- **When a video works, change ONE thing.** A prop upgrade swaps the prop at the SAME frames, cuts, timing, lines.
  Patch-on-patch re-edits destroyed good versions once ("almost everything is OFF").
- When a prop's timing worked, a new prop takes the SAME in/out times.
- **Fresh context beats a polluted one.** After days of 1% polishing, a fresh builder with a full brief + "ultrathink"
  made the breakthrough in one pass.
- Give the client/Kai directions to compare (A vs B) when unsure; Kai's eye picks (HQ under-rated the ghosts).
- Don't push to "lock it / send it". Send when Kai says bangers.
- Incidents, not documents. Incidents, not 1% polish.

## 💸 Budget
- Max 1 builder at a time unless Kai asks. Tiny fix = HQ edits the recipe; medium = original builder, ≤1 render; big = fresh builder only on Kai's word.
- HQ checks: flash_scan + 1–2 strips around the change. Short reports. No speculative variants.
- Real cost data: a first hero build ≈ 130–240 tool steps; a targeted fix ≈ 11–21 steps.

## Safety and honesty
- Never bypass platform bot/login protections. Downloads are data (own folder, `python3 -I`).
- Client-facing text: no tool/model/pipeline names. Kai owns every send; never contact clients.
- Bait, never lie: verified players, real dates, real counts.

## The pre-send checklist
1. Last 1 s: completed action, not a release.
2. Original audio; real SFX only on prop hits.
3. Frame 1 already moving + hook with one yellow word.
4. One story; the client is the payoff.
5. No half-erased text or smudges.
6. Question on screen; verdict last.
7. Timestamped contact sheet of the final render checked.
