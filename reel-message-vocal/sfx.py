# Synthesized sound bed for the night-call reel (no voice): writes sfx.wav next to this file.
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; D=36.0; out=np.zeros(int(SR*D)); rng=np.random.default_rng(11)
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
out+=room*(1-gate(18.22,21.42,.15)) + city*gate(18.22,21.42,.15) + lp(noise(D),120)*.02*gate(21.42,36,.1)
add(bp(noise(1.4),250,900)*np.sin(np.linspace(0,np.pi,int(1.4*SR)))**2,19.9,.05)   # a distant car
add(mix(tone(2600,.6,9)*.6,tone(3900,.4,12)*.3),0.6,.04)                  # a bottle set down on the vanity
for k in range(3): add(buzz(.5),0.9+k*.75,.30)                             # the phone vibrates
add(mix(tone(1900,.05,80),bp(noise(.03),1500,6000)*.4),3.02,.35)          # finger tap on the screen
add(mix(tone(880,.12,20)*.5,tone(1320,.14,18)*.4),3.12,.18)                # call connects
add(breath(1.1,400,3000,'in'),20.0,.18); add(breath(1.5,250,1800,'out'),21.0,.15)  # breath at the window
add(mix(tone(3200,.08,150)*.6,bp(noise(.02),1500,7000)*.6,tone(700,.08,60)*.3),23.05,.4)  # lamp switch click
add(buzz(.35),23.74,.18)                                                    # phone lights up in the dark
add(mix(tone(1318,1.6,2.5)*.6,tone(1976,1.2,3.5)*.3,tone(2637,.8,5)*.15),34.0,.18)  # end card chime
out=np.tanh(out*1.1)*.9; fo=int(.6*SR); out[-fo:]*=np.linspace(1,0,fo)
sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx.wav'),out.astype(np.float32),SR)
print('sfx ok',D)
