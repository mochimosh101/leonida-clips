"""The movie Roblox body (Mochi's pick, 2026-12-31): one block per limb that folds like cut wood, a barrel head with a flat drawn face, thin smooth clothes.
Loaded by rig2 when BODY=film. Legs are rigid blocks: a foot rolls over the edges of its own sole, it never slides."""
import math,random,numpy as np,bpy,bmesh
from mathutils import Matrix,Vector,Quaternion
import rig2 as r,people as _pe,kit
from kit import empty,link,lathe,ball,key,track,ease,D,Char
qm,qc,qr,ax,slerp,between,I,SG,ss=r.qm,r.qc,r.qr,r.ax,r.slerp,r.between,r.I,r.SG,r.ss
UL,LL=.98,1.02; HD=.5                                   # thigh, shin with shoe, half the depth of the sole
# ------------------------------------------------------------------ colours and simple parts
def lin(c): return tuple((v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c[:3])
def flat(name,c,rough=.45,spec=.45):
    n='F_'+name+'%02x%02x%02x'%tuple(c[:3]); m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(c),1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; return m
def pbox(size,m,loc,p,bev=.05,seg=3,rot=(0,0,0),taper=None):
    x,y,z=[s/2 for s in size]; vs=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; me=bpy.data.meshes.new('pb')
    if taper: vs=[taper(*v) for v in vs]
    me.from_pydata(vs,[],F); me.materials.append(m); me.update(); o=link(bpy.data.objects.new('pb',me),p); o.location=loc; o.rotation_euler=[D(t) for t in rot]
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=seg; q.limit_method='NONE'; q.harden_normals=True
    [setattr(f,'use_smooth',True) for f in me.polygons]; return o
def lock(p,m,a,b,c,w,t,k=9):
    """one smooth lock of hair from a over b to a point at c"""
    a,b,c=[Vector(q) for q in(a,b,c)]; vs=[];fs=[]; up=(a+b).normalized()
    for i in range(k):
        u=i/(k-1); q=a*(1-u)**2+b*2*u*(1-u)+c*u*u; d=((b-a)*(1-u)+(c-b)*u).normalized(); s=d.cross(up); s=s.normalized() if s.length>1e-3 else Vector((1,0,0)); n=s.cross(d).normalized(); q_=(1-u**1.8)*(.75+.5*u); vs+=[q+s*w*q_,q+n*t*q_,q-s*w*q_,q-n*t*q_*.6]
    for i in range(k-1):
        for j in range(4): fs.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
    fs.append((3,2,1,0)); me=bpy.data.meshes.new('lk'); me.from_pydata(vs,[],fs); me.materials.append(m); me.validate(); me.update(); o=link(bpy.data.objects.new('lk',me),p); [setattr(f,'use_smooth',True) for f in me.polygons]; q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2; return o
def bowler(h,z,rx,ry,g,b,p=(0,0,0),tilt=(0,0,0)):
    e=empty('hat',(p[0],p[1],z+p[2]),h); e.rotation_euler=[D(t) for t in tilt]; q=empty('hat2',(0,0,0),e); q.scale=(rx,ry,1)
    lathe([(1e-4,.0),(1.38,.0),(1.46,.05),(1.46,.10),(1.38,.13),(1.02,.10),(1.02,.34),(.98,.56),(.80,.76),(.45,.88),(1e-4,.90)],g,(0,0,0),q,seg=48); lathe([(1.035,.10),(1.05,.12),(1.05,.30),(1.035,.32)],b,(0,0,0),q,seg=48); return e
# ------------------------------------------------------------------ a limb: one block, two bones, a mitre that follows the bend
def limb(J,k,arm,x,ztop,zj,zbot,w,cuts,upm,lom):
    """upm above the joint; lom=[(depth below the joint, colour above it)...,(None,colour)]"""
    a,b=('sh'+k,'el'+k) if arm else ('hp'+k,'kn'+k); h=w/2; q4=((-h,-h),(h,-h),(h,h),(-h,h)); zs=[ztop,zj]+[zj-c for c in cuts]+[zbot]; vs=[(x+u,v,z) for z in zs for u,v in q4]; fs=[(0,1,2,3)]; mi=[0]
    for i in range(len(zs)-1):
        for j in range(4): p,q=4*i+j,4*i+(j+1)%4; fs.append((p,p+4,q+4,q)); mi.append(i)
    n=4*(len(zs)-1); fs.append((n+3,n+2,n+1,n)); mi.append(len(zs)-2); me=bpy.data.meshes.new('limb'); me.from_pydata(vs,[],fs); [me.materials.append(m) for m in[upm]+lom]
    for f,i in zip(me.polygons,mi): f.material_index=i; f.use_smooth=True
    me.update(); o=link(bpy.data.objects.new('limb',me),J['root']); cutr=set(range(2,2+len(cuts))); at=me.attributes.new('bevel_weight_edge','FLOAT','EDGE')
    for e in me.edges: i,j=[v//4 for v in e.vertices]; at.data[e.index].value=0. if i==j and i in cutr else 1.
    for nm,ids in((a,range(0,8)),(b,range(8,len(vs)))): o.vertex_groups.new(name=nm).add(list(ids),1,'REPLACE')
    o.shape_key_add(name='B',from_mix=False)
    for nm,g in(('kx',lambda u,v:u),('ky',lambda u,v:v)):
        s=o.shape_key_add(name=nm,from_mix=False); s.slider_min,s.slider_max=-10,10
        for j,(u,v) in enumerate(q4): s.data[4+j].co.z=zj+g(u,v)
    for i in range(len(cuts)):
        for j in range(4): s=o.shape_key_add(name=f'c{i}{j}',from_mix=False); s.slider_min,s.slider_max=-10,10; s.data[8+4*i+j].co.z-=1
    m=o.modifiers.new('rig','ARMATURE'); m.object=J['arm']; q=o.modifiers.new('b','BEVEL'); q.width=.05; q.segments=4; q.limit_method='WEIGHT'; q.use_clamp_overlap=False; q.harden_normals=True; J['lb'+a]=(o,q4,cuts,zj-zbot); return o
def fold(J,a,f,qa,qb):
    """Set the corner of limb a at frame f; qa, qb: turns of the upper and lower part (hanging down at rest)"""
    o,q4,cuts,L=J['lb'+a]; d=qr(qm(qc(qa),qb),(0,0,-1.)); s=math.hypot(d[0],d[1]); A=min(math.atan2(s,-d[2]),D(122)); t=math.tan(A/2); bx,by=(d[0]/s*t,d[1]/s*t) if s>1e-6 else (0,0); K=o.data.shape_keys.key_blocks
    def put(n,v): K[n].value=v; K[n].keyframe_insert('value',frame=f)
    put('kx',bx); put('ky',by)
    for i,c in enumerate(cuts):
        for j,(u,v) in enumerate(q4): low=max(c,(u*bx+v*by)+.055+.012*i); put(f'c{i}{j}',min(L-.04+.012*i,low)-c)
# ------------------------------------------------------------------ the face: drawn on the barrel
RF=.585
def g_(px,py): return ((px-512)*1.22*1.1/1024,.5225+(512-(455+(py-455)*1.22))*1.1/1024)
def g1(px,py): return ((px-512)*1.1/1024,.5225+(512-py)*1.1/1024)
def arc(x,y,a,b,t0,t1,k=22): return [(x+a*math.cos(D(t0+(t1-t0)*i/k)),y+b*math.sin(D(t0+(t1-t0)*i/k))) for i in range(k+1)]
def pen(pts,w,ends=.35):
    """a brush line: polygon around the points, thinner at the ends"""
    P=[Vector(p) for p in pts]; n=len(P); L=[];R=[]
    for i,p in enumerate(P): d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); q=Vector((-d.y,d.x)); u=i/(n-1); h=w/2*(ends+(1-ends)*min(1,4*u,4*(1-u))**.6); L.append(p+q*h); R.append(p-q*h)
    return [tuple(v) for v in L+R[::-1]]
def decal(p,polys,rad=RF,name='dc',cx=0,cz=0):
    """polys: [(points (x,z), material, layer)] wrapped around the barrel; x and z measured from (cx,cz)"""
    bm=bmesh.new(); ms=[]
    for pts,m,ly in polys:
        if m not in ms: ms.append(m)
        b2=bmesh.new(); f=b2.faces.new([b2.verts.new((x-cx,0,z-cz)) for x,z in pts]); b2.normal_update(); bmesh.ops.triangulate(b2,faces=[f]); xs=[x-cx for x,_ in pts]; x=math.ceil(min(xs)/.035)*.035
        while x<max(xs): bmesh.ops.bisect_plane(b2,geom=b2.verts[:]+b2.edges[:]+b2.faces[:],plane_co=(x,0,0),plane_no=(1,0,0)); x+=.035
        R=rad+.0025+.0016*ly; mp={}
        for v in b2.verts: a=v.co.x/rad; mp[v]=bm.verts.new((R*math.sin(a),-R*math.cos(a),v.co.z))
        for f in b2.faces:
            try: q=bm.faces.new([mp[v] for v in f.verts])
            except ValueError: continue
            q.material_index=ms.index(m); q.smooth=True; q.normal_update(); c=q.calc_center_median()
            if q.normal.x*c.x+q.normal.y*c.y<0: q.normal_flip()
        b2.free()
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; o=link(bpy.data.objects.new(name,me),p); o.visible_shadow=False; return o
def onface(name,x,z,h,rad=RF): e=empty(name,(0,0,z),h); e.rotation_euler=(0,0,x/rad); return e
def face(C,h,skinm,brow=(16,14,16),mz=.235,mw=1.,ex=.216,look='man',lash=False,iris=None):
    """Eyes, lids, brows and nine mouths. Everything can move over the barrel."""
    k=flat('ink',(16,14,16),.5,.2); w=flat('eyew',(255,255,255),.35,.4); bk=flat('brow',brow,.5,.2); F=C.F=dict(eye=[],mouth={},mz=mz,ex=ex)
    for s in(-1,1):
        cx,cz=g_(512+s*165,470); e=onface('eye',s*ex,cz,h); T=lambda pts:[(a-cx,b-cz) for a,b in(g_(x,y) for x,y in pts)]; X=512+s*165; Y=470
        q=[(T(arc(X,Y,96,78,180,360)+arc(X,Y,96,58,0,180)[1:-1]),k,0),(T(arc(X,Y+6,82,60,180,360)+arc(X,Y+2,82,48,0,180)[1:-1]),w,1)]
        if lash: q+=[(T([(X+s*78,Y-44),(X+s*134,Y-92),(X+s*96,Y-22)]),k,0),(T([(X+s*56,Y-64),(X+s*92,Y-122),(X+s*82,Y-48)]),k,0)]
        decal(e,q,name='eyew'); p=empty('pup',p=e); q=[(T(arc(X-s*4,Y-2,46,52,0,360)[:-1]),flat('iris',iris) if iris else k,2)]
        if iris: q.append((T(arc(X-s*4,Y-2,26,31,0,360)[:-1]),k,3))
        decal(p,q+[(T(arc(X-s*4+15,Y-20,14,15,0,360)[:-1]),w,4)],name='pup')
        l=empty('lid',p=e); top=.112; decal(l,[([(-.140,0),(.140,0),(.140,.18),(-.140,.18)],skinm,6),(pen([(-.128,.012),(-.07,-.002),(0,-.008),(.07,-.002),(.128,.012)],.022),k,7)],name='lid'); l.hide_render=True
        b=onface('brow',s*ex,cz+.196,h); bx=lambda pts:[((x-X)*1.22*1.1/1024,-(y-(Y-150))*1.22*1.1/1024) for x,y in pts]; decal(b,[(bx([(X-s*92,Y-150),(X-s*10,Y-186),(X+s*70,Y-184),(X+s*124,Y-138),(X+s*66,Y-158),(X-s*10,Y-154),(X-s*88,Y-112)]),bk,8)],name='brow'); F['eye'].append((s,e,p,l,b,cz,cz+.196))
    m=empty('mouths',(0,0,mz),h); red=flat('tongue',(222,74,78),.5,.3); dk=flat('mdark',(74,20,26),.6,.2); U=[-1+i/8 for i in range(17)]
    def add(nm,q): e=empty('m_'+nm,p=m); decal(e,q,name='mo'); F['mouth'][nm]=e
    ln=lambda pts,t=.017:[(pen([(x*mw,z) for x,z in pts],t),k,1)]
    add('smile',ln([(.125*u,.050*u*u-.030) for u in U])); add('flat',ln([(.085*u,.004*math.sin(3*u)) for u in U])); add('frown',ln([(.11*u,-.045*u*u+.02) for u in U])); add('smirk',ln([(.11*u+.02,.02*u+.030*max(0,u)**2-.012*(1-u*u)) for u in U]))
    def op(nm,a,h_,top,tt=.032,tg=1):
        """open: upper lip nearly straight, lower lip round"""
        up=[(a*u*mw,top*u*u) for u in U]; lo=lambda s_:[(a*math.cos(t)*mw*s_,top*abs(math.cos(t))-h_*math.sin(t)**.85*s_) for t in[math.pi*i/20 for i in range(1,20)]]; rim=[(x*1.10,z+.010) for x,z in up]+[(x*1.10,z-.012) for x,z in lo(1.0)]
        q=[(rim,k,1),(up+lo(1.),dk,2)]
        if tg: q.append(([(a*.62*mw*math.cos(t),-h_*.93+h_*.40*math.sin(t)) for t in[math.pi*i/14 for i in range(15)]]+[(a*.62*mw*math.cos(t),-h_*.93+h_*.06*math.sin(t)*-1) for t in[math.pi*i/14 for i in range(13,0,-1)]],red,3))
        if tt: q.append(([(a*.93*u*mw,top*u*u*.86-.001) for u in U]+[(a*.86*u*mw,top*u*u*.8-tt) for u in U[::-1]],w,4))
        add(nm,q)
    op('talk',.080,.085,.004,.022); op('wide',.125,.165,.018,.036); op('grin',.150,.105,.034,.040); add('oh',[(arc(0,-.045,.062*mw,.075,0,360)[:-1],k,1),(arc(0,-.047,.048*mw,.060,0,360)[:-1],dk,2)])
    gr=[(.135*mw*math.cos(t)*(abs(math.cos(t))**-.35 if abs(math.cos(t))>.01 else 1),.045*math.sin(t)-.005) for t in[math.pi*i/14 for i in range(28)]]; add('gritt',[(gr,k,1),([(x*.90,z*.76-.001) for x,z in gr],w,2),(pen([(-.118*mw,-.006),(.118*mw,-.006)],.009),k,3)]+[(pen([(x*mw,-.036),(x*mw,.026)],.008),k,3) for x in(-.07,-.024,.024,.07)])
    F['m']=m; return C
MOODS={k:v for k,v in _pe.MOODS.items()}
def face_act(C,n,mood=None,gaze=None,T={}):
    """The drawn face, two-frame changes like a cartoon; blinks and small eye movements by itself"""
    F=getattr(C,'F',None)
    if not F: return
    mt=T.get('mouth',[(1,.2)]); ks=mood or [(1,'happy' if max(v for _,v in mt)<1.2 else 'joy')]; rn=random.Random(sum(map(ord,C.J['root'].name))+n); bl=[]; f=rn.randint(14,50)
    while f<n: bl.append(f); f+=rn.choice((5,46,60,74,88,100))
    own='blink' in T; sac=[]; f=1
    while f<n: sac.append((f,rn.uniform(-.22,.22),rn.uniform(-.12,.12))); f+=rn.randint(22,60)
    prev=None
    for f in range(1,n+1):
        i=max([0]+[k for k,(a,_) in enumerate(ks) if a<=f]); a,nm=ks[i]; v=MOODS[nm]; p=MOODS[ks[i-1][1]] if i else v; u=ease((f-a+1)/4) if i else 1.; up,ti,ld=[p[q]+(v[q]-p[q])*u for q in(0,1,2)]; sz=p[5]+(v[5]-p[5])*u
        m=track(mt,f); shut,loud=v[3],v[4]; w=shut if m<.36 else ('talk' if m<.95 and loud!='oh' else loud); zz=max(.75,min(1.25,.55+m*.45)) if w in('talk','wide','grin','oh') else 1.
        if w!=prev:
            for q,e in F['mouth'].items(): [(setattr(o,'hide_render',q!=w),setattr(o,'hide_viewport',q!=w),o.keyframe_insert('hide_render',frame=f),o.keyframe_insert('hide_viewport',frame=f)) for o in e.children]
            prev=w
        key(F['mouth'][w],'scale',(1,1,zz),f)
        if own: z=track(T['blink'],f); cl=max(0,min(1,(.05-z)/.2-.15)) if C.kind=='barry' else 1-min(1,max(0,z))
        else: d=min([abs(f-b) for b in bl]+[9]); cl=1. if d==0 else .62 if d==1 else 0.
        cl=max(cl,min(.9,ld*.8)); g=track(gaze,f) if gaze else (0,0); s_=next(((x,z) for q,x,z in reversed(sac) if q<=f),(0,0)); gx=max(-1.15,min(1.15,g[0]+s_[0])); gz=max(-1,min(1,g[1]+s_[1]))
        for s,e,p_,l,b,cz,bz in F['eye']:
            e_=min(1.10,1+(sz-1)*.6); key(e,'scale',(1,1,e_),f); lim=.050; key(p_,'rotation_euler',(0,0,lim*gx/RF),f); key(p_,'location',(0,0,.022*gz),f)
            vis=cl>.04; o_=l.children; [(setattr(o,'hide_render',not vis),setattr(o,'hide_viewport',not vis),o.keyframe_insert('hide_render',frame=f),o.keyframe_insert('hide_viewport',frame=f)) for o in o_]; key(l,'location',(0,0,.100-.172*cl),f)
            t_=D(s*ti*-1)*.9; key(b,'location',(0,0,bz+up*.75-.035*(cl if cl>.5 else 0)),f); key(b,'rotation_euler',(0,t_,s*F['ex']/RF),f)
# ------------------------------------------------------------------ people
SK=(255,205,158)
def fbody(name,top,arm,leg,sk,shoe=(74,42,26),sole=(232,220,200),p=None,cuff=-.28,short=False):
    """colours in, joints out: same names as every other body here"""
    c=lambda q,n,ro=.55,sp=.3:flat(n,q,ro,sp) if not hasattr(q,'node_tree') else q
    root=empty(name,p=p); hip=empty('hip',(0,0,2),root); to=empty('torso',(0,0,0),hip); head=empty('head',(0,0,2.03),to); J=dict(root=root,hip=hip,torso=to,head=head)
    for s,k in((-1,'L'),(1,'R')):
        sh=empty('sh'+k,(s*r.SX,0,r.SZ-2),to); el=empty('el'+k,(0,0,-r.L1),sh); hd=empty('hd'+k,(0,0,-r.L2),el); hp=empty('hp'+k,(s*r.HX,0,0),hip); kn=empty('kn'+k,(0,0,-UL),hp); ft=empty('ft'+k,(0,0,-LL),kn); tt=empty('to'+k,(0,-.4,0),ft); J.update({'sh'+k:sh,'el'+k:el,'hd'+k:hd,'hp'+k:hp,'kn'+k:kn,'ft'+k:ft,'to'+k:tt})
    bpy.context.view_layer.update(); A_=bpy.data.armatures.new('rig'); a_=link(bpy.data.objects.new('rig',A_),root); a_.hide_render=True; J['arm']=a_; bpy.context.view_layer.objects.active=a_; bpy.ops.object.mode_set(mode='EDIT'); W=root.matrix_world.inverted()
    for n,o in list(J.items()):
        if n in('root','arm'): continue
        b=A_.edit_bones.new(n); q=(W@o.matrix_world).translation; b.head=q; b.tail=q+Vector((0,.3,0)); b.roll=0
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,b in a_.pose.bones.items(): q=b.constraints.new('COPY_TRANSFORMS'); q.target=J[n]
    S=c(sk,'skin',.38,.45); T=c(top,'top'); A=c(arm,'arm'); G=c(leg,'leg'); B=c(shoe,'shoe',.42,.45); O=c(sole,'sole',.6); pbox((2,1,2),T,(0,0,1),to,.055,4); J['skin'],J['mats']=S,[T,G,A]
    for s,k in((-1,'L'),(1,'R')): limb(J,k,1,s*r.SX,r.SZ+.48,r.SZ-r.L1,r.SZ-1.52,1.,[.28],A if not short else A,[A,S] if not short else [S,S]); limb(J,k,0,s*.5,2.,2-UL,0.,.99,[.60,.92],G,[G,B,O])
    return J
def head(J,sk):
    h=J['head']; S=sk; lathe([(1e-4,0),(.40,0),(.50,.03),(.565,.10),(.585,.20),(.585,.98),(.56,1.08),(.49,1.15),(.38,1.18),(1e-4,1.18)],S,(0,0,0),h,seg=64); lathe([(.36,-.12),(.36,.06)],S,(0,0,0),h,seg=40); return h
def fringe(h,m,k=15,cap=True,front=((-.42,-.12,-.30),(-.20,-.16,-.17),(.04,.12,-.14),(.26,.14,-.17),(.46,.09,-.30)),low=.42):
    if cap: lathe([(.612,.60),(.65,.66),(.665,.95),(.60,1.16),(1e-4,1.24)],m,(0,.185,0),h,seg=48)
    for j in range(k): a=-14+208*j/(k-1); c,s_=math.cos(D(a)),math.sin(D(a)); lock(h,m,(c*.40,s_*.40+.05,1.12),(c*.76,s_*.74+.10,1.02),(c*.66,s_*.64+.10,low+.12*(j%2)),.20,.10)
    for x,dx,dz in front: lock(h,m,(x*.6,-.36,1.20),(x*1.1,-.80,1.16),(x+dx,-.62,1.12+dz),.20,.09)
def tash(h,m,k=1.):
    for s in(-1,1): lock(h,m,(0,-.605,.405),(s*.27*k,-.70,.25),(s*.47*k,-.47,.47),.095,.085); ball(.088,m,(s*.055,-.62,.39),h,(1.1,.75,.85))
def bow_(T,c=(214,38,40),c2=(166,22,28)):
    R_=flat('bow',c,.4)
    for s in(-1,1): pbox((.30,.12,.27),R_,(s*.20,-.60,1.80),T,.05,4,taper=lambda x,y,z,s=s:(x,y,z*(.45 if x*s<0 else 1.15)))
    pbox((.13,.14,.16),flat('bow2',c2,.4),(0,-.615,1.80),T,.04)
def collar(T,m):
    for s in(-1,1): pbox((.50,.10,.20),m,(s*.27,-.50,1.985),T,.035,3,(-14,s*20,0))
def dummies(C,h):
    """The old joints of the face stay as empty names, so act() still finds them"""
    C.eyes=[(s,empty('oe',(0,0,0),h),empty('ol',p=h),empty('ob',p=h)) for s in(-1,1)] if C.kind=='barry' else [(empty('oe',p=h),(1,1,1)) for s in(-1,1)]; C.mouth=empty('om',p=h); C.mus=empty('omu',p=h); C.beard=empty('obe',p=h); C.mouths=None; C.done=1; C.fitted=1
def fbarry():
    W=(246,242,234); J=fbody('Barry',W,W,(46,62,108),SK); C=Char(); C.J=J; C.kind='barry'; T=J['torso']; h=head(J,J['skin']); w=flat('top',W,.55,.3); G=flat('g',(32,128,64),.5,.35); Gd=flat('gd',(22,96,48),.5,.35); Go=flat('go',(244,194,70),.3,.6)
    P=lambda s,m,l,b=.025,q=3,rot=(0,0,0):pbox(s,m,l,T,b,q,rot)
    P((1.42,.07,1.20),G,(0,-.525,.86),.03); P((2.08,1.08,.62),G,(0,0,.33),.05,4); P((2.12,1.12,.13),Gd,(0,0,.66),.03); P((.72,.07,.44),Gd,(0,-.575,1.0),.03); P((.05,.05,.40),Go,(-.20,-.62,1.18),.012,2,(0,6,0))
    for s in(-1,1): P((.22,.06,.62),G,(s*.58,-.525,1.72)); P((.22,1.10,.06),G,(s*.58,0,2.02)); P((.22,.06,1.50),G,(s*.58,.525,1.27)); ball(.075,Go,(s*.58,-.575,1.36),T,(1,.6,1))
    collar(T,w); bow_(T); dummies(C,h); face(C,h,J['skin'],mz=.215); fringe(h,flat('hair',(112,58,28),.42,.4)); tash(h,flat('tash',(74,36,18),.40,.4)); C.hat=bowler(h,1.10,.60,.60,flat('hat',(28,112,56),.5,.35),flat('band',(238,186,64),.42),tilt=(-7,7,0),p=(.02,.06,0))
    hz=empty('hatk',(.02,.06,1.10),h); C.hat.parent=hz; C.hat.location=(0,0,0); C.hat.matrix_parent_inverse=Matrix(); q=C.hat; q.rotation_euler=[D(-7),D(7),0]
    wa=empty('watch',(0,-.35,-.3),J['hdR']); wr,wp=kit.clockface(wa,.42,mini=True); C.tgt=empty('wt'); C.tgt.rotation_euler=(D(90),0,0); c=wa.constraints.new('COPY_ROTATION'); c.target=C.tgt; C.watch=wa; C.hands=wp['hands']; return C
# ------------------------------------------------------------------ walking: numbers, like gait.py
FG=dict(n=24,S=3.5,duty=.54,lean=2,arm=44,fwd=4,el=3,elx=12,out=2.5,yaw=7,tw=10,roll=4.2,cr=1.2,sway=.10,dip=.02,nod=2.0,hd=0,kb=10,kt=5,clr=.02,late=.045,bob=0,air=0)
GF=dict(Walk={},Big={},Mid=dict(S=3.0),Proud=dict(n=27,S=3.1,lean=-5,arm=36,elx=26,out=7,roll=5.5,hd=-5,tw=13,kt=16),Sad=dict(n=36,S=1.9,duty=.62,lean=9,arm=12,elx=5,out=1,roll=3,yaw=4,tw=4,hd=17,nod=3,dip=.05,sway=.12,clr=.03,kb=8,kt=4),
 Hurry=dict(n=16,S=3.3,duty=.52,lean=10,arm=46,el=58,elx=20,roll=3.4,tw=13,dip=.09,kb=30,kt=22,clr=.10,hd=-6),Sneak=dict(n=42,S=2.4,duty=.62,lean=16,arm=10,fwd=44,el=66,elx=8,out=8,roll=4,dip=.18,kb=20,kt=52,clr=.42,hd=-12,nod=4),March=dict(n=23,S=2.7,arm=46,elx=46,lean=-3,kt=52,kb=18,clr=.34,hd=-3),
 Kid=dict(n=17,S=2.9,arm=40,el=14,elx=24,out=12,roll=6,yaw=10,tw=13,dip=.10,kb=30,kt=22,clr=.12,nod=5),Run=dict(n=13,S=6.6,duty=.36,lean=13,arm=66,fwd=2,el=74,elx=16,out=5,yaw=9,tw=15,roll=2.5,sway=.03,dip=.10,kb=78,kt=30,clr=.16,nod=3,hd=-8,bob=.20,air=1))
def make(nm):
    g=dict(FG,**GF[nm]); n=g['n']; du=g['duty']; S=g['S']; tau=2*math.pi; Q=np.zeros((n+1,len(r.JO),4)); H=np.zeros((n+1,3)); la=g['late']; th=math.degrees(math.asin(min(.8,S*du/4.1)))
    for i in range(n):
        cs=lambda l=0.:math.cos(tau*(i/n-l)); sn=lambda l=0.:math.sin(tau*(i/n-l)); c2=lambda f:math.cos(2*tau*(i/n-f)); mid=du/2
        # i=0: the right foot lands. The hips rise on the swinging side, turn with the front leg, the chest turns against them
        rl=g['roll']*math.cos(tau*(i/n-mid)); yw=g['yaw']*cs(.02); hp=qm(ax((0,0,1),yw),ax((0,1,0),-rl*.0)); tw=-g['tw']*cs(.02+la*.6); ch=qm(ax((0,0,1),tw),qm(ax((0,1,0),rl),ax((1,0,0),g['lean']+g['nod']*.5*c2(.10)))); hd=qm(ax((0,0,1),tw*.15),qm(ax((0,1,0),rl*.35),ax((1,0,0),g['hd']+g['lean']*.2+g['nod']*c2(.15)))); q=dict(hips=hp,sp1=hp,sp2=ch,chest=ch,neck=hd,head=hd)
        for k,s in SG.items():
            a=-s*cs(.02+la); u=.5-.5*s*cs(.02+la*2.4); R1=ax((0,1,0),90*s); sw=ax((1,0,0),-(g['fwd']+g['arm']*a)); up=qm(ax((0,0,1),tw*.5),qm(ax((0,1,0),-s*g['out']+rl),sw)); fo=qm(up,qm(ax((0,0,1),s*8*u*min(1,g['el']/30)),ax((1,0,0),-(g['el']+g['elx']*u*u)))); q['cl'+k]=ch; q['ua'+k]=qm(up,R1); q['fa'+k]=q['ha'+k]=qm(fo,R1)
            p=(i/n+(0 if k=='R' else .5))%1; an=math.degrees(math.asin(max(-.95,min(.95,(S*p-S*du/2)/2)))) if p<du else th*math.cos(math.pi*(p-du)/(1-du)); q['th'+k]=q['sn'+k]=q['ft'+k]=q['to'+k]=ax((1,0,0),an)
        z=.035+g['bob']*(.5-.5*math.cos(2*tau*(i/n-mid)))-g['dip']*(max(0,math.sin(2*tau*(i/n-.0)))**1.5 if not g['air'] else 1-abs(2*((2*(i/n-mid)+.5)%1-.5)))
        Q[i]=[q[j] for j in r.JO]; H[i]=(g['sway']*math.cos(tau*(i/n-mid)),0,z)
    Q[n]=Q[0]; H[n]=H[0]; r._C[nm]=(Q,H); r._S[nm]=(S,int(round(n*(du/2+.0)))); r._G[nm]=g; return Q,H
# ------------------------------------------------------------------ the legs: blocks standing on the ground
_t=np.radians(np.linspace(-60,60,481)); _d=np.where(_t>=0,HD-HD*np.cos(_t),-(HD-HD*np.cos(_t)))+(UL+LL)*np.sin(_t); _h=(UL+LL)*np.cos(_t)+HD*np.abs(np.sin(_t))
_b=np.radians(np.linspace(-70,85,621)); _ky=np.where(_b>=0,HD-HD*np.cos(_b),-(HD-HD*np.cos(_b)))+LL*np.sin(_b); _kz=LL*np.cos(_b)+HD*np.abs(np.sin(_b))
def straight(d): return float(np.interp(d,_d,_h)),float(np.interp(d,_d,_t))
def stand(d,h):
    """hip d ahead of the foot's place and h above the ground -> lean of thigh and shin (plus: top ahead)"""
    hs,ts=straight(d); sl=hs-h
    if sl<=.015: return ts,ts
    f=np.hypot(d-_ky,h-_kz)-UL; j=np.where((f[:-1]<0)!=(f[1:]<0))[0]
    if len(j)==0: return ts,ts
    i=j[-1]; u=f[i]/(f[i]-f[i+1]); b=_b[i]+(_b[i+1]-_b[i])*u; kx,kz=np.interp(b,_b,_ky),np.interp(b,_b,_kz); a=math.atan2(d-kx,h-kz); w=ss(.055,.13,sl); return ts+(a-ts)*w,ts+(b-ts)*w
def low(h,a,b): return h-UL*math.cos(a)-LL*math.cos(b)-HD*abs(math.sin(b))
def yawof(q): v=qr(q,(0,-1,0)); return math.degrees(math.atan2(v[0],-v[1]))
def fk(s,Q,H,x,y):
    q=r.yawq(y); Q=qm(np.broadcast_to(q,Q.shape),Q); P={}; P['p0']=np.array([x[0],x[1],2.])+qr(q,H); g=lambda n:Q[I[n]]
    for k,a in SG.items(): P['hp'+k]=P['p0']+qr(r.yawq(yawof(g('hips'))*.6+y*.4 if 0 else yawof(g('hips'))),(a*r.HX,0,0)); P['kn'+k]=P['hp'+k]+qr(g('th'+k),(0,0,-UL)); P['ft'+k]=P['kn'+k]+qr(g('sn'+k),(0,0,-LL)); P['ball'+k]=P['ft'+k]+np.array([0,0,0]); P['heel'+k]=P['ball'+k]
    _up(P,Q); return Q,P
def tilt(Q,k): return float(qr(Q[I['chest']],(SG[k]*r.HX,0,0))[2])           # the body leans over the standing leg and lifts the other hip
def _up(P,Q):
    c=Q[I['chest']]; P['chest']=P['p0']+qr(c,(0,0,1.)); P['head']=P['chest']+qr(c,(0,0,1.03))
    for k,a in SG.items(): P['sh'+k]=P['chest']+qr(c,(a*r.SX,0,r.SZ-3.)); P['el'+k]=P['sh'+k]+qr(Q[I['ua'+k]],(a*r.L1,0,0)); P['hd'+k]=P['el'+k]+qr(Q[I['fa'+k]],(a*r.L2,0,0))
def solve(s):
    n=s.n; F=[]
    for f in range(n+1): Q,H=s.pose(f); x,y=s.root(f); F.append(s.fk(Q,H,x,y))
    s._soft(F); D_=s.feet(F); air=lambda k,f:isinstance(s.lock[k][f][0],str); fd=lambda yy:np.array([math.sin(D(yy)),-math.cos(D(yy)),0]); sd=lambda yy:np.array([math.cos(D(yy)),math.sin(D(yy)),0])
    # how high the hips may ride: as high as the standing legs allow
    ww=[min(1,s.w_walk(f)*1.5) for f in range(n+1)]; tl=lambda k,q:tilt(F[q][0],k)*ww[q]; want=np.array([F[f][1]['p0'][2] for f in range(n+1)]); cap=np.full(n+1,9.)
    if not getattr(s,'sit',False):
        for f in range(n+1):
            for k in'LR':
                if air(k,f): continue
                p,yy=s.lock[k][f]; v=F[f][1]['hp'+k]-np.array([*p,0]); d,l=v@fd(yy),v@sd(yy); h=straight(d)[0]; cap[f]=min(cap[f],math.sqrt(max(.2,h*h-l*l))-tl(k,f))
        g=np.exp(-(np.arange(-3,4)/1.)**2/2); g/=g.sum(); z=np.minimum(want,cap); m=np.array([z[max(0,i-1):i+2].min() for i in range(n+1)]); z=np.minimum(np.convolve(np.r_[[m[0]]*3,m,[m[-1]]*3],g,'valid')+.012,cap+.006)
    else: z=want
    zh=lambda k,q:z[q]+tl(k,q); st={k:{} for k in'LR'}
    for f in range(n+1):
        Q,P=F[f]; P['p0']=P['p0'].copy(); P['p0'][2]=z[f]; [P['hp'+k].__setitem__(2,zh(k,f)) for k in'LR']; _up(P,Q)
        for k in'LR':
            if not air(k,f): p,yy=s.lock[k][f]; v=P['hp'+k]-np.array([*p,0]); d,l=v@fd(yy),v@sd(yy); st[k][f]=(*stand(d,zh(k,f)),math.atan2(l,z[f]),yy)
    def state(k,f): i=max(0,min(n,f)); return st[k].get(i)
    s.clear=9.
    for k in'LR':
        f=0
        while f<=n:
            if not air(k,f): f+=1; continue
            _,a,b,p0,t0,kind,_u=s.lock[k][f]; w_=next((w for w in s.W if w['f0']<=f<=w['f1']),None); G=r._G.get(w_['nm'],FG) if w_ else dict(FG,kb=9,kt=4,clr=.035); A=st[k].get(a)
            if b<=n:
                B=st[k].get(b)
                if B is None:                                               # lands in the frame after: solve it for where it will be
                    p,yy=t0; v=F[b][1]['hp'+k]-np.array([*p,0]); d,l=v@fd(yy),v@sd(yy); B=(*stand(d,zh(k,b)),math.atan2(l,z[b]),yy)
            else: v=F[n][1]['hp'+k]-np.array([*t0[0],0]); yy=t0[1]; d,l=v@fd(yy),v@sd(yy); B=(*stand(d,zh(k,n)),math.atan2(l,z[n]),yy)
            if A is None: A=B
            dy=(B[3]-A[3]+180)%360-180; far=np.linalg.norm(np.array(t0[0])-np.array(p0[0]))>.75; e=min(n,b-1); lift=[]; rows=[]
            for q in range(f,e+1):
                u=(q-a)/(b-a); c=u*u*(3-2*u); vv=min(1,.35+.65*s.w_walk(q)) if kind else 1.; up1=math.sin(math.pi*min(1,u/.76))**1.5 if u<.76 else 0.; up2=math.sin(math.pi*u**1.35)**1.3; ga=A[0]+(B[0]-A[0])*c-D(G['kt']*vv)*up2; be=A[1]+(B[1]-A[1])*c+D(G['kb']*vv)*up1; c_=G['clr']*vv*math.sin(math.pi*u)**.8*.8; t=0.
                while low(zh(k,q),ga-t,be)<(c_ if kind or far else -.03) and t<1.3: t+=.015
                lift.append(t); rows.append([ga,be,A[2]+(B[2]-A[2])*c,A[3]+dy*(c if kind else ease(min(1,u/.55))),c_])
            L=np.array(lift); L=np.maximum(np.convolve(np.r_[0,L,0],[.25,.5,.25],'valid'),L*.75)
            for q,(ga,be,la,yy,c_),t in zip(range(f,e+1),rows,L): st[k][q]=(ga-t,be,la,yy); s.clear=min(s.clear,low(zh(k,q),ga-t,be)) if 1 else 0
            f=e+1
    s.out=[]; s.state=st
    for f in range(n+1):
        Q,P=F[f]; Q=Q.copy()
        for k in'LR': ga,be,la,yy=st[k][f]; o=qm(r.yawq(yy),ax((0,1,0),math.degrees(la))); Q[I['th'+k]]=qm(o,ax((1,0,0),math.degrees(ga))); Q[I['sn'+k]]=Q[I['ft'+k]]=Q[I['to'+k]]=qm(o,ax((1,0,0),math.degrees(be))); P['kn'+k]=P['hp'+k]+qr(Q[I['th'+k]],(0,0,-UL)); P['ft'+k]=P['kn'+k]+qr(Q[I['sn'+k]],(0,0,-LL)); P['ball'+k]=P['ft'+k]+qr(Q[I['sn'+k]],(0,-HD,0)); P['heel'+k]=P['ft'+k]+qr(Q[I['sn'+k]],(0,HD,0))
        s.out.append((Q,P))
    s._look(); [s._reach(*q) for q in s.R]; arms(s); return s
def arms(s):
    """Block arms fold like a hinge: the upper arm turns about itself until the fold lies along one of its sides; no fold sharper than the block allows"""
    n=s.n
    for k,a in SG.items():
        tw=[]; keep=[]; base=None; pc=None; last=0.
        for f in range(n+1):
            Q,P=s.out[f]; c=Q[I['chest']]; u=qr(Q[I['ua'+k]],(a,0,0)); v=qr(Q[I['fa'+k]],(a,0,0)); A=math.degrees(math.acos(max(-1,min(1,u@v))))
            if A>112: x=np.cross(u,v); v=qr(ax(x,112),u); A=112
            w=qm(between(qr(c,(0,0,-1.)),u),c)
            if base is not None:                                            # carried along from the frame before, pulled back to the natural turn: no flips overhead
                t=qm(qm(between(qr(base,(0,0,-1.)),u),qm(c,qc(pc))) if 0 else between(qr(base,(0,0,-1.)),u),base); hi=ss(-.2,.75,qr(qc(c),u)[2]); w=slerp(t,w,1-hi*.97)
            d=qr(qc(w),v); ph=math.degrees(math.atan2(d[1],d[0])); t0=((ph+45)%90)-45; t0=min((t0-90,t0,t0+90),key=lambda q:abs(q-last)); t=t0*ss(14,55,A); last=t0 if A>25 else last*.9; tw.append(t); keep.append((w,v)); base,pc=w,c
        g=np.exp(-(np.arange(-5,6)/2.)**2/2); g/=g.sum(); tw=np.convolve(np.r_[[tw[0]]*5,tw,[tw[-1]]*5],g,'valid')
        for f,((w,v),t) in enumerate(zip(keep,tw)): Q,P=s.out[f]; up=qm(w,ax((0,0,1),t)); fo=qm(between(qr(up,(0,0,-1.)),v),up); s.arm[k].append((up,fo)); P['el'+k]=P['sh'+k]+qr(up,(0,0,-r.L1)); P['hd'+k]=P['el'+k]+qr(fo,(0,0,-r.L2))
def bake(s):
    s.arm=dict(L=[],R=[]); s.solve(); J=s.C.J; s.M={}; prev={}; sc=J['root'].scale[0]; mk=lambda q,p:Matrix.LocRotScale(Vector(p),Quaternion(q),None); par=dict(hip='root',torso='hip',head='torso',**{a+k:b+(k if b not in('torso','hip') else '') for k in'LR' for a,b in(('sh','torso'),('el','sh'),('hd','el'),('hp','hip'),('kn','hp'),('ft','kn'),('to','ft'))})
    for f in range(1,s.n+1):
        Q,P=s.out[f]; x,y=s.root(f); g=lambda n:Q[I[n]]; M=dict(root=mk(r.yawq(y),(*x,s.up(f) if s.up else 0)),hip=mk(g('hips'),P['p0']),torso=mk(g('chest'),P['p0']),head=mk(g('head'),P['head'])); dn=M['root'].translation.z
        for k in'LR':
            up,fo=s.arm[k][f]; M['sh'+k]=mk(up,P['sh'+k]); M['el'+k]=mk(fo,P['el'+k]); M['hd'+k]=mk(fo,P['hd'+k]); M['hp'+k]=mk(g('th'+k),P['hp'+k]); M['kn'+k]=mk(g('sn'+k),P['kn'+k]); M['ft'+k]=mk(g('sn'+k),P['ft'+k]); M['to'+k]=mk(g('sn'+k),P['ball'+k]); fold(J,'sh'+k,f,up,fo); fold(J,'hp'+k,f,g('th'+k),g('sn'+k))
        for q in M: M[q].translation.z+=dn if q!='root' else 0
        s.M[f]=M
        for nm,m in M.items():
            if nm=='root': m=m.copy(); m.translation=m.translation*sc
            else: m=M[par[nm]].inverted()@m
            e=m.to_euler('XYZ',prev[nm]) if nm in prev else m.to_euler('XYZ'); prev[nm]=e.copy(); o=J[nm]; o.location=m.translation; o.rotation_euler=e; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    return s
def check(s):
    """Numbers: does the edge a foot stands on stay put, does anything sink into the ground, do the joints jump"""
    for k in'LR':
        sl=[0.]; lo=[9.]; gap=[0.]
        for f in range(1,s.n):
            a,b=[s.out[q][1] for q in(f,f+1)]; e='ball' if a['ball'+k][2]<a['heel'+k][2] else 'heel'; lo.append(min(a['ball'+k][2],a['heel'+k][2]))
            if not isinstance(s.lock[k][f][0],str):
                gap.append(lo[-1])
                if not isinstance(s.lock[k][f+1][0],str): sl.append(np.linalg.norm((b[e+k]-a[e+k])[:2]))
        print('foot',k,'slide %.3f'%max(sl),'lowest %.3f'%min(lo),'gap standing %.3f'%max(gap),'steps',sum(1 for q in s.steps if q[0]==k))
    for j in('p0','head','hdL','hdR','elL','elR','knL','knR','ftL','ftR'): x=np.array([o[1][j] for o in s.out[1:]]); a=np.linalg.norm(x[2:]-2*x[1:-1]+x[:-2],axis=1); i=np.argsort(-a)[:3]; print('%-5s jerk'%j,[(int(q)+2,round(float(a[q]),2)) for q in i])
def refk(s,f): Q,P=s.out[f]; _up(P,Q)
def seat(C,n):
    """people whose legs are set by hand (sitting): fold the knees to match"""
    J=C.J
    for f in range(1,n+1):
        bpy.context.scene.frame_set(f); e=lambda o:np.array([*o.rotation_euler.to_quaternion()])
        for k in'LR': fold(J,'hp'+k,f,np.array([1.,0,0,0]),e(J['kn'+k]))
r.Mo.fk=fk; r.Mo.solve=solve; r.Mo.bake=bake; r.Mo._refk=refk; r.Mo.grip=lambda s,k:np.zeros(3); r.check=check
# ------------------------------------------------------------------ the town
def hair_curls(h,m,big=1.):
    rn=random.Random(4)
    for i in range(46): a=i*2.4; q=math.sqrt((i+.5)/46); el=(1-q)*90-8; x,y,z=math.cos(a)*math.cos(D(el)),math.sin(a)*math.cos(D(el)),math.sin(D(el)); (y<-.52 and z<.30) or ball(.185*big*rn.uniform(.88,1.12),m,(x*.60,y*.58+.10,.86+z*.46),h,seg=12)
    lathe([(.60,.50),(.66,.60),(.67,.95),(.58,1.18),(1e-4,1.26)],m,(0,.16,0),h,seg=32)
def hair_swept(h,m,s=1):
    fringe(h,m,front=(),low=.62)
    for i in range(7): x=-.46+.15*i; lock(h,m,(s*(x-.10),.10,1.18),(s*(x-.02),-.62,1.42),(s*(x+.30),-.62,1.02+.035*i),.19,.12)
def hair_spiky(h,m):
    fringe(h,m,front=(),low=.56); rn=random.Random(2)
    for i in range(6): x=-.45+.18*i; lock(h,m,(x*.7,-.10,1.12),(x*1.0,-.66,1.42),(x*1.25+rn.uniform(-.05,.05),-.80,1.50+.10*(i%2)),.17,.12)
    for i in range(9): a=i*2.4; r_=.18+.045*i; lock(h,m,(r_*math.cos(a)*.6,.1+r_*math.sin(a)*.6,1.14),(r_*math.cos(a),.1+r_*math.sin(a),1.44),(r_*math.cos(a)*1.7,.1+r_*math.sin(a)*1.6,1.60),.17,.13)
def hair_long(h,m,low=-.25,s=1):
    lathe([(.60,.55),(.66,.62),(.68,.95),(.60,1.18),(1e-4,1.27)],m,(0,.15,0),h,seg=48)
    for j in range(17): a=-22+224*j/16; c,s_=math.cos(D(a)),math.sin(D(a)); lock(h,m,(c*.40,s_*.40+.05,1.14),(c*.80,s_*.78+.10,.80),(c*.64,s_*.60+.12,low+.08*(j%2)),.23,.12)
    for i in range(6): x=-.44+.16*i; lock(h,m,(s*(x*.5),-.05,1.20),(s*(x-.02),-.80,1.22),(s*(x*1.15+.10),-.60,.84+.05*abs(i-2)),.18,.09)
def hair_bun(h,m): fringe(h,m,front=((-.40,-.10,-.24),(-.18,-.20,-.16),(.10,.22,-.14),(.38,.14,-.24)),low=.66); ball(.30,m,(0,.62,1.16),h); ball(.12,m,(0,.40,1.10),h)
def glasses(h,m):
    for s in(-1,1): e=onface('gl',s*.216,.565,h); lathe([(.150,-.015),(.175,-.02),(.180,0),(.175,.02),(.150,.015),(.150,-.015)],m,(0,-RF-.05,0),e,seg=32,rot=(D(90),0,0))
    pbox((.10,.03,.03),m,(0,-RF-.075,.585),h,.01,2)
def plates(T,m,front=(),b=.025): return [pbox(s,m,l,T,b,3,ro) for s,l,ro in front]
def vest(T,m,w=.60):
    """open jacket: two fronts, back, shoulders"""
    for s in(-1,1): pbox((w,.07,1.86),m,(s*(1.03-w/2),-.525,1.03),T,.03); pbox((w,1.12,.06),m,(s*(1.03-w/2),0,2.02),T,.025); pbox((.06,1.12,1.86),m,(s*1.02,0,1.03),T,.025)
    pbox((2.10,.07,1.90),m,(0,.525,1.05),T,.03)
DARK=(134,84,52); YEL=(255,214,74); PALE=(255,219,186)
LOOK=dict(
 tom=dict(top=(40,140,136),leg=(120,88,60),sk=SK),teacher=dict(top=(246,240,228),arm=(150,104,66),leg=(58,56,74),sk=PALE),kev=dict(top=(70,132,214),leg=(52,70,116),sk=YEL),zed=dict(top=(122,72,176),leg=(48,50,66),sk=DARK),
 nell=dict(top=(132,118,196),leg=(74,66,128),low=(236,232,246),sk=PALE),mayor=dict(top=(150,40,52),leg=(44,42,58),sk=PALE),baker=dict(top=(250,246,238),leg=(96,110,140),sk=PALE),gym=dict(top=(222,60,52),arm=SK,leg=(40,44,60),sk=SK),nan=dict(top=(240,226,200),arm=(156,120,190),leg=(156,120,190),low=(246,232,214),sk=PALE))
W_=[dict(top=(236,120,70),leg=(60,80,120),sk=PALE),dict(top=(90,160,90),leg=(90,70,54),sk=DARK),dict(top=(90,150,214),leg=(70,64,80),sk=SK),dict(top=(214,176,70),leg=(60,74,96),sk=PALE),dict(top=(196,92,130),leg=(66,66,92),sk=DARK),dict(top=(120,110,190),leg=(80,84,60),sk=SK)]
def rgb(m): c=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value; return tuple(int(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in(min(1,max(0,q)) for q in c[:3]))
HAIR=dict(nell=(44,50,96),tom=(170,82,36),teacher=(84,54,40),kev=(240,190,70),zed=(38,28,30),mayor=(236,234,230),baker=(176,86,40),gym=(60,40,32),nan=(222,220,224)); WH=[(84,52,34),(40,30,30),(190,104,44),(226,186,96),(48,34,34),(120,72,44)]
def fman(name,top=None,arm=None,leg=None,skin_=None,x=0,y=0,yaw=0,scale=1,price=None,sold=None,wear=None):
    kind=dict(teach='teacher',mum='nan').get(name,name); i=int(kind[1:]) if kind[1:].isdigit() else sum(map(ord,kind)); L=LOOK.get(kind)
    if not L: L=dict(W_[i%6]) if kind[:1]=='w' else dict(top=rgb(top),arm=rgb(arm),leg=rgb(leg),sk=rgb(skin_)) if top else dict(W_[i%6])
    J=fbody(name,L['top'],L.get('arm',L['top']),L['leg'],L['sk'],short=False); T=J['torso']; C=Char(); C.J=J; C.kind='noob'; h=head(J,J['skin']); dummies(C,h); hc=HAIR.get(kind,WH[i%6]); hm=flat('hr',hc,.42,.4); F=lambda c,ro=.5:flat('cl',c,ro,.35); w=F((246,242,234)); go=flat('go',(244,194,70),.3,.6); wom=kind in('teacher','nan','nell') or (kind not in LOOK and i%2==0)
    face(C,h,J['skin'],brow=tuple(int(v*.6) for v in hc) if kind not in('mayor','nan') else (150,146,146),mz=.27 if kind not in('mayor','baker') else .215,mw=.92,lash=wom)
    P=lambda s,m,l,b=.025,ro=(0,0,0):pbox(s,m,l,T,b,3,ro)
    if kind=='tom':
        hair_swept(h,hm); le=F((104,62,36))
        for s in(-1,1): P((.18,.05,1.98),le,(s*.60,-.515,1.0)); P((.18,1.08,.05),le,(s*.60,0,2.015)); P((.18,.05,1.98),le,(s*.60,.515,1.0)); collar(T,F((30,112,110)))
        P((2.05,1.05,.18),le,(0,0,.10)); P((.30,.05,.22),go,(0,-.54,.10)); [ball(.04,w,(0,-.51,1.62-.36*q),T,(1,.5,1)) for q in range(3)]
    elif kind=='teacher': hair_bun(h,hm); glasses(h,F((40,34,40),.3)); vest(T,F((150,104,66)),.62); collar(T,w); r_=F((206,52,50)); P((.24,.07,.22),r_,(0,-.56,1.78),.04); P((.28,.06,1.05),r_,(0,-.535,1.18),.03); [ball(.045,go,(.40,-.57,1.0-.3*q),T,(1,.5,1)) for q in range(2)]
    elif kind=='kev': hair_spiky(h,hm); v=F((44,84,150)); vest(T,v,.52); P((.34,.05,.30),F((36,70,128)),(.72,-.57,1.36)); lathe([(.10,0),(.62,.0),(.66,.10),(.62,.20),(.42,.16),(.42,.04)],F((240,240,236)),(0,0,1.96),T,seg=32) if 0 else collar(T,v)
    elif kind=='zed': hair_curls(h,hm); q=F((98,54,148)); P((1.10,.07,.52),q,(0,-.52,.62),.05); P((2.05,1.05,.14),q,(0,0,.08)); [P((.05,.05,.46),w,(s*.16,-.52,1.55),.02) for s in(-1,1)]; kit.tube([(-.62,-.30,2.0),(-.4,-.54,1.90),(0,-.60,1.82),(.4,-.54,1.90),(.62,-.30,2.0),(.60,.40,2.05),(0,.60,2.10),(-.60,.40,2.05),(-.62,-.30,2.0)],.15,q,T)
    elif kind=='mayor':
        fringe(h,hm,front=(),low=.40); tash(h,flat('tash2',(240,238,234),.45),.9); k=F((36,34,46)); e=empty('hat',(0,.04,1.10),h); e.rotation_euler=(D(-5),D(4),0); lathe([(.60,0),(.98,.02),(1.0,.07),(.96,.10),(.62,.09),(.60,.84),(.56,.90),(1e-4,.90)],k,(0,0,0),e,seg=48); lathe([(.615,.10),(.63,.12),(.625,.30),(.61,.32)],F((206,52,50)),(0,0,0),e,seg=48); vest(T,k,.56); collar(T,w); bow_(T,(240,196,70),(200,150,40)); kit.tube([(-.70,-.58,1.75),(-.35,-.62,1.32),(0,-.64,1.15),(.35,-.62,1.32),(.70,-.58,1.75)],.055,go,T); ball(.14,go,(0,-.66,1.06),T,(1,.4,1))
    elif kind=='baker':
        fringe(h,hm,front=(),low=.52); tash(h,flat('tash3',(140,64,28),.42),.72); e=empty('hat',(0,.04,1.06),h); lathe([(.60,0),(.62,.04),(.62,.34),(.60,.38)],w,(0,0,0),e,seg=40); [ball(.34,w,(.36*math.cos(q*1.257),.36*math.sin(q*1.257),.52),e) for q in range(5)]; ball(.42,w,(0,0,.62),e)
        P((1.50,.06,1.30),F((236,206,160)),(0,-.52,.80),.03); P((2.05,1.06,.16),F((214,160,100)),(0,0,.52)); P((.70,.06,.42),F((222,186,136)),(0,-.56,.92)); collar(T,w)
    elif kind=='nell':
        hair_long(h,hm,-.42); G=F((44,72,140)); Gd=F((32,54,110)); sv=flat('sv',(226,230,240),.25,.6); P((1.42,.07,1.20),G,(0,-.525,.86),.03); P((2.08,1.08,.62),G,(0,0,.33),.05); P((2.12,1.12,.13),Gd,(0,0,.66),.03); P((.72,.07,.44),Gd,(0,-.575,1.0),.03)
        for s in(-1,1): P((.20,.06,.62),G,(s*.58,-.525,1.72)); P((.20,1.10,.06),G,(s*.58,0,2.02)); P((.20,.06,1.50),G,(s*.58,.525,1.27)); ball(.07,sv,(s*.58,-.575,1.36),T,(1,.6,1))
        collar(T,w); st=empty('star',(-.64,-.30,.98),h); st.rotation_euler=(D(4),D(-10),D(-58)); _pe.poly([((.20 if q%2==0 else .09)*math.sin(q*math.pi/5),(.20 if q%2==0 else .09)*math.cos(q*math.pi/5)) for q in range(10)],sv,st,-.05)
        for s in(-1,1): lock(h,hm,(s*.34,-.10,1.20),(s*.72,-.52,1.10),(s*.63,-.42,.52),.24,.10); lock(h,hm,(s*.40,.02,1.20),(s*.80,-.30,1.02),(s*.67,-.24,.30),.22,.10)
    elif kind=='gym': fringe(h,hm,low=.6); [P((.20,.05,2.0),w,(s*.86,-.505,1.0)) for s in(-1,1)]; kit.text('1',w,.9,T,(0,-.505,1.05),(D(90),0,0),.02,.01)
    elif kind=='nan': hair_bun(h,hm); glasses(h,go); vest(T,F((156,120,190)),.70); [ball(.05,go,(0,-.52,1.6-.35*q),T,(1,.5,1)) for q in range(4)]
    else:
        (hair_long if wom else (hair_swept,hair_spiky,hair_curls)[i%3])(h,hm); v=F(tuple(int(q*.72) for q in L['top']))
        if i%3==0: vest(T,v,.52); collar(T,w)
        elif i%3==1: P((2.05,1.05,.30),v,(0,0,1.16)); collar(T,v)
        else: P((2.05,1.05,.18),F((92,58,38)),(0,0,.10)); P((.28,.05,.20),go,(0,-.54,.10)); collar(T,v)
    if 'low' in L:                                                          # a skirt: the upper legs wear it
        for k in'LR': o=J['lbhp'+k][0]; o.data.materials[1]=flat('stk',L['low'],.6)
    J['root'].location=(x,y,0); J['root'].rotation_euler=(0,0,D(yaw)); J['root'].scale=(scale,)*3
    if price: import story; C.tag=story.tag(T,price,sold=sold)
    return C
def fpip(p=None):
    J=fbody('Pip',(250,130,170),(250,130,170),(250,130,170),PALE,shoe=(206,60,90)); C=Char(); C.J=J; C.kind='pip'; T=J['torso']; h=head(J,J['skin']); dummies(C,h); m=flat('hr',(120,66,34),.42,.4); face(C,h,J['skin'],brow=(70,38,22),mz=.27,mw=.95,lash=True); hair_long(h,m,.55); b=flat('bw',(236,60,92),.4); w=flat('cl',(255,246,240),.55); C.kind='noob'
    for s in(-1,1):
        [lock(h,m,(s*.62,.15,1.0),(s*(1.25+.08*math.cos(q)),.15+.2*math.sin(q),1.30),(s*(1.05+.2*math.cos(q)),.15+.25*math.sin(q),.10+.1*(q%2)),.20,.17) for q in(0,1.6,3.1,4.7)]; ball(.15,b,(s*.72,.15,1.06),h,(1,1.1,1.1))
        pbox((.46,.10,.26),w,(s*.26,-.51,1.95),T,.05,3,(-14,s*16,0)); o=J['lbhp'+('L' if s<0 else 'R')][0]; o.data.materials[1]=flat('sock',(255,246,240),.6)
    pbox((2.06,1.06,.16),b,(0,0,.62),T,.03); [ball(.06,w,(0,-.52,1.5-.3*q),T,(1,.5,1)) for q in range(3)]; J['root'].scale=(.62,)*3; return C
