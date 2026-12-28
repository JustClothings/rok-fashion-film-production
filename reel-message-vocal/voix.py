# Builds voix-placee.wav (already on the film's timeline): a soft French voice (Piper TTS), one phrase per subtitle group, each placed on its subtitle time.
# Usage: python3 voix.py MODEL.onnx [speaker_id]   (needs: pip install piper-tts)
import sys, os, wave, subprocess, numpy as np, soundfile as sf
try:
    from piper_tts import PiperVoice, SynthesisConfig
except ImportError:
    from piper import PiperVoice, SynthesisConfig
HERE=os.path.dirname(os.path.abspath(__file__)); SR=48000; D=36.0
# (start, latest end, text) — start = first subtitle of the phrase, end = before the next phrase
G=[(4.33,8.75,"T'es la plus belle, incroyable, capable… une personne forte."),
   (8.83,11.6,"Et… je voulais juste te le rappeler."),
   (11.80,14.5,"Parce que parfois, on a besoin qu'on nous le redise."),
   (14.53,16.8,"T'es là pour une raison."),
   (16.97,19.5,"T'es exactement là où tu dois être."),
   (19.70,21.9,"Et tu vas y arriver."),
   (22.23,24.45,"Je t'aime, et je suis fière de toi."),
   (24.57,26.3,"Et tu comptes vraiment."),
   (26.50,29.3,"Le monde est plus beau parce que t'es là."),
   (29.57,30.6,"Continue,"),
   (30.70,31.8,"continue de briller."),
   (31.93,34.45,"Et n'oublie pas : tu vas y arriver.")]
voice=PiperVoice.load(sys.argv[1]); spk=int(sys.argv[2]) if len(sys.argv)>2 else None
cfg=SynthesisConfig(speaker_id=spk,length_scale=1.12,noise_scale=0.55,noise_w_scale=0.8)
out=np.zeros(int(D*SR),np.float32); tmp=os.path.join(HERE,'_v.wav')
for i,(a,b,txt) in enumerate(G):
    with wave.open(tmp,'wb') as w: voice.synthesize_wav(txt,w,syn_config=cfg)
    x,sr=sf.read(tmp,dtype='float32')
    nz=np.where(np.abs(x)>0.01)[0]; x=x[max(0,nz[0]-int(.02*sr)):nz[-1]+int(.08*sr)]  # trim silence
    dur=len(x)/sr; slot=b-a; tempo=max(1.0,dur/slot)
    if tempo>1.0: print(f'  phrase {i+1}: {dur:.2f}s for {slot:.2f}s, sped up x{tempo:.2f}')
    sf.write(tmp,x,sr)
    y=subprocess.run(['ffmpeg','-loglevel','error','-i',tmp,'-af',f'atempo={tempo:.4f},aresample={SR}','-f','f32le','-ac','1','-'],capture_output=True,check=True).stdout
    y=np.frombuffer(y,np.float32); i0=int((a-0.06)*SR); out[i0:i0+len(y)]+=y[:len(out)-i0]
    print(f'{a:6.2f}-{a+len(y)/SR:6.2f} (max {b:5.2f})  {txt}')
os.remove(tmp); sf.write(os.path.join(HERE,'voix-placee.wav'),out,SR); print('voix-placee.wav ok')
