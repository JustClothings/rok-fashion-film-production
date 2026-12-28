# Synthesized sound bed for the voicemail reel (no voice): writes sfx.wav next to this file.
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; D=30.0; out=np.zeros(int(SR*D)); rng=np.random.default_rng(11)
def add(x,t,g=1.0):
    i=int(t*SR); n=min(len(x),len(out)-i); out[i:i+n]+=x[:n]*g
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def env(n,a,r):
    e=np.ones(n); na=max(1,int(a*SR)); nr=max(1,int(r*SR)); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return e
def noise(d): return rng.standard_normal(int(d*SR))
def breath(d,lo,hi,shape):
    n=int(d*SR); x=bp(noise(d),lo,hi); t=np.linspace(0,1,n)
    e=np.sin(np.pi*t)**1.5 if shape=='in' else np.exp(-3*t)*np.sin(np.pi*np.minimum(t*4,1)/2)
    return x*e
def buzz(d):
    n=int(d*SR); t=np.arange(n)/SR
    s=np.sign(np.sin(2*np.pi*150*t))*.5+np.sin(2*np.pi*300*t)*.3
    return lp(s,700)*(0.6+0.4*np.sign(np.sin(2*np.pi*22*t)))*env(n,.01,.05)   # muffled by the duvet
def mix(*xs):
    n=max(len(x) for x in xs); o=np.zeros(n)
    for x in xs: o[:len(x)]+=x
    return o
def tone(f,d,dec=6):
    n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*np.exp(-t*dec)*env(n,.003,.05)
# room tone P1-P3, city hum P4
room=lp(noise(D),180)*.03; fade=np.clip((np.arange(len(out))/SR-19.5)/0.6,0,1); out+=room*(1-fade)
city=(lp(noise(D),400)*.05+bp(noise(D),600,1500)*.008)*fade; out+=city
for t0 in (21.8,25.6):  # distant cars passing
    d=2.6; n=int(d*SR); add(bp(noise(d),250,900)*np.sin(np.linspace(0,np.pi,n))**2,t0,.05)
add(mix(tone(2600,.6,9)*.6,tone(3900,.4,12)*.3),1.7,.05)          # perfume bottle touch
add(breath(1.4,300,2200,'out'),3.4,.16)                         # soft sigh at the mirror
d=.8; n=int(d*SR); add(bp(noise(d),200,2000)*np.sin(np.linspace(0,np.pi,n))**2,4.6,.05)  # dip to black
for a,b in [(5.4,6.1),(6.6,7.3),(7.8,8.5)]: add(buzz(b-a),a,.32)
bip=bp(tone(1000,.28,1.5),300,3400); add(bip,9.0,.22)         # voicemail beep
add(breath(1.3,400,3000,'in'),19.58,.2)                         # her deep inhale
add(breath(1.8,250,1800,'out'),21.0,.17)                        # slow exhale
add(mix(tone(1318,1.6,2.5)*.6,tone(1976,1.2,3.5)*.3,tone(2637,.8,5)*.15),28.2,.18)  # end card chime
out=np.tanh(out*1.1)*.9; fo=int(.6*SR); out[-fo:]*=np.linspace(1,0,fo)
sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx.wav'),out.astype(np.float32),SR)
print('sfx ok',D)
