"""Winter street, shop fronts, the night visitor and running, for the longer 'Are you open?'."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from open_story import *
snowm=mat('snowm',(.78,.84,.95),.7,bump=('noise',5,.5),sheen=.3); flake=mat('flake',(.9,.95,1),.5,emit=1.4); moonm=mat('moonm',(.75,.86,1),.5,emit=5); coatm=mat('coatm',(.012,.010,.022),.75,bump=('noise',18,.5),sheen=.7); lining=mat('lining',(.22,.01,.03),.6); boneM=mat('boneM',(.70,.74,.80),.38,coat=.4); cop=mat('cop',(.01,.02,.07),.5,sheen=.5,coat=.2)
DOORC=[doorm,mat('dr1',(.30,.03,.03),.45,coat=.3),mat('dr2',(.04,.10,.28),.45,coat=.3),mat('dr3',(.32,.18,.03),.45,coat=.3),mat('dr4',(.18,.05,.20),.45,coat=.3)]
def snowmix(m,name,lo=.42,hi=.56,scale=.35):
    """Lay snow over a material in soft patches"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=m.copy(); m.name=name; nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=7
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; L(tc.outputs['Object'],n.inputs['Vector']); L(n.outputs['Fac'],r.inputs[0])
    for sock,val in(('Base Color',(.74,.82,.96,1)),('Roughness',(.75,)*3+(1,))):
        x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; i=b.inputs[sock]; dv=i.default_value
        if i.links: L(i.links[0].from_socket,x.inputs[6])
        else: x.inputs[6].default_value=dv if sock=='Base Color' else (dv,dv,dv,1)
        x.inputs[7].default_value=val; L(r.outputs[0],x.inputs[0]); L(x.outputs[2],i)
    return m
def remat(o,m):
    for q in o.material_slots: q.link='OBJECT'; q.material=m
class Front: pass
def front(x,y,name,dc=0,rot=0,glow=True,deep=False,tall=True):
    """A whole shop building: door in the middle, a window each side, awning, name board, upper floor and a snowy roof"""
    F=Front(); e=F.e=empty('front',(x,y,0)); e.rotation_euler=(0,0,D(rot)); q=lambda sz,l,m,bev=.04,rot=None: box(sz,m,l,e,bev,1,rot)
    for s in(-1,1):
        q((.55,.4,9.6),(s*2.05,0,4.8),plaster); q((.9,.4,9.6),(s*4.75,0,4.8),plaster); q((2.0,.4,3.2),(s*3.3,0,1.6),wood); q((2.0,.4,3.5),(s*3.3,0,7.85),plaster)
        q((2.0,.05,3.0),(s*3.3,.12,4.6),win if not deep else glassw,0); [q((.1,.2,3.0),(s*3.3+a,-.02,4.6),wood,.01) for a in(-1,0,1)]; q((2.0,.2,.1),(s*3.3,-.02,5.0),wood,.01)
        q((2.3,.6,.22),(s*3.3,-.35,3.05),wood); q((2.2,.5,.12),(s*3.3,-.38,3.2),snowm,.05); q((.4,.6,9.7),(s*5.2,-.1,4.85),wood); q((.32,.55,7.3),(s*1.95,-.02,3.65),wood)
    q((3.8,.4,2.5),(0,0,8.45),plaster); q((4.3,.6,.4),(0,0,7.25),wood); q((10.8,.6,.5),(0,-.12,9.6),wood)
    q((6.4,.3,1.05),(0,-.5,8.5),DOORC[dc]); text(name,gold,.85,e,(0,-.68,8.45),(D(90),0,0),.04,.01); q((6.5,.4,.12),(0,-.52,9.06),snowm,.05)
    for i in range(10): q((.64,1.5,.09),(-2.88+i*.64,-.95,7.62),DOORC[dc] if i%2 else white2,.02,(D(24),0,0))
    q((6.4,.9,.16),(0,-.62,7.86),snowm,.07,(D(24),0,0))
    if tall:                                      # upper floor and roof
        q((10.8,.4,4.6),(0,.1,11.9),plaster); [q((.35,.55,4.6),(a,-.05,11.9),wood) for a in(-5.2,-1.8,1.8,5.2)]; q((10.8,.55,.35),(0,-.05,14.1),wood)
        for a in(-3.5,0,3.5): (q((1.5,.1,2.2),(a,-.12,12),win if R.random()<.7 else navy,0),q((.1,.2,2.2),(a,-.18,12),wood,0),q((1.5,.2,.1),(a,-.18,12.1),wood,0),q((1.8,.4,.14),(a,-.3,10.85),snowm,.05))
        q((11.8,6.4,.3),(0,1.9,16),snowm,.1,(D(38),0,0)); q((11.9,.5,.25),(0,-.62,14.05),snowm,.1)
    if not deep: q((10.4,.2,9.4),(0,.6,4.7),wallin,0)
    else:                                         # a real room behind the glass
        q((10.4,.2,9.4),(0,8,4.7),wallin,0); [q((.2,8,9.4),(s*5.1,4,4.7),wallin,0) for s in(-1,1)]; q((10.4,8,.2),(0,4,-.02),planks,0); q((10.4,8,.2),(0,4,9.4),wood,0)
        [q((8,1,.18),(0,7.4,z),wood) for z in(2.6,4.4,6.2)]; [ball(.3,bread if (i+k)%2 else [red,gold,nG][i%3],(-3.6+i*.9,7.3,z+.36),e,(1.2,.8,.8),12) for k,z in enumerate((2.6,4.4,6.2)) for i in range(9)]
        l=light('POINT',(0,0,0),(0,0,0),420,(1,.62,.28),.6); o=[o for o in S.objects if o.type=='LIGHT' and o.data==l][0]; o.parent=e; o.location=(0,3.2,8.4)
    F.h,F.sign,F.key=door(0,0,glow and not deep); F.h.parent=e; F.h.location=(-1.7,0,0)
    if dc: [remat(o,DOORC[dc]) for o in F.h.children if o.type=='MESH' and o.data.materials and o.data.materials[0]==doorm]
    F.sign.rotation_euler=(0,0,0); return F
def snowfall(n,at=(0,0),k=260,size=(26,26,15),speed=.09,near=None):
    """Snow in a few big groups, each falling and drifting on its own"""
    me=ball(.045,flake,(0,0,-60),seg=4).data; r_=random.Random(5)
    for g_ in range(6):
        e=empty('snow',(0,0,0)); sp=speed*r_.uniform(.7,1.3); ph=r_.uniform(0,6)
        for i in range(k//6): o=link(bpy.data.objects.new('fl',me),e); o.location=(at[0]+r_.uniform(-.5,.5)*size[0],at[1]+r_.uniform(-.5,.5)*size[1],r_.uniform(0,1)*(size[2]+sp*n)); o.scale=(r_.uniform(.5,1.3),)*3
        for f in range(0,n+2): key(e,'location',(.5*math.sin(f*.03+ph)-f*.02,.3*math.cos(f*.025+ph),-sp*f),f)
def near_fade(m,a,b):
    """Fade a material out close to the camera, so a flake or mist sheet never smears across the lens"""
    nt=m.node_tree; L=nt.links.new; o=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0]; src=o.inputs[0].links[0].from_socket; c=nt.nodes.new('ShaderNodeCameraData'); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=b; t=nt.nodes.new('ShaderNodeBsdfTransparent'); x=nt.nodes.new('ShaderNodeMixShader'); L(c.outputs['View Distance'],r.inputs[0]); L(r.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(src,x.inputs[2]); L(x.outputs[0],o.inputs[0])
near_fade(flake,3,5)
def fog(y0=-12,y1=9,col_=(.35,.5,.9),k=5,a=.16):
    """Thin sheets of ground mist with soft holes"""
    m=bpy.data.materials.get('fog')
    if not m:
        m=bpy.data.materials.new('fog'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N_=nt.nodes.new; L=nt.links.new; tc=N_('ShaderNodeTexCoord'); no=N_('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.16; no.inputs['Detail'].default_value=4; r=N_('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.75; r.inputs[4].default_value=a
        g_=N_('ShaderNodeSeparateXYZ'); ed=N_('ShaderNodeMapRange'); ed.inputs[1].default_value=1; ed.inputs[2].default_value=.1; mu_=N_('ShaderNodeMath'); mu_.operation='MULTIPLY'; t=N_('ShaderNodeBsdfTransparent'); e=N_('ShaderNodeEmission'); e.inputs[0].default_value=(*col_,1); e.inputs[1].default_value=.55; mx=N_('ShaderNodeMixShader'); o=N_('ShaderNodeOutputMaterial')
        L(tc.outputs['Object'],no.inputs['Vector']); L(no.outputs['Fac'],r.inputs[0]); L(tc.outputs['Generated'],g_.inputs[0]); L(g_.outputs[1],ed.inputs[0]); L(r.outputs[0],mu_.inputs[0]); L(ed.outputs[0],mu_.inputs[1]); L(mu_.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); near_fade(m,5,11)
    for i in range(k):
        me=bpy.data.meshes.new('fg'); me.from_pydata([(-40,0,0),(40,0,0),(40,5.5,0),(-40,5.5,0)],[],[(0,1,2,3)]); me.materials.append(m); o=link(bpy.data.objects.new('fg',me)); o.rotation_euler=(D(90),0,0); o.location=(i*7.3,y0+(y1-y0)*i/max(1,k-1),-.05); o.visible_shadow=False
NAMES=['BAKERY','TAILOR',"BARRY'S",'BUTCHER','BOOKS']
def street(n,v=1,deep=False,at=(0,4),back=False,snow=True,fogk=4,mid="BARRY'S",glow=True,moon=True):
    """The whole snowy street. Doors are at y=10, facing the camera side. Returns the five shop fronts"""
    COB[0]=COB[0] or cobble(); g_=snowmix(COB[0],'cobsnow',.27,.42); box((200,200,.2),g_,(0,-20,-.1),bev=0); F=[]
    for i,nm in enumerate(NAMES): F.append(front((i-2)*11.2,10,mid if i==2 else nm,[3,1,0,4,2][i],0,glow,deep and i==2))
    if back: [front(x,-22,nm,c,180) for x,nm,c in((-11.2,'CLOCKS',2),(0,'MAYOR',1),(11.2,'TOYS',3))]
    for x,y,r_ in((-25,27,.2),(-9,30,0),(8,29,-.1),(24,27,-.2)): house(x,y,r_,13,15,8)
    for o in list(S.objects):
        if o.type=='MESH' and o.data.materials and o.data.materials[0]==roof: remat(o,snowmix(roof,'roofsnow',.30,.45,.8))
    for x in(-5.6,5.6,-16.8,16.8): lathe([(.35,0),(.35,.3),(.14,.5),(.1,5.4),(.2,5.6)],leather,(x,6.6,0),seg=12); ball(.38,win,(x,6.6,6.1),seg=8); lathe([(.62,6.4),(1e-4,7)],leather,(x,6.6,0),seg=6); lathe([(.5,6.62),(.3,6.85),(1e-4,7.1)],snowm,(x,6.6,0),seg=8); (light('POINT',(x,6.0,6.1),(0,0,0),190*v+20,(1,.55,.2),.4) if abs(x)<6 else 0)
    r_=random.Random(3)
    for i in range(26): x=r_.choice([-1,1])*r_.uniform(2.9,24); b=ball(1,snowm,(x,9.4+r_.uniform(-.4,.3),-.1),None,(r_.uniform(.6,1.5),r_.uniform(.4,.8),r_.uniform(.25,.6)),10)
    night([(1,v),(n,v)],at)
    if moon and v>.5: ball(5,moonm,(17,75,44),seg=24)
    if snow: snowfall(n,at,300)
    if fogk and v>.5: fog(k=fogk)
    return F
# ---------- the visitor
def hat(kind,p,z):
    e=empty('hat_'+kind,(0,0,z),p)
    if kind=='chef': lathe([(.56,0),(.56,.28),(.76,.42),(.8,.66),(.55,.86),(1e-4,.88)],white2,(0,0,0),e); return e,.66
    if kind=='cop': lathe([(.80,-.02),(.82,.05),(.66,.10),(.66,.35),(.54,.68),(.25,.88),(1e-4,.92)],cop,(0,0,0),e); lathe([(.67,.1),(.67,.2)],silver,(0,0,0),e); lathe([(1e-4,-.03),(.2,-.03),(.2,.03),(1e-4,.03)],silver,(0,-.66,.42),e,seg=8,rot=(D(76),0,0)); ball(.09,silver,(0,0,.93),e,seg=10); return e,.72
    if kind=='bonnet':
        b=lathe([(.95,.0),(.93,.4),(.76,.8),(.4,1.0),(1e-4,1.05)],blush,(0,.1,-.35),e); b.rotation_euler=(D(-26),0,0); [ball(.15,white2,(.92*math.cos(a),-.34,-.3+.82*math.sin(a)),e,seg=12) for a in [i*math.pi/9 for i in range(10)]]; return e,.5
    s=empty('bw',p=e); s.scale=(.86,)*3; lathe([(.80,.0),(1.12,.02),(1.17,.07),(1.13,.12),(.86,.09),(.83,.3),(.80,.48),(.70,.66),(.52,.79),(.28,.86),(1e-4,.88)],felt,p=s); lathe([(.845,.09),(.87,.1),(.86,.27),(.83,.28)],gold,p=s); return e,.7
def mon(x=0,y=0,z=0,yaw=0,s=1,hats=('chef',),apron=False,cheap=False):
    """Tall visitor in a long coat. It glides, so it has no legs to go wrong"""
    r_=random.Random(int(abs(x*7+y*3))+2); root=empty('Mon'); hip=empty('hip',(0,0,3.5),root); to=empty('torso',(0,0,0),hip); h=empty('head',(0,-.12,2.35),to); J=dict(root=root,hip=hip,torso=to,head=h); C=Char(); C.J=J; C.kind='noob'; C.eyes=[]
    up=lathe([(1.12,-.25),(1.16,.3),(1.28,1.3),(1.18,1.85),(.8,2.15),(.35,2.3)],coatm,p=to,seg=32); up.scale=(1,.62,1)
    seg=54;rows=9; vs=[];fs=[]                     # skirt of the coat with folds and a torn hem
    for j in range(rows):
        t=j/(rows-1)
        for i in range(seg): a=2*math.pi*i/seg; rr=(1.13+.62*t)*(1+.11*t*math.sin(a*9+.6*math.sin(a*2))); vs.append((rr*math.cos(a),.66*rr*math.sin(a),-.1-3.25*t-(r_.uniform(0,.35) if j==rows-1 else 0)))
    for j in range(rows-1):
        for i in range(seg): a=j*seg+i;b=j*seg+(i+1)%seg; fs.append((a,b,b+seg,a+seg))
    me=bpy.data.meshes.new('sk'); me.from_pydata(vs,[],fs); me.materials.append(coatm); [setattr(q,'use_smooth',True) for q in me.polygons]; C.skirt=link(bpy.data.objects.new('sk',me),hip)
    for sx in(-1,1): tube([(sx*.12,-.72,2.02),(sx*.62,-.72,2.35),(sx*.85,-.35,2.75),(sx*.8,.2,2.85)],.13,lining,to,radii=[.4,1.2,1.5,1]); tube([(sx*.14,-.74,2.0),(sx*.22,-.79,1.0),(sx*.2,-.74,-.2)],.05,lining,to)
    [ball(.075,gold,(0,-.8,1.7-i*.5),to,seg=10) for i in range(4)]
    box((1.2,1.05,1.55),boneM,(0,0,.8),h,.36,7)
    for q in(-1,1): e=empty('eye',(q*.28,-.5,.95),h); ball(.165,eyeM,(0,0,0),e,(1,.45,1.1),16); C.eyes.append((e,(1,1,1))); tube([(q*.28,-.53,.72),(q*.31,-.535,.5)],.018,black,h)
    C.mouth=empty('m',(0,-.5,.33),h); ball(.2,black,(0,0,0),C.mouth,(1.5,.6,1)); [box((.07,.05,.07),boneM,(-.18+i*.09,-.10,.13),C.mouth,.02,1) for i in range(5)]
    z0=1.5; C.hats=[]
    for i,k_ in enumerate(hats): e,d=hat(k_,h,z0); e.rotation_euler=(0,D((-1)**i*(4+3*i)),0); C.hats.append(e); z0+=d
    for q,k_ in((-1,'L'),(1,'R')):
        sh=empty('sh'+k_,(q*1.12,0,1.8),to); el=empty('el'+k_,(0,0,-1.55),sh); hd=empty('hd'+k_,(0,0,-1.45),el); J.update({'sh'+k_:sh,'el'+k_:el,'hd'+k_:hd})
        tube([(-q*.1,0,.15),(q*.05,0,-.3),(0,0,-1.55)],.33,coatm,sh,radii=[1.1,1.15,.85]); ball(.29,coatm,(0,0,0),el,seg=12); tube([(0,0,0),(0,0,-.9),(0,0,-1.5)],.29,coatm,el,radii=[1,1.05,1.5]); lathe([(.34,-1.42),(.40,-1.46),(.40,-1.56),(.3,-1.58)],lining,p=el,seg=20)
        box((.5,.26,.6),boneM,(0,0,-.3),hd,.11,3)
        for i in range(4): fx=-.19+i*.127; tube([(fx,0,-.5),(fx*1.25,.02,-.85),(fx*1.35,.12,-1.18-.1*(i in(1,2)))],.062,boneM,hd,radii=[1.1,1,.55])
        tube([(-q*.24,-.02,-.2),(-q*.42,.02,-.45),(-q*.42,.08,-.72)],.065,boneM,hd,radii=[1.1,1,.55])
    if apron: box((1.5,.1,1.7),green,(0,-.82,.75),to,.04); [box((.2,.1,1.0),green,(q*.55,-.80,1.85),to,.03,rot=(D(-6),0,0)) for q in(-1,1)]; box((1.7,.1,1.6),green,(0,-.86,-.75),hip,.04)
    root.location=(x,y,z); root.rotation_euler=(0,0,D(yaw)); root.scale=(s,)*3; return C
MR=dict(shL=[(1,(4,0,10))],shR=[(1,(4,0,-10))],elL=[(1,(-16,0,0))],elR=[(1,(-16,0,0))],hdL=[(1,(-8,0,0))],hdR=[(1,(-8,0,0))])
def mact(C,n,**T):
    for j in('shL','shR'):                         # raised arms open outward instead of crossing
        if j in T: T[j]=[(f,(v[0],v[1],-v[2] if v[0]<-25 else v[2])) for f,v in T[j]]
    act(C,n,**A(MR,dict(still=True,mouth=[(1,.12)]),T)); [key(C.skirt,'rotation_euler',(D(1.6*math.sin(f*.17)),D(1.4*math.sin(f*.13+1)),0),f) for f in range(1,n+1,2)]; return C
def go(C,f0,f1,a,b,hop=0,cad=.55):
    """Steady travel from a to b"""
    for f in range(f0,f1+1): u=(f-f0)/max(1,f1-f0); p=lerp(a,b,u); key(C.J['root'],'location',(p.x,p.y,p.z+hop*abs(math.sin(f*cad))),f)
def sprint(C,f0,f1,a,b,amp=52,cad=.62,lean=16,arms=True,hop=.22):
    go(C,f0,f1,a,b,hop,cad)
    for f in range(f0,f1+1):
        w=f*cad; s=math.sin(w); c=math.cos(w); P=dict(hpL=(-amp*s,0,0),hpR=(amp*s,0,0),knL=(max(0,-c)*amp*1.35+6,0,0),knR=(max(0,c)*amp*1.35+6,0,0),hip=(lean,0,5*s))
        if arms: P.update(shL=(amp*.95*s,0,-6),shR=(-amp*.95*s,0,6),elL=(-74,0,0),elR=(-74,0,0))
        pose(C.J,f,P)
def vw(n,a,b,lens=40,fst=1.8,foc=None,roll=(0,0),start=1,end=None,sh=None,hh=.03,push=.5):
    """A cut with a little hand-held life. push: 0 steady move, 1 fully eased"""
    e_=end or n; ph=start*1.7
    def g(u,f):
        t=max(0,min(1,(f-start)/max(1,e_-start))); k=t*(1-push)+ease(t)*push; o=Vector((hh*math.sin(f*.11+ph)+hh*.5*math.sin(f*.23),0,hh*.8*math.sin(f*.13+ph*2)))
        if sh: 
            for q in(sh if isinstance(sh[0],tuple) else [sh]): o+=shake(f,*q)
        return lerp(a[0],b[0],k)+o,lerp(a[1],b[1],k)+o*.5,lens,foc,roll[0]+(roll[1]-roll[0])*k
    cut(n,g,fst,start=start)
def raps(n,ts,k='R',base=(-88,0,8)): return [(1,base)]+[q for t in ts for q in((t-4,base),(t-2,(base[0]+16,0,base[2])),(t,(base[0]-8,0,base[2])),(t+3,base))]
def fly(o,f0,f1,a,b,h=2,spin=(3,2,1)):
    """Throw a thing in an arc"""
    for f in range(f0,f1+1): u=(f-f0)/(f1-f0); p=lerp(a,b,u); key(o,'location',(p.x,p.y,p.z+4*h*u*(1-u)),f); key(o,'rotation_euler',tuple(q*u for q in spin),f)
def hideon(o,ks):
    for q in [o]+list(o.children_recursive):
        for f,h_ in ks: q.hide_render=h_; q.keyframe_insert('hide_render',frame=f)
def turnsign(s,f,a,b):
    """Swing a hanging sign round from angle a to b, away from the door so it doesn't cut through it"""
    s.rotation_euler=(0,0,D(a)); x,y,z=s.location
    for q,v in((1,a),(f,a),(f+9,b),(f+12,b+13),(f+16,b)): key(s,'rotation_euler',(0,0,D(v)),q)
    for q,v in((1,y),(f,y),(f+3,y-.75),(f+7,y-.75),(f+12,y)): key(s,'location',(x,v,z),q)
def gone(C,a,n):
    """Take someone out of the way from frame a on (another camera is used then)"""
    for f in range(a,n+1): key(C.J['root'],'location',(0,-300,0),f)
def shop(v=1,n=1,coat_=False,key_=150,moon=1300,glow=False):
    """Barry's shop from inside; door wall at y=6"""
    h,s,k=inside(v,190 if v>.5 else 240,coat_=coat_,glow=glow,moon=moon); light('AREA',(-3.5,-4.5,6.5),(0,2.5,3.8),key_,(1,.72,.45),2.5)
    if v<.5: light('AREA',(0,9,9),(0,2,1),2600,(1,.80,.55),1.5); light('AREA',(4,-6,7),(0,2,4),260,(1,.85,.7),4)
    return h,s
