"""Barry's profile portrait: the new Studio Barry (green bowler, handlebar moustache, apron, "!" marker), path traced in Blender.
usage: python barry_studio.py out.png [size] [samples]   (transparent PNG; compose.py adds the background)"""
import bpy, math, sys
from mathutils import Vector
OUT = sys.argv[1]; SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 1200; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 160
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
R = math.radians

def lin(c): return tuple(((v/255)/12.92 if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4) for v in c) + (1,)
def mat(name, c, rough=.45, sss=0, emit=0, metal=0, coat=0, bump=0, scale=40, stretch=(1,1,1)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = lin(c); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (.25,.1,.05); I["Subsurface Scale"].default_value = .3
    if emit: I["Emission Color"].default_value = lin(c); I["Emission Strength"].default_value = emit
    if coat: I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .15
    if bump:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .05
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"])
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], I["Normal"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs[6].default_value = lin([v*.78 for v in c]); mx.inputs[7].default_value = lin([min(255, v*1.18) for v in c])
        nt.links.new(n.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], I["Base Color"])
    return m

SKIN = mat("skin", (250,192,140), .42, sss=.25, coat=.15)
HAIR = mat("hair", (122,70,34), .4, bump=.22, scale=5, stretch=(9,1.2,9), coat=0)
GREY = mat("grey", (176,172,172), .45, bump=.5, scale=5, stretch=(1,9,1.5))
SHIRT = mat("shirt", (246,248,253), .6)
APRON = mat("apron", (24,112,240), .7, bump=.15, scale=70)
APRON2 = mat("apron2", (14,84,200), .7)
RED = mat("red", (232,36,48), .5, coat=.3)
INK = mat("ink", (22,18,24), .25, coat=.6)
WHITE = mat("white", (255,255,255), .2, coat=.8)
IRIS = mat("iris", (104,58,24), .2, coat=1)
PUP = mat("pup", (12,8,12), .15, coat=1)
SPARK = mat("spark", (255,255,255), .3, emit=2.2)
MOUTH = mat("mouth", (92,14,30), .6)
TONGUE = mat("tongue", (240,84,104), .4, coat=.4)
TEETH = mat("teeth", (255,255,252), .2, coat=.7)
BLUSH = mat("blush", (250,140,112), .6)
GOLD = mat("gold", (255,186,20), .22, metal=.75, emit=.12)
GOLD2 = mat("gold2", (255,214,70), .25, metal=.6, emit=.25)

def link(o, parent, m):
    sc.collection.objects.link(o); o.parent = parent
    if m: o.data.materials.append(m)
    return o
def empty(loc, rot=(0,0,0), parent=None):
    o = bpy.data.objects.new("e", None); o.location = loc; o.rotation_euler = [R(a) for a in rot]; sc.collection.objects.link(o); o.parent = parent; return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def box(p, loc, dim, m, r=.1, rot=(0,0,0), seg=6):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object
    o.data.transform(__import__("mathutils").Matrix.Diagonal((*dim,1)))
    o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.parent = p; o.data.materials.append(m)
    b = o.modifiers.new("b", "BEVEL"); b.width = min(r, min(dim)/2.05); b.segments = seg; b.limit_method = "NONE"; b.harden_normals = True
    smooth(o); return o
def ball(p, loc, dim, m, rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.5); o = bpy.context.object
    o.scale = dim; o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.parent = p; o.data.materials.append(m); smooth(o); return o
def shape(p, pts, loc, m, depth=.03, bevel=.015, rot=(0,0,0), res=24):
    """Filled outline in the face plane (x right, y up). pts: (x, y, 'v'|'s'): v = corner, s = smooth."""
    cu = bpy.data.curves.new("s", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 4; cu.resolution_u = res
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1); sp.use_cyclic_u = True
    for b, (x, y, k) in zip(sp.bezier_points, pts):
        b.co = (x, y, 0); t = "VECTOR" if k == "v" else "AUTO"; b.handle_left_type = b.handle_right_type = t
    o = bpy.data.objects.new("s", cu); link(o, p, m); o.location = loc; o.rotation_euler = (R(90)+R(rot[0]), R(rot[1]), R(rot[2])); return o
def ring(p, loc, w, h, r, thick, m):
    cu = bpy.data.curves.new("r", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = thick; cu.bevel_resolution = 6
    sp = cu.splines.new("POLY"); pts = []
    for cx, cy, a0 in [(w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)]:
        for i in range(13):
            a = R(a0 + i*7.5); pts.append((cx+r*math.cos(a), 0, cy+r*math.sin(a)))
    sp.points.add(len(pts)-1); sp.use_cyclic_u = True
    for q, c in zip(sp.points, pts): q.co = (*c, 1)
    sp.use_smooth = True
    o = bpy.data.objects.new("r", cu); link(o, p, m); o.location = loc; return o


GREEN = mat("green", (22,190,92), .45, coat=.35)
BAND = mat("band", (255,214,24), .4, coat=.4)
APR = mat("apr", (18,168,80), .75, bump=.25, scale=45)
APR2 = mat("apr2", (12,138,64), .75, bump=.2, scale=45)
EYE = mat("eye", (16,12,20), .12, coat=1)
MARK = mat("mark", (255,214,0), .3, emit=.45, coat=.5)
def cyl(p, loc, r, h, m, bev=.05, rot=(0,0,0), sx=1, sy=1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=r, depth=h); o = bpy.context.object
    o.scale = (sx,sy,1); o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.parent = p; o.data.materials.append(m)
    b = o.modifiers.new("b","BEVEL"); b.width = bev; b.segments = 8; b.harden_normals = True; b.limit_method = "ANGLE"; smooth(o); return o
root = empty((0,0,0))
head = empty((0,0,0), (3,-8,14), root)
box(head, (0,0,0), (2.0,1.9,1.96), SKIN, .5, seg=16)
F = -.95
# hair: blocky sides and back under the hat
box(head, (0,.42,.32), (2.16,1.3,1.1), HAIR, .16)
for s in (-1,1):
    box(head, (s*1.0,-.12,.36), (.24,.95,.8), HAIR, .09)
    box(head, (s*1.0,-.3,.0), (.22,.42,.5), HAIR, .08)
# bowler, pushed back so the face stays open
hat = empty((0,.06,.8), (-9,3,0), head)
cyl(hat, (0,0,0), 1.42, .13, GREEN, .06, sy=.98)
cyl(hat, (0,0,.52), 1.04, 1.06, GREEN, .42)
cyl(hat, (0,0,.23), 1.075, .3, BAND, .04)
# eyes: big glossy ovals, one brow cocked
EX, EZ = .4, .12
for s in (-1,1):
    ball(head, (s*EX,F-.0,EZ), (.43,.2,.62), EYE)
    ball(head, (s*EX-.07,F-.09,EZ+.15), (.17,.06,.19), SPARK)
    ball(head, (s*EX+.08,F-.095,EZ-.14), (.085,.04,.09), SPARK)
box(head, (-EX-.05,F-.03,EZ+.46), (.52,.16,.14), HAIR, .06, (0,7,0))
box(head, (EX+.05,F-.03,EZ+.55), (.52,.16,.14), HAIR, .06, (0,-9,0))
MZ = -.5
def grin(k, dy): return [(-.5*k,.12*k+dy,"v"),(0,.05*k+dy,"s"),(.5*k,.12*k+dy,"v"),(.34*k,-.22*k+dy,"s"),(0,-.35*k+dy,"s"),(-.34*k,-.22*k+dy,"s")]
shape(head, grin(1.09,.012), (0,F+.0,MZ), INK, .03, .015)
shape(head, grin(1,0), (0,F-.025,MZ), MOUTH, .03, .008)
shape(head, [(-.23,-.265,"s"),(-.13,-.165,"s"),(0,-.185,"s"),(.13,-.165,"s"),(.23,-.265,"s"),(0,-.332,"s")], (0,F-.045,MZ), TONGUE, .03, .012)
shape(head, [(-.45,.1,"v"),(0,.04,"s"),(.45,.1,"v"),(.38,-.05,"s"),(0,-.11,"s"),(-.38,-.05,"s")], (0,F-.05,MZ), TEETH, .03, .012)
# handlebar moustache: a tapered tube curling up at the ends
def tube(p, pts, loc, m):
    cu = bpy.data.curves.new("m","CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .15; cu.bevel_resolution = 10; cu.resolution_u = 24; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
    for b,(x,y,z,r) in zip(sp.bezier_points, pts): b.co=(x,y,z); b.radius=r; b.handle_left_type=b.handle_right_type="AUTO"
    o = bpy.data.objects.new("m",cu); link(o,p,m); o.location = loc
for s in (-1,1):
    tube(head, [(s*x,y,z,r) for x,y,z,r in [(-.02,0,.02,.95),(.24,0,.02,1.2),(.52,.02,-.07,1.0),(.78,.05,.02,.75),(.9,.06,.2,.55),(.8,.05,.32,.4),(.7,.04,.25,.25)]], (0,F-.13,MZ+.21), HAIR)
ball(head, (0,F-.12,-.12), (.26,.28,.2), SKIN)
for s in (-1,1): ball(head, (s*.72,F+.04,-.2), (.26,.1,.16), BLUSH)

FONT = "/home/claude/leonida-clips/font.ttf"
import glob
FONT = next(iter(glob.glob("/usr/share/fonts/**/*Bold.ttf", recursive=True)), "")
def text(p, s, loc, size, m, ext=.03):
    cu = bpy.data.curves.new("t","FONT"); cu.body = s; cu.size = size; cu.extrude = ext; cu.bevel_depth = 0; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if FONT: cu.font = bpy.data.fonts.load(FONT)
    o = bpy.data.objects.new("t",cu); link(o,p,m); o.location = loc; o.rotation_euler = (R(90),0,0); return o
# ---- blocky body, white shirt, green apron, BARRY badge ----
body = empty((0,.1,-.98), (0,0,6), root); body.scale = (.8,.8,.8)
box(body, (0,0,-1.2), (2.7,1.4,2.4), SHIRT, .14)
box(body, (0,-.74,-1.75), (2.0,.14,2.0), APR, .05)
for s in (-1,1): box(body, (s*.78,-.74,-.4), (.34,.12,.95), APR2, .04)
box(body, (.32,-.85,-1.12), (1.15,.08,.44), BAND, .04); text(body, "BARRY", (.32,-.9,-1.125), .33, INK, .01)
box(body, (1.98,.05,-1.15), (1.15,1.2,2.2), SHIRT, .14, (0,-5,0))
# raised arm, thumbs up
arm = empty((-1.52,-.25,-.36), (0,0,0), body)
box(arm, (-.15,0,-.45), (1.1,1.15,1.2), SHIRT, .14, (0,12,0))
fo = empty((-.42,-.45,-.55), (-10,-10,0), arm)
box(fo, (0,-.1,.3), (1.02,1.02,1.2), SHIRT, .14)
box(fo, (0,-.1,.92), (1.1,1.1,.22), SHIRT, .07)
box(fo, (0,-.1,1.42), (1.06,.98,.8), SKIN, .2)
for k in range(3): box(fo, (.36,-.52,1.19+k*.23), (.7,.34,.235), SKIN, .1)
box(fo, (-.1,-.16,2.06), (.4,.44,.8), SKIN, .17, (0,-8,0))
# the "!" quest marker
mk = empty((1.26,-.2,1.33), (0,16,-12), root); mk.scale = (.8,.8,.74)
cu = bpy.data.curves.new("x","CURVE")
me = bpy.data.meshes.new("bang"); V=[]; 
for y in (-.17,.17):
    for x,z in ((-.21,.98),(.21,.98),(.13,.1),(-.13,.1)): V.append((x*1.15,y,z))
me.from_pydata(V, [], [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]); o = bpy.data.objects.new("bang",me); link(o,mk,MARK)
b = o.modifiers.new("b","BEVEL"); b.width=.07; b.segments=6
box(mk, (0,0,-.2), (.36,.34,.34), MARK, .1)

# ---- light ----
def area(loc, tgt, size, power, col):
    l = bpy.data.lights.new("a","AREA"); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new("a",l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
area((-3.5,-6,4.5),(0,0,0),3.5,520,(1,.95,.88))
area((5,-4.5,.5),(0,0,0),4,170,(.8,.88,1))
area((4.2,3.5,3.2),(0,0,.2),2,900,(1,.72,.3))
area((-4.5,3.5,2.5),(0,0,.2),2,420,(.6,.85,1))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75,.82,1,1); w.node_tree.nodes["Background"].inputs[1].default_value = .45

cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera = co
cam.lens = 62.5; co.location = (0,-9.2,-.75); tgt = Vector((-.1,0,.17))
co.rotation_euler = (tgt-co.location).to_track_quat("-Z","Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = SIZE; sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
