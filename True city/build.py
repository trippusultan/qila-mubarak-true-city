"""build.py : builds the fort of about 1670 at its true plan and levels, in a file of its own.

    blender -b --factory-startup -P build.py -- "<new file>.blend" [only=tc_bazaar,tc_walls]

Reads "Qila Mubarak - Covered Bazaar.blend" for materials and finished buildings and never writes to it. Every run starts from nothing, so
all changes belong in the tc_ files and not in the result. There are no human figures in it.

Each object carries two properties: part (code of the building in "City research/Parts table.csv") and certainty (measured, recorded, likely,
supposition). What is only supposition sits in collections of its own, and the view layer "Without suppositions" leaves them out.
"""
import importlib
import math
import os
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tc_stock                                                     # noqa: E402
import tc_shots                                                     # noqa: E402

PACKAGES = 'reuse walls courts gardens quarters audience palaces bazaar outside'.split()
KEEP_WHOLE = ('Ground',)                                            # never split: the ground may have no holes


def light(b, T):
    """The low evening sun, sky and dust of the present model. The mist lies on the river, which is nearer and higher now."""
    P2 = T._library('phase2_light_atmosphere.py')
    with bpy.data.libraries.load(tc_stock.SOURCE, link=False) as (_src, dst):
        dst.worlds, dst.objects = ['QM2 Golden hour'], ['QM2 Golden hour sun', 'QM2 Dust haze']
    b.scene.world = dst.worlds[0]
    col = b.col('Light and air')
    for ob in dst.objects:
        col.objects.link(ob)
        if ob.type == 'MESH':                                       # the haze reaches as far as the plain
            for v in ob.data.vertices:
                v.co.x, v.co.y = math.copysign(9500, v.co.x), math.copysign(9500, v.co.y)

    def wisps(g, k):
        p = g.node('NewGeometry').outputs['Position']
        _x, _y, h = g.split(p)
        n = g.noise(g.vec('MULTIPLY', p, (1, .45, 3.)), .021, 2., .5)
        return g.ease(n, .36, .72) * g.ease(h, -2., -9.) * k
    P2['box'](col, 'River haze', (486, -900, -14), (1150, 1000, -1.5), P2['air']('River haze', .0015 * P2['RIVER_HAZE'], (.97, .93, .87), .70, wisps))
    lamps = P2['Lamps'](b.scene, b.col('Light and air/Lamps'))
    for name, x, y, z, size in tc_shots.LAMPS:
        lamps.stand(name, x, y, z, roofed=True, size=size, turn=(x * 7 + y) % .6)
    print(f'lamps: {lamps.count} new ones placed; no room for {lamps.missed}')


def cameras(b, T):
    P4 = T._library('phase4_cameras_render_export.py')
    P4.update(PREFIX=T.PREFIX, SHOTS=tc_shots.SHOTS, stands=lambda scene, shot: True)
    made = P4['make_cameras'](b.scene, b.col('Cameras'))
    for n, ob in made.items():
        ob.data.clip_end = 16000
        ob['exposure'], ob['shape'] = tc_shots.EXPOSURE + tc_shots.SHOTS[n - 1]['ev'], tc_shots.SHOTS[n - 1]['shape']
        b.scene.timeline_markers.new(tc_shots.SHOTS[n - 1]['name'], frame=n).camera = ob
    s = b.scene
    s.frame_start, s.frame_end = 1, len(made)
    P4['put'](s, P4['quality']())
    P4['put'](s, {'cycles.max_bounces': 6, 'cycles.diffuse_bounces': 3, 'cycles.glossy_bounces': 3, 'cycles.transmission_bounces': 6, 'cycles.volume_bounces': 0,
                  'cycles.transparent_max_bounces': 24, 'cycles.sample_clamp_indirect': 6., 'cycles.use_light_tree': True, 'render.compositor_device': 'GPU',
                  'view_settings.view_transform': 'AgX', 'view_settings.look': 'AgX - Medium High Contrast', 'view_settings.exposure': tc_shots.EXPOSURE,
                  'render.resolution_x': 1920, 'render.resolution_y': 1080, 'camera': made[1], 'unit_settings.system': 'METRIC'})
    s.compositing_node_group = P4['make_bloom']()


def set_suppositions_apart(b):
    """Moves every supposed piece one collection down, so that all of them can be switched off."""
    apart = []
    for name, col in list(b.cols.items()):
        if name.split('/')[0] in (*KEEP_WHOLE, 'Light and air', 'Cameras'):
            continue
        guess = [o for o in col.objects if o.get('certainty') == 'supposition']
        if guess:
            sub = bpy.data.collections.new(col.name.split('.')[0] + ' (supposition)')
            col.children.link(sub)
            apart.append(sub)
            for ob in guess:
                col.objects.unlink(ob)
                sub.objects.link(ob)
    layer = b.scene.view_layers.new('Without suppositions')
    layer.use = False                                               # it costs nothing until someone renders it

    def walk(node):
        node.exclude = node.exclude or node.collection in apart
        for child in node.children:
            walk(child)
    walk(layer.layer_collection)
    return len(apart)


def plain_paths():
    """The file goes to other people: no folder of the computer it was built on stays in it. The pictures are packed."""
    for image in [i for i in bpy.data.images if i.packed_file]:
        image.filepath = '//assets/' + bpy.path.basename(image.filepath)
        for packed in image.packed_files:
            packed.filepath = image.filepath
    for space in [sp for screen in bpy.data.screens for area in screen.areas for sp in area.spaces]:
        if space.type == 'FILE_BROWSER' and space.params:
            space.params.directory = b'/' * 500                     # the field keeps what stood behind a shorter text
            space.params.directory = b'//'


def main():
    out, *rest = sys.argv[sys.argv.index('--') + 1:]
    out = os.path.abspath(out)
    only = next((a[5:].split(',') for a in rest if a.startswith('only=')), None)
    if os.path.exists(out):                                         # only a file that this script made may be replaced
        with bpy.data.libraries.load(out) as (src, _dst):
            assert 'QM6 True city' in src.collections, out + ' was not made by this script'
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.name = 'Qila Mubarak, Shahjahanabad, about 1670'
    store = tc_stock.bring()
    import tc_base as T                                             # after the empty file is there
    import tc_ground
    b, zones = T.Builder(s), []
    for name in PACKAGES:
        name = 'tc_' + name
        if only and name not in only:
            continue
        t, n = time.time(), len(b.root.all_objects)
        m = importlib.import_module(name)
        m.build(b)
        zones += getattr(m, 'ZONES', [])
        print(f'BUILT {name}: {len(b.root.all_objects) - n} objects in {time.time() - t:.0f} s', flush=True)
        if name == 'tc_outside' and (not only or 'tc_reuse' in only):
            m.cut_outwork(b)
    if only and 'tc_walls' not in only:
        zones.append(tc_ground.zone('test floor', [(-900, -900), (1400, -900), (1400, 1000), (-900, 1000)], -1, 'Loam', rank=-9))
    tc_ground.lay(b, zones)
    print('FINISHED', b.finish(), f'{time.time() - start:.0f} s', flush=True)
    from overlaps import part_overlaps
    print('faces in one plane set apart, round by round:', part_overlaps(s), f'{time.time() - start:.0f} s', flush=True)
    from repair_quarter import repair_bevel_spikes                  # last, for every change of a shape can set a bevel off
    repair_bevel_spikes(s)
    bpy.context.view_layer.update()
    light(b, T)
    cameras(b, T)
    print('suppositions in', set_suppositions_apart(b), 'collections of their own')
    s['Dating'] = 'Delhi, about 1670. Plan and levels from the surveys listed in City research/Report.md; what no source shows is improvised in the style of the time.'
    s['Certainty'] = 'Every object has the properties part and certainty (measured, recorded, likely, supposition).'
    for m in [m for m in bpy.data.materials if not m.users]:
        bpy.data.materials.remove(m)
    bpy.data.orphans_purge(do_recursive=True)
    people = [o.name for o in bpy.data.objects if 'ttendant' in o.name]
    assert not people, people[:5]
    missing = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
    assert not missing, f'pictures not packed: {missing}'
    shapes = {o.data for o in b.root.all_objects if o.type == 'MESH'}
    print(f'{len(b.root.all_objects)} objects, {len(shapes)} shapes, {sum(len(d.vertices) for d in shapes)} vertices stored')
    if os.path.normcase(out) == os.path.normcase(tc_stock.SOURCE):
        raise SystemExit('that is the present model')
    s.render.filepath = '//Renders/'
    plain_paths()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print(f'SAVED {out}, {os.path.getsize(out) / 1e6:.0f} MB, {time.time() - start:.0f} s')


main()
