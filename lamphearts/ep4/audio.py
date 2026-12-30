"""Sound for story 4: the lunchbox has its own four notes. Instruments come from ep1/audio.py; nothing is sampled."""
src=open("ep1/audio.py").read(); src=src[:src.index("# wind follows")].replace('open("ep1/scenes.js")','open("ep4/scenes.js")'); exec(src)
A=NEW; t=np.arange(N)/SR
w=np.interp(t,[0,A[2],A[2]+.1,A[3],A[3]+.1,A[4],A[4]+.1,A[9],A[9]+.1,A[11],A[12],D],[.07,.06,.012,.012,.06,.08,.02,.02,.03,.015,.03,.025]); out+=np.stack([bp(N,180,900)*w*(1+.4*np.sin(t*1.7)),bp(N,220,1100)*w*(1+.4*np.sin(t*1.3+1))],1)*1.5
def note(k,x,g=1,pan=0): put(bell(k,2.6),x,g,pan,.9); put(piano(k,2.6,.8),x,g*.7,pan,.7)
BOX=(72,76,79,83)
def box(x,g=1,st=.13,up=0):
    for z,k in enumerate(BOX): note(k+up,x+z*st,g,(-.3,.3,-.1,.2)[z])
def clack(x,g=1): n=int(.09*SR); q=np.arange(n)/SR; put((np.sin(2*np.pi*1450*q)*.25+np.sin(2*np.pi*2310*q)*.18)*np.exp(-q*60)+bp(n,1200,6000)*np.exp(-q*70)*.3,x,g,0,.25)
def steps(a,b,s,g=.8,pan=0):
    x=a
    while x<b: put(crunch(),x,g,pan,.1); x+=s
def tap(x,g=.5): n=int(.07*SR); q=np.arange(n)/SR; put(bp(n,150,900)*np.exp(-q*55)*.5,x,g,0,.3)
def chord(x,b,ch,q,g=1,drive=0):
    put(piano(b,3,1),x,.9*g,-.2,.5); put(piano(b-12,3,1),x,.5*g,0,.4)
    for z,k in enumerate(ch): put(pad(k,q+.7,.25),x,1.3*g,(-.4,.4,0)[z],.7); put(piano(k,1.8,.7),x+(z+1)*q/4,.45*g,.15,.5)
    if drive:
        for z in range(4): put(thud(58,.2)*.35,x+z*q/4)
SAD=[(45,[60,64,69]),(41,[60,65,69]),(48,[60,64,67]),(43,[59,62,67])]
JOY=[(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])]
def run(a,b,pr,q,g,mel=None,mg=.6,drive=0):
    x=a; i=0
    while x<b-.25:
        chord(x,*pr[i%4],q,g,drive)
        if mel:
            for z,k in enumerate(mel[i%len(mel)]):
                if k and x+z*q/len(mel[0])<b: put(piano(k,2.4,.9),x+z*q/len(mel[0]),mg,.2,.6)
        x+=q; i+=1
# feet, tin, bell
steps(.02,.7,.11,.8,.1); steps(.2,1.0,.18,.7,-.4); put(bell(79,3),.05,.8,.4,.9); put(bell(76,3),.45,.7,.4,.9)
for i in range(5): put(bp(int(.12*SR),500,1500)*np.exp(-np.arange(int(.12*SR))/SR/.04)*.16,1.35+i*.17,.6,.6,.5)      # the others laugh, softly
clack(A[1]+.35,.6); steps(A[1]+.5,A[1]+1.6,.2,.8,.3)
clack(A[2]+.7,1); box(A[2]+1.0,1.0); put(whoosh(1.0,500,3500),A[2]+.8,.6)
for i in range(3): clack(A[3]+i*1.3+.2,.5); steps(A[3]+i*1.3+.35,A[3]+i*1.3+1.25,.22,.6,.3); note((79,76,72)[i],A[3]+i*1.3+.25,(.8,.6,.4)[i],-.3)
for x in np.arange(A[4]+.15,A[4]+1.5,.38): tap(x,.8)
put(whoosh(.7,400,2200),A[5]+.65,.8); note(64,A[5]+1.3,.9); put(whoosh(.6,700,4200),A[5]+1.5,.7); note(76,A[5]+2.1,1.1,.2); note(83,A[5]+2.2,.6,.2); clack(A[5]+2.72,1)
for i in range(3): put(whoosh(.45,700,4200),A[6]+i*.9+.12,.7); note((79,76,72)[i],A[6]+i*.9+.6,(1,.9,.8)[i],.2); put(thud(52,.4),A[6]+i*.9,.5)
for i in range(6): put(thud(54,.3),A[7]+.2+i*.42,.6)
put(whoosh(.5,400,2200),A[8]+.45,.7); put(whoosh(.6,700,4200),A[8]+1.2,.8); box(A[8]+1.8,.9,.09); clack(A[8]+2.52,1)
for i in range(4): n=int(.5*SR); put(bp(n,1500,6000)*np.sin(np.pi*np.linspace(0,1,n))**2*.10,A[9]+.1+i*.62,.8,(-.3,.3)[i%2],.5)
clack(A[10]+.75,1.1); put(whoosh(1.2,400,4500),A[10]+.8,1.0); box(A[10]+.95,1.1,.14); put(whoosh(.9,700,4200),A[10]+1.3,.8); put(thud(48,1.0),A[10]+2.2,1.0); box(A[10]+2.25,.8,.08,12)
steps(A[11]+.15,A[11]+1.05,.13,.9,.2); put(thud(66,.4),A[11]+1.08,.8); box(A[11]+1.15,.8,.07,12)
clack(A[12]+1.3,.6); box(A[12]+1.35,.8,.2)
# music
run(.1,A[2]-.1,SAD,2.4,.5,[[76,None,72,None],[72,71,69,None]],.6)
run(A[2]+1.0,A[3],JOY,2.0,.6)
run(A[3]+.05,A[4],SAD,1.3,.5,[[76,72],[74,69],[72,64]],.6)
for x,k in((A[4]+.4,69),(A[4]+1.2,76),(A[5]+.2,72),(A[5]+.9,69)): put(piano(k,3,.7),x,.6,.1,.8)
run(A[5]+2.1,A[6],SAD[1:],1.9,.5)
run(A[6]+.02,A[7],SAD,.9,.55,[[76,79],[72,77],[67,72]],.6)
run(A[7]+.05,A[8],SAD[1:],1.3,.55,[[72,71,69,None],[74,72,67,None]],.6)
run(A[8]+.4,A[9],[JOY[3],JOY[1]],1.5,.6,[[69,72,77,76],[74,79,83,None]],.6)
put(piano(33,3.5,.9),A[9]+.05,.6,0,.5); put(piano(64,3,.6),A[9]+.6,.5,.1,.8); put(piano(60,3,.6),A[9]+1.5,.45,.1,.8)
M=[[76,79,84,79],[74,79,83,86],[76,81,84,81],[77,81,84,89]]
run(A[10]+1.1,A[11]+1.05,JOY,1.45,.85,M,.6,1)
run(A[11]+1.08,A[12],JOY,1.26,1.0,M,.7,1)
run(A[12]+.05,D-.9,[JOY[3],JOY[1],JOY[0]],1.65,.8,[M[3],M[1],[84,79,76,72]],.6)
ir=rng.standard_normal((int(2.2*SR),2))*np.exp(-np.arange(int(2.2*SR))/SR/.55)[:,None]; ir/=np.sqrt((ir**2).sum(0)); Lf=1<<int(np.ceil(np.log2(N+len(ir))))
m=out+np.fft.irfft(np.fft.rfft(wet,Lf,axis=0)*np.fft.rfft(ir,Lf,axis=0),Lf,axis=0)[:N]*.55
e=int(.9*SR); m[-e:]*=np.linspace(1,0,e)[:,None]; m=np.tanh(m/np.percentile(np.abs(m),99.9)*.95)
f=wave.open("ep4/mix.wav","wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(m,-1,1)*31000).astype("<i2").tobytes()); f.close()
print(D," ".join(f"{i}:{20*np.log10(np.sqrt(np.mean(m[int(A[i]*SR):int(A[i+1]*SR)]**2))+1e-9):.0f}" for i in range(len(A)-1)))
