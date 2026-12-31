"""Shared pieces for Barry's Blender stories: materials, characters, town, sky, lights, effects and cameras."""
import bpy, math, random, sys, os, time
from mathutils import Vector, Matrix, Euler
R=random.Random(7)
FPS=24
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
whair=mat('whair',HAIRW:=(.86,.85,.84),.7,bump=('noise',30,.6)); pink=mat('pink',(.85,.07,.28),.75,bump=('noise',45,.4),sheen=.4); pskin=mat('pskin',(.93,.62,.42),.42,coat=.15)
sock=mat('sock',(.9,.88,.92),.8); phair=mat('phair',(.45,.13,.03),.55,bump=('noise',25,.6)); bow=mat('bow',(1,.75,.08),.5); blush=mat('blush',(.95,.35,.3),.6)
dust=mat('dust',(.55,.42,.33),1); bread=mat('bread',(.62,.3,.08),.75,bump=('noise',12,.6),noise=.3); goldE=mat('goldE',(1,.36,.03),.4,emit=4.5)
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
import os
FONT=bpy.data.fonts.load(next(p for p in(os.environ.get('BL_FONT',''),'/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',r'C:\Windows\Fonts\timesbd.ttf') if p and os.path.exists(p)))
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
class Char: pass
FY=-.70
def make_barry():
    B=body('Barry',shirt,shirt,navy,skin,barry=True); H=B['head']
    box((1.56,1.4,1.36),skin,(0,0,.74),H,.26,6)
    FY=-.70
    eyes=[]
    for s in(-1,1):
        e=empty('eye',(s*.34,FY-.005,.84),H); e.scale=(1.2,1,1.2); ball(.17,black,(0,0,0),e,(.72,.28,1.12)); ball(.055,white,(.045,-.05,.085),e,(1,.5,1)); ball(.028,white,(-.04,-.052,-.08),e,(1,.5,1)); 
        lp=empty('lp',p=e); lp.scale=(.80,.62,1.18); lid=lathe([(.19*math.sin(math.pi*i/24),.19*math.cos(math.pi*i/24)) for i in range(13)],lidm,p=lp,seg=32); br=box((.38,.12,.085),hair,(s*.34,FY-.04,1.17),H,.035,3)
        eyes.append((s,e,lid,br))
    ball(.1,skin,(0,FY-.05,.68),H,(1.05,.8,.8))
    mus=empty('mus',(0,FY-.07,.50),H)
    for s in(-1,1):
        pts=[];rad=[]
        for i in range(15):
            t=i/14; pts.append((s*(.02+.58*t),-.03*math.sin(t*3),.05-.10*math.sin(t*2.6)+.27*max(0,t-.62)**1.3*2.2)); rad.append(max(.06,(math.sin(min(1,t*1.5+.25)*math.pi*.5+max(0,t-.4)*2.2))))
        tube(pts,.105,hair,mus,radii=rad)
    mo=empty('mouth',(0,FY-.01,.28),H); ball(.13,mouthm,(0,0,0),mo,(1.55,.3,.9)); box((.24,.05,.05),white,(0,-.03,.068),mo,.02,2); ball(.06,red,(0,-.025,-.045),mo,(1.3,.4,.6))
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
    C=Char(); C.J=B; C.eyes=eyes; C.mus=mus; C.mouth=mo; C.hat=hat; C.kind='barry'
    C.beard=empty('beard',(0,FY-.02,.24),H)
    for i in range(11):
        t=(i-5)/5; ln=1-.35*t*t
        tube([(t*.5,.02+.1*t*t,.1),(t*.47,-.1+.1*t*t,-.25*ln),(t*.34,-.13+.08*t*t,-.6*ln),(t*.16,-.08,-1.0*ln)],.13,hair,C.beard,radii=[.7,1.1,.95,.15])
    C.beard.scale=(.001,)*3
    wa=empty('watch',(0,-.35,-.78),B['hdR']); 
    wr,wp=clockface(wa,.42,mini=True); lathe([(1e-4,-.02),(.99,-.02)],blueE,p=wr,seg=48)
    lathe([(.05,1.14),(.1,1.17),(.1,1.27),(.05,1.3)],silver,p=wr,seg=20,rot=(D(-90),0,0))
    wp['hands'][0].rotation_euler=(0,0,D(-150)); wp['hands'][1].rotation_euler=(0,0,D(4))
    C.tgt=empty('wt'); C.tgt.rotation_euler=(D(90),0,0); c=wa.constraints.new('COPY_ROTATION'); c.target=C.tgt
    C.watch=wa; C.hands=wp['hands']; return C
def bolt(a,b,seed,m=arcM,rad=.035,j=.45):
    r=random.Random(seed); n=17; pts=[]
    for i in range(n+1):
        t=i/n; q=a.lerp(b,t)
        if 0<i<n: q+=Vector((r.uniform(-j,j),r.uniform(-j,j),r.uniform(-j,j)))
        pts.append(tuple(q))
    return tube(pts,rad,m,radii=[.5+.8*r.random() for _ in pts])
def hold(o,st,life):
    for f,h in((1,True),(st,False),(st+life,True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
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
def light(kind,loc,to,e,c,size=1):
    l=bpy.data.lights.new('l',kind); l.color=c; l.energy=e
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=D(size)
    elif kind=='POINT': l.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return l
def le(l,ks):
    for f,v in ks: l.energy=v; l.keyframe_insert('energy',frame=f)
# ---------- cameras
def cam(name): 
    cd=bpy.data.cameras.new(name); o=link(bpy.data.objects.new(name,cd)); cd.dof.use_dof=True; return o
def shoot(o,f,loc,to,lens,focus,fst,roll=0):
    o.location=loc; o.rotation_euler=((Vector(to)-Vector(loc)).to_track_quat('-Z','Y')@Euler((0,0,D(roll))).to_quaternion()).to_euler('XYZ',o.rotation_euler.copy())     # stay on the same turn, or passing south smears the whole frame
    o.data.lens=lens; o.data.dof.focus_distance=focus; o.data.dof.aperture_fstop=fst
    for p in('location','rotation_euler'): o.keyframe_insert(p,frame=f)
    for p in('lens','dof.focus_distance'): o.data.keyframe_insert(p,frame=f)
ca,cb_,cc,cdd,ce,cf=(cam(q) for q in 'ABCDEF')
def shake(f,a0,amp):
    g=f-a0; 
    if g<0: return Vector((0,0,0))
    k=amp*math.exp(-g/5); return Vector((k*math.sin(g*2.9),0,k*math.cos(g*3.7)))
def lerp(a,b,u): return Vector(a).lerp(Vector(b),u)
def make_sky():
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
    return sky,bg
# ---------- set, sky, light rig (rebuilt for every shot)
COB=[None]
def town():
    COB[0]=COB[0] or cobble(); box((160,160,.2),COB[0],(0,-20,-.1),bev=0)
    house(0,17.5,0,11,10,8,True); house(-12.5,15,.35); house(12.5,15,-.35)
    for y in (-4,-15,-26):
        house(-13.3,y,D(90),9.5,R.choice([8,10,11])); house(13.3,y,D(-90),9.5,R.choice([9,10,11]))
    house(-9,-38,D(180),11,9); house(9.5,-38,D(180),11,11)
    for x,y in((-8.2,3),(8.2,3),(-9,-9),(9,-9),(-9,-20),(9,-20)):
        lathe([(.35,0),(.35,.3),(.14,.5),(.1,4.8),(.2,5)],leather,(x,y,0),seg=12); ball(.38,win,(x,y,5.5),seg=8); lathe([(.6,5.8),(1e-4,6.4)],leather,(x,y,0),seg=6)
    for x,y,s in((-5.2,11.6,1.3),(5.4,11.7,1.2),(6.6,11.2,.9)): box((s,s,s),wood,(x,y,s/2),None,.06,2,rot=(0,0,R.random()))
def kv(sock,v,f): sock.default_value=v; sock.keyframe_insert('default_value',frame=f)
def night(ks,barry_at=(0,0),gold_ks=None):
    """ks: [(frame, 0 day .. 1 stopped time)]. Sky, sun and the blue clock light follow it."""
    sky,bg=make_sky(); bx,by=barry_at
    mix=lambda a,b:[(f,a+(b-a)*n) for f,n in ks]
    for f,v in ks: kv(sky.inputs[0],v,f)
    for f,v in mix(.85,1.5): kv(bg.inputs[1],v,f)
    le(light('SUN',(-14,-10,9),(0,0,2),0,(1,.62,.32),2.5),mix(5.5,.06))
    le(light('AREA',(bx+5,by+6,8),(bx,by,4),0,(1,.5,.3),2.5),mix(500,420))
    le(light('AREA',(0,-31,17),(0,0,3),0,(.22,.45,1),14),mix(0,7000))
    le(light('AREA',(bx-3.2,by-5,5.6),(bx,by,4),0,(.3,.55,1),2),mix(0,90))
    le(light('AREA',(bx+3.2,by-4.4,4.6),(bx,by,4.3),0,(1,.75,.55),2.2),mix(45,20))
    for x in(-3.2,3.2): light('AREA',(x,12,3),(x,4,1.5),120,(1,.6,.25),2.5)
    if gold_ks: le(light('POINT',(bx,by-1.8,2.2),(0,0,0),0,(1,.6,.15),.6),gold_ks)
# ---------- acting
JN=('root','hip','torso','head','shL','shR','elL','elR','hdL','hdR','hpL','hpR','knL','knR')
over=lambda t:back(t,1.3)
def talk(a,b,n): return [(a-1,.2)]+[(a+(b-a)*(i+.5)/n,(1.15 if i%2==0 else .45)) for i in range(n)]+[(b,.2)]
HAIRC=[(.16,.06,.02),(.34,.28,.24),(.55,.52,.5),(.86,.85,.84)]
def ramp3(c,x):
    x=max(0,min(len(c)-1.001,x)); i=int(x); return tuple(p+(q-p)*(x-i) for p,q in zip(c[i],c[i+1]))
def act(C,n,loc=None,fn=over,**T):
    """T: joint name -> [(frame,(x,y,z) degrees)]; also blink, brow, mouth, age (0 brown .. 3 white), beard (length), size, headk, hatk, musk"""
    J=C.J; ph=R.uniform(0,6)
    if 'brow' in T: T['brow']=[(f,v if isinstance(v,tuple) else (v,v)) for f,v in T['brow']]
    for f in range(1,n+1):
        br=math.sin(f*.13+ph)*.8; P={}
        for j in JN:
            if j in T: P[j]=track(T[j],f,ease if j=='root' else fn)
        t=P.get('torso',(0,0,0)); P['torso']=(t[0]+(br if not T.get('still') else 0),t[1],t[2]); pose(J,f,P)
        if loc: key(J['root'],'location',track(loc,f,ease),f)
        if 'size' in T: key(J['root'],'scale',(track(T['size'],f),)*3,f)
        if 'headk' in T: key(J['head'],'scale',(track(T['headk'],f),)*3,f)
        m=track(T['mouth'],f) if 'mouth' in T else .2
        if C.kind=='barry':
            z=track(T['blink'],f) if 'blink' in T else .02
            for i,(s,e,lid,b) in enumerate(C.eyes):
                key(lid,'rotation_euler',(D(-90+180*max(0,min(1,(.05-z)/.2))),0,0),f); q=track(T['brow'],f,fn) if 'brow' in T else 0.
                q=q[i] if isinstance(q,tuple) else q; a=track(T['tilt'],f) if 'tilt' in T else (-7 if q<.05 else 9)
                key(b,'location',(s*.34,FY-.035,1.17+min(.10,q*.7)),f); key(b,'rotation_euler',(0,D(s*a),0),f)
            key(C.mouth,'scale',(1,1,m),f); key(C.mus,'rotation_euler',(0,D(3*m-2),0),f)
            if 'musk' in T: key(C.mus,'scale',(track(T['musk'],f),)*3,f)
            if 'hatk' in T: k=track(T['hatk'],f); key(C.hat,'scale',(k,)*3,f)
            if 'hatz' in T: key(C.hat,'location',(0,0,track(T['hatz'],f)),f)
            if 'age' in T:
                a=track(T['age'],f); c=hair.node_tree.nodes['Principled BSDF'].inputs['Base Color']; c.default_value=(*ramp3(HAIRC,a),1); c.keyframe_insert('default_value',frame=f)
            L_=track(T['beard'],f,fn) if 'beard' in T else 0
            key(C.beard,'scale',(1+.12*L_,1+.05*L_,max(.001,L_)) if L_>.02 else (.001,)*3,f)
            lean=sum(P.get(j,(0,0,0))[0] for j in('hip','torso','head')); key(C.beard,'rotation_euler',(D(-lean*.92-4+1.5*math.sin(f*.2)),0,0),f)
        else:
            z=track(T['blink'],f) if 'blink' in T else 1
            for e,sc in C.eyes: key(e,'scale',(sc[0],sc[1],sc[2]*z),f)
            key(C.mouth,'scale',(1.1,.25,m),f)
def walk(C,f0,f1,amp=34,cad=.55,lean=8,T=None):
    """Adds a walk cycle to hips and knees between two frames, on top of an act()"""
    for f in range(f0,f1+1):
        w=f*cad; s=math.sin(w); c=math.cos(w)
        pose(C.J,f,dict(hpL=(-amp*s,0,0),hpR=(amp*s,0,0),knL=(max(0,-c)*amp*1.3+4,0,0),knR=(max(0,c)*amp*1.3+4,0,0),hip=(lean,3*s,0)))
def noob(name,x,y,z=0,yaw=180,beard=0,scale=1):
    J=body(name,nB,nY,nG,nY); h=J['head']; box((1.3,1.3,1.22),nY,(0,0,.64),h,.3,6); C=Char(); C.J=J; C.kind='noob'; C.eyes=[]
    for s in(-1,1): C.eyes.append((ball(.1,black,(s*.23,-.63,.78),h,(.75,.3,1.3),12),(.75,.3,1.3)))
    C.mouth=empty('m',(0,-.64,.4),h); ball(.16,black,(0,0,0),C.mouth,(1,1,1),12); C.mouth.scale=(1.1,.25,.5)
    J['root'].location=(x,y,z); J['root'].rotation_euler=(0,0,D(yaw)); J['root'].scale=(scale,)*3
    if beard:
        b=empty('bd',(0,-.62,.2),h); b.rotation_euler=(D(-6),0,0)
        for i in range(9):
            t=(i-4)/4; ln=beard*(1-.35*t*t)
            tube([(t*.45,.02,.12),(t*.45,-.1,-.25*ln),(t*.32,-.13,-.6*ln),(t*.14,-.08,-1.0*ln)],.13,whair,b,radii=[.7,1.1,.95,.15])
        for s in(-1,1): tube([(s*.05,-.68,.52),(s*.3,-.74,.5),(s*.55,-.7,.38)],.1,whair,h,radii=[.8,1.1,.4]); box((.34,.12,.1),whair,(s*.23,-.66,1.02),h,.04,2)
    return C
def cane(C,k='R'):
    e=empty('cane',(0,-.1,-.25),C.J['hd'+k]); tube([(0,0,-2.6),(0,0,.2),(0,-.12,.42),(0,-.35,.46),(0,-.48,.3)],.09,wood,e); t=empty('ct'); c=e.constraints.new('COPY_ROTATION'); c.target=t; return e
def make_pip(p=None):
    """Pip, the little girl: same blocks as everyone else, small, pigtails, pink dress"""
    J=body('Pip',pink,pskin,sock,pskin); h=J['head']; C=Char(); C.J=J; C.kind='pip'; C.eyes=[]
    box((1.42,1.36,1.3),pskin,(0,0,.68),h,.28,6)
    box((1.56,1.46,.5),phair,(0,.04,1.22),h,.2,4); box((1.56,.5,1.15),phair,(0,.52,.8),h,.16,4)
    for s in(-1,1):
        box((.5,.16,.26),phair,(s*.42,-.68,1.16),h,.07,3,rot=(0,s*.18,0))
        tube([(s*.74,.2,1.05),(s*1.12,.2,1.12),(s*1.36,.2,.75),(s*1.42,.2,.25),(s*1.3,.2,-.1)],.24,phair,h,radii=[.55,1,1.1,.95,.3]); ball(.17,bow,(s*.84,.2,1.1),h,(1,1.2,1.2),12)
        e=empty('eye',(s*.3,-.69,.72),h); ball(.17,black,(0,0,0),e,(1,1,1)); ball(.055,white,(.045,-.15,.075),e,(1,.6,1)); C.eyes.append((e,(.78,.28,1.2)))
        ball(.12,blush,(s*.5,-.665,.44),h,(1.1,.2,.7),12)
    C.mouth=empty('m',(0,-.69,.38),h); ball(.13,mouthm,(0,0,0),C.mouth,(1,1,1),12)
    T=J['torso']; lathe([(1.0,.5),(1.12,.2),(1.42,-.55),(1.5,-.75),(1.44,-.78),(.9,-.2)],pink,(0,0,.2),T,seg=8,rot=(0,0,D(22.5)),smooth=False)
    box((2.08,1.08,.2),bow,(0,0,.62),T,.05); J['root'].scale=(.62,)*3
    return C
def big_clock(p=None,scale=4.2):
    """The town clock, whole, gears turning behind glass"""
    root=empty('BC',p=p); cr,cp=clockface(root,scale); lathe([(1e-4,-.12),(1.05,-.12),(1.05,-.02),(.72,-.02)],silver,p=cr,seg=64)
    gs=[gear(.40,20,gold,cr,(-.2,.16,-.0),.05),gear(.27,14,brass,cr,(.28,.32,.03),.05),gear(.32,16,brass,cr,(.24,-.24,-.0),.05),gear(.20,11,silver,cr,(-.27,-.36,.04),.05)]
    lathe([(1e-4,-.05),(.72,-.05)],coreM,p=cr,seg=48); cp['hands'][0].rotation_euler=(0,0,D(-150)); cp['hands'][1].rotation_euler=(0,0,D(8)); return root,cr,cp,gs
def tower(x,y,hole=False):
    e=empty('tower',(x,y,0)); box((7,6,17),plaster,(0,0,8.5),e,.08,1)
    for sx in(-1,1):
        for sy in(-1,1): box((.7,.7,23),wood,(sx*3.4,sy*2.9,11.5),e,.06,1)
    for z in(.5,6,11.4,22.6): box((7.7,6.7,.6),wood,(0,0,z),e,.06,1)
    box((6.6,5.6,11),(black if hole else plaster),(0,-.0,17),e,.05,1)
    lathe([(6.2,0),(1e-4,8)],roof,(0,0,22.8),e,seg=4,rot=(0,0,D(45)),smooth=False); box((1.6,.3,3),wood,(0,3.0,1.5),e,.04,1)
    for sx in(-1,1): box((.9,.1,1.7),win,(sx*1.9,3.05,8.6),e,.02,1); box((.1,.2,1.7),wood,(sx*1.9,3.08,8.6),e,0,1)
    return e
# ---------- effects
def sparks(n,f0,f1,center,rad,mode='hang',m=None,size=1):
    me=ball(.045,m or spark,(0,0,-50),seg=5).data; c=Vector(center)
    for i in range(n):
        o=link(bpy.data.objects.new('sp',me)); d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); s=R.uniform(.35,1.1)*size
        if mode=='hang':
            p=c+Vector((d.x*rad*R.random(),d.y*rad*R.random(),d.z*rad*.6*R.random())); p.z=max(.2,p.z); key(o,'location',tuple(p),f0); key(o,'location',tuple(p+Vector((0,0,R.uniform(.2,.9)))),f1); o.scale=(s,)*3
        elif mode=='burst':
            r_=rad*R.uniform(.4,1.2); life=R.randint(10,24); o.scale=(0,0,0)
            for f in range(f0-1,min(f1,f0+life)+1):
                u=max(0,(f-f0)/life); p=c+d*r_*(1-(1-u)**2.4); p.z=max(.08,p.z-2.6*u*u); key(o,'location',tuple(p),f); key(o,'scale',((s*(1-u) if f>=f0 else 0),)*3,f)
        elif mode=='swirl':
            a0=R.uniform(0,6.28); z0=R.uniform(0,6); sp=R.uniform(.16,.3); r0=rad*R.uniform(.55,1.1)
            for f in range(f0-1,f1+1,2):
                u=f-f0; a=a0-sp*u; z=(z0+.11*u)%6; r_=r0*(1-.05*z); key(o,'location',(c.x+r_*math.cos(a),c.y+r_*math.sin(a),c.z+z),f)
                k=s*min(1,max(0,u/6))*min(1,max(0,(f1-f)/5)) if u>=0 else 0; key(o,'scale',(k*1.5,)*3,f)
def ribbons(n,f0,f1,center,rad,m,h=6):
    """Rings of light climbing round someone"""
    for i in range(n):
        o=lathe([(.96,-.03),(1,-.05),(1.03,0),(1,.05),(.96,.03)],m,seg=64)
        for f in range(f0-1,f1+1):
            u=((f-f0)/22+i/n)%1; k=min(1,max(0,(f-f0)/6))*min(1,max(0,(f1-f)/6))*math.sin(math.pi*u); r_=rad*(1.1-.35*u)
            key(o,'location',(center[0],center[1],center[2]+h*u),f); key(o,'rotation_euler',(D(14*math.sin(i*2+f*.1)),D(12*math.cos(i+f*.13)),f*.2),f); key(o,'scale',(max(.001,r_*k),)*2+(max(.001,1.2*k),),f)
def ring(f0,center,rad,life=14):
    sw=lathe([(.9,0),(1.0,.02),(1.02,.05),(1.0,.0)],arcM,center,seg=96); key(sw,'scale',(.001,)*3,f0-1)
    for f in range(f0,f0+life+1): u=(f-f0)/life; key(sw,'scale',(max(.001,rad*ease(u)),)*2+(7*max(0,1-u)+.001,),f)
    for f,h in((1,True),(f0,False),(f0+life+1,True)): sw.hide_render=h; sw.keyframe_insert('hide_render',frame=f)
def puffs(n,f0,f1,center,rad,m=None):
    n=n*2 if n>1 else 1
    for i in range(n):
        a=R.uniform(0,6.28); d=Vector((math.cos(a),math.sin(a),R.uniform(.1,.7))); r_=rad*R.uniform(.5,1.1); s=R.uniform(.25,.85); b=ball(1,m or dust,(0,0,-50),seg=8)
        for f in range(f0-1,f1+1,1):
            u=max(0,(f-f0)/26); k=1-(1-min(1,u))**2.5; key(b,'location',(center[0]+d.x*r_*k,center[1]+d.y*r_*k,center[2]+.3+d.z*r_*.5*k),f); key(b,'scale',(max(.001,s*(min(1,u*5)*max(0,1-u**2)) if f>=f0 else .001),)*3,f)
def zap(pts,f0,f1,seed,rad=.05,j=.5):
    r_=random.Random(seed); f=f0
    while f<f1:
        l=r_.choice([2,3]); a,b=r_.sample(pts,2); hold(bolt(Vector(a),Vector(b),seed*100+f,rad=rad,j=j),f,l); f+=l+r_.choice([0,2,5])
CUTS=[]
def cut(n,fn_,fst=1.6,start=1):
    """fn_(u,f)-> loc, target, lens, focus distance (or None: to target), roll"""
    c=cam('c'); S.camera=c; CUTS.append((start,c))
    for f in range(1,n+1):
        l,t,lens,foc,roll=fn_((f-1)/max(1,n-1),f); l=Vector(l); shoot(c,f,l,Vector(t),lens,foc or (l-Vector(t)).length,fst,roll)
def reset(seed):
    CUTS.clear()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for w_ in list(bpy.data.worlds): bpy.data.worlds.remove(w_)
    for k_ in list(_mc): del _mc[k_]
    for m in(hair,): m.node_tree.animation_data_clear(); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*HAIRC[0],1)
    for d in(bpy.data.meshes,bpy.data.curves,bpy.data.cameras,bpy.data.lights,bpy.data.actions):
        for x in list(d):
            if not x.users: d.remove(x)
    R.seed(seed)
def setup(spp,pct):
    r=S.render; r.engine='CYCLES'; cy=S.cycles; gpu=os.environ.get('DEV'); cy.device='GPU' if gpu else 'CPU'
    if gpu:   # DEV=OPTIX: use only the graphics card
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=gpu; p.refresh_devices()
        for d in p.devices: d.use=d.type==gpu
    r.resolution_x,r.resolution_y=720,1280; r.resolution_percentage=pct
    cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.use_denoising=True
    cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.volume_bounces=0; cy.sample_clamp_indirect=4; cy.caustics_reflective=False
    r.fps=FPS; r.use_motion_blur=True; r.motion_blur_shutter=.45; r.use_persistent_data=True
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.25; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
