"""audio.py <ep>: voice + own synthesized music and paper sounds -> <ep>/mix.wav (48 kHz stereo). Every sound here is computed, nothing is sampled."""
import json,sys,subprocess,numpy as np,glob,wave
ep=sys.argv[1]; SR=48000; FF=glob.glob("venv/lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg*")[0]
tl=json.load(open(f"{ep}/timeline.json")); N=int((tl["dur"]+.05)*SR); rng=np.random.default_rng(7)
def dec(p): return np.frombuffer(subprocess.run([FF,"-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32)
voice=np.zeros(N)
for l in tl["lines"]:
    a=dec(f"{ep}/{l['id']}.mp3"); i=int(l["t0"]*SR); a=a[:N-i]; voice[i:i+len(a)]+=a
act=np.abs(voice)>.02; voice*=.1/np.sqrt(np.mean(voice[act]**2)); voice=np.tanh(voice*1.6)/1.6
def bp(n,lo,hi):
    f=np.fft.rfft(rng.standard_normal(n)); q=np.fft.rfftfreq(n,1/SR); return np.fft.irfft(f*np.exp(-((np.log(np.maximum(q,1))-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2),n)
E=lambda n,a,d:np.minimum(np.arange(n)/SR/a,1)*np.exp(-np.arange(n)/SR/d)
nz=lambda x:x/np.max(np.abs(x))
def sfx(k):
    if k=="paper": n=int(.32*SR); return nz(bp(n,1500,7000)*np.sin(np.pi*np.linspace(0,1,n))**2*(1+.5*np.sign(np.sin(np.linspace(0,60,n)))))*.16
    if k=="slide": n=int(.6*SR); return nz(bp(n,900,4500)*np.sin(np.pi*np.linspace(0,1,n)**.7)**2)*.13
    if k=="pop": n=int(.16*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(420*t+900*t*t*3))*E(n,.003,.035)*.26+nz(bp(n,2000,8000))*E(n,.001,.01)*.08
    if k=="stamp": n=int(.3*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(95*t-60*t*t))*E(n,.002,.07)*.5+nz(bp(n,500,3000))*E(n,.001,.03)*.25
    if k=="snap": n=int(.45*SR); t=np.arange(n)/SR; return nz(bp(n,1200,9000))*E(n,.0005,.018)*.75+np.sin(2*np.pi*170*t)*E(n,.001,.06)*.5+np.sin(2*np.pi*1870*t)*E(n,.001,.09)*.12
    if k=="creak": n=int(.8*SR); t=np.arange(n)/SR; return np.tanh(6*np.sin(2*np.pi*np.cumsum(70+25*np.sin(t*7))/SR))*nz(bp(n,300,1200))*np.sin(np.pi*np.linspace(0,1,n))*.12
    if k=="car": n=int(4.2*SR); t=np.arange(n)/SR; return (np.maximum(0,np.sin(2*np.pi*11*t))**6*nz(bp(n,90,420))*.35+np.sin(2*np.pi*55*t)*.04)*np.minimum(1,np.minimum(t/.4,(4.2-t)/.8))*.6
    if k=="press": n=int(1.7*SR); t=np.arange(n)/SR; return np.maximum(0,np.sin(2*np.pi*3.2*t))**10*nz(bp(n,150,1500))*.35
    if k=="tick": n=int(.05*SR); return nz(bp(n,2500,6000))*E(n,.0005,.006)*.2
    if k=="click": n=int(.12*SR); return nz(bp(n,900,5000))*E(n,.0005,.01)*.5
    if k=="night": n=int(3*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*4300*t)*np.maximum(0,np.sin(2*np.pi*17*t))*np.maximum(0,np.sin(2*np.pi*1.4*t))**2*.03
fx=np.zeros((N,2))
def put(k,t,g=1,pan=0):
    a=sfx(k)*g; i=int(t*SR)
    if i<0 or i>=N: return
    a=a[:N-i]; fx[i:i+len(a),0]+=a*min(1,1-pan); fx[i:i+len(a),1]+=a*min(1,1+pan)
for k,t,*r in json.load(open(f"{ep}/cues.json")): put(k,t,*r)
# music: a sneaky plucked tune (Karplus-Strong strings), written here
def pluck(f,d,bright=.5):
    n=int(d*SR); p=int(SR/f); b=rng.uniform(-1,1,p); b=np.convolve(np.r_[b,b],[.5,.5],"same")[p:]*bright+np.convolve(np.r_[b,b],np.ones(6)/6,"same")[p:]*(1-bright)
    out=np.empty(n+p); out[:p]=b
    for i in range(p,n+p,p-1 if p>1 else 1):
        m=min(p-1,n+p-i); out[i:i+m]=.996*.5*(out[i-p:i-p+m]+out[i-p+1:i-p+1+m])
    return out[:n]*np.minimum(1,np.arange(n)[::-1]/800)
mus=np.zeros((N,2)); m=json.load(open(f"{ep}/music.json")); bpm=m["bpm"]; q=60/bpm; hz=lambda k:440*2**((k-69)/12); C={}
def note(k,t,d,g,pan,br=.5):
    i=int(t*SR)
    if i>=N or k is None: return
    a=C.setdefault((k,d,br),pluck(hz(k),d,br)); a=a[:N-i]*g; mus[i:i+len(a),0]+=a*(1-pan); mus[i:i+len(a),1]+=a*(1+pan)
prog=m["prog"]; t=0; bar=0
stops=m.get("stops",[])
quiet=lambda t:any(a<=t<b for a,b in stops)
while t<tl["dur"]-.8:
    root,ch=prog[bar%len(prog)]; mel=m["mel"][bar%len(m["mel"])]
    for b in range(4):
        x=t+b*q
        if not quiet(x):
            note(root-12+(7 if b==2 else 0),x,.9,.30 if b%2==0 else .16,0,.15)
            for c in ch: note(c,x+q*.5*1.12,.22,.075,-.3,.6)
    for off,k,d in mel:
        x=t+off*q
        if not quiet(x): note(k,x+(q*.06 if off%1 else 0),d,.15,.3,.8)
    t+=4*q; bar+=1
# room for the music, then duck it under the voice
ir=rng.standard_normal((int(.5*SR),2))*np.exp(-np.arange(int(.5*SR))/SR/.11)[:,None]*.03; L=1<<int(np.ceil(np.log2(N+len(ir))))
mus+=np.fft.irfft(np.fft.rfft(mus,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N]
k=int(.18*SR); env=np.convolve(np.abs(voice),np.ones(k)/k,"same"); duck=1-.45*np.clip(env/.05,0,1)
mix=voice[:,None]*1.0+mus*duck[:,None]*m.get("gain",.55)+fx*.8
e=int(.5*SR); mix[-e:]*=np.linspace(1,0,e)[:,None]; mix=np.tanh(mix*1.1/np.max(np.abs(mix))*1.0)
w=wave.open(f"{ep}/mix.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32000).astype("<i2").tobytes()); w.close()
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9); print("voice",r(voice[act]),"music",r(mus*m.get('gain',.55)),"fx",r(fx*.8),"dur",N/SR)
