# sick-editing: the code-based short-video editor

An editor where **Claude edits with code** instead of CapCut. It started on a basketball coach's videos
(Dec 2026) and is built to be reused for any brand: sports, BMW-style racing, camping, anything with footage.

**What makes it different:** the footage *drives* the graphics. Floors are tracked, players are masked, foot plants
and jumps are measured, and every effect is caused by a real frame or word. CapCut templates can't do that.

**See the results first:** `final-videos/` holds the finished videos and a frame sheet for each.

Start here:
1. `docs/FORMULA.md`: what makes a video a banger (proven: "omg FINALLY… INSTA send" + "ghost 1·2·3 is IN-SANE").
2. `docs/LAWS.md`: the rules learned the hard way (flash bug, one-change rule, budget, never cover the action).
3. `docs/PIPELINE.md`: how a video gets made, step by step, with the exact tools.
4. `docs/TOOLS.md`: the map of every script.
5. `examples/`: 8 real recipes with beat sheets. **`examples/hero_b/` is the gold-standard template.**

## Folders
| Folder | What |
|---|---|
| `scripts/edits/` | the pipeline core: court lock, SAM 2 tracking, text erasing (LaMa + temporal fill), SFX mixer, quality gates, flash scan, transcript check, eases, beats |
| `scripts/vfx/` | the effects: floor_fx (tape, chalk, cones, GHOSTS on the real floor), sakuga_v2 (8 anime/game effects), lettering, composite, doc cards, props v2/v3 (HTML/GSAP props), fonts, real CC0 SFX |
| `scripts/qa/` | motion strips, sync checks, local range server + Playwright test for the review app |
| `examples/` | finished recipes: hero_b (Harden, the template), hero_a (footage engine), hero_c (B + ghosts), hero_m (LaMelo ghost steps), hero_l (LeBron jar), hero_e (measured elevator), hero_n4, hero_n5 |
| `assets/props_ink/` | the hand-inked prop kit (jar, boot, ticket, stamps…) + cutter script |
| `assets/style-refs/` | style references: LOVED (ink) vs REJECTED (glossy AI) |
| `tools/reels/` | the review app: vertical feed, scrubber, frame steps, Keep/Fix/Kill notes, time-stamped notes |
| `docs/craft/` | motion rules, prop psychology, VFX lab, effect catalog, trash-talk lines, design consults |

## Setup (Linux, CPU is fine)
- ffmpeg, Python 3.11+: `numpy opencv-python pillow faster-whisper sam2 simple-lama-inpainting librosa mediapipe pyloudnorm`
- SAM 2 checkpoint: `sam2.1_hiera_tiny.pt` (download from Meta's SAM 2 release)
- Node + Playwright/Chromium (for HTML props and sakuga captures)
- faster-whisper: pass a numpy array, not a path (av.open API mismatch on some versions).

## Honest note on paths
Many scripts and all examples still hold absolute paths from the original build (`/tmp/claude-0/...`, `/path/to/sick-editing`).
They are **recipes to copy**, not plug-and-play. When starting a new project, copy an example, point its paths at your
footage, and keep the structure. A future cleanup can move paths into one config.
