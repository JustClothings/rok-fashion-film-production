# Re-records one line until a take says exactly the text: tries each (text, cfg) variant in turn.
# Usage: python voix_redo.py ref.wav v3 "T'es belle…|0.3" "T'es belle…|0.5" "Tu es belle…|0.3"
import os, sys, json, re, difflib, torch, torchaudio as ta, numpy as np
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
HERE=os.path.dirname(os.path.abspath(__file__)); REF,VID=sys.argv[1],sys.argv[2]; VAR=[v.rsplit('|',1) for v in sys.argv[3:]]
N=int(os.environ.get('TAKES','3')); EX=float(os.environ.get('EXAG','0.5'))
def norm(s):
    s=s.lower().replace("’","'"); s=re.sub(r"\bj'","je ",s); s=re.sub(r"\bt'es\b","tu es",s); s=s.replace("'"," ")
    w=re.sub(r"[^a-zàâçéèêëîïôûùüÿœ ]"," ",s).split()
    return [{"t":"tu","j":"je"}.get(x,x) for x in w]   # whisper splits t'es / j'suis into t' + es
P=os.path.join(HERE,'takes.json'); T=json.load(open(P)); idx=[i for i,t in enumerate(T) if t['id']==VID][0]
tts=ChatterboxMultilingualTTS.from_pretrained(device="cpu"); asr=WhisperModel("small",device="cpu",compute_type="int8")
for vi,(text,cfg) in enumerate(VAR):
    for k in range(N):
        torch.manual_seed(5000+100*vi+k)
        w=tts.generate(text,language_id="fr",audio_prompt_path=REF,exaggeration=EX,cfg_weight=float(cfg),temperature=0.8)
        f=os.path.join(HERE,'takes',f"{VID}_r{vi+1}{k+1}.wav"); ta.save(f,w,tts.sr)
        segs=list(asr.transcribe(f,language="fr",word_timestamps=True)[0]); W=[x for s in segs for x in s.words]
        heard=' '.join(s.text.strip() for s in segs); flat=[(j,t) for j,x in enumerate(W) for t in norm(x.word)]
        sm=difflib.SequenceMatcher(None,norm(text),[t for _,t in flat]); sim=sm.ratio()
        last=max([flat[b.b+b.size-1][0] for b in sm.get_matching_blocks() if b.size],default=None)
        print(f"{VID} r{vi+1}{k+1} cfg={cfg} sim={sim:.2f} | {heard}",flush=True)
        if last is not None and sim>=0.97:
            st=max(0,W[0].start-0.06); T[idx].update(text=text,file=f,start=st,end=W[last].end+0.15,sim=sim,
                words=[dict(w=x.word,s=x.start-st,e=x.end-st) for x in W[:last+1]])
            json.dump(T,open(P,'w'),ensure_ascii=False,indent=1); print(f"  -> {VID} uses {os.path.basename(f)}: {text}"); sys.exit(0)
print("no clean take"); sys.exit(1)
