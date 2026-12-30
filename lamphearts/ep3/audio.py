"""Sound for story 3: every blink of light is a note. Instruments come from ep1/audio.py; nothing is sampled."""
src=open("ep1/audio.py").read(); src=src[:src.index("# wind follows")].replace('open("ep1/scenes.js")','open("ep3/scenes.js")'); exec(src)
A=NEW; t=np.arange(N)/SR
w=np.interp(t,[0,A[3],A[3]+.1,A[4],A[9],A[10],A[11],A[12],A[12]+.1,A[13],A[14],A[15],D],[.05,.05,.02,.04,.05,.08,.2,.17,.05,.04,.012,.02,.025]); out+=np.stack([bp(N,180,900)*w*(1+.4*np.sin(t*1.7)),bp(N,220,1100)*w*(1+.4*np.sin(t*1.3+1))],1)*1.5
def note(k,x,g=1,pan=0): put(bell(k,2.6),x,g,pan,.9); put(piano(k,2.6,.8),x,g*.7,pan,.7)
H,L=76,79    # her note, Lu's note
note(H,.05,1.1,-.2); note(H,.42,.9,-.2)
for x in(.4,.8): note(H,A[1]+x,.7,-.3)
for i in range(4):
    for x in(.1,.34): note(H-(0,0,1,1)[i],A[2]+i*.7+x,(.85,.7,.6,.45)[i],-.25)
n=int(.75*SR); put(bp(n,900,6000)*np.minimum(1,np.arange(n)/SR/.05)*.10,A[2]+.68)      # rain
for x in(.55,.95): note(H,A[3]+x,.45,.4)
put(whoosh(.3,300,1500),A[3]+.95,.6)
for x in(1.0,1.45): note(L,A[4]+x,1.0,.25)
put(piano(55,3,.9),A[5]+.28,.9,-.1,.6)
for z,x in enumerate((1.3,1.65,2.0)): note((76,79,84)[z],A[5]+x,1.0,-.2)
for c in range(3):
    for z,x in enumerate((.1,.33)): note(((76,79),(77,81),(79,84))[c][z],A[6]+c*1.2+x,.8,-.35)
    for z,x in enumerate((.6,.83)): note(((79,83),(81,84),(84,88))[c][z],A[6]+c*1.2+x,.8,.35)
put(bp(int(.10*SR),300,1300)*np.exp(-np.arange(int(.10*SR))/SR/.03)*.5,A[6]+2.98); put(bp(int(.10*SR),300,1300)*np.exp(-np.arange(int(.10*SR))/SR/.03)*.5,A[6]+3.2)   # a small woof
for i in range(18): put(bell((72,76,79,84,81,88)[i%6],1.5),A[7]+.35+i*.13,.25+.02*i,rng.uniform(-.7,.7),.8)
def chord(x,b,ch,q,g=1,drive=0):
    put(piano(b,3,1),x,.9*g,-.2,.5); put(piano(b-12,3,1),x,.5*g,0,.4)
    for z,k in enumerate(ch): put(pad(k,q+.7,.25),x,1.3*g,(-.4,.4,0)[z],.7); put(piano(k,1.8,.7),x+(z+1)*q/4,.45*g,.15,.5)
    if drive:
        for z in range(4): put(thud(58,.2)*.45,x+z*q/4); put(bp(int(.05*SR),5000,12000)*np.exp(-np.arange(int(.05*SR))/SR/.012)*.12,x+z*q/4+q/8)
P4=[(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])]
for i,x in enumerate(np.arange(A[4]+1.0,A[7]-.4,1.7)): chord(x,*P4[i%4],1.7,.5)
q=1.21; x=A[7]+.1; i=0
while x<A[9]-.5:
    chord(x,*P4[i%4],q,.9 if x>A[8]-.3 else .6,x>A[8]-.3)
    for z,k in enumerate(((84,88,91,88),(83,86,91,86),(84,88,93,88),(84,89,93,96))[i%4]): put(bell(k,1.4),x+z*q/4,.35,(-.5,.5,-.2,.2)[z],.8); put(piano(k,1.8,.9),x+z*q/4,.5,.2,.6)
    x+=q; i+=1
# the night without an answer
for x in(.3,.6): note(L,A[9]+x,.8,.3)
for x in(.3,.6,.9): note(L,A[10]+x,.7,.25)
for i in range(6): put(thud(52,.3),A[9]+1.5+i*.55,.6)
for x,k in((A[10]+1.3,69),(A[10]+1.9,64)): put(piano(k,3,.7),x,.7,.1,.8)
for i in range(20): put(crunch(),A[11]+i*.15,.9,rng.uniform(-.4,.4),.1); put(pad((45,57,60,64)[i%4],.5,.05),A[11]+i*.15,.9,0,.3)
for i,(x,k) in enumerate(zip(np.arange(A[11],A[12]-.1,.3),(69,72,76,74,72,76,79,77,76,79,81))): put(piano(k,1.6,.9),x,.7,.15,.5)
for i in range(3): put(thud(46,.35),A[12]+.3+i*.8,.5*(1-.2*i)); note(H,A[12]+.6+i*.7,.22,-.2)
put(thud(70,.4),A[13]+.25,.8); put(whoosh(.5,300,2500),A[13]+.25,.8)
[put(crunch(),A[13]+.4+i*.12,.5,.4-.05*i,.1) for i in range(6)]
put(whoosh(.7,700,4200),A[13]+1.5,.7); note(H,A[13]+2.2,1.1,-.1); put(bell(83,2),A[13]+2.32,.7,.2,.8); put(bell(88,2),A[13]+2.44,.6,.3,.8)
q=1.6; x=A[13]+2.2; i=0
while x<D-.9:
    chord(x,*P4[i%4],q,.9)
    if x<A[15]+1.6:
        for z,k in enumerate(((76,79,84,79),(74,79,83,86),(76,81,84,81),(77,81,84,89))[i%4]): put(piano(k,2,.95),x+z*q/4,.65,.25,.6)
    x+=q; i+=1
for x in(2.15,2.65,3.3): note(86,A[15]+x,.8,.3)
ir=rng.standard_normal((int(2.2*SR),2))*np.exp(-np.arange(int(2.2*SR))/SR/.55)[:,None]; ir/=np.sqrt((ir**2).sum(0)); Lf=1<<int(np.ceil(np.log2(N+len(ir))))
m=out+np.fft.irfft(np.fft.rfft(wet,Lf,axis=0)*np.fft.rfft(ir,Lf,axis=0),Lf,axis=0)[:N]*.55
e=int(.9*SR); m[-e:]*=np.linspace(1,0,e)[:,None]; m=np.tanh(m/np.percentile(np.abs(m),99.9)*.95)
f=wave.open("ep3/mix.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(m,-1,1)*31000).astype("<i2").tobytes()); f.close()
print(" ".join(f"{i}:{20*np.log10(np.sqrt(np.mean(m[int(A[i]*SR):int(A[i+1]*SR)]**2))+1e-9):.0f}" for i in range(len(A)-1)))
