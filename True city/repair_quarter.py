"""repair_quarter.py : keeps the bevels of a few shapes from running away.

Blender's rounded outer corners (arc and patch) shoot off to infinity where two bevelled edges are nearly parallel. Those shapes get
plain outer corners instead, and keep their rounded edges.
"""
import bpy

LIMIT = 10000.                                                      # metres; nothing in the scene comes near it


def runaways(scene):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    return [ob for ob in scene.objects if any(m.type == 'BEVEL' for m in ob.modifiers)
            and not all(abs(v) < LIMIT for corner in ob.evaluated_get(graph).bound_box for v in corner)]     # not < also catches nan


def repair_bevel_spikes(scene):
    found = runaways(scene)
    for ob in found:
        for m in ob.modifiers:
            if m.type == 'BEVEL':
                m.miter_outer = 'MITER_SHARP'
        print('plain outer corners:', ob.name, flush=True)
    left = [ob.name for ob in runaways(scene)]
    assert not left, f'bevels still run away: {left}'
    return len(found)
