"""The 10 second rig test: Barry walks in, turns, picks up a present, sits down, opens it and jumps. OLD=1 plays the same thing on the old rig."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from look import *; dress()
import rig2; from rig2 import *
OLD=int(os.environ.get('OLD','0')); N=300
if not OLD: install2()
paper=mat('giftred',(.70,.05,.06),.45,coat=.3); ribb=mat('giftgold',(.95,.72,.16),.35,coat=.4); wallp=mat('wallp',(.12,.23,.22),.85,noise=.15); wains=mat('wains',(.30,.16,.07),.6,bump=('noise',10,.4),noise=.3); springm=mat('springm',(.62,.63,.66),.25,.9); cl1=mat('cl1',(.95,.90,.82),.5); cl2=mat('cl2',(.85,.10,.08),.6); cl3=mat('cl3',(.10,.35,.75),.6)
TX,TY,STX,STY=2.95,1.2,-.75,2.35     # table and stool
SEAT=.86
def room():
    box((40,30,.2),planks,(0,6,-.1),bev=0); box((40,.3,12),wallp,(0,6.6,6),bev=0); box((40,.4,3),wains,(0,6.45,1.5),bev=.02); box((40,.55,.2),wood,(0,6.4,3.05),bev=.05); box((40,.5,.5),wood,(0,6.4,.25),bev=.04)
    for i in range(-6,7): box((.12,.1,2.5),wood,(i*2.2,6.22,1.6),bev=.02)
    for x,z,w_ in((-4.6,6.2,3.4),(4.9,6.2,3.4)):
        box((w_,.8,.18),wood,(x,6.0,z),bev=.04); [box((.14,.5,.5),wood,(x+s*w_*.38,6.15,z-.3),bev=.03) for s in(-1,1)]
        for i in range(5): m_=[red,gold,nG,blueE,cream][(i+int(x)%5)%5]; (lathe([(1e-4,0),(.24,0),(.27,.1),(.27,.55),(.16,.72),(.16,.85),(1e-4,.86)],m_,(x-w_*.38+i*w_*.19,5.95,z+.09),seg=20) if i%2 else box((.42,.42,.62),m_,(x-w_*.38+i*w_*.19,5.95,z+.4),bev=.06))
    b=box((2.6,.2,3.0),win,(0,6.35,6.4),bev=0); [box((.14,.3,3.2),wood,(a,6.25,6.4),bev=.02) for a in(-1.35,0,1.35)]; [box((2.9,.3,.16),wood,(0,6.25,a),bev=.02) for a in(4.85,6.4,7.95)]
    lathe([(1e-4,0),(3.6,0),(3.7,.03),(3.6,.06),(1e-4,.06)],mat('rug',(.38,.08,.07),.95,bump=('knit',20,.6)),(-.6,1.4,0),seg=64); lathe([(2.9,.062),(3.1,.075),(3.3,.062)],mat('rug2',(.75,.55,.25),.95),(-.6,1.4,0),seg=64)
    # table
    box((1.9,2.5,.18),wood,(TX,TY,1.86),bev=.06); [box((.2,.2,1.8),wood,(TX+a*.75,TY+b_*1.05,.9),bev=.03) for a in(-1,1) for b_ in(-1,1)]; pot(TX+.55,TY+.75,3,.5); [setattr(o,'location',o.location) for o in ()]
    # stool
    lathe([(1e-4,SEAT-.16),(.80,SEAT-.16),(.86,SEAT-.08),(.82,SEAT),(1e-4,SEAT)],wood,(STX,STY,0),seg=40); [tube([(STX+.35*a,STY+.35*b_,SEAT-.1),(STX+.62*a,STY+.62*b_,0)],.08,wood) for a in(-1,1) for b_ in(-1,1)]
    S.world=w=bpy.data.worlds.new('W'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.50,.68,1); w.node_tree.nodes['Background'].inputs[1].default_value=.38
    light('AREA',(-6,-6,9),(0,2,2),1500,(1,.80,.56),4); light('AREA',(6.5,-5,5),(0,2,2.5),380,(.60,.74,1),4); light('AREA',(3,5.2,8.5),(0,1.4,3),520,(1,.72,.42),2)
def gift():
    """Box, lid on a hinge, and somebody on a spring inside"""
    e=empty('gift'); [box(sz,paper,l,e,.02,1) for sz,l in(((1.0,.06,.62),(0,-.47,.31)),((1.0,.06,.62),(0,.47,.31)),((.06,1.0,.62),(-.47,0,.31)),((.06,1.0,.62),(.47,0,.31)),((1,1,.05),(0,0,.025)))]; [box((.16,1.03,.63),ribb,(0,0,.31),e,.01,1).__setattr__('scale',(1,1,1)) if 0 else box((.17,.03,.62),ribb,(0,s*.505,.31),e,.005,1) for s in(-1,1)]
    h=empty('lid',(0,.52,.62),e); box((1.12,1.12,.17),paper,(0,-.52,.06),h,.03,2); box((.18,1.14,.19),ribb,(0,-.52,.06),h,.02,1); box((1.14,.18,.19),ribb,(0,-.52,.06),h,.02,1); [tube([(0,-.52,.16),(s*.30,-.52,.42),(s*.42,-.52,.26),(0,-.52,.16)],.06,ribb,h) for s in(-1,1)]
    p=empty('puppet',(0,-.08,.08),e); p.scale=(.82,)*3; sp=empty('sp',p=p); tube([(.20*math.cos(i*.55),.20*math.sin(i*.55),i*.0135) for i in range(75)],.035,springm,sp); hd=empty('ph',(0,0,1.0),p); ball(.36,cl1,(0,0,.28),hd,(1,1,1)); ball(.09,cl2,(0,-.36,.28),hd); [ball(.055,black,(s*.14,-.33,.40),hd,(1,.5,1.3),10) for s in(-1,1)]; [ball(.17,cl2,(s*.36,.05,.36),hd,seg=12) for s in(-1,1)]; lathe([(.26,0),(.14,.3),(1e-4,.62)],cl3,(0,0,.56),hd,seg=20); ball(.08,ribb,(0,0,1.2),hd,seg=10); tube([(-.18,-.31,.20),(0,-.35,.12),(.18,-.31,.20)],.025,cl2,hd)
    [ball(.10,ribb,(.30*math.cos(a),.30*math.sin(a),-.06),hd,seg=8) for a in[i*math.pi/4 for i in range(8)]]; return e,h,p,sp,hd
POP=222
def puppet(h,p,sp,hd):
    for f in range(1,N+1):
        t=f-POP; k=0 if t<0 else 1+ .55*math.exp(-t/11)*math.sin(t*.9+.2)*1.0 if t>2 else [.45,1.0,1.4][t]; key(h,'rotation_euler',(D(-(0 if t<-1 else 84+12*math.exp(-t/7)*math.cos(t*.8)) if t>-1 else 0),0,0),f)
        s=.05+.95*k; key(sp,'scale',(1,1,s),f); key(hd,'location',(.16*math.sin(t*.42)*math.exp(-max(0,t)/34) if t>0 else 0,0,1.0*s-.05),f); key(hd,'rotation_euler',(0,D(20*math.sin(t*.42-.6)*math.exp(-max(0,t)/34)) if t>0 else 0,0),f); q=.001 if t<0 else 1
        for o in(sp,hd): 
            for c in o.children: c.hide_render=t<0; c.keyframe_insert('hide_render',frame=f)
CAMK=[(1,(-.7,-8.3,3.3),(-.7,1.4,2.75),35),(60,(-.1,-8.3,3.3),(-.1,1.4,2.75),35),(150,(-.1,-8.0,3.3),(-.1,1.4,2.7),35),(205,(-.75,-6.8,3.3),(-.75,1.6,2.75),36),(221,(-.75,-6.7,3.3),(-.75,1.6,2.75),36),(227,(-.75,-7.1,3.4),(-.75,1.6,3.05),36),(250,(-.75,-7.1,3.4),(-.75,1.6,3.05),36),(300,(-.75,-6.3,3.3),(-.75,1.6,2.8),36)]
def camera():
    def g(u,f): return tuple(track([(k[0],k[1]) for k in CAMK],f)),tuple(track([(k[0],k[2]) for k in CAMK],f)),track([(k[0],float(k[3])) for k in CAMK],f),None,0
    cut(N,g,5.6)
MOOD=[(1,'happy'),(78,'calm'),(100,'happy'),(188,'smug'),(POP-1,'shock'),(POP+26,'scared'),(POP+42,'laugh')]
GAZE=[(1,(.0,0)),(60,(.2,-.4)),(120,(0,-.5)),(150,(0,0)),(188,(0,-1)),(POP,(0,-.9)),(POP+40,(0,-.5))]
MOUTH=[(1,.2),(POP-2,.2),(POP,1.3),(POP+24,1.2),(POP+32,.3),(POP+42,.3)]+[(POP+46+4*i,1.1 if i%2==0 else .5) for i in range(9)]
def new():
    C=make_barry(); C.watch.scale=(.001,)*3; g,h,p,sp,hd=gift(); g0=Vector((TX-.50,TY,1.95)); g.location=g0; g.rotation_euler=(0,0,D(90))
    act(C,N,mood=MOOD,gaze=GAZE,mouth=MOUTH,blink=[(1,1),(50,1),(52,0),(54,1),(140,1),(142,0),(145,1),(186,1),(188,0),(191,1),(268,1),(270,0),(272,1),(N,1)] and [(1,.2)],hold_=[(1,'relax'),(86,'open'),(100,'grip'),(200,'grip'),(POP+3,'open'),(POP+34,'relax')])
    M=Mo(C,N,(-4.7,.6),90); e1=M.walk(1,[(-1.8,.8),(1.22,TY)],rate=1.25)
    M.turn(122,160,0,(STX,STY-.72)); GP=lambda s_:(lambda f:Vector((g0.x,g0.y+s_*.56,g0.z+.30)))
    M.play('Sitting_Enter',164,172+24,rate=1.,bi=10,bo=0); M.play('Sitting_Idle_Loop',190,N+20,loop=True,bi=10)
    # hold the box in front of the belly after lifting it
    lapc=np.array([STX,STY-1.36,1.55]); P=POP
    def held(k,s_):
        def t(f):
            fi=max(0,min(N,int(f))); y=M.root(f)[1]; q=yawq(y); Q_,P_=M.out[fi]; ch=P_['chest']; qc_=Q_[I['chest']]; a=np.array(GP(s_)(f)); B=ch+qr(qc_,(s_*.56,-1.20,-.52)); u=ease((f-100)/18); p=a+(B-a)*u
            p=p+(lapc+np.array([s_*.56,0,.30])-p)*ease((f-172)/20)                                            # down on the knees with it
            up=ch+qr(qc_,(s_*1.72,-.75,1.25)); up=up+np.array([.035*math.sin(f*2.9),0,.045*math.sin(f*2.3+s_)])*(1 if P+4<f<P+27 else 0); p=p+(up-p)*ease((f-P)/4); kn=P_['kn'+k]*.62+P_['hp'+k]*.38+np.array([s_*.36,-.12,.50]); return p+(kn-p)*ease((f-P-26)/12)
        return t
    def turn(k,s_):
        A=palmq(k,(0,-1,0),(-s_,0,0)); B_=palmq(k,(s_*.35,-.1,1),(0,-1,.1)); K_=palmq(k,(-s_*.25,-1,-.25),(0,0,-1))
        return lambda f:qm(yawq(M.root(f)[1]),slerp(slerp(A,B_,ease((f-P)/5)),K_,ease((f-P-26)/12)))
    [M.nudge('arm'+k,[(1,(15,0,0)),(66,(15,0,0)),(82,(0,0,0))]) for k in'LR']
    M.out=[]; [M.reach(k,[(82,0.),(98,1.),(N,1.)],held(k,s_),turn(k,s_)) for k,s_ in SG.items()]
    M.look([(1,(3,TY,3.9)),(62,(TX-.4,TY,2.7)),(112,None),(120,(-.75,-8,3.2)),(182,lambda f:(STX,STY-3.0,2.0)),(POP,lambda f:(STX,STY-2.6,2.9)),(POP+46,(STX-.3,-8,3.4))])
    # the fright: chest thrown back, arms up, legs kick; then a laugh that shakes the shoulders
    M.nudge('spine',[(1,(-7,0,0)),(80,(-5,0,0)),(98,(10,0,0)),(116,(-8,0,0)),(150,(-5,0,0)),(186,(0,0,0)),(P-6,(9,0,0)),(P,(9,0,0)),(P+4,(-30,0,0)),(P+10,(-23,0,0)),(P+27,(-21,0,0)),(P+37,(4,0,0))]+[(P+46+4*i,((9 if i%2==0 else 2),0,0)) for i in range(8)])
    for k,s_ in SG.items(): M.nudge('clav'+k,[(P,(0,0,0)),(P+4,(0,-s_*14,0)),(P+28,(0,-s_*9,0)),(P+40,(0,0,0))])
    M.hip([(P-10,(0,0,0)),(P-1,(0,0,-.05)),(P+3,(0,.06,.42)),(P+7,(0,.05,0)),(P+10,(0,0,.07)),(P+13,(0,0,0))])
    M.bake(); check(M); rel=M.carry(g,'LR',100,POP); 
    for f,z in((P-1,1.),(P+1,.93),(P+4,1.17),(P+8,1.10),(P+27,1.09),(P+32,.95),(P+36,1.)): key(C.J['root'],'scale',(1/math.sqrt(z),1/math.sqrt(z),z),f)      # stretch, hold, settle
    for s_,e_,_,_b in C.eyes: [key(e_,'scale',(1.2*q,1,1.2*q),f) for f,q in((P-1,1),(P+3,1.34),(P+27,1.28),(P+33,1))]
    puppet(h,p,sp,hd); C.M=M; C.gift=g
    key(C.hat,'location',(0,0,1.33),1); [key(C.hat,'location',(0,0,1.33+0.62*max(0,math.sin(math.pi*min(1,(f-P-2)/15)))),f) for f in range(P+2,P+18)]; return C
if __name__=='__main__':
    E=os.environ; setup(int(E.get('SPP','6')),int(E.get('PCT','50'))); out=E.get('OUT','/tmp/rt'); os.makedirs(out,exist_ok=True); S.render.resolution_x,S.render.resolution_y=1080,960; reset(5); room(); camera(); C=(new() if not OLD else __import__('rigold').old()); S.render.use_motion_blur=bool(int(E.get('BLUR','0'))); S.render.motion_blur_shutter=.3; S.frame_end=N; S.camera=CUTS[0][1]
    if E.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=E['SAVE'])
    fr=[int(x) for x in E['FR'].split(',')] if E.get('FR') else range(int(E.get('K','0'))+1,N+1,int(E.get('M','1')))
    for f in fr:
        if os.path.exists(f'{out}/{f:04d}.jpg'): continue
        S.frame_set(f); S.render.filepath=f'{out}/{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME',f,flush=True)
