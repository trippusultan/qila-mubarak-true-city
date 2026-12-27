"""Qila Mubarak, phase 1: procedural stone, water and garden shaders + non-destructive bevels.

Run it from Blender's Text Editor (Alt+P) with the fort file open, or headless:
    blender -b "Qila Mubarak - Pavilions.blend" -P phase1_stone_water_bevel.py

What it changes, and how to undo it
  Materials  A second, active Material Output is added inside each existing material.
             The original nodes stay as they were, so no slot assignment changes.
  Bevels     Three live modifiers: Prepare (corrects inside-out faces, smooths shallow curves,
             separates doubled faces), Bevel and Weighted Normal. Meshes used more than once get one
             hidden bevelled master, and every duplicate instances it, so Cycles still stores each
             shape once. Duplicates with modifiers or material overrides of their own keep them.
  Meshes     Two extra face attributes: "qm_carved" (1 = carving, moulding or jet, 0 = flat wall or
             pool) and "qm_flip" (faces the source model has inside out). No vertex or face is edited.
  Undo       Set MODE = 'REVERT' and run again. Running 'APPLY' twice does not stack anything.

It never saves the file, moves an object or edits an existing collection.
Written for Blender 5.x and tested on 5.3.1. World axes: metres, +Z up.
"""
import math
import re

import bmesh
import bpy
import numpy as np

MODE = 'APPLY'            # 'APPLY' or 'REVERT'
# White polished shell-lime plaster (chunam) on the public audience hall, as Koch and the Archaeological
# Survey describe it under Shah Jahan. False keeps the red stone that visitors see today.
CHUNAM_DIWAN_I_AM = False
CHUNAM_FROM = 1.26         # metres, top of the hall's plinth: steps and floor stay stone
TAG = 'QM1'
PREFIX = TAG + ' '         # every datablock, node and modifier this script makes starts with this

# Existing material names, without "MAT_" and ".001". The plain names come first.
# tint multiplies the stone palette. course/length/joint are in metres.
SANDSTONE = {
    'Red sandstone':  dict(),
    'Agra':           dict(),
    # Ramparts, scaled from photographs by merlon spacing (1.91 m here): 0.4 and 1.5 times it.
    'Dholpur':        dict(tint=(1.02, 1.03, 1.03), course=.76, length=2.9, joint=.008),
    'Ochre':          dict(tint=(1.12, 1.38, 1.30), course=.36, thin=0, upright=0, length=.95),
    'Rose quartzite': dict(tint=(.80, .74, .82), thin=0, upright=0, length=1.3),
    'Delhi quartzite': dict(tint=(.62, 1.05, 1.35), course=.34, thin=0, upright=0, length=.6, variation=.9),
    'Flagstone':      dict(tint=(.74, .92, 1.02), course=.88, thin=0, upright=0, length=1.45, joint=.012, dust=.30, variation=.60),
}
MARBLE = {
    'Khas marble':  dict(),
    'Makrana':      dict(),
    'Carved chalk': dict(cloud=.5, rough=.30),
    'Paving':       dict(course=.62, length=.62, rough=.15, cloud=1.3),
}
PLASTER = {'Lime': dict()}
WATER = {'Canal': dict()}
TURF = {'Meadow': dict()}
EARTH = {'Loam': dict(), 'Alluvial silt': dict(silt=1.0)}
LEAF = {f'Foliage{i}': dict() for i in range(6)}

# Widest arris per family, in metres. Each mesh is limited further by its own shortest edge.
BEVEL_WIDTH = {'sandstone': .014, 'marble': .006, 'plaster': .009}
SEAT = .0003               # metres per axis, largest shift used to separate doubled faces
BEVEL_MIN = .0025          # below this the shader's Bevel node does the rounding instead
BEVEL_ANGLE = math.radians(32)
SMOOTH_ANGLE = math.radians(18)  # curves smooth out below this; octagonal bastions and shafts keep their facets
BEVEL_SKIP = re.compile(r'crown|tuft|garden carpet|flower|attendant|kite|nastaliq|skiff|plain|'
                        r'far bank|canop|silk|brocade|cushion|veil|axial road|bent lane', re.I)


# ---------------------------------------------------------------- small node-graph language

class Val:
    """A float socket that supports arithmetic, so shader maths reads like maths."""
    def __init__(self, g, sock):
        self.g, self.sock = g, sock

    def __add__(self, o): return self.g.math('ADD', self, o)
    def __sub__(self, o): return self.g.math('SUBTRACT', self, o)
    def __rsub__(self, o): return self.g.math('SUBTRACT', o, self)
    def __mul__(self, o): return self.g.math('MULTIPLY', self, o)
    def __truediv__(self, o): return self.g.math('DIVIDE', self, o)
    def __rtruediv__(self, o): return self.g.math('DIVIDE', o, self)
    def __pow__(self, o): return self.g.math('POWER', self, o)
    __radd__, __rmul__ = __add__, __mul__


class Graph:
    def __init__(self, tree):
        self.tree, self.made = tree, []

    def node(self, kind, ins=(), **props):
        n = self.tree.nodes.new('ShaderNode' + kind)
        self.made.append(n)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in dict(ins).items():
            self.put(n.inputs[k], v)
        return n

    def put(self, sock, v):
        if isinstance(v, Val):
            v = v.sock
        if sock.hide_value and isinstance(v, tuple):
            v = self.xyz(*v)                    # Cycles ignores unlinked values on these sockets
        if isinstance(v, bpy.types.NodeSocket):
            self.tree.links.new(v, sock)
        elif hasattr(sock.default_value, '__len__') and not hasattr(v, '__len__'):
            sock.default_value = [v] * len(sock.default_value)
        elif hasattr(v, '__len__') and len(sock.default_value) == 4 and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def val(self, sock): return Val(self, sock)

    def math(self, op, a, b=0., c=0., clamp=False):
        return self.val(self.node('Math', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0])

    def vec(self, op, a, b=(0, 0, 0), c=(0, 0, 0), scale=None):
        n = self.node('VectorMath', {0: a, 1: b, 2: c}, operation=op)
        if scale is not None:
            self.put(n.inputs['Scale'], scale)
        return self.val(n.outputs['Value']) if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs['Vector']

    def xyz(self, x, y, z=0.): return self.node('CombineXYZ', {0: x, 1: y, 2: z}).outputs[0]
    def split(self, v): return [self.val(s) for s in self.node('SeparateXYZ', {0: v}).outputs]
    def pick(self, f, a, b): return self.math('ADD', a, (self.math('SUBTRACT', b, a)) * f)

    def ease(self, x, lo, hi, a=0., b=1.):
        """Smoothstep x from lo..hi to a..b. lo may be larger than hi."""
        n = self.node('MapRange', {0: x, 1: lo, 2: hi, 3: a, 4: b}, interpolation_type='SMOOTHSTEP')
        return self.val(n.outputs[0])

    def mix(self, f, a, b, blend='MIX'):
        n = self.node('Mix', data_type='RGBA', blend_type=blend, clamp_factor=True)
        # Identifiers are stable, the visible names repeat for every data type.
        for key, v in (('Factor_Float', f), ('A_Color', a), ('B_Color', b)):
            self.put(next(s for s in n.inputs if s.identifier == key), v)
        return next(s for s in n.outputs if s.identifier == 'Result_Color')

    def tone(self, col, k): return self.vec('SCALE', col, scale=k)

    def noise(self, v, scale=1., detail=2., rough=.5, warp=0., w=None):
        n = self.node('TexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Roughness': rough,
                                   'Distortion': warp}, noise_dimensions='3D' if w is None else '4D')
        if w is not None:
            self.put(n.inputs['W'], w)
        return self.val(n.outputs[0])

    def cells(self, v, scale, feature='F1', **ins):
        n = self.node('TexVoronoi', feature=feature)
        for k, x in {'Vector': v, 'Scale': scale, **ins}.items():
            self.put(n.inputs[k], x)
        return n

    def white(self, v): return self.node('TexWhiteNoise', {'Vector': v}, noise_dimensions='3D').outputs['Color']

    def ramp(self, f, stops):
        n = self.node('ValToRGB', {0: f})
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position, el.color = p, (*c, 1)
        return n.outputs[0]

    def probe(self, origin, direction, reach):
        """Distance to the first surface along a direction, as (hit 0..1, metres)."""
        if hasattr(bpy.types, 'ShaderNodeRaycast'):
            n = self.node('Raycast', {'Position': origin, 'Direction': direction, 'Length': reach})
            hit = self.val(n.outputs['Is Hit'])
            return hit, self.pick(hit, reach, self.val(n.outputs['Hit Distance']))
        # Before the Raycast node existed: occlusion of the half space facing that way.
        n = self.node('AmbientOcclusion', {'Distance': reach, 'Normal': direction}, samples=4)
        hit = self.ease(self.val(n.outputs['AO']), .5, .05)
        return hit, (1 - hit) * reach

    def tidy(self, label):
        """Lay nodes out by distance from the output, inside one labelled frame."""
        depth = {}
        def walk(n, d):
            if depth.get(n, -1) >= d:
                return
            depth[n] = d
            for s in n.inputs:
                for l in s.links:
                    walk(l.from_node, d + 1)
        for n in self.made:
            if not any(s.is_linked for s in n.outputs):
                walk(n, 0)
        rows = {}
        for n in self.made:
            d = depth.get(n, 0)
            n.location = (-d * 190, -rows.get(d, 0) * 46)
            n.hide = True
            rows[d] = rows.get(d, 0) + 1
        f = self.tree.nodes.new('NodeFrame')
        f.label = label
        for n in self.made:
            n.parent = f


def group(name, params, build):
    """A node group whose parameters show up as sliders on every material that uses it."""
    full = f'{TAG} {name}'
    old = bpy.data.node_groups.get(full)
    if old:
        bpy.data.node_groups.remove(old)
    t = bpy.data.node_groups.new(full, 'ShaderNodeTree')
    for key, (default, lo, hi) in params.items():
        kind = 'NodeSocketColor' if hasattr(default, '__len__') else 'NodeSocketFloat'
        s = t.interface.new_socket(key, in_out='INPUT', socket_type=kind)
        s.default_value = (*default, 1) if hasattr(default, '__len__') else default
        if kind == 'NodeSocketFloat':
            s.min_value, s.max_value = lo, hi
    t.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    g = Graph(t)
    gi = t.nodes.new('NodeGroupInput')
    g.made.append(gi)
    p = {k: (gi.outputs[k] if hasattr(params[k][0], '__len__') else g.val(gi.outputs[k])) for k in params}
    shader = build(g, p)
    go = t.nodes.new('NodeGroupOutput')
    g.made.append(go)
    t.links.new(shader, go.inputs[0])
    g.tidy(name)
    return t


# ---------------------------------------------------------------- shared shader parts

class Surface:
    """World-space facts about the shading point that several shaders need."""
    def __init__(self, g):
        geo = g.node('NewGeometry')
        self.P, self.N, self.Ns = geo.outputs['Position'], geo.outputs['True Normal'], geo.outputs['Normal']
        self.incoming = geo.outputs['Incoming']
        self.island = g.val(geo.outputs['Random Per Island'])
        self.nx, self.ny, self.nz = g.split(self.N)
        self.x, self.y, self.z = g.split(self.P)
        # Cycles noise repeats beyond 100 000 cells, so the finest grain (over 100 per metre) uses a
        # position wrapped every 32 m. Anything coarser would show a seam there.
        self.fine = g.vec('WRAP', self.P, (16,) * 3, (-16,) * 3)
        lp = g.node('LightPath')
        self.diffuse_ray = lp.outputs['Is Diffuse Ray']
        d = g.val(lp.outputs['Ray Length'])
        self.near = 1 / (1 + (d / 11) ** 2)      # grain fades out before it can alias
        self.mid = 1 / (1 + (d / 70) ** 2)
        self.object = g.val(g.node('ObjectInfo').outputs['Random'])
        self.panel = 1 - g.val(g.node('Attribute', attribute_name='qm_carved').outputs['Fac'])


def ashlar(g, s, H, L, J, thin, upright):
    """Coursed masonry measured along the wall itself, so blocks keep their size at any angle.

    Mughal rampart bond: tall courses alternate with thin ones, and narrow uprights separate long
    blocks. thin and upright are fractions of the course height; 0 gives plain coursing.
    Returns block randoms (3 values), distance to the joint, joint mask and position in the block.
    """
    floor = g.math('GREATER_THAN', g.math('ABSOLUTE', s.nz), .75)
    along = g.vec('DOT_PRODUCT', s.P, g.vec('NORMALIZE', g.vec('CROSS_PRODUCT', (0, 0, 1), s.N)))
    wob = g.noise(s.P, 1.9, 1.)
    u = g.pick(floor, along, s.x) + (wob - .5) * .012
    v = g.pick(floor, s.z, s.y) + (wob - .5) * .007
    pitch = H * (1 + thin)
    vr = v / pitch
    row, y = g.math('FLOOR', vr), g.math('FRACT', vr) * pitch
    is_thin = g.math('GREATER_THAN', y, H)
    y, h = y - is_thin * H, g.pick(is_thin, H, H * thin)
    row = row * 2 + is_thin
    rr = g.split(g.white(g.xyz(row + .25, .5, .5)))[0]
    length = L * (rr * .5 + .75)
    ur = u / length + rr * 7.31
    col, x = g.math('FLOOR', ur), g.math('FRACT', ur) * length
    slim = upright * H * (1 - is_thin)
    is_up = g.math('GREATER_THAN', x, length - slim)
    x, w = x - is_up * (length - slim), g.pick(is_up, length - slim, slim)
    facing = g.math('ROUND', g.vec('DOT_PRODUCT', s.N, (3.1, 5.3, 1.7)))
    wall_id = g.xyz(col + is_up * .5 + .25, row + .25, facing + .25)
    part_id = g.xyz(s.island * 997, s.object * 991, .5)          # carving: one stone per piece
    block = g.node('Mix', data_type='VECTOR')
    for key, value in (('Factor_Float', s.panel), ('A_Vector', part_id), ('B_Vector', wall_id)):
        g.put(next(k for k in block.inputs if k.identifier == key), value)
    rnd = g.white(next(k for k in block.outputs if k.identifier == 'Result_Vector'))
    edge = g.math('MINIMUM', g.math('MINIMUM', x, w - x), g.math('MINIMUM', y, h - y))
    edge = edge + (1 - s.panel) * 9
    joint = g.ease(edge, J * .75, J * .3)
    return rnd, edge, joint, (x / w - .5) * s.panel, (y / h - .5) * s.panel, is_thin * s.panel


def weathering(g, s, seed):
    """Dirt from physical causes: crevices, splash above the ground, run-off below ledges."""
    ao = g.node('AmbientOcclusion', {'Distance': .22}, samples=3)
    crevice = g.ease(g.val(ao.outputs['AO']), .92, .25)
    start = g.vec('ADD', s.P, g.vec('SCALE', s.N, scale=.035))
    upright = g.ease(g.math('ABSOLUTE', s.nz), .55, .25)
    _, ground = g.probe(start, (0, 0, -1), 2.4)
    roofed, cover = g.probe(start, (0, 0, 1), 2.6)
    patch = g.noise(s.P, .9, 3.)
    splash = g.ease(ground, patch * 1.5 + .1, .0) * upright
    stretched = g.vec('MULTIPLY', s.P, (5.5, 5.5, .22))
    drip = g.ease(g.noise(stretched, 1., 3., .6), .52, .74)
    runoff = drip * g.ease(cover, 2.4, .05) * roofed * upright
    ledge = g.ease(s.nz, .35, .85) * g.ease(patch, .25, .7)
    return crevice, splash, runoff, ledge


def rounded(g, s, radius):
    """Bevel node, ignored where doubled faces in the mesh make it point the wrong way."""
    n = g.node('Bevel', {'Radius': radius}, samples=4).outputs[0]
    m = g.node('Mix', data_type='VECTOR')
    ok = g.math('GREATER_THAN', g.vec('DOT_PRODUCT', n, s.Ns), .2)
    for key, value in (('Factor_Float', ok), ('A_Vector', s.Ns), ('B_Vector', n)):
        g.put(next(k for k in m.inputs if k.identifier == key), value)
    return next(k for k in m.outputs if k.identifier == 'Result_Vector')


def cheap_bounce(g, s, full, colour, rough=1.):
    """Diffuse bounces see a flat colour, so none of the ray-casting nodes run for them."""
    flat = g.node('BsdfDiffuse', {'Color': colour, 'Roughness': rough})
    return g.node('MixShader', {0: s.diffuse_ray, 1: full, 2: flat.outputs[0]}).outputs[0]


def relief(g, height, base, strength=1.):
    """height is in metres."""
    return g.node('Bump', {'Strength': strength, 'Distance': 1., 'Height': height, 'Normal': base}).outputs[0]


# ---------------------------------------------------------------- the materials

def sandstone(g, p):
    s = Surface(g)
    rnd, edge, joint, cx, cy, slip = ashlar(g, s, p['Course height'], p['Block length'], p['Joint width'],
                                      p['Thin course'], p['Upright'])
    r1, r2, r3 = g.split(rnd)
    crevice, splash, runoff, ledge = weathering(g, s, rnd)

    # Agra red: brown-red, brick, salmon, buff.
    pull = (r1 + g.math('FRACT', r1 * 5.7 + r2)) * .5 - .5
    tone = g.ramp(pull * p['Block variation'] + slip * g.ease(r3, .3, .9) * .16 + .5, [
        (.0, (.200, .046, .025)), (.24, (.292, .071, .037)), (.50, (.372, .099, .051)),
        (.76, (.424, .131, .072)), (1., (.490, .207, .124))])

    # Each block was cut from its own bed: random dip, phase and strength of the laminae.
    shift = g.vec('SCALE', rnd, scale=43.)
    dip = s.z + s.x * (r2 - .5) * .7 + s.y * (r3 - .5) * .7
    beds = g.noise(g.vec('ADD', g.xyz(s.x * .8, s.y * .8, dip * 21), shift), 1., 4., .58, .25)
    bedded = p['Bedding'] * g.ease(r2, .25, 1., .18, 1.)
    col = g.mix(g.ease(beds, .55, .78) * bedded * .62, tone, (.490, .220, .135))
    col = g.mix(g.ease(beds, .44, .24) * bedded * .60, col, (.160, .040, .024))

    # Pale reduction spots, dense in some blocks and absent in most.
    dots = g.cells(g.vec('ADD', s.P, g.vec('SCALE', rnd, scale=.7)), 46.)
    size = g.ease(g.noise(s.P, 7., 1.), .35, .75, .02, .30)
    spot = g.ease(g.val(dots.outputs['Distance']), size, size * .55) * g.ease(r3, .55, .85) * p['Flecks']
    col = g.mix(spot * .42, col, (.540, .310, .205))

    cloud = g.noise(g.vec('ADD', s.P, shift), 2.3, 4., .6)
    grain = g.noise(s.fine, 620., 2., .7)
    mottle = g.noise(s.P, 34., 4., .68)
    edge = edge - g.ease(mottle, .52, .78) * .010           # chipped arrises
    joint = g.math('MAXIMUM', joint, g.ease(edge, p['Joint width'] * .5, 0.))
    pore = g.cells(g.vec('ADD', s.P, g.vec('SCALE', rnd, scale=.31)), 58.)
    pit = g.ease(g.val(pore.outputs['Distance']), .30, .12) * g.ease(g.split(pore.outputs['Color'])[0], .70, .82)
    pit = pit * g.ease(cloud, .42, .62) * s.mid
    sign = g.math('SIGN', r3 - .5)
    tooled = g.noise(g.xyz((s.x + s.y + s.z * sign) * 62, (s.x + s.y - s.z * sign) * 5, r1 * 50), 1., 2., .55)
    broad = g.noise(g.vec('MULTIPLY', s.P, (.33, .33, .045)), 1., 3.)
    value = g.ease(cloud, .25, .75, .86, 1.13) * g.ease(broad, .3, .7, .84, 1.12)
    value = value * ((grain - .5) * s.near * .60 + 1) * ((mottle - .5) * s.mid * .62 + 1)
    value = value * ((tooled - .5) * s.mid * s.panel * .34 + 1) * (1 - pit * .50)
    col = g.vec('MULTIPLY', g.tone(col, value), p['Tint'])

    # Rounded arrises catch light and show fresher stone.
    bevel = rounded(g, s, .016)
    worn = g.ease(g.vec('DOT_PRODUCT', bevel, s.Ns), .985, .80) * p['Edge wear']
    col = g.mix(worn * g.ease(cloud, .3, .62) * .55, col, g.vec('MULTIPLY', (.480, .185, .112), p['Tint']))

    # Recesses go to a deeper red, never to grey: soot crusts on the fort are modern.
    col = g.mix(crevice * .62, col, g.vec('MULTIPLY', col, (.50, .36, .33)))
    col = g.mix(g.ease(edge, .045, .0) * .30, col, g.vec('MULTIPLY', col, (.55, .46, .44)))
    col = g.mix(joint * .85, col, g.mix(g.noise(s.P, 3., 2.), (.085, .034, .022), (.300, .185, .120)))
    col = g.mix(ledge * p['Dust'] * .36, col, (.360, .190, .112))      # mostly the stone's own sand
    col = g.mix(splash * p['Dust'] * .42, col, (.250, .125, .074))
    col = g.mix(runoff * p['Runoff'] * .50, col, g.vec('MULTIPLY', col, (.46, .44, .46)))

    # Heights in metres, so the relief is right at any viewing distance.
    height = g.ease(edge, p['Joint width'] * 2.2, 0., 0., -.0065)
    height = height + (cx * (r1 - .5) + cy * (r2 - .5)) * .0075
    height = height + (cloud - .5) * .0060 + beds * bedded * .0011 - spot * .0004
    height = height + (tooled - .5) * .0046 * s.panel * s.mid + (grain - .5) * .00055 * s.near
    height = height + (mottle - .5) * .0046 * s.mid - pit * .0028
    normal = relief(g, height * p['Relief'], bevel)

    rough = p['Roughness'] - worn * .08 + (cloud - .5) * .16 - (1 - s.panel) * .13 + ledge * .1

    # Optional shell-lime coat above the height stored in the object's custom property "qm_chunam".
    start = g.val(g.node('Attribute', attribute_name='qm_chunam', attribute_type='INSTANCER').outputs['Fac'])
    coat = g.math('GREATER_THAN', start, 0.) * g.math('GREATER_THAN', s.z, start)
    lime = g.mix(crevice * .5, g.tone((.745, .690, .590), g.ease(cloud, .2, .8, .93, 1.04)), (.52, .42, .31))
    lime = g.mix(splash * .35, lime, (.430, .300, .195))
    col = g.mix(coat, col, lime)
    rough = g.pick(coat, rough, .34)
    plain = relief(g, (cloud - .5) * .0035, bevel)
    nmix = g.node('Mix', data_type='VECTOR')
    for key, value in (('Factor_Float', coat), ('A_Vector', normal), ('B_Vector', plain)):
        g.put(next(k for k in nmix.inputs if k.identifier == key), value)
    normal = next(k for k in nmix.outputs if k.identifier == 'Result_Vector')

    bsdf = g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'Diffuse Roughness': .85,
                                     'IOR': 1.54, 'Specular IOR Level': .38, 'Normal': normal})
    # A little above the stone's average, to return the light lost to the scene's bounce limit.
    mean = g.mix(coat, g.vec('MULTIPLY', (.460, .150, .088), p['Tint']), (.70, .64, .54))
    return cheap_bounce(g, s, bsdf.outputs[0], mean)


def marble(g, p):
    s = Surface(g)
    rnd, edge, joint, cx, cy, _ = ashlar(g, s, p['Course height'], p['Block length'], p['Joint width'], 0., 0.)
    r1, r2, r3 = g.split(rnd)
    crevice, splash, runoff, ledge = weathering(g, s, rnd)

    # Veins stop at every joint because each slab samples its own part of the quarry.
    q = g.vec('ADD', s.P, g.vec('SCALE', rnd, scale=61.))
    qx, qy, qz = g.split(q)
    lean = g.xyz(qx * .75 + qz * .85, qy * .75 - qz * .5, qz * .42 + qx * .2)
    lean = g.vec('SCALE', lean, scale=g.pick(s.panel, 2.3, 1.))       # small pieces need finer figure
    drift = g.noise(lean, .95, 5., .56, 1.1)
    cloud = g.ease(drift, .43, .72) * p['Clouding'] * g.ease(r1, 0., 1., .45, 1.)
    col = g.tone(g.mix(r3, (.765, .740, .700), (.755, .702, .625)), (r2 - .5) * .15 + 1)
    crystals = g.noise(s.P, 19., 5., .72)
    col = g.tone(col, (crystals - .5) * s.mid * .34 + 1)
    col = g.mix(cloud * .62, col, (.450, .465, .475))
    lx, ly, lz = g.split(lean)
    bands = g.noise(g.xyz(lx * 5.2, ly * 5.2, lz * .9), 1., 5., .62, .5)
    col = g.mix(g.ease(bands, .47, .72) * g.ease(r2, .1, .9, .60, 1.) * p['Clouding'] * .70, col, (.375, .385, .392))
    warm = g.noise(q, 1.25, 5., .66, .6)
    col = g.mix(g.ease(warm, .48, .74) * p['Patina'] * .46, col, (.660, .560, .420))
    # Hairlines ride the edge of the clouding instead of forming a crack network.
    line = g.noise(lean, 1.5, 4., .52, 1.2)
    hair = g.ease(g.math('ABSOLUTE', line - .5), .026, .0) * g.ease(drift, .46, .62) * g.ease(r3, .3, .8)
    col = g.mix(hair * p['Clouding'] * .52, col, (.330, .318, .300))
    fleck = g.cells(s.P, 17.)
    tan = g.ease(g.val(fleck.outputs['Distance']), .075, .02) * g.ease(g.noise(s.P, 1.1, 2.), .55, .7)
    col = g.mix(tan * .45, col, (.500, .360, .215))

    bevel = rounded(g, s, .006)
    col = g.mix(crevice * p['Patina'] * .60, col, (.500, .395, .275))
    col = g.mix(g.ease(edge, .022, .0) * .28, col, (.500, .420, .320))
    col = g.mix(joint * .80, col, (.215, .165, .115))
    col = g.mix((splash * .30 + ledge * .16) * p['Patina'], col, (.560, .455, .335))
    col = g.mix(runoff * p['Patina'] * .20, col, (.455, .435, .400))

    # Every slab is polished and set by hand, so each one reflects slightly differently.
    wave = g.noise(s.P, 5., 2.)
    crystal = g.noise(s.fine, 430., 1., .6)
    height = g.ease(edge, p['Joint width'] * 1.5, 0., 0., -.0009)
    height = height + (cx * (r1 - .5) + cy * (r2 - .5)) * .0030 + (wave - .5) * .00085
    height = height + (crystal - .5) * .00004 * s.near
    normal = relief(g, height, bevel)
    scuff = g.noise(s.P, 2.6, 5., .65)
    rough = p['Roughness'] + g.ease(scuff, .35, .75) * .13 + cloud * .03 + crevice * .22 + joint * .3 + ledge * .06

    bsdf = g.node('BsdfPrincipled', {
        'Base Color': col, 'Roughness': rough, 'IOR': 1.50, 'Normal': normal, 'Diffuse Roughness': .15,
        'Subsurface Weight': p['Translucency'], 'Subsurface Scale': p['Scatter depth'],
        # Jensen et al. 2001, marble. 1.2 mm gives the measured glow width at this base colour.
        'Subsurface Radius': (1., .83, .72)}, subsurface_method='RANDOM_WALK')
    return cheap_bounce(g, s, bsdf.outputs[0], (.775, .745, .700))


def plaster(g, p):
    """Polished shell-lime plaster (chunam). Slender mouldings on marble halls get gold leaf."""
    s = Surface(g)
    crevice, splash, runoff, ledge = weathering(g, s, None)
    own = g.vec('ADD', s.P, g.vec('SCALE', g.white(g.xyz(s.object * 991, .5, .5)), scale=31.))
    cloud = g.noise(own, .8, 5., .6)
    trowel = g.noise(g.vec('MULTIPLY', own, (1., 1., 2.2)), 4.5, 3., .55, .6)
    patch = g.noise(own, .22, 4., .62, .4)
    col = g.vec('MULTIPLY', g.tone((.665, .590, .470), g.ease(cloud, .25, .75, .84, 1.10)), p['Tint'])
    col = g.mix(g.ease(patch, .46, .66) * .42, col, (.560, .455, .320))
    col = g.mix(g.ease(trowel, .52, .8) * .22, col, (.760, .700, .590))
    col = g.mix(crevice * .55, col, (.430, .310, .200))
    col = g.mix(splash * .38, col, (.430, .300, .195))
    col = g.mix(runoff * .55, col, (.360, .295, .220))
    col = g.mix(ledge * .25, col, (.470, .350, .235))
    bevel = rounded(g, s, .010)
    normal = relief(g, (trowel - .5) * .0040 + (cloud - .5) * .006, bevel)
    rough = .36 + g.ease(cloud, .3, .7) * .20 + crevice * .2 + splash * .2
    bsdf = g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'IOR': 1.50, 'Normal': normal,
                                     'Diffuse Roughness': .4})
    # Leaf over red bole: overlapping squares, thin on the arrises.
    leaf = g.white(g.vec('FLOOR', g.vec('SCALE', s.P, scale=11.)))
    thin = g.ease(g.noise(s.P, 26., 5., .7), .60, .78)
    gold = g.mix(thin * .55, g.tone((1., .640, .230), g.split(leaf)[0] * .16 + .84), (.300, .110, .045))
    gold = g.mix(crevice * .45, gold, (.240, .110, .040))
    gilt = g.node('BsdfPrincipled', {'Base Color': gold, 'Metallic': .86 - thin * .6, 'Normal': normal,
                                     'Roughness': g.split(leaf)[1] * .08 + trowel * .16 + thin * .2 + .26})
    full = g.node('MixShader', {0: s.panel, 1: gilt.outputs[0], 2: bsdf.outputs[0]})
    mean = g.mix(s.panel, (.80, .50, .18), g.vec('MULTIPLY', (.62, .54, .42), p['Tint']))
    return cheap_bounce(g, s, full.outputs[0], mean)


def water(g, p):
    """Three waters from one material: clear canals, the silty river and moat, and falling water."""
    s = Surface(g)
    t = p['Time']
    up = (0, 0, 1)

    # Canal. The bed is found by refracting the view ray, so it slides under the ripples.
    fine = g.noise(s.P, 6.5, 3., .55, .4, w=t)
    swell = g.noise(s.P, 1.6, 1., .4, w=t * .6)
    ripple = relief(g, (fine * .0040 + swell * .010) * p['Ripple'], up)
    calm = relief(g, swell * p['Ripple'] * .011, up)
    view = g.vec('SCALE', s.incoming, scale=-1.)
    bent = g.node('VectorMath', {0: view, 1: calm, 'Scale': 1 / 1.333}, operation='REFRACT').outputs['Vector']
    slope = g.math('MAXIMUM', g.math('ABSOLUTE', g.split(bent)[2]), .25)
    path = p['Depth'] / slope
    bed = g.vec('ADD', s.P, g.vec('SCALE', bent, scale=path))
    bx, by, _ = g.split(bed)
    tile = g.node('TexBrick', {'Vector': bed, 'Color1': (.66, .625, .565), 'Color2': (.55, .525, .475),
                               'Mortar': (.30, .265, .20), 'Scale': 1., 'Mortar Size': .014, 'Mortar Smooth': 1.,
                               'Brick Width': .62, 'Row Height': .62}).outputs[0]
    silt = g.ease(g.noise(bed, .55, 5., .6), .45, .75)
    floor = g.mix(silt * .38, tile, (.300, .270, .170))
    # Sunlight focused by the ripples.
    warp = g.vec('ADD', g.xyz(bx, by, t * .35), g.tone(g.node('TexNoise', {'Vector': bed, 'Scale': 2.1, 'Detail': 1.}).outputs['Color'], .55))
    glow = 0.
    for size, width, gain in ((2.7, .17, .62), (4.3, .12, .46)):
        web = g.val(g.cells(warp, size, 'DISTANCE_TO_EDGE').outputs['Distance'])
        glow = g.ease(web, width, 0.) ** 1.8 * gain + glow
    floor = g.tone(floor, glow + .84)
    # Pope and Fry absorption per metre, along the view path and back up to the sun.
    lit = path + p['Depth'] * 1.35
    clear = g.xyz(*[g.math('EXPONENT', lit * -k) for k in (.30, .062, .030)])
    murk = 1 - g.math('EXPONENT', lit * p['Turbidity'] * -1)
    canal = g.mix(murk, g.vec('MULTIPLY', floor, clear), (.085, .125, .082))

    # River and moat: suspended silt hides the bed within a few hand-breadths.
    reach = g.noise(g.vec('MULTIPLY', s.P, (1., .28, 1.)), .012, 5., .6, .5)
    river = g.mix(g.ease(reach, .3, .7), (.098, .118, .076), (.178, .168, .108))
    gust = g.ease(g.noise(g.vec('MULTIPLY', s.P, (1., .45, 1.)), .021, 4., .62), .38, .68)
    chop = g.noise(g.vec('MULTIPLY', s.P, (1., .55, 1.)), 1.15, 4., .62, .3, w=t) * .085 + g.noise(s.P, .22, 2., w=t * .5) * .20
    waves = relief(g, chop * p['Ripple'] * s.mid * (gust * .8 + .2), up)

    deep = g.math('LESS_THAN', s.z, -7.)
    body = g.mix(deep, canal, river)
    nmix = g.node('Mix', data_type='VECTOR')
    for key, value in (('Factor_Float', deep), ('A_Vector', ripple), ('B_Vector', waves)):
        g.put(next(k for k in nmix.inputs if k.identifier == key), value)
    normal = next(k for k in nmix.outputs if k.identifier == 'Result_Vector')
    skin = g.node('BsdfGlossy' if hasattr(bpy.types, 'ShaderNodeBsdfGlossy') else 'BsdfAnisotropic',
                  {'Color': (1, 1, 1), 'Roughness': deep * (gust * .10 + .03) + .025, 'Normal': normal})
    pool = g.node('MixShader', {0: g.node('Fresnel', {'IOR': 1.333, 'Normal': normal}).outputs[0],
                                1: g.node('BsdfDiffuse', {'Color': body, 'Normal': up}).outputs[0], 2: skin.outputs[0]})

    # Jets and falls: broken strands of aerated water, mostly see-through.
    strand = g.noise(g.vec('ADD', g.vec('MULTIPLY', s.P, (38., 38., 7.)), g.xyz(0., 0., t * 9.)), 1., 3., .65)
    foam = g.node('BsdfPrincipled', {'Base Color': (.86, .91, .93), 'Roughness': .12, 'IOR': 1.333,
                                     'Transmission Weight': .55})
    spray = g.node('MixShader', {0: g.ease(strand, .36, .66, .10, .80), 1: g.node('BsdfTransparent').outputs[0], 2: foam.outputs[0]})
    return g.node('MixShader', {0: s.panel, 1: spray.outputs[0], 2: pool.outputs[0]}).outputs[0]


def turf(g, p):
    """Irrigated herbage over dark soil. A mown lawn would be a later fashion."""
    s = Surface(g)
    clump = g.noise(s.P, 5.5, 5., .68, .5)
    patch = g.noise(s.P, .33, 5., .62, .4)
    layers = []
    for size, width in ((15., 125.), (27., 210.)):
        tuft = g.cells(s.P, size)
        a, b, _ = g.split(tuft.outputs['Color'])
        fx, fy, _ = g.split(s.fine)
        c, d = g.math('COSINE', a * 6.283), g.math('SINE', a * 6.283)
        strand = g.noise(g.xyz((fx * c + fy * d) * width, (fy * c - fx * d) * width * .085, b * 40), 1., 2., .6)
        layers.append((g.ease(strand, .30, .72) * (b * .6 + .4), b))
    (one, b1), (two, b2) = layers
    blade = g.math('MAXIMUM', one, two * .85)
    kind = g.pick(g.math('GREATER_THAN', one, two * .85), b2, b1)
    col = g.ramp(kind * .55 + clump * .55, [(.18, (.070, .135, .018)), (.45, (.125, .205, .030)),
                                           (.68, (.205, .260, .048)), (.90, (.370, .345, .110))])
    col = g.tone(col, g.ease(blade, .02, .75, .24, 1.55) * g.ease(clump, .3, .7, .72, 1.2))
    col = g.mix(g.ease(patch, .54, .74) * .62, col, g.tone((.250, .205, .088), blade * 1.5 + .25))
    soil = g.ease(g.noise(s.P, 1.35, 6., .66), .60, .70)
    col = g.mix(soil * .70, col, (.098, .062, .034))
    flower = g.cells(s.P, 9.)
    bloom = g.ease(g.val(flower.outputs['Distance']), .060, .035) * g.ease(patch, .50, .36) * s.mid
    fx = g.split(flower.outputs['Color'])[0]
    col = g.mix(bloom * .85, col, g.ramp(fx, [(.0, (.62, .60, .55)), (.45, (.30, .16, .50)), (.8, (.12, .14, .45))]))
    height = clump * .030 + blade * .016 * s.mid - soil * .02
    bsdf = g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': .72, 'Diffuse Roughness': .6, 'Specular IOR Level': .25,
                                     'Sheen Weight': .22, 'Sheen Roughness': .45, 'Sheen Tint': (.62, .72, .35),
                                     'Normal': relief(g, height, s.N, .75)})
    return cheap_bounce(g, s, bsdf.outputs[0], (.110, .150, .036))


def earth(g, p):
    """Trodden Delhi loam, or cracked river silt when Silt is 1."""
    s = Surface(g)
    broad = g.noise(s.P, .045, 5., .60, .5)
    mid = g.noise(s.P, .62, 6., .62, .3)
    fine = g.noise(s.P, 21., 5., .70)
    dry = g.mix(p['Silt'], (.405, .275, .162), (.395, .315, .215))
    damp = g.mix(p['Silt'], (.270, .180, .108), (.262, .208, .140))
    grit = g.noise(s.fine, 130., 3., .75)
    clod = g.noise(s.P, 6.5, 9., .74, .25)
    col = g.mix(g.ease(broad * .60 + mid * .40, .36, .66), damp, dry)
    col = g.tone(col, g.ease(clod, .30, .70, .58, 1.34) * g.ease(fine, .22, .80, .74, 1.24) * ((grit - .5) * s.mid * 1.5 + 1))
    keep = 0.
    for size, rarity in ((11., .86), (27., .66)):
        stone = g.cells(s.P, size)
        a, b, _ = g.split(stone.outputs['Color'])
        here = g.ease(g.val(stone.outputs['Distance']) + (fine - .5) * .16, .27, .20) * g.ease(a, rarity, rarity + .05) * s.mid
        col = g.mix(here * .8, col, g.ramp(b, [(0., (.20, .13, .09)), (.6, (.40, .29, .20)), (1., (.55, .48, .40))]))
        keep = here * (.25 / size) + keep
    scrub = g.ease(g.noise(s.P, .17, 6., .70), .55, .72) * g.ease(g.noise(s.P, 3.3, 5., .72), .47, .62)
    col = g.mix(scrub * .60, col, g.tone((.165, .158, .062), fine + .5))
    crack = g.val(g.cells(s.P, 2.7, 'DISTANCE_TO_EDGE').outputs['Distance'])
    crack = g.ease(crack, .030, .0) * p['Silt'] * g.ease(mid, .5, .68) * s.mid * g.ease(s.z, -6., -9.)
    col = g.mix(crack * .7, col, (.080, .058, .036))
    height = mid * .020 + clod * .034 + fine * .012 * s.mid + grit * .0030 * s.near + keep - crack * .016 + scrub * .02
    bsdf = g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': .92, 'Diffuse Roughness': 1., 'Specular IOR Level': .2,
                                     'Normal': relief(g, height, s.N, .8)})
    return cheap_bounce(g, s, bsdf.outputs[0], g.mix(p['Silt'], (.300, .207, .127), (.310, .245, .165)))


def leaf(g, p):
    """Every leaf and every tree gets its own tone. Light passes through the blade."""
    s = Surface(g)
    age = g.math('FRACT', s.island * 7.13 + s.object * 3.7)
    col = g.vec('MULTIPLY', p['Colour'], g.ramp(age, [(0., (.55, .66, .60)), (.45, (.95, 1., .85)), (.84, (1.30, 1.18, .78)), (1., (2.3, 1.35, .55))]))
    hue = g.node('HueSaturation', {'Hue': g.ease(s.object, 0., 1., .478, .512), 'Saturation': .92,
                                   'Value': g.ease(g.math('FRACT', s.object * 5.31), 0., 1., .78, 1.22), 'Color': col}).outputs[0]
    vary = g.noise(s.P, 9., 3.)
    hue = g.tone(hue, vary * .8 + .6)
    gloss = g.node('BsdfPrincipled', {'Base Color': hue, 'Roughness': vary * .22 + .30, 'IOR': 1.45, 'Diffuse Roughness': .3,
                                      'Normal': relief(g, vary * .010, s.Ns)})
    through = g.node('BsdfTranslucent', {'Color': g.vec('MULTIPLY', hue, (1.55, 1.75, .55))})
    full = g.node('MixShader', {0: .36, 1: gloss.outputs[0], 2: through.outputs[0]})
    return full.outputs[0]


# ---------------------------------------------------------------- applying it

def plain_name(name):
    return re.sub(r'\.\d{3}$', '', re.sub(r'^MAT_', '', name)).strip().lower()


def find_materials(names):
    wanted = {n.lower(): v for n, v in names.items()}
    return [(m, wanted[plain_name(m.name)]) for m in bpy.data.materials
            if m.library is None and plain_name(m.name) in wanted]


def restore_material(mat):
    """Remove everything this script added and hand control back to the original output."""
    nt = mat.node_tree
    mine = [n for n in nt.nodes if n.name.startswith(PREFIX)]
    was_active = next((n['qm_was_active'] for n in mine if 'qm_was_active' in n), None)
    for n in mine:
        nt.nodes.remove(n)
    if was_active and was_active in nt.nodes:
        nt.nodes[was_active].is_active_output = True


def dress_material(mat, tree, values):
    """Drive the material from a second output. The first one keeps its links."""
    restore_material(mat)
    nt = mat.node_tree
    was_active = next((n.name for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), '')
    left = min((n.location.x for n in nt.nodes), default=0)
    top = max((n.location.y for n in nt.nodes), default=0) + 520
    grp = nt.nodes.new('ShaderNodeGroup')
    grp.node_tree, grp.name, grp.label, grp.width = tree, f'{TAG} shader', tree.name, 280
    grp.location = (left, top)
    for k, v in values.items():
        grp.inputs[k].default_value = (*v, 1) if hasattr(v, '__len__') else v
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.name = out.label = f'{TAG} output'
    out.location = (left + 340, top)
    out['qm_was_active'] = was_active
    nt.links.new(grp.outputs[0], out.inputs['Surface'])
    for n in nt.nodes:
        if n.type == 'OUTPUT_MATERIAL':
            n.is_active_output = n == out
    return grp


def shade_everything(scene):
    """Returns {material name: family} for the materials that were found and upgraded."""
    P = lambda d, lo=0., hi=2.: (d, lo, hi)
    stone_ui = {'Tint': P((1., 1., 1.)), 'Course height': P(.52, .05, 3), 'Block length': P(1.75, .1, 6),
                'Joint width': P(.006, 0, .05), 'Thin course': P(.26, 0, 1), 'Upright': P(.30, 0, 1),
                'Block variation': P(.74), 'Bedding': P(1.), 'Flecks': P(1.), 'Edge wear': P(.8), 'Dust': P(.8),
                'Runoff': P(.7), 'Relief': P(1., 0, 4), 'Roughness': P(.80, 0, 1)}
    marble_ui = {'Course height': P(.78, .05, 3), 'Block length': P(1.30, .1, 6), 'Joint width': P(.0034, 0, .05),
                 'Clouding': P(1.), 'Patina': P(.8), 'Roughness': P(.20, 0, 1), 'Translucency': P(.35, 0, 1),
                 'Scatter depth': P(.0012, 0, .05)}
    water_ui = {'Depth': P(.38, .01, 20), 'Turbidity': P(.22, 0, 20), 'Ripple': P(1., 0, 5), 'Time': P(0., -1e6, 1e6)}
    jobs = [
        ('sandstone', SANDSTONE, 'Red sandstone', stone_ui, sandstone),
        ('marble', MARBLE, 'Khas marble', marble_ui, marble),
        ('plaster', PLASTER, 'Shell-lime plaster', {'Tint': P((1., 1., 1.))}, plaster),
        ('water', WATER, 'Water', water_ui, water),
        ('turf', TURF, 'Garden turf', {}, turf),
        ('earth', EARTH, 'Earth', {'Silt': P(0., 0, 1)}, earth),
        ('leaf', LEAF, 'Leaf', {'Colour': P((.1, .15, .03))}, leaf),
    ]
    ui_name = {'tint': 'Tint', 'course': 'Course height', 'length': 'Block length', 'joint': 'Joint width',
               'thin': 'Thin course', 'upright': 'Upright', 'variation': 'Block variation', 'dust': 'Dust',
               'cloud': 'Clouding', 'rough': 'Roughness', 'silt': 'Silt'}
    done = {}
    for family, names, title, ui, build in jobs:
        found = find_materials(names)
        if not found:
            print(f'{TAG}: no {family} material found, skipped')
            continue
        try:
            tree = group(title, ui, build)
        except Exception as err:                # for example a node this Blender version lacks
            print(f'{TAG}: {family} shader could not be built, originals kept ({err})')
            continue
        for mat, opts in found:
            try:
                grp = dress_material(mat, tree, {ui_name[k]: v for k, v in opts.items()})
                if family == 'leaf':
                    grp.inputs['Colour'].default_value = mat.diffuse_color
                if family == 'water':
                    fps = scene.render.fps / scene.render.fps_base     # Time runs in seconds
                    grp.inputs['Time'].driver_add('default_value').driver.expression = f'frame / {fps:g}'
                done[mat.name] = family
            except Exception as err:            # one odd material must not stop the rest
                restore_material(mat)
                print(f'{TAG}: {mat.name} kept its original shader ({err})')
    return done


def read(coll, attr, width=1, kind=np.float32):
    a = np.empty(len(coll) * width, kind)
    coll.foreach_get(attr, a)
    return a.reshape(-1, width) if width > 1 else a


def outward_normals(me):
    """Face normals after recalculating a consistent winding. Marks the changed faces in qm_flip."""
    nrm = read(me.polygons, 'normal', 3)
    if me.attributes.get('qm_flip'):
        flip = read(me.attributes['qm_flip'].data, 'value', kind=bool)
    else:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        fixed = np.array([f.normal[:] for f in bm.faces], np.float32).reshape(-1, 3)
        bm.free()
        flip = (nrm * fixed).sum(1) < 0
        # An open sheet has no outside, so keep the side most of it already faces.
        n, area = len(nrm), read(me.polygons, 'area')
        a, b, _ = face_pairs(me)
        part = islands(n, a, b)
        rim = np.bincount(np.concatenate((a, b)), minlength=n) < read(me.polygons, 'loop_total', kind=np.int32)
        mostly = np.bincount(part, area * flip, n) > .5 * np.bincount(part, area, n)
        flip ^= ((np.bincount(part, rim, n) > 0) & mostly)[part]
        me.attributes.new('qm_flip', 'BOOLEAN', 'FACE').data.foreach_set('value', flip)
    return np.where(flip[:, None], -nrm, nrm)


def face_pairs(me):
    """Pairs of faces sharing an edge that has exactly two faces, plus that edge's index."""
    loop_edge = read(me.loops, 'edge_index', kind=np.int32)
    loop_face = np.repeat(np.arange(len(me.polygons)), read(me.polygons, 'loop_total', kind=np.int32))
    order = np.argsort(loop_edge, kind='stable')
    e, f = loop_edge[order], loop_face[order]
    count = np.bincount(e, minlength=len(me.edges))
    first = np.concatenate(([0], np.cumsum(count)[:-1]))
    two = np.flatnonzero(count == 2)
    return f[first[two]], f[first[two] + 1], two


def islands(n, a, b):
    """Connected components of n items joined by pairs (a, b)."""
    lab = np.arange(n)
    while True:
        low = np.minimum(lab[a], lab[b])
        new = lab.copy()
        np.minimum.at(new, a, low)
        np.minimum.at(new, b, low)
        new = new[new]
        if np.array_equal(new, lab):
            return lab
        lab = new


def extent(lab, values, faces):
    lo, hi = np.full(lab.max() + 1, np.inf), np.full(lab.max() + 1, -np.inf)
    np.minimum.at(lo, lab[faces], values)
    np.maximum.at(hi, lab[faces], values)
    return hi - lo


def mark_panels(families, scales):
    """Write qm_carved on every mesh that uses an upgraded stone, plaster or water material."""
    n_mesh = 0
    for me in bpy.data.meshes:
        fam = [families.get(m.name) if m else None for m in me.materials]
        if not any(f in ('sandstone', 'marble', 'plaster', 'water') for f in fam) or me.library or not me.polygons:
            continue
        try:
            carved = ~flat_faces(me, fam, scales.get(me, 1.))
            old = me.attributes.get('qm_carved')
            if old:
                me.attributes.remove(old)
            me.attributes.new('qm_carved', 'FLOAT', 'FACE').data.foreach_set('value', carved.astype(np.float32))
            n_mesh += 1
        except Exception as err:
            print(f'{TAG}: {me.name} shaded without a mask ({err})')
    return n_mesh


def flat_faces(me, fam, scale):
    """Stone: flat faces big enough to be coursed. Water: level sheets, not jets.
    Plaster: everything except slender mouldings on marble halls, which are gilded."""
    slot = np.minimum(read(me.polygons, 'material_index', kind=np.int32), len(fam) - 1)
    wet = np.array([f == 'water' for f in fam])[slot]
    nrm, area = outward_normals(me), read(me.polygons, 'area')
    a, b, _ = face_pairs(me)
    same = slot[a] == slot[b]
    flat = (nrm[a] * nrm[b]).sum(1) > .9995
    co = read(me.vertices, 'co', 3) * scale
    lf = np.repeat(np.arange(len(area)), read(me.polygons, 'loop_total', kind=np.int32))
    pts = co[read(me.loops, 'vertex_index', kind=np.int32)]

    lab = islands(len(area), a[same & flat], b[same & flat])
    level = abs(nrm[:, 2]) > .75
    side = np.stack([-nrm[:, 1], nrm[:, 0]], 1)
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    u = np.where(level[lf], pts[:, 0], (pts[:, :2] * side[lf]).sum(1))
    v = np.where(level[lf], pts[:, 1], pts[:, 2])
    w, h = extent(lab, u, lf), extent(lab, v, lf)
    area = area * scale ** 2
    total = np.bincount(lab, area, len(w))
    slab = np.array([f == 'marble' and 'aving' not in m.name for f, m in zip(fam, me.materials)])[slot]
    size, flat_area = np.minimum(w, h)[lab], total[lab]
    panel = np.where(slab, (size >= 1.25) & (flat_area >= 2.6), (size >= .42) & (flat_area >= .45))
    # Finely faceted curves chain into one island. Coursing breaks up on those, so leave them plain.
    mean = np.stack([np.bincount(lab, nrm[:, k] * area, len(w)) for k in range(3)], 1) / np.maximum(total, 1e-9)[:, None]
    panel &= np.linalg.norm(mean, axis=1)[lab] > .9995

    lime = np.array([f == 'plaster' for f in fam])[slot]
    body = islands(len(area), a[same], b[same]) if wet.any() or lime.any() else None
    if lime.any():
        stone = np.array([f == 'marble' for f in fam])[slot]
        size3 = np.sort(np.stack([extent(body, pts[:, k], lf) for k in range(3)]), axis=0)
        slender = (size3[1] < .24)[body] & (area[stone].sum() > .2 * area.sum())
        panel = np.where(lime, ~slender, panel)
    if wet.any():                           # whole bodies of water: level sheet or jet?
        top = np.bincount(body, area * (abs(nrm[:, 2]) > .9), len(area))
        tall = extent(body, pts[:, 2], lf)
        pool = (top > .3 * np.bincount(body, area, len(area))) & (np.append(tall, np.zeros(len(area) - len(tall))) < .6)
        panel = np.where(wet, pool[body], panel)
    return panel.astype(bool)


def bevel_width(me, families, scale):
    """Largest safe arris for this mesh in its own units, or 0 when it should not be bevelled."""
    if BEVEL_SKIP.search(me.name) or me.shape_keys or me.library or not me.polygons:
        return 0.
    fam = [families.get(m.name) if m else None for m in me.materials]
    if not fam:
        return 0.
    slot = np.minimum(read(me.polygons, 'material_index', kind=np.int32), len(fam) - 1)
    area = read(me.polygons, 'area')
    share = {k: area[np.array([f == k for f in fam])[slot]].sum() / max(area.sum(), 1e-9) for k in BEVEL_WIDTH}
    if sum(share.values()) < .5:
        return 0.
    a, b, edge = face_pairs(me)
    nrm = outward_normals(me)
    sharp = edge[(nrm[a] * nrm[b]).sum(1) < math.cos(BEVEL_ANGLE)]
    if not len(sharp):
        return 0.
    ends = read(me.edges, 'vertices', 2, np.int32)
    co = read(me.vertices, 'co', 3)
    # The modifier clamps the whole mesh to its tightest corner, so look at every edge that
    # touches a bevelled one, not only at the bevelled edges themselves.
    touched = np.zeros(len(co), bool)
    touched[ends[sharp]] = True
    near = ends[touched[ends].any(1)]
    shortest = np.linalg.norm(co[near[:, 0]] - co[near[:, 1]], axis=1).min()
    width = min(BEVEL_WIDTH[max(share, key=share.get)] / scale, shortest * .45)
    return width if width * scale >= BEVEL_MIN else 0.


def prepare_tree():
    """Geometry Nodes group that makes a mesh safe to bevel, without editing the mesh itself.

    1. Turn inside-out faces round. Bevel pushes an edge outward where two windings disagree.
    2. Shade smooth below SMOOTH_ANGLE. Hardened and weighted normals are ignored on flat faces.
    3. Shift each loose part by up to SEAT on each axis. Overlapping parts share exact planes
       (frame corners, parapet ends), and Cycles then shadows one face with the other in black.
    """
    t = bpy.data.node_groups.new(f'{TAG} Prepare', 'GeometryNodeTree')
    t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    new, link = t.nodes.new, t.links.new
    part, offset, move = new('GeometryNodeInputMeshIsland'), new('ShaderNodeCombineXYZ'), new('GeometryNodeSetPosition')
    for axis, k in enumerate((.6180, .7549, .5698)):     # neighbouring part numbers land far apart
        step, half = new('ShaderNodeMath'), new('ShaderNodeMath')
        step.operation, half.operation = 'MULTIPLY', 'WRAP'
        step.inputs[1].default_value = k * SEAT * 2
        half.inputs[1].default_value, half.inputs[2].default_value = SEAT, -SEAT
        link(part.outputs['Island Index'], step.inputs[0])
        link(step.outputs[0], half.inputs[0])
        link(half.outputs[0], offset.inputs[axis])
    wrong, turn = new('GeometryNodeInputNamedAttribute'), new('GeometryNodeFlipFaces')
    wrong.data_type = 'BOOLEAN'
    wrong.inputs['Name'].default_value = 'qm_flip'
    link(next(s for s in wrong.outputs if s.type == 'BOOLEAN' and s.name == 'Attribute'), turn.inputs['Selection'])
    faces, edges = new('GeometryNodeSetShadeSmooth'), new('GeometryNodeSetShadeSmooth')
    edges.domain = 'EDGE'
    angle, soft = new('GeometryNodeInputMeshEdgeAngle'), new('FunctionNodeCompare')
    soft.operation = 'LESS_THAN'
    soft.inputs[1].default_value = SMOOTH_ANGLE
    shared, pair, both = new('GeometryNodeInputMeshEdgeNeighbors'), new('FunctionNodeCompare'), new('FunctionNodeBooleanMath')
    pair.data_type, pair.operation = 'INT', 'EQUAL'     # edges with 1 or 3 faces have no angle: keep them sharp
    count = [s for s in pair.inputs if s.enabled]
    count[1].default_value = 2
    link(shared.outputs['Face Count'], count[0])
    link(angle.outputs['Unsigned Angle'], soft.inputs[0])
    link(soft.outputs[0], both.inputs[0])
    link(pair.outputs[0], both.inputs[1])
    link(both.outputs[0], edges.inputs['Shade Smooth'])
    link(new('NodeGroupInput').outputs[0], turn.inputs[0])
    link(turn.outputs[0], faces.inputs[0])
    link(faces.outputs[0], edges.inputs[0])
    link(edges.outputs[0], move.inputs['Geometry'])
    link(offset.outputs[0], move.inputs['Offset'])
    link(move.outputs[0], new('NodeGroupOutput').inputs[0])
    return t


def dress_mesh(ob, prepare, width):
    ob.modifiers.new(f'{TAG} Prepare', 'NODES').node_group = prepare
    if width:
        add_bevel(ob, width)


def add_bevel(ob, width):
    b = ob.modifiers.new(f'{TAG} Bevel', 'BEVEL')
    b.limit_method, b.angle_limit = 'ANGLE', BEVEL_ANGLE
    b.width, b.segments, b.profile = width, 2, .5
    b.use_clamp_overlap, b.harden_normals = True, True
    b.miter_outer = 'MITER_ARC'
    w = ob.modifiers.new(f'{TAG} Weighted Normal', 'WEIGHTED_NORMAL')
    w.mode, w.weight, w.keep_sharp = 'FACE_AREA', 50, True


def instance_tree(master):
    """Geometry Nodes group that replaces an object by an instance of its bevelled master."""
    t = bpy.data.node_groups.new(master.name, 'GeometryNodeTree')
    t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    info = t.nodes.new('GeometryNodeObjectInfo')
    info.inputs['Object'].default_value = master
    info.inputs['As Instance'].default_value = True
    out = t.nodes.new('NodeGroupOutput')
    out.location.x = 260
    t.links.new(info.outputs['Geometry'], out.inputs[0])
    return t


def users_by_mesh(scene):
    users = {}
    for ob in scene.objects:
        if ob.type == 'MESH' and ob.library is None:
            users.setdefault(ob.data, []).append(ob)
    return users


def mesh_scales(users):
    """Median object scale per mesh, so sizes can be judged in real metres."""
    return {me: float(np.median([abs(s) for ob in obs for s in ob.matrix_world.to_scale()])) or 1.
            for me, obs in users.items()}


def modifier_targets(scene):
    """Objects that other objects read as geometry (Boolean cutters, Shrinkwrap targets, parents)."""
    used = {ob.parent for ob in scene.objects if ob.parent and ob.parent_type != 'OBJECT'}
    for ob in scene.objects:
        for md in ob.modifiers:
            used |= {getattr(md, p.identifier) for p in md.bl_rna.properties
                     if p.type == 'POINTER' and isinstance(getattr(md, p.identifier), bpy.types.Object)}
    return used


def bevel_everything(scene, families, users, scales):
    targets = modifier_targets(scene)
    report = {'bevelled': 0, 'fine': 0, 'masters': 0, 'instanced': 0}
    try:
        masters, prepare = None, prepare_tree()
    except Exception as err:                    # for example a node this Blender version lacks
        print(f'{TAG}: bevels skipped, materials are done ({err})')
        return report
    for me, obs in users.items():
        try:
            if not any(m and families.get(m.name) in BEVEL_WIDTH for m in me.materials):
                continue
            size = [abs(s) for s in obs[0].matrix_world.to_scale()]
            even = max(size) < 1.2 * max(min(size), 1e-9)     # a stretched object would get a lopsided bevel
            width = bevel_width(me, families, scales[me]) if even else 0.
            report['bevelled' if width else 'fine'] += 1
            obs = [ob for ob in obs if ob not in targets]
            # An instance would drop an object's own modifiers and material overrides: bevel those directly.
            own = [ob for ob in obs if len(ob.modifiers) or any(s.link == 'OBJECT' for s in ob.material_slots)]
            obs = [ob for ob in obs if ob not in own]
            if len(obs) == 1:
                own, obs = own + obs, []
            for ob in own:
                dress_mesh(ob, prepare, width)
            if not obs:
                continue
            if masters is None:
                masters = bpy.data.collections.new(f'{TAG} Bevel masters')
                scene.collection.children.link(masters)
                masters.hide_render = masters.hide_viewport = True
            master = bpy.data.objects.new(f'{TAG} master | {me.name}', me)
            masters.objects.link(master)
            dress_mesh(master, prepare, width)
            tree = instance_tree(master)
            for ob in obs:
                ob.modifiers.new(f'{TAG} Bevelled instance', 'NODES').node_group = tree
            report['masters'] += 1
            report['instanced'] += len(obs)
        except Exception as err:
            print(f'{TAG}: {me.name} not bevelled ({err})')
    return report


def revert(scene):
    for ob in bpy.data.objects:
        for md in [m for m in ob.modifiers if m.name.startswith(PREFIX)]:
            ob.modifiers.remove(md)
        if 'qm_chunam' in ob:
            del ob['qm_chunam']
    for col in [c for c in bpy.data.collections if c.name.startswith(PREFIX)]:
        for ob in list(col.objects):
            if ob.name.startswith(PREFIX):
                bpy.data.objects.remove(ob)
            elif len(ob.users_collection) == 1:
                scene.collection.objects.link(ob)       # someone else's object: keep it
        bpy.data.collections.remove(col)
    for mat in bpy.data.materials:
        if mat.library is None and mat.node_tree and any(n.name.startswith(PREFIX) for n in mat.node_tree.nodes):
            nt = mat.node_tree
            if nt.animation_data:
                for d in [d for d in nt.animation_data.drivers if f'"{PREFIX}' in d.data_path]:
                    nt.animation_data.drivers.remove(d)
            restore_material(mat)
    for t in [t for t in bpy.data.node_groups if t.name.startswith(PREFIX) and t.library is None]:
        bpy.data.node_groups.remove(t)
    for me in bpy.data.meshes:
        for name in ('qm_carved', 'qm_flip'):
            if me.library is None and me.attributes.get(name):
                me.attributes.remove(me.attributes[name])


def main():
    scene = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    revert(scene)                               # makes every run start from the original scene
    if MODE == 'REVERT':
        print(f'{TAG}: original materials and meshes restored')
        return
    families = shade_everything(scene)
    users = users_by_mesh(scene)
    scales = mesh_scales(users)
    panels = mark_panels(families, scales)
    bevels = bevel_everything(scene, families, users, scales)
    if CHUNAM_DIWAN_I_AM:
        for ob in scene.objects:
            if ob.type == 'MESH' and 'diwan i am' in ob.name.lower():
                ob['qm_chunam'] = CHUNAM_FROM
    bpy.context.view_layer.update()
    print(f'{TAG}: {len(families)} materials upgraded: ' + ', '.join(sorted(families)))
    print(f'{TAG}: masonry mask on {panels} meshes')
    print(f"{TAG}: {bevels['bevelled']} meshes bevelled, {bevels['fine']} left to the shader bevel "
          f"(too fine, flat, stretched or excluded by name)")
    print(f"{TAG}: {bevels['masters']} hidden masters feed {bevels['instanced']} linked duplicates")


main()
