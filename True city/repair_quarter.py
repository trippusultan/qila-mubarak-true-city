"""Prevent live bevel spikes on the joiners' workshop compound."""
import bpy


def trim_joiners(scene):
    target = next(obj for obj in scene.objects if obj.name == 'QM6 Quarter Joiners and turners walls')
    removed = 0
    for modifier in list(target.modifiers):
        if modifier.type == 'BEVEL':
            target.modifiers.remove(modifier)
            removed += 1
    bpy.context.view_layer.update()
    evaluated = target.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert all(max(abs(value) for value in corner) < 40 for corner in evaluated.bound_box)
    print('Joiners workshop: evaluated bounds restored to the drawn footprint', flush=True)
    return removed
