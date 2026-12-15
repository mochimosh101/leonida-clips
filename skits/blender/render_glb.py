"""Render an exported skit frame (GLB + camera json from scene.js exportGLB) in Blender.
usage: blender -b -P skits/blender/render_glb.py -- frame.glb out.png [cycles|eevee] [samples]
Feasibility test for a path-traced look (soft GI, real sky light) vs the three.js renderer.
"""
import json, math, sys, time
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
glb, out = argv[0], argv[1]
engine = argv[2] if len(argv) > 2 else "cycles"
samples = int(argv[3]) if len(argv) > 3 else 48
meta = json.load(open(glb[:-4] + ".json"))

bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
bpy.ops.import_scene.gltf(filepath=glb)
sc = bpy.context.scene

def b(v):  # three.js Y-up -> Blender Z-up
    return Vector((v[0], -v[2], v[1]))

cam = meta["cam"]
cd = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cd); sc.collection.objects.link(co); sc.camera = co
cd.sensor_fit = "VERTICAL"; cd.angle_y = math.radians(cam["fov"])
co.location = b(cam["pos"])
# three camera looks down its local -Z; rebuild that direction from the quaternion
qx, qy, qz, qw = cam["quat"]
fwd = Vector((-(2 * (qx * qz + qw * qy)), -(2 * (qy * qz - qw * qx)), -(1 - 2 * (qx * qx + qy * qy))))
co.rotation_euler = b(fwd).to_track_quat("-Z", "Y").to_euler()

# sky + sun
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
nt = world.node_tree; bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"
sun_dir = b(meta["sun"]).normalized()
sky.sun_elevation = math.asin(max(0.2, sun_dir.z)); sky.sun_rotation = math.atan2(sun_dir.y, sun_dir.x) + math.pi / 2
sky.sun_intensity = 0.4
nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.35
sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 3.2; sd.angle = math.radians(6); sd.color = (1.0, 0.95, 0.88)
so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
so.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()

r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.filepath = out; r.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
if engine == "cycles":
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.use_adaptive_sampling = True
else:
    r.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
t1 = time.time()
bpy.ops.render.render(write_still=True)
print(f"BLENDER_TIMING engine={engine} samples={samples} import={t1 - t0:.1f}s render={time.time() - t1:.1f}s out={out}")
