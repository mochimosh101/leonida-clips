"""The window light: two neighbours, two lamps, one dark town. Same use as crumb.py"""
from crumb import *
import crumb,lw
WT=dict(leave=0,win=.56,light1=1.02,on=1.70,i1=4.62,see=5.32,mine=6.48,blink1=9.56,once=10.42,good=11.0,blink2=14.56,twice=15.38,im=16.06,fine=16.64,if_=19.46,whole=20.22,town=20.66,goes=21.14,dark=21.46,tonight=22.28,ill=24.26,light=24.74,candle=25.32,for2=25.80,two=26.34,all1=28.66,these1=29.82,windows=30.14,all2=31.28,these2=31.86,lights=32.56,ionly=33.44,look=34.90,you=35.94)
END=870; BEAT=.615; G0=-6.5                                             # street level; the two lean out of an upper floor
XW=dict(mika=-1.85,theo=1.85); YW=dict(mika=-60,theo=-120); PY=.44; SIL=1.52; LAMPX=.92
RN=15
def wmats(n,pw):
    """Window glass for the town in rings round the two windows. pw(ring 0..1, frame)-> 0..1"""
    W=[]
    for i in range(RN):
        for j,c in enumerate(((1,.52,.16),(1,.68,.30),(1,.60,.22))):
            e=(2.6,2.0,3.0)[j]; m=glow('tw%d_%d'%(i,j),c,e); bs=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']; [m.node_tree.links.remove(l) for l in list(bs.links)]; bs.default_value=(.045,.05,.10,1); q=estr(m); last=None
            for f in range(0,n+2):
                v=pw(min(1,(i+.3*j)/RN),f)
                if v!=last or f==n+1:
                    if last is not None and f>0: q.default_value=e*last; q.keyframe_insert('default_value',frame=f-1)
                    q.default_value=e*v; q.keyframe_insert('default_value',frame=f); last=v
            W.append(m)
    return W
def ring(x,y,z): return max(0,min(RN-1,int((math.sqrt(x*x+(z-3)**2*.8+(.55*y)**2)-3.5)/2.6)))
def klight(l,n,fn,e):
    last=None
    for f in range(0,n+2):
        v=fn(f)
        if v!=last or f==n+1:
            if last is not None and f>0: l.data.energy=e*last; l.data.keyframe_insert('energy',frame=f-1)
            l.data.energy=e*v; l.data.keyframe_insert('energy',frame=f); last=v
def street(n,pw=lambda r,f:1,room=None,far=False,snow=True,day=lambda f:1):
    """Two narrow houses side by side, one open window each, and the town climbing the hill behind them"""
    m=FD(); room=room or (lambda who,f:pw(0,f)); W=wmats(n,pw); r=R(12); b=B(); gl=lambda x,y,z:W[3*ring(x,y,z)+r.choice((0,0,1,2))] if r.random()<.84 else m['off']
    sn=m['snow']
    def win(x,y,z,w=1.3,h=1.9,sill=True):
        b.box(x-w/2-.13,y-.10,z-.13,x+w/2+.13,y+.1,z+h+.13,m['trim']); b.box(x-w/2,y-.13,z,x+w/2,y,z+h,gl(x,y,z)); b.box(x-.05,y-.17,z,x+.05,y,z+h,m['trim']); b.box(x-w/2,y-.17,z+h*.55-.05,x+w/2,y,z+h*.55+.05,m['trim'])
        if sill: b.box(x-w/2-.2,y-.4,z-.30,x+w/2+.2,y,z-.13,m['wood2']); b.box(x-w/2-.18,y-.38,z-.13,x+w/2+.18,y-.02,z-.03,sn)
    def roof(x0,x1,y0,z,c,k=5,d=5):
        for i in range(k): b.box(x0-.25,y0-.55+i*.9,z+i*.8,x1+.25,y0+d+.3,z+i*.8+.82,m[c]); b.box(x0-.27,y0-.57+i*.9,z+i*.8+.82,x1+.27,y0+.34+i*.9,z+i*.8+.95,sn)
    for who,c,rf in(('mika','plum','roof2'),('theo','brick','roof')):  # the two houses, with a real hole for the window
        s=-1 if who=='mika' else 1; x0,x1=(-5.0,0) if s<0 else (0,5.0); cx=XW[who]; a,d=cx-1.28,cx+1.28; top=4.55
        b.box(x0,0,G0,x1,.3,SIL-.12,m[c]); b.box(x0,0,top,x1,.3,8.3,m[c]); b.box(x0,0,SIL-.12,a,.3,top,m[c]); b.box(d,0,SIL-.12,x1,.3,top,m[c]); b.box(x0,4.4,G0,x1,4.7,8.3,m[c]); [b.box(x,.3,G0,x+.3,4.4,8.3,m[c]) for x in(x0,x1-.3)]; b.box(x0,.3,4.9,x1,4.4,5.2,m['wood']); b.box(x0,.3,-.3,x1,4.4,0,m['wood2'])
        b.box(x0+.3,4.2,0,x1-.3,4.4,4.9,m['cream_' if s<0 else 'teal']); b.box(x0+.3,.3,0,x0+.36,4.4,4.9,m['cream_' if s<0 else 'teal']); b.box(x1-.36,.3,0,x1-.3,4.4,4.9,m['cream_' if s<0 else 'teal'])
        for q,zz in((cx-.95,2.9),(cx+.35,3.25)): b.box(q,4.05,zz,q+.75,4.2,zz+.8,m['wood']); b.box(q+.1,4.0,zz+.1,q+.65,4.06,zz+.7,m['orange' if s<0 else 'blue'])
        b.box(cx-1.0,3.5,2.25,cx+1.0,4.2,2.38,m['wood2']); qx=cx-.95
        while qx<cx+.85: h=r.uniform(.25,.5); b.box(qx,3.7,2.38,qx+.13,4.1,2.38+h,m[r.choice(('red','teal','cream_','pink','blue'))]); qx+=.15
        for p,q_,z0,z1 in((a-.16,a,SIL-.1,top+.16),(d,d+.16,SIL-.1,top+.16)): b.box(p,-.14,z0,q_,.34,z1,m['trim'])
        b.box(a-.16,-.14,top,d+.16,.34,top+.16,m['trim']); b.box(a-.22,-.72,SIL-.14,d+.22,.36,SIL,m['wood2']); b.box(a-.26,-.26,top+.16,d+.26,0,top+.30,sn); 
        ox=(a-1.05) if s<0 else d+.20; b.box(ox,-.12,SIL,ox+.85,-.02,top,m['teal' if s<0 else 'blue']); [b.box(ox+.1,-.16,zz,ox+.75,-.11,zz+1.15,m['wood2']) for zz in(SIL+.2,SIL+1.65)]
        b.box(x0,-.15,8.0,x1,.3,8.3,m['trim']); b.box(x0,-.15,5.0-.2,x1,0,5.0,m['trim']) if 0 else 0; b.box(x0,-.15,-.35,x1,.0,-.05,m['trim']); roof(x0+(.28 if s>0 else 0),x1-(.28 if s<0 else 0),0,8.3,rf); b.box(s*3.9-.5,2,9.5,s*3.9+.5,3,12.3,m['brick2']); b.box(s*3.9-.6,1.9,12.3,s*3.9+.6,3.1,12.6,sn)
        [win(x0+q,0,-3.9) for q in(1.3,3.7)]; b.box(cx-.8,-.2,G0,cx+.8,0,G0+2.0,m['red' if s>0 else 'teal']) if far else 0
        l=point((cx,2.3,4.0),1,(1,.66,.34),.35); klight(l,n,lambda f,w=who:room(w,f),105); wl=glow('rl'+who,(1,.66,.30),5); b.c(cx,2.3,4.45,.5,.5,.4,wl); q=estr(wl)
        for f in range(0,n+2): q.default_value=5*room(who,f); q.keyframe_insert('default_value',frame=f)
    cs=('teal','sand','blue','brick','cream_','brick2','plum')
    for s in(-1,1):                                                    # the row they live in
        x=5.0
        for i in range(4):
            w=r.choice((4.6,5.4,6.2)); h=r.uniform(4,9); xa,xb=sorted((s*x,s*(x+w))); b.box(xa,.2,G0,xb,5,h,m[cs[(i*2+(s>0))%7]]); roof(xa,xb,.2,h,r.choice(('roof','roof2')),4); z=-4.0
            while z<h-2.4: [win(xa+w*(q+.5)/2,.2,z) for q in range(2)]; z+=3.7
            x+=w
    for j in range(5 if far else 3):                                   # the hill behind
        x=-34+r.uniform(0,3); y=10+8.5*j; g=-3+3.4*j
        while x<36:
            w=r.choice((4.5,5.5,6.5)); h=g+r.uniform(8,14); b.box(x,y,G0,x+w,y+5,h,m[r.choice(cs)]); roof(x,x+w,y,h,r.choice(('roof','roof2')),3); z=h-3.1
            while z>g-1: [win(x+w*(q+.5)/2,y,z,1.2,1.7,False) for q in range(2) if r.random()<.88]; z-=3.0
            x+=w+r.choice((0,.4,1.4))
    b.box(-40,-30,G0-1,40,.1,G0,sn) if far else 0
    b.done()
    for who in('mika','theo'):                                         # snow on the sill, where no arm lies
        s=-1 if who=='mika' else 1; cx=XW[who]; q=B(); [q.box(cx+s*(.98+.11*i),-.70,SIL,cx+s*(.98+.11*i+.11),-.1,SIL+.10+.05*(i%2),sn) for i in range(4)]; q.box(cx-1.45,-.74,SIL,cx+1.45,-.62,SIL+.07,sn); q.done()
    sky(NIGHT,.9); stars(160,5); mo=B(); a=glow('moona',(1,.92,.74),1.7); [mo.box(i,0,k,i+1,1,k+1,a) for i in range(-5,5) for k in range(-5,5) if (i+.5)**2+(k+.5)**2<24]; o=mo.done(); o.location=(-11,85,51)
    k1=area((-4,-8,7),(0,0,3),1,(1,.76,.56),4); klight(k1,n,day,250); k2=area((6,-9,9),(0,0,2),1,(.45,.58,1),5); klight(k2,n,lambda f:1,170 if not far else 260)
    if far: sun((.35,.75,-.5),.55,(.45,.55,1),4); k3=area((0,-26,16),(0,0,4),1,(1,.72,.50),12); klight(k3,n,day,1500)
    if snow:
        fl=glow('flake_',(.9,.94,1),.9)
        if far: o=fall(520,(-16,16,-20,8,34),.07,fl,lambda r:(q:=r.uniform(.07,.14),q,q),n,3,.5); o.parent=empty((0,0,G0))
        else: o=fall(150,(-4.5,4.5,-5.5,-.9,12),.045,fl,lambda r:(q:=r.uniform(.03,.065),q,q),n,3,.35); o.parent=empty((0,0,-1.5))
    return m
def lamp_(m,who,n,on):
    """The little lantern on the sill. on(f)-> 0..1"""
    s=-1 if who=='mika' else 1; x,y=s*LAMPX,-.36; c=(1,.50,.16) if s<0 else (1,.72,.26); g=glow('lc'+who,c,9); b=B(); b.c(x,y,SIL,.42,.42,.07,m['dark']); b.c(x,y,SIL+.07,.28,.28,.36,g); [b.c(x+p*.17,y+q*.17,SIL+.07,.05,.05,.36,m['dark']) for p in(-1,1) for q in(-1,1)]; b.c(x,y,SIL+.43,.42,.42,.06,m['dark']); b.c(x,y,SIL+.49,.26,.26,.08,m['dark']); b.c(x,y,SIL+.57,.12,.05,.10,m['dark']); b.done(); l=point((x,y-.30,SIL+.35),1,c,.15); l2=point((x+s*.30,y,SIL+.45),1,c,.15); q=estr(g)
    klight(l,n,on,16); klight(l2,n,on,12); last=None
    for f in range(0,n+2): q.default_value=.03+9*on(f); q.keyframe_insert('default_value',frame=f)
def warm(Q,who,side,W,w):
    if w<=0: return
    a=-D(YW[who]); x,y=W[0]-XW[who],W[1]-PY; v=Vector((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),W[2]-HIP-.12)); v=qq(Q['chest']).inverted()@v; reach(Q,side,v-Vector((0,.62 if side=='L' else -.62,SH-HIP-.12)),w)
WREST=dict(mika=dict(L=(-1.42,-.34,SIL+.20),R=(-2.42,-.32,SIL+.20)),theo=dict(R=(1.42,-.34,SIL+.20),L=(2.42,-.32,SIL+.20)))
NEAR=dict(mika='L',theo='R'); LP=lambda who,up_=.66:((-1 if who=='mika' else 1)*(LAMPX+.02),-.42,SIL+up_)
def atwin(who,n,pose,blinks=(),m=((0,'smile'),)):
    """Leaning on the window sill. The near hand (to the other one) is NEAR[who]"""
    P=Person(who); s=1 if who=='mika' else -1; ph=0 if who=='mika' else 2
    def g(f,Q):
        Q['chest']=(1.5*math.sin(f*.07+ph),15+1.2*math.sin(f*.12+ph),0); Q['head']=(2*math.sin(f*.07+ph+.6),-9,s*24); st={}; pose(f,Q,st)
        for h in 'LR': warm(Q,who,h,WREST[who][h],1); [warm(Q,who,h,W,w) for W,w in st.get(h,())]
    stage(P,n,lambda f:(XW[who],PY,0),lambda f:YW[who],g); blink(P,n,blinks); mouth(P,n,m); return P
def board(n,L,x=0,y=-.16,u=None):
    """Words on dark boards on the wall. L: (text,size,colour,frame,z)"""
    return [lit(t,q,c,on,(x,y,z),n=n,light=18,e=2.3,back=BD(),until=u) for t,q,c,on,z in L]
W0=((0,-9.6,3.5),(0,0,4.35)); S1=('LEAVE YOUR',.085,7.15); S2=('WINDOW LIGHT ON',.061,6.05)
def w_one(n,k):
    """He is about to put his lamp out. Leave it on!"""
    m=street(n); board(n,[(*S1[:2],WHITE,1,S1[2]),(*S2[:2],YEL,k('win'),S2[2])]); o=k('on'); a=13; lamp_(m,'mika',n,lambda f:1); lamp_(m,'theo',n,lambda f:0 if a+6<=f<o else 1)
    def e2(f,Q,st): w=ss(a-6,a+5,f)*(1-ss(o+6,o+18,f)); add(Q,'chest',0,7*w,0); add(Q,'head',0,9*w*(1-ss(o-14,o-4,f)),-14*w*(1-ss(o-14,o-4,f))); st['R']=[(LP('theo',.66+.14*ss(o-3,o+4,f)),w)]
    def e1(f,Q,st): w=up(f,a+5,o+4,6); add(Q,'chest',0,-3*w,0); add(Q,'head',0,-4*w,6*math.sin((f-a)*.9)*w); st['L']=[((-1.0+.16*math.sin((f-a)*.95),-.55,2.75),w)]; j=up(f,o+12,o+34,6); add(Q,'head',0,8*j*abs(math.sin((f-o-12)*.35)),0)
    atwin('mika',n,e1,(8,o+16),((0,'smile'),(a+6,'sad'),(o+2,'laugh'),(o+40,'smile'))); atwin('theo',n,e2,(a+2,o+24),((0,'smile'),(o+6,'laugh'),(o+30,'smile'))); return still(W0,((0,-8.7,3.5),(0,0,4.3)),n),30
def side(who,d=5.6,x=.75): s=-1 if who=='mika' else 1; return ((s*x,-d,3.15),(s*1.62,0,3.95))
def w_see(n,k):
    """She watches his light on the wall of her window"""
    m=street(n); board(n,[('I CAN SEE IT',.050,WHITE,k('i1'),6.15),('FROM MINE',.064,YEL,k('mine')-4,5.35)],-1.70); [lamp_(m,w,n,lambda f:1) for w in('mika','theo')]; c=k('see')
    def e1(f,Q,st): w=ss(4,20,f); add(Q,'chest',0,3*w,0); add(Q,'head',-9*w+beat(f,4,110),0+2*w,8*ss(c-4,c+10,f)*(1-ss(c+40,c+54,f))); cx=(-1.78,-.30,2.20); st['L']=[((-1.52,-.34,2.26),w)]; st['R']=[((-2.12,-.36,2.26),w)]
    def e2(f,Q,st): w=up(f,c+8,c+50,8); add(Q,'chest',0,-3*w,0); st['R']=[((1.05+.18*math.sin(f*.75),-.5,2.85),w)]
    atwin('mika',n,e1,(14,k('mine')+12,k('mine')+50)); atwin('theo',n,e2,(30,),((0,'smile'),(c+8,'laugh'))); a=side('mika'); return still(a,((-.35,-4.9,3.1),(-1.62,0,3.9)),n),30
def w_once(n,k):
    """Blink. A yawn. Good night"""
    m=street(n); h=k('once'); board(n,[('BLINK IT ONCE',.046,WHITE,k('blink1'),6.15),('FOR GOODNIGHT',.046,YEL,k('good')-3,5.40)],1.70); off=(h-1,h+8); lamp_(m,'theo',n,lambda f:0 if off[0]<=f<off[1] else 1); lamp_(m,'mika',n,lambda f:1); y0=k('good')+14
    def e2(f,Q,st): w=up(f,h-10,h+10,8); add(Q,'head',0,10*w,-12*w); v=up(f,y0,y0+30,9); add(Q,'chest',0,-9*v,0); add(Q,'head',0,-17*v,0); st['R']=[(LP('theo',.62+.12*ss(h+6,h+12,f)),w),((1.42,-.52,2.62),v)]; st['L']=[((2.72,.02,3.55),v)]
    atwin('theo',n,e2,(20,),((0,'smile'),(y0+4,'laugh'),(y0+32,'smile'))).lids; atwin('mika',n,lambda f,Q,st:None,(h+6,)); a=side('theo'); return still(a,((.35,-4.9,3.1),(1.62,0,3.9)),n),30
def w_twice(n,k):
    """Blink, blink. Then the roof lets go of its snow"""
    m=street(n); h1,h2=k('twice')-5,k('twice')+9; board(n,[('BLINK IT TWICE',.043,WHITE,k('blink2'),6.15),("I'M FINE",.066,YEL,k('fine'),5.35)],-1.70); lamp_(m,'mika',n,lambda f:0 if h1<=f<h1+5 or h2<=f<h2+5 else 1); lamp_(m,'theo',n,lambda f:1); hit=k('im')+3; sn=m['snow']
    P=[None]
    def e1(f,Q,st):
        w=up(f,h1-9,h2+4,7); add(Q,'head',0,8*w,10*w); st['L']=[(LP('mika',.64+.10*max(0,math.sin((f-h1)*.45))*w),w)]; j=ss(hit-1,hit+2,f)*(1-ss(hit+5,hit+14,f)); add(Q,'head',0,20*j,0); add(Q,'chest',0,7*j,0); v=up(f,k('fine')-4,k('fine')+18,6); st['L'].append(((-1.20,-.62,2.55),v)); q=up(f,n-24,n-8,3); add(Q,'head',11*q*math.sin(f*1.7),0,14*q*math.sin(f*1.7))
    def e2(f,Q,st): v=up(f,hit+3,hit+34,7); add(Q,'chest',0,-5*v,0); add(Q,'head',0,-6*v*abs(math.sin(f*.5)),0); st['R']=[((1.30,-.45,2.72),v)]
    A=atwin('mika',n,e1,(6,hit,hit+3),((0,'smile'),(hit,'sad'),(k('fine')-2,'laugh'))); atwin('theo',n,e2,(20,),((0,'smile'),(hit+3,'laugh'))); p=at(A,hit,'head',(0,0,NECK+1.45)); q=B(); q.c(0,0,0,1.25,1.15,.34,sn); q.c(.05,0,.34,.8,.8,.22,sn); o=q.done(); [key(o,'location',(p.x,p.y-.03,p.z+.060*(hit-f)**2+.02*(hit-f)),f) for f in range(max(0,hit-14),hit+1)]; hidden(o,max(1,hit-14)); gone(o,hit)
    q=B(); q.c(-.10,0,NECK+1.28,1.2,1.1,.30,sn); q.c(-.1,0,NECK+1.58,.72,.8,.20,sn); cap=A.part('head',q); hidden(cap,hit); gone(cap,n-16)
    r=R(4)
    for t,c in((hit,22),(n-18,26)):
        p=at(A,t,'head',(0,0,NECK+1.45))
        for i in range(c): q=B(); z=r.uniform(.05,.16); q.c(0,0,-z/2,z,z,z,sn); o=q.done(); v=(r.uniform(-.10,.10),r.uniform(-.10,.0),r.uniform(.0,.12)); [key(o,'location',(p.x+v[0]*(f-t),p.y-.3+v[1]*(f-t),p.z+v[2]*(f-t)-.012*(f-t)**2),f) for f in range(t,n+2)]; hidden(o,max(1,t))
    a=side('mika',5.3,.55); return still(a,((-.45,-5.0,3.1),(-1.60,0,3.95)),n),30
FAR=((0,-27,11.5),(0,4,7.8))
def bill(n,L,x=0):
    """Big letters on a scaffold over their roofs"""
    b=B(); m=M(); z0=min(l[4] for l in L)-1.3; z1=max(l[4] for l in L)+1.3; [b.c(g*q,4.0,8,.22,.22,z1-8,m['dark']) for g in(-1,1) for q in(3.0,6.2)]; b.done(); return [lit(t,q,c,on,(x,3.4,z+.9),n=n,light=420,e=2.6,back=BD(),until=u) for t,q,c,on,z,u in L]
def w_dark(n,k):
    """The whole town goes out, from the far end to their windows"""
    d=k('dark'); T0,T1=d-3,d+20
    def pw(r,f):
        t=T0+(1-r)*(T1-T0); return 1 if f<t else .25 if f<t+1 else .7 if f<t+2 else 0
    last=lambda w,f:1 if f<T1+(3 if w=='mika' else 6) else 0
    m=street(n,pw,last,far=True,day=lambda f:round(1-.93*ss(T0,T1,f),3)); u=T1-3; bill(n,[('IF THE WHOLE',.155,WHITE,k('if_'),17.6,u-6),('TOWN GOES DARK',.142,YEL,k('town'),15.4,u),('TONIGHT',.20,CYAN,k('tonight')+8,13.0,None)]); [lamp_(m,w,n,lambda f,w=w:last(w,f)) for w in('mika','theo')]
    def e(s): return lambda f,Q,st:(add(Q,'head',0,-8*ss(T0,T1,f),-s*30*ss(T0,T0+12,f)),None)[1]
    atwin('mika',n,e(1)); atwin('theo',n,e(-1)); return still(FAR,((0,-24.5,11.0),(0,4,8.2)),n),30
def candle(m,n,p,tilt,on,i):
    """p(f): the hand"""
    b=B(); b.c(0,0,0,.15,.15,.46,m['cream_']); b.c(0,0,-.03,.30,.30,.06,m['dark']); b.c(0,0,.46,.03,.03,.06,m['dark']); o=b.done(); g1,g2=glow('fl1',(1,.50,.10),16),glow('fl2',(1,.80,.35),22); e=empty(); b=B(); b.c(0,0,.50,.13,.13,.15,g1); b.c(0,0,.63,.08,.08,.11,g2); fl=b.done(e); hidden(fl,max(1,on)); l=point((0,-.14,.72),1,(1,.56,.22),.12,e); r=R(i); klight(l,n,lambda f:0 if f<on else 1.0+.10*math.sin(f*1.3+i)+.08*math.sin(f*2.9),30)
    for f in range(0,n+2):
        q=p(f); [key(x,'location',(q[0],q[1],q[2]+.14),f) for x in(o,e)]; [key(x,'rotation_euler',(0,D(tilt(f)),0),f) for x in(o,e)]; key(fl,'scale',(1,1,1+.12*math.sin(f*1.9+i)),f)
def w_candle(n,k):
    """One flame, then two"""
    a=k('light'); t=k('two'); off=lambda *q:0; m=street(n,off,off,day=lambda f:.05); board(n,[("I'LL LIGHT A",.060,WHITE,k('ill'),6.75)]); board(n,[('CANDLE',.085,YEL,k('candle'),5.75)],u=k('for2')); hidden(board(n,[('FOR TWO',.092,PINK,k('for2')+1,5.72)])[0],k('for2')); [lamp_(m,w,n,off) for w in('mika','theo')]
    u=lambda f:ss(a+12,t-4,f); d=lambda f:ss(t+14,t+28,f); pa=lambda f:(lerp(lerp(-1.02,-.34,u(f)),-.80,d(f)),-.58,lerp(2.0,2.28,u(f))+.06*math.sin(f*.1)); pb=lambda f:(lerp(1.02,lerp(.34,.80,d(f)),ss(a+16,t-4,f)),-.58,lerp(1.95,2.28,ss(a+10,t-8,f))+.05*math.sin(f*.11+1)); tl=lambda f:17*ss(t-10,t-3,f)*(1-ss(t+6,t+14,f))
    candle(m,n,pa,tl,a,1); candle(m,n,pb,lambda f:-tl(f),t,2); gone_=None; [o.__setattr__('hide_render',True) for o in gone_ or ()]
    def e1(f,Q,st): w=u(f)*(1-.6*d(f)); add(Q,'chest',0,4*w,12*w); add(Q,'head',0,8*(1-ss(a,a+12,f))+3*w,0); st['L']=[(pa(f),1)]
    def e2(f,Q,st): w=ss(a+16,t-4,f)*(1-.6*d(f)); add(Q,'chest',0,4*w,-12*w); add(Q,'head',0,3*w,0); st['R']=[(pb(f),1)]
    atwin('mika',n,e1,(a+2,t+20),((0,'smile'),(t+6,'laugh'))); atwin('theo',n,e2,(a+4,t+30),((0,'sad'),(a+6,'smile'),(t+4,'laugh'))); return still(((0,-6.3,3.15),(0,0,3.8)),((0,-7.0,3.25),(0,0,4.05)),n),30
def w_all(n,k):
    """Every window in the town answers, from theirs outwards"""
    a=k('all1')-4; b_=k('lights')+4
    def pw(r,f): t=a+6+(b_-a-6)*r**.85; return 0 if f<t else 1.5 if f<t+2 else .6 if f<t+3 else 1
    m=street(n,pw,lambda w,f:1 if f>=a+(0 if w=='mika' else 5) else 0,far=True,day=lambda f:round(.07+.93*ss(a,b_,f),3)); bill(n,[('ALL THESE',.19,WHITE,k('all1'),17.6,k('all2')-1),('WINDOWS',.24,YEL,k('windows'),14.9,k('all2')-1)]); [hidden(o,k('all2')) for o in bill(n,[('ALL THESE',.19,WHITE,k('all2')+1,17.6,None),('LIGHTS',.27,YEL,k('lights'),14.9,None)])]; [lamp_(m,w,n,lambda f,w=w:1 if f>=a+(0 if w=='mika' else 5) else .35) for w in('mika','theo')]
    def e(s): return lambda f,Q,st:(add(Q,'head',0,-10*ss(a,a+20,f),-s*34*ss(a+6,a+24,f)),None)[1]
    atwin('mika',n,e(1),(),((0,'laugh'),)); atwin('theo',n,e(-1),(),((0,'laugh'),)); return still(((0,-19,8.0),(0,2,6.6)),((0,-28,12.2),(0,4,8.8)),n),30
def w_you(n,k):
    """...and they only look at each other. The last frame is the first one"""
    m=street(n); u=n-7; A=board(n,[('I ONLY LOOK',.072,WHITE,1,7.15),('FOR YOU',.098,PINK,k('look')+8,6.0)],u=u); [hidden(o,u) for o in board(n,[(*S1[:2],WHITE,u+1,S1[2]),(*S2[:2],YEL,9999,S2[2])])]; [lamp_(m,w,n,lambda f:1) for w in('mika','theo')]; c=k('look')-12; z=n-16
    def e(s):
        def g(f,Q,st): w=1-ss(c,c+13,f); add(Q,'head',0,-12*w,-s*36*w); v=up(f,c+10,z+6,8); add(Q,'head',s*6*v,3*v,0); add(Q,'chest',0,3*v,s*7*v); st['L' if s>0 else 'R']=[((-s*.30,-.50,2.05),v)]
        return g
    atwin('mika',n,e(1),(c+2,),((0,'smile'),)); atwin('theo',n,e(-1),(c+6,),((0,'smile'),)); return still(((0,-7.4,3.4),(0,0,4.2)),W0,n),30
CUT=[('one',w_one,0,106,'cut',None),('see',w_see,106,222,'cut',None),('once',w_once,222,343,'cut',None),('twice',w_twice,343,455,'cut',None),('dark',w_dark,455,572,'wipe',None),('candle',w_candle,572,680,'cut',None),('all',w_all,680,801,'cut',None),('you',w_you,801,END,'cut',None)]
crumb.JUMP.clear(); lw.CUT=CUT; lw.END=END
for k_,v_ in WT.items(): T_[k_]=v_
lw.SHOT.clear(); lw.SHOT.update({c[0]:(c[1],c[2],c[3],i) for i,c in enumerate(CUT)})
if __name__=='__main__':
    out=os.environ.get('OUT','out'); os.makedirs(out,exist_ok=True)
    if os.environ.get('LIST'): json.dump(cutlist(),open('cut.json','w')); print([(c[0],frames(i)) for i,c in enumerate(CUT)])
    else:
        jobs=[q.split(':') for q in os.environ['FR'].split(',')] if os.environ.get('FR') else [(q.split('@')[0],u) for q in sys.argv[1:] for u in q.split('@')[1].split('/')]
        for nm in dict.fromkeys(q[0] for q in jobs):
            s,n=make(nm)
            for k_,f in jobs:
                if k_==nm: f=int(f) if os.environ.get('FR') else round(float(f)*n); shoot(s,f,f'{out}/{nm}_{f:04d}.jpg')
