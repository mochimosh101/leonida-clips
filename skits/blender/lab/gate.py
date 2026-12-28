"""Barry's richer town builds itself, then something huge knocks at the gate. 144 frames at 24 fps.
Env: K/M slice or FR list, SPP, PCT, OUT."""
import os,sys,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import bmesh
N_=144
reset(5); setup(int(os.environ.get('SPP','24')),int(os.environ.get('PCT','100')))
def nodes(m): return m.node_tree,m.node_tree.nodes.new,m.node_tree.links.new
def stone(name,c1,c2,scale=1,moss=.5,brick=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt,N,L=nodes(m); b=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord'); g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); at=N('ShaderNodeAttribute'); at.attribute_name='rest'; L(at.outputs['Vector'],sp.inputs[0]); cb=N('ShaderNodeCombineXYZ')
    ad=N('ShaderNodeMath'); ad.operation='ADD'; L(sp.outputs[0],ad.inputs[0]); L(sp.outputs[1],ad.inputs[1]); L(ad.outputs[0],cb.inputs[0]); L(sp.outputs[2],cb.inputs[1])
    wn=N('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=.9; wn.inputs['Detail'].default_value=3; L(at.outputs['Vector'],wn.inputs['Vector']); wv=N('ShaderNodeVectorMath'); wv.operation='MULTIPLY_ADD'; L(wn.outputs['Color'],wv.inputs[0]); wv.inputs[1].default_value=(.22,.22,0); L(cb.outputs[0],wv.inputs[2])
    bt=N('ShaderNodeTexBrick'); L(wv.outputs[0],bt.inputs['Vector']); bt.inputs['Scale'].default_value=scale; bt.inputs['Mortar Size'].default_value=.028; bt.inputs['Mortar Smooth'].default_value=.6; bt.inputs['Brick Width'].default_value=1.25; bt.inputs['Row Height'].default_value=.52; bt.inputs['Color1'].default_value=(*c1,1); bt.inputs['Color2'].default_value=(*c2,1); bt.inputs['Mortar'].default_value=(.05,.04,.03,1); bt.inputs['Bias'].default_value=-.1
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=12; n.inputs['Roughness'].default_value=.68; L(at.outputs['Vector'],n.inputs['Vector'])
    dirt=N('ShaderNodeMix'); dirt.data_type='RGBA'; dirt.blend_type='MULTIPLY'; dirt.inputs[0].default_value=.85; L(bt.outputs['Color'],dirt.inputs[6]); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(.35,.3,.26,1); r.color_ramp.elements[1].position=.62; r.color_ramp.elements[1].color=(1.15,1.08,1,1); L(n.outputs['Fac'],r.inputs[0]); L(r.outputs[0],dirt.inputs[7])
    mn=N('ShaderNodeTexNoise'); mn.inputs['Scale'].default_value=.55; mn.inputs['Detail'].default_value=9; L(at.outputs['Vector'],mn.inputs['Vector']); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.62-.14*moss; mr.inputs[2].default_value=.70-.10*moss; L(mn.outputs['Fac'],mr.inputs[0])
    mm=N('ShaderNodeMix'); mm.data_type='RGBA'; L(mr.outputs[0],mm.inputs[0]); L(dirt.outputs[2],mm.inputs[6]); mm.inputs[7].default_value=(.055,.10,.015,1); L(mm.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.88
    h=N('ShaderNodeMath'); h.operation='MULTIPLY_ADD'; L(n.outputs['Fac'],h.inputs[0]); h.inputs[1].default_value=.55; iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; L(bt.outputs['Fac'],iv.inputs[1]); L(iv.outputs[0],h.inputs[2])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.16; L(h.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
wall=stone('wall',(.42,.33,.23),(.27,.2,.14),.62); wall2=stone('wall2',(.36,.3,.23),(.24,.19,.14),.8,.7)
leaf=mat('leaf',(.07,.17,.02),.6,noise=.5); ban=mat('ban',(.03,.24,.07),.85,bump=('noise',50,.5),sheen=.5); iron=mat('iron',(.09,.06,.045),.55,.7,bump=('noise',18,.5))
# wet, uneven cobbles
C=cobble(); nt,N,L=nodes(C); g=box((90,120,.2),C,(0,-10,-.1),bev=0)
def rockbox(size,m,loc,amp=.12,cut_=6,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cut_,use_grid_fill=True)
    from mathutils import noise
    for v in bm.verts: v.co+=noise.noise_vector((v.co+Vector(loc))*.9)*amp
    me=bpy.data.meshes.new('rk'); bm.to_mesh(me); bm.free(); me.materials.append(m); at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',[c for v in me.vertices for c in(v.co+Vector(loc))])
    for f in me.polygons: f.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(38)); o=link(bpy.data.objects.new('rk',me)); o.location=loc
    if rot: o.rotation_euler=rot
    return o
# everything that flies in: (object, frame it starts moving, where it comes from)
FLY=[]; SLAM=62
def fly(o,t,kind='up'): FLY.append((o,t,kind)); return o
def slab(size,m,loc,amp,cell=2.9,t0=6,t1=44):
    nx,nz=max(1,round(size[0]/cell)),max(1,round(size[2]/cell)); w,h=size[0]/nx,size[2]/nz
    for i in range(nx):
        for k in range(nz):
            z=loc[2]-size[2]/2+(k+.5)*h; fly(rockbox((w,size[1],h),m,(loc[0]-size[0]/2+(i+.5)*w,loc[1],z),amp,5),t0+(t1-t0)*z/19+R.uniform(-3,3))
Y=16; AW=5.2; AH=9
for s in(-1,1): slab((14,4,16.5),wall,(s*(AW+7),Y,8.25),.2); slab((3.4,5.4,18.6),wall2,(s*(AW+2.6),Y-.6,9.3),.22,2.4)
slab((10.4,4,4.2),wall,(0,Y,16.4),.2,2.6)
for s in(-1,1):   # spandrels beside the arch
    for q,(x,z,w,h) in enumerate(((4.6,13.0,2.4,3.0),(2.6,14.0,2.2,1.4))): fly(rockbox((w,3.8,h),wall,(s*x,Y+.1,z),.1,4),38+q*2)
for i in range(17):
    a=math.pi*i/16; fly(rockbox((1.5,5.0,1.25),wall2,((AW+.35)*math.cos(a),Y-.5,AH+(AW+.35)*math.sin(a)),.09,3,(0,-a,0)),30+min(i,16-i)*1.6)
for s in(-1,1):
    for k in range(4): fly(rockbox((1.5,5.0,2.2),wall2,(s*(AW+.35),Y-.5,1.1+2.2*k),.09,3),12+k*4)
GATE=empty('gate')
for x in [i*1.1-AW+.25 for i in range(10)]: box((.2,.2,14),iron,(x,Y,7.6),GATE,.03,1); lathe([(.15,0),(1e-4,-.6)],iron,(x,Y,.6),GATE,seg=6)
for i in range(11): box((10.4,.22,.2),iron,(0,Y,1.4+i*1.2),GATE,.03,1)
for i in range(9): x=(i-4)*3.4; fly(rockbox((1.9,4.4,2.0),wall2,(x,Y,19.4),.15,4),48+abs(i-4)*1.2)
house(-13.5,3,D(82),9.5,10); fly([o for o in col.objects if o.name.startswith('house')][-1],16,'drop'); house(14,1,D(-84),9.5,11); fly([o for o in col.objects if o.name.startswith('house')][-1],24,'drop')
# banners that hang in folds
for s in(-1,1):
    vs=[];fs=[];nx,nz=14,22
    for j in range(nz+1):
        for i in range(nx+1):
            u_=i/nx-.5; v_=j/nz; vs.append((u_*2.2*(1-.1*v_),.22*math.sin(u_*13+v_*3+s)*(.3+v_)-.5*v_**2,-7*v_-(1.1*(1-abs(u_*2)) if j==nz else 0)))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; fs.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new('bn'); me.from_pydata(vs,[],fs); me.materials.append(ban); [setattr(p_,'use_smooth',True) for p_ in me.polygons]; o=link(bpy.data.objects.new('bn',me)); o.location=(s*(AW+2.6),Y-3.7,15.6); o.name='bn%d'%s; fly(o,52,'roll'); fly(box((2.8,.18,.18),wood,(s*(AW+2.6),Y-3.6,15.7),None,.04,1),50)
# grass clumps and ivy, instanced
def clump(n,h_,sp):
    vs=[];fs=[]
    for i in range(n):
        a=R.uniform(0,6.28); r_=sp*R.random()**.7; x,y=r_*math.cos(a),r_*math.sin(a); H=h_*R.uniform(.5,1.2); w=.03; d=(math.cos(a)*H*.5,math.sin(a)*H*.5); t=R.uniform(0,3.14); cx,cy=w*math.cos(t),w*math.sin(t); k=len(vs)
        vs+=[(x-cx,y-cy,0),(x+cx,y+cy,0),(x+d[0]*.35+cx*.8,y+d[1]*.35+cy*.8,H*.6),(x+d[0]*.35-cx*.8,y+d[1]*.35-cy*.8,H*.6),(x+d[0],y+d[1],H)]; fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    me=bpy.data.meshes.new('gr'); me.from_pydata(vs,[],fs); me.materials.append(leaf); return me
GR=[clump(46,.8,.45) for _ in range(5)]
def grass(x,y,s=1): o=link(bpy.data.objects.new('g',R.choice(GR))); o.location=(x,y,0); o.rotation_euler=(0,0,R.random()*6); o.scale=(s,)*3; fly(o,14+(y+9)*1.3+R.uniform(0,10),'grow')
for i in range(520):
    e=R.choice([-1,1]); 
    if R.random()<.55: grass(e*R.uniform(5.6,13),Y-2.6-abs(R.gauss(0,1.1)),R.uniform(.6,1.7))
    elif R.random()<.6: grass(e*(8.6+R.gauss(0,.7)),R.uniform(-9,13),R.uniform(.5,1.4))
    else: grass(R.uniform(-7,7),R.uniform(-8,12),R.uniform(.2,.45))
vs=[(0,0,0),(.12,-.05,.1),(0,-.08,.26),(-.12,-.05,.1)]; lm=bpy.data.meshes.new('lf'); lm.from_pydata(vs,[],[(0,1,2,3)]); lm.materials.append(leaf)
for v in range(16):
    x=R.choice([-1,1])*R.uniform(6,12.5); z=R.uniform(5,15); yy=Y-(3.5 if abs(x)<9.4 else 2.3)
    for i in range(130): z-=.07; x+=R.gauss(0,.05); o=link(bpy.data.objects.new('lf',lm)); o.location=(x+R.gauss(0,.35),yy-R.uniform(0,.2),z+R.gauss(0,.3)); o.rotation_euler=(R.uniform(-.6,.6),R.uniform(-.8,.8),R.uniform(-.9,.9)); o.scale=(R.uniform(1,2.4),)*3; fly(o,50+i*.07,'grow')
# barrels, crates, lanterns, rubble
def barrel(x,y,rot=0):
    n0=len(col.objects)
    lathe([(1e-4,0),(.72,0),(.86,.5),(.92,1.05),(.86,1.6),(.72,2.1),(.6,2.05),(1e-4,2.0)],wood,(x,y,0),seg=22); [lathe([(r_,z-.07),(r_+.04,z),(r_,z+.07)],iron,(x,y,0),seg=30) for r_,z in((.83,.38),(.94,1.05),(.83,1.72))]; t=30+R.uniform(0,16); [fly(o,t,'drop') for o in list(col.objects)[n0:]]
for x,y in((5.6,6.5),(6.9,7.4),(6.2,8.4),(-6.3,9.0),(-7.4,8.0)): barrel(x,y)
for x,y,s in((-5.6,7.3,1.5),(-6.9,6.3,1.2),(7.3,5.2,1.3)): fly(box((s,s,s),wood,(x,y,s/2),None,.06,2,rot=(0,0,R.random())),34+R.uniform(0,14),'drop')
for i in range(40): s=R.uniform(.12,.5); fly(rockbox((s*1.4,s,s*.8),wall2,(R.choice([-1,1])*R.uniform(4.6,9),R.uniform(-3,13),s*.3),s*.25,2,(R.random(),R.random(),R.random()*3)),20+R.uniform(0,30))
LAMP=[]
for x in(-6.6,6.6):
    e=empty('lamp',(x,Y-4.3,8.4)); box((.75,.75,1.1),win,Z0:=(0,0,0),e,.05,1); [box((.1,.1,1.2),iron,(a*.38,b*.38,0),e,0,1) for a in(-1,1) for b in(-1,1)]; lathe([(.65,.6),(1e-4,1.15)],iron,(0,0,0),e,seg=4); fly(e,54); l=light('POINT',(x,Y-5.2,8.4),(0,0,0),0,(1,.5,.15),.4); le(l,[(1,0),(66,0),(70,110)])
# distant blue-green hills and trees through the gate
hill=mat('hill',(.10,.17,.12),1,noise=.4)
for i in range(60): x,y=R.uniform(-26,26),R.uniform(34,64); h_=R.uniform(5,11); [lathe([(h_*.27*(1-k*.25),0),(1e-4,h_*.5)],hill,(x,y,h_*(.12+k*.24)),seg=9) for k in range(3)]
for o,t,kind in FLY:
    L0,R0,S0=o.location.copy(),o.rotation_euler.copy(),o.scale.copy(); t=max(2,t); d=14 if kind!='drop' else 11
    off=Vector((L0.x*R.uniform(.3,1.1)+R.uniform(-6,6),R.uniform(-9,3),R.uniform(9,24))) if kind=='up' else Vector((0,0,26)); sp=[R.uniform(-2.5,2.5) for _ in range(3)] if kind=='up' else (0,0,0)
    if kind=='grow': key(o,'scale',(0,0,0),t); key(o,'scale',tuple(S0*1.25),t+6); key(o,'scale',tuple(S0),t+10); continue
    if kind=='roll': key(o,'scale',(1,1,.02),t); key(o,'scale',(1,1,1.08),t+9); key(o,'scale',(1,1,1),t+13); continue
    for f in range(int(t)-1,int(t)+d+2):
        u=max(0,min(1,(f-t)/d)); q=(1-u)**2.2 if kind=='up' else 1-u**2.2
        key(o,'location',tuple(L0+off*q+Vector((0,0,-.0))),f); key(o,'rotation_euler',tuple(a+b*q for a,b in zip(R0,sp)),f); key(o,'scale',tuple(S0*min(1,u*5+.001)),f)
KNOCK=(80,92); UP=108   # two knocks, then the giant looks over the wall
def jolt(f): return sum(math.exp(-(f-k)/5)*math.sin((f-k)*2.4) for k in KNOCK if f>=k)
for f in range(1,N_+1): key(GATE,'location',(0,.9*-jolt(f)*.6,track([(1,30),(SLAM-9,30),(SLAM,0),(N_,0)],f,lambda t:max(0,min(1,t))**2)+(.5*abs(math.sin((f-SLAM)*.7))*math.exp(-(f-SLAM)/4) if f>=SLAM else 0)),f)
# the giant: boulders with moss and two lit eyes
gm=stone('giant',(.40,.43,.46),(.30,.33,.36),.25,1.15)
GI=empty('giant'); GI.scale=(1.22,)*3
def rk(size,loc,p,rot=None,a=.7): o=rockbox(size,gm,loc,a,9,rot); o.parent=p; return o
rk((15,8,11),(0,0,-9),GI); rk((7,7,6),(-7.5,-.3,-5),GI); rk((7,7,6),(7.5,-.3,-5),GI); HE=empty('ghead',(0,-1,0),GI); rk((7.2,6.4,6),(0,0,1.2),HE); rk((6.4,2,1.5),(0,-3.1,2.6),HE,(D(12),0,0),.35); rk((5.2,2.2,2),(0,-2.8,-1.2),HE,None,.35); rk((1.6,1.6,1.6),(0,-3.6,.6),HE,None,.2)
eye=mat('geye',(1,.55,.12),.4,emit=14)
for s in(-1,1): ball(.55,eye,(s*1.55,-3.25,1.25),HE,(1.15,.5,.8),12)
for s in(-1,1):   # fingers over the battlements
    for i in range(4): F=rk((1.35,3.4,1.5),(s*(5.6+i*1.45),-7.3,-6.3),GI,(D(16),0,0),.25)
for f in range(1,N_+1):
    key(GI,'location',(1.2,24.5,track([(1,2),(UP-12,2),(UP+9,28.6),(UP+16,27.6),(N_,27.9)],f)),f); key(HE,'rotation_euler',(D(track([(1,0),(UP+6,0),(UP+18,20),(N_,22)],f)),D(track([(1,0),(UP+12,0),(UP+24,-7),(N_,-7)],f)),0),f)
FI=empty('fist'); [rk(a,b,FI,None,.4) for a,b in(((3.4,2.6,3.2),(0,0,0)),((1,1.2,2.6),(-1.4,-1.3,.1)),((1,1.2,2.8),(-.45,-1.4,.1)),((1,1.2,2.8),(.5,-1.4,.1)),((1,1.2,2.5),(1.4,-1.3,.1)),((3.2,9,3.2),(0,5.5,.4)))]
for f in range(1,N_+1): key(FI,'location',(.6,track([(1,34),(66,34),(74,24),(KNOCK[0],17.9),(KNOCK[0]+6,22.5),(KNOCK[1],17.9),(KNOCK[1]+8,24),(KNOCK[1]+16,36),(N_,40)],f,lambda t:max(0,min(1,t))**1.8),7.2),f)
for k in(SLAM,)+KNOCK: puffs(12,k,k+28,(0,Y-3,0),7); sparks(50,k,k+24,(0,Y-3.2,8),6,'burst',mat('chip',(.5,.38,.26),.9),1.6)
B=make_barry(); T1=KNOCK[1]+6
act(B,N_,loc=[(1,(.9,2,0))],shR=[(1,(-20,0,6)),(5,(-20,0,6)),(9,(-60,0,-10)),(13,(-120,0,10)),(20,(-96,0,12)),(SLAM,(-96,0,12)),(SLAM+8,(-14,0,6)),(T1,(-14,0,6)),(T1+7,(-96,0,14))],elR=[(1,(-20,0,0)),(13,(-20,0,0)),(20,(-46,0,0)),(SLAM+8,(-14,0,0)),(T1,(-14,0,0)),(T1+7,(-60,0,0))],hdR=[(1,(-20,0,0))],shL=[(1,(6,0,-10)),(KNOCK[0]+2,(-14,0,-26)),(KNOCK[0]+10,(6,0,-10))],
    torso=[(1,(2,0,6)),(9,(8,0,-6)),(14,(-6,0,8)),(22,(0,0,4)),(SLAM+2,(5,0,4)),(SLAM+10,(0,0,4)),(KNOCK[0],(0,0,4)),(KNOCK[0]+3,(9,0,0)),(KNOCK[0]+12,(0,0,0))],head=[(1,(4,-3,4)),(20,(-8,0,10)),(SLAM,(-6,0,-12)),(SLAM+10,(0,0,0)),(KNOCK[0]+1,(2,0,0)),(KNOCK[0]+5,(10,0,0)),(KNOCK[1]+1,(0,0,0)),(T1,(2,0,22)),(T1+8,(2,-4,8)),(N_,(2,-4,6))],
    blink=[(1,.02),(KNOCK[0],.02),(KNOCK[0]+2,-.15),(KNOCK[0]+6,.12),(KNOCK[1]+2,-.15),(KNOCK[1]+6,.03),(T1+22,.03),(T1+24,-.15),(T1+27,.02)],brow=[(1,(0.,.05)),(KNOCK[0]+4,(.13,.13)),(T1,(0.,.02)),(T1+8,(0.,.15))],tilt=[(1,-7),(KNOCK[0]+4,10),(T1,-7)],mouth=[(1,.2)]+talk(T1+4,T1+28,5),age=[(1,.0)])
P_=make_pip(); act(P_,N_,loc=[(1,(-2.0,1.3,0)),(KNOCK[1]+8,(-2.0,1.3,0)),(KNOCK[1]+18,(-1.35,2.7,0))],root=[(1,(0,0,28)),(SLAM,(0,0,28)),(SLAM+10,(0,0,150)),(N_,(0,0,160))],shR=[(1,(-20,0,6)),(20,(-150,0,30)),(50,(-140,0,30)),(SLAM,(-20,0,6)),(KNOCK[0]+4,(-100,0,-30))],shL=[(1,(-8,0,-6)),(20,(-150,0,-30)),(50,(-140,0,-30)),(SLAM,(-8,0,-6)),(KNOCK[0]+4,(-100,0,30))],head=[(1,(-22,0,20)),(40,(-30,0,-14)),(UP,(-6,0,0)),(UP+12,(-32,0,0))],mouth=[(1,.6),(20,1.4),(50,1.4),(SLAM,.4)])
# light: low sun through the arch, haze, cool fill
sky,bg=make_sky(); bg.inputs[1].default_value=.62; sky.inputs[0].default_value=0
light('SUN',(6,34,23),(0,0,1),17,(1,.50,.17),.8); light('AREA',(-5,-8,7),(0,2,3.6),420,(.62,.72,1),5); gl=light('AREA',(-9,4,31),(1.2,22,30),0,(.72,.82,1),6); le(gl,[(1,0),(UP-4,0),(UP+8,3200)]); light('AREA',(3.5,-5,4.5),(0,2,4),160,(1,.8,.62),3)
vm=bpy.data.materials.new('haze'); vm.use_nodes=True; nt=vm.node_tree; nt.nodes.clear(); vs_=nt.nodes.new('ShaderNodeVolumeScatter'); vs_.inputs['Density'].default_value=.0062; vs_.inputs['Anisotropy'].default_value=.62; vs_.inputs['Color'].default_value=(1,.80,.58,1); o_=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vs_.outputs[0],o_.inputs['Volume'])
hz=box((60,75,34),vm,(0,20,17),bev=0); S.cycles.volume_step_rate=4
sparks(140,1,N_,(0,4,5),10,m=mat('mote',(1,.7,.35),.5,emit=3),size=.45)
def camera(u,f):
    sh=shake(f,SLAM,.34)+shake(f,KNOCK[0],.42)+shake(f,KNOCK[1],.5)+(Vector((R.uniform(-1,1),0,R.uniform(-1,1)))*.035 if 14<f<SLAM or UP<f<UP+14 else Vector((0,0,0)))
    return lerp((-2.6,-10.6,1.3),(-1.3,-14.6,1.9),ease(f/N_*1.1))+sh,Vector((track([(1,-.4),(N_,.35)],f),3,track([(1,4.6),(SLAM,6.2),(UP,6.4),(UP+16,8.9),(N_,9.3)],f)))+sh*.4,track([(1,27.),(UP,28.),(N_,26.)],f),track([(1,12.5),(N_,16.6)],f),track([(1,-4.),(SLAM,0.),(N_,1.)],f)
cut(N_,camera,2.4)
if __name__=='__main__':
    E=os.environ; out=E.get('OUT','out'); os.makedirs(out,exist_ok=True); fr=[int(x) for x in E['FR'].split(',')] if E.get('FR') else range(int(E.get('K','0'))+1,N_+1,int(E.get('M','1')))
    for f in fr:
        t=time.time(); S.frame_set(f); S.render.filepath=os.path.abspath(f'{out}/{f:04d}.jpg'); bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t,1),flush=True)
