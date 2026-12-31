# HERO B: Harden "ankle crime scene", screen-space VFX lab direction

**Files:** `harden_B.mp4` (1080×1920, 30 fps, 17.50 s, faststart), `harden_B_720.mp4` (3.12 MB, faststart), `harden_B_poster.jpg` (6.95 s).
**Checks on the final file:** gates.py PASS · flash_scan: 0 single-frame flashes (every frame) · −14.0 LUFS, true peak −3.9 dBTP ·
final mix transcribed (faster-whisper small, numpy input): Coach's speech is complete ("…lose a shoe?" ends 16.70, video ends 17.50), and no SFX sits inside his words.
**Code (no git):** `/path/to/work/heroB/code/`. `harden_b_render.py` (copy of v6 `y5_render.py`, edited) · `ink_kit.py` (BoneBar, SheriffBadge, Chalk, ink_tag, ink look) ·
`make_freeze_mask.py` (1-frame person mask, mediapipe, no SAM 2) · `make_final.sh` (render → SFX → checks → 720/poster) · `check.sh` · `strip.py` · `env.sh`.

## The one idea
**The NBA part is the crime. Coach's part is the badge he earns. CASE CLOSED ends it.** It all uses one ink language (thick wobbly black brush, flat yellow/cream/red/black, one soft shadow).
One motif links the game layer to the police layer: **the bone.** Johnson's ANKLES bar is a cartoon bone that snaps. Coach's badge is an inked **sheriff star** (a police badge that unlocks like a game badge), and its emblem is the snapped bone.

## Beat sheet (time → effect → cause in the footage → real CC0 SFX)
| t (s) | effect | cause in the footage | SFX |
|---|---|---|---|
| 0.07 | hook "His ankles filed / a police report." (v6 line, v6 type) | live wide, real speed, punched in 1.16→1.26 so the players read | broadcast crowd |
| 1.60 | **sneaker smoke** (sakuga ink puffs) left behind on the floor | Harden's lead-foot plant as he explodes past Johnson | whoosh_1 −13 |
| 3.10 | cut to the **close baseline replay** (bright; JOHNSON 33 readable) | — | commentary "Down goes Johnson" |
| 3.22 | **ANKLES bone-bar** drops in above Johnson's head (100 %), tracked to his head | — | — |
| 3.60 | **manga impact**: 3 held B/W frames (inverted → stark → stark+punch), speed lines on his ankles; bar flashes white, **100→55 %**, crack | the contact: ball crosses, Johnson's ankle rolls (f407) | paper_slap_3 (sharp crack) 0 |
| 3.97 | bar **55→15 %** (red chip drains, fighting-game style), crack 2 | his knee buckles (f409), slow-mo 25 % | — |
| 4.23 | bar **0 %** | his hand goes to the floor (f411) | — |
| 4.35 | the bone **SNAPS** (halves hinge, ink ticks, fade) → freeze | 0 % | paper_slap_3 −5, crowd_ooh_2 −8 (after "Johnson") |
| 4.50 / 4.62 | crime **tape** top + bottom (Kai's clipboard timing) | the crime | tape_rip_1 −5 / −6 |
| 4.90 | **chalk outline** draws round Johnson (from his real f412 silhouette, screen space) | body going down | chalk_scratch_2 −3 |
| 5.55 | **cone 1** drops beside his ankle | the evidence | box_thump_1 −2 |
| 6.25 | **WITNESS** tag swings onto the ref's shoulder | the ref is standing right there | — (commentator talking) |
| 6.82 | **CASE OPEN** slams | commentator: "too much SAUCE" | stamp_thud_2 +1 |
| 7.73 | whip → Coach "Cross it with / THREE STEPS." (v6) | his voice | — |
| 8.88 | **ground slam** (sakuga ink smoke crater + cubes + rays), composited **behind Simon** with his own SAM 2 mask | Simon's hips hit the floor (take A f43–44) | none: Coach is saying "steps" |
| 9.32 | freeze + yellow isolation glow on Simon (v6 signature) | — | real NBA crowd roar (v6 insert, now 0.8 s) |
| 9.38 | **BADGE UNLOCKED · ANKLE ASSASSIN**: inked sheriff star crashes in, ink ticks, shine; fine print "REQUIREMENT: CROSS IT WITH 3 STEPS" | Coach drops Simon (the badge is Coach's) | elevator_ding_2 (real bell) −3, between his words |
| 10.73 | whip → his lesson: his own 1·2·3 / Pap labels, his voice, **no VFX** | teaching detail stays clean | — |
| 14.4 | his replay in slow-mo; "did someone lose a SHOE?" (his words) | — | — |
| 16.38 | the **tape returns** (top band only; feet stay clear): callback, repeat offense | Simon hits the floor again | — (inside "shoe?") |
| 16.71 | **CASE CLOSED** slams | lands as "shoe?" ends | stamp_thud_2 +1 (16.73, after his word) |
| 17.50 | end: Simon on the floor, Coach dribbling away (completed action) | — | — |

## What changed vs v6, and why
- **Freeze moved** from the dark, far overhead (Johnson half off the right edge) to the bright, close baseline replay f412. Johnson is large and lit, and the commentator's "Johnson" is printed on his jersey. Harden stands composed with the ball, so he reads as the suspect. The freeze zoom is anchored at Johnson so he never slides further out. His back still touches the right edge: no source angle shows him fully in frame (I checked the overhead, the baseline and the sideline replays).
- **Beats are chained, not stacked:** impact → drain → snap → tape → chalk → cone → witness → stamp, one every 0.15–0.7 s. In v6, five things landed together.
- **The Simon freeze is 0.3 s longer** (v6 NBA-crowd insert 0.5 → 0.8 s, inside his music-only pause), so the badge gets about 1.1 s to read. Every later beat shifts by +0.3 s. Total length is 17.5 s (v6 was 17.2 s).
- **Two v6 base bugs fixed:** (1) the end slow-mo blended source f54, so Coach's 😱🥵 stickers ghosted into the last frames (now clamped at f53). (2) The whip into the lesson flashed 2–3 indoor frames (f66–73) before the outdoor shot (now it holds the first outdoor frame under the whip).
- Shakes are a smooth damped ~6 Hz (warpAffine, reflected edges) instead of v6's per-frame `np.roll`. The roll wrapped the image edges and tripped flash_scan on CASE OPEN.

## How B answers "template" (GPT's critique)
- The **damage bar isn't a bar**. It's a cartoon bone in our ink, labelled ANKLES. It drains only on Johnson's real stumble frames and its end state is the joke: the ankle literally snaps. No battery, no glossy track.
- The **badge isn't a 2K/achievement card**. It's an inked sheriff star (police world) that unlocks (game world). Its emblem is the bone from the bar, and its fine print is Coach's own line. No emoji medal, no tier chip, no 2K/EA/GTA marks or fonts.
- The **VFX-lab pieces** (impact frame, sakuga ink smoke and slam) are tied to the footage. The slam bursts from behind Simon's real silhouette, the smoke stays on the floor where Harden planted, and the impact lands on the contact frame.

## Caption
Unfortunately, there has been another incident. 🚨
(alt: "Two victims. One method. Case closed. 🚨")

## Pinned comment
Evidence: 3 steps, pop pop pop. Witness: the ref. Next victim: the guy at your gym who reaches on every crossover. 🚨

## Deliberately left out (and why)
- **The overhead replay and the yellow feet ellipses:** a second replay angle plus ellipses made v6 busy and dark. One close replay carries the stumble.
- **SFX on the ground slam and on the end tape:** both land inside Coach's words ("steps", "shoe?"). The slam is silent. The real NBA crowd roar starts on the freeze 0.4 s later.
- **Onomatopoeia words (CRACK!, TIMBER!):** the snapping bone and the slam already say it, and Kai's rule is one word on screen at a time. "THREE STEPS." is on screen during the slam.
- **Cone 2 / SHOE tag at the end:** the shoe enters late, at the very end of the slow-mo, and a marker after CASE CLOSED would play the evidence in the wrong order. The end keeps v6's liked "SHOE?" + CASE CLOSED and only adds the tape callback.
- **The sakuga fx-flash starburst:** a red/grey comic explosion, exactly what GPT's critique calls template. The B/W impact frame does the job.
- **Floor tracking, court-locked graphics, ghost freezes:** that is Builder A's direction. B is screen space only (the chalk is a 2D comic outline from one frame's mask, not court-locked).

## Weak spots / for HQ to judge
- **WITNESS on the ref is a new joke** (my addition, to fill a dead second in the freeze). It's in the crime-scene universe and reads in one word. If it's one joke too many, set `T_WIT` past `T_OUT` in `harden_b_render.py`.
- **The impact frames are 3 frames of hard B/W by design.** flash_scan does not flag them, but they are the intended "flash".
- The 25 % slow-mo of the stumble is optical-flow interpolated. Johnson's legs ghost slightly on 3.8–4.2 s (broadcast motion blur).
- The smoke puff in the wide is small and cartoony (sakuga ink style, with little swirl faces). It's a minor beat.
- Faint flow-warp lines around Simon's arm at about 16.0–16.2 s are inherited from v6's end slow-mo (same frames in y5).
- Johnson's back is still cut by the right frame edge at the freeze (source limit, see above). The chalk stops at the edge.
- The badge name "Ankle Assassin" is a real 2K badge *name* (Kai loved it). The design is entirely ours.
