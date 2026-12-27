"""shoot.py : renders the cameras of the finished file.

    blender -b "<the city>.blend" --factory-startup -P shoot.py -- <out folder> [numbers ...] [size=1920] [samples=160] [layer="Without suppositions"]

Every camera keeps its own exposure and picture shape as properties. Nothing is saved to the .blend.
"""
import os
import sys
import time

import bpy

args = sys.argv[sys.argv.index('--') + 1:]
opts = dict(a.split('=', 1) for a in args if '=' in a)
out, *numbers = [a for a in args if '=' not in a]
s, r = bpy.context.scene, bpy.context.scene.render
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):            # the first kind of graphics card there is
    if opts.get('device', '').upper() == 'CPU':
        break
    try:
        prefs.compute_device_type = kind
    except TypeError:
        continue
    prefs.refresh_devices()
    if any(d.type == kind for d in prefs.devices):
        for d in prefs.devices:
            d.use = d.type == kind
        break
wide = int(opts.get('size', 1920))
if opts.get('device', '').upper() == 'CPU':
    s.cycles.device = 'CPU'
    r.compositor_device = 'CPU'
if opts.get('preview') == '1':
    r.use_compositing = False
    for ob in s.objects:
        if 'haze' in ob.name.casefold():
            ob.hide_render = True
s.cycles.samples = int(opts.get('samples', s.cycles.samples))
if 'layer' in opts:
    for v in s.view_layers:
        v.use = v.name == opts['layer']
markers = [(m, m.camera) for m in s.timeline_markers]
for m, _camera in markers:
    m.camera = None                                                 # else the marker's camera is taken at render time
r.image_settings.file_format, r.image_settings.quality = 'JPEG', 93
os.makedirs(out, exist_ok=True)
for n, (_marker, cam) in enumerate(markers, 1):
    if cam is None or numbers and str(n) not in numbers:
        continue
    s.camera, s.view_settings.exposure = cam, cam['exposure']
    r.resolution_x, r.resolution_y, r.resolution_percentage = wide, round(wide / cam['shape'] / 2) * 2, 100
    name = cam.name.removeprefix('QM6 ').split('.')[0]
    r.filepath = os.path.join(os.path.abspath(out), name + '.jpg')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'PICTURE {name}: {time.time() - t:.0f} s', flush=True)
