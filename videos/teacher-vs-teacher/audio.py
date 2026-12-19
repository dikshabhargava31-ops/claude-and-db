import json, subprocess, numpy as np, wave
SR=48000; TOTAL=493.8
raw=subprocess.run(['ffmpeg','-v','error','-i','raw/raw.mp4','-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
R=np.frombuffer(raw,np.float32).reshape(-1,2)
segs=json.load(open('segs.json'))
out=np.zeros((int(TOTAL*SR),2),np.float32)
fd=int(0.02*SR)
for s in segs:
    e0,e1,r0=s['e0'],s['e1'],s['r0']
    a=int(e0*SR); n=int((e1-e0)*SR); b=int(r0*SR)
    n=min(n,len(R)-b,len(out)-a)
    chunk=R[b:b+n].copy()
    ramp=np.linspace(0,1,fd)[:,None]
    chunk[:fd]*=ramp; chunk[-fd:]*=ramp[::-1]
    out[a:a+n]+=chunk
# soft whooshes on full-screen graphics and part cards
rng=np.random.default_rng(1)
def whoosh(dur=0.7,gain=0.05):
    n=int(dur*SR); x=rng.normal(0,1,n)
    y=np.zeros(n); c=0.0
    for i in range(n):
        k=0.02+0.25*np.sin(np.pi*i/n)**2
        c+=k*(x[i]-c); y[i]=c
    env=np.sin(np.pi*np.linspace(0,1,n))**2
    y=y*env; y/=np.abs(y).max(); return (y*gain).astype(np.float32)
W=whoosh()
starts=[0.0,23.2,37.21,43.6,51.5,71.6,99.67,125.6,160.14,221.92,255.29,263.3,349.6,377.12,453.83,486.1]
for t in starts:
    a=int(max(0,t-0.25)*SR); n=min(len(W),len(out)-a)
    out[a:a+n,0]+=W[:n]*0.9; out[a:a+n,1]+=W[:n]
out=np.clip(out,-1,1)
w=wave.open('renders/mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
print('ok')
