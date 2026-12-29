# Human-sounding French voice for the first post: Chatterbox Multilingual, several takes per line,
# each transcribed; keeps the take that says exactly the text (then the most confident), trimmed after its last word.
# Usage: HF_HUB_DISABLE_XET=1 TAKES=4 python voix_gen.py ref.wav   -> takes/ + takes.json
import os, sys, json, re, difflib, torch, torchaudio as ta, numpy as np
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'takes'); os.makedirs(OUT,exist_ok=True)
L=json.load(open(os.path.join(HERE,'voix.json'))); REF=sys.argv[1]; N=int(os.environ.get('TAKES','4'))
EX=float(os.environ.get('EXAG','0.7')); CFG=float(os.environ.get('CFG','0.3')); TEMP=float(os.environ.get('TTS_TEMPERATURE','0.85'))
def norm(s):
    s=s.lower().replace("’","'"); s=re.sub(r"\bj'","je ",s); s=re.sub(r"\bt'es\b","tu es",s); s=s.replace("'"," ")
    w=re.sub(r"[^a-zàâçéèêëîïôûùüÿœ ]"," ",s).split()
    return [{"t":"tu","j":"je"}.get(x,x) for x in w]   # whisper splits t'es / j'suis into t' + es
tts=ChatterboxMultilingualTTS.from_pretrained(device="cpu"); asr=WhisperModel("small",device="cpu",compute_type="int8")
res=[]
for i,l in enumerate(L):
    best=None
    for k in range(N):
        torch.manual_seed(1000*i+k)
        w=tts.generate(l['text'],language_id="fr",audio_prompt_path=REF,exaggeration=EX,cfg_weight=CFG,temperature=TEMP)
        f=os.path.join(OUT,f"{l['id']}_t{k+1}.wav"); ta.save(f,w,tts.sr)
        segs,_=asr.transcribe(f,language="fr",word_timestamps=True); segs=list(segs)
        W=[x for s in segs for x in s.words]; heard=' '.join(s.text.strip() for s in segs)
        want=norm(l['text']); flat=[(j,t) for j,x in enumerate(W) for t in norm(x.word)]
        sm=difflib.SequenceMatcher(None,want,[t for _,t in flat]); sim=sm.ratio(); last=None
        for b in sm.get_matching_blocks():
            if b.size: last=flat[b.b+b.size-1][0]
        if last is None: print(f"{l['id']} t{k+1} nothing heard",flush=True); continue
        lp=float(np.mean([s.avg_logprob for s in segs])); st=max(0,W[0].start-0.06); en=W[last].end+0.15
        score=lp-(5 if sim<0.95 else 0)-(1-sim)
        print(f"{l['id']} t{k+1} sim={sim:.2f} logp={lp:.2f} dur={en-st:.2f} | {heard}",flush=True)
        c=dict(id=l['id'],gap=l['gap'],text=l['text'],file=f,start=st,end=en,score=score,sim=sim,
               words=[dict(w=x.word,s=x.start-st,e=x.end-st) for x in W[:last+1]])
        if best is None or score>best['score']: best=c
    res.append(best); print(f"  -> {l['id']}: {os.path.basename(best['file'])} sim={best['sim']:.2f}",flush=True)
json.dump(res,open(os.path.join(HERE,'takes.json'),'w'),ensure_ascii=False,indent=1); print('takes ok')
