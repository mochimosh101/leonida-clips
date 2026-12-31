# words with times and loudness per half second
import sys,glob,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("medium.en",device="cpu",compute_type="int8")
for f in sorted(glob.glob(sys.argv[1]+"/*.wav")):
    x16=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    seg,_=m.transcribe(x16,word_timestamps=True,vad_filter=False)
    w=[(x.word.strip(),round(x.start,2),round(x.end,2),round(x.probability,2)) for s in seg for x in s.words]
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    n=4000; db=[round(20*np.log10(np.sqrt(np.mean(a[i:i+n]**2))+1e-6),1) for i in range(0,len(a)-n+1,n)]
    json.dump({"text":" ".join(x[0] for x in w),"words":w,"db":[float(x) for x in db]},open(f[:-4]+".json","w"))
    print(f," ".join(x[0] for x in w)); print(db)
