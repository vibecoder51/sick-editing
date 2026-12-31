# videoEditor27: read this first (Claude)

This is Kai's code-based video editor. Kai owns taste and every send. Claude builds.

## Read in this order
1. `docs/FORMULA.md`: the 7 rules + ghost 1·2·3. Every video follows it.
2. `docs/LAWS.md`: non-negotiable. Flash scan, one-change rule, never cover the action, real SFX only, budget.
3. `docs/PIPELINE.md` + `docs/TOOLS.md`
4. Copy `examples/hero_b/` as the starting template for a new video.

## 💸 Budget rules (Kai, non-negotiable)
- Max 1 builder (subagent) at a time unless Kai explicitly asks for more.
- Fix size decides who fixes: **tiny** (move/delete a prop, shift a timing, swap a word) = HQ edits the recipe itself;
  **medium** (a new effect in one spot) = the builder that made it, max 1 render; **big** (new idea/video) = fresh builder, only when Kai says so.
- Code edits change a few lines of the recipe. Never rebuild what Kai already liked.
- HQ checks: flash_scan + 1–2 motion strips around the change. Short reports. No speculative variants.

## Review flow
Builder renders → HQ runs gates.py + flash_scan.py + 10 fps strips around every effect + transcript check →
only then Kai sees it, in the reels app (`tools/reels/`). Kai's notes become the next fix list.

## Writing to Kai
Simple English (ASD-STE100 style), short, honest weak spots. Never estimate in human-developer time.
