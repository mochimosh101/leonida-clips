"""A kitchen at dusk seen from a thumb's height. STILLS=1:0.5,2:0.5 writes test pictures; FRAMES=k/n renders every n-th frame.
All objects, surfaces and the sky are CC0 (Poly Haven); the room, letters, little door and steam are made here."""
import bpy,math,os,random,sys
from mathutils import Vector,Matrix,Euler
A=os.path.abspath("assets"); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; D=bpy.data
CT=.92 # height of the counter top
def link(o): S.collection.objects.link(o); return o
def bounds(obs):
    bpy.context.view_layer.update(); P=[o.matrix_world@v.co for o in obs if o.type=="MESH" for v in o.data.vertices]
    return Vector(map(min,zip(*P))),Vector(map(max,zip(*P)))
CACHE={}
def load(name):
    with D.libraries.load(f"{A}/{name}/{name}.blend") as (a,b): b.objects=list(a.objects)
    obs=[o for o in b.objects if o]
    for o in obs: link(o)
    return obs
def put(name,x,y,z,rot=0,h=None,s=None,pick=None,tilt=(0,0),sxyz=None):
    """stands a model on (x,y,z), turned by rot degrees, h = wanted height in metres"""
    obs=load(name); keep=[o for o in obs if o.type=="MESH" and not any(q in o.name for q in("LOD1","LOD2","wdg","WDG","rotator","widget")) and (not pick or any(p in o.name for p in pick))]
    print("MODEL",name,[(o.name,[round(v,3) for v in o.dimensions],[round(v,2) for v in o.matrix_world.translation]) for o in obs if o.type=="MESH"][:14],flush=True)
    bpy.context.view_layer.update(); W={o:o.matrix_world.copy() for o in keep}
    for o in obs:
        if o not in keep: D.objects.remove(o)
    for o in keep: o.parent=None; o.matrix_world=W[o]
    lo,hi=bounds(keep); k=s or (h/(hi.z-lo.z) if h else 1); c=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)); q=sxyz or (1,1,1)
    M=Matrix.Translation((x,y,z))@Euler((math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rot))).to_matrix().to_4x4()@Matrix.Diagonal((k*q[0],k*q[1],k*q[2],1))@Matrix.Translation(-c)
    for o in keep: o.matrix_world=M@W[o]
    if tilt!=(0,0):
        lo,_=bounds(keep)
        for o in keep: o.matrix_world=Matrix.Translation((0,0,z-lo.z))@o.matrix_world
    lo,hi=bounds(keep); print("  AT",name,[round(v,3) for v in lo],[round(v,3) for v in hi],flush=True); return keep
def mat(name,col=(.8,.8,.8),rough=.5,metal=0,emit=None,es=0,trans=0,sub=0):
    m=D.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    b.inputs["Transmission Weight"].default_value=trans; b.inputs["Subsurface Weight"].default_value=sub; return m
def tex(name,size=1.,rough=1.,bump=.004,tint=None,rot=0):
    """surface from photos, laid on in real size: size = metres per tile"""
    m=mat(name); n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]; tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1/size,)*3; mp.inputs["Rotation"].default_value=(0,0,math.radians(rot)); l.new(tc.outputs["Object"],mp.inputs[0])
    def im(k,cs):
        t=n.new("ShaderNodeTexImage"); t.image=D.images.load(f"{A}/tex/{name}_{k}.jpg"); t.image.colorspace_settings.name=cs; t.projection="BOX"; t.projection_blend=.05; l.new(mp.outputs[0],t.inputs[0]); return t
    c=im("Diffuse","sRGB").outputs[0]
    if tint:
        x=n.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; l.new(c,x.inputs[6]); x.inputs[7].default_value=(*tint,1); c=x.outputs[2]
    l.new(c,b.inputs["Base Color"]); r=n.new("ShaderNodeMath"); r.operation="MULTIPLY"; r.inputs[1].default_value=rough; l.new(im("Rough","Non-Color").outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs["Roughness"])
    u=n.new("ShaderNodeBump"); u.inputs["Distance"].default_value=bump; u.inputs["Strength"].default_value=.8; l.new(im("Displacement","Non-Color").outputs[0],u.inputs["Height"]); l.new(u.outputs[0],b.inputs["Normal"]); return m
def box(x0,x1,y0,y1,z0,z1,m,bev=.003,name="box"):
    me=D.meshes.new(name); v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(m); o=link(D.objects.new(name,me))
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=3; b.limit_method="NONE"
    return o
def prim(kind,m,loc,scale=(1,1,1),rot=(0,0,0),**k):
    getattr(bpy.ops.mesh,"primitive_"+kind+"_add")(location=loc,rotation=[math.radians(r) for r in rot],**k); o=bpy.context.object; o.scale=scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
def light(kind,loc,watt,col,size=.1,look=None,vis=True,sy=None):
    d=D.lights.new("l",kind); d.energy=watt; d.color=col
    if kind=="AREA":
        d.size=size
        if sy: d.shape="RECTANGLE"; d.size_y=sy
    else: d.shadow_soft_size=size
    o=link(D.objects.new("l",d)); o.location=loc
    if look: o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    o.visible_camera=vis; return o
WARM=(1,.64,.35); COLD=(.42,.45,1)
# ---- room
wood=tex("wood_table_worn",.9,.85,.002); tile=tex("long_white_tiles",.62,.55,.004,(1,.97,.9)); plaster=tex("plastered_wall",1.6,1,.004,(.72,.78,.74)); floor=tex("old_linoleum_flooring_01",.9,.6,.001); linen=tex("rough_linen",.35,1,.001); oak=tex("oak_veneer_01",.8,.9,.001,(.62,.45,.32)); blue=tex("blue_painted_planks",.16,.9,.0006)
paint=mat("paint",(.74,.72,.66),.42); brass=mat("brass",(.72,.45,.16),.28,1)
WX,W0,W1=.56,1.06,1.98
for x0,x1,z0,z1 in((-3,-WX,0,2.7),(WX,3,0,2.7),(-WX,WX,0,W0-.026),(-WX,WX,W1,2.7)): box(x0,x1,0,.22,z0,z1,plaster,0)
for x0,x1,z1 in((-3,-WX-.05,1.52),(WX+.05,3,1.52),(-WX-.05,WX+.05,W0-.022)): box(x0,x1,-.009,0,CT-.02,z1,tile,.001)
box(-3,3,-4,.2,-.1,0,floor,0); box(-3,3,-4,.2,2.7,2.8,plaster,0); box(-3.1,-3,-4,.2,0,2.7,plaster,0); box(3,3.1,-4,.2,0,2.7,plaster,0); box(-3,3,-4.1,-4,0,2.7,plaster,0)
box(-1.84,.97,-.63,0,CT-.042,CT,wood,.005); box(1.53,2.6,-.63,0,CT-.042,CT,wood,.005)
# window: frame, bars, sill, thin glass
box(-WX-.05,WX+.05,-.105,.1,W0-.024,W0,paint,.004)
for x in(-WX,WX-.05): box(x,x+.05,.02,.09,W0,W1,paint)
for z in(W0,W1-.05): box(-WX,WX,.02,.09,z,z+.05,paint)
box(-.018,.018,.03,.08,W0,W1,paint); box(-WX,WX,.035,.075,1.62,1.65,paint)
for x in(-WX-.07,WX): box(x,x+.07,-.02,.0,W0-.03,W1+.07,paint)
box(-WX-.07,WX+.07,-.02,0,W1,W1+.08,paint)
# curtains with folds, pushed to the sides
def curtain(x0,x1):
    nx,nz=120,30; v=[]; f=[]
    for j in range(nz+1):
        for i in range(nx+1):
            u=i/nx; h=j/nz; w=mix=1-.12*math.sin(h*3.1); xx=(x0+x1)/2+(u-.5)*(x1-x0)*w; v.append((xx,-.055+.017*math.sin(u*46+1.2*math.sin(h*2.2))*(.55+.45*(1-h))+.006*math.sin(u*17+h*5),W0+.03+(W1-W0-.03)*h))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    me=D.meshes.new("c"); me.from_pydata(v,[],f); me.materials.append(linen); o=link(D.objects.new("curtain",me)); o.modifiers.new("s","SOLIDIFY").thickness=.0012
    for p in me.polygons: p.use_smooth=True
curtain(-WX-.03,-WX+.17); curtain(WX-.17,WX+.03)
prim("cylinder",brass,(0,-.055,W1+.005),rot=(0,90,0),radius=.007,depth=1.28)
# far lights outside: other people's windows
for i in range(26): prim("ico_sphere",mat("far",emit=(1,.62+.2*random.random(),.3),es=14),(random.uniform(-9,9),random.uniform(16,30),random.uniform(-.6,1.5)),radius=random.uniform(.035,.09))
hill=mat("hill",(.004,.005,.007),1); hill.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=0; nt=D.textures.new("tree","CLOUDS"); nt.noise_scale=.55; nt.noise_depth=4
for i in range(70):
    o=prim("ico_sphere",hill,(random.uniform(-26,26),random.uniform(32,42),random.uniform(-3.4,-1.6)),scale=(random.uniform(1.6,3.4),1,random.uniform(1.5,3.2)),radius=1,subdivisions=5); m=o.modifiers.new("d","DISPLACE"); m.texture=nt; m.texture_coords="GLOBAL"; m.strength=1.0
# ---- furniture and objects
for x in(-1.37,-.44,.5): put("painted_wooden_cabinet",x,-.3,0,0,sxyz=(.78,.93,.74))
[box(x-.055,x+.055,-.548,-.3,0,CT-.045,paint,.002) for x in(-.905,.03)]; put("electric_stove",1.25,-.33,0,0,h=CT+.0); put("pot_enamel_01",1.36,-.2,CT-.005,25)
kt=put("vintage_electric_kettle",.47,-.29,CT,28); bpy.context.view_layer.update(); spout=min((o.matrix_world@v.co for o in kt for v in o.data.vertices),key=lambda p:p.x); print("SPOUT",spout)
put("wooden_cutting_board",-.36,-.37,CT,12); put("croissant",-.40,-.38,CT+.041,35); put("croissant",-.27,-.31,CT+.041,-25); put("fish_knife",-.62,-.56,CT+.001,70,tilt=(90,0))
put("lemon",.07,-.47,CT,30,tilt=(82,10)); put("lemon",.155,-.42,CT,120,tilt=(80,0)); put("lemon",.09,-.375,CT,200,tilt=(85,0)); put("food_apple_01",.20,-.50,CT,40); put("food_lime_01",.235,-.40,CT,40,tilt=(70,0))
ts=put("tea_set_01",-1.16,-.34,CT,0); T={o.name:bounds([o]) for o in ts}; [print("TEA",k,[round(q,3) for q in(*a,*b)]) for k,(a,b) in T.items()]; cup=max((v for k,v in T.items() if "cup" in k and "sugar" not in k and "saucer" not in k),key=lambda v:v[1].x-1.5*v[0].y); cup=Vector(((cup[0].x+cup[1].x)/2,cup[0].y+(cup[1].x-cup[0].x)/2,cup[1].z)); prim('cylinder',mat('tea',(.13,.035,.008),.04),(cup.x,cup.y,cup.z-.011),radius=.0455,depth=.002,vertices=64); print("CUP",cup)
put("jug_01",.84,-.17,CT,160)
for i,(a,b,r) in enumerate(((8,10,20),(-9,7,140),(3,-13,250))): put("wooden_spoon",.84+.02*math.cos(i*2.1),-.17+.02*math.sin(i*2.1),CT+.03,r,tilt=(80+a,b))
cs=put("wooden_candlestick",-.62,-.17,CT,0)
put("potted_plant_04",-.31,-.03,W0,0,h=.17); put("potted_plant_01",.275,-.03,W0,60,h=.30)
put("alarm_clock_01",.10,-.03,W0,15,h=.12)
put("modern_ceiling_lamp_01",-.12,-.50,1.72)
# shelf on the left with pots, and one on the right
for x0,x1 in((-1.75,-.78),(.80,1.75)):
    box(x0,x1,-.23,-.0,1.60,1.628,oak,.003)
    for x in(x0+.1,x1-.1): box(x-.012,x+.012,-.2,0,1.49,1.6,brass,.002)
put("brass_pot_01",-1.5,-.12,1.628,30,h=.17); put("ceramic_vase_02",-1.24,-.12,1.628,0,h=.2); put("wooden_bowl_02",-.98,-.12,1.628,40,h=.09); put("long_life_food",1.1,-.12,1.628,0); put("brass_pan_01",1.55,-.12,1.628,0,h=.1)
put("yellow_onion",1.66,-.42,CT,0); put("yellow_onion",1.74,-.52,CT,80); put("food_pears_asian_01",1.8,-.35,CT,0)
put("wicker_basket_02",-.95,-.95,0,20,h=.34); put("painted_wooden_chair_01",.35,-1.55,0,150)
# crumbs and spilled sugar
cr=mat("crumb",(.55,.28,.09),.8); su=mat("sugar",(.9,.88,.84),.3,sub=.3)
def bits(m,n,cx,cy,r,s0,s1,z=CT):
    for i in range(n):
        a=random.random()*6.283; q=r*random.random()**.7; s=random.uniform(s0,s1); o=prim("ico_sphere",m,(cx+q*math.cos(a),cy+q*.7*math.sin(a),z+s*.4),scale=(1,random.uniform(.5,1),random.uniform(.4,.8)),rot=(random.random()*360,random.random()*360,0),radius=s,subdivisions=1)
        for p in o.data.polygons: p.use_smooth=False
bits(cr,90,-.39,-.42,.10,.0006,.0024,CT+.041); bits(cr,70,-.36,-.53,.13,.0005,.002); bits(su,200,cup.x-.05,cup.y-.10,.05,.0004,.0009)
# ---- the little post office under the window
PX=.0
def arch(w,h,y0,y1,m,x=PX,z=CT,name="arch",bev=.0006):
    n=14; pts=[(-w/2,0),(w/2,0)]+[(w/2*math.cos(math.pi*i/n),h-w/2+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]; k=len(pts); v=[(x+a,y,z+b) for y in(y0,y1) for a,b in pts]
    f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]; me=D.meshes.new(name); me.from_pydata(v,[],f); me.validate(); me.materials.append(m); o=link(D.objects.new(name,me)); b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=2; b.limit_method="ANGLE"; return o
arch(.050,.080,-.0135,-.004,oak); arch(.040,.074,-.0155,-.006,blue)
prim("uv_sphere",brass,(PX+.0135,-.0175,CT+.034),radius=.0021); box(PX-.0095,PX+.0095,-.0168,-.0150,CT+.040,CT+.0445,brass,.0004)
glassw=mat("warmglass",(1,.7,.3),.3,emit=(1,.55,.18),es=1.5); prim("cylinder",glassw,(PX,-.0150,CT+.0595),rot=(90,0,0),radius=.0065,depth=.0022); box(PX-.0005,PX+.0005,-.0168,-.0155,CT+.053,CT+.066,oak,0); box(PX-.0065,PX+.0065,-.0168,-.0155,CT+.059,CT+.060,oak,0); prim("torus",brass,(PX,-.0160,CT+.0595),rot=(90,0,0),major_radius=.0068,minor_radius=.0008)
box(PX-.019,PX+.019,-.034,-.017,CT,CT+.0012,mat("mat",(.24,.13,.06),1),.0003)
black=mat("iron",(.03,.03,.035),.45,.8); lx=PX+.036
prim("cylinder",black,(lx,-.017,CT+.066),rot=(90,0,0),radius=.0007,depth=.018); prim("cylinder",glassw,(lx,-.024,CT+.0555),radius=.0032,depth=.0085); prim("cone",black,(lx,-.024,CT+.0617),radius1=.0050,radius2=.0008,depth=.0042); prim("cylinder",black,(lx,-.024,CT+.0506),radius=.0040,depth=.0014)
for a in range(4): prim("cylinder",black,(lx+.0033*math.cos(a*1.571+.78),-.024+.0033*math.sin(a*1.571+.78),CT+.0555),radius=.00035,depth=.009)
light("POINT",(lx,-.030,CT+.0550),.06,WARM,.004,vis=False)
red=mat("red",(.52,.03,.025),.32); bx=PX-.045 # letter box
prim("cylinder",red,(bx,-.030,CT+.016),radius=.0095,depth=.032); prim("uv_sphere",red,(bx,-.030,CT+.032),scale=(1,1,.55),radius=.0098); prim("cylinder",black,(bx,-.030,CT+.0012),radius=.0108,depth=.0026); prim("cylinder",red,(bx,-.030,CT+.0305),radius=.0104,depth=.0016); box(bx-.0055,bx+.0055,-.0402,-.0385,CT+.0245,CT+.0262,black,.0002); box(bx-.0048,bx+.0048,-.0400,-.0385,CT+.0115,CT+.0185,mat("card",(.85,.82,.74),.7),.0002)
def words(s,loc,size,m,rot=(90,0,0)):
    c=D.curves.new("t","FONT"); c.body=s; c.size=size; c.align_x="CENTER"; c.align_y="CENTER"; c.extrude=.00012; c.materials.append(m); c.font=D.fonts.load("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"); o=link(D.objects.new("t",c)); o.location=loc; o.rotation_euler=[math.radians(r) for r in rot]; return o
box(PX-.021,PX+.021,-.0140,-.0095,CT+.0840,CT+.0950,oak,.0005); words("THUMB POST",(PX,-.0143,CT+.0895),.0062,mat("gold",(.95,.72,.35),.35,.6))
pap=[mat("p%d"%i,c,.75,sub=.1) for i,c in enumerate(((.86,.80,.68),(.80,.70,.55),(.72,.80,.84),(.90,.86,.80)))]; seal=mat("seal",(.45,.02,.02),.3); ink=mat("ink",(.05,.05,.12),.6)
def letter(M,m,k=1,seal_on=True):
    """an envelope 20 x 14 mm (times k), flap with wax seal on top"""
    g=[]; w,h,d=.010*k,.007*k,.0005*k; me=D.meshes.new("env"); me.from_pydata([(-w,-h,-d),(w,-h,-d),(w,h,-d),(-w,h,-d),(-w,-h,d),(w,-h,d),(w,h,d),(-w,h,d)],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(m); o=link(D.objects.new("env",me)); g.append(o); b=o.modifiers.new("b","BEVEL"); b.width=.00025*k; b.segments=2
    me=D.meshes.new("flap"); e=d+.00012*k; me.from_pydata([(-w*.99,h*.99,e),(w*.99,h*.99,e),(0,-h*.16,e+.00035*k)],[],[(0,2,1)]); me.materials.append(m); o=link(D.objects.new("flap",me)); o.modifiers.new("s","SOLIDIFY").thickness=.00022*k; g.append(o)
    if seal_on: o=prim("cylinder",seal,(0,-h*.08,e+.0005*k),radius=.0021*k,depth=.0008*k); q=o.modifiers.new("b","BEVEL"); q.width=.0003*k; q.segments=2; g.append(o); bpy.context.view_layer.update()
    for o in g: o.matrix_world=M@o.matrix_world
def at(x,y,z,rx=0,ry=0,rz=0): return Matrix.Translation((x,y,z))@Euler([math.radians(v) for v in(rx,ry,rz)]).to_matrix().to_4x4()
for i in range(9): letter(at(PX+.066+random.uniform(-.001,.001),-.034+random.uniform(-.001,.001),CT+.0008+i*.00125,0,0,random.uniform(-14,14)),pap[i%4],1,i==8)
letter(at(PX+.052,-.0195,CT+.0066,72,0,8),pap[0]); letter(at(PX+.012,-.049,CT+.0008,0,0,-28),pap[3]); letter(at(PX-.022,-.058,CT+.0008,0,0,35),pap[2])
# one letter that fell on the breadboard, and one leaning on the teacup
letter(at(-.335,-.405,CT+.0422,0,0,-20),pap[0]); letter(at(cup.x+.035,cup.y-.088,CT+.0008,0,0,30),pap[3])
# ---- flames and steam
def flame(x,y,z,k=1):
    fm=mat("flame",(1,.6,.2),1,emit=(1,.50,.14),es=5.5); o=prim("uv_sphere",fm,(x,y,z+.011*k),scale=(.42,.42,1.15),radius=.0095*k)
    for v in o.data.vertices:
        t=max(0,v.co.z/(.0095*k)); v.co.x*=1-.72*t; v.co.y*=1-.72*t
    l=light("POINT",(x,y-.004,z+.015),1.6,(1,.5,.18),.006,vis=False); return o,l
_,top=bounds(cs); FL=flame(-.62,-.17,top.z-.005)
STEAM=[]
def steam(x,y,z,w,h,dens,seed,lean=0):
    m=D.materials.new("steam"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); out=n.new("ShaderNodeOutputMaterial"); mx=n.new("ShaderNodeMixShader"); tr=n.new("ShaderNodeBsdfTransparent"); df=n.new("ShaderNodeBsdfTranslucent"); df.inputs[0].default_value=(1,1,1,1); d2=n.new("ShaderNodeBsdfDiffuse"); d2.inputs[0].default_value=(1,1,1,1); ad=n.new("ShaderNodeMixShader"); l.new(df.outputs[0],ad.inputs[1]); l.new(d2.outputs[0],ad.inputs[2])
    tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(3.2,1,2.0*h/w/3); l.new(tc.outputs["Generated"],mp.inputs[0]); no=n.new("ShaderNodeTexNoise"); no.noise_dimensions="4D"; no.inputs["Scale"].default_value=1.7; no.inputs["Detail"].default_value=5; no.inputs["Distortion"].default_value=1.1; l.new(mp.outputs[0],no.inputs["Vector"]); no.inputs["W"].default_value=seed
    r=n.new("ShaderNodeMapRange"); r.inputs[1].default_value=.47; r.inputs[2].default_value=.78; l.new(no.outputs[0],r.inputs[0]); sp=n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"],sp.inputs[0])
    def ma(op,a,b=None):
        q=n.new("ShaderNodeMath"); q.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: l.new(v,q.inputs[i])
        return q.outputs[0]
    X,Z=sp.outputs[0],sp.outputs[2]; half=ma("ADD",.10,ma("MULTIPLY",Z,.36)); side=ma("MAXIMUM",ma("SUBTRACT",1,ma("DIVIDE",ma("ABSOLUTE",ma("SUBTRACT",X,.5)),half)),0); up=ma("MULTIPLY",ma("MINIMUM",ma("MULTIPLY",Z,9),1),ma("POWER",ma("SUBTRACT",1,Z),1.3)); al=ma("MULTIPLY",ma("MULTIPLY",ma("MULTIPLY",r.outputs[0],side),up),dens)
    l.new(al,mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(ad.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
    me=D.meshes.new("steam"); me.from_pydata([(-w/2,0,0),(w/2,0,0),(w/2+lean,0,h),(-w/2+lean,0,h)],[],[(0,1,2,3)]); me.materials.append(m); o=link(D.objects.new("steam",me)); o.location=(x,y,z); o.visible_shadow=False; STEAM.append((o,mp,no,seed)); return o
SP=tuple(spout-Vector((.004,0,.004))); TC=tuple(cup-Vector((0,0,.012)))
steam(*SP,.17,.40,2.6,1.3,-.03); steam(SP[0]+.01,SP[1]+.015,SP[2],.14,.36,2.2,7.7,-.02); steam(*TC,.11,.22,4.0,3.1); steam(1.40,-.2,CT+.165,.17,.36,1.3,5.5)
# ---- light: cold evening outside, small warm lamps inside
w=D.worlds.new("w"); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; e=n.new("ShaderNodeTexEnvironment"); e.image=D.images.load(f"{A}/qwantani_dusk_2_puresky.hdr"); mp=n.new("ShaderNodeMapping"); tc=n.new("ShaderNodeTexCoord"); l.new(tc.outputs["Generated"],mp.inputs[0]); l.new(mp.outputs[0],e.inputs[0]); mp.inputs["Rotation"].default_value=(0,0,math.radians(float(os.environ.get("SKY","0")))); g=n.new("ShaderNodeMix"); g.data_type="RGBA"; g.blend_type="MULTIPLY"; g.inputs[0].default_value=1; g.inputs[7].default_value=(1.05,.70,1.10,1); gm=n.new("ShaderNodeGamma"); gm.inputs[1].default_value=1.9; l.new(e.outputs[0],gm.inputs[0]); l.new(gm.outputs[0],g.inputs[6]); l.new(g.outputs[2],n["Background"].inputs[0]); n["Background"].inputs[1].default_value=float(os.environ.get("SKYW","0.5"))
light("AREA",(0,.35,1.55),11,COLD,1.1,(0,-1,1.1),False,.9)
light("POINT",(-.12,-.50,1.70),20,WARM,.05,vis=False); prim("uv_sphere",mat("bulb",(1,.8,.5),.4,emit=(1,.62,.3),es=14),(-.12,-.5,1.725),scale=(1,1,.4),radius=.055)
light("AREA",(-1.26,-.12,1.592),9,WARM,.8,(-1.26,-.2,.9),False,.05); light("AREA",(1.27,-.12,1.592),9,WARM,.8,(1.27,-.2,.9),False,.05)
light("AREA",(.3,-2.6,.9),16,(1,.66,.42),1.2,(.2,-.6,.35),False); light("AREA",(.4,-2.8,2.5),26,(1,.62,.36),1.6,(0,-.6,.9),False)
# ---- camera: (seconds, from, to, look from, look to, lens, f-stop, focus point)
KX,KY=spout.x,spout.y
SHOTS=[
(60,(.00,-1.34,1.05),(.02,-1.08,1.03),(.05,0,1.20),(.05,0,1.18),27,6.3,(.05,-.35,1.0)),        # 1 the whole counter, low, closer
(24,(KX+.02,KY-.40,1.10),(KX+.08,KY-.40,1.10),(KX+.05,KY,1.135),(KX+.07,KY,1.135),36,4,(KX,KY,1.1)),       # 2 kettle boils
(24,(-.13,-.60,.942),(-.10,-.63,.942),(.12,-.42,1.005),(.13,-.42,1.005),28,9,(.08,-.47,.96)),        # 3 fruit like boulders
(23,(-.20,-.62,1.015),(-.235,-.625,1.015),(-.345,-.39,.972),(-.350,-.39,.972),36,9,(-.335,-.41,.965)),       # 4 crumbs and a letter on the board
(24,(.02,-.72,1.20),(.02,-.60,1.20),(.02,0,1.31),(.02,0,1.31),26,5.6,(.1,-.06,1.13)),         # 5 window sill at dusk
(23,(cup.x+.10,cup.y-.27,1.055),(cup.x+.055,cup.y-.275,1.055),(cup.x,cup.y,.985),(cup.x-.005,cup.y,.985),36,7,(cup.x,cup.y-.035,.96)),      # 6 tea
(24,(-.45,-1.25,.05),(-.33,-1.25,.05),(.35,-.2,.62),(.45,-.2,.62),23,9,(.3,-.6,.4)),         # 7 from the floor, everything is a tower
(23,(-.80,-.40,1.165),(-.765,-.425,1.165),(-.62,-.17,1.150),(-.62,-.17,1.150),58,4,(-.62,-.17,1.15)),     # 8 candle flame
(24,(-.46,-.60,1.66),(-.30,-.60,1.66),(-.38,-.33,.92),(-.22,-.33,.92),30,9,(-.3,-.37,.95)),       # 9 from above
(23,(1.05,-.72,1.02),(1.09,-.70,1.02),(1.33,-.2,1.04),(1.34,-.2,1.04),36,5,(1.36,-.22,1.0)),       # 10 pot on the stove
(42,(-.035,-.43,.957),(-.006,-.275,.955),(.002,0,.972),(.002,0,.968),40,11,(.0,-.02,.96)),        # 11 the little post office
]
cam=link(D.objects.new("cam",D.cameras.new("cam"))); S.camera=cam; cam.data.clip_start=.004; cam.data.dof.use_dof=True
def pose(i,u):
    n,a,b,p,q,le,f,fo=SHOTS[i]; a,b,p,q,fo=map(Vector,(a,b,p,q,fo)); e=u*.86+.14*(u*u*(3-2*u)); loc=a.lerp(b,e); tg=p.lerp(q,e); cam.location=loc; cam.rotation_euler=(tg-loc).to_track_quat("-Z","Y").to_euler(); cam.data.lens=le; d=cam.data.dof; d.aperture_fstop=f; d.focus_distance=max(.02,(fo-loc).dot((tg-loc).normalized()))
def tick(sec):
    for o,mp,no,sd in STEAM:
        mp.inputs["Location"].default_value=(0,0,-sec*1.5); no.inputs["W"].default_value=sd+sec*.55; o.rotation_euler=(0,0,math.atan2(cam.location.y-o.location.y,cam.location.x-o.location.x)+math.pi/2)
    k=1+.10*math.sin(sec*11)+.06*math.sin(sec*23+1); FL[0].scale=(.42*(2-k),.42*(2-k),1.15*k); FL[0].rotation_euler=(0,.09*math.sin(sec*7),0); FL[1].data.energy=1.6*k
R=S.render; R.engine="CYCLES"; c=S.cycles; c.device="CPU"; c.samples=int(os.environ.get("SPP","96")); c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get("ADA","0.03")); c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=4; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.seed=1
R.resolution_x,R.resolution_y=1080,1920; R.resolution_percentage=int(os.environ.get("PCT","50")); R.use_persistent_data=True; R.fps=24; R.image_settings.file_format="PNG"; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=float(os.environ.get("EXPO","0.35"))
os.makedirs("out",exist_ok=True); import time
def shoot(i,u,sec,name):
    t=time.time(); pose(i,u); tick(sec); R.filepath=os.path.abspath("out/"+name); bpy.ops.render.render(write_still=True); print("FRAME",name,round(time.time()-t,1),"s",flush=True)
if os.environ.get("STILLS"):
    for q in os.environ["STILLS"].split(","):
        a,u=q.split(":"); shoot(int(a)-1,float(u),int(a)*1.7+float(u),f"s{int(a):02d}_{u}.png")
else:
    k,n=map(int,os.environ["FRAMES"].split("/")); f=0
    for i,s in enumerate(SHOTS):
        for j in range(s[0]):
            if f%n==k: shoot(i,j/(s[0]-1),f/24,f"f{f:04d}.png")
            f+=1
