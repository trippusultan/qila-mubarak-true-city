"""Check evaluated mesh bounds for spikes introduced by modifiers."""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repair_quarter import faulty                                   # noqa: E402

graph = bpy.context.evaluated_depsgraph_get()
bad = []
for obj in bpy.context.scene.objects:
    if obj.type != 'MESH' or not obj.visible_get():
        continue
    evaluated = obj.evaluated_get(graph)
    points = [evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box]
    maximum = max(abs(axis) for point in points for axis in point)
    if not math.isfinite(maximum) or maximum > 10000:
        bad.append((obj.name, maximum))
print(f'Evaluated extents above 10 km: {len(bad)}', bad[:30], flush=True)
astray = [ob.name for ob in faulty(bpy.context.scene)]
print(f'Bevels with stray corners: {len(astray)}', astray[:30], flush=True)
assert not bad and not astray
