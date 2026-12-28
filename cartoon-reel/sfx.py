import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; D=28.2; out=np.zeros(int(SR*D)); rng=np.random.default_rng(7)
def add(sig,t,g=1.0):
    i=int(t*SR); n=min(len(sig),len(out)-i); out[i:i+n]+=sig[:n]*g
def env(n,a=.005,r=.1):
    e=np.ones(n); na=int(a*SR); nr=int(r*SR); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return e
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def buzz(d=.6):
    n=int(d*SR); t=np.arange(n)/SR
    s=np.sign(np.sin(2*np.pi*165*t))*.5+np.sin(2*np.pi*330*t)*.3
    s=lp(s,1800)*(0.6+0.4*np.sign(np.sin(2*np.pi*24*t)))
    return s*env(n,.01,.05)
def whoosh(d=.45,lo=300,hi=3000):
    n=int(d*SR); x=rng.standard_normal(n); y=np.zeros(n); k=8
    for j in range(k):
        a=j*n//k; b=(j+1)*n//k; f=lo*(hi/lo)**(j/k); y[a:b]=bp(x,f*.6,min(f*1.6,20000))[a:b]
    e=np.sin(np.linspace(0,np.pi,n))**2; return y*e
def slide(d,f0,f1):
    n=int(d*SR); t=np.arange(n)/SR; f=np.geomspace(f0,f1,n); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+.3*np.sin(2*ph))*env(n,.01,.06)*.5
def flump():
    n=int(.35*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*70*t)*np.exp(-t*14)+lp(rng.standard_normal(n),600)*np.exp(-t*18)*.6)
def tap():
    n=int(.06*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*2300*t)*np.exp(-t*160)+np.sin(2*np.pi*600*t)*np.exp(-t*90)*.5
def bell(f=1318,d=1.4):
    n=int(d*SR); t=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*(2.5+m)) for m,a in [(1,1),(2.01,.45),(3.0,.25),(4.2,.12)])*env(n,.002,.2)
def sparkles(t0,dur,cnt):
    for i in range(cnt):
        add(bell(rng.uniform(2600,4200),.35)*.12,t0+rng.uniform(0,dur))
def pop():
    n=int(.1*SR); t=np.arange(n)/SR; f=np.geomspace(300,900,n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)
# room tone
amb=lp(rng.standard_normal(len(out)),220)*.025; out+=amb
for a,b in [(.8,1.4),(1.9,2.5),(3.0,3.6),(4.0,4.6)]: add(buzz(b-a),a,.38)
add(whoosh(.4),4.45,.35); add(pop(),4.7,.18)
add(slide(.35,350,1100),9.55,.22)            # mask up
add(slide(.5,1200,260),12.95,.22)             # phone falls
add(flump(),13.45,.55)
add(whoosh(.35,500,4000),14.55,.25)
add(whoosh(.45),16.75,.3)
add(tap(),18.35,.5)
add(bell(1318),18.6,.35); add(bell(1976,1.0),18.75,.18); sparkles(18.65,.9,6)
add(pop(),19.2,.25)
add(whoosh(.4,800,5000),21.55,.25)
for k in range(4): add(slide(.12,900,700)*.5,22.05+k*.45,.25)  # tiny voice squawks from phone
add(whoosh(.5,200,2500),24.0,.4); add(bell(988,1.8),24.3,.3); sparkles(24.4,1.6,8)
add(pop(),24.6,.2); add(pop(),25.1,.15); add(pop(),25.6,.15); add(bell(1568,1.2),26.2,.2)
out=np.tanh(out*1.2)*.8
fade=int(.4*SR); out[-fade:]*=np.linspace(1,0,fade)
import os; sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx.wav'),out.astype(np.float32),SR)
print('ok',len(out)/SR)
