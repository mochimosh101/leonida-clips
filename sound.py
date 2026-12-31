"""Sound for the kitchen test, all computed: room, kettle, clock, stove, felt piano, a tiny bell."""
import os,re
os.chdir("/root/homelab/light-people"); src=open("ep1/audio.py").read(); src=src[:src.index("# wind follows")]; exec(src); os.chdir("/root/homelab/thumb-post")
F=[60,24,24,23,24,23,24,23,24,23,42]; A=np.r_[0,np.cumsum(F)]/24; D=float(A[-1]); N=int(D*SR); out=np.zeros((N,2)); wet=np.zeros((N,2)); t=np.arange(N)/SR
env=lambda P,V:np.interp(t,P,V)
out+=np.stack([bp(N,90,500),bp(N,110,560)],1)*.012                                               # quiet room
kv=env([0,A[1]-.05,A[1]+.05,A[2],A[2]+.1,A[3],A[6],A[7],A[9],D],[.03,.05,.16,.17,.08,.05,.03,.02,.03,.015])   # kettle: hiss and bubbling, loud up close
hs=bp(N,2500,9000); rb=bp(N,90,420)*(.6+.4*np.sin(2*np.pi*(7+2*np.sin(t*.9))*t)); out+=np.stack([hs*.55+rb*1.5,hs*.45+rb*1.6],1)*kv[:,None]
def tick(x,g,k):
    n=int(.05*SR); q=np.arange(n)/SR; put((np.sin(2*np.pi*k*q)*.4+bp(n,2500,7000)*.6)*np.exp(-q*140),x,g,.1,.3)
for i in range(int(D*2)):                                                                          # clock, near in the window shot
    x=.25+i*.5; tick(x,.40 if A[4]<=x<A[5] else .10,2600 if i%2 else 2150)
for i in range(16): n=int(.012*SR); put(bp(n,1500,8000)*np.linspace(1,0,n)**2,A[7]+rng.uniform(0,.95),rng.uniform(.05,.18),rng.uniform(-.3,.3),.3)    # candle
for i in range(9): n=int(.09*SR); q=np.arange(n)/SR; put(np.sin(2*np.pi*(180+rng.uniform(0,160)+900*q)*q)*np.exp(-q*40),A[9]+rng.uniform(0,.9),.20,rng.uniform(-.3,.3),.3)       # pot
P=[(53,(60,65,69)),(48,(60,64,67)),(50,(57,65,69)),(46,(58,62,65)),(53,(60,65,69)),(55,(58,62,67)),(48,(58,64,67)),(50,(57,62,65)),(46,(58,62,69)),(48,(58,64,67)),(41,(60,65,69,72))]
MEL=[(72,.05),(77,.85),(76,1.7),(81,A[1]),(79,A[2]),(77,A[3]),(76,A[4]),(74,A[5]),(76,A[6]),(77,A[7]),(74,A[8]),(72,A[9]),(77,A[10]),(81,A[10]+.45),(84,A[10]+.9)]
for i,(b,ch) in enumerate(P):
    x=A[i]; put(piano(b,3.2,.6),x,.75,-.15,.5); d=A[i+1]-A[i]
    for z,k in enumerate(ch): put(pad(k,d+.8,.3),x,.9,(-.4,.4,0,.2)[z],.7); put(piano(k,2.4,.5),x+(z+1)*min(d,1.6)/4,.36,.12,.6)
put(pad(53,2.6,.9),0,.7,0,.6)
for k,x in MEL: put(piano(k,2.6,.7),x,.55,.2,.7)
for z,k in enumerate((89,93)): put(bell(k,1.8),A[10]+1.15+z*.14,.45,.2,.9)                             # the little shop bell
ir=rng.standard_normal((int(1.6*SR),2))*np.exp(-np.arange(int(1.6*SR))/SR/.38)[:,None]; ir/=np.sqrt((ir**2).sum(0)); L=1<<int(np.ceil(np.log2(N+len(ir))))
m=out+np.fft.irfft(np.fft.rfft(wet,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N]*.5; e=int(.5*SR); m[-e:]*=np.linspace(1,0,e)[:,None]; m=np.tanh(m/np.percentile(np.abs(m),99.9)*.9)
f=wave.open("mix.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(m,-1,1)*31000).astype("<i2").tobytes()); f.close(); print(D,[round(float(20*np.log10(np.sqrt(np.mean(m[int(A[i]*SR):int(A[i+1]*SR)]**2))))) for i in range(11)])
