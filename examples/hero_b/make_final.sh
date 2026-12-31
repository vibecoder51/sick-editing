#!/bin/bash
# make_final.sh: B's full pipeline (render -> real CC0 SFX -> checks -> 720 + poster). Words JSON = transcript of the no-SFX mix.
set -e; H=/path/to/work/heroB; E=/path/to/sick-editing/scripts/edits; D=/path/to/work/deliverables/hero_B
nice -n 15 python3 -I $H/code/harden_b_render.py --out $H/work/hb_nosfx.mp4
nice -n 15 python3 -I $E/transcribe_words.py $H/work/hb_nosfx.mp4 $H/work/hb_fw.json
python3 -I $E/add_sfx.py $H/work/hb_nosfx.mp4 $D/harden_B.mp4 --words $H/work/hb_fw.json --coach 7.7-17.5 \
  whoosh_1:100:48:-13 paper_slap_3:10:108:0 paper_slap_3:10:131:-5 crowd_ooh_2:277:133:-8 tape_rip_1:64:136:-5 tape_rip_1:64:140:-6 \
  chalk_scratch_2:142:151:-3 box_thump_1:10:171:-2 stamp_thud_2:8:205:1 elevator_ding_2:14:287:-3 stamp_thud_2:8:502:1
$H/code/check.sh $D/harden_B.mp4
ffmpeg -v error -y -i $D/harden_B.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 29 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $D/harden_B_720.mp4
ffmpeg -v error -y -ss 6.95 -i $D/harden_B.mp4 -frames:v 1 -q:v 2 $D/harden_B_poster.jpg
