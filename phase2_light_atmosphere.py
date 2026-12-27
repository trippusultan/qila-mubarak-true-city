"""Qila Mubarak, phase 2: golden-hour sun and sky, dust haze, evening smoke on the river, candles and lamps.

Run it from Blender's Text Editor (Alt+P) with the fort file open, or headless:
    blender -b "Qila Mubarak - Pavilions.blend" -P phase2_light_atmosphere.py
It works on the original file or on top of phase1_stone_water_bevel.py, in either order.

What it changes, and how to undo it
  World      A new World holds the physical sky and clouds. The original World is kept untouched.
  Sun        A new low sun lamp. The original sun is only switched off, not moved or edited.
  Haze       Two boxes of Principled Volume. A World volume would swallow the sun.
  Lamps      Candles, lanterns, torches and their lights, stood on the floors that are visible in the viewport.
  Settings   Render engine and view transform, only if they are not Cycles and AgX already.
             Exposure, look, resolution, samples and light bounces stay as they are.
  Undo       Set MODE = 'REVERT' and run again. Running 'APPLY' twice does not stack anything.

It never saves the file, moves an existing object or edits an existing collection.
Written for Blender 5.x and tested on 5.3.1. World axes: metres, +X east to the river, +Y north along the palace, +Z up.
"""
import math
import random

import bpy
from mathutils import Vector

MODE = 'APPLY'             # 'APPLY' or 'REVERT'
SUN_ELEVATION = 10.0       # degrees above the horizon. Strengths, clouds and haze glow below are set for about 10
# Degrees clockwise from +Y. Delhi in mid October, about 50 minutes before sunset, is 254.7 from true north.
# The palace stands about 3 degrees clockwise of true north, so take 3 off a true bearing.
SUN_BEARING = 252.0
SUN_STRENGTH = 8.2         # on this scene's scale. The haze takes about 15 %, so 6.9 arrives; the original afternoon sun was 6.12
SKY_STRENGTH = .13         # physical sky brought to the exposure this scene was built for
DISC = 2750.               # brightness of the sun's disc where a camera sees it; it adds next to no light
CLOUDS = .6                # 0 clear, 1 the full veil of high cloud. October skies here are mostly clear
VISIBILITY = 16000.        # metres at which dust and wood smoke hide a dark building; 0 switches the haze off
RIVER_HAZE = 1.            # strength of the low evening smoke along the Yamuna; 0 switches it off
HAZE_GLOW = .32            # radiance of deep haze from light scattered more than once; lower it with the sun
TAG = 'QM2'
PREFIX = TAG + ' '         # every datablock this script makes starts with this
KEEP = 'qm2_before'        # scene property that remembers the original settings

# Lamps and candles. "Recorded" follows Muhammad Salih (candles behind the falling water) and Sarkar (candles and
# golden lanterns in the Diwan-i-Khas). Both describe the hours after sunset, so lit this early they show a typical
# evening, not a dated one. The two-branched stand follows the night audience painted about 1635, Freer Gallery
# F1942.18a. No source read places lamps at the "supposed" spots; Bernier's rows of torches lit the imperial camp.
LAMPS = 1.                 # brightness of every flame and lamp added (seen flames never drop below .3); 0 adds none
# Gates, chhatris, both river towers, Diwan-i-Am, Rang Mahal, Khas Mahal, Mumtaz Mahal, bazaar, Hammam and mosque.
SUPPOSED_LAMPS = True
# kind, recorded, x, y and a height in open air above the floor it should stand on
SPOTS = [
    *(('Candlestick', True, 488 + i * 2.05, 83 + j * 2.3, 2.6) for i in (-1, 1) for j in (-1, 1)),
    *(('Candlestick', True, 488 + i * 6.4, 83 + j * 5.3, 2.6) for i in (-1, 1) for j in (-1, 1)),
    *(('Lantern', True, 488 + i * 6.4, 83 + j * 10.5, 2.6) for i in (-1, 1) for j in (-1, 1)),
    *(('Torch', False, x, k * 4.35, 2.) for x in (246.6, 265.4) for k in (-1, 1)),
    *(('Torch', False, x, k * 4.6, 2.) for x in (-12.5, 1.5) for k in (-1, 1)),
    *(('Candlestick', False, x, k * y, 2.8) for x, y in ((380.6, 5.0), (375.4, 6.2)) for k in (-1, 1)),
    *(('Candlestick', False, 488 + i * 5.6, j * 6.4, 2.6) for i in (-1, 1) for j in (-2, -1, 1, 2)),
    *(('Candlestick', False, 488 + i * 5.6, 43 + j * 4.46, 2.6) for i in (-1, 0, 1) for j in (-1, 1)),
    *(('Candlestick', False, 488 + i * 3.92, -149 + j * 4.26, 2.6) for i in (-1, 1) for j in (-1, 1)),
    *(('Lantern', False, 488 + i * 3.4, 129 + j * 3.4, 2.6) for i in (-1, 1) for j in (-1, 1)),
    *(('Lantern', False, 441.8, 129 + j * 4.2, 3.4) for j in (-1, 1)),
]
# Chhatris: x, y and a height inside the pavilion.
CHHATRIS = [
    *((488 + i * 8.83, 83 + j * 12.33, 10.2) for i in (-1, 1) for j in (-1, 1)),        # Diwan-i-Khas
    *((488 + i * 7.8, j * 21.8, 9.6) for i in (-1, 1) for j in (-1, 1)),                 # Rang Mahal
    *((408 + i * 5.06, y, 8.3) for i in (-1, 1) for y in (283.74, 163.26)),              # Sawan and Bhadon
    (501, 323, 18.6),                                                                    # Shah Burj
    (501, 43, 2.6),                                                                      # Muthamman Burj
]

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
    def __pow__(self, o): return self.g.math('POWER', self, o)
    __radd__, __rmul__ = __add__, __mul__


class Graph:
    def __init__(self, tree):
        self.tree, self.made = tree, []
        tree.nodes.clear()

    def node(self, kind, ins=(), **props):
        n = self.tree.nodes.new('ShaderNode' + kind)
        n.name = PREFIX + n.name
        self.made.append(n)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in dict(ins).items():
            self.put(n.inputs[k], v)
        return n

    def put(self, sock, v):
        if isinstance(v, Val):
            v = v.sock
        if isinstance(v, bpy.types.NodeSocket):
            self.tree.links.new(v, sock)
        elif hasattr(v, '__len__') and len(sock.default_value) == 4 and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def val(self, sock): return Val(self, sock)

    def math(self, op, a, b=0., c=0.):
        return self.val(self.node('Math', {0: a, 1: b, 2: c}, operation=op).outputs[0])

    def vec(self, op, a, b=(0, 0, 0), scale=None):
        n = self.node('VectorMath', {0: a, 1: b}, operation=op)
        if scale is not None:
            self.put(n.inputs['Scale'], scale)
        return self.val(n.outputs['Value']) if op == 'DOT_PRODUCT' else n.outputs['Vector']

    def xyz(self, x, y, z=0.): return self.node('CombineXYZ', {0: x, 1: y, 2: z}).outputs[0]
    def split(self, v): return [self.val(s) for s in self.node('SeparateXYZ', {0: v}).outputs]

    def ease(self, x, lo, hi, a=0., b=1.):
        """Smoothstep x from lo..hi to a..b."""
        n = self.node('MapRange', {0: x, 1: lo, 2: hi, 3: a, 4: b}, interpolation_type='SMOOTHSTEP')
        return self.val(n.outputs[0])

    def mix(self, f, a, b):
        n = self.node('Mix', data_type='RGBA', clamp_factor=True)
        # Identifiers are stable, the visible names repeat for every data type.
        for key, v in (('Factor_Float', f), ('A_Color', a), ('B_Color', b)):
            self.put(next(s for s in n.inputs if s.identifier == key), v)
        return next(s for s in n.outputs if s.identifier == 'Result_Color')

    def noise(self, v, scale=1., detail=2., rough=.5, warp=0.):
        return self.val(self.node('TexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail,
                                               'Roughness': rough, 'Distortion': warp}).outputs[0])

    def tidy(self):
        """Lay nodes out by distance from the output."""
        depth = {}
        def walk(n, d):
            if depth.get(n, -1) < d:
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
            n.location, n.hide = (-d * 190, -rows.get(d, 0) * 46), True
            rows[d] = rows.get(d, 0) + 1


# ---------------------------------------------------------------- sun and sky

def sun_vector():
    """Unit vector from the ground towards the sun."""
    e, b = math.radians(SUN_ELEVATION), math.radians(SUN_BEARING)
    return Vector((math.cos(e) * math.sin(b), math.cos(e) * math.cos(b), math.sin(e)))


def sun_colour():
    """Direct sunlight after its path through the air, measured from Blender's own sky model."""
    table = [(4, .478, .107), (6, .542, .160), (8, .603, .223), (10, .651, .283),
             (12, .687, .335), (16, .737, .418), (25, .795, .531)]
    e = min(max(SUN_ELEVATION, 4), 25)
    for (a, g0, b0), (b, g1, b1) in zip(table, table[1:]):
        if e <= b:
            t = (e - a) / (b - a)
            return 1., g0 + t * (g1 - g0), b0 + t * (b1 - b0)


def make_world(scene):
    world = bpy.data.worlds.new(PREFIX + 'Golden hour')
    if not world.node_tree:                     # Blender 5 always has one
        world.use_nodes = True
    g = Graph(world.node_tree)
    sky = g.node('TexSky')
    kinds = [i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items]
    sky.sky_type = next(k for k in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING', *kinds) if k in kinds)
    for key, value in dict(sun_elevation=math.radians(SUN_ELEVATION), sun_rotation=math.radians(SUN_BEARING),
                           altitude=216., air_density=1., aerosol_density=2.5, dust_density=2.5, ozone_density=1.,
                           sun_disc=False).items():
        if hasattr(sky, key):
            setattr(sky, key, value)
    ray = g.node('TexCoord').outputs['Generated']
    x, y, z = g.split(ray)
    # High cloud on a flat sheet, drawn out along the wind.
    height = g.math('MAXIMUM', z, 0.) + .07
    u, v = x / height, y / height
    along, across = u * .94 + v * .34, v * .94 - u * .34
    streak = g.noise(g.xyz(along * .30, across * 1.05), .85, 9., .62, .55)
    fine = g.noise(g.xyz(along * 1.1, across * 2.6), 2.1, 6., .62, .3)
    patch = g.noise(g.xyz(along * .7, across), .30, 2.)
    cover = g.ease(streak + (patch - .5) * .70 + (fine - .5) * .42, .44, .88) * g.ease(z, .015, .15)
    glow = g.math('MAXIMUM', g.vec('DOT_PRODUCT', ray, tuple(sun_vector())), 0.)
    # The disc is only there to be seen: the lamp does the lighting. The sky node's own disc would take four fifths
    # of the light samples however faint it is.
    disc = g.math('GREATER_THAN', glow, math.cos(math.radians(.545 / 2)))
    clear = g.mix(disc, sky.outputs[0], tuple(DISC * c for c in sun_colour()))
    lit = g.mix(glow ** 2.5, (10.4, 8.1, 6.9), (25., 15., 8.))
    colour = g.mix(cover * CLOUDS, clear, lit)
    # The model turns black just below the horizon, where this scene's plain runs out: carry the haze down.
    low = g.mix(glow ** 5., (4.4, 4.2, 4.2), (62., 44., 23.))
    colour = g.mix(g.ease(z, .008, -.004), colour, g.vec('SCALE', low, scale=g.ease(z, -.14, -.03, .10, 1.)))
    out = g.node('OutputWorld', {'Surface': g.node('Background', {'Color': colour, 'Strength': SKY_STRENGTH}).outputs[0]})
    out.is_active_output = True
    g.tidy()
    scene.world = scene[KEEP]['own_world'] = world


def make_sun(col):
    lamp = bpy.data.lights.new(PREFIX + 'Golden hour sun', 'SUN')
    lamp.energy, lamp.color, lamp.angle = SUN_STRENGTH, sun_colour(), .012
    ob = bpy.data.objects.new(lamp.name, lamp)
    ob.rotation_euler = sun_vector().to_track_quat('Z', 'Y').to_euler()
    ob.location = Vector((250, 0, 60)) + sun_vector() * 60
    col.objects.link(ob)


# ---------------------------------------------------------------- haze and mist

def air(name, density, colour, anisotropy, patchy=None):
    """A Principled Volume material. density is the extinction in 1/m.

    Light that bounces more than once inside the haze is not traced (the scene allows no volume bounces).
    Without it the haze would look grey against the sky, so a faint, warmer emission stands in.
    """
    mat = bpy.data.materials.new(PREFIX + name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, 'cycles') and hasattr(mat.cycles, 'emission_sampling'):
        mat.cycles.emission_sampling = 'NONE'
    g = Graph(mat.node_tree)
    if patchy:
        density = patchy(g, density)
    vol = g.node('VolumePrincipled', {'Color': colour, 'Density': density, 'Anisotropy': anisotropy,
                                       'Emission Color': (1., .86, .72), 'Emission Strength': density * HAZE_GLOW})
    g.node('OutputMaterial', {'Volume': vol.outputs[0]})
    g.tidy()
    return mat


def box(col, name, lo, hi, mat):
    v = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
    me = bpy.data.meshes.new(PREFIX + name)
    me.from_pydata(v, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    me.materials.append(mat)
    ob = bpy.data.objects.new(me.name, me)
    ob.display_type, ob.hide_select = 'BOUNDS', True
    if hasattr(ob, 'visible_raycast'):          # phase 1 stone feels for the ground with Raycast nodes
        ob.visible_raycast = False
    col.objects.link(ob)
    return ob


def make_haze(col):
    if VISIBILITY > 0:
        k = 3.912 / VISIBILITY                  # Koschmieder: contrast falls to 2 % at the visual range
        # Uniform density: Cycles solves that exactly outside the river smoke. A gradient is slower and noisier.
        lo, hi = Vector((-1400, -1500, -60)), Vector((1900, 1500, 120))
        box(col, 'Dust haze', lo, hi, air('Dust haze', k, (.97, .93, .87), .70))
        # A camera that stops seeing before the far side of the box would get a hole in the haze.
        for ob in bpy.context.scene.objects:
            if ob.type == 'CAMERA':
                p = ob.matrix_world.translation
                if ob.data.clip_end < Vector([max(abs(p[k] - lo[k]), abs(p[k] - hi[k])) for k in range(3)]).length:
                    print(f'{TAG}: raise "Clip End" of {ob.name}, it is shorter than the haze is deep')
    if RIVER_HAZE > 0:
        def wisps(g, k):
            p = g.node('NewGeometry').outputs['Position']
            _x, _y, h = g.split(p)
            n = g.noise(g.vec('MULTIPLY', p, (1, .45, 3.)), .021, 2., .5)
            return g.ease(n, .36, .72) * g.ease(h, -4.5, -15.) * k
        # Smoke of evening cooking fires. Bernier describes it over the imperial camp; over the river it is supposed.
        # Water mist would belong to dawn. Along the palace the near side lies inside the river wall and the floor under
        # the river bed. It is open at the two moat mouths and some 600 m beyond the fort. The top has no density.
        box(col, 'River haze', (502.5, -900, -20), (1150, 1000, -4), air('River haze', .0015 * RIVER_HAZE, (.97, .93, .87), .70, wisps))


# ---------------------------------------------------------------- lamps

class Shape:
    """Collects turned parts and rods into one mesh. Slots: 0 gilt, 1 flame, 2 wax, 3 cloth, 4 iron."""
    def __init__(self):
        self.v, self.f, self.slot, self.heat = [], [], [], []

    def turn(self, profile, at=(0, 0, 0), slot=0, n=16):
        """Spin a (radius, height) profile round the vertical through at."""
        first, lo, hi = len(self.v), min(h for _r, h in profile), max(h for _r, h in profile)
        for r, h in profile:
            for k in range(n):
                a = math.tau * k / n
                self.v.append((at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + h))
                self.heat.append((h - lo) / max(hi - lo, 1e-6))
        for i in range(len(profile) - 1):
            for k in range(n):
                a, b = first + i * n + k, first + i * n + (k + 1) % n
                self.f.append((a, b, b + n, a + n))
                self.slot.append(slot)
        return self

    def flame(self, at, size=.055, lean=(0, 0)):
        first = len(self.v)
        self.turn([(size * r, size * h) for r, h in ((.02, 0), (.13, .10), (.20, .26), (.19, .42), (.12, .64),
                                                     (.05, .85), (.005, 1.05))], at, 1, 10)
        for i in range(first, len(self.v)):     # bend the tip over, the foot stays put
            x, y, z = self.v[i]
            self.v[i] = x + lean[0] * size * self.heat[i] ** 2, y + lean[1] * size * self.heat[i] ** 2, z
        return self

    def rod(self, p, q, r=.005, slot=0):
        p, q = Vector(p), Vector(q)
        side = (q - p).orthogonal().normalized() * r
        up = (q - p).cross(side).normalized() * r
        first = len(self.v)
        for c in (p, q):
            self.v += [tuple(c + s) for s in (side, up, -side, -up)]
            self.heat += [0.] * 4
        self.f += [(first + k, first + (k + 1) % 4, first + 4 + (k + 1) % 4, first + 4 + k) for k in range(4)]
        self.slot += [slot] * 4
        return self

    def mesh(self, name, mats):
        me = bpy.data.meshes.new(PREFIX + name)
        me.from_pydata(self.v, [], self.f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', self.slot)
        me.polygons.foreach_set('use_smooth', [True] * len(self.f))
        me.attributes.new('qm_heat', 'FLOAT', 'POINT').data.foreach_set('value', self.heat)
        me.update()
        return me


def lamp_materials():
    def new(name):
        mat = bpy.data.materials.new(PREFIX + name)
        if not mat.node_tree:
            mat.use_nodes = True
        if hasattr(mat, 'cycles') and hasattr(mat.cycles, 'emission_sampling'):
            mat.cycles.emission_sampling = 'NONE'   # flames are only seen; the point lamps do the lighting
        return mat, Graph(mat.node_tree)
    gilt, g = new('Lamp gilding')
    grime = g.noise(g.node('TexCoord').outputs['Object'], 9., 4., .6)
    g.node('OutputMaterial', {0: g.node('BsdfPrincipled', {
        'Base Color': g.mix(grime, (.62, .36, .10), (.92, .62, .24)), 'Metallic': 1., 'Roughness': g.ease(grime, .3, .7, .24, .42)}).outputs[0]})
    g.tidy()
    flame, g = new('Flame')
    heat = g.val(g.node('Attribute', attribute_name='qm_heat').outputs['Fac'])
    colour = g.mix(g.ease(heat, .45, 1.), g.mix(g.ease(heat, .02, .24), (.05, .09, .45), (1., .42, .08)), (1., .27, .03))
    rim = g.val(g.node('LayerWeight', {'Blend': .35}).outputs['Facing'])
    glow = g.node('Emission', {'Color': colour, 'Strength': g.ease(heat, .0, .30, 1., 3.6) * max(LAMPS, .3)}).outputs[0]
    clear = g.node('BsdfTransparent').outputs[0]
    g.node('OutputMaterial', {0: g.node('MixShader', {0: g.ease(rim, .35, .95, .0, .9), 1: glow, 2: clear}).outputs[0]})
    g.tidy()
    wax, g = new('Candle wax')
    heat = g.val(g.node('Attribute', attribute_name='qm_heat').outputs['Fac'])
    g.node('OutputMaterial', {0: g.node('BsdfPrincipled', {
        'Base Color': (.60, .50, .34), 'Roughness': .42, 'Subsurface Weight': .25, 'Emission Color': (1., .46, .12),
        'Emission Strength': g.ease(heat, .45, 1., 0., 1.6) * LAMPS}).outputs[0]})
    g.tidy()
    cloth, g = new('Lantern cloth')
    heat = g.val(g.node('Attribute', attribute_name='qm_heat').outputs['Fac'])
    weave = g.noise(g.node('TexCoord').outputs['Object'], 60., 2.)
    glow = g.ease(heat, 0., .40, .55, 1.) * g.ease(heat, 1., .40, .35, 1.) * g.ease(weave, .2, .8, .82, 1.1)
    g.node('OutputMaterial', {0: g.node('Emission', {'Color': (1., .43, .105), 'Strength': glow * 3.2 * LAMPS}).outputs[0]})
    g.tidy()
    iron, g = new('Torch iron')
    g.node('OutputMaterial', {0: g.node('BsdfPrincipled', {'Base Color': (.045, .036, .030), 'Metallic': .6, 'Roughness': .55}).outputs[0]})
    g.tidy()
    return [gilt, flame, wax, cloth, iron]


class Lamps:
    """Places linked copies of a few lamp meshes, each kind with one shared light to tune."""
    def __init__(self, scene, col):
        self.scene, self.col, self.count, self.missed = scene, col, 0, []
        self.depsgraph = bpy.context.evaluated_depsgraph_get()
        mats = lamp_materials()
        stand = Shape().turn([(.0, .0), (.155, .0), (.16, .018), (.135, .035), (.13, .06), (.095, .075), (.075, .12), (.032, .17), (.024, .21),
                              (.050, .25), (.022, .29), (.018, .40), (.040, .46), (.018, .52), (.016, .62), (.032, .66), (.012, .70), (.0, .74)], n=20)
        arm = [(.02, .64), (.07, .625), (.12, .64), (.155, .68), (.165, .74)]
        for k in (-1, 1):                       # two arms in a U, one white candle on each
            for (a, b), (c, d) in zip(arm, arm[1:]):
                stand.rod((k * a, 0, b), (k * c, 0, d), .009)
            stand.turn([(.012, .73), (.048, .745), (.050, .755), (.020, .752), (.020, .785), (.0, .785)], (k * .165, 0, 0), n=14)
            stand.turn([(.0165, .78), (.0165, 1.0), (.012, 1.008), (.0, 1.004)], (k * .165, 0, 0), 2, 12).flame((k * .165, 0, 1.01), .062)
        lantern = Shape().turn([(.0, .0), (.15, .0), (.155, .02), (.145, .04), (.14, .04)])
        lantern.turn([(.137, .04), (.150, .14), (.150, .34), (.128, .46)], slot=3)
        lantern.turn([(.130, .455), (.140, .475), (.095, .53), (.035, .575), (.020, .61), (.030, .635), (.0, .67)])
        for k in range(8):
            c, s = math.cos(k * math.tau / 8), math.sin(k * math.tau / 8)
            lantern.rod((c * .152, s * .152, .03), (c * .152, s * .152, .47), .0045)
        torch = Shape().turn([(.0, .0), (.11, .0), (.11, .03), (.03, .06), (.017, .10), (.017, 1.58), (.05, 1.60), (.075, 1.68), (.080, 1.74),
                              (.070, 1.74), (.0, 1.70)], slot=4, n=10)
        for x, y, size, lean in ((0, 0, .54, (.22, .10)), (.045, .02, .36, (.55, -.1)), (-.04, .035, .30, (-.35, .3)), (.0, -.05, .40, (.1, -.45))):
            torch.flame((x, y, 1.69), size, lean)
        candle = Shape().turn([(.013, 0), (.013, .075), (.009, .08), (.0, .078)], slot=2, n=10).flame((0, 0, .080), .046)
        # mesh, watts, radius of the light, where the light sits: above stands and lanterns, so it does not bleach them.
        # The light of real flames would vanish at a daylight exposure. These lamps are boosted on purpose, from about
        # a thousand times for a niche candle to tens of thousands for the lanterns.
        self.kind = {'Candlestick': (stand, 34., .06, (0, 0, 1.42)), 'Lantern': (lantern, 34., .10, (0, 0, .95)),
                     'Chhatri lantern': (lantern, 90., .10, (0, 0, .95)),
                     'Torch': (torch, 110., .11, (0, 0, 1.95)), 'Niche candle': (candle, 3.2, .016, (0, 0, .105)),
                     'Oil flame': (Shape().flame((0, 0, 0), .050), 3.2, .018, (0, 0, .035)),
                     'Shop flame': (Shape().flame((0, 0, 0), .085), 22., .03, (0, 0, .06))}
        for name, (shape, watts, radius, at) in self.kind.items():
            light = bpy.data.lights.new(PREFIX + name, 'POINT')
            light.energy, light.shadow_soft_size, light.color = watts * LAMPS, radius, (1., .50, .155)      # about 3,000 K
            self.kind[name] = shape.mesh(name, mats), light, at

    def add(self, name, data, at, **props):
        ob = bpy.data.objects.new(f'{PREFIX}{name}', data)
        ob.location = at
        for k, v in props.items():
            setattr(ob, k, v)
        self.col.objects.link(ob)
        return ob

    def put(self, name, at, turn=0., size=1., lit=True):
        mesh, light, offset = self.kind[name]
        at = Vector(at)
        self.add(name, mesh, at, rotation_euler=(0, 0, turn), scale=(size,) * 3, visible_shadow=False)
        if lit:
            self.add(name + ' light', light, at + Vector(offset) * size, visible_volume_scatter=False)
        self.count += 1

    def look(self, at, direction, far=40.):
        hit, place, *_rest = self.scene.ray_cast(self.depsgraph, Vector(at), Vector(direction), distance=far)
        return place if hit else None

    def stand(self, name, x, y, z, roofed=False, **more):
        """Stand a lamp on the floor below z if there is open air around it."""
        around = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))
        ground = self.look((x, y, z), (0, 0, -1), 6.)
        if ground is None or roofed and self.look((x, y, z), (0, 0, 1), 14.) is None or \
           any(self.look((x, y, ground.z + h), d, .24) for h in (.35, 1.) for d in around):
            self.missed.append(f'{name} at {x:.1f}, {y:.1f}')
        else:
            self.put(name, ground, **more)


def make_lamps(scene, col):
    lamps = Lamps(scene, col)
    rng = random.Random(1670)
    for name, recorded, x, y, z in SPOTS:
        if recorded or SUPPOSED_LAMPS:
            lamps.stand(name, x, y, z, turn=rng.uniform(-.3, .3) + math.pi / 2)
    # Flames in lamps and niches that are already modelled, in the local coordinates of those meshes.
    niches = {'SM_Sawan | niches': ('Niche candle', True, [((i - 10.5) * .79, -.19, z + .176) for z in (1.07, 1.92, 2.77) for i in range(22)]),
              'SM_Mumtaz | frieze and lamp niche': ('Oil flame', False, [(0, -.223, 1.49)]),
              # Bazaar: eight flames on each copper ring, which has its light already, and one of each shop's two lamps.
              'SM_Chandeliers and display': ('Shop flame', False, [(.31 * math.cos(k * math.pi / 4), .31 * math.sin(k * math.pi / 4), 7.325)
                                                                   for k in range(8)] + [(1.55, 4.41 * k, 2.672) for k in (-1, 1)])}
    for ob in [o for o in scene.objects if not o.hide_render and not all(c.hide_render for c in o.users_collection)]:
        name, recorded, spots = niches.get(ob.name.split('.')[0], (None, None, ()))
        for spot in spots if recorded or SUPPOSED_LAMPS else ():
            lamps.put(name, ob.matrix_world @ Vector(spot), rng.uniform(0, 6.28), rng.uniform(.85, 1.15), lit=spot[2] < 7)
    if SUPPOSED_LAMPS:
        for x, y, z in CHHATRIS:
            lamps.stand('Chhatri lantern', x, y, z, roofed=True, size=1.25)
    print(f'{TAG}: {lamps.count} lamps and candles placed' + (', no room for ' + '; '.join(lamps.missed) if lamps.missed else ''))


# ---------------------------------------------------------------- remember, restore, run

def revert(scene):
    """Remove everything this script made and put the original settings back, in every scene that has it."""
    for s in [s for s in bpy.data.scenes if KEEP in s and s.library is None]:
        kept = s[KEEP]
        mine = s.world == kept['own_world'] if 'own_world' in kept else s.world and s.world.name.startswith(PREFIX)
        if s.world is None or mine:             # else someone chose another since
            s.world = kept.get('world')
        for key, attr in (('suns', 'hide_render'), ('suns_view', 'hide_viewport')):
            suns = kept[key]                    # pointers, so a renamed sun is still found; names in older files
            for ob in map(s.objects.get, suns.split('\n')) if isinstance(suns, str) else suns.values():
                if ob:
                    setattr(ob, attr, False)
        if 'engine' in kept:
            s.render.engine = kept['engine']
        if 'view_transform' in kept:
            s.view_settings.view_transform = kept['view_transform']
            s.view_settings.look = kept['look']
        for ob in list(kept['own'].values()) if 'own' in kept else ():
            if ob:                              # also if it was renamed or filed elsewhere meanwhile
                bpy.data.objects.remove(ob)
        del s[KEEP]
        if s != scene:
            print(f'{TAG}: {s.name} has its original light back, only one scene at a time can have phase 2')
    for col in [c for c in bpy.data.collections if c.name.startswith(PREFIX) and c.library is None]:
        home = next((s for s in bpy.data.scenes if col.name in s.collection.children), scene).collection
        for guest in [c for c in col.children if not c.name.startswith(PREFIX)]:
            if guest.name not in home.children:
                home.children.link(guest)       # someone else's collection: keep it
        for ob in list(col.objects):
            if ob.name.startswith(PREFIX):
                bpy.data.objects.remove(ob)
            elif len(ob.users_collection) == 1:
                home.objects.link(ob)           # someone else's object: keep it
        bpy.data.collections.remove(col)
    for store in (bpy.data.worlds, bpy.data.meshes, bpy.data.lights, bpy.data.materials):
        for item in [i for i in store if i.name.startswith(PREFIX) and i.library is None and not i.users]:
            store.remove(item)                  # anything still used belongs to a copy someone made


def remember(scene):
    """Note down everything this script is about to change, in the file itself. Returns the original suns."""
    suns = [o for o in scene.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    old = [o for o in suns if o.library is None]
    for ob in suns:
        others = [s.name for s in ob.users_scene if s != scene]
        if ob.library and not ob.hide_render:
            print(f'{TAG}: {ob.name} is linked from another file, switch it off there or there will be two suns')
        elif others and not ob.hide_render:
            print(f'{TAG}: {ob.name} also lights {", ".join(others)}, which it no longer does')
    kept = {'suns': {str(i): o for i, o in enumerate(old) if not o.hide_render},
            'suns_view': {str(i): o for i, o in enumerate(old) if not o.hide_viewport}}
    if scene.render.engine != 'CYCLES':
        kept['engine'] = scene.render.engine
    if scene.view_settings.view_transform != 'AgX':
        kept['view_transform'], kept['look'] = scene.view_settings.view_transform, scene.view_settings.look
    if scene.world:
        kept['world'] = scene.world             # a real pointer, so Blender keeps the World when the file is saved
    scene[KEEP] = kept
    return old


def main():
    scene = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    switched_off = [v for v in scene.view_layers for c in v.layer_collection.children if c.exclude and c.name.startswith(PREFIX)]
    revert(scene)                               # makes every run start from the original scene
    if MODE == 'REVERT':
        bpy.context.view_layer.update()
        print(f'{TAG}: original light and settings restored')
        return
    old_suns = remember(scene)
    if scene.render.engine != 'CYCLES':
        scene.render.engine = 'CYCLES'
    if scene.view_settings.view_transform != 'AgX':
        scene.view_settings.view_transform = 'AgX'
    root = bpy.data.collections.new(PREFIX + 'Light and atmosphere')
    scene.collection.children.link(root)
    for what, build in (('sky', lambda: make_world(scene)), ('sun', lambda: make_sun(root)), ('haze', lambda: make_haze(root)),
                        ('lamps', lambda: LAMPS > 0 and make_lamps(scene, root))):
        try:
            build()
        except Exception as err:
            print(f'{TAG}: {what} skipped ({err})')
    scene[KEEP]['own'] = {str(i): o for i, o in enumerate(root.objects)}
    for view_layer in switched_off:
        view_layer.layer_collection.children[root.name].exclude = True
    if any(o.type == 'LIGHT' and o.data.type == 'SUN' for o in root.objects):
        for ob in old_suns:
            ob.hide_render = ob.hide_viewport = True
    bpy.context.view_layer.update()
    print(f'{TAG}: sun {SUN_ELEVATION:g} deg above the horizon at bearing {SUN_BEARING:g}, dust visibility {VISIBILITY:g} m')


main()
