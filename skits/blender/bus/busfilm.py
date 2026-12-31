"""'Same time tomorrow': a musical short. Barry waves at the last bus every night. The sung words are the bus's lit sign."""
import os,sys,re,inspect; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from crumbs import *
import crumbs as _cr, look as _lk, rig2
from rig2 import *
rig2.install2()
# ---- the passenger: same build as the other townspeople, yellow coat, red scarf
coat=mat('coatY',(.72,.36,.035),.85,bump=('knit',26,.35)); coat2=mat('coatY2',(.50,.22,.02),.85,bump=('knit',26,.35)); aub=mat('aub',(.23,.055,.02),.5,bump=('noise',26,.5)); scarfR=mat('scarfR',(.62,.03,.03),.9,bump=('knit',18,.6)); boots=mat('bootsk',(.10,.05,.03),.6)
def wt_skirt(v): t=ss(2.05,1.0,v.z)*.85; r=ss(-.5,.5,v.x); w=ss(2.05,3.15,v.z); return dict(hip=1-t-w,hpR=t*r,hpL=t*(1-r),torso=w)
def trim(J,m,z0=1.5):
    """No trousers under the skirt, so nothing can poke through it"""
    for o in list(J['root'].children):
        if o.type=='MESH' and o.data.materials and o.data.materials[0]==m:
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>z0],context='VERTS'); bm.to_mesh(o.data); bm.free()
def atroot(J,o,fn): bpy.context.view_layer.update(); o.matrix_world=J['root'].matrix_world.copy(); return skin(o,J,fn)
def june(n,x=0,y=0,yaw=0,sit=False,seat=False,**T):
    C=_lk._man('june',coat,coat,boots,pskin,x,y,yaw,.97); C.done=1; J=C.J; h=J['head']; t=J['torso']
    for i,(o,sc) in enumerate(C.eyes): s=-1 if i==0 else 1; o.location.x=s*.28; o.location.z=.79; ball(.036,white,(.030,-.088,.042),o,(1.2,1.6,.8),8); ball(.018,white,(-.03,-.09,-.045),o,(1.2,1.6,.8),6); C.eyes[i]=(o,(1.35,.34,1.9)); tube([(s*.02,-.06,.13),(s*.12,-.05,.10),(s*.19,-.02,.03)],.014,black,o)
    face(C,pskin,aub); [ball(.12,blush2,(s*.49,-.635,.50),h,(1.1,.12,.6),10) for s in(-1,1)]; softbox((.16,.12,.14),pskin,(0,-.67,.62),h,.055,None,cuts=5); [fibre(m) for m in(coat,coat2)]
    crop(h,aub,12,'swept'); [clump(h,aub,(x_,.45,1.3),(x_*1.35,1.05,.6),(x_*1.2,.72,-.35-.08*(i%2)),.2) for i,x_ in enumerate((-.62,-.38,-.14,.1,.34,.6))]; [clump(h,aub,(s*.62,-.2,1.35),(s*.98,-.42,.7),(s*.80,-.50,-.05),.15) for s in(-1,1)]
    atroot(J,tube_([(.98,0,.02,1.04,.80,4.2),(1.02,0,.02,1.06,.82,4.2),(1.35,0,.01,1.04,.82,4.0),(1.7,0,0,1.0,.74,4.2),(2.0,0,0,.94,.61,4.6),(2.25,0,0,.90,.525,5),(2.32,0,0,.885,.51,5)],coat,48,lambda z,a:.03*ss(2.0,1.0,z)*math.sin(9*a)),wt_skirt) if not seat else 0; atroot(J,tube_([(2.06,0,0,.93,.56,5),(2.09,0,0,.945,.575,5),(2.21,0,0,.945,.575,5),(2.24,0,0,.93,.56,5)],coat2,48),wt_torso); [ball(.075,brass,(.0,-.56,1.45-.40*q),t,(1,.5,1),10) for q in range(3)]
    tube([(-.62,-.42,2.02),(0,-.66,1.92),(.62,-.42,2.02),(.70,.35,2.08),(0,.60,2.10),(-.70,.35,2.08),(-.62,-.42,2.02)],.24,scarfR,t); sheet(.42,1.15,scarfR,(.36,-.70,1.90),t,2,.1,cols=8,rows=10)
    if sit: T={**dict(hpL=[(1,(-84,0,0))],hpR=[(1,(-84,0,0))],knL=[(1,(84,0,0))],knR=[(1,(84,0,0))]),**T}
    if not seat: trim(J,boots)
    else:                                                              # nothing of her may hang out under the bus
        trim(J,boots,-9)
        for o in list(J['root'].children)+list(J['ftL'].children)+list(J['ftR'].children):
            if o.type=='MESH' and (o.parent!=J['root'] or max((v.co.z for v in o.data.vertices),default=9)<1.2): o.hide_render=True
    C.softlid=1; act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
# ---- movement on the new skeleton
def mo(C,n,x,y,yaw,**k): C.J['root'].scale=(1,)*3; return Mo(C,n,(x,y),yaw,**{**dict(idle='Stand',rate=1.5),**k})
_rch=Mo._reach
def _reach_(s,*a):
    if len(a)==1: [a[0](f) for f in range(s.n+1)]
    else: _rch(s,*a)
Mo._reach=_reach_
def hi(M,k,a,z,lift=.75,out=.55,amp=23,per=15,din=13,dout=18,fwd=.22,lean=5,pal=(0,-1,.05)):
    """Waves with hand k from frame a to z: the elbow stays up, the forearm swings, the hand follows a moment later, the body rocks along"""
    g=SG[k]; wt=[(a-din,0.),(a,1.),(z,1.),(z+dout,0.)] if a>1 else [(1,1.),(z,1.),(z+dout,0.)]
    ph=lambda f:2*math.pi*(f-a)/per; A_=lambda f:amp*(.8+.2*math.sin(f*.11+a))
    def rot0(f): th=D(6+A_(f)*math.sin(ph(f))+.62*A_(f)*math.sin(ph(f)-1.0)); return palmq(k,(g*math.sin(th),-.10,math.cos(th)),pal)
    def rot(f): return qm(yawq(M.root(f)[1]),rot0(f))
    def arm(f):
        Q,P=M.out[f]; w=track(wt,f)
        if w<=.001: return
        Y=yawq(M.root(f)[1]); th=D(6+A_(f)*math.sin(ph(f))); u_=lambda v:np.array(v,float)/np.linalg.norm(v); R_=lambda v:qr(Y,u_(v)); ua,fa,ha=I['ua'+k],I['fa'+k],I['ha'+k]
        for i,m,t,l in((ua,R_((g*.80,-.55,-.20)),R_((g*out,-fwd,lift)),L1),(fa,R_((g*.30,-.62,.72)),R_((g*math.sin(th),-.14,math.cos(th))),L2)):
            c=Q[i]; d=qr(c,(g,0,0)); q1=qm(between(d,m),c); q2=qm(between(m,t),q1); Q[i]=slerp(slerp(c,q1,w),slerp(q1,q2,w),w)
        Q[ha]=slerp(slerp(Q[ha],Q[fa],w),rot(f),w); M._refk(f)
    M.R.append((arm,)); q=[(max(1,a-din-7),0),(max(2,a-din+3),-.4),(max(3,a+3),1.)]; q=[(1,1.)] if a<=1 else q
    M.nudge('spine',[(f,(-3*v,-g*lean*v,0)) for f,v in q]+[(f,(-3,-g*(lean+(2.2 if i%2 else -2.2)),(1.6 if i%2 else -1.6))) for i,f in enumerate(range(max(5,a+9),z-3,max(4,per//2)))]+[(z,(-2,-g*lean,0)),(z+dout,(0,0,0))]); M.nudge('clav'+k,[(f,(0,-g*13*max(0,v),0)) for f,v in q]+[(z,(0,-g*13,0)),(z+dout,(0,0,0))]); return M
def rock(M,n,a=.05,per=46,ph=0): M.hip([(f,(a*math.sin(2*math.pi*(f/per)+ph),0,-.02*abs(math.sin(2*math.pi*(f/per)+ph)))) for f in range(1,n+7,6)]); return M
def hop(M,f,h=.42):
    """A small jump of joy: knees bend, up, land soft"""
    M.hip([(f-8,(0,0,0)),(f-2,(0,0,-.26)),(f+4,(0,0,h*.3)),(f+9,(0,0,-.22)),(f+16,(0,0,0))])
def done(M): M.bake(); check(M) if os.environ.get('CHK') else None; return M
# ---- the bus. Its long side with the sign looks to -y; it drives along x
busR=mat('busR',(.42,.028,.022),.28,coat=.9,noise=.12); busC=mat('busC',(.62,.50,.33),.35,coat=.7); chrome=mat('chrome',(.55,.56,.60),.22,1); rub=mat('rub',(.012,.012,.014),.85); inb=mat('inb',(.55,.36,.18),.8); seatm=mat('seatm',(.09,.20,.13),.9,bump=('knit',22,.4)); signb=mat('signb',(.006,.006,.008),.95); headl=em('headl',(1,.86,.62),16); taill=em('taill',(1,.03,.01),6)
gl=bpy.data.materials.new('busglass'); gl.use_nodes=True; _g=gl.node_tree; _g.nodes.clear(); _t=_g.nodes.new('ShaderNodeBsdfTransparent'); _t.inputs[0].default_value=(.93,.97,1,1); _q=_g.nodes.new('ShaderNodeBsdfGlossy'); _q.inputs[1].default_value=.03; _x=_g.nodes.new('ShaderNodeMixShader'); _x.inputs[0].default_value=0; _o=_g.nodes.new('ShaderNodeOutputMaterial'); _g.links.new(_t.outputs[0],_x.inputs[1]); _g.links.new(_q.outputs[0],_x.inputs[2]); _g.links.new(_x.outputs[0],_o.inputs[0])
amber=em('amber',(1,.42,.05),4.2)
SANS='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def word(t,m,size,p,loc,rot=(D(90),0,0),ext=.04,wmax=None):
    o=text(t,m,size,p,loc,rot,ext,.0); o.data.font=bpy.data.fonts.load(SANS,check_existing=True); o.data.space_character=1.06
    if wmax:
        bpy.context.view_layer.update(); w=o.dimensions.x
        if w>wmax: o.scale=(wmax/w,)*3
    return o
def only(objs,spans,n):
    """Each word is lit only during its own frames, with a tiny swell"""
    for o,(a,b) in zip(objs,spans):
        s=o.scale[0]
        for f,h in((1,not(a<=1<=b)),(a,False),(b+1,True)):
            if f<=n+1: o.hide_render=h; o.keyframe_insert('hide_render',frame=max(1,f))
        for f,k in((a,.90),(a+3,1.05),(a+7,1)): key(o,'scale',(s*k,)*3,f)
def bus(n,xs,y=3.4,words=(),wm=8.2,sway=True,light_=1.0,clear=None,driver=True):
    """xs: [(frame,x)] of the middle of the bus. words: [(text,from,to)]"""
    e=empty('bus',(0,y,0)); b=empty('busb',(0,0,0),e); L_=15.4; W=4.2; q=lambda sz,m,l,bev=.05,rot=None,sg=2: box(sz,m,l,b,bev,sg,rot)
    q((L_,W,2.3),busR,(0,0,2.05),.28,None,4); q((L_+.05,W+.05,.16),chrome,(0,0,3.05),.05); q((L_+.03,W+.03,.34),busC,(0,0,1.75),.06); q((L_-.1,W-.1,.25),rub,(0,0,.86),.05)
    q((L_,W,.30),busR,(0,0,6.30),.12,None,3); q((L_-.1,W-.1,.55),busC,(0,0,6.62),.26,None,5)
    n_=4; pw=(L_-2.0)/n_
    for s in(-1,1):
        for i in range(n_+1): q((.24,.16,3.2),busR,(-L_/2+.95+i*pw,s*(W/2-.10),4.72),.05)
        q((.62,.18,3.2),busR,(-L_/2+.33,s*(W/2-.12),4.72),.07); q((.62,.18,3.2),busR,(L_/2-.33,s*(W/2-.12),4.72),.07)
        q((L_-1.6,.03,2.95),gl,(0,s*(W/2-.12),4.70),0,None,1)
    for sx in(-1,1):
        q((.05,W-.9,2.5),gl,(sx*(L_/2-.10),0,4.75),0,None,1); [q((.3,.34,3.2),busR,(sx*(L_/2-.16),s*(W/2-.17),4.72),.09) for s in(-1,1)]
    for s in(-1,1):
        lathe([(1e-4,0),(.34,0),(.40,.08),(.36,.16),(1e-4,.16)],headl,(L_/2-.04,s*1.45,1.95),b,seg=24,rot=(0,D(90),0)); lathe([(.36,-.02),(.47,.06),(.42,.18),(.38,.10)],chrome,(L_/2-.04,s*1.45,1.95),b,seg=24,rot=(0,D(90),0)); q((.10,.5,.26),taill,(-L_/2-.02,s*1.5,2.2),.04)
        for wx in(-4.9,4.9):
            w=empty('wh',(wx,s*(W/2-.28),.98),b); w.rotation_euler=(D(90),0,0); r=empty('whr',(0,0,0),w); lathe([(1e-4,-.22),(.62,-.22),(.66,-.30),(.90,-.30),(.98,-.2),(.98,.2),(.90,.30),(.66,.30),(.62,.22),(1e-4,.22)],rub,(0,0,0),r,seg=36); [lathe([(1e-4,-.27),(.50,-.25),(.60,-.20),(.60,.20),(.50,.25),(1e-4,.27)],chrome,(0,0,0),r,seg=24)]; [box((.12,.12,.60),rub,(.36*math.cos(a),.36*math.sin(a),0),r,.03,1) for a in[k*math.pi/3 for k in range(6)]]
            lathe([(1.12,-.10),(1.22,-.06),(1.22,.06),(1.12,.10)],chrome,(wx,s*(W/2+.02),.98),b,seg=40,rot=(D(90),0,0)) if 0 else None
            for f,x in xs: key(r,'rotation_euler',(0,0,x/.98),f)
    q((L_-.5,W-.5,.12),inb,(0,0,3.0),0,None,1); q((L_-.6,.08,1.2),inb,(0,W/2-.35,3.5),0,None,1)      # inside
    for i in range(6):
        x=-5.6+i*1.95
        if clear is not None and abs(x-clear)<1.45: continue
        for yy in(-1.05,1.15): q((.95,1.5,.28),seatm,(x,yy,3.55),.10); q((.26,1.5,1.35),seatm,(x-.50,yy,4.15),.11,(0,D(-6),0))
    [tube([(x,-.05,3.0),(x,-.05,6.2)],.05,brass,b) for x in(-4.6,-.7,3.2)]; tube([(-6.6,-.45,5.95),(6.6,-.45,5.95)],.05,brass,b)
    [q((1.5,.42,.07),glowp,(x,0,6.10),.02) for x in(-5,-2.5,0,2.5,5)]
    for x in(-4.6,0,4.6):
        l=light('AREA',(x,0,6.0),(x,0,0),170*light_,(1,.70,.38),1.6); o=[o for o in S.objects if o.type=='LIGHT' and o.data==l][0]; o.parent=b
    for sx in(-1,1):
        l=light('SPOT',(0,0,0),(1,0,0),1500*light_,(1,.82,.55),.2); l.spot_size=D(52); l.spot_blend=.8; o=[o for o in S.objects if o.type=='LIGHT' and o.data==l][0]; o.parent=b; o.location=(L_/2+.2,sx*1.45,1.95); o.rotation_euler=(0,D(-90+9),0)
    # the sign on the roof
    q((9.9,.40,2.05),signb,(0,-1.30,7.95),.10,None,3); [q((10.1,.46,.13),brass,(0,-1.30,z),.04) for z in(6.95,8.95)]; [q((.13,.46,2.1),brass,(s*5.0,-1.30,7.95),.04) for s in(-1,1)]; [q((.18,.18,.5),chrome,(s*3.6,-1.30,6.8),.03) for s in(-1,1)]
    [ball(.075,glowp,(-4.8+i*.40,-1.53,z),b,(1,1,1),8) for i in range(25) for z in(6.96,8.94)]
    ws=[word(t,amber,1.75,b,(-.9 if wm<7 else 0,-1.53,7.92),wmax=wm) for t,_,_ in words]; only(ws,[(p,r) for _,p,r in words],n)
    if words:
        l=light('AREA',(0,0,0),(0,-1,0),0,(1,.52,.14),6); o=[o for o in S.objects if o.type=='LIGHT' and o.data==l][0]; o.parent=b; o.location=(0,-1.8,7.9); o.rotation_euler=(D(-60),0,0); l.shape='RECTANGLE'; l.size=8; l.size_y=1.5; le(l,[k for _,p,r in words for k in((max(1,p-1),0),(p,520),(r,520),(r+1,0))])
    if driver: D_=guy('tom',n,0,0,90,False,hpL=[(1,(-84,0,0))],hpR=[(1,(-84,0,0))],knL=[(1,(70,0,0))],knR=[(1,(70,0,0))],shL=[(1,(-70,0,-6))],shR=[(1,(-70,0,6))]); D_.J['root'].parent=empty('cab',(5.75,-.6,.85),b); q((.95,1.5,.28),seatm,(5.6,-.6,2.6),.10)
    for f,x in xs: key(e,'location',(x,y,0),f)
    if sway: [key(b,'location',(0,0,.022*math.sin(f*1.3)+.03*math.sin(f*.31)),f) for f in range(1,n+1,2)]
    return e,b
def ride(f0,x0,fs,x1,f1,x2,n):
    """Rolls in, slows to x1 at fs, holds until f1, pulls away. Every frame keyed, so nothing jerks"""
    out=[]
    for f in range(1,n+1):
        if f<fs: u=max(0,(f-f0)/(fs-f0)); x=x0+(x1-x0)*(1-(1-u)**2.2)
        elif f<f1: x=x1
        else: u=(f-f1)/max(1,n-f1); x=x1+(x2-x1)*u**2.1
        out.append((f,x))
    return out
def town(n,ev=-.34):
    F=night_town(n,(0,0),rain_=False,ev=ev); return F
def stop(x,y):
    """The bus stop: a post with a round plate, and a bench"""
    lathe([(.30,0),(.32,.10),(.12,.22),(.09,.3),(.09,7.0)],brass,(x,y,0),seg=16); lathe([(1e-4,-.05),(.78,-.05),(.84,0),(.78,.05),(1e-4,.05)],busR,(x,y-.02,7.3),seg=40,rot=(D(90),0,0)); word('BUS',cream,.60,None,(x,y-.09,7.3))
PALM_=(0,0,90)
def wag(a,b,base,amp=16,per=9): return [(f,(0,base+(amp if (i%2) else -amp),0)) for i,f in enumerate(range(a,b,per))]
def rider(b,n,x,wave=((1,9999),),look_=None,**T):
    """She stands at the window of the bus and waves"""
    C=june(n,0,0,0,seat=True,**A(dict(mood=[(1,'joy')],mouth=[(1,.7)],hold_=dict(R=[(1,'open')],L=[(1,'relax')])),T)); l=light('AREA',(0,0,0),(0,1,0),70,(1,.80,.58),1.2); o=[o for o in S.objects if o.type=='LIGHT' and o.data==l][0]; o.parent=b; o.location=(x-.5,-3.6,5.6); o.rotation_euler=(D(84),0,0)
    h=empty('seat',(x,-1.18,.62),b); r=C.J['root']; M=rock(mo(C,n,0,0,0),n,.05,40); r.parent=h
    for a,z in wave: hi(M,'R',a,min(z,n+9),lift=.30,out=.92,fwd=.30,amp=20,per=14)
    M.look(look_ or [(1,(1.2,-7,2.6))]); done(M); return C

# ---- timing: the song decides. times.json holds every sung word group in seconds
TM=json.load(open(os.path.join(HERE,'times.json'))); LN=TM['lines']; fr_=lambda t:round(t*24)
def words(i,j,t0,n):
    """Word groups i..j as (text, first, last frame) inside a shot that starts at t0; each stays until the next one starts"""
    o=[]
    for k in range(i,j+1): a=max(1,fr_(LN[k][1]-t0)-1); b=fr_(LN[k+1][1]-t0)-2 if k<j else n; o.append((LN[k][0],a,max(a+4,min(b,n))))
    if o[0][1]<=6: o[0]=(o[0][0],1,o[0][2])
    return o
T0=lambda i:LN[i][1]
CUT=[0,T0(6)-.25,T0(7)-.12,T0(8)-.18,T0(9)-.12,T0(10)-.12,T0(10)+(T0(11)-T0(10))*.50,T0(11)-.12,T0(13)-.22,T0(15)-.12,T0(16)+(T0(17)-T0(16))*.47,T0(17)-.12,T0(19)-.12,TM['end']]
CUT=[fr_(t)/24 for t in CUT]
MIX=dict(shL=[(1,(6,0,-8))])
def barry_(n,x,y,yaw,**T): B=bar(n,x,y,yaw,**A(dict(hold_=dict(R=[(1,'open')],L=[(1,'relax')])),T)); return B,rock(mo(B,n,x,y,yaw),n,.07,44,1)
def a1(n,L):                                                           # the bus comes, they wave, it goes
    w=words(0,5,0,n); g1=w[2][1]; g2=w[3][1]; go_=w[4][1]+6; F=town(n); stop(5.0,-.9); X_=ride(-10,-20,max(20,w[0][1]+14),0,go_,17,n); bx=lambda f:track(X_,f); e,b=bus(n,X_,3.4,w,clear=-1.72); rider(b,n,-1.95,[(g1,n)],[(1,(3.6,-6.4,3.4))])
    B,M=barry_(n,1.7,-3.0,166); hi(M,'R',g2,go_+34,lift=1.0,out=.42); M.look([(1,lambda f:(bx(f)-2,3.4,4.6))]); M.turn(go_+10,go_+26,126); done(M); rim(1.7,-3.0,5,.9,.35)
    vw(n,((-1.2,-13.6,3.6),(-.8,3,5.2)),((-.6,-11.6,3.9),(.6,3,5.3)),27,3.4,push=.6)
def every(n,i,kind,cam_):
    """One of the many nights: the same stop, other weather"""
    t0=CUT[i-5]; w=words(i,i,t0,n); snowy=kind=='snow'; F=night_town(n,(0,0),rain_=kind=='rain',ev=-.34); stop(5.0,-.9); e,b=bus(n,[(f,-.25+.012*f) for f in range(1,n+1)],3.4,w,wm=6.0 if kind=='rain' else 8.2,clear=-1.72); R_=rider(b,n,-1.95,[(1,n)],[(1,(3.6,-6.0,3.2))],mood=[(1,'joy' if kind in('snow','blossom') else 'happy')])
    B,M=barry_(n,1.75,-2.4,160,hold_=dict(R=[(1,'open')],L=[(1,'grip' if kind=='rain' else 'relax')])); hi(M,'R',1,n+20,lift=1.0,out=.42,per=(15,13,14,12)[i-6]); M.look([(1,(-1.7,2.2,4.6))]); h=B.J['hdL']; rim(1.75,-2.4,5,1.0,.4)
    if snowy:
        snowfall(n,(0,0),1100,(24,24,14),.10); box((60,9,.10),snowm,(0,-4.4,.03),None,.04,1); q=_scarf(B); [ball(1,snowm,(-7+i*1.9,1.0-.2*(i%2),7.0-6.95),None,(1.2,.6,.35),10) for i in range(9)]
        o=box((9.9,.6,.16),snowm,(0,-1.30,9.06),b,.07,3)
    if kind=='rain':
        u=empty('um',(0,0,0)); UP_=lambda f:np.array([1.75,-2.4,0])+qr(yawq(160),(-.98,-.75,3.05+.03*math.sin(f*.3))); M.reach('L',[(1,1.)],UP_,qm(yawq(160),palmq('L',(.35,-1,.1),(1,.25,0))))
        for f in range(1,n+1): key(u,'location',tuple(UP_(f)),f); key(u,'rotation_euler',(D(5+1.5*math.sin(f*.17)),D(12+1.5*math.sin(f*.23)),0),f)
        tube([(0,0,-1.0),(0,0,3.9)],.06,wood,u); lathe([(2.5,2.9),(2.2,3.4),(1.5,3.75),(.7,3.95),(1e-4,4.0)],_umb(),(0,0,0),u,seg=8,smooth=False)
    done(M)
    if kind=='blossom': petals(n)
    if kind=='autumn': petals(n,(lambda k:LEAFC[k%3]),1.6)
    vw(n,*cam_,29,3.0,push=.1)
LEAFC=[mat('lfa%d'%i,c,.7) for i,c in enumerate(((.62,.17,.02),(.70,.36,.03),(.38,.07,.02)))]; PET=mat('pet',(.95,.55,.66),.6,sheen=.3)
_u=[None]
def _umb():
    if not _u[0]: _u[0]=mat('umb',(.03,.10,.05),.4,coat=.4)
    return _u[0]
def _scarf(B): t=B.J['torso']; tube([(-.62,-.42,2.02),(0,-.70,1.92),(.62,-.42,2.02),(.70,.40,2.08),(0,.66,2.10),(-.70,.40,2.08),(-.62,-.42,2.02)],.25,quilt,t); sheet(.5,1.3,quilt,(-.36,.74,1.95),t,2,.1,cols=8,rows=10).rotation_euler=(0,0,D(180)); return t
def petals(n,m=None,s=1.0,k=170):
    r_=random.Random(8); me={}
    for i in range(k):
        mm=m(i) if m else PET
        if mm.name not in me: q=bpy.data.meshes.new('pt'); q.from_pydata([(0,-.10,0),(.07,0,.02),(0,.11,0),(-.07,0,.02)],[],[(0,1,2,3)]); q.materials.append(mm); me[mm.name]=q
        o=link(bpy.data.objects.new('pt',me[mm.name])); x,y,z=r_.uniform(-9,9),r_.uniform(-7,2),r_.uniform(.3,11); v=r_.uniform(.03,.06); ph=r_.uniform(0,6); o.scale=(s*r_.uniform(.8,1.5),)*3
        for f in range(1,n+2,2): key(o,'location',(x-f*.035+.35*math.sin(f*.09+ph),y+.2*math.cos(f*.08+ph),max(.03,z-v*f)),f); key(o,'rotation_euler',(f*.13+ph,f*.09,f*.05+ph),f)
CAMS=[((-1.0+.1*i,-12.4+.35*i,3.8+.05*i),(-.15+.05*i,3,5.2)) for i in range(5)]
def b1(n,L): every(n,6,'rain',(CAMS[0],CAMS[1]))
def b2(n,L): every(n,7,'autumn',(CAMS[1],CAMS[2]))
def b3(n,L): every(n,8,'snow',(CAMS[2],CAMS[3]))
def b4(n,L): every(n,9,'blossom',(CAMS[3],CAMS[4]))
def c1(n,L):                                                           # tonight the bus comes empty
    t0=CUT[5]; w=words(10,10,t0,n); F=town(n,-.46); stop(5.0,-.9); g=20; X_=ride(-22,-19,g,0,n+50,0,n); e,b=bus(n,X_,3.4,w,light_=.55); B,M=barry_(n,1.7,-3.0,166); hi(M,'R',max(12,g-6),n+20,lift=1.0,out=.42)
    M.look([(1,lambda f:(track(X_,f)-2,3.4,4.6)),(g+12,(-4.5,3.4,4.4)),(g+26,(4.6,3.4,4.4))]); done(M); rim(1.7,-3.0,5,1.0,.2)
    vw(n,((-.9,-12.4,3.7),(-.4,3,5.2)),((-.5,-10.6,4.0),(.0,3,5.3)),28,3.0,push=.4)
def c2(n,L):                                                           # his face: the smile goes, the hand sinks
    F=town(n,-.40); B,M=barry_(n,0,-3.0,0,mood=[(1,'happy'),(max(4,n//4),'sad')],gaze=[(1,(-.5,.2)),(int(n*.3),(.5,.2)),(int(n*.62),(0,-.8))],mouth=[(1,.5),(n//3,.2)],blink=[(1,.02),(int(n*.5),.02),(int(n*.5)+3,-.16),(int(n*.5)+7,.02)],hold_=dict(R=[(1,'open'),(int(n*.5),'open'),(n,'relax')],L=[(1,'relax')]))
    hi(M,'R',1,int(n*.38),lift=.55,out=.80,amp=15,per=20,dout=n-int(n*.38)+14); j=int(n*.45); M.nudge('spine',[(1,(0,0,0)),(j,(1,0,0)),(n+6,(12,0,0))]); M.nudge('head',[(1,(0,0,-10)),(int(n*.3),(0,0,9)),(int(n*.6),(4,0,4)),(n+4,(13,0,0))]); [M.nudge('clav'+q,[(j,(0,0,0)),(n+4,(8,SG[q]*6,0))]) for q in'LR']; done(M)
    light('AREA',(-4,-9,6),(0,-3,4.6),520,(.42,.60,1),2.4); light('AREA',(4.5,-7,4.8),(0,-3,4.4),420,(1,.55,.22),2.0)
    vw(n,((.35,-9.6,4.7),(0,-3,4.75)),((.2,-9.0,4.75),(0,-3,4.65)),37,1.8,push=.3)
def d1(n,L):                                                           # nobody waved
    t0=CUT[7]; w=words(11,12,t0,n); F=town(n,-.46); stop(5.0,-.9); e,b=bus(n,[(1,0),(n,0)],3.4,w,light_=.55); B,M=barry_(n,1.7,-3.0,166,hold_=[(1,'relax')]); M.nudge('spine',[(1,(8,0,0)),(n,(16,0,0))]); M.nudge('head',[(1,(6,0,0)),(w[1][1],(8,0,0)),(w[1][1]+12,(20,0,0))]); M.hip([(1,(0,0,-.04)),(n,(0,0,-.10))]); [M.nudge('clav'+k,[(1,(6,SG[k]*5,0)),(n,(11,SG[k]*8,0))]) for k in'LR']; done(M); rim(1.7,-3.0,5,1.0,.2)
    vw(n,((-.5,-10.4,4.2),(.1,3,5.3)),((-.3,-9.5,4.3),(.3,3,5.4)),28,3.0,push=.3)
def bulbs(txt,x,y,z,size,g,n,p=None,wmax=9.6):
    """Big letters on the roofs, made of light. g: frame they come on"""
    m=bpy.data.materials.get('bigw') or em('bigw',(1,.46,.08),4.0); o=word(txt,m,size,p,(x,y,z),ext=.22,wmax=wmax); o.data.bevel_depth=.03; q=word(txt,hoop,size,p,(x,y+.34,z),ext=.10,wmax=wmax); q.data.bevel_depth=.10; s=o.scale[0]
    for f,h in((1,g>1),(g,False)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    if g>1: o.hide_render=True; o.keyframe_insert('hide_render',frame=g-1)
    for f,k in((g,.86),(g+3,1.07),(g+8,1)): key(o,'scale',(s*k,)*3,f)
    l=light('AREA',(x,y-1.6,z),(x,y-9,z-7),0,(1,.56,.20),7); le(l,[(max(1,g-1),0),(g+2,2400),(g+9,1500)]); return o
def shopdoor(F,n,g=1,e=1500): swing(F[2],[(1,104)]); glowroom(F[2],[(1,e)]); return F
def c3(n,L):                                                           # the bus pulls away: she is standing in his door
    t0=CUT[8]; w=words(13,14,t0,n); F=town(n,-.36); shopdoor(F,n); stop(5.0,-.9); go=int(n*.62); e,b=bus(n,ride(-90,0,-40,0,1,24,go)+[(f,30) for f in range(go+1,n+1)],3.4,(),light_=.6); C=june(n,0,8.3,0,hold_=dict(R=[(1,'open')],L=[(1,'relax')]),mood=[(1,'joy')],mouth=[(1,.8)]); J_=rock(mo(C,n,0,8.3,0),n,.08,30); hi(J_,'R',1,n+20,lift=1.0,out=.45,per=13,amp=26); J_.look([(1,(1.6,-3,4.4))]); done(J_); l_=light('AREA',(-2.5,2,7),(0,8.3,4),0,(1,.80,.58),2.5); le(l_,[(1,0),(int(go*.72),0),(go,420)])
    g_=w[1][1]+14; B,M=barry_(n,2.3,-3.0,150); M.nudge('spine',[(1,(12,0,0)),(12,(12,0,0)),(20,(-7,0,0)),(32,(-2,0,0))]); M.look([(1,None),(9,(0,8.3,4.6))]); M.turn(18,32,172,(2.05,-2.5)); hi(M,'R',g_,n+30,lift=1.0,out=.42); done(M); rim(2.3,-3.0,5,.9,.5)
    bulbs(w[0][0],0,9.0,18.4,3.0,w[0][1]+3,n,wmax=9.4); bulbs(w[1][0],0,9.0,15.6,3.0,w[1][1],n,wmax=9.4); frame_(0,9.6,17.0)
    vw(n,((-.4,-10.0,4.0),(.2,6,5.2)),((-.1,-14.5,4.6),(.1,8,9.4)),27,3.6,push=.8,foc=None)
def frame_(x,y,z): [box((.22,.22,7.0),hoop,(x+s*3.9,y+.4,z-1.4),None,.03,1) for s in(-1,1)]; [box((10,.18,.18),hoop,(x,y+.4,z+k),None,.03,1) for k in(-2.9,-.05,2.9)]
def c4(n,L):                                                           # the hand he knows
    t0=CUT[9]; w=words(15,16,t0,n); F=town(n,-.32); shopdoor(F,n,1,900); C=june(n,0,8.0,0,hold_=dict(R=[(1,'open')],L=[(1,'relax')]),mood=[(1,'happy'),(n//2,'joy')],mouth=[(1,.5),(n//2,.9)],blink=[(1,1),(n//2-4,1),(n//2-1,0),(n//2+3,1)]); M=rock(mo(C,n,0,8.0,0),n,.06,48); hi(M,'R',1,n+20,lift=.30,out=.92,fwd=.30,amp=20,per=15); M.nudge('head',[(1,(0,5,0)),(n//2,(-2,-6,0)),(n,(0,4,0))]); done(M); light('AREA',(-3.2,1.5,6.4),(0,8,4.6),360,(1,.82,.62),2.2); light('AREA',(3.4,2.0,6),(0,8,4.6),150,(.45,.62,1),2.0)
    for (t,a,z_) in w: o=word(t,amber,1.10,None,(0,9.18,8.45),wmax=5.9); o.hide_render=True; only([o],[(a,z_)],n)
    [bpy.data.objects.remove(o) for o in list(F[2].e.children) if o.type=='FONT' and "BARRY" in o.data.body]
    vw(n,((.8,-2.2,5.2),(-.05,8,6.1)),((.4,-1.2,5.2),(-.05,8,6.1)),29,2.4,push=.3)
def d2(n,L):                                                           # he cannot believe it; then he can
    k=int(n*.36); F=town(n,-.36); B,M=barry_(n,0,-3.0,-6,mood=[(1,'shock'),(k,'joy')],gaze=[(1,(-.1,.1))],mouth=[(1,.9),(k-3,.6),(k+3,1.1)],blink=[(1,.02),(k-7,.02),(k-4,-.16),(k-1,.02)],hold_=[(1,'open')])
    M.nudge('spine',[(1,(-5,0,0)),(k-6,(-7,0,0)),(k,(6,0,0)),(k+8,(-3,0,0))]); M.nudge('head',[(1,(-2,-4,0)),(k-6,(-3,-6,0)),(k,(6,0,0)),(k+8,(-3,5,0)),(n,(-2,-4,0))]); [M.nudge('clav'+q,[(1,(0,-SG[q]*9,0)),(k-3,(0,-SG[q]*9,0)),(k+4,(0,0,0))]) for q in'LR']; hop(M,k+4,.5); hi(M,'R',k+7,n+20,lift=.55,out=.85,amp=20,per=13); done(M)
    light('AREA',(-4,-9,6),(0,-3,4.6),420,(.50,.66,1),2.4); l=light('AREA',(3.5,-8,4.8),(0,-3,4.4),0,(1,.66,.34),2.4); le(l,[(1,330),(k,430),(k+8,600)])
    vw(n,((.35,-10.3,4.7),(0,-3,4.8)),((-.1,-9.6,4.7),(0,-3,4.8)),36,1.8,push=.3)
def c5(n,L):                                                           # the whole town lights up and waves
    t0=CUT[11]; w=words(17,18,t0,n); light('AREA',(0,-25,60),(0,18,0),9000,(.32,.48,1),30); F=town(n,-.36); shopdoor(F,n,1,1600); bulbs(w[0][0],0,9.0,18.4,3.0,1,n,wmax=9.4); bulbs(w[1][0],0,9.0,15.6,3.0,w[1][1],n,wmax=9.4); frame_(0,9.6,17.0); h_=w[1][1]; C=june(n,-1.75,5.4,0,hold_=dict(R=[(1,'open')],L=[(1,'relax')]),mood=[(1,'joy')],mouth=[(1,1.0)]); M=rock(mo(C,n,-1.75,5.4,-8),n,.07,34); hi(M,'R',1,n+20,lift=1.0,out=.45,per=13,amp=25); M.look([(1,(0,-12,5)),(h_+10,(1.75,2.6,4.6))]); hop(M,h_); done(M); B,M=barry_(n,1.75,5.3,8,mood=[(1,'joy')],mouth=[(1,1.0)],hold_=[(1,'open')]); hi(M,'L',1,n+20,lift=1.0,out=.45,per=14,amp=25); hi(M,'R',h_+2,n+20,lift=1.0,out=.45,per=14,lean=0); M.look([(1,(0,-12,5)),(h_+22,(-1.75,2.6,4.6))]); hop(M,h_+3); done(M)
    light('AREA',(-3,-7,8),(0,5.5,4),900,(1,.80,.60),5)
    XE=(-4.6,4.6,-7.2,7.2); XS=(-8.4,8.4,-12.2,12.2); [remat(o_,win) for o_ in S.objects if o_.type=='MESH' and o_.data.materials and o_.data.materials[0]==navy and o_.parent and o_.parent.name.startswith('front')]; sk_=win.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; [kv(sk_,v_,f_) for f_,v_ in((1,.9),(10,.9),(26,2.0))]
    for i,(q,x) in enumerate((('teacher',X(1)),('tom',X(3)),('zed',X(0)),('baker',X(4)))): f0=4+i*5; swing(F[(1,3,0,4)[i]],[(1,0),(f0,0),(f0+8,112),(f0+13,104)]); glowroom(F[(1,3,0,4)[i]],[(1,0),(f0,60),(f0+6,1500)]); G=guy(q,n,XS[i],7.6,0,False,mood=[(1,'joy')],mouth=[(1,1.1)],hold_=[(1,'open')]); M=mo(G,n,XS[i],7.6,-math.copysign(80,x)); e_=M.walk((1,5,10,16)[i],[(XE[i],6.6+.5*(i>1))],rate=1.45); M.turn(e_,e_+10,-math.copysign(9,XE[i])); hi(M,'LR'[i%2],e_-4,n+20,lift=1.0,out=.45,per=13+i%3); M.look([(1,None),(e_-6,(0,-12,5))]); hop(M,e_+22+5*i,.35); done(M)
    [firework((x*1.05,30+i*3,z+6),f,i,14,70,i+3,n) for i,(x,z,f) in enumerate(((-9,28,w[1][1]),(9,31,w[1][1]+6),(-3,37,w[1][1]+14),(13,25,w[1][1]+20),(-13,34,w[1][1]+26),(4,33,w[1][1]+38),(-7,30,w[1][1]+48),(11,35,w[1][1]+56)))]
    vw(n,((.2,-9.5,3.4),(0,8,9.8)),((0,-15.5,5.6),(0,9,10.2)),24,5,push=.6,roll=(-1.5,1.0),foc=None)
def c6(n,L):                                                           # one step apart, still waving
    t0=CUT[12]; w=words(19,20,t0,n); k=int(n*.60); F=town(n,-.32); shopdoor(F,n,1,1300); OP=[(1,'open')]; MZ=lambda f:4.35+.03*math.sin(f*.12)
    C=june(n,-4.90,5.2,90,hold_=dict(L=[(1,'relax')],R=OP),mood=[(1,'joy'),(k+6,'happy')],mouth=[(1,.8),(k,.2)]); M=mo(C,n,-4.90,5.2,90); e_=M.walk(-10,[(-1.64,5.2)],rate=1.0); hi(M,'R',1,k-6,lift=.35,out=.60,fwd=.75,amp=18,per=14,pal=(-.95,-.6,0)); M.reach('R',[(k-10,0.),(k+8,1.)],lambda f:(-.20,5.6,MZ(f)),palmq('R',(.12,-.05,1),(1,-.75,0))); M.turn(e_-2,e_+12,58); M.look([(1,(1.5,5.0,4.7)),(e_,(1.5,3.6,4.8))]); M.nudge('head',[(k,(0,0,0)),(k+12,(0,-7,0))]); done(M)
    B,M=barry_(n,4.85,5.2,-90,hold_=dict(R=[(1,'relax')],L=OP),mood=[(1,'joy'),(k+8,'shy')],mouth=[(1,.8),(k,.2)]); e_=M.walk(-8,[(1.64,5.2)],rate=1.0); hi(M,'L',1,k-4,lift=.35,out=.60,fwd=.75,amp=18,per=15,pal=(.95,-.6,0)); M.reach('L',[(k-7,0.),(k+9,1.)],lambda f:(.20,5.6,MZ(f)),palmq('L',(-.12,-.05,1),(-1,-.75,0))); M.turn(e_-2,e_+12,-58); M.look([(1,(-1.5,5.0,4.7)),(e_,(-1.5,3.6,4.7))]); M.nudge('head',[(k+4,(0,0,0)),(k+16,(5,6,0))]); done(M)
    for (t,a,z_) in w: o=word(t,amber,1.10,None,(0,9.18,8.45),wmax=5.9); o.hide_render=True; only([o],[(a,z_)],n)
    [bpy.data.objects.remove(o) for o in list(F[2].e.children) if o.type=='FONT' and "BARRY" in o.data.body]; light('AREA',(0,-4,6.5),(0,5.2,4.4),420,(1,.80,.60),2.6); light('AREA',(-5,2,6),(-1.7,5.2,4.4),200,(.42,.60,1),2)
    snowfall(n,(0,0),700,(20,20,14),.05) if 0 else petals(n,None,1.0,150); vw(n,((.3,-6.6,4.6),(0,6,5.5)),((-.1,-5.2,4.7),(0,6,5.6)),29,2.6,push=.4)
FN=[a1,b1,b2,b3,b4,c1,c2,d1,c3,c4,d2,c5,c6]
SCRIPT=[(f.__name__,f,[],CUT[i+1]-CUT[i]-1e-6) for i,f in enumerate(FN)]
if __name__=='__main__': run(SCRIPT)
