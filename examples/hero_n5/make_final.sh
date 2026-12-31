#!/bin/bash
# make_final.sh: hero N5 pipeline. render (no SFX) -> transcribe that mix -> real CC0 SFX frame-locked (never on Coach's words)
# -> checks -> transcribe the FINAL mix -> 720p (<=3.3 MB) + poster. Usage: make_final.sh [NOSFX_MP4]  (skip the render if given)
set -e; H=/path/to/work/heroN5; E=/path/to/sick-editing/scripts/edits; D=/path/to/work/deliverables/hero_N5
mkdir -p $D
NOSFX=${1:-$H/work/n5_nosfx.mp4}
[ -n "$1" ] || nice -n 19 python3 -I $H/code/n5_render.py --out $NOSFX
TU=$(python3 -c "import json;print(json.load(open('$H/work/times.json'))['T_U'])")
nice -n 19 python3 -I $H/code/fw_words.py $NOSFX $H/work/n5_fw.json --split $TU > $H/work/n5_fw.txt 2>/dev/null
nice -n 19 python3 -I $H/code/sfx_words.py $H/work/n5_fw.json $H/work/n5_sfxwords.json 2>/dev/null
HITS=$(nice -n 19 python3 -I $H/code/sfx_hits.py 2>/dev/null | tail -1)
python3 -I $H/code/add_sfx_n5.py $NOSFX $D/dontbehim_N5.mp4 --words $H/work/n5_sfxwords.json $HITS
$H/code/check.sh $D/dontbehim_N5.mp4
nice -n 19 python3 -I $H/code/fw_words.py $D/dontbehim_N5.mp4 $H/work/n5_final_fw.json --split $TU > $H/work/n5_final_fw.txt 2>/dev/null; cat $H/work/n5_final_fw.txt
# 720p: two-pass at the size budget (3.3 MB incl. 96 kb/s audio) beats a CRF search at the same size
cd $H/work && ffmpeg -v error -y -i $D/dontbehim_N5.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v 1380k -pass 1 -passlogfile n5p -an -f mp4 /dev/null \
  && ffmpeg -v error -y -i $D/dontbehim_N5.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v 1380k -pass 2 -passlogfile n5p -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $D/dontbehim_N5_720.mp4 \
  && rm -f n5p*; echo "720p: $(stat -c %s $D/dontbehim_N5_720.mp4) bytes"
ffmpeg -v error -y -ss ${POSTER_T:-6.05} -i $D/dontbehim_N5.mp4 -frames:v 1 -q:v 2 $D/dontbehim_N5_poster.jpg
echo done
