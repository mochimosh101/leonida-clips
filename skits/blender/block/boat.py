"""The paper boat: too shy to say hello. Same use as win.py"""
from win import *
import win,crumb,lw
OFF=3.73                                                                # the slow start of the song is cut off
WT=dict(i0=4.27,put=4.63,it0=4.96,on0=5.3,paper=5.9,boat=6.62,thing=9.18,i1=9.82,couldnt=10.32,say=11.5,down=12.96,river=14.0,past=14.58,bakery=15.44,three=16.1,bridges=17.18,away=17.88,if1=19.92,sinks=20.82,ill=21.82,fold=22.1,another=22.68,if2=24.75,floats=25.46,then=26.78,youll=27.1,know=27.86,it1=28.54,only1=28.92,says1=29.38,hello1=29.84,hello2=31.02,it2=33.2,only2=33.54,says2=34.02,hello3=34.48)
WT={a:b-OFF for a,b in WT.items()}; WT['i0']=.1
END=780; BEAT=.58; W0_=.62; V=.15
def wv(x,f): return W0_+.055*math.sin(x*1.1-f*.16)+.035*math.sin(x*2.3+f*.11)
def paper(): return mat('paper',(.95,.91,.82),.05,.04,.7,emit=.10)
def duckm(m): d=dict(m); d['bird']=mat('duck',(.93,.70,.16),.08,.06,.8); d['bird2']=mat('duck2',(.98,.86,.45),.05,.04,.8); d['beak']=mat('dbeak',(.95,.32,.05),.05,.03,.6); return d
def boat(s=1.0,candle=False):
    s*=.88
    p=paper(); sh=mat('paper2',(.72,.70,.70),.05,.04,.8); e=empty(); b=B()
    for i,(l,w) in enumerate(((.62,.26),(.82,.34),(1.02,.40),(1.22,.44))): b.box(-l/2*s,-w/2*s,.11*i*s,l/2*s,w/2*s,.11*(i+1)*s,p if i%2 else sh)
    for i,l in enumerate((.66,.50,.34,.18)): b.box(-l/2*s,-.09*s,(.44+.11*i)*s,l/2*s,.09*s,(.55+.11*i)*s,sh if i%2 else p)
    b.box(-.05*s,-.10*s,.55*s,.05*s,-.088*s,.77*s,sh)
    if candle: g=glow('cndl',(1,.55,.16),14); b.c(.42*s,0,.44*s,.10*s,.10*s,.16*s,p); b.c(.42*s,0,.60*s,.09*s,.09*s,.13*s,g)
    b.done(e); return e
def put_(o,n,p,rot=lambda f:(0,0,0)): [(key(o,'location',p(f),f),key(o,'rotation_euler',tuple(D(a) for a in rot(f)),f)) for f in range(0,n+2)]
def vis(o,a=None,b=None):
    for c in o.children:
        if a is not None: hidden(c,max(1,a))
        if b is not None: gone(c,b)
def afloat(o,n,x,y=lambda f:-1.5,z=lambda f:0,ph=0): put_(o,n,lambda f:(x(f),y(f),wv(x(f),f)-.13+z(f)),lambda f:(4*math.sin(f*.17+ph),5*math.cos(x(f)*1.1-f*.16),5*math.sin(f*.07+ph)))
def duck(m,n,x,y,face=lambda f:0,peck=lambda f:0,s=2.1,flap=lambda f:0,z=lambda f:0): o=birdie(duckm(m),n,lambda f:(x(f),y(f),wv(x(f),f)-.22+z(f)),face,flap,peck); o.scale=(s,)*3; return o
def splash(n,f0,p,k=16,seed=1,big=1.0):
    r=R(seed); fo=mat('foam',(.86,.95,1),.05,.03,.5,emit=.15)
    for _ in range(k):
        z=r.uniform(.05,.13)*big; b=B(); b.c(0,0,-z/2,z,z,z,fo); o=b.done(); v=(r.uniform(-.09,.09)*big,r.uniform(-.08,.05)*big,r.uniform(.07,.17)*big); L=14
        [key(o,'location',(p[0]+v[0]*(f-f0),p[1]+v[1]*(f-f0),p[2]+v[2]*(f-f0)-.012*(f-f0)**2),f) for f in range(f0,min(n+1,f0+L)+1)]; hidden(o,max(1,f0)); gone(o,f0+L)
def water(m,n,x0,x1,y0,y1,step=.5,ax='x',fn=wv):
    ms=(mat('wa',(.06,.27,.38),.18,.12,.16),mat('wb',(.075,.31,.42),.18,.12,.16),mat('wc',(.052,.24,.35),.18,.12,.16),mat('wd',(.34,.62,.70),.12,.08,.3)); r=R(7); x=x0
    while x<x1:
        b=B(); y=y0
        while y<y1: l=.5; c=ms[3] if r.random()<.035 else ms[0 if r.random()<.72 else r.choice((1,2))]; z=r.uniform(-.018,.018); (b.box(0,y,-1.2,step,y+l,z,c) if ax=='x' else b.box(y,0,-1.2,y+l,step,z,c)); y+=l
        o=b.done(); q=x+step/2; [key(o,'location',((x,0,fn(q,f)) if ax=='x' else (0,x,fn(q,f))),f) for f in range(0,n+2,2)]; x+=step
def quay(n,x0=-9,x1=9,night=False,bakery=None,seed=3,shop=None):
    """The river in front, a wall to lean on, the street and the houses behind"""
    m=FD(); r=R(seed); water(m,n,x0-6,x1+6,-14,.05)
    b=B(); x=x0-6
    while x<x1+6:
        for k in range(4): w=.9; b.box(x+(.45 if k%2 else 0),0,-1.0+.63*k,x+w-.03+(.45 if k%2 else 0),.28,-1.0+.63*(k+1)-.03,m['stone'] if r.random()<.6 else m['sand'])
        x+=.9
    b.box(x0-6,.02,-1,x1+6,.26,1.5,m['dark']); b.box(x0-6,-.14,1.40,x1+6,.34,1.52,m['trim']); b.box(x0-6,.3,-.4,x1+6,12,0,m['stone']); x=x0-4; cs=['cream_','brick','teal','sand','plum','blue','brick2']; r.shuffle(cs); i=0
    while x<x1+4:
        w=r.choice((6.2,7.0,7.8)); bk=bakery is not None and abs(x+w/2-bakery)<w/2+.01
        facade(b,x,w,m,'cream_' if bk else cs[i%7],seed*9+i,r.choice((2,3)),y=4.2+.05*(i%3),fh=4.6+.03*(i%4),door=None,shop=('red','cream_') if (bk or i%3==1) else None,roof=r.choice(('roof','roof2')),lights=.9 if night else .55); x+=w; i+=1
    for q in range(int((x1-x0+8)//5)): lx=x0-3.4+5*q; b.c(lx,2.6,0,.22,.22,5.0,m['dark']); b.c(lx,2.6,5.0,.6,.6,.12,m['dark']); b.c(lx,2.6,5.12,.42,.42,.55,m['lampg']); b.c(lx,2.6,5.67,.64,.64,.14,m['dark'])
    for q in range(int((x1-x0+8)//6.5)):                                # ivy and flowers hang over the wall
        fx=x0-2.2+6.5*q; [b.c(fx+r.uniform(-.7,.7),-.16,1.35-.16*j-r.uniform(0,.1),.16,.10,.16,m[r.choice(('leaf','leaf','pink'))]) for j in range(5) for _ in range(3)]
    b.done()
    if night: sky(NIGHT,1.0); stars(150,5); area((-4,-9,8),(0,0,2.5),330,(1,.72,.52),5); area((6,-9,9),(0,0,2),260,(.45,.58,1),5); sun((.3,.8,-.6),.5,(.5,.6,1),4)
    else: sky(GOLD,1.15); clouds((1,.62,.45),4); sun((.55,.75,-.55),2.6,(1,.70,.45),5); area((-3,-9,8),(0,0,2.5),420,(1,.84,.70),6)
    return m
def wall_(who,n,pose,x,yaw,blinks=(),mo=((0,'smile'),),loc=None,rest=(.72,.80)):
    """Somebody behind the river wall. st[side]=[(point,weight)] moves the hands"""
    XW[who]=x; YW[who]=yaw; P=Person(who); ph=0 if who=='mika' else 2
    def g(f,Q):
        Q['chest']=(1.2*math.sin(f*.09+ph),9+1.2*math.sin(f*.12+ph),0); Q['head']=(2*math.sin(f*.09+ph),-5,0); st={}; pose(f,Q,st)
        for h in 'LR': s=1 if h=='L' else -1; warm(Q,who,h,(x+s*rest[0],-.10,SIL+.16),1 if not loc else .0); [warm(Q,who,h,W,w) for W,w in st.get(h,())]
    stage(P,n,loc or (lambda f:(x,PY,0)),yaw if callable(yaw) else (lambda f:yaw),g); blink(P,n,blinks); mouth(P,n,mo); return P
def grip(c,d=.56): return {'L':(c[0]+d,c[1]+.02,c[2]+.30),'R':(c[0]-d,c[1]+.02,c[2]+.30)}
def sgn(n,L,x=0,y=3.2,poles=True,u=None,lg=60):
    if poles: w=max(width(l[0])*l[1] for l in L)/2-.25; m=M(); b=B(); [b.box(x+g*w*.8-.07,y+.1,l[4]-.07,x+g*w*.8+.07,4.25,l[4]+.07,m['dark']) for g in(-1,1) for l in L]; b.done()
    return [lit(t,q,c,on,(x,y,z),n=n,light=lg,e=2.4,back=BD(),until=u) for t,q,c,on,z in L]
S1=('I PUT IT ON',.088,8.35); S2=('A PAPER BOAT',.082,6.95)
HOLD=(0,-.74,1.62); CAM0=((0,-7.7,3.3),(0,0,4.0)); YT=-97
def first(f,Q,st):
    """How he stands in the first and in the last frame"""
    add(Q,'head',0,10,0); add(Q,'chest',0,3,0)
def b_put(n,k):
    """He looks left, looks right, and lets it go"""
    m=quay(n); sgn(n,[(*S1[:2],WHITE,k('i0'),S1[2]),(*S2[:2],YEL,k('paper'),S2[2])]); d=k('boat')+2; hit=d+6; o=boat(); lo=lambda f:ss(d-16,d-3,f)
    def c(f): u=lo(f); return (HOLD[0]+.02*math.sin(f*.3),lerp(HOLD[1],-.86,u),lerp(HOLD[2],1.62,u))
    push=hit+9
    def p(f):
        if f<d: return c(f)
        if f<hit: u=(f-d)/(hit-d); return (0,lerp(-.86,-1.25,u),lerp(1.62,wv(0,hit)-.13,u*u))
        x=max(0,f-push); x=.0035*x*x+.02*x; return (x,-1.25-.012*min(40,f-hit),wv(x,f)-.13+.10*math.exp(-(f-hit)/6)*math.cos((f-hit)*.7)-.06*math.exp(-(f-hit)/3))
    put_(o,n,p,lambda f:(0,0,0) if f<d else (5*math.sin(f*.3)*math.exp(-(f-hit)/20),6*math.sin((f-hit)*.45)*math.exp(-max(0,f-hit)/16),8*ss(push,push+20,f)))
    splash(n,hit,(0,-1.4,W0_+.05),26,2,1.15)
    def e(f,Q,st):
        first(f,Q,st); a=up(f,6,16,5); b_=up(f,20,32,5); add(Q,'head',0,-12*(a+b_),40*a-40*b_); u=lo(f); add(Q,'chest',0,12*u*(1-ss(hit+20,hit+36,f)),0); add(Q,'head',0,10*ss(d-4,hit,f)*(1-ss(hit+14,hit+30,f)),0)
        g=grip(c(f)); w=1-ss(d+1,d+9,f); st['L']=[(g['L'],w)]; st['R']=[(g['R'],w)]; v=up(f,push-7,push+4,5); st['R'].append(((-.55+.5*ss(push-3,push+3,f),-.85,1.55),v)); z=ss(push+12,push+22,f); st['L'].append(((.95+.16*math.sin(f*.7),-.45,3.0),z)); add(Q,'head',0,0,16*z)
    wall_('theo',n,e,0,YT,(15,hit+1,push+24),((0,'smile'),(push+10,'laugh')))
    xd=lambda f:lerp(-3.7,-1.45,ss(2,34,f))-.25*up(f,hit,hit+6,3)+.0030*max(0,f-push-2)**2; duck(m,n,xd,lambda f:-2.05,lambda f:14*ss(28,40,f)*(1-ss(push,push+8,f)),lambda f:.30*up(f,40,46,4)-.25*up(f,50,d,5),flap=lambda f:up(f,hit-1,hit+9,3),z=lambda f:.30*up(f,hit-1,hit+5,3))
    return still(CAM0,((.35,-7.2,2.9),(.35,0,3.72)),n),30
def b_say(n,k):
    """She comes by. His mouth opens, nothing comes out, and he is gone"""
    m=quay(n,seed=5); sgn(n,[('THE THING I',.088,WHITE,k('thing')-3,8.35),("COULDN'T SAY",.082,PINK,k('couldnt'),6.95)]); t=k('say')-2; gd=t+5; a=ss
    xm=lambda f:lerp(4.3,1.45,ss(-16,30,f)); ym=lambda f:lerp(-150,-78,ss(18,34,f))+lerp(0,-52,ss(t-4,t+3,f))*(1-ss(t+16,t+24,f))
    def em(f,Q,st): add(Q,'head',0,2,-18*up(f,t-6,t+14,5)+10*ss(t+20,t+27,f))
    wall_('mika',n,em,1.45,-90,(20,t+10),((0,'smile'),),loc=lambda f:(xm(f),PY+.35,.10*abs(math.sin(f*.33))*(1-ss(22,32,f))+.05)); [setattr(x,'name',x.name) for x in()]
    P=Person('mika') if 0 else None
    def et(f,Q,st):
        w=ss(k('i1')-6,k('i1')+4,f); tr=math.sin(f*2.1)*ss(k('couldnt'),t,f); add(Q,'chest',0,-4*w,1.5*tr); add(Q,'head',1.5*tr,-3*w,6*w); st['L']=[((-.62+.12*math.sin(f*.6)*(1-ss(k('couldnt')-4,k('couldnt')+4,f))+.02*tr,-.20,3.35),w)]
    dz=lambda f:-3.2*ss(gd-1,gd+4,f)+1.55*ss(n-22,n-12,f)
    wall_('theo',n,et,-1.75,-62,(10,),((0,'smile'),(k('i1')-3,'laugh'),(t,'sad')),loc=None)
    r=bpy.context.scene; T=[o for o in S_().objects if o.parent is None and o.type in('EMPTY','ARMATURE') and abs(o.location.x+1.75)<.01][-1]; [key(T,'location',(-1.75,PY+.12+1.0*ss(gd-1,gd+2,f),dz(f)),f) for f in range(0,n+2)]
    return still(((0,-8.2,3.3),(0,0,4.0)),((0,-7.5,3.2),(0,0,3.9)),n),30
def b_river(n,k):
    """Down the river, with an escort"""
    m=quay(n,-5,17,bakery=9.3); sgn(n,[('DOWN',.15,WHITE,k('down'),8.5),('THE RIVER',.105,CYAN,k('river')-4,6.9)],1.2); sgn(n,[('PAST THE',.11,WHITE,k('past'),8.5),('BAKERY',.14,YEL,k('bakery'),6.9)],9.0); X=lambda f:-.4+.126*f; o=boat(); afloat(o,n,X)
    for i,(dx,y) in enumerate(((-1.45,-1.9),(-2.35,-1.45),(-3.2,-2.1))): duck(m,n,lambda f,d=dx:X(f)+d+.10*math.sin(f*.1+d),lambda f,y=y:y,lambda f,i=i:8*math.sin(f*.13+i),lambda f,i=i:.25*max(0,math.sin(f*.5+i)),s=2.1-.3*i)
    b=B(); st=mat('steam',(1,.95,.9),.02,0,.9,emit=.3); b.done()
    return (lambda f:((X(f)+.1,-7.9,2.5),(X(f)+.1,0,3.55),0)),30
def b_three(n,k):
    """Under the three bridges"""
    m=FD(); r=R(4); fn=lambda y,f:wv(y,f); water(m,n,-14,62,-4.2,4.2,.5,'y',fn); b=B(); hw=3.9
    for s in(-1,1):
        x0,x1=sorted((s*hw,s*(hw+.5))); y=-12
        while y<58: [b.box(x0,y+(.5 if k_%2 else 0),-1+.63*k_,x1,y+.97+(.5 if k_%2 else 0),-1+.63*(k_+1)-.03,m['stone'] if r.random()<.6 else m['sand']) for k_ in range(4)]; y+=1
        b.box(*sorted((s*(hw-.1),s*(hw+.6)))[:1],-12,1.5,sorted((s*(hw-.1),s*(hw+.6)))[1],58,1.64,m['trim']); xa,xb=sorted((s*(hw+.5),s*16)); b.box(xa,-12,-1,xb,58,1.0,m['stone']); y=-10; i=0
        while y<56:
            w=r.choice((5,6,7)); h=r.uniform(7,13); xa,xb=sorted((s*(hw+2.2),s*(hw+8))); c=('teal','cream_','plum','brick','sand','blue')[(i*2+(s>0))%6]; b.box(xa,y,0,xb,y+w,h,m[c]); [b.box(xa-.3+.7*j,y-.1,h+.7*j,xb+.3-.7*j,y+w+.1,h+.7*j+.72,m['roof' if i%2 else 'roof2']) for j in range(4)]; fx=s*(hw+2.2)
            z=2.0
            while z<h-2.2: [b.box(*sorted((fx-s*.14,fx+s*.05))[:1],y+w*(q+.5)/2-.6,z,sorted((fx-s*.14,fx+s*.05))[1],y+w*(q+.5)/2+.6,z+1.8,m['win'] if r.random()<.6 else m['off']) for q in range(2)]; z+=3.2
            y+=w; i+=1
    for j,(y,op,top) in enumerate(((9.5,7.3,10.6),(19,6.3,8.6),(29,5.6,7.4))):  # the bridges, arched in steps
        c=m[('brick','cream_','brick2')[j]]; x=-hw-3
        while x<hw+3: a=abs(x+.25)/(hw+.1); z0=op*math.sqrt(max(0,1-a*a)) if a<1 else -1; z0=round(z0/.5)*.5 if a<1 else -1; b.box(x,y,max(z0,-1),x+.5,y+2.2,top,c); b.box(x,y-.12,max(z0,-1)-.0,x+.5,y+.02,max(z0,-1)+.5,m['trim']) if a<1 else 0; x+=.5
        b.box(-hw-3,y-.16,top,hw+3,y+2.36,top+.35,m['trim']); [b.c(q,y+.2,top+.35,.3,.3,.8,m['stone']) for q in(-5,-2.5,0,2.5,5)]; [(b.c(q,y+.2,top+1.15,.34,.34,.45,m['lampg'])) for q in(-5,5)]
    b.done(); [lit(t,q,c,on,(0,y-.18,z),n=n,light=110,e=2.5,back=BD()) for t,q,c,on,y,z in(('THREE',.145,WHITE,k('three'),9.5,8.55),('BRIDGES',.14,CYAN,k('bridges'),19,7.05),('AWAY',.19,YEL,k('away'),29,5.95))]
    sky(GOLD,1.15); clouds((1,.62,.45),4,y=80); sun((.35,.75,-.55),2.6,(1,.70,.45),5); area((0,-10,9),(0,6,2),700,(1,.84,.70),6)
    Y=lambda f:-1+.10*f; o=boat(1.15); put_(o,n,lambda f:(.25*math.sin(f*.06),Y(f),wv(Y(f),f)-.13),lambda f:(5*math.cos(Y(f)*1.1-f*.16),4*math.sin(f*.13),78+8*math.sin(f*.07)))
    for i,(dx,dy) in enumerate(((1.25,-1.2),(1.7,.6))): birdie(duckm(m),n,lambda f,dx=dx,dy=dy:(dx+.08*math.sin(f*.1),Y(f)+dy,wv(Y(f)+dy,f)-.22),lambda f:90+8*math.sin(f*.11),lambda f:0,lambda f:0).scale=(2.0,)*3
    return (lambda f:((.0,Y(f)-6.9,3.1),(0,Y(f)+3.5,lerp(4.5,4.2,f/n)),0)),30
def b_sinks(n,k):
    """One friendly duck too many"""
    m=quay(n,seed=8); sgn(n,[('IF IT',.082,WHITE,k('if1')-2,4.60),('SINKS',.115,CYAN,k('sinks'),3.50)],.1,.9,poles=False,lg=26); h=k('if1')+8; g=k('sinks')-4; o=boat(1.15)
    put_(o,n,lambda f:(.10*ss(h,h+6,f),-1.9,wv(0,f)-.13-1.45*ss(g,g+22,f)),lambda f:(0,-10*up(f,h,h+4,3)+44*ss(h+4,g+14,f),0)); splash(n,h+1,(.5,-2.1,W0_+.1),10,3,.8); splash(n,g+12,(0,-2.1,W0_+.1),22,4,1.0)
    x=lambda f:lerp(3.4,1.20,ss(-4,h,f)); dk=duck(m,n,x,lambda f:-1.95,lambda f:180-90*ss(g+8,g+16,f),lambda f:.9*up(f,h-4,h+1,4)+.25*ss(g+2,g+8,f)*(1-ss(g+10,g+14,f)),s=2.4)
    for i in range(6): splash(n,g+18+3*i,(.12*((i*7)%5-2),-2.0,W0_),3,20+i,.55)
    return still(((.1,-6.6,2.75),(.15,0,2.55)),((.1,-5.9,2.6),(.15,0,2.5)),n),32
def b_fold(n,k):
    """Another one. And another one. And another one"""
    m=quay(n,seed=3); sgn(n,[("I'LL FOLD",.105,WHITE,1,8.35),('ANOTHER',.135,YEL,k('another')-2,6.85)]); r=R(5); T=[2+6*i for i in range(10)]
    for i in range(7): o=boat(.9); q=(-2.5+.85*i,-2.2-.5*(i%3)); afloat(o,n,lambda f,q=q:q[0]+.012*f,lambda f,q=q:q[1],ph=i)
    for i,t in enumerate(T):                                            # the throws
        if t+2>n: break
        s=1 if i%2 else -1; o=boat(.85); a=(s*.55,-.85,2.5); e_=(s*r.uniform(.5,2.3),r.uniform(-3.6,-1.5)); L=13; 
        def p(f,a=a,e_=e_,t=t):
            u=max(0,min(1,(f-t)/L)); x=lerp(a[0],e_[0],u)+.012*max(0,f-t-L); y=lerp(a[1],e_[1],u); return (x,y,lerp(a[2],wv(x,f)-.13,u)+1.6*4*u*(1-u)*.5)
        put_(o,n,p,lambda f,t=t,s=s:(0,360*min(1,max(0,(f-t)/L))*s,20*s)); vis(o,t); splash(n,t+L,(e_[0],e_[1],W0_+.05),8,40+i,.8)
    b=B(); pp=paper(); [b.box(-2.3+.01*i*(i%3),-.08,1.52+.05*i,-1.55+.01*i*(i%2),.30,1.56+.05*i,pp) for i in range(13)]; b.done()
    def e(f,Q,st):
        for h,j in(('L',1),('R',0)):
            s=1 if h=='L' else -1; c=(f-2-6*j)%12; u=ss(0,4,c)*(1-ss(6,11,c)); st[h]=[((s*lerp(.38,.72,u),lerp(-.30,-.80,u),lerp(2.05,2.75,u)),1)]
        add(Q,'head',4*math.sin(f*.52),4+4*math.sin(f*1.04),9*math.sin(f*.52)); add(Q,'chest',0,3,5*math.sin(f*.52))
    wall_('theo',n,e,0,-90,(20,),((0,'smile'),(8,'laugh'))); return still(((0,-7.4,3.3),(0,0,4.0)),((0,-8.6,3.35),(0,0,3.95)),n),30
def b_float(n,k):
    """Evening. The whole fleet, with lights"""
    m=quay(n,-5,17,night=True,seed=6); sgn(n,[('IF IT',.13,WHITE,k('if2'),8.5),('FLOATS',.145,CYAN,k('floats'),6.9)],.9); sgn(n,[("THEN YOU'LL",.088,WHITE,k('then'),8.5),('KNOW',.19,YEL,k('know'),6.75)],9.1,lg=18); u=lambda f:ss(26,n-10,f); cx=lambda f:lerp(.4,9.1,u(f)); r=R(9)
    for i in range(15):
        o=boat(r.uniform(.8,1.0),True); x0=r.uniform(-2.3,2.6) if i>2 else (-.9,.5,1.9)[i]; y=-1.35-.62*(i%5)-r.uniform(0,.2); e=r.uniform(-2.2,2.4) if i else -.45
        X=lambda f,x0=x0,e=e:lerp(x0+.4,9.1+e,u(f)); afloat(o,n,X,lambda f,y=y:y,ph=i); l=point((.35,-.3,.9),9,(1,.55,.2),.12,o)
    def e(f,Q,st): w=ss(k('youll')-4,k('youll')+8,f); add(Q,'chest',0,12*w,0); add(Q,'head',0,14*w,14*(1-w)); st['L']=[((9.35,-.55,2.25),w)]; st['R']=[((8.75,-.55,2.25),w)]
    wall_('mika',n,e,9.05,-90,(50,),((0,'smile'),(k('know')-4,'laugh')),rest=(.6,0)); return (lambda f:((cx(f),-8.0,lerp(2.9,3.2,u(f))),(cx(f),0,3.85),0)),30
def sheet(n,a,c,rot,b_=None):
    """An unfolded letter that says HELLO"""
    e=empty(); pp=paper(); b=B(); b.box(-.80,-.03,-.34,.80,.03,.34,pp); b.done(e); ink=mat('ink',(.55,.05,.10),.05,.02,.7); word('HELLO',.050,ink,(0,-.04,-.0),e,dep=.02); [(key(e,'location',c(f),f),key(e,'rotation_euler',(D(-8),D(rot(f)),0),f),key(e,'scale',((z:=max(.01,min(1,(f-a+2)/5))*(1+.25*up(f,a+1,a+4,3))),)*3,f)) for f in range(0,n+2)]; kids=list(e.children_recursive); [hidden(x,max(1,a)) for x in kids]; [gone(x,b_) for x in kids if b_]; return e
def b_hello(n,k):
    """She opens one. Hello. She opens the next one. Hello"""
    m=quay(n,night=True,seed=6); sgn(n,[('IT ONLY',.115,WHITE,k('only1')-4,8.4),('SAYS',.17,YEL,k('says1'),6.85)]); a1,a2=k('hello1'),k('hello2'); o=boat(.95,False); c=lambda f:(0,lerp(-1.1,-.66,ss(0,12,f)),lerp(1.15,1.66,ss(0,14,f))+.02*math.sin(f*.3)); put_(o,n,c,lambda f:(0,4*math.sin(f*.4)*up(f,14,a1,5),0)); vis(o,None,a1)
    for i in range(12): q=boat(.9,True); x=-2.9+.53*i; y=-1.7-.6*((i*2)%5); afloat(q,n,lambda f,x=x:x+.10*math.sin(f*.05+x),lambda f,y=y:y,ph=i); point((.35,-.3,.9),9,(1,.55,.2),.12,q)
    g=a2-16; c1=lambda f:(lerp(0,-1.0,ss(g,g+10,f)),-.66,lerp(1.90,2.08,ss(g,g+10,f))+.03*math.sin(f*.2)); R1=lambda f:-9*ss(g,g+10,f)+2*math.sin(f*.25); sheet(n,a1,c1,R1)
    dn=ss; z2=lambda f:lerp(1.15,2.35,ss(a2-7,a2+1,f)); c2=lambda f:(1.0,-.70,lerp(1.4,2.08,ss(a2-8,a2+1,f))+.03*math.sin(f*.2+1)); o2=boat(.95); put_(o2,n,c2,lambda f:(0,0,0)); vis(o2,a2-8,a2); sheet(n,a2,c2,lambda f:9+2*math.sin(f*.25+1))
    def e(f,Q,st):
        b1=f<a1; cc=c(f) if b1 else c1(f); w=ss(0,5,f) if 0 else 1; t=ss(g-2,g+6,f); G=grip(cc,.56) if b1 else {'L':(cc[0]+lerp(.72,.0,t),-.60,cc[2]-lerp(.10,.42,t)),'R':(cc[0]-.72*(1-.35*t),-.60,cc[2]-.10-.2*t)}
        st['R']=[(G['R'],w)]; st['L']=[(G['L'],w*(1-ss(g-2,g+2,f))),((.85,-.72,1.95),ss(g-2,g+6,f)*(1-ss(a2-9,a2-7,f))),((c2(f)[0]+.45,-.60,c2(f)[2]-.2),ss(a2-10,a2-7,f))]
        add(Q,'head',0,10*(1-ss(a1+10,a1+18,f))+12*up(f,g,a2-4,5),-16*up(f,g,a2-4,5)); v=ss(a2+6,a2+14,f); add(Q,'head',5*math.sin(f*.55)*v,-7*v,0); add(Q,'chest',3*math.sin(f*.55)*v,-5*v,0)
    wall_('mika',n,e,0,-90,(20,a1+12,a2+22),((0,'smile'),(a1+4,'laugh'),(g,'smile'),(a2+2,'laugh'))); return still(((0,-7.0,3.1),(0,0,3.95)),((0,-7.9,3.25),(0,0,3.95)),n),30
def b_back(n,k):
    """The next day one boat comes the other way. The last frame is the first one"""
    m=quay(n); z=n-8; sgn(n,[('IT ONLY SAYS',.082,WHITE,k('only2')-5,8.35),('HELLO',.16,PINK,k('hello3'),6.85)],u=z); [hidden(o,z) for o in sgn(n,[(*S1[:2],WHITE,9999,S1[2]),(*S2[:2],YEL,9999,S2[2])],poles=False)]; a=k('hello3'); t=a-20; f1=a+19; o=boat(); gr=lambda f:ss(t,t+10,f)
    x=lambda f:lerp(-3.3,-.05,ss(-22,t-2,f)); q=lambda f:(lerp(x(f),0,gr(f)),lerp(-1.25,HOLD[1],gr(f)),lerp(wv(x(f),f)-.13,HOLD[2],ss(t+2,t+14,f))+0*f); put_(o,n,lambda f:(q(f)[0]+.02*math.sin((f-n)*.3)*ss(t+14,t+20,f),q(f)[1],q(f)[2]),lambda f:tuple(c*(1-gr(f)) for c in(4*math.sin(f*.17),5*math.cos(f*.16),0)))
    for c in o.children: c.hide_render=True; c.keyframe_insert('hide_render',frame=a); c.hide_render=False; c.keyframe_insert('hide_render',frame=a-1); c.keyframe_insert('hide_render',frame=f1)
    sheet(n,a,lambda f:(0,-.68,1.92+.03*math.sin(f*.3)),lambda f:3*math.sin(f*.3),f1)
    def e(f,Q,st):
        first(f,Q,st); s=1-ss(t-16,t-6,f); add(Q,'head',0,8*s,0); d=up(f,t-5,t+4,6); add(Q,'chest',0,13*d,0); add(Q,'head',0,6*d,0); w=ss(t-7,t+1,f); cc=q(f) if f<a or f>=f1 else None; G=grip(cc) if cc else {'L':(.74,-.62,1.86),'R':(-.74,-.62,1.86)}; G={h:(p_[0],p_[1],max(1.72,p_[2])) for h,p_ in G.items()}; st['L']=[(G['L'],w)]; st['R']=[(G['R'],w)]; v=up(f,a+4,f1-4,5); add(Q,'head',5*math.sin(f*.6)*v,-14*v,0); add(Q,'chest',0,-5*v,0)
    wall_('theo',n,e,0,YT,(8,t+12,f1+4),((0,'sad'),(t-6,'smile'),(a+1,'laugh'),(f1+2,'smile')))
    return still(((0,-7.0,2.8),(0,0,3.75)),CAM0,n),30
CUT=[('put',b_put,0,120,'cut',None),('say',b_say,120,216,'cut',None),('river',b_river,216,295,'wipe',None),('three',b_three,295,383,'cut',None),('sinks',b_sinks,383,434,'cut',None),('fold',b_fold,434,500,'cut',None),('float',b_float,500,590,'wipe',None),('hello',b_hello,590,697,'cut',None),('back',b_back,697,END,'wipe',None)]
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
