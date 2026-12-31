# HERO C: Harden "ankle crime scene" = B (the spine) + A's ghost 1·2·3 (the evidence)

**Files:** `harden_C.mp4` (1080×1920, 30 fps, 18.10 s, faststart) · `harden_C_720.mp4` (2.88 MB, faststart) · `harden_C_poster.jpg` (7.80 s: the evidence board).

**Checks on the final file:**
- gates.py PASS.
- flash_scan: 0 single-frame flashes, checked on every frame. B's 3 B/W impact frames and the 3-frame evidence-photo flashes are not flagged.
- −14.0 LUFS, true peak −3.7 dBTP.
- Faststart on both files.
- Final mix transcribed with faster-whisper **medium**, audio passed as a numpy array: "And down goes Johnson, too much sauce. / Cross him [it] with three steps. / So here's how it goes, one, two, three, but you got to go pop, pop, pop, and real quick, can you tell, did someone lose a shoe?" Coach is complete: "shoe?" ends at 17.46 and the video ends at 18.10.
- B's parts are unchanged: frame PSNR against harden_B is 45–108 dB at 0.5 / 1.7 / 3.4 / 4.0 / 4.4 / 9.0 / 10.2 / 12.5 / 15.0 / 17.5 s, with +0.6 s added after the whip.

Motion was checked with 10 fps strips of 4.2–8.7 and of the whole video. I also stepped frame by frame through the whip into the overhead, the birth of ghost 1, the CASE OPEN hit, exit and whip, and the ball during the ghost phase. 3 of 3 full renders used. The last SFX pass was audio-only, with the picture copied untouched.

**Code (no git):** `/path/to/work/heroC/code/`
- `harden_c_render.py`: B's renderer with A's overhead grafted in.
- `ink_kit.py`, `make_freeze_mask.py`, `check.sh`: copied from B.
- `occupancy.py`: finds where CASE OPEN can sit without touching a player, ghost, cone or chalk.
- `make_final.sh`: render → transcripts → SFX → checks → 720.
- `transcribe_medium.py`, `strip.py`, `geo.py`.

C ran its own SAM 2 track of Johnson for f340–345, because A's track starts at f346: `heroC/work/sam/jo_pre/` (IoU 0.92–0.95 against A at f346–347). Everything else is A's cache, used read-only: the court lock `hero/work/over_H.json` and the SAM tracks in `hero/sam/`.

## The one idea
B tells the crime (the snap) and the reward (the badge). C adds the **evidence**. Right after the bone snaps and the tape goes up, the same moment replays from above, pinned to the court. Johnson's collapse leaves three real afterimages, and each one gets an evidence cone where his foot or hand really was: **1 · 2 · 3**.

That count is the joke and the lesson at once. Johnson goes down in **three** steps, and the next thing on screen is Coach: "Cross it with **THREE STEPS.**", then his own 1·2·3 labels. The rhyme between the hook and the payoff (CREME §4) is now in the picture, not only in the words.

## Beat sheet (time → effect → cause in the footage → real CC0 SFX)
| t (s) | effect | cause | SFX |
|---|---|---|---|
| 0.07 | hook "His ankles filed / a police report." | live wide, real speed (B) | broadcast crowd |
| 1.60 | sneaker smoke | Harden's lead-foot plant (B) | whoosh_1 −13 |
| 3.10 | cut to the close baseline replay; at 3.22 the ANKLES bone bar drops in | (B) | booth "Down goes…" |
| 3.60 | manga impact, 3 held B/W frames; bar 100→55 % | the contact, f407 (B) | paper_slap_3 0 |
| 3.97 / 4.23 | bar 55→15 % → 0 % | knee buckles f409 / hand to the floor f411 (B) | — |
| 4.35 | the bone **SNAPS** → freeze, the world goes grey | 0 % (B) | paper_slap_3 −5, crowd_ooh_2 −8 |
| 4.50 / 4.62 | crime tape bands slide in | Kai's clipboard timing (B) | tape_rip_1 −5 / −6 |
| 4.81–5.17 | short whip to the **overhead replay**, court-locked; the same tape now lies ON the court | another angle of the same crime (C) | — |
| 5.29 | **ghost 1** peels off: a 3-frame evidence-photo flash on Johnson, then his pale afterimage stays | f346: right foot planted (A) | camera_shutter_1 −8 |
| 5.50 | **cone 1** drops beside that plant | f350: the foot has left it (A) | box_thump_1 −8 |
| 5.71 | **ghost 2**, the key one (warm, yellow edge) | f354: THE SLIP (A) | camera_shutter_1 −8 |
| 5.91 | **cone 2** | f358: where the right foot slid to (A) | box_thump_1 −8 |
| 6.11 | **ghost 3** | f362: knees buckle (A) | camera_shutter_1 −8 |
| 6.42 | freeze f368: **chalk** traced from his real silhouette | the board is complete (A) | chalk_scratch_2 −3 |
| 7.02 | **cone 3** | hand + left shoe hit the floor at f366 (A) | box_thump_1 −5 |
| 7.20 | the replay resumes and the picture is **stabilised to the court**: the evidence holds still and Johnson **slides out of his own outline**, off the screen | A's gag, C's stabiliser | — |
| 7.64 | **CASE OPEN** slams (B's stamp, B's damped shake) | the measured "s" of booth "SAUCE" | stamp_thud_2 +1 |
| 8.10 | CASE OPEN leaves; at 8.33, whip → Coach "Cross it with / THREE STEPS." | his voice (B) | — |
| 9.48 | ground slam behind Simon, using his own SAM mask | his hips hit the floor (B) | none (inside "steps") |
| 9.92 | freeze + yellow glow on Simon; at 9.98, **BADGE UNLOCKED · ANKLE ASSASSIN** | Coach drops Simon (B) | elevator_ding_2 −3 (10.17) |
| 11.33 | whip → his lesson: his own 1·2·3 / Pap labels, no VFX | the teaching detail stays clean (B) | — |
| 16.98 | the tape returns (top band) | Simon hits the floor again (B) | — |
| 17.31 | **CASE CLOSED** | lands as "shoe?" ends (B) | stamp_thud_2 +1 (17.33) |
| 18.10 | end: Simon on the floor, Coach dribbling away | completed action (B) | — |

## Taken from B (unchanged)
- The hook line and its type, the smoke, the close replay and the impact frames.
- The bone bar: drains on real frames, then snaps.
- B's freeze and grey crime-scene look.
- The tape at 4.50 / 4.62, and CASE OPEN (B's art, B's crash-in and shake).
- Every Coach beat: the slam behind Simon, the sheriff badge, the lesson left clean, the tape returning, CASE CLOSED on "shoe".
- B's two base fixes: no ghosted f54 stickers, and no indoor flash under the lesson whip.
- B's smooth shakes, and every B SFX (same file, same gain).

## Taken from A
- The floor-locked overhead replay (A's court lock, ±1 px).
- The 3 ghost freezes of Johnson's collapse (f346, key f354, f362), with A's look and A's frames.
- Numbered cones 1·2·3 at A's measured contacts, each dropping only after the foot has left.
- The chalk from his real f368 silhouette, and the slide out of his own outline.
- The camera shutter on each ghost.
- A's tape on the court plane.

## What is new in C (and why)
- **Room without cutting anything Kai loved.** I repeated 0.6 s of the same arena crowd inside the wordless pause after "Johnson": source 15.12 → 14.52, levels within 0.9 dB, an equal-power crossfade at 5.22 s, under the first shutter. Every later beat moves by exactly +0.6 s and keeps its own timing. Total 18.10 s (B: 17.50).
- **Readable on a phone.** A's weak spot was "busy", so:
  1. One new thing every ~0.21 s: ghost, cone, ghost, cone, ghost, then chalk, cone, stamp.
  2. The overhead sits in B's grey crime-scene look: desaturated and darker, with no blur on an already soft plate. The only bright things are live Johnson, the pale ghosts, the yellow cones, the white chalk and the tape. Harden is half-grey (fully grey, motion-blurred, he read as a black smear over ghost 2).
  3. Tape, chalk and cones are drawn straight into the output through the floor homography × zoom, so they stay crisp on a soft plate instead of being upscaled with it.
  4. From the resume on, the picture is stabilised to the court, so the board holds still and only Johnson moves. The window stays inside the source; at worst it is 2 px over the edge at f386.
  5. A's floor-stamped CASE OPEN is replaced by B's crisp screen stamp, placed by an occupancy map: it is the only box that no player, ghost, cone or chalk touches from "sauce" to its exit.
- **Same tape, two angles.** B's bands are drawn into the baseline freeze and leave with it on the whip. Seen from above, the tape is already lying on the court at the top and bottom of the frame: A's floor tape, moved to B's band positions. There is no second tape entrance.
- **CASE OPEN on the real "sauce".** The source transcript all builders used runs about 0.25 s early. The sibilant onset of "sauce" is at source 16.94, and Whisper medium agrees. So B's stamp actually hit the end of "much"; C's lands on the "s" (7.64).
- **The ball stays visible.** The ball isn't in any mask. I checked frame by frame with plain vs composited crops: it passes over ghost 2 inside Harden's hands and stays visible.

## Cut, and why
- **The WITNESS tag (B): the weakest beat.** The builder added it to fill a dead second in B's freeze; the ghosts now fill that second with real evidence. The ref is also not in the overhead. HQ had already flagged it.
- **B's baseline chalk + cone 1:** replaced by the overhead's chalk (from his real silhouette, which he then slides out of) and cones 1·2·3. Two chalk outlines would tell the same joke twice.
- **A's virtual camera in the wide, A's 2-frame impact, A's chalk on Simon, A's floor-stamped CASE OPEN:** B's versions are the spine.
- **The SFX auto-duck (add_sfx --words):** Whisper, both small and medium, stretches the first word after Coach's music pause ("so") back over the inserted NBA crowd, and stretches "shoe?" past its end. So it ducked the badge ding and CASE CLOSED for nothing. I checked every SFX by hand instead:
  - Every hit before 8.33 s is in the NBA part, where Coach doesn't speak.
  - The ding (10.17 s) is inside the inserted NBA crowd, where his track is muted by construction.
  - CASE CLOSED is at a = 8.20 on his clock. His isolated track shows the "sh" of "shoe" at a 7.85–8.03 and the vowel decaying by 8.20. That is B's exact placement.

## Caption
Unfortunately, there has been another incident. 🚨 Evidence: 1, 2, 3. 👀

## Pinned comment
Evidence report 🚨 Cone 1: right foot planted. Cone 2: where it slid. Cone 3: hand on the floor. Three steps, pop pop pop. Case No. 2 (Simon): closed.

## Weak spots (honest)
- **The overhead plate is still a soft broadcast replay**, upscaled about 2.5×. The props are crisp; the players aren't.
- **The evidence chain is fast**, a ghost or cone every ~0.21 s from 5.29 to 6.11. It reads as a build, "1, 2, 3", and the poses reward a pause. On first watch the numbers will register more than the poses.
- **The 7.0–8.1 board is still dense:** 3 ghosts, 3 cones, chalk, 2 tapes, the stamp and 2 players. The grey look keeps the evidence on top, but it is pause-bait more than a glance.
- **Ghost 2 (the key one) is cut by the broadcast frame's right edge at f354.** I faded it into the cut, so there is no hard line. Harden runs across it at 5.8–6.2 (real footage).
- **CASE OPEN is 380 px wide (B: 440)** and holds 0.46 s (B: 0.58). That is the largest box that stays clear for the whole window.
- **The 0.6 s crowd repeat** is an edit of the broadcast audio. I can't detect the seam in level checks, but it is there.
- **Six SFX land in 0.8 s** (shutter/thump ×3). It's rhythmic. If it feels busy, drop the two cone thumps (−8 dB) in `make_final.sh` and re-run only the audio pass.
- **Harden's SAM mask holds part of Johnson's left arm for a few frames around f362**, so that arm is half-grey there.
- **Johnson still touches the right edge in B's baseline freeze** (a source limit). It is now only 0.56 s on screen.
- **18.1 s**, against B's 17.5 s.
