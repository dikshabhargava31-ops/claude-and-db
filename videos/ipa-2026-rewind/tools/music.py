"""Original 120 BPM track, cut points on every second beat. usage: music.py out.wav"""
import numpy as np,wave,sys
sr=48000;D=49.0;n=int(sr*D);t=np.arange(n)/sr;rng=np.random.default_rng(26)
B=np.zeros((n,2));V=np.zeros((n,2));X=np.zeros((n,2)) # drums, music (ducked), effects
def add(T,s,at,g=1,pan=0):
    i=int(at*sr);j=max(0,-i);i=max(i,0);m=min(len(s)-j,n-i)
    if m>0: T[i:i+m,0]+=s[j:j+m]*g*np.sqrt(1-pan);T[i:i+m,1]+=s[j:j+m]*g*np.sqrt(1+pan)
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
tt=lambda d:np.arange(int(d*sr))/sr
N=lambda m:440*2**((m-69)/12)
x=tt(.45);K=np.sin(2*np.pi*(47*x+5.5*(1-np.exp(-x*32))))*np.exp(-x*8)
x=tt(.25);CL=band(rng.standard_normal(len(x)),900,7000)*np.exp(-x*20)*1.6
x=tt(.12);H=band(rng.standard_normal(len(x)),8000,15000)*np.exp(-x*45)
x=tt(.3);OH=band(rng.standard_normal(len(x)),7000,14000)*np.exp(-x*13)
def key(m,d=.55):
    x=tt(d);f=N(m);return (np.sin(2*np.pi*f*x+1.6*np.exp(-x*9)*np.sin(2*np.pi*2*f*x))+.35*np.sin(4*np.pi*f*x)*np.exp(-x*7))*np.exp(-x*4.2)*np.minimum(x/.004,1)*np.minimum((d-x)/.04,1)
def lead(m,d=.4):
    x=tt(d);f=N(m)*(1+.003*np.sin(2*np.pi*5.5*x));p=np.cumsum(f)/sr;return sum(np.sin(2*np.pi*h*p)/h**1.5 for h in(1,2,3,4))*np.exp(-x*3.2)*np.minimum(x/.008,1)*np.minimum((d-x)/.05,1)
# D  A  Bm  G, bright major pop loop, one bar = 2 s
P=[(38,[62,66,69,74]),(33,[61,64,69,73]),(35,[62,66,71,74]),(31,[59,62,67,74])]
RIFF=[(0,78),(.75,76),(1.5,74),(2,76),(2.75,74),(3.25,71),(3.5,69)],[(0,69),(.75,73),(1.5,76),(2.5,78),(3,76)],[(0,78),(.75,76),(1.5,74),(2,78),(2.75,81),(3.5,78)],[(0,79),(1,78),(1.5,76),(2.5,74),(3,71),(3.5,74)]
G0=5.0;G1=45.5
for k in range(20):  # body
    at=G0+k*2; b,c=P[k%4]; full=k>=4; br=k in(12,13)
    if at<G1:
        for h in([0,1.5,2.5] if not br else[0]):
            for q,m in enumerate(c): add(V,key(m,.7 if not br else 1.8),at+h*.5,.13,(q-1.5)*.25)
        for h in(0,.75,1.5,2,2.75,3.5):
            x=tt(.3);add(V,np.tanh(2*np.sin(2*np.pi*N(b)*x))*np.exp(-x*4)*np.minimum(x/.005,1),at+h*.5,.24 if not br else .12)
        if full and not br:
            for h,m in RIFF[k%4]: add(V,lead(m),at+h*.5,.12 if k<8 else .15,.15)
        for i in range(4):
            u=at+i*.5
            if not br: add(B,K,u,.75)
            if i%2 and not br: add(B,CL,u,.30)
            add(B,OH if full else H,u+.25,.15,.2)
            if k>=8 and not br: add(B,H,u+.125,.09,-.3);add(B,H,u+.375,.09,.3)
        if br and k==13:
            for i in range(16): add(B,CL,at+1+i/16,.05+.012*i)
        if k%4==3 and not br:
            for i in range(4): add(B,CL,at+1.5+i*.125,.10+.04*i)
# intro: tape rewinding, chords swelling backwards, riser
x=tt(5.0);spin=np.cumsum(500+900*np.abs(np.sin(2*np.pi*(1.3*x+.25*x*x)))+260*x)/sr
add(X,band(np.sin(2*np.pi*spin)*rng.uniform(.6,1,len(x)),400,5000)*(.35+.65*np.sin(2*np.pi*11*x)**2),0,.045)
for k in range(5):
    r=sum(key(m,1.0) for m in P[[3,2,1,0,1][k]][1])[::-1];add(X,r,k*1.0,.15+.02*k,(-1)**k*.3)
for i in range(81):
    x=tt(.05);add(X,np.sin(2*np.pi*(1500+rng.uniform(-300,900))*x)*np.exp(-x*110),4.2*i/81,.07,rng.uniform(-.8,.8))
for i in range(8): add(B,K,i*.5,.35+.03*i)
x=tt(2.0);add(X,band(rng.standard_normal(len(x)),500,9000)*(x/2)**3,3.0,.30)
def boom(at,g):
    x=tt(2.4);add(X,np.sin(2*np.pi*(36*x+4*(1-np.exp(-x*9))))*np.exp(-x*2.2),at,g);add(X,band(rng.standard_normal(len(x)),2500,12000)*np.exp(-x*3),at,g*.28)
boom(5.0,.6);boom(21,.3);boom(33,.45);boom(45.5,.7)
# outro: pull back, home chord
x=tt(1.0);add(X,band(rng.standard_normal(len(x)),600,8000)*(x)**3,44.5,.2)
for h,c in((0,P[3][1]),(1.0,P[1][1]),(1.75,[62,66,69,74,78])):
    for q,m in enumerate(c): add(V,key(m,2.2 if h<1.7 else 1.8),45.5+h,.17,(q-1.5)*.25)
for h,m in((.0,71),(.25,74),(.5,79),(1,76),(1.5,73),(1.75,74),(2.0,78),(2.25,81)): add(V,lead(m,.7),45.5+h,.13)
duck=np.ones(n)
for i in range(int(G1/.5)):
    a=int(i*.5*sr)
    if i*.5>=5: x=np.arange(int(.3*sr))/sr;duck[a:a+len(x)]=np.minimum(duck[a:a+len(x)],.45+.55*np.minimum(x/.24,1))
m=B+V*duck[:,None]+X
ir=int(1.1*sr);e=np.exp(-np.arange(ir)/sr*6)
for ch in(0,1):
    h=band(rng.standard_normal(ir)*e,350,7000);q=(V+X*.6)[:,ch];w=np.fft.irfft(np.fft.rfft(q,n+ir)*np.fft.rfft(h,n+ir))[:n];m[:,ch]+=w/np.abs(w).max()*.13
m*=np.minimum((D-t)/.8,1)[:,None]
m=np.tanh(m*1.25);m*=.84/np.abs(m).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((m*32767).astype('<i2').tobytes())
