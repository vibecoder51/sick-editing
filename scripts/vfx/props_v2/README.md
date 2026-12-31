# Props v2: HTML/CSS/GSAP props, rendered transparent, composited in Python

Why this exists: Kai (2026-12-11) said the PIL props (`doc_cards.py`) look "bland, flat, very low quality". v2 props are
either **REAL OBJECTS** (paper grain and fibres, crumple, folds, a two-part drop shadow, 3D tilt, rubber-stamp ink with
bleed, pen, coffee ring, polaroid, wiper, barrier tape, and weight in the motion) or **LOUD** (yellow/red/black comic
sticker, halftone, speed lines, 2–3 sakuga hits). The research is in `research/prop-lab.md`.
The engine choice follows `research/engine-ab.md`: text and cards go in HTML, footage stays in Python.

## Files
| File | What |
|---|---|
| `lib/props.css` | fonts (local OFL files in `../fonts`), paper/holder/shadow classes, LOUD kit (outline, halftone, sticker) |
| `lib/props.js` | `PropKit`: mount/seek (frame-exact `tl.seek`), the camera (shake, flash), `slap` (a physical landing), `paper`, `stamp` + `slam`, `scribble`, `write`, `coffee`, `highlight`, `barcode`, `guilloche`, `tape` + `pullTape`, `speedLines`, `burst`, `impact` (2-frame B/W), `pin` (follow a footage track), `fit` |
| `boarding_pass_{real,loud}.html` | Coach Travel Agency (LaMelo): BREAKFAST INCLUDED |
| `travel_ticket_{real,loud}.html` | TRAVEL VIOLATION ticket under a wiper / hazard ticket + 4 STEPS |
| `ankle_claim_{real,loud}.html` | Coach Ankle Insurance (Harden/W. Johnson): polaroid Exhibit A, PRE-EXISTING CONDITION, CLAIM DENIED |
| `ankle_crime_{real,loud}.html` | "His ankles filed a police report": tape, chalk outline + evidence markers pinned to the footage. REAL = Kai's **BANGER** (02c). Reuse switches (defaults = 02c): `tapes`, `report`, `markers`, `chalkDur`, `rpX/rpY/rpScale`, `stamp` with `\|` = 2 lines, `stampW/H/Size/X/Y` |
| `invoice_{real,loud}.html` | Coach Accounts Receivable (LeBron, NOV 20, 2022): highlighter, red pen, UNPAID |
| `final_notice_{real,loud}.html` | FINAL NOTICE / PAST DUE: envelope + letter / alarm panel with a 0 → 1,472 day counter |
| `render.js` | headless Chromium → RGBA PNG frames (+ `--prores out.mov` ProRes 4444) + `meta.json` (camera per frame) |
| `comp.py` | frames over a footage plate, applies the camera (shake/zoom/flash) to the WHOLE picture, plate audio, 1080p + 720p + poster |
| `pin_track.py` | ECC track of a freeze/push-in → `track` for `U.pin`; a glow/mask → SVG outline path; a crop for the polaroid |
| `prop_layer.py` | use a render.js sequence INSIDE a Python frame renderer (`PropSeq(dir, n0)` + `stack(img, n, seqs)`): props + their camera over the plate, before whips and words. Used by ship 03 v2 |

Every text is a parameter (`data-p` + `PROP.params`). Times (`tIn`, `tStamp`, ...) are params too, so a stamp can land on
a real sound hit.

## Use
```bash
# once: GSAP is not committed (GreenSock standard licence). Put gsap.min.js 3.15.0 in vendor/ or set GSAP_JS.
cd /tmp && npm pack gsap@3.15.0 && tar xzf gsap-3.15.0.tgz && cp package/dist/gsap.min.js <repo>/scripts/vfx/props_v2/vendor/
# render a prop (transparent PNGs + meta.json); override any text/time with --set, or a JSON with --params
nice -n 10 node render.js --prop invoice_real --out /tmp/pv2/inv --set billTo="LeBron James" --set tStamp=2.74
nice -n 10 node render.js --prop invoice_real --out /tmp/pv2/inv --prores /tmp/pv2/inv.mov      # + ProRes 4444
nice -n 10 node render.js --prop invoice_real --out /tmp/pv2/st --still 1.5,3.5 --bg '#556'      # quick stills
# composite over footage (python -I because the plate comes from downloaded footage)
nice -n 10 python3 -I comp.py --plate plate.mp4 --wav plate.wav --frames /tmp/pv2/inv --start 0.3 \
   --out clip.mp4 --preview clip_720.mp4 --poster clip.jpg --poster-t 3.5
# pin props to a frozen / pushed-in plate (chalk outline, evidence markers)
nice -n 10 python3 -I pin_track.py --plate plate.mp4 --ref 100 --f0 15 --n 108 --from 66 --to 124 --out pin.json
nice -n 10 node render.js --prop ankle_crime_real --params pin.json --out /tmp/pv2/crime
# a polaroid photo or any image: PROP_ASSETS=/dir node render.js ... --set photo=/assets/still.jpg
```
Preview by hand: serve this folder plus `../fonts` (any static server) and open the HTML. It plays in a loop.
HyperFrames Studio can open the same HTML so Kai can tweak the text and colours.

## Safety and law
- Chromium only loads `http://prop.local/` (this folder, `../fonts`, `vendor/`, `PROP_ASSETS`). **Every other request is
  aborted** and listed in `meta.json.blocked`. `Math.random` is seeded, and frames come from `tl.seek(t)`, so renders are deterministic.
- Fonts are OFL only, with the licence file next to each: Inter, Anton, Bangers, Caveat, Caveat Brush, Courier Prime.
- Our own designs only: COACH AIR, Coach Traffic Authority, Coach Ankle Insurance and Coach Accounts Receivable are fictional.
  No real logos or marks.
- Laws: never cover the ball, rim or feet (props go on freezes and reactions). No frosted or blur bands. A box is always
  bigger than its text. Real sound only (the camera shake is visual; the audio is the plate's own).
- Gotchas found while building it: (1) give the holder `opacity:0` and not only `visibility:hidden`, because an SVG
  `feDiffuseLighting` filter still paints when hidden; (2) for `fromTo` tweens that start later and have no `set` at 0,
  pass `immediateRender:false`, or the from-state shows from frame 0; (3) never give an SVG element the same `id` as a
  filter; (4) GSAP `onUpdate` is suppressed by `seek(t, true)`, so per-frame work goes in `U.onFrame`.
