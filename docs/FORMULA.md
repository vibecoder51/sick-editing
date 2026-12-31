# THE FORMULA: what turns a clip into a banger

Proven on client #1 (Dec 2026). Kai on Harden hero B: **"omg FINALLY!!!!! this one is an INSTA send… you nailed the
formula."** Kai on the footage-engine ghosts: **"this ghost one, two, three is fucking insane. IN-SANE!!!"**
Gold-standard recipe: `examples/hero_b/` (+ `examples/hero_c/` = B with the ghosts).

## The principle
**The footage triggers the animation. The animation delivers the joke. The joke teaches.**
(For brands: the joke sells the product truth. Same machine.)

## The 7 rules
1. **One universe, one story.** Part 1 (the famous/hook footage) sets it up, part 2 (the client) pays it off, and a
   callback closes it on the client's own word or move. Harden: the NBA part is the crime, Coach earns the badge, CASE
   CLOSED lands on his word "shoe".
2. **Chain the beats, never stack them.** One new thing every 0.15–0.7 s: impact → drain → snap → tape → chalk → cone →
   stamp. Five things landing at once, then nothing = the old failure.
3. **Every effect has a cause in a real frame or word:** the impact on the contact frame, the bar draining on the real
   stumble frames, the slam on the hip hit, the stamp on the booth's "sauce". No cause, no effect.
4. **Turn generic game UI into a JOKE OBJECT in one ink style.** The health bar became a cartoon bone labelled ANKLES
   that SNAPS. The achievement badge became an inked sheriff star (police + game in one) with the snapped bone as its
   emblem. One motif ties the layers. Generic battery bars, tracking phones, stock stamps and comic explosions look
   like a thousand templates.
5. **VFX lab for force, ink props for punchlines.** Manga B/W impact frames (2–3 held frames), slams composited BEHIND
   the player with his own mask, focus lines behind a player. Hand-inked objects (jar, boot, ticket, stamps) only as
   punchlines.
6. **Fix the frame first.** Freeze on the brightest, closest angle. Reframe if it serves the joke.
7. **HQ reviews every frame before the client or Kai sees anything.**

## The signature effect: GHOST FREEZES 1·2·3 (chronophotography)
- Real masked copies of the player left behind at key frames, numbered, aligned to the floor through camera pans
  (`scripts/edits/court_lock.py` + `scripts/vfx/floor_fx.py: ghost(), plant()`).
- Add evidence: numbered cones/pins on REAL contacts (foot plants, hand contacts), a chalk outline traced from the
  player's REAL silhouette, and then the live player slides out of his own outline.
- Grey the court except the live player and the evidence, so it reads on a phone.
- Variations that worked: LaMelo, a ghost + map pin per real foot plant 1·2·3·4, then a dotted flight route and a plane
  (the travel = the trip). Express, elevator floors from the defender's MEASURED jump height + ghosts at floors.
  Carry, ghosts of the falling defender + one clear hand freeze.
- Limits: floor-lock only on broadcast or steady shots (±1 px); handheld phone clips drift 15–50 px → screen-space
  ghosts there. When a player falls in place, the ghosts overlap → spread the number badges (head/feet/seat).

## Comedy rules
- **Incidents, not documents.** A prop is an event that happens TO someone (parking boot clamps the shoe, the jar
  rattles empty), not a paper to read.
- **Cause → reaction → callback.** The cause can be audio (the ref/booth saying "travel").
- **One-second test.** If a joke needs explaining, it's dead (the moth over the jar = killed: "how do moths relate to
  basketball?").
- **Make the rule visible before the verdict.** "CARRY = HAND UNDER THE BALL" card, then evidence, then APPEAL DENIED.
  A smart viewer who doesn't know the rule must still get it.
- **Text is welcome when witty and well designed** (a pause-to-read is a good signal). Boring, explaining text is banned.
- Bait, never lie. Real dates, verified names, real step counts.

## Hooks and structure
- Frame 1 already moving; a conflict/question hook with one yellow word ("His ankles filed / a **police report**.").
- Let the famous moment LAND (~3–5 s) before turning to the lesson.
- Rhyme hook and payoff (1·2·3 ghosts rhyme with Coach's "THREE STEPS").
- End on a completed action on camera (ball through the net, defender on the floor). Never on a release.
- 11–18 s worked. A question on screen pulls ~7× more comments than an answer.

## Look
- One ink language: thick wobbly black brush, flat yellow/cream/red/black, one soft shadow (`examples/hero_b/ink_kit.py`).
- LOVED: hand-inked comic props (`assets/style-refs/INK_*_LOVED`). REJECTED: glossy AI renders ("AI slop").
- Own designs only: no league/game/brand logos, fonts or interfaces.

Deeper: `docs/craft/gpt-consult-2026-12-13.md`, `docs/craft/gpt-motion-lab-v2-2026-12-13.md`.
