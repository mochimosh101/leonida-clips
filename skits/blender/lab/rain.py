"""Rainy lantern night for 'Price tags': wet ground, rain, big moon, sparks, roofs."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
drop=mat('drop',(.75,.86,1),.1,emit=.55); near_fade(drop,4,9); bead=mat('bead',(.85,.92,1),.03,coat=1); paper=mat('paper',(1,.30,.05),.6,emit=1.9); slate=mat('slate',(.035,.045,.07),.22,coat=.6,bump=('noise',9,.4)); rope=mat('rope',(.05,.03,.02),.8); hot=mat('hot',(1,.62,.22),.5,emit=30); steel=mat('steel',(.65,.70,.78),.14,1); void=mat('void',(.006,.012,.03),.9)
WET=[None]
def wet():
    if WET[0]: return WET[0]
    m=(COB[0] or cobble()).copy(); m.name='cobwet'; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.04
    for q in nt.nodes:
        if q.type=='MAP_RANGE': q.inputs[3].default_value=.02; q.inputs[4].default_value=.24
        if q.type=='BUMP': q.inputs['Strength'].default_value=.32
        if q.type=='MIX' and q.blend_type=='MIX' and not q.inputs[7].links: q.inputs[6].default_value=(.018,.02,.028,1); q.inputs[7].default_value=(.055,.055,.07,1)
    WET[0]=m; return m
def rainfall(n,at=(0,0),k=3600,size=(26,26,16),speed=1.15,slant=.12):
    """Long thin streaks in a few groups that wrap round, so the rain never runs out"""
    me=lathe([(1e-4,-.75),(.007,-.3),(.009,.5),(1e-4,.75)],drop,(0,0,-80),seg=5).data; r_=random.Random(9)
    for g_ in range(5):
        sp=speed*r_.uniform(.85,1.15); e=empty('rn',(at[0],at[1],0)); e.rotation_euler=(0,-slant,0); H=size[2]+sp*n
        for i in range(k//5):
            z=r_.uniform(0,H)
            for w in range(1): o=link(bpy.data.objects.new('dr',me),e); o.location=(r_.uniform(-.5,.5)*size[0],r_.uniform(-.5,.5)*size[1],z); o.scale=(1,1,r_.uniform(.7,1.6)); o.visible_shadow=False
        for f in(0,n+1): key(e,'location',(at[0]+slant*sp*f,at[1],-sp*f),f)
        for c in e.animation_data.action.fcurves if hasattr(e.animation_data.action,'fcurves') else []: [setattr(k_,'interpolation','LINEAR') for k_ in c.keyframe_points]
def splashes(n,area,k=60):
    """Little crowns where the drops land"""
    me=lathe([(.93,.0),(1,.012),(1.05,0)],drop,(0,0,-80),seg=20).data; r_=random.Random(4); x0,x1,y0,y1=area
    for i in range(k):
        o=link(bpy.data.objects.new('spl',me)); o.location=(r_.uniform(x0,x1),r_.uniform(y0,y1),.01); p=r_.randint(9,16); a=r_.randint(0,p)
        for f in range(1,n+1): u=((f+a)%p)/5; key(o,'scale',((.04+.24*u,)*2+(max(.01,1-u),) if u<1 else (.001,)*3),f)
def bigmoon(loc=(6,70,30),r=8,e=1.5,halo=True):
    nm_='moonx%g'%e; m=bpy.data.materials.get(nm_)
    if not m:
        m=bpy.data.materials.new(nm_); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N_=nt.nodes.new; L=nt.links.new; tc=N_('ShaderNodeTexCoord'); no=N_('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.7/r; no.inputs['Detail'].default_value=8; r_=N_('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position=.38; r_.color_ramp.elements[0].color=(.42,.50,.62,1); r_.color_ramp.elements[1].position=.58; r_.color_ramp.elements[1].color=(.92,.96,1,1); em=N_('ShaderNodeEmission'); em.inputs[1].default_value=e; o=N_('ShaderNodeOutputMaterial'); L(tc.outputs['Object'],no.inputs[0]); L(no.outputs[0],r_.inputs[0]); L(r_.outputs[0],em.inputs[0]); L(em.outputs[0],o.inputs[0])
    b=ball(r,m,loc,seg=40)
    if halo:
        h=bpy.data.materials.get('halo')
        if not h:
            h=bpy.data.materials.new('halo'); h.use_nodes=True; nt=h.node_tree; nt.nodes.clear(); N_=nt.nodes.new; L=nt.links.new; tc=N_('ShaderNodeTexCoord'); g_=N_('ShaderNodeTexGradient'); g_.gradient_type='SPHERICAL'; no=N_('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=6; pw=N_('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.0; mu=N_('ShaderNodeMath'); mu.operation='MULTIPLY'; t=N_('ShaderNodeBsdfTransparent'); em=N_('ShaderNodeEmission'); em.inputs[0].default_value=(.30,.52,1,1); em.inputs[1].default_value=1.1; x=N_('ShaderNodeMixShader'); o=N_('ShaderNodeOutputMaterial')
            L(tc.outputs['Object'],g_.inputs[0]); L(tc.outputs['Object'],no.inputs[0]); L(g_.outputs[1],pw.inputs[0]); L(pw.outputs[0],mu.inputs[0]); L(no.outputs[0],mu.inputs[1]); L(mu.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(em.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0])
        me=bpy.data.meshes.new('hl'); me.from_pydata([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[],[(0,1,2,3)]); me.materials.append(h); q=link(bpy.data.objects.new('hl',me)); q.location=(loc[0],loc[1]+r+1,loc[2]); q.scale=(r*4.6,)*3; q.visible_shadow=False
    return b
def lantern(loc,s=1,e=130):
    l=empty('lan',loc); l.scale=(s,)*3; lathe([(1e-4,-.62),(.3,-.6),(.46,-.35),(.5,0),(.46,.35),(.3,.6),(1e-4,.62)],paper,p=l,seg=20); [lathe([(.3,z-.05),(.34,z),(.3,z+.05)],rope,p=l,seg=16) for z in(-.62,.62)]; [lathe([(r_,z-.015),(r_+.012,z),(r_,z+.015)],rope,p=l,seg=20) for r_,z in((.47,-.3),(.5,0),(.47,.3))]
    light('POINT',(loc[0],loc[1]-.7*s,loc[2]-.4),(0,0,0),e,(1,.46,.14),.35); return l
def lanterns(a,b,k,sag=.8,e=110):
    A_,B_=Vector(a),Vector(b); pts=[]
    for i in range(17): u=i/16; p=A_.lerp(B_,u); p.z-=sag*4*u*(1-u); pts.append(tuple(p))
    tube(pts,.03,rope)
    for i in range(k): u=(i+.5)/k; p=A_.lerp(B_,u); p.z-=sag*4*u*(1-u)+.72; lantern(tuple(p),.8,e)
def dark(ev=-1.0):
    S.view_settings.exposure=ev; w=bpy.data.materials['win']; [setattr(q.inputs['Emission Strength'],'default_value',1.5) or setattr(q.inputs['Emission Color'],'default_value',(1,.36,.08,1)) for q in w.node_tree.nodes if q.type=='BSDF_PRINCIPLED']
def rainstreet(n,at=(0,4),**k):
    F=street(n,1,snow=False,moon=False,fogk=k.pop('fogk',3),at=at,**k); cw=bpy.data.materials['cobsnow']
    for o in list(S.objects):
        if o.type!='MESH' or not o.data.materials: continue
        m=o.material_slots[0].material
        if m==cw: remat(o,wet())
        elif m==snowm: bpy.data.objects.remove(o)
        elif m and m.name.startswith('roofsnow'): remat(o,slate)
    for x in(-11,0,11): lanterns((x-5.4,6.8,7.6),(x+5.4,6.8,7.6),4,.6,120)
    dark(); rainfall(n,(at[0],at[1]-4)); splashes(n,(at[0]-7,at[0]+7,at[1]-7,at[1]+5)); return F
def beads(h,k=16,seed=2):
    """Rain on a face"""
    r_=random.Random(seed)
    for i in range(k): x,z=r_.uniform(-.55,.55),r_.uniform(.15,1.1); ball(r_.uniform(.016,.034),bead,(x,-.655,z),h,(1,.5,r_.uniform(1.1,2.2)),8)
def collector(n,x,y,yaw,s=1.32,**T):
    """The buyer, with a meaner face"""
    C=make_collector(x,y,yaw,s); h=C.J['head']
    for o in list(h.children):
        if o.type=='MESH' and o.data.materials and o.data.materials[0]==suit and abs(o.location.z-1.06)<.01: o.location.z=1.05; o.location.y=-.72; o.rotation_euler=(0,-o.rotation_euler[1]*1.1,0); o.scale=(1.2,1,1.5)
    for q in(-1,1): tube([(q*.62,-.6,.62),(q*.5,-.67,.5),(q*.36,-.68,.44)],.03,smud,h)
    act(C,n,**A(REST,dict(still=True,loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
blade=mat('blade',(.80,.88,1),.18,1,emit=.55)
def cane(p,s=1):
    e=empty('cane',(0,-.1,-.35),p); e.rotation_euler=(D(125),0,0); box((.17,.05,3.5),blade,(0,0,2.1),e,.02,1); lathe([(.26,.32),(.28,.36),(.26,.4)],gold,p=e,seg=20); tube([(0,0,.4),(0,0,-.4)],.085,velvet,e); ball(.14,gold,(0,0,-.46),e); return e
def loaf(p):
    e=empty('loaf',(0,-.15,-.35),p); e.rotation_euler=(D(118),0,0); tube([(0,0,-.5),(0,0,.4),(0,.03,1.6),(0,.0,2.5)],.27,bread,e,radii=[.55,1,1.05,.5]); [tube([(-.17,-.17,z),(.12,-.24,z+.22)],.035,cream,e) for z in(.3,.75,1.2,1.65,2.1)]; return e
def clash(c,f0,seed=1,k=40,rad=2.4):
    """White-hot streaks flying off a hit, with a flash"""
    r_=random.Random(seed); c=Vector(c); l=light('POINT',tuple(c+Vector((0,-.6,.1))),(0,0,0),0,(1,.72,.4),.25); le(l,[(f0-1,0),(f0,1500),(f0+2,500),(f0+8,0)])
    core=ball(.16,hot,tuple(c),seg=10); [key(core,'scale',(v,)*3,f) for f,v in((f0-1,.001),(f0,1.5),(f0+3,.4),(f0+5,.001))]
    me=lathe([(1e-4,-.5),(.017,.1),(.028,.42),(1e-4,.5)],hot,(0,0,-80),seg=5).data
    for i in range(k):
        d=Vector((r_.gauss(0,1),r_.gauss(0,.7),r_.gauss(.25,1))).normalized(); o=link(bpy.data.objects.new('ck',me)); v=rad*r_.uniform(.4,1.25); life=r_.randint(6,15); key(o,'scale',(.001,)*3,f0-1)
        for f in range(f0,f0+life+1):
            u=(f-f0+.6)/life; p=c+d*v*(1-(1-min(1,u))**2)-Vector((0,0,1.5*u*u)); q=(d*(1-u)-Vector((0,0,.9*u))).to_track_quat('Z','Y').to_euler(); s=max(.001,1-u); key(o,'location',tuple(p),f); key(o,'rotation_euler',q,f); key(o,'scale',(s,s,.35+1.1*s) if u<1 else (.001,)*3,f)
def roofset(n,at=(0,0),w=26,moon=(5,70,22)):
    """A long tiled roof over the town, with the moon behind"""
    ow=bpy.data.objects; ti=box((.86,1.12,.11),slate,(0,0,-80),None,.05,2).data
    for j in range(9):
        for i in range(int(w/.9)): o=link(ow.new('ti',ti)); y=-4.4+j*.95; o.location=((i-w/1.8)*.9+(.45 if j%2 else 0),y,-.10-abs(y)*.36); o.rotation_euler=(D(20 if y<0 else -20),D(R.uniform(-2,2)),0)
    tube([(-w/2,0,.02),(w/2,0,.02)],.24,slate); [ball(.34,slate,(x,0,.06),None,(1,1,.8),10) for x in range(-12,13,2)]
    dark(-.7); night([(1,1),(n,1)],at)
    for x,y,r_ in((-19,24,.1),(-7,30,-.1),(6,27,.05),(20,25,-.1),(-30,38,0),(31,38,0)):
        old=set(S.objects); house(x,y,r_,11,12,8); [setattr(o.location,'z',o.location.z-13) for o in set(S.objects)-old if o.parent is None]
    for o in list(S.objects):
        if o.type=='MESH' and o.data.materials and o.data.materials[0]==roof: remat(o,slate)
    box((300,300,.2),void,(0,40,-14),None,0); bigmoon(moon); light('SUN',(moon[0],moon[1],moon[2]),(0,0,1),2.6,(.55,.72,1),1.5); fog(9,34,(.30,.48,.95),4,.5)
