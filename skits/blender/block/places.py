"""The places on the long way home. Each one is built round a road along x, y from -2 to 2, seen from -y."""
from bw import *
import bw
R=random.Random
PURP=[(0,(.95,.42,.36)),(.10,(.72,.28,.42)),(.32,(.20,.12,.42)),(1,(.03,.03,.16))]; NIGHT=[(0,(.16,.13,.36)),(.2,(.05,.06,.22)),(1,(.01,.012,.07))]; GOLD=[(0,(1,.62,.30)),(.14,(.98,.42,.34)),(.38,(.42,.24,.52)),(1,(.09,.12,.40))]
WARM=(1,.62,.24); PINK=(1,.16,.45); CYAN=(.10,.75,1); YEL=(1,.66,.16); WHITE=(1,.86,.66); MINT=(.2,1,.55)
def M():
    m=lambda *a,**k:mat(*a,**k)
    return dict(brick=m('brick',(.36,.13,.10),.45,.35),brick2=m('brick2',(.26,.10,.16),.45,.35),plum=m('plum',(.20,.13,.27),.3,.25),teal=m('teal',(.10,.26,.28),.3,.25),cream_=m('cream_',(.62,.50,.38),.22,.2),sand=m('sand_',(.55,.36,.22),.25,.2),blue=m('blue',(.13,.18,.36),.3,.25),wood=m('wood_',(.20,.09,.045),.4,.25),wood2=m('wood2',(.36,.19,.08),.4,.25),trim=m('trim',(.72,.60,.46),.2,.1),dark=m('dark_',(.035,.03,.05),.3,.1,.5),roof=m('roof_',(.32,.08,.09),.35,.3),roof2=m('roof2',(.10,.09,.20),.35,.3),stone=m('stone_',(.28,.26,.31),.35,.35),stone2=m('stone2',(.20,.185,.24),.35,.35),wet=m('wet1',(.15,.13,.19),.4,.5,wet=1),wet2=m('wet2',(.21,.18,.25),.4,.5,wet=1),snow=m('snow_',(.72,.78,.92),.10,.12,.6),ice=m('ice_',(.20,.42,.72),.2,.3,wet=1),grass=m('grass_',(.07,.20,.09),.5,.35),grass2=m('grass2',(.05,.15,.11),.5,.35),leaf=m('leaf_',(.06,.20,.08),.6,.45),pine=m('pine_',(.03,.11,.09),.6,.45),pink=m('pinkl',(.72,.20,.34),.5,.4),orange=m('orl',(.72,.27,.05),.5,.4),water=m('water_',(.03,.12,.24),.35,.5,wet=1),red=m('red_',(.62,.06,.06),.25,.15),white=m('white_',(.80,.77,.72),.15,.1),bark=m('bark_',(.13,.07,.045),.5,.3),
        win=glow('win',(1,.52,.16),2.6),win2=glow('win2',(1,.68,.30),1.7),winc=glow('winc',(.30,.72,1),1.5),bulb=glow('bulb',(1,.62,.22),14),lampg=glow('lampg',(1,.66,.28),9),off=m('off',(.05,.06,.12),.3,.1,.15))
def ground(x0,x1,y0,y1,ms,seed=1,jit=.10,z=0,s=1.0):
    r=R(seed); b=B(); y=y0
    while y<y1:
        x=x0+(s*.5 if int(y/s)%2 else 0)
        while x<x1: flat=abs(y+s/2)<2.4; b.box(x+.012,y+.012,z-1,x+s-.012,y+s-.012,z-(r.uniform(0,.03) if flat else r.uniform(0,jit)),r.choice(ms)); x+=s
        y+=s
    return b.done()
def window(b,x,y,z,w,h,m,k,r,box=True):
    """Lit window with a frame, curtains and a flower box"""
    b.box(x-w/2-.14,y-.10,z-.14,x+w/2+.14,y+.1,z+h+.14,m['trim']); b.box(x-w/2,y-.13,z,x+w/2,y,z+h,k); b.box(x-.05,y-.17,z,x+.05,y,z+h,m['trim']); b.box(x-w/2,y-.17,z+h*.5-.05,x+w/2,y,z+h*.5+.05,m['trim'])
    if k!=m['off'] and r.random()<.7: c=r.choice((m['red'],m['teal'],m['plum'],m['cream_'])); [b.box(x+g*w/2,y-.15,z,x+g*(w/2-.28),y,z+h,c) for g in(-1,1)]
    if box:
        b.box(x-w/2-.2,y-.55,z-.42,x+w/2+.2,y-.05,z-.12,m['wood2']); q=x-w/2-.1
        while q<x+w/2+.1: b.box(q,y-.52,z-.12,q+.2,y-.12,z+r.uniform(.0,.28),r.choice((m['leaf'],m['leaf'],m['pink'],m['orange'],m['white']))); q+=.21
def facade(b,x,w,m,wall,seed,floors=3,y=4.2,door=None,shop=None,roof='roof',fh=4.6,lights=.7,dc='red'):
    """A house front. x: left edge. door: None or -1..1 place across. shop: awning colour names"""
    r=R(seed); h=floors*fh; b.box(x,y,0,x+w,y+5,h,m[wall]); [b.box(x+q,y-.12,0,x+q+.4,y+.2,h,m['trim']) for q in(0,w-.4)]; [b.box(x-.05,y-.22,k*fh-.35,x+w+.05,y+.2,k*fh,m['trim']) for k in range(1,floors+1)]; b.box(x,y-.10,0,x+w,y+.1,.8,m['stone'])
    for k in range(6): b.box(x-.3,y-.5+k*.9,h+k*.85,x+w+.3,y+5.5-k*.2,h+k*.85+.86,m[roof])
    if r.random()<.8: q=x+w*r.uniform(.2,.75); b.box(q,y+2,h,q+1.1,y+3.1,h+5.4,m['brick']); b.box(q-.12,y+1.9,h+5.4,q+1.22,y+3.2,h+5.75,m['stone'])
    n=max(1,int(w//2.9))
    for k in range(1 if (door is not None or shop) else 0,floors):
        for i in range(n): window(b,x+w*(i+.5)/n,y,k*fh+1.15,1.35,2.1,m,(m['win'] if r.random()<.6 else m['win2']) if r.random()<lights else m['off'],r)
    if door is not None:
        c=x+w/2+door*w/2; b.box(c-1.15,y-.25,0,c+1.15,y+.1,4.3,m['trim']); b.box(c-.85,y-.30,.2,c+.85,y,3.55,m[dc]); [b.box(c+g*.42-.27,y-.36,z,c+g*.42+.27,y,z+1.0,m['wood']) for g in(-1,1) for z in(.5,1.7)]; b.box(c-.80,y-.34,2.95,c+.80,y,3.42,m['win']); b.box(c+.55,y-.44,1.65,c+.7,y-.3,1.8,m['bulb']); b.box(c-1.5,y-1.3,0,c+1.5,y,.2,m['stone']); b.box(c-1.4,y-1.1,4.3,c+1.4,y,4.5,m[roof]); b.box(c-1.2,y-.8,4.5,c+1.2,y,4.7,m[roof])
        for q in(-1,1):
            if abs(door+q*.0)<2 and w>5: window(b,c+q*2.3 if x+.9<c+q*2.3<x+w-.9 else c,y,1.2,1.2,2.0,m,m['win'],r) if x+.9<c+q*2.3<x+w-.9 else 0
    if shop:
        b.box(x+.7,y-.12,.9,x+w-.7,y+.1,3.7,m['trim']); b.box(x+.9,y-.15,1.05,x+w-.9,y,3.55,m['win2']); q=x+.9
        while q<x+w-1.1:                                               # things on two shelves
            for z in(1.05,2.3): hh=r.uniform(.3,.85); b.box(q,y-.22,z,q+.26,y-.1,z+hh,m[r.choice(('red','teal','pink','wood2','cream_','leaf','orange'))])
            q+=r.choice((.34,.42,.6))
        b.box(x+.9,y-.24,2.18,x+w-.9,y-.05,2.28,m['wood']); q=x+.4; i=0
        while q<x+w-.4:
            c=m[shop[i%2]]; [b.box(q,y-.35-.4*j,4.35-.22*j,min(q+.7,x+w-.4),y-.35-.4*j+.42,4.6-.22*j,c) for j in range(5)]; b.box(q,y-2.0,3.25,min(q+.7,x+w-.4),y-1.93,3.5,c); q+=.7; i+=1
def lamp(b,x,y,m,h=5.2,e=170):
    b.c(x,y,0,.7,.7,.3,m['dark']); b.c(x,y,.3,.24,.24,h-.3,m['dark']); b.c(x,y,h,.75,.75,.14,m['dark']); b.c(x,y,h+.14,.52,.52,.68,m['lampg']); b.c(x,y,h+.82,.8,.8,.16,m['dark']); b.c(x,y,h+.98,.4,.4,.2,m['dark']); point((x,y-.55,h+.45),e,WARM,.3)
def tree(m,c,seed,h=3.4,r_=1.7):
    r=R(seed); b=B(); b.c(0,0,0,.6,.6,h+.6,m['bark'])
    for i in range(-3,4):
        for j in range(-3,4):
            for k in range(0,6):
                d=(i/3.0)**2+(j/3.0)**2+((k-2.2)/2.9)**2
                if d<.95+r.uniform(-.25,.15): q=r_/3; b.c(i*q,j*q,h+k*q,q*1.0,q*1.0,q,r.choice(c))
    return b.mesh('tree')
def pine(m,seed,snow=True,lights=False):
    r=R(seed); b=B(); b.c(0,0,0,.6,.6,1.2,m['bark']); z=1.0; w=4.2
    while w>.5:
        b.c(0,0,z,w,w*.62,.55,m['pine']); b.c(0,0,z,w*.62,w,.55,m['pine']); b.c(0,0,z+.02,w*.84,w*.84,.55,m['pine'])
        if snow: [b.c(r.uniform(-.4,.4)*w,r.uniform(-.4,.4)*w,z+.55,r.uniform(.3,.6)*w*.5,r.uniform(.3,.6)*w*.5,.12,m['snow']) for _ in range(5)]
        if lights: [b.c(w*.5*math.copysign(min(1,abs(math.cos(a)*1.3)),math.cos(a))*.92,w*.5*math.copysign(min(1,abs(math.sin(a)*1.3)),math.sin(a))*.92,z+.1,.17,.17,.17,m['bulb']) for a in[r.uniform(0,.5)+q*math.pi/4 for q in range(8)]]
        z+=.55; w*=.86
        if int(z/.55)%3==0: w*=1.06
    b.c(0,0,z,.4,.4,.7,m['snow'] if snow else m['pine']); return b.mesh('pine')
def string(b,p,q,m,k=12,sag=.9,s=.19):
    for i in range(k+1):
        t=i/k; c=[lerp(a,d,t) for a,d in zip(p,q)]; c[2]-=sag*4*t*(1-t); b.c(c[0],c[1],c[2]-.22,s,s,s*1.15,m['bulb'])
        if i<k: t2=(i+1)/k; d=[lerp(a,e,t2) for a,e in zip(p,q)]; d[2]-=sag*4*t2*(1-t2); [b.c(lerp(c[0],d[0],u),lerp(c[1],d[1],u),lerp(c[2],d[2],u),.05+abs(d[0]-c[0])/4,.05+abs(d[1]-c[1])/4,.05,m['dark']) for u in(.12,.37,.62,.87)]
def stars(k=240,seed=3,y=90,z=(10,80),x=70,s=(.12,.34),e=6):
    r=R(seed); b=B(); g=glow('star',(1,.92,.78),e); [b.c(r.uniform(-x,x),y,r.uniform(*z),*[q:=r.uniform(*s)]*3,g) for _ in range(k)]; return b.done()
def clouds(col,seed=1,k=7,y=70,z=(26,52),x=46,e=.25,p=None):
    r=R(seed); m_=mat('cl%d'%seed,col,.06,.08,.9,emit=e); b=B()
    for _ in range(k):
        a,c,w=r.uniform(-x,x),r.uniform(*z),r.uniform(8,20); b.box(a,y,c,a+w,y+4,c+1.6,m_); b.box(a+w*.15,y,c+1.6,a+w*.75,y+4,c+3,m_); b.box(a+w*.3,y,c-1.2,a+w*1.15,y+4,c,m_)
    return b.done(p)
def town_back(m,seed,y=16,x0=-34,x1=46,z=0,lights=.55,rows=2,h=(8,17)):
    """Houses further away: plain blocks with lit windows and stepped roofs"""
    r=R(seed); b=B()
    for j in range(rows):
        x=x0
        while x<x1:
            w=r.choice((5,6,7,8)); hh=r.uniform(*h)+j*4; yy=y+j*9+r.uniform(-1,1); b.box(x,yy,z,x+w,yy+5,z+hh,m[r.choice(('plum','brick','blue','teal','brick2','sand'))]); rf=m[r.choice(('roof','roof2'))]; [b.box(x-.2+k*.5,yy-.3+k*.5,z+hh+k*.9,x+w+.2-k*.5,yy+5.2-k*.5,z+hh+k*.9+.9,rf) for k in range(4)]
            for q in range(int(w//2)):
                zz=z+2
                while zz<z+hh-2:
                    if r.random()<lights: b.box(x+.7+q*2,yy-.06,zz,x+1.6+q*2,yy+.1,zz+1.3,m[r.choice(('win','win','win2'))])
                    zz+=2.8
            x+=w+r.choice((0,0,.6))
    return b.done()
def fall(k,box_,vel,m,size,n,seed=2,drift=0):
    """Rain or snow: one tall column of bits that sinks"""
    r=R(seed); b=B(); x0,x1,y0,y1,z1=box_; H=z1+vel*(n+4); [b.c(r.uniform(x0,x1),r.uniform(y0,y1),r.uniform(0,H),*size(r),m) for _ in range(int(k*H/z1))]; o=b.done(); o.visible_shadow=False
    for f in range(0,n+3,1 if drift else n+2): key(o,'location',(drift*math.sin(f*.04)+(-.12*vel*f if not drift else 0),0,-vel*f),f)
    for c in _fc(o): [setattr(q,'interpolation','LINEAR') for q in c.keyframe_points]
    return o
def _fc(o):
    a=o.animation_data.action
    try: return a.fcurves
    except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def follow(X,off=(4.4,-11.9,3.2),to=(.75,0,4.2),off2=None,to2=None,n=100,roll=(0,0),sway=.05):
    """The camera glides along with them"""
    o2=off2 or off; t2=to2 or to
    def g(f):
        u=ss(0,1,f/n)*.6+.4*f/n; a=[lerp(p,q,u) for p,q in zip(off,o2)]; b=[lerp(p,q,u) for p,q in zip(to,t2)]; return (X(f)+a[0]+sway*math.sin(f*.05),a[1],a[2]+sway*math.sin(f*.071+1)),(X(f)+b[0],b[1],b[2]),lerp(*roll,u)
    return g
# ================================================================ the places
def home(n,W,seed=1,dim=1):
    """Their own street: two narrow houses, door beside door"""
    m=M(); ground(-26,40,-9,4.2,[m['wet'],m['wet2'],m['stone2']],1); b=B(); facade(b,-7.4,6.4,m,'plum',5,3,door=.30,roof='roof2',dc='teal',lights=.8); facade(b,-1.0,6.4,m,'brick',8,3,door=-.30,dc='red',lights=.8); facade(b,5.4,8.2,m,'teal',3,3,shop=('red','white'),roof='roof'); facade(b,13.6,7,m,'cream_',4,3,shop=('teal','white'),roof='roof2'); facade(b,-15.6,8.2,m,'sand',12,3,shop=('orange','white')); facade(b,-24,8.4,m,'blue',7,3); facade(b,20.6,8,m,'brick2',9,3)
    [lamp(b,x,3.0,m) for x in(-9,1.0-2.1+0.1,8.2,17)]; [string(b,(x,3.7,6.3),(x+8,3.7,6.3),m,13,.8) for x in(-17,-9,-1,7,15,23)]; b.done(); town_back(m,3,13); sky(NIGHT if dim<1 else PURP,.9); stars(120); clouds((.55,.28,.42),2,6); sun((.5,.7,-.5),.7*dim,(.65,.45,1),5); area((3,-10,9),(2,0,2),420,(1,.72,.52),5); return m
def market(n,W):
    m=M(); ground(-26,40,-9,30,[m['stone'],m['stone2'],m['wet2']],2); b=B(); r=R(4)
    for i,x in enumerate(range(-20,34,6)):
        c=(('red','white'),('teal','white'),('orange','white'),('pink','white'))[i%4]; b.box(x,4,0,x+4.6,6.4,1.5,m['wood2']); [b.c(x+q,p,1.5,.2,.2,3.2,m['wood']) for q in(.1,4.5) for p in(4.1,6.3)]
        for j in range(7): [b.box(x-.3+j*.75,3.3+k*.7,4.3+.28*k,x+.45+j*.75,4.05+k*.7,4.62+.28*k,m[c[j%2]]) for k in range(5)]; b.box(x-.3+j*.75,3.28,4.0,x+.45+j*.75,3.36,4.32,m[c[j%2]])
        [b.c(x+.5+(q%9)*.45,4.3+(q//9)*.6,1.5,.34,.34,r.uniform(.2,.5),m[r.choice(('orange','red','leaf','pink','cream_'))]) for q in range(27)]; b.c(x+2.3,5,3.5,.5,.5,.6,m['lampg']); point((x+2.3,4.4,3.3),120,WARM,.3)
    for x in[W[2]-5.2+10.4*k for k in(-2,-1,0,1,2)]: b.c(x,2.9,0,.26,.26,12,m['dark']); b.c(x,-3.6,0,.26,.26,12.0,m['dark']) if 0 else 0; [string(b,(x,2.9,z),(x+10.4,2.9,z),m,15,s_) for z,s_ in((11.8,1.1),)]; string(b,(x,2.9,11.8),(x+10.4,11,13),m,15,1.4); string(b,(x+10.4,2.9,11.8),(x,11,13),m,13,1.4)
    b.done(); T=[tree(m,[m['orange'],m['pink']],1),tree(m,[m['orange'],m['red']],2)]; [inst(T[i%2],x,10+i%3,0,0,1.5) for i,x in enumerate(range(-22,36,8))]; town_back(m,8,20); sky(NIGHT,1); stars(150,5); area((3,-10,8),(2,0,2),420,(1,.70,.45),5); sun((.4,.7,-.6),.35,(.45,.5,1),5)
    lit('PAST THE',.21,WHITE,W[0],(W[2],3.1,9.3),n=n,light=160,back=m['dark']); lit('LIGHTS',.27,YEL,W[1],(W[2],3.1,6.6),n=n,light=200,back=m['dark']); return m
def rainy(n,W):
    m=M(); ground(-26,40,-9,4.2,[m['wet'],m['wet2'],m['wet']],3); b=B(); facade(b,-21,9,m,'brick2',3,3,shop=('teal','white')); facade(b,-12,8.5,m,'brick2',5,3,shop=('red','white'),lights=0); facade(b,-3.5,12,m,'brick2',6,3,shop=('pink','white'),lights=0) ; facade(b,8.5,9,m,'plum',7,3,shop=('teal','white')); facade(b,17.5,9,m,'brick2',8,3,shop=('red','white'))
    b.box(-4,3.95,5.4,9,4.25,13.6,m['brick2']); [b.box(-3.4,3.6,z,8.4,3.72,z+.12,m['dark']) for z in(5.75,8.95,12.2)]; [b.box(x,3.6,5.4,x+.12,3.72,13.2,m['dark']) for x in(-3.4,8.3)]; b.done()
    pd=B(); r=R(6); w=mat('pud',(.02,.025,.05),.1,.1,.16,wet=0); [pd.box(x,y,-.02,x+r.uniform(1,3),y+r.uniform(.6,1.6),.004,w) for x,y in[(r.uniform(-18,30),r.uniform(-7,3)) for _ in range(34)]]; pd.done(); town_back(m,5,14); sky([(0,(.12,.06,.22)),(.3,(.04,.03,.14)),(1,(.01,.01,.05))],1); lit('THROUGH',.235,CYAN,W[0],(W[2],3.4,10.6),n=n,light=300); lit('THE RAIN',.205,PINK,W[1],(W[2],3.4,7.3),n=n,light=360)
    area((8,-9,8),(2,0,2),300,(.55,.6,1),4); area((-6,-9,6),(1,0,2),260,(1,.40,.6),4); dr=mat('drop',(.6,.7,.95),0,0,.3,emit=.55); fall(520,(-10,18,-5.5,4,20),.95,dr,lambda r:(.022,.022,r.uniform(.5,1.1)),n); sp=B(); return m
def bridge(n,W):
    """Over the canal; the words are on the side of the bridge"""
    m=M(); b=B(); zb=-7.6; r=R(3); w=B()
    for i in range(-30,46):
        for j in range(-14,60): h=zb+r.uniform(-.10,.06); w.box(i,j,zb-1,i+.99,j+.99,h,m['water'])
    w.done(); P=11.0; H_=5.0; c0=2.8
    for i in range(-60,92):                                            # stepped arches
        x=i*.5; d=abs(((x-c0+P/2)%P)-P/2); top=zb+(math.sqrt(max(0,1-(d/4.3)**2))*4.1 if d<4.3 else -1); top=round(top*2)/2; b.box(x,-2.6,max(zb-1,top),x+.5,2.6,-.02,m['brick']) 
        if d<4.8 : b.box(x,-2.72,max(zb-1,top),x+.5,-2.55,max(zb-1,top)+.5,m['stone'])
    b.box(-30,-2.85,-.5,46,2.85,-.02,m['stone']); b.box(-30,-2.8,-.0,46,-2.0,.75,m['stone2']); b.box(-30,-2.9,.75,46,-1.8,.95,m['stone']); b.box(-30,2.4,0,46,2.8,.95,m['stone2'])
    for x in range(-25,46,int(P/2+.5)): b.c(x+c0-3+.2,2.6,.9,.5,.5,.3,m['dark']); lamp(b,x+c0-3+.2,2.62,m,4.9,150)
    b.done(); ground(-30,46,-2.4,2.4,[m['stone'],m['stone2']],2); T=[tree(m,[m['pink'],m['orange']],3),tree(m,[m['leaf'],m['grass']],4)]
    town_back(m,21,20,z=-6,h=(9,15)); town_back(m,22,20,-34,46,-6,.6,1,(8,12)) if 0 else 0; q=B(); q.box(-34,17,zb-1,50,20,-6,m['stone']); q.done(); [inst(T[i%2],x,18.6,-6,0,1.25) for i,x in enumerate(range(-30,46,9))]; sky(GOLD,1.05); clouds((1,.50,.38),4,8,70,(18,50),46,.45); sun((-.55,.55,-.42),3.4,(1,.58,.32),3); area((4,-12,4),(1,0,0),700,(1,.70,.55),6)
    lit('OVER THE',.15,WHITE,W[0],(W[2],-2.9,-1.35),n=n,light=60); lit('BRIDGE',.215,YEL,W[1],(W[2],-2.9,-2.95),n=n,light=80)
    bo=B(); [bo.box(-3+.4*k,-1.1+.1*k,.4*(2-k)-.6,3-.4*k+.0,1.1-.1*k,.4*(3-k)-.6,m['red'] if k else m['wood']) for k in range(3)]; bo.c(0,0,.6,2.4,1.5,1.3,m['cream_']); bo.c(0,-.76,.95,1.2,.06,.6,m['win']); bo.c(0,0,1.9,2.8,1.9,.22,m['roof2']); o=bo.done(None); [key(o,'location',(12-.05*f,9,zb+.4+.06*math.sin(f*.1)),f) for f in range(0,n+3,4)]; return m
FY=[-9]
def snowy(n,W,W2=None):
    m=M(); r=R(5); ground(-26,42,-10,5,[m['snow']],4,.16); g=B()
    for i in range(-30,46,2):
        for j in range(5,46,2): h=.5+.10*(j-5)+1.6*max(0,math.sin(i*.13+j*.1))+.02*max(0,j-14)**1.5; h=round(h*2)/2; g.box(i,j,-1,i+2,j+2,h,m['snow'])
    g.done(); hh=lambda x,y:round((.5+.10*(y-5)+1.6*max(0,math.sin(x*.13+y*.1))+.02*max(0,y-14)**1.5)*2)/2; T=[pine(m,i,True,i==2) for i in range(3)]; [inst(T[2 if r.random()<.3 else r.randrange(2)],x,y,hh(2*(x//2),1+2*(y//2))-.2,0,r.uniform(.9,1.6)) for x,y in[(r.uniform(-28,42),r.uniform(8.5,34)) for _ in range(46)] if abs(x-W[2])>5.5 or y>20]; b=B()
    for x,y in((-9.5,9),(14,10),(24,12)):
        z=hh(x,y); b.box(x,y,z-1,x+7,y+5,z+4,m['wood2']); [b.box(x-.6,y-.8+k*.75,z+4+k*.7,x+7.6,y+5.8-k*.75,z+4+k*.7+.72,m['snow'] if k else m['wood']) for k in range(5)]; [window(b,x+q,y,z+1,1.3,1.8,m,m['win'],r,False) for q in(1.6,5.4)]; b.box(x+2.8,y-.15,z,x+4.2,y,z+3,m['wood']); b.box(x+5.2,y+2,z+5,x+6.2,y+3,z+9,m['stone']); string(b,(x-.6,y-.95,z+4.3),(x+7.6,y-.95,z+4.3),m,10,.5); point((x+3.5,y-2.2,z+2.6),260,WARM,.5)
    mt=B()                                                              # mountains in steps
    for i in range(-14,16):
        q=9+9*abs(math.sin(i*.9+1))+7*abs(math.sin(i*.37)); mt.box(i*6,62,-2,i*6+6,70,q,m['blue']); mt.box(i*6,61.8,q*.62,i*6+6,70,q+.6,m['snow']); mt.box(i*6+1.5,63,q,i*6+4.5,70,q+4,m['snow'])
    mt.done(); [(b.c(W[2]+g*4.4,6.2,-.2,.34,.34,10.8,m['wood']),b.c(W[2]+g*4.4,6.2,10.5,.55,.55,.25,m['snow'])) for g in(-1,1)]; string(b,(W[2]-4.4,6.0,10.6),(W[2]+4.4,6.0,10.6),m,14,.8); [lamp(b,x,3.2,m,4.8,150) for x in(W[2]-7.5,W[2]+7.5)]; b.done(); sky([(0,(.30,.26,.58)),(.2,(.08,.11,.36)),(1,(.012,.02,.11))],1.15); stars(260,9); sun((-.5,.6,-.6),.9,(.45,.60,1),4); area((3,-10,8),(2,0,2),380,(1,.74,.55),5); area((-7,3,8),(1,0,2.5),260,(.4,.6,1),3)
    lit('OVER THE',.20,WHITE,W[0],(W[2],6.1,8.5),n=n,light=220); lit('SNOW',.36,YEL,W[1],(W[2],6.1,5.9),n=n,light=260); fl=glow('flake_',(.9,.94,1),.9); fall(420,(-14,20,FY[0],16,20),.05,fl,lambda r:(q:=r.uniform(.05,.11),q,q),n,3,.5); return m
def arches(n,W):
    """They come towards us; one lit gate after another passes over the camera"""
    m=M(); ground(-60,40,-5,5,[m['wet'],m['wet2'],m['stone2']],6); r=R(8); b=B()
    for g in(-1,1):
        x=-60; i=0
        while x<30:                                                    # house fronts along both sides, looking to the road
            w=6; h=r.choice((9,11,13)); c=('plum','brick','teal','cream_','blue','sand','brick2')[i%7 if g>0 else (i*3+2)%7]; b.box(x,g*5,0,x+w,g*10,h,m[c]); [b.box(x-.2,g*(4.7+k*.8),h+k*.8,x+w+.2,g*10,h+k*.8+.82,m[('roof','roof2')[i%2]]) for k in range(5)]
            for z in range(5,h-2,4):
                for q in(1.6,4.4): b.box(x+q-.75,g*4.95,z-.1,x+q+.75,g*5.1,z+2.1,m['trim']); b.box(x+q-.6,g*4.9,z,x+q+.6,g*5.1,z+2,m[r.choice(('win','win','win2'))]); b.box(x+q-.8,g*4.5,z-.4,x+q+.8,g*5,z-.12,m['wood2']); [b.box(x+q-.75+.25*k,g*4.55,z-.12,x+q-.52+.25*k,g*4.95,z+r.uniform(0,.25),m[r.choice(('leaf','pink','orange'))]) for k in range(6)]
            aw=(('red','white'),('teal','white'),('orange','white'))[i%3]; [b.box(x+.3+.6*k,g*(3.6+.35*j),3.6+.22*j,x+.9+.6*k,g*(3.95+.35*j),3.82+.22*j,m[aw[k%2]]) for k in range(9) for j in range(4)]; b.box(x+.6,g*4.92,.8,x+5.4,g*5.1,3.4,m['win2']); [b.c(x+.8+.5*k,g*4.75,.8,.3,.25,r.uniform(.3,1),m[r.choice(('red','teal','pink','orange','leaf'))]) for k in range(9)]; b.box(x+.5,g*4.6,.0,x+5.5,g*5,.8,m['wood']); x+=w+.2; i+=1
        [lamp(b,x_,g*3.6,m,5.0,110) for x_ in range(-40,20,9)]
    [string(b,(x_,-4.6,8.8),(x_+2,4.6,8.8),m,14,1.2) for x_ in[W[1][0]-3-6*k for k in range(10)]]; b.done(); sky(GOLD,1.0); clouds((1,.5,.42),6,7); sun((.75,.12,-.34),2.6,(1,.52,.34),3)
    q=B(); q.box(-90,-60,-1,-80,60,30,m['blue']); q.done()
    p=empty((W[1][0],0,0)); p.rotation_euler=(0,0,D(90)); a=B(); [a.c(g*3.7,0,0,.6,.6,8.8,m['dark']) for g in(-1,1)]; a.box(-4.0,-.25,6.0,4.0,.25,8.95,m['dark']); a.box(-4.15,-.32,8.95,4.15,.32,9.2,m['wood2']); a.box(-4.15,-.32,5.75,4.15,.32,6.0,m['wood2']); a.done(p); f1,f2=W[2]
    for k,(t,u) in enumerate(W[0]):                                    # one board, first one line and then the next
        for w,px,c,z,on in((t,.135,WHITE,8.2,W[2][k]),(u,.185,YEL,6.95,W[3][k])):
            o=lit(w,px,c,on,(0,-.30,z),p,n=n,light=80,dep=.6,until=f2-1 if k==0 else None)
            if k: hidden(o,f2-1)
    return m
TX=[-7.6]
def moonhill(n,W):
    m=M(); g=B(); r=R(4)
    for i in range(-34,46):
        for j in range(-12,26): y=j+.5; h=-(.0 if abs(y)<2.4 else (abs(y)-2.4)*(.42 if y<0 else .55)); h=round(h*4)/4-r.uniform(0,.05); g.box(i,j,-24,i+1,j+1,h,m['stone2'] if abs(y)<1.6 and r.random()<.8 else r.choice((m['grass'],m['grass2'])))
    fl=glow('flw',(.80,.55,1),.8); [g.c(x,y,-(max(0,abs(y)-2.4)*(.42 if y<0 else .55)),.10,.10,r.uniform(.3,.8),m['grass']) or g.c(x,y,-(max(0,abs(y)-2.4)*(.42 if y<0 else .55))+.6,.22,.22,.18,r.choice((fl,m['pink'],m['white']))) for x,y in[(r.uniform(-20,34),r.choice((r.uniform(-7,-2),r.uniform(2,4)))) for _ in range(240)]]; g.done()
    mo=B(); a=glow('moona',(1,.80,.50),2.3); c=glow('moonc',(.95,.62,.36),1.5); 
    for i in range(-9,10):
        for j in range(-9,10):
            if i*i+j*j<84: crater=any((i-p)**2+(j-q)**2<s for p,q,s in((-3,4,5),(4,1,7),(-4,-4,4),(2,-5,3),(5,6,3))); mo.box(i*1.35,0,j*1.35,i*1.35+1.35,1.3,j*1.35+1.35,c if crater else a)
    o=mo.done(); o.location=(W[3],70,20); sky([(0,(.85,.34,.50)),(.12,(.45,.20,.55)),(.4,(.13,.09,.38)),(1,(.02,.02,.13))],1.0); stars(300,7,88); clouds((.80,.40,.62),9,9,60,(-4,16),44,.4); area((W[3],30,22),(2,0,2),5200,(1,.74,.48),9); area((3,-11,6),(2,0,2),300,(.75,.62,1),5); T=tree(m,[m['pink'],m['pink'],m['orange']],7); inst(T,TX[0],4.4,-1.2,0,1.6); inst(T,15.5,4.6,-1.4,0,1.7); ff=glow('fire',(1,.80,.30),10)
    for i in range(34):
        q=B(); q.c(0,0,0,.09,.09,.09,ff); z=q.done(); x0,y0,z0,p=r.uniform(-6,16),r.uniform(-4,4),r.uniform(.6,7),r.uniform(0,6); [key(z,'location',(x0+.5*math.sin(f*.05+p),y0,z0+.4*math.sin(f*.07+p*2)),f) for f in range(0,n+3,5)]
    lit('ONE MORE',.27,WHITE,W[0],(W[2],16,18.2),n=n,light=60,until=W[4]-1); lit('MOON',.40,YEL,W[1],(W[2],16,15.0),n=n,light=60,until=W[4]-1); hidden(lit('TO WALK',.30,WHITE,W[4],(W[2]+3.0,16,18.2),n=n,light=60),W[4]-1); hidden(lit('ALONG',.40,YEL,W[5],(W[2]+3.0,16,15.0),n=n,light=60),W[4]-1); return m
