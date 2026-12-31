#!/bin/bash
# make_final.sh: render -> transcribe the no-SFX mix -> real CC0 SFX (frame-locked) -> checks -> 720 + poster
set -e; H=/path/to/work/heroN4; E=/path/to/sick-editing/scripts/edits; D=/path/to/work/deliverables/hero_N4
mkdir -p $D
nice -n 19 python3 -I $H/code/carry_render.py --out $H/work/carry_nosfx.mp4
nice -n 19 python3 -I $H/code/transcribe_medium.py $H/work/carry_nosfx.mp4 $H/work/carry_fw.json   # medium: small hallucinated a shout on his drop
TOT=$(python3 -c "import json;print(json.load(open('$H/work/times.json'))['TOTAL'])"); TU=$(python3 -c "import json;print(json.load(open('$H/work/times.json'))['T_U'])")
python3 -I $E/add_sfx.py $H/work/carry_nosfx.mp4 $D/carry_N4.mp4 --words $H/work/carry_fw.json --coach $TU-$TOT $(python3 -I $H/code/sfx_args.py $H/work/times.json)
# AAC overshoot put the true peak at -1.0 dBTP: oversampled peak limiter at -1.9 dBFS (loudness unchanged, envelope +-0.1 dB)
ffmpeg -v error -y -i $D/carry_N4.mp4 -c:v copy -af "aresample=192000,alimiter=limit=0.80:attack=0.5:release=40:level=disabled,aresample=48000" -c:a aac -b:a 256k -movflags +faststart $H/work/carry_tp.mp4
mv $H/work/carry_tp.mp4 $D/carry_N4.mp4
bash $H/code/check.sh $D/carry_N4.mp4
nice -n 19 python3 -I $H/code/transcribe_medium.py $D/carry_N4.mp4 $H/work/carry_final_fw.json   # the FINAL mix
ffmpeg -v error -y -i $D/carry_N4.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 29 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $D/carry_N4_720.mp4
ffmpeg -v error -y -ss 0.62 -i $D/carry_N4.mp4 -frames:v 1 -q:v 2 $D/carry_N4_poster.jpg
ls -la $D
