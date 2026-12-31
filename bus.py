"""The last bus at night: you step in, eight flat cartoon passengers stare, then they sing. bus/cast/*.png = drawings, 12 a second.
STILLS=seconds,.. or FRAMES=k/n"""
import json
src=open("scene.py").read(); head=src.split("# ---- room")[0]; exec(head)
E=json.load(open("bus/song.json")); BELL=E["bell"]; cl=lambda x:max(0.,min(1.,x)); P=lambda a,b,t:cl((t-a)/(b-a)); io=lambda x:x*x*(3-2*x); mix=lambda a,b,p:a+(b-a)*p
seatf=tex("quatrefoil_jacquard_fabric",.22,1,.0015,(1.0,.62,.62)); rub=tex("rubber_tiles",.8,.75,.003,(1.6,1.6,1.7)); bluem=tex("blue_metal_plate",1.1,.9,.001); tread=tex("metal_plate",.5,.8,.004,(1.2,1.2,1.25)); redm=tex("box_profile_metal_sheet",.9,.8,.004); ceil=tex("painted_plaster_wall",2.2,.5,.0004,(1.15,1.12,1.0))
cream=mat("cream",(.74,.69,.55),.35); dark=mat("dark",(.03,.03,.035),.5); steel=mat("steel",(.62,.63,.66),.22,1); yellow=mat("yellow",(.90,.52,.03),.28); rubber=mat("seal",(.015,.015,.017),.55); glass=mat("glass",(.02,.025,.03),.02); g=glass.node_tree.nodes["Principled BSDF"]; g.inputs["Alpha"].default_value=.07; g.inputs["Specular IOR Level"].default_value=.9
HW=1.22; Y0,Y1=-1.6,5.0
# floor, raised back, ceiling
box(-HW,HW,Y0,1.72,-.1,0,rub,0); STEP=[(1.72,.20),(2.62,.42),(3.62,.62)]
for i,(y,z) in enumerate(STEP): box(-HW,HW,y,STEP[i+1][0]+.01 if i<2 else Y1,-.1,z,rub,.004); box(-HW,HW,y-.012,y+.03,z-.03,z+.004,yellow,.002)
box(-HW,HW,Y0,Y1,2.36,2.45,mat("lid",(.80,.76,.64),.45),0); box(-HW,HW,Y1,Y1+.1,0,2.4,bluem,0)
# side walls with windows
for s in(-1,1):
    X=lambda a,b:(min(s*a,s*b),max(s*a,s*b))
    x0,x1=X(HW,HW+.07); box(x0,x1,Y0,Y1,-.1,.98,bluem,0); box(x0,x1,Y0,Y1,1.86,2.4,cream,0)
    for y in(-1.6,-.30,.95,2.20,3.45,4.70): box(x0,x1,y,y+.12,.95,1.9,cream,.006); 
    x0,x1=X(HW-.012,HW+.012)
    for y in(-1.48,-.18,1.07,2.32,3.57):
        box(x0,x1,y,y+1.13,.965,.995,rubber,.003); box(x0,x1,y,y+1.13,1.845,1.875,rubber,.003)
        for z in(y,y+1.10): box(x0,x1,z,z+.03,.97,1.87,rubber,.003)
    x0,x1=X(HW+.03,HW+.034); box(x0,x1,Y0,Y1,.97,1.87,glass,0)
    x0,x1=X(HW-.05,HW); box(x0,x1,Y0,Y1,.90,.935,steel,.006); box(x0,x1,Y0,Y1,.0,.12,tread,.002)
    # rounded cove with adverts of our own
    for i,(y,txt,c) in enumerate(((-1.0,"SLEEP IS FOR MORNINGS",(.10,.16,.42)),(.45,"LOST: ONE SOCK",(.55,.13,.10)),(1.9,"MOON CHEESE  2 FOR 1",(.72,.50,.08)),(3.3,"PLEASE HUM QUIETLY",(.06,.32,.26)))):
        me=D.meshes.new("ad"); xa,xb=s*(HW-.005),s*(HW-.20); me.from_pydata([(xa,y,1.93),(xa,y+1.05,1.93),(xb,y+1.05,2.24),(xb,y,2.24)],[],[(0,1,2,3)]); me.materials.append(mat("ad%d"%i,c,.4)); link(D.objects.new("ad",me))
        c2=D.curves.new("t","FONT"); c2.body=txt; c2.size=.085; c2.align_x="CENTER"; c2.align_y="CENTER"; c2.materials.append(mat("adt",(.92,.88,.76),.5)); c2.font=D.fonts.load("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"); o=link(D.objects.new("t",c2)); n=Vector((-s*.31,0,-.195)).normalized(); o.location=Vector(((xa+xb)/2,y+.525,2.085))+n*.004; yv=Vector((-s*.195,0,.31)).normalized(); xv=yv.cross(n); o.rotation_euler=Matrix((xv,yv,n)).transposed().to_euler()
# ceiling lights
LM=mat("strip",(1,1,1),.5,emit=(1,1,1),es=3)
for x in(-.42,.42): box(x-.075,x+.075,Y0+.2,Y1-.3,2.335,2.362,LM,.01); box(x-.095,x+.095,Y0+.18,Y1-.28,2.35,2.366,steel,.004)
SL=[light("AREA",(x,y,2.32),9,(1,1,1),.16,(x,y,0),False,1.2) for x in(-.42,.42) for y in(-.6,1.0,2.6,4.1)]
# poles, rails, straps
def rod(a,b,r,m): a,b=Vector(a),Vector(b); o=prim("cylinder",m,(a+b)/2,radius=r,depth=(b-a).length); o.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler(); return o
for x,y,z in((-.80,.52,0),(.80,.52,0),(-.98,2.62,.2),(.98,2.62,.2)): rod((x,y,z),(x,y,2.35),.017,yellow)
STR=[]
for x in(-.80,.80):
    rod((x,-.9,2.10),(x,4.2,2.10),.015,steel)
    for y in(-.55,-.15,1.0,1.45,2.2,3.0): piv=link(D.objects.new("piv",None)); piv.location=(x,y,2.10); a=box(-.012,.012,-.002,.002,-.17,0,dark,.001); b=prim("torus",yellow,(0,0,-.225),rot=(90,0,0),major_radius=.055,minor_radius=.0085); bpy.context.view_layer.update(); 
    # (parents set below)
for piv in[o for o in S.collection.objects if o.name.startswith("piv")]: STR.append(piv)
loose=[o for o in S.collection.objects if (o.name.startswith("Torus") or (o.name.startswith("box") and o.type=="MESH" and abs(max(v.co.z for v in o.data.vertices))<1e-6 and abs(min(v.co.z for v in o.data.vertices)+.17)<1e-6))]
A2=[o for o in loose if not o.name.startswith("Torus")]; B2=[o for o in loose if o.name.startswith("Torus")]
for p,a,b in zip(STR,A2,B2): a.parent=p; b.parent=p
# red bell button
for x in(-.80,.80): box(x-.026,x+.026,.488,.535,1.30,1.41,yellow,.008); prim("cylinder",mat("btn",(.6,.02,.02),.3),(x,.482,1.355),rot=(90,0,0),radius=.016,depth=.012)
# seats: front rows left and right, bench at the back
def seat(x,y,z,w=.50):
    c=box(x-w/2,x+w/2,y-.24,y+.22,z+.40,z+.52,seatf,.035); b=box(x-w/2,x+w/2,y+.20,y+.31,z+.46,z+1.14,seatf,.04); box(x-w/2-.012,x+w/2+.012,y+.265,y+.335,z+.40,z+1.12,bluem,.03); h=rod((x-w/2+.04,y+.26,z+1.17),(x+w/2-.04,y+.26,z+1.17),.014,yellow)
    for q in(-1,1): rod((x+q*(w/2-.06),y+.0,z),(x+q*(w/2-.06),y+.0,z+.41),.018,steel); rod((x+q*(w/2-.04),y+.26,z+1.10),(x+q*(w/2-.04),y+.26,z+1.17),.014,yellow)
SEAT=dict(loaf=(-.70,1.15,0),owl=(.70,1.15,0),mop=(-.60,2.05,.20),bin=(.60,2.05,.20),torch=(-.50,2.98,.42),moths=(.50,2.98,.42),long=(0,3.95,.62))
for k,(x,y,z) in SEAT.items(): seat(x,y,z,.62 if k=="moths" else .54)
for x in(-.75,.75): seat(x,3.95,.62)
# front: folding doors in a red bus wall, with a lit sign
for x0,x1,z0,z1 in((-1.3,-.50,-.35,2.6),(.50,1.3,-.35,2.6),(-.50,.50,2.06,2.6)): box(x0,x1,Y0-.08,Y0,z0,z1,redm,.004)
box(-.62,.62,Y0-.11,Y0-.08,2.14,2.42,dark,.008); led=mat("led",(1,.4,.05),.5,emit=(1,.30,.02),es=2.4)
c=D.curves.new("t","FONT"); c.body="LAST BUS"; c.size=.20; c.align_x="CENTER"; c.align_y="CENTER"; c.space_character=1.12; c.materials.append(led); c.font=D.fonts.load("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"); o=link(D.objects.new("sign",c)); o.location=(0,Y0-.113,2.28); o.rotation_euler=(math.radians(90),0,0)
box(-.50,.50,Y0-.30,Y0,-.20,-.02,tread,.004)
DOOR=[]
for s in(-1,1):
    piv=link(D.objects.new("dpiv",None)); piv.location=(s*.50,Y0-.03,0); a,b=(0,.495) if s<0 else(-.495,0); ps=[box(a,b,-.018,.018,.02,.62,bluem,.004),box(a,b,-.018,.018,1.93,2.04,bluem,.004)]+[box(x0,x0+.05,-.018,.018,.6,1.95,bluem,.004) for x0 in(a,b-.05)]+[box(a+.05,b-.05,-.004,.004,.62,1.93,glass,0),box((b-.012) if s<0 else a,(b+.004) if s<0 else a+.012,-.024,.024,.02,2.04,rubber,.003)]
    for q in ps: q.parent=piv
    DOOR.append((piv,s))
box(-9,9,-9,Y0-.3,-.40,-.36,mat("road",(.03,.03,.035),.35),0)
# night city outside the windows
for i in range(230): s=random.choice((-1,1)); prim("ico_sphere",mat("far",emit=random.choice(((1,.55,.2),(1,.7,.35),(.5,.7,1),(1,.25,.15))),es=16),(s*random.uniform(4,14),random.uniform(0,22),random.uniform(-.2,3.4)),radius=random.uniform(.03,.08),subdivisions=2)
blk=mat("house",(.010,.012,.02),1)
for i in range(16): s=(-1,1)[i%2]; box(min(s*17,s*20),max(s*17,s*20),-6+i*1.6,-6+i*1.6+2.4,-1,random.uniform(3,7),blk,0)
light("AREA",(-1.8,-4.6,3.4),75,(1,.72,.42),.5,(0,Y0,1.2),False); light("AREA",(2.4,-4.2,2.6),26,(.45,.55,1),.8,(0,Y0,1.4),False)
w=D.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.020,.024,.06,1); w.node_tree.nodes["Background"].inputs[1].default_value=.7
# passengers: flat drawings that keep their own colours
ORDER=["loaf","owl","mop","bin","torch","moths","long","nib"]; IM=[]
def card(name,i,size):
    m=D.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); t=n.new("ShaderNodeTexImage"); t.image=D.images.load(os.path.abspath("bus/cast/c0000.png"),check_existing=True); t.extension="CLIP"; hs=n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=1.25; e=n.new("ShaderNodeEmission"); e.inputs[1].default_value=.50; d=n.new("ShaderNodeBsdfDiffuse"); a=n.new("ShaderNodeAddShader"); tr=n.new("ShaderNodeBsdfTransparent"); mx=n.new("ShaderNodeMixShader"); out=n.new("ShaderNodeOutputMaterial")
    l.new(t.outputs[0],hs.inputs["Color"]); l.new(hs.outputs[0],e.inputs[0]); l.new(hs.outputs[0],d.inputs[0]); l.new(e.outputs[0],a.inputs[0]); l.new(d.outputs[0],a.inputs[1]); l.new(t.outputs[1],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(a.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
    b=(512-464)/512; me=D.meshes.new(name); me.from_pydata([(-size/2,0,-size*b),(size/2,0,-size*b),(size/2,0,size*(1-b)),(-size/2,0,size*(1-b))],[],[(0,1,2,3)]); uv=me.uv_layers.new(); u0,v0=(i%4)/4,1-(i//4+1)/2
    for k,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[k].uv=(u0+(c[0]*.996+.002)/4,v0+(c[1]*.996+.002)/2)
    me.materials.append(m); IM.append((t,e)); return link(D.objects.new(name,me))
CARD={}
for i,k in enumerate(ORDER):
    if k=="nib": o=card(k,i,.78); o.location=(-.02,-.10,.84)
    else: x,y,z=SEAT[k]; o=card(k,i,dict(long=1.28,moths=1.16).get(k,1.08)); o.location=(x,y-.05,z+.535)
    if k=="moths": o.location=(.56,2.78,1.34)
    CARD[k]=o
cam=link(D.objects.new("cam",D.cameras.new("cam"))); S.camera=cam; cam.data.clip_start=.01; cam.data.lens=22; cam.data.dof.use_dof=True
KEY=[(0,(.0,-3.15,1.42),(.0,0,1.50)),(1.0,(.0,-2.95,1.42),(.0,0,1.46)),(1.9,(.0,-1.95,1.50),(.0,1,1.42)),(3.4,(.0,-.95,1.60),(.0,2,1.28)),(5.6,(.0,-.88,1.58),(.0,2,1.26)),(8.0,(.0,-.80,1.56),(.0,2,1.24)),(12.4,(.0,-.72,1.55),(.0,2,1.26)),(12.9,(.0,-.80,1.55),(.0,2,1.24)),(13.6,(.0,-.80,1.55),(.0,2,1.17)),(16,(.0,-.78,1.54),(.0,2,1.17))]
def track(t):
    i=0
    while i<len(KEY)-2 and t>=KEY[i+1][0]: i+=1
    a,b=KEY[i],KEY[i+1]; u=P(a[0],b[0],t); return Vector(a[1]).lerp(Vector(b[1]),u),Vector(a[2]).lerp(Vector(b[2]),u)
def pose(t):
    W=[(track(max(0,min(16,t+d))),g) for d,g in((-.24,1),(-.12,2),(0,3),(.12,2),(.24,1))]; loc=sum((p[0]*g for p,g in W),Vector())/9; tg=sum((p[1]*g for p,g in W),Vector())/9
    st=P(1.0,1.3,t)*(1-P(3.1,3.5,t)); ph=t*2*math.pi*1.7; loc+=Vector((.014*math.sin(ph/2),0,.020*abs(math.sin(ph/2))+.03*math.sin(math.pi*P(1.35,1.75,t))))*st+Vector((.004*math.sin(t*1.7),0,.003*math.sin(t*2.3))); tg+=Vector((.02*math.sin(ph/2+.6),0,.012*math.sin(ph)))*st
    if 8<t<12.42: q=math.sin((t-8)/.72*math.pi)*.030; loc.x+=q*.6; tg.x+=q
    cam.location=loc; cam.rotation_euler=(tg-loc).to_track_quat("-Z","Y").to_euler(); d=cam.data.dof; d.aperture_fstop=4.5; f=1.15+loc.y*0; d.focus_distance=mix(1.2,2.2,P(.4,1.6,t)) if t<2.4 else max(.3,(mix(1.6,-.12,io(P(13.45,13.75,t))*(1-io(P(15.3,15.6,t))))-loc.y))
def hue(h): import colorsys; return colorsys.hsv_to_rgb(h%1,.62,1)
def tick(t):
    im=D.images.load(os.path.abspath("bus/cast/c%04d.png"%min(191,int(t*12+.01))),check_existing=True)
    for n,e in IM: n.image=im
    song=8<=t<BELL; fl=1 if not(.0<t<8) else (.55 if int(t*24)%67 in(3,5,6) else 1); beat=math.exp(-((t-8)%.72)*4.2) if song else 0
    LMn=LM.node_tree.nodes["Principled BSDF"]; col=(.86,1,.90) if not song else (1,.66,.36); LMn.inputs["Emission Color"].default_value=(*col,1); LMn.inputs["Emission Strength"].default_value=(2.6*fl if not song else 3.2+1.6*beat)
    for i,o in enumerate(SL):
        if song: o.data.color=hue(.02+.09*math.sin(i*1.9+int((t-8)/.72)*2.1)+.05); o.data.energy=9+10*beat
        else: o.data.color=(.84,1,.90); o.data.energy=7.5*fl
    for i,p in enumerate(STR): p.rotation_euler=(0,.05*math.sin(t*1.6+i)*(1 if not song else 0)+(.34*math.sin((t-8)/.72*math.pi) if song else .30*math.exp(-max(0,t-BELL)*1.8)*math.cos((t-BELL)*7)*(t>=BELL)),0)
    a=io(P(.25,1.0,t))
    for p,s in DOOR: p.rotation_euler=(0,0,math.radians(-s*88*a))
    CARD["nib"].hide_render=t<13.2; CARD["moths"].location.z=1.34+.018*math.sin(t*3.1)
R=S.render; R.engine="CYCLES"; c=S.cycles; c.device="CPU"; c.samples=int(os.environ.get("SPP","48")); c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=2; c.transparent_max_bounces=16; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.seed=1
R.resolution_x,R.resolution_y=1080,1920; R.resolution_percentage=int(os.environ.get("PCT","50")); R.use_persistent_data=True; R.fps=24; R.image_settings.file_format="PNG"; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=float(os.environ.get("EXPO","0.4"))
os.makedirs("out",exist_ok=True); import time
def shoot(t,name): z=time.time(); pose(t); tick(t); R.filepath=os.path.abspath("out/"+name); bpy.ops.render.render(write_still=True); print("FRAME",name,round(time.time()-z,1),"s",flush=True)
if os.environ.get("STILLS"):
    for q in os.environ["STILLS"].split(","): shoot(float(q),f"s{float(q):05.2f}.png")
else:
    k,n=map(int,os.environ["FRAMES"].split("/"))
    done=set(open('have.txt').read().split()) if os.path.exists('have.txt') else set(); todo=[f for f in range(384) if 'f%04d'%f not in done]
    for f in todo[k::n]: shoot(f/24,f"f{f:04d}.png")
