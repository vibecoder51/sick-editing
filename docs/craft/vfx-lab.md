# VFX lab: anime / fighting-game / gamer layer on our footage (prototype, 2026-12-10)

Goal: test the "Anime VFX layer" and "Gamer layer" ideas from `research/parked-ideas.md` on real footage.
Third-party effects run in headless Chromium and are captured frame by frame, then composited over our numpy frames.
**Kai's direction (2026-12-10): no Japanese lettering.** Their katakana SFX are hidden in every capture. We draw English
basketball onomatopoeia ourselves (`lettering.py`), in the same inked style.

## Credits / licences
- **aura-clash-ui** by Justin Finkelman, MIT: https://github.com/finktheartist/aura-clash-ui (WebGL2 auras, Canvas2D effects).
- **sakuga-vfx** by Justin Finkelman, MIT: https://github.com/finktheartist/sakuga-vfx (Canvas2D puffs, bursts, shards).
  Their code is **not copied** into our repo. `capture.js` loads it from a local clone (`AURA_DIR` / `SAKUGA_DIR`;
  default `scratchpad/vfx/src_aura/repo`, `src_sakuga/repo`). Their `LICENSE` files stay in the clones. Our files
  credit them in the headers. If we ever vendor their files, copy their LICENSE alongside.
- **Bangers** font (SIL OFL 1.1, Google Fonts): `scripts/vfx/fonts/Bangers-Regular.ttf` + `Bangers-OFL.txt`.
- **Security / network:** I read the components before running them. Neither repo makes external calls at runtime.
  aura-clash `fetch`es only its own `sounds/*.wav` (we answer 404 and mute it), and its README has a doc-only
  `cdn.example` URL. sakuga-vfx has no fetch at all (the lettering is inline SVG paths). The harness routes **every** request:
  only the fake origin `http://vfx.local/` is served from disk, and everything else is aborted and logged in `meta.json` `blocked`.
  Result: **0 blocked requests in all 7 captures.**

## Files (all in `scripts/vfx/`)
| file | what |
|---|---|
| `capture.js` | deterministic capture harness (Node Playwright, headless Chromium) |
| `composite.py` | overlay / screen / add / glow blend at position, scale, time; full-frame B/W impact; punch; shake; video I/O + audio mux |
| `lettering.py` | inked English SFX words → RGBA still or pop-in frames (`word_image`, `word_frames`) |
| `demos/demo_{A,B,C}_*.py` | the three demo renderers (worked examples of the API) |
| `fonts/` | Bangers + OFL |

### capture.js: how it stays deterministic
- **Virtual time** comes from an init script that runs before page code. It replaces `requestAnimationFrame`, `performance.now`,
  `Date.now`, `new Date()`, `setTimeout` and `setInterval`. Each frame calls `__vt.step(1000/fps)`: due timers run in order,
  then rAF callbacks run once. **Web Animations** (`element.animate`, CSS animations and transitions, including those in shadow roots)
  are paused and driven from the virtual clock; finished ones get `.finish()` so their `onfinish` clean-up runs.
  This matters: aura-clash's SFX lettering, toast cut-in and toggle use WAAPI, which JS clock overrides alone do not catch.
- `Math.random` is a seeded PRNG (`--seed`), so the same command gives the same frames.
- **Transparent background:** `Emulation.setDefaultBackgroundColorOverride` alpha 0 gives RGBA PNGs. `--bg black` renders on
  black for add/screen blending.
- **Resolution:** both libraries cap canvas DPR at 2 (`Math.min(2, devicePixelRatio)`). With `--scale > 2` a narrow shim lifts
  that cap. It only changes 2-argument `Math.min(2|2.5, devicePixelRatio)`; I grepped and these are the only such calls. So a
  360x640 CSS viewport at scale 3 gives a crisp 1080x1920 effect at 3x size. Screenshots use CDP `captureScreenshot` with
  `clip.scale = scale`. Without the clip scale, CDP returns CSS-size PNGs even at DPR 2. That was a gotcha.
- **Triggering:** real pointer press/hold/release for the button (`mouse down` at f0, `up` at f8), and each control's public
  API for the others (`el.set(frac)` per frame for the meter, `el.setRow(i,true)`, `el.arrive(text)`). sakuga-vfx is called
  through `window.SakugaFX` (`burst / puff / shards / donut / ticks`), with no button.
- **UI chrome** is hidden by CSS injected into the control's shadow root: status line, preset chips, the button itself, the idle
  ki flame, the toast panel / dim / icons, checkbox row backgrounds and accent bar, and the meter's 1/2/3 numerals. Their
  katakana (`.sfx-pop`) are hidden unless `--set jp=1`.

```
node scripts/vfx/capture.js --list
nice -n 15 node scripts/vfx/capture.js --scene aura-impact --out DIR            # (a) 32 f, 360x640@3
nice -n 15 node scripts/vfx/capture.js --scene aura-meter --out DIR --frames 75 --set t1=12 --set t2=24 --set t3=35   # (b) level frames
nice -n 15 node scripts/vfx/capture.js --scene aura-cutin --out DIR [--set text="WHERE DID HE LEARN THAT?"] [--set card=0]   # (c)
nice -n 15 node scripts/vfx/capture.js --scene aura-combo --out DIR [--set items="A|B|C" --set tags="x|y|z" --set pill="..."]  # (d)
nice -n 15 node scripts/vfx/capture.js --scene aura-shatter --out DIR           # (e) 270x480@4
nice -n 15 node scripts/vfx/capture.js --scene sakuga-don --out DIR [--set x=270 --set y=520 --set k=2]   # (f) burst+puffs (no ドン!)
```
Output: `DIR/f0000.png …` (1080x1920 RGBA) + `meta.json` (fps, size, events, blocked URLs, console errors, speed).
Standalone captures from this run: `scratchpad/vfx/cap/<scene>/`; strips in `deliverables/vfx/standalone/*_strip.jpg`.

### composite.py
```python
from composite import Layer, overlay, impact_bw, punch, shake, Writer, read_frames
fx = Layer("cap/aura-impact")                       # or Layer(list_of_PIL_RGBA)
fr = overlay(fr, fx.get(i), x, y, scale=0.9, mode="over"|"screen"|"add"|"glow", opacity=1, anchor=(ax, ay))
fr = impact_bw(fr, phase=0|1, center=(x, y))        # full-frame 2-frame manga impact (inverted, then stark) + speed lines
```
`anchor` = the point in the capture (layer px) that lands on (x, y). Use the control's position in the capture, e.g. impact
(540, 883) and meter bar centre (537, 1245). Resizing is premultiplied, so there are no dark fringes. CLI (keeps the base audio):
`python3 composite.py base.mp4 out.mp4 --layer DIR@T:X,Y:SCALE:MODE[:OP] --bw 1.50,1.533`

### lettering.py
`word_frames("DENIED!", n, style="denied", size=200, tilt=-9, exit_frames=6)` returns n RGBA frames: a squash-and-stretch pop
(0.35x1.55 → 1.18x0.88 → settle in 6 f, full opacity from frame 1), a tremble on twos while held, and an ease-in exit (up +
flatten + fade helper). The look: staggered Bangers letters (first letter 1.15x), ink outline, white paper rim, gradient fill,
offset halftone drop shadow, skew -12°, tilt. Styles: impact, gold, ice, denied, hype, ink. Words in use: block DENIED! /
REJECTED!, ankles SNAP! / CRACK!, crossover SKRRT!, dunk BOOM! / SLAM!, swish SWISH!, power-up RUMBLE... / LOADING...
(`WORDS` dict). 45 frames take 0.25 s.

## Render speed (4 shared cores, everything under `nice -n 15` while other renders ran)
| step | speed |
|---|---|
| sakuga capture (Canvas2D) | 0.10–0.22 s/frame |
| aura capture (WebGL2 via SwiftShader) | 0.29–0.68 s/frame (meter at LV.3 is the heaviest; impact at 3x 0.43; shatter at 4x 0.37) |
| lettering | ~5 ms/frame |
| demo A (90 f, impact_bw + layer) | 39 s |
| demo B (112 f, meter layer + glass band) | 42 s |
| demo C (149 f, PIL HUD + badge + shatter) | 10 s |
Startup is about 3–5 s per capture. A typical effect (30–75 frames) takes 10–50 s.

## The demos (`scratchpad/deliverables/vfx/`, each with `_sheet.jpg`; gates.py: all PASS)
**A) `demo_A_block_impact.mp4`** (3.0 s, @nba VIDEO_ID, real broadcast audio, picture and sound in sync)
The blocker's hand meets the ball on **gi F69** (60 fps). That is 3 frames later than N8's F66 freeze, verified frame by frame.
Output frames 34–35 are the 2-frame B/W impact: inverted, then stark, with radial speed lines, done on the footage itself.
aura-clash's own impact disk sits on top, and its pressure rings close in on the ball for the 8 frames before contact. After the hit the
flare is screen-blended and fades over 8 f, so it never hides the block. A decaying shake follows, and **DENIED!** pops on the
frosted band that hides the burned caption. MOTION 18.6 is above the human band: the broadcast camera and the flash.
Verdict: **the best result.** The B/W impact frame is the single strongest effect on footage.

**B) `demo_B_power_up.mp4`** (3.7 s, ladder rung 3 F153–F264, his track)
aura-clash meter on a frosted band over his burned "NBA / 3 4 5 steps" header. **LV.1 on PICK UP (F201), LV.2 on STEP 1
(F213), LV.3 MAX on STEP 2 (F224)**, with our step chips "0 STEP / STEP 1 / STEP 2" lighting under the segments and
RUMBLE... during LV.2. The HUD leaves upward (accelExit) at F240, before the camera looks up at the rim. **SWISH!** lands as
the ball drops through (F256–264). Verdict: works and reads as a power-up. The LV.2/LV.3 B/W impact disks cover Coach's
head for 2 frames each, which is acceptable as a flash. The chips are small: bump them to about 56 px for phones. MOTION 17.0 is high.

**C) `demo_C_gamer_layer.mp4`** (5.0 s, Simon post: outdoor src 2.47–4.77 s → indoor replay 6.0–7.6 s + 1.0 s live freeze)
Our own **COMBO INPUT** panel sits over the burned profile card (x 57–540, y 1246–1490). It logs ↙ STEP 1 (2.9 s), ↘ STEP 2
(3.4 s), ↙ STEP 3 (4.0 s) and RS ↖ CROSSOVER (4.33 s), and the hit counter goes 1 → 3 "HIT COMBO!". **SKRRT!** lands on the crossover. Cut to the
indoor replay: as Simon's legs give (7.2 s), the aura-clash **crystal shatter** hits his ankles with **SNAP!**. On the floor (7.3 s) our
**🏅 BADGE UNLOCKED · ANKLE ASSASSIN** card (LEGEND tier chip) drops in with snapSettle. The end freeze stays alive with a
slow push and a light sweep. The burned "@upromotraining Hesi Moves & Drills" credit stays visible.
Verdict: **the most "shareable" concept.** The badge card reads instantly. The HUD's arrow caps are a bit small.

## NBA 2K facts used (verified 2026-12-10; NBA 2K27 is the current game)
- **Pro Stick / right stick dribble moves** (2K26 guides): crossover = RS up-left, quick release; hesitation / in-and-out
  = RS right, quick release; step back = RS down, quick release; between the legs = RS left; behind the back = RS down-left.
  Sources: [magicgameworld PS5 controls](https://www.magicgameworld.com/nba-2k26-ps5-controls-guide/),
  [nba.2k.com 2K26 gameplay guide](https://nba.2k.com/2k26/game-guide/gameplay/) (403 to our fetcher; summarised via search),
  [Operation Sports dribble tutorial](https://www.operationsports.com/the-ultimate-dribble-tutorial-for-nba-2k26).
  ⚠️ Guides disagree on some directions (Operation Sports puts the front crossover at "up-left or up-right" and between-the-legs at "left/right").
  Only the crossover input (RS ↖) is shown as a "real 2K" input. The footsteps use fighting-game arrows as obvious parody.
- **Badge:** "Ankle Assassin" = "Increases the ability to break down the defender or cross them up". It exists in 2K26 and
  is listed for 2K27 (tiers Bronze/Silver/Gold/HoF/Legend). The 2K27 list adds a defensive counter, **Ankle Braces**.
  Sources: [hoopsgamers 2K27 badge descriptions](https://hoopsgamers.com/nba-2k-badge-descriptions),
  [NBA2KLab Ankle Assassin](https://www.nba2klab.com/badges-2k26/ankle-assassin),
  [Destructoid 2K26 badge requirements](https://www.destructoid.com/all-nba-2k26-badge-requirements-for-every-build/).
- Guardrail kept: our own card and HUD design, no 2K / EA / FIFA logos, fonts or UI assets. Using a game's badge *name* as a
  reference is a judgement call for Kai. The generic fallback is "ANKLE BREAKER".

## What works / what to avoid
✅ **Works best on footage:** (1) the full-frame **2-frame B/W impact** on the exact contact frame (ours, after aura-clash); (2)
inked **English SFX** with a squash pop; (3) **badge-unlock card**; (4) aura **meter** as a 3-level power-up synced to steps;
(5) aura **crystal shatter** at a body point (crisp at 4x).
✅ Keep real time and real audio. Impact frames *replace* frames (no hit-stop), so sound stays in sync.
⚠️ **Avoid:** big WebGL flares sitting on the action (they hid the block until I faded them in screen mode); their small UI
widgets as-is (the checkbox "combo" list and the toast card read as app UI, not game. Use them only as texture, or build ours);
sakuga's pastel-lavender palette (it reads as cute UI, not hype. Fine for comedy beats); more than one SFX word on screen at once;
effects over the rim during a make (exit the HUD first); the libraries' katakana (Kai: English only).
⚠️ Capture gotchas: CDP screenshots need `clip.scale` for device pixels; WAAPI must be driven too, not only rAF; the
effect canvas is anchored to the control, so composite with `anchor=`; the meter's level fires one frame before `t1/t2/t3`.
Next: rating-card upgrade (FUT-style DRIBBLING 87 → 99) and skill-move stars as our own PIL designs; SAM 2 mask so auras sit
behind/around a player instead of on top.

## Document cards (`scripts/vfx/doc_cards.py`, 2026-12-10)
The Coach Universe props. There is one engine (`DocCard`) and three templates. Each one returns RGBA over
time, so any builder can composite it. All are our own designs with no real airline, courier or insurer marks. Fonts: **Inter** (SIL
OFL 1.1, bundled as `scripts/vfx/fonts/Inter-{Black,ExtraBold,Bold,SemiBold,SemiBoldItalic}.otf` + `Inter-OFL.txt`). Every
string is ≥ 30 px at scale 1, values are 36–46 px, and cards are 470–480 px wide (44 % of 1080). Long values shrink, then wrap to 2 lines.
```python
from doc_cards import boarding_pass, shipping_label, claim_form, stamp, RED, GREEN
card = boarding_pass(frm="3PT", to="RIM", traveler="LaMelo", package="Extended stay", gate="1",
                     status="Breakfast included", corner="bl", scale=0.92, t_in=0.2, t_route=0.62, t_out=2.72)
card = shipping_label(item="Two points", delivery="Unsuccessful", reason="No pump fake",
                      corner="br", t_in=0.2, t_stamp=1.10, t_out=2.72)          # stamp_word="RETURNED"
card = claim_form(incident="Crossover", excuse='"I slipped."', evidence="Replay available",
                  note=None, corner="bl", t_in=0.2, t_stamp=1.15, t_out=2.72)  # stamp_word="CLAIM\nDENIED"
fr = card.over(fr, t)            # float32 RGB numpy frame, t = seconds on your timeline
im, (x, y) = card.layer(t)       # tight PIL RGBA + top-left (None, None when off screen)
full = card.frame(t)             # full 1080x1920 RGBA;  card.frames(n, fps=30) -> list for composite.Layer
s = stamp("DELIVERED ✓", GREEN, size=90, angle=-12)     # generic inked stamp still (✓ is drawn, cap height)
```
- **Placement:** `corner` = tl | tr | bl | br | c inside safe margins (left 48, right 56, top 300, bottom 380 px, so the bottom
  caption UI stays clear), or `x=, y=` = the card centre. Other options: `scale`, `tilt` (resting angle, default -2°),
  `enter` / `exit` = left | right | up | down (default: from the nearest side), and `t_out=None` to keep the card on screen.
- **Motion (docs/11):** the entrance is a slide plus a 9° turn with `softLand` over 0.40 s. It starts about 80 % off screen, so frame 1 already shows an
  edge moving in, and a smear along the travel covers the fast frames. Opacity is only a 4 f helper. The hold stays alive with a slow creep (+0.7°, +1.2 %).
  The exit is `accelExit` over 0.43 s, fully off screen and at full speed on its last frame.
  **The stamp is the film's one spring:** it starts as a ghost at 1.8× and slams down with `crashIn` (presses to about 0.86×, relaxes to 1). On
  `card.impact_t` (= t_stamp + 1 f) **the card only** dips 4.5 % and shakes for 12 f (13 px, ±1.5°, decaying). Cut or put a sound hit
  on `impact_t`. `stamp_at=(fx, fy)` moves the stamp, and any template takes `stamp_word` / `stamp_colour` / `t_stamp`.
- **Boarding pass:** the route line draws FROM → TO with a code-drawn plane (`softInOut`, `dur_route` 0.9 s). The destination
  dot lands from oversize. `code` and `stub_note` fill the stub (default "NON-REFUNDABLE"). Barcodes are decorative and seeded by
  the text, so they stay stable for each episode.
- **Ink:** the stamp has rough edges, speckle holes, uneven pressure and flecks. It uses Inter Black, tracked, with a double border.
  `halo` (0.7) adds a faint paper edge so the word stays readable where it lands on printed text.
- **Demos:** `scripts/vfx/demos/demo_D_doc_cards.py` renders `scratchpad/deliverables/doccards/card_{boarding_pass,returns_label,
  ankle_insurance}.mp4` plus `_sheet.jpg`. Each uses ladder footage c0153–c0264 (3.73 s, real audio, ends on the make), and
  the cards leave before the ball reaches the rim. gates.py: all PASS. MOTION is about 15.5, above the human band, because the handheld footage itself is
  high-motion. Speed is about 0.2 s/frame under `nice -n 15` (112 f ≈ 23 s). Stills: `python3 doc_cards.py stills OUTDIR`.
- **Verdict:** all three read at a glance and feel like props from one fictional company universe. The RETURNED slam is the strongest moment.
  At 44 % width a card always covers part of a centred player, so use `scale` 0.8–0.9 and the corner that is free in the
  shot. Next templates (same engine): Accounts Receivable invoice, Tech Support patch note, Field Notes specimen card.

## Court lock + floor FX: the footage engine (builder A, Harden hero, 2026-12-13)
Law (GPT consult #2 + HQ): the basketball triggers the effect, the effect is MADE FROM measured footage, it delivers the joke.
Code: `scripts/edits/court_lock.py` (floor-plane lock) + `scripts/vfx/floor_fx.py` (props ON the court) + `scripts/edits/harden_hero_render.py`.

**court_lock.py**: corners only on the floor (below a horizon, outside burned UI boxes, outside dilated SAM 2 player masks),
LK + forward-backward check, RANSAC homography per step, chained, then each frame re-anchored to the reference with ECC on the
floor mask (no drift). `--model homography|affine|similarity`. `--check` draws a REF-frame grid into every frame. Verify with an
overlay: warp frame t into the ref and blend; court lines must be single, not doubled (`hero/study/align_check.py` pattern).

| shot (Harden @nba / Coach VIDEO_ID) | lock | verdict |
|---|---|---|
| overhead replay f338-387 (pan ~400 px) | ECC rho 0.87-0.93; sub-pixel phase-correlation drift at floor points within about ±1 px, no systematic slide | **SOLID: use the floor layer** |
| wide live shot f3-96 | floor lines coincide; rho 0.37-0.6 (crowd/bench/score bug) | usable on the floor area only |
| baseline replay f388-430 (pan + zoom, big ref in the foreground) | rho 0.57-0.9 | medium: not used |
| Coach take A (indoor, wide-angle, Simon falls into the lens) | lines double by 15-50 px even over 3-6 frames | **NO floor layer** (only static work on a freeze) |
| Coach outdoor A (1·2·3) / B (Pap) | handheld drift ~30 px / rotation ±7°; similarity lock ±10-20 px | NO floor layer |
Gotchas: burned screen-static text (titles, Coach's labels) votes for "no motion": exclude it or use a patched frame set. Wood-plank
grain makes template/phase checks ambiguous along the grain: read the sub-pixel signed offsets, ignore lone outliers.
SAM 2 on overlapping players: a click can land on the OTHER player (our "Harden" click at f346 was Johnson's head) → overlay every
mask track before use; give each player head + torso + legs clicks plus negative clicks on the other player.

**floor_fx.py**: `FloorLayer` (decals in REF px, warped per frame by inv(H)), `tape_decal` (crime tape LYING on the court,
seamless kit tile `TAPE_CUT`, unrolls with `reveal`), `chalk_outline` (rough chalk traced from a REAL silhouette mask, drawn along
the perimeter), `plant` (upright cone standing at a floor point, scaled by the homography Jacobian, contact shadow), `ghost`
(chronophotography: a masked player from frame k warped into the current view through the floor plane). Live players are put back
on top with their masks, so tape, chalk, cones and ghosts sit UNDER feet and bodies.

**What the overhead proved:** ghost freezes of Johnson's collapse (stand → slip → buckle) left on the court as the replay passes
them; evidence cones where his shoes really were (red-shoe detection inside his mask, mapped to court space: right shoe planted at
f346, slid ~490 ref px by f368 = the ankle slip, measured); chalk traced from his real f368 silhouette, then the replay resumes and
he slides OUT of his own outline while it stays glued to the boards (a gag no template can make); CASE OPEN stamped INTO the floor
at a spot chosen by an occupancy map (players f370-387 + key evidence), so nobody walks over the word.
Cones drop when the foot LEAVES the spot (a cone dropped while the live shoe is still there reads as a cone under his foot).
