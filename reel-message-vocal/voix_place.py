# Places the chosen takes (takes.json from voix_humaine.py) on the film's timeline -> voix-placee.wav,
# and re-times the subtitles on the spoken words (montage.html SUBS + sous-titres.srt).
import os, re, json, subprocess, numpy as np, soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); SR=48000; D=36.0
T=json.load(open(os.path.join(HERE,'takes.json')))
# subtitle lines per passage (same order as voix_humaine.py)
SUBS=[["t'es la plus belle,","incroyable,","capable,","une personne forte."],
      ["et","je voulais juste","te le rappeler","parce que parfois","on a besoin qu'on nous le redise."],
      ["t'es là pour une raison.","t'es exactement","là où tu dois être"],
      ["et tu vas y arriver"],
      ["je t'aime,","et je suis fière de toi,"],
      ["et tu comptes vraiment,","le monde est plus beau","parce que t'es là."],
      ["continue,","continue de briller","et n'oublie pas :","tu vas y arriver"]]
L=lambda s:len(re.sub(r"[^a-zàâçéèêëîïôûùüÿœ]","",s.lower()))
out=np.zeros(int(D*SR),np.float32); cues=[]; prev_end=0.0
for p,subs in zip(T,SUBS):
    p['t0']=max(p['t0'],prev_end+0.15)  # never overlap the previous phrase
    slot=p['tmax']-p['t0']; dur=p['end']-p['start']; tempo=min(1.06,max(1.0,dur/slot))
    y=subprocess.run(['ffmpeg','-loglevel','error','-ss',f"{p['start']:.3f}",'-to',f"{p['end']:.3f}",'-i',p['file'],
        '-af',f'afade=t=in:d=0.02,afade=t=out:st={max(0,dur-0.08):.3f}:d=0.08,atempo={tempo:.4f},aresample={SR}','-f','f32le','-ac','1','-'],capture_output=True,check=True).stdout
    y=np.frombuffer(y,np.float32); i0=int(p['t0']*SR); n=min(len(y),len(out)-i0); out[i0:i0+n]+=y[:n]
    # map each subtitle line to the words, by share of letters
    W=p['words']; wl=np.cumsum([L(w['w']) for w in W]); tot=wl[-1] if len(wl) else 1
    sl=np.cumsum([L(s) for s in subs]); sl=sl/sl[-1]*tot; starts=[]
    for j in range(len(subs)):
        before=0 if j==0 else sl[j-1]; k=int(np.searchsorted(wl,before+0.5)); k=min(k,len(W)-1)
        starts.append(p['t0']+W[k]['s']/tempo)
    endp=p['t0']+W[-1]['e']/tempo; prev_end=p['t0']+n/SR
    for j,s in enumerate(subs):
        e=(starts[j+1]-0.04) if j+1<len(subs) else endp+0.35
        cues.append([round(starts[j]-0.05,2),round(max(e,starts[j]+0.45),2),s])
    for c,nx in zip(cues,cues[1:]): c[1]=min(c[1],round(nx[0]-0.02,2))  # no two subtitles at once
    print(f"{p['t0']:6.2f}-{p['t0']+n/SR:6.2f} (max {p['tmax']:.2f}) x{tempo:.2f}  {p['text']}")
sf.write(os.path.join(HERE,'voix-placee.wav'),out,SR)
# write subtitles
h=open(os.path.join(HERE,'montage.html')).read()
js='const SUBS=['+','.join(f'[{a:.2f},{b:.2f},{json.dumps(t,ensure_ascii=False)}]' for a,b,t in cues)+'];'
h=re.sub(r'const SUBS=\[.*?\];',lambda m:js,h,count=1,flags=re.S); open(os.path.join(HERE,'montage.html'),'w').write(h)
ts=lambda x:f"00:{int(x//60):02d}:{int(x%60):02d},{int(round((x%1)*1000))%1000:03d}"
open(os.path.join(HERE,'sous-titres.srt'),'w').write('\n'.join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i,(a,b,t) in enumerate(cues)))
print('voix-placee.wav + subtitles ok')
