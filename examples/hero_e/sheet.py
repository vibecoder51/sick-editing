# sheet.py DIR A B STEP OUT [W] [ext] : contact sheet of numbered frames DIR/%04d.jpg
import sys
from PIL import Image, ImageDraw
d,a,b,st,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
w=int(sys.argv[6]) if len(sys.argv)>6 else 144; ext=sys.argv[7] if len(sys.argv)>7 else 'jpg'
fs=list(range(a,b+1,st)); ims=[]
for f in fs:
    im=Image.open(f'{d}/{f:04d}.{ext}').convert('RGB'); im=im.resize((w,int(im.height*w/im.width))); ImageDraw.Draw(im).text((4,4),str(f),fill=(255,255,0)); ims.append(im)
cols=10; h=ims[0].height; S=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)))
for i,im in enumerate(ims): S.paste(im,((i%cols)*w,(i//cols)*h))
S.save(out,quality=82)
