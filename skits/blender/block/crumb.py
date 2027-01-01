"""The last crumb: two friends, one dumpling, and a bird. Same use as lw.py (shot@0.5 stills, FR=shot:frame,...)"""
from lw import *
import lw
WT=dict(you=0,last=1.18,no=3.84,you2=4.72,it=5.80,cut1=8.22,down=9.28,mid=9.88,then=12.58,cut2=13.32,again=13.74,h1=18.24,h2=19.70,h3=20.80,h4=21.98,thats=22.78,iknow=23.72,youre=24.36,friend=25.04,now=26.86,nothing=28.42,crumb=29.54,you3=30.0,last2=31.40)
END=864
SEAT=1.20; TOP=1.66; PZ=TOP+.10; PX=1.46; YA=dict(mika=-40,theo=-140); XA=dict(mika=-PX,theo=PX); C=.05
def FD():
    m=M(); o=dict(obj=True); m.update(skin=mat('dskin',(.70,.52,.33),.12,.03,.55,px=20,**o),pleat=mat('dpleat',(.82,.66,.45),.10,0,.5,px=20,**o),toast=mat('dtoast',(.62,.30,.09),.3,0,.5,px=20,**o),f1=mat('df1',(.72,.27,.16),.3,0,.6,px=20,**o),f2=mat('df2',(.16,.42,.10),.3,0,.6,px=20,**o),f3=mat('df3',(.92,.48,.10),.3,0,.6,px=20,**o),plate=mat('plate_',(.80,.84,.90),.05,0,.25,**o),rim=mat('prim',(.10,.25,.55),.1,0,.3,**o),bam=mat('bam',(.66,.43,.17),.30,.08,.7,**o),bam2=mat('bam2',(.45,.26,.09),.30,.08,.7,**o),steel=mat('steel',(.62,.66,.72),.12,0,.25,metal=.7,**o),stm=mat('steam',(.95,.93,.90),0,0,.9,emit=.45),top=mat('ttop',(.42,.19,.08),.35,.12,.5),bird=mat('bird',(.05,.20,.62),.3,0,.8,px=14,**o),bird2=mat('bird2',(.88,.78,.62),.15,0,.8,px=14,**o),beak=mat('beak',(.95,.55,.08),0,0,.5,**o),lan=glow('lan',(1,.20,.07),3.2),lan2=glow('lan2',(1,.62,.20),6)); return m
def solid(i,j,k):                                                      # the dumpling, 16 long, 8 deep, 8 high
    if not(0<=i<16 and 0<=j<8 and 0<=k<8): return 0
    u,v=(i-7.5)/8.2,(j-3.5)/4.2; d=u*u+v*v; h=5.6*math.sqrt(max(0,1-d))+.6 if d<1 else 0
    if k<h: return 1
    return 2 if j in(3,4) and k<h+1.6+(.8 if i%2 else 0) and abs(u)<.92 else 0
def dump(m,x=(0,16),y=(0,8),z=(0,8),turn=False,c=C):
    """A part of the dumpling, standing on its own middle. Fresh cuts show the filling"""
    b=B(); cx,cy=(x[0]+x[1])/2,(y[0]+y[1])/2; r=R(7)
    F={(i,j,k):r.choice(('f1','f1','f1','f2','f3')) for i in range(16) for j in range(8) for k in range(8)}; lo=min([k for i in range(*x) for j in range(*y) for k in range(*z) if solid(i,j,k)] or [0])
    for i in range(*x):
        for j in range(*y):
            for k in range(*z):
                s=solid(i,j,k)
                if not s: continue
                out=any(not solid(i+a,j+d,k+e) for a,d,e in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1))); q='pleat' if s==2 else 'skin' if out else 'toast' if k==0 else F[i,j,k]; X,Y=(i-cx)*c,(j-cy)*c
                if turn: X,Y=-Y-c,X
                b.box(X,Y,(k-lo)*c,X+c,Y+c,(k-lo+1)*c,m[q])
    return b.done()
def plate(m,s=1):
    b=B()
    for w,d,z,h,k in((1.04,.72,0,.046,'plate'),(.72,1.04,0,.048,'plate'),(.90,.90,0,.05,'plate'),(.6,.6,-.05,.06,'plate')): b.c(0,0,z,w,d,h,m[k])
    for g in(-1,1): b.c(g*.49,0,.05,.07,.72,.045,m['rim']); b.c(0,g*.49,.05,.72,.07,.045,m['rim']); [b.c(g*.405,h*.405,.05,.10,.10,.045,m['rim']) for h in(-1,1)]
    return b.done()
def cleaver(m):
    """Edge at z=0, handle to +x"""
    b=B(); b.box(-.42,-.022,0,.40,.022,.44,m['steel']); b.box(-.42,-.012,-.02,.40,.012,0,m['white']); b.box(.28,-.03,.32,.34,.03,.38,m['dark']); b.box(.40,-.05,.27,.86,.05,.40,m['wood']); o=b.done(); o.scale=(.8,)*3; return o
SP=(.70,.92)
def steamer(m):
    b=B(); x,y=SP
    for i,(w,d) in enumerate(((.74,.50),(.50,.74),(.64,.64))): b.c(x,y,TOP,w,d,.29+.005*i,m['bam'])
    for i,(w,d) in enumerate(((.77,.50),(.50,.77),(.67,.67))): b.c(x,y,TOP+.05-.003*i,w,d,.05+.006*i,m['bam2']); b.c(x,y,TOP+.22-.003*i,w,d,.05+.006*i,m['bam2'])
    b.done(); b=B()
    for i,(w,d) in enumerate(((.76,.52),(.52,.76),(.66,.66))): b.c(0,0,.003*i,w,d,.07,m['bam2']); b.c(0,0,.06,w-.16,d-.16,.07+.004*i,m['bam'])
    b.c(0,0,.13,.16,.16,.07,m['bam2']); o=b.done(); o.location=(x,y,TOP+.30); return o
def puffs(m,n,src,every=7,size=.085,seed=3,a=0,b_=9999,rise=.022):
    """Steam: little cubes that rise, grow and go"""
    r=R(seed); life=46
    for s in range(a-life,min(n,b_),every):
        b=B(); b.c(0,0,-.5,1,1,1,m['stm']); o=b.done(); o.visible_shadow=False; dx,dy,p=r.uniform(-.2,.2),r.uniform(-.1,.1),r.uniform(0,6); q=r.uniform(.7,1.3)
        for f in range(max(0,s),min(n+2,s+life+1),2):
            u=(f-s)/life; x,y,z=src(f); w=size*q*math.sin(math.pi*min(1,u*1.02))**.7 if 0<u<.98 else 0; key(o,'location',(x+dx+.10*math.sin(u*6+p),y+dy,z+rise*(f-s)),f); key(o,'scale',(w,)*3,f)
        for f in(s,s+life): 
            if 0<=f<=n+1: key(o,'scale',(0,0,0),f)
        if s>0: key(o,'scale',(0,0,0),0)
def lantern(b,x,y,z,m,s=1):
    b.c(x,y,z,.62*s,.62*s,.60*s,m['lan']); b.c(x,y,z+.1*s,.78*s,.78*s,.40*s,m['lan']); b.c(x,y,z-.10*s,.42*s,.42*s,.1*s,m['bam']); b.c(x,y,z+.60*s,.42*s,.42*s,.1*s,m['bam']); b.c(x,y,z-.34*s,.10*s,.10*s,.24*s,m['red']); b.c(x,y,z+.7*s,.03,.03,.6,m['dark'])
def stall(n,menu=None):
    """The dumpling bar on Lantern Street: one table outside, the kitchen window behind it"""
    m=FD(); ground(-22,24,-9,3.4,[m['wet'],m['wet2'],m['stone2']],1); b=B(); facade(b,-13.9,9,m,'teal',4,2,y=3.4,door=.2,dc='teal'); facade(b,4.9,9,m,'plum',5,2,y=3.4,shop=('teal','white')); b.box(-4.4,3.4,0,4.4,8,5.7,m['brick']); b.box(-4.6,3.1,5.45,4.6,8.2,5.8,m['trim']); [b.c(x,3.5,5.8,.16,.16,4.4,m['dark']) for x in(-3.4,3.4)]; string(b,(-3.4,3.45,10.2),(3.4,3.45,10.2),m,14,.5); string(b,(-8,3.3,9.6),(-3.4,3.45,10.2),m,9,.8); string(b,(3.4,3.45,10.2),(8,3.3,9.6),m,9,.8); [b.c(x,6.5,5.8,1.5,1.2,1.0,m['wood2']) or [b.c(x+r0.uniform(-.6,.6),6.3+r0.uniform(-.4,.4),6.8,.3,.3,r0.uniform(.3,.9),m[r0.choice(('leaf','grass2','pink'))]) for _ in range(12)] for r0 in[R(2)] for x in(-2.6,.2,2.5)]
    b.box(-3.6,3.2,1.5,3.6,3.5,4.5,m['wood2']); b.box(-3.4,3.16,1.7,3.4,3.3,4.3,m['win2']); [b.box(x-.06,3.08,1.7,x+.06,3.2,4.3,m['wood']) for x in(-1.7,0,1.7)]; b.box(-3.8,2.7,1.35,3.8,3.4,1.55,m['wood']); r=R(9)
    for x in(-2.9,-2.2,-1.1,1.0,2.3,3.0):                              # baskets on the sill
        for k in range(r.choice((1,2,3))): b.c(x+r.uniform(-.03,.03),2.98,1.55+k*.30,.62,.5,.28,m['bam']); b.c(x,2.98,1.60+k*.30,.66,.54,.05,m['bam2'])
    for i in range(13):                                                # awning
        c=m['red'] if i%2 else m['cream_']; x=-4.2+i*.65; [b.box(x,3.3-.42*j,5.05-.16*j,x+.65,3.3-.42*j+.44,5.3-.16*j,c) for j in range(3)]; b.box(x,2.42,4.45,x+.65,2.48,4.74,c)
    [lantern(b,x,2.0,z,m) for x,z in((-3.3,3.75),(3.3,3.75))]; [lantern(b,x,1.2,z,m,1.1) for x,z in((-5.6,5.6),(5.6,5.4))]; [string(b,(x,2.6,q),(x+6,2.6,q),m,11,.7) for x,q in((-15,6.6),(-9,6.6),(3,6.6) if 0 else (4.4,6.6),(10.4,6.6))]; [lamp(b,x,2.2,m) for x in(-8.2,8.2)]
    b.box(-1.12,-.78,TOP-.14,1.12,1.34,TOP,m['top']); [b.c(x,y,0,.16,.16,TOP-.14,m['wood']) for x in(-.92,.92) for y in(-.6,1.15)]
    for x in(-PX,PX): b.c(x,0,SEAT-.42,.74,.80,.16,m['red']); b.c(x,0,0,.20,.20,SEAT-.42,m['dark']); b.c(x,0,0,.66,.66,.08,m['dark'])
    b.done(); town_back(m,3,13); sky(PURP,.9); stars(120); clouds((.55,.28,.42),2,6); area((-4,-7,6.5),(0,0,2.2),330,(1,.74,.52),3.5); area((5,-6,5),(0,0,2),170,(.60,.62,1),3); point((0,1.5,4.3),60,WARM,.4); [point((x,1.2,3.9),55,(1,.35,.14),.4) for x in(-3.3,3.3)]; return m
def sign(n,a,b_,u1=None,u2=None,z=(8.95,7.35),y=3.3):
    """Two boards above the awning. a,b_: (text, size, colour, frame it is sung)"""
    for (t,q,c,on),zz,u in((a,z[0],u1),(b_,z[1],u2)): lit(t,q,c,on,(0,y,zz),n=n,light=90,back=BD(),until=u)
def menu(n,L,y=1.5,dz=1.12):
    """A chalkboard right behind the table. L: (text,size,colour,frame,z)"""
    L=[(t,q,c,on,z+dz) for t,q,c,on,z in L]; b=B(); m=M(); w=1.18; z0=min(l[4]-3.5*l[1] for l in L)-.12; z1=max(l[4]+3.5*l[1] for l in L)+.14; b.box(-w,y+.03,z0,w,y+.10,z1,m['dark']); [b.box(x-.05,y-.02,z0-.05,x+.05,y+.12,z1+.05,m['wood2']) for x in(-w,w)]; [b.box(-w,y-.02,z-.05,w,y+.12,z+.05,m['wood2']) for z in(z0,z1)]; [b.box(x-.03,y,z1,x+.03,y+.06,z1+3,m['dark']) for x in(-.9,.9)]; b.done()
    return [lit(t,q,c,on,(0,y,z),n=n,light=5,e=2.0) for t,q,c,on,z in L]
# ---------------------------------------------------------------- sitting people with hands that reach real points
def arm(Q,who,side,W,w):
    """Hand to the world point W, whatever the chest does. Call it after the chest is set"""
    if w<=0: return
    a=-D(YA[who]); x,y=W[0]-XA[who],W[1]; v=Vector((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),W[2]-SEAT-.12)); v=qq(Q['chest']).inverted()@v; reach(Q,side,v-Vector((0,.62 if side=='L' else -.62,SH-HIP-.12)),w)
REST=dict(mika=dict(L=(-.74,.22,TOP+.14),R=(-1.0,-.50,TOP+.14)),theo=dict(R=(.74,.22,TOP+.14),L=(1.0,-.50,TOP+.14)))
def seated(who,n,pose,lean=4,blinks=(),m=((0,'smile'),)):
    """Hands rest on the edge of the table. Mika's near hand is R, Theo's is L"""
    P=Person(who); s=1 if who=='mika' else -1; ph=0 if who=='mika' else 2
    def g(f,Q):
        for h,q in(('L',0),('R',2.6)): Q['l'+h]=(0,-88,0); Q['k'+h]=(0,82+5*math.sin(f*.17+ph+q),0)
        Q['chest']=(0,lean+1.0*math.sin(f*.13+ph),0); Q['head']=(0,-2,s*17); st={}; pose(f,Q,st)
        for h in 'LR': arm(Q,who,h,REST[who][h],1); [arm(Q,who,h,W,w) for W,w in st.get(h,())]
    stage(P,n,lambda f:(XA[who],0,0),lambda f:YA[who],g,seat=SEAT); blink(P,n,blinks); mouth(P,n,m); return P
def beat(f,a,F0=0): return math.sin(2*math.pi*(f+F0)/24/BEAT)*a
BEAT=.549
def move(o,n,fn,rot=None):
    for f in range(0,n+2): key(o,'location',fn(f),f); rot and key(o,'rotation_euler',tuple(D(a) for a in rot(f)),f)
def gone(o,f): o.hide_render=False; o.keyframe_insert('hide_render',frame=f-1); o.hide_render=True; o.keyframe_insert('hide_render',frame=f); return o
def span(o,a,b):                                                       # only there from a until b
    for f,h in((0,a>0),(a,False),(b,True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    return o
def birdie(m,n,path,face,flap,peck):
    """path(f)->point of the feet, face(f): yaw, flap(f) 0..1, peck(f) 0..1"""
    r_=empty(); bo=empty((0,0,.16),r_); b=B(); b.c(0,0,-.08,.34,.22,.20,m['bird']); b.c(.04,0,-.09,.26,.18,.08,m['bird2']); b.c(.20,0,.05,.20,.20,.19,m['bird']); b.c(.235,0,.05,.16,.17,.08,m['bird2']); b.c(.33,0,.10,.10,.06,.05,m['beak']); [b.c(.25,g*.103,.14,.045,.02,.05,m['dark']) for g in(-1,1)]; b.c(-.24,0,.02,.18,.12,.05,m['bird']); b.done(bo); b=B(); [b.c(.02,g*.05,0,.03,.03,.09,m['beak']) for g in(-1,1)]; b.done(r_); W=[]
    for g in(-1,1): h=empty((0,g*.11,.06),bo); b=B(); b.box(-.13,0,-.02,.10,g*.30,.02,m['bird']); b.box(-.16,g*.30,-.02,.05,g*.42,.02,m['dark']); b.done(h); W.append((g,h))
    for f in range(0,n+2):
        key(r_,'location',path(f),f); key(r_,'rotation_euler',(0,0,D(face(f))),f); key(bo,'rotation_euler',(0,D(-8+52*peck(f)),0),f); a=flap(f)
        for g,h in W: key(h,'rotation_euler',(D(g*lerp(-84,52*math.sin(f*2.2),a)),0,0),f)
    return r_
def slide(f,a,b,x0,x1): u=max(0,min(1,(f-a)/(b-a))); return lerp(x0,x1,1-(1-u)**2.4)
WIDE=((.0,-10.6,3.1),(0,0,4.35)); LX,RX=-.30,.30
def handle(x,s): return (x+s*.60,-.10,PZ+.12)                            # where a hand pushes the plate (s: side it comes from)
JUMP={}
# ================================================================ the shots
def still(a,b,n,sway=.03): return lambda f:([lerp(p,q,ss(0,1,f/n)) for p,q in zip(a[0],b[0])],[lerp(p,q,ss(0,1,f/n)) for p,q in zip(a[1],b[1])],0)
Y1=('YOU CAN HAVE',.098); Y2=('THE LAST ONE',.108)
def c_one(n,k):
    """She gives him the last one"""
    m=stall(n); steamer(m); sign(n,(*Y1,WHITE,1),(*Y2,YEL,k('last'))); a=k('last')+4; X=lambda f:slide(f,a,a+13,LX,RX); pl=plate(m); d=dump(m); move(pl,n,lambda f:(X(f),0,PZ-.05)); move(d,n,lambda f:(X(f),0,PZ)); puffs(m,n,lambda f:(X(f),0,PZ+.35))
    def e1(f,Q,st): w=ss(a-12,a-2,f)*(1-ss(a+18,a+30,f)); u=ss(a-14,a+4,f); add(Q,'chest',0,12*w,8*w); add(Q,'head',0,lerp(12,-4,u),lerp(-4,6,u)); st['L']=[(handle(X(f),-1),w)]
    def e2(f,Q,st): u=ss(a+4,a+16,f); add(Q,'head',0,lerp(12,16,u)-14*ss(a+24,a+34,f),0); add(Q,'chest',0,-5*u,0)
    seated('mika',n,e1,blinks=(10,a+22),m=((0,'smile'),)); seated('theo',n,e2,blinks=(a+10,),m=((0,'smile'),)); return still(WIDE,((0,-9.9,3.0),(0,0,4.25)),n),30
def c_no(n,k):
    """No, you! Faster and faster, and the plate ends where it began"""
    m=stall(n); steamer(m); sign(n,('NO, YOU' if 0 else 'NO',.17,PINK,k('no')),('YOU CAN HAVE IT',.068,YEL,k('you2')),z=(7.15,6.15)); a=k('no'); t=[a+1,a+20,a+36,a+50,a+62,a+72]; ends=[RX]+[LX,RX]*3
    def X(f):
        x=RX
        for i,s in enumerate(t): x=slide(f,s,s+(10 if i<2 else 8),x,ends[i+1]) if f>=s else x
        return x
    pl=plate(m); d=dump(m); move(pl,n,lambda f:(X(f),0,PZ-.05)); move(d,n,lambda f:(X(f),0,PZ+.05*abs(math.sin(f*.9))*(f>t[3]))); puffs(m,n,lambda f:(X(f),0,PZ+.35))
    def pushes(f,mine): return max([ss(s-6,s,f)*(1-ss(s+8,s+14,f)) for i,s in enumerate(t) if i%2==mine] or [0])
    def e2(f,Q,st): w=pushes(f,0); add(Q,'chest',0,13*w,-8*w); add(Q,'head',0,4-3*w,13*math.sin((f-a)*.75)*ss(a-1,a+3,f)*(1-ss(a+14,a+20,f))); st['R']=[(handle(X(f),1),w)]
    def e1(f,Q,st): w=pushes(f,1); add(Q,'chest',0,13*w,8*w); add(Q,'head',0,3-3*w,0); st['L']=[(handle(X(f),-1),w)]
    seated('mika',n,e1,blinks=(a+8,),m=((0,'smile'),(t[2],'laugh'))); seated('theo',n,e2,blinks=(a+30,),m=((0,'laugh'),(a+16,'smile'),(t[3],'laugh'))); return still(((.5,-7.4,3.0),(0,0,3.45)),((.1,-6.7,2.95),(0,0,3.4)),n),30
CLOSE=((.25,-4.9,3.45),(0,.45,2.98))
def chop(c,n,hits,side,y=lambda f:0,up_=.46,x=0,away=None):
    """The cleaver swings down on each hit and comes up again. -> where the hand holds it"""
    def z(f):
        v=up_
        for h in hits:
            if f<=h: v=min(v,up_*(1-max(0,min(1,(f-h+3)/3))**2)); break
            elif f<=h+5: v=min(v,0)
            elif f<=h+14: v=min(v,up_*ss(h+5,h+14,f))
        return v
    pos=lambda f:(x+side*(.05+.36*ss(.35,1,z(f)/up_)),y(f)-.62*ss(.3,1,z(f)/up_),PZ+z(f)*.95); tl=lambda f:side*34*min(1,z(f)/up_)
    move(c,n,pos,lambda f:(0,tl(f),0 if side>0 else 180)) if side>0 else move(c,n,pos,lambda f:(0,-tl(f),180))
    def hold(f): p=pos(f); a=D(-34*min(1,z(f)/up_)); return (p[0]+side*(.53*math.cos(a)-.27*math.sin(a)),p[1]-.02,p[2]+.27*math.cos(a)+.53*math.sin(a)+.02)
    return hold
def shake(g,hits,s=.05): return lambda f:(lambda q:((q[0][0],q[0][1],q[0][2]+sum(s*math.exp(-(f-h)/2.5)*math.cos((f-h)*2.4) for h in hits if f>=h)),q[1],q[2]))(g(f))
def crumbs_(m,n,h,p,k=9,seed=1,v=.05):
    r=R(seed)
    for i in range(k): b=B(); s=r.uniform(.02,.05); b.c(0,0,0,s,s,s,m[r.choice(('skin','f1','f2','f3'))]); o=b.done(); a=r.uniform(0,6.3); vx,vy,vz=v*math.cos(a)*r.uniform(.4,1.4),v*math.sin(a)*r.uniform(.3,.9),r.uniform(.05,.10); [key(o,'location',(p[0]+vx*min(t,11),p[1]+vy*min(t,11),max(PZ if t<11 else TOP,p[2]+.1+vz*t-.011*t*t) if t<30 else TOP),h+t) for t in range(0,max(1,n+2-h))]; hidden(o,h)
def c_cut(n,k):
    """He brings a cleaver far too big for it"""
    m=stall(n); steamer(m); menu(n,[('CUT IT',.046,WHITE,k('cut1'),3.62),('DOWN THE',.030,YEL,k('down'),3.22),('MIDDLE',.040,YEL,k('mid'),2.88)]); h=k('cut1'); pl=plate(m); pl.location=(0,0,PZ-.05); d=dump(m,turn=True); d.location=(0,0,PZ); gone(d,h); cl=cleaver(m); H=chop(cl,n,[h],1)
    for g,x in((-1,(0,8)),(1,(8,16))): o=dump(m,x,turn=True); u=lambda f:ss(h+4,h+15,f); move(o,n,lambda f,g=g:(g*.235*u(f),g*(.2+.05*ss(h,h+3,f))*(1-u(f)),PZ+.34*math.sin(math.pi*max(0,min(1,(f-h-4)/11)))),lambda f,g=g:(0,0,(180*u(f) if g<0 else 0))); hidden(o,h)
    crumbs_(m,n,h,(0,0,PZ)); puffs(m,n,lambda f:(0,0,PZ+.3),6,.07,5,h)
    def e2(f,Q,st): w=1-ss(h+20,h+34,f); j=ss(h-2,h,f); add(Q,'chest',0,7*j*w,0); add(Q,'head',0,10,0); st['R']=[(H(f),w)]
    def e1(f,Q,st): j=ss(h,h+2,f)*(1-ss(h+6,h+16,f)); add(Q,'chest',0,-10*j,0); add(Q,'head',0,12-10*j,0); st['R']=[((-.62,-.35,TOP+.55),j)]; st['L']=[((-.70,.4,TOP+.55),j)]
    gone(cl,h+34) if 0 else None
    seated('mika',n,e1,blinks=(h,),m=((0,'smile'),(h,'laugh'))); seated('theo',n,e2,blinks=(h+30,),m=((0,'smile'),)); 
    for f in range(h+20,n+2): u=ss(h+20,h+36,f); q=(.41+1.5*u,-.62,PZ+.46*.95+.6*u); key(cl,'location',q,f)
    return shake(still(CLOSE,((.12,-4.5,3.4),(0,.45,2.98)),n),[h]),30
def c_again(n,k):
    """Now both have one"""
    m=stall(n); steamer(m); menu(n,[('THEN',.036,WHITE,k('then'),3.62),('CUT IT',.046,YEL,k('cut2'),3.22),('AGAIN',.046,YEL,k('again'),2.80)]); h=k('cut2'); pl=plate(m); pl.location=(0,0,PZ-.05); c1,c2=cleaver(m),cleaver(m); H1=chop(c1,n,[h],-1,lambda f:0,x=-.20); H2=chop(c2,n,[h],1,lambda f:0,x=.20)
    for i,x in enumerate(((0,8),(8,16))):
        g=(-1,1)[i]; o=dump(m,x,turn=True); o.location=(g*.235,0,PZ); o.rotation_euler=(0,0,math.pi if g<0 else 0); gone(o,h)
        for j,z in enumerate(((x[0],x[0]+4),(x[0]+4,x[1]))): s=(-1,1)[j]*(-1 if g<0 else 1); o=dump(m,z,turn=True); move(o,n,lambda f,g=g,s=s:(g*(.235+.015*ss(h,h+6,f)),s*lerp(.10,.235,ss(h,h+6,f)),PZ+.16*math.sin(math.pi*max(0,min(1,(f-h)/8)))),lambda f,g=g:(0,0,180 if g<0 else 0)); hidden(o,h)
    [crumbs_(m,n,h,(y,0,PZ),8,s) for y,s in((-.25,3),(.25,4))]; puffs(m,n,lambda f:(0,0,PZ+.25),9,.06,6)
    def e2(f,Q,st): j=ss(h-2,h,f); add(Q,'chest',0,7*j,0); add(Q,'head',0,8,0); st['R']=[(H2(f),1)]
    def e1(f,Q,st): j=ss(h-2,h,f); add(Q,'chest',0,7*j,0); add(Q,'head',0,8,0); st['L']=[(H1(f),1)]
    seated('mika',n,e1,blinks=(6,h),m=((0,'smile'),(h,'laugh'))); seated('theo',n,e2,blinks=(h+20,),m=((0,'smile'),(h,'laugh'))); return shake(still(((-.25,-4.9,3.45),(0,.45,2.98)),((-.1,-4.5,3.4),(0,.45,2.98)),n),[h],.07),30
def pieces4(m): P_=[dump(m,z,turn=True) for z in((0,4),(4,8),(8,12),(12,16))]; [setattr(o,'rotation_euler',(0,0,math.pi)) for o in P_[:2]]; return P_
Q4=[(-.25,.235),(-.25,-.235),(.25,-.235),(.25,.235)]
def c_eat(n,k):
    """One each. Chewing to the beat, and a bird takes an interest"""
    m=stall(n); steamer(m); pl=plate(m); pl.location=(0,0,PZ-.05); P=pieces4(m); g1,e_=5,17; bl=34; bf=bl+15
    mo=dict(mika=(-1.02,-.20,2.62),theo=(1.02,-.20,2.62)); far=dict(mika=(-.42,-.30,PZ+.14),theo=(.42,-.30,PZ+.14))
    def H(w,f): a,b=far[w],mo[w]; u=ss(g1+3,e_,f); return tuple(lerp(p,q,u) for p,q in zip(a,b))
    for i,w in((2,'theo'),(1,'mika')): s=1 if w=='theo' else -1; move(P[i],n,lambda f,i=i,w=w,s=s:(lambda u,h:(lerp(Q4[i][0],h[0]-s*.10,u),lerp(Q4[i][1],h[1]-.05,u),lerp(PZ,h[2]-.1,u)))(ss(g1-2,g1+3,f),H(w,f))); gone(P[i],e_+2)
    def path(f):
        if f<bl: u=ss(0,1,(f-bl+22)/22) if f>bl-22 else 0; return (lerp(-7.5,-.14,u),lerp(1.9,.235,u),lerp(6.2,PZ+.02,u)+.0)
        if f<bf: return (-.14+.0*ss(bl+5,bl+9,f),.235,PZ+.02+.05*abs(math.sin((f-bl)*.9))*(f<bl+8))
        u=(f-bf)/20; return (-.14+3.2*u*u+.3*u,.235+.8*u,PZ+.02+2.6*u)
    P[0].location=(*Q4[0],PZ); move(P[3],n,lambda f:(*Q4[3],PZ) if f<bf else tuple(a+b for a,b in zip(path(f),(.38,0,.05))))
    birdie(m,n,path,lambda f:-18 if f<bl else lerp(0,18,ss(bf,bf+6,f)),lambda f:1-ss(bl-1,bl+2,f)*(1-ss(bf-2,bf,f)),lambda f:up(f,bl+9,bf-2,3))
    def chew(f): return ss(e_+2,e_+5,f)*(1-ss(bf-2,bf+2,f))*math.sin(2*math.pi*f/24/(BEAT/2))
    def pose(w):
        s=1 if w=='mika' else -1; side='L' if w=='mika' else 'R'
        def e(f,Q,st): u=ss(0,g1,f)*(1-ss(e_+2,e_+12,f)); v=ss(bf-3,bf+5,f); add(Q,'chest',0,4*u-3*v,0); add(Q,'head',0,6+4*chew(f)-20*v,(9*v if s>0 else 30*v*0+ -20*v)*1+6*chew(f)*0); st[side]=[(H(w,f),u)]
        return e
    ch=lambda a:[(f,('smile','laugh')[((f-a)//4)%2]) for f in range(a,bf-2,4)]
    seated('mika',n,pose('mika'),blinks=(26,),m=[(0,'smile'),(e_-6,'laugh')]+ch(e_+2)+[(bf,'laugh')]); seated('theo',n,pose('theo'),blinks=(30,),m=[(0,'smile'),(e_-6,'laugh')]+ch(e_+2)+[(bf,'laugh')]); return still(((.0,-6.0,3.0),(0,0,2.95)),((0,-5.5,2.85),(0,0,2.9)),n),30
def c_half(n,k):
    """Half of a half of a half of a half: the words shrink with it"""
    m=stall(n); steamer(m); hs=[k(q) for q in('h1','h2','h3','h4')]; menu(n,[('HALF',.074,WHITE,hs[0],3.95),('OF A HALF',.042,YEL,hs[1],3.45),('OF A HALF',.030,YEL,hs[2],3.12),('OF A HALF',.021,PINK,hs[3],2.87)]); pl=plate(m); pl.location=(0,0,PZ-.05); D_=[((6,10),(0,8),(0,8)),((6,10),(2,6),(0,8)),((6,10),(2,6),(0,4)),((6,8),(2,6),(0,4)),((6,8),(3,5),(0,3))]; t=[0]+hs+[n+5]
    for i,q in enumerate(D_): o=dump(m,*q,turn=False); o.location=(0,0,PZ); span(o,t[i],t[i+1]); 
    for i,h in enumerate(hs):                                          # the other half hops off to one of them
        s=1 if i%2==0 else -1; o=dump(m,*D_[i+1]); move(o,n,lambda f,h=h,s=s:(s*(.05+1.5*max(0,min(1,(f-h)/13))),-.1*max(0,min(1,(f-h)/13)),PZ+1.0*max(0,min(1,(f-h)/13))+.55*math.sin(math.pi*max(0,min(1,(f-h)/13)))),lambda f,h=h,s=s:(0,s*22*max(0,f-h),0)); span(o,h,h+14); crumbs_(m,n,h,(0,0,PZ),6,i+4,.035)
    c1,c2=cleaver(m),cleaver(m); H2=chop(c2,n,hs[0::2],1); H1=chop(c1,n,hs[1::2],-1); out=lambda f,h:0
    def e2(f,Q,st): add(Q,'head',0,10,0); st['R']=[(H2(f),1)]
    def e1(f,Q,st): add(Q,'head',0,10,0); st['L']=[(H1(f),1)]
    seated('mika',n,e1,blinks=(20,),m=[(0,'smile')]+[(h+12,'laugh') for h in hs[1:2]]+[(hs[1]+24,'smile')]); seated('theo',n,e2,blinks=(40,),m=[(0,'smile'),(hs[0]+12,'laugh'),(hs[0]+24,'smile')])
    def cam(f): u=sum(ss(h-1,h+9,f) for h in hs)/4; return (.15*(1-u),lerp(-5.0,-3.7,u),lerp(3.45,3.0,u)),(0,.45,lerp(3.0,2.85,u)),0
    return shake(cam,hs,.045),30
def c_friend(n,k):
    """From across the street"""
    m=stall(n); steamer(m); sign(n,("THAT'S HOW",.115,WHITE,k('thats')),('I KNOW',.16,WHITE,k('iknow')),k('youre')-1,k('youre')-1); u=k('youre'); [hidden(o,u-1) for o in(lit("YOU'RE",.15,WHITE,u,(0,3.3,8.95),n=n,light=90,back=BD()),lit('MY FRIEND',.125,YEL,k('friend')-2,(0,3.3,7.35),n=n,light=90,back=BD()))]; pl=plate(m); pl.location=(0,0,PZ-.05); d=dump(m,(6,8),(3,5),(0,3)); d.location=(0,0,PZ); fl=glow('flake_',(1,.8,.5),.9)
    a=u-4; J=lambda f:(.0,-.02,lerp(TOP+.25,TOP+.95,ss(a,a+12,f))+.05*math.sin((f-a)*.9)*up(f,a+12,a+30,3))
    def bob(f,Q,s): add(Q,'head',beat(f,5,545),0,0); add(Q,'chest',beat(f,2.5,545),0,0)
    def e1(f,Q,st): w=ss(a,a+12,f)*(1-ss(n-14,n-2,f)); bob(f,Q,1); add(Q,'chest',0,7*w,0); p=J(f); st['L']=[((p[0]-.19,p[1],p[2]),w)]
    def e2(f,Q,st): w=ss(a,a+12,f)*(1-ss(n-14,n-2,f)); bob(f,Q,1); add(Q,'chest',0,7*w,0); p=J(f); st['R']=[((p[0]+.19,p[1],p[2]),w)]
    seated('mika',n,e1,blinks=(14,a+30),m=((0,'smile'),(a+12,'laugh'))); seated('theo',n,e2,blinks=(24,),m=((0,'smile'),(a+12,'laugh')))
    def cam(f): q=ss(0,1,f/n); an=D(lerp(-17,13,q)); r_=lerp(11.4,10.2,q); return (r_*math.sin(an),-r_*math.cos(an),2.9),(0,.5,4.35),0
    return cam,30
def c_crumb(n,k):
    """Two big faces and one crumb"""
    m=stall(n); steamer(m); menu(n,[('NOW THERE\'S',.028,WHITE,k('now'),3.80),('NOTHING BUT',.0255,WHITE,k('nothing'),3.46),('A CRUMB',.040,YEL,k('crumb'),3.10)]); pl=plate(m); pl.location=(0,0,PZ-.05); b=B(); b.c(0,0,0,.05,.05,.05,m['skin']); b.c(.03,.01,0,.03,.03,.03,m['f3']); cr=b.done(); cr.location=(0,-.05,PZ); area((0,-1.0,4.4),(0,0,PZ),16,(1,.86,.6),.3)
    def e(s):
        def g(f,Q,st): w=ss(6,26,f); v=ss(k('crumb')+4,k('crumb')+12,f); add(Q,'chest',0,8*w,0); add(Q,'head',0,13*w*(1-v)-3*v,0); 
        return g
    seated('mika',n,e(1),blinks=(34,38),m=((0,'smile'),(24,'sad'),(k('crumb')+6,'smile'))); seated('theo',n,e(-1),blinks=(36,48),m=((0,'smile'),(24,'sad'),(k('crumb')+6,'smile'))); return still(((0,-4.9,3.1),(0,.3,3.12)),((0,-4.2,2.95),(0,.3,3.08)),n),30
def c_end(n,k):
    """He gives her the crumb. The bird says thank you. And then the steamer..."""
    m=stall(n); lid=steamer(m); a=k('last2')+4; A_=n+1-3; sign(n,(*Y1,WHITE,k('you3')+1),(*Y2,YEL,k('last2')),None,n-8); X=lambda f:slide(f,a,a+13,RX,LX); pl=plate(m); move(pl,n,lambda f:(X(f),0,PZ-.05)); b=B(); b.c(0,0,0,.07,.07,.07,m['skin']); b.c(.04,.01,0,.04,.04,.04,m['f3']); cr=b.done(); bl=k('last2')+30; bf=bl+13; pop=bf+14; ld=pop+13; move(cr,n,lambda f:(X(f),-.05,PZ)); gone(cr,bl+8)
    def path(f):
        L_=(LX-.28,-.05,PZ+.02)
        if f<bl: u=ss(0,1,(f-bl+24)/24); return (lerp(-9.5,L_[0],u),lerp(.6,L_[1],u),lerp(6.5,L_[2],u))
        if f<bf: return L_
        u=(f-bf)/22; return (L_[0]+.5*u+2.9*u*u,L_[1]+1.2*u,L_[2]+4.2*u)
    birdie(m,n,path,lambda f:-10 if f<bl else lerp(0,20,ss(bf,bf+6,f)),lambda f:1-ss(bl-1,bl+2,f)*(1-ss(bf-2,bf,f)),lambda f:up(f,bl+4,bl+9,3))
    def lz(f): q=(f-pop)/18; return 1.15*math.sin(math.pi*max(0,min(1,q)))+.03*abs(math.sin(f*1.9))*(bf+2<f<pop)
    move(lid,n,lambda f:(SP[0],SP[1],TOP+.30+lz(f)),lambda f:(0,20*math.sin(math.pi*max(0,min(1,(f-pop)/18))),0)); d=dump(m); hidden(lit(*Y2,YEL,9999,(0,3.3,7.35),n=n,light=90,back=BD()),n-8); p0=Vector((SP[0],SP[1],TOP+.05)); p1=Vector((LX,0,PZ))
    def dp(f): u=max(0,min(1,(f-pop)/(ld-pop))); q=p0.lerp(p1,u); return (q.x,q.y,q.z+1.25*math.sin(math.pi*u)+(.05*math.sin(math.pi*max(0,min(1,(f-ld)/5))) if f>ld else 0))
    move(d,n,dp,lambda f:(0,-360*max(0,min(1,(f-pop)/(ld-pop))),0)); hidden(d,pop); puffs(m,n,lambda f:(SP[0],SP[1],TOP+.45),3,.11,8,bf+4,pop+12,.03); puffs(m,n,lambda f:(LX,0,PZ+.35),7,.085,3,ld)
    def eye(f): return ss(bl-14,bl-4,f)*(1-ss(bf+8,bf+16,f)),ss(pop-2,pop+5,f)*(1-ss(ld,ld+8,f))
    def e2(f,Q,st): w=ss(a-12,a-2,f)*(1-ss(a+16,a+26,f)); v,p=eye(f); add(Q,'chest',0,12*w,-8*w); u=ss(a-14,a+4,f); add(Q,'head',0,lerp(12,-4,u)*(1-ss(ld,ld+8,f))+12*ss(ld,ld+8,f)+14*v*(f<bf)-16*v*(f>=bf)*ss(bf,bf+4,f)-6*p,-10*p); st['R']=[(handle(X(f),1),w)]
    def e1(f,Q,st): v,p=eye(f); add(Q,'head',0,12+5*v*(f<bf)-26*v*ss(bf,bf+4,f)-16*p,-4+10*p); j=ss(bf,bf+4,f)*(1-ss(bf+12,bf+20,f)); add(Q,'chest',0,-8*j,0)
    seated('mika',n,e1,blinks=(20,bf+2),m=((0,'smile'),(bf,'sad'),(bf+8,'laugh'),(n-6,'smile'))); seated('theo',n,e2,blinks=(30,bf+3),m=((0,'smile'),(bf,'sad'),(bf+8,'laugh'),(n-6,'smile'))); c1,c2=a+16,ld+12; w1=still(((0,-9.0,2.95),(0,0,4.1)),WIDE,n); cl=still(((-.5,-4.7,3.1),(0,.2,2.45)),((.1,-4.4,3.1),(0,.2,2.48)),n); JUMP['end']=(c1,c2); return (lambda f:cl(f) if c1<=f<c2 else w1(f)),30
CUT=[('one',c_one,0,92,'cut',None),('no',c_no,92,184,'cut',None),('cut',c_cut,184,290,'cut',None),('again',c_again,290,362,'cut',None),('eat',c_eat,362,430,'cut',None),('half',c_half,430,546,'cut',None),('friend',c_friend,546,644,'wipe',None),('crumb',c_crumb,644,718,'wipe',None),('end',c_end,718,END,'cut',None)]
lw.CUT=CUT; lw.END=END
for k_,v_ in WT.items(): T_[k_]=v_
lw.SHOT.clear(); lw.SHOT.update({c[0]:(c[1],c[2],c[3],i) for i,c in enumerate(CUT)})
def make(nm):
    s,n=build(nm); o=s.camera
    for c in JUMP.get(nm,()):                                          # a clean cut inside a shot: nothing of it may smear
        for f,t in((c-1,c-.5),(c,c-.49)):
            s.frame_set(f); l,q,d=o.location.copy(),o.rotation_quaternion.copy(),o.data.dof.focus_distance; key(o,'location',l,t); key(o,'rotation_quaternion',q,t); o.data.dof.focus_distance=d; o.data.dof.keyframe_insert('focus_distance',frame=t)
    return s,n
if __name__=='__main__':
    out=os.environ.get('OUT','out'); os.makedirs(out,exist_ok=True)
    if os.environ.get('LIST'): json.dump(cutlist(),open('cut.json','w')); print([(c[0],frames(i)) for i,c in enumerate(CUT)])
    else:
        jobs=[q.split(':') for q in os.environ['FR'].split(',')] if os.environ.get('FR') else [(q.split('@')[0],u) for q in sys.argv[1:] for u in q.split('@')[1].split('/')]
        for nm in dict.fromkeys(q[0] for q in jobs):
            s,n=make(nm)
            for k_,f in jobs:
                if k_==nm: f=int(f) if os.environ.get('FR') else round(float(f)*n); shoot(s,f,f'{out}/{nm}_{f:04d}.jpg')
