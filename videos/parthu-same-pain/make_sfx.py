import numpy as np,subprocess,wave,shutil,os
R=48000;N=31*R;X=np.zeros(N);rng=np.random.default_rng(4)
B='/home/user/claude-and-db/';FF=B+'.venv-video/bin/ffmpeg';FF=FF if os.path.exists(FF) else shutil.which('ffmpeg')
D=B+'.claude/skills/media-use/audio/assets/sfx/'
def load(n):
    return np.frombuffer(subprocess.run([FF,'-v','error','-i',D+n+'.mp3','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def put(y,t,g,peak=False):
    y=y/(np.abs(y).max()+1e-9)*g;i=int(t*R)-(int(np.argmax(np.abs(y))) if peak else 0);a=max(0,i);b=min(N,i+len(y));X[a:b]+=y[a-i:b-i]
def noise(d,lo,hi):
    n=int(d*R);F=np.fft.rfft(rng.normal(size=n));f=np.fft.rfftfreq(n,1/R);return np.fft.irfft(F*np.exp(-((np.log(f+1)-np.log((lo*hi)**.5))/np.log((hi/lo)**.5))**2),n)
def env(y,a,p=1.0):
    n=len(y);t=np.linspace(0,1,n);e=np.where(t<a,(t/a),((1-t)/(1-a)))**p;return y*e
X+=np.concatenate([noise(19,120,900)/40*.12,np.zeros(N-19*R)])          # night room tone
for k in range(19*1):
    if 8<=k<11: continue
    put(env(noise(.03,1800,5200),.05,2),k+.5,.10)                        # wall clock
put(env(noise(.9,350,1900),.3,1.4),1.25,.34);put(env(noise(.85,500,2600),.3,1.4),1.33,.20) # both sigh
def slurp(t,g,p): 
    y=noise(.55,900*p,3800*p);m=.5+.5*np.sin(2*np.pi*np.cumsum(np.linspace(18,34,len(y)))/R);put(env(y*m,.6,1),t,g)
slurp(5.15,.32,1);slurp(5.28,.26,1.25)
put(load('click-soft'),7.47,.4,True)
n=np.arange(1,11);ts=8.7+1.75*(n/10)**(1/1.35)
c=load('click')
for i,t in enumerate(ts): put(c,t,.2+.02*i,True)
put(load('impact-bass-2'),10.78,.45,True)
def buzz(t,d,g):
    y=noise(d,120,700);sq=(np.sin(2*np.pi*165*np.arange(len(y))/R)>0)*1.;y=y*sq;e=np.minimum(1,np.minimum(np.arange(len(y)),np.arange(len(y))[::-1])/(.02*R));put(y*e,t,g)
buzz(12.4,.45,.4);buzz(13.0,.4,.4);put(load('pop'),12.52,.35,True);put(load('pop'),12.6,.25,True)
th=env(noise(.14,90,900),.04,2.2);put(th,14.6,.6);put(th,14.67,.45);put(env(noise(.4,700,3000),.3,1),14.98,.14)
put(env(noise(.22,60,500),.03,2.2),17.44,.75);put(env(noise(.22,70,600),.03,2.2),17.52,.6)
for t,p,g in[(17.75,1,.34),(18.05,1.35,.22)]:
    y=noise(.8,110*p,650*p);m=np.clip(np.sin(2*np.pi*27*p*np.arange(len(y))/R),0,1)**.7;put(env(y*m,.6,1),t,g)
put(load('whoosh'),19.0,.5,True);put(load('sparkle'),19.25,.35)
put(load('whoosh-short'),20.05,.3,True);put(load('ping'),22.17,.45,True)
put(load('whoosh-short'),25.15,.35,True)
g=np.arange(int(.5*R))/R;cl=sum(a*np.exp(-g*d)*np.sin(2*np.pi*f*g) for f,a,d in[(2310,1,16),(3870,.7,22),(5230,.5,30),(7140,.3,38)])+0
cl[:240]+=rng.normal(size=240)*.8;put(cl,26.27,.5)
slurp(27.35,.24,1);slurp(27.45,.2,1.25)
put(load('whoosh-short'),28.15,.35,True)
for t in(28.42,28.67,29.02):put(load('pop'),t,.32,True)
X=np.tanh(X*1.1);X[-int(.3*R):]*=np.linspace(1,0,int(.3*R))
out=B+'videos/parthu-same-pain/assets/sfx-mix.wav'
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.repeat((X/np.abs(X).max()*.88)[:,None],2,1)*32767).astype('<i2').tobytes());w.close()
