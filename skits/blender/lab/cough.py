"""'The polite cough': in this town every door gives you an entrance, and Barry's is a small 'ahem'. Hardly any words."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stage
stage.NAMES[:]=['GYM','TOWN HALL',"BARRY'S",'BAKERY','ARMOURY']      # the shops of this story, left to right
from price2 import *
from number_story import mum
from look import *
dress(); man=man; steel_=None
_day,_night=daystreet,nightstreet
def daystreet(n,*a,**k): ground(); F=_day(n,*a,**k); dressstreet(F,True); daylight(); return F
def nightstreet(n,*a,**k): ground(); F=_night(n,*a,**k); dressstreet(F,False); return F
X=lambda i:(i-2)*11.2                                                  # middle of shop i; its door is at y=10
def em(name,c,e): return mat(name,c,.5,emit=e)
glowp=em('glowp',(1,.62,.22),5.5); fireY=em('fireY',(1,.42,.05),5); fireO=em('fireO',(1,.20,.015),3.5); fireR=em('fireR',(.75,.045,.01),2.6); smoke=mat('smoke',(.16,.15,.16),1); smokeL=mat('smokeL',(.42,.38,.36),1); steel=mat('steel',(.06,.065,.085),.3,.8,bump=('noise',18,.3)); blade=mat('blade',(.75,.8,.9),.12,1); scarf=mat('scarf',(.60,.015,.02),.8,sheen=.5); spk=mat('spk',(.82,.84,.90),.55,bump=('noise',30,.4)); crust=mat('crust',(.55,.27,.08),.7,bump=('noise',14,.6),noise=.3); berry=mat('berry',(.25,.02,.10),.25,coat=1); tank=mat('tank',(.65,.03,.03),.7); carpetm=mat('carpetm',(.48,.01,.02),.95,bump=('noise',60,.5),sheen=.6); dark_=mat('dark_',(.01,.008,.01),.9); shockm=em('shockm',(1,.72,.30),7)
CONF=[em('cf%d'%i,c,.9) for i,c in enumerate(((1,.12,.10),(1,.72,.05),(.08,.55,1),(.10,.8,.25),(1,.25,.65),(.55,.25,1)))]
FW=[em('fw%d'%i,c,11) for i,c in enumerate(((1,.25,.12),(1,.70,.15),(.15,.5,1),(.2,1,.4),(1,.25,.7),(.6,.35,1)))]
def beam_mat():
    m=bpy.data.materials.get('beamm')
    if m: return m
    m=bpy.data.materials.new('beamm'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N_=nt.nodes.new; L=nt.links.new; tc=N_('ShaderNodeTexCoord'); sp=N_('ShaderNodeSeparateXYZ'); r=N_('ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=1; r.inputs[3].default_value=.05; r.inputs[4].default_value=.30
    lw=N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; iv=N_('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; mu=N_('ShaderNodeMath'); mu.operation='MULTIPLY'; t=N_('ShaderNodeBsdfTransparent'); e=N_('ShaderNodeEmission'); e.inputs[0].default_value=(1,.86,.58,1); e.inputs[1].default_value=1.5; x=N_('ShaderNodeMixShader'); o=N_('ShaderNodeOutputMaterial')
    L(tc.outputs['Generated'],sp.inputs[0]); L(sp.outputs[2],r.inputs[0]); L(lw.outputs[1],iv.inputs[1]); L(r.outputs[0],mu.inputs[0]); L(iv.outputs[0],mu.inputs[1]); L(mu.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
def soft(name,c,e=0,pw=1.6):
    """Smoke or fireball: solid in the middle, see-through at the edge"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N_=nt.nodes.new; L=nt.links.new; lw=N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; iv=N_('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; pw_=N_('ShaderNodeMath'); pw_.operation='POWER'; pw_.inputs[1].default_value=pw
    tc=N_('ShaderNodeTexCoord'); no=N_('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; no.inputs['Detail'].default_value=5; r=N_('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.62; r.inputs[3].default_value=.25; mu=N_('ShaderNodeMath'); mu.operation='MULTIPLY'; t=N_('ShaderNodeBsdfTransparent'); x=N_('ShaderNodeMixShader'); o=N_('ShaderNodeOutputMaterial'); sh=N_('ShaderNodeEmission' if e else 'ShaderNodeBsdfDiffuse'); sh.inputs[0].default_value=(*c,1)
    if e: sh.inputs[1].default_value=e
    L(lw.outputs[1],iv.inputs[1]); L(iv.outputs[0],pw_.inputs[0]); L(tc.outputs['Object'],no.inputs['Vector']); L(no.outputs['Fac'],r.inputs[0]); L(pw_.outputs[0],mu.inputs[0]); L(r.outputs[0],mu.inputs[1]); L(mu.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(sh.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
smoke=soft('smokeS',(.10,.09,.10)); smokeL=soft('smokeLS',(.50,.45,.42)); fb1=soft('fb1',(1,.17,.01),2.2,1.0); fb2=soft('fb2',(1,.42,.04),3.6,1.0)
S.cycles.transparent_max_bounces=max(28,S.cycles.transparent_max_bounces)
def puffs(k,f0,f1,c,rad,m=None,big=1):
    """Smoke that swells, rises and thins out to nothing by f1"""
    for i in range(k):
        a=R.uniform(0,6.28); d=Vector((math.cos(a),math.sin(a)*.7,R.uniform(-.1,.8))); q=rad*R.uniform(.35,1.05); s=big*rad*R.uniform(.14,.30); b=ball(1,m or smokeL,(0,0,-50),seg=14); b.visible_shadow=False; b.rotation_euler=(a,a*2,0)
        for f in range(f0-1,f1+2): u=min(1,max(0,(f-f0)/(f1-f0))); k_=1-(1-u)**2.6; key(b,'location',(c[0]+d.x*q*k_,c[1]+d.y*q*k_,max(.2,c[2]+d.z*q*.6*k_+u*1.6)),f); key(b,'scale',(max(.001,s*min(1,u*7+.25)*(1-u**2.2)) if f>=f0 else .001,)*3,f)
def fireball(c,f,rad=4,s=1): puffs(20,f,f+20,c,rad,fb1,1.1); puffs(12,f,f+13,c,rad*.7,fb2,1.1); l=light('POINT',(c[0],c[1]-2,c[2]+1),(0,0,0),0,(1,.45,.12),.8); le(l,[(f-1,0),(f+1,5200*s),(f+6,1800*s),(f+16,0)])
def flame_mat():
    """A flame drawn by moving noise on a flat sheet: dark red at the edge, orange, then yellow in the core"""
    m=bpy.data.materials.get('flamem')
    if m: return m
    m=bpy.data.materials.new('flamem'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N_=nt.nodes.new; L=nt.links.new
    def ma(op,a,b=None):
        q=N_('ShaderNodeMath'); q.operation=op
        for k,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[k].default_value=v
            else: L(v,q.inputs[k])
        return q.outputs[0]
    tc=N_('ShaderNodeTexCoord'); sp=N_('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); X_,Z=sp.outputs[0],sp.outputs[2]; oi=N_('ShaderNodeObjectInfo'); tm=N_('ShaderNodeValue'); tm.name='T'
    cb=N_('ShaderNodeCombineXYZ'); L(ma('MULTIPLY',X_,3.0),cb.inputs[0]); L(ma('SUBTRACT',ma('MULTIPLY',Z,3.2),tm.outputs[0]),cb.inputs[2]); L(ma('ADD',ma('MULTIPLY',oi.outputs['Random'],40),ma('MULTIPLY',tm.outputs[0],.25)),cb.inputs[1])
    no=N_('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.5; no.inputs['Detail'].default_value=4; no.inputs['Distortion'].default_value=.7; L(cb.outputs[0],no.inputs['Vector']); nz=ma('SUBTRACT',no.outputs['Fac'],.5)
    xw=ma('ADD',X_,ma('MULTIPLY',ma('MULTIPLY',nz,Z),.9)); wd=ma('ADD',ma('MULTIPLY',ma('SUBTRACT',1,Z),.34),.05); side=ma('DIVIDE',ma('ABSOLUTE',xw),wd); body_=ma('SUBTRACT',ma('SUBTRACT',1.15,side),ma('MULTIPLY',Z,.55)); v=ma('ADD',body_,ma('MULTIPLY',nz,ma('ADD',ma('MULTIPLY',Z,2.6),.7))); v=ma('MINIMUM',v,ma('MULTIPLY',ma('SUBTRACT',1,Z),4))
    r=N_('ShaderNodeValToRGB'); el=r.color_ramp.elements; el[0].position=.05; el[0].color=(.7,.03,.0,1); el[1].position=.85; el[1].color=(1,.72,.22,1); q=el.new(.38); q.color=(1,.22,.01,1); L(v,r.inputs[0]); st=N_('ShaderNodeMapRange'); st.inputs[3].default_value=1.3; st.inputs[4].default_value=5.0; L(v,st.inputs[0]); al=N_('ShaderNodeMapRange'); al.inputs[1].default_value=.02; al.inputs[2].default_value=.30; L(v,al.inputs[0])
    t=N_('ShaderNodeBsdfTransparent'); e=N_('ShaderNodeEmission'); x=N_('ShaderNodeMixShader'); o=N_('ShaderNodeOutputMaterial'); L(r.outputs[0],e.inputs[0]); L(st.outputs[0],e.inputs[1]); L(al.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
def fresh(ev=.05):
    """Undo what an earlier night shot did to the shared window light"""
    w=bpy.data.materials['win'].node_tree; w.animation_data_clear(); b=w.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value=.55 if ev>-.39 and ev!=-.42 else 1.1; S.view_settings.exposure=ev
def clearpanes(F): [bpy.data.objects.remove(o) for o in list(F.e.children) if o.type=='MESH' and abs(abs(o.location.x)-3.3)<.02 and abs(o.location.y-.12)<.01 and abs(o.location.z-4.6)<.01]
def swing(F,ks,out=True):
    """Open and close a shop door. ks: [(frame, degrees open)]"""
    for f,a in ks: key(F.h,'rotation_euler',(0,0,D(-a)),f)
def burstopen(F,f,to=108): swing(F,[(1,0),(f-1,0),(f+4,to+14),(f+9,to-6),(f+14,to)])
def glowroom(F,ks=None,e=900):
    """Warm light behind a door, with space to walk out of"""
    for o in list(F.e.children):
        if o.type=='MESH' and abs(o.location.y-.6)<.01 and abs(o.location.z-4.7)<.01: bpy.data.objects.remove(o)
    x,y=F.e.location.x,F.e.location.y; box((4.4,.1,8.6),glowp,(0,5.2,4.2),F.e,0); [box((.1,5,8.6),plaster,(s*2.15,2.7,4.2),F.e,0) for s in(-1,1)]; box((4.4,5,.1),wood,(0,2.7,8.2),F.e,0); box((4.4,5.4,.1),planks,(0,2.5,.0),F.e,0)
    l=light('AREA',(x,y+3.6,6.2),(x,y-6,0),e,(1,.66,.28),3.2); le(l,ks) if ks else 0; return l
def spot(x,y,src,ks,aim=(0,0,3),r=2.3):
    """A theatre light with a beam you can see. ks: [(frame, 0..1)]"""
    s=Vector(src); t=Vector((x,y,0)); L_=(t-s).length; l=light('SPOT',src,tuple(t+Vector((0,0,2.5))),0,(1,.88,.66),.3); l.spot_size=D(34); l.spot_blend=.5; le(l,[(f,9000*v) for f,v in ks])
    b=lathe([(.12,0),(r,-1)],beam_mat(),src,seg=40); b.scale=(1,1,L_); b.rotation_euler=(t-s).to_track_quat('-Z','Y').to_euler(); b.visible_shadow=False
    for f,v in ks: b.hide_render=v<.02; b.keyframe_insert('hide_render',frame=f)
    lathe([(1e-4,.25),(.35,.2),(.4,-.3),(.32,-.32)],black,src,seg=16).rotation_euler=b.rotation_euler; return b
def confetti(k,f0,n,src,v=(0,-.10,.34),sp=.11,seed=1,size=1):
    """Paper thrown into the air that flutters down"""
    r_=random.Random(seed); me=[box((.2,.02,.13),m,(0,0,-60),None,0).data for m in CONF]
    for i in range(k):
        o=link(bpy.data.objects.new('cft',me[i%6])); t=f0+int(r_.random()**2*8); p=Vector(src)+Vector((r_.uniform(-.4,.4),r_.uniform(-.3,.3),r_.uniform(-.4,.4))); q=Vector(v)+Vector((r_.gauss(0,sp),r_.gauss(0,sp*.8),r_.gauss(0,sp*.8))); s=size*r_.uniform(.7,1.4); w=(r_.uniform(-.5,.5),r_.uniform(-.5,.5),r_.uniform(-.3,.3)); ph=r_.uniform(0,6); key(o,'scale',(.001,)*3,t-1); key(o,'scale',(s,)*3,t)
        for f in range(t,n+2):
            key(o,'location',tuple(p),f); key(o,'rotation_euler',tuple(a*(f-t) for a in w),f); q=Vector((q.x*.955+.004*math.sin(f*.25+ph),q.y*.955+.003*math.cos(f*.2+ph),max(-.075,q.z*.97-.013))); p=p+q
            if p.z<.05: p.z=.05; q=Vector((0,0,0)); w=(0,0,0) if False else w
def fire(x,y,z,f0,f1,h=6,s=1,seed=1):
    """A roaring gas jet"""
    m=flame_mat(); T_=m.node_tree.nodes['T'].outputs[0]; [(setattr(T_,'default_value',f*.16),T_.keyframe_insert('default_value',frame=f)) for f in range(1,f1+2)]
    for i,(dx,dy,rz,k) in enumerate(((0,0,0,1),(.25,.35,14,.86),(-.3,.5,-16,.92),(0,-.3,60,.7))):
        me=bpy.data.meshes.new('fm'); me.from_pydata([(-.75,0,0),(.75,0,0),(.75,0,1),(-.75,0,1)],[],[(0,1,2,3)]); me.materials.append(m); o=link(bpy.data.objects.new('fm',me)); o.location=(x+dx*s,y+dy*s,z); o.rotation_euler=(0,0,D(rz)); o.visible_shadow=False
        for f in range(f0-1,f1+2): on=min(1,max(0,(f-f0+1)/5))*min(1,max(0,(f1-f+1)/6)); fl=1+.07*math.sin(f*1.7+i*2+seed)+.05*math.sin(f*2.9+seed); key(o,'scale',(max(.001,2.6*s*k*min(1,on*1.6)),1,max(.001,h*1.15*k*on*fl)),f)
    l=light('POINT',(x*.94,y-1.4,z+2.4),(0,0,0),0,(1,.36,.08),.5); le(l,[(f0-1,0)]+[(f,(420+170*math.sin(f*1.9+x))*s) for f in range(f0+2,f1,2)]+[(f1+3,0)])
def strike(x,y,f,seed=1,life=4,top=26,e=9000):
    """One lightning bolt from the clouds to the ground, with its flash"""
    for j,(rd,jj) in enumerate(((.10,1.5),(.05,2.1))): hold(bolt(Vector((x+(j-.5)*3,y+2,top)),Vector((x,y,.1)),seed*10+j,rad=rd,j=jj),f,life)
    le(light('AREA',(x,y-3,14),(x,y,2),0,(.50,.66,1),6),[(f-1,0),(f,e),(f+2,e*.25),(f+3,e*.8),(f+8,0)])
def firework(c,f0,col_,rad=9,k=46,seed=1,n=999):
    r_=random.Random(seed); me=lathe([(1e-4,-.5),(.10,.1),(.16,.4),(1e-4,.55)],FW[col_%6],(0,0,-90),seg=5).data; c=Vector(c)
    for i in range(k):
        z=1-2*(i+.5)/k; a=i*2.399; d=Vector((math.cos(a)*math.sqrt(1-z*z),math.sin(a)*math.sqrt(1-z*z),z)); v=rad*r_.uniform(.86,1.06); life=r_.randint(26,34); o=link(bpy.data.objects.new('fw',me)); key(o,'scale',(.001,)*3,f0-1)
        for f in range(f0,min(n+1,f0+life)+1):
            u=(f-f0+.5)/life; p=c+d*v*(1-(1-min(1,u))**2.6)-Vector((0,0,2.8*u*u)); s=max(.001,max(0,1-u)**.6); key(o,'location',tuple(p),f); key(o,'rotation_euler',(d*(1-u)-Vector((0,0,.5*u))).to_track_quat('Z','Y').to_euler(),f); key(o,'scale',(s,s,s*(.7+1.6*(1-u))),f)
def shock(f0,c,rad=30,life=20,z=.3,h=1):
    """The cough itself: a gold ring racing over the ground"""
    for j in range(3):
        o=lathe([(.95,0),(1,.01),(1.015,.05),(1,.10),(.985,.05)],shockm,(c[0],c[1],z+j*1.1),seg=96); o.visible_shadow=False; g=f0+j*3
        for f in range(g-1,g+life+1): u=max(0,(f-g)/life); k=rad*(1-(1-u)**1.8); key(o,'scale',(max(.001,k),)*2+(max(.001,h*(5-j)*(1-u)),),f)
        for f,h_ in((1,True),(g,False),(g+life,True)): o.hide_render=h_; o.keyframe_insert('hide_render',frame=f)
def pie(p,loc,s=1):
    e=empty('pie',loc,p); e.scale=(s,)*3; lathe([(.75,0),(1.05,.38),(1.1,.40),(1.0,.44),(1e-4,.42)],silver,(0,0,0),e,seg=36); lathe([(1.0,.40),(.9,.62),(.5,.74),(1e-4,.78)],crust,(0,0,0),e,seg=36); [ball(.13,berry,(.55*math.cos(a),.55*math.sin(a),.74),e,seg=10) for a in [i*1.047 for i in range(6)]]; ball(.15,berry,(0,0,.82),e,seg=10); return e
FLEX=dict(shL=(0,98,0),elL=(0,84,0),shR=(0,-98,0),elR=(0,-84,0))
def gym(n,x,y,yaw=0,**T):
    C=man('gym',tank,skin,navy,skin,x,y,yaw,1.12); [setattr(C.J[k],'scale',(1.42,1.42,1.12)) for k in('shL','shR')]; h=C.J['head']; box((1.38,1.38,.26),red,(0,0,1.02),h,.08,2); box((1.36,1.36,.34),hair,(0,.05,1.28),h,.14,3); [box((.42,.12,.12),hair,(s*.25,-.67,1.06),h,.03,2,rot=(0,s*.2,0)) for s in(-1,1)]; act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
def rival(n,x,y,yaw=0,**T):
    """The local hero: dark armour, silver spikes, red scarf, a sword nobody needs"""
    J=body('Rival',steel,steel,dark_,pale); h=J['head']; t=J['torso']; C=Char(); C.J=J; C.kind='noob'; C.eyes=[]; box((1.3,1.3,1.3),pale,(0,0,.68),h,.26,6)
    for s in(-1,1): e=empty('eye',(s*.27,-.64,.82),h); ball(.14,black,(0,0,0),e); ball(.045,white,(.03,-.12,.06),e); C.eyes.append((e,(1,.35,.95))); ball(.62,steel,(s*1.5,0,1.85),t,(1.05,1.05,.8),16); [lathe([(.13,0),(1e-4,.55)],blade,(s*(1.5+q*.32),0,2.2),t,seg=8,rot=(0,s*(.25+q*.5),0)) for q in(0,1)]
    strands(spk); softbox((1.42,1.38,.5),spk,(0,.06,1.16),h,.2); r_=random.Random(8)
    for i in range(15): a=i/15*6.283; q=.42 if i%2 else .60; L__=r_.uniform(.9,1.3); clump(h,spk,(q*math.cos(a),q*math.sin(a)+.05,1.30),(1.15*q*math.cos(a),1.15*q*math.sin(a)+.05,1.30+L__*.7),((q+.42)*math.cos(a+.15),(q+.42)*math.sin(a+.15)+.10,1.34+L__),.25,1.5)
    for i in range(5): clump(h,spk,(-.52+i*.26,-.40,1.36),(-.62+i*.28,-.86,1.48),(-.50+i*.24,-.78,.98+.10*(i%2)),.15,2)
    for i in range(7): x_=-.66+.22*i; clump(h,spk,(x_*.7,.4,1.4),(x_*1.2,1.1,1.3),(x_*1.1,.95,.25+.1*(i%2)),.18)
    C.mouth=empty('m',(0,-.65,.36),h); ball(.16,black,(0,0,0),C.mouth); C.mouth.scale=(1.2,.25,.3); face(C,pale,spk,.27,.82,1.10,-.655,.36)
    tube([(-.75,-.35,2.0),(0,-.68,1.86),(.75,-.35,2.0),(.6,.5,2.08),(-.6,.5,2.08),(-.75,-.35,2.0)],.26,scarf,t); C.tail=empty('tl',(.5,.6,2.0),t); tube([(0,0,0),(.7,.35,-.2),(1.5,.45,-.15),(2.3,.6,-.45)],.22,scarf,C.tail,radii=[1,1.1,.9,.3])
    box((1.7,.10,.9),steel,(0,-.56,1.2),t,.05); box((2.06,1.08,.22),leather,(0,0,.12),t,.04); box((.4,.1,.3),gold,(0,-.56,.12),t,.04)
    C.sword=sword(t,(.1,.72,1.2),(0,D(35),0)) if T.pop('sword',True) else None
    act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); [key(C.tail,'rotation_euler',(D(8*math.sin(f*.4)),D(-10+12*math.sin(f*.33)),D(10*math.sin(f*.27))),f) for f in range(1,n+1,2)]; return C
def sword(p,loc,rot): e=empty('sw',loc,p); e.rotation_euler=rot; box((.55,.12,4.2),blade,(0,0,1.0),e,.05,1); lathe([(.36,0),(1e-4,.6)],blade,(0,0,3.05),e,seg=4).scale=(.85,.2,1); box((1.5,.28,.24),gold,(0,0,-1.15),e,.06,2); box((.24,.24,1.0),leather,(0,0,-1.7),e,.05,2); ball(.22,red,(0,0,-2.3),e,seg=12); return e
def nan(n,x,y,yaw=0,**T): m=mum(x,y,yaw); act(m,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return m
def stroll(C,f0,f1,a,b,amp=26,cad=.32,lean=0):
    """A proud, slow walk with a little bounce"""
    go(C,f0,f1,a,b,.12,cad); [key(C.J['root'],'location',tuple(b),f) for f in range(f1+1,f1+260)]       # and he stays where he stopped
    [key(C.J[j],'rotation_euler',(0,0,0),f1+6) for j in('hpL','hpR','knL','knR','hip')]
    for f in range(f0,f1+1): w=f*cad; s=math.sin(w); c=math.cos(w); pose(C.J,f,dict(hpL=(-amp*s,0,0),hpR=(amp*s,0,0),knL=(max(0,-c)*amp*1.2+3,0,0),knR=(max(0,c)*amp*1.2+3,0,0),hip=(lean,3*s,2*s)))
UP=dict(shL=[(1,(-168,0,-14))],shR=[(1,(-168,0,14))],elL=[(1,(-8,0,0))],elR=[(1,(-8,0,0))]); WIDE=dict(shL=[(1,(0,78,0))],shR=[(1,(0,-78,0))],elL=[(1,(0,8,0))],elR=[(1,(0,-8,0))])
def carpet(X_,f0,L_=13):
    c=empty('cp',(X_,9.7,.03)); box((3.0,L_,.05),carpetm,(0,-L_/2,0),c,.01,1); [box((.14,L_,.06),gold,(s*1.42,-L_/2,0),c,.01,1) for s in(-1,1)]; r=lathe([(1e-4,-1.55),(.34,-1.55),(.34,1.55),(1e-4,1.55)],carpetm,(X_,9.7,.34),seg=20,rot=(0,D(90),0))
    for f in range(f0-1,f0+17): u=ease((f-f0)/15); key(c,'scale',(1,max(.001,u),1),f); key(r,'location',(X_,9.7-L_*u,.34*(1-.7*u)+.02),f); key(r,'scale',(1-.7*u,)*2+(1,),f)
import rain as _rain
_RF,_SP=_rain.rainfall,_rain.splashes
def night_town(n,at=(0,4),rain_=True,lit=True,deep=False,mid="BARRY'S",ev=-.62,slant=.12):
    _rain.rainfall=(lambda m,a: _RF(m,a,4600,slant=slant)) if rain_ else (lambda *a:0); _rain.splashes=_SP if rain_ else (lambda *a:0)
    F=nightstreet(n,at,deep=deep,mid=mid); fresh(ev)
    if not rain_: bigmoon((13,78,50),9,2.2); S.view_settings.exposure=ev
    if not lit:
        w=bpy.data.materials['win'].node_tree.nodes['Principled BSDF']; w.inputs['Emission Strength'].default_value=.10
        for o in list(S.objects):
            if o.type=='LIGHT' and o.data.type=='POINT': o.data.energy*=.04
    return F
paperoff=lambda v:[q.inputs['Emission Strength'].__setattr__('default_value',v) for q in paper.node_tree.nodes if q.type=='BSDF_PRINCIPLED']
COUGH=dict(shR=(-128,0,-34),elR=(-52,0,0))
def cough(a,b,dip=9):
    """Fist to the mouth, a small dip of the head"""
    return dict(shR=[(1,(6,0,8)),(a-12,(6,0,8)),(a-3,(-98,0,-49)),(b+6,(-98,0,-49)),(b+16,(6,0,8))],elR=[(1,(-14,0,0)),(a-12,(-14,0,0)),(a-3,(-5,0,0)),(b+6,(-5,0,0)),(b+16,(-14,0,0))],head=[(1,(0,0,0)),(a-3,(2,0,0)),(a+3,(dip,0,0)),((a+b)//2,(dip*.3,0,0)),(b-2,(dip,0,0)),(b+8,(0,0,0))])
# ------------------------------------------------------------ the rule, by day
def nolamps():
    for o in list(S.objects):
        if o.type=='MESH' and o.parent is None and abs(o.location.y-6.6)<.01 and abs(abs(o.location.x)-5.6)*abs(abs(o.location.x)-16.8)<.01 and len(o.data.vertices)<200: bpy.data.objects.remove(o)
def v1(n,L):                                                           # every door gives you an entrance
    F=daystreet(n,(0,4),walk_=False); nolamps(); fresh(); t=[1,int(n*.34),int(n*.66)]
    for i,g in((0,t[0]),(1,t[1]),(3,t[2])): (burstopen(F[i],g) if i else swing(F[0],[(1,64),(3,122),(8,102),(14,108)])); glowroom(F[i],[(1,60),(g,100),(g+4,900)])
    A1=guy('teacher',n,X(0),8.4,0,False,**A(WIDE,mood=[(1,'proud')],mouth=[(1,1.4)],loc=[(1,(X(0),9.6,0)),(10,(X(0),6.2,0))])); fire(X(0)-3.0,7.4,0,-5,n,7,1.15,1); fire(X(0)+3.0,7.4,0,-5,n,7,1.15,2)
    A2=guy('tom',n,X(1),8.4,0,False,**A(UP,mouth=[(1,1.4)],loc=[(1,(X(1),12,0)),(t[1]+1,(X(1),12,0)),(t[1]+10,(X(1),7.2,0))])); [confetti(80,t[1]+1,n,(X(1)+s*1.6,9,1.5),(s*.07,-.12,.36),.10,3+s) for s in(-1,1)]
    A3=guy('zed',n,X(3),8.4,0,False,**A(WIDE,mouth=[(1,1.4)],loc=[(1,(X(3),12,0)),(t[2]+1,(X(3),12,0)),(t[2]+9,(X(3),7.2,0))])); [strike(X(3)+x,y,t[2]+q,i+3,4,24,7000) for i,(x,y,q) in enumerate(((-3.4,6.4,2),(3.6,6.0,7),(-2.6,5.0,14)))]
    bar(n,0,5.4,0,head=[(1,(0,0,-50)),(t[1],(0,0,-30)),(t[2],(0,0,44))],mood=[(1,'shy')],gaze=[(1,(-1,0)),(t[1],(-1,0)),(t[2],(1,.3))],blink=[(1,-.06)]); [guy(k_,n,x,y,yw,False,head=[(1,(-6,0,0))],mouth=[(1,.9)],mood=[(1,'shock')]) for k_,x,y,yw in(('baker',-5.6,8.0,60),('kev',5.6,8.2,-60))]
    vw(n,((X(0)-1.0,-6.4,2.6),(X(0)+1.5,8,4.0)),((X(3)-2.4,-6.8,2.6),(X(3)-.6,8,4.4)),22,3,push=.35,roll=(-3,2),sh=[(t[0],.12),(t[1],.10),(t[2],.16)]); SHARP.update(range(1,n+1))
def v2(n,L):                                                           # the mayor
    F=daystreet(n,(X(1),4),walk_=False); fresh(-.35); k=int(n*.60); x=X(1); g=8; burstopen(F[1],g,112); glowroom(F[1],[(1,80),(g,120),(g+5,1600)]); carpet(x,g+2); M_=guy('mayor',n,x,12.5,0,False,shR=[(1,(-150,0,16)),(k,(-150,0,16)),(k+6,(-160,0,30)),(k+12,(-150,0,4)),(k+18,(-160,0,30)),(k+24,(-150,0,4)),(k+30,(-160,0,30))],elR=[(1,(-20,0,0))],shL=[(1,(10,0,-14))],head=[(1,(-10,0,0)),(k,(-12,0,-14)),(n,(-12,0,14))],mouth=[(1,.3),(k,.3),(k+5,1.3)],mood=[(1,'smug'),(k+3,'proud')],hold_=dict(R=[(1,'open')],L=[(1,'fist')])); stroll(M_,g,n,(x,12.4,0),(x,3.4,0),24,.34)
    for s in(-1,1): spot(x+s*.3,4.6,(x+s*7,-1,13),[(1,0),(g+3,0),(g+5,1),(n,1)]); confetti(110,g+6,n,(x+s*4.4,6.0,.4),(-s*.07,-.02,.44),.09,5+s,1.2)
    [guy(q,n,xx,y,yw,False,mouth=[(1,1.1)],shL=[(1,(-150,0,-20)),(12,(-130,0,-20)),(24,(-150,0,-20)),(36,(-130,0,-20)),(48,(-150,0,-20)),(60,(-130,0,-20))],shR=[(1,(-130,0,20)),(12,(-150,0,20)),(24,(-130,0,20)),(36,(-150,0,20)),(48,(-130,0,20))]) for q,xx,y,yw in(('kev',x-4.6,3.6,-70),('zed',x+4.8,4.0,70),('tom',x-5.0,.6,-80),('baker',x+5.0,.8,80))]
    vw(n,((x-1.5,-9.6,1.7),(x,8,4.3)),((x-.9,-7.4,1.5),(x,7,4.4)),24,3,end=k,roll=(-3,0),sh=(g+3,.10),push=.2); vw(n,((x+1.0,-3.6,3.9),(x,4.6,4.7)),((x+.5,-3.4,4.1),(x,4.0,5.0)),30,1.8,start=k+1,roll=(3,-1),push=.2)
def v3(n,L):                                                           # the gym
    F=daystreet(n,(X(0),4),walk_=False); fresh(-.25); x=X(0); g=12; glowroom(F[0],[(1,120),(g+4,1500)]); fly(F[0].h,g,g+15,(-1.7,0,0),(3.4,-20,1.0),1.6,(-7,1.5,2.0)); C=gym(n,x,12.5,0,head=[(1,(6,0,0)),(g+16,(6,0,0)),(g+24,(-8,0,0))],mouth=[(1,.2),(g+22,.2),(g+26,1.4)],mood=[(1,'angry')],hold_=[(1,'fist')],shL=[(1,(0,20,0)),(g+16,(0,20,0)),(g+25,FLEX['shL'])],elL=[(1,(-10,0,0)),(g+16,(-10,0,0)),(g+25,FLEX['elL']),(g+32,(0,100,0)),(g+38,(0,80,0)),(g+44,(0,100,0)),(g+50,(0,80,0))],shR=[(1,(0,-20,0)),(g+16,(0,-20,0)),(g+25,FLEX['shR'])],elR=[(1,(-10,0,0)),(g+16,(-10,0,0)),(g+25,FLEX['elR']),(g+32,(0,-100,0)),(g+38,(0,-80,0)),(g+44,(0,-100,0)),(g+50,(0,-80,0))],loc=[(1,(x,12,0)),(g+4,(x,12,0)),(g+17,(x,5.4,0))])
    [pose(C.J,f,dict(hpR=(a,0,0),knR=(b,0,0))) for f,a,b in((1,0,0),(g-6,-60,80),(g,-96,4),(g+5,-90,10),(g+10,0,0))]; fireball((x,8.8,3),g,3.4,.6); puffs(12,g,g+26,(x,8.6,2),5,smokeL); sparks(50,g,n,(x,9,3),6,'burst',fireY,1.6); [fire(x+s*3.3,5.4,0,g+18,n,8.5,1.35,3+s) for s in(-1,1)]; [fire(x+s*6.3,7.4,0,g+22,n,7,1.0,8+s) for s in(-1,1)]
    vw(n,((x+1.2,-8.4,1.6),(x,8,4.0)),((x+.5,-6.4,1.5),(x,6,4.3)),24,3,roll=(4,-2),push=.3,sh=[(g,.35),(g+18,.25)])
def v4(n,L):                                                           # nan and her pie
    x=X(3); F=daystreet(n,(x,4),walk_=False); fresh(-.75); g=8; swing(F[3],[(1,0),(g,0),(g+16,118),(n,122)]); glowroom(F[3],[(1,80),(g+10,1100)]); N_=nan(n,x,12.4,0,shL=[(1,(-62,0,12)),(g+24,(-62,0,12)),(g+31,(-166,0,8))],shR=[(1,(-62,0,-12)),(g+24,(-62,0,-12)),(g+31,(-166,0,-8))],elL=[(1,(-20,0,0)),(g+31,(-6,0,0))],elR=[(1,(-20,0,0)),(g+31,(-6,0,0))],head=[(1,(4,0,0)),(g+24,(6,0,0)),(g+32,(-14,0,0))],mouth=[(1,.2),(g+30,.2),(g+33,1.3)],mood=[(1,'happy'),(g+28,'joy')],hold_=[(1,'open')]); stroll(N_,g+4,g+24,(x,12.2,0),(x,5.2,0),18,.5); P=pie(None,(x,0,3),1.05)
    for f in range(1,n+1): S.frame_set(f); a=N_.J['hdL'].matrix_world.translation; b=N_.J['hdR'].matrix_world.translation; m=(a+b)/2; key(P,'location',(m.x,m.y-.15,m.z+(.55 if m.z>5.5 else -.1)),f)
    [strike(x+q,y,g+f,i+20,5,25,11000) for i,(q,y,f) in enumerate(((-4.6,7.0,29),(4.8,7.4,33),(-3.0,9.0,39),(5.6,5.0,45),(-6.2,5.0,51),(3.4,8.6,56)))]; light('AREA',(x-3,-4,7),(x,5,4),330,(1,.8,.55),3); pz=[(Vector((x,5,7.6)))]; [hold(bolt(Vector((x+math.cos(a)*3.4,5+.4*math.sin(a),7.4+3.0*abs(math.sin(a)))),Vector((x,4.9,7.0)),i+60,rad=.035,j=.5),g+31+i*5,4) for i,a in enumerate((.6,2.4,1.5,.3,2.8,1.1))]
    vw(n,((x-1.8,-8.6,1.7),(x,8,4.0)),((x-.9,-6.0,1.3),(x,5,5.3)),25,3,roll=(-4,2),push=.4,sh=[(g+29,.24),(g+39,.18)])
def v5(n,L):                                                           # the local hero
    a,b=L['xs1']; x=X(4); F=daystreet(n,(x,4),walk_=False); fresh(-.35); g=14; k=a-8; glowroom(F[4],[(1,60),(g,80),(g+2,1500),(g+12,600)]); fly(F[4].h,g,g+14,(-1.7,0,0),(-6.5,-19,3.0),2.2,(6,2.5,-3)); jolts(F[4].h,[]) if 0 else 0
    C=rival(n,x,12.6,0,shL=[(1,(8,14,0))],shR=[(1,(8,-14,0)),(a-6,(8,-14,0)),(a+2,(-86,0,8))],elR=[(1,(-14,0,0)),(a+2,(-8,0,0))],head=[(1,(10,0,0)),(g+34,(-4,0,0)),(a-4,(-8,0,-8)),(b,(-8,0,6))],mouth=[(1,.2)]+tk(L,'xs1'),mood=[(1,'angry'),(a-10,'smug')],hold_=dict(L=[(1,'fist')],R=[(1,'fist'),(a+1,'point')])); stroll(C,g+6,a-6,(x,12.4,0),(x,4.8,0),28,.36,3)
    fireball((x,8.4,3.0),g,5.5,1.3); puffs(22,g+2,g+46,(x,8.4,1.6),7.5,smoke); puffs(12,g+2,g+40,(x,9,4.4),6.5,smoke); light('AREA',(x-3.4,-2.4,6.4),(x,5,4),620,(1,.80,.60),2.4); light('AREA',(x+4.4,1.0,6.4),(x,5,4),420,(1,.35,.12),1.6); clash((x,8.8,3.6),g,3,60,6); sparks(90,g,n,(x,8.8,3.4),10,'burst',fireO,2.0); sparks(60,g+16,n,(x,5,4),6,'hang',fireO,.8); [fly(box((.5,.2,r_*1.4),wood,(0,0,-50),None,.03,1),g,g+20+i,(x,9.4,3),(x+math.cos(i*1.3)*8,1.5-(i%4),.15),2+i%3,(5+i,3,2)) for i,r_ in enumerate((1,.7,1.3,.9,1.1,.6,1.2,.8,1,.7))]
    [guy(q,n,xx,y,yw,False,mouth=[(1,.3),(g+2,1.3)],mood=[(1,'calm'),(g+1,'scared')],hold_=[(1,'relax'),(g+4,'open')],shL=[(1,(6,0,-8)),(g,(6,0,-8)),(g+6,(-120,0,-30))],shR=[(1,(6,0,8)),(g,(6,0,8)),(g+6,(-120,0,30))]) for q,xx,y,yw in(('kev',x-6.4,3.0,-60),('teacher',x-7.6,.4,-70))]
    vw(n,((x+1.6,-7.6,1.3),(x,9,4.2)),((x+.8,-6.0,1.1),(x,6,4.6)),24,3,end=k,roll=(5,-3),push=.2,sh=[(2,.05),(8,.07),(g,.5)]); vw(n,((x-1.3,-4.6,3.2),(x+.1,4.8,4.6)),((x-.8,-3.6,3.3),(x+.1,4.8,4.7)),32,1.6,start=k+1,roll=(-4,-2),push=.3); SHARP.update(range(g-2,g+18))
def v6(n,L):                                                           # Barry's
    a,b=L['xb1']; F=daystreet(n,(0,4),walk_=False); fresh(); k=a-15; g=8; swing(F[2],[(1,0),(g,0),(g+22,122),(n,124)]); q=cough(a,b); q['head']=[(1,(0,0,0)),(g+30,(0,0,0)),(g+37,(0,0,-46)),(g+47,(0,0,-46)),(g+55,(0,0,44)),(k-3,(0,0,44)),(k,(0,0,0))]+[h for h in q['head'] if h[0]>k]+[(b+24,(0,0,0))]; B=bar(n,0,12.6,0,mood=[(1,'happy'),(g+34,'shy')],gaze=[(1,(0,0)),(g+33,(0,0)),(g+37,(-1,.2)),(g+47,(-1,.2)),(g+55,(1,.2)),(k-3,(1,.2)),(k+3,(0,0)),(b+20,(0,0)),(b+28,(.6,.8))],hold_=dict(R=[(1,'relax'),(a-5,'fist'),(b+14,'relax')]),blink=[(1,.0),(b+8,.0),(b+11,-.16),(b+15,.0)],mouth=[(1,.2)]+tk(L,'xb1'),**q); stroll(B,g+10,g+30,(0,12.6,0),(0,7.0,0),20,.5)
    c=box((.26,.02,.17),CONF[1],(0,0,0),None,0)
    for f in range(1,n+1): u=max(0,f-(b+2)); key(c,'location',(1.2+.5*math.sin(f*.13),4.6,max(.06,7.6-.085*u) if u else 40),f); key(c,'rotation_euler',(f*.11,f*.07,f*.05),f)
    [guy(q_,n,xx,y,yw,False,head=[(1,(0,0,0))],mouth=[(1,.2)],mood=[(1,'meh')]) for q_,xx,y,yw in(('kev',-5.0,2.6,-150),('tom',5.4,2.2,150))]
    vw(n,((.8,-9.0,3.2),(0,9,4.2)),((.6,-7.8,3.2),(0,8,4.2)),27,2.4,end=k,push=.2); vw(n,((.5,-1.4,4.3),(0,7,4.55)),((.35,-.9,4.3),(0,7,4.6)),34,1.6,start=k+1,push=.2)
def v7(n,L):                                                           # everybody laughs
    a,b=L['xs2']; F=daystreet(n,(0,4),walk_=False,deep=False); fresh(); fs=[('mayor',-3.6,3.4,10),('teacher',3.7,3.2,-10),('kev',-6.4,5.0,20),('zed',6.2,5.2,-20),('tom',-1.9,5.8,4),('baker',2.1,6.0,-6)]
    for i,(q,x,y,yw) in enumerate(fs): C=guy(q,n,x,y,yw,False,torso=[(f,(16 if (f//5+i)%2 else -12,0,0)) for f in range(1,n+6,5)],head=[(f,(-16 if (f//5+i)%2 else 4,0,(-1)**i*6)) for f in range(1,n+6,5)],mouth=[(f,2.0 if (f//5)%2 else 1.1) for f in range(1,n+6,5)],mood=[(1,'laugh')],hold_=dict(R=[(1,'point' if i%2==0 else 'open')],L=[(1,'open' if i%2==0 else 'point')]),shR=[(1,(-88,0,0) if i%2==0 else (-40,0,-40))],elR=[(1,(-4,0,0) if i%2==0 else (-90,0,0))],shL=[(1,(-40,0,40) if i%2==0 else (-88,0,0))],elL=[(1,(-90,0,0) if i%2==0 else (-4,0,0))])
    C=rival(n,0,1.6,0,shL=[(1,(-30,0,30))],elL=[(1,(-96,0,0))],shR=[(1,(6,0,8)),(a-6,(6,0,8)),(a+1,(-84,0,6)),(b,(-84,0,6))],elR=[(1,(-20,0,0)),(a+1,(-6,0,0))],head=[(1,(-14,0,0)),(a-3,(-14,0,0)),(a+2,(2,10,0)),(b,(2,-10,0)),(n,(-14,0,0))],torso=[(1,(0,0,0)),(a,(4,0,0)),(b+4,(-6,0,0))],mouth=[(f,1.8 if (f//5)%2 else .8) for f in range(1,max(2,a-4),5)]+tk(L,'xs2'),mood=[(1,'laugh'),(a-4,'smug')],hold_=dict(R=[(1,'relax'),(a,'point')],L=[(1,'fist')]))
    vw(n,((-1.4,-9.4,2.7),(.1,4,4.0)),((-1.0,-8.2,3.0),(.1,3,4.2)),25,3,end=a-3,roll=(-4,1),push=.3); vw(n,((-1.5,-4.4,3.7),(.15,1.6,4.4)),((-1.0,-3.6,3.8),(.15,1.6,4.5)),30,1.8,start=a-2,roll=(3,-2),push=.3)
# ------------------------------------------------------------ the storm
def v8(n,L):
    F=night_town(n,(0,4),slant=.38); t=[int(n*.20)+i*5 for i in range(5)]; bo=int(n*.62)
    for i,g in enumerate(t): glowroom(F[i],[(1,700),(g+3,700),(g+5,40)]); swing(F[i],[(1,72+8*(i%2)),(g-6,86),(g,112),(g+4,-1),(g+6,3),(g+8,0)]); puffs(4,g+4,g+20,(X(i),9.4,.4),2.4,smokeL)
    w=bpy.data.materials['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; [kv(w,v,f) for f,v in((1,1.8),(bo-1,1.8),(bo+1,.2),(bo+4,1.2),(bo+7,.04))]
    for o in list(S.objects):
        if o.type=='LIGHT' and o.data.type=='POINT' and o.data.animation_data is None: e=o.data.energy; le(o.data,[(1,e),(bo-1,e),(bo+1,e*.1),(bo+4,e*.7),(bo+7,e*.02)])
    [strike(x,y,f,i+30,5,34,16000) for i,(x,y,f) in enumerate(((-15,24,6),(13,22,bo),(-4,26,bo+9)))]; r_=random.Random(5)
    for i in range(40): o=box((.34,.03,.24),[nG,crust,cream,red][i%4],(0,0,-50),None,0); f0=r_.randint(-30,n-14); fly(o,f0,f0+30,(-16,r_.uniform(-4,8),r_.uniform(.5,4)),(17,r_.uniform(-4,8),r_.uniform(.3,6)),r_.uniform(-.2,.5),(9,7,5))
    C=guy('kev',n,-3,2.6,0,False,**A(UP,mouth=[(1,1.6)])); sprint(C,1,t[1],(-6,1.5,0),(X(1)+.4,9.6,0)) if 0 else gone(C,1,n)
    vw(n,((-3.4,-10.5,2.0),(-1.5,9,5.2)),((1.8,-13.0,2.6),(.5,9,6.0)),22,4,roll=(-5,4),push=.3,sh=[(t[0]+3,.10),(t[2]+3,.12),(t[4]+3,.12),(bo,.28)])
def v9(n,L):                                                           # stuck behind their own doors
    F=night_town(n,(0,4),lit=False,deep=True,mid='ARMOURY',ev=-.35,slant=.3); k=int(n*.52); h_=[7,17,27,37,47,57,67]; jolts(F[2].h,h_,2.2); light('AREA',(-4,-3,8),(0,10,4),900,(.42,.6,1),4); light('POINT',(0,13.2,7.4),(0,0,0),620,(1,.62,.3),.5); light('AREA',(0,6.4,6.4),(0,11.2,4.6),330,(.75,.85,1),2); clearpanes(F[2])
    C=rival(n,0,12.1,0,sword=False,loc=[q_ for f in h_ for q_ in((max(1,f-5),(0,12.6,.5)),(f,(0,11.55,.5)),(f+4,(0,12.2,.5)))],shL=[(1,(-92,0,14))],shR=[(1,(-92,0,-14))],elL=[(1,(-30,0,0))],elR=[(1,(-30,0,0))],head=[(f,(12 if (f//5)%2 else 2,0,0)) for f in range(1,n+6,5)],mouth=[(1,1.1),(k,1.1),(k+4,.2),(k+16,.2),(k+20,1.2)],mood=[(1,'angry'),(k+14,'scared')],hold_=[(1,'fist')],gaze=[(1,(0,0)),(k+16,(0,0)),(k+20,(1,.4)),(k+28,(-1,.4))])
    ph=lambda s,o:[(f,(-150 if ((f+o)//6)%2 else -108,0,s*8)) for f in range(1,n+7,6)]
    G=gym(n,3.25,12.0,0,mouth=[(1,1.1)],mood=[(1,'scared')],hold_=[(1,'open')],shL=ph(1,0),shR=ph(-1,3),elL=[(1,(-20,0,0))],elR=[(1,(-20,0,0))]); N_=nan(n,-3.1,11.9,0,mouth=[(1,1.1)],mood=[(1,'scared')],hold_=[(1,'open')],shL=ph(1,2),shR=ph(-1,5),elL=[(1,(-20,0,0))],elR=[(1,(-20,0,0))]); strike(9,24,4,41,5,32,9000); strike(-10,22,k+8,42,5,32,9000)
    vw(n,((1.4,-6.6,2.6),(0,10,4.7)),((.6,-4.6,2.8),(0,10,4.8)),24,3,end=k,roll=(-3,2),sh=[(f,.05) for f in h_],push=.3); vw(n,((-.7,5.6,4.7),(.05,11.6,4.9)),((-.35,6.3,4.8),(.05,11.6,4.9)),32,1.6,start=k+1,roll=(4,1),sh=[(f,.07) for f in h_],push=.3)
def v10(n,L):                                                          # Barry! It's stuck!
    a,b=L['xp1']; F=night_town(n,(0,4),lit=False,deep=True,ev=-.35,slant=.2); light('POINT',(-2.4,12.6,7.6),(0,0,0),700,(1,.62,.3),.5); light('AREA',(-5,3,8),(-2,9,4),420,(.42,.6,1),3); light('AREA',(-3.4,6.6,6.4),(-3.3,11,4.8),200,(.8,.85,1),1.5); clearpanes(F[2]); ph=lambda s,o:[(f,(-138 if ((f+o)//5)%2 else -104,0,s*10)) for f in range(1,n+6,5)]
    P=pp(n,-2.82,11.2,0,loc=[(1,(-2.82,11.15,2.55))],shL=ph(1,0),shR=ph(-1,2),elL=[(1,(-14,0,0))],elR=[(1,(-14,0,0))],mouth=[(1,.8)]+[(f,v*1.3) for f,v in tk(L,'xp1')],mood=[(1,'scared')],hold_=[(1,'open')],head=[(1,(4,0,-8)),(a,(0,0,-10)),(b,(6,0,-6))]); bar(n,1.9,3.6,150,head=[(1,(0,0,0)),(10,(0,0,12))]); light('AREA',(5,0,8),(1.3,3.2,4),360,(1,.55,.25),2)
    vw(n,((1.3,-2.4,4.5),(-1.7,10,4.6)),((.7,-1.2,4.6),(-2.3,10,4.8)),34,2.2,roll=(3,-1),push=.3,foc=13)
def closeup(n,sl=.12): night_town(n,(0,1),lit=False,slant=sl,ev=-.42); light('AREA',(-4,-5,7),(0,0,4.4),420,(.42,.62,1),2.2); light('AREA',(4,4,7.5),(0,0,4.6),1100,(1,.55,.24),1.8); light('AREA',(3.0,-5,4.4),(0,0,4.4),110,(1,.76,.52),1.5)
def v11(n,L):                                                          # he puts his apron straight
    closeup(n); T=lambda q:[(1,(6,0,q*8)),(12,(6,0,q*8)),(22,(-62,0,-q*46)),(28,(-67,0,-q*42)),(34,(-60,0,-q*48)),(40,(-66,0,-q*43)),(n-14,(-62,0,-q*46)),(n-4,(4,0,q*8))]; E_=[(1,(-14,0,0)),(12,(-14,0,0)),(22,(-30,0,0)),(n-14,(-30,0,0)),(n-4,(-12,0,0))]
    bar(n,0,0,0,shL=T(-1),shR=T(1),elL=E_,elR=E_,head=[(1,(12,0,0)),(20,(16,0,0)),(n-16,(14,0,0)),(n-6,(-3,0,0))],mood=[(1,'sad'),(n-20,'firm')],gaze=[(1,(0,-1)),(n-20,(0,-1)),(n-14,(0,0))],hold_=[(1,'relax'),(18,'pinch'),(n-8,'relax')],blink=[(1,.02)],mouth=[(1,.12)]); strike(-12,26,8,51,5,34,9000)
    k=int(n*.52); vw(n,((1.1,-6.0,3.5),(0,-.8,3.75)),((.7,-5.2,3.6),(0,-.8,3.85)),34,3,end=k,push=.2,roll=(3,1)); vw(n,((-.9,-5.6,4.2),(0,0,4.4)),((-.4,-4.4,4.4),(0,0,4.65)),35,1.7,start=k+1,push=.3)
def v12(n,L):                                                          # ahem
    a,b=L['xb2']; closeup(n,.0); q=cough(a,b,11); q['shR'][0]=(1,(-60,0,-30)); q['shR'][1]=(2,(-70,0,-36)); bar(n,0,0,0,mood=[(1,'firm')],hold_=dict(R=[(1,'fist')]),blink=[(1,.0),(a,.05),(b,.02)],mouth=[(1,.2)]+tk(L,'xb2'),**q); shock(b-3,(0,.3),34,18,1.6); puffs(12,b-2,n+20,(0,.6,.2),7,smokeL); le(light('AREA',(0,3.4,3),(0,-2,4),0,(1,.7,.3),4),[(b-4,0),(b,2600),(n,1500)])
    vw(n,((.0,-5.0,4.45),(0,0,4.6)),((.0,-4.3,4.5),(0,0,4.65)),36,1.7,push=.3,sh=(b-2,.22))
def open_all(F,g,e=2400):
    for i in range(5): burstopen(F[i],g+(abs(i-2)*2),114); glowroom(F[i],[(1,10),(g+abs(i-2)*2,10),(g+abs(i-2)*2+4,e)]); confetti(46,g+2+abs(i-2)*2,g+100,(X(i),8.8,2.2),(0,-.16,.34),.12,20+i,1.3)
    w=bpy.data.materials['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; [kv(w,v,f) for f,v in((1,.08),(g,.08),(g+5,3.2))]
def folkout(n,g):
    for i,(q,x) in enumerate((('teacher',X(1)),('tom',X(3)),('zed',X(0)),('baker',X(4)))): c=guy(q,n,x,12.4,0,False,**A(UP,mouth=[(1,1.7)],loc=[(1,(x,12.4,0)),(g+5,(x,12.4,0)),(g+20,(x*.93,6.2,0))]))
def v13(n,L):                                                          # every door in town
    F=night_town(n,(0,4),lit=False,rain_=False,ev=-.45); g=7; k=int(n*.60); open_all(F,g); folkout(n,g); bar(n,0,-3.4,180,shL=[(1,(6,0,-8))]); shock(1,(0,-3.4),32,26,.12,.16); light('AREA',(-6,-10,9),(0,-3,4),500,(.4,.58,1),3); P=pp(n,0,12.6,0,mouth=[(1,1.4)],mood=[(1,'joy')],loc=[(1,(0,12.6,0)),(g+4,(0,12.6,0)),(g+22,(3.0,3.0,0))]+[(k+1+5*j,(3.0,2.6,.9 if j%2 else 0)) for j in range(9)],**{k_:v for k_,v in UP.items()})
    [firework((x,40+i*4,z),f,i,11,44,i+1,n) for i,(x,z,f) in enumerate(((-13,31,14),(12,35,20),(0,41,28),(-20,38,k+4),(17,30,k+8),(-3,33,k+14),(8,42,k+20)))]
    vw(n,((.6,-12.0,1.7),(0,8,5.0)),((.2,-20.0,9.0),(0,10,7.5)),22,4,end=k,push=.2,sh=(g,.4),roll=(-2,1)); vw(n,((4.6,-3.4,2.3),(2.95,3,3.0)),((3.9,-3.0,2.4),(2.95,3,3.1)),30,2.6,start=k+1,roll=(4,-2),push=.3)
def v14(n,L):                                                          # from above
    light('AREA',(0,-25,60),(0,18,0),14000,(.32,.48,1),30)
    F=night_town(n,(0,4),lit=False,rain_=False,ev=-.40); open_all(F,1,3000); shock(1,(0,2),34,int(n*.9),.6); [setattr(o,'location',(o.location.x,o.location.y,o.location.z)) for o in ()]; bar(n,0,1,0,**UP)
    [firework((x,y,z),f,i,13,50,i+31,n) for i,(x,y,z,f) in enumerate(((-16,44,24,3),(14,48,26,9),(0,56,31,16),(22,44,22,23),(-24,46,27,30),(6,50,32,37)))]
    vw(n,((-9,-17,25),(0,9,3)),((7,-20,36),(0,16,6)),21,8,push=.5,roll=(-4,3),foc=36)
def v15(n,L):                                                          # one after the other
    F=night_town(n,(0,4),lit=False,rain_=False,ev=-.5); fresh(-.5); c=[1,int(n*.34)+1,int(n*.68)+1]; e=[c[1]-1,c[2]-1,n]
    for i,g in((1,c[0]),(0,c[1]),(3,c[2])): burstopen(F[i],g+2,112) ; glowroom(F[i],[(1,60),(g+2,60),(g+5,2600)])
    j=lambda g,x:[(1,(x,12.4,0)),(g+2,(x,12.4,0)),(g+12,(x,5.4,0))]; guy('mayor',n,X(1),12.4,0,False,**A(UP,mouth=[(1,1.6)],loc=j(c[0],X(1)))); [confetti(70,c[0]+3,e[0]+3,(X(1)+s*3.6,6,.4),(-s*.05,-.04,.44),.1,50+s,1.3) for s in(-1,1)]
    gym(n,X(0),12.4,0,mood=[(1,'proud')],hold_=[(1,'fist')],mouth=[(1,1.4)],shL=[(1,FLEX['shL'])],elL=[(1,FLEX['elL'])],shR=[(1,FLEX['shR'])],elR=[(1,FLEX['elR'])],loc=j(c[1],X(0))); [fire(X(0)+s*3.4,5.4,0,c[1]+2,e[1]+2,9,1.3,60+s) for s in(-1,1)]
    N_=nan(n,X(3),12.4,0,mouth=[(1,1.6)],loc=j(c[2],X(3)),**UP); P=pie(None,(0,0,-50),1.05)
    for f in range(c[2]-1,n+1): S.frame_set(f); a=N_.J['hdL'].matrix_world.translation; b=N_.J['hdR'].matrix_world.translation; m=(a+b)/2; key(P,'location',(m.x,m.y-.15,m.z+.55),f)
    [strike(X(3)+q,y,c[2]+f,i+70,5,26,8000) for i,(q,y,f) in enumerate(((-4.4,7,5),(4.4,7,9),(-5,5,15)))]
    for x in(X(0),X(1),X(3)): light('AREA',(x-3,-3.5,7),(x,5.4,4.4),620,(1,.80,.58),2.4)
    for g,h_,x,s in((c[0],e[0],X(1),1),(c[1],e[1],X(0),-1),(c[2],e[2],X(3),1)): vw(n,((x+s*1.4,-6.6,1.5),(x,8,4.6)),((x+s*.6,-5.0,1.5),(x,6,5.0)),23,3,start=g,end=h_,roll=(s*5,-s*2),push=.3,sh=(g+3,.2))
def parade(n,by,v=.075,y0=0):
    """The whole town walking behind Barry"""
    ks=[('mayor',-2.9,3.0),('teacher',2.9,3.2),('kev',-5.4,4.6),('tom',5.3,4.8),('zed',-1.5,6.4),('baker',1.6,6.6)]
    for i,(q,x,d) in enumerate(ks): c=guy(q,n,x,0,0,False,mouth=[(1,1.2)],shL=[(f,(-168 if (f//9+i)%2 else -120,0,-16)) for f in range(1,n+9,9)],shR=[(f,(-120 if (f//9+i)%2 else -168,0,16)) for f in range(1,n+9,9)]); walk(c,1,n,26,.36,2); go(c,1,n,(x,by+d,0),(x,by+d-v*n,0),.12,.36)
    G=gym(n,-7.4,0,0,mood=[(1,'proud')],hold_=[(1,'fist')],mouth=[(1,1.4)],shL=[(1,FLEX['shL'])],elL=[(1,FLEX['elL'])],shR=[(1,FLEX['shR'])],elR=[(1,FLEX['elR'])]); walk(G,1,n,26,.36,2); go(G,1,n,(-7.4,by+6.4,0),(-7.4,by+6.4-v*n,0),.12,.36); N_=nan(n,7.2,0,0,mouth=[(1,1.2)],**UP); go(N_,1,n,(7.2,by+6.2,0),(7.2,by+6.2-v*n,0),.12,.36); return ks
def v16(n,L):                                                          # the walk
    F=night_town(n,(0,4),rain_=False,ev=-.42); k=int(n*.55); v=.075; [(swing(F[i],[(1,112)]),glowroom(F[i],None,2200)) for i in range(5)]; by=0; parade(n,by,v); B=bar(n,0,0,0,head=[(1,(-4,0,0))],shL=[(f,(24*math.sin(f*.36),0,-6)) for f in range(1,n+1,3)],shR=[(f,(-24*math.sin(f*.36),0,6)) for f in range(1,n+1,3)],mood=[(1,'proud')],gaze=[(1,(0,0)),(int(n*.6),(0,0)),(int(n*.66),(-1,0)),(int(n*.8),(1,0))],blink=[(1,.02),(40,.02),(43,-.16),(47,.02)],mouth=[(1,.2)]); stroll(B,1,n,(0,by,0),(0,by-v*n,0),21,.36)
    P=pp(n,1.75,by+.3,0,mouth=[(1,1.4)]); stroll(P,1,n,(1.8,by+.9,0),(1.8,by+.9-v*n,0),34,.5); r_=random.Random(3); [confetti(60,-20+i*16,n,(r_.uniform(-7,7),by-3-i*1.2,11.5),(0,0,.02),.10,80+i,1.3) for i in range(6)]
    [firework((x,44,z),f,i,12,44,i+90,n) for i,(x,z,f) in enumerate(((-15,30,2),(14,33,14),(-3,40,26),(-22,37,38),(18,41,48),(4,31,60),(-12,34,74),(12,38,88),(0,42,102)))]
    y=lambda f:by-v*f; rim(0,y(n*.3),5,.8,.7); nolamps(); light('AREA',(-2.5,y(n*.5)-9,6),(0,y(n*.5),4),620,(1,.82,.62),2.5)
    for s in(-1,1):                                                    # people at the kerb bow as he goes by
        for i,q in enumerate(('kev','zed','tom')): yy=y(k)-.6-i*2.7; f0=int(max(k-6,min(n-20,k+4+i*13+(s>0)*4))); guy(q,n,s*6.3,yy,-s*90,False,torso=[(1,(0,0,0)),(f0,(0,0,0)),(f0+9,(52,0,0))],head=[(1,(0,0,0)),(f0+9,(18,0,0))],shR=[(1,(6,0,8)),(f0,(6,0,8)),(f0+9,(-60,0,-40))],elR=[(1,(-14,0,0)),(f0+9,(-80,0,0))],mouth=[(1,.2)],mood=[(1,'shock'),(f0,'happy')])
    vw(n,((.9,y(1)-9.0,1.1),(0,y(1)+2,4.7)),((.4,y(k)-7.6,1.0),(0,y(k)+2,4.9)),23,3,end=k,push=0,roll=(-3,1),foc=8); vw(n,((-.8,y(k)-11.6,2.4),(0,y(k),4.2)),((-.5,y(n)-9.4,2.2),(0,y(n),4.4)),26,4,start=k+1,push=0,roll=(2,-1),foc=11)
def v17(n,L):                                                          # hat off
    F=night_town(n,(0,4),rain_=False,ev=-.42); [(swing(F[i],[(1,112)]),glowroom(F[i],None,2200)) for i in range(5)]; g=int(n*.34); B=bar(n,0,-2,0,hatz=[(1,1.33),(20,1.33),(28,1.85),(n-14,1.85),(n-6,1.36)],shR=[(1,(6,0,8)),(8,(6,0,8)),(19,(-160,0,-60)),(28,(-168,0,-46)),(n-14,(-168,0,-46)),(n-6,(-160,0,-60))],elR=[(1,(-14,0,0)),(19,(-1,0,0))],torso=[(1,(0,0,0)),(18,(0,0,0)),(28,(8,0,0))],head=[(1,(-6,0,0)),(18,(-4,0,0)),(28,(8,0,0))],mood=[(1,'proud')],hold_=dict(R=[(1,'relax'),(16,'open'),(24,'pinch')]),blink=[(1,.0),(26,.0),(29,-.10),(n-12,-.10),(n-7,.0)],mouth=[(1,.3)]); light('AREA',(-4,-9,6),(0,-2,4),380,(.45,.62,1),2.2); light('AREA',(3.4,-8,4.4),(0,-2,4.4),200,(1,.74,.5),2)
    [firework((x,40,z),f,i+2,14,56,i+130,n) for i,(x,z,f) in enumerate(((0,34,5),(-15,31,12),(15,32,15),(-8,42,22),(9,43,26),(0,37,34),(-18,40,38),(18,39,42)))]; [confetti(60,2+i*10,n,(-6+i*4,-1,11),(0,0,.02),.12,140+i,1.3) for i in range(4)]; parade(n,3.6,0)
    vw(n,((-.8,-9.6,1.3),(0,-1,5.0)),((-.4,-8.0,1.2),(0,-1,5.4)),23,3,push=.3,roll=(-3,2),foc=7)
# ------------------------------------------------------------ and the hero's new entrance
def v18(n,L):
    c,d=L['xb3']; a,b=L['xs3']; x=X(4); F=night_town(n,(x,4),rain_=False,ev=-.42); g=6; k=a-10; swing(F[4],[(1,0),(g,0),(g+22,122),(n,124)]); glowroom(F[4],[(1,60),(g+16,1500)]); light('AREA',(x-4,-6,7),(x,6,4),700,(.45,.62,1),3); light('AREA',(x+3.4,-3,4.6),(x,6,4.6),200,(1,.76,.52),2)
    C=rival(n,x,12.4,0,shL=[(1,(6,14,0)),(g+24,(6,14,0)),(g+31,(0,82,0)),(d+4,(0,82,0)),(d+18,(4,10,0))],shR=[(1,(6,-14,0)),(g+24,(6,-14,0)),(g+31,(0,-82,0)),(d+4,(0,-82,0)),(d+18,(4,-10,0))],elL=[(1,(-10,0,0))],elR=[(1,(-10,0,0))],head=[(1,(-4,0,0)),(g+31,(-20,0,0)),(c-3,(-20,0,0)),(d+3,(-8,0,0)),(d+10,(0,0,-34)),(a-14,(0,0,30)),(a-6,(4,0,0)),(b,(10,0,0))],mouth=[(1,.2)]+tk(L,'xs3'),mood=[(1,'proud'),(d+4,'shock'),(a-12,'sad')],gaze=[(1,(0,0)),(d+8,(0,0)),(d+12,(-1,.2)),(a-14,(1,.2)),(a-6,(0,0))],hold_=[(1,'relax'),(g+30,'open'),(d+16,'relax')]); stroll(C,g+8,g+24,(x,12.4,0),(x,6.4,0),24,.6)
    p=box((.26,.02,.17),CONF[4],(0,0,0),None,0); [(key(p,'location',(x+1.6+.5*math.sin(f*.13),3.6,max(.06,7.4-.09*max(0,f-d)) if f>d else 60),f),key(p,'rotation_euler',(f*.11,f*.07,f*.05),f)) for f in range(1,n+1)]
    vw(n,((x-1.2,-7.2,1.7),(x,9,4.4)),((x-.7,-5.8,1.7),(x,7,4.6)),24,3,end=k,push=.2,roll=(-3,0)); vw(n,((x+.7,-.4,4.3),(x,6.4,4.6)),((x+.45,.2,4.3),(x,6.4,4.6)),33,1.6,start=k+1,push=.2)
def v19(n,L):                                                          # mind the step
    a,b=L['xb4']; F=night_town(n,(0,4),rain_=False,deep=True,ev=-.42); swing(F[2],[(1,122)]); light('AREA',(-4,-4,7.4),(0,8,4),760,(.45,.62,1),3); light('AREA',(4,-2,5),(0,7,4),260,(1,.74,.5),2); light('AREA',(0,13,8),(0,6,1),900,(1,.66,.3),2.5)
    box((3.8,1.3,.5),stonew,(0,9.0,.25),None,.06,2); B=bar(n,3.3,7.5,-16,shR=[(1,(-20,0,20))],shL=[(1,(6,0,-8)),(8,(6,0,-8)),(20,(-70,0,-40)),(n,(-70,0,-40))],elL=[(1,(-14,0,0)),(20,(-14,0,0))],head=[(1,(0,0,30)),(b+4,(0,0,20)),(b+30,(0,0,20)),(b+38,(4,0,12))],mood=[(1,'happy')],gaze=[(1,(-1,0)),(b+24,(-1,-.6)),(b+34,(0,0))],hold_=dict(L=[(1,'open')]),blink=[(1,.0),(b+22,.0),(b+25,-.16),(b+32,.02)],mouth=[(1,.2)]+tk(L,'xb4')); s_=b+8
    C=rival(n,-.4,-1,180,head=[(1,(22,0,0))],torso=[(1,(8,0,0)),(s_-1,(8,0,0)),(s_+8,(20,0,0))]); stroll(C,1,s_,(-.6,.6,0),(0,8.1,0),24,.42,6)
    for f in range(s_,n+1): u=min(1,(f-s_)/11); key(C.J['root'],'location',(0,8.1+3.4*u,.5*math.sin(u*1.6)+.2*u),f); key(C.J['root'],'rotation_euler',(D(86*u*u),0,D(180)),f)
    puffs(9,s_+11,n+10,(0,12.4,.5),3,smokeL); pp(n,-4.6,6.4,-40,head=[(1,(0,0,0)),(s_+4,(0,0,0)),(s_+12,(10,0,0))],mouth=[(1,.2),(s_+10,1.3)],mood=[(1,'happy'),(s_+8,'laugh')]); [firework((x,42,z),f,i,11,40,i+170,n) for i,(x,z,f) in enumerate(((-14,30,3),(13,34,24),(-4,40,48)))]
    vw(n,((-1.4,-8.4,2.9),(.7,8,4.0)),((-.9,-6.8,3.1),(.8,8,3.9)),25,3,push=.3,sh=(s_+11,.14))
SCRIPT=[('v1',v1,[('xa1',.05)],.5),('v2',v2,[],3.5),('v3',v3,[],2.9),('v4',v4,[],3.1),('v5',v5,[('xs1',2.7)],.4),('v6',v6,[('xb1',3.4)],1.5),('v7',v7,[('xs2',.85)],.5),('v8',v8,[('xa2',.1)],1.0),('v9',v9,[],2.9),('v10',v10,[('xp1',.3)],.45),('v11',v11,[],2.7),('v12',v12,[('xb2',.55)],.45),('v13',v13,[],3.8),('v14',v14,[],2.6),('v15',v15,[],3.2),('v16',v16,[],5.6),('v17',v17,[],2.7),('v18',v18,[('xb3',1.75),('xs3',1.35)],.5),('v19',v19,[('xb4',.9)],2.4)]
if __name__=='__main__': run(SCRIPT)
