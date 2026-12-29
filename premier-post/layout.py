# Builds the whole edit from the voice: places the takes, cuts each shot on the word that starts its line,
# groups the subtitles (3-5 words) on the spoken words, and writes timeline.js + timeline.json + voix-placee.wav.
import os, re, json, subprocess, numpy as np, soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); SR=48000
T={t['id']:t for t in json.load(open(os.path.join(HERE,'takes.json')))}
TAP=1.9; VOICE0=2.55
# subtitle groups per line (what is said, in the order it is said)
G={"v1":["allô ?","je te réveille pas ?","non ?","j'suis sûre que t'es encore","devant ton miroir."],
   "v2":["écoute…","je voulais juste te dire un truc."],
   "v3":["t'es belle.","genre… vraiment.","t'es drôle, t'es forte,","t'es… toi, quoi."],
   "v4":["et je sais que parfois,","t'oublies.","alors je te le redis."],
   "v5":["t'es exactement","là où tu dois être.","et tu vas y arriver.","je le sais."],
   "v6":["je t'aime, ok ?"],
   "v7":["allez… va dormir.","bonne nuit, ma belle."]}
L=lambda s:len(re.sub(r"[^a-zàâçéèêëîïôûùüÿœ]","",s.lower()))
t=VOICE0; out=None; place={}; subs=[]
segs=[]
for vid in ["v1","v2","v3","v4","v5","v6","v7"]:
    p=T[vid]; t+=p['gap'] if vid!="v1" else 0
    dur=p['end']-p['start']
    y=subprocess.run(['ffmpeg','-loglevel','error','-ss',f"{p['start']:.3f}",'-to',f"{p['end']:.3f}",'-i',p['file'],
        '-af',f'afade=t=in:d=0.02,afade=t=out:st={max(0,dur-0.1):.3f}:d=0.1,aresample={SR}','-f','f32le','-ac','1','-'],capture_output=True,check=True).stdout
    y=np.frombuffer(y,np.float32).copy()
    fr=y[:len(y)//480*480].reshape(-1,480); r=np.sqrt((fr**2).mean(1)); act=r[r>10**(-45/20)]
    y*=10**(-20/20)/np.sqrt((act**2).mean())          # every line at the same speech level (-20 dBFS while speaking)
    y=np.clip(y,-0.98,0.98); segs.append((t,y))
    W=[dict(w=w['w'],s=t+w['s'],e=t+w['e']) for w in p['words']]
    # subtitle groups by share of letters over the spoken words
    wl=np.cumsum([L(w['w']) for w in W]); tot=wl[-1]; gl=np.cumsum([L(g) for g in G[vid]]); gl=gl/gl[-1]*tot
    starts=[]
    for j in range(len(G[vid])):
        before=0 if j==0 else gl[j-1]; k=min(int(np.searchsorted(wl,before+0.5)),len(W)-1); starts.append(k)
    for j,g in enumerate(G[vid]):
        k0=starts[j]; k1=(starts[j+1]-1) if j+1<len(G[vid]) else len(W)-1
        subs.append([round(W[k0]['s']-0.06,2),round(W[k1]['e']+0.18,2),g])
    place[vid]=dict(t0=t,end=t+len(y)/SR,groups=[W[k]['s'] for k in starts])
    print(f"{vid} {t:6.2f}-{t+len(y)/SR:6.2f}  {p['text']}")
    t=t+len(y)/SR
for a,b in zip(subs,subs[1:]): a[1]=min(a[1],round(b[0]-0.02,2))
VEND=t; BLACK=VEND+0.7; ENDCARD=BLACK+0.5; DUR=round(ENDCARD+3.0,2)
g=lambda vid,j:round(place[vid]['groups'][j]-0.08,2)   # cut just before the word that opens the line
NIGHT=[.74,.78,.95]
def blinks(a,b,first=0.7,every=2.6): return [round(x,2) for x in np.arange(a+first,b-0.3,every)]
cuts=[0,round(VOICE0-0.05,2),g("v1",3),g("v2",0),g("v3",0),g("v3",1),g("v3",2),g("v4",0),g("v5",0),g("v6",0),DUR]
S=[('b',{'cx':960,'cy':458,'z':1.12},{'cx':945,'cy':462,'z':1.16},'tap',None,False),     # the phone rings: bestie
   ('a',{'cx':896,'cy':504,'z':1.02},{'cx':896,'cy':496,'z':1.06},'',None,False),        # she is up, at the vanity
   ('g',{'cx':896,'cy':504,'z':1.02},{'cx':930,'cy':500,'z':1.07},'',None,True),         # "...devant ton miroir": she is
   ('h',{'cx':896,'cy':504,'z':1.02},{'cx':930,'cy':500,'z':1.07},'rim',None,True),      # close-up, listening
   ('c',{'cx':896,'cy':480,'z':1.06},{'cx':896,'cy':500,'z':1.02},'',None,True),         # "t'es belle": the mirror
   ('g',{'cx':1180,'cy':400,'z':1.42},{'cx':1180,'cy':396,'z':1.48},'',None,True),       # "genre... vraiment": her reflection
   ('c',{'cx':1200,'cy':330,'z':1.50},{'cx':1200,'cy':326,'z':1.56},'',None,True),       # "t'es... toi, quoi"
   ('d',{'cx':896,'cy':504,'z':1.02},{'cx':900,'cy':490,'z':1.06},'lights',None,True),   # standing, the bag on her shoulder
   ('e',{'cx':896,'cy':504,'z':1.07},{'cx':896,'cy':504,'z':1.02},'lights',None,False),  # the city: "là où tu dois être"
   ('f',{'cx':896,'cy':504,'z':1.02},{'cx':840,'cy':490,'z':1.10},'bed',NIGHT,False)]    # in bed, dark: "je t'aime, ok ?"
SH=[]
for (img,A,B,ex,tint,eyes),a,b in zip(S,cuts,cuts[1:]):
    SH.append([a,b,img,A,B,blinks(a,b) if eyes else [],ex,tint])
TL=dict(SH=SH,SUBS=subs,TAP=TAP,HOOK=[0.0,round(VOICE0-0.1,2),"POV : ta best t'appelle à 3h07"],BLACK=round(BLACK,2),END=round(ENDCARD,2),DUR=DUR,
        VOICE=[[round(v['t0'],2),round(v['end'],2)] for v in place.values()],BED=cuts[-2])
open(os.path.join(HERE,'timeline.js'),'w').write('window.TL='+json.dumps(TL,ensure_ascii=False)+';\n')
json.dump(TL,open(os.path.join(HERE,'timeline.json'),'w'),ensure_ascii=False,indent=1)
out=np.zeros(int(DUR*SR),np.float32)
for t0,y in segs: i=int(t0*SR); n=min(len(y),len(out)-i); out[i:i+n]+=y[:n]
sf.write(os.path.join(HERE,'voix-placee.wav'),out,SR)
print(f"voice ends {VEND:.2f}s, end card {ENDCARD:.2f}s, duration {DUR}s, {len(SH)} shots, {len(subs)} subtitles")
