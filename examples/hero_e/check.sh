#!/bin/bash
# check.sh VIDEO : gates + every-frame flash scan + loudness/true peak + stream info + faststart (heroE copy of hero_b/check.sh)
v="$1"; E=/path/to/sick-editing/scripts/edits
echo "== gates"; nice -n 15 python3 -I $E/gates.py "$v" | tail -12
echo "== flash scan (every frame)"; nice -n 15 python3 -I $E/flash_scan.py "$v"
echo "== loudness"; ffmpeg -hide_banner -i "$v" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
echo "== streams"; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration -of compact "$v"
echo "== faststart"; python3 -I -c "
d=open('$v','rb').read(1<<20); i=d.find(b'moov'); j=d.find(b'mdat'); print('moov before mdat:', i!=-1 and (j==-1 or i<j))"
