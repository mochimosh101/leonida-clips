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
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    m=ChatterboxTurboTTS.from_pretrained(device="cpu"); print("turbo built-in voice:",m.conds is not None); go("t",m,[dict(temperature=.8),dict(temperature=.95),dict(temperature=1.05)]); del m
except Exception as e: print("turbo",repr(e)[:400])
try:
    from chatterbox.tts import ChatterboxTTS
    m=ChatterboxTTS.from_pretrained(device="cpu"); L=[[k,__import__("re").sub(r"\[[a-z ]+\]\s*","",t)] for k,t in L]; go("c",m,[dict(exaggeration=.5,cfg_weight=.5),dict(exaggeration=.8,cfg_weight=.3),dict(exaggeration=1.1,cfg_weight=.3)]); del m
except Exception as e: print("classic",repr(e)[:400])
from faster_whisper import WhisperModel
import glob
a=WhisperModel("small.en",compute_type="int8")
for f in sorted(glob.glob("out/*.wav")): s,_=a.transcribe(f); print("HEARD",f," ".join(x.text for x in s).strip(),flush=True)
