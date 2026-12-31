"""Better people: hands with fingers that take a shape, soft sleeves with folds, faces with moods, clumped hair, woven cloth."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit,story as _story,price2 as _p2,number_story as _ns
from kit import *
import bmesh
_soft={}
def softbox(size,m,loc=(0,0,0),p=None,bev=.22,fold=None,rot=None,cuts=13):
    """A box with truly round edges and, if asked, folds in the cloth"""
    k=(size,m.name,bev,fold,cuts)
    if k not in _soft or _soft[k].name not in bpy.data.meshes:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True); h=[s/2 for s in size]; b=[min(bev,x*.98) for x in h]
        for v in bm.verts:
            q=[]; c=[]
            for i in range(3): u=v.co[i]*2; u=math.sin(u*math.pi/2)*.55+u*.45; x=u*h[i]; q.append(max(-(h[i]-bev if h[i]>bev else 0),min((h[i]-bev if h[i]>bev else 0),x))); c.append(x)
            d=Vector([c[i]-q[i] for i in range(3)]); L_=d.length; nrm=d/L_ if L_>1e-6 else Vector((0,0,0)); r_=[min(bev,h[i]) for i in range(3)]; P_=Vector(q)+Vector([nrm[i]*r_[i] for i in range(3)]); x,y,z=P_; w=0
            if fold=='torso': g=max(0,1-abs(z+.72)/.75); w=.034*g*math.sin(15*z+5*x+2*math.sin(3*x))+.016*math.sin(4.3*x+7*z)*math.sin(2.1*z)+.020*max(0,1-abs(abs(x)-.95)/.5)*max(0,z)*math.sin(11*x+8*z)
            elif fold=='sleeve': a=math.atan2(y,x); w=.019*math.sin(17*z+1.6*math.sin(a*2))*(.45+.55*max(0,-z*2/size[2]+.2))
            elif fold=='leg': a=math.atan2(y,x); w=.020*math.sin(13*z+1.8*math.sin(a*2+.6))
            v.co=P_+nrm*w
        me=bpy.data.meshes.new('sb'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(f,'use_smooth',True) for f in me.polygons]; _soft[k]=me
    o=link(bpy.data.objects.new('sb',_soft[k]),p); o.location=loc
    if rot: o.rotation_euler=rot
    return o
_cap={}
def capsule(r1,r2,L_,m,p,loc=(0,0,0)):
    """A finger bone pointing down"""
    k=(r1,r2,L_,m.name)
    if k not in _cap or _cap[k].name not in bpy.data.meshes: o=lathe([(max(1e-4,r1*math.sin(a)),r1*math.cos(a)) for a in[i*math.pi/10 for i in range(5)]]+[(r1,0)]+[(max(1e-4,r2*math.cos(a)),-L_-r2*math.sin(a)) for a in[i*math.pi/10 for i in range(6)]],m,(0,0,0),p,seg=14); _cap[k]=o.data; [setattr(f,'use_smooth',True) for f in o.data.polygons]; o.location=loc; return o
    o=link(bpy.data.objects.new('cap',_cap[k]),p); o.location=loc; return o
# shape: (curl of the three fingers at the knuckle, at the middle joint, spread, thumb out, thumb curl)
SHAPES=dict(relax=((22,26,32),(26,30,36),3,24,14),open=((-6,-4,-6),(4,4,4),13,58,-6),fist=((84,86,88),(98,98,98),0,-6,58),grip=((58,60,62),(66,66,66),1,10,44),point=((-4,84,88),(2,98,98),0,2,56),pinch=((52,26,18),(50,34,28),4,14,40))
def hand(p,k,m):
    s=1 if k=='R' else -1; e=empty('palm',(0,0,.04),p); softbox((.44,.80,.62),m,(0,0,-.20),e,.19,None,cuts=8); fs=[]
    for i in range(3):
        y=-.265+.265*i; a=empty('f1',(0,y,-.46),e); capsule(.135,.128,.20,m,a); b=empty('f2',(0,0,-.20),a); capsule(.128,.112,.18 if i!=1 else .22,m,b); fs.append((a,b))
    t=empty('th',(-s*.04,-.30,-.10),e); capsule(.145,.13,.20,m,t); t2=empty('t2',(0,0,-.20),t); capsule(.13,.115,.16,m,t2); return dict(s=s,f=fs,t=(t,t2))
def shape(H,nm,f):
    c1,c2,sp,to,tc=SHAPES[nm]; s=H['s']
    for i,(a,b) in enumerate(H['f']): key(a,'rotation_euler',(D((i-1)*sp),D(s*c1[i]),0),f); key(b,'rotation_euler',(0,D(s*c2[i]),0),f)
    key(H['t'][0],'rotation_euler',(D(-to-12),D(s*(10 if tc<20 else 34)),0),f); key(H['t'][1],'rotation_euler',(D(tc*.4),D(s*tc),0),f)
def hands(C,ks,which='LR'):
    """ks: [(frame, shape name)]; each change takes four frames"""
    for k in which:
        H=C.J.get('fg'+k)
        if not H: continue
        last=None
        for f,nm in ks: shape(H,last,max(1,f-4)) if last and f>5 else None; shape(H,nm,f); last=nm
def body(name,mt,ms,ml,mskin,p=None,barry=False):
    """The same Roblox proportions and joints as before, but soft: round sleeves, elbows that bend, real hands and shoes"""
    root=empty(name,p=p); hip=empty('hip',(0,0,2),root); to=empty('torso',(0,0,0),hip); softbox((2,1.04,2.04),mt,(0,0,1),to,.24,'torso',cuts=17); lathe([(.36,-.1),(.34,.12)],mskin,(0,0,2),to,seg=20)
    head=empty('head',(0,0,2),to); J=dict(root=root,hip=hip,torso=to,head=head); cu=ms if ms!=mskin else mskin; bare=ms==mskin
    for s,k in((-1,'L'),(1,'R')):
        sh=empty('sh'+k,(s*1.5,0,1.75),to); el=empty('el'+k,(0,0,-.85),sh); softbox((.94,.94,1.20),ms,(0,0,-.31),sh,.36,None if bare else 'sleeve'); ball(.445,ms,(0,0,0),el,seg=12); softbox((.86,.86,.86),ms,(0,0,-.24),el,.34,None if bare else 'sleeve')
        if not bare: softbox((.94,.94,.24),cu,(0,0,-.56),el,.11,None,cuts=8)
        hd=empty('hd'+k,(0,0,-.72),el); J['fg'+k]=hand(hd,k,mskin)
        hp=empty('hp'+k,(s*.5,0,0),hip); kn=empty('kn'+k,(0,0,-1),hp); softbox((.98,1.0,1.22),ml,(0,0,-.45),hp,.24,'leg'); ball(.46,ml,(0,0,0),kn,seg=12); softbox((.95,.98,1.0),ml,(0,0,-.40),kn,.24,'leg')
        softbox((1.0,1.34,.40),leather,(0,-.16,-.80),kn,.19,None); softbox((1.04,1.40,.13),solem,(0,-.16,-.955),kn,.06,None,cuts=9); [box((.42,.05,.05),lacem,(0,-.50-.13*q,-.615-.012*q),kn,.02,1) for q in range(3)]
        J.update({'sh'+k:sh,'el'+k:el,'hd'+k:hd,'hp'+k:hp,'kn'+k:kn})
    for k in'LR': shape(J['fg'+k],'relax',1)
    return J
solem=mat('solem',(.40,.33,.26),.8); lacem=mat('lacem',(.70,.62,.50),.8)
for m_ in(kit,_story,_p2,_ns): m_.body=body
# ---- cloth gets a weave, hair gets strands
def fibre(m,scale=34,st=.35):
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    if not b or nt.nodes.get('WEAVE'): return
    L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); w=nt.nodes.new('ShaderNodeTexWave'); w.name='WEAVE'; w.bands_direction='X'; w2=nt.nodes.new('ShaderNodeTexWave'); w2.bands_direction='Z'; ad=nt.nodes.new('ShaderNodeMath'); ad.operation='ADD'
    for q in(w,w2): q.inputs['Scale'].default_value=scale; q.inputs['Distortion'].default_value=1.5; q.inputs['Detail Scale'].default_value=2; L(tc.outputs['Object'],q.inputs['Vector'])
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=5; L(tc.outputs['Object'],n.inputs['Vector']); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=5; L(w.outputs['Fac'],ad.inputs[0]); L(w2.outputs['Fac'],ad.inputs[1]); L(n.outputs['Fac'],mu.inputs[0]); L(ad.outputs[0],mu.inputs[2])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=.02; L(mu.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); s=b.inputs['Base Color']
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; c=s.links[0].from_socket if s.links else None
    if c: L(c,mx.inputs[6])
    else: mx.inputs[6].default_value=s.default_value
    r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.72; r.inputs[4].default_value=1.12; L(n.outputs['Fac'],r.inputs[0]); cb=nt.nodes.new('ShaderNodeCombineColor'); [L(r.outputs[0],cb.inputs[i]) for i in range(3)]; L(cb.outputs[0],mx.inputs[7]); L(mx.outputs[2],s); b.inputs['Sheen Weight'].default_value=max(.25,b.inputs['Sheen Weight'].default_value); b.inputs['Roughness'].default_value=max(.72,b.inputs['Roughness'].default_value); b.inputs['Coat Weight'].default_value=0
def strands(m):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']
    if nt.nodes.get('STR'): return
    L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.name='STR'; mp.inputs['Scale'].default_value=(1,1,.12); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=26; n.inputs['Detail'].default_value=3; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.03; L(n.outputs['Fac'],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.42; b.inputs['Coat Weight'].default_value=.15
def clump(p,m,a,b,c,r=.16,sharp=3.2):
    """One thick lock of hair from a, bending over b, to a thin tip at c"""
    a,b,c=map(Vector,(a,b,c)); pts=[];rd=[]
    for i in range(9): u=i/8; q=a*(1-u)**2+b*2*u*(1-u)+c*u*u; pts.append(tuple(q)); rd.append(max(.05,(.62+1.15*u-.2*u*u)*(1-u**sharp)))
    return tube(pts,r,m,p,radii=rd)
def crop(h,m,seed=1,style='messy',cap=True):
    """A head of hair made from about thirty locks"""
    r_=random.Random(seed); strands(m); j=lambda v=.06:r_.uniform(-v,v)
    if cap: softbox((1.40,1.36,.50),m,(0,.06,1.16),h,.22); softbox((1.42,.50,.95),m,(0,.50,.90),h,.2)
    for i in range(7):                                                 # back and sides
        x=-.66+.22*i; clump(h,m,(x*.7,.35,1.44),(x*1.15,1.0,1.25),(x*1.05+j(),.86,.22+j(.1)),.17)
    for s in(-1,1):
        for q in range(3): clump(h,m,(s*.45,-.18+.32*q,1.45),(s*.96,-.20+.32*q,1.30),(s*.76,-.26+.34*q+j(),.62+j(.08)),.15)
    if style=='messy':
        for i in range(8): x=-.62+.177*i; up=.22+.16*(i%3); clump(h,m,(x*.6,.05,1.40),(x*.95,-.55,1.62+up*.6),(x*1.12+j(.1),-.86-.06*(i%2),1.12+.10*(i%3)),.16)
        for i in range(9): a=i*2.4; clump(h,m,(.38*math.cos(a),.12+.34*math.sin(a),1.38),(.5*math.cos(a),.15+.45*math.sin(a),1.72),(.86*math.cos(a+.5),.2+.72*math.sin(a+.5),1.66+j(.12)),.15)
    elif style=='swept':
        for i in range(9): y=-.60+.15*i; clump(h,m,(-.58,y,1.40),(-.05,y-.12,1.86-.02*i),(.72+j(),y-.10+j(),1.26+.02*i),.17)
        for i in range(4): clump(h,m,(-.55+.3*i,-.45,1.42),(-.25+.3*i,-.82,1.50),(.02+.26*i,-.80,1.14+.03*i),.13)
    elif style=='curls':
        for i in range(34): a=r_.uniform(0,6.28); q=math.sqrt(r_.random()); x,y=.66*q*math.cos(a),.08+.62*q*math.sin(a); R0=.17; tube([(x+R0*math.cos(t)*.6,y+R0*math.sin(t)*.6,1.44+.20*(1-q*q)+.03*t*.5) for t in[k*.7 for k in range(10)]],.085,m,h,radii=[.7]+[1]*8+[.5])
    elif style=='sides': pass
    return h
def tache(p,m,w=.60,k=5,r=.075,up=.22):
    """A moustache from thick locks on each side"""
    strands(m)
    for s in(-1,1):
        for i in range(k): u=i/(k-1); clump(p,m,(s*.02,-.02,.09-.05*u),(s*w*(.45+.1*u),-.10-.04*math.sin(3*u),.02-.13*u),(s*w*(1.08-.30*u),.0,up*(1-u)**1.5-.10*u),r*(1.15-.25*u))
# ---- faces
def poly(pts,m,p,y=0):
    me=bpy.data.meshes.new('pl'); me.from_pydata([(x,0,z) for x,z in pts],[],[tuple(range(len(pts)))]); me.materials.append(m); o=link(bpy.data.objects.new('pl',me),p); o.location=(0,y,0); return o
lipm=mat('lipm',(.20,.045,.035),.6); tongue=mat('tongue',(.78,.16,.17),.45); teeth=mat('teeth',(.95,.93,.88),.25); darkm=mat('darkm',(.055,.008,.012),.7)
def D_(w,h,top=.10,k=18,s=1,dz=0): return [(-w+2*w*i/k,dz+top*h*(1-(2*i/k-1)**2)*-1) for i in range(k+1)]+[(w*math.cos(a),dz-h*s*math.sin(a)**.8) for a in[math.pi*i/k for i in range(1,k)]]
def mouthset(h,y,z,s=1,barry=False):
    """Seven mouths on one face; only one is shown at a time"""
    M={}; r=empty('mouths',(0,y,z),h); r.scale=(s,1,s)
    def ln(nm,pts,rad=.032): e=empty(nm,p=r); tube(pts,rad,lipm,e,radii=[.45]+[1]*(len(pts)-2)+[.45]); M[nm]=e
    X_=[-1+i/6 for i in range(13)]; ln('smile',[(.26*x,0,-.09*(1-x*x)+.03) for x in X_]); ln('flat',[(.20*x,0,.012*math.sin(2*x)) for x in X_]); ln('frown',[(.23*x,0,.09*(1-x*x)-.05) for x in X_]); ln('smirk',[(.24*x+.03,0,.02+.075*max(0,x)**1.6-.02*(1-x*x)) for x in X_])
    def op(nm,w,hh,tt,tg,grin=False):
        e=empty(nm,p=r); rim_=D_(w+.030,hh+.05,-.12,dz=.022); poly(rim_,lipm,e,0); poly(D_(w,hh,-.12),darkm,e,-.008); poly(D_(w*.88,tt,-.10*tt/hh*3,s=1),teeth,e,-.016) if tt else 0
        if tg: poly([(w*.55*math.cos(a),-hh*.66+hh*.24*math.sin(a)) for a in[i*math.pi/10 for i in range(20)]],tongue,e,-.013)
        M[nm]=e
    op('talk',.19,.20,.055,True); op('wide',.27,.42,.085,True); op('oh',.13,.26,0,False); op('grin',.31,.24,.10,True); e=empty('gritt',p=r); box((.52,.02,.20),lipm,(0,0,0),e,.04,2); box((.47,.03,.15),teeth,(0,-.006,0),e,.03,2); box((.47,.035,.018),lipm,(0,-.006,0),e,0); [box((.014,.035,.15),lipm,(-.16+.08*i,-.006,0),e,0) for i in range(5)]; M['gritt']=e; return M
#            brow up, brow tilt (inner end down is +), upper lid closed, mouth when shut, mouth when loud, eye size
MOODS=dict(calm=(0,0,0,'flat','wide',1),happy=(.035,-5,0,'smile','grin',1),joy=(.07,-8,.0,'smile','wide',1.04),angry=(-.055,20,.22,'gritt','wide',.96),scared=(.10,-20,0,'frown','wide',1.14),sad=(.03,-18,.20,'frown','talk',1),smug=(.02,6,.34,'smirk','grin',1),shock=(.12,-6,0,'oh','oh',1.18),firm=(-.045,14,.16,'flat','talk',1),laugh=(.05,-10,.72,'smile','wide',1),proud=(.045,-4,.30,'smile','grin',1),meh=(-.01,3,.36,'flat','talk',1),shy=(.05,-13,.10,'smirk','talk',1))
def face(C,mskin,brow,x=.28,z=.80,by=1.09,y=-.655,mz=.40,ms=1.0):
    """Lids, brows and mouths for a townsperson"""
    h=C.J['head']; C.lids=[]; C.brows=[]
    for s in(-1,1):
        l=empty('lid',(s*x,y+.012,z+.235),h); softbox((.37,.10,.44),mskin,(0,0,-.22),l,.045,None,cuts=6); l.scale=(1,1,.001); C.lids.append(l); b=empty('br',(s*x,y-.02,by),h); strands(brow); clump(b,brow,(-s*.17,0,-.01),(s*.02,-.03,.06),(s*.22,.02,-.03),.055); clump(b,brow,(-s*.15,0,.015),(s*.05,-.02,.075),(s*.20,.02,.0),.045); C.brows.append((s,b,by))
    C.mouths=mouthset(h,y,mz,ms); C.mouth.hide_render=True; [setattr(q,'hide_render',True) for q in C.mouth.children_recursive]; C.eyebase=[tuple(e.location) for e,_ in C.eyes]; return C
_act=kit.act
def moodfit(f,ks):
    """Mood values at frame f, moving over five frames"""
    i=max([0]+[k for k,(a,_) in enumerate(ks) if a<=f]); a,nm=ks[i]; v=MOODS[nm]
    if i and f<a+5: u=ease((f-a+1)/5); p=MOODS[ks[i-1][1]]; return tuple(p[q]+(v[q]-p[q])*u for q in(0,1,2))+(v[3],v[4])+(p[5]+(v[5]-p[5])*u,)
    return v
def act(C,n,loc=None,mood=None,gaze=None,hold_=None,**T):
    """As before, plus mood=[(frame,name)], gaze=[(frame,(x,z))] from -1 to 1 and hold_=[(frame,hand shape)] or {'L':..,'R':..}"""
    if C.kind=='barry' and mood: T.pop('brow',None); T.pop('tilt',None); T['brow']=[(f,max(-.02,MOODS[q][0]+.03)) for f,q in mood]; T['tilt']=[(f,-MOODS[q][1]) for f,q in mood]
    _act(C,n,loc,**T)
    if not hold_ and 'fgL' in C.J: hold_={k:[(1,'open' if T.get('sh'+k,[(1,(0,0,0))])[0][1][0]<-100 or abs(T.get('sh'+k,[(1,(0,0,0))])[0][1][1])>60 else 'relax')] for k in'LR'}
    if hold_:
        for k,ks in(hold_.items() if isinstance(hold_,dict) else (('LR',hold_),)): hands(C,ks,k)
    M=getattr(C,'mouths',None)
    if not M: return
    ks=mood or [(1,'happy' if max(v for _,v in T.get('mouth',[(1,.2)]))<1.2 else 'joy')]; mt=T.get('mouth',[(1,.2)]); bl=T.get('blink',[(1,1 if C.kind!='barry' else .02)]); prev=None
    for f in range(1,n+1):
        m=track(mt,f); up,ti,ld,shut,loud,sz=moodfit(f,ks); g=track(gaze,f) if gaze else (0,0); nm=shut if m<.36 else ('talk' if m<.95 and loud!='oh' else loud); zz=max(.35,min(1.35,m/1.25)) if nm in('wide','grin','oh') else max(.55,min(1.25,m/.75)) if nm=='talk' else 1
        if nm!=prev:
            for q,e in M.items(): [(setattr(o,'hide_render',q!=nm),o.keyframe_insert('hide_render',frame=f)) for o in e.children]
            prev=nm
        key(M[nm],'scale',(1+.06*(zz-1),1,zz),f)
        if C.kind=='barry':
            for i,(s,e,lid,b) in enumerate(C.eyes): key(e,'location',(C.eyebase[i][0]+.045*g[0],C.eyebase[i][1],C.eyebase[i][2]+.04*g[1]),f)
            continue
        z=track(bl,f); cl=max(ld,1-min(1,z)) if z<1 else ld
        for i,(e,sc) in enumerate(C.eyes): bx,by_,bz=C.eyebase[i]; key(e,'location',(bx+.05*g[0],by_,bz+.05*g[1]),f); key(e,'scale',(sc[0]*sz,sc[1],sc[2]*sz*(1 if z>=.99 else max(.25,z))),f)
        for l in C.lids: key(l,'scale',(1,1,max(.001,cl)) if cl>(.5 if getattr(C,'softlid',0) else .03) else (.001,.001,.001),f)
        for s,b,by_ in C.brows: key(b,'location',(b.location.x,b.location.y,by_+up-(.06*cl if cl>.6 else 0)),f); key(b,'rotation_euler',(0,D(s*ti*-1),0),f)
for m_ in(kit,_story,_p2,_ns): m_.act=act
# ---- Barry and Pip
_mkb,_mkp=kit.make_barry,kit.make_pip
def sheet(w,hh,m,loc,p,seed=0,flare=.0,round_=.0,yb=.0,cols=22,rows=16):
    """A hanging piece of cloth with soft folds and a turned hem"""
    vs=[];fs=[]
    for j in range(rows+1):
        v=j/rows
        for i in range(cols+1): u=i/cols*2-1; W=w/2*(1+flare*v); vs.append((u*W,-(.035*math.sin(u*7.5+seed)*v**.8+.018*math.sin(u*15+3*v+seed))+round_*u*u-yb*v,-hh*v))
    for j in range(rows):
        for i in range(cols): a=j*(cols+1)+i; fs.append((a,a+cols+1,a+cols+2,a+1))
    me=bpy.data.meshes.new('sheet'); me.from_pydata(vs,[],fs); me.materials.append(m); [setattr(f,'use_smooth',True) for f in me.polygons]; o=link(bpy.data.objects.new('sheet',me),p); o.location=loc; md=o.modifiers.new('t','SOLIDIFY'); md.thickness=.07; md.offset=1; b=o.modifiers.new('b','BEVEL'); b.width=.02; b.segments=2; b.limit_method='ANGLE'; return o
stitch=mat('stitch',(.55,.72,.45),.8)
def make_barry():
    C=_mkb(); J=C.J; T=J['torso']; H=J['head']; fibre(green,30,.4); fibre(navy,30,.4)
    gone_=[kit._mc.get(k) for k in(((1.5,.12,1.35),'green',.05,3),((1.62,.1,.9),'green',.04,3),((.62,.08,.42),'green',.03,3),((1.62,.35,.95),'hair',.12,4),((.12,.5,.6),'hair',.05,3),((.38,.12,.085),'hair',.035,3))]
    for o in list(J['root'].children_recursive):
        if o.type=='MESH' and o.data in gone_:
            if o.data==gone_[5]: C_=o.data; o.data=o.data
            else: bpy.data.objects.remove(o)
    sheet(1.55,1.45,green,(0,-.60,1.46),T,1); sheet(1.72,1.10,green,(0,-.62,.12),J['hip'],2.2,.10,.06,.24); sheet(.70,.50,green,(0,-.70,.86),T,4,0,.0,.0,10,8); box((2.14,1.42,.17),green,(0,0,.10),T,.05,2)
    [box((.045,.03,.016),stitch,(-.30+.075*i,-.755,.82),T,0) for i in range(9)]; [box((.05,.03,.016),stitch,(-.70+.0935*i,-.70,1.40),T,0) for i in range(16)]
    for s in(-1,1): softbox((.46,.12,.30),shirt,(s*.27,-.53,1.95),T,.055,None,(0,D(s*30),0),cuts=6)
    [o.__setattr__('hide_render',True) for o in C.mus.children]; q=empty('mus2',(0,-.03,.02),C.mus); q.scale=(1.0,1,.84); tache(q,hair,.60,6,.082,.30); crop(H,hair,7,'sides',False); softbox((1.62,.42,.95),hair,(0,.52,.74),H,.18)
    C.mouth.hide_render=True; [setattr(o,'hide_render',True) for o in C.mouth.children_recursive]; C.mouths=mouthset(H,-.712,.245,.72); C.eyebase=[tuple(e.location) for _,e,_,_ in C.eyes]
    for s,e,lid,b in C.eyes: clump(b,hair,(-s*.20,-.02,0),(0,-.05,.07),(s*.24,.0,-.02),.06); clump(b,hair,(-s*.18,-.03,.03),(s*.04,-.05,.09),(s*.20,.0,.02),.045)
    [ball(.115,blush2,(s*.56,-.675,.46),H,(1.1,.12,.62),12) for s in(-1,1)]; return C
blush2=mat('blush2',(.90,.42,.28),.6)
def make_pip(p=None):
    C=_mkp(p); J=C.J; H=J['head']; fibre(pink,26,.4); r_=random.Random(5)
    for o in list(H.children):
        if o.type=='CURVE' or (o.type=='MESH' and o.data.materials and o.data.materials[0]==phair): bpy.data.objects.remove(o)
    crop(H,phair,9,'sides'); [clump(H,phair,(x*.5,.0,1.42),(x*.9,-.66,1.58),(x*1.15+.12,-.80,1.02+.05*(i%2)),.16) for i,x in enumerate((-.62,-.42,-.20,.02,.22,.42,.60))]
    for s in(-1,1): [clump(H,phair,(s*.78,.2,1.10),(s*(1.30+.10*math.cos(a)),.2+.24*math.sin(a),1.42),(s*(1.22+.26*math.cos(a)),.2+.30*math.sin(a),.02+.14*(i%3)),.17) for i,a in enumerate([k*1.05 for k in range(6)])]
    for k in'LR': J['sh'+k].scale=(.76,.76,1); J['sh'+k].location.x*=.90; softbox((1.10,1.10,.62),pink,(0,0,.02),J['sh'+k],.30,'sleeve')
    box((2.16,1.20,.2),bow,(0,0,.62),J['torso'],.05)
    C.mouth.hide_render=True; [setattr(o,'hide_render',True) for o in C.mouth.children_recursive]; eyes=C.eyes; C.eyes=[]
    face(C,pskin,phair,.30,.72,1.03,-.695,.36,.95); C.eyes=eyes; C.eyebase=[tuple(e.location) for e,_ in eyes]; return C
for m_ in(kit,_story,_p2,_ns): m_.make_barry=make_barry; m_.make_pip=make_pip
def install():
    """Every story module looks these up by name, so swap them everywhere"""
    for q in list(sys.modules.values()):
        f=getattr(q,'__file__',None) or ''
        if getattr(q,'__name__','people')=='people' or not isinstance(f,str) or os.path.dirname(os.path.abspath(f))!=os.path.dirname(os.path.abspath(__file__)): continue
        for nm in('body','act','make_barry','make_pip'):
            if hasattr(q,nm): setattr(q,nm,globals()[nm])
