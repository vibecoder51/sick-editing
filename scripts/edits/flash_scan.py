import subprocess, numpy as np, sys
b=subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-vf','scale=108:192','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
A=np.frombuffer(b,np.uint8).reshape(-1,192,108,3).astype(np.float32)
# single-frame spike: frame differs from BOTH neighbours much more than neighbours differ from each other
out=[]
for i in range(1,len(A)-1):
    dp=np.abs(A[i]-A[i-1]).mean(); dn=np.abs(A[i]-A[i+1]).mean(); dnn=np.abs(A[i-1]-A[i+1]).mean()
    if min(dp,dn)>8 and min(dp,dn)>2.5*dnn: out.append((i,round(i/30,2),round(dp,1),round(dn,1),round(dnn,1)))
print(len(A),'frames; single-frame flashes:',out)
