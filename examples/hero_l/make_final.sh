#!/bin/bash
# make_final.sh: hero L pipeline. render (no SFX) -> transcribe the mix -> real CC0 SFX frame-locked (never on Coach's words)
# -> checks -> 720p + poster.   ./make_final.sh [--skip-render]
set -e
H=/path/to/work/heroL; E=/path/to/sick-editing/scripts/edits; D=/path/to/work/deliverables/hero_L
mkdir -p $D
[ "$1" == "--skip-render" ] || nice -n 15 python3 -I $H/code/lebron_l_render.py --out $H/work/lebron_l_nosfx.mp4
nice -n 15 python3 -I $E/transcribe_words.py $H/work/lebron_l_nosfx.mov $H/work/l_fw.json
# hits = name:hit_ms:frame:gain_dB ; frames from work/times.json (printed by the renderer)
python3 -I $E/add_sfx.py $H/work/lebron_l_nosfx.mov $D/lebron_L.mp4 --words $H/work/l_fw.json --coach 8.75-15.75 $(python3 -I $H/code/sfx_hits.py)
$H/code/check.sh $D/lebron_L.mp4
ffmpeg -v error -y -i $D/lebron_L.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 29 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $D/lebron_L_720.mp4
ffmpeg -v error -y -ss 7.0 -i $D/lebron_L.mp4 -frames:v 1 -q:v 2 $D/lebron_L_poster.jpg
ls -la $D
