# strip.py SRC T0 T1 FPS OUT [W]  -- contact strip, absolute temp dir (heroE)
import subprocess,sys,glob,os,tempfile,shutil
from PIL import Image, ImageDraw
src,t0,t1,fps,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
W=int(sys.argv[6]) if len(sys.argv)>6 else 180
td=tempfile.mkdtemp(dir='/path/to/work/heroE/chk')
subprocess.run(['nice','-n','15','ffmpeg','-loglevel','error','-ss',str(t0),'-to',str(t1),'-i',src,'-vf',f'fps={fps},scale={W}:-1',td+'/%03d.jpg'],check=True)
fs=sorted(glob.glob(td+'/*.jpg')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size; cols=10
S=Image.new('RGB',(w*cols,(h+18)*((len(ims)+cols-1)//cols)),'white'); d=ImageDraw.Draw(S)
for i,im in enumerate(ims):
    x,y=(i%cols)*w,(i//cols)*(h+18); S.paste(im,(x,y+18)); d.text((x+4,y+3),f'{t0+i/fps:.2f}s',fill='black')
S.save(out,quality=80); shutil.rmtree(td)
