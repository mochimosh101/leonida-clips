"""'Crumbs': half the town wakes when the other half falls asleep. Barry keeps the shop by day, Nell by night, and they have only ever talked in notes."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cough import *
import look as _lk, rig2 as _rg; from rig2 import palmq,yawq,qm
# ---- Nell, and the shop they share
lil=mat('lil',(.20,.17,.42),.85,bump=('knit',26,.35)); nav2=mat('nav2',(.035,.075,.26),.85,bump=('knit',26,.35)); inkh=mat('inkh',(.035,.04,.11),.5,bump=('noise',26,.5)); skirt=mat('skirt2',(.09,.08,.22),.85); paper=mat('paper2',(.58,.52,.38),.9,noise=.2); bagm=mat('bagm',(.46,.29,.14),.9,noise=.3); inkg=mat('inkg',(.01,.10,.025),.95); inkb=mat('inkb',(.012,.025,.22),.95); quilt=mat('quilt',(.55,.10,.09),.95,bump=('knit',16,.6)); wallg=mat('wallg',(.33,.22,.13),.85,noise=.35); flame_=em('flame_',(1,.55,.18),14); skyb=None
SLEEP=dict(blink=[(1,.0)],mood=[(1,'calm')],mouth=[(1,.1)])
def nell(n,x=3.0,y=3.0,yaw=0,sit=True,**T):
    if _rg.FILM:
        C=_rg.film.fman('nell',x=x,y=y,yaw=yaw,scale=.97)
        if sit: T={**dict(hpL=[(1,(-84,0,0))],hpR=[(1,(-84,0,0))],knL=[(1,(84,0,0))],knR=[(1,(84,0,0))]),**T}
        act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
    C=_lk._man('nell',lil,lil,skirt,pskin,x,y,yaw,.97); C.done=1; J=C.J; h=J['head']; t=J['torso']
    for i,(o,sc) in enumerate(C.eyes): s=-1 if i==0 else 1; o.location.x=s*.28; o.location.z=.79; ball(.036,white,(.030,-.088,.042),o,(1.2,1.6,.8),8); ball(.018,white,(-.03,-.09,-.045),o,(1.2,1.6,.8),6); C.eyes[i]=(o,(1.35,.34,1.9)); tube([(s*.02,-.06,.13),(s*.12,-.05,.10),(s*.19,-.02,.03)],.014,black,o)
    face(C,pskin,inkh); [ball(.12,blush2,(s*.49,-.635,.50),h,(1.1,.12,.6),10) for s in(-1,1)]; softbox((.16,.12,.14),pskin,(0,-.67,.62),h,.055,None,cuts=5); [fibre(m) for m in(lil,nav2,skirt)]
    crop(h,inkh,12,'swept'); [clump(h,inkh,(x_,.45,1.3),(x_*1.35,1.05,.6),(x_*1.2,.72,-.55-.08*(i%2)),.2) for i,x_ in enumerate((-.62,-.38,-.14,.1,.34,.6))]; [clump(h,inkh,(s*.62,-.2,1.35),(s*.98,-.42,.7),(s*.80,-.50,-.18),.15) for s in(-1,1)]
    st=empty('star',(-.62,-.62,1.36),h); st.rotation_euler=(D(8),D(-14),0); poly([((.20 if i%2==0 else .085)*math.sin(i*math.pi/5),(.20 if i%2==0 else .085)*math.cos(i*math.pi/5)) for i in range(10)],silver,st,-.06)
    sheet(1.55,1.45,nav2,(0,-.60,1.46),t,1); sheet(1.72,1.10,nav2,(0,-.62,.12),J['hip'],2.2,.10,.06,.24); box((2.14,1.42,.17),nav2,(0,0,.10),t,.05,2); [softbox((.46,.12,.28),white2,(s*.26,-.53,1.93),t,.055,None,(0,D(s*28),0),cuts=6) for s in(-1,1)]
    if sit: T={**dict(hpL=[(1,(-84,0,0))],hpR=[(1,(-84,0,0))],knL=[(1,(84,0,0))],knR=[(1,(84,0,0))]),**T}
    C.softlid=1; act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
def blanket(C,on=True):
    if _rg.FILM:                                                       # a blocky shawl that stays clear of the arms
        e=empty('bl',(0,0,0),C.J['torso']); P=lambda sz,loc: _rg.film.pbox(sz,quilt,loc,e,.045,3); P((2.06,.15,1.75),(0,.60,1.24)); P((1.20,.17,.15),(0,.52,2.08))
        for s in(-1,1): P((.34,1.27,.13),(s*.86,.03,2.07)); P((.30,.12,1.22),(s*.86,-.575,1.50)); [P((.07,.09,.16),(s*.86+d,-.575,.83)) for d in(-.10,0,.10)]
        return e
    e=empty('bl',(0,0,0),C.J['torso']); tube([(-1.18,-.35,1.2),(-1.05,.1,1.75),(-.6,.45,2.02),(0,.55,2.08),(.6,.45,2.02),(1.05,.1,1.75),(1.18,-.35,1.2)],.24,quilt,e); sheet(2.5,2.3,quilt,(0,.62,2.0),e,3,.12); return e
def note(lines,m,p=None,loc=(0,0,0),rot=(0,0,0),s=1,size=.30,back=None,w=2.5,h=1.5,pm=None):
    """A paper note; its front looks to -y"""
    e=empty('note',loc,p); e.rotation_euler=[D(q) for q in rot]; e.scale=(s,)*3; box((w,.024,h),pm or paper,(0,0,0),e,.012,1); k=len(lines)
    for i,t in enumerate(lines): text(t,m,size,e,(0,-.018,(k-1)*size*.62-i*size*1.24-size*.06),(D(90),0,0),.002,.003)
    for i,t in enumerate(back or []): text(t,m,size,e,(0,.022,(len(back)-1)*size*.62-i*size*1.24-size*.06),(D(90),0,D(180)),.002,.003)
    return e
def oil(x,y,z,ks,s=1):
    e=empty('oil',(x,y,z)); e.scale=(s,)*3; lathe([(.26,0),(.30,.06),(.12,.14),(.10,.22),(.2,.26),(.2,.30)],brass,(0,0,0),e,seg=20); lathe([(.17,.30),(.25,.48),(.20,.72),(.13,.86),(.12,.86),(.19,.72),(.24,.48),(.16,.30)],glassw,(0,0,0),e,seg=20); f=ball(.09,flame_,(0,0,.50),e,(1,1,1.9),10)
    l=light('POINT',(x,y-.35*s,z+.65*s),(0,0,0),0,(1,.56,.22),.18); le(l,ks)
    for q,v in ks: key(f,'scale',(1,1,1.9) if v>1 else (.001,)*3,q)
    return e
def room(n,v=((1,0),),lamps=None,bigw=True):
    """The shop from inside: gold by day on Barry's side, blue by night on Nell's. v: (frame, 0 day .. 1 night)"""
    v=list(v); sk,bg=make_sky(); mix=lambda a,b:[(f,a+(b-a)*q) for f,q in v]
    for f,q in v: kv(sk.inputs[0],q,f)
    for f,q in mix(.9,1.6): kv(bg.inputs[1],q,f)
    box((18,16,.2),planks,(0,-1,-.1),None,.02,1); [box((.04,16,.03),black,(x*1.3,-1,.0),None,0) for x in range(-7,8)]
    W=3.1; Y=6.4                                                       # back wall with one wide window in the middle
    [box((9-W,.4,10),wallg,(s*(W+(9-W)/2),Y,5),None,.03,1) for s in(-1,1)]; box((2*W,.4,3.2),wallg,(0,Y,1.6),None,.03,1); box((2*W,.4,2.4),wallg,(0,Y,8.8),None,.03,1); [box((.4,16,10),wallg,(s*9,-1,5),None,.03,1) for s in(-1,1)]
    [box((.35,.6,4.9),wood,(s*(W+.05),Y-.05,5.4),None,.05,2) for s in(-1,1)]; [box((2*W+.6,.7,.35),wood,(0,Y-.1,z),None,.05,2) for z in(3.15,7.7)]; box((.14,.2,4.4),wood,(0,Y,5.4),None,.03,1); box((2*W,.2,.14),wood,(0,Y,5.9),None,.03,1)
    box((18,16,.3),wood,(0,-1,10),None,.03,1); [box((.45,15,.55),wood,(x,-1,9.6),None,.05,1) for x in(-6,-2,2,6)]
    for s in(-1,1):
        for z in(3.4,5.0,6.6):
            box((4.6,1.1,.16),wood,(s*6.1,Y-.7,z),None,.03,1); r_=random.Random(int(z*10+s))
            for i in range(6): x=s*6.1-1.9+i*.76; q=r_.random(); (ball(.3,bread,(x,Y-.8,z+.3),scale=(1.2,.8,.7)) if q<.4 else lathe([(.26,0),(.28,.5),(.2,.6),(.22,.7),(1e-4,.7)],r_.choice((red,gold,nG,blush,nav2,terra)),(x,Y-.8,z+.08),seg=16) if q<.8 else box((.5,.5,.42),r_.choice((crate_,quilt,nav2)),(x,Y-.8,z+.3),None,.04,2))
        for i in range(3): leafpad(None,(s*(3.6+i*.5),Y-.5,8.1-.3*i),.7,.6,26,i+int(s)+5,0)
    # the counter: one side each
    box((8.4,1.6,2.35),wood,(0,1.1,1.17),None,.06,2); box((8.9,2.0,.22),planks,(0,1.1,2.46),None,.05,2); [box((1.7,.1,1.6),crate_,(-3.2+i*2.13,.27,1.2),None,.04,2) for i in range(4)]; box((.05,1.98,.02),gold,(0,1.1,2.575),None,0)
    lathe([(.55,0),(.62,.12),(.5,.16),(1e-4,.16)],brass,(-3.5,1.3,2.58),seg=24); ball(.40,bread,(-3.7,1.25,2.98),None,(1.25,.8,.7)); ball(.36,bread,(-3.2,1.45,2.94),None,(1.2,.8,.7))
    lathe([(.7,0),(.7,.14),(1e-4,.14)],wood,(3.0,3.05,1.42),seg=24); [box((.13,.13,1.45),wood,(3+a*.45,3.05+b*.45,.7),None,.03,1) for a in(-1,1) for b in(-1,1)]
    # outside: the square, houses and the clock tower
    box((120,90,.2),COB[0] or cobble(),(0,54,-.6),None,0); [house(x,30+3*(i%2),0,10,10+i%3,7,False) for i,x in enumerate((-34,-22,-9.6,9.4,21,33))]; T_=tower(1.6,40); T_.scale=(.66,)*3; T_.location=(-.2,34,-.6); cl,_,cp,_=big_clock(None,1.75); cl.location=(-.2,31.9,11.2); light('AREA',(-1.5,24,14),(-.2,31.9,11.2),420,(1,.8,.5),3); cl.rotation_euler=(D(90),0,0)
    # light: a gold half and a blue half
    le(light('AREA',(-6.5,-6.5,8),(-1,3,3.4),0,(1,.78,.52),3.2),mix(1050,16)); le(light('AREA',(5.5,-6.5,8),(1.5,3,3.4),0,(.38,.52,1),3.2),mix(220,520)); le(light('AREA',(1.2,14,11),(-1,2,2.5),0,(1,.80,.55),2.2),mix(5200,0)); le(light('AREA',(2.5,14,12),(.5,2,2.5),0,(.36,.58,1),2.2),mix(0,4600)); le(light('SUN',(-14,16,14),(0,30,2),0,(1,.66,.36),2),mix(3.2,.0)); le(light('SUN',(10,-10,16),(0,30,2),0,(.35,.5,1),3),mix(0,.55))
    for x,y,z in((-4.05,.75,2.58),(3.9,.8,2.58)): oil(x,y,z,lamps or [(f,18+75*q) for f,q in v],1.05)
def bz(n,**T): return bar(n,-2.9,3.0,**A(dict(yaw=0),T))
CRUMBS=lambda x,y,z=2.59,k=14,seed=1:[ball(.028+.03*random.Random(seed+i).random(),bread,(x+random.Random(seed*7+i).gauss(0,.26),y+random.Random(seed*9+i).gauss(0,.14),z),None,(1.2,1,.8),6) for i in range(k)]

def hat_(B,ks):
    """ks: [(frame, tilt sideways)]; the hat slips when he sleeps"""
    for f,a in ks: key(B.hat,'rotation_euler',(D(a*.35),D(a),0),f)
def lids(ks): return [(f,.02 if o else -.16) for f,o in ks]           # Barry's eyes, open or shut
DROP=lambda f:dict(head=[(1,(0,0,0)),(f,(0,0,0)),(f+7,(20,6,0)),(f+12,(15,6,0))],torso=[(1,(0,0,0)),(f,(0,0,0)),(f+8,(6,0,0))])
NAP=dict(head=[(1,(14,7,0))],torso=[(1,(6,0,0))])
def asleep(kind,n,x,y,yaw,**T): return guy(kind,n,x,y,yaw,False,**A(dict(blink=[(1,.0)],mood=[(1,'calm')],mouth=[(1,.1)],head=[(1,(18,8,0))],torso=[(1,(7,0,0))],loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T))
def sq(n,night_=False):
    if night_: F=night_town(n,(0,4),rain_=False,ev=-.30); nolamps(); light('AREA',(-4,-7,6),(0,3,4),520,(.50,.64,1),3); light('AREA',(5,-5,5),(1,3,4),260,(1,.72,.45),2.5); return F
    F=daystreet(n,(0,4),walk_=False); nolamps(); fresh(); return F
def w1(n,L):                                                           # half of us only wake up
    sq(n); [stroll(guy(q,n,x,y,yw,False,mood=[(1,'happy')],mouth=[(1,.9)]),1,n,(x,y,0),(x+v*n,y,0),30,.4) for q,x,y,yw,v in(('tom',-5.6,4.4,90,.06),('teacher',5.4,5.6,-90,-.055),('kev',-1.4,7.4,90,.05))]
    asleep('zed',n,-2.6,2.4,14); q=asleep('baker',n,3.0,2.8,-16); B=bar(n,.2,4.6,0,mood=[(1,'happy')],shR=[(f,(-150,0,-14+18*(f//5%2))) for f in range(1,n+5,5)],hold_=dict(R=[(1,'open')]),mouth=[(1,.5)])
    vw(n,((-1.4,-7.4,2.4),(0,4,3.9)),((-.6,-6.6,2.4),(0,4,3.9)),25,3,push=.2,roll=(-2,0))
def w2(n,L):                                                           # when the other half falls asleep
    sq(n,True); [asleep(q,n,x,y,yw) for q,x,y,yw in(('tom',-2.6+-.9,4.4,40),('teacher',4.0,5.6,-40),('kev',.9,7.4,30))]; B=bar(n,.2,4.6,0,**A(NAP,blink=[(1,-.16)],mood=[(1,'calm')])); hat_(B,[(1,13)])
    stroll(guy('zed',n,-2.6,2.4,60,False,mood=[(1,'happy')],mouth=[(1,.9)]),1,n,(-2.6,2.4,0),(-.6,1.4,0),26,.4); guy('baker',n,3.0,2.8,-16,False,mood=[(1,'joy')],mouth=[(1,1.1)],**UP)
    vw(n,((-.6,-6.6,2.4),(0,4,3.9)),((.2,-5.8,2.4),(0,4,3.9)),25,3,push=.2,roll=(0,2),sh=(2,.08))
soupm=mat('soupm',(.75,.24,.05),.25,coat=.5)
def table(x,y):
    e=empty('tb',(x,y,0)); lathe([(1.7,2.25),(1.75,2.32),(1.7,2.42),(1e-4,2.42)],planks,(0,0,0),e,seg=32); lathe([(.9,0),(.7,.15),(.18,.3),(.18,2.25)],wood,(0,0,0),e,seg=16); box((3.0,.06,.02),quilt,(0,0,2.44),e,0); return e
def bowl(p,loc,full=True):
    e=empty('bw',loc,p); lathe([(.3,0),(.62,.22),(.74,.52),(.70,.54),(.56,.24),(1e-4,.10)],cream,(0,0,0),e,seg=28); lathe([(.66,.43),(1e-4,.43)],soupm,(0,0,0),e,seg=28) if full else 0; return e
def w3(n,L):                                                           # the mayor goes down in his soup
    sq(n); g=int(n*.50); table(0,2.2); bowl(None,(0,1.75,2.42)); M=guy('mayor',n,0,4.1,0,False,torso=[(1,(4,0,0)),(g,(4,0,0)),(g+9,(47,0,0))],head=[(1,(0,0,0)),(g-3,(-6,0,0)),(g+8,(26,0,0))],shR=[(1,(-58,0,-24)),(g,(-70,0,-24)),(g+8,(-20,0,10))],elR=[(1,(-62,0,0)),(g+8,(-10,0,0))],hold_=dict(R=[(1,'pinch')]),reach=[('R',[(1,1.),(g,1.),(g+11,0.)],lambda f:track([(1,(.35,2.05,3.0)),(int(g*.55),(.40,2.75,3.64)),(int(g*.72),(.40,2.75,3.64)),(g,(.35,2.05,3.1))],f),None)],blink=[(1,1),(g,1),(g+3,.0)],mood=[(1,'happy'),(g,'calm')],mouth=[(1,.9),(g-3,1.2),(g+2,.1)])
    sp=empty('spoon',(0,-.33,-.52),M.J['hdR']); tube([(0,.15,.1),(0,-.25,-.12),(0,-.62,-.34)],.035,silver,sp); ball(.13,silver,(0,-.70,-.38),sp,(.85,1.25,.4),12)
    r_=random.Random(2)
    for i in range(34):
        a=r_.uniform(0,6.28); v=r_.uniform(.05,.16); u=r_.uniform(.12,.27); b=ball(r_.uniform(.05,.13),soupm,(0,-50,0),seg=8)
        for f in range(1,n+1): t=f-g-7; key(b,'location',(.5*math.cos(a)+v*t*math.cos(a),1.75+.5*math.sin(a)+v*t*math.sin(a),2.9+u*t-.014*t*t) if 0<=t and 2.9+u*t-.014*t*t>.05 else (0,-50,0),f)
    vw(n,((.9,-4.2,4.6),(0,3.4,4.2)),((.5,-3.4,4.4),(0,3.2,3.7)),30,2.4,push=.3,roll=(-2,1),sh=(g+7,.14))
def w4(n,L):                                                           # the night baker finishes it
    sq(n,True); table(0,2.2); g=int(n*.42); asleep('mayor',n,-1.9,4.1,14,torso=[(1,(47,0,0))],head=[(1,(26,0,0))],loc=[(1,(-1.5,4.1,0))]); light('AREA',(3,-3,6),(0,3,4),260,(1,.74,.5),2)
    bp_=lambda f:lerp((.6,1.9,2.42),(1.30,2.55,4.0),ease((f-g+6)/10)); side=lambda s_:(lambda f:tuple(bp_(f)+Vector((s_*.74,.05,.42))))
    C=guy('baker',n,1.5,3.9,-8,False,reach=[(k_,[(1,1.),(n,1.)],side(s_),palmq(k_,(0,-1,.15),(-s_,0,0))) for k_,s_ in(('L',-1),('R',1))],shR=[(1,(-52,0,-20)),(g-6,(-52,0,-20)),(g+4,(-104,0,-26))],shL=[(1,(-52,0,20)),(g-6,(-52,0,20)),(g+4,(-104,0,26))],elR=[(1,(-30,0,0)),(g+4,(-46,0,0))],elL=[(1,(-30,0,0)),(g+4,(-46,0,0))],head=[(1,(10,0,20)),(g-6,(10,0,20)),(g+4,(-16,0,0)),(n,(-26,0,0))],mood=[(1,'smug'),(g,'joy')],mouth=[(1,.2),(g+2,1.0)],blink=[(1,1),(g+4,1),(g+8,.1)]); b=bowl(None,(0,0,0))
    for f in range(1,n+1): u=ease((f-g+6)/10); p=lerp((.6,1.9,2.42),(1.30,2.55,4.0),u); key(b,'location',tuple(p),f); key(b,'rotation_euler',(D(48*ease((f-g)/14)),0,0),f)
    vw(n,((.4,-4.4,4.5),(.1,3.4,4.0)),((.8,-3.6,4.4),(.5,3.4,4.2)),30,2.4,push=.3,roll=(2,-1))
def duo(n,v,bT={},nT={},near=0,**k):
    room(n,v,**k); return (bar(n,-1.45,3.1,0,**bT),nell(n,x=1.5,y=3.1,**nT)) if near else (bz(n,**bT),nell(n,**nT))
def w5(n,L):                                                           # I run the shop by day
    B,C=duo(n,[(1,0)],dict(mood=[(1,'happy')],shR=[(1,(-150,0,-14)),(8,(-150,0,10)),(16,(-150,0,-14)),(24,(-150,0,10)),(34,(6,0,8))],hold_=dict(R=[(1,'open')]),mouth=[(1,.5)]),A(SLEEP,**NAP)); blanket(C); vw(n,((-2.9,-4.6,4.4),(-2.6,3,4.3)),((-2.2,-5.2,4.5),(-1.6,3,4.2)),30,2.2,push=.3,roll=(-2,0))
def w6(n,L):                                                           # Nell runs it by night
    B,C=duo(n,[(1,1)],A(NAP,blink=[(1,-.16)],mood=[(1,'calm')]),dict(mood=[(1,'happy')],shL=[(1,(-150,0,14)),(8,(-150,0,-10)),(16,(-150,0,14)),(24,(-150,0,-10)),(36,(6,0,-8))],hold_=dict(L=[(1,'open')]),mouth=[(1,.5)])); hat_(B,[(1,13)]); vw(n,((2.2,-5.2,4.5),(1.6,3,4.2)),((2.9,-4.6,4.4),(2.6,3,4.3)),30,2.2,push=.3,roll=(0,2))
def w7(n,L):                                                           # same counter, eleven years
    k=int(n*.52); room(n,[(1,0)]); B=bar(n,.35,3.2,46,reach=[('R',[(1,1.),(k+38,1.),(k+52,0.)],lambda f:(2.05,3.6,4.5+.30*math.sin(f*.62)),None)],mood=[(1,'happy'),(k,'shy')],shR=[(1,(-96,0,6))]+[(f,(-96,0,6+22*(f//6%2))) for f in range(k,k+36,6)]+[(k+38,(-96,0,14)),(k+52,(-6,0,8))],elR=[(1,(-20,0,0))],hold_=dict(L=[(1,'open')]),head=[(1,(4,0,0)),(k+42,(4,0,0)),(k+50,(2,0,-44))],mouth=[(1,.2),(k,.7),(k+30,.2)]); C=nell(n,**A(SLEEP,**NAP)); blanket(C)
    vw(n,((0,-8.4,4.9),(0,3,4.1)),((0,-7.4,4.8),(.2,3,4.1)),27,2.2,end=k-1); vw(n,((1.2,-3.6,4.7),(2.0,3,4.4)),((1.4,-3.0,4.6),(2.0,3,4.4)),30,1.8,start=k,push=.3)
def insert(n,lines,m,v,a=1,b=None,crumb=True,who=None,seed=1,size=.30,**k):
    """Close on a note on the counter, the shop soft behind it"""
    note(lines,m,None,(0,.75,3.14),(-12,0,-3),.76,size,**k); CRUMBS(-1.15,.5,k=16,seed=seed) if crumb else 0
def w8(n,L):                                                           # so we leave notes: three of them
    a,b=26,66; sky=[(1,1),(a,1),(a+1,0),(b,0),(b+1,1)]; duo(n,[(1,0),(a,0),(a+1,1),(b,1),(b+1,0)],dict(mood=[(1,'shock'),(b,'meh')],blink=lids([(1,1),(a,1),(a+1,0),(b,0),(b+1,1)]),head=[(1,(12,0,24))],mouth=[(1,.3)]),dict(mood=[(1,'smug')],blink=[(1,.0),(a,.0),(a+1,1),(b,1),(b+1,.0)],head=[(1,(12,0,-20))]),near=1)
    N=[note(['YOU LEFT','CRUMBS.','- NELL'],inkb,None,(0,.75,3.18),(-12,0,-3),.8),note(['PROVE IT.','- BARRY'],inkg,None,(0,.75,3.18),(-12,0,4),.8),note(['EXHIBIT A'],inkb,None,(0,.75,3.18),(-12,0,-4),.8)]; box((.55,.02,.16),cream,(0,-.03,-.30),N[2],0); ball(.10,bread,(0,-.05,-.30),N[2],(1.3,.6,1),8)
    [setattr(o.location,'z',o.location.z+.26) for o in N[2].children if o.type=='FONT']
    for q,(p,r_) in zip(N,((1,a),(a+1,b),(b+1,n+5))): [key(q,'scale',(.8*(1+.12*max(0,1-(f-p)/4)),)*3 if p<=f<=r_ else (.001,)*3,f) for f in range(1,n+1)]
    CRUMBS(-1.2,.5,k=18); vw(n,((-.2,-2.7,4.0),(0,1.5,3.45)),((-.1,-2.4,3.95),(0,1.5,3.42)),30,2.4,end=a,push=.2); vw(n,((.25,-2.7,4.0),(0,1.5,3.45)),((.15,-2.4,3.95),(0,1.5,3.42)),30,2.4,start=a+1,end=b,push=.2); vw(n,((-.1,-2.5,3.9),(0,1.5,3.42)),((0,-2.0,3.75),(0,1.2,3.3)),30,2.4,start=b+1,push=.2)
def w9(n,L):                                                           # her blanket, and my hat
    k=int(n*.46); room(n,[(1,0)]); B=bar(n,.70,3.2,58,mood=[(1,'happy')],torso=[(1,(8,0,0))],shL=[(1,(-86,0,-14)),(14,(-84,0,0)),(30,(-70,0,-14)),(k,(-60,0,-14))],shR=[(1,(-86,0,14)),(14,(-84,0,0)),(30,(-70,0,14)),(k,(-60,0,14)),(k+1,(6,0,8))],reach=[(k_,[(1,1.),(34,1.),(46,0.)],lambda f,p_=p_:(p_[0],p_[1],p_[2]+track([(1,-.55),(14,-.30),(26,.04),(32,0)],f)),None) for k_,p_ in(('L',(1.35,2.25,3.15)),('R',(1.9,3.7,3.7)))],head=[(1,(10,0,0)),(k,(10,0,0)),(k+12,(0,0,-34))],blink=[(1,-.02),(n-22,-.02),(n-19,-.16),(n-15,.02)]); C=nell(n,**A(SLEEP,**NAP)); e=blanket(C); [key(e,'location',(0,0,z),f) for f,z in((1,-.55),(14,-.30),(26,.04),(32,0))]
    vw(n,((1.5,-4.6,5.7),(1.75,3,4.15)),((1.6,-3.9,5.6),(1.8,3,4.2)),30,2,end=k,push=.3,roll=(2,-1)); vw(n,((-.2,-1.6,5.0),(.95,3.2,4.75)),((.1,-1.0,5.05),(.95,3.2,4.9)),34,1.6,start=k+1,push=.3)
def w10(n,L):                                                          # I have never straightened my hat
    room(n,[(1,0)]); B=bar(n,.0,3.0,0,mood=[(1,'shock'),(int(n*.6),'shy')],gaze=[(1,(0,0)),(8,(0,0)),(13,(0,1)),(n,(0,1))],head=[(1,(0,0,0)),(8,(0,0,0)),(14,(-9,0,0)),(int(n*.7),(-4,0,26))],mouth=[(1,.3)]); nell(n,x=3.75,**A(SLEEP,**NAP)); vw(n,((-.3,-2.6,4.7),(.3,3,4.6)),((-.2,-2.1,4.7),(.35,3,4.7)),30,1.7,push=.3)
# ---- the clock room at the top of the tower
beamw=mat('beamw',(1,.8,.5),1)
KZ=2.66 if _rg.FILM else 3.2                                          # how high the key sits
def works(n,turns,v=((1,0),),stuck=None,**T):
    """turns: [(frame, key angle)]. The town clock from the inside, with the big key he winds it with"""
    sk,bg=make_sky(); [kv(sk.inputs[0],q,f) for f,q in v]; [kv(bg.inputs[1],.9+.7*q,f) for f,q in v]
    box((26,26,.3),planks,(0,0,-.15),None,.03,1); [box((.05,26,.03),black,(x*1.6,0,.01),None,0) for x in range(-8,9)]; r=5.4
    for i in range(40):                                                # stone round the glass
        a=i/40*6.283; box((1.6,1.2,1.0),stone,((r+.7)*math.cos(a),8.3,6+(r+.7)*math.sin(a)),None,.12,2,rot=(0,-a+D(90),0))
    [box((8,1,18),plaster,(s*(r+5.2),8.7,8),None,.04,1) for s in(-1,1)]; box((20,1,3),plaster,(0,8.7,-.9+.0),None,.04,1); box((20,1,8),plaster,(0,8.7,16.4),None,.04,1)
    lathe([(r,-.05),(r+.14,0),(r,.05)],brass,(0,8.1,6),seg=64,rot=(D(90),0,0)); e=empty('dial',(0,8.2,6))
    for i in range(12): a=i*math.pi/6; box((.22,.1,1.0 if i%3 else 1.5),black,((r-.9)*math.sin(a),0,(r-.9)*math.cos(a)),e,.02,1,rot=(0,a,0))
    for L_,w,ks in((4.0,.22,1),(2.8,.32,12)):
        h=empty('hd',(0,-.1,0),e); box((w,.08,L_),black,(0,0,L_/2-.3),h,.03,1)
        for f,a in turns: key(h,'rotation_euler',(0,D(a*1.0/ks+40*ks),0),f)
    for i,(x,z,ro,t,m,y) in enumerate(((-3.0,2.6,1.7,22,brass,5.4),(-5.3,5.2,1.3,18,gold,5.8),(3.6,3.0,2.0,26,brass,5.6),(6.0,6.2,1.4,18,silver,5.6),(-6.2,1.4,1.3,16,gold,5.0))):
        h=empty('gr',(x,y,z)); h.rotation_euler=(D(90),0,0); q=empty('gq',(0,0,0),h); gear(ro,t,m,q,(0,0,0),.28)
        for f,a in turns: key(q,'rotation_euler',(0,0,D(a*(1 if i%2 else -1)*1.2)),f)
    for x in(-9.5,9.5): box((.8,.8,16),wood,(x,5,8),None,.06,1); box((22,.8,.8),wood,(0,4.6,13),None,.06,1)
    g_=KZ-3.2; box((2.2,1.5,2.2+g_),wood,(1.9,3.4,1.1+g_/2),None,.08,2); box((2.4,1.7,.2),brass,(1.9,3.4,2.25+g_),None,.04,2); box((1.4,1.0,1.7),brass,(2.3,3.4,3.1+g_),None,.12,3); K=empty('wk',(1.05,3.4,KZ)); K.rotation_euler=(0,0,0); q=empty('wq',p=K); tube([(.4,0,0),(-.55,0,0)],.13,gold,q); [lathe([(.34,-.10),(.60,-.13),(.60,.13),(.34,.10),(.34,-.10)],gold,(-.62,0,s*.62),q,seg=24,rot=(0,D(90),0)) for s in(-1,1)]
    for f,a in turns: key(q,'rotation_euler',(D(a),0,0),f)
    le(light('AREA',(0,16,11),(0,2,2),0,(1,.80,.52),4),[(f,6500*(1-q)+60) for f,q in v]); le(light('AREA',(1,16,12),(0,2,2),0,(.36,.56,1),4),[(f,4600*q) for f,q in v]); light('AREA',(-5,-6,8),(0,3,4),620,(1,.78,.52),3); light('AREA',(6,-4,7),(1,3,4),260,(1,.7,.4),3)
    r_=random.Random(4); [ball(r_.uniform(.012,.028),flame_ if i%9==0 else cream,(r_.uniform(-4,4),r_.uniform(-1,5),r_.uniform(1,8)),None,(1,1,1),6) for i in range(70)]
    return bar(n,*((-.92,3.3,74) if _rg.FILM else (-1.42,3.0,72)),**T)
def onkey(tr,both=False,off=None):
    """The right hand stays on the key's handle through every turn; the left one on the other handle, or on the box"""
    def h(s_): return lambda f:(lambda a:(.43,3.4-s_*.70*math.sin(a),KZ+s_*.70*math.cos(a)))(D(track(tr,f,lambda t:t if len(tr)==2 else ease(t))))
    w=[(1,1.)]+([(off,1.),(off+10,0.)] if off else []); return [('R',w,h(1),None),('L',w,h(-1) if both else (.72,2.55,2.95),None)]
def pulls(ss_):
    """Winding in strokes: half a turn each, near hand pulls down, far hand pushes up, then both go back for the next grip. ss_=[(from,to)]"""
    tr=[(1,0)]
    for i,(a,b) in enumerate(ss_): tr+=[(a,180*i),(b,180*i+180)]
    def ph(f):
        q=0.
        for i,(a,b) in enumerate(ss_):
            c=ss_[i+1][0] if i+1<len(ss_) else 9999
            if f<a: return 0.,0.
            if f<=b: return 180*ease((f-a)/(b-a)),0.
            if f<c: u=(f-b)/(c-b); return 180*(1-ease(u)),math.sin(math.pi*u)
        return 180.,0.
    def h(s_): return lambda f:(lambda q:(.43-.34*q[1],3.4-s_*(.66*math.sin(D(q[0]))+.12+.25*q[1]),KZ+s_*.66*math.cos(D(q[0]))))(ph(f))
    return dict(reach=[('R',[(1,1.)],h(-1),None),('L',[(1,1.)],h(1),None)],torso=[(1,(2,0,0))]+[x for a,b in ss_ for x in((a,(2,-3,0)),(b,(11,4,0)))],head=[(1,(0,0,0))]+[x for a,b in ss_ for x in((a,(-4,0,0)),(b,(6,0,0)))],elL=[(1,(-16,0,0))],elR=[(1,(-16,0,0))],shL=[(1,(-86,0,-6))],shR=[(1,(-86,0,6))],hold_=[(1,'grip')]),tr
def every(n,p,t,a=1): return [(f,f+t) for f in range(a,n+p,p)]
def crank(f0,k,per=11): return [(f0+per*i,(-66 if i%2 else -90,0,6 if i%2 else -6)) for i in range(k*2+1)]
def w11(n,L):                                                          # I wind the town clock, ten turns
    T,tr=pulls(every(n,17,11)); B=works(n,tr,mood=[(1,'happy')],mouth=[(1,.3)],**T)
    k=int(n*.55); vw(n,((-3.4,-7.4,4.4),(.2,5,5.0)),((-2.4,-6.2,4.2),(.3,5,4.7)),24,2.6,end=k,push=.3,roll=(-3,0)); vw(n,((1.7,-2.2,4.9),(-.35,3.4,3.95)),((1.4,-1.7,4.7),(-.35,3.4,3.95)),30,2,start=k+1,push=.3,roll=(2,0))
def w12(n,L):                                                          # one day there was a line outside
    F=sq(n); g=int(n*.62); swing(F[2],[(1,112)]); glowroom(F[2],None,900); clearpanes(F[2]); B=bar(n,0,8.4,0,mood=[(1,'shock')],head=[(1,(0,0,0)),(20,(0,0,34)),(44,(0,0,0))],mouth=[(1,.5)])
    for i,q in enumerate(('kev','teacher','mayor','tom','kev','teacher','tom')): x,y=1.2+i*.95,6.0-i*1.35; C=guy(q,n,x,y,150-i*4,False,mood=[(1,'meh')],head=[(1,(0,0,10*(-1)**i)),(n//2,(0,0,-12*(-1)**i))],shR=[(f,((-150 if (f//10+i)%3==0 else 6),0,8)) for f in range(1,n+10,10)])
    pp(n,-1.3,5.6,150,mood=[(1,'joy')]); vw(n,((4.6,-7.6,5.6),(1.6,6,2.8)),((3.6,-6.0,5.2),(1.0,6.4,3.2)),26,3,push=.3,roll=(3,0))
def w13(n,L):                                                          # so I gave it eleven / one more hour of sun
    a=int(n*.36); tr=[(1,0),(a+14,0),(a+28,40),(a+46,360),(n,362)]; works(n,tr) if 0 else None
    F=sq(n); ks=('kev','teacher','mayor','tom'); [guy(q,n,x,y,0,False,mood=[(1,'joy')],mouth=[(1,1.3)],shL=[(f,(-168 if (f//8+i)%2 else -120,0,-14)) for f in range(1,n+9,8)],shR=[(f,(-120 if (f//8+i)%2 else -168,0,14)) for f in range(1,n+9,8)],loc=[(f,(x,y,.5 if (f//7+i)%2 else 0)) for f in range(1,n+8,7)]) for i,(q,x,y) in enumerate(zip(ks,(-3.8,-1.9,2.2,4.1),(4.6,6.2,6.4,4.6)))]
    pp(n,-1.2,2.4,0,mood=[(1,'joy')],mouth=[(1,1.2)],**UP); B=bar(n,.7,3.4,0,mood=[(1,'proud')],mouth=[(1,.4)],hatz=[(1,1.33)]); [confetti(60,4+i*12,n,(-5+i*3.4,2,.8),(0,-.02,.34),.10,60+i) for i in range(4)]
    vw(n,((-1.4,-7.4,1.8),(0,4,4.0)),((-.7,-6.0,1.8),(.2,4,4.2)),24,3,push=.3,roll=(-3,2))
def w14(n,L):                                                          # so I gave it eleven: the turn itself
    T,tr=pulls([(6,17),(23,34)]); works(n,tr,mood=[(1,'firm'),(30,'proud')],mouth=[(1,.2)],hatz=[(1,1.33),(34,1.33),(37,1.50),(41,1.33)],**T); vw(n,((1.9,-1.9,4.3),(-.15,3.4,3.95)),((1.75,-1.5,4.3),(-.15,3.4,4.0)),30,2,push=.3,roll=(2,-2),sh=(34,.07))
def w15(n,L):                                                          # again. and again.
    a,b=L['zb3']; T,tr=pulls(every(n,12,8)); works(n,tr,mood=[(1,'happy')],mouth=[(1,.4)],**T); vw(n,((2.6,-4.8,5.6),(.2,4,3.9)),((1.8,-3.8,5.2),(.3,4,3.9)),28,2.2,push=.2,roll=(3,-2))
def w16(n,L):                                                          # her notes got shorter / busy night? / short one / half a letter
    a=L['zb5'][0]-4; b=L['zb6'][0]-4; c=L['zb7'][0]-4; sk_=[(1,0),(b-1,0),(b,1),(c-1,1),(c,0)]; duo(n,sk_,dict(mood=[(1,'happy'),(a,'shy'),(c,'sad')],blink=lids([(1,1),(b-1,1),(b,0),(c-1,0),(c,1)]),head=[(1,(12,0,24))],mouth=[(1,.2)]),dict(mood=[(1,'sad')],blink=[(1,0),(b-1,0),(b,.62),(c-1,.62),(c,0)],head=[(1,(12,0,-16))]),near=1)
    N=[note(['CRUMBS','AGAIN.'],inkb,None,(0,.75,3.18),(-12,0,-3),.8),note(['BUSY','NIGHT?','- BARRY'],inkg,None,(0,.75,3.18),(-12,0,4),.8),note(['SHORT','ONE.'],inkb,None,(0,.75,3.18),(-12,0,-4),.8),note(['I'],inkb,None,(0,.75,3.18),(-12,0,-2),.8,.42)]
    box((.35,.012,.012),inkb,(.34,-.022,-.16),N[3],0,1,rot=(0,D(18),0))
    for q,(p,r_) in zip(N,((1,a-1),(a,b-1),(b,c-1),(c,n+5))): [key(q,'scale',(.8*(1+.12*max(0,1-(f-p)/4)),)*3 if p<=f<=r_ else (.001,)*3,f) for f in range(1,n+1)]
    CRUMBS(-1.2,.5,k=18); z=[1,a,b,c,n+1]; [vw(n,((s*.25,-2.7,4.0),(0,1.5,3.45)),((s*.12,-2.35,3.95),(0,1.5,3.42)),30,2.4,start=z[i],end=z[i+1]-1,push=.2) for i,s in enumerate((-1,1,-1,.4))]
def w17(n,L):                                                          # the math on a paper bag
    a=L['zc1'][0];b,b2=L['zc2'];c,d=L['zc3']; k=b-6; room(n,[(1,0)]); B=bar(n,-1.4,3.0,8,mood=[(1,'firm'),(b+14,'shock'),(c-6,'sad')],head=[(1,(20,0,-10)),(b+10,(20,0,-10)),(b+18,(4,0,0)),(b2-6,(4,0,0)),(b2+4,(6,0,44))],shR=[(f,(-64,0,-26+4*(f//4%2))) for f in range(1,b,4)]+[(b+12,(-40,0,-10))],elR=[(1,(-46,0,0))],hold_=dict(R=[(1,'pinch')]),mouth=[(1,.2)]); nell(n,x=3.1,**A(SLEEP,**NAP))
    G=empty('bag',(0,.7,3.62)); G.rotation_euler=(D(-10),0,D(-2)); box((2.7,.12,2.1),bagm,(0,.05,0),G,.03,2); [box((.12,.02,.12),bagm,(-1.29+i*.215,.04,1.08),G,.01,1,rot=(0,D(45),0)) for i in range(13)]; text('HER NIGHT',black,.27,G,(0,-.03,.76),(D(90),0,0),.002,0); box((1.9,.012,.02),black,(0,-.025,.58),G,0)
    u=(d-c)/3.97; T_=[c-2,round(c+u*1.35),round(c+u*2.45)]
    for i,(t,f) in enumerate(zip(('8 HOURS','1 HOUR','1 MINUTE'),T_)): q=empty('ln',(0,-.03,.26-.50*i),G); text(t,red if i==2 else inkb,.40 if i==2 else .34,q,(0,0,0),(D(90),0,0),.002,0); hideon(q.children[0],[(1,False),(f,True)] if 0 else [(1,False)]); [key(q,'scale',(1,1,1) if g>=f else (.001,)*3,g) for g in range(1,n+1)]
    for i in(0,1): q=box((1.7,.012,.035),red,(0,-.04,.24-.50*i),G,0,1,rot=(0,D(-4),0)); [key(q,'scale',(1,1,1) if g>=T_[i+1] else (.001,)*3,g) for g in range(1,n+1)]
    G.location.x=60; [key(G,'location',(60 if g<c-6 else 0,.7,3.62),g) for g in range(1,n+1)]
    vw(n,((-.4,-3.4,5.0),(-1.0,3,4.1)),((-.6,-2.8,4.9),(-1.0,3,4.2)),30,2,end=k,push=.3,roll=(-2,0)); vw(n,((-1.1,-1.9,4.6),(-1.2,3,4.5)),((-.8,-1.5,4.6),(-.9,3,4.5)),30,1.7,start=k+1,end=c-7,push=.3); vw(n,((.1,-2.9,4.2),(0,1.4,3.72)),((0,-2.3,4.0),(0,1.2,3.66)),30,2.2,start=c-6,push=.3)
def w18(n,L):                                                          # the key only goes one way
    k=int(n*.40); j=[(1,0),(k+2,0)]+[(k+4+i*5,(-7 if i%2==0 else 0)) for i in range(6)]+[(n,0)]; j=[(f,-90-a) for f,a in j]; works(n,j,v=[(1,.35)],reach=onkey(j,True,k+44),shL=[(1,(-88,0,-6))]+[(k+4+i*5,(-88+(9 if i%2==0 else 0),0,-6)) for i in range(6)]+[(k+44,(-88,0,-6)),(k+54,(-20,0,-6))],shR=[(1,(-72,0,6))]+[(k+4+i*5,(-72-(9 if i%2==0 else 0),0,6)) for i in range(6)]+[(k+44,(-72,0,6)),(k+54,(-20,0,6))],elL=[(1,(-16,0,0))],elR=[(1,(-16,0,0))],hold_=[(1,'grip'),(k+50,'relax')],torso=[(1,(6,0,0)),(k+4,(2,0,0)),(k+40,(0,0,0)),(k+54,(12,0,0))],head=[(1,(0,0,0)),(k+44,(0,0,0)),(k+54,(24,0,0))],mood=[(1,'scared'),(k,'angry'),(k+44,'sad')],mouth=[(1,.6),(k,1.0),(k+40,.2)])
    vw(n,((-4.6,-6.6,3.0),(0,4,4.6)),((-3.0,-5.0,3.4),(.2,4,4.3)),24,2.6,end=k,push=.3,roll=(-4,0)); vw(n,((1.9,-2.4,4.6),(-.4,3.3,4.0)),((1.7,-1.6,4.6),(-.5,3.3,4.15)),30,1.9,start=k+1,push=.3,roll=(2,0),sh=[(k+4+i*10,.05) for i in range(3)])
def w19(n,L):                                                          # so I told her the truth
    room(n,[(1,.55)]); B=bar(n,-1.45,3.1,0,mood=[(1,'sad')],head=[(1,(12,0,24))],mouth=[(1,.2)]); nell(n,x=1.5,y=3.1,**A(SLEEP,**NAP)); note(['IT WAS ME.','- BARRY'],inkg,None,(0,.75,3.18),(-12,0,2),.8); vw(n,((-.5,-3.0,4.2),(-.5,1.5,3.6)),((-.25,-2.5,4.0),(-.2,1.5,3.5)),30,2.6,push=.3)
LAMPS=[(-6.2,3.2,5.08),(-5.0,5.4,3.5),(-6.6,5.4,3.5),(-5.6,5.4,5.1),(-7.0,5.4,5.1),(5.0,5.4,3.5),(6.6,5.4,3.5),(5.6,5.4,5.1),(7.0,5.4,5.1),(-1.9,5.9,3.35),(-.6,5.9,3.35),(.8,5.9,3.35),(2.0,5.9,3.35),(-2.2,1.6,2.58),(1.5,1.7,2.58),(-3.0,.45,2.58)][1:]
def lit(ks0=None,e=46):
    for i,(x,y,z) in enumerate(LAMPS): oil(x,y,z,ks0(i) if ks0 else [(1,e)],.86)
def w20(n,L):                                                          # every lamp in the shop
    g=lambda i:8+int(i*(n-30)/16); room(n,[(1,.62)]); lit(lambda i:[(1,.0),(g(i)-1,.0),(g(i)+2,80),(g(i)+6,46)]); B=bar(n,-2.4,3.1,0,mood=[(1,'sad')],shL=[(1,(-70,0,10)),(n//2,(-50,0,-30)),(n,(-70,0,10))],elL=[(1,(-30,0,0))],hold_=dict(L=[(1,'pinch')]),head=[(1,(4,0,30)),(n//3,(-8,0,-10)),(2*n//3,(4,0,40))],loc=[(1,(-3.6,3.1,0)),(n,(-1.2,3.1,0))]); nell(n,**A(SLEEP,**NAP)); note(['IT WAS ME.','- BARRY'],inkg,None,(.7,.75,3.14),(-12,0,2),.72)
    vw(n,((-.8,-6.4,5.2),(-.2,3,4.3)),((.2,-8.4,5.0),(0,3,4.2)),27,2.6,push=.3)
def w21(n,L):                                                          # she had one minute
    g=16; c2,c3,c4,c5=96,146,232,284; room(n,[(1,.62),(g,.62),(g+5,1),(n-16,1),(n-11,.1)]); lit(e=52); B=bar(n,-1.55,3.0,0,**A(DROP(g),blink=lids([(1,1),(g,1),(g+4,0)]),mood=[(1,'sad'),(g,'calm')])); hat_(B,[(1,0),(g+2,0),(g+10,13)]); note(['IT WAS ME.','- BARRY'],inkg,None,(.1,.75,3.14),(-12,0,2),.72)
    pen=lambda f:((1.72+.42*((f-c4)/(c5-c4)),1.12+.022*math.sin(f*1.15),2.64) if c4<=f<c5 else (2.5,1.05,2.64)); e=n-14; C=nell(n,x=1.9,reach=[('R',[(c4-1,0.),(c4,1.),(e,1.),(e+10,0.)],lambda f:(lambda p:(p[0]+.10,p[1]+.10,p[2]+.42))(pen(max(c4,f))) if f<c5 else (2.1,1.3,2.78),lambda f:palmq('R',(-.25,-1,-.55),(-.6,0,-.8)) if f<c5 else palmq('R',(-.35,-1,-.12),(0,-.1,-1)))],blink=[(1,0),(g+10,0),(g+15,1),(e,1),(e+4,0)],mood=[(1,'calm'),(g+14,'shock'),(c3+22,'sad'),(c4-30,'shy'),(c4,'firm'),(c5+4,'shy'),(e,'calm')],gaze=[(1,(0,0)),(g+20,(-1,.5)),(g+34,(1,.5)),(g+50,(-.7,-.8)),(c3+30,(-.7,-.8)),(c3+38,(-1,.2)),(c4-1,(-1,.2)),(c4,(-.4,-1)),(c5,(-1,.2))],head=[(1,(14,7,0)),(g+10,(14,7,0)),(g+17,(-4,0,-24)),(g+32,(-4,0,24)),(g+48,(14,0,-22)),(c3+30,(14,0,-22)),(c3+40,(0,0,-52)),(c4-2,(0,0,-52)),(c4,(22,0,-8)),(c5,(22,0,-8)),(c5+9,(2,0,-52)),(e,(2,0,-52)),(e+8,(15,7,0))],torso=[(1,(6,0,0)),(g+10,(6,0,0)),(g+16,(0,0,0)),(e,(0,0,0)),(e+8,(6,0,0))],shR=[(1,(6,0,8)),(c4-2,(6,0,8))]+[(f,(-66,0,-24+6*(f//4%2))) for f in range(c4,c5,4)]+[(c5+4,(-50,0,-10)),(e,(-50,0,-10)),(e+8,(6,0,8))],elR=[(1,(-14,0,0)),(c4-2,(-14,0,0)),(c4,(-44,0,0)),(e,(-40,0,0)),(e+8,(-14,0,0))],hold_=dict(R=[(1,'relax'),(c4,'pinch'),(e+2,'relax')]),mouth=[(1,.1),(g+14,.6),(g+44,.2)]); q=blanket(C)
    P=note(['',''],inkb,None,(1.92,1.12,2.62),(-90,0,4),.62); W_=empty('pen',(2.9,1.1,2.62)); tube([(0,0,0),(.18,.12,.75)],.045,gold,W_)
    for f in range(1,n+1): s_=c4<=f<c5; key(W_,'location',(1.72+.42*((f-c4)/(c5-c4)) if s_ else 2.6,1.12+(.022*math.sin(f*1.15) if s_ else .1),2.64),f)
    vw(n,((0,-7.6,5.0),(.1,3,4.2)),((.5,-6.0,4.9),(.7,3,4.2)),27,2.2,end=c2-1,push=.3,sh=(g+2,.06)); vw(n,((.7,-2.7,4.0),(.3,1.4,3.5)),((.5,-2.2,3.85),(.25,1.4,3.4)),30,2.4,start=c2,end=c3-1,push=.2); vw(n,((1.0,-1.9,4.6),(1.9,3,4.4)),((1.2,-1.3,4.6),(1.9,3,4.5)),32,1.7,start=c3,end=c4-1,push=.3); vw(n,((1.0,-1.9,4.6),(1.75,1.5,3.2)),((1.1,-1.5,4.5),(1.75,1.5,3.1)),30,1.8,start=c4,end=c5-1,push=.2); vw(n,((-.4,-5.6,4.8),(.2,3,4.3)),((-.2,-4.8,4.8),(.2,3,4.3)),28,2.2,start=c5,push=.2)
def w22(n,L):                                                          # I laughed. then I turned it over
    a,b=L['zd2']; k1=a-6; k2=round(a+(b-a)*.40); k3=k2+92; room(n,[(1,0)]); B=bar(n,-1.45,3.1,0,mood=[(1,'shy'),(a,'laugh'),(k2,'shy'),(k3,'sad')],head=[(1,(12,0,24)),(a,(-10,0,8)),(a+9,(2,0,8)),(a+16,(-8,0,8)),(k2,(16,0,20)),(k3,(16,0,20)),(k3+40,(6,0,48))],torso=[(1,(0,0,0)),(a,(-6,0,0)),(a+7,(2,0,0)),(a+14,(-6,0,0)),(a+21,(0,0,0))],blink=lids([(1,1),(k3+16,1),(k3+19,0),(k3+26,0),(k3+29,1)]),mouth=[(1,.2),(a,1.1),(a+8,.6),(a+15,1.1),(k2,.2)]); nell(n,x=2.25,y=3.1,**A(SLEEP,**NAP)); hat_(B,[(1,0)])
    N=note(['YOU LEFT','CRUMBS.'],inkb,None,(0,.75,3.2),(-12,0,-3),.84,back=['I LIKED','THE CRUMBS.']); [key(N,'rotation_euler',(D(-12) if q<90 else D(12),0,D(-3+q)),f) for f,q in[(k2+14+i,183*ease(i/14)) for i in range(15)]+[(1,0)]]; [key(N,'location',(60 if k1<=f<k2 or f>=k3 else 0,.75,3.2),f) for f in range(1,n+1)]; CRUMBS(-1.25,.5,k=18)
    vw(n,((-.2,-2.7,4.0),(0,1.5,3.45)),((-.1,-2.4,3.95),(0,1.5,3.42)),30,2.4,end=k1-1,push=.2); vw(n,((-.8,-2.4,4.6),(-1.4,3,4.4)),((-.9,-2.0,4.6),(-1.4,3,4.4)),32,1.8,start=k1,end=k2-1,push=.2); vw(n,((.1,-2.6,4.0),(0,1.5,3.45)),((.05,-1.9,3.8),(0,1.2,3.36)),30,2.4,start=k2,end=k3-1,push=.3); vw(n,((-.8,-1.9,4.6),(-1.3,3,4.45)),((-.6,-1.4,4.6),(-1.2,3,4.5)),33,1.7,start=k3,push=.3)
def w23(n,L):                                                          # her night is one second long
    a=int(n*.42); F=daystreet(n,(0,4),walk_=False); nolamps(); fresh(); T_=tower(1.6,19); T_.scale=(1.25,)*3; T_.location.z=0; cl,_,cp,_=big_clock(None,3.3); cl.location=(1.6,14.9,22.4); cl.rotation_euler=(D(90),0,0)
    dim=[(1,1),(a-1,1),(a,.05),(a+24,.05),(a+27,1)]; inv=[(f,0 if d>.5 else 1) for f,d in dim]
    for o in list(S.objects):
        if o.type=='LIGHT' and o.data.type!='POINT': e0=o.data.energy; le(o.data,[(f,e0*q) for f,q in dim])
    [kv(q.inputs[1],.85 if d>.5 else 1.5,f) for f,d in dim for q in S.world.node_tree.nodes if q.type=='BACKGROUND']; [kv(q.inputs[0],v,f) for f,v in inv for q in[x for x in S.world.node_tree.nodes if x.type=='MIX'][-1:]]
    le(light('SUN',(12,-14,18),(0,8,3),0,(.32,.50,1),3),[(f,2.6*v) for f,v in inv]); le(light('AREA',(-3,-8,9),(0,8,5),0,(.45,.6,1),4),[(f,1500*v) for f,v in inv]); light('AREA',(-1,6,26),(1.6,15,22.4),500,(1,.82,.55),2)
    for q,x,y,yw in(('tom',-3.4,4.6,20),('teacher',4.2,5.4,-20)): guy(q,n,x,y,yw,False,mood=[(1,'happy'),(a,'calm'),(a+26,'shock')],blink=[(1,1),(a,1),(a+3,0),(a+25,0),(a+28,1)],head=[(1,(0,0,0)),(a,(0,0,0)),(a+6,(20,6,0)),(a+25,(20,6,0)),(a+30,(0,0,0))],torso=[(1,(0,0,0)),(a,(0,0,0)),(a+6,(8,0,0)),(a+25,(8,0,0)),(a+30,(0,0,0))],mouth=[(1,.6),(a,.1),(a+28,.6)])
    vw(n,((-.8,-14.6,4.0),(.6,12,9.6)),((-.5,-13.2,4.0),(.8,12,10.0)),25,4,foc=24,push=.2)
def w24(n,L):                                                          # I still leave the crumbs
    k=int(n*.50); room(n,[(1,0)]); B=bar(n,-.6,2.9,0,mood=[(1,'sad')],head=[(1,(20,0,-14)),(k,(6,0,0)),(k+30,(4,0,34))],shR=[(1,(-62,0,-20)),(10,(-70,0,-10)),(20,(-60,0,-26)),(30,(-70,0,-12)),(k,(-62,0,-20)),(k+6,(6,0,8))],elR=[(1,(-34,0,0)),(k,(-34,0,0)),(k+6,(-14,0,0))],hold_=dict(R=[(1,'pinch'),(k,'relax')]),mouth=[(1,.2)],blink=lids([(1,1),(k+34,1),(k+37,0),(k+41,1)])); hat_(B,[(1,15)]); nell(n,**A(SLEEP,**NAP)); CRUMBS(.4,.85,k=20,seed=3); r_=random.Random(8)
    for i in range(16):
        b_=ball(r_.uniform(.03,.055),bread,(0,-40,0),seg=6); s_=4+i*3; x=r_.gauss(.35,.16); y=r_.gauss(.9,.12)
        for f in range(1,n+1): z=2.92-.012*(f-s_)**2; key(b_,'location',(0,-40,0) if f<s_ else (x,y,max(2.6,z)),f)
    vw(n,((.8,-3.2,4.3),(.1,1.9,3.5)),((.6,-2.7,4.2),(.1,1.9,3.5)),29,2.0,end=k,push=.2); vw(n,((-.9,-2.3,4.9),(-.5,3,4.7)),((-.6,-1.8,4.9),(-.4,3,4.8)),32,1.7,start=k+1,push=.3)
def w25(n,L):                                                          # what can anybody do with one second?
    room(n,[(1,.42)]); B=bar(n,.35,3.1,14,mood=[(1,'sad')],head=[(1,(4,0,30))],blink=lids([(1,1),(n-22,1),(n-19,0),(n-14,1)]),mouth=[(1,.2)]+tk(L,'ze3')); hat_(B,[(1,15)]); C=nell(n,x=3.0,**A(SLEEP,**NAP)); blanket(C); CRUMBS(1.0,.8,k=20,seed=3); vw(n,((1.1,-6.0,4.8),(1.65,3,4.3)),((1.2,-5.0,4.8),(1.65,3,4.4)),29,2.2,push=.2)
def brim(C,f,s_,out=1.08):
    """The edge of his hat, at his left (-1) or right (1)"""
    m=C.M.out[max(0,min(C.M.n,int(f)))]; q,p=m[0][_rg.I['head']],m[1]['head']; return p+_rg.qr(q,(s_*out,-.12,1.38))
def ownbrim(k):
    """His own hand to his own hat: up along the side of the head, never across the face"""
    def g(f,C): return brim(C,f,-1,1.08+track([(k+22,1.0),(k+34,.35),(k+42,0),(k+62,0),(k+68,.6),(k+82,1.1)],f))
    g.own=1; return g
UPA=-14
def w26(n,L):                                                          # one second
    g=40; h=g+100; k=h+18; room(n,[(1,.42),(g,.42),(g+4,1),(h,1),(h+4,0)]); hx=[(k+24,0.),(k+38,1.),(k+62,1.),(k+74,0.)]; B=bar(n,.35,3.1,14,**A(dict(mood=[(1,'sad'),(g,'calm'),(k+6,'calm'),(k+34,'shock'),(k+84,'shy')],blink=lids([(1,1),(g,1),(g+4,0),(k+8,0),(k+14,1),(k+74,1),(k+77,0),(k+82,1)]),mouth=[(1,.2)],head=[(1,(4,0,30)),(g,(4,0,30)),(g+8,(13,3,10)),(k+8,(13,3,10)),(k+18,(0,0,0)),(k+28,(0,0,0)),(k+38,(0,-12,-5)),(k+62,(0,-12,-5)),(k+70,(-3,0,0)),(k+80,(4,0,40))],gaze=[(1,(.6,0)),(k+10,(0,0)),(k+26,(0,1)),(k+66,(0,1)),(k+74,(.8,0))],shL=[(1,(6,0,-8)),(k+24,(6,0,-8)),(k+38,(-172,0,UPA)),(k+62,(-172,0,UPA)),(k+76,(6,0,-8))],elL=[(1,(-14,0,0)),(k+24,(-14,0,0)),(k+38,(-6,0,0)),(k+62,(-6,0,0)),(k+76,(-14,0,0))],hold_=dict(L=[(1,'relax'),(k+28,'grip'),(k+70,'relax')]),reach=() if _rg.FILM else [('L',[(k+22,0.),(k+38,1.),(k+62,1.),(k+82,0.)],ownbrim(k),palmq('L',(.35,.2,1),(1,0,0)))])))
    hat_(B,[(1,15),(g+46,15),(g+52,19),(g+66,-3),(g+72,0)]); C=nell(n,x=3.0,reach=[('L',[(g+16,0.),(g+28,1.),(g+82,1.),(g+96,0.)],lambda f:track([(g+16,(1.35,1.9,2.9)),(g+28,(1.35,1.9,3.6)),(g+37,(1.7,1.95,4.75)),(g+44,tuple(brim(B,f,1,1.05))),(g+74,tuple(brim(B,f,1,1.05))),(g+88,(2.0,2.05,4.2))],f),palmq('L',(-1,-.05,.25),(0,-.35,-1)))],blink=[(1,0),(g+8,0),(g+16,1),(h-3,1),(h+2,0)],mood=[(1,'calm'),(g+14,'sad'),(g+60,'happy'),(h,'calm')],gaze=[(1,(-.8,0)),(g+30,(-1,.5)),(g+74,(-1,0))],head=[(1,(14,7,0)),(g+8,(14,7,0)),(g+20,(-4,0,-44)),(h-2,(-4,0,-44)),(h+7,(15,7,0))],torso=[(1,(6,0,0)),(g+8,(6,0,0)),(g+26,(4,-9,0)),(g+76,(4,-9,0)),(g+90,(0,-2,0)),(h+7,(6,0,0))],shL=[(1,(6,0,-8)),(g+18,(6,0,-8)),(g+32,(-90,0,-10)),(g+44,(-150,0,-14)),(g+52,(-154,0,-18)),(g+68,(-146,0,-9)),(g+78,(-146,0,-9)),(h-2,(-60,0,-8)),(h+7,(6,0,-8))],elL=[(1,(-14,0,0)),(g+18,(-14,0,0)),(g+32,(-40,0,0)),(g+44,(-18,0,0)),(g+78,(-22,0,0)),(h+7,(-14,0,0))],hold_=dict(L=[(1,'relax'),(g+30,'open'),(g+48,'pinch'),(g+76,'open'),(h+4,'relax')]),mouth=[(1,.1)]); blanket(C); le(light('AREA',(.6,-5,5.6),(2.2,3,4.6),0,(.52,.64,1),2),[(1,0),(g,0),(g+4,330),(h,330),(h+4,0)]); CRUMBS(1.0,.8,k=20,seed=3)
    vw(n,((1.2,-5.0,4.8),(1.5,3,4.4)),((1.25,-4.2,4.8),(1.5,3,4.6)),29,2.2,end=k,push=.2); vw(n,((.0,-3.0,4.9),(.25,3,4.8)),((.05,-2.5,4.9),(.3,3,4.85)),30,1.7,start=k+1,end=k+92,push=.2); vw(n,((.9,-6.0,4.9),(1.2,3,4.4)),((.4,-9.0,5.0),(.4,3,4.4)),27,2.4,start=k+93,push=.4)
SCRIPT=[('w1',w1,[('za1',.10)],-1.72),('w2',w2,[],1.80),('w3',w3,[('za2',.05)],.10),('w4',w4,[('za3',.05)],.30),('w5',w5,[('za4',.05)],-1.72),('w6',w6,[],1.78),('w7',w7,[('za5',.05)],.25),('w8',w8,[('za6',.02)],3.40),('w9',w9,[('za7',.05)],.10),('w10',w10,[('za8',.10)],.50),('w11',w11,[('za9',.05)],.15),('w12',w12,[('zb1',.05)],-1.30),('w14',w14,[],1.45),('w13',w13,[('zb2',.05)],.10),('w15',w15,[('zb3',.05)],.10),('w16',w16,[('zb4',.10),('zb5',.35),('zb6',.35),('zb7',.35)],.90),('w17',w17,[('zc1',.10),('zc2',.20),('zc3',.35)],.70),('w18',w18,[('zc4',.10)],.60),('w19',w19,[('zc5',.15)],.50),('w20',w20,[('zc6',.10)],.50),('w21',w21,[('zd1',.10)],12.2),('w22',w22,[('zd2',1.10)],4.60),('w23',w23,[('ze1',.10)],.45),('w24',w24,[('ze2',.15)],.40),('w25',w25,[('ze3',.20)],.55),('w26',w26,[],11.6)]
if __name__=='__main__': _rg.install2(); run(SCRIPT)
