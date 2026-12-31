"""The last bus: doors, steps, fluorescent hum, and a small choir, all computed from song.json."""
import os,json
os.chdir("/root/homelab/light-people"); src=open("ep1/audio.py").read(); src=src[:src.index("# wind follows")]; exec(src); os.chdir("/root/homelab/thumb-post/bus")
S_=json.load(open("song.json")); BELL=S_["bell"]; D=16.; N=int(D*SR); out=np.zeros((N,2)); wet=np.zeros((N,2)); t=np.arange(N)/SR
F={"a":((760,110,1),(1180,130,.55),(2600,220,.28),(3400,300,.16)),"o":((480,90,1),(860,110,.5),(2500,220,.14),(3300,300,.10)),"u":((340,70,1),(720,100,.35),(2350,220,.08),(3200,300,.05))}
def voice(k,d,w="a",size=1.,vib=5.4,breath=.02,seed=0):
    """one singer: a buzz shaped by the vowel, with a slide in, vibrato and breath"""
    n=int((d+.10)*SR); q=np.arange(n)/SR; r=np.random.default_rng(seed); f=hz(k)*2**((-1.1*np.exp(-q/.05)+.22*np.sin(2*np.pi*(vib+r.uniform(-.3,.3))*q+r.uniform(0,6))*np.clip((q-.22)/.3,0,1)+.05*np.interp(q,np.arange(0,d+.4,.09),r.standard_normal(len(np.arange(0,d+.4,.09)))))/12); ph=2*np.pi*np.cumsum(f)/SR; y=np.zeros(n)
    f0=hz(k)
    for h in range(1,int(min(40,9000/f0))+1):
        fh=f0*h; a=sum(g*np.exp(-((fh-c*size)/(b*1.25))**2) for c,b,g in F[w])+.02; y+=np.sin(h*ph+h*.7)*a/h**.55
    y+=bp(n,900,6500)*breath*3; y/=np.max(np.abs(y)); return y*np.minimum(1,q/.05)*np.minimum(1,np.maximum(0,(d+.08-q)/.08))
SING=dict(loaf=(1.0,-.45,.50),owl=(1.08,.45,.46),mop=(1.10,-.35,.46),torch=(.95,-.25,.44),moths=(1.25,.35,.42),long=(.82,0,.62),bin=(.9,.4,.55),nib=(1.45,.0,.85))
for j,n_ in enumerate(S_["notes"]):
    z,p,g=SING[n_["v"]]
    if n_["v"]=="bin": put(voice(n_["k"],n_["d"],"o",z,breath=.05,seed=j)*.9,n_["t"],g,p,.35); put(thud(hz(n_["k"]),.18)*.6,n_["t"],g,p,.2); continue
    for c in range(3 if n_["t"]>=8 and n_["v"]!="nib" else (2 if n_["v"]=="moths" else 1)): put(voice(n_["k"]+rng.uniform(-.07,.07),n_["d"],n_["w"],z,seed=j*7+c),n_["t"]+c*.012,g*(.62 if c else 1)*(1 if n_["t"]>=8 else .8),float(np.clip(p+(c-1)*.25*(c>0),-.9,.9)),.6)
# a little band under the choir: finger snaps, soft bass, bells
for i in range(6):
    x=8+i*.72
    if x<BELL-.1: n=int(.06*SR); q=np.arange(n)/SR; put(bp(n,1400,5200)*np.exp(-q*70)*.6,x+.36,.7,.2,.5); put(thud(55,.3),x,.7,0,.2)
for i,k in enumerate((77,81,84,77,81,86,74,77,82,76,79,84,77,81,84,89)): put(bell(k,1.3),8+i*.27,.30,(-.6,.6,-.2,.3)[i%4],.8)
# the bus: hum, hiss, doors, steps, straps, bell
w=np.interp(t,[0,.6,1.6,7.9,8.0,BELL,BELL+.02,D],[.010,.016,.030,.030,.006,.006,.034,.034]); buzz=sum(np.sin(2*np.pi*100*h*t+h)/h for h in(1,2,3,5,7)); out+=(buzz*w*.9)[:,None]; out+=np.stack([bp(N,60,340),bp(N,65,360)],1)*np.interp(t,[0,1.5,D],[.05,.03,.03])[:,None]
n=int(.75*SR); q=np.arange(n)/SR; put(bp(n,2200,9000)*np.minimum(1,q/.02)*np.exp(-q*4.2)*.55,.12,1,0,.4); put(thud(80,.3),.98,.9,0,.4); put(bp(int(.12*SR),300,2500)*np.exp(-np.arange(int(.12*SR))/SR*40)*.5,.98,1,.2,.4)
for i,x in enumerate(np.arange(1.25,3.35,.588)): put(thud(70 if i%2 else 62,.22)*.55,x,.8,(-.15,.15)[i%2],.35)
for i in range(7): put(np.sin(2*np.pi*np.linspace(1500,1900,int(.035*SR))*np.arange(int(.035*SR))/SR)*.05,4.45+i*.12,.9,-.6+i*.2,.3)     # seven pairs of eyes blink, one after the other
for z,(k,g) in enumerate(((88,1.0),(84,.8))): put(bell(k,1.6),BELL+z*.16,g*1.5,.1,.7)
n=int(.08*SR); q=np.arange(n)/SR; put(bp(n,600,4000)*np.exp(-q*60)*.5,BELL,1,0,.3)
def sq(f0,f1,d,g=.1): n=int(d*SR); q=np.arange(n)/SR; p=2*np.pi*np.cumsum(f0+(f1-f0)*q/d)/SR; return (np.sin(p)+.4*np.sin(2*p))*g*np.minimum(1,q/.01)*np.minimum(1,(d-q)/.03)
put(sq(300,900,.16),13.3,.8,0,.3); put(sq(520,430,.10),14.72,.7,0,.3); put(sq(430,520,.10),14.96,.7,0,.3); put(sq(900,240,.32),15.15,.8,0,.3)
ir=rng.standard_normal((int(.9*SR),2))*np.exp(-np.arange(int(.9*SR))/SR/.20)[:,None]; ir/=np.sqrt((ir**2).sum(0)); L=1<<int(np.ceil(np.log2(N+len(ir))))
m=out+np.fft.irfft(np.fft.rfft(wet,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N]*.5; e=int(.3*SR); m[-e:]*=np.linspace(1,0,e)[:,None]; m=np.tanh(m/np.percentile(np.abs(m),99.9)*.9)
f=wave.open("mix.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(m,-1,1)*31000).astype("<i2").tobytes()); f.close()
print([round(float(20*np.log10(np.sqrt(np.mean(m[int(a*SR):int((a+1)*SR)]**2))+1e-9))) for a in range(16)])
# check the tuning: strongest low partial of each chord against the bass line
for i in range(5): a=m[int((8.25+i*.72)*SR):int((8.62+i*.72)*SR),0]; sp=np.abs(np.fft.rfft(a*np.hanning(len(a)),1<<17)); fr=np.fft.rfftfreq(1<<17,1/SR); top=[]; s2=sp.copy()
