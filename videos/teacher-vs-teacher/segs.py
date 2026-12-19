import numpy as np, wave, json
def env(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
    x=x[:len(x)//160*160].reshape(-1,160); e=np.log1p(np.abs(x).mean(1)); return (e-e.mean())/e.std()
R=env('raw/audio16k.wav'); E=env('edit16k.wav')
pts=[tuple(map(float,l.split())) for l in open('align.txt')]
pts=[(round(a*100),round(b*100)) for a,b,c in pts if c>0.85]
runs=[]
for te,tr in pts:
    off=tr-te
    if runs and abs(runs[-1]['off']-off)<=6: runs[-1]['last']=te
    else: runs.append({'off':off,'first':te,'last':te})
runs=[r for r in runs if r['last']>r['first'] or True]
W=400
segs=[]
for i,r in enumerate(runs):
    segs.append([r['first'],r['last']+W,r['off']])
# refine boundaries
sil=E.min()
for i in range(len(segs)-1):
    a=segs[i];b=segs[i+1]
    lo=a[0]+50; hi=b[1]-50
    L=a[2]-b[2]  # >0 insertion length in edit frames
    best=None
    for x in range(lo,hi):
        y=x+max(L,0)
        if y>hi: break
        c1=np.abs(E[a[0]:x]-R[a[0]+a[2]:x+a[2]]).sum()
        c2=np.abs(E[x:y]-np.minimum(E[x:y],-1)).sum()
        c3=np.abs(E[y:hi]-R[y+b[2]:hi+b[2]]).sum() if hi+b[2]<=len(R) else 0
        c=c1+c2+c3
        if best is None or c<best[0]: best=(c,x,y)
    _,x,y=best
    a[1]=x; b[0]=y
segs[0][0]=0; segs[-1][1]=min(len(E), len(R)-segs[-1][2])
out=[{'e0':s[0]/100,'e1':s[1]/100,'r0':(s[0]+s[2])/100} for s in segs]
json.dump(out,open('segs.json','w'),indent=0)
for s in out: print("edit %.2f-%.2f  raw %.2f-%.2f"%(s['e0'],s['e1'],s['r0'],s['r0']+s['e1']-s['e0']))
