"""sfx_words.py MIX_FW.json OUT.json: the word list add_sfx.py protects. Broadcast words come from the mix transcript;
Coach's words come from his CLEAN track (work/lad_fw.json, faster-whisper on the source file) shifted onto the timeline,
because in the mix whisper stretches his first word back to the window start (a false "Dribble" at T_U)."""
import sys, os, json
sys.argv, args = [sys.argv[0], "--still", ""], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n5_render as R
mix = json.load(open(args[0])); lad = json.load(open(f"{R.WK}/lad_fw.json"))
off = R.T_U - R.U0
out = [s for s in mix if s["e"] <= R.T_U]
for s in lad:
    out.append({"s": s["s"] + off, "e": s["e"] + off, "text": s["text"], "words": [dict(w, s=round(w["s"] + off, 2), e=round(w["e"] + off, 2)) for w in s["words"]]})
json.dump(out, open(args[1], "w"), indent=1)
print("coach words", [(w["w"].strip(), w["s"], w["e"]) for s in out[1:] for w in s["words"]][:4], "...")
