"""One walk through your own eyes into the kitchen at night, where a flat cartoon thief (nib/*.png, 24 a second) eats a croissant.
STILLS=1.0,5.9 (seconds) or FRAMES=k/n. Uses the room and objects of scene.py."""
import re
src=open("scene.py").read().split("# ---- camera:")[0]
def cut(a):
    global src
    assert a in src,a; src=src.replace(a,"[]",1)
for a in('put("lemon",.07,-.47,CT,30,tilt=(82,10))','put("lemon",.155,-.42,CT,120,tilt=(80,0))','put("lemon",.09,-.375,CT,200,tilt=(85,0))','put("food_apple_01",.20,-.50,CT,40)','put("food_lime_01",.235,-.40,CT,40,tilt=(70,0))','put("croissant",-.27,-.31,CT+.041,-25)'): cut(a)
src=src.replace('put("painted_wooden_chair_01",.35,-1.55,0,150)','put("painted_wooden_chair_01",1.0,-1.35,0,205); put("food_apple_01",.78,-.45,CT,40); put("lemon",.88,-.42,CT,120,tilt=(80,0))')
# night: darker sky, one lamp, candle and shelf lights
src=src.replace('"SKYW","0.5"','"SKYW","0.10"').replace('light("AREA",(0,.35,1.55),11,COLD','light("AREA",(0,.35,1.55),5,COLD').replace('(-.12,-.50,1.70),20,WARM','(-.12,-.50,1.70),17,WARM').replace('(.4,-2.8,2.5),26','(.4,-2.8,2.5),7').replace('(.3,-2.6,.9),16','(.3,-2.6,.9),6')
exec(src)
E=dict(stop=5.0,look=5.9,anti=6.95,yell=7.08,drop=8.5,run=8.75,gate=9.45,pop=10.05,slam=10.15,lit=11.5,peek=11.75,end=12.75,dur=13.0)
cl=lambda x:max(0.,min(1.,x)); P=lambda a,b,t:cl((t-a)/(b-a)); io=lambda x:x*x*(3-2*x); mix=lambda a,b,p:a+(b-a)*p
# the little door becomes a real door: everything on it hangs on one hinge
bpy.context.view_layer.update(); hinge=link(D.objects.new("hinge",None)); hinge.location=(-.0200,-.0110,CT); leaf=[]
for o in list(S.collection.objects):
    if o.type in("MESH","FONT") and o.name!="hinge" and o.name!="curtain":
        lo,hi=bounds([o]) if o.type=="MESH" else (Vector((9,9,9)),Vector((9,9,9)))
        if lo.x>-.0208 and hi.x<.0208 and lo.z>CT-.001 and hi.z<CT+.0755 and lo.y>-.0200 and hi.y<-.004: leaf.append(o)
print("DOOR PARTS",len(leaf),[o.name for o in leaf]); bpy.context.view_layer.update()
for o in leaf: w=o.matrix_world.copy(); o.parent=hinge; o.matrix_parent_inverse=hinge.matrix_world.inverted(); o.matrix_world=w
inside=mat("inside",(.9,.5,.2),1,emit=(1,.50,.16),es=1.6); arch(.0385,.0725,-.01395,-.0136,inside,name="inside",bev=.0001)
glow_in=light("POINT",(0,-.030,CT+.03),0,WARM,.01,vis=False)
# the porthole glows by itself, so it can go dark
pane=next(o for o in leaf if o.data.materials and o.data.materials[0].name=="warmglass"); pm=pane.data.materials[0].copy(); pane.data.materials[0]=pm; PB=pm.node_tree.nodes["Principled BSDF"]
# wall with the kitchen door we come through; it swings into the room
DY=-3.05; dw=mat("doorpaint",(.30,.36,.38),.45)
box(-3,-.42,DY-.06,DY,0,2.7,plaster,0); box(.44,3,DY-.06,DY,0,2.7,plaster,0); box(-.42,.44,DY-.06,DY,2.06,2.7,plaster,0)
for x0,x1,z0,z1 in((-.50,-.42,0,2.14),(.44,.52,0,2.14),(-.50,.52,2.06,2.14)): box(x0,x1,DY-.075,DY+.015,z0,z1,paint,.004)
big=link(D.objects.new("bighinge",None)); big.location=(-.42,DY-.01,0); bpy.context.view_layer.update(); parts=[box(-.418,.438,DY-.045,DY-.005,.01,2.055,dw,.004)]
for x0,x1,z0,z1 in((-.33,-.03,1.12,1.90),(.05,.35,1.12,1.90),(-.33,-.03,.18,.92),(.05,.35,.18,.92)): parts+=[box(x0,x1,DY-.056,DY-.040,z0,z1,dw,.007)]
parts+=[prim("uv_sphere",brass,(.385,DY-.095,1.02),radius=.028),prim("cylinder",brass,(.385,DY-.066,1.02),rot=(90,0,0),radius=.011,depth=.05),prim("cylinder",brass,(.385,DY-.046,1.02),rot=(90,0,0),radius=.027,depth=.006)]
bpy.context.view_layer.update()
for o in parts: w=o.matrix_world.copy(); o.parent=big; o.matrix_parent_inverse=big.matrix_world.inverted(); o.matrix_world=w
light("POINT",(.1,DY-.5,2.2),1.1,COLD,.2,vis=False)
# the drawing: a paper-flat figure that keeps its own colours but takes a little of the room's light
def card(name,file,w,h):
    m=D.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); t=n.new("ShaderNodeTexImage"); t.image=D.images.load(os.path.abspath(file)); t.extension="CLIP"; e=n.new("ShaderNodeEmission"); d=n.new("ShaderNodeBsdfDiffuse"); a=n.new("ShaderNodeAddShader"); tr=n.new("ShaderNodeBsdfTransparent"); mx=n.new("ShaderNodeMixShader"); out=n.new("ShaderNodeOutputMaterial")
    hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.28; l.new(t.outputs[0],hs.inputs['Color']); l.new(hs.outputs[0],e.inputs[0]); e.inputs[1].default_value=.62; l.new(hs.outputs[0],d.inputs[0]); l.new(e.outputs[0],a.inputs[0]); l.new(d.outputs[0],a.inputs[1]); l.new(t.outputs[1],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(a.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
    me=D.meshes.new(name); me.from_pydata([(-w/2,0,-h*.121),(w/2,0,-h*.121),(w/2,0,h*.879),(-w/2,0,h*.879)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    me.materials.append(m); return link(D.objects.new(name,me)),t,e
nib,NT,NE=card("nib","nib/n0000.png",.5,.5); left,_,LE=card("left","nib/left.png",.5,.5)
sm=D.materials.new("blob"); sm.use_nodes=True; n=sm.node_tree.nodes; l=sm.node_tree.links; n.clear(); tc=n.new("ShaderNodeTexCoord"); g=n.new("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; mp=n.new("ShaderNodeMapping"); l.new(tc.outputs["Object"],mp.inputs[0]); l.new(mp.outputs[0],g.inputs[0]); k=n.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=.8; l.new(g.outputs[1],k.inputs[0]); tr=n.new("ShaderNodeBsdfTransparent"); df=n.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value=(.004,.003,.004,1); mx=n.new("ShaderNodeMixShader"); out=n.new("ShaderNodeOutputMaterial"); l.new(k.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(df.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
me=D.meshes.new("blob"); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); me.materials.append(sm); blob=link(D.objects.new("blob",me))
eye,ET,EE=card("eye","nib/n0290.png",.0138,.0138); EE.inputs[1].default_value=.9
for v,c in zip(eye.data.vertices,((-1,-1),(1,-1),(1,1),(-1,1))): v.co=(c[0]*.0066,0,c[1]*.0066)
eye.parent=hinge; bpy.context.view_layer.update(); eye.matrix_parent_inverse=hinge.matrix_world.inverted(); eye.location=(0,-.01655,CT+.0595)
cam=link(D.objects.new("cam",D.cameras.new("cam"))); S.camera=cam; cam.data.clip_start=.004; cam.data.lens=24; cam.data.dof.use_dof=True
HOME=Vector((-.035,-.35,CT)); GATE=Vector((0,-.030,CT))
KEY=[(0,(.16,-3.42,1.50),(.20,-3.0,1.42)),(.8,(.12,-3.34,1.50),(.12,-2.4,1.36)),(1.8,(.08,-2.85,1.50),(.0,-.35,1.12)),(4.9,(.02,-.98,1.33),(-.03,-.35,1.05)),(5.2,(.02,-.93,1.30),(-.035,-.35,1.045)),(6.9,(.01,-.78,1.18),(-.035,-.35,1.040)),(7.10,(.01,-.78,1.18),(-.035,-.35,1.06)),(7.28,(.02,-.96,1.23),(-.035,-.35,1.11)),(8.5,(.02,-.93,1.22),(-.035,-.35,1.09)),(9.3,(.01,-.80,1.14),(.0,-.05,.98)),(10.1,(.0,-.62,1.08),(.0,-.02,.965)),(11.5,(.0,-.165,.977),(.0,-.01,.973)),(13.0,(.0,-.080,.980),(.0,-.01,.9795))]
def track(t):
    i=0
    while i<len(KEY)-2 and t>=KEY[i+1][0]: i+=1
    a,b=KEY[i],KEY[i+1]; u=P(a[0],b[0],t); u=io(u) if i in(0,1,6,7,8) else u; return Vector(a[1]).lerp(Vector(b[1]),u),Vector(a[2]).lerp(Vector(b[2]),u)
def smooth(t):
    w=[(track(max(0,min(13,t+d))),g) for d,g in((-.16,1),(-.08,2),(0,3),(.08,2),(.16,1))] if not 6.9<t<7.5 else [(track(t),1)]; z=sum(g for _,g in w); return sum((p[0]*g for p,g in w),Vector())/z,sum((p[1]*g for p,g in w),Vector())/z
def pose(t):
    loc,tg=smooth(t); step=P(.9,1.3,t)*(1-P(4.7,5.1,t))+.35*P(8.9,9.3,t)*(1-P(11.2,11.7,t)); ph=t*2*math.pi*1.75
    loc+=Vector((.016*math.sin(ph/2),0,.020*abs(math.sin(ph/2))))*step+Vector((.0035*math.sin(t*1.7),0,.003*math.sin(t*2.3)))*(1 if t<10 else .25); tg+=Vector((.018*math.sin(ph/2+.6),0,.010*math.sin(ph)))*step
    if 7.08<t<8.0: q=(8.0-t)/.92*.010; tg+=Vector((q*math.sin(t*83),0,q*math.sin(t*71)))
    cam.location=loc; cam.rotation_euler=((tg-loc).to_track_quat("-Z","Y").to_matrix().to_4x4()@Matrix.Rotation(.012*math.sin(ph/2)*step,4,"Z")).to_euler(); d=cam.data.dof; d.aperture_fstop=mix(3.2,9,P(9.5,11.5,t)); f=HOME if t<8.9 else HOME.lerp(GATE,P(8.9,9.6,t)); d.focus_distance=max(.05,(f+Vector((0,0,.05))-loc).dot((tg-loc).normalized())) if t>1.3 else mix(.45,2.4,P(.6,1.3,t))
def tick(t):
    f=min(311,int(t*24+.01)); im=D.images.load(os.path.abspath(f"nib/n{f:04d}.png"),check_existing=True); NT.image=im; ET.image=im
    pos,sx,sz=HOME.copy(),1.,1.
    if t>E["run"]: u=P(E["run"],E["gate"],t); pos=HOME.lerp(GATE,u); sx=sz=mix(1,.46,u)          # he shrinks a little as he goes: cartoon logic
    if t>E["gate"]: u=P(E["gate"],E["gate"]+.12,t); sx=mix(.46,.27,u)*(1+.10*math.sin(t*60)*(t<E["pop"]-.05)); sz=mix(.46,.36,u)*(1+.05*math.sin(t*52+1))
    if t>E["pop"]-.05: u=P(E["pop"]-.05,E["pop"]+.05,t); sx*=1-.95*u; sz*=1-.75*u; pos.y=mix(-.030,-.0145,u)
    nib.location=pos; nib.scale=(sx,1,sz); nib.hide_render=t>E["pop"]+.05; nib.rotation_euler=(0,0,0 if t>E["run"] else math.atan2(cam.location.y-pos.y,cam.location.x-pos.x)+math.pi/2)
    hp=.35*(E["yell"]<t<E["drop"]); blob.location=(pos.x,pos.y-.002,CT+.0009); blob.scale=(.085*sx*(1+hp),.040*sx*(1+hp),1); blob.hide_render=nib.hide_render
    left.location=HOME+Vector((.048,.006,0)); left.hide_render=t<7.83; left.rotation_euler=(0,0,0)
    op=io(P(8.66,8.84,t))*(1-P(E["pop"]+.03,E["slam"]+.02,t)); hinge.rotation_euler=(0,0,math.radians(-112*op)); glow_in.data.energy=.10*op
    dark=t>E["slam"]; lit=t>=E["lit"]; PB.inputs["Emission Strength"].default_value=1.5 if not dark else 0.; PB.inputs["Base Color"].default_value=(1,.7,.3,1) if not dark else (.03,.02,.02,1); eye.hide_render=not lit
    big.rotation_euler=(0,0,math.radians(mix(16,104,io(P(.0,1.15,t)))))
    for o,mp,no,sd in STEAM: mp.inputs["Location"].default_value=(0,0,-t*1.5); no.inputs["W"].default_value=sd+t*.55; o.rotation_euler=(0,0,math.atan2(cam.location.y-o.location.y,cam.location.x-o.location.x)+math.pi/2)
    k=1+.10*math.sin(t*11)+.06*math.sin(t*23+1); FL[0].scale=(.42*(2-k),.42*(2-k),1.15*k); FL[1].data.energy=1.6*k
R=S.render; R.engine="CYCLES"; c=S.cycles; c.device="CPU"; c.samples=int(os.environ.get("SPP","48")); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=4; c.transparent_max_bounces=14; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.seed=1
R.resolution_x,R.resolution_y=1080,1920; R.resolution_percentage=int(os.environ.get("PCT","50")); R.use_persistent_data=True; R.fps=24; R.image_settings.file_format="PNG"; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=float(os.environ.get("EXPO","0.55"))
os.makedirs("out",exist_ok=True); import time
def shoot(t,name): z=time.time(); pose(t); tick(t); R.filepath=os.path.abspath("out/"+name); bpy.ops.render.render(write_still=True); print("FRAME",name,round(time.time()-z,1),"s",flush=True)
if os.environ.get("STILLS"):
    for q in os.environ["STILLS"].split(","): shoot(float(q),f"s{float(q):05.2f}.png")
else:
    k,n=map(int,os.environ["FRAMES"].split("/"))
    for f in range(k,312,n): shoot(f/24,f"f{f:04d}.png")
