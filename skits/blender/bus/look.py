"""A richer look for the town: real windows, planted and dressed shop fronts, a busier street, better dressed people and clearer daylight."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from price2 import *
import stage as _st
import people as _pe
from people import *
def _nt(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
def _math(nt,op,a,b=None):
    q=nt.nodes.new('ShaderNodeMath'); q.operation=op
    for k,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): q.inputs[k].default_value=v
        else: nt.links.new(v,q.inputs[k])
    return q.outputs[0]
def _ramp(nt,v,pts,interp='LINEAR'):
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; r.color_ramp.interpolation=interp; e[0].position,e[0].color=pts[0][0],(*pts[0][1],1); e[1].position,e[1].color=pts[-1][0],(*pts[-1][1],1)
    for p,c in pts[1:-1]: q=e.new(p); q.color=(*c,1)
    nt.links.new(v,r.inputs[0]); return r.outputs[0]
# ---- windows: curtains at the sides, a warm room behind, glass on top
def windows():
    nt=win.node_tree
    if nt.nodes.get('CURT'): return
    b=nt.nodes['Principled BSDF']; L=nt.links.new; tc=nt.nodes.new('ShaderNodeTexCoord'); tc.name='CURT'; sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); X_,Z=sp.outputs[0],sp.outputs[2]; oi=nt.nodes.new('ShaderNodeObjectInfo'); ax=_math(nt,'ABSOLUTE',X_)
    edge=_math(nt,'ADD',.40,_math(nt,'MULTIPLY',_math(nt,'POWER',_math(nt,'ABSOLUTE',_math(nt,'ADD',Z,.35)),2),.16)); cur=_math(nt,'GREATER_THAN',ax,edge); fold=_math(nt,'ADD',.62,_math(nt,'MULTIPLY',_math(nt,'SINE',_math(nt,'MULTIPLY',X_,46)),.38))
    no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.1; no.inputs['Detail'].default_value=2; va=nt.nodes.new('ShaderNodeVectorMath'); va.operation='ADD'; L(tc.outputs['Object'],va.inputs[0]); cx=nt.nodes.new('ShaderNodeCombineXYZ'); L(_math(nt,'MULTIPLY',oi.outputs['Random'],50),cx.inputs[0]); L(cx.outputs[0],va.inputs[1]); L(va.outputs[0],no.inputs['Vector'])
    room=_ramp(nt,_math(nt,'ADD',no.outputs['Fac'],_math(nt,'MULTIPLY',Z,.16)),[(.30,(.20,.055,.012)),(.50,(.72,.24,.05)),(.74,(1,.52,.16))]); cc=_ramp(nt,oi.outputs['Random'],[(0,(.62,.09,.06)),(.34,(.62,.42,.16)),(.67,(.10,.30,.26)),(1,(.45,.22,.40))],'CONSTANT')
    sh=nt.nodes.new('ShaderNodeMix'); sh.data_type='RGBA'; sh.blend_type='MULTIPLY'; sh.inputs[0].default_value=1; L(cc,sh.inputs[6]); cb=nt.nodes.new('ShaderNodeCombineColor'); [L(fold,cb.inputs[i]) for i in range(3)]; L(cb.outputs[0],sh.inputs[7])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L(cur,mx.inputs[0]); L(room,mx.inputs[6]); L(sh.outputs[2],mx.inputs[7]); L(mx.outputs[2],b.inputs['Emission Color']); L(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.12; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.03
lampW=mat('lampW',(1,.75,.42),.4,emit=3.2)
# ---- ground: smaller stones, soft mortar with moss
def ground():
    m=_st.COB[0] or cobble(); _st.COB[0]=m; import kit; kit.COB[0]=m; nt=m.node_tree
    if nt.nodes.get('MOSS'): return
    b=nt.nodes['Principled BSDF']; L=nt.links.new; vor=[q for q in nt.nodes if q.type=='TEX_VORONOI']
    for q in vor: q.inputs['Scale'].default_value=1.75; q.inputs['Randomness'].default_value=.72
    r=[q for q in nt.nodes if q.type=='VALTORGB'][0]; r.color_ramp.elements[0].position=.015; r.color_ramp.elements[0].color=(.34,.34,.34,1); r.color_ramp.elements[1].position=.11; r.color_ramp.interpolation='EASE'
    mixs=[q for q in nt.nodes if q.type=='MIX']; col_=mixs[0]; col_.inputs[6].default_value=(.17,.155,.16,1); col_.inputs[7].default_value=(.42,.375,.33,1); mul=mixs[1]
    sr=nt.nodes.new('ShaderNodeTexNoise'); sr.name='MOSS'; sr.inputs['Scale'].default_value=.55; sr.inputs['Detail'].default_value=6; tc=[q for q in nt.nodes if q.type=='TEX_COORD'][0]; L(tc.outputs['Object'],sr.inputs['Vector']); d=[q for q in vor if q.feature=='DISTANCE_TO_EDGE'][0]
    gap=_math(nt,'LESS_THAN',d.outputs['Distance'],_math(nt,'MULTIPLY',_math(nt,'SUBTRACT',sr.outputs['Fac'],.44),.45)); g=nt.nodes.new('ShaderNodeMix'); g.data_type='RGBA'; L(gap,g.inputs[0]); L(mul.outputs[2],g.inputs[6]); g.inputs[7].default_value=(.085,.12,.035,1); L(g.outputs[2],b.inputs['Base Color'])
    f=nt.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=9; f.inputs['Detail'].default_value=5; L(tc.outputs['Object'],f.inputs['Vector']); bp=[q for q in nt.nodes if q.type=='BUMP'][0]; hs=bp.inputs['Height'].links[0].from_socket; L(_math(nt,'ADD',hs,_math(nt,'MULTIPLY',f.outputs['Fac'],.22)),bp.inputs['Height']); bp.inputs['Strength'].default_value=.85
    rr=[q for q in nt.nodes if q.type=='MAP_RANGE'][0]; rr.inputs[3].default_value=.34; rr.inputs[4].default_value=.75
def plasterup():
    nt=plaster.node_tree
    if nt.nodes.get('DIRT'): return
    b=nt.nodes['Principled BSDF']; L=nt.links.new; src=b.inputs['Base Color'].links[0].from_socket; tc=nt.nodes.new('ShaderNodeTexCoord'); g=nt.nodes.new('ShaderNodeNewGeometry'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); n=nt.nodes.new('ShaderNodeTexNoise'); n.name='DIRT'; n.inputs['Scale'].default_value=.8; n.inputs['Detail'].default_value=8; L(g.outputs['Position'],n.inputs['Vector'])
    v=_math(nt,'ADD',_math(nt,'MULTIPLY',_math(nt,'SUBTRACT',3.2,sp.outputs[2]),.16),_math(nt,'SUBTRACT',n.outputs['Fac'],.35)); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; cl=nt.nodes.new('ShaderNodeClamp'); L(v,cl.inputs[0]); L(_math(nt,'MULTIPLY',cl.outputs[0],.75),mx.inputs[0]); L(src,mx.inputs[6]); mx.inputs[7].default_value=(.20,.13,.075,1); L(mx.outputs[2],b.inputs['Base Color'])
# ---- greenery and shop dressing
lf=[mat('lf%d'%i,c,.6,noise=.4,sheen=.3) for i,c in enumerate(((.05,.17,.025),(.09,.25,.035),(.03,.11,.03)))]; FL=[mat('fw_%d'%i,c,.6) for i,c in enumerate(((.85,.05,.06),(.95,.55,.05),(.85,.25,.55),(.9,.88,.8),(.35,.15,.75)))]; stone=mat('stone',(.27,.25,.24),.85,bump=('noise',9,.8),noise=.4); terra=mat('terra',(.48,.17,.07),.8,bump=('noise',20,.3)); hoop=mat('hoop',(.09,.09,.10),.4,.9); sackm=mat('sackm',(.50,.38,.22),.95,bump=('knit',14,.5)); crate_=mat('crate_',(.38,.21,.09),.75,bump=('noise',16,.6),noise=.5)
_LP=[None]
def leafpad(p,loc,w,h,k,seed,fl=0,d=.25):
    """A mound of leaves (and flowers)"""
    if not _LP[0] or _LP[0].name not in bpy.data.meshes:
        me=bpy.data.meshes.new('lfm'); me.from_pydata([(0,0,0),(.12,.03,.14),(0,.05,.34),(-.12,.03,.14)],[],[(0,1,2,3)]); _LP[0]=me; me.materials.append(lf[0])
    r_=random.Random(seed); vs=[];fs=[];mi=[]
    for i in range(k):
        a,b,c=r_.uniform(-3.1,3.1),r_.uniform(-.9,.9),r_.uniform(-.7,.7); M=Matrix.Translation((r_.gauss(0,w*.30),-abs(r_.gauss(0,d)),r_.uniform(-h,h)*.5)) @ Matrix.Rotation(a,4,'Y') @ Matrix.Rotation(b,4,'X') @ Matrix.Rotation(c,4,'Z') @ Matrix.Scale(r_.uniform(.8,1.5),4); q=len(vs); vs+=[M@Vector(v) for v in((0,0,0),(.12,-.03,.14),(0,-.06,.36),(-.12,-.03,.14))]; fs.append((q,q+1,q+2,q+3)); mi.append(r_.randrange(3))
    me=bpy.data.meshes.new('lp'); me.from_pydata(vs,[],fs); [me.materials.append(m) for m in lf]; me.polygons.foreach_set('material_index',mi); o=link(bpy.data.objects.new('lp',me),p); o.location=loc
    for i in range(fl): ball(r_.uniform(.08,.13),FL[(seed+i%2)%5],(loc[0]+r_.uniform(-.5,.5)*w,loc[1]-r_.uniform(.12,.4),loc[2]+r_.uniform(-.1,.6)*h),p,(1,.7,1),6)
    return o
def barrel(x,y,z=0,s=1,p=None,lid=True):
    e=empty('brl',(x,y,z),p); e.scale=(s,)*3; lathe([(.50,0),(.62,.35),(.66,.8),(.62,1.25),(.50,1.6),(.44,1.6),(.44,1.5),(1e-4,1.5)],crate_,(0,0,0),e,seg=20); [lathe([(r_,z_-.06),(r_+.025,z_-.05),(r_+.025,z_+.05),(r_,z_+.06)],hoop,(0,0,0),e,seg=20) for r_,z_ in((.60,.28),(.655,.62),(.655,.98),(.60,1.32))]; return e
def crate(x,y,z=0,s=1,yaw=0,p=None,fill=None):
    e=empty('crt',(x,y,z),p); e.scale=(s,)*3; e.rotation_euler=(0,0,D(yaw)); [box((1.3,.07,.24),crate_,(0,sy*.6,.16+.3*k),e,.02,1) for k in range(3) for sy in(-1,1)]; [box((.07,1.2,.24),crate_,(sx*.62,0,.16+.3*k),e,.02,1) for k in range(3) for sx in(-1,1)]; [box((.12,.12,.94),wood,(sx*.58,sy*.62,.47),e,.02,1) for sx in(-1,1) for sy in(-1,1)]; box((1.2,1.1,.06),crate_,(0,0,.55 if fill else .05),e,0)
    if fill: r_=random.Random(int(abs(x*10))+3); [ball(.17,r_.choice(fill),(-.42+.28*(i%4),-.38+.36*(i//4),.72+r_.uniform(-.03,.06)),e,seg=10) for i in range(12)]
    return e
def pot(x,y,seed,s=1,p=None): e=empty('pt',(x,y,0),p); e.scale=(s,)*3; lathe([(.36,0),(.5,.7),(.58,.72),(.58,.86),(.46,.86),(1e-4,.8)],terra,(0,0,0),e,seg=18); [leafpad(e,(0,0,1.25),.9,.9,46,seed+j,5 if j==0 else 0).__setattr__('rotation_euler',(0,0,j*1.57)) for j in range(4)]; return e
def bunting(x0,x1,y,z,sag=.9,k=16,cs=None):
    """Little flags on a string"""
    cs=cs or [red,FL[1],nG,cream,nB]; pts=[(x0+(x1-x0)*i/24,y,z-sag*4*(i/24)*(1-i/24)) for i in range(25)]; tube(pts,.025,leather)
    for i in range(k): u=(i+.5)/k; me=bpy.data.meshes.new('fl'); w=(x1-x0)/k*.40; me.from_pydata([(-w,0,0),(w,0,0),(0,-.06,-.95)],[],[(0,1,2)]); me.materials.append(cs[i%len(cs)]); o=link(bpy.data.objects.new('fl',me)); o.location=(x0+(x1-x0)*u,y,z-sag*4*u*(1-u)); o.rotation_euler=(D(8*math.sin(i*2.1)),0,D(6*math.sin(i*1.3)))
SH=[mat('sh%d'%i,c,.55,bump=('noise',18,.3),noise=.25) for i,c in enumerate(((.05,.16,.08),(.30,.045,.035),(.05,.11,.24),(.30,.17,.04),(.17,.06,.19)))]
def dressfront(F,i,day=True):
    e=F.e; m=SH[i%5]; q=lambda sz,mm,l,rot=None,bev=.03: box(sz,mm,l,e,bev,1,rot); r_=random.Random(40+i)
    for a in(-3.5,0,3.5):                                              # upstairs: shutters, sills and flower boxes
        for s in(-1,1):
            q((.52,.12,2.25),m,(a+s*1.06,-.16,12)); [q((.40,.07,.10),m,(a+s*1.06,-.24,11.15+k*.28),(D(24),0,0),.01) for k in range(7)]
        q((1.75,.16,.16),wood,(a,-.2,13.16)); q((1.8,.62,.42),wood,(a,-.5,10.72)); leafpad(e,(a,-.45,11.02),1.9,.45,70,i*10+int(a)+5,9,.22)
        if a: q((.30,.42,3.1),wood,(a+(1.72 if a<0 else -1.72)*0,.0,0)) if 0 else None
    for s in(-1,1):                                                    # downstairs: stone foot, planter, bracing, lantern
        [box((.92+.12*((k+j)%2),.34,.40),stone,(s*(2.45+.98*k)-s*.12*(j%2),-.16,.2+.41*j),e,.07,2) for j in range(2) for k in range(3)]
        q((2.1,.66,.44),wood,(s*3.3,-.62,2.86)); leafpad(e,(s*3.3,-.62,3.2),2.1,.5,80,i*7+s+20,10,.25)
        q((.22,.30,3.2),wood,(s*4.5,-.06,11.9),(0,D(s*26),0)); q((.10,.5,.10),hoop,(s*2.02,-.45,6.35)); lathe([(.10,.0),(.20,.08),(.17,.5),(.08,.62)],lampW,(s*2.02,-.72,5.62),e,seg=8); lathe([(.24,.6),(1e-4,.86)],hoop,(s*2.02,-.72,5.62),e,seg=8); lathe([(1e-4,-.02),(.22,0),(.22,.05),(1e-4,.05)],hoop,(s*2.02,-.72,5.6),e,seg=8)
        for k in range(4): leafpad(e,(s*(5.0+r_.uniform(-.25,.1)),-.35,1.2+k*2.2),.8,2.6,74-12*k,i*30+k+s*3,0,.10) if (i+(s>0))%2==0 else None
    q((11.6,5.2,.22),roof,(0,1.6,15.9),(D(40),0,0)); [q((.80,.36,.12),roof,(-5.4+.83*c+.4*(rw%2),-.42+rw*.62,14.25+rw*.52),(D(40),0,D(r_.uniform(-3,3))),.04) for rw in range(7) for c in range(14)]; q((1.3,1.3,3.4),stone,(3.2 if i%2 else -3.0,2.6,18)); q((1.6,1.6,.3),stone,(3.2 if i%2 else -3.0,2.6,19.6))
FRUIT=(red,FL[1],nG)
def dressstreet(F,day=True,props=True):
    windows(); plasterup(); [dressfront(f,i,day) for i,f in enumerate(F)]
    for f in F: [remat(o,win) for o in f.e.children if o.type=='MESH' and o.data.materials and o.data.materials[0]==glassw and abs(abs(o.location.x)-3.3)<.02]
    if not props: return
    for i in range(5):
        x=(i-2)*11.2; r_=random.Random(i+7)
        for s in(-1,1):
            k=(i*2+(s>0))%5; a=x+s*4.25
            if k==0: barrel(a,9.0); barrel(a+s*1.15,8.9,0,.85); pot(a-s*1.2,8.95,i*9+3,.8)
            elif k==1: crate(a,8.8,0,1,8,None,FRUIT); crate(a+s*.3,9.0,1.0,.7,-12,None,(bread,)); pot(a-s*1.3,8.95,i*9+4,.9)
            elif k==2: pot(a,8.9,i*9+5,1.15); pot(a+s*1.15,9.05,i*9+6,.8); barrel(a-s*1.2,9.05,0,.75)
            elif k==3: [ball(.55,sackm,(a+j*.85*s-.4*s,8.95+.1*j,.42),None,(1,.8,.95),14) for j in range(2)]; ball(.5,sackm,(a,9.0,1.15),None,(1,.8,.8),14); crate(a+s*1.3,8.9,0,.8,-6)
            else: box((2.6,.7,.14),crate_,(a,8.7,.95),None,.03,1); [box((.14,.6,.95),wood,(a+t*1.05,8.7,.47),None,.03,1) for t in(-1,1)]; box((2.6,.12,.5),crate_,(a,9.02,1.55),None,.03,1); pot(a+s*1.7,8.95,i*9+8,.85)
    if day: [bunting(x-5.6,x+5.6,6.2+.5*(j%2),10.6,.8,13) for j,x in enumerate((-22.4,-11.2,0,11.2,22.4))]
# ---- people
hy=mat('hy',(.62,.34,.08),.6,bump=('noise',26,.6)); hb=mat('hb',(.05,.028,.018),.6,bump=('noise',26,.6)); hr=mat('hr',(.34,.09,.025),.6,bump=('noise',26,.6)); steel_=None; denim=mat('denim',(.06,.11,.24),.85,bump=('knit',26,.35)); shoe=mat('shoe',(.055,.03,.02),.35,coat=.4); sole=mat('sole',(.45,.38,.30),.8); cuffm=mat('cuffm',(.72,.68,.60),.8,bump=('knit',20,.3))
def groom(C,kind,belt=True,brow=hb):
    """A face, hair and clothes for each of the townspeople"""
    if getattr(C,'done',0): return C
    C.done=1; J=C.J; h=J['head']; t=J['torso']; sk=[o for o in h.children if o.type=='MESH'][0].data.materials[0]
    for i,(o,sc) in enumerate(C.eyes): s=-1 if i==0 else 1; o.location.x=s*.28; o.location.z=.79; ball(.036,white,(.030,-.088,.042),o,(1.2,1.6,.8),8); ball(.018,white,(-.03,-.09,-.045),o,(1.2,1.6,.8),6); C.eyes[i]=(o,(1.35,.34,1.9))
    face(C,sk,brow); [ball(.12,blush2,(s*.49,-.635,.50),h,(1.1,.12,.6),10) for s in(-1,1)] if kind in('kev','mayor','nan','baker','w0','w3') else None; softbox((.17,.12,.15),sk,(0,-.67,.62),h,.055,None,cuts=5)
    for m in(J['mats'] if 'mats' in J else [next(o for o in q.children if o.type=='MESH').data.materials[0] for q in(t,J['hpL'],J['elL'])])+[denim]: fibre(m) if m not in(sk,steel_) else None
    if belt: box((2.09,1.13,.22),leather,(0,0,.12),t,.04,2); box((.36,.08,.28),gold,(0,-.59,.12),t,.04,2); box((.20,.10,.13),leather,(0,-.60,.12),t,.02,1)
    B=lambda sz,m,l,r=None,bev=.04: softbox(sz,m,(l[0],l[1]-.035,l[2]),t,min(bev,min(sz)*.48),None,r,cuts=7)
    if kind=='kev': crop(h,hy,2,'messy'); [B((.62,.10,1.75),denim,(s*.70,-.52,1.10)) for s in(-1,1)]; B((2.06,.12,1.75),denim,(0,.52,1.1)); [B((.46,.13,.34),denim,(s*.36,-.56,1.86),(0,D(s*28),0)) for s in(-1,1)]; [B((.34,.06,.30),denim,(s*.70,-.59,1.25)) for s in(-1,1)]; [ball(.05,gold,(s*.44,-.59,1.0-.35*q),t,seg=8) for s in(-1,1) for q in(0,1,-1)]
    if kind=='tom': crop(h,hr,3,'swept'); [B((.20,1.12,.08),leather,(s*.62,0,2.02)) for s in(-1,1)]; [B((.20,.08,1.8),leather,(s*.62,-.53,1.1)) for s in(-1,1)]; [B((.42,.10,.24),cuffm,(s*.24,-.55,1.88),(0,D(s*24),0)) for s in(-1,1)]; [ball(.055,cream,(0,-.53,1.5-.38*q),t,seg=8) for q in range(3)]; box((1.1,.12,.9),mat('patch',(.4,.25,.1),.9),(0,-.5,-.55),J['hpL'],.03,1).scale=(.4,1,.5)
    if kind=='zed': crop(h,hb,4,'curls'); B((.10,.08,1.8),silver,(0,-.53,1.05)); tube([(-.72,-.36,2.0),(-.6,-.58,1.72),(0,-.62,1.6),(.6,-.58,1.72),(.72,-.36,2.0),(.55,.55,2.05),(-.55,.55,2.05),(-.72,-.36,2.0)],.20,mat('t4',(.25,.1,.4),.6),t); [B((.62,.08,.46),mat('t4',(.25,.1,.4),.6),(s*.52,-.54,.62)) for s in(-1,1)]; [tube([(s*.16,-.66,1.62),(s*.18,-.70,1.2)],.035,cream,t) for s in(-1,1)]
    if kind=='mayor': [B((.42,.12,1.5),suit,(s*.62,-.53,1.22),(0,D(s*-9),0)) for s in(-1,1)]; [ball(.07,gold,(0,-.54,1.45-.34*q),t,seg=10) for q in range(4)]; B((.5,.16,.3),white2,(0,-.55,1.84)); crop(h,whair,5,'sides',False)
    if kind=='teacher': [B((.40,.12,1.5),leather,(s*.60,-.53,1.22),(0,D(s*-10),0)) for s in(-1,1)]; B((.26,.10,.95),red,(0,-.56,1.3)); B((.34,.12,.24),red,(0,-.58,1.82)); [ball(.05,gold,(.28,-.56,.95-.3*q),t,seg=8) for q in range(2)]
    if kind=='baker': [B((.44,.12,.26),white2,(s*.25,-.55,1.88),(0,D(s*22),0)) for s in(-1,1)]; crop(h,hr,6,'sides',False); q_=empty('mu',(0,-.70,.54),h); tache(q_,hr,.46,4,.075,.12); B((.7,.06,.44),cream,(0,-.60,.42))
    if kind[:1]=='w' and kind[1:].isdigit(): i_=int(kind[1:]); crop(h,(hb,hr,hy,whair)[i_%4],i_,('messy','swept','curls')[i_%3])
    if kind=='gym': [B((.30,.08,1.9),white2,(s*.78,-.50,1.0)) for s in(-1,1)]; text('1',white2,.9,t,(0,-.52,1.05),(D(90),0,0),.02,.01); [box((.99,.99,.30),white2,(0,0,-.46),J['el'+k],.05,2) for k in'LR']; [box((.10,1.03,1.6),white2,(s*.49,0,-.6),J['hp'+k],.03,1) for s,k in((-1,'L'),(1,'R'))]
    if kind=='nan': tube([(-.95,-.40,1.75),(-.5,-.62,1.55),(0,-.66,1.25),(.5,-.62,1.55),(.95,-.40,1.75),(.7,.58,1.9),(-.7,.58,1.9),(-.95,-.40,1.75)],.26,cream,t); ball(.10,gold,(0,-.92,1.28),t,seg=10); box((1.25,.10,1.5),white2,(0,-.92,-.15),t,.05,2,rot=(D(-14),0,0)); [B((.24,.10,.24),FL[2],(x_,-.98,-.35),(0,D(45),0)) for x_ in(-.35,.35)]
    return C
def daylight(ev=.0):
    """Late afternoon: clear warm sun, cool sky in the shadows"""
    for o in S.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.data.color=(1,.78,.52); o.data.energy=6.0; o.data.angle=D(1.2); o.data.animation_data_clear()
    light('AREA',(8,-16,20),(0,8,4),2600,(.50,.68,1),14); S.view_settings.exposure=ev

import story as _so
_man=_so.man
KIND=dict(teach='teacher',mum='nan')
def man(name,*a,**k): kind=KIND.get(name,name); return groom(_man(name,*a,**k),kind,belt=kind not in('baker','gym','nan'),brow=whair if kind in('mayor','nan') else hr if kind in('tom','baker') else hy if kind=='kev' else hb)
def dress():
    install(); fibre(shirt,30,.4)
    for q in list(sys.modules.values()):
        if getattr(q,'man',None) is _man and getattr(q,'__name__','')!='look': q.man=man
    for q in(sys.modules.get('number_story'),): 
        if q: q.mum.__globals__['man']=man
# leaves, sleeves and hands are cached meshes: forget them when a scene is cleared, or the next scene in the same process crashes
import story as _sty
_reset=_sty.reset
def _fresh(seed):
    _reset(seed); _LP[0]=None
    import people; people._soft.clear(); people._cap.clear()
_sty.reset=_fresh
