import cv2, numpy as np, os, json
im=cv2.imread('sheet.webp').astype(np.float32); back=np.load('back.npy')
B={'boot_open':(15,25,395,295),'boot_closed':(398,25,730,295),'stamp_no_extra_stops':(740,55,1060,255),
'ticket_travel_agency':(1062,25,1530,275),'track_out_for_delivery':(18,315,268,505),'track_delivery_failed':(275,315,520,505),
'track_delivered':(528,315,772,505),'parcel':(785,305,1008,505),'stamp_delivered':(1010,335,1270,470),'stamp_returned':(1275,335,1530,465),
'tape_crime_scene':(5,525,962,625),'cone_1':(970,515,1075,620),'cone_2':(1075,515,1175,620),'cone_3':(1175,515,1278,620),
'tag_shoe':(1280,510,1505,620),'stamp_case_open':(5,675,255,800),'stamp_case_closed':(258,670,505,795),'jar_lebron_pay_me':(508,625,705,845),
'moth_wings_up':(718,655,908,805),'moth_wings_down':(908,690,1068,820),'stamp_still_unpaid':(1070,655,1312,825),'badge_parody':(1318,660,1535,820),
'sfx_clack':(5,862,158,1015),'sfx_thud':(158,862,290,1015),'sfx_swish':(288,862,415,1015),'sfx_ding':(412,862,545,1015),'burst':(545,875,665,1010),
'ui_elevator_going_up':(672,862,852,1012),'ui_battery_defense_0':(862,862,1052,1010),'ui_player2_disconnected':(1058,862,1268,1010),'banner_ankles_offline':(1278,860,1532,1010)}
os.makedirs('png',exist_ok=True)
for name,(x0,y0,x1,y1) in B.items():
    c=im[y0:y1,x0:x1]; bk=back[y0:y1,x0:x1].copy()
    # treat box border as background too
    fg=~bk
    # keep only components overlapping the box center region mostly: drop tiny bits touching box edges
    n,lab,st,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8),connectivity=8)
    keep=np.zeros_like(fg)
    big=max(st[1:,4]) if n>1 else 0
    for i in range(1,n):
        x,y,w,h,a=st[i]
        touches=(x==0 or y==0 or x+w==fg.shape[1] or y+h==fg.shape[0])
        if a>=max(30,0.02*big) and not (touches and a<0.15*big): keep|=(lab==i)
    mn=c.min(axis=2)
    a=keep.astype(np.float32)
    edge=cv2.dilate(keep.astype(np.uint8),np.ones((3,3)))>0
    soft=np.clip((252-mn)/45,0,1)
    ring=keep & ~cv2.erode(keep.astype(np.uint8),np.ones((3,3))).astype(bool)
    a=np.where(ring,np.maximum(soft,0.0),a)
    ys,xs=np.where(a>0.05); yy0,yy1,xx0,xx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    pad=6
    yy0=max(0,yy0-pad);xx0=max(0,xx0-pad);yy1=min(c.shape[0],yy1+pad);xx1=min(c.shape[1],xx1+pad)
    c=c[yy0:yy1,xx0:xx1]; a=a[yy0:yy1,xx0:xx1]
    am=np.maximum(a,1e-3)[...,None]
    col=np.clip((c-(1-am)*255)/am,0,255)
    rgba=np.dstack([col,a[...,None]*255]).astype(np.float32)
    rgba=cv2.resize(rgba,None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4)
    rgba=np.clip(rgba,0,255).astype(np.uint8)
    cv2.imwrite(f'png/{name}.png',rgba)
print(len(B))
# preview on grey checker
from PIL import Image
fs=sorted(os.listdir('png')); tiles=[]
for f in fs:
    t=Image.open('png/'+f).convert('RGBA'); t.thumbnail((240,240)); bgc=Image.new('RGBA',(250,250),(70,90,70,255)); bgc.alpha_composite(t,((250-t.width)//2,(250-t.height)//2)); tiles.append(bgc)
cols=8; rows=(len(tiles)+cols-1)//cols; S=Image.new('RGBA',(250*cols,250*rows),(0,0,0,255))
for i,t in enumerate(tiles): S.paste(t,((i%cols)*250,(i//cols)*250))
S.convert('RGB').save('preview.jpg',quality=85)
