# Synthesized sound bed for the night-call reel (no voice): writes sfx.wav next to this file.
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
import json
TL=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'timeline.json')))
SR=48000; D=TL['DUR']; out=np.zeros(int(SR*D)); rng=np.random.default_rng(11)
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
win=[(x[0],x[1]) for x in TL['SH'] if x[2] in ('d','e')]; wa,wb=win[0][0],win[-1][1]; BED=TL['BED']; TAP=TL['TAP']
city=lp(noise(D),400)*.05+bp(noise(D),600,1500)*.008
out+=room*(1-gate(wa,wb,.15))*(1-gate(BED,D+1,.1)) + city*gate(wa,wb,.15) + lp(noise(D),120)*.02*gate(BED,D+1,.1)
add(bp(noise(1.4),250,900)*np.sin(np.linspace(0,np.pi,int(1.4*SR)))**2,wa+0.6,.05)       # a distant car
for k in range(2): add(buzz(.5),0.15+k*.9,.06)                                             # the phone vibrates on the marble
add(mix(tone(1900,.05,80),bp(noise(.03),1500,6000)*.4),TAP+.02,.26)                       # finger tap on the screen
add(mix(tone(880,.12,20)*.5,tone(1320,.14,18)*.4),TAP+.12,.16)                            # call connects
d=.9; n=int(d*SR); add(bp(noise(d),900,5000)*np.sin(np.linspace(0,np.pi,n))**3,BED+.05,.025)  # sheets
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
t0=TAP+.2
k=0; t=t0
while t<D-.5:
    c=CH[k%4]; soft=.45 if t>=BED-.2 else 1.0   # the music opens up less in the bedroom: piano steps back, pad stays
    madd(pad([M(p) for p in c],BAR+1.4),t,.05); madd(note(M(c[0]-12),3.0),t,.22*soft)
    for j,p in enumerate(c): madd(note(M(p+12),2.6),t+.03+j*.11,.10*soft)                 # rolled chord
    madd(note(M(c[-1]+12),1.8),t+BAR*.5,.07*soft); madd(note(M(c[1]+12),1.8),t+BAR*.75,.06*soft)  # small melody notes
    k+=1; t+=BAR
mus*=np.clip((tt-t0)/1.5,0,1)*np.clip((D-.1-tt)/1.8,0,1)
out+=lp(mus,6000)*0.8
# ---- original ringtone (soft marimba motif) until she answers ----
def mar(f,d=.45):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*30))*np.exp(-t*9)*env(n,.002,.05)
for r in range(2):
    for j,(p,dt) in enumerate([(76,0),(83,.18),(81,.36),(76,.54),(79,.90)]):
        if .05+r*1.0+dt<TAP-.05: add(mar(M(p)),.05+r*1.0+dt,.32)   # rings until she answers
out=np.tanh(out*1.1)*.9; fo=int(.6*SR); out[-fo:]*=np.linspace(1,0,fo)
sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx.wav'),out.astype(np.float32),SR)
print('sfx ok',D)
