"""Sound for story 2. The instruments come from ep1/audio.py; nothing is sampled."""
import re,numpy as np,wave
src=open("ep1/audio.py").read(); src=src[:src.index("# wind follows")].replace('open("ep1/scenes.js")','open("ep2/scenes.js")'); exec(src)
A0=NEW[0]; A=NEW[1:]  # A[0] is the second shot, so the old numbering still fits
def pizz(k,v=1):
    n=int(.5*SR); t=np.arange(n)/SR; f=hz(k); return sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(7+3*h))/h**1.3 for h in range(1,7))*.34*v*np.minimum(1,t/.002)
def beep(f,d=.12,v=.12): n=int(d*SR); t=np.arange(n)/SR; return np.tanh(2*np.sin(2*np.pi*f*t))*v*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)
def hum(d,v=.05,f=100): n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*2*f*t)+.3*np.sin(2*np.pi*3*f*t+1))*v*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)
def rise(a,b,d,v=.1): n=int(d*SR); t=np.arange(n)/SR; f=a*(b/a)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*v*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05)
def pop(): n=int(.35*SR); t=np.arange(n)/SR; return bp(n,900,9000)*np.exp(-t/.035)*.7+np.sin(2*np.pi*(240*t-240*t*t))*np.exp(-t/.05)*.4
def glass(): 
    y=np.zeros(int(.7*SR))
    for i in range(9): a=bell(int(96+rng.integers(0,20)),.35)*.3; j=int(rng.uniform(0,.3)*SR); y[j:j+len(a)]+=a[:len(y)-j]
    return y
def boom(): n=int(1.0*SR); t=np.arange(n)/SR; return bp(n,120,2600)*np.exp(-t/.14)*.6+np.sin(2*np.pi*(70*t-22*t*t))*np.exp(-t/.25)*.7
t=np.arange(N)/SR; w=np.interp(t,[0,A[4],A[5],A[6],A[7],A[13],A[14],D],[.035,.07,.02,.02,.09,.06,.04,.02]); out+=np.stack([bp(N,180,900)*w*(1+.4*np.sin(t*1.7)),bp(N,220,1100)*w*(1+.4*np.sin(t*1.3+1))],1)*1.5
OK=lambda x:[put(beep(988,.1),x,1,.2,.3),put(beep(1319,.2),x+.1,1,.2,.4)]; NO=lambda x:[put(beep(150,.28,.2),x,1,.2,.2),put(beep(120,.42,.2),x+.3,1,.2,.2)]
# scans
put(boom()*.6,.10); NO(.12); put(crunch(),.7); put(crunch(),1.0); put(piano(48,1.6,1),.12,.9)
put(rise(300,1500,.5),A[0]+.1); OK(A[0]+.6); put(whoosh(.7,300,2500),A[0]+.75); put(hum(1.8,.03,120),A[0])
put(rise(300,420,.35),A[1]+.1); put(beep(150,.3,.16),A[1]+.45); put(whoosh(.4),A[1]+.6); put(hum(1.5,.045,120),A[1]+1.0); put(glass()*.4,A[1]+1.0); put(rise(420,1700,.45),A[1]+1.15); OK(A[1]+1.6)
put(hum(2.2,.05,120),A[2]); [put(crunch(),A[2]+i*.17,.8,0,.1) for i in range(13)]; put(rise(700,1200,.09,.2),A[2]+1.2); put(rise(700,1200,.09,.2),A[2]+1.45)
put(rise(260,300,.5),A[3]+.4); NO(A[3]+1.15); [put(crunch(),A[3]+i*.18,.8,0,.1) for i in range(3)]; [put(crunch(),A[4]+.5+i*.24,.8,-.3,.1) for i in range(6)]
# party, fireworks, then the lamps go
for i in range(5): put(whoosh(.35,800,5000),A[5]+.1+i*.45,.7,(-.5,.5,0)[i%3]); put(pop()*.45,A[5]+.38+i*.45,1,(-.5,.5,0)[i%3],.7)
put(hum(1.6,.09,120),A[6]); [ (put(pop(),A[6]+.35+i*.3,1,(-.6,-.2,.2,.6)[i]),put(glass(),A[6]+.38+i*.3,.8,(-.6,-.2,.2,.6)[i])) for i in range(4)]; put(rise(500,60,.7,.14),A[6]+1.2)
[put(pizz(84+[0,3,-2,5,1,-4,7][i],.45),A[7]+.12+i*.11,1,(-.6,-.2,.3,.7,-.4,.5,0)[i],.5) for i in range(7)]; [put(pizz(k,.4),A[7]+1.15+i*.16,1,0,.5) for i,k in enumerate((79,78))]
[put(crunch(),A[8]+.3+i*.24,.25+.05*i,0,.2) for i in range(8)]; [put(crunch(),A[9]+i*.23,.8,-.3+.06*i,.1) for i in range(9)]
put(glass()*.6,A[10]+.9); put(thud(90,.3)*.4,A[10]+.92); put(whoosh(.65,700,4200),A[10]+1.05,.7); put(bell(76),A[10]+1.7,1,0,.8); put(bell(83,1.8),A[10]+1.8,.5,.2,.8)
[put(bell([72,76,79,84,88][i],1.8),A[11]+.12+i*.35,.7,.4-.2*i,.8) for i in range(5)]; [put(bell([72,76,79,84,88,91][rng.integers(0,6)],1.3),A[12]+.2+i*.13,.2,rng.uniform(-.8,.8),.9) for i in range(19)]
[put(crunch(),A[13]+.2+i*.2,.7,-.4,.1) for i in range(6)]; put(whoosh(.7,700,4200),A[14]+.5,.7); put(bell(79),A[14]+1.2,1,0,.8); put(bell(86,1.8),A[14]+1.3,.5,.2,.8)
put(hum(2.1,.05,120),A[15]); put(rise(300,420,.55),A[15]+.1); put(rise(300,1500,.3,.14),A[15]+.7); put(rise(400,3200,1.15,.15),A[15]+1.0); [put(beep((1500,900)[i%2],.06,.12),A[15]+1.0+i*.09) for i in range(12)]; put(boom(),A[15]+2.15,1.1); put(glass(),A[15]+2.2); put(rise(420,900,.12,.16),A[16]+1.45); put(rise(500,1100,.1,.16),A[16]+1.62)
# music: a cheeky plucked march at the gate; piano once the real lights come on
def march(a,b,g=1,tr=0):
    q=.30; x=a; i=0; bass=[48,55,48,55,51,58,50,55]; top=[None,72,75,72,None,75,74,71]
    while x<b-.05:
        put(pizz(bass[i%8]+tr,.9),x,g,-.2,.3)
        if top[i%8]: put(pizz(top[i%8]+tr,.6),x+q/2*1.1,g,.25,.4)
        if i%4==3: put(pizz(79+tr,.45),x+q*.75,g,.4,.4)
        x+=q; i+=1
march(A[0]+.05,A[3]+1.1,.9)
for x,k in((A[3]+1.7,63),(A[4]+.3,62),(A[4]+1.0,60),(A[4]+1.5,55)): put(piano(k,2.6,.7),x,.8,0,.6)
x=A[5]; i=0
while x<A[6]+.3:   # party
    put(thud(58,.2)*.55,x); put(pizz([60,64,67,72][i%4]+12,.8),x,1,.3,.3); put(pizz([60,64,67,72][(i+2)%4]+12,.6),x+.125,1,-.3,.3); put(bp(int(.05*SR),5000,12000)*np.exp(-np.arange(int(.05*SR))/SR/.012)*.15,x+.125); x+=.25; i+=1
for x,k in((A[8]+.6,67),(A[8]+1.3,72),(A[9]+.1,76),(A[9]+1.0,74),(A[9]+1.9,72),(A[10]+.5,69)): put(piano(k,3,.7),x,.8,.1,.7)
warm=[(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])]; mel=[[76,79,84,79],[74,79,83,79],[72,76,81,76],[77,81,84,81]]; q=1.7; x=A[10]+1.7; i=0
while x<D-.8:
    if A[15]+.6<x+q*.5 and x<A[16]-.35: x+=q*.25; continue
    b,ch=warm[i%4]; put(piano(b,3,.9),x,.9,-.2,.5); g=.9 if x>A[11] else .5
    for z,k in enumerate(ch): put(piano(k,2,.6),x+(z+1)*q/4,.45,.1,.5); put(pad(k,2.4,.5),x,1.2*g,(-.4,.4,0)[z],.7)
    for z,k in enumerate(mel[i%4]): put(piano(k,2,.95),x+z*q/4,.62*g,.25,.6)
    x+=q; i+=1
ir=rng.standard_normal((int(2.0*SR),2))*np.exp(-np.arange(int(2.0*SR))/SR/.5)[:,None]; ir/=np.sqrt((ir**2).sum(0)); L=1<<int(np.ceil(np.log2(N+len(ir))))
m=out+np.fft.irfft(np.fft.rfft(wet,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N]*.5
e=int(.9*SR); m[-e:]*=np.linspace(1,0,e)[:,None]; m=np.tanh(m/np.percentile(np.abs(m),99.9)*.95)
f=wave.open("ep2/mix.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(m,-1,1)*31000).astype("<i2").tobytes()); f.close()
for i in range(len(A)-1): print(i,round(20*np.log10(np.sqrt(np.mean(m[int(A[i]*SR):int(A[i+1]*SR)]**2))+1e-9),1),end=" ")
