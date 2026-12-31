"""Thumb Post, first delivery: Pip carries a letter from the little door to the snail in the flowerpot. pip/cast/*.png, 12 drawings a second.
STILLS=seconds,.. or FRAMES=k/n"""
src=open("scene.py").read().split("# ---- camera:")[0]
def sub(a,b):
    global src
    assert a in src,a; src=src.replace(a,b,1)
sub("box(-WX-.05,WX+.05,-.105,.1,W0-.024,W0,paint,.004)","box(-WX-.05,WX+.05,-.165,.1,W0-.024,W0,paint,.004)")
exec(src)
E=dict(B=3.2,C=5.9,D=8.3,F=11.2,land=12.3,knock=13.2,open=14.0,give=15.2,heart=16.4,G=17.6,end=21.0); NF=504
cl=lambda x:max(0.,min(1.,x)); P=lambda a,b,t:cl((t-a)/(b-a)); io=lambda x:x*x*(3-2*x); mix=lambda a,b,p:a+(b-a)*p
def hang(x0,x1,z0,z1,y0,y1,pivot,name):
    """everything inside this box becomes one leaf that turns on a hinge"""
    bpy.context.view_layer.update(); h=link(D.objects.new(name,None)); h.location=pivot; leaf=[]
    for o in list(S.collection.objects):
        if o.type=="MESH" and o.name!="curtain":
            lo,hi=bounds([o])
            if lo.x>x0 and hi.x<x1 and lo.z>z0 and hi.z<z1 and lo.y>y0 and hi.y<y1: leaf.append(o)
    bpy.context.view_layer.update()
    for o in leaf: w=o.matrix_world.copy(); o.parent=h; o.matrix_parent_inverse=h.matrix_world.inverted(); o.matrix_world=w
    print("LEAF",name,len(leaf)); return h
door=hang(-.0208,.0208,CT-.001,CT+.0755,-.0200,-.004,(-.0200,-.0110,CT),"hinge")
inside=mat("inside",(.9,.5,.2),1,emit=(1,.50,.16),es=.75); arch(.0385,.0725,-.01395,-.0136,inside,name="inside",bev=.0001); gl=light("POINT",(0,-.030,CT+.03),0,WARM,.01,vis=False)
# the snail's front door, low in the white flowerpot
QX=-.310; QY=-.0905; arch(.036,.043,QY-.003,QY+.02,oak,x=QX,z=W0+.001,name="potframe"); arch(.0275,.0375,QY-.0036,QY-.0032,inside,x=QX,z=W0+.001,name="potin",bev=.0001)
green=mat("potdoor",(.10,.34,.22),.45); arch(.029,.0385,QY-.0062,QY-.0040,green,x=QX,z=W0+.001,name="potdoor"); prim("uv_sphere",brass,(QX-.009,QY-.0074,W0+.018),radius=.0015); prim("cylinder",glassw,(QX,QY-.0062,W0+.029),rot=(90,0,0),radius=.0040,depth=.0012)
pot=hang(QX-.0152,QX+.0152,W0,W0+.0405,QY-.0095,QY-.00375,(QX-.0145,QY-.0050,W0),"pothinge"); gp=light("POINT",(QX,QY-.022,W0+.02),0,WARM,.008,vis=False)
# flat drawings, both on one sheet
IM=[]
def card(name,i,size):
    m=D.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); t=n.new("ShaderNodeTexImage"); t.image=D.images.load(os.path.abspath("pip/cast/c0000.png"),check_existing=True); t.extension="CLIP"; hs=n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=1.22; e=n.new("ShaderNodeEmission"); e.inputs[1].default_value=.42; d=n.new("ShaderNodeBsdfDiffuse"); a=n.new("ShaderNodeAddShader"); tr=n.new("ShaderNodeBsdfTransparent"); mx=n.new("ShaderNodeMixShader"); out=n.new("ShaderNodeOutputMaterial")
    l.new(t.outputs[0],hs.inputs["Color"]); l.new(hs.outputs[0],e.inputs[0]); l.new(hs.outputs[0],d.inputs[0]); l.new(e.outputs[0],a.inputs[0]); l.new(d.outputs[0],a.inputs[1]); l.new(t.outputs[1],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(a.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
    b=(768-660)/768; me=D.meshes.new(name); me.from_pydata([(-size/2,0,-size*b),(size/2,0,-size*b),(size/2,0,size*(1-b)),(-size/2,0,size*(1-b))],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for k,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[k].uv=(i/2+(c[0]*.996+.002)/2,c[1])
    me.materials.append(m); IM.append(t); return link(D.objects.new(name,me))
PIP=card("pip",0,.130); SNL=card("snail",1,.118)
sm=D.materials.new("blob"); sm.use_nodes=True; n=sm.node_tree.nodes; l=sm.node_tree.links; n.clear(); tc=n.new("ShaderNodeTexCoord"); g=n.new("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; l.new(tc.outputs["Object"],g.inputs[0]); k=n.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=.75; l.new(g.outputs[1],k.inputs[0]); tr=n.new("ShaderNodeBsdfTransparent"); df=n.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value=(.004,.003,.004,1); mx=n.new("ShaderNodeMixShader"); out=n.new("ShaderNodeOutputMaterial"); l.new(k.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(df.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
BL=[]
for q in range(2): me=D.meshes.new("blob"); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); me.materials.append(sm); BL.append(link(D.objects.new("blob",me)))
cam=link(D.objects.new("cam",D.cameras.new("cam"))); S.camera=cam; cam.data.clip_start=.004; cam.data.dof.use_dof=True; V=Vector
def bez(ps,u): 
    while len(ps)>1: ps=[a.lerp(b,u) for a,b in zip(ps,ps[1:])]
    return ps[0]
def where(t):
    """Pip's feet"""
    if t<E["B"]: return V((mix(.040,.012,io(P(1.7,1.95,t))),-.048,CT))
    if t<E["C"]: return V((mix(-.055,.150,P(E["B"],E["C"],t)),-.590,CT))
    if t<E["D"]: return V((mix(.195,.262,P(E["C"],6.9,t)),-.560,CT))
    if t<E["F"]: u=P(E["D"],E["F"],t); return bez([V((.300,-.400,1.105)),V((.300,-.36,1.36)),V((.08,-.33,1.36)),V((-.02,-.30,1.25))],u)+V((.006*math.sin(t*2.6),0,.006*math.sin(t*3.7)))
    if t<E["land"]: return bez([V((.02,-.26,1.22)),V((-.08,-.20,1.25)),V((-.232,-.125,W0+.06)),V((-.232,-.125,W0))],P(E["F"],E["land"],t))
    return V((-.232,-.125,W0))
def pose(t):
    if t<E["B"]: u=P(0,E["B"],t); a,b,L,f=V((.004,mix(-.33,-.285,u),.962)),V((.006,0,.962)),40,8; fo=V((0,-.045,.96))
    elif t<E["C"]: p=where(t); a,b,L,f=V((p.x+.045,-.90,.965)),V((p.x+.012,-.59,.985)),46,7; fo=p
    elif t<E["D"]: u=P(E["C"],E["D"],t); a,b,L,f=V((mix(.135,.150,u),mix(-.845,-.825,u),.943)),V((.345,-.40,mix(1.010,1.045,u))),25,7; fo=where(t)
    elif t<E["F"]: p=where(t); a,b,L,f=V((p.x*.35+.02,-1.0,1.17)),p+V((0,0,.060)),98,5.6; fo=p
    elif t<E["knock"]: p=where(t); q=V((-.21,-.12,W0+.04)); a,b,L,f=V((-.15,-.62,1.135)),(p+V((0,0,.045))).lerp(q,.35),62,6.3; fo=p
    elif t<E["G"]: u=P(E["knock"],E["G"],t); a,b,L,f=V((-.262,mix(-.50,-.455,u),1.108)),V((-.279,-.11,1.112)),50,8; fo=V((-.26,-.12,1.09))
    else: u=io(P(E["G"],E["end"]+.4,t)); a,b,L,f=V((mix(-.255,-.10,u),mix(-.52,-1.32,u),mix(1.105,1.14,u))),V((mix(-.273,-.085,u),-.05,mix(1.121,1.225,u))),mix(50,36,u),mix(8,4,u); fo=V((-.26,-.12,1.09))
    a=a+V((.0012*math.sin(t*1.9),0,.001*math.sin(t*2.7))); cam.location=a; cam.rotation_euler=(b-a).to_track_quat("-Z","Y").to_euler(); cam.data.lens=L; d=cam.data.dof; d.aperture_fstop=f; d.focus_distance=max(.03,(fo-a).dot((b-a).normalized()))
def tick(t):
    im=D.images.load(os.path.abspath("pip/cast/c%04d.png"%min(251,int(t*12+.01))),check_existing=True)
    for n in IM: n.image=im
    p=where(t); PIP.location=p; PIP.hide_render=t<.62; fl=-1 if t>=E["F"] else 1; PIP.scale=(fl,1,1); fly=E["D"]<=t<E["land"]
    BL[0].hide_render=PIP.hide_render or fly; BL[0].location=(p.x,p.y-.001,p.z+.0008); BL[0].scale=(.024,.011,1)
    u=io(P(E["open"]+.05,E["open"]+.75,t)); SNL.hide_render=t<E["open"]+.05; k=mix(.25,1,u); SNL.scale=(-k,1,k); SNL.location=(mix(QX,-.322,u),mix(QY-.004,-.128,u),W0+.0005); BL[1].hide_render=SNL.hide_render; BL[1].location=(SNL.location.x-.004*k,SNL.location.y-.001,W0+.0008); BL[1].scale=(.030*k,.011*k,1)
    a=io(P(.35,.62,t))*(1-.0*t); door.rotation_euler=(0,0,math.radians(-112*a)); gl.data.energy=.10*a; b=io(P(E["open"]-.08,E["open"]+.12,t)); pot.rotation_euler=(0,0,math.radians(-118*b)); gp.data.energy=.05*b
    for o,mp,no,sd in STEAM: mp.inputs["Location"].default_value=(0,0,-t*1.5); no.inputs["W"].default_value=sd+t*.55; o.rotation_euler=(0,0,math.atan2(cam.location.y-o.location.y,cam.location.x-o.location.x)+math.pi/2)
    k=1+.10*math.sin(t*11)+.06*math.sin(t*23+1); FL[0].scale=(.42*(2-k),.42*(2-k),1.15*k); FL[1].data.energy=1.6*k
R=S.render; R.engine="CYCLES"; c=S.cycles; c.device="CPU"; c.samples=int(os.environ.get("SPP","48")); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=4; c.transparent_max_bounces=14; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.seed=1
R.resolution_x,R.resolution_y=1080,1920; R.resolution_percentage=int(os.environ.get("PCT","50")); R.use_persistent_data=True; R.fps=24; R.image_settings.file_format="PNG"; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=float(os.environ.get("EXPO","0.35"))
os.makedirs("out",exist_ok=True); import time
def shoot(t,name): z=time.time(); pose(t); tick(t); R.filepath=os.path.abspath("out/"+name); bpy.ops.render.render(write_still=True); print("FRAME",name,round(time.time()-z,1),"s",flush=True)
if os.environ.get("STILLS"):
    for q in os.environ["STILLS"].split(","): shoot(float(q),f"s{float(q):05.2f}.png")
else:
    k,n=map(int,os.environ["FRAMES"].split("/"))
    done=set(open('have.txt').read().split()) if os.path.exists('have.txt') else set(); todo=[f for f in range(NF) if 'f%04d'%f not in done]
    for f in todo[k::n]: shoot(f/24,f"f{f:04d}.png")
