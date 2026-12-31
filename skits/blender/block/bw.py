"""Our own block world: pixel materials, box builder, pixel letters, block people with a planted walk."""
import bpy,math,random,os
import numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler
D=math.radians; S=None
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))) if a!=b else float(x>=b); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def link(o,p=None): S.collection.objects.link(o); o.parent=p; return o
def empty(loc=(0,0,0),p=None): e=link(bpy.data.objects.new('e',None),p); e.location=loc; return e
def key(o,path,v,f,idx=-1):
    if idx<0: setattr(o,path,v)
    o.keyframe_insert(path,frame=f,index=idx)
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; MATS.clear(); return S
# ---------------------------------------------------------------- materials: square pixels, each block a little different
MATS={}
def mat(name,c,var=.35,blk=.22,rough=.8,px=8,emit=0,ec=None,wet=0,metal=0,obj=False):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new; MATS[name]=m
    def M(op,a,b_=None):
        q=N('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L(v,q.inputs[i])
        return q.outputs[0]
    if obj: pos=N('ShaderNodeTexCoord').outputs['Object']; nor=N('ShaderNodeTexCoord').outputs['Normal']
    else: g=N('ShaderNodeNewGeometry'); pos=g.outputs['Position']; nor=g.outputs['True Normal']
    def V(op,a,b_):
        q=N('ShaderNodeVectorMath'); q.operation=op; L(a,q.inputs[0])
        if isinstance(b_,(int,float)): q.inputs[3 if op=='SCALE' else 1].default_value=b_ if op=='SCALE' else (b_,)*3
        else: L(b_,q.inputs[1])
        return q.outputs[0]
    p=V('SUBTRACT',pos,V('SCALE',nor,.013))                            # just under the skin, so both sides of a face agree
    def noise(k,off=0): 
        q=N('ShaderNodeVectorMath'); q.operation='FLOOR'; L(V('ADD',V('SCALE',p,k),off),q.inputs[0]); w=N('ShaderNodeTexWhiteNoise'); w.noise_dimensions='3D'; L(q.outputs[0],w.inputs[0]); return w.outputs['Value']
    f=M('MULTIPLY',M('ADD',1-var/2,M('MULTIPLY',noise(px,.5),var)),M('ADD',1-blk/2,M('MULTIPLY',noise(1,.001),blk)))
    mx=N('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=c; L(f,mx.inputs[3]); L(mx.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=.4
    if wet: r=M('ADD',.07,M('MULTIPLY',M('POWER',noise(px/2,.3),1.5),.55-.3*wet)); L(r,b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.9
    if emit:
        e=N('ShaderNodeVectorMath'); e.operation='SCALE'; e.inputs[0].default_value=ec or c; L(M('ADD',.75,M('MULTIPLY',noise(px,.5),.5)),e.inputs[3]); L(e.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m
def glow(name,c,e): return mat(name,c,.0,0,.5,emit=e)
def estr(m): return m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
# ---------------------------------------------------------------- everything is boxes
class B:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.mats=[]
    def box(s,x0,y0,z0,x1,y1,z1,m):
        if m not in s.mats: s.mats.append(m)
        a,b=min(x0,x1),max(x0,x1); c,d=min(y0,y1),max(y0,y1); e,g=min(z0,z1),max(z0,z1); n=len(s.v); s.v+=[(a,c,e),(b,c,e),(b,d,e),(a,d,e),(a,c,g),(b,c,g),(b,d,g),(a,d,g)]
        s.f+=[(n,n+3,n+2,n+1),(n+4,n+5,n+6,n+7),(n,n+1,n+5,n+4),(n+1,n+2,n+6,n+5),(n+2,n+3,n+7,n+6),(n+3,n,n+4,n+7)]; s.m+=[s.mats.index(m)]*6
    def c(s,x,y,z,w,d,h,m): s.box(x-w/2,y-d/2,z,x+w/2,y+d/2,z+h,m)       # centred on x y, standing on z
    def mesh(s,name='b'):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set('material_index',s.m); me.update(); return me
    def done(s,p=None,loc=(0,0,0)): o=link(bpy.data.objects.new('b',s.mesh()),p); o.location=loc; return o
def inst(me,x,y,z=0,rot=0,s=1,p=None): o=link(bpy.data.objects.new('i',me),p); o.location=(x,y,z); o.rotation_euler=(0,0,D(rot)); o.scale=(s,)*3; return o
# ---------------------------------------------------------------- pixel letters
FONT={k:v.split('/') for k,v in dict(A='01110/10001/10001/11111/10001/10001/10001',B='11110/10001/10001/11110/10001/10001/11110',C='01111/10000/10000/10000/10000/10000/01111',D='11110/10001/10001/10001/10001/10001/11110',E='11111/10000/10000/11110/10000/10000/11111',F='11111/10000/10000/11110/10000/10000/10000',G='01111/10000/10000/10011/10001/10001/01111',H='10001/10001/10001/11111/10001/10001/10001',I='111/010/010/010/010/010/111',K='10001/10010/10100/11000/10100/10010/10001',L='10000/10000/10000/10000/10000/10000/11111',M='10001/11011/10101/10101/10001/10001/10001',N='10001/11001/10101/10101/10011/10001/10001',O='01110/10001/10001/10001/10001/10001/01110',P='11110/10001/10001/11110/10000/10000/10000',R='11110/10001/10001/11110/10100/10010/10001',S='01111/10000/10000/01110/00001/00001/11110',T='11111/00100/00100/00100/00100/00100/00100',U='10001/10001/10001/10001/10001/10001/01110',V='10001/10001/10001/10001/10001/01010/00100',W='10001/10001/10001/10101/10101/11011/10001',X='10001/10001/01010/00100/01010/10001/10001',Y='10001/10001/01010/00100/00100/00100/00100').items()}
FONT.update({"'":['1','1','0','0','0','0','0'],'7':['11111','00001','00010','00100','00100','00100','00100'],'8':['01110','10001','10001','01110','10001','10001','01110'],'!':['1','1','1','1','1','0','1'],' ':['000']*7,'>':['1000','1100','1110','1111','1110','1100','1000']})
def width(t): return sum(len(FONT[c][0])+1 for c in t)-1
def word(t,px,m,loc,p=None,dep=1.0,lay='wall',back=None,pad=2):
    """Letters of cubes, centred on loc. wall: they look to -y. floor: lying flat, read from -y"""
    b=B(); x=-width(t)*px/2; g=px*.04; k=len(FONT['A'])
    if back: w=width(t)*px/2+pad*px; b.box(-w,px*.3,-3.5*px-pad*px,w,px*.3+px*.8,3.5*px+pad*px,back)
    for c in t:
        for j,r in enumerate(FONT[c]):
            for i,q in enumerate(r):
                if q=='1':
                    X,Z=x+i*px,(3.5-j-1)*px
                    b.box(X+g,-px*dep*.5,Z+g,X+px-g,px*dep*.5,Z+px-g,m) if lay=='wall' else b.box(X+g,Z+g,-.02,X+px-g,Z+px-g,px*dep,m)
        x+=(len(FONT[c][0])+1)*px
    return b.done(p,loc)
_wn=[0]
def lit(t,px,col,on,loc,p=None,e=2.6,off=.03,n=9999,flick=True,light=60,until=None,**k):
    """A word that is dark until it is sung (frame `on`), then lights up like a tube"""
    _wn[0]+=1; m=glow('w%d'%_wn[0],col,e); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[.12*c+.02 for c in col],1)
    for l in list(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links): m.node_tree.links.remove(l)
    o=word(t,px,m,loc,p,**k); q=estr(m); seq=[(1,off),(on-1,off),(on,1.5),(on+2,.35 if flick else 1.1),(on+3,1.8),(on+9,1.0)] if on>1 else [(1,1)]
    if on<=1: seq=[(1,1)]
    if until: seq=[q_ for q_ in seq if q_[0]<until]+[(until-1,1),(until,.0)]
    w=width(t)*px; l=area((loc[0],loc[1]-1.6*px-.6,loc[2]),(loc[0],loc[1]-8,loc[2]-4),light,col,w*.8,p); l.data.size_y=px*6
    for f,v in seq:
        if f<1: continue
        q.default_value=e*v; q.keyframe_insert('default_value',frame=f); l.data.energy=light*(v if v>.1 else 0); l.data.keyframe_insert('energy',frame=f)
    if until: o.hide_render=False; o.keyframe_insert('hide_render',frame=until-1); o.hide_render=True; o.keyframe_insert('hide_render',frame=until)
    return o
def hidden(o,f): o.hide_render=True; o.keyframe_insert('hide_render',frame=max(0,f-1)); o.hide_render=False; o.keyframe_insert('hide_render',frame=f); return o
# ---------------------------------------------------------------- lights, sky, camera
def area(loc,to,e,c,size=1,p=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=c; l.shape='RECTANGLE'; l.size=size; l.size_y=size; o=link(bpy.data.objects.new('a',l),p); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def point(loc,e,c,r=.25,p=None): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r; o=link(bpy.data.objects.new('p',l),p); o.location=loc; return o
def sun(d,e,c,size=3): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=D(size); o=link(bpy.data.objects.new('s',l)); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); return o
def sky(stops,e=1.0,bands=26):
    """Sky in flat steps, like the blocks. stops: [(height -0.1..1, colour)]"""
    w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); q=N('ShaderNodeMath'); q.operation='SNAP'; L(sp.outputs[2],q.inputs[0]); q.inputs[1].default_value=1/bands; r=N('ShaderNodeValToRGB'); L(q.outputs[0],r.inputs[0]); el=r.color_ramp.elements
    el[0].position,el[0].color=max(0,stops[0][0]),(*stops[0][1],1); el[1].position,el[1].color=stops[-1][0],(*stops[-1][1],1)
    for p,c in stops[1:-1]: a=el.new(p); a.color=(*c,1)
    b=N('ShaderNodeBackground'); L(r.outputs[0],b.inputs[0]); b.inputs[1].default_value=e; o=N('ShaderNodeOutputWorld'); L(b.outputs[0],o.inputs[0])
def camera(n,path,lens=35,fst=2.8,foc=None):
    """path(f)-> (location, target, roll in degrees)"""
    c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=fst; c.clip_end=400; o=link(bpy.data.objects.new('c',c)); S.camera=o
    for f in range(0,n+2):
        l,t,r=path(f); l,t=Vector(l),Vector(t); q=(t-l).to_track_quat('-Z','Y')@Quaternion((0,0,1),D(r)); o.rotation_mode='QUATERNION'; key(o,'location',l,f); key(o,'rotation_quaternion',q,f); c.dof.focus_distance=foc or (t-l).length; c.dof.keyframe_insert('focus_distance',frame=f)
    return o
def setup(spp=24,pct=100,bloom=.55,look='AgX - Medium High Contrast',ev=0):
    r=S.render; r.engine='CYCLES'; cy=S.cycles; cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.04; cy.use_denoising=True; cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.volume_bounces=0; cy.transparent_max_bounces=6; cy.sample_clamp_indirect=4; cy.caustics_reflective=False; cy.use_light_tree=True
    r.resolution_x,r.resolution_y=720,1280; r.resolution_percentage=pct; r.fps=24; r.use_motion_blur=True; r.motion_blur_shutter=.4; r.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look=look; S.view_settings.exposure=ev; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
    g=bpy.data.node_groups.new('G','CompositorNodeTree'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); S.compositing_node_group=g; r.use_compositing=True; rl=g.nodes.new('CompositorNodeRLayers'); o=g.nodes.new('NodeGroupOutput'); b=g.nodes.new('CompositorNodeGlare'); b.inputs['Type'].default_value='Bloom'; b.inputs['Quality'].default_value='Medium'; b.inputs['Threshold'].default_value=1.1; b.inputs['Strength'].default_value=bloom; b.inputs['Size'].default_value=.55; g.links.new(rl.outputs['Image'],b.inputs['Image']); g.links.new(b.outputs[0],o.inputs[0])
# ---------------------------------------------------------------- the two friends
HIP,U1,U2,ANK=1.46,.64,.62,.20; SH,A1,A2=2.42,.50,.52; NECK=2.56
BONES=dict(hip=((0,0,HIP),None),chest=((0,0,HIP+.12),'hip'),head=((0,0,NECK),'chest'),aL=((0,.62,SH),'chest'),fL=((0,.62,SH-A1),'aL'),aR=((0,-.62,SH),'chest'),fR=((0,-.62,SH-A1),'aR'),lL=((0,.235,HIP),'hip'),kL=((0,.235,HIP-U1),'lL'),tL=((0,.235,ANK),'kL'),lR=((0,-.235,HIP),'hip'),kR=((0,-.235,HIP-U1),'lR'),tR=((0,-.235,ANK),'kR'))
class Person:
    """Faces +x at rest. Limbs are one box each that bends, so no gap opens at a knee or an elbow"""
    def __init__(s,kind):
        a=bpy.data.armatures.new('rig'); s.root=empty(); s.rig=link(bpy.data.objects.new('rig',a),s.root); bpy.context.view_layer.objects.active=s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for k,(h,p) in BONES.items():
            b=a.edit_bones.new(k); b.head=h; b.tail=(h[0],h[1],h[2]+.2); b.roll=0
            if p: b.parent=a.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); s.R={k:a.bones[k].matrix_local.to_3x3() for k in BONES}; s.v=[];s.f=[];s.m=[];s.w=[];s.mats=[]; s.kind=kind; LOOK[kind](s); s.finish(); s.mouths=getattr(s,'mouths',{})
        for b in s.rig.pose.bones: b.rotation_mode='QUATERNION'
    def bar(s,x,y,z0,z1,w,d,m,wf,cuts=(),taper=0):
        """Upright box from z1 down to z0 with extra rings at the joints; wf(z)-> {bone:weight}"""
        zs=sorted({z0,z1,*[c for c in cuts if z0<c<z1]}); n=len(s.v)
        if m not in s.mats: s.mats.append(m)
        mi=s.mats.index(m)
        for z in zs:
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): s.v.append((x+a*w/2,y+b*d/2,z)); s.w.append(wf(z))
        for i in range(len(zs)-1):
            for k in range(4): a=n+4*i+k; b=n+4*i+(k+1)%4; s.f.append((a,b,b+4,a+4)); s.m.append(mi)
        s.f+=[(n+3,n+2,n+1,n),tuple(n+4*(len(zs)-1)+k for k in range(4))]; s.m+=[mi,mi]
    def b(s,bone,x,y,z,w,d,h,m): s.bar(x,y,z,z+h,w,d,m,lambda z_:{bone:1})  # centre x y, bottom z
    def limb(s,up,lo,y,ztop,zj,zbot,w,d,m1,m2=None,split=None,x=0):
        wf=lambda z:(lambda t:{lo:1-t,up:t})(ss(zj-.15,zj+.15,z)); cuts=[zj+q for q in(-.15,-.09,-.03,.03,.09,.15)]
        if m2 is None: s.bar(x,y,zbot,ztop,w,d,m1,wf,cuts)
        else: s.bar(x,y,split,ztop,w,d,m1,wf,cuts); s.bar(x,y,zbot,split,w-.02,d-.02,m2,wf,cuts)
    def finish(s):
        me=bpy.data.meshes.new('body'); me.from_pydata(s.v,[],s.f); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set('material_index',s.m); s.body=link(bpy.data.objects.new('body',me),s.rig)
        G={k:s.body.vertex_groups.new(name=k) for k in BONES}
        for i,w in enumerate(s.w):
            for k,q in w.items():
                if q>0: G[k].add([i],q,'REPLACE')
        s.body.modifiers.new('a','ARMATURE').object=s.rig
    def part(s,bone,b):                                                # loose thing that rides on a bone (mouth, lids)
        o=b.done(s.rig); o.parent_type='BONE'; o.parent_bone=bone; bn=s.rig.data.bones[bone]; o.matrix_parent_inverse=(bn.matrix_local@Matrix.Translation((0,bn.length,0))).inverted(); return o
    def pose(s,f,P,hipoff=(0,0,0)):
        """P: {bone:(roll about x, pitch about y, yaw about z) in degrees, in the frame of its parent}. pitch>0 leans to +x"""
        for k in BONES:
            r=P.get(k,(0,0,0)); q=(r if isinstance(r,Quaternion) else Euler([D(a) for a in r],'XYZ').to_quaternion()).to_matrix(); R_=s.R[k]; b=s.rig.pose.bones[k]; b.rotation_quaternion=(R_.inverted()@q@R_).to_quaternion(); b.keyframe_insert('rotation_quaternion',frame=f)
        b=s.rig.pose.bones['hip']; b.location=s.R['hip'].inverted()@Vector(hipoff); b.keyframe_insert('location',frame=f)
def leg(ax,az):
    """Ankle at (ax,az) relative to the hip joint -> hip pitch, knee pitch (knee bends forward)"""
    d=min(math.hypot(ax,az),U1+U2-.0015); a=math.acos(max(-1,min(1,(U1*U1+d*d-U2*U2)/(2*U1*d)))); k=math.pi-math.acos(max(-1,min(1,(U1*U1+U2*U2-d*d)/(2*U1*U2)))); base=math.atan2(ax,-az); return -math.degrees(base+a),math.degrees(k)
def foot(ph,st,duty=.60):
    """One step cycle: ankle x and z above standing height, foot pitch (toe up < 0)"""
    a=st*duty
    if ph<duty:
        u=ph/duty; x=a-2*a*u; roll=ss(.62,1,u); p=lerp(-20,0,ss(0,.16,u))+48*roll; z=.13*roll+.015*(1-ss(0,.16,u)); return x+.05*roll,z,p
    u=(ph-duty)/(1-duty); e=u*u*(3-2*u); return -a+.05*(1-u)+2*a*e,.13*(1-u)**2+.20*math.sin(math.pi*u)**1.1,lerp(48,-20,ss(.0,.75,u))
def walk(P,n,pos,gait=None,amp=None,yaw=None,st=.95,ph0=0,swing=26,look=None,hold=None,extra=None,breathe=0):
    """pos(f)->(x,y). gait(f): distance gone, drives the steps, so the feet stand still on the ground. amp(f): 0 standing .. 1 walking. yaw(f): degrees, 0 looks to +x"""
    L_=2*st; gait=gait or (lambda f:pos(f)[0]); amp=amp or (lambda f:1); yaw=yaw or (lambda f:0); raw=[]
    def ft(f,o): x,z,p=foot((gait(f)/L_+ph0+o)%1,st); a=amp(f); return x*a,z*a,p*a
    for f in range(-6,n+8): raw.append(min(math.sqrt((U1+U2-.004)**2-x*x)+z+ANK for x,z,p in(ft(f,0),ft(f,.5))))
    raw=np.array(raw); sm=np.convolve(np.pad(raw,4,'edge'),np.ones(9)/9,'valid'); sm=np.minimum(sm,raw+.012)
    for f in range(0,n+2):
        A=amp(f); h=sm[f+6]; w=2*math.pi*((gait(f)/L_+ph0)%1); Q={}; br=math.sin(f*.13+breathe)*(1-A)
        for k,o,g in(('L',0,1),('R',.5,-1)):
            x,z,p=ft(f,o); hp,kn=leg(x,z+ANK-h); Q['l'+k]=(0,hp,0); Q['k'+k]=(0,kn,0); Q['t'+k]=(0,p-hp-kn,0); sw=-math.cos(w+2*math.pi*o-.25)*A; Q['a'+k]=(g*(4+br),-swing*sw-2,0); Q['f'+k]=(0,-(10+18*max(0,sw)),0)
        c=math.cos(w-.25)*A; Q['hip']=(1.6*math.sin(w)*A,0,-6*c); Q['chest']=(-1.4*math.sin(w)*A,3*A+1.2*math.cos(2*w)*A+1.2*br,11*c); lk=look(f) if look else (0,0); Q['head']=(1.5*math.sin(w+.6)*A,-2-1.6*math.cos(2*w+.7)*A-br+lk[1],-5*c+lk[0])
        if hold: k,g=hold; s_=math.sin(2*math.pi*gait(f)/L_); Q['a'+k]=(g*5.0,-10-9*s_,0); Q['f'+k]=(0,-12-5*s_,0)
        if extra: extra(f,Q)
        P.pose(f,Q,(0,.035*math.sin(w)*A,h-HIP)); x,y=pos(f); key(P.root,'location',(x,y,0),f); key(P.root,'rotation_euler',(0,0,D(yaw(f))),f)
def eyes(s,skin,iris,brow,lash=False):
    """A face of square pixels, one pixel is .11"""
    q=.11; x=.555; wh=mat('eyew',(.92,.93,.95),0,0,.4); ir=mat('ir'+s.kind,iris,0,0,.25); dk=mat('dark',(.02,.015,.03),0,0,.3); bl=mat('blushp',(.86,.30,.28),0,0,.8); hi=glow('hi',(1,1,1),1.2)
    for g in(-1,1):
        s.b('head',x,g*2.5*q,NECK+3.3*q,.02,2*q,2.6*q,wh); s.b('head',x+.006,g*2.0*q,NECK+3.3*q,.02,1.05*q,2.6*q,ir); s.b('head',x+.012,g*2.0*q,NECK+3.3*q,.02,1.05*q,1.2*q,dk); s.b('head',x+.018,g*2.0*q+.3*q,NECK+5.0*q,.02,.42*q,.55*q,hi)
        s.b('head',x+.008,g*(2.75 if lash else 2.5)*q,NECK+(5.9 if lash else 6.6)*q,.03,(1.9 if lash else 2.3)*q,(.32 if lash else .5)*q,dk if lash else brow); s.b('head',x-.002,g*3.6*q,NECK+2.2*q,.02,1.3*q,.8*q,bl)
    m=mat('mou',(.22,.03,.035),0,0,.6); b=B(); b.c(x+.004,0,NECK+1.15*q,.03,q*1.9,q*.42,m); [b.c(x+.004,i*q*1.15,NECK+1.5*q,.03,q*.45,q*.45,m) for i in(-1,1)]; s.smile=s.part('head',b); b=B(); b.c(x+.004,0,NECK+1.55*q,.03,q*1.5,q*.42,m); [b.c(x+.004,i*q*.95,NECK+1.2*q,.03,q*.45,q*.45,m) for i in(-1,1)]; s.sad=s.part('head',b); b=B(); b.c(x+.004,0,NECK+.95*q,.03,q*2.0,q*1.0,m); b.c(x+.012,0,NECK+1.0*q,.03,q*1.2,q*.35,mat('tong',(.75,.16,.16),0,0,.6)); s.laugh=s.part('head',b)
    lid=B(); [lid.c(x+.026,g*2.5*q,NECK+3.25*q,.02,2.1*q,2.75*q,skin) for g in(-1,1)]; [lid.c(x+.03,g*2.5*q,NECK+3.9*q,.02,2.0*q,.42*q,dk) for g in(-1,1)]; s.lids=s.part('head',lid)
def blink(P,n,at,long=()):
    ks={f:True for f in range(0,n+2)}
    for a in at:
        for f in range(a,a+3): ks[f]=False
    for a,b in long:
        for f in range(a,b): ks[f]=False
    last=None
    for f in range(0,n+2):
        if ks[f]!=last: P.lids.hide_render=ks[f]; P.lids.keyframe_insert('hide_render',frame=f); P.lids.hide_viewport=ks[f]; P.lids.keyframe_insert('hide_viewport',frame=f)
        last=ks[f]
def mouth(P,n,ks=((0,'smile'),)):
    for k in('smile','sad','laugh'):
        o=getattr(P,k)
        for f,w in ks: o.hide_render=w!=k; o.keyframe_insert('hide_render',frame=f); o.hide_viewport=w!=k; o.keyframe_insert('hide_viewport',frame=f)
def poly_hair(s,m,blocks):
    for x,y,z,w,d,h in blocks: s.b('head',x,y,NECK+z,w,d,h,m)
def _base(s,skin,top,legm,shoe,sleeve=None,sole=None):
    s.b('head',0,0,NECK,1.10,1.10,1.10,skin)
    for k,g in(('L',1),('R',-1)):
        s.limb('l'+k,'k'+k,g*.235,HIP+.02,HIP-U1,ANK-.02,.44,.45,legm); y=g*.235
        s.b('k'+k,0,y,ANK-.02,.50,.51,.20,shoe); s.b('t'+k,.045,y,.07,.62,.53,.21,shoe); s.b('t'+k,.05,y,0,.66,.56,.08,sole or shoe)
        s.limb('a'+k,'f'+k,g*.62,SH+.10,SH-A1,SH-A1-A2-.04,.37,.35,sleeve or top,skin,SH-A1-A2+.20); s.b('f'+k,0,g*.62,SH-A1-A2+.20,.42,.40,.13,sleeve or top)
def mika(s):
    """She: black hair in two buns, cream jumper, red scarf, mustard skirt"""
    sk=mat('skinM',(.80,.50,.36),.10,0,.7,obj=True); hair=mat('hairM',(.035,.025,.05),.55,.2,.45,obj=True); top=mat('cream',(.80,.70,.54),.20,.05,.9,px=9,obj=True); scarf=mat('scarfM',(.72,.05,.06),.25,.1,.9,obj=True); sc2=mat('scarfM2',(.88,.62,.40),.2,.1,.9,obj=True); skirt=mat('must',(.78,.42,.04),.22,.08,.85,obj=True); tights=mat('tight',(.10,.07,.12),.25,.05,.85,obj=True); boot=mat('bootM',(.30,.12,.06),.3,.1,.6,obj=True); sole=mat('soleM',(.75,.66,.52),.1,0,.8,obj=True)
    _base(s,sk,top,tights,boot,None,sole); s.bar(0,0,HIP+.02,NECK,.60,.90,top,lambda z:(lambda t:dict(chest=t,hip=1-t))(ss(HIP,HIP+.4,z)),[HIP+.1,HIP+.2,HIP+.3,HIP+.4])
    def wf(z): return dict(hip=1)
    s.bar(0,0,HIP-.30,HIP+.16,.80,1.06,skirt,wf); s.bar(0,0,HIP-.10,HIP+.22,.70,.98,skirt,wf); s.b('hip',0,0,HIP-.34,.84,1.10,.07,sc2)
    s.b('chest',0,0,NECK-.17,.84,1.02,.27,scarf); s.b('chest',.40,.20,NECK-.75,.10,.26,.62,scarf); s.b('chest',.405,.20,NECK-.70,.10,.27,.10,sc2); s.b('chest',.405,.20,NECK-.52,.10,.27,.08,sc2)
    poly_hair(s,hair,[(-.06,0,.92,1.16,1.24,.28),(-.12,.575,.30,.96,.10,.80),(-.12,-.575,.30,.96,.10,.80),(-.575,0,.02,.12,1.24,1.10),(.53,.42,.84,.11,.30,.30),(.53,-.42,.84,.11,.30,.30),(.53,.0,.90,.10,.5,.24),(.40,.575,.52,.14,.10,.5),(.40,-.575,.52,.14,.10,.5)]); [poly_hair(s,hair,[(-.16,g*.46,1.14,.46,.46,.42),(-.16,g*.46,1.20,.54,.54,.26)]) for g in(-1,1)]; [s.b('head',-.16,g*.46,NECK+1.13,.40,.40,.09,scarf) for g in(-1,1)]
    eyes(s,sk,(.20,.09,.04),hair,True)
def theo(s):
    """He: messy copper hair, big green hoodie, headphones round the neck"""
    sk=mat('skinT',(.86,.60,.45),.10,0,.7,obj=True); hair=mat('hairT',(.56,.17,.035),.5,.2,.55,obj=True); hair2=mat('hairT2',(.70,.26,.06),.5,.2,.55,obj=True); top=mat('hood',(.05,.27,.17),.22,.06,.9,px=9,obj=True); top2=mat('hood2',(.035,.19,.12),.22,.06,.9,obj=True); jean=mat('jean',(.07,.12,.30),.35,.08,.85,obj=True); shoe=mat('shoeT',(.82,.80,.76),.15,.05,.7,obj=True); sole=mat('soleT',(.75,.10,.07),.1,0,.7,obj=True); hp=mat('hp',(.05,.05,.07),.1,0,.35,obj=True); hp2=glow('hp2',(1,.62,.20),2)
    _base(s,sk,top,jean,shoe,None,sole); s.bar(0,0,HIP-.10,NECK,.68,.94,top,lambda z:(lambda t:dict(chest=t,hip=1-t))(ss(HIP,HIP+.4,z)),[HIP+.1,HIP+.2,HIP+.3,HIP+.4]); s.bar(0,0,HIP-.14,HIP+.04,.72,.98,top2,lambda z:dict(hip=1)); s.b('chest',.34,0,HIP+.22,.06,.58,.30,top2); s.b('chest',-.30,0,NECK-.22,.34,.86,.34,top2); [s.b('chest',.36,g*.12,NECK-.52,.03,.05,.36,shoe) for g in(-1,1)]
    s.b('chest',.10,0,NECK-.05,.70,1.10,.09,hp); [(s.b('chest',.16,g*.60,NECK-.22,.40,.17,.36,hp),s.b('chest',.16,g*.69,NECK-.12,.18,.02,.16,hp2)) for g in(-1,1)]
    poly_hair(s,hair,[(-.05,0,.96,1.20,1.24,.26),(-.14,.575,.42,.92,.11,.66),(-.14,-.575,.42,.92,.11,.66),(-.575,0,.16,.13,1.24,.96),(.34,.575,.62,.20,.11,.42),(.34,-.575,.62,.20,.11,.42)]); poly_hair(s,hair2,[(.54,.34,.84,.14,.42,.34),(.56,-.06,.92,.14,.40,.26),(.54,-.42,.80,.14,.30,.38),(.20,.22,1.16,.56,.50,.20),(-.22,-.24,1.16,.60,.54,.24),(.10,-.36,1.14,.40,.34,.14),(-.40,.30,1.12,.40,.44,.18)])
    eyes(s,sk,(.06,.24,.16),hair)
LOOK=dict(mika=mika,theo=theo)
