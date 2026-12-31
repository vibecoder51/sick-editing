import subprocess,sys,os,tempfile,glob,shutil
from PIL import Image, ImageDraw
src,t0,t1,fps,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
W=int(sys.argv[6]) if len(sys.argv)>6 else 180
cols=int(sys.argv[7]) if len(sys.argv)>7 else 10
td=tempfile.mkdtemp(prefix='stM_',dir='/path/to/work/heroM/chk')
subprocess.run(['nice','-n','15','ffmpeg','-loglevel','error','-ss',str(t0),'-to',str(t1),'-i',src,'-vf',f'fps={fps},scale={W}:-1',f'{td}/%03d.jpg'],check=True)
fs=sorted(glob.glob(f'{td}/*.jpg')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size
S=Image.new('RGB',(w*cols,(h+18)*((len(ims)+cols-1)//cols)),'white'); d=ImageDraw.Draw(S)
for i,im in enumerate(ims):
    x,y=(i%cols)*w,(i//cols)*(h+18); S.paste(im,(x,y+18)); d.text((x+4,y+3),f'{t0+i/fps:.2f}s',fill='black')
S.save(out,quality=80); shutil.rmtree(td)
