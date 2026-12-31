# HERO A: Harden "ankle crime scene" (the footage engine), 2026-12-13

Files: `harden_hero.mp4` (1080×1920, 30 fps, 17.20 s, faststart) · `harden_hero_720.mp4` (2.54 MB, faststart) · `harden_hero_poster.jpg` (6.30 s).
Renderer: `scripts/edits/harden_hero_render.py`. Engine: `scripts/edits/court_lock.py` + `scripts/vfx/floor_fx.py` (all in project main).
Rule for every effect: the basketball triggers it, it is made from measured footage, and it delivers the joke. Same cut, same lines and same audio
as v6 (y5). Kai's keeps are intact: the hook line, tape in at 4.50, chalk, cone 1, CASE OPEN on "sauce", CASE CLOSED on "shoe".

## Beat sheet
| time (s) | effect | cause in the footage (measured) | SFX (real CC0) |
|---|---|---|---|
| 0.00–3.10 | wide shot, **virtual camera** 1.18→1.32× following the players; hook **His ankles filed / a police report.** (0.07–1.95) | follows the Harden + Johnson centre, read on 6 frames; keeps the HOU score bug out | arena |
| 3.10 | baseline replay, slowed to 88 % | the legs must split on the word | booth "Down goes…" |
| **3.83–3.87** | **2-frame manga impact, computed from those 2 real frames**, speed lines from his sliding ankle, then a 0.2 s shake | Johnson's left foot slides out (f407–408), on "—JOHNSON" (3.82) | booth |
| 4.12 | overhead replay f340→368, slowing to 40 %, **COURT-LOCKED** | floor homography per frame (ECC ρ 0.90–0.98) | — |
| 4.32 | **ghost freeze 1** peels off Johnson (evidence-photo flash) | his real f346 silhouette, foot planted | camera_shutter_1 |
| 4.50 / 4.62 | crime tape **unrolls lying on the real floor** (upper / lower) | the clipboard's timing Kai liked; glued to the boards through the pan | tape_rip_2 (pull 4.51 → rip 4.97) |
| 4.66 | **key ghost** (yellow edge) | f354: the ankle slip | camera_shutter_1 |
| 5.02 | cone **1** drops beside the right-foot plant | red-shoe detection inside his mask → court space; drops after the foot has left | — |
| 5.32 | ghost 3 | f362: the knees buckle | camera_shutter_1 |
| 5.55 | cone **2** | where the right foot slid (about 490 ref px by f368) | — |
| **5.82** | freeze on "Too": **chalk traced from his REAL silhouette** (0.42 s) | SAM 2 mask f368 | chalk_scratch_2 |
| 6.22 | cone **3** on "much" | hand + left shoe hit the floor at the lane corner (f366) | box_thump_2 (−12 dB) |
| **6.40** | replay resumes: **Johnson slides OUT of his own outline**, the whole scene stays on the court | lock drift about ±1 px | — |
| 6.82 | **CASE OPEN stamped INTO the floor** on "sauce" | spot picked by an occupancy map so no player walks over the word | stamp_thud_2 |
| 7.73 | whip → Coach: "Cross it with / **THREE STEPS.**" (unchanged) | his voice | his track |
| 9.32 | freeze: **the same chalk traced from Simon's REAL fallen silhouette** (repeat offence) | SAM 2 mask, Simon f50; a static freeze, so no lock is needed | chalk_scratch_2 (in his music pause) |
| 10.43 | whip → his lesson, his own 1·2·3 / Pap labels (unchanged) | his voice | his track |
| 15.33 / 16.33 | "did someone lose a **SHOE?**" → **CASE CLOSED** on "shoe" (unchanged timing) | his line | none: a thud would cover his word "shoe"; the real @nba crowd swell carries the stamp |
| 17.20 | end: Simon on the floor, Coach dribbling away | completed action | |

## Caption
> Unfortunately, there has been another incident. 🚨 Evidence at 0:06 👀 Crossed or slipped? 👇 3-step cross in the video
> #basketball #anklebreaker #crossover #jamesharden #basketballtraining (hook: @nba)

## Pinned comment
> Evidence report 🚨 Cone 1: where his right foot was planted. Cone 2: where it slid to. Cone 3: where his hand hit the floor.
> Case No. 2 (Simon): closed. For your friend who leaves a chalk outline every time he gets crossed.

## Left out on purpose
- **Damage bar, badge:** builder B (HQ split). No moth.
- **Sneaker smoke, ground slam** (sakuga lab): screen-space template effects, so they fail "made from footage". The slam would also sit on Simon's body in a handheld shot.
- **Moving floor layer on any Coach shot:** none of them lock solidly (table below), so per HQ, no floor layer there. Simon gets only static work, on a freeze.
- **Numbered cones on Simon's foot plants:** during the break his feet are out of frame, and take A does not lock. He gets the chalk rhyme instead.
- **Chronophotography of Coach's 3 steps:** in both outdoor angles he barely travels, so the ghosts stack into one blob, and the camera drifts. The ghosts went where they read: Johnson's collapse, in court space.
- **EXHIBIT A shoe tag:** Simon's shoes stay on. It would be a tracked sticker next to "SHOE?" and CASE CLOSED.
- **Impact SFX:** there is no real crack in the CC0 library, and the booth's "Johnson" carries the hit. **Spotlight dimming** on the freezes was removed (HQ: dark/blurry).

## Footage-engine feasibility (HQ's study)
1. **Court lock:** works. Floor features only, players masked by SAM 2, chained RANSAC homographies re-anchored to a reference with ECC.
   Harden overhead: ECC ρ 0.90–0.98, sub-pixel drift at floor points about ±1 px over a ~400 px pan → solid. The wide locks on the floor area.
   The baseline replay is medium. **Coach: all handheld.** Take A (wide-angle, the camera moves with the fall) doubles the floor lines by 15–50 px, even over 3–6 frames.
   Outdoor drifts about 30 px and rotates ±7° (similarity lock ±10–20 px). So no moving floor layer on Coach shots.
2. **Tape on the floor plane + cones on real foot plants:** done on Johnson (overhead). Not possible on Simon (feet out of frame, no lock).
3. **Chalk from the real silhouette:** done for both, Johnson (court-locked, he slides out of it) and Simon (on a freeze).
4. **Chronophotography:** done for Johnson's collapse (3 ghosts, key one highlighted, aligned in court space). Not used for Coach (overlap + drift).

## Checks
gates.py **PASS** (G0/G2/G3/END) · flash_scan (every frame): **no flashes**; the 2-frame impact is not flagged · −14.0 LUFS, true peak −4.1 dBTP ·
faststart on both files · final-mix transcript (faster-whisper medium): "Down goes Johnson, too much sauce. / Cross it with three steps, so here's
how it goes, one, two, three, but you gotta go pop, pop, pop. … real quick, can you tell, did someone lose a shoe?" ends at 16.54 → Coach is never cut. No SFX sits on his words.
Motion: 10 fps strips around every effect, plus frame-by-frame at the impact, the ghost births and the stamp shake (the first shake wrapped a red sliver onto
the top edge; fixed with a reflect-border shift). 3 of 4 full renders used.

## Weak spots (honest)
- The overhead is a broadcast replay upscaled about 2.5× (soft at full size even after sharpening). The wide at 1.32× is softer than v6, and #10 stands big in the foreground at 2.2–3.1.
- The 6.0–7.7 tableau is dense: 3 ghosts, live Johnson, chalk, 3 cones, 2 tapes, the stamp, Harden. It builds one beat at a time, and it is pause-bait, but on a small phone it can read busy.
  Only the yellow edge sets the key ghost apart.
- The first 3.8 s have no effect beyond the reframe and the hook text. This is deliberate (the first effect waits for its cause, the impact).
- Harden's mask f346–355 is a union of 3 SAM tracks (one click had landed on Johnson's head; caught and fixed). Occlusion was checked on stills and strips; a few edge crumbs are possible.
- CASE OPEN sits over ghost 1's head (the only free floor). Simon's scene is lighter than Johnson's: chalk only.
