import subprocess,sys
from PIL import Image, ImageDraw
src,t0,t1,fps,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
subprocess.run(['rm','-rf','chk/st'],check=True); subprocess.run(['mkdir','-p','chk/st'],check=True)
subprocess.run(['ffmpeg','-loglevel','error','-ss',str(t0),'-to',str(t1),'-i',src,'-vf',f'fps={fps},scale=180:-1','chk/st/%03d.jpg'],check=True)
import glob; fs=sorted(glob.glob('chk/st/*.jpg')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size; cols=10
S=Image.new('RGB',(w*cols,(h+18)*((len(ims)+cols-1)//cols)),'white'); d=ImageDraw.Draw(S)
for i,im in enumerate(ims):
    x,y=(i%cols)*w,(i//cols)*(h+18); S.paste(im,(x,y+18)); d.text((x+4,y+3),f'{t0+i/fps:.2f}s',fill='black')
S.save(out,quality=80)
