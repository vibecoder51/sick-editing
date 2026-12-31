# HERO E: "Coach Express Returns" (block → pump fake), the hero-B formula

**Files:** `express_E.mp4` (1080×1920, 30 fps, 15.33 s, 460 frames, faststart) · `express_E_720.mp4` (3.09 MB, 2-pass, faststart) · `express_E_poster.jpg` (10.80 s, the apex freeze: 9 + DING, ghosts, G).
**Checks on the final file:** gates.py **PASS** (G2 no flat runs, G3 end still 0.0 s, END motion 3.32, MOTION 11.15: above the band like the KEEP's 10.85) · flash_scan: **0 single-frame flashes** (every frame; the 3 manga frames are the intended hit) · **−14.1 LUFS, true peak −2.8 dBTP** · final mix transcribed (faster-whisper small, numpy input): booth "Murray's on the drive. / Murray's rejected by …!" 0.00–4.80, complete; after that only Coach's music track (lyrics "Oh!" 8.6/9.7, "Home ball!" 11.0; his clip has no speech, as in the KEEP). 2 of 3 full renders used.
**Code (no git):** `/path/to/work/heroE/code/`. `express_e_render.py` (copy of the KEEP renderer `v2/N8_opus/scripts/n8ship_render.py`, edited) ·
`express_kit.py` (ElevatorPanel, ReturnLabel, our ink) · `ink_kit.py` (hero B's, unchanged copy) · `measure_height.py` (the biter's real height) ·
`cam_motion.py` (handheld camera motion from background-only regions) · `sam_frames.py` (SAM 2 on an exact frame range) · `track_pts.py` ·
`make_final.sh` (render → SFX → checks → 720/poster) · `check.sh` · `strip.py` · `sheet.py`.

## The one idea
**COACH EXPRESS is a courier. The NBA part is the failed delivery, Coach's part is the delivery, and a stamp pair closes it:
RETURNED ✗ on the block → DELIVERED ✓ on Coach's make.** Same lines, cuts and audio clock as Kai's KEEP.
**The joke object (game UI → ink):** a jump-height meter becomes an **elevator floor indicator** riding above the biter (#9). Its number is his
**measured** height (SAM 2 mask, camera tilt cancelled): G → 1 → … → 8, and **9 + DING on his real apex** (he wears #9 and rides to floor 9:
pause bait). **Ghost freezes** of him stay behind at floors 1 and 5 (lit elevator buttons at their feet), so you SEE him go up floor by floor.
Coach gets his own panel: **G**. "Send him upstairs." / "Stay downstairs." are now pictures.

## Beat sheet (time → effect → cause in the footage → real CC0 SFX)
| t (s) | effect | cause in the footage | SFX |
|---|---|---|---|
| 0.00 | hook **Out for delivery 📦** (KEEP line, KEEP type) | the drive at real speed, broadcast call "Murray's on the drive" | broadcast |
| 1.13 | **manga impact: 3 held frames** (inverted → stark → stark + punch), speed lines converge on the ball; then a damped jolt | the block contact (gi f68), now a 2-frame hit-stop | paper_slap_3 (crack) 0 dB |
| 1.90 | camera **jolt** (damped, ~6 Hz) | his hips hit the floor (gi f107–109) | box_thump_1 (a parcel dropped) −2 |
| 2.37 | inked **RETURN TO SENDER** sticker slaps onto his lap, rides his SAM 2 mask; **the blocker's legs walk IN FRONT of it** (his SAM 2 mask) | he is the returned package, sitting on the floor | paper_slap_1 −3 |
| 2.54 | **Wrong address.** (KEEP) | — | broadcast "…rejected by…" |
| 3.36 | sticker leaves; rewind scrub (KEEP) | — | — |
| 4.67 | freeze, red glow on the blocker, **Reason: no pump fake.** (KEEP) | the blocker in the air, before the contact | crowd dips (KEEP) |
| 6.57 | inked white **impact ticks** on an arc around the ball, away from the rim; jolt | replay contact (gi f68), rhymes 1.13 | paper_slap_3 −7 |
| 6.91 | **RETURNED ✗** stamp slams (kit ink, crashIn), whips out with the picture | on the beat of Coach's track (KEEP's stamp time) | stamp_thud_2 +1 |
| 7.90 | whip → Coach drives (KEEP) | — | his track |
| 8.05 | **Send him upstairs.** | — | — |
| 9.10 | elevator panel pops in above #9: **G** | the pump fake (ball goes up, f75); the text leaves up as it arrives | — |
| 9.27 | **ghost 1** peels off him (3-frame flash) + lit button **1** at its feet; the panel ticks **↑1** | his feet leave the floor (f76–77) | whoosh_2 −13 |
| 9.3–10.17 | the number climbs **2 … 8**, one floor per ~0.1 s, slowing near the top | his measured rise, frame by frame (33 % slow-mo) | — |
| 9.67 | **ghost 5** + button **5** | he passes floor 5 (f80.7) | — |
| 10.20 | **freeze on his REAL apex (f86)**: panel **9**, screen blinks cream/red twice, ink ticks burst, **DING!** pops; red glow on #9 (KEEP signature) | apex: highest point of his measured body centre | elevator_ding_1 (real elevator) −1 |
| 10.53 | **Coach's own panel: G**, right above his head | Coach is crouched under him with the ball (ground floor) | notif_pop_1 −9 |
| 11.27–11.45 | panels leave (accelerating up), ghosts fade; spotlight releases | the unfreeze | — |
| 11.50 | **Stay downstairs.** | Coach steps through under the falling defender | — |
| 12.53 | his own **Reverse Step Through** label: **clean, no VFX** (teaching detail) | — | — |
| 13.93 | ball in the net | the make (ug f139) | — |
| 13.97–14.07 | **DELIVERED ✓** slams (same stamp family + same slam as RETURNED: the callback), starting on the first frame after the make (his label is already gone, never touched) + yellow glow on Coach (KEEP) | the make | stamp_thud_2 +1 (14.07) |
| 15.33 | end: ball through the net, Coach glowing (completed action) | — | — |

## What changed vs the KEEP, and why
- **Freeze moved f82 → f86 (his real apex).** Measured: his body centre keeps rising until f86 (the handheld camera tilts up ~10 px/frame and hides it),
  so the KEEP froze him at ~80 % height. f86 is also the better picture: #9 high in the air, Coach crouched under him facing the camera, ball at his hip.
  The rise now plays at 33 % (the elevator climbs), the freeze is 1.2 s, the step-through ends at the same time as before (12.53).
- **2-frame hit-stop** on the hook's contact (3 held manga frames instead of 2 replaced ones). Everything after shifts +0.07 s. The broadcast is not spliced (inaudible lag).
- The info-dense shipping label (Kai: props must read in 1 s) is gone. The return is an **incident on the player** (the sticker on the man on the floor) + one stamp.
- "SUCCESSFULLY" is cut from the stamp (GPT's note): the kit's DELIVERED ✓ matches the RETURNED ✗.
- "Send him upstairs." and "Stay downstairs." moved to the top (y 330) so the elevator can ride above #9's head.

## How E answers "template"
- The meter isn't a bar: it's an inked elevator (steel bezel, screws, LED digits, "COACH EXPRESS" plate) whose number is **measured from the footage**, not timed.
- The ghosts are real masked copies of #9 from the frames where he passed floors 1 and 5, laid into the current view through the measured camera motion; the live #9 stays on top.
- The sticker is composited **behind** the blocker's legs with his own mask, so it sits on the dunker, not on the screen.

## Caption
Coach Express does not deliver to the rim without a pump fake. 📦 Send him upstairs. Stay downstairs. 🛗
(alt: "He went to floor 9. I stayed on G. 📦🛗")

## Pinned comment
How many defenders did he send upstairs? 👀 (Rule check: after the pump fake you can lift your pivot foot to step through, just release the ball before it comes back down ✅)

## Deliberately left out (and why)
- **defender_brain ("Thinking… → JUMP"):** a second UI object on the same defender in the same second (stacking), and a computer is a different universe from the courier/elevator. The elevator + DING already say "he bit".
- **"He bit 👀" pill (KEEP):** it pointed at the same spot the elevator now owns; two jokes on one jump.
- **Sakuga smoke / ground slam:** the force comes from the manga frames, the real jolts and the ticks; smoke under a handheld jump would float (Harden A's finding).
- **An elevator on the NBA blocker:** it would spend the payoff in the setup. The NBA part keeps its own objects (sticker + RETURNED).
- **Ghosts of Coach's step-through:** he barely travels in this angle, so ghosts would stack into one blob (Harden A's finding). His lesson stays clean.
- **SFX on the ghost births:** the ding is the one sound of the elevator; extra ticks would clutter his music.
- Names: the blocker and the dunker are not named anywhere (the booth says "Murray", unverified on screen).

## Weak spots / for HQ to judge
- **The NBA freeze (4.67–6.00) is the KEEP's, unchanged:** red glow + "Reason: no pump fake." only, so 2.5–6.5 s is the slowest stretch (rewind, replay, a 1.3 s freeze, no new beat).
- **The ghost trail is diagonal, not a clean vertical stack:** #9 drifts right as much as he rises and the camera tilts up with him, so ghost 1 hides mostly behind ghost 5 and the live body. On a small phone the freeze (2 ghosts, 2 buttons, 2 panels, DING, red glow) is dense; it builds one beat at a time. To thin it: `GHOST_FLOORS = [5]` in `express_e_render.py`.
- **Mask edges on a pause:** SAM 2 ran at 540 px; thin fence fringes show on #9's raised hand and Coach's hairline in the freeze (softened with an eroded, blurred keep mask).
- **The floor scale is ours:** the height is measured, but "9 floors" is a chosen scale. The panel steps 8 → 9 on the freeze frame (his last 0.3 source frames before the apex). #9 riding to floor 9 is deliberate pause bait.
- The RETURN TO SENDER sticker drifts toward the right edge as the broadcast camera pans (3.1–3.4 s) before it leaves. The RETURNED stamp touches the dunker's leg as he flips (7.4–7.7 s), never his feet.
- "Stay downstairs." moved to the top and lands 0.1 s after the unfreeze (11.50; KEEP 11.32). It is on screen ~1 s.
- Inherited from the KEEP: at 13.95 the flow blend f139→f140 shows his label half-faded for one frame; the end slow-mo blur.
