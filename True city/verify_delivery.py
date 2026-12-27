"""Verify the packed True City scene can be delivered independently."""
from collections import Counter
import json
import sys

import bpy

scene = bpy.context.scene
root = bpy.data.collections['QM6 True city']
objects = list(root.all_objects)
model_objects = [obj for obj in objects if obj.type == 'MESH']
cameras = [marker.camera for marker in scene.timeline_markers if marker.camera]
images = [image for image in bpy.data.images if image.source == 'FILE']
missing = [image.name for image in images if not image.packed_file]
figures = [obj.name for obj in bpy.data.objects if 'attendant' in obj.name.casefold()]
assert not missing, missing
assert not figures, figures
assert scene.camera in cameras and len(cameras) >= 20
assert 'Without suppositions' in scene.view_layers
assert scene.render.engine == 'CYCLES'
assert all(obj.data.vertices for obj in model_objects)
result = {
    'mesh_objects': len(model_objects),
    'shared_meshes': len({obj.data for obj in model_objects}),
    'survey_parts': len({obj['part'] for obj in model_objects if obj.get('part')}),
    'certainty': dict(Counter(obj.get('certainty', 'untagged') for obj in model_objects)),
    'cameras': len(cameras),
    'packed_file_images': len(images),
    'human_figures': len(figures),
}
print(result, flush=True)
with open(sys.argv[sys.argv.index('--') + 1], 'w', encoding='utf8') as output:
    json.dump(result, output, indent=2)
