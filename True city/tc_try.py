"""tc_try.py : builds one package on its own and renders its review views, so it can be judged before it joins the city.

    blender -b <stock.blend> --factory-startup -P tc_try.py -- <module> <out folder> [view ...] [size=960x540] [samples=24]

The module needs build(b), VIEWS = {name: (eye, target, lens in mm)} and may have ZONES (see tc_ground.py), which are cut into a
plain test floor at floor=-1.0. stock.blend holds the fort's materials (tc_stock.py).
"""
import importlib
import math
import os
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tc_base as T

args = sys.argv[sys.argv.index('--') + 1:]
opts = dict(a.split('=') for a in args if '=' in a)
module, out, *views = [a for a in args if '=' not in a]
s = bpy.context.scene
t = time.time()
b = T.Builder(s)
m = importlib.import_module(module)
m.build(b)
import tc_ground                                                    # noqa: E402
far = [(-900, -900), (1400, -900), (1400, 1000), (-900, 1000)]
tc_ground.lay(b, [tc_ground.zone('test floor', far, float(opts.get('floor', -1.0)), 'Loam', rank=-9), *getattr(m, 'ZONES', [])])
report = b.finish()
bpy.context.view_layer.update()
people = [o.name for o in bpy.data.objects if 'ttendant' in o.name]
assert not people, people[:3]
shapes = {o.data for o in b.root.all_objects if o.type == 'MESH'}
print(f'BUILT {module}: {len(b.root.all_objects)} objects, {len(shapes)} shapes, {sum(len(d.vertices) for d in shapes)} vertices stored, {time.time() - t:.0f} s', report)

sun = bpy.data.objects.new('Try sun', bpy.data.lights.new('Try sun', 'SUN'))
sun.data.energy, sun.data.angle, sun.data.color = 7., .01, (1., .86, .70)
az, el = math.radians(float(opts.get('bearing', 238))), math.radians(float(opts.get('height', 32)))
sun.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler()
s.collection.objects.link(sun)
s.world = s.world or bpy.data.worlds.new('Try sky')
s.world.use_nodes = True
bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value, bg.inputs[1].default_value = (.42, .58, .86, 1), .75
r = s.render
r.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == 'OPTIX'
s.cycles.device, s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 'GPU', int(opts.get('samples', 24)), True, 4
s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', -.45
w, h = opts.get('size', '960x540').split('x')
r.resolution_x, r.resolution_y, r.image_settings.file_format, r.image_settings.quality = int(w), int(h), 'JPEG', 90
os.makedirs(out, exist_ok=True)
for name, (eye, target, lens) in m.VIEWS.items():
    if views and name not in views:
        continue
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    s.collection.objects.link(cam)
    cam.location, cam.data.lens, cam.data.clip_end = eye, lens, 16000
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    s.camera, r.filepath = cam, os.path.join(out, name + '.jpg')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'VIEW {name}: {time.time() - t:.0f} s')
