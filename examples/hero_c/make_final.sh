#!/bin/bash
# make_final.sh [TAG]: C's full pipeline (render -> transcribe the no-SFX mix -> real CC0 SFX off Coach's words -> checks -> 720 + poster)
# Frames = round(t * 30) from the renderer's TIMES print. Every SFX is B's (same file, same gain, +18 frames after the whip because of
# the 0.6 s crowd repeat) or A's (camera shutter on each ghost birth), plus the cone thump B used on its cone, now on cones 1-2-3.
# No --words auto-duck: whisper (small AND medium) smears the first word after Coach's music pause ("so") back over the inserted NBA crowd
# and stretches "shoe?" past its real end, so it ducked the badge ding and CASE CLOSED for nothing. Checked by hand instead: every hit
# before 8.33 is in the NBA part (no Coach); the ding (10.17) sits in the inserted NBA crowd (his track is muted there by construction);
# CASE CLOSED (17.33) is at a = 8.20 on his clock, where the "sh-oe" energy of his isolated track has ended (= B's placement).
set -e; C=/path/to/work/heroC; E=/path/to/sick-editing/scripts/edits; D=/path/to/work/deliverables/hero_C
T=${1:-r1}; mkdir -p $D
nice -n 15 python3 -I $C/code/harden_c_render.py --out $C/work/${T}_nosfx.mp4 > $C/work/${T}_render.log 2>&1
nice -n 15 python3 -I $C/code/transcribe_medium.py $C/work/${T}_nosfx.mp4 $C/work/${T}_fw_nosfx.json > $C/work/${T}_fw_nosfx.txt
python3 -I $E/add_sfx.py $C/work/${T}_nosfx.mp4 $C/work/${T}.mp4 \
  whoosh_1:100:48:-13 paper_slap_3:10:108:0 paper_slap_3:10:131:-5 crowd_ooh_2:277:133:-8 tape_rip_1:64:136:-5 tape_rip_1:64:140:-6 \
  camera_shutter_1:42:159:-8 box_thump_1:10:165:-8 camera_shutter_1:42:171:-8 box_thump_1:10:177:-8 camera_shutter_1:42:183:-8 \
  chalk_scratch_2:142:193:-3 box_thump_1:10:211:-5 stamp_thud_2:8:229:1 elevator_ding_2:14:305:-3 stamp_thud_2:8:520:1 | tee $C/work/${T}_sfx.log
$C/code/check.sh $C/work/${T}.mp4 | tee $C/work/${T}_check.log
nice -n 15 python3 -I $C/code/transcribe_medium.py $C/work/${T}.mp4 $C/work/${T}_fw_final.json > $C/work/${T}_fw_final.txt
ffmpeg -v error -y -i $C/work/${T}.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 31 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $C/work/${T}_720.mp4
ls -la $C/work/${T}*.mp4
