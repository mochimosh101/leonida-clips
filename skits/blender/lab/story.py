"""Shared cast, props and runner for Barry's stories. Each shot is a function; its length follows the recorded lines.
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
NOBLUR=set()   # frames where something jumps on purpose: no motion blur, or the jump shows as a see-through double
SHARP=set()    # fast frames that need a shorter shutter, or the people smear
CM=dict  # small alias for camera keys
def view(n,a,b,lens=40,fst=1.6,foc=None,roll=(0,0),start=1,end=None,sh=None):
    """One camera from a=(loc,target) to b, drawn over [start,end]"""
    e_=end or n
    def g(u,f): k=ease((f-start)/max(1,e_-start)*.9+.05); o=shake(f,*sh) if sh else Vector((0,0,0)); return lerp(a[0],b[0],k)+o,lerp(a[1],b[1],k),lens,foc,roll[0]+(roll[1]-roll[0])*k
    cut(n,g,fst,start=start)
SUN=[(1,0)]; DUSK=[(1,.55)]
def day(n,at=(0,0),v=0): night([(1,v),(n,v)],at)
leaf_=mat('leaf_',(.05,.16,.03),.8,noise=.4)
def run(SCRIPT):
    SHOTS=[];t_=0
    for nm,fn_,ls,tail in SCRIPT:
        t=0;L={}
        for i,gap in ls: t+=gap; L[i]=(round(t*24)+1,round((t+DUR[i])*24)+1); t+=DUR[i]
        n=math.ceil((t+tail)*24); SHOTS.append((nm,t_,n,fn_,L)); t_+=n
    TOTAL=t_; E=os.environ; setup(int(E.get('SPP','18')),int(E.get('PCT','100'))); out=E.get('OUT','out'); os.makedirs(out,exist_ok=True); D0={s[0]:s for s in SHOTS}
    if E.get('SHOT'): fr=[D0[q.split('@')[0]][1]+max(1,min(D0[q.split('@')[0]][2],round(float(q.split('@')[1])*D0[q.split('@')[0]][2]))) for q in E['SHOT'].split(',')]
    elif E.get('FR'): fr=[int(x) for x in E['FR'].split(',')]
    elif E.get('STEP'): q=list(range(1,TOTAL+1,int(E['STEP']))); w=int(E.get('OF','16')); k=int(E['K']); fr=q[len(q)*k//w:len(q)*(k+1)//w]     # neighbouring frames share a scene, so each machine builds fewer
    else: fr=list(range(int(E.get('K','0'))+1,TOTAL+1,int(E.get('M','1'))))
    if not int(E.get('K','0')): print('TOTAL',TOTAL,round(TOTAL/24,1),'s',flush=True)
    for i,(nm,s0,n,fn_,L) in enumerate(SHOTS):
        want=[f for f in fr if s0<f<=s0+n and not os.path.exists(f'{out}/{f:04d}.jpg')]
        if not want: continue
        NOBLUR.clear(); SHARP.clear(); reset(300+i); fn_(n,L); S.frame_start=-30; S.frame_end=n+30
        for f in want:
            t=time.time(); g=f-s0; S.frame_set(g); S.camera=[c for a,c in CUTS if a<=g][-1]; p=os.path.abspath(f'{out}/{f:04d}.jpg'); S.render.filepath=p; S.render.use_motion_blur=not any(g in(c0-1,c0) for c0,_ in CUTS if c0>1) and g not in NOBLUR; S.render.use_persistent_data=f!=want[-1]; S.render.motion_blur_shutter=.14 if g in SHARP else float(E.get('SHUT','.45')); bpy.ops.render.render(write_still=True); print('FRAME',nm,f,round(time.time()-t,1),flush=True)
