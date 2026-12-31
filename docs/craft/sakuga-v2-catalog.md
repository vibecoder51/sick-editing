# sakuga-vfx V2: catalog for Coach videos (VFX lab, 2026-12-11)

Source: **sakuga-vfx** by Justin Finkelman, MIT, https://github.com/finktheartist/sakuga-vfx (V2, commit `7528b25`, 2026-12-10).
The README says "31 controls". The repo ships **30 web components** (11 classic + 19 V2; its own test checks 30). The 31st is the
skill's starter like-button. There are 38 brushed katakana words and about 45 FX primitives on `window.SakugaFX`.

**Status:** every control and 12 raw FX are captured, and each has a strip in `research/assets/sakuga-v2/<name>.png`. The top 8 are
ported to Python (`scripts/vfx/sakuga_v2/effects.py`), each with a 3 to 3.4 s demo on Coach's own footage. Gates: **8/8 PASS**.
Proven = captured, rendered, gates passed. **Hypothesis** = every comment idea below (Kai has not reviewed them yet, so no numbers).

## How we use it (tools in `scripts/vfx/sakuga_v2/`)
| file | what |
|---|---|
| `capture_v2.js` | headless Chromium capture. It reuses the virtual clock from `../capture.js` (rAF, timers, Date, WAAPI, seeded random). **Every non-local request is aborted and logged.** Result: 0 blocked requests and 0 page errors in all 42 scenes. **Katakana off:** each word in `SakugaFX.words` becomes a getter that draws nothing and logs `{f, word}` into `meta.json`. |
| `scenes.js` | one scene per control (which method fires on which frame) + 12 raw FX scenes + the `THEMES` recolour table |
| `strip.py` | catalog strip: 8 frames + each SFX frame, union-cropped, on a checker |
| `fx.py` | `Sakuga(scene, theme, x, y, scale, t_in, t_out, pop, set={...})` returns an RGBA layer on your timeline. It is cached by params + scene code. Logged katakana come out as **English lettering** (`KATAKANA_EN`, our `lettering.py`). `Word`, `label`, `pop_in` are helpers. |
| `effects.py` | the TOP 8 as named basketball effects (below) |
| `demos.py` | the 8 demo renders + gates. Footage is not in git; the docstring has the TikTok IDs. |

```bash
node scripts/vfx/sakuga_v2/capture_v2.js --list
node scripts/vfx/sakuga_v2/capture_v2.js --scene dial --out DIR --set theme=fire            # any control, any theme
node scripts/vfx/sakuga_v2/capture_v2.js --scene otp --out DIR --set code=0007 --set at=10,20,30,40
python3 scripts/vfx/sakuga_v2/strip.py DIR out.png --title dial
python3 scripts/vfx/sakuga_v2/demos.py FOOTAGE_DIR OUT_DIR [name ...]
```
Setup: Node + Playwright (preinstalled), `pip install opencv-python-headless`. Clone their repo into an empty folder and set
`SAKUGA_DIR` to it. Their code is never copied into our repo.

### Recolour (proven: `recolour_themes.png`, all 7 themes on the dial + star-rating, nova gleam included)
`--set theme=paper|court|fire|ice|gold|toxic|ink` (or `Sakuga(..., theme=)`). Fine control:
- `--set pal.fill=#fff pal.shade=… pal.shadeDeep=… pal.line=… pal.accent=… pal.ink=…` sets the canvas FX palette (`SakugaFX.P`, mutable at runtime).
- `--set var.sk-acc=#ff2d55` (any `--sk-*`) sets the control CSS (`--sk-card, --sk-ink, --sk-soft, --sk-pri, --sk-acc, --sk-fill, --sk-dim, --sk-track`).
- **court** = basketball orange/red, **fire** = speed, **gold** = rewards/stars, **ice** = cold/clean counters, **ink** = manga B/W + red (best for smoke and crashes on footage), **paper** = their lavender (cute, so use it for comedy only).
- Gotcha: the **toggle** is 43 *painted* frames. Its colours and its katakana are baked in, so its lettering band is clipped and it cannot be recoloured.

### Katakana → English (Kai: English only, max one word on screen)
don/zubaan BOOM! · dogon/zudon SLAM! · doon LAUNCH! · dododo MAX! · buon TURBO! · byun VROOM! · gogo RUMBLE... · gigigi
CHARGING... · bachi ZAP! · kacha CLACK! · kasha/pachin SNAP! · gachan LOCKED! · pon/bon POP! · shu/hyun WHOOSH! · shun ZIP! ·
supa/shupa SLICE! · shakin SLASH! · zuza/kyu SKRRT! · basha SPLASH! · basa FWOOSH! · bashi SMACK! · shubaba ZOOM! · hyururu
INCOMING! · kira SHINE! · kiraan BLING! (full table: `fx.py KATAKANA_EN`). `only={...}` keeps one word; `words=False` keeps none.

---

## ⭐ TOP 8 (ported, demo'd, gates PASS)
Ranked by how well each fits our formats (CREME §5: counting = up to 21.6x comments, a question = 7.3x, damage words 2.0x).

| # | effect (`effects.py`) | control | demo (Coach's own clip) | why it is top |
|---|---|---|---|---|
| 1 | `pin_code("012✓", at=[gather, s1, s2, release])` | otp | NBA rung: cells stamp **0 · 1 · 2 · ✓** on the real gather / step 1 / step 2 / release, then the full-row finisher + **LEGAL!**, gone before the dunk | It is a counting format. It teaches the 0-step rule on screen, and the PIN look begs for comments. |
| 2 | `rate_this(t_in, ask="RATE THIS CROSSOVER")` | star-rating | Back-step cross: the defender is down at 1.6 s → stars charge, Z-slash, gold cross-nova on 5 | The whole comment section becomes a 1-5 vote. |
| 3 | `step_counter([t1, t2, …])` | stepper | Beginner rung: [00] → [01] → [02] land on the burned "1"/"2" footfalls (1.30 / 1.70 s) | A live step count, frame-true. It is the core of every travel / 0-step video. |
| 4 | `damage_bar(t_in, t_full, "Ankle damage")` | progress | Simon replay: fill from 6.0 s, **100% exactly as he hits the floor (7.3 s)** → burst, GONE!, "Ankles: gone ✓" | A damage word (proven 2.0x). The storm cloud riding the bar is the "danger rising" feeling. |
| 5 | `speedometer(t_in)` | dial (fire) | FIBA rung: Calm → Turbo → **2.0 · MAX** Overdrive burst on his explosive dribble, gone before the layup | The fast-break / first-step "TURBO" beat, and it reads instantly. |
| 6 | `defender_brain([(thinking,t),(tool,t),(done,t)])` | agent-status (ink) | Back-step cross: "DEFENDER.EXE" Thinking... → lightning, Processing... → **✕ ERROR** as his leg goes | Deadpan Coach Universe: the defender is a crashing computer. |
| 7 | `ground_slam(t_in, x, y, word="TIMBER!")` | fx: groundSlamSmoke + yutaponCubes + impactRays (ink) | Simon crossover: smoke crater + 3D cubes where his hips hit the floor (1.45 s) | Our impact moment for a body on the floor or a dunk landing. |
| 8 | `sneaker_smoke(t_in, x, y, direction)` | fx: brakeDust + puff + smokePlume (ink) | Learn-the-move: dust kicks behind the shoe on the back-step plant (5.75 s) and the explosive first step (7.10 s) | Sells "explosive" footwork without touching the foot. |

Placement laws we applied (and you should keep):
- Under the burned header, never over it.
- Above the TikTok bottom-UI zone (last 380 px).
- On the free side of the frame, and **out (t_out) before the ball reaches the rim**.
- Smoke beside the shoe, never on it. We moved the first try because it covered the sole.

Kai to judge: the slam sits on Simon's hips, which is the impact point, but it is still on his body.

**Runners-up** (strips ready, easy to port next): `hold-button` (charge the 0-step → shatter), `notify-stack` ("Ankles: lost" alerts), `swipe-deck` (Travel/Clean verdict cards), `dropzone` (Coach Express parcel slam), `fx-beam` (deep three launch), `fx-focus` (manga speed-line spotlight).

---

## All 30 controls
Format: **what it does** · trigger · recolour notes · basketball uses · 💬 comment idea (hypothesis). Strips: `research/assets/sakuga-v2/<name>.png`.
"Theme" = every `--sk-*` / palette slot works unless noted.

### Classic 11
**button**: squash on press, 1-frame invert on release, spiky burst + crystals + 4 clouds (BOOM!). Trigger: pointer down → up on `.btn`; label = `text`. Theme ✓.
Uses: "SEND IT" as Coach presses go on a drill; the "submit" moment of a challenge. 💬 "Press it if you'd shoot this 🔘". Easier: put the burst on the release frame of a jumper.

**toggle**: 43 painted frames: the knob smears across, slams the end, throws a splash, the track floods. Trigger: click `.tog`. ⚠️ Painted, so it cannot be recoloured, and its katakana is clipped (band above the track).
Uses: "DEFENSE: OFF → ON" before a lockdown possession; "Ankles: ON/OFF". 💬 "Was his defense ON or OFF? 🔛".

**slider**: teardrop thumb on a spring, cumulus behind a fast drag, crescent thrown ahead. Trigger: drag `.sld` (or `el.value`). Theme ✓.
Uses: "Hype meter" sliding to 100% on a dunk; "Difficulty" from Beginner to NBA in Coach's ladder. 💬 "Slide your hype: 0-100 👇".

**checkbox**: crescents swing round the box, crystals fly, the tick draws itself (SKRRT!). Trigger: click `.box`. Theme ✓.
Uses: a lesson checklist ☑ Gather ☑ Step 1 ☑ Step 2; "☑ Ankles intact" unticked after the cross. 💬 "Which box did HE miss? ☑".

**radio**: dot springs in, wedges fan, two puffs (POP!). Trigger: click `label:nth-child(n) .dot`; options `a`/`b`. Theme ✓.
Uses: the verdict **(•) Travel ( ) Clean** flipping at the reveal. 💬 "Travel or Clean? Pick one 🔘" (two camps).

**input**: every key kicks dust from the caret. Trigger: focus + typing (`typeStr`). Theme ✓.
Uses: a fake comment being typed: "clean or nah?"; "Search: how to stop this crossover". 💬 Type the bait question itself; viewers answer in the real box.

**tabs**: the raised tab slides, stretches, lands with wedges + puff. Trigger: click `button:nth-of-type(n)`. Theme ✓.
Uses: **Shoot | Pass | Drive**: the read flips to DRIVE as he attacks; Beginner | FIBA | NBA rung switcher. 💬 "What was the right read? Shoot/Pass/Drive".

**progress**: storm cloud rides the leading edge, pebbles lift (RUMBLE...), burst + check at 100% (BOOM!). Trigger: `el.set(x, true)` per frame (ported: `damage_bar`). Theme ✓.
Uses: **Ankle damage 87%**; "Loading 0-step..."; "Defender reboot: 12%". 💬 "Ankle damage: how much? 0-100% 👇".

**rating**: five stars pop in one after another, burst on five (POP!). Trigger: click `button:nth-child(n)`. Theme ✓. (The V2 `star-rating` below is stronger.)

**toast**: smears in, lands in dust (SKRRT!), wobbles, shrinks out after `s` seconds. Trigger: `el.show(text)`. Theme ✓.
Uses: deadpan notifications: "Ankles not found", "Simon has left the chat". 💬 "Tag Simon. He needs to see this notification." (names a person, not a generic tag).

**tooltip**: help "?" springs a speech bubble with puffs (CLICK!). Trigger: click `.help`; `text`. Theme ✓.
Uses: a coach's whisper over a frozen frame: "That was a travel." / "This is the 0-step." 💬 "Was the tooltip right? 🤔".

### V2 19
**dropzone**: levitating 3D rocks on hover (RUMBLE...), then a crater slam + cubes when the file drops (SLAM!). Trigger: `el.setHover(true)` → `el.dropFile(name)`. Theme ✓.
Uses: **Coach Express**: the ball "delivered" into the rim box; a parcel "ANKLES" dropped into "Lost & Found". 💬 "Rate the delivery 📦⭐".

**command**: ⌘K palette cut-in with focus lines (SMACK!), a row slice (SLICE!), execute starburst (BOOM!). Trigger: `cutIn()`, `select(i)`, `execute(i)`; rows = `a/b/c`. Theme ✓.
Uses: gamer menu: "Crossover / Step-back / Pump fake" → executes "Creating space..."; picking the counter move. 💬 "Which move would YOU run here?".

**agent-status** ⭐ (ported: `defender_brain`): pill cycles a thinking aura (RUMBLE...) → lightning tool call (ZAP!) → speed lines (ZOOM!) → sparkle done (SHINE!). Trigger: `plan=state@frame,…`, `error=1` → red ✕. Theme ✓ (ink reads best).
Uses: **DEFENDER.EXE Thinking... → ERROR**; "Ref thinking... → no call"; "Coach: Loading lesson...". 💬 "What was the defender thinking? Wrong answers only 🧠".

**select**: a katana slice opens the seam (SLICE!), options fan on smear frames (FLAP!), it claps shut with a smoke ring (SNAP!). Trigger: `openMenu()`, `pick(v, i)`. Theme ✓.
Uses: "Your verdict ▾ Travel / Clean / Carry" picks CLEAN at the reveal. 💬 "Pick your verdict before the reveal ▾".

**pull-refresh**: the card stretches like liquid and snaps back with splash plumes (SPLASH!). Trigger: `simulatePull()`. Theme ✓. Weak for us (a feed UI). Use: "Refreshing defense..." comedy only.

**swipe-deck**: the card flicks off with dry-brush smear fangs + wind ribbons (WHOOSH!). Trigger: `flick(±1)`; cards = `a/b/c/d` (TRAVEL / CLEAN / CARRY / FLOP). Theme ✓.
Uses: **Tinder for calls**: swipe left TRAVEL, right CLEAN; "Swipe the excuses" (slipped / tired / my shoes). 💬 "Left = travel, right = clean. Comment your swipe 👈👉".

**stepper** ⭐ (ported: `step_counter`): digits launch on afterimage echoes + motion lines (CLACK!). Trigger: `steps=f1,f2,…` (+1 each); the `+/−` caps are hidden. Theme ✓.
Uses: **live step count** on the footfalls; "ankles broken today: 0007"; dribble counter. 💬 "He took how many? Count with the counter 👣".

**copy**: aim brackets pinch, then a 2-frame B/W flash starburst + slashes + cubes (SNAP!), "Copied!". Trigger: `copy()`. Theme ✓.
Uses: "**Copy this move**" pill over Coach's demo; "Copied!" when the student nails it. 💬 "Copy it and post your version 📋".

**accordion**: seam crack (WHOOSH!), cape-whip unfold + twin wind ribbons (FWOOSH!), clap shut (SNAP!). Trigger: `open()`, `close()`; rows relabelled. Theme ✓.
Uses: the **cape-whip IS a crossover**: unfold "Scouting report · 1. Hesi 2. Cross 3. Gone". 💬 "Which step fooled him? 1, 2 or 3?".

**segmented**: the pill dashes on 3 afterimages (ZIP!) and skids into place with brake dust (SKRRT!). Trigger: `select(i)`; `options`. Theme ✓.
Uses: **Hesi | Cross | Step | Gone**: the pill skids to each phase in sync; the skid-brake is a stop-and-go. 💬 "Which part broke him?".

**composer**: keystroke pulses (TAP TAP), then the send orb ignites a vertical cel exhaust beam launch (LAUNCH!) + smoke ring. Trigger: `inp.value=…; onType(); send(true)`. Theme ✓.
Uses: the **beam launch = a deep three**: "Shoot it from the logo" → send. 💬 "Prompt the next shot ✍️".

**otp** ⭐ (ported: `pin_code`): 4-digit PIN where each stamp hit (TAP!) chains lightning links (ZAP!) into a full-row finisher (BOOM!). Trigger: `code` + `at=f1,f2,f3,f4`. Theme ✓. Any character works in a cell (we use ✓).
Uses: "**Enter his step count: _ _ _ _**"; "ankles broken: 0007"; jersey number guess. 💬 "Crack the code: how many steps? 🔢".

**dialog**: sky-drop on a smear (WHOOSH!) into a towering ground-slam smoke crater (SLAM!), then it zips away as a 3D blade. Trigger: `open()`, `close()`; heading / buttons relabelled (Travel / Clean). Theme ✓.
Uses: **"Call the travel?" [Clean] [Travel]**: the ref's decision box slams down; also a dunk landing. 💬 "Which button do you press?".

**hold-button**: charge: suction lines, levitating rocks, stress cracks (CHARGING...), then a giga shatter (BOOM!). Trigger: `simulateCharge()`; `text` / `done`. Theme ✓.
Uses: **charging the 0-step** → UNLEASHED on the first step; hold → pump fake → release. 💬 "How long did he hold it? ⏳".

**star-rating** ⭐ (ported: `rate_this`): wind-charge hover, chained Z-slash (SLASH!), cross-nova gleam on 5 (BLING!). Trigger: `n` (5 = full combo). Theme ✓.
Uses: **Rate this crossover ⭐⭐⭐⭐⭐**; "rate his shot form" (he gives himself 5, deadpan). 💬 "1-5, how filthy? ⭐".

**notify-stack**: alerts swoop in on corkscrew contrails (INCOMING!); clear-all launches them into bursts (ZOOM! → POP!). Trigger: `incoming(text)`, `clearAll()`; items `a/b/c`. Theme ✓.
Uses: **"Ankles: lost · Defender: rebooting · Bucket: delivered"** stacking during the play, cleared at the make. 💬 "Write the next notification 🔔".

**popover**: seam smoke (POP!), 3D scroll unfurl (UNROLL!), rolls shut into a smoke ring (WHOOSH!). Trigger: `open()`, `close()`; items relabelled. Theme ✓.
Uses: **Coach notes** scroll: Gather / Step 1 / Step 2 (the ninja scroll fits "secret technique"). 💬 "Secret move #4? Comment it 📜".

**sortable**: a row lifts in 3D (LIFT!), pink target brackets, mecha exhaust lock slam (LOCKED!). Trigger: `simulateSwap(0,1)`; rows `a/b/c`. Theme ✓.
Uses: **reorder the combo**: "Pump fake / Rip through / And-one" locks into the right order; the order of steps. 💬 "Put them in order: 1-2-3?".

**dial** ⭐ (ported: `speedometer`): the needle shakes harder with sparks + lightning (VROOM! → TURBO!), then the Overdrive burst + redline shake at **2.0 · MAX** (MAX!). Trigger: `simulateOverdrive()` (Calm 0.4 → Turbo 1.8 → MAX at +0.43 s). Theme ✓.
Uses: **fast break hits TURBO/MAX**; a first-step speedometer; an "odometer" of crossovers. 💬 "How fast was that first step? Wrong answers only 🏎️".

## 12 raw FX primitives (`fx-*` scenes, no UI; position with `--set x=… y=… k=…`)
| scene | primitives | basketball use |
|---|---|---|
| fx-beam | ignitionFlare + beamJet + smokeRingWisp | a deep three / logo shot "launch", a lob going up |
| fx-slam ⭐ | impactRays + groundSlamSmoke + yutaponCubes | dunk landing, defender on the floor (ported) |
| fx-puffs ⭐ | brakeDust + puff + smokePlume | sneaker smoke on a plant / first step (ported) |
| fx-focus | focusLines | manga speed lines spotlighting the player (cheap, strong; keep it short, 0.3 s) |
| fx-bolt | kutsunaBolt + animeBolt | a lightning pass, "linking" the defender to the hesi |
| fx-nova | starNova + kira | the 5-star gleam; shine on a swish |
| fx-zslash | zSlash + slash | a crossover "cut" across the screen |
| fx-flash | impactFlash + inkBurst | the contact frame of a block or an ankle snap (pairs with our `impact_bw`) |
| fx-wind | capeVortex + windRibbon + windSpear | a spin move, a cape-whip crossover |
| fx-splash | splashCrown + liquidBurst | "splash" on a swish, a sweat drop |
| fx-contrail | itanoContrail | an alley-oop / lob trail (corkscrew) |
| fx-backfire | dialBackfire + mechaExhaust | twin exhaust on an explosive first step (TURBO) |

## Demos (scratchpad only; footage is never committed)
Clips are Coach's own TikToks:
- VIDEO_ID (3 legal layups ladder)
- VIDEO_ID (Simon crossover)
- VIDEO_ID (back step cross)

All timings were read frame by frame from 10 fps tiles. Every demo runs 3.0 to 3.4 s, keeps its real audio, adds no sound, and passed `gates.py` (8/8).

## Gotchas found
- The cache key must include the scene code, not only the params. A stale capture hid a fix.
- `progress.set(x)` eases behind the target, so it reached 100% about 1 s late. Use `set(x, true)`.
- The agent-status pill wraps long labels into 3 tiny lines. Keep labels to ≤ 14 characters.
- Raw FX at big `k` clip at the 360 px viewport edge. Keep k ≤ 1.0 and scale in Python.
- The command palette needs `el.filtered` reset after relabelling.
- Kai's demo sheets (`kai_demo_v1/v2_sheet.jpg`) were never pushed: `*.jpg` is git-ignored. These strips were rendered fresh from the repo instead.

## Delivery (Kai, 2026-12-11)
- **Video cards in chat do not play for Kai.** Deliver demos as an **artifact page**: transcode to 720p H.264 `+faststart`
  (~1-2 MB each) and publish with posters. Live wall: https://claude.ai/artifact/8V5vcMD2o5sygthuW8rdAY

## Next in the lab: capsule-club-ui (Kai's find, 2026-12-11)
https://github.com/finktheartist/capsule-club-ui. Same author, gacha-machine look: 6 controls (Star Pull rating gacha with
a full-screen rarity reveal, Capsule Toggle, glass-dome Dropzone, Claw Select picker, Rail Loader progress, Spring Plunger
launcher) and about 30 mascots. Hypothesis: the **rarity reveal** ("★★★ MYTHICAL: Ankle Breaker") is a new comment format
("What rarity is this move?"). Not captured yet.
