# HERO L: LeBron "pay me", the Harden-B formula applied to the KEEP

**Files:** `lebron_L.mp4` (1080×1920, 30 fps, 17.50 s, faststart) · `lebron_L_720.mp4` (2.68 MB, faststart) · `lebron_L_poster.jpg` (7.00 s: the jar leans toward LeBron).
**Checks on the final file:** gates.py PASS · flash_scan on every frame: 0 single-frame flashes. The 2 × 3 B/W impact frames are intended and were not flagged. · −14.0 LUFS, true peak −3.3 dBTP ·
the final mix (with SFX) was transcribed with faster-whisper small, numpy input. All booth words survive ("Yes sir!", "Long live the king!"), and Coach is complete: "…and that's how you will." ends at 15.68 and the video ends at 17.50. No SFX sits between 8.75 and 15.75.
**Code (no git):** `/path/to/work/heroL/code/`
- `lebron_l_render.py`: v4's renderer (`v4_base_copy.py`), copied and extended.
- `ink_kit.py`: a copy of hero B's.
- `track_rims.py`: rim centre per frame, so the jar stays pinned under each net.
- `sfx_hits.py`: SFX frames computed from `work/times.json`.
- `make_final.sh`: render → transcribe → add_sfx → checks → 720p + poster.
- `check.sh`, `strip.py`, `srcsheet.py`.

Three full renders were used.

## The one idea
Kai's KEEP was not reinvented. v4's story, lines, cuts, audio clock and the loved ink jar are all intact. **One universe: Professor Coach's unpaid tuition.** The jar stops being a sticker and becomes the ACTOR. It reacts to real events in three escalating states:
1. **Hope:** it waits under LeBron's net. The ball drops in, it hops, and nothing lands in it.
2. **Begging:** "Long live the King!" crowns LeBron, and the jar shakes for money.
3. **Resignation:** the same jar waits by Coach's hoop. His swish, a hop, "+$0", then STILL UNPAID.

**The game-UI joke object is "+$0":** the floating reward text every game pops on a score, drawn in our ink. It is GPT's "royalty scoreboard" turned into a one-glance joke that needs no English. It appears on BOTH swishes, so it is the motif, like hero B's bone.
**VFX-lab force does the "receipt":** the SAME manga impact (3 held B/W frames) hits LeBron's release and Coach's release. Manga focus lines then burst BEHIND each player, cut with his own SAM 2 mask. Same shot, same hit, then the jar asks for payment.

## Beat sheet (time → effect → its cause in the footage → real CC0 SFX)
| t (s) | effect | cause | SFX |
|---|---|---|---|
| 0.07 | hook "LeBron's SAVAGE fadeaway" (v4, unchanged) | real-speed backdown | booth bed |
| 2.43 | nothing: the real-speed release stays clean | booth "James, the fadeaway…" lands on it | booth |
| 3.06 | the **jar rises under the net**, pinned to the tracked rim (it moves with the camera) | the rim settles into the shot (f352) | — |
| 3.72 | swish. The shot ramps 1.8× → 0.7× so the beat can read (the replay starts 14 f later, so the freeze starts at 5.95 instead of v4's 5.87, and the whip stays at 8.80) | net f386 | booth "Yes, sir!" |
| 3.75 → 4.06 | the jar **hops** (hope) and lands. Glass rattle, ink dust puff (our own drawing, no faces) | the ball drops through the net | jar_rattle_1 −6 |
| 4.10 | **"+$0"** pops to the left of the jar (never over the net or ball) | nothing dropped in | — |
| 4.82 | replay f296 → 318, 100 → 30 % (optical-flow slow-mo, no double exposure), yellow glow builds | — | bed |
| 5.97 | **MANGA IMPACT**: inverted → stark → stark + punch | the release frame f318 | paper_slap_3 −2 (bed only, before "Long") |
| 6.07 | ink **focus lines behind LeBron**, using his SAM 2 mask (sakuga-vfx fx-focus, recoloured cream/red), 0.4 s → glow freeze | — | — |
| 6.17 | jar slides in. These are v4's frames; Kai's timing law keeps them | — | whoosh_1 −15 |
| 6.91 | the jar **scoots to LeBron**, mouth tilted toward him: it offers itself | booth "live" | — |
| 7.75 → 7.89 | an **ink crown** drops onto LeBron's head (squash, ink ticks). It sits under his hands and never touches the ball | booth "King!" | clamp_clack_1 −13 (low, under the word) |
| 7.97 | the jar **begs**: violent shake, dust puff | the King got a crown; Coach got nothing | jar_rattle_1 −4 |
| 8.44 | the jar slides out left, and the crown pops away in place. Both are gone before the whip | — | — |
| 8.80 | whip → Coach. Receipt chip NOV 20, 2022 (his real post date), then HIGH ELBOW (v4) | his voice | his track |
| 10.56 | OPEN HAND + his ring (v4) | his voice | — |
| 12.40 | ramp 100 → 35 % with a push-in **1.0 → 1.3×** (fix the frame: Coach is bigger than in v4) | — | — |
| 12.89 | the **SAME impact** + focus lines **behind HIM** (his SAM 2 mask) → glow freeze | his release F320 over the defender who jumps late | **none**: it sits inside his word "importantly" |
| 13.52 | TIME YOUR RELEASE pill (moved from 12.92 so it lands on his word, after the impact) | his word "time" | — |
| 15.67 | the jar slides in, left of his hoop, pinned to the tracked rim. It arrives after his arm comes down and never covers him | his ball in the air | — (inside his words) |
| 15.90 → 16.27 | swish → the jar **hops** → lands, rattle, puff | his ball through the net | jar_rattle_1 −2 (after "will." ends at 15.68) |
| 16.31 | **"+$0"** again (the callback) | still empty | — |
| 16.72 | **STILL UNPAID** (the kit stamp) slams beside the jar, with a smooth damped shake | — | stamp_thud_2 +1 |
| 17.50 | end: ball in his net, Coach looking up in the glow, the jar, STILL UNPAID | completed action | music tail |

## Caption
When will LeBron pay me?! 🫙
(alt: "Taught it Nov 20, 2022. Still waiting, King. 👑")

## Pinned comment
Tuition: one shoutout. That's all I'm asking, King. 👑 (Parody. The lesson is real: high elbow, open hand, time your release.)

## What changed vs v4, and why
- **Moth removed** (killed by Kai). The empty jar now says "empty" with a dust puff and "+$0", with no creature.
- **The jar reacts to real events**, three times (swish, "King!", Coach's swish), instead of one shake.
- **Force on the releases:** v4 had no hit. Now both releases get the same impact and the masked focus lines (the rhyme).
- **Freeze chain:** impact → lines → jar → offer → crown → beg → exit. The beats arrive at most ~0.8 s apart, instead of a jar parked for ~2.3 s.
- **Ending:** v4 had a small "Still unpaid." text with a mini jar on a freeze. Now the jar is in the scene and reacts to his swish, and the kit's STILL UNPAID stamp (the same words) lands on a real hit, like CASE CLOSED in B.
- **Craft fixes inherited from v4:**
  - The slow-mo cross-faded frames (double exposure). It now uses hero B's optical-flow interpolation.
  - The jar's exit leaked into Coach's first frames; it now leaves before the whip.
  - Coach's freeze is closer (1.30–1.40×).

## Left out, and why
- **Ghost freezes 1·2·3 (Harden A's, Kai: "IN-SANE"):**
  - It is the right instinct, but this footage can't carry it. The BR shot is a 2.06× close-up whose camera tilts and zooms during the fadeaway, over a crowd with no floor to lock to. LeBron fills 2/3 of the frame, so ghosts would be huge, overlapping, dark and partly off-screen.
  - Coach rises straight up (~90 px in samB), so his ghosts stack into one blob, the same failure hero A documented.
  - I kept the half that works: the SAME impact + masked lines on both releases is the receipt.
- **Numbered 1·2·3 markers on LeBron's elbow/hand/ball:** at his release the shooting hand is hidden behind the ball, so "open hand" can't be pointed at honestly (bait, never lie).
- **TUITION: 1 SHOUTOUT tag on the jar:** built and tested. It had to hang across LeBron's arm, and the text overflowed the tag (box law). The line moved to the pinned comment.
- **defender_brain on Murray, royalty scoreboard:** neither serves the jar joke. The scoreboard would be one more HUD box; "+$0" is the same idea as an ink object.
- **Impact on the real-speed release:** that moment belongs to the real booth call ("the fade-away"). The impact goes on the replay's release, where the slow-mo primes it and the glow fills in after.
- **SFX on Coach's impact and on his jar's arrival:** both sit inside his words.
- **The sakuga puffs:** their swirls read as little faces (too close to a creature after the moth). The dust is drawn in our own ink.

## Weak spots / for HQ to judge
- **The crown is a new joke** (my addition, caused by "King!"). It is small (it must fit between LeBron's head and his hands), so on a phone it reads as a beat more than a gag. To remove it, set `T_CROWN` past `T_JOUT` in `lebron_l_render.py`.
- **The jar under LeBron's net is 270 px** (25 % of the width). At full size the label reads, but in a 25 % preview the joke is carried by the silhouette, the hop and "+$0", not the words.
- **The freeze still has a ~0.8 s stretch** (6.9 → 7.75) where only the offered jar, the glow pulse and the push-in move. That is the booth's "live the…" build-up.
- **The swish shot is now longer** (it slows to 0.7× for ~1.3 s) and the replay starts at f296 instead of f282 (mid-spin). The freeze starts 0.08 s later than in v4; the whip is unchanged.
- **During the replay** (f306–312), the part of the ball outside LeBron's mask is still greyed by the spotlight. This is inherited from v4.
- **The end freeze is v4's spotlighted f180** (dim, blurred background), and the stamp is readable for ~0.8 s.
