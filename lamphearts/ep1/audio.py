"""Everything here is computed: piano, strings, bells, wind, steps. No samples."""
import numpy as np, wave
import re
_d=[float(x) for x in re.findall(r"^\[([\d.]+),\(t,d\)",open("ep1/scenes.js").read(),re.M)]; NEW=[0]
for x in _d: NEW.append(round(NEW[-1]+x,3))
SR=48000; D=NEW[-1]; N=int(D*SR); rng=np.random.default_rng(3); out=np.zeros((N,2)); wet=np.zeros((N,2))
C=[0,2.3,4.6,6.8,9.7,11.8,13.6,15.4,17.4,19.8,22.0,24.0,26.9,28.8,31.4,33.8,36.7,39.9,42.9]

def S(t):  # times below are written for the first cut; this moves them to the current one
    i=max(k for k,c in enumerate(C) if t>=c-1e-6); return min(NEW[i]+t-C[i],NEW[i+1])
hz=lambda k:440*2**((k-69)/12)
def put(a,t,g=1,pan=0,send=.35):
    i=int(t*SR); a=a[:max(0,N-i)]*g
    if i<0 or not len(a): return
    for c,q in((0,1-max(0,pan)),(1,1+min(0,pan))): out[i:i+len(a),c]+=a*q; wet[i:i+len(a),c]+=a*q*send
def bp(n,lo,hi):
    f=np.fft.rfft(rng.standard_normal(n)); q=np.fft.rfftfreq(n,1/SR); y=np.fft.irfft(f*np.exp(-((np.log(np.maximum(q,1))-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2),n); return y/np.max(np.abs(y))
def piano(k,d=3.0,v=1):
    n=int(d*SR); t=np.arange(n)/SR; f=hz(k); y=np.zeros(n)
    for h in range(1,9):
        fh=f*h*np.sqrt(1+.0004*h*h)
        if fh<9000: y+=np.sin(2*np.pi*fh*t+h)*np.exp(-t*(1.1+.55*h)*(f/260)**.35)/h**(1.75-.25*v)
    ham=bp(n,600,2600)*np.exp(-t/.012)*.05
    return (y*.32+ham)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.25)*v
def pad(k,d,a=1.2):
    n=int(d*SR); t=np.arange(n)/SR; y=sum(np.sin(2*np.pi*hz(k)*h*t*(1+dt)+p)/h**1.7 for h in range(1,7) for dt,p in((-.0018,0),(.0021,2),(0,4)))
    return y*.05*np.minimum(1,t/a)*np.minimum(1,(d-t)/1.0)
def bell(k,d=2.4): n=int(d*SR); t=np.arange(n)/SR; f=hz(k); return (np.sin(2*np.pi*f*t)*np.exp(-t*2)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*8))*.22*np.minimum(1,t/.002)
def whoosh(d=.7,lo=500,hi=3500): n=int(d*SR); return bp(n,lo,hi)*np.sin(np.pi*np.linspace(0,1,n)**1.4)**2*.22
def thud(f=62,d=.5): n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(f*t+18*np.exp(-t*20)/20))*np.exp(-t/.13)*.8+bp(n,100,900)*np.exp(-t/.04)*.25
def crunch(): n=int(.14*SR); return bp(n,700,5200)*np.exp(-np.arange(n)/SR/.035)*(.5+.5*rng.random(n))*.2
# wind follows the story: calm, storm, still, gone
t=np.arange(N)/SR; w=np.interp(t,[0,14.6,NEW[8],NEW[9],NEW[10],NEW[12],NEW[13],NEW[15]-.8,NEW[16]+.3,NEW[17],NEW[17]+1.1],[.05,.06,.2,.2,.11,.09,.07,.05,.03,.02,.012]); out+=np.stack([bp(N,180,900)*w*(1+.4*np.sin(t*1.7)),bp(N,220,1100)*w*(1+.4*np.sin(t*1.3+1))],1)*1.6
# the old light flickers and dies
for i in range(16):
    x=i/14
    if rng.random()>.35: n=int(.05*SR); q=np.arange(n)/SR; put(np.sign(np.sin(2*np.pi*120*q))*.03+bp(n,2000,7000)*.03,x,1,-.1,.1)
put(thud(48,.6)*.5,1.15); n=int(.5*SR); q=np.arange(n)/SR; put(np.sin(2*np.pi*(700*q-560*q*q))*np.exp(-q*7)*.12,1.12)
# crowds in the snow
for a,b in((2.3,4.6),(NEW[13],NEW[14])):
    x=a
    while x<b: put(crunch(),x,.9,rng.uniform(-.7,.7),.1); x+=rng.uniform(.05,.13)
for a,b,s in((4.6,6.1,.17),(NEW[8],NEW[9],.35),(NEW[14]+.2,NEW[14]+1.4,.14),(NEW[15]+.1,NEW[15]+2.7,.16)):
    x=a
    while x<b: put(crunch(),x,.75,0,.1); x+=s
# each gift: a rising whoosh and a bell, one step higher each time; the last is low and alone
for (go,land),k in zip([(7.8,8.6),(10.05,10.65),(12.0,12.5),(13.8,14.25),(24.5,25.3)],[72,76,79,84,64]): put(whoosh(land-go,700,4200),S(go),.7); put(bell(k),S(land),1,0,.8); put(bell(k+7,1.8),S(land)+.09,.5,.2,.8)
for i in range(5):   # heartbeat while deciding, and lying in the snow, slower
    put(thud(52,.3),NEW[10]+i*.36,.55); 
for i in range(4): put(thud(46,.35),NEW[13]+.1+i*.85,.5*(1-i*.2))
put(thud(58,.7),S(27.5),1.0); put(bp(int(.4*SR),500,4000)*np.exp(-np.arange(int(.4*SR))/SR/.09)*.3,S(27.5))
for i in range(20): put(bell([72,76,79,84,88][i%5],1.6),NEW[16]+.3+i*.13,.22+.012*i,(-.5,.5,.3,-.3,0)[i%5],.9)
n=int(1.2*SR); put(bp(n,300,5000)*np.linspace(0,1,n)**3*.45,NEW[17]-1.18); put(thud(40,1.6),NEW[17],1.3); put(whoosh(1.8,300,6000),NEW[17],1.4)
# piano: A minor while the light runs out, C major when it returns
bar=2.42; sad=[(45,[60,64,69]),(41,[60,65,69]),(48,[60,64,67]),(43,[59,62,67])]; mel=[[76,74,72,None],[72,71,69,None],[67,72,76,None],[74,71,67,None]]
x=1.6; i=0
while x<NEW[12]-.4:
    b,ch=sad[i%4]; g=.75 if x<17 else .55; put(piano(b,3.6,.8),x,g*.8,-.15,.5)
    for j,k in enumerate(ch): put(piano(k,2.6,.55),x+(j+1)*bar/4*.98,g*.5,.1,.5)
    for j,k in enumerate(mel[i%4]):
        if k: put(piano(k,2.8,.9),x+j*bar/4,g*.8,.2,.6)
    x+=bar; i+=1
for tt,k in((NEW[13]+.6,69),(NEW[13]+1.5,64),(NEW[14]+.1,72),(NEW[14]+1,76),(NEW[14]+1.8,79)): put(piano(k,3.2,.7),tt,.7,.1,.8)
for tt,ch in((NEW[15],[53,60,65,69]),(NEW[15]+2.2,[55,62,67,71]),(NEW[15]+4.2,[55,62,65,71])): [put(pad(k,2.8),tt,1.1,(-.3,.3,-.2,.2)[z],.6) for z,k in enumerate(ch)]
for z,k in enumerate([69,72,76,79,81,83]): put(piano(k,2,.7),NEW[15]+.1+z*.47,.6,.1,.6)
joy=[(48,[60,64,67,72]),(43,[59,62,67,74]),(45,[60,64,69,76]),(41,[60,65,69,77])]; jm=[[84,79,76,79],[83,79,74,79],[84,81,76,81],[84,81,79,84]]
x=NEW[17]; i=0; q=1.72
while x<D-.7:
    b,ch=joy[i%4]; put(piano(b,3,1),x,.95,-.2,.5); put(piano(b-12,3,1),x,.6,0,.4)
    for z,k in enumerate(ch): put(pad(k,2.3,.3),x,1.5,(-.4,.4,-.2,.2)[z],.7); put(piano(k,1.8,.7),x+z*q/8+q/8,.42,.15,.5)
    for z,k in enumerate(jm[i%4]): put(piano(k,2,1),x+z*q/4,.75,.25,.6); put(bell(k+12,1.2),x+z*q/4,.10,-.3,.8)
    x+=q; i+=1
ir=rng.standard_normal((int(2.2*SR),2))*np.exp(-np.arange(int(2.2*SR))/SR/.55)[:,None]; ir/=np.sqrt((ir**2).sum(0)); L=1<<int(np.ceil(np.log2(N+len(ir))))
rev=np.fft.irfft(np.fft.rfft(wet,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N]; m=out+rev*.55
e=int(.9*SR); m[-e:]*=np.linspace(1,0,e)[:,None]; m=np.tanh(m/np.percentile(np.abs(m),99.95)*1.05)
f=wave.open("ep1/mix.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(m,-1,1)*31000).astype("<i2").tobytes()); f.close()
for a,b in((0,2),(2,8),(17,20),(28,31),(34,37),(38,44)): print(a,b,round(20*np.log10(np.sqrt(np.mean(m[int(a*SR):int(b*SR)]**2))+1e-9),1))
