# Natural French voice with Chatterbox Multilingual (MIT): several takes per passage, each transcribed,
# the clearest take kept and trimmed after its last word. Writes takes/ + takes.json for voix_place.py.
# Usage: HF_HUB_DISABLE_XET=1 python voix_humaine.py [ref.wav]   (pip install chatterbox-tts faster-whisper)
import os, sys, json, re, difflib, torch, torchaudio as ta, numpy as np
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'takes'); os.makedirs(OUT,exist_ok=True)
# passage start (first subtitle), latest end, text
P=[(4.33,8.75,"T'es la plus belle, incroyable, capable… une personne forte."),
   (8.83,14.45,"Et… je voulais juste te le rappeler. Parce que parfois, on a besoin qu'on nous le redise."),
   (14.53,19.6,"T'es là pour une raison. T'es exactement là où tu dois être."),
   (19.70,22.1,"Et tu vas y arriver."),
   (22.23,24.45,"Je t'aime, et je suis fière de toi."),
   (24.57,29.45,"Et tu comptes vraiment. Le monde est plus beau parce que t'es là."),
   (29.57,34.5,"Continue, continue de briller. Et n'oublie pas : tu vas y arriver.")]
REF=sys.argv[1] if len(sys.argv)>1 else None
TAKES=int(os.environ.get('TAKES','3'))
norm=lambda s:re.sub(r"[^a-zàâçéèêëîïôûùüÿœ ]","",s.lower().replace("tu es","t'es").replace("'"," ")).split()
tts=ChatterboxMultilingualTTS.from_pretrained(device="cpu"); asr=WhisperModel("small",device="cpu",compute_type="int8")
res=[]
for i,(a,b,txt) in enumerate(P):
    best=None
    for k in range(TAKES):
        torch.manual_seed(100*i+k)
        w=tts.generate(txt,language_id="fr",audio_prompt_path=REF,exaggeration=float(os.environ.get('EXAG','0.5')),cfg_weight=float(os.environ.get('CFG','0.35')),temperature=0.8)
        f=os.path.join(OUT,f'p{i+1}_t{k+1}.wav'); ta.save(f,w,tts.sr)
        segs,_=asr.transcribe(f,language="fr",word_timestamps=True); segs=list(segs)
        words=[x for s in segs for x in s.words]; heard=' '.join(s.text.strip() for s in segs)
        # keep only the words of the passage: stop at the last word that matches the text's last word
        want=norm(txt); got=[norm(x.word) for x in words]
        flat=[(j,t) for j,ws in enumerate(got) for t in ws]
        sim=difflib.SequenceMatcher(None,want,[t for _,t in flat]).ratio()
        sm=difflib.SequenceMatcher(None,want,[t for _,t in flat]); last=None
        for blk in sm.get_matching_blocks():
            if blk.size: last=flat[blk.b+blk.size-1][0]
        if last is None: continue
        start=max(0,words[0].start-0.05); end=words[last].end+0.12
        dur=end-start; lp=float(np.mean([s.avg_logprob for s in segs]))
        fit=dur<= (b-a)*1.06
        score=sim*2+lp+(0.5 if fit else -abs(dur-(b-a)))-(5 if sim<0.95 else 0)  # never keep a take with extra or missing words
        print(f'p{i+1} t{k+1} sim={sim:.2f} logp={lp:.2f} dur={dur:.2f}/{b-a:.2f} | {heard}',flush=True)
        cand=dict(file=f,start=start,end=end,score=score,sim=sim,dur=dur,
                  words=[dict(w=x.word,s=x.start-start,e=x.end-start) for x in words[:last+1]])
        if best is None or score>best['score']: best=cand
    best.update(t0=a,tmax=b,text=txt); res.append(best); print(f'  -> p{i+1}: {os.path.basename(best["file"])}',flush=True)
json.dump(res,open(os.path.join(HERE,'takes.json'),'w'),ensure_ascii=False,indent=1); print('takes ok')
