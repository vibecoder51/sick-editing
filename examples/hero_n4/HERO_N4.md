# HERO N4: "Carry or clean?" with the hero-B formula ("He's appealing from the FLOOR.")

**Files:** `carry_N4.mp4` (1080×1920, 30 fps, 11.40 s, faststart) · `carry_N4_720.mp4` (2.23 MB, faststart) · `carry_N4_poster.jpg` (0.80 s).
**Checks on the final file:** gates.py PASS · flash_scan: 0 single-frame flashes (every frame) · −14.1 LUFS, true peak −1.9 dBTP (720: −14.2 / −1.1) ·
final mix transcribed with faster-whisper **medium** (numpy input): only the bench's "Oh (my God)" at 0.0–1.0. Coach's part is his music track, with no speech.
No SFX sits on any words. (The small model "heard" a shout on his drop. Medium on the full mix, and small on his raw source, show it is not there.)
**Code (no git):** `/path/to/work/heroN4/code/`. `carry_render.py` (renderer) · `carry_kit.py` (AppealBubble, ghost(), num_badge,
InkRing, clean_stamp, sweat_drop, upper_ticks) · `ink_kit.py` (hero B's, copied) · `sam_points.py` (SAM 2 image masks from clicks, 1 frame each) ·
`lama_end.py` (LaMa on 20 replay frames) · `make_final.sh` (render, medium transcript, CC0 SFX, limiter, checks, 720, poster) · `sfx_args.py` ·
`splice_frames.py` (re-renders only chosen frame ranges) · `check.sh` · `strip.py` · `transcribe_medium.py`.
Renders: 3 full renders, plus one local splice (frames 0–121 and 289–325) to move the bubble off the defender's raised feet.

## The one idea
**The defender APPEALS FROM THE FLOOR. The replay is the evidence. Coach is the expert witness, and his make settles it.**
The joke object is a courtroom-game OBJECTION shout bubble, redrawn in our ink. Here it says **"CARRY!"**: the excuse every hooper yells after getting crossed.
It works like a meter. It bursts out on the real floor hit. It deflates one step for each piece of evidence (CARRY! → CARRY? → a limp little carry?) and starts to sweat.
At the end it floats back in next to Coach's rim and **POPS** as his ball drops through. Then the verdict lands in his own word: **CLEAN ✓**
(his label in this post reads "Makes it ✅ Clean").
The evidence uses GHOST FREEZES (Kai: "IN-SANE"): three real masked copies of the Professor's hand and ball, numbered 1 · 2 · 3, with his palm on TOP every time.
The ball then leaves his hand going DOWN, which makes it a dribble. That is the visible proof, set against Coach's label "Hand on the side".

## Beat sheet (time → effect → cause in the footage → real CC0 SFX)
| t (s) | effect | cause in the footage | SFX |
|---|---|---|---|
| 0.00 | the cross, real speed (src f417: his hand already on top of the ball), punch-in 1.55→1.62× | — | the clip's own crowd |
| 0.07 | hook **"He's appealing / from the FLOOR."** (hero-B type, one yellow word) | — | — |
| 0.40–0.43 | **2 manga impact frames** (inverted, then stark B/W), speed lines aimed at where he lands | f440: the defender's seat hits the asphalt | paper_slap_3 (crack) −4 |
| 0.48 | **"CARRY!" appeal bubble** bursts out of him (ink, rattles, ink ticks on the upper arc only), tail on his head | he is down. Bench: "Oh my God" | real crowd roar |
| 1.0–1.5 | the bench stands up (real reaction), the bubble holds | — | — |
| 1.65 | rewind smear back to the cross | — | whoosh_2 −12 |
| 1.95 | replay at 25 % (flow-interpolated), push in to 2.1× on the hand. The room drains to silence (silence before the hit) | — | — |
| 2.08 / 2.35 / 2.62 | **ghosts 1 · 2 · 3** peel off (forearm + hand + ball, SAM 2 masks, trimmed to a hand-and-ball icon) + yellow ink evidence numbers | real frames f419 / f423 / f427: his palm on TOP of the ball each time | camera_shutter_1 −5, ×3 |
| 2.18 / 2.45 / 2.74 | the appeal **deflates**, one step per ghost: CARRY! → smaller → **CARRY?** → limp | each piece of evidence | — |
| 2.75 | freeze f429: the ball has left his hand going DOWN | — | silence |
| 2.87 | **"Hand on TOP."** | — | — |
| 3.30 | a **sweat drop** slides down the limp appeal | the evidence sinks in | — |
| 4.00 | whip → **Coach's own post at real speed**: his order, his labels, his track | — | his track |
| 4.0 / 5.0 / 6.4 | his labels: "then my move" → "GATHER + 2" → "is LEGAL because.. 👉" | his words | his track |
| 5.23–5.77 | **red flashing isolation outline** on the guy who bites the pump fake (the outline sits UNDER Coach's burned label) | take-off f158 → landing f190 (SAM 2 track) | his track (no SFX) |
| 7.48 | his make, exactly as he posted it | f293 | his track |
| 7.75 | close-up: his label **"Hand on the side"**, no VFX on the hand | his words + his hand | — |
| 8.97 | freeze f382: yellow isolation glow on Coach + **ink ring** drawn around his hand and ball (outside them), his label kept on top | his hand on the side of the ball | — |
| 9.67 | whip → **replay of his make**, camera locked on the rim (his label LaMa-erased on f287–300, where the ball is already at or below the rim) | — | his track's quiet break |
| 9.75 | the limp **"CARRY?"** floats back in beside the rim (callback) | — | — |
| 10.22 | the ball drops (32 %) | — | — |
| 10.45 / 10.48 | ball through the rim → the appeal **POPS** (ink ticks, the skin rips) | f291–292 | his drop (src 4.40 s, re-timed onto the make) + notif_pop_1 (real mouth pop) −1 |
| 10.64 | **CLEAN ✓** stamp (kit rubber-stamp look, green) on the wall, clear of the net and the ball | after the pop | stamp_thud_2 0 |
| 10.90–11.40 | the ball is below the net, Coach looks up; held with a slow creep (completed action) | — | his track |

The Coach part is 7.4 s of 11.4 s (65 %). The Professor clip is 4.0 s (borrowed, under 5 s).

## Caption
He's appealing from the floor. 🧑‍⚖️ Carry or clean? 👇
🎥 @theprofessor #basketball #streetball #handles #carry #crossover
(Credit checked: tiktok.com/@theprofessor/video/VIDEO_ID, "When you try and explain a cross wasn't legit".
No player is named on screen.)

## Pinned comment
The rule: a carry is when your hand goes UNDER the ball and the ball comes to rest in it. Hand on top or on the side = clean ✅.
Ghosts 1, 2, 3: his hand never goes under. Appeal denied. 🧑‍⚖️ For your friend who yells CARRY every time he gets crossed.

## Honesty
- **The verdict is taught by the footage.** The ghosts are three real frames (f419/423/427). Frame by frame, the Professor's palm is on top of the ball and pushes it down.
  Coach's own label says "Hand on the side". CLEAN is his own word for his own make.
  The video never names the Professor or rules on him in words. The bubble popping implies the appeal fails. The pin states the rule.
- **"He's appealing" is a bit,** but the source's own caption backs it: "When you try and explain a cross wasn't legit". The defender's words are not in the audio.
- **Coach's footage is his post in his own order.** Nothing is reordered. The only new parts are the red outline, the freeze ring and the end replay (a replay of his own make).

## What I left out, and why
- **A separate CARRY-O-METER, scales or gauge:** the appeal bubble already is the meter (it deflates per piece of evidence and pops on the make). A second gauge would stack, not chain.
- **LaMa on Coach's 1v1 labels:** the ball (f249–288) and the biter's raised arms (f170–190) pass BEHIND his letters, so an erase would cut the ball and the forearms.
  His labels are his words and his lesson. I kept them, as hero B kept his 1·2·3 / Pap. I erased them only on the replay frames, where nothing passes behind.
- **Ghosts of Coach's hand:** in the close-up his hand and ball move about 60 px, so the ghosts would stack into one blob. A ring on a freeze reads better.
- **The defender crawling away** (second angle in the source, ~9 s): funny, but it means a second angle and +1 s. The appeal carries the reaction.
- **Ground slam / sneaker smoke:** there is no body impact in Coach's part (the biter lands on his feet). The force beat there is the red outline on the bite.
- **Onomatopoeia words, names on screen, frosted/blur bands:** none.

## Weak spots / for HQ to judge
- The hook is a placeholder (phone footage). The 2.1× freeze on the hand is soft (motion blur in the source), and ghost 1 overlaps the defender's torso.
  The ghosts are pause bait and small in a 25 % preview. The deflating bubble carries the one-second read.
- The end replay is a 1.32× upscale. The final hold (f300) has a slightly motion-blurred rim from the source's camera whip (f300+ is worse, so the replay stops there).
- The first make (7.48) keeps his "is LEGAL because.. 👉" label over the ball, as he posted it. The replay at the end is the clean view.
- "GATHER + 2" is a second lesson inside his post (steps, not carry). It is his true label, so I left it.
- MOTION mean 10.9 (human band 4.4–9.8): handheld sources + two whips.
- The sweat drop is my own small addition to fill the freeze. If it is one joke too many, set `T_SWEAT` past `T_U` in `carry_render.py`.
- Coach's track stays (as in every N4 draft). A final delivery to Coach may need a no-music version.
