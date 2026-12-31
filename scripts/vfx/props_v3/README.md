# Props v3: incidents, not documents (2026-12-13)

Spec: `research/gpt-consult-2026-12-13.md` · brief: `docs/16-props-v3-builder-brief.md` · look: GPT's hand-drawn comic INK kit
(`research/assets/gpt-refs/INK_style_kit_LOVED.webp`): bright yellow, thick black ink outlines, hand-lettered caps, no gloss.
Each prop is an ACTOR with states (arrival → reaction → exit), and every reaction is frame-locked to a CAUSE in the footage.

Engine = Props v2 (`../props_v2/render.js`, `lib/props.js`, `prop_layer.py`). A v3 page lives in its own folder here and is
rendered with `--dir`. `lib/` and `vendor/` still come from props_v2. Local OFL fonts only, and all non-local requests are blocked.

```bash
R=scripts/vfx
node $R/props_v2/render.js --dir $R/props_v3/crime_scene --prop crime_scene --params p.json --dur 3.8 --out /tmp/seq
# in a Python frame renderer: PropSeq("/tmp/seq", n0) + stack(img, n, [seq])   (props_v2/prop_layer.py)
```

## crime_scene/ — the court becomes a crime scene (Ankle Insurance / Harden, Simon)
Every piece is optional and timed separately (seconds from prop frame 0). Pass params as JSON (`--params`):
| Param | What |
|---|---|
| `tapes` | `[{x1,y1,x2,y2,h,text,t,offset}]` output px. Yellow tape with a black ink outline, hazard dashes and Bangers caps. It is pulled across at `t`, then snaps taut, with a small camera shake |
| `chalk`, `tChalk`, `chalkDur` | SVG path in REFERENCE px (follows `track`). A hand-drawn white brush line that DRAWS ON. `chalkDash: '30 20'` = the flat dashed variant. Make the path from a SAM mask with `props_v2/pin_track.outline_path` |
| `markers` | `[{n,x,y,t,rot}]` evidence cones (base centre, reference px). They drop in at `t` and squash on the floor. `coneH` (150), `coneOutline` (6) |
| `stamp` | `{text, color, x, y, w, size, rot, t}` (centre, output px; `A\|B` = 2 lines). The **Coach signature stamp**: `U.stamp` + `U.slam`, the same motion as every business (tip jar STILL UNPAID, …), rough ink with a black ink edge, normal blend on footage. `flat: true` = solid ink |
| `kit` | `'/assets/'` + env `PROP_ASSETS=<repo>/assets/props_ink` = **KIT mode**: the GPT comic-INK PNGs replace the drawn pieces (tape strip stretched + unrolled by a clip, `cone_<n>.png`, any `M.img` such as `tag_shoe.png` with `M.w/M.h`, stamp `S.img` + `S.ar` slammed with the same U.slam). Soft shadow in code (`kitShadow`). Keep them at most ~3× their source size. The chalk is always our own traced brush line |
| `track` | `[[a,b,tx,ty],…]` per prop frame: the pinned layer (chalk + cones) follows the footage. Use a freeze push-in, an ECC track (`pin_track.py`) or a floor flow track |

Used by ship 03 v4 (Harden → Simon), in KIT mode. Harden = tape ×2 + chalk + cone 1 + CASE OPEN · Simon = the tape returns +
the same chalk + cone 2 · ending = cone 3 + SHOE tag beside Simon's shoe on the word "shoe" + CASE CLOSED. `props_v2/lib/props.js`
`mount()` now also waits for images created inside `build()` (kit PNGs) before the first frame. The renderer copy is
`scripts/edits/ankle_crime_v4_render.py`. The floor track for a cone beside a moving object (LK flow on floor features near the
object, median shift per frame, frames with the zoom baked in) is `scripts/edits/floor_track.py`.

Gotcha: never `rotate()` a long repeated text line (tape text, 10× repeats) around its centre. A 10,000 px line rotated by 1°
drops ~90 px at its left end and falls out of the tape.

## tip_jar/ — "the world's saddest tip jar" (LeBron owes Professor Coach, spec V4)
Art = the comic-INK kit (`assets/props_ink/`: `jar_lebron_pay_me.png`, `moth_wings_up/down.png`, `stamp_still_unpaid.png`,
`badge_parody.png`). `python3 -I tip_jar/cutout.py --kit` prepares them next to the page (build products, not in git): the kit
jar's pale grey glass is opaque, so it becomes `GLASS_A` 0.32 alpha (footage shows through the empty jar), plus a thin white ring
outside the silhouette (a CSS drop-shadow would stack white under the see-through glass and turn it milky). Without `--kit`,
cutout.py cuts Kai's single loved image `research/assets/gpt-refs/INK_tip_jar_LOVED.webp` instead (same treatment, baked shadow kept).
States: drop-in (squash, hop, soft code ellipse shadow snaps tight, small camera shake) → SHAKE at `tShake` (frame-lock it to the
make; 3 ink ticks fan out of each shoulder) → the kit moth (wings up/down swapped every 2 frames) flutters out of the mouth on a
Catmull-Rom path + a two-frequency wobble → optional STILL UNPAID kit stamp, slammed with the camera shake.
| Param | What |
|---|---|
| `jx, jy, jw` | jar bottom-centre (output px) and jar width (ship 04: hero 500 → corner 370 → 410; the kit PNG is 591 px wide, so it never scales up) |
| `tIn`, `drop` | arrival time; `drop: 0` = fade in instead of the drop |
| `tShake`, `shakeAmp` | the reaction (s, degrees). `0` = no shake |
| `moths`, `tMoth`, `mothDur`, `mothPx`, `path` | 0/1 moth, seconds after the shake, flight length, moth width, waypoints `x,y x,y …` (px at jw 430, origin = the mouth, up = negative) |
| `fine` | hand-lettered white fine print on the glass above the label ("Tuition: one shoutout") |
| `badgeW`, `badgeSide` | the parody badge stuck on the jar's lower corner (`-1` left, `1` right); it moves with the jar |
| `stamp`, `tStamp`, `stampW`, `stampDY`, `stampRot` | `stamp` non-empty = the kit STILL UNPAID stamp over the label's lower half ("LEBRON," stays readable above it) |
| `pose0`, `poses` | `'jw,jx,jy'` = another size/place at frame 0; `'t,dur,jw,jx,jy;…'` = glide there (bottom-centre anchored, rig + shadow). Shake, moth, ticks and stamp use the build pose (`jw/jx/jy`) |
| `tOut` | exit up (0 = stays; in ship 04 the whip carries it out) |
Used by ship 04 v2 (`scripts/edits/n7_tipjar_render.py`): jar A lands at HERO size (46 % of the frame) on LeBron's freeze → shakes on
the replay's swish → moth (340 px) → glides to the corner size during the cut; jar B drops in at the corner size while Coach's ball is in
the air → grows to 38 % → shakes on his make → second moth → STILL UNPAID. HQ note: the jar is the star, never a corner sticker.

## parking_boot/ — the PARKING BOOT that CLACKs shut on a sneaker (Travel Agency / LaMelo, spec V1)
Art = the comic-INK kit (`assets/props_ink/`: `boot_open.png` → `boot_closed.png`, same angle and top-left aligned, plus
`sfx_clack.png`). Render with `PROP_ASSETS=<repo>/assets/props_ink`. One soft ellipse shadow, ink action ticks and an optional
hand-lettered fine-print tag are drawn in code.
States: ARRIVAL (the OPEN boot slams in from the side, `tSnap - settle - slide`, lands with a squash + tiny shake = anticipation)
→ REACTION at `tSnap` (hard swap open → closed on the real event frame + impact squash/jolt with an elastic bounce, camera shake
+ flash, CLACK! pops, ticks) → HOLD (the tag pops `tagT` s later, slow creep). Exit = the renderer's whip.
| Param | What |
|---|---|
| `x, y, w` | CLOSED boot box (output px); height + the open image follow the same scale (w 500 = 0.5× the kit PNG) |
| `from`, `slide`, `settle`, `tSnap`, `shake` | arrival side (`right`/`left`/`top`), slide s, open-hold s, the CLACK time (frame-lock it), shake px |
| `clackX/Y/W/Rot` | CLACK! burst centre, width, tilt (it trembles while it holds) |
| `fine`, `tagX/Y/Rot`, `tagT` | fine print on a cream ink tag (CaveatBrush). `tagX: ''` = no tag |
| `ticks*` | tick-burst centre (fraction of the box), radius (× w), angle range (deg), count |
Used by ship 01 v4 (`scripts/edits/ep01_travel_boot_render.py`): the boot CLACKs on LaMelo's extra step (step 3, the LEFT foot
plant, lamelo_3 F464) on a freeze beside him, never over his real feet. Older drafts of this page (flat SVG, then a cut-out of
Kai's single loved image via `cutout.py`) were replaced by the kit.

## tracking_card/ — ONE live parcel-tracking card that changes state (Express Returns, spec V2)
Art = the kit's `track_out_for_delivery.png` → `track_delivery_failed.png` ("Reason: giant defender") → `track_delivered.png`.
`states` = JSON `[[img, t, kind], …]` (kind `pop` / `fail` / `win`): the first shows on arrival, each next one is a HARD swap on
its event frame + a pop squash + a light camera jolt (`fail` shakes harder). `x, y, w, aspect` (kit cards 750×570 → 0.76),
`from` (`left`/`top`/`right`), `tIn`, `inDur`, `tOut` (`''` = stays; let the whip take it). Soft drop shadow in CSS.
Used by ship 02b (`scripts/edits/ep02b_tracking_render.py`): card 1 = OUT FOR DELIVERY on the replay → FAILED on the replay's
block contact → whips out; card 2 drops in top-left on Coach's ball flight (FAILED) → DELIVERED on the frame the ball enters the net.

## coach_stamp/ — the Coach SIGNATURE STAMP on its own (any business ending)
IMAGE mode (preferred): `--set img=/assets/stamp_no_extra_stops.png` (or `stamp_delivered.png`, `stamp_case_closed.png`, …) with
`PROP_ASSETS=<repo>/assets/props_ink`; `x, y` centre, `w` display width (≤ the PNG width), `rot`, `t`. Same motion as U.slam:
the block shadow comes down, SLAM (1.16 → 1, small twist), camera shake + flash. TEXT mode (no `img`): `text` (`A|B` = 2 lines,
auto-fits the border), `mark` `check`/`cross`, `color`, textured rubber ink with a thin black rim (U.stamp).
Used by ship 01 v4 (NO EXTRA STOPS, 4 f after the ball goes through the net).

## cutout.py — cut a single GPT ink image off its flat white/cream paper
Flood fill from the border over every non-ink pixel (paper + baked grey floor shadow) — the closed black outline protects the
white sneaker inside; the outline's soft rim stays as black ink with partial alpha. `python3 -I cutout.py IN OUT.png --crop`.
