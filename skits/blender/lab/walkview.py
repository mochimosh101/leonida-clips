"""Quick look at a walk: side and front, plain ground. WALK=<name in walkers below> OUT=dir  (Workbench, a fraction of a second per frame)"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from look import *
import rig2; from rig2 import *
def wb(res=None):
    """Workbench: solid colours, a fraction of a second per frame"""
    S=bpy.context.scene; S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='MATERIAL'; S.display.shading.show_cavity=True; S.display.shading.show_shadows=True; S.display.render_aa='FXAA'; S.display.shading.studio_light='paint.sl'; S.view_settings.view_transform='Standard'; S.view_settings.exposure=0; S.render.image_settings.file_format='JPEG'; S.render.use_motion_blur=False; S.use_nodes=False if hasattr(S,'use_nodes') else None
    if res: S.render.resolution_x,S.render.resolution_y=res; S.render.resolution_percentage=100; w=bpy.data.worlds.new('W'); S.world=w; w.color=(.62,.70,.78)
    for m in bpy.data.materials:
        if m.use_nodes:
            b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if b: m.diffuse_color=tuple(min(1,c**.8*1.15) for c in b.inputs[0].default_value[:3])+(1,)
    return S
def stage(n,views,res=(480,560)):
    S=wb(res)
    a=mat('fla',(.45,.42,.38)); b_=mat('flb',(.62,.58,.52)); a.diffuse_color=(.45,.42,.38,1); b_.diffuse_color=(.66,.62,.56,1)
    for i in range(-14,30): box((1,14,.1),(a,b_)[i%2],(i*1.,0,-.05),bev=0)
    return S
def shoot(S,frames,views,out):
    os.makedirs(out,exist_ok=True)
    for v,(loc,rz,sc) in views.items():
        cd=bpy.data.cameras.new(v); cd.type='ORTHO'; cd.ortho_scale=sc; c=link(bpy.data.objects.new(v,cd)); S.camera=c
        for f in frames:
            S.frame_set(f); p=loc(f); c.location=p; c.rotation_euler=(D(84),0,D(rz)); S.render.filepath=f'{out}/{v}{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    import time; dress(); install2(); reset(1); n=int(os.environ.get('N','72')); S=stage(n,None)
    C=make_barry(); C.watch.scale=(.001,)*3; Z=float(os.environ.get('SC','1')); C.J['root'].scale=(Z,)*3; act(C,n,mood=[(1,'happy')]); M=Mo(C,n,(-5/Z,0),90,idle='Stand',abd=0); M.walk(1,[((-5+float(os.environ.get('DIST','8')))/Z,0)],nm=os.environ.get('CLIP','Walk_Loop'),rate=float(os.environ.get('RATE','1.25'))); M.bake(); check(M)
    rx=lambda f:M.root(f)[0][0]; t=time.time(); fr=range(int(os.environ.get('A','8')),int(os.environ.get('B','40')),int(os.environ.get('ST','2')))
    shoot(S,fr,dict(s=(lambda f:(rx(f),-14,4.3),0,6.9),f=(lambda f:(rx(f)+14,0,4.3),90,6.9)),os.environ.get('OUT','/tmp/wv')); print('t',(time.time()-t)/len(fr)/2)
