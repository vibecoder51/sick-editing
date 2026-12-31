import sys, subprocess, json, math
vid, out, fps = sys.argv[1], sys.argv[2], float(sys.argv[3])
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vid],capture_output=True,text=True).stdout)
n = int(math.ceil(dur*fps)); cols = 8; rows = int(math.ceil(n/cols))
vf = (f"fps={fps},scale=180:-2,drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-Bold.otf:"
      f"text='%{{pts\\:hms}}':x=4:y=4:fontsize=18:fontcolor=red:box=1:boxcolor=white@0.7,tile={cols}x{rows}")
subprocess.run(["ffmpeg","-v","error","-y","-i",vid,"-vf",vf,"-frames:v","1",out],check=True)
print(out, round(dur,1), "s")
