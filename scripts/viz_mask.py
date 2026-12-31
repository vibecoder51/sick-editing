import sys, json, cv2, numpy as np
d=json.load(open(sys.argv[1])); fdir=sys.argv[2]; out=sys.argv[3]; frames=[int(x) for x in sys.argv[4].split(",")]
tiles=[]
for f in frames:
    im=cv2.imread(f"{fdir}/{f:04d}.png")
    cols=[(0,0,255),(0,255,0),(255,0,0)]
    for i,p in enumerate(d[str(f)]):
        m=np.load(f"{fdir}/mask_{f:04d}_{i}.npy")
        ov=im.copy(); ov[m]=cols[i]; im=cv2.addWeighted(im,0.6,ov,0.4,0)
        for k,c in (("la",(255,255,0)),("ra",(0,255,255))):
            x,y=map(int,p[k]); cv2.circle(im,(x,y),14,c,-1)
    cv2.putText(im,str(f),(20,80),cv2.FONT_HERSHEY_SIMPLEX,2.5,(0,0,255),6)
    tiles.append(cv2.resize(im,(270,480)))
cv2.imwrite(out,np.hstack(tiles))
