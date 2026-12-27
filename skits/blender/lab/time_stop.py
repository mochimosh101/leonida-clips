"""Look test: the time-stop moment built and rendered in Blender Cycles (own models, no downloaded assets).

Run: M=<slices> K=<slice> OUT=<dir> python time_stop.py. Not part of any posting job.
"""
import bpy, math, random, sys, os, time
from mathutils import Vector, Matrix, Euler
R=random.Random(7)
FPS=24; N=360; FZ=130   # freeze frame
A_END=96; B_END=168; D_END=222; C_END=270; E_END=305; BL=288
S=bpy.context.scene
for o in list(S.objects): bpy.data.objects.remove(o)
col=S.collection
# ---------- materials
def mat(name,c,rough=.5,metal=0,emit=0,bump=None,coat=0,sheen=0,noise=0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Sheen Weight'].default_value=sheen
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    if bump or noise:
        tc=nt.nodes.new('ShaderNodeTexCoord')
    if noise:
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; n.inputs['Detail'].default_value=6
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
        r.color_ramp.elements[0].color=(*[x*(1-noise) for x in c],1); r.color_ramp.elements[1].color=(*[min(1,x*(1+noise*.5)) for x in c],1)
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],r.inputs['Fac']); nt.links.new(r.outputs['Color'],b.inputs['Base Color'])
    if bump:
        kind,scale,st=bump; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=.03
        if kind=='knit':
            w=nt.nodes.new('ShaderNodeTexWave'); w.bands_direction='X'; w.inputs['Scale'].default_value=scale; w.inputs['Distortion'].default_value=1.2; w.inputs['Detail Scale'].default_value=4
            w2=nt.nodes.new('ShaderNodeTexWave'); w2.bands_direction='Z'; w2.inputs['Scale'].default_value=scale*1.7
            mx=nt.nodes.new('ShaderNodeMath'); mx.operation='ADD'
            for q in (w,w2): nt.links.new(tc.outputs['Object'],q.inputs['Vector'])
            nt.links.new(w.outputs['Fac'],mx.inputs[0]); nt.links.new(w2.outputs['Fac'],mx.inputs[1]); nt.links.new(mx.outputs[0],bp.inputs['Height'])
        else:
            n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=5
            nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
skin=mat('skin',(.86,.56,.36),.42,coat=.15); lidm=mat('lid',(.7,.42,.26),.45); shirt=mat('shirt',(.85,.82,.76),.85,bump=('knit',9,.5),sheen=.3)
green=mat('green',(.03,.27,.07),.8,bump=('noise',45,.5),sheen=.4); felt=mat('felt',(.03,.33,.08),.9,bump=('noise',60,.6),sheen=.6)
navy=mat('navy',(.03,.05,.16),.8,bump=('noise',50,.4)); leather=mat('leather',(.07,.03,.015),.35,bump=('noise',25,.3))
gold=mat('gold',(1,.62,.18),.22,1); silver=mat('silver',(.75,.8,.9),.2,1); brass=mat('brass',(.85,.5,.16),.3,1)
black=mat('black',(.01,.01,.012),.15,coat=1); white=mat('white',(1,1,1),.3,emit=.6); hair=mat('hair',(.16,.06,.02),.6,bump=('noise',30,.6))
mouthm=mat('mouthm',(.12,.01,.015),.6); red=mat('redm',(.6,.02,.02),.6)
nY=mat('nY',(.95,.62,.04),.35,coat=.3); nB=mat('nB',(.02,.13,.6),.45,coat=.2); nG=mat('nG',(.12,.42,.04),.45,coat=.2)
blueE=mat('blueE',(.02,.09,.75),.18,.3,coat=1)
num=mat('num',(.75,.88,1),.4,emit=3.2); arcM=mat('arc',(.10,.36,1),.4,emit=16); spark=mat('spark',(1,.28,.015),.4,emit=5); coreM=mat('core',(.08,.25,1),.4,emit=2.2)
wood=mat('wood',(.16,.07,.03),.7,bump=('noise',14,.6),noise=.4); plaster=mat('plaster',(.62,.5,.36),.9,bump=('noise',9,.5),noise=.2)
roof=mat('roof',(.2,.06,.04),.8,bump=('noise',10,.7),noise=.4); win=mat('win',(1,.4,.09),.4,emit=2.4); signm=mat('signm',(.03,.2,.07),.6,noise=.3)
# ---------- mesh helpers
def link(o,p=None):
    col.objects.link(o)
    if p: o.parent=p
    return o
def empty(name,loc=(0,0,0),p=None):
    o=bpy.data.objects.new(name,None); o.location=loc; return link(o,p)
_mc={}
def box(size,m,loc=(0,0,0),p=None,bev=.06,seg=3,rot=None):
    k=(size,m.name,bev,seg)
    if k not in _mc:
        import bmesh
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES')
        me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
        for f in me.polygons: f.use_smooth=True
        me.set_sharp_from_angle(angle=math.radians(40)); me.materials.append(m); _mc[k]=me
    o=link(bpy.data.objects.new('box',_mc[k]),p); o.location=loc
    if rot: o.rotation_euler=rot
    return o
def lathe(profile,m,loc=(0,0,0),p=None,seg=64,rot=None,smooth=True):
    vs=[];fs=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in profile: vs.append((r*math.cos(a),r*math.sin(a),z))
    n=len(profile)
    for i in range(seg):
        for j in range(n-1):
            a=i*n+j; b=((i+1)%seg)*n+j; fs.append((a,b,b+1,a+1))
    me=bpy.data.meshes.new('l'); me.from_pydata(vs,[],fs); me.materials.append(m)
    for f in me.polygons: f.use_smooth=smooth
    me.set_sharp_from_angle(angle=math.radians(35))
    o=link(bpy.data.objects.new('lathe',me),p); o.location=loc
    if rot: o.rotation_euler=rot
    return o
def ball(r,m,loc,p=None,scale=(1,1,1),seg=24):
    prof=[(max(1e-4,r*math.sin(math.pi*i/seg)),-r*math.cos(math.pi*i/seg)) for i in range(seg+1)]
    o=lathe(prof,m,loc,p,seg=seg*2); o.scale=scale; return o
def tube(pts,rad,m,p=None,loc=(0,0,0),radii=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=rad; c.bevel_resolution=3
    s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,q in enumerate(pts): s.points[i].co=(*q,1); s.points[i].radius=radii[i] if radii else 1
    c.use_fill_caps=True; c.materials.append(m); o=link(bpy.data.objects.new('tube',c),p); o.location=loc; return o
def text(t,m,size,p=None,loc=(0,0,0),rot=(0,0,0),ext=.05,bev=.01):
    c=bpy.data.curves.new('tx','FONT'); c.body=t; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x='CENTER'; c.align_y='CENTER'
    c.font=FONT; c.materials.append(m); o=link(bpy.data.objects.new('tx',c),p); o.location=loc; o.rotation_euler=rot; return o
FONT=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')
def gear(ro,teeth,m,p,loc,th=.18,ri=.62):
    import bmesh
    bm=bmesh.new(); outer=[];n=teeth*4
    for i in range(n):
        a=2*math.pi*i/n; r=ro if i%4 in(0,1) else ro*.86
        outer.append((r*math.cos(a),r*math.sin(a)))
    inner=[(ro*ri*math.cos(2*math.pi*i/n),ro*ri*math.sin(2*math.pi*i/n)) for i in range(n)]
    V=[[bm.verts.new((x,y,z)) for x,y in ring] for z in(-th/2,th/2) for ring in(outer,inner)]
    for i in range(n):
        j=(i+1)%n
        bm.faces.new((V[0][j],V[0][i],V[1][i],V[1][j])); bm.faces.new((V[2][i],V[2][j],V[3][j],V[3][i]))
        bm.faces.new((V[0][i],V[0][j],V[2][j],V[2][i])); bm.faces.new((V[1][j],V[1][i],V[3][i],V[3][j]))
    me=bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    e=empty('gear',loc,p); link(bpy.data.objects.new('g',me),e)
    for k in range(3): box((ro*1.35,ro*.13,th*.7),m,p=e,bev=.02,seg=1,rot=(0,0,k*math.pi/3))
    lathe([(1e-4,th*.7),(ro*.16,th*.7),(ro*.18,th*.5),(ro*.18,-th*.6),(1e-4,-th*.6)],m,p=e,seg=24)
    return e
# ---------- keys
def key(o,path,v,f,idx=-1):
    setattr(o,path,v); o.keyframe_insert(path,frame=f)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def back(t,s=1.9):
    t=max(0,min(1,t))-1; return t*t*((s+1)*t+s)+1
def track(keys,f,fn=ease):
    if f<=keys[0][0]: return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:
            u=fn((f-a)/(b-a))
            return tuple(p+(q-p)*u for p,q in zip(x,y)) if isinstance(x,tuple) else x+(y-x)*u
    return keys[-1][1]
D=math.radians
# ---------- characters; front = -Y, height ~5.2
def body(name,mt,ms,ml,mskin,p=None,barry=False):
    root=empty(name,p=p); hip=empty('hip',(0,0,2),root); to=empty('torso',(0,0,0),hip)
    box((2,1,2),mt,(0,0,1),to,.09)
    head=empty('head',(0,0,2),to); J=dict(root=root,hip=hip,torso=to,head=head)
    for s,k in((-1,'L'),(1,'R')):   # k: screen side when facing camera; x sign
        sh=empty('sh'+k,(s*1.5,0,1.75),to); el=empty('el'+k,(0,0,-.85),sh)
        box((.96,.96,1.1),ms,(0,0,-.32),sh,.1); box((.94,.94,.7),ms,(0,0,-.2),el,.1)
        hd=empty('hd'+k,(0,0,-.72),el); box((.88,.88,.55),mskin,(0,0,-.1),hd,.16,4)
        hp=empty('hp'+k,(s*.5,0,0),hip); kn=empty('kn'+k,(0,0,-1),hp)
        box((.97,.98,1.15),ml,(0,0,-.45),hp,.08); box((.96,.97,1.0),ml,(0,0,-.47),kn,.08)
        if barry: box((1.0,1.2,.35),leather,(0,-.1,-.84),kn,.1)
        J.update({'sh'+k:sh,'el'+k:el,'hd'+k:hd,'hp'+k:hp,'kn'+k:kn})
    return J
def pose(J,f,P):
    for k,v in P.items():
        J[k].rotation_euler=tuple(D(a) for a in v); J[k].keyframe_insert('rotation_euler',frame=f)
# ---- Barry
B=body('Barry',shirt,shirt,navy,skin,barry=True); H=B['head']
box((1.56,1.4,1.36),skin,(0,0,.74),H,.26,6)
FY=-.70
eyes=[]
for s in(-1,1):
    e=empty('eye',(s*.34,FY-.005,.86),H); ball(.17,black,(0,0,0),e,(.72,.28,1.12)); ball(.055,white,(.045,-.05,.085),e,(1,.5,1)); ball(.028,white,(-.04,-.052,-.08),e,(1,.5,1)); 
    lid=box((.31,.12,.2),lidm,(0,-.0,.15),e,.04,3); br=box((.38,.12,.085),hair,(s*.34,FY-.04,1.17),H,.035,3)
    eyes.append((s,e,lid,br))
ball(.1,skin,(0,FY-.05,.68),H,(1.05,.8,.8))
mus=empty('mus',(0,FY-.07,.50),H)
for s in(-1,1):
    pts=[];rad=[]
    for i in range(15):
        t=i/14; pts.append((s*(.02+.58*t),-.03*math.sin(t*3),.05-.10*math.sin(t*2.6)+.27*max(0,t-.62)**1.3*2.2)); rad.append(max(.06,(math.sin(min(1,t*1.5+.25)*math.pi*.5+max(0,t-.4)*2.2))))
    tube(pts,.105,hair,mus,radii=rad)
mo=empty('mouth',(0,FY-.01,.30),H); ball(.13,mouthm,(0,0,0),mo,(1.3,.3,.75)); ball(.06,red,(0,-.025,-.045),mo,(1.3,.4,.6))
hat=empty('hat',(0,0,1.33),H); hat.rotation_euler=(D(-4),D(3),0)
lathe([(.80,.0),(1.12,.02),(1.17,.07),(1.13,.12),(.86,.09),(.83,.12)],felt,p=hat); lathe([(.845,.09),(.86,.1),(.85,.27),(.83,.28)],gold,p=hat)
lathe([(.83,.1),(.83,.3),(.80,.48),(.70,.66),(.52,.79),(.28,.86),(1e-4,.88)],felt,p=hat)
T=B['torso']
box((1.5,.12,1.35),green,(0,-.53,.72),T,.05); 
for s in(-1,1): box((.2,1.14,.1),green,(s*.6,0,2.0),T,.03); box((.2,.1,.7),green,(s*.6,-.53,1.65),T,.03)
box((.62,.08,.42),green,(0,-.62,.5),T,.03)
for s in(-1,1): box((.2,.08,2.15),green,(0,.52,1.0),T,.03,rot=(0,s*.55,0)); ball(.24,green,(s*.26,.62,.12),T,(1.1,.45,.75),12); box((.14,.06,.7),green,(s*.16,.6,-.3),T,.02,rot=(0,s*-.2,0))
box((2.06,.1,.16),green,(0,.5,.1),T,.03); ball(.1,green,(0,.66,.12),T); box((1.62,.1,.9),green,(0,-.55,-.35),B['hip'],.04)
box((.3,.06,.2),gold,(.42,-.61,1.22),T,.03)
for s in(-1,1): box((.3,.16,.24),red,(s*.17,-.56,1.86),T,.06)
box((.13,.18,.14),red,(0,-.58,1.86),T,.04)
box((1.62,.35,.95),hair,(0,.6,.72),H,.12,4)
for s in(-1,1): box((.12,.5,.6),hair,(s*.78,.3,.85),H,.05,3)
# pocket watch in his hand
def clockface(p,scale,roman=True,mini=False):
    root=empty('clk',p=p); root.scale=(scale,)*3
    parts={}
    rim=empty('rim',p=root); lathe([(1.0,-.1),(1.1,-.12),(1.16,-.04),(1.16,.06),(1.1,.13),(1.0,.1),(1.0,-.1)],silver,p=rim,seg=96); parts['rim']=rim
    enam=empty('en',p=root); lathe([(.72,-.05),(.74,.05),(.985,.05),(.985,-.05),(.72,-.05)],blueE,p=enam,seg=96); lathe([(.69,.04),(.70,.08),(.735,.08),(.735,.04)],gold,p=enam,seg=96); parts['en']=enam
    nums=empty('nums',p=root); parts['nums']=nums
    for i,t in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
        a=math.pi/2-i*math.pi/6
        if not mini or i%3==0: text(t,num,.19,nums,(.86*math.cos(a),.86*math.sin(a),.065),(0,0,a-math.pi/2),.012,.004)
    for i in range(60):
        a=i*math.pi/30
        if not mini: box((.012,.035 if i%5 else .06,.015),num,(.955*math.cos(a),.955*math.sin(a),.06),nums,0,1,(0,0,a-math.pi/2))
    parts['hands']=[]
    for L,w in((.5,.07),(.74,.045)):
        h=empty('h',(0,0,.14),root); box((w,L,.025),gold,(0,L/2-.05,0),h,.008,1); parts['hands'].append(h)
    return root,parts
wa=empty('watch',(0,-.35,-.78),B['hdR']); 
wr,wp=clockface(wa,.42,mini=True); lathe([(1e-4,-.02),(.99,-.02)],blueE,p=wr,seg=48)
lathe([(.05,1.14),(.1,1.17),(.1,1.27),(.05,1.3)],silver,p=wr,seg=20,rot=(D(-90),0,0))
wp['hands'][0].rotation_euler=(0,0,D(-150)); wp['hands'][1].rotation_euler=(0,0,D(4))
# ---- noobs
noobs=[]; HZ=[]
spots=[(-4.4,-7.6),(.3,-9.2),(4.3,-7.6),(-2.4,-11),(3.0,-10.8),(-5.2,-10.6),(.4,-12.6),(5.8,-11),(-3.4,-13.4),(3.6,-14.2),(-6.8,-14),(-.9,-16),(6.6,-15)]
for i,(x,y) in enumerate(spots):
    J=body(f'noob{i}',nB,nY,nG,nY); h=J['head']; box((1.3,1.3,1.22),nY,(0,0,.64),h,.3,6)
    for s in(-1,1): ball(.1,black,(s*.23,-.63,.78),h,(.75,.3,1.3),12)
    m_=empty('m',(0,-.64,.4),h); ball(.16,black,(0,0,0),m_,(1.1,.25,1.0),12)
    noobs.append((J,x,y,R.uniform(0,6.28),R.uniform(.9,1.15),R.choice([0,0,1,1,2]),R.uniform(-.22,.22)))
for i,(J,x,y,ph,sp,kind,yaw) in enumerate(noobs):
    v=.235*sp; 
    if i in(0,1,2): kind=1 if i!=1 else 2
    J['root'].rotation_euler=(0,0,math.pi+yaw)
    for f in range(1,FZ+1):
        w=ph+f*.62*sp; s=math.sin(w); c=math.cos(w)
        # approach so that freeze happens at (x,y)
        yy=y-(FZ-f)*v; z=.28*abs(s)
        lp=ease((f-(FZ-13))/13)*1.0
        P=dict(hip=(-14,4*s,0),torso=(-6,0,14*s),head=(14,0,-10*s),shL=(80+26*s,0,-8),shR=(80-26*s,0,8),elL=(35,0,0),elR=(35,0,0),
               hpL=(52*s,0,0),hpR=(-52*s,0,0),knL=(-max(0,-c)*75-8,0,0),knR=(-max(0,c)*75-8,0,0))
        if kind==1:   # flying leap
            Q=dict(hip=(-26,6,0),torso=(-14,0,-16),head=(34,0,8),shL=(168,0,-16),shR=(120,0,24),elL=(20,0,0),elR=(35,0,0),hpL=(72,0,-6),hpR=(-48,0,4),knL=(-70,0,0),knR=(-42,0,0)); hz=2.3
        elif kind==2: # belly dive, arms out
            Q=dict(hip=(-68,0,8),torso=(-6,0,8),head=(58,0,0),shL=(172,0,-14),shR=(158,0,16),elL=(8,0,0),elR=(12,0,0),hpL=(-14,0,0),hpR=(16,0,0),knL=(-38,0,0),knR=(-70,0,0)); hz=2.0
        else: Q=P;hz=0
        PP={k:tuple(a+(b-a)*lp for a,b in zip(P[k],Q[k])) for k in P}
        PP={k:(-a if False else a,b,c_) for k,(a,b,c_) in PP.items()}
        pose(J,f,{k:(-v_[0] if k in('hip','torso','head') else -v_[0],v_[1],v_[2]) for k,v_ in PP.items()})
        key(J['root'],'location',(x,yy,z+hz*lp),f)
    # weightless micro drift
    b0=J['root'].location.copy()
    HZ.append(b0.z); hold=Vector((b0.x,b0.y+.12,b0.z+.18)); rot=(D(3),D(4),math.pi+yaw+.05)
    key(J['root'],'location',tuple(hold),BL); key(J['root'],'rotation_euler',(0,0,math.pi+yaw),FZ); key(J['root'],'rotation_euler',rot,BL)
    vx,vy,vz=x*.09+R.uniform(-.12,.12),-R.uniform(.75,1.15),R.uniform(.5,.95); sx,sy=R.uniform(.12,.3),R.uniform(-.25,.25)
    for f in range(BL+1,E_END+1):
        g=f-BL; key(J['root'],'location',(hold.x+vx*g,hold.y+vy*g,hold.z+vz*g-.012*g*g),f); key(J['root'],'rotation_euler',(rot[0]+sx*g,rot[1]+sy*g,rot[2]),f)
        w=g*.9+i
        pose(J,f,dict(shL=(-150+40*math.sin(w),0,-30),shR=(-150-40*math.sin(w),0,30),hpL=(50*math.sin(w),0,-10),hpR=(-50*math.sin(w),0,10)))
    if i==0:   # one of them comes back down behind Barry
        for f in range(E_END+1,N+1):
            g=f-(E_END+1); z=22-.085*g*g*1.05; land=16
            if g>=land: z=.6+max(0,.7*math.sin((g-land)*.55)*math.exp(-(g-land)*.25))
            key(J['root'],'location',(-5.4,6.2,max(z,.6)),f); key(J['root'],'rotation_euler',(D(86) if g>=land else D(60+g*1.6),0,D(200)),f)
            pose(J,f,dict(shL=(-165,0,-20),shR=(-165,0,20),hpL=(8,0,-6),hpR=(-6,0,8),head=(20,0,0),hip=(0,0,0),torso=(0,0,0)))
    else: key(J['root'],'location',(0,-200,-50),E_END+1)
# ---- giant clock behind the crowd, facing Barry (+Y)
CC=Vector((0,-33,19.5)); CA=empty('CA',CC); CA.rotation_euler=(D(90),0,D(180))
cr,cp=clockface(CA,13.5); 
lathe([(.10,1.13),(.14,1.15),(.14,1.3),(.10,1.32)],silver,p=cp['rim'],rot=(D(-90),0,0),seg=24); 
loop=[( .16*math.cos(a/16*2*math.pi),1.46+.16*math.sin(a/16*2*math.pi),0) for a in range(17)]; tube(loop,.03,silver,cp['rim'])
gs=[gear(.40,20,gold,cr,(-.2,.16,-.02),.05),gear(.27,14,brass,cr,(.28,.32,.03),.05),gear(.32,16,brass,cr,(.24,-.24,-.03),.05),gear(.20,11,silver,cr,(-.27,-.36,.04),.05),gear(.15,9,gold,cr,(-.02,-.05,.08),.05)]
glow=lathe([(1e-4,-.2),(.72,-.2)],coreM,p=cr,seg=48)
t0=FZ
def scat(o,home,far,rot,a,b,sc=1):
    kick=(R.uniform(-1,1),R.uniform(-.6,1.2),R.uniform(.6,2.2))
    for f in range(t0-1,E_END+1):
        u=back((f-a)/(b-a),1.4) if f>a else 0
        g=max(0,f-BL)/14
        key(o,'location',tuple(h+(q-h)*(1-u)+k*g*1.6 for h,q,k in zip(home,far,kick)),f)
        o.scale=(max(.001,min(1.2,u*1.0+ (0 if u else .001))*(1+.5*min(g,1))*max(0,1-max(0,g-.35)*1.6))*sc,)*3; o.keyframe_insert('scale',frame=f)
        yield f,u
for o,far,r in((cp['rim'],(0,0,1.4),1.6),(cp['en'],(0,0,2.2),-2.4),(cp['nums'],(0,0,3.2),3.0)):
    a=t0+{'rim':0,'en':3,'nums':6}[o.name.split('.')[0]]
    for f,u in scat(o,(0,0,0),far,0,a,a+20): q=max(0,f-BL)*.06; key(o,'rotation_euler',((1-u)*.8+q*r*.5,(1-u)*.5-q*r*.4,(1-u)*r),f)
for i,g in enumerate(gs):
    home=tuple(g.location); far=(home[0]*5+R.uniform(-1,1),home[1]*5+R.uniform(-1,1),R.uniform(1,2.5))
    sp=[1,-1.45,1.25,-2,2.6][i]
    for f,u in scat(g,home,far,0,t0+4+i*2,t0+26+i*2): key(g,'rotation_euler',((1-u)*2,(1-u)*2,sp*.035*(f-t0)+sp*2*(1-u)),f)
for h,sp in zip(cp['hands'],(1,4)):
    for f,u in scat(h,(0,0,.14),(0,0,2),0,t0+12,t0+28):
        g=f-t0; key(h,'rotation_euler',(0,0,-(sp*.9)*(1-math.exp(-g/14))*1.6-.35),f)
for f,u in scat(glow,(0,0,0),(0,0,0),0,t0,t0+12): pass
for o in(cr,): 
    for f,v in((t0-1,True),(t0,False),(BL+15,True)): o.hide_render=v; o.keyframe_insert('hide_render',frame=f)
# ---- lightning between frozen noobs
def bolt(a,b,seed,m=arcM,rad=.035,j=.45):
    r=random.Random(seed); n=17; pts=[]
    for i in range(n+1):
        t=i/n; q=a.lerp(b,t)
        if 0<i<n: q+=Vector((r.uniform(-j,j),r.uniform(-j,j),r.uniform(-j,j)))
        pts.append(tuple(q))
    return tube(pts,rad,m,radii=[.5+.8*r.random() for _ in pts])
centers=[Vector((n_[1],n_[2]+.7,z+3)) for n_,z in zip(noobs,HZ)]
pairs=[(0,3),(3,1),(1,4),(4,2),(3,5),(4,7),(6,4),(6,3),(8,6),(0,1),(1,2),(5,8),(7,9)]
def hold(o,st,life):
    for f,h in((1,True),(st,False),(st+life,True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
for k,(a,b) in enumerate(pairs):
    st=t0+9+k
    while st<BL-2:
        life=R.choice([2,3,4]); hold(bolt(centers[a],centers[b],k*100+st,rad=.045),st,life); st+=life+R.choice([0,1,3,6])
for k in range(8):       # strikes from the clock into the crowd
    st=t0+14+k*3
    while st<BL-2: hold(bolt(CC+Vector((R.uniform(-9,9),2,R.uniform(-9,2))),centers[(k*5+st)%len(centers)],k*999+st,rad=.07,j=1.3),st,3); st+=R.choice([14,19,25])
for k in range(10):      # the second click: bolts burst out of the watch
    a=2*math.pi*k/10; hold(bolt(Vector((1.6,-1.6,5.4)),Vector((1.6+9*math.cos(a),-8,5.4+7*math.sin(a))),7000+k,rad=.06,j=.9),BL-1+k%3,4)
# ---- gold sparks: hang in stopped time
sm=ball(.045,spark,(0,0,-50),seg=5).data
for i in range(300):
    o=link(bpy.data.objects.new('sp',sm)); 
    if i<150: p0=Vector((R.uniform(-7,7),R.uniform(-15,-4),R.uniform(.4,8)))
    else: p0=Vector((R.uniform(-3.2,3.2),R.uniform(-4.5,1.5),R.uniform(1,7.5)))
    c=Vector((0,-9,2)); d=(p0-c)*.75; s=R.uniform(.35,1.1)*(1 if i<150 else .5)
    key(o,'scale',(0,0,0),t0); key(o,'location',tuple(p0-d),t0); key(o,'location',tuple(p0),t0+12); key(o,'scale',(s,)*3,t0+4)
    key(o,'location',tuple(p0+Vector((R.uniform(-.3,.3),R.uniform(-.3,.3),R.uniform(.2,.9)))),BL); key(o,'location',tuple(p0+(p0-Vector((0,2,2))).normalized()*R.uniform(8,16)),BL+16); key(o,'scale',(s,)*3,BL+6); key(o,'scale',(0,0,0),BL+16)
# ---- shockwave ring on ground
sw=lathe([(.9,0),(1.0,.02),(1.02,.05),(1.0,.0)],arcM,(0,0,.06),seg=96)
for f in range(t0-1,t0+16):
    u=(f-t0)/14; key(sw,'scale',(max(.001,30*ease(u)),)*2+(6*max(0,1-u)+.001,),f)
key(sw,'scale',(.001,.001,.001),t0+17); key(sw,'scale',(.001,.001,.001),BL-1)
for f in range(BL,BL+15):
    u=(f-BL)/14; key(sw,'scale',(max(.001,34*ease(u)),)*2+(9*max(0,1-u)+.001,),f)
for f,h in((1,True),(t0,False),(t0+15,True),(BL,False),(BL+15,True)): sw.hide_render=h; sw.keyframe_insert('hide_render',frame=f)
# ---------- set
def cobble():
    m=bpy.data.materials.new('cob'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N_=nt.nodes.new
    tc=N_('ShaderNodeTexCoord'); v=N_('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=1.15; v.inputs['Randomness'].default_value=.55
    vc=N_('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value=1.15; vc.inputs['Randomness'].default_value=.55
    r=N_('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.02; r.color_ramp.elements[1].position=.13
    n=N_('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.45; n.inputs['Detail'].default_value=4
    mx=N_('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.10,.085,.08,1); mx.inputs[7].default_value=(.27,.23,.2,1)
    sep=N_('ShaderNodeSeparateColor'); mul=N_('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=.9
    rr=N_('ShaderNodeMapRange'); rr.inputs[1].default_value=.42; rr.inputs[2].default_value=.6; rr.inputs[3].default_value=.12; rr.inputs[4].default_value=.6
    bp=N_('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.12
    L=nt.links.new
    for q in(v,vc,n): L(tc.outputs['Object'],q.inputs['Vector'])
    L(v.outputs['Distance'],r.inputs[0]); L(vc.outputs['Color'],sep.inputs[0]); L(sep.outputs[0],mx.inputs[0]); L(mx.outputs[2],mul.inputs[6]); L(r.outputs[0],mul.inputs[7]); L(mul.outputs[2],b.inputs['Base Color'])
    L(n.outputs['Fac'],rr.inputs[0]); L(rr.outputs[0],b.inputs['Roughness']); L(r.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return m
g=box((160,160,.2),cobble(),(0,-20,-.1),bev=0)
def house(x,y,rotz,w=9,h=9,d=8,shop=False):
    e=empty('house',(x,y,0)); e.rotation_euler=(0,0,rotz)
    box((w,d,h),plaster,(0,0,h/2),e,.05,1); box((w+.3,d+.3,1.1),wood,(0,0,.55),e,.05,1)
    for i in range(5):
        xx=-w/2+w*i/4; box((.35,.35,h),wood,(xx,-d/2-.05,h/2),e,.05,1)
    for z in(.2,h*.5,h-.15): box((w+.5,.4,.4),wood,(0,-d/2-.08,z),e,.06,1)
    for sx in(-1,1): box((.3,.3,h*.62),wood,(sx*w*.25,-d/2-.06,h*.75),e,.04,1,rot=(0,sx*.6,0))
    rh=5
    me=bpy.data.meshes.new('rf'); W=w/2+.8; Dp=d/2+.9
    me.from_pydata([(-W,-Dp,0),(W,-Dp,0),(W,Dp,0),(-W,Dp,0),(-W,0,rh),(W,0,rh)],[],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)]); me.materials.append(roof); o=link(bpy.data.objects.new('rf',me),e); o.location=(0,0,h)
    for k in range(9):
        t=k/9; box((2*W,.5,.12),roof,(0,-Dp*(1-t),h+rh*t+.12),e,.03,1,rot=(math.atan2(rh,Dp),0,0))
    for i in range(4):
        xx=-w/2+w*(i+.5)/4
        if R.random()<.85: box((w*.15,.15,1.7),win,(xx,-d/2-.02,h*.74),e,.02,1); box((.1,.25,1.7),wood,(xx,-d/2-.06,h*.74),e,0,1); box((w*.15,.25,.1),wood,(xx,-d/2-.06,h*.74),e,0,1)
        if not shop and i in(0,3): box((w*.15,.15,1.7),win,(xx,-d/2-.02,h*.26),e,.02,1); box((.1,.25,1.7),wood,(xx,-d/2-.06,h*.26),e,0,1)
    if shop:
        for sx in(-1,1):
            box((3.6,.15,3),win,(sx*3.2,-d/2-.1,2.5),e,.02,1)
            for q in(-1.2,0,1.2): box((.12,.3,3),wood,(sx*3.2+q,-d/2-.12,2.5),e,0,1)
            for z in(1.9,3.0): box((3.6,.3,.12),wood,(sx*3.2,-d/2-.12,z),e,0,1)
        box((2.2,.3,4.1),wood,(0,-d/2-.1,2.05),e,.05,1); box((1.7,.3,.9),win,(0,-d/2-.16,3.2),e,.02,1)
        box((8,.35,1.5),signm,(0,-d/2-.45,5.5),e,.08,2); text("BARRY'S",gold,1.35,e,(0,-d/2-.68,5.46),(D(90),0,0),.06,.02)
        for i in range(10): box((1,2,.1),(red if i%2 else shirt),(-4.5+i,-d/2-1.05,4.35),e,.03,1,rot=(D(22),0,0))
    else: box((1.7,.3,3.4),wood,(0,-d/2-.1,1.7),e,.05,1)
house(0,17.5,0,11,10,8,True); house(-12.5,15,.35); house(12.5,15,-.35)
for i,y in enumerate((-4,-15,-26)):
    house(-12.8-R.random(),y,D(90),9.5,R.choice([8,10,11])); house(12.8+R.random(),y,D(-90),9.5,R.choice([9,10,11]))
lamps=[]
for x,y in((-8.2,3),(8.2,3),(-9,-9),(9,-9),(-9,-20),(9,-20)):
    lathe([(.35,0),(.35,.3),(.14,.5),(.1,4.8),(.2,5)],leather,(x,y,0),seg=12); ball(.38,win,(x,y,5.5),seg=8); lathe([(.6,5.8),(1e-4,6.4)],leather,(x,y,0),seg=6)
for x,y,s in((-5.2,11.6,1.3),(5.4,11.7,1.2),(6.6,11.2,.9)): box((s,s,s),wood,(x,y,s/2),None,.06,2,rot=(0,0,R.random()))
# ---------- sky
w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); NN=nt.nodes.new; L=nt.links.new
tc=NN('ShaderNodeTexCoord'); sep=NN('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sep.inputs[0])
def ramp(st):
    r=NN('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(st): e.new(.5)
    for q,(p,c) in zip(e,st): q.position=p; q.color=(*c,1)
    return r
day=ramp([(0,(1.,.42,.12)),(.12,(.95,.36,.2)),(.38,(.36,.2,.42)),(.8,(.09,.09,.32))]); L(sep.outputs[2],day.inputs[0])
nit=ramp([(0,(.01,.035,.12)),(.4,(.004,.012,.05)),(1,(.001,.003,.015))]); L(sep.outputs[2],nit.inputs[0])
mp=NN('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,5.5); L(tc.outputs['Generated'],mp.inputs[0])
cn=NN('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=1.9; cn.inputs['Detail'].default_value=9; cn.inputs['Roughness'].default_value=.58; L(mp.outputs[0],cn.inputs['Vector'])
cm=ramp([(.47,(0,0,0)),(.68,(1,1,1))]); L(cn.outputs['Fac'],cm.inputs[0])
def mixc(a,b,fac):
    m=NN('ShaderNodeMix'); m.data_type='RGBA'; L(a,m.inputs[6]); 
    if isinstance(b,tuple): m.inputs[7].default_value=(*b,1)
    else: L(b,m.inputs[7])
    if fac is not None: L(fac,m.inputs[0])
    return m
dc=mixc(day.outputs[0],(1.25,.5,.36),cm.outputs[0]); nc=mixc(nit.outputs[0],(.03,.07,.2),cm.outputs[0])
st=NN('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value=95; L(tc.outputs['Generated'],st.inputs['Vector']); sr=ramp([(.0,(1,1,1)),(.075,(0,0,0))]); L(st.outputs['Distance'],sr.inputs[0])
ad=NN('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=1; L(nc.outputs[2],ad.inputs[6]); L(sr.outputs[0],ad.inputs[7])
sky=mixc(dc.outputs[2],ad.outputs[2],None); bg=NN('ShaderNodeBackground'); L(sky.outputs[2],bg.inputs[0]); out=NN('ShaderNodeOutputWorld'); L(bg.outputs[0],out.inputs[0])
def kv(sock,v,f): sock.default_value=v; sock.keyframe_insert('default_value',frame=f)
for f,v in((1,0),(t0-1,0),(t0+5,1),(BL,1),(BL+10,0)): kv(sky.inputs[0],v,f)
for f,v in((1,.85),(t0-1,.85),(t0+5,1.5),(BL,1.5),(BL+10,.85)): kv(bg.inputs[1],v,f)
# ---------- lights
def light(kind,loc,to,e,c,size=1):
    l=bpy.data.lights.new('l',kind); l.color=c; l.energy=e
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=D(size)
    elif kind=='POINT': l.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return l
def le(l,ks):
    for f,v in ks: l.energy=v; l.keyframe_insert('energy',frame=f)
sun=light('SUN',(-14,-10,9),(0,0,2),5.5,(1,.62,.32),2.5); le(sun,((1,5.5),(t0-1,5.5),(t0+4,.06),(BL,.06),(BL+10,5.5)))
rim=light('AREA',(5,6,8),(0,0,4),500,(1,.45,.3),2.5); le(rim,((1,500),(t0-1,500),(t0+5,420),(BL,420),(BL+10,500)))
rim.color=(1,.5,.3)
ck=light('AREA',(0,-31,17),(0,0,3),0,(.22,.45,1),14); le(ck,((1,0),(t0-1,0),(t0+2,30000),(t0+9,5000),(t0+20,7000),(BL-1,7000),(BL+1,40000),(BL+9,0)))
cb=light('POINT',(0,-36,18),(0,0,0),0,(.2,.4,1),3); le(cb,((1,0),(t0-1,0),(t0+8,9000),(BL,9000),(BL+8,0)))
fk=light('AREA',(-3.2,-5,5.6),(0,0,4),0,(.3,.55,1),2); le(fk,((1,0),(t0-1,0),(t0+6,90),(BL,90),(BL+8,0)))
wk=light('AREA',(3.2,-4.4,4.6),(0,0,4.3),45,(1,.75,.55),2.2); le(wk,((1,45),(t0-1,45),(t0+5,20),(BL,20),(BL+10,45)))
for x in(-3.2,3.2): light('AREA',(x,12,3),(x,4,1.5),120,(1,.6,.25),2.5)
# ---------- Barry acting (extremes on purpose: anticipate, hit, settle)
CLK=122; CL2=284
SH=[(1,(8,0,6)),(48,(8,0,6)),(54,(22,0,4)),(65,(-112,0,16)),(70,(-104,0,13)),(CLK-6,(-104,0,12)),(CLK-2,(-60,0,-20)),(CLK+2,(-122,0,-10)),(CLK+7,(-114,0,-12)),(CL2-7,(-116,0,-13)),(CL2-2,(-92,0,-24)),(CL2+3,(-130,0,-6)),(CL2+9,(-118,0,-10)),(E_END+3,(-114,0,-10)),(E_END+14,(14,0,8)),(N,(8,0,6))]
EL=[(1,(-10,0,0)),(54,(-20,0,0)),(65,(-40,0,0)),(70,(-32,0,0)),(CLK-6,(-32,0,0)),(CLK-2,(-92,0,0)),(CLK+2,(-14,0,0)),(CLK+7,(-24,0,0)),(D_END,(-24,0,0)),(D_END+2,(-46,0,0)),(C_END,(-46,0,0)),(CL2-2,(-90,0,0)),(CL2+3,(-8,0,0)),(CL2+9,(-22,0,0)),(E_END+3,(-30,0,0)),(E_END+14,(-14,0,0)),(N,(-14,0,0))]
SL=[(1,(6,0,-8)),(CLK-2,(16,0,-6)),(CLK+2,(-24,0,-34)),(CLK+9,(8,0,-14)),(CL2-2,(14,0,-6)),(CL2+3,(-30,0,-38)),(CL2+12,(6,0,-12)),(E_END+22,(6,0,-12)),(E_END+29,(-26,0,-4)),(N,(-18,0,-6))]
TO=[(1,(0,0,0)),(20,(0,0,4)),(50,(5,0,-5)),(65,(-3,0,6)),(CLK-2,(9,0,-18)),(CLK+2,(-9,0,14)),(CLK+8,(-3,0,8)),(D_END,(-3,0,8)),(D_END+14,(2,0,-2)),(CL2-2,(10,0,-16)),(CL2+3,(-10,0,14)),(CL2+12,(-2,0,6)),(E_END+16,(0,0,4)),(E_END+18,(4,0,4)),(E_END+22,(0,0,0)),(N,(0,0,0))]
HD=[(1,(4,0,-24)),(24,(4,0,-24)),(32,(8,0,14)),(46,(6,0,14)),(55,(9,4,-4)),(64,(-5,-6,10)),(70,(-2,-5,7)),(CLK-2,(8,0,10)),(CLK+2,(-10,0,-8)),(CLK+9,(-4,4,-4)),(D_END,(-6,0,2)),(D_END+8,(-6,0,2)),(D_END+14,(3,-9,-10)),(D_END+22,(0,-7,-8)),(CL2-2,(8,0,8)),(CL2+3,(-9,0,-6)),(E_END,(-3,0,0)),(E_END+17,(-2,0,0)),(E_END+21,(-2,-5,-30)),(E_END+25,(-2,-5,-30)),(E_END+31,(3,4,2)),(N,(2,4,2))]
LID=[(1,.02),(28,.02),(30,-.14),(33,.02),(56,.02),(59,-.12),(62,.02),(CLK-4,.02),(CLK,.2),(CLK+8,.02),(D_END+1,.03),(D_END+6,.03),(D_END+8,-.16),(D_END+11,.03),(C_END,.01),(E_END+16,.02),(E_END+18,.12),(E_END+26,.02),(N,.01)]
BRL=[(1,0.),(54,-.02),(62,0.),(N,0.)]; BRR=[(1,0.),(56,0.),(63,.13),(70,.11),(D_END+9,.02),(D_END+15,.17),(D_END+20,.14),(C_END,.14),(E_END+20,.02),(E_END+27,.15),(N,.13)]
def talk(a,b,n): return [(a-1,.2)]+[(a+(b-a)*(i+.5)/n,(1.15 if i%2==0 else .45)) for i in range(n)]+[(b,.2)]
MO=[(1,.2)]+talk(66,90,7)+talk(D_END+13,D_END+29,5)+talk(E_END+25,E_END+43,4)+[(N,.2)]
fn=lambda t:back(t,1.3)
for f in range(1,N+1):
    br=math.sin(f*.13)
    pose(B,f,dict(shR=track(SH,f,fn),elR=track(EL,f,fn),shL=track(SL,f,fn),elL=(-14,0,0),torso=tuple(a+b for a,b in zip(track(TO,f,fn),(br*.8,0,0))),head=track(HD,f,fn),
      hdR=(-20,0,0),hpL=(0,-3,0),hpR=(0,3,0)))
    for (s,e,lid,b),brk in zip(eyes,(BRL,BRR)):
        z=track(LID,f); key(lid,'location',(0,-.0,.125+z*.9),f)
        q=track(brk,f,fn); key(b,'location',(s*.34,FY-.04,1.15+q),f); key(b,'rotation_euler',(0,D(s*(-7 if q<.05 else 9)),0),f)
    key(mo,'scale',(1,1,track(MO,f)),f)
    key(mus,'rotation_euler',(0,D(3*track(MO,f)-2),0),f)
    # watch always turned to be read: hold upright facing -Y (toward camera/clock)
bpy.context.view_layer.update()
# watch orientation: world-aligned via constraint
tgt=empty('wt'); tgt.rotation_euler=(D(90),0,0)
c=wa.constraints.new('COPY_ROTATION'); c.target=tgt
# ---------- cameras
def cam(name): 
    cd=bpy.data.cameras.new(name); o=link(bpy.data.objects.new(name,cd)); cd.dof.use_dof=True; return o
def shoot(o,f,loc,to,lens,focus,fst,roll=0):
    o.location=loc; o.rotation_euler=((Vector(to)-Vector(loc)).to_track_quat('-Z','Y')@Euler((0,0,D(roll))).to_quaternion()).to_euler()
    o.data.lens=lens; o.data.dof.focus_distance=focus; o.data.dof.aperture_fstop=fst
    for p in('location','rotation_euler'): o.keyframe_insert(p,frame=f)
    for p in('lens','dof.focus_distance'): o.data.keyframe_insert(p,frame=f)
ca,cb_,cc,cdd,ce,cf=(cam(q) for q in 'ABCDEF')
def shake(f,a0,amp):
    g=f-a0; 
    if g<0: return Vector((0,0,0))
    k=amp*math.exp(-g/5); return Vector((k*math.sin(g*2.9),0,k*math.cos(g*3.7)))
def lerp(a,b,u): return Vector(a).lerp(Vector(b),u)
for f in range(1,A_END+2):
    u=f/A_END; k=ease((f-50)/14); L_=lerp((-2.6,-10.2,3.4),(-1.0,-8.0,4.4),ease(u)); T_=lerp((.1,0,3.9),(.5,0,4.7),ease(u)); shoot(ca,f,L_,T_,52,(L_-Vector((0,-.6,4.8))).length,.8,roll=-2+3*u)
for f in range(A_END,B_END+2):
    th=track([(A_END,.62),(FZ,.42),(FZ+18,-.12),(B_END,-.40)],f); rr=track([(A_END,9.6),(FZ,8.8),(FZ+14,10.6),(B_END,10.2)],f)
    L_=Vector((rr*math.sin(th),rr*math.cos(th)-1.0,track([(A_END,1.7),(FZ,1.6),(B_END,1.1)],f)))+shake(f,FZ,.28)
    T_=Vector((0,-8,track([(A_END,3.6),(FZ,3.9),(FZ+16,9.4),(B_END,9.8)],f))); shoot(cb_,f,L_,T_,track([(A_END,27.),(FZ,27.),(FZ+16,21.),(B_END,21.)],f),(L_-Vector((0,-7,3))).length,2.0,roll=track([(A_END,3.),(FZ,3.),(FZ+3,-4.),(B_END,0.)],f))
for f in range(B_END,D_END+2):
    u=ease((f-B_END)/(D_END-B_END)); L_=lerp((-1.6,-2.9,2.4),(-.9,-2.6,7.0),u); T_=lerp((-4.0,-7.6,5.4),(.4,-20,9.5),u); shoot(cdd,f,L_,T_,25,track([(B_END,4.8),(D_END,9.)],f),1.6,roll=-5+9*u)
for f in range(D_END,C_END+2):
    u=(f-D_END)/(C_END-D_END); L_=lerp((-2.4,-9.4,3.2),(-1.2,-7.4,4.0),ease(u)); T_=lerp((.35,0,4.5),(.4,0,4.7),u); shoot(cc,f,L_,T_,50,(L_-Vector((0,-.6,4.7))).length,.8,roll=2-3*u)
for f in range(C_END,E_END+2):
    th=track([(C_END,-.42),(E_END,-.62)],f); rr=track([(C_END,8.6),(BL,8.0),(BL+8,10.4),(E_END,10.8)],f)
    L_=Vector((rr*math.sin(th),rr*math.cos(th)-1,1.5))+shake(f,BL,.45); T_=Vector((0,-8,track([(C_END,6.2),(BL,6.4),(E_END,8.6)],f))); shoot(ce,f,L_,T_,22,(L_-Vector((0,-3,3))).length,2.4,roll=track([(C_END,-3.),(BL,-3.),(BL+3,5.),(E_END,1.)],f))
for f in range(E_END,N+1):
    u=(f-E_END)/(N-E_END); L_=lerp((1.4,-10.4,3.9),(1.0,-9.0,4.2),ease(u))+shake(f,E_END+17,.10); T_=lerp((-1.5,0,3.9),(-1.4,0,4.05),u); shoot(cf,f,L_,T_,40,(L_-Vector((0,-.6,4.7))).length,2.2,roll=-1)
for f,c in((1,ca),(A_END+1,cb_),(B_END+1,cdd),(D_END+1,cc),(C_END+1,ce),(E_END+1,cf)): mk=S.timeline_markers.new(c.name,frame=f); mk.camera=c
S.camera=ca
# shot C: bring one frozen noob beside him so frame has depth is already given by spots; hide nothing
S.frame_start=1;S.frame_end=N;S.render.fps=FPS
# ---------- render
r=S.render; r.engine='CYCLES'; cy=S.cycles; cy.device='CPU'
r.resolution_x,r.resolution_y=720,1280; r.resolution_percentage=int(os.environ.get('PCT','100'))
cy.samples=int(os.environ.get('SPP','20')); cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.use_denoising=True
cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.volume_bounces=0; cy.sample_clamp_indirect=4; cy.caustics_reflective=False
r.use_motion_blur=True; r.motion_blur_shutter=.45; r.use_persistent_data=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.25
r.image_settings.file_format='JPEG'; r.image_settings.quality=95
out=os.environ.get('OUT','out'); os.makedirs(out,exist_ok=True)
fr=[int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else range(int(os.environ.get('K','0'))+1,N+1,int(os.environ.get('M','1')))
for f in fr:
    p=f'{out}/{f:04d}.jpg'
    if os.path.exists(p) and not os.environ.get('FR'): continue
    t=time.time(); S.frame_set(f); 
    for mk in S.timeline_markers:
        if mk.frame<=f: S.camera=mk.camera
    r.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t,1),flush=True)
