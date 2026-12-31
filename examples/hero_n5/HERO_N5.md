# HERO N5: "Don't be him" = BALL STUCK → the RESCUE LADDER (hero-B formula)

**Files:** `dontbehim_N5.mp4` (1080×1920, 30 fps, faststart) · `dontbehim_N5_720.mp4` (≤ 3.3 MB, faststart) · `dontbehim_N5_poster.jpg`.
**Code (no git; HQ commits):** `/path/to/work/heroN5/code/`: `n5_render.py` (the edit) · `n5_kit.py` (this video's ink objects) ·
`ink_kit.py` (hero B's kit, copied unchanged) · `cam.py` + `measure_hook.py` (broadcast camera lock: chained background-only similarity transforms, so the
ghosts stick to the arena while the camera pans and tilts) · `measure_coach.py` (Coach's body box per frame, for prop placement) · `sfx_hits.py` (the SFX list,
computed from the renderer's own event times) · `add_sfx_n5.py` (copy of add_sfx.py that can cut a real recording short with a fade) · `fw_words.py` (two-window
faster-whisper on the final mix) · `sfx_words.py` · `make_final.sh` (render → SFX → checks → transcript → 720p → poster) · `check.sh` · `strip.py`.

## What the footage really shows (checked frame by frame)
The self-lob does not come off the glass. He tosses it so high that it sails over the backboard and **lodges on top of it, beside the shot clock**
(it sits there from src f291 to f389 while the broadcast camera tilts up to it). He jumps, grabs an **empty rim** and hangs. Then the cut: he stares into
his cupped hands, and the booth says *"And when you lose it, you look at your hands as if they did you wrong."* That stuck ball is the incident.

## The one idea
**The NBA part is the emergency. Coach's part is the rescue. RESCUED closes it on his make.**
The ball is stuck on the roof (everyone has lost a ball on a roof) → the hook says what he needed: **a LADDER** → Coach's own 3-rung layup ladder
(Beginner → FIBA → NBA) builds it, one rung per real finish → the ball drops through his net → **RESCUED ✓**.
- **Game UI → ink joke objects:** the *level-progress bar* became an inked red **rescue ladder** whose rungs are his levels, with the stuck ball on top as
  the goal (it sweats until his make, then gets a green check). The game's *empty inventory slot* became a dashed ball outline in Reed's empty palms.
- **Motif:** the ball. It flies (ghosts 1·2·3) → gets stuck (HELP!) → is missing from his hands (empty slot) → sits on top of Coach's ladder → drops through
  Coach's net.
- **Ghost device (Kai's new love), wrong vs right:** the blooper gets real ghost copies of the ball at 1·2·3 on its way up and over (camera-locked
  chronophotography). The fix gets the ladder's 1·2·3 rungs, each filled by Coach's real finish, while his own burned labels count his steps.

## Beat sheet (final render 3: time → effect → its cause in the footage → real CC0 SFX, frame-locked)
| t (s) | effect | cause in the footage | SFX |
|---|---|---|---|
| 0.07 | hook **"He needed a / LADDER."** (v6 type, LADDER yellow, top-left, never touches the ball) | Reed dribbling up the floor on the break, real speed | broadcast crowd |
| 1.60 | speed ramp 100 → 45 % | the self-lob leaves his hands (src f150) | whoosh_1 −12 (f50) |
| 1.76 / 2.35 / 2.98 | **ghost balls 1 · 2 · 3** peel off the real ball (real ball pixels, yellow ink ring, inked number tag, white pop on birth) + dotted flight trail, all locked to the arena through the broadcast pan | the ball just out of his fingers (f154) / passing the rim (f171) / at the board's top corner (f188) | none: the booth is saying "when you lose it" |
| 3.64 | **manga impact**: 3 held B/W frames (inverted → stark → stark + punch), speed lines on his hands, then a damped shake | his hands hit the EMPTY rim (f206) | paper_slap_3 −2, cut to 320 ms (f109) |
| 4.04 | inked **"?"** right of his hands, locked to the scene | he hangs on a rim with no ball | — |
| 4.2–5.4 | ghosts + trail slide down and fade as the camera tilts up | the broadcast camera goes looking for the ball | — |
| 5.41 | **freeze** on f306 (the ball lodged by the shot clock + the empty rim in one frame), slow push anchored on the ball, **red pulsing ring** on the ball | the ball is stuck on top of the backboard | — |
| 5.58 | **HELP!** speech bubble pops from the ball (long comic tail; sits on the arena sign so the frozen clock 1:27 / 21 stays readable) | stuck ball = cat-in-a-tree | notif_pop_1 −4 (f167), before the booth's "did you wrong" (5.82) |
| 5.93 / 6.15 | two inked sweat drops fly off it | — | — |
| 6.71 | hard cut to his reaction: staring into his cupped hands | lands 0.1 s after the booth's "...as if they did you wrong." | crowd |
| 6.87 | **EMPTY SLOT**: a dashed ball outline with dashed seams draws itself into his palms (tracked to his wrists) | his empty cupped hands | chalk_scratch_2 −6 (f210) |
| 7.93 | whip → Coach, "Beginner" (the slot and the ladder travel with the whip) | — | whoosh_1 −12, cut to 320 ms (f237) |
| 8.01 → 8.15 | the inked **RESCUE LADDER** drops in on the right edge (rails x 905–1062; Coach stays left of x 870 in every frame) | the hook's word, paid off | clamp_clack_1 −5, ring cut at 240 ms (f245), ends before his first word (8.43) |
| 10.13 | rung **BEGINNER** flashes white → yellow, ink ticks | his first finish (his f66) | clamp_clack_3 −8, cut to 330 ms (f304), between "two" and "Dribble" |
| 12.67 | rung **FIBA** | his FIBA finish (f142) | clamp_clack_3 −8 (f380) |
| 15.87 | rung **NBA**: ladder complete | his NBA release (f238) | clamp_clack_3 −8 (f476), after his last "two" (15.73) |
| 16.53 | the ladder's top ball stops sweating, green check | his ball drops into the net (f258) | — |
| 16.67 | **RESCUED ✓** stamp drops in top-right at full size, squash + damped shake | the ball is through the net (f262; by then the rim has drifted to x ≤ 618, measured, so the stamp never touches it) | stamp_thud_2 +1 (f500) |
| 16.73–17.10 | hold on f264 with a slow creep: the ball below the net (completed action) | — | stamp tail |

**Checks on the final file:** gates.py **PASS** · flash_scan (every frame): **0 flashes** (the 3 impact frames are by design and not flagged) · **−14.0 LUFS, true peak −3.1 dBTP** ·
1080×1920, 30 fps, 17.10 s, faststart · 720p 3.17 MB (two-pass), faststart · MOTION mean 15.0 (above the 4.4–9.8 band because of the source cameras: broadcast pan + Coach's handheld swing; earlier N5 drafts were 12–13).
**Final-mix transcript** (faster-whisper small, numpy input, two windows): booth 1.40–6.60 "And when you lose it, you look at your hands as if they did you wrong." (whole; his next sentence
"I will say…" never starts) · Coach 7.93–15.73 "Dribble, pick up one, two." ×3, complete, video ends 17.10. No SFX touches his words: the first mix had a ringing clank + an airy whoosh trailing into
"Dribble" (whisper heard "Triple"), so `add_sfx_n5.py` cuts those real recordings short with a 50 ms fade and guards words with each sound's real length.

## Caption
He tried a self-lob. The backboard kept the ball. 🪜 Which rung are you on: Beginner, FIBA or NBA?

## Pinned comment
Rescue report 🪜 Rung 1: Beginner. Rung 2: FIBA. Rung 3: NBA. Ball: rescued ✅ For the friend who tries a self-lob on every fast break.

## Deliberately left out (and why)
- **Ghosts of Coach's own steps:** his clip is handheld and the camera follows him, so his pick-up, 1 and 2 land in the same screen spot and three copies would
  stack into one blob (hero A hit the same wall). His own burned labels already number his steps, so the ladder rungs carry the "right 1·2·3".
- **A drawn arc from the board corner to the stuck spot:** the ball's path is off-screen there (f198–f284) and unmeasured. Drawing it would be invented.
- **Siren / shutter SFX:** the booth talks from 1.4 to 6.6 s. A siren would sit on "did you wrong" and shutters on "when you lose it". The visuals carry the ghost births.
- **Any text in Coach's part:** his own header (Beginner / FIBA / NBA, "3 4 5 steps") and labels already speak. A bridge line would collide with his header.
- **Spotlight dimming on the freeze:** hero A removed it as dark/blurry. The freeze stays bright; only the red ring isolates the ball.
- **The player's name:** "REED 7" is on his jersey, so I print no name and claim nothing about him. The joke is the play (HELP! comes from the ball).
- **Coach's delabeled `lad/src` frames** (grey LaMa smudges where his labels were): I used the original video, so his own labels stay crisp.

## Weak spots / for HQ to judge
- **Soft picture on the NBA side:** the hook is a 1080p compilation cropped to 9:16 (1.78× upscale), and the stuck-ball freeze adds a 6.5 % push. A cleaner source of the play would sharpen it (the hook is a placeholder anyway).
- **Ghost balls are small** (the ball is ~70 px on screen). They read as a 1·2·3 flight path, but they hit less hard than body ghosts. The dotted trail is subtle.
- **The ladder is a side HUD** (~160 px wide). At phone size it reads as "red ladder, yellow rungs filling"; the rung words are pause-detail size. If Kai wants it louder, scale it, but Coach uses everything left of x 870.
- **Coach's part is his whole 8.8 s ladder video.** Between rung fills (2.5–3.2 s) only his own labels move. That keeps the teaching clean, but the payoff runs longer than Harden's.
- **The booth talks over the ghosts and the impact.** I kept the real shot order (hang → camera finds the ball → hands), so "look at your hands" plays over the soar and the hands shot lands 0.1 s after "wrong".
- **Source strobes** (arena photo flashes at src f173/203/238/239) are blended from neighbours; those frames are slightly soft.
- **"He needed a LADDER." sits 50–80 px from the ball** while he holds it overhead (0.9–1.5 s). It never touches, but it is close.
- **Name:** none printed ("REED 7" is on his jersey). The HELP bubble covers the arena's sponsor sign on purpose; the shot clock stays visible.
