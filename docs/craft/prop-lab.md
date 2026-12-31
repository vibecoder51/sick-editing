# Prop Lab: why props grab attention (2026-12-11, for Props v2)

Kai: "The ideas are good, the execution is poor. The props are bland and boring." The old PIL cards were about 25 % of the
frame wide. They were flat, clean and generic, so the eye read them as a UI box rather than a THING. Status: practical
hypotheses from psychology and editing craft. None of it is proven on Coach's page yet; we test it with Kai's A/B picks.

## 1. What makes a prop grab the eye
- **Isolation (Von Restorff, 1933):** the one item that differs from its surroundings gets noticed and remembered. The
  difference can be colour, size, shape or texture. **The rule is contrast with the CONTEXT:** basketball footage is busy,
  dark (arenas) or wood-brown and blue (gyms), so a saturated yellow or red object, or a bright cream sheet of paper, is the
  standout. Kai's "yellow umbrella, red car" is exactly this. The only hard rule: there must be more "consistent" things
  than standouts, so use one prop per beat, never three.
- **Pattern interrupt:** each new thing that MOVES on screen resets attention. A prop that **arrives by moving** (thrown,
  slapped, stamped) beats one that fades in, and the hit should land on a real sound (the crowd, "King!").
- **Scale:** small cards read as captions. Props v2 are 50–60 % of the frame width, with the main joke at 70–110 px type
  (about 3–5 mm tall on a phone).
- **Physicality:** paper grain, fibres, crumple, folds, a real two-part drop shadow, a slight 3D tilt and ink that bleeds
  read as "a real object was thrown at the camera". Flat vector reads as "an app overlay". Weight comes from motion:
  it falls accelerating, squashes, the shadow snaps tight, it gives a micro-bounce, and the camera shakes a little.
- **Instant recognizability:** objects everyone has held (a parking ticket under a wiper, police tape, a red FINAL NOTICE,
  a boarding pass, a polaroid) skip reading entirely. The brain knows the genre in about 200 ms, so the joke only needs
  ONE word on top (TRAVELING ☒, DENIED, PAST DUE). This also passes the non-native test: the object IS the joke.

## 2. How strong short-form editors make on-screen objects pop
- The text pops when it is relevant (a keyword on the spoken word, the stamp on the sound hit). Calm or frozen frames
  carry the dense content, and busy action carries none. **We put props on freezes and reactions, never over the ball, rim or feet.**
- Light text on dark or dark on light, plus an outline or shadow. Comic and sticker styles use thick black outlines and
  hard offset shadows, so they survive any background.
- One quick move to enter: pop or scale, slide, slam. In the sakuga look, a 2-frame black and white "impact frame" plus
  speed lines on the hit, then hold still. Our motion law (docs/11) already says: arrive by moving, one spring, no dead frame.

## 3. Pause bait (fine print that rewards a pause or a rewatch)
- The "freeze-frame bonus" is an old TV and animation trick: content readable only on pause. Fans hunt it, and comment
  sections fill with "who else paused to read this". Platforms show these pauses and rewinds as rewatch spikes.
  (The "28 % more rewatches" figures in marketing blogs are unverified, so we do not cite them.)
- Recipe: **one** line of fine print, small (15–17 px) but crisp, deadpan, and TRUE to the clip, with the joke at the end.
  Examples in v2: "Terms: steps after the gather are complimentary." · "Appeals are reviewed by the refs' union the day after the
  game. The 3 points still count." (true: AP, Oct 22, 2026) · "Witness statements (all 19,068 of them): 'Ooooh.'" · "If you have
  already paid, please ignore this notice. (You have not.)"
- Dense but tidy works too: a checkbox list (EXPIRED METER · DOUBLE PARKING · ☒ TRAVELING · CARRYING · GOALTENDING) invites a
  pause and a "they forgot ☐ CARRY" comment. Comments that make the commenter look smart are the comment-farming lever.

## 4. Rules we keep
Never cover the action (ball, rim, feet). No frosted or blur bands. A box is always bigger than its text. Real sound only.
The joke must be visual, not wordplay. One prop per beat, and the main joke must be readable in about 1.5 s.

## 5. What we built → `scripts/vfx/props_v2/` (HTML/CSS/GSAP, rendered transparent, composited in Python)
Two directions per prop: **REAL OBJECT** (paper, stamp, pen, coffee ring, polaroid, wiper, tape, weight) and **LOUD**
(yellow/red/black comic sticker, halftone, speed lines, 3 sakuga hits). Test clips are in `deliverables/proplab/`, the
GPT image prompts in `deliverables/proplab/gpt-image-prompts.md`.

Sources: [Von Restorff effect (Wikipedia)](https://en.wikipedia.org/wiki/Von_Restorff_effect) ·
[Laws of UX: Von Restorff](https://lawsofux.com/von-restorff-effect) ·
[TV Tropes: Freeze-Frame Bonus](https://tvtropes.org/pmwiki/pmwiki.php/Main/FreezeFrameBonus) ·
[CapCut: text timing and viewer attention](https://www.capcut.com/create/caption-timing-viewer-attention) ·
[earnedits: animated text as a pattern interrupt](https://earnedits.com/?p=5641)
