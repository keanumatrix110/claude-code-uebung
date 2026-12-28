import numpy as np, wave
sr=48000; T=44.6; n=int(sr*T); t=np.arange(n)/sr; rng=np.random.default_rng(1)
def fft_f(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); X*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4); return np.fft.irfft(X,len(x))
def env(a,b,fi=.1,fo=.2): return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
def sav(n_,x):
    x=x/np.abs(x).max()*.8 if np.abs(x).max()>0 else x
    x=np.stack([x,x]) if x.ndim==1 else x
    w=wave.open(f'audio/{n_}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x.T*32767).astype('<i2').tobytes()); w.close()
# Musik: ruhiger, dunkler Puls in d-Moll, Aussetzer bei der Schwerelosigkeit (28.2 bis 30)
hz=lambda m:440*2**((m-69)/12); L=np.zeros(n); R=np.zeros(n)
CH=[(38,[50,57,62,65]),(34,[53,58,62,65]),(41,[53,57,60,65]),(36,[52,55,60,64])]; bar=2.4
def add(sig,at,pan=0):
    i=int(at*sr); m=min(len(sig),n-i)
    if m>0: L[i:i+m]+=sig[:m]*(1-pan)*.5; R[i:i+m]+=sig[:m]*(1+pan)*.5
def pad(m,d,g,pan):
    tt=np.arange(int(d*sr))/sr; s=sum(np.sin(2*np.pi*hz(m)*k*(1+dt)*tt+p)/k**1.7 for k in(1,2,3,4) for dt,p in((0,0),(.0017,1),(-.0015,2))); e=np.clip(tt/.9,0,1)*np.clip((d-tt)/1.1,0,1); add(s*e*g,at,pan)
def pluck(m,at,g,pan):
    tt=np.arange(int(1.6*sr))/sr; s=(np.sin(2*np.pi*hz(m)*tt)+.35*np.sin(4*np.pi*hz(m)*tt)*np.exp(-tt*6)+.12*np.sin(2*np.pi*hz(m)*3.01*tt)*np.exp(-tt*11))*np.exp(-tt*3.6)*np.clip(tt/.004,0,1); add(s*g,at,pan); add(s*g*.33,at+.45,-pan)
i=0; at=0.
while at<T:
    b,ns=CH[i%4]; g=.6+.4*min(1,at/26)
    for k,m in enumerate(ns): pad(m,bar+1.1,.06*g,(-.5,.5,-.2,.3)[k])
    for q in range(4):
        a=at+q*bar/4
        if not 28.1<a<32:
            tt=np.arange(int(.5*sr))/sr; add(np.sin(2*np.pi*hz(b)*tt)*np.exp(-tt*7)*np.clip(tt/.008,0,1)*.5*g,a)
        if at>4 and (q in(1,3) or at>17) and not 28.1<a<30: pluck(ns[(q*2+i)%4]+12,a+.3*(q%2),.10*g,(-.6,.6,.3,-.3)[q])
    i+=1; at+=bar
for a,m in((28.3,86),(28.9,89),(29.5,93)): pluck(m,a,.09,.2)
f=np.clip(t/.3,0,1)*np.clip((T-t)/1.2,0,1); d=1-.55*env(28.1,30.1,.25,.6)
sav('musik',np.stack([L*f*d,R*f*d]))
# Effekte
no=rng.normal(size=n); x=np.zeros(n)
low=fft_f(no,45,240); low/=low.std(); mid=fft_f(rng.normal(size=n),250,1400); mid/=mid.std()
drill=lambda f0:(low*.5+mid*.10)*(1+.5*np.sin(2*np.pi*f0*t))+.5*np.sin(2*np.pi*58*t+2*np.sin(2*np.pi*f0*t))
x+=drill(13)*env(0,3.75,.9,.25)*.16*(.6+.6*np.clip((t-2.3)/.4,0,1))
def hit(at,g,f0=62,dec=7): 
    q=np.clip(t-at,0,None); on=t>=at; return on*(np.sin(2*np.pi*(f0*q+18*(1-np.exp(-q*9))/9*3))*np.exp(-q*dec)+low*.25*np.exp(-q*12))*g
x+=hit(2.62,.5)
def click(at,g): q=np.clip(t-at,0,None); return (t>=at)*(np.sin(2*np.pi*1900*q)*np.exp(-q*190)+np.sin(2*np.pi*620*q)*np.exp(-q*75))*g
x+=click(26.70,.35)+click(38.17,.28)
x+=drill(15)*np.clip((t-32.35)/1.1,0,1)**1.5*env(32.3,33.75,.1,.3)*.18
br=fft_f(no,120,900); br/=br.std(); hi=fft_f(rng.normal(size=n),900,6500); hi/=hi.std()
x+=br*env(39.6,41.0,.35,.4)*.05*(1+.4*np.sin(2*np.pi*.7*t))
q=np.clip(t-42.85,0,None); x+=(t>=42.85)*(hi*.16+br*.12)*np.exp(-q*2.6)*np.clip(q/.05,0,1)+hit(42.85,.3,55,6)+br*env(42.7,44.5,.2,.6)*.04
x*=np.clip((T-t)/.15,0,1); sav('sfx',x)
