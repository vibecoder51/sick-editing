# 11 — Motion-design rules (our law for every render)

Distilled for OUR job (vertical 9–15 s basketball edits: world hook → freeze/spotlight → Coach payoff → completed
action) from **motionmaxxing** (github.com/Tejashmakwana/motionmaxxing, Apache-2.0: ~4,300 moves measured frame by
frame in 53 professional motion moments) + our own craft laws from Kai's reviews.
Code: `scripts/edits/eases.py` (the 12 measured eases), `scripts/edits/gates.py` (scripted gates).
Format: WHEN → DO — because. Frames are at 30 fps (×2 at 60 fps).

## A. Timing and eases (measured)
1. **WHEN** you set a duration with no other reason → **DO** entries 12 f (0.40 s), opacity helpers 6 f, blur 7 f,
   exits 13–14 f. — *because* these are the pro medians; 20–30 f ease-outs on everything = slow, "AI" feel.
2. **WHEN** something lands → **DO** ease OUT: `softLand` 12 f (labels, text rises), `glide` 10 f (medium moves),
   `snapSettle` 11 f for the HERO (hook word, verdict, end question). — *because* 58% of pro landings put 60–72%
   of travel in the first 4 frames: it reads heavy and certain.
3. **WHEN** something leaves → **DO** ease IN: `accelExit` 13 f / `crashOut` 17 f, end at peak speed on the cut.
   — *because* an accelerating exit is "thrown away" and leaves no dead frame.
4. **WHEN** you want bounce → **DO** `popOver` (peak 1.08 late, at t 0.72), at most ~1 in 8 moves in the hook.
   Pros overshoot on under 9% of moves. **ONE visible spring per film** — spend it on the payoff
   (the make / the defender hitting the floor / the verdict). — *because* springs on everything = AI default.
   ⚠️ Change from our old pipeline: our step labels all spring in. Now: labels = `snapSettle`/`softLand`, no wobble.
5. **WHEN** a word SLAMS (hook) → **DO** `crashIn` (touches the mark at once, passes to 1.18, relaxes by t 0.9)
   or arrive from oversize with `snapSettle`. — *because* that is the measured slam shape.

## B. Arrival, emphasis, focus
6. **Arrive by moving, never by fading.** An entry spends two decaying channels at once (offset/scale + blur);
   opacity is only a 4–6 f helper (0.12–0.3 → 1). Pros: 3,392 transform moves vs 584 opacity fades.
7. **Arrive from oversize, never grow from zero.** Hook word 1.7–3.5× → 1.0 with `snapSettle`; nothing scales up from 0.
   **Spend scale once per film** — one giant arrival (the hook); everything after is smaller; the ending gets smaller.
8. **One focal point per frame** (the spotlight player OR the hook word, max 3 things). Big needs small around it.
9. **One accent colour with one meaning** (our yellow keyword). Second signal colour only for verdicts
   (green ✅ / red ❌). Emphasis = size or colour on one word, never bold-everything.
10. **RGB split** (cyan/yellow ±10 px) on the FIRST hook word only, peak 1–4 f, gone by 9 f. — *because* it reads as
    speed and is spent where it matters.

## C. Words on screen
11. **Hook words land 2–4 f apart (0.07–0.12 s) with ±40% jitter** — never a metronome. Headline words 4–6 f.
12. Each word enters offset + `softLand` (first/hero word `snapSettle`), **no overshoot, no opacity ramp**.
13. **Replacing a phrase:** exits faster than entries, overlap ~2 f; when a thought ends, **hard-swap in one frame**
    ("the cut is the beat").
14. Hook copy = damage words (SAVAGE, BROKE, COOKED, ENDED, NASTY) — see `docs/10-lesson-hook-map.md`.
    Never slogan copy: "Unlock", "Not just X, it's Y", triplets of one-word sentences.

## D. Cuts and transitions
15. **Cut on motion, never on rest.** Cuts land mid-move; every shot starts already moving (our hit skeleton:
    action in frame 1).
16. **Author each cut as a pair:** A's last 6 frames + B's first 6 frames share something concrete — the direction of
    travel (whip goes the same way the player drives), the ball's screen position, the spotlight's colour.
17. **Whip:** entry half `whip` 7–8 f (peak speed early), departing half `accelExit` 6–10 f ending at peak speed ON
    the cut. Directional smear grows 3 → 65 px in the last 3–5 f (100–140 px on a whip-out); incoming side starts at
    ≥ the outgoing blur and resolves over ~8 f.
18. **No white flash, no crossfade between scenes.** (Audio may crossfade ~0.15 s; pictures cut or whip.)
    ⚠️ Our old whips add a flash — test without it.
19. **Camera punch-in** = one-frame snap (×1.3–1.8) + `softLand` tail 9–18 f. **Push** = `glide`/`cruise` 10–22 f.
    **Pull-off** = `accelExit` 13–17 f.

## E. Blur grammar — pick ONE per film
20. For our high-energy sports edits: **smear** grammar. A fast move gets blur along its travel axis on the FIRST
    frame of the move, halving each frame (20 → 4 → 2 → 0 px over 3 f) + 1–3 trail copies at alpha 0.22/0.12/0.06.
    Keep the smear length ≤ ~0.15 × width. Never mix with camera-shutter blur (double blur).
21. Blur is also a **focus** tool: background rack-focus 0.7 → 10 px over ~0.7 s while the type stays crisp
    (= our spotlight freeze). Pull focus back by blur, not by opacity.

## F. Holds, freezes, endings
22. **No dead frame.** Anything held > 3 f keeps one living thing: Ken Burns creep 0.5–1% scale (linear `cruise`),
    a glow pulse, light sweep, drifting particles. (gates.py G2 catches dead runs.)
23. A **designed breath** of 0.6–1.5 s right before the payoff is good (the freeze + "THIS is where he lost").
    The payoff the viewer must read may be still for < 1 s.
24. **Inside the film, end each shot on a peak** (peak velocity) so the next shot inherits momentum.
25. **The FILM ends on the completed action** (ball through the net / defender down — Kai's law) + an end hold
    **≤ 1.4 s** with something alive, loop-friendly. Never a held end card, never a logo/URL footer.

## G. Sound
26. Real sound only (Kai's law). Cut picture on the beat or on a hit in the real audio (crowd roar, sneaker squeak,
    net swish). 30 ms audio fades at every cut — no pops. Keep loudness consistent between the hook clip and Coach's
    track (gates.py prints mean dB; our old A draft was 12 dB quieter than B).

## H. Never ship
HUD/chrome (corner labels, "Part 1", counters, timecodes, progress bars) · held deck layouts · invented stats ·
slogan copy · fades between every beat · springs on everything · a frozen frame with nothing alive · an end card
held > 1.4 s · a render nobody looked at.

## H2. Ban list (charlie947 + Emil Kowalski) — with OUR exceptions
- ❌ Typewriter text, gradient text, purple→blue grounds, bounce on everything, ease-in on an entrance.
- ❌ Glow as decoration. ✅ EXCEPTION: the spotlight glow edge on the chosen player in a freeze — Kai approved it
  ("YOU made this red highlight?") because it does a job (points the eye). One glow per freeze, nowhere else.
- ✅ The hook lands inside the first 3 s; an empty first frame = cut it.
- Optional "on twos" (2-frame holds) only for a hand-made look — not for footage.

## I. Gates (run `python3 scripts/edits/gates.py draft.mp4 --expect <s>` on every draft; quote the numbers)
| Gate | Pass |
|---|---|
| G0 | decodes, not blank, picture moves, length as planned, audio present and not silent |
| G2 | no run of > 3 identical frames (freezes must have a living element) |
| G3 | end still ≤ 1.4 s |
| END | last 1.0 s shows the completed action (confirm on the contact sheet) |
| MOTION | mean frame motion vs human band 4.4–9.8 (median 6.8) — a question: too frantic / too dead? |
