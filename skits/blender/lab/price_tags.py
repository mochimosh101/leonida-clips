"""'Price tags': everyone is born with a price, and Barry's says one. Each shot is a function; its length follows the recorded lines.
Env: K/M slice, SPP, PCT, OUT, FR global frames, or SHOT=name@0.5 for stills. durations.json holds the length of every line."""
import os,sys,time,json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kit; from kit import *
DUR=json.load(open(os.path.join(HERE,'durations.json')))
cream=mat('cream',(.80,.66,.42),.75,bump=('noise',30,.4)); ink=mat('ink',(.03,.02,.02),.6); smud=mat('smud',(.10,.055,.025),.95,bump=('noise',16,.8)); suit=mat('suit',(.035,.02,.06),.45,sheen=.5); velvet=mat('velvet',(.22,.02,.20),.7,sheen=.8); pale=mat('pale',(.80,.72,.68),.4,coat=.2)
card=mat('card',(.60,.37,.18),.85,bump=('noise',8,.4),noise=.2); toast=mat('toast',(.85,.62,.34),.8,bump=('noise',30,.3)); mayorc=mat('mayorc',(.42,.03,.05),.6,sheen=.5); tweed=mat('tweed',(.25,.17,.08),.85,bump=('noise',40,.6)); soldm=mat('soldm',(.75,.02,.02),.5,emit=.25); grassm=mat('grassm',(.08,.2,.03),.8,bump=('noise',9,.8),noise=.5); glassy=mat('glassy',(.55,.75,.9),.05,.1,coat=1); white2=mat('white2',(.8,.8,.8),.5)
REST=dict(shL=[(1,(6,0,-8))],shR=[(1,(6,0,8))],elL=[(1,(-14,0,0))],elR=[(1,(-14,0,0))])
def A(*ds,**k):
    o={}
    for d in ds: o.update(d)
    o.update(k); return o
def tag(p,txt,loc=(0,-.68,.95),scale=1,smudge=None,sold=None,rot=(0,0,0)):
    """A cardboard price tag on a string. Returns (tag, smudge or SOLD stamp)"""
    e=empty('tag',loc,p); e.scale=(scale,)*3; e.rotation_euler=rot
    box((1.5,.07,.82),cream,(0,0,0),e,.05,2); tube([(-.32,.02,.38),(0,.05,.86),(.32,.02,.38)],.025,leather,e); ball(.06,gold,(0,-.03,.32),e)
    text(txt,ink,.46 if len(txt)<6 else .46*5.4/len(txt),e,(0,-.045,-.06),(D(90),0,0),.008,.002); x=None
    if smudge:
        x=empty('smudge',(.21,-.06,-.06),e)
        for i in range(20): r_=random.Random(i+3); ball(r_.uniform(.09,.15),smud,(-.31+.56*i/19,0,r_.uniform(-.13,.13)),x,(1.5,.13,1),12)
    if sold is not None:
        x=empty('sold',(0,-.09,-.03),e); box((1.35,.04,.5),soldm,(0,0,0),x,.04,1); text('SOLD',white2,.44,x,(0,-.03,-.01),(D(90),0,0),.008,.002); x.rotation_euler=(0,D(-12),0)
        for f,s in((max(1,sold-1),2.6),(sold+1,.92),(sold+4,1)): key(x,'scale',(s,)*3,f)
        for f,h in((1,True),(sold-1,False)):
            for c in x.children: c.hide_render=h if sold>1 else False; c.keyframe_insert('hide_render',frame=f)
    return e,x
def man(name,top,arm,leg,skin_,x=0,y=0,yaw=0,scale=1,price=None,sold=None,wear=None):
    J=body(name,top,arm,leg,skin_); h=J['head']; box((1.3,1.3,1.22),skin_,(0,0,.64),h,.3,6); C=Char(); C.J=J; C.kind='noob'; C.eyes=[]
    for s in(-1,1): C.eyes.append((ball(.1,black,(s*.23,-.63,.78),h,(.75,.3,1.3),12),(.75,.3,1.3)))
    C.mouth=empty('m',(0,-.64,.4),h); ball(.16,black,(0,0,0),C.mouth,(1,1,1),12); C.mouth.scale=(1.1,.25,.4)
    J['root'].location=(x,y,0); J['root'].rotation_euler=(0,0,D(yaw)); J['root'].scale=(scale,)*3
    if price: C.tag=tag(J['torso'],price,sold=sold)
    if wear=='mayor':
        lathe([(.95,0),(.98,.05),(.66,.08),(.64,.95),(.7,1.0),(1e-4,1.0)],suit,(0,0,1.2),h); lathe([(.67,.1),(.67,.3)],gold,(0,0,1.2),h); tube([(-.85,-.3,1.95),(-.5,-.62,1.72),(0,-.66,1.62),(.5,-.62,1.72),(.85,-.3,1.95)],.09,gold,J['torso'])
        for s in(-1,1): tube([(s*.05,-.68,.52),(s*.3,-.74,.5),(s*.5,-.7,.62)],.1,whair,h,radii=[.8,1.1,.4])
    if wear=='teacher':
        for s in(-1,1): lathe([(.2,-.03),(.24,0),(.2,.03)],black,(s*.24,-.7,.78),h,seg=20,rot=(D(90),0,0))
        box((.14,.05,.05),black,(0,-.7,.78),h,.01,1); box((1.42,1.36,.4),hair,(0,.05,1.2),h,.16,4); box((1.0,.5,.7),hair,(0,.75,1.1),h,.2,4); box((.7,.08,.95),red,(1.15,-.3,.1),J['elR'],.03,1)
    if wear=='baker':
        lathe([(.62,0),(.62,.3),(.85,.45),(.9,.75),(.6,.98),(1e-4,1.0)],white2,(0,0,1.18),h); box((1.5,.12,1.6),white2,(0,-.53,.6),J['torso'],.05)
    return C
def crowd(k,area,n_,price=True,yaw=180,sold=None,**T):
    out=[]; tops=[nB,mat('t1',(.55,.12,.05),.6),mat('t2',(.05,.35,.33),.6),mat('t3',(.5,.38,.08),.6),mat('t4',(.25,.1,.4),.6),white2]; sk=[nY,pskin,skin,mat('sk2',(.36,.19,.10),.45)]
    for i in range(k):
        x0,x1,y0,y1=area; c=man(f'c{i}',tops[i%6],tops[i%6] if i%2 else sk[i%4],[navy,nG,tweed][i%3],sk[(i*3)%4],x0+(x1-x0)*((i+.5)/k)+R.uniform(-.3,.3),R.uniform(y0,y1),yaw+R.uniform(-22,22),R.uniform(.88,1.05),price=str(R.choice([120,45,310,77,560,88,230,15])) if price is True else price,sold=sold(i) if sold else None)
        ph=R.randint(0,14); act(c,n_,**A(REST,dict(head=[(1,(0,0,-8)),(18+ph,(2,0,10)),(44+ph,(-2,0,-6))],blink=[(1,1),(20+ph,1),(22+ph,.1),(25+ph,1)]),T)); out.append(c)
    return out
def make_collector(x=0,y=0,yaw=0,scale=1.32):
    J=body('Coll',suit,suit,suit,pale); h=J['head']; C=Char(); C.J=J; C.kind='noob'; C.eyes=[]; box((1.3,1.3,1.4),pale,(0,0,.72),h,.24,6)
    for s in(-1,1):
        e=empty('eye',(s*.27,-.64,.86),h); ball(.13,black,(0,0,0),e,(1,1,1)); ball(.04,white,(.03,-.12,.05),e); C.eyes.append((e,(1,.35,.8))); box((.42,.12,.08),suit,(s*.28,-.68,1.06),h,.03,2,rot=(0,s*.38,0)); box((.5,.16,1.5),velvet,(s*.42,-.5,1.2),J['torso'],.05,2,rot=(0,s*-.12,0)); box((1.0,1.0,.24),white2,(0,0,.1),J['hd'+('L' if s<0 else 'R')],.08)
    lathe([(.24,-.03),(.29,0),(.24,.03)],gold,(.27,-.74,.86),h,seg=24,rot=(D(90),0,0)); tube([(.5,-.7,.8),(.62,-.6,.3),(.5,-.5,-.1)],.02,gold,h)
    C.mouth=empty('m',(0,-.66,.36),h); ball(.16,black,(0,0,0),C.mouth); C.mouth.scale=(1.5,.25,.3)
    lathe([(1.05,0),(1.08,.05),(.70,.09),(.66,1.5),(.74,1.58),(1e-4,1.58)],suit,(0,0,1.36),h); lathe([(.70,.1),(.69,.4)],velvet,(0,0,1.36),h)
    vs=[];fs=[];nx,nz=12,14     # cape
    for j in range(nz+1):
        for i in range(nx+1): a=(i/nx-.5)*2.5; r_=1.25+.55*j/nz; vs.append((r_*math.sin(a),r_*.62*math.cos(a)+.09*math.sin(i*2.1)*j/nz+.1,1.9-3.9*j/nz))
    for j in range(nz):
        for i in range(nx): q=j*(nx+1)+i; fs.append((q,q+1,q+nx+2,q+nx+1))
    me=bpy.data.meshes.new('cape'); me.from_pydata(vs,[],fs); me.materials.append(velvet); [setattr(p_,'use_smooth',True) for p_ in me.polygons]; link(bpy.data.objects.new('cape',me),J['torso'])
    J['root'].location=(x,y,0); J['root'].rotation_euler=(0,0,D(yaw)); J['root'].scale=(scale,)*3; return C
def barry(n,x=0,y=0,yaw=0,smudge=True,**T):
    C=make_barry(); C.watch.scale=(.001,)*3; C.tag=tag(C.J['torso'],'1 OF 1',(0,-.76,.95),1.0,smudge=smudge); act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
def pip(n,x=0,y=0,yaw=0,price='40',**T):
    C=make_pip(); C.tag=tag(C.J['torso'],price,(0,-.72,1.15),.95); act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
def sandwich(p,loc,s=1,half=True):
    e=empty('sw',loc,p); e.scale=(s,)*3; e.rotation_euler=(D(52),0,0)
    for z,m,k in((.0,toast,1),(.13,nG,1.1),(.2,red,1.03),(.27,toast,1)): 
        me=bpy.data.meshes.new('tri'); w=.62*k; t_=.11 if m is toast else .05
        me.from_pydata([(-w,-w*.6,z),(w,-w*.6,z),(0 if half else w,w*.8,z),(-w,-w*.6,z+t_),(w,-w*.6,z+t_),(0 if half else w,w*.8,z+t_)],[],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); me.materials.append(m); link(bpy.data.objects.new('tri',me),e)
    return e
def stall(x=0,y=2.4):
    """Barry's counter with bread, outside the shop"""
    e=empty('stall',(x,y,0)); box((6.4,1.7,2.0),wood,(0,0,1.0),e,.07,2); box((6.8,2.0,.22),card,(0,0,2.1),e,.05,2)
    for i in range(5): ball(.42,bread,(-2.3+i*1.1,.1,2.42),e,(1.25,.8,.72))
    return e
def hut():
    e=empty('box',(0,0,0)); T_=5.0
    for s in(-1,1): box((.14,5,T_),card,(s*3,0,T_/2),e,.03,1); box((2.2,.1,1.5),card,(s*3.9,-2.7,T_-.4),e,.03,1,rot=(0,s*.5,0))
    box((6,.14,T_),card,(0,2.5,T_/2),e,.03,1); box((6,3.2,.14),card,(0,1.0,T_+.02),e,.03,1); text('DOOR',ink,1.0,e,(-3.08,0,2.8),(D(90),0,D(-90)),.01,.002); text('THIS WAY UP',ink,.6,e,(0,2.4,3.9),(D(90),0,0),.01,.002); return e
def tk(L,i,n=5): a,b=L[i]; return talk(a,b,max(2,int((b-a)/5)))
CM=dict  # small alias for camera keys
def view(n,a,b,lens=40,fst=1.6,foc=None,roll=(0,0),start=1,end=None,sh=None):
    """One camera from a=(loc,target) to b, drawn over [start,end]"""
    e_=end or n
    def g(u,f): k=ease((f-start)/max(1,e_-start)*.9+.05); o=shake(f,*sh) if sh else Vector((0,0,0)); return lerp(a[0],b[0],k)+o,lerp(a[1],b[1],k),lens,foc,roll[0]+(roll[1]-roll[0])*k
    cut(n,g,fst,start=start)
SUN=[(1,0)]; DUSK=[(1,.55)]
def day(n,at=(0,0),v=0): night([(1,v),(n,v)],at)
# ---------------------------------------------------------------- shots
def s1(n,L):   # everyone is born with a price tag
    town(); day(n,(0,-3)); crowd(7,(-5,5,-1.2,1.2),n,yaw=0); b=pip(n,0,-4.0,0,price='40',size=[(1,.62)],shL=[(1,(6,0,-8)),(16,(-80,0,20)),(n,(-76,0,20))],head=[(1,(20,0,0)),(20,(16,0,8)),(40,(-6,0,0))])
    view(n,((-.5,-9.6,2.5),(0,-4,2.0)),((.2,-14,3.4),(0,-2,3.1)),40,1.8,roll=(-3,1))
def s2(n,L):
    town(); day(n); m=man('mayor',mayorc,mayorc,suit,pskin,0,0,0,1.06,'1,000,000',wear='mayor'); act(m,n,**A(REST,shR=[(1,(6,0,8)),(8,(-150,0,26)),(16,(-140,0,18)),(24,(-150,0,30))],head=[(1,(-8,0,-10)),(20,(-10,0,8))],mouth=[(1,.6)]))
    for i in range(26): b=box((.24,.02,.24),gold,(0,0,-9),bev=0); x,y,p_=R.uniform(-4,4),R.uniform(-3,2),R.uniform(0,60); [ (key(b,'location',(x,y,8-((f+p_)*.13)%8),f),key(b,'rotation_euler',(f*.3+p_,f*.2,0),f)) for f in range(1,n+1)]
    view(n,((-1.6,-8.4,3.2),(0,0,4.0)),((-.8,-6.6,3.2),(0,0,3.6)),42,1.4,roll=(4,1))
def s3(n,L):
    town(); day(n,(0,0)); m=man('teach',tweed,tweed,navy,skin,.2,0,8,1,'900',wear='teacher'); act(m,n,**A(REST,shR=[(1,(-60,0,0)),(12,(-116,0,10)),(18,(-100,0,0)),(24,(-116,0,10))],elR=[(1,(-50,0,0))],head=[(1,(0,0,16)),(14,(6,0,-6))],mouth=[(1,.5),(12,1),(20,.4)])); crowd(3,(-3.6,3.6,4.2,5.5),n,yaw=0)
    view(n,((2.0,-7.4,3.6),(.1,0,3.9)),((1.2,-6.4,3.5),(.1,0,3.6)),42,1.4,roll=(-3,0))
def s4(n,L):   # mine says one: the tag with the smudge
    town(); day(n); barry(n,0,0,0,head=[(1,(24,0,0)),(14,(24,0,0)),(22,(2,0,0))],blink=[(1,.05),(24,.05),(26,-.15),(29,.05)],brow=[(1,.08)],tilt=[(1,9)],shL=[(1,(-46,0,34))],elL=[(1,(-84,0,0))])
    view(n,((-.5,-4.4,3.2),(.0,-.7,3.0)),((-.3,-4.0,3.2),(.05,-.7,3.0)),46,1.2,end=22); view(n,((-.6,-7.2,4.0),(0,0,4.2)),((-.4,-6.6,4.1),(0,0,4.3)),46,1.2,start=22)
def s5(n,L):   # the house on the hill
    COB=kit.COB; COB[0]=COB[0] or cobble(); box((160,160,.2),COB[0],(0,-20,-.1),bev=0); day(n,(0,-10)); light('SUN',(6,8,9),(0,-30,4),2.2,(1,.75,.5),.1); [house(sx*9.5,-9,D(-sx*90),8,7) for sx in(-1,1)]; g=ball(16,grassm,(0,-30,-9.5),scale=(1,.8,1),seg=40); house(0,-30,D(180),10,9); house(8,-30,D(180),5,13); house(-8,-30,D(180),5,13)
    for i in range(70): a=R.uniform(0,6.28); r_=R.uniform(6,13); x,y=r_*math.cos(a),-30+r_*.8*math.sin(a); lathe([(.5,0),(1e-4,1.6)],leaf_,(x,y,-9.5+16*math.sqrt(max(0,1-(x/16)**2-((y+30)/12.8)**2))),seg=7)
    for o in col.objects:
        if o.name.startswith('house') and abs(o.location.y+30)<.1: o.location.z=6.0
    m=man('mayor',mayorc,mayorc,suit,pskin,1.7,-10.5,20,1.06,'1,000,000',wear='mayor'); act(m,n,**A(REST,shR=[(1,(-150,0,30)),(14,(-130,0,10)),(26,(-150,0,30))]))
    view(n,((-1.4,-1.0,2.6),(.4,-24,8.0)),((-1,-3.0,2.6),(.2,-28,9.5)),34,5,foc=12,roll=(-3,2))
def s6(n,L):   # nine hundred gets a door
    town(); day(n,(0,8)); m=man('teach',tweed,tweed,navy,skin,1.6,9.0,24,1,'900',wear='teacher'); act(m,n,**A(REST,shL=[(1,(-96,0,40)),(20,(-80,0,60))],head=[(1,(0,0,-10))],mouth=[(1,.8)],torso=[(1,(0,0,-10))]))
    e=empty('door',(-1.6,10,0)); box((3.0,.3,5.6),red,(0,0,2.8),e,.08,2); [box((.9,.12,2.0),wood,(x,-.16,z),e,.05,1) for x in(-.65,.65) for z in(1.5,4.0)]; ball(.18,gold,(1.1,-.3,2.7),e); [box((.35,.5,6.1),wood,(x,0,3.0),e,.05,1) for x in(-1.75,1.75)]; box((3.9,.5,.4),wood,(0,0,6.0),e,.05,1)
    view(n,((-2,-.6,2.9),(.3,9,3.3)),((-1.4,.6,3.0),(.3,9,3.3)),36,2,roll=(2,-1))
def s7(n,L):   # one gets the box the door came in
    town(); day(n,(0,0),.35); hut(); barry(n,0,.7,0,loc=[(1,(0,.7,-1.2))],hpL=[(1,(-86,-6,0))],hpR=[(1,(-86,6,0))],knL=[(1,(14,0,0))],knR=[(1,(14,0,0))],head=[(1,(4,0,0)),(20,(-14,0,0)),(34,(-14,0,0)),(40,(2,0,0))],blink=[(1,.03),(38,.03),(40,-.15),(44,.0)],brow=[(1,(.0,.12))],torso=[(1,(6,0,0))]); light('POINT',(1.4,-.2,4.3),(0,0,0),22,(1,.6,.25),.3); ball(.2,win,(1.4,-.2,4.4))
    view(n,((-4.4,-17,4.6),(0,0,3.0)),((-1.8,-12.2,3.2),(0,0,2.7)),36,1.8,roll=(-3,0))
def s8(n,L):   # nobody came to the shop
    town(); day(n,(0,2)); stall(0,2.4); barry(n,0,4.4,0,head=[(1,(0,0,-24)),(18,(0,0,-24)),(30,(0,0,24)),(56,(0,0,24)),(66,(10,0,0))],shL=[(1,(-44,0,8))],shR=[(1,(-44,0,-8))],elL=[(1,(-40,0,0))],elR=[(1,(-40,0,0))],brow=[(1,.03),(60,.1)],tilt=[(1,-5),(60,11)])
    for i in range(4):
        c=man(f'w{i}',[nB,mayorc,tweed,nB][i],[nY,mayorc,tweed,nY][i],navy,[nY,pskin,skin,nY][i],0,0,90 if i%2 else -90,.98,['120','45','310','77'][i]); d=1 if i%2 else -1; x0=-d*(9-i*2.2); act(c,n,loc=[(1,(x0,-1.0-i*.9,0)),(n,(x0+d*n*.17,-1.0-i*.9,0))],head=[(1,(0,0,0)),(20+i*5,(0,0,-d*30)),(40+i*5,(-10,0,d*10))],**{k:v for k,v in REST.items()}); walk(c,1,n,36,.62,3)
    view(n,((-3.4,-8.8,3.4),(0,3,3.6)),((-1.0,-6.4,3.8),(0,4,3.9)),36,2,roll=(-2,1),end=46); view(n,((1.2,-2.4,4.2),(0,4.4,4.3)),((.8,-1.6,4.3),(0,4.4,4.4)),44,1.3,start=46)
def s9(n,L):   # except Pip
    a,b=L['p1']; town(); day(n,(0,0)); stall(0,2.4); barry(n,0,4.4,0,shL=[(1,(-44,0,8))],shR=[(1,(-44,0,-8))],elL=[(1,(-40,0,0))],elR=[(1,(-40,0,0))],head=[(1,(10,0,0)),(12,(18,0,0))],brow=[(1,.1)])
    pip(n,0,-.6,0,loc=[(1,(-7,-1.4,0)),(20,(0,-.7,0)),(n,(0,-.7,0))],root=[(1,(0,0,70)),(18,(0,0,70)),(28,(0,0,6))],shL=[(1,(-20,0,0)),(a-3,(-20,0,0)),(a+4,(-70,0,34)),(b,(-66,0,34))],shR=[(1,(-20,0,0)),(b-10,(-20,0,0)),(b-4,(-160,0,24))],elL=[(1,(-20,0,0)),(a+4,(-70,0,0))],head=[(1,(0,0,0)),(a,(-10,-8,0)),(b,(-12,8,0))],mouth=[(1,.5)]+tk(L,'p1'))
    view(n,((-1.4,-8.6,2.9),(-.6,0,2.9)),((-.4,-6.2,2.7),(0,-.6,2.5)),40,1.5,roll=(-3,1),end=a+2); view(n,((.5,-5.2,2.5),(0,-.7,2.35)),((.3,-4.6,2.5),(0,-.7,2.4)),44,1.2,start=a+2)
def bench(): 
    e=empty('bench',(0,1.0,0)); box((5.6,1.4,.25),wood,(0,0,1.25),e,.05,2); [box((.3,1.2,1.2),wood,(x,0,.6),e,.04,1) for x in(-2.4,2.4)]; box((5.6,.2,.8),wood,(0,.7,2.3),e,.05,2)
SITB=dict(hpL=[(1,(-86,-4,0))],hpR=[(1,(-86,4,0))],knL=[(1,(84,0,0))],knR=[(1,(84,0,0))])
def pair(n,L,px=(1.7,1.7),bT={},pT={},light_=.0):
    town(); day(n,(0,0),light_); bench(); B=barry(n,-1.3,0,4,**A(SITB,dict(loc=[(1,(-1.3,.7,-.62))]),bT)); P=pip(n,px[0],.4,-6,**A(SITB,dict(loc=[(1,(px[0],.3,.14)),(max(2,n//2),(px[0],.3,.14)),(max(3,n//2+12),(px[1],.3,.14))]),pT)); return B,P
def s10(n,L):  # half her sandwich
    a,b=L['p2']; B,P=pair(n,L,bT=dict(head=[(1,(0,0,0)),(20,(12,0,-0)),(a,(10,0,30))],shR=[(1,(-20,0,0)),(a+4,(-20,0,0)),(a+16,(-72,0,-10))],elR=[(1,(-30,0,0))],brow=[(1,.1)],tilt=[(1,9)]),pT=dict(shL=[(1,(-60,0,20)),(24,(-60,0,20)),(36,(-84,0,-34))],elL=[(1,(-30,0,0)),(36,(-6,0,0))],shR=[(1,(-60,0,-20))],elR=[(1,(-40,0,0))],head=[(1,(20,0,0)),(28,(-14,0,-34)),(b,(-14,-6,-34))],mouth=[(1,.3)]+tk(L,'p2')))
    sandwich(P.J['hdL'],(0,-.45,-.55),1.05); sandwich(P.J['hdR'],(0,-.4,-.45),.6)
    view(n,((-.2,-9.2,3.2),(0,0,2.9)),((0,-8.0,3.2),(0,0,2.9)),38,1.8,roll=(-1,1),end=a-2); view(n,((-1.6,-5.4,3.3),(1.2,0,2.7)),((-1.2,-4.7,3.2),(1.2,0,2.7)),42,1.2,start=a-2)
def s11(n,L):  # so she sat closer
    pair(n,L,(2.2,.95),bT=dict(head=[(1,(0,0,26)),(n//2,(4,0,26)),(n//2+14,(10,0,30)),(n,(6,0,20))],brow=[(1,(.02,.08)),(n//2+14,.13)],tilt=[(1,-4),(n//2+14,11)]),pT=dict(shL=[(1,(-60,0,24))],shR=[(1,(-60,0,-24))],elL=[(1,(-50,0,0))],elR=[(1,(-50,0,0))],head=[(1,(6,0,0)),(n//2+12,(0,0,0)),(n//2+20,(-4,-10,-20))],mouth=[(1,.3),(20,.7),(28,.3),(36,.7)])); crowd(4,(-6,6,5.5,7),n,yaw=0)
    view(n,((-.6,-10.4,3.3),(0,0,3.2)),((-.2,-9.4,3.2),(0,0,3.1)),38,2.2,end=n//2-4); view(n,((.5,-7.0,3.0),(-.1,0,2.8)),((.2,-6.2,3.0),(-.2,0,2.8)),40,1.5,start=n//2-4)
def s12(n,L):  # the smudge
    a,b=L['s1']; B,P=pair(n,L,(.75,.75),bT=dict(head=[(1,(22,0,24)),(a-6,(22,0,24)),(a+2,(6,0,20)),(n,(4,0,-16))],shR=[(1,(6,0,8)),(a-12,(6,0,8)),(a-3,(-62,0,-36)),(n,(-58,0,-34))],elR=[(1,(-20,0,0)),(a-3,(-78,0,0))],mouth=[(1,.2)]+tk(L,'s1'),brow=[(1,.1),(a,.04)],tilt=[(1,9)]),pT=dict(root=[(1,(0,0,-34))],shL=[(1,(-86,0,-20)),(10,(-92,0,-30)),(16,(-84,0,-18)),(22,(-92,0,-30)),(28,(-84,0,-18)),(34,(-92,0,-30)),(a-8,(-84,0,-18)),(a+2,(-40,0,0))],elL=[(1,(-16,0,0))],head=[(1,(4,0,-10)),(a,(-20,0,-12))],mouth=[(1,.4)]))
    view(n,((.4,-4.2,2.8),(-1.1,-.3,2.45)),((.0,-3.6,2.8),(-1.15,-.3,2.45)),42,1.2,end=a-6); view(n,((.9,-6.0,3.6),(-.8,0,3.2)),((.6,-5.4,3.6),(-.9,0,3.3)),42,1.2,start=a-6)
def carriage(x,y):
    e=empty('car',(x,y,0)); box((4,6,3.6),suit,(0,0,3.4),e,.3,4); box((4.3,6.4,.3),gold,(0,0,5.3),e,.1,2); box((2.2,.1,1.5),win,(0,-3.02,3.9),e,.05,1); [lathe([(1.05,-.14),(1.3,-.16),(1.3,.16),(1.05,.14)],gold,(sx*2.2,yy,1.3),e,seg=36,rot=(0,D(90),0)) for sx in(-1,1) for yy in(-2,2)]; [box((.14,2.3,.12),gold,(sx*2.2,yy,1.3),e,.02,1,rot=(D(k*60),0,0)) for sx in(-1,1) for yy in(-2,2) for k in range(3)]; return e
def s13(n,L):  # the Collector
    a,b=L['c1']; town(); day(n,(0,-6),.75); carriage(3.6,-20); C=make_collector(0,-14,180)
    act(C,n,loc=[(1,(0,-22,0)),(a-4,(0,-13,0)),(n,(0,-13,0))],root=[(1,(0,0,180))],shL=[(1,(10,0,-8)),(a,(10,0,-8)),(a+8,(-60,0,-50))],shR=[(1,(-30,0,0))],elL=[(1,(-20,0,0))],elR=[(1,(-60,0,0))],head=[(1,(10,0,0)),(a-6,(10,0,0)),(a+2,(-6,0,0))],mouth=[(1,.25)]+[(f,v*.8) for f,v in tk(L,'c1')],still=True); walk(C,1,a-6,24,.36,2); puffs(12,1,n+20,(0,-17,0),7); crowd(2,(-6.4,-2.4,-10,-9),n,yaw=205); crowd(2,(2.4,6.4,-10,-9),n,yaw=155)
    light('AREA',(0,-25,7),(0,-13,4),2600,(.9,.35,.9),4); light('AREA',(-3,-5,3),(0,-13,6),160,(.8,.75,1),3)
    view(n,((-1.4,-2.4,1.7),(0,-14,4.6)),((-.6,-4.6,1.6),(0,-14,4.8)),32,2.6,foc=11,roll=(-5,-2),end=a-3); view(n,((-1.2,-6.2,3.6),(0,-13,6.6)),((-.6,-7.0,4.0),(0,-13,6.9)),44,1.3,roll=(3,1),start=a-3)
def s14(n,L):  # sold, sold, sold
    town(); day(n,(0,0),.3); k=n/4; t=[int(k*1.05),int(k*1.9),int(k*2.75)]; m=man('mayor',mayorc,mayorc,suit,pskin,-3.6,0,6,1.06,'1,000,000',wear='mayor',sold=t[0]); q=man('teach',tweed,tweed,navy,skin,0,0,0,1,'900',wear='teacher',sold=t[1]); c=man('baker',nB,white2,navy,pskin,3.6,0,-6,1.04,'350',wear='baker',sold=t[2])
    for C,s in zip((m,q,c),t): act(C,n,**A(REST,torso=[(1,(0,0,0)),(s,(0,0,0)),(s+2,(-12,0,0)),(s+9,(0,0,0))],head=[(1,(0,0,8)),(s,(0,0,0)),(s+3,(-8,0,0)),(s+12,(26,0,0))],shL=[(1,(6,0,-8)),(s,(6,0,-8)),(s+3,(-30,0,-50)),(s+12,(4,0,-10))],shR=[(1,(6,0,8)),(s,(6,0,8)),(s+3,(-30,0,50)),(s+12,(4,0,10))],mouth=[(1,.3),(s,.3),(s+3,1.6),(n,1.0)],blink=[(1,1),(s,1.3)]))
    for x,s in zip((-3.6,0,3.6),t): sparks(26,s,s+16,(x,-1,3.0),2,'burst',soldm)
    w=house(0,8,0,8,7,5)
    view(n,((-1.5,-10.5,3.6),(-1.5,0,3.4)),((-3.2,-7.4,3.4),(-3.6,0,3.3)),40,1.6,end=t[0]+12,sh=(t[0],.2)); view(n,((.6,-6.2,3.4),(0,0,3.3)),((.4,-5.8,3.3),(0,0,3.2)),42,1.4,start=t[0]+12,end=t[1]+12,sh=(t[1],.2)); view(n,((4.4,-6.4,3.3),(3.6,0,3.3)),((4.2,-8.0,3.4),(3.4,0,3.4)),40,1.5,start=t[1]+12,sh=(t[2],.25))
def coll_pip(n,at=.45): town(); day(n,(0,-2),at); light('AREA',(5,3,8),(0,-1,4),700,(.85,.35,.9),3)
def s15(n,L):  # then he got to Pip
    a,b=L['c2'];c,d=L['p3']; coll_pip(n); C=make_collector(1.9,-1.4,-70); act(C,n,torso=[(1,(16,0,0)),(a-4,(34,0,0))],head=[(1,(20,0,0)),(b+4,(16,0,0)),(c+6,(22,8,0))],shR=[(1,(-20,0,6)),(a-6,(-34,0,10))],elR=[(1,(-30,0,0))],shL=[(1,(-20,0,-10))],mouth=[(1,.25)]+[(f,v*.8) for f,v in tk(L,'c2')],still=True)
    pip(n,-1.5,-1.6,40,head=[(1,(-14,0,16)),(c-2,(-22,0,16)),(d,(-14,0,16))],shL=[(1,(-30,0,20))],shR=[(1,(-30,0,-20)),(c-2,(-30,0,-20)),(c+4,(20,0,40))],elR=[(1,(-50,0,0))],mouth=[(1,.3)]+tk(L,'p3'),blink=[(1,1.15)])
    view(n,((-.2,-9.0,1.6),(.3,-1.4,3.7)),((-.2,-8.2,1.7),(.3,-1.4,3.8)),36,1.8,roll=(-4,-3),end=a-2); view(n,((-2.9,-4.6,2.0),(1.2,-1.4,5.0)),((-2.7,-4.3,2.1),(1.2,-1.4,5.0)),40,1.4,roll=(5,3),start=a-2,end=c-3); view(n,((-1.0,-6.0,2.3),(-1.4,-1.6,2.4)),((-1.05,-5.4,2.3),(-1.4,-1.6,2.4)),44,1.2,start=c-3)
def s16(n,L):  # I stood in front of her; one / take me
    a,b=L['c3'];c,d=L['s2']; coll_pip(n); C=make_collector(3.0,-1.4,-80); act(C,n,torso=[(1,(20,0,0))],head=[(1,(18,0,0))],shR=[(1,(-60,0,10)),(a,(-60,0,10)),(a+5,(-86,0,24)),(a+14,(-70,0,-10)),(c-5,(-70,0,-10)),(c-3,(-10,0,8))],elR=[(1,(-20,0,0))],mouth=[(1,.25)]+[(f,v*.8) for f,v in tk(L,'c3')],still=True)
    barry(n,0,0,0,loc=[(1,(-6.5,-1.2,0)),(24,(-.9,-1.5,0)),(n,(-.9,-1.5,0))],root=[(1,(0,0,80)),(24,(0,0,76)),(34,(0,0,58)),(c-4,(0,0,58)),(c-3,(0,0,26))],shL=[(1,(-20,0,-10)),(24,(-20,0,-10)),(32,(-10,0,-70))],shR=[(1,(-20,0,10)),(24,(-20,0,10)),(32,(-10,0,70)),(c,(-10,0,70)),(c+6,(-64,0,-30))],elR=[(1,(-20,0,0)),(c,(-10,0,0)),(c+6,(-84,0,0))],head=[(1,(0,0,0)),(32,(-14,0,0)),(c,(-16,0,-4))],brow=[(1,.0),(30,-.03)],tilt=[(1,-6),(30,-15)],mouth=[(1,.2)]+tk(L,'s2'),torso=[(1,(10,0,0)),(26,(12,0,0)),(34,(-4,0,0))])
    walk_b=None; pip(n,-2.9,-.6,60,head=[(1,(-10,0,0)),(30,(-6,0,20))],shL=[(1,(-50,0,20))],shR=[(1,(-50,0,-20))],elL=[(1,(-60,0,0))],elR=[(1,(-60,0,0))],mouth=[(1,.5)])
    view(n,((-.4,-10.6,2.2),(0,-1.3,3.8)),((-.2,-9.4,2.2),(.3,-1.3,3.9)),34,2,roll=(-3,0),end=a-2); view(n,((-2.6,-5.0,3.4),(2.4,-1.4,6.0)),((-2.4,-4.7,3.5),(2.4,-1.4,6.0)),42,1.3,roll=(4,2),start=a-2,end=c-3); view(n,((-.7,-6.6,4.0),(-.8,-1.5,4.1)),((-.7,-5.9,4.1),(-.8,-1.5,4.2)),44,1.2,start=c-3)
def s17(n,L):  # reaches for the tag; Don't touch him; the sleeve
    a,b=L['p4'];c,d=L['a18']; coll_pip(n); w=c+int((d-c)*.45); C=make_collector(3.0,-1.7,-76); act(C,n,torso=[(1,(10,0,0)),(10,(-8,0,0)),(a-8,(28,0,0)),(a+6,(18,0,0))],head=[(1,(-10,0,0)),(a-8,(24,0,0)),(w+8,(30,0,0))],shR=[(1,(-20,0,6)),(12,(-20,0,6)),(a-4,(-86,0,16)),(a+8,(-60,0,30))],elR=[(1,(-30,0,0)),(a-4,(-4,0,0))],mouth=[(1,.9),(6,.4),(12,.9),(18,.3),(w+8,.9)],still=True)
    B=barry(n,-.9,-1.5,30,head=[(1,(-12,0,24)),(a-6,(-4,0,24)),(a+6,(20,0,-10)),(w+8,(28,0,0))],shL=[(1,(-10,0,-60))],shR=[(1,(-10,0,40))],blink=[(1,.02),(a,.2)],brow=[(1,-.02),(a+4,.14)],tilt=[(1,-12),(a+4,12)],mouth=[(1,.2),(a+4,.8)])
    for f,s in((1,1),(w-3,1),(w+4,.001)): key(B.tag[1],'scale',(s,)*3,f)
    pip(n,0,0,0,loc=[(1,(-3.2,-2.2,0)),(a-3,(-3.2,-2.2,0)),(a+4,(-1.3,-3.4,.9)),(a+9,(-1.1,-3.3,.0)),(n,(-1.1,-3.3,0))],root=[(1,(0,0,120)),(a+6,(0,0,196))],shL=[(1,(-20,0,0)),(a,(-120,0,0)),(w-6,(-126,0,16)),(w+3,(-126,0,-22)),(n,(-120,0,-24))],shR=[(1,(-20,0,0)),(a,(-120,0,0)),(w-6,(-126,0,16)),(w+3,(-126,0,-22)),(n,(-40,0,0))],head=[(1,(-10,0,0))],mouth=[(1,.4)]+tk(L,'p4'))
    sparks(40,w,w+24,(-.3,-2.5,3.0),1.6,'burst',goldE)
    view(n,((-1.4,-8.4,3.0),(.7,-1.5,4.2)),((-1.0,-7.4,3.1),(.7,-1.5,4.1)),38,1.8,roll=(3,-2),end=a+6); view(n,((1.3,-5.0,4.3),(-.6,-2,3.1)),((1.2,-4.6,4.2),(-.5,-2,3.05)),42,1.3,start=a+6)
def s18(n,L):  # 1 OF 1
    a,b=L['p5']; coll_pip(n,.2); B=barry(n,0,0,0,smudge=False,head=[(1,(26,0,0))],shL=[(1,(6,0,-14))]); e=B.tag[0]
    l=light('AREA',(-1.4,-4.2,4.6),(0,-.7,3),0,(1,.8,.5),1.2); le(l,[(1,20),(16,160),(n,120)]); ribbons(2,1,n+10,(0,-.6,1.6),1.8,goldE,2.6); sparks(40,1,n,(0,-1.0,3),1.6,size=.5,m=goldE)
    pip(n,-1.55,-1.3,150,head=[(1,(-14,0,20))],mouth=[(1,.4)]+tk(L,'p5'))
    view(n,((.4,-3.5,3.2),(0,-.7,2.98)),((.2,-3.0,3.05),(0,-.7,2.96)),44,1.4,roll=(-4,0),end=a-2); view(n,((1.8,-5.4,3.0),(-.6,-.9,3.0)),((1.5,-5.0,3.0),(-.6,-.9,3.0)),40,1.4,start=a-2)
def s19(n,L):  # the Collector went white
    town(); day(n,(0,-2),.5); C=make_collector(0,0,0); k=n//2; act(C,n,torso=[(1,(14,0,0)),(8,(-12,0,0)),(20,(-4,0,0))],head=[(1,(10,0,0)),(8,(-14,0,0)),(20,(4,0,0)),(k+20,(4,0,0)),(k+30,(12,8,0))],shL=[(1,(-20,0,-10)),(8,(-60,0,-60)),(24,(-100,0,20))],shR=[(1,(-20,0,10)),(8,(-60,0,60)),(24,(-100,0,-20))],elL=[(1,(-20,0,0)),(24,(-90,0,0))],elR=[(1,(-20,0,0)),(24,(-90,0,0))],mouth=[(1,.4),(8,2.2),(26,1.0),(n,1.2)],blink=[(1,1),(8,2.0),(n,1.8)])
    for s in(-1,1):   # two of everything
        for i,(y,z) in enumerate(((5,0),(7,0))): carriage(s*(4.2+i*1.5),y+8*i) if i==0 else house(s*8,y+6,0,6,8,5)
        ball(.9,gold,(s*2.7,3.5,.9)); lathe([(.7,0),(.3,.3),(.25,1.4),(.8,1.8),(.9,3.0),(.7,3.0)],gold,(s*3.0,1.2,0))
    light('AREA',(0,-6,5),(0,0,6),320,(.9,.92,1),3)
    view(n,((-.6,-6.4,6.0),(0,0,6.4)),((0,-5.2,6.4),(0,0,6.8)),42,1.3,roll=(5,-2),end=k-6); view(n,((0,-9.4,4.2),(0,2,4.2)),((0,-14.6,4.8),(0,2,4.4)),32,3,start=k-6)
def s20(n,L):  # name your price / there isn't one
    a,b=L['c4'];c,d=L['s3']; coll_pip(n,.35); C=make_collector(2.8,-1.4,-70); act(C,n,torso=[(1,(30,0,0))],head=[(1,(10,0,0)),(b,(14,0,0))],shL=[(1,(-80,0,10)),(a+4,(-90,0,-10))],shR=[(1,(-80,0,-10))],elL=[(1,(-60,0,0))],elR=[(1,(-60,0,0))],mouth=[(1,.25)]+tk(L,'c4'),blink=[(1,1.5)],still=True)
    barry(n,-1.2,-1.4,36,smudge=False,shL=[(1,(20,0,-46))],elL=[(1,(-96,0,40))],shR=[(1,(20,0,46))],elR=[(1,(-96,0,-40))],head=[(1,(-14,0,20)),(c-6,(-14,0,20)),(c-1,(-4,0,-16)),(n,(-2,4,-18))],brow=[(1,(.0,.04)),(c,(.0,.16))],tilt=[(1,-6)],blink=[(1,.03),(c+20,.03),(c+22,-.15),(c+25,.0)],mouth=[(1,.2)]+tk(L,'s3'),torso=[(1,(-4,0,0))])
    view(n,((-3.4,-5.4,4.0),(2.0,-1.4,5.9)),((-3.0,-5.0,4.1),(2.0,-1.4,5.9)),40,1.4,roll=(3,1),end=c-4); view(n,((-.4,-7.2,4.1),(-1.1,-1.4,4.2)),((-.6,-6.4,4.2),(-1.1,-1.4,4.3)),46,1.2,start=c-4)
def s21(n,L):  # one minute cost him the town
    town(); day(n,(0,0),.15); k=int(n*.55); barry(n,-1.0,1.5,8,smudge=False,loc=[(1,(-1.0,1.5,-.62))],**A(SITB,head=[(1,(0,0,-14))],blink=[(1,-.05)],brow=[(1,(0,.12))])); box((2.6,2.0,1.4),wood,(-1.0,2.2,.7),None,.06,2)
    C=make_collector(3.3,1.0,-84,1.2); act(C,n,torso=[(1,(38,0,0)),(20,(46,0,0))],head=[(1,(4,0,0)),(26,(10,6,0))],shL=[(1,(-60,0,10))],shR=[(1,(-60,0,-10))],elL=[(1,(-80,0,0))],elR=[(1,(-80,0,0))],blink=[(1,1.6)],mouth=[(1,.8)],still=True); g=lathe([(.34,-.03),(.42,0),(.34,.03)],gold,(1.0,.2,3.0),seg=24,rot=(D(90),0,D(60)))
    pip(n,-3.4,.6,20,shL=[(1,(-90,0,10))],elL=[(1,(-60,0,0))],head=[(1,(10,0,10)),(20,(-6,0,30))],mouth=[(1,.5)]); W=empty('w',(-3.75,-.75,2.35)); W.scale=(.5,)*3; W.rotation_euler=(D(80),0,D(-10)); wr,wp=clockface(W,1,mini=True); lathe([(1e-4,-.02),(.99,-.02)],blueE,p=wr,seg=40)
    for f in range(1,n+1): key(wp['hands'][1],'rotation_euler',(0,0,-f*.1),f)
    cs=crowd(5,(-5,5,8.6,9.6),n,yaw=0,sold=lambda i:1,mouth=[(1,.3),(k,.3),(k+6,1.2)],shL=[(1,(6,0,-8)),(k,(6,0,-8)),(k+6,(-20,0,-140))],shR=[(1,(6,0,8)),(k,(6,0,8)),(k+6,(-20,0,140))])
    for i,c in enumerate(cs): x=c.tag[1]; t=k+i*2; key(x,'location',(0,-.09,-.03),t); key(x,'location',(R.uniform(-2,2),-3,2.5),t+8); key(x,'location',(R.uniform(-3,3),-4.5,-4),t+18); key(x,'rotation_euler',(0,D(-12),0),t); key(x,'rotation_euler',(6,5,3),t+18)
    view(n,((-.8,-9.0,2.8),(0,.6,3.0)),((-.4,-8.0,2.8),(0,.6,3.0)),36,1.8,end=k-2,roll=(-2,1)); view(n,((0,3.4,3.6),(0,9,3.6)),((0,1.9+2,3.8),(0,9,3.8)),24,2.4,start=k-2)
def s22(n,L):  # everybody rubbed their tags
    town(); day(n,(0,-2),.85); k=int(n*.42); cs=crowd(5,(-5.0,5.0,-.6,.8),n,price='1 OF 1',yaw=0,head=[(1,(26,0,0)),(k+10,(26,0,0)),(k+22,(-6,0,12))],shR=[(1,(-50,0,-30)),(8,(-56,0,-44)),(14,(-50,0,-26)),(20,(-56,0,-44)),(26,(-50,0,-26)),(k,(-56,0,-44)),(k+8,(6,0,8))],elR=[(1,(-86,0,0)),(k,(-86,0,0)),(k+8,(-14,0,0))],mouth=[(1,.3),(k+12,.3),(k+20,1.0)])
    for i,c in enumerate(cs):
        e=c.tag[0]; pl=empty('pl',(0,-.06,-.06),e); box((1.42,.03,.6),cream,(0,0,0),pl,.02,1); text(['120','900','45','1,000','77'][i],ink,.4,pl,(0,-.02,0),(D(90),0,0),.008,.002); t=k-4+i*3; key(pl,'scale',(1,1,1),t); key(pl,'scale',(.001,1,1),t+7); l=light('POINT',(c.J['root'].location.x,-1.9,3.0),(0,0,0),0,(1,.7,.3),.2); le(l,[(1,0),(t,0),(t+6,60),(n,45)])
    sparks(150,k,n,(0,-1,4),6,size=.7); 
    view(n,((-2.9,-8.0,3.2),(-2.9,0,3.1)),((-1.4,-7.4,3.2),(-1.4,0,3.1)),38,1.5,end=k+2); view(n,((0,-8.6,3.0),(0,0,3.2)),((0,-12.6,3.6),(0,0,3.8)),34,2.2,start=k+2)
def last(n,L,bT={},pT={}): return pair(n,L,(.95,.95),bT,pT,.7)
def s23(n,L):  # even Pip's
    B,P=last(n,L,dict(smudge=False,head=[(1,(12,0,30)),(n-20,(12,0,30)),(n,(4,0,10))],brow=[(1,.1)],tilt=[(1,9)],blink=[(1,.0),(n-22,.0),(n-20,-.15),(n-16,.0)]),dict(shL=[(1,(-46,0,34))],elL=[(1,(-90,0,0))],head=[(1,(26,0,0)),(n-24,(26,0,0)),(n-12,(-12,0,-26))],mouth=[(1,.6)],price='1 OF 1')); sparks(70,1,n,(0,0,3),5,size=.6)
    view(n,((.9,-4.2,2.6),(.95,-.2,2.0)),((.8,-3.8,2.6),(.95,-.2,2.05)),44,1.3,end=int(n*.42)); view(n,((-.2,-8.6,3.0),(-.2,0,2.9)),((-.2,-7.8,3.0),(-.2,0,2.9)),38,1.6,start=int(n*.42))
def s24(n,L):  # the big half
    a,b=L['p6'];c,d=L['s4']; B,P=last(n,L,dict(smudge=False,head=[(1,(12,0,28)),(c-8,(12,0,28)),(c-2,(2,0,0)),(d+4,(2,0,0)),(d+12,(14,0,28))],shR=[(1,(-64,0,-10)),(d+4,(-64,0,-10)),(d+14,(-84,0,34))],elR=[(1,(-40,0,0)),(d+14,(-10,0,0))],brow=[(1,(.0,.1)),(c,(.0,.16)),(d+8,.1)],tilt=[(1,-6),(d+8,9)],blink=[(1,.02),(c-2,-.09),(d+4,-.09),(d+10,.02)],mouth=[(1,.2)]+tk(L,'s4')),dict(price='1 OF 1',head=[(1,(-14,-8,-30)),(b,(-14,8,-30))],shL=[(1,(-60,0,20)),(d+8,(-60,0,20)),(d+16,(-80,0,-10))],shR=[(1,(-60,0,-20))],elL=[(1,(-40,0,0))],elR=[(1,(-40,0,0))],mouth=[(1,.3)]+tk(L,'p6')+[(b+8,.3),(d+16,1.),(n,1.)])); sandwich(B.J['hdR'],(0,-.45,-.55),1.05); sparks(70,1,n,(0,0,3),5,size=.6)
    view(n,((-1.6,-5.2,3.1),(.7,0,2.5)),((-1.4,-4.9,3.1),(.7,0,2.5)),42,1.3,end=c-10); view(n,((-.2,-7.4,3.1),(-.3,0,3.0)),((-.2,-10.4,3.5),(-.2,0,3.2)),38,1.7,start=c-10)
leaf_=mat('leaf_',(.05,.16,.03),.8,noise=.4)
# name, function, lines [(id, gap before it in seconds)], tail in seconds
SCRIPT=[('s1',s1,[('a1',.08)],.12),('s2',s2,[('a2',.03)],.12),('s3',s3,[('a3',.03)],.15),('s4',s4,[('a4',.05)],.95),('s5',s5,[('a5',.05)],.1),('s6',s6,[('a6',.05)],.15),('s7',s7,[('a7',.05)],.55),
('s8',s8,[('a8',.1)],.15),('s9',s9,[('a9',.05),('p1',.12)],.15),('s10',s10,[('a10',.05),('p2',.15)],.2),('s11',s11,[('a11',.05)],.45),('s12',s12,[('a12',.05),('s1',.2)],.35),('s13',s13,[('a13',.25),('c1',.35)],.3),('s14',s14,[('a14',.05)],.35),
('s15',s15,[('a15',.05),('c2',.25),('p3',.15)],.15),('s16',s16,[('a16',.05),('c3',.15),('s2',.2)],.25),('s17',s17,[('a17',.05),('p4',.1),('a18',.15)],.25),('s18',s18,[('a19',.25),('p5',.25)],.35),('s19',s19,[('a20',.05)],.2),('s20',s20,[('c4',.1),('s3',.45)],.45),
('s21',s21,[('a21',.05)],.4),('s22',s22,[('a22',.05)],.5),('s23',s23,[('a23',.05)],.2),('s24',s24,[('p6',.1),('s4',.35)],1.2)]
SHOTS=[];AT={};t_=0
for nm,fn_,ls,tail in SCRIPT:
    t=0;L={}
    for i,gap in ls: t+=gap; L[i]=(round(t*24)+1,round((t+DUR[i])*24)+1); AT[i]=t_/24+t; t+=DUR[i]
    n=math.ceil((t+tail)*24); SHOTS.append((nm,t_,n,fn_,L)); t_+=n
TOTAL=t_
if __name__=='__main__':
    E=os.environ; setup(int(E.get('SPP','18')),int(E.get('PCT','100'))); out=E.get('OUT','out'); os.makedirs(out,exist_ok=True); D0={s[0]:s for s in SHOTS}
    if E.get('SHOT'): fr=[D0[q.split('@')[0]][1]+max(1,min(D0[q.split('@')[0]][2],round(float(q.split('@')[1])*D0[q.split('@')[0]][2]))) for q in E['SHOT'].split(',')]
    elif E.get('FR'): fr=[int(x) for x in E['FR'].split(',')]
    else: fr=list(range(int(E.get('K','0'))+1,TOTAL+1,int(E.get('M','1'))))
    if not int(E.get('K','0')): print('TOTAL',TOTAL,round(TOTAL/24,1),'s',flush=True)
    for i,(nm,s0,n,fn_,L) in enumerate(SHOTS):
        want=[f for f in fr if s0<f<=s0+n and not os.path.exists(f'{out}/{f:04d}.jpg')]
        if not want: continue
        reset(300+i); fn_(n,L); S.frame_start=-30; S.frame_end=n+30
        for f in want:
            t=time.time(); g=f-s0; S.frame_set(g); S.camera=[c for a,c in CUTS if a<=g][-1]; p=os.path.abspath(f'{out}/{f:04d}.jpg'); S.render.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',nm,f,round(time.time()-t,1),flush=True)
