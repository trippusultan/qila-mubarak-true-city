"""Remove bevel modifiers whose evaluated vertices escape the site."""
import bpy
import math


def repair_bevel_spikes(scene):
    removed = 0
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    repaired = []
    for target in scene.objects:
        bevels = [modifier for modifier in target.modifiers if modifier.type == 'BEVEL']
        if not bevels:
            continue
        corners = target.evaluated_get(graph).bound_box
        if all(math.isfinite(value) and abs(value) < 10000 for corner in corners for value in corner):
            continue
        for modifier in bevels:
            target.modifiers.remove(modifier)
            removed += 1
        repaired.append(target)
        print(f'Removed unstable bevel from {target.name}', flush=True)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    for target in repaired:
        assert all(abs(value) < 10000 for corner in target.evaluated_get(graph).bound_box for value in corner)
    return removed
