"""Qila Mubarak, phase 4: composed cameras, measured render settings, and a portable model for other programs.

Run it from Blender's Text Editor (Alt+P) with the fort file open, or headless:
    blender -b "Qila Mubarak - Pavilions.blend" -P phase4_cameras_render_export.py
To render every picture from the original file in one go, with all four phases and without saving anything:
    blender -b "Qila Mubarak - Pavilions.blend" -P phase1_stone_water_bevel.py -P phase2_light_atmosphere.py ^
        -P phase3_garden_water_carving.py -P phase4_cameras_render_export.py -- RENDER
Numbers after RENDER pick pictures (-- RENDER 1 8). -- EXPORT writes the model. Both also work through MODE below.

What each mode does
  APPLY      Adds the cameras in a collection of their own, sets one of them up (SHOT), and sets the render settings.
             Your own cameras, markers and animation are not touched. Every run makes the new cameras afresh: change a
             picture in SHOTS below, or duplicate a camera you adjusted by hand.
  RENDER     APPLY, then renders the pictures one after another next to the .blend, in OUTPUT.
  EXPORT     Bakes the stone, plaster, soil and water to ordinary textures and writes one .glb. Changes nothing else.
             Do it with phases 1 to 3 applied, their stone and carving are what it takes along.
  REVERT     Removes the cameras and puts back every setting that is still as this script left it.

It never saves the file, moves an existing object or edits an existing collection.
Written for Blender 5.x and tested on 5.3.1. World axes: metres, +X east to the river, +Y north along the palace, +Z up.
"""
import json
import math
import os
import re
import struct
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

MODE = 'APPLY'             # 'APPLY', 'RENDER', 'EXPORT' or 'REVERT'
SHOT = 8                   # the picture APPLY sets up, numbered as in SHOTS; 0 leaves your camera, frame and size alone
PICTURES = ()              # numbers RENDER should do; empty means all of them
OUTPUT = '//Phase 4 renders/'
SIZE = 3840                # pixels along the long side
FORMAT = 'PNG'             # 'PNG', 'JPEG', or 'EXR' (unclipped light values, for grading in another program)

# Render settings, chosen by timing test pictures of this fort against slow reference renders.
SAMPLES = 160              # limit per pixel, for the dim halls. 256 is a little cleaner and takes half as long again
NOISE = .03                # a pixel is done at this noise. .01 with 96 samples took as long and left the halls noisier
BLOOM = .5                 # glow of the sun, flames and gilding in the lens; 0 switches it off
# Blender renders on the processor until a graphics card is ticked in Preferences > System. That choice belongs to the
# whole program, so in the window this script only says when it is missing. True ticks it for you.
SWITCH_ON_GPU = False

EXPORT_TO = '//Export/Qila Mubarak.glb'
TEXTURE = 2048             # pixels of the large stone and ground textures; smaller surfaces get a half or a quarter
CARVED_LIMIT = 10000       # phase 3 carving finer than this many triangles a piece is exported as the original piece instead

TAG = 'QM4'
PREFIX = TAG + ' '         # every datablock this script makes starts with this
KEEP = 'qm4_before'        # scene property that remembers the original settings

# eye and aim in metres, mm on a 36 mm wide sensor, shape = width / height, ev = exposure steps on top of the scene's
# own, frame = moment of the scene's animation (people, boats, birds). Views stay level and shift the lens, as an
# architectural photographer would, so walls stand upright; only the views from the air look down.
# proof is a point on the building. If something else is there, this file has another layout and the shot is skipped.
SHOTS = [
    dict(name='Across the Yamuna', eye=(690, 160, -14.6), aim=(488, 90, 8), mm=45, shape=2.2, ev=-1.1, frame=700, f=8,
         proof=(504.5, 95.7, -2.7)),
    dict(name='Audience courts from the air', eye=(150, -180, 64), aim=(425, 80, 0), mm=30, shape=2.2, ev=0, frame=1296, f=8,
         proof=(249.7, 3.7, 2.2), level=False),
    dict(name='Lahori Darwaza', eye=(-72, 74, -1.9), aim=(-12, 6, 14.5), mm=30, shape=16 / 9, ev=0, frame=1296, f=8,
         proof=(-34.1, 31, 8.5)),
    dict(name='Chhatta Chowk, the covered bazaar', eye=(46, 0, 1.65), aim=(90, 0, 5.2), mm=30, shape=16 / 9, ev=0.7, frame=300, f=5.6,
         proof=(248.4, -9.1, 8.8), focus=16),
    dict(name='Wall walk', eye=(1.2, -80, 18.9), aim=(-2.4, -40, 18.9), mm=38, shape=16 / 9, ev=0.2, frame=1296, f=8,
         proof=(-3.7, -25.3, 18.9)),
    dict(name='Diwan-i-Am from the court', eye=(334, -24, 1.65), aim=(378, 1, 5.6), mm=28, shape=16 / 9, ev=0, frame=700, f=8,
         proof=(381.7, 3.1, 5.9)),
    dict(name='Diwan-i-Am, the pillared hall', eye=(372.2, 24, 1.7), aim=(378, -16, 6.2), mm=30, shape=16 / 9, ev=0.35, frame=1296, f=5.6,
         proof=(375.2, 3.4, 1.8)),
    dict(name='Rang Mahal, the lotus basin', eye=(476.6, 0, 2.4), aim=(494, 0, 3.1), mm=25, shape=16 / 9, ev=0.15, frame=1296, f=5.6,
         proof=(487.7, 0, 1.8), focus=9),
    dict(name='Palaces from the air', eye=(395, -125, 48), aim=(490, 115, 0), mm=35, shape=16 / 9, ev=0, frame=1296, f=8,
         proof=(479.1, -24.5, 0.9), level=False),
    dict(name='Diwan-i-Khas', eye=(455, 54, 1.65), aim=(488, 84, 5.4), mm=30, shape=16 / 9, ev=0, frame=1296, f=8,
         proof=(477.8, 74.8, 4.2)),
    dict(name='Diwan-i-Khas, along the canal', eye=(488, 94.2, 2.6), aim=(488.2, 78, 3.9), mm=26, shape=16 / 9, ev=0.3, frame=1296, f=5.6,
         proof=(488.5, 54.8, 5.8), focus=9),
    dict(name='Moti Masjid', eye=(469, 129, 11.4), aim=(441, 129, 7), mm=34, shape=16 / 9, ev=0.15, frame=1296, f=8,
         proof=(445.9, 129, 9)),
    dict(name='Garden canal', eye=(401.2, 227, 1.4), aim=(392.5, 229.4, 0.75), mm=30, shape=16 / 9, ev=0.2, frame=1296, f=5.6,
         proof=(216.3, 228.2, 4.6), focus=6),
    dict(name='Sawan pavilion, candles behind the water', eye=(408, 276, 2), aim=(408, 294, 2.9), mm=30, shape=16 / 9, ev=0.3, frame=1296, f=5.6,
         proof=(408, 294.9, 2.9), focus=14),
    dict(name='Shah Burj', eye=(497, 262, 3), aim=(500, 320, 10), mm=40, shape=0.8, ev=0, frame=1296, f=8,
         proof=(497.2, 300.9, 7.7)),
]


# ---------------------------------------------------------------- settings that can be put back

def owner(scene, path):
    """'cycles.samples' -> (scene.cycles, 'samples')"""
    *way, name = path.split('.')
    for step in way:
        scene = getattr(scene, step)
    return scene, name


def put(scene, values, kept=None):
    """Change settings. With kept, note what was there and what is there now, so revert can tell them apart."""
    for path, value in values.items():
        try:
            o, name = owner(scene, path)
            old = getattr(o, name)              # missing in this Blender: skipped below
            if old == value:
                continue
            setattr(o, name, value)
        except (AttributeError, TypeError, ValueError) as err:
            print(f'{TAG}: {path} left as it is ({err})')
            continue
        if kept is not None:
            if path not in kept['before']:
                kept['before'][path] = '' if old is None else old
            kept['after'][path] = getattr(o, name)


def put_back(scene, kept):
    """Restore what this script set. A value someone changed since is theirs and stays."""
    stays, cameras = [], list(kept['own'].values())
    for path in reversed(list(kept['before'].keys())):
        o, name = owner(scene, path)
        now, mine, old = getattr(o, name), kept['after'].get(path), kept['before'][path]
        same = math.isclose(now, mine, rel_tol=1e-5) if isinstance(now, float) and mine is not None else now == mine
        if same or path == 'camera' and now in cameras:     # looking through another of these cameras is no change
            setattr(o, name, None if old == '' and not isinstance(now, str) else old)
        else:
            stays.append(path)
            if path == 'view_settings.exposure':            # keep the difference someone made, not this picture's own part
                setattr(o, name, old + now - mine)
    if stays:
        print(f'{TAG}: changed since, so left alone: {", ".join(stays)}')


# ---------------------------------------------------------------- cameras

def stands(scene, shot):
    """Is the building of this picture where the picture expects it?"""
    at, goal = Vector(shot['eye']), Vector(shot['proof'])
    graph, way = bpy.context.evaluated_depsgraph_get(), (goal - at).normalized()
    for _ in range(60):                         # people, leaves and the boxes that hold the haze may be in between
        hit, p, *_ = scene.ray_cast(graph, at, way)
        if not hit or (p - goal).length < 1.5 or (p - goal).dot(way) > 0:
            return hit and (p - goal).length < 1.5
        at = p + way * .01
    return False


def make_cameras(scene, col):
    """One camera per picture. Returns {number: camera}."""
    made = {}
    for number, shot in enumerate(SHOTS, 1):
        try:
            if not stands(scene, shot):
                print(f'{TAG}: picture {number} ({shot["name"]}) skipped, its building is hidden or not at that place in this file')
                continue
            name = f'{PREFIX}{number:02d} {shot["name"]}'
            data = bpy.data.cameras.new(name)
            data.lens, data.sensor_width, data.clip_start, data.clip_end = shot['mm'], 36, .05, 6000
            eye, way = Vector(shot['eye']), Vector(shot['aim']) - Vector(shot['eye'])
            data.dof.use_dof, data.dof.aperture_fstop, data.dof.focus_distance = True, shot['f'], shot.get('focus', way.length)
            if shot.get('level', True):         # the longer side of the picture is what the sensor width covers
                data.shift_y = way.z / way.xy.length * data.lens / 36
                way.z = 0
            ob = bpy.data.objects.new(name, data)
            ob.matrix_world = Matrix.LocRotScale(eye, way.to_track_quat('-Z', 'Y'), None)
            col.objects.link(ob)
            made[number] = ob
        except Exception as err:
            print(f'{TAG}: picture {number} skipped ({err})')
    return made


def view(number, camera, exposure):
    """The settings that belong to one picture."""
    shot = SHOTS[number - 1]
    wide, high = (SIZE, SIZE / shot['shape']) if shot['shape'] >= 1 else (SIZE * shot['shape'], SIZE)
    return {'camera': camera, 'frame_current': shot['frame'], 'view_settings.exposure': exposure + shot['ev'],
            'render.resolution_x': round(wide / 2) * 2, 'render.resolution_y': round(high / 2) * 2,
            'render.resolution_percentage': 100, 'render.pixel_aspect_x': 1., 'render.pixel_aspect_y': 1.}


# ---------------------------------------------------------------- render settings

def quality():
    return {'render.engine': 'CYCLES', 'cycles.device': 'GPU', 'cycles.samples': SAMPLES, 'cycles.use_adaptive_sampling': True,
            'cycles.adaptive_threshold': NOISE, 'cycles.use_denoising': True, 'cycles.denoising_use_gpu': True,
            'render.use_persistent_data': True}


def graphics_card(allowed):
    """The card Cycles will use, or None. Ticks one first if allowed and none is ticked."""
    try:
        cycles = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL') if allowed and cycles.compute_device_type == 'NONE' else ():
            try:
                cycles.compute_device_type = kind
            except TypeError:
                continue                        # not offered on this computer
            cycles.refresh_devices()
            found = [d for d in cycles.devices if d.type == kind]
            for d in found:
                d.use = True
            if found:
                break
            cycles.compute_device_type = 'NONE'
        kind = cycles.compute_device_type
        return next((d.name for d in cycles.devices if d.use and d.type == kind), None) if kind != 'NONE' else None
    except (KeyError, AttributeError, TypeError) as err:
        print(f'{TAG}: could not ask Blender about graphics cards ({err})')


def make_bloom():
    """Compositor group: the little light every real lens spreads around very bright things."""
    tree = bpy.data.node_groups.new(PREFIX + 'Lens glow', 'CompositorNodeTree')
    tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    layer, glare, out = (tree.nodes.new(k) for k in ('CompositorNodeRLayers', 'CompositorNodeGlare', 'NodeGroupOutput'))
    for key, value in {'Type': 'Bloom', 'Quality': 'High', 'Threshold': 4., 'Smoothness': .3, 'Clamp': True, 'Maximum': 60.,
                       'Strength': .5 * BLOOM, 'Size': .6}.items():
        glare.inputs[key].default_value = value
    layer.location, out.location = (-300, 0), (300, 0)
    tree.links.new(layer.outputs['Image'], glare.inputs['Image'])
    tree.links.new(glare.outputs['Image'], out.inputs[0])
    return tree


def render(scene, cameras, exposure):
    """Every picture in turn, each with its own moment, shape and exposure."""
    folder = bpy.path.abspath(OUTPUT)
    if not os.path.isabs(folder):
        raise RuntimeError('save the .blend first, the pictures go next to it')
    kind, depth, ending = {'PNG': ('PNG', '8', 'png'), 'JPEG': ('JPEG', '8', 'jpg'), 'EXR': ('OPEN_EXR', '16', 'exr')}[FORMAT]
    look = scene.render.image_settings
    before = {k: getattr(look, k) for k in ('media_type', 'file_format', 'color_mode', 'color_depth', 'quality') if hasattr(look, k)}
    path = scene.render.filepath
    seen = {k: getattr(*owner(scene, k)) for k in view(1, None, 0)}
    bound = [(m, m.camera) for m in scene.timeline_markers if m.camera]
    if missing := [n for n in PICTURES if n not in cameras]:
        print(f'{TAG}: there is no picture {", ".join(map(str, missing))} here, the numbers run from 1 to {len(SHOTS)}')
    try:
        for marker, _ in bound:                 # Blender would switch to a marker's camera when the render starts
            marker.camera = None
        for name, value in (('media_type', 'IMAGE'), ('file_format', kind), ('color_mode', 'RGB'), ('color_depth', depth), ('quality', 95)):
            if name in before:
                setattr(look, name, value)
        for number, camera in cameras.items():
            if PICTURES and number not in PICTURES:
                continue
            put(scene, view(number, camera, exposure))
            scene.frame_set(scene.frame_current)
            scene.render.filepath = os.path.join(folder, f'{number:02d} {SHOTS[number - 1]["name"]}.{ending}')
            start = time.time()
            if 'CANCELLED' in bpy.ops.render.render(write_still=True):
                break
            print(f'{TAG}: {scene.render.filepath} in {time.time() - start:.0f} s', flush=True)
    finally:
        for marker, camera in bound:
            marker.camera = camera
        for name, value in before.items():
            try:
                setattr(look, name, value)
            except TypeError as err:
                print(f'{TAG}: image setting {name} not put back ({err})')
        scene.render.filepath = path
        put(scene, seen)
        scene.frame_set(scene.frame_current)


# ---------------------------------------------------------------- export: textures that repeat without a seam

def upwrap(stack, size, bands, metres):
    """Make baked pixels [rows, columns + extra, channels] repeat every `size` columns.

    The extra columns continue past the right edge, so they fit the left edge of the next repeat. For masonry, bands
    lists the rows of each course: the two versions meet at an upright joint, where masonry changes anyway. Without
    bands they meet along the path where they differ least. The channels 3:6 are the normal map.
    """
    extra = stack.shape[1] - size
    a, b = stack[:, size:], stack[:, :extra]            # a belongs left of the cut, b right of it
    cut = np.zeros(len(stack), int)
    for lo, hi in bands:
        w = max(2, round(.012 / metres * size))         # a joint with its rounded edges
        smooth = np.ones(w) / w
        groove = [np.convolve(abs(m[lo:hi, :, 3] - .5).mean(0), smooth, 'same')[w * 2:-w * 2] for m in (a, b)]
        side = int(groove[1].max() > groove[0].max())
        cut[lo:hi] = groove[side].argmax() + w * 2 + (-w if side else w)
    if not bands:
        cost = ((a[..., :6] - b[..., :6]) ** 2).sum(2) + 1e-6
        cost[:, :4] = cost[:, -4:] = 9e9
        step = np.zeros(cost.shape, np.int8)
        for y in range(1, len(cost)):
            up = np.pad(cost[y - 1], 1, constant_values=9e9)
            three = np.stack([up[:-2], up[1:-1], up[2:]])
            step[y] = three.argmin(0) - 1
            cost[y] += three.min(0)
        cut[-1] = cost[-1].argmin()
        for y in range(len(cost) - 1, 0, -1):
            cut[y - 1] = cut[y] + step[y, cut[y]]
    soft = 1 if bands else extra // 5                   # pixels over which the two are blended
    f = np.clip((np.arange(extra)[None] - cut[:, None]) / soft + .5, 0, 1)[..., None]
    out = stack[:, :size].copy()
    out[:, :extra] = a * (1 - f) + b * f
    return out


def group_input(mat, name, default=0.):
    """A setting of the shader group a material from phase 1 is made of."""
    for n in mat.node_tree.nodes:
        if n.type == 'GROUP' and name in n.inputs:
            return n.inputs[name].default_value
    return default


def surface(mat):
    """The node that makes a material's surface, or None (haze and other volumes)."""
    out = mat.node_tree and mat.node_tree.get_output_node('CYCLES')
    links = out.inputs['Surface'].links if out else ()
    return links[0].from_node if links else None


def watery(mat):
    """Whether this is phase 1's water."""
    node = mat and surface(mat)
    return bool(node) and node.type == 'GROUP' and 'Water' in node.node_tree.name


def flat(value):
    return np.array(value[:3], np.float32)


def mean(px):
    return px.mean((0, 1), dtype=np.float64)    # single precision drifts by a few per cent over millions of pixels


GLOWS = {'Flame': (1., .52, .17), 'Lantern cloth': (1., .62, .3)}      # phase 2 materials that are light, not surface


def feeds(node):
    """The node and everything wired into it."""
    todo, seen = [node], set()
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.add(n)
            todo += [link.from_node for i in n.inputs for link in i.links]
    return seen


class Baker:
    """Turns the scene's materials into plain ones: textures where there is something to see, plain values elsewhere."""

    def __init__(self, scene):
        self.scene, self.done, self.means = scene, {}, {}
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'GPU' if graphics_card(SWITCH_ON_GPU or bpy.app.background) else 'CPU'
        scene.cycles.use_denoising = scene.cycles.use_adaptive_sampling = False
        scene.render.bake.margin = 0

    def shoot(self, mat, carved, floor, wide, high, pixels, base):
        """Colour, normal and roughness of a flat piece of the material, wide x high metres, as one array."""
        me = bpy.data.meshes.new(PREFIX + 'Sample')
        x, y = 40., base
        me.from_pydata([(x, y, 40), (x + wide, y, 40), (x + wide, y + high, 40), (x, y + high, 40)] if floor else
                       [(x, 0, y), (x + wide, 0, y), (x + wide, 0, y + high), (x, 0, y + high)], [], [(0, 1, 2, 3)])
        for name, corners in (('bake', (0, 0, 1, 0, 1, 1, 0, 1)), ('Stone • metres', (0, 0, wide, 0, wide, high, 0, high))):
            me.uv_layers.new(name=name).data.foreach_set('uv', corners)
        me.attributes.new('qm_carved', 'FLOAT', 'FACE').data[0].value = carved
        me.materials.append(mat)
        ob = bpy.data.objects.new(PREFIX + 'Sample', me)
        self.scene.collection.objects.link(ob)
        img = bpy.data.images.new(PREFIX + 'Sample', *pixels, float_buffer=True)
        img.colorspace_settings.name = 'Non-Color'
        node = mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = mat.node_tree.nodes.active = None
        node.image, mat.node_tree.nodes.active = img, node
        layer, parts = self.scene.view_layers[0], []
        layer.objects.active = ob
        ob.select_set(True, view_layer=layer)
        try:
            for kind, samples in (('DIFFUSE', 12), ('NORMAL', 8), ('ROUGHNESS', 2)):     # each averages out its own rays
                self.scene.cycles.samples = samples
                with bpy.context.temp_override(scene=self.scene, view_layer=layer, active_object=ob, object=ob,
                                               selected_objects=[ob], selected_editable_objects=[ob]):
                    bpy.ops.object.bake(type=kind, pass_filter={'COLOR'}, use_clear=True, margin=0, uv_layer='bake')
                px = np.empty(pixels[0] * pixels[1] * 4, np.float32)
                img.pixels.foreach_get(px)
                parts.append(px.reshape(pixels[1], pixels[0], 4)[..., :1 if kind == 'ROUGHNESS' else 3])
        finally:
            for store, item in ((bpy.data.objects, ob), (bpy.data.meshes, me), (bpy.data.images, img)):
                store.remove(item)
        return np.concatenate(parts, 2)

    def tile(self, mat, carved, floor, size):
        """A square, repeating sample of the material. Returns (metres along a side, pixels)."""
        course, length = group_input(mat, 'Course height'), group_input(mat, 'Block length')
        if course and not carved:               # whole courses, and room for a joint of every course in the overlap
            tall, pitch = course, course * (1 + group_input(mat, 'Thin course'))
            rows = max(2, round((8 if size >= 2048 else 4) / pitch))
            metres, extra, base = rows * pitch, 1.35 * length, round(40 / pitch) * pitch
            edges = [round(v / metres * size) for k in range(rows) for v in (k * pitch, k * pitch + tall)] + [size]
            bands = [(lo, hi) for lo, hi in zip(edges, edges[1:]) if hi - lo > 1]
        else:
            metres, bands, base = 4. if size >= 1024 else 2., [], 40.
            extra = metres / 4
        more = min(size, round(extra / metres * size))
        up = 0 if bands else more
        px = self.shoot(mat, carved, floor, metres * (1 + more / size), metres * (1 + up / size), (size + more, size + up), base)
        px = upwrap(px, size, bands, metres)
        if up:
            px = upwrap(px.transpose(1, 0, 2), size, [], metres).transpose(1, 0, 2)
        return metres, px

    def image(self, name, px, colour):
        """Store pixels as a texture inside the file."""
        if colour:
            px = np.where(px < .0031308, px * 12.92, 1.055 * np.maximum(px, 1e-6) ** (1 / 2.4) - .055)
        size = len(px)
        img = bpy.data.images.new(PREFIX + name, size, size)
        img.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        img.pixels.foreach_set(np.concatenate([np.clip(px, 0, 1), np.ones((size, size, 1), px.dtype)], 2).astype(np.float32).ravel())
        img.pack()
        return img

    def plain(self, name, colour=(.5, .5, .5), rough=.6, metal=0., normal=None, glow=0.):
        """A material every program understands. colour, rough and normal are values or images."""
        mat = bpy.data.materials.new(PREFIX + name)
        if mat.node_tree is None:
            mat.use_nodes = True
        tree = mat.node_tree
        tree.nodes.clear()
        out, bsdf = tree.nodes.new('ShaderNodeOutputMaterial'), tree.nodes.new('ShaderNodeBsdfPrincipled')
        tree.links.new(bsdf.outputs[0], out.inputs[0])

        def texture(img):
            n = tree.nodes.new('ShaderNodeTexImage')
            n.image = img
            return n.outputs[0]
        if isinstance(colour, bpy.types.Image):
            tree.links.new(texture(colour), bsdf.inputs['Base Color'])
        else:
            bsdf.inputs['Base Color'].default_value = (*flat(colour), 1)
        if isinstance(rough, bpy.types.Image):      # the format reads roughness from green
            split = tree.nodes.new('ShaderNodeSeparateColor')
            tree.links.new(texture(rough), split.inputs[0])
            tree.links.new(split.outputs[1], bsdf.inputs['Roughness'])
        else:
            bsdf.inputs['Roughness'].default_value = float(rough)
        bsdf.inputs['Metallic'].default_value = float(metal)
        if normal:
            n = tree.nodes.new('ShaderNodeNormalMap')
            tree.links.new(texture(normal), n.inputs['Color'])
            tree.links.new(n.outputs[0], bsdf.inputs['Normal'])
        if glow:
            bsdf.inputs['Emission Color'].default_value = (*flat(colour), 1)
            bsdf.inputs['Emission Strength'].default_value = glow
        return mat

    def translate(self, mat, carved, floor, area):
        """The plain version of one material, remembered. Returns (material, metres per repeat or 0 for its own UVs)."""
        key = mat.name, bool(carved)
        if key not in self.done:
            try:
                self.done[key] = self._translate(mat, carved, floor, area)
            except Exception as err:
                print(f'{TAG}: {mat.name} exported as plain grey ({err})')
                self.done[key] = self.plain(mat.name), 1.
        return self.done[key]

    def _translate(self, mat, carved, floor, area):
        node = surface(mat)
        name = re.sub(r'^(MAT_|QM\d )', '', mat.name)
        if name in GLOWS:
            return self.plain(name, GLOWS[name], .8, glow=6.), 1.
        kind = node.node_tree.name if node.type == 'GROUP' and node.node_tree else ''
        if carved and watery(mat):              # the falling veil: thin and clear, or it hides the lamps behind it
            veil = self.plain('Falling water', (.8, .9, .9), .06)
            surface(veil).inputs['Transmission Weight'].default_value = .95
            return veil, 1.
        fixed = node.inputs if node.type == 'BSDF_PRINCIPLED' else {}
        metal = fixed['Metallic'].default_value if fixed else 0.
        if fixed and fixed['Base Color'].links and fixed['Base Color'].links[0].from_node.type == 'TEX_IMAGE':
            picture = fixed['Base Color'].links[0].from_node.image             # carpets and paintings keep their picture
            rough = fixed['Roughness']
            return self.plain(name, picture, .85 if rough.links else rough.default_value, metal), 0.
        if fixed and not any(fixed[k].links for k in ('Base Color', 'Roughness', 'Normal')):
            return self.plain(name, fixed['Base Color'].default_value, fixed['Roughness'].default_value, metal), 1.
        leaf = 'Leaf' in kind
        size = 256 if leaf else TEXTURE if area > 20000 else TEXTURE // 2 if area > 1000 else TEXTURE // 4
        copy = mat.copy()                       # the bake needs an extra node; the original material is left alone
        copy.name = PREFIX + 'Sample'
        if fixed:                               # metal has no diffuse colour, it would bake black
            surface(copy).inputs['Metallic'].default_value = 0.
        try:
            if any(n.type == 'TEX_IMAGE' and not n.inputs[0].links for n in feeds(node)):
                metres, px = 0., self.shoot(copy, carved, floor, 1.5, 1.5, (size, size), 40.)     # one repeat, on its own UVs
            else:
                metres, px = self.tile(copy, carved, floor, size)
        finally:
            bpy.data.materials.remove(copy)
        colour, normal, rough = px[..., :3], px[..., 3:6], px[..., 6:]
        if leaf:                                # flat leaves would flash like mirrors in a simpler renderer
            return self.plain(name, mean(colour), .65), metres
        if fixed and not fixed['Base Color'].links:
            colour = np.broadcast_to(flat(fixed['Base Color'].default_value), colour.shape)
        if watery(mat):
            colour, rough = np.broadcast_to(flat((.035, .075, .07)), colour.shape), np.full_like(rough, .06)
        if carved and (mat.name, False) in self.done and kind:                # one random stone: give it the wall's mean colour
            wall = self.means.get(mat.name)
            colour = colour * (wall / np.maximum(mean(colour), 1e-4)).astype(np.float32) if wall is not None else colour
        elif not carved:
            self.means[mat.name] = mean(colour)
        name += ' carved' if carved else ''
        parts = [self.image(f'{name} {what}', np.repeat(v, 3, 2) if v.shape[2] == 1 else v, what == 'colour')
                 if v.std((0, 1), dtype=np.float64).max() > least else None
                 for what, v, least in (('colour', colour, .004), ('normal', normal, .012), ('roughness', rough, .02))]
        return self.plain(name, parts[0] or mean(colour), parts[2] or mean(rough)[0], metal, parts[1]), metres


# ---------------------------------------------------------------- export: geometry

def shown(scene, layer):
    """Objects a render of this view layer would show."""
    found = {}

    def walk(col):
        if not col.exclude and not col.collection.hide_render:
            found.update((ob.name, ob) for ob in col.collection.objects if not ob.hide_render)
            for child in col.children:
                walk(child)
    walk(layer.layer_collection)
    return list(found.values())


def place(ob):
    """World matrix, also for objects Blender does not evaluate because they are switched off in the viewport."""
    if ob.visible_get():
        return ob.matrix_world
    return place(ob.parent) @ ob.matrix_parent_inverse @ ob.matrix_basis if ob.parent else ob.matrix_basis


def geometry(ob):
    """The mesh to export: phase 3's carving where it is light enough, else the original."""
    for md in ob.modifiers:
        if md.type == 'NODES' and md.node_group and md.name == 'QM3 Detail' and md.show_render:
            for n in md.node_group.nodes:
                master = n.inputs['Object'].default_value if n.type == 'OBJECT_INFO' else None
                if master and master.type == 'MESH' and not master.modifiers:
                    if sum(np.array([p.loop_total for p in master.data.polygons]) - 2) <= CARVED_LIMIT:
                        return master.data
    return ob.data


def read(items, name, width=1, kind=np.float32):
    out = np.empty(len(items) * width, kind)
    items.foreach_get(name, out)
    return out.reshape(-1, width) if width > 1 else out


def slots(me, mats):
    """For each face: material number and whether it is carving, or for water whether it falls."""
    slot = np.minimum(read(me.polygons, 'material_index', kind=np.int32), len(mats) - 1)
    mark = me.attributes.get('qm_carved')
    carved = read(mark.data, 'value') > .5 if mark and mark.domain == 'FACE' else np.zeros(len(slot), bool)
    wet = np.isin(slot, [k for k, m in enumerate(mats) if watery(m)])
    return slot, np.where(wet, abs(read(me.polygons, 'normal', 3)[:, 2]) < .75, carved)


def portable(me, mats, book):
    """A copy of the mesh with plain materials and one set of texture coordinates."""
    slot, carved = slots(me, mats)
    names = [m.name if m else None for m in mats]
    key = slot * 2 + carved
    used, index = np.unique(key, return_inverse=True)
    entry = [book[names[k // 2], bool(k % 2)] for k in used]
    metres = np.array([e[1] for e in entry], np.float32)[index]

    normal, count = read(me.polygons, 'normal', 3), read(me.polygons, 'loop_total', kind=np.int32)
    face = np.repeat(np.arange(len(count)), count)
    spot = read(me.vertices, 'co', 3)[read(me.loops, 'vertex_index', kind=np.int32)]
    side = np.stack([-normal[:, 1], normal[:, 0]], 1)
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    level = (abs(normal[:, 2]) > .75)[face]                 # the same rule as phase 1's masonry, so courses run level
    uv = np.stack([np.where(level, spot[:, 0], (spot[:, :2] * side[face]).sum(1)), np.where(level, spot[:, 1], spot[:, 2])], 1)
    uv /= np.maximum(metres[face], 1e-3)[:, None]
    own = metres[face] == 0
    if own.any() and me.uv_layers:
        uv[own] = read(me.uv_layers[0].data, 'uv', 2)[own]

    new = me.copy()
    new.name = PREFIX + me.name
    for layer in [u.name for u in new.uv_layers]:
        new.uv_layers.remove(new.uv_layers[layer])
    new.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel())
    new.materials.clear()
    for mat, _ in entry:
        new.materials.append(mat)
    new.polygons.foreach_set('material_index', index.astype(np.int32).ravel())
    new.update()
    return new


def settle(out, meshes):
    """Run phase 1's Prepare on the copies it belongs to. It turns inside-out faces round, smooths shallow curves and parts
    slabs that lie exactly in one plane, which would otherwise flicker or go black."""
    prepare = bpy.data.node_groups.get('QM1 Prepare')
    wants = {o.data for o in bpy.data.objects if any(m.type == 'NODES' and prepare and m.node_group == prepare for m in o.modifiers)}
    stands = {}
    for me, new, _ in meshes:
        if me in wants:
            stands[new] = ob = bpy.data.objects.new(PREFIX + 'Prepare', new)
            ob.modifiers.new('Prepare', 'NODES').node_group = prepare
            out.collection.objects.link(ob)
    layer = out.view_layers[0]
    layer.update()
    done = {new: bpy.data.meshes.new_from_object(ob.evaluated_get(layer.depsgraph), preserve_all_data_layers=True, depsgraph=layer.depsgraph)
            for new, ob in stands.items()}
    result = []
    for _, new, users in meshes:
        if new in done:
            name, old, new = new.name, new, done[new]
            bpy.data.objects.remove(stands[old])
            bpy.data.meshes.remove(old)
            new.name = name
        result.append((new, users))
    return result


def tidy_glb(path):
    """Take this script's prefix off the names inside the file, and count what it holds."""
    with open(path, 'rb') as f:
        raw = f.read()
    length = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + length])
    for key in ('nodes', 'meshes', 'materials', 'images', 'textures', 'scenes'):
        for item in doc.get(key, ()):
            if item.get('name', '').startswith(PREFIX):
                item['name'] = item['name'][len(PREFIX):]
    body = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode()
    body += b' ' * (-len(body) % 4)
    rest = raw[20 + length:]
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 20 + len(body) + len(rest)) + struct.pack('<I4s', len(body), b'JSON') + body)
        f.write(rest)
    tris = [sum(doc['accessors'][p['indices']]['count'] // 3 for p in m['primitives']) for m in doc['meshes']]
    drawn = sum(tris[n['mesh']] for n in doc['nodes'] if 'mesh' in n)
    return (f'{sum("mesh" in n for n in doc["nodes"]):,} objects from {len(tris):,} meshes, {sum(tris):,} triangles stored, '
            f'{drawn:,} drawn, {len(doc.get("materials", ()))} materials, {len(doc.get("images", ()))} textures, '
            f'{os.path.getsize(path) / 1e6:.0f} MB')


def export(scene, only=None):
    """Build a light copy of the fort in a scene of its own, write it, and remove it again."""
    path = bpy.path.abspath(EXPORT_TO)
    if not os.path.isabs(path):
        raise RuntimeError('save the .blend first, the model goes next to it')
    start, stores = time.time(), (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images)
    before = [{i.name_full for i in store} for store in stores]
    out = bpy.data.scenes.new(PREFIX + 'Export')
    try:
        todo = {}
        for ob in shown(scene, bpy.context.view_layer):
            if ob.type == 'MESH' and (only is None or only(ob)):
                if ob.name.startswith('QM3 '):  # phase 3's flower beds: without their flowers they would look unfinished
                    continue
                me = geometry(ob)
                mats = tuple(s.material for s in ob.material_slots) if me == ob.data else tuple(me.materials)
                if me.polygons and (not any(mats) or any(m and surface(m) for m in mats)):     # else haze
                    todo.setdefault((me, mats or (None,)), []).append(ob)
        area, level = {}, {}
        for (me, mats), users in todo.items():  # how much of each material there is decides its texture size
            slot, carved = slots(me, mats)
            size, up = read(me.polygons, 'area'), abs(read(me.polygons, 'normal', 3)[:, 2]) > .75
            for k in np.unique(slot * 2 + carved):
                here = slot * 2 + carved == k
                key = mats[k // 2], bool(k % 2)
                area[key] = area.get(key, 0) + size[here].sum() * len(users)
                level[key] = level.get(key, 0) + size[here & up].sum() * len(users)
        baker, book = Baker(out), {}
        for mat, carved in sorted(area, key=lambda k: k[1]):           # walls first, their mean colour is needed for carving
            if mat and surface(mat):
                book[mat.name, carved] = baker.translate(mat, carved, level[mat, carved] > .5 * area[mat, carved], area[mat, carved])
            else:
                book[mat.name if mat else None, carved] = baker.plain('Unknown'), 1.
        print(f'{TAG}: {len(book)} materials ready after {time.time() - start:.0f} s', flush=True)
        for new, users in settle(out, [(me, portable(me, mats, book), users) for (me, mats), users in todo.items()]):
            for ob in users:
                twin = bpy.data.objects.new(PREFIX + ob.name, new)
                twin.matrix_world = place(ob)
                out.collection.objects.link(twin)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        wish = dict(filepath=path, export_format='GLB', use_active_scene=True, export_yup=True, export_apply=False, export_animations=False,
                    export_cameras=False, export_lights=False, export_extras=False, export_skins=False, export_morph=False,
                    export_image_format='JPEG', export_jpeg_quality=92, export_image_quality=92, check_existing=False)
        known = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
        with bpy.context.temp_override(scene=out, view_layer=out.view_layers[0]):
            out.view_layers[0].update()
            bpy.ops.export_scene.gltf(**{k: v for k, v in wish.items() if k in known})
        print(f'{TAG}: {path}: {tidy_glb(path)}, {time.time() - start:.0f} s')
    finally:
        bpy.data.scenes.remove(out)
        for store, names in zip(stores, before):
            for item in [i for i in store if i.name_full not in names and i.name.startswith(PREFIX) and i.library is None]:
                store.remove(item)


# ---------------------------------------------------------------- undo, run

def revert(scene):
    """Remove everything this script made and put the settings back, in every scene that has it."""
    for s in [s for s in bpy.data.scenes if KEEP in s and s.library is None]:
        kept = s[KEEP]
        put_back(s, kept)
        for ob in list(kept['own'].values()) if 'own' in kept else ():
            if ob:                              # also if it was renamed or filed elsewhere meanwhile
                bpy.data.objects.remove(ob)
        del s[KEEP]
        s.frame_set(s.frame_current)
    for col in [c for c in bpy.data.collections if c.name.startswith(PREFIX) and c.library is None]:
        home = next((s for s in bpy.data.scenes if col.name in s.collection.children), scene).collection
        for guest in [c for c in col.children if c.name not in home.children]:
            home.children.link(guest)           # someone else's: keep it
        for ob in [o for o in col.objects if len(o.users_collection) == 1]:
            home.objects.link(ob)
        bpy.data.collections.remove(col)
    for store in (bpy.data.cameras, bpy.data.node_groups):
        for item in [i for i in store if i.name.startswith(PREFIX) and i.library is None and not i.users]:
            store.remove(item)                  # anything still used belongs to a copy someone made


def main():
    global MODE, PICTURES
    asked = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if asked and asked[0] in ('APPLY', 'RENDER', 'EXPORT', 'REVERT'):
        MODE, PICTURES = asked[0], tuple(int(n) for n in re.findall(r'\d+', ' '.join(asked[1:]))) or PICTURES
    scene = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    if MODE == 'EXPORT':
        export(scene)
        return
    if MODE != 'REVERT' and KEEP in scene:
        print(f'{TAG}: cameras and lens glow are made afresh. Change a picture in SHOTS, or duplicate a camera to keep it')
    revert(scene)                               # makes every run start from the original settings
    if MODE == 'REVERT':
        bpy.context.view_layer.update()
        print(f'{TAG}: original camera and render settings restored')
        return
    bpy.context.view_layer.update()
    root = bpy.data.collections.new(PREFIX + 'Cameras')
    scene.collection.children.link(root)
    cameras = make_cameras(scene, root)
    exposure = scene.view_settings.exposure
    scene[KEEP] = {'before': {}, 'after': {}, 'own': {str(i): ob for i, ob in cameras.items()}}
    kept = scene[KEEP]
    if scene.camera:
        kept['before']['camera'] = kept['after']['camera'] = scene.camera
    put(scene, quality(), kept)
    if BLOOM > 0 and scene.compositing_node_group:
        print(f'{TAG}: this scene has compositing of its own, lens glow left out')
    elif BLOOM > 0:
        try:
            put(scene, {'compositing_node_group': make_bloom(), 'render.use_compositing': True}, kept)
        except Exception as err:
            print(f'{TAG}: lens glow skipped ({err})')
    if SHOT in cameras:
        put(scene, view(SHOT, cameras[SHOT], exposure), kept)
        scene.frame_set(scene.frame_current)
        if scene.camera != cameras[SHOT]:
            print(f'{TAG}: a timeline marker of yours has a camera and takes over from picture {SHOT}')
    bpy.context.view_layer.update()
    card = graphics_card(SWITCH_ON_GPU or bpy.app.background)
    print(f'{TAG}: {len(cameras)} cameras, {SAMPLES} samples at most, rendering on {card or "the processor"}')
    if not card:
        print(f'{TAG}: a graphics card is many times faster: Edit > Preferences > System > Cycles Render Devices')
    if MODE == 'RENDER':
        render(scene, cameras, exposure)


main()
