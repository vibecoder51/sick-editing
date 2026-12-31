# TOOLS: map of every script

## scripts/edits (pipeline core)
| Script | What |
|---|---|
| court_lock.py | floor-plane lock: per-frame homography frame→reference (players masked, ECC re-anchored) |
| sam_track.py | SAM 2 player tracker: click → per-frame masks |
| floor_track.py | translation track for a prop sitting on the floor beside a moving object |
| temporal_fill.py | erase static burned-in text on a moving camera by borrowing real background from neighbour frames |
| lama_erase.py | erase text/stickers with LaMa (big-lama, CPU) |
| pill_unblend_erase.py / delabel.py | erase translucent pills / labels |
| transcribe_words.py | final-mix transcript with word timestamps: proves nobody is cut mid-sentence |
| beats.py | beat + downbeat finder (beat_this, librosa fallback) |
| eases.py | 12 measured pro eases as numpy functions |
| add_sfx.py | lay real CC0 SFX frame-locked onto a finished video, −14 LUFS |
| gates.py | quality gates G0/G2/G3/END/MOTION |
| flash_scan.py | every-frame single-frame flash detector |
| preview720.sh | 720p faststart preview |
| harden_hero_render.py | builder A, the footage engine renderer (court lock + ghosts + floor tape/chalk/cones) |
| *_render.py (others) | earlier per-video recipes (crime scene, receipt/tip jar, travel boot, ladder, gather MG) |

## scripts/vfx (effects)
| Script | What |
|---|---|
| floor_fx.py | FloorLayer, tape_decal, chalk_outline (from real masks), plant() cones, ghost() freezes |
| sakuga_v2/effects.py, fx.py | 8 anime/game effects as RGBA layers; demos.py, capture_v2.js, scenes.js |
| lettering.py | inked comic SFX words → RGBA frames |
| composite.py, apply_layout.py, capture.js | lay captured VFX frames over footage; playground layouts |
| doc_cards.py | animated document cards (receipt, claim… mostly superseded by incidents) |
| props_v2/ | HTML/GSAP props: render.js → prop_layer.PropSeq (never frame 0), comp.py, pin_track.py |
| props_v3/ | ink-kit props (parking boot, crime scene, tip jar, tracking card, stamp) + cutout.py |
| sfx/ | 41 CC0 recorded sounds + LICENSES.md + hit points |
| fonts/ | OFL fonts: Anton, Bangers, Caveat, Courier Prime, Inter |

## scripts (top)
vidkit.py (JSON timeline → 9:16 short), sheet.py / xray.py / pose_scan.py / viz_mask.py (analysis sheets).

## scripts/qa
strip.py (10 fps contact strips), vsync.py / async.py (audio-video sync checks), rangesrv.js + app_test.js (serve and test the reels app with Playwright).

## examples (finished recipes + beat sheets)
| Folder | Video | Key technique |
|---|---|---|
| hero_b ⭐ | Harden ankle crime scene (Kai: INSTA send) | ink_kit: bone bar that snaps, sheriff badge; manga impact; slam behind the player |
| hero_a (file) | Harden, footage engine | court lock, ghost freezes, floor tape, cones on real contacts, real-silhouette chalk |
| hero_c | Harden B + ghost 1·2·3 | merging A's ghost sequence into B, greyed court |
| hero_m | LaMelo travel | a ghost + map pin per real foot plant, flight route, NONSTOP callback |
| hero_l | LeBron "pay me" | jar reacts to real events (+$0), ball-tracked ring, same-shot impact proof |
| hero_e | Express Returns | elevator floor from the measured jump height + ghosts, DING |
| hero_n4 | Carry or clean | rule card → hand freeze → ghosts of the falling defender → APPEAL DENIED |
| hero_n5 | He needed a ladder | camera-locked ghost balls, HELP!, rescue ladder progress |
