"""Records short lines with the open voice Chatterbox (MIT), built-in voice only, and checks what was said with a speech recognizer."""
import torch,os,json,soundfile as sf
os.makedirs("out",exist_ok=True); torch.set_num_threads(4)
L=json.load(open("lines.json")); log=[]
def go(tag,model,opts):
    for k,t in L:
        for i,o in enumerate(opts):
            torch.manual_seed(11+i*7)
            try: w=model.generate(t,**o); n=f"out/{k}_{tag}{i}.wav"; sf.write(n,w.squeeze().cpu().numpy(),model.sr); print(n,round(w.shape[-1]/model.sr,2),flush=True)
            except Exception as e: print("FAIL",k,tag,i,repr(e)[:200],flush=True)
try:
    from chatterbox.tts import ChatterboxTTS
    m=ChatterboxTTS.from_pretrained(device="cpu"); L=[[k,__import__("re").sub(r"\[[a-z ]+\]\s*","",t)] for k,t in L]; go("c",m,[dict(exaggeration=.6,cfg_weight=.5),dict(exaggeration=.8,cfg_weight=.4),dict(exaggeration=.95,cfg_weight=.35)]); del m
except Exception as e: print("classic",repr(e)[:400])
from faster_whisper import WhisperModel
import glob
a=WhisperModel("small.en",compute_type="int8")
for f in sorted(glob.glob("out/*.wav")): s,_=a.transcribe(f); print("HEARD",f," ".join(x.text for x in s).strip(),flush=True)
