import numpy as np, wave
def env(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
    x=x[:len(x)//160*160].reshape(-1,160); e=np.log1p(np.abs(x).mean(1)); return (e-e.mean())/e.std()
R=env('raw/audio16k.wav'); E=env('edit16k.wav')
W=400
out=[]
for te in range(0,len(E)-W,200):
    seg=E[te:te+W]
    if seg.std()<0.3: continue
    lo=max(0,te-4000); hi=min(len(R)-W,te+500)
    best=-9;bt=0
    s=(seg-seg.mean())/seg.std()
    for tr in range(lo,hi,2):
        r=R[tr:tr+W]; c=np.dot(s,(r-r.mean())/(r.std()+1e-6))/W
        if c>best: best,bt=c,tr
    out.append((te/100,bt/100,best))
for o in out: print("%.1f %.2f %.2f"%o)
