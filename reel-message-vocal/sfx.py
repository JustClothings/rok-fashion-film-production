# Synthesized sound bed for the night-call reel (no voice): writes sfx.wav next to this file.
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=48000; D=36.0; out=np.zeros(int(SR*D)); rng=np.random.default_rng(11)
def add(x,t,g=1.0):
    i=int(t*SR); n=min(len(x),len(out)-i)
    if n>0: out[i:i+n]+=x[:n]*g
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
add(mix(tone(2600,.5,14)*.5,tone(3900,.3,18)*.25,bp(noise(.04),2000,8000)*.3),0.6,.03)                  # a bottle set down on the vanity
for k in range(3): add(buzz(.5),0.25+k*.9,.06)                             # the phone vibrates
add(mix(tone(1900,.05,80),bp(noise(.03),1500,6000)*.4),3.02,.26)          # finger tap on the screen
add(mix(tone(880,.12,20)*.5,tone(1320,.14,18)*.4),3.12,.16)                # call connects
add(breath(1.5,250,1800,'out'),21.05,.08)                                   # she breathes out at the window, between two phrases
d=.9; n=int(d*SR); add(bp(noise(d),900,5000)*np.sin(np.linspace(0,np.pi,n))**3,21.45,.025)  # sheets as she settles
add(mix(tone(1318,1.6,2.5)*.6,tone(1976,1.2,3.5)*.3,tone(2637,.8,5)*.15),34.6,.22)  # end card chime

# ---- original soft music bed (electric-piano chords + warm pad), starts when she answers ----
def note(f,d,amp=1.0):
    n=int(d*SR); t=np.arange(n)/SR
    x=sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(1.4+h*1.1))/h**1.4 for h in (1,2,3,4))   # e-piano-ish partials
    x+=0.25*np.sin(2*np.pi*f*t+2*np.sin(2*np.pi*f*t)*np.exp(-t*3))                     # soft bell attack
    return x*env(n,.008,.4)*(1+.08*np.sin(2*np.pi*4.5*t))*amp                          # gentle tremolo
def pad(fs,d):
    n=int(d*SR); t=np.arange(n)/SR
    x=sum(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.003*t)+.3*np.sin(2*np.pi*f*2*t) for f in fs)
    return lp(x,900)*env(n,1.2,1.4)
M=lambda k:440*2**((k-69)/12)
CH=[[53,57,60,64],[52,55,59,62],[50,53,57,60,64],[48,52,55,59]]   # Fmaj7, Em7, Dm9, Cmaj7
BAR=3.4; mus=np.zeros(len(out)); t0=3.2
def madd(x,t,g):
    i=int(t*SR); n=min(len(x),len(mus)-i)
    if n>0: mus[i:i+n]+=x[:n]*g
k=0; t=t0
while t<35.5:
    c=CH[k%4]; madd(pad([M(p) for p in c],BAR+1.4),t,.05); madd(note(M(c[0]-12),3.0),t,.22)
    for j,p in enumerate(c): madd(note(M(p+12),2.6),t+.03+j*.11,.10)                      # rolled chord
    madd(note(M(c[-1]+12),1.8),t+BAR*.5,.07); madd(note(M(c[1]+12),1.8),t+BAR*.75,.06)  # small melody notes
    k+=1; t+=BAR
mus*=np.clip((tt-t0)/1.5,0,1)*np.clip((35.6-tt)/1.8,0,1)
out+=lp(mus,6000)*1.3
# ---- original ringtone (soft marimba motif) until she answers ----
def mar(f,d=.45):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*30))*np.exp(-t*9)*env(n,.002,.05)
for r in range(2):
    for j,(p,dt) in enumerate([(76,0),(83,.18),(81,.36),(76,.54),(79,.90)]): add(mar(M(p)),.25+r*1.35+dt,.32)
out=np.tanh(out*1.1)*.9; fo=int(.6*SR); out[-fo:]*=np.linspace(1,0,fo)
sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx.wav'),out.astype(np.float32),SR)
print('sfx ok',D)
