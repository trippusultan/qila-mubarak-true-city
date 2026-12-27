"""tc_stock.py : takes the fort's materials and a few finished shapes out of the present model, into an otherwise empty file for tests.

    blender -b --factory-startup -P tc_stock.py -- <new stock.blend>

It reads "Qila Mubarak - Covered Bazaar.blend" and never writes to it.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(os.path.dirname(HERE), 'Qila Mubarak - Covered Bazaar.blend')
SHAPES = ('QM3 SM_Merlon master', 'QM3 SM_Trellis | pierced octagons master', 'QM3 SM_Pierced screen master')


def bring():
    """Materials, tree crowns and carved masters into the open file. Returns the hidden collection that keeps them."""
    with bpy.data.libraries.load(SOURCE, link=False) as (src, dst):
        dst.materials = [m for m in src.materials if m.startswith(('MAT_', 'QM2', 'QM3'))]
        dst.meshes = [m for m in src.meshes if m.startswith(SHAPES)]
        dst.objects = [o for o in src.objects if o.startswith('QM3 Tree Crown')]
    store = bpy.data.collections.new('Stock')
    bpy.context.scene.collection.children.link(store)
    store.hide_render = store.hide_viewport = True
    for o in dst.objects:
        store.objects.link(o)
    return store


if __name__ == '__main__':
    out = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
    assert os.path.normcase(out) != os.path.normcase(SOURCE) and not os.path.exists(out), 'choose a new file name'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bring()
    for block in (*bpy.data.materials, *bpy.data.meshes):
        block.use_fake_user = True
    print('STOCK', len(bpy.data.materials), 'materials', [m.name for m in bpy.data.meshes][:12], [o.name for o in bpy.data.objects])
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
