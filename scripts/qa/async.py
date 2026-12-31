import subprocess, numpy as np
def aud(p):
    b=subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32)
for n in ['03_ankle_insurance_harden','04_receipt_lebron','02_express_returns_block']:
    a=aud(f'deliverables/ship/{n}.mp4'); b=aud(f'ship_work/sfxpass/{n}_nosfx.mp4')
    L=min(len(a),len(b)); a=a[:L]; b=b[:L]
    c=np.correlate(a[8000:8000*8],b[8000-400:8000*8+400],'valid'); lag=int(np.argmax(c))-400
    print(n,'audio lag vs nosfx (ms):',lag/8)
