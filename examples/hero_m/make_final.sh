#!/bin/bash
# make_final.sh: HERO M pipeline (render -> transcript of the no-SFX mix -> real CC0 SFX -> checks -> 720 + poster).
# Usage: make_final.sh [--skip-render]
set -e; M=/path/to/work/heroM; E=/path/to/sick-editing/scripts/edits; D=/path/to/work/deliverables/hero_M
mkdir -p $D
[ "$1" == "--skip-render" ] || nice -n 15 python3 -I $M/code/lamelo_m_render.py --out $M/work/lm_nosfx.mp4
nice -n 15 python3 -I $E/transcribe_words.py $M/work/lm_nosfx.mp4 $M/work/lm_fw.json
# hits = name:hit_ms:frame:gain_dB (frame @30 fps = the event frame; times from work/times.json)
python3 -I $E/add_sfx.py $M/work/lm_nosfx.mp4 $D/lamelo_M.mp4 --words $M/work/lm_fw.json --coach 12.5-20.2 \
  stamp_thud_2:8:162:0 \
  box_thump_1:10:278:-5 box_thump_1:10:297:-5 \
  paper_slap_3:10:309:0 box_thump_1:10:313:-2 \
  stamp_thud_2:8:330:1 whoosh_3:106:344:-9 \
  stamp_thud_2:8:578:1
$M/code/check.sh $D/lamelo_M.mp4
nice -n 15 ffmpeg -v error -y -i $D/lamelo_M.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 31 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $D/lamelo_M_720.mp4
ffmpeg -v error -y -ss 11.95 -i $D/lamelo_M.mp4 -frames:v 1 -q:v 2 $D/lamelo_M_poster.jpg
ls -la $D
