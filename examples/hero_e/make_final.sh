#!/bin/bash
# make_final.sh: hero E pipeline (render -> real CC0 SFX, frame-locked -> checks -> 720 + poster). No git.
set -e; H=/path/to/work/heroE; E=/path/to/sick-editing/scripts/edits; D=/path/to/work/deliverables/hero_E
mkdir -p $D
[ "$1" == "--sfx-only" ] || nice -n 15 python3 -I $H/code/express_e_render.py --out $H/work/e_nosfx.mp4
# hits: name:hit_ms:frame:gain_dB (frames from express_e_render.py --plan). Coach's clip has no speech (music only), so no hit can sit on his words.
nice -n 15 python3 -I $E/add_sfx.py $H/work/e_nosfx.mp4 $D/express_E.mp4 \
  paper_slap_3:10:34:0 box_thump_1:10:57:-2 paper_slap_1:34:71:-3 paper_slap_3:10:197:-7 stamp_thud_2:8:207:1 \
  whoosh_2:105:278:-13 elevator_ding_1:53:306:-1 notif_pop_1:5:317:-9 stamp_thud_2:8:422:1
$H/code/check.sh $D/express_E.mp4
cd $H/work && nice -n 15 ffmpeg -v error -y -i $D/express_E.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v 1480k -pass 1 -passlogfile p720 -an -f mp4 /dev/null
nice -n 15 ffmpeg -v error -y -i $D/express_E.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v 1480k -pass 2 -passlogfile p720 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart $D/express_E_720.mp4   # 2-pass: <= 3.3 MB
ffmpeg -v error -y -ss 10.80 -i $D/express_E.mp4 -frames:v 1 -q:v 2 $D/express_E_poster.jpg
ls -la $D
