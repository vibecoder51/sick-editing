import subprocess, numpy as np, sys
def frames(p,n=None):
    cmd=['ffmpeg','-loglevel','error','-i',p,'-vf','scale=32:56,format=gray','-f','rawvideo','-']
    b=subprocess.run(cmd,capture_output=True).stdout
    a=np.frombuffer(b,np.uint8).reshape(-1,56*32).astype(np.float32); return a
for n in ['03_ankle_insurance_harden','04_receipt_lebron']:
    A=frames(f'deliverables/ship/{n}.mp4'); B=frames(f'ship_work/sfxpass/{n}_nosfx.mp4')
    # for each frame in A find matching index in B near same position
    off=[]
    for i in range(0,len(A),15):
        lo,hi=max(0,i-8),min(len(B),i+9)
        d=[np.abs(A[i]-B[j]).mean() for j in range(lo,hi)]
        off.append((i,lo+int(np.argmin(d))-i,round(min(d),2)))
    print(n,len(A),len(B)); print(off)
