"""Build Barry's Shop interior as a GLB, from code, in Blender (no downloaded assets).
usage: blender -b -P skits/blender/build_shop.py -- assets/blender/shop.glb

Coordinates below are written in the renderer's three.js space (Y up, stage at z=0, camera at +z) and converted
to Blender's Z-up on creation; the glTF exporter converts back. Layout matches scene.js buildSet("shop"):
back wall z=-7, counter 18 wide centred at z=-3.4 with its top at y=2.87, shelves at y 6.2/9.4/12.6.
"""
import math
import random
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
rng = random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection
_mats = {}


def mat(rgb, rough=0.6, emit=0.0, metal=0.0):
    k = (tuple(rgb), rough, emit, metal)
    if k not in _mats:
        m = bpy.data.materials.new(f"m{len(_mats)}")
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        c = [((v / 255) ** 2.2) for v in rgb] + [1]
        p.inputs["Base Color"].default_value = c
        p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
        if emit:
            p.inputs["Emission Color"].default_value = c
            p.inputs["Emission Strength"].default_value = emit
        _mats[k] = m
    return _mats[k]


def place(o, pos, rot_y=0.0):
    x, y, z = pos
    o.location = (x, -z, y)
    o.rotation_euler[2] = rot_y
    return o


def bevel(o, w=0.05, seg=2):
    m = o.modifiers.new("bev", "BEVEL")
    m.width, m.segments, m.limit_method = w, seg, "ANGLE"
    return o


def box(pos, size, rgb, rough=0.6, bev=0.05, emit=0.0, rot_y=0.0, metal=0.0):
    w, h, d = size
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.scale = (w, d, h)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat(rgb, rough, emit, metal))
    if bev:
        bevel(o, min(bev, w / 3, h / 3, d / 3))
    return place(o, pos, rot_y)


def cyl(pos, r, h, rgb, rough=0.4, verts=24, emit=0.0, r2=None, bev=0.03, metal=0.0):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h)
    o = bpy.context.active_object
    o.data.materials.append(mat(rgb, rough, emit, metal))
    if bev:
        bevel(o, min(bev, r / 3, h / 3))
    bpy.ops.object.shade_smooth()
    return place(o, pos)


def sphere(pos, r, rgb, rough=0.3, emit=0.0, ico=False, sy=1.0):
    if ico:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r)
        bpy.ops.object.shade_smooth()
    o = bpy.context.active_object
    o.scale[2] = sy
    o.data.materials.append(mat(rgb, rough, emit))
    return place(o, pos)


WOOD = [(176, 124, 78), (168, 116, 72), (186, 134, 86), (160, 110, 68), (192, 140, 92)]
DARK = [(120, 80, 48), (112, 74, 44), (128, 86, 52)]
GOODS = [(232, 64, 64), (60, 160, 232), (250, 200, 40), (120, 204, 80), (180, 100, 230), (255, 140, 60), (80, 220, 210)]

# ---------- floor: planks running left-right, staggered seams ----------
for i, z in enumerate([k * 1.0 - 8 for k in range(22)]):
    x0 = -24 + rng.uniform(0, 3)
    while x0 < 24:
        ln = rng.uniform(4, 8)
        box((x0 + ln / 2, -0.06, z + 0.5), (ln - 0.06, 0.12, 0.96), rng.choice(DARK + [(140, 96, 58)]), 0.75, 0.03)
        x0 += ln

# ---------- back wall: vertical planks, wainscot, trim, beams ----------
x = -24.0
while x < 24:
    w = rng.uniform(0.8, 1.2)
    box((x + w / 2, 11, -7.3), (w - 0.05, 22, 0.3), rng.choice(WOOD), 0.8, 0.03)
    x += w
box((0, 2.0, -7.0), (48, 4.0, 0.25), (110, 72, 42), 0.7, 0.04)            # wainscot
for px in range(-23, 24, 3):                                                 # wainscot panels
    box((px + 1.5, 2.0, -6.85), (2.4, 3.0, 0.08), (124, 82, 50), 0.7, 0.04)
box((0, 4.1, -6.85), (48, 0.35, 0.45), (92, 60, 36), 0.6, 0.06)            # chair rail
box((0, 0.2, -6.85), (48, 0.4, 0.4), (80, 52, 30), 0.6, 0.04)              # skirting
box((0, 19.4, -5.0), (48, 0.9, 0.9), (96, 62, 38), 0.7, 0.08)              # ceiling beam
for bx in (-13.5, 13.5):
    box((bx, 10, -6.6), (0.9, 20, 0.9), (96, 62, 38), 0.7, 0.08)           # posts
    box((bx, 18.6, -5.6), (0.6, 0.6, 2.2), (96, 62, 38), 0.7, 0.06)        # brace

# ---------- shelving units full of goods ----------
for s, sx in enumerate((-9, -3, 3, 9)):
    box((sx - 2.75, 10.2, -6.3), (0.3, 12.4, 1.6), (110, 72, 42), 0.6, 0.06)
    box((sx + 2.75, 10.2, -6.3), (0.3, 12.4, 1.6), (110, 72, 42), 0.6, 0.06)
    box((sx, 16.5, -6.3), (5.9, 0.4, 1.8), (100, 66, 40), 0.6, 0.06)       # crown
    for y in (6.2, 9.4, 12.6):
        box((sx, y, -6.2), (5.2, 0.3, 1.6), (130, 88, 54), 0.6, 0.05)
        box((sx, y - 0.05, -5.42), (5.2, 0.42, 0.08), (96, 62, 38), 0.6, 0.02)   # shelf lip
        k = -2.0
        while k < 2.0:
            kind = rng.choice(["potion", "potion", "jar", "crate", "books", "gem", "coins", "egg"])
            c = rng.choice(GOODS)
            px, top = sx + k + 0.4, y + 0.15
            if kind == "potion":
                cyl((px, top + 0.45, -6.1), 0.34, 0.9, c, 0.12, emit=0.35)
                cyl((px, top + 1.05, -6.1), 0.13, 0.35, (230, 240, 250), 0.1)
                cyl((px, top + 1.28, -6.1), 0.15, 0.14, (150, 100, 60), 0.7)
                k += 0.85
            elif kind == "jar":
                cyl((px, top + 0.4, -6.1), 0.36, 0.8, (210, 230, 240), 0.08)
                sphere((px, top + 0.35, -6.1), 0.24, c, 0.4, sy=0.9)
                cyl((px, top + 0.86, -6.1), 0.38, 0.14, c, 0.5)
                k += 0.9
            elif kind == "crate":
                box((px + 0.1, top + 0.45, -6.15), (1.0, 0.9, 0.9), (196, 150, 96), 0.8, 0.06)
                box((px + 0.1, top + 0.45, -5.69), (1.02, 0.18, 0.04), (150, 104, 62), 0.8, 0.0)
                k += 1.15
            elif kind == "books":
                bx = px - 0.2
                for _ in range(rng.randint(3, 5)):
                    bw, bh = rng.uniform(0.18, 0.28), rng.uniform(0.8, 1.15)
                    box((bx, top + bh / 2, -6.15), (bw, bh, 0.8), rng.choice(GOODS + [(80, 50, 40), (40, 60, 120)]), 0.7, 0.02)
                    bx += bw + 0.02
                k += (bx - px) + 0.45
            elif kind == "gem":
                sphere((px, top + 0.45, -6.1), 0.42, c, 0.15, emit=0.6, ico=True)
                k += 0.9
            elif kind == "coins":
                for n in range(rng.randint(2, 4)):
                    cyl((px - 0.25 + (n % 2) * 0.45, top + 0.07 + (n // 2) * 0.15, -6.1 + (n % 2) * 0.1), 0.24, 0.12,
                        (250, 200, 50), 0.25, metal=0.8)
                k += 0.9
            else:  # pet egg
                sphere((px, top + 0.5, -6.1), 0.38, c, 0.35, sy=1.3)
                sphere((px + 0.12, top + 0.62, -5.8), 0.08, (255, 255, 255), 0.3)
                k += 0.85

# ---------- counter: framed panels, thick top, kick plate ----------
box((0, 1.3, -3.4), (18, 2.6, 2.2), (150, 100, 60), 0.6, 0.08)
box((0, 0.18, -2.25), (18.1, 0.36, 0.12), (92, 60, 36), 0.6, 0.03)
for px in range(-8, 9, 2):
    if abs(px + 1.2) < 3.6:      # leave the sign area (scene.js decal at x=-1.2) flat
        continue
    box((px, 1.45, -2.27), (1.6, 1.7, 0.08), (170, 118, 74), 0.6, 0.04)
box((0, 2.72, -3.4), (18.6, 0.32, 2.6), (196, 142, 92), 0.45, 0.06)
# counter dressing: scale, candy jar, bell, little plant
cyl((-6.2, 3.1, -3.4), 0.5, 0.18, (200, 200, 210), 0.3, metal=0.7)
cyl((-6.2, 3.5, -3.4), 0.08, 0.7, (200, 200, 210), 0.3, metal=0.7)
cyl((-6.2, 3.88, -3.4), 0.55, 0.1, (200, 200, 210), 0.3, metal=0.7)
cyl((7.6, 3.4, -3.5), 0.42, 0.9, (220, 236, 245), 0.06)
for n in range(6):
    sphere((7.6 + rng.uniform(-0.2, 0.2), 3.1 + n * 0.12, -3.5 + rng.uniform(-0.2, 0.2)), 0.13, rng.choice(GOODS), 0.3)
cyl((3.3, 3.0, -3.0), 0.3, 0.1, (60, 60, 70), 0.4, metal=0.5)
sphere((3.3, 3.12, -3.0), 0.24, (250, 200, 60), 0.2, sy=0.8)
cyl((-8.3, 3.2, -3.6), 0.32, 0.55, (190, 90, 60), 0.7, r2=0.4)
for a in range(5):
    leaf = sphere((-8.3 + 0.25 * math.cos(a * 1.26), 3.75, -3.6 + 0.25 * math.sin(a * 1.26)), 0.28, (80, 170, 80), 0.6, sy=1.4)

# ---------- hanging lamps ----------
for lx in (-7.5, 0, 7.5):
    cyl((lx, 18.0, -3.0), 0.04, 2.6, (40, 40, 40), 0.5, verts=8, bev=0)
    cyl((lx, 16.5, -3.0), 0.25, 0.6, (60, 70, 60), 0.4, r2=1.1, verts=24)
    sphere((lx, 16.05, -3.0), 0.32, (255, 226, 160), 0.2, emit=8.0)

# ---------- floor props ----------
for bx, bz in ((-11.6, -2.0), (11.8, -1.6)):
    cyl((bx, 1.2, bz), 1.0, 2.4, (150, 98, 56), 0.7, verts=28)
    for by in (0.4, 2.0):
        cyl((bx, by, bz), 1.04, 0.16, (80, 80, 90), 0.4, verts=28, metal=0.6)
box((10.4, 0.8, -5.4), (1.8, 1.6, 1.6), (196, 150, 96), 0.8, 0.08)
box((10.6, 2.3, -5.5), (1.4, 1.4, 1.4), (186, 140, 88), 0.8, 0.08, rot_y=0.3)
cyl((-11.4, 0.9, -5.6), 0.7, 1.8, (200, 110, 70), 0.7, r2=0.9)
for a in range(7):
    sphere((-11.4 + 0.6 * math.cos(a * 0.9), 2.4 + 0.3 * math.sin(a * 2.1), -5.6 + 0.5 * math.sin(a * 0.9)), 0.55, (70, 160, 80), 0.6)
# rug in front of the counter
box((0, 0.03, 1.5), (12, 0.06, 5), (176, 52, 56), 0.9, 0.02)
box((0, 0.05, 1.5), (11, 0.06, 4), (222, 180, 90), 0.9, 0.02)
box((0, 0.07, 1.5), (10.4, 0.06, 3.4), (176, 52, 56), 0.9, 0.02)

# a framed "picture" and a wall clock up top for detail
box((-17.5, 12, -6.9), (4.2, 3.2, 0.2), (96, 62, 38), 0.6, 0.05)
box((-17.5, 12, -6.78), (3.6, 2.6, 0.06), (120, 190, 240), 0.5, 0.0)
cyl((17.5, 13, -6.9), 1.2, 0.2, (96, 62, 38), 0.5, verts=32)
place(bpy.context.active_object, (17.5, 13, -6.9))
bpy.context.active_object.rotation_euler[0] = math.pi / 2
cyl((17.5, 13, -6.75), 1.0, 0.1, (245, 240, 225), 0.5, verts=32)
bpy.context.active_object.rotation_euler[0] = math.pi / 2

# bake bevels and merge everything into one mesh (one draw call per material in three.js)
bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = [o for o in bpy.data.objects if o.type == "MESH"][0]
bpy.ops.object.convert(target="MESH")
bpy.ops.object.join()
bpy.context.active_object.name = "shop_blender"
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_yup=True)
print("BUILT", out, len(bpy.data.objects), "objects")
