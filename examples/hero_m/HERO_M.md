# HERO M: LaMelo "I opened a travel agency." (Harden B's formula + Harden A's ghosts)

**Files:** `lamelo_M.mp4` (1080×1920, 30 fps, 20.10 s, faststart) · `lamelo_M_720.mp4` (2.82 MB, faststart) · `lamelo_M_poster.jpg` (11.95 s, the itinerary freeze).
**Checks on the final file:** gates.py PASS (MOTION 10.9, above the human band: broadcast + ghosts) · flash_scan: 0 single-frame flashes (every frame; the 3-frame impact is by design) ·
−14.0 LUFS, true peak −1.6 dBTP · final mix transcribed (faster-whisper small, numpy input; booth words cross-checked with medium): the booth sentence is complete
("…Like, that has to be called." ends 6.68, cut at 7.13); Coach's part has no speech, so no SFX can touch his words · 2 full renders used (of 3).
**Code (no git):** `/path/to/work/heroM/code/`. `lamelo_m_render.py` (v5 `n2v5_render.py` copied, then edited;
the v5 helpers are kept verbatim inside it) · `floormap.py` (frame-to-frame floor mapping from short-segment court locks) · `seg_lock.py`
(runs `scripts/edits/court_lock.py`, imported read-only) · `lam_pose.py` (mediapipe person masks, every frame) · `prep_props.py`
(ticket states, map pins, plane, NONSTOP stamp) · `ink_kit.py` (copy of hero B's) · `ug_fix.py` (v5 base bug fix) · `make_final.sh` ·
`check.sh` · `strip.py` · `sheet.py` / `feet_sheet.py` / `stab_feet.py` / `plants.py` / `pose_view.py` (the step study).
Masks: SAM 2 on 3-frame windows at each plant (`heroM/work/sam266|373|449|504`), mediapipe masks for every replay frame (`heroM/work/pose`).

## The one idea
**The step count IS the trip.** Coach Travel Agency prints LaMelo's ticket when the booth calls it ("FROM: Gather · TO: Step 4"), and the
replay **proves the itinerary**: on every REAL foot plant after the gather, a ghost of LaMelo is left on the court with an inked map pin
**1 · 2** (yellow, legal) **3 · 4** (red, the extra stops). On step 4 the picture freezes, a dotted flight route joins the pins and the ink
plane lands on 4 → "Breakfast included." Then Coach: "Here's the shorter route." His own GATHER · 1 · 2 get the same pins, the plane makes
one short hop, he scores, and **his ticket is re-issued "TO: Step 2" and stamped NONSTOP.**

**The joke object (rule 4):** the generic step counter / player marker became a travel object in our ink: numbered **map pins** on a
**flight route**, the in-flight map turned into court ink. The motif (pin + dotted route + plane) ties the NBA layer to Coach's layer, and
the ticket closes it (Step 4 + NO WHISTLE → Step 2 + NONSTOP).

## The step count (bait, never lie)
Read frame by frame on `lamelo_3` (59.94 fps). The two legs are told apart by the dark tattoo band above one ankle vs the sleeve leg.
| event | frame | foot | on screen |
|---|---|---|---|
| ball gathered (in the air) | ~F160–177 | – | GATHER freeze (F180, v5) |
| gather step | F201 | right (sleeve) | (the GATHER pill) |
| step 1 | F266 | left (band) | ghost + pin **1** |
| step 2 | F373 | right | ghost + pin **2** |
| step 3 | F449 | left | **manga impact**, red ghost + pin **3** |
| step 4 | F504 | right (lands beside the left) | freeze + pin **4** |
| two-foot jump | ~F580 | – | – |
This is exactly the refs' union's call (NBRA after review, AP 2026-10-22): "gathers with his right foot on the floor … would be
permitted two steps (left-right) … takes four steps after gathering the ball and travels." The ghosts are his REAL frames at those plants
(SAM 2 masks), laid on the court through the floor homography. Nothing is invented.

## Beat sheet (time → effect → cause in the footage → real CC0 SFX)
| t (s) | effect | cause | SFX |
|---|---|---|---|
| 0.00 | hook **I opened a / travel agency.** (v6 line, v5 type; leaves at the release 2.53) | live broadcast, game speed (v5 framing) | booth + arena |
| 3.18–3.94 | – (let the shot land) | booth: "That's a travel." | – |
| 4.97 | the KEEP ink ticket slides in, its stamp box **empty** (v5 frames) | after the swish, booth: "Oh my goodness" | – |
| **5.40** | **NO WHISTLE** stamp slams onto the ticket (jolt + small shake) | booth: "That's a **travel.**" (5.26–5.46) | stamp_thud_2 |
| 5.27–7.13 | LaMelo laughing courtside, ticket out at 6.70 | booth: "Like that has to be called." (ends 6.74) | booth |
| 7.13 | whip → ramp → **GATHER** freeze, purple spotlight (v5; 0.9 s, was 1.0) | ball in his hands | music −12 dB |
| 8.50 | unfreeze; GATHER pill leaves; his gather step lands (F201) | – | music |
| **9.12** | cream outline pops off him → **ghost 1** stays on the court, pin **1** drops on its head | step 1 plant (F266) | box_thump_1 (pin lands 9.27) |
| 9.12–10.2 | the camera follows him left, ghost 1 + pin slide off the right edge (court-locked) | real pan | – |
| **9.74** | ghost 2 + pin **2** | step 2 plant (F373) | box_thump_1 (9.90) |
| **10.30** | **manga impact**: 3 held B/W frames (inverted → stark → stark + punch), speed lines into his left foot | step 3 contact (F449), the first illegal step | paper_slap_3 (crack) |
| 10.40 | red outline, ghost 3 + red pin **3**, 0.3 s shake | step 3 | box_thump_1 (10.43) |
| **10.87** | **freeze** on step 4 (bright close replay), red pin **4** drops, punch + shake | step 4 plant (F504) | stamp_thud_2 (11.00) |
| 11.01 | dotted flight route draws in from the right edge (from 1) through pins 2 → 3 → 4 | – | – |
| 11.17 | the ink plane flies the route, parks above pin 4 | – | whoosh_3 (11.47) |
| 11.79 | **Breakfast included.** (deadpan, Kai's loved line) | – | – |
| 12.53 | whip → Coach: **Here's the / shorter route.** (v5) | – | his track |
| 14.10 | his **GATHER / 0 step** freeze, purple spotlight (v5, rhymes with LaMelo's) | his gather | – |
| 16.47 / 17.13 | his labels **1** · **2** as the same yellow pins (head on his label spot) | his own label frames | – |
| 17.2–17.5 | dotted route 1 → 2 + the plane's one short hop | – | – |
| 18.73 | ball through the net (v5 slow push) | his make | his track |
| 18.83 | **callback:** his ticket slides up, "FROM: Gather · TO: Step 2" | – | – |
| **19.25** | **NONSTOP** stamp slams on it (green, kit style) | the make, completed on camera | stamp_thud_2 |
| 20.10 | end: ball in the net, ticket stamped (completed action) | – | – |

## What changed vs v5 (Kai's KEEP), and why
- **Hook** = v6's "I opened a travel agency." (Kai's own line). Everything else in the NBA part keeps v5's cut, audio clock and lines.
- **The ticket became an object with states** (formula rule 3): it arrives empty and the NO WHISTLE stamp lands on the booth's word
  "travel." (Kai liked the boot CLACK synced to that word; this keeps the sync inside one universe). Same in/out frames as v5.
- **The steps section is the new hero:** v5 played his steps under "Breakfast included." with nothing counting them. Now each real plant
  leaves a ghost + pin (Kai on Harden A: "this ghost one, two, three is fucking insane"), the impact hits the illegal step, and the
  freeze is the itinerary. The steps play a bit slower and the step-4 freeze is new: the video is 1.4 s longer than v5 (20.10 s).
- **Callback:** "No layovers." is replaced by the re-issued ticket + NONSTOP (the same object Kai loved, new state).
- **v5 base bug fixed:** Coach's exploding outro letters (N, B, 3, e, s, a stray "2") flashed for ~4 frames at his take-off
  (v5 16.6 s; source F235–F238), plus the dark remnant of his "2" label box. Now inpainted (F236, F237), with F235/F238 held on the
  clean neighbour frame (`ug_fix.py`).
- Shakes are smooth damped warps with reflected edges (no `np.roll`).

## The footage engine (how the ghosts stick)
- The broadcast camera follows LaMelo ~1,100 px across the court and the floor is glossy (his reflection moves with him), so one long
  court lock drifted. `seg_lock.py` runs `court_lock.py` on 7 overlapping ~60-frame segments (LaMelo + his mirrored reflection masked,
  the Heat defender boxed out), ECC ρ median 0.87–0.995, and `floormap.py` chains them through junction frames. Blend checks: court lines
  and floor logos stay single between plants.
- Ghosts: his real frame at the plant, SAM 2 mask (+ the ball blob), washed cream, wobbly ink outline (red for 3), alpha 0.62,
  composited **behind** the live LaMelo with his per-frame mediapipe mask (SAM 2 at the freeze).

## Caption
> LaMelo inspired me to open a travel agency. ✈️
(alt: "4 stops. 0 whistles. ✈️")

## Pinned comment
> Count the pins 👇 Refs' union after review (Oct 22, 2026): gather on his right foot, then 4 steps = travel. 1 · 2 = legal, 3 · 4 = extra stops.
> Mine: GATHER (0) → 1 → 2 → layup. Nonstop ✈️ For the guy at your gym who calls travel on EVERYTHING: you finally got one right.

## Deliberately left out (and why)
- **The parking boot + CLACK (option B):** a second prop universe (parking enforcement) next to the agency. The ticket is Kai's KEEP, and the
  NO WHISTLE stamp keeps the "prop reacts to the booth's word" sync that Kai liked about the boot.
- **A ghost/pin on the gather step (F201):** it stands only ~140 px from ghost 1 (one blob), and the GATHER freeze already marks it. Counting
  starts at 1, like the union's "four steps after gathering".
- **All four ghosts in one frame:** impossible without inventing picture. He travels ~1,100 px while the camera follows him, so at the step-4
  freeze ghosts 2 and 3 and pin 2 are in frame; 1 left the frame earlier (the route still comes in from it). Zooming out would need picture
  the broadcast never shot.
- **A dotted trail behind the ball in flight / sneaker smoke / ground slam:** template effects (rule: if a template could do it, cut it), and
  the live shot must land.
- **Ghosts on Coach:** his camera is handheld (A's lesson: no floor lock on his clips), so he gets the pins on his own label spots only.
- **"No layovers." text:** the NONSTOP ticket says it, one line at a time.

## Weak spots / for HQ to judge
- **Length 20.10 s** (v5 18.70). The ghosts need the slower steps + the itinerary freeze. If it must be shorter: trim the step-4 freeze
  (`N3c = NP4 + 50`) or v5's 1.5 s Coach GATHER freeze.
- **The step-4 freeze is dense:** live LaMelo, red ghost 3 almost behind him (his 3rd and 4th plants are only ~150 px apart), ghost 2,
  three pins, route, plane, text. It builds one beat at a time, but on a small phone it may read busy. The red outline separates ghost 3.
- **Ghost 3's red outline peeks around the live LaMelo** for ~0.2 s after the plant (they overlap); it reads as a red aura, intended-ish.
- **The replay is a frame-doubled slow-mo** (every 3rd–4th source frame repeats), played at ~2.4×: the step motion judders a little (same as v5).
- **Floor lock** is solid locally; over the full pan a ghost can slide a few px against the floor (segment junctions). Not visible in the strips.
- **Coach's plane hop** is small and quick (0.3 s, his labels only overlap ~0.6 s).
- **Pins at 25 % preview** are ~40 px; the colours (yellow/red) carry the count, the digits need full screen.
- **Ticket edits:** the printed NO WHISTLE was lifted off the kit ticket and the "4" repainted as "2" (Inter ExtraBold, matched tilt).
