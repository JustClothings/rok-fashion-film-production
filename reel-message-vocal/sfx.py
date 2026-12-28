# Synthesized sound bed for the night-call reel (no voice): writes sfx.wav next to this file.
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; D=35.5; out=np.zeros(int(SR*D)); rng=np.random.default_rng(11)
def add(x,t,g=1.0):
    i=int(t*SR); n=min(len(x),len(out)-i); out[i:i+n]+=x[:n]*g
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def env(n,a,r):
    e=np.ones(n); na=max(1,int(a*SR)); nr=max(1,int(r*SR)); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return e
def noise(d): return rng.standard_normal(int(d*SR))
def mix(*xs):
    n=max(len(x) for x in xs); o=np.zeros(n)
    for x in xs: o[:len(x)]+=x
    return o
def tone(f,d,dec=6):
    n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*np.exp(-t*dec)*env(n,.003,.05)
def breath(d,lo,hi,shape):
    n=int(d*SR); x=bp(noise(d),lo,hi); t=np.linspace(0,1,n)
    e=np.sin(np.pi*t)**1.5 if shape=='in' else np.exp(-3*t)*np.sin(np.pi*np.minimum(t*4,1)/2)
    return x*e
def buzz(d):  # phone vibrating on marble: brighter than on a bed
    n=int(d*SR); t=np.arange(n)/SR
    s=np.sign(np.sin(2*np.pi*170*t))*.5+np.sin(2*np.pi*340*t)*.3
    return lp(s,2200)*(0.6+0.4*np.sign(np.sin(2*np.pi*26*t)))*env(n,.01,.04)
tt=np.arange(len(out))/SR
def gate(a,b,f=.5): return np.clip((tt-a)/f,0,1)*np.clip((b-tt)/f,0,1)
room=lp(noise(D),180)*.03
city=lp(noise(D),400)*.05+bp(noise(D),600,1500)*.008
out+=room*(1-gate(17.8,24.6)) + city*gate(17.8,24.6) + lp(noise(D),120)*.02*gate(27.6,35.5)
for t0 in (19.0,22.4): d=2.4; n=int(d*SR); add(bp(noise(d),250,900)*np.sin(np.linspace(0,np.pi,n))**2,t0,.05)  # distant cars
add(mix(tone(2600,.6,9)*.6,tone(3900,.4,12)*.3),1.0,.04)          # a bottle set down on the vanity
for k in range(2): add(buzz(.55),2.4+k*.9,.34)                     # matches the glow pulses (t % 0.9 < 0.55)
add(mix(tone(1900,.05,80),bp(noise(.03),1500,6000)*.4),5.35,.35)  # finger tap on the screen
add(mix(tone(880,.12,20)*.5,tone(1320,.14,18)*.4),5.45,.18)        # call connects
add(breath(1.3,400,3000,'in'),21.1,.2); add(breath(1.8,250,1800,'out'),22.6,.17)  # deep breath at the window
d=.7; n=int(d*SR); add(bp(noise(d),300,2500)*np.sin(np.linspace(0,np.pi,n))**2,27.45,.04)  # soft cut into the bedroom
add(mix(tone(1318,1.6,2.5)*.6,tone(1976,1.2,3.5)*.3,tone(2637,.8,5)*.15),33.7,.18)  # end card chime
out=np.tanh(out*1.1)*.9; fo=int(.6*SR); out[-fo:]*=np.linspace(1,0,fo)
sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx.wav'),out.astype(np.float32),SR)
print('sfx ok',D)
