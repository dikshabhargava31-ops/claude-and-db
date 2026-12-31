import numpy as np,wave,sys
sr=48000;D=14.6;n=int(sr*D);t=np.arange(n)/sr;rng=np.random.default_rng(7)
L=np.zeros(n);R=np.zeros(n)
def add(s,at,g=1,pan=0):
    i=int(at*sr);m=min(len(s),n-i)
    if m>0: L[i:i+m]+=s[:m]*g*np.sqrt((1-pan)/2)*1.414;R[i:i+m]+=s[:m]*g*np.sqrt((1+pan)/2)*1.414
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
def tt(d): return np.arange(int(d*sr))/sr
def kick(): x=tt(.4);return np.sin(2*np.pi*(48*x+22*(1-np.exp(-x*28))))*np.exp(-x*9)
def clap(): x=tt(.22);return band(rng.standard_normal(len(x)),900,6000)*np.exp(-x*24)*1.5
def hat(d=.05): x=tt(d*3);return band(rng.standard_normal(len(x)),7000,15000)*np.exp(-x/d*1.2)
def tick(f): x=tt(.06);return np.sin(2*np.pi*f*x)*np.exp(-x*90)
def pluck(f):
    x=tt(.7);return sum(np.sin(2*np.pi*f*h*x)/h*np.exp(-x*(5+3*h)) for h in range(1,7))
N=lambda m:440*2**((m-69)/12)
chords=[(45,[57,60,64,69]),(41,[57,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])] # Am F C G
B=.5;LAND=10.0
def chord_at(bt): return chords[int(bt//4)%4]
# pad + bass; the drop at LAND resolves on C
for k in range(0,8):
    at=k*2.0; b,c=chords[k%4] if at<LAND else [(48,[60,64,67,72]),(41,[57,60,65,72]),(48,[60,64,67,72])][min(2,k-5)]
    x=tt(2.3);env=np.minimum(x/.25,1)*np.minimum((2.3-x)/.3,1)
    s=sum(sum(np.sin(2*np.pi*N(m)*(1+dt)*x*h)/h**1.7 for h in (1,2,3)) for m in c for dt in(-.003,.003))
    add(band(s,150,900+300*min(at,10))*env,at,.045 if at<LAND else .07)
    if at>=2: add(np.tanh(1.8*np.sin(2*np.pi*N(b-12)*x))*env,at,.13)
# plucked arpeggio
for i in range(int(D/.25)-1):
    at=i*.25
    b,c=chord_at(at/B) if at<LAND else (48,[60,64,67,72])
    if at<14: add(pluck(N(c[[0,2,1,3,2,3,1,2][i%8]]+12)),at,.05+.05*min(at/LAND,1),.45*(-1)**i)
# drums enter at 2.5 when the tunnel is full, drop out just before the landing
for i in range(int(D/B)):
    at=i*B
    if 2.5<=at<9.0 or LAND<=at<13.5:
        add(kick(),at,.62)
        if i%2: add(clap(),at,.2)
        add(hat(),at+.25,.10,.2)
        if at>=6: add(hat(.03),at+.125,.05,-.3);add(hat(.03),at+.375,.05,-.3)
# tile pops, then a counter ticking that gets faster
at=0.08
while at<2.6: add(tick(rng.uniform(1300,2600)),at,.10,rng.uniform(-.8,.8)); at+=rng.uniform(.05,.13)
for i in range(16): add(tick(1500+70*i),9.0+i/16,.10+.006*i)
# riser and impact
x=tt(2.2);add(band(rng.standard_normal(len(x)),500,9000)*(x/2.2)**3,LAND-2.25,.30)
x=tt(2.4);add(np.sin(2*np.pi*(34*x+30*(1-np.exp(-x*9))))*np.exp(-x*2.2),LAND,.75)
add(band(rng.standard_normal(len(x)),2500,12000)*np.exp(-x*2.6),LAND,.22)
m=np.stack([L,R],1)
# light hall
ir=int(1.3*sr);e=np.exp(-np.arange(ir)/sr*5)
for ch in(0,1):
    h=band(rng.standard_normal(ir)*e,300,6000);w=np.fft.irfft(np.fft.rfft(m[:,ch],n+ir)*np.fft.rfft(h,n+ir))[:n];m[:,ch]+=w/np.max(np.abs(w))*.12
f=np.minimum((D-t)/.9,1);m*=f[:,None]
m=np.tanh(m*1.15);m*=.89/np.abs(m).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((m*32767).astype('<i2').tobytes())
