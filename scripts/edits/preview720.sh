#!/bin/bash
# Kai-review preview: 720x1280, <=3 MB (raises CRF until it fits), +faststart, plus a poster jpg at T.
# preview.sh final.mp4 poster_time  -> final_720.mp4 (<=3 MB, faststart) + final_poster.jpg
set -e
f="$1"; t="$2"; b="${f%.mp4}"
for crf in 28 30 32 34; do
  ffmpeg -v error -y -i "$f" -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf $crf -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "${b}_720.mp4"
  s=$(stat -c %s "${b}_720.mp4"); [ $s -le 3000000 ] && break
done
ffmpeg -v error -y -ss "$t" -i "$f" -frames:v 1 -q:v 2 "${b}_poster.jpg"
echo "$(basename ${b})_720.mp4 crf=$crf size=$s"
