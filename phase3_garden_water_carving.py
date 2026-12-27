"""Qila Mubarak, phase 3: planted char baghs, rippling tanks and cut stone for arcades, merlons and jalis.

Run it from Blender's Text Editor (Alt+P) with the fort file open, or headless:
    blender -b "Qila Mubarak - Pavilions.blend" -P phase3_garden_water_carving.py
Run it after phase1_stone_water_bevel.py and phase2_light_atmosphere.py. It also works alone. Never run phase 1 while
this one is applied, or it bevels every merlon and arcade separately. Undo this one first (MODE = 'REVERT'), run phase 1,
then this one again.

What it adds, and how to undo it
  Garden     Geometry Nodes scatter clover and grass over the turf of "SM_Garden beds" and flowers over new kerbed beds,
             in place of the old "SM_Flower border" and "SM_Garden carpet | blades". Every tree gets real leaves in place
             of its large shards, in renders only.
  Water      A sheet of moving ripples on the tank round every "SM_Carved waterline".
  Carving    New bmesh masters for "SM_Arcade", "SM_Merlon", "SM_Pierced screen" and "SM_Trellis | pierced octagons".
  Undo       Set MODE = 'REVERT' and run again. Running 'APPLY' twice does not stack anything.

An existing object is only ever given one more modifier, which shows the new geometry in its place. Its mesh, transform,
collection and other modifiers stay as they are, and REVERT takes the modifier off again. The file is never saved.
Written for Blender 5.x and tested on 5.3.1. World axes: metres, +X east to the river, +Y north along the palace, +Z up.

How sure the details are
  Written down   Salih, as quoted in Sanderson's Delhi Fort guide: beds, fresh grass and close-set fruit trees, no species or
                 colour named. Mundy saw roses and marigolds in gardens near Agra in 1632. No mown lawns.
  Measured       Arch of the arcades: a drawing of the Diwan-i-Am. Merlons, ladder beds and screen patterns: photographs
                 of the fort, so sizes can be 10 % off. The ladder beds stand as restored in 1905-08.
  Supposed       Which flowers stand where, star beds (known from the Taj), depth of the screens, height of the ripples.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

MODE = 'APPLY'             # 'APPLY' or 'REVERT'
GARDEN = 1.                # planting density, 0 to 1; 0 leaves the turf and the old flower borders alone
TREE_LEAVES = True         # real leaves on the trees
RIPPLES = 1.               # height of the ripples in the tanks; 0 leaves the water flat
CARVING = True             # arcades, merlons and pierced screens
VIEWPORT_SHARE = .05       # part of the planting shown while you work. Renders always show all of it
SEED = 1670
KEEP = 'qm3_made'          # scene property that points at the objects this script added
TAG = 'QM3'
PREFIX = TAG + ' '         # every datablock and modifier this script makes starts with this


# ---------------------------------------------------------------- small node-graph language

class Val:
    """A float socket that supports arithmetic, so node maths reads like maths."""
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
    """Builds a shader or Geometry Nodes tree. Sockets are found by name, position or identifier."""
    def __init__(self, tree):
        self.tree, self.made = tree, []
        tree.nodes.clear()

    def node(self, kind, ins=(), **props):
        n = self.tree.nodes.new(kind)
        n.name = PREFIX + n.name
        self.made.append(n)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in dict(ins).items():
            self.put(self.socket(n.inputs, k), v)
        return n

    @staticmethod
    def socket(sockets, key):
        """Nodes with a data type repeat names, so prefer the socket that is switched on."""
        if isinstance(key, int):
            return sockets[key]
        found = [s for s in sockets if key in (s.name, s.identifier)]
        return next((s for s in found if s.enabled), found[0] if found else sockets[key])

    def out(self, node, key=0): return self.socket(node.outputs, key) if isinstance(key, str) else node.outputs[key]

    def put(self, sock, v):
        if isinstance(v, Val):
            v = v.sock
        if isinstance(v, bpy.types.NodeSocket):
            self.tree.links.new(v, sock)
        elif hasattr(v, '__len__') and not isinstance(v, str) and len(sock.default_value) == 4 and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def val(self, sock): return Val(self, sock)

    def math(self, op, a, b=0., c=0.):
        return self.val(self.node('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op).outputs[0])

    def vec(self, op, a, b=(0, 0, 0), scale=None):
        n = self.node('ShaderNodeVectorMath', {0: a, 1: b}, operation=op)
        if scale is not None:
            self.put(n.inputs['Scale'], scale)
        return self.val(n.outputs['Value']) if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs['Vector']

    def xyz(self, x, y, z=0.): return self.node('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0]
    def split(self, v): return [self.val(s) for s in self.node('ShaderNodeSeparateXYZ', {0: v}).outputs]

    def ease(self, x, lo, hi, a=0., b=1.):
        """Smoothstep x from lo..hi to a..b."""
        n = self.node('ShaderNodeMapRange', {0: x, 1: lo, 2: hi, 3: a, 4: b}, interpolation_type='SMOOTHSTEP')
        return self.val(n.outputs[0])

    def mix(self, f, a, b):
        n = self.node('ShaderNodeMix', data_type='RGBA', clamp_factor=True)
        for key, v in (('Factor_Float', f), ('A_Color', a), ('B_Color', b)):
            self.put(next(s for s in n.inputs if s.identifier == key), v)
        return next(s for s in n.outputs if s.identifier == 'Result_Color')

    def noise(self, v, scale=1., detail=2., rough=.5):
        return self.val(self.node('ShaderNodeTexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail,
                                                         'Roughness': rough}).outputs[0])

    # Geometry Nodes only
    def rand(self, lo, hi, seed=0, kind='FLOAT', **more):
        return self.out(self.node('FunctionNodeRandomValue', {'Min': lo, 'Max': hi, 'Seed': seed, **more}, data_type=kind), 'Value')

    def named(self, name, kind='FLOAT'):
        return self.out(self.node('GeometryNodeInputNamedAttribute', {'Name': name}, data_type=kind), 'Attribute')

    def object(self, ob, instance=False, space='ORIGINAL'):
        n = self.node('GeometryNodeObjectInfo', {'As Instance': instance}, transform_space=space)
        n.inputs['Object'].default_value = ob
        return n.outputs['Geometry']

    def join(self, *parts):
        n = self.node('GeometryNodeJoinGeometry')
        for p in reversed(parts):
            self.tree.links.new(p, n.inputs[0])
        return n.outputs[0]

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


def geometry_group(name, build, **sliders):
    """A Geometry Nodes group. Sliders show up on the modifier and start at their default value."""
    t = bpy.data.node_groups.new(PREFIX + name, 'GeometryNodeTree')
    t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    for key, (default, lo, hi) in sliders.items():
        s = t.interface.new_socket(key.replace('_', ' '), in_out='INPUT', socket_type='NodeSocketFloat')
        s.default_value, s.min_value, s.max_value = default, lo, hi
    t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = Graph(t)
    gi = g.node('NodeGroupInput')
    result = build(g, gi.outputs[0], *(g.val(gi.outputs[i + 1]) for i in range(len(sliders))))
    g.node('NodeGroupOutput', {0: result})
    g.tidy()
    return t


# ---------------------------------------------------------------- cutting stone

def material(name):
    """An existing material of the fort, with or without its MAT_ prefix. None leaves the slot empty."""
    return next((m for m in bpy.data.materials if m.name.split('.')[0] in (name, 'MAT_' + name)), None)


class Stone:
    """Collects cut surfaces, then welds them into one mesh with bmesh.

    flat=True marks broad ashlar. Phase 1 draws masonry joints on those and treats the rest as carved from one block.
    """
    def __init__(self, *mats):
        self.mats, self.v, self.f, self.slot, self.carved = mats, [], [], [], []

    def face(self, idx, slot, flat):
        self.f.append(idx)
        self.slot.append(slot)
        self.carved.append(0. if flat else 1.)

    def loft(self, rings, slot=0, closed=True, flat=False, caps=(False, False)):
        """Skin a list of rings that all have the same number of points."""
        first, n = len(self.v), len(rings[0])
        for r in rings:
            self.v += [tuple(p) for p in r]
        for i in range(len(rings) - 1):
            for k in range(n if closed else n - 1):
                a, b = first + i * n + k, first + i * n + (k + 1) % n
                self.face((a, b, b + n, a + n), slot, flat)
        for want, i in zip(caps, (0, len(rings) - 1)):
            if want:
                self.face(tuple(range(first + i * n, first + (i + 1) * n)), slot, flat)
        return self

    def box(self, lo, hi, slot=0, flat=False):
        (x, y, z), (X, Y, Z) = lo, hi
        return self.loft([[(x, y, h), (X, y, h), (X, Y, h), (x, Y, h)] for h in (z, Z)], slot, flat=flat, caps=(True, True))

    def prism(self, section, x0, x1, slot=0, flat=False):
        """Run a (y, z) section along x."""
        return self.loft([[(x, y, z) for y, z in section] for x in (x0, x1)], slot, flat=flat, caps=(True, True))

    def turn(self, profile, at, slot=0, n=24, up=(0, 0, 1)):
        """Spin a (radius, height) profile round an axis."""
        turn = Vector(up).to_track_quat('Z', 'X').to_matrix()
        rings = []
        for r, h in profile:
            ring = []
            for k in range(n):
                a = math.tau * k / n
                ring.append(Vector(at) + turn @ Vector((r * math.cos(a), r * math.sin(a), h)))
            rings.append(ring)
        return self.loft(rings, slot)

    def move(self, start, matrix):
        for i in range(start, len(self.v)):
            self.v[i] = tuple(matrix @ Vector(self.v[i]))

    def mesh(self, name, weld=2e-5, angle=34., open_wall=None):
        bm = bmesh.new()
        mark = bm.faces.layers.float.new('qm_carved')
        uv = bm.loops.layers.uv.new('Stone • metres')          # the name the original materials read
        vs = [bm.verts.new(p) for p in self.v]
        for idx, slot, carved in zip(self.f, self.slot, self.carved):
            try:
                f = bm.faces.new([vs[i] for i in idx])
            except ValueError:                                 # a face that collapsed or repeats
                continue
            f.material_index, f.smooth, f[mark] = slot, True, carved
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
        bmesh.ops.dissolve_degenerate(bm, dist=weld, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if open_wall:                                          # a wall seen from one side only: close it with a cone to a point
            slot, behind = open_wall                           # behind it for a moment, or Blender may turn it inside out
            tip = bm.verts.new(behind)
            for e in [e for e in bm.edges if e.is_boundary and e.link_faces[0].material_index == slot]:
                bm.faces.new((*e.verts, tip))
            bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index == slot or tip in f.verts])
            bm.verts.remove(tip)
        for f in bm.faces:
            n = [abs(c) for c in f.normal]
            i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
            for loop in f.loops:
                loop[uv].uv = loop.vert.co[i] / 2, loop.vert.co[j] / 2
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(math.pi) < math.radians(angle)
        me = bpy.data.meshes.new(PREFIX + name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(m)
        return me


# Outlines are lists of (x, z) points in the wall plane.

def inset(poly, d):
    """Move every side of a closed outline inwards by d and mitre the corners."""
    n, out = len(poly), []
    area = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(n))
    s = 1 if area > 0 else -1
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = poly[i - 1], poly[i], poly[(i + 1) % n]
        u, v = Vector((bx - ax, by - ay)), Vector((cx - bx, cy - by))
        if u.length < 1e-9 or v.length < 1e-9:
            u = v = u if u.length > v.length else v
        n1, n2 = Vector((-u.y, u.x)).normalized() * s, Vector((-v.y, v.x)).normalized() * s
        m = n1 + n2
        k = d / max(m.dot(n1), .35) if m.length > 1e-6 else d
        out.append((bx + m.x * k, by + m.y * k))
    return out


def around(poly, centre, angles):
    """Where rays from centre at the given angles leave a star-shaped outline."""
    cx, cy = centre
    out = []
    for a in angles:
        dx, dy, best = math.cos(a), math.sin(a), 0.
        for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
            ex, ey = bx - ax, by - ay
            det = ex * dy - ey * dx
            if abs(det) < 1e-12:
                continue
            t = (ex * (ay - cy) - ey * (ax - cx)) / det
            s = (dx * (ay - cy) - dy * (ax - cx)) / det
            if t > best and -1e-6 <= s <= 1 + 1e-6:
                best = t
        out.append((cx + dx * best, cy + dy * best))
    return out


def shrink(ring, centre, outline, d):
    """Pull points of an outline towards the centre until they are d away from every side of it."""
    c, out = Vector(centre), []
    sides = [(Vector(a), Vector(b)) for a, b in zip(outline, outline[1:] + outline[:1]) if a != b]
    for p in map(Vector, ring):
        way = (c - p).normalized()
        for _ in range(60):
            gap = d - min((p - a - (b - a) * min(1., max(0., (p - a).dot(b - a) / (b - a).length_squared))).length for a, b in sides)
            if gap < 5e-4:
                break
            p = p + way * gap
        out.append(tuple(p))
    return out


def ray_angles(centre, *polys, n=96):
    """Evenly spread angles plus one through every sharp corner, so no corner is cut off."""
    cx, cy = centre
    found = {round(math.tau * k / n, 5) for k in range(n)}
    for p in polys:
        for i in range(len(p)):
            u = Vector((p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]))
            v = Vector((p[(i + 1) % len(p)][0] - p[i][0], p[(i + 1) % len(p)][1] - p[i][1]))
            if u.length > 1e-6 and v.length > 1e-6 and u.angle(v) > .3:
                found.add(round(math.atan2(p[i][1] - cy, p[i][0] - cx) % math.tau, 5))
    out = []
    for a in sorted(found):
        if not out or a - out[-1] > 2e-3:
            out.append(a)
    return out


def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def lobe(a, b, sag):
    """Circle through a and b that bulges by sag to the left of a -> b, as (x, z, radius)."""
    a, b = Vector(a), Vector(b)
    half, n = (b - a).length / 2, Vector((a.y - b.y, b.x - a.x)).normalized()
    r = (half * half + sag * sag) / (2 * sag)
    c = (a + b) / 2 + n * (sag - r)
    return c.x, c.y, r


def reach(discs, a, grow=0.):
    """How far a ray from the origin goes before it has left every disc. Lobed outlines are discs run together."""
    x, z, best = math.cos(a), math.sin(a), 0.
    for cx, cz, r in discs:
        along = x * cx + z * cz
        under = along * along - cx * cx - cz * cz + (r + grow) ** 2
        if under > 0:
            best = max(best, along + math.sqrt(under))
    return best


def kangura(w, h):
    """Outline of a rampart merlon, from the bottom left corner round to the bottom right.

    Seven foils, measured on photographs of the curtain wall: an ogee point and three round lobes a side, the lowest
    curling out into a small foot. The head takes the upper half. Below it the sides are straight.
    """
    def at(x, z): return x * w, h * (.52 + .48 * z)
    cusps, line = [at(.165, .77), at(.340, .625), at(.450, .385), at(.462, .06)], []
    for k in range(13):                                        # the point: hollow above, full below
        t = k / 12
        line.append((cusps[0][0] * (t - .10 * math.sin(math.tau * t)), h - (h - cusps[0][1]) * t))
    for a, b, sag in zip(cusps, cusps[1:], (.17, .17, .10)):
        cx, cz, r = lobe(a, b, sag * (Vector(b) - Vector(a)).length)
        a0, a1 = (math.atan2(p[1] - cz, p[0] - cx) for p in (a, b))
        line += [(min(cx + r * math.cos(a0 + (a1 - a0) * k / 8), w / 2), cz + r * math.sin(a0 + (a1 - a0) * k / 8)) for k in range(1, 9)]
    line += [(.5 * w, h * .52), (.5 * w, h * .26), (.5 * w, 0.)]
    return [(-x, z) for x, z in line[:0:-1]] + line


# The arch of the public audience hall, from the measured drawing: nine foils on half a span of 2.20 m, 2.15 m high.
CUSPS = [(.45, 1.74), (1.02, 1.61), (1.55, 1.32), (1.95, .86)]
TOE = [(2.20, 0.), (2.00, .40), (2.16, .73), (1.95, .86)]


class Arch:
    """That arch at another size, about its springing point. Every ring uses the same rays, so rings can be skinned."""
    def __init__(self, half, rise, x, z, frame, steps):
        def fit(p): return p[0] * half / 2.20, p[1] * rise / 2.15
        cusps, toe = [fit(p) for p in CUSPS], [fit(p) for p in TOE]
        first = (-cusps[0][0], cusps[0][1])
        self.at, self.frame, self.tip = (x, z), frame, .13 * rise / 2.15
        self.discs = [lobe(first, cusps[0], .33 * cusps[0][0] * 2)]
        self.discs += [lobe(a, b, .27 * (Vector(a) - Vector(b)).length) for a, b in zip(cusps, cusps[1:])]
        self.toe = [(math.atan2(q, p), math.hypot(p, q)) for p, q in toe]
        turns = {round(math.pi * k / 128, 5) for k in range(129)}
        turns |= {round(b, 5) for p, q in cusps for b in (math.atan2(q, p), math.pi - math.atan2(q, p))}
        for d in steps:                                        # one ray through each corner of every step of the frame
            for px in (frame[0] + d, frame[2] - d):
                turns.add(round(math.atan2(frame[3] - d - z, px - x), 5))
        self.turns = []
        for a in sorted(turns, reverse=True):                  # from the left springing over the crown to the right
            if not self.turns or self.turns[-1] - a > 1e-3:
                self.turns.append(a)

    def lobed(self, y, grow=0.):
        """The cusped line, or a line that runs grow metres outside it."""
        out = []
        for a in self.turns:
            x, z = abs(math.cos(a)), math.sin(a)
            low = math.atan2(z, x)
            r = reach(self.discs, low, grow)
            for (a0, r0), (a1, r1) in zip(self.toe, self.toe[1:]):
                if a0 <= low < a1:                             # the foot curls outwards on the impost
                    t = (low - a0) / (a1 - a0)
                    r = max(r, r0 + (r1 - r0) * t * t * (3 - 2 * t) + grow)
            r += self.tip * max(0., 1 - x * r / (1.3 * self.tip)) ** 1.6
            out.append((self.at[0] + math.cos(a) * r, y, self.at[1] + z * r))
        return out

    def square(self, y, d=0.):
        """The rectangular frame, d metres in from its edge. Its feet stay on the springing line."""
        (cx, cz), (x0, _z0, x1, z1) = self.at, self.frame
        out = []
        for a in self.turns:
            x, z = math.cos(a), math.sin(a)
            r = min(((x1 - d if x > 0 else x0 + d) - cx) / x if abs(x) > 1e-9 else 1e9, (z1 - d - cz) / z if z > 1e-9 else 1e9)
            out.append((cx + x * r, y, cz + z * r))
        return out


FRAME = ((.147, -.026), (.140, -.010), (.105, -.010), (.099, .002), (.062, .002), (.055, .014), (.015, .014), (.007, 0.), (0., 0.))


def arch_face(st, arch, y, out, slot, band_slot, back=None):
    """One face of an arch: a flat raised band that follows the cusps, a plain sunk spandrel and a frame in three steps.

    out is -1 when the face looks towards -Y."""
    def deep(d): return y + out * d
    st.loft([arch.lobed(deep(g), d) for d, g in ((0., -.020), (.006, .010), (.018, .018), (.080, .018), (.092, .010), (.097, -.026))], band_slot, False)
    st.loft([arch.lobed(deep(-.026), .097), arch.square(deep(FRAME[0][1]), FRAME[0][0])], slot, False)
    st.loft([arch.square(deep(g), d) for d, g in FRAME], slot, False)
    if back is not None:                                       # the soffit, through to the other face
        st.loft([arch.lobed(deep(-.020)), arch.lobed(back)], slot, False)


def panel(st, x0, z0, x1, z1, y, out, slot, w=.035, high=.014):
    """A raised picture-frame moulding on a flat face."""
    shape = rect(x0, z0, x1, z1)
    rings = []
    for d, h in ((0, 0), (.15, high), (.45, high * 1.25), (.62, high * .5), (1., -high * .8)):
        rings.append([(x, y + out * h, z) for x, z in inset(shape, d * w)])
    st.loft(rings, slot, caps=(False, True))


def merlon_mesh(name, w, h, y0, y1, mats, loophole=True):
    """A merlon cut from one block: lobed head with a raised rim, a cross band, and a framed loophole in the panel below."""
    st = Stone(*mats)
    line, s = kangura(w, h), min(w / 1.6, 1.)
    centre = (0., h * .30)
    lo, hi = h * .095, h * .31                                 # sill and springing of the slit
    slit = [(-.075, lo), (.075, lo), (.075, hi), (.052, hi + .055), (0., hi + .12), (-.052, hi + .055), (-.075, hi)]
    angles = ray_angles(centre, line, *([slit] if loophole else []), n=120)
    rim = [around(line, centre, angles)]
    rim += [shrink(rim[0], centre, line, d * s) for d in (.022, .085, .103)]
    def at(ring, y): return [(x, y, z) for x, z in ring]
    def grown(d): return around(inset(slit, -d), centre, angles)
    front = [at(rim[0], y0 + .022 * s), at(rim[1], y0), at(rim[2], y0), at(rim[3], y0 + .034 * s)]
    back = [at(rim[3], y1 - .022 * s), at(rim[2], y1), at(rim[1], y1), at(rim[0], y1 - .022 * s)]
    if loophole:
        ground = y0 + .034
        front += [at(grown(.085), ground), at(grown(.075), ground - .024), at(grown(.012), ground - .024), at(grown(0.), ground - .008)]
        st.loft(front)
        inner = grown(0.)                                      # straight at first, then it splays towards the rampart walk
        wide = [(x * 2.6, hi + (z - hi) * (1.6 if z > hi else 1.13)) for x, z in inner]
        st.loft([front[-1], at(inner, y0 + .20), at(wide, y1 - .022 * s)])
        first = len(st.v)
        st.v += back[0] + at(wide, y1 - .022 * s)
        for tri in tessellate_polygon([[Vector((x, z, 0)) for x, z in ring] for ring in (rim[3], wide)]):
            st.face(tuple(first + i for i in tri), 0, False)
        st.loft(back + front[:1])
        st.turn([(.040, -.004), (.038, .012), (.026, .024), (.0002, .029)], (0., ground, hi + .29), 0, 16, up=(0, -1, 0))
    else:
        st.loft(front, caps=(False, True)).loft(back + front[:1], caps=(True, False))
    b, z = .5 * w - .04 * s, h * .52                           # the cross band, let into the rim at both ends
    st.prism([(y0 + .06, z - .070 * s), (y0 + .012, z - .070 * s), (y0 + .004, z - .060 * s), (y0 + .004, z + .060 * s),
              (y0 + .012, z + .070 * s), (y0 + .06, z + .070 * s)], -b, b)
    return st.mesh(name)


def add_merlon(st, mesh, at, slot):
    """Copy a finished merlon mesh into a larger piece."""
    first = len(st.v)
    st.v += [tuple(v.co + Vector(at)) for v in mesh.vertices]
    for p in mesh.polygons:
        st.face(tuple(first + i for i in p.vertices), slot, False)


def ring_of(hx, hy, c, z, at=(0, 0)):
    """A rectangle with cut corners at height z, 8 points."""
    x, y = at
    return [(x + a, y + b, z) for a, b in ((-hx + c, -hy), (hx - c, -hy), (hx, -hy + c), (hx, hy - c),
                                          (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c))]


def arcade_mesh(bay=5.37):
    """One bay of the court arcades. In a row they stand 5.35 to 5.55 m apart, so roof and cornices run on into the next."""
    st = Stone(*(material(n) for n in ('Dholpur', 'Agra', 'Ochre', 'Lime')))
    PIER, STONE, PALE, LIME = range(4)
    half, spring, top, front = bay / 2, 2.51, 5.13, -.325
    def run(section, slot, flat=False):
        st.prism(section, -half, half, slot, flat)
        cy, cz = (sum(p[i] for p in section) / len(section) for i in (0, 1))
        small = [(cy + (y - cy) * .985, cz + (z - cz) * .985) for y, z in section]
        st.prism(small, half - .02, half + .20, slot, flat)     # tucked just inside the neighbour

    # Pier: moulded base, chamfered shaft with framed panels, lotus capital, plain block up to the roof.
    def pier(x, k, respond=False):
        c = .055 * k
        prof = [(.500, .480, 0, .0), (.500, .480, 0, .30), (.485, .465, .01, .325), (.455, .440, .02, .335), (.455, .440, .02, .385),
                (.425, .420, .03, .410), (.395, .405, .04, .455), (.370, .392, .05, .470), (.370, .392, .05, .515), (.350, .375, c, .530),
                (.350, .375, c, 2.02), (.372, .395, c, 2.035), (.372, .395, c, 2.075), (.350, .375, c, 2.09), (.350, .375, c, 2.17)]
        st.loft([ring_of(a * k, b * k, d, z, (x, 0)) for a, b, d, z in prof], PIER)
        bell = []
        for z, grow in ((2.17, 0.), (2.20, .020), (2.25, .062), (2.30, .088), (2.345, .096), (2.36, .070)):
            pts = []
            for i in range(64):
                a = math.tau * i / 64
                q = max(abs(math.cos(a)) / (.350 * k), abs(math.sin(a)) / (.375 * k)) ** -1
                q = q * (1 - .10 * abs(math.sin(2 * a)) ** 6) + grow * k * (.45 + .55 * abs(math.cos(8 * a)))
                pts.append((x + q * math.cos(a), q * math.sin(a), z))
            bell.append(pts)
        st.loft(bell, PALE)
        st.loft([ring_of(a * k, b * k, d, z, (x, 0)) for a, b, d, z in ((.36, .38, .03, 2.355), (.42, .43, .02, 2.375), (.42, .43, .02, 2.42),
                 (.455, .46, .01, 2.45), (.455, .46, .01, 2.51), (.36, .385, .02, 2.515))], PIER, caps=(True, False))
        st.loft([ring_of(.350 * k, .375 * k, .03, z, (x, 0)) for z in (2.51, 5.13)], PIER, caps=(False, True))
        for out in (-1, 1):
            panel(st, x - .235 * k, .62, x + .235 * k, 1.94, out * .375 * k, out, PIER)
            panel(st, x - .235 * k, 2.66, x + .235 * k, 4.42, out * .375 * k, out, PIER)
        if not respond:
            for s in (-1, 1):
                first = len(st.v)
                panel(st, -.25, .62, .25, 1.94, .350, 1, PIER)
                st.move(first, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(-s * math.pi / 2, 4, 'Z'))
    pier(-2.65, 1.)
    pier(bay - 2.65 + .045, .93, True)                         # stands inside the next pier, or ends the run

    # The arch, both faces and the soffit between them.
    main = Arch(2.14, 1.98, 0., spring, (-2.36, spring, bay - 2.93 - .08, top), [d for d, _g in FRAME])
    arch_face(st, main, front, -1, STONE, PALE, 0.)
    arch_face(st, main, .325, 1, STONE, PALE, 0.)
    st.box((2.34, -.285, 2.505), (2.60, .285, 5.125), STONE)   # closes the gap to the next pier where the bays stand far apart
    for x in (-2.275, 2.275):                                  # impost slabs under both feet
        st.loft([ring_of(.165 - e, .47 - e, .01, z, (x, 0)) for e, z in ((.03, 2.415), (0., 2.440), (0., 2.516))], PIER, caps=(True, True))

    # Roof slab, cornice, sloping chajja on brackets.
    run([(-.36, 5.12), (4.95, 5.12), (4.95, 5.50), (-.36, 5.50)], STONE, True)
    run([(-.34, 5.02), (-.36, 5.02), (-.385, 5.045), (-.40, 5.09), (-.43, 5.10), (-.43, 5.13), (-.34, 5.13)], PALE)
    run([(-.36, 5.33), (-.98, 5.165), (-1., 5.175), (-1., 5.225), (-.98, 5.24), (-.36, 5.47)], STONE)
    bracket = [(-.36, 4.62), (-.40, 4.60), (-.44, 4.63), (-.45, 4.70), (-.49, 4.75), (-.55, 4.765), (-.60, 4.80), (-.62, 4.87),
               (-.67, 4.92), (-.73, 4.935), (-.78, 4.97), (-.80, 5.03), (-.80, 5.215), (-.36, 5.33)]
    for x in (-2.65, -2.65 + bay / 3, -2.65 + 2 * bay / 3):    # one over each pier and two between, as on the audience hall
        st.prism(bracket, x - .06, x + .06, PIER)
        st.box((x - .10, -.40, 4.50), (x + .10, -.30, 4.605), PIER)

    # Parapet with a string course and seven small merlons.
    run([(-.24, 5.50), (.24, 5.50), (.24, 5.93), (-.24, 5.93)], PALE, True)
    run([(-.24, 5.56), (-.275, 5.58), (-.275, 5.62), (-.24, 5.64)], PALE)
    run([(-.24, 5.84), (-.265, 5.85), (-.29, 5.88), (-.29, 5.92), (-.27, 5.94), (.27, 5.94), (.27, 5.90), (.24, 5.88)], PALE)
    small = merlon_mesh('small merlon', .66, .69, -.15, .15, [], False)
    for i in range(7):
        add_merlon(st, small, ((i - 3) * bay / 7, 0, 5.925), STONE)
    bpy.data.meshes.remove(small)

    # Back wall in polished lime: red dado, blind cusped niche, pilaster over the joint between bays.
    y = 4.315
    niche = Arch(1.55, 1.42, 0., 2.75, (-half, 2.75, half, 5.12), [d for d, _g in FRAME])
    arch_face(st, niche, y, -1, LIME, LIME, y + .10)
    st.box((-half, y + .105, 0), (half, 4.685, 5.25), LIME, True)
    st.box((half - .05, y + .015, 0), (half, y + .11, 5.12), LIME)              # closes the end of a row
    head = niche.lobed(y + .10)
    st.loft([head, [(x, q, 2.74) for x, q, _z in head]], LIME, False, True)
    for x0, x1 in ((-half, -1.55), (1.55, half)):
        st.loft([[(x0, y, z), (x1, y, z)] for z in (1.0, 2.75)], LIME, False, True)
    st.loft([[(-1.55, y + .10, z), (1.55, y + .10, z)] for z in (1.0, 2.75)], LIME, False, True)
    for x in (-1.55, 1.55):
        st.loft([[(x, y, z), (x, y + .10, z)] for z in (1.0, 2.75)], LIME, False)
    st.prism([(y + .06, 0), (y - .06, 0), (y - .06, .14), (y - .035, .17), (y - .035, .90), (y - .055, .93), (y - .065, .97),
         (y - .055, 1.01), (y + .06, 1.03)], -half, half, STONE)
    st.prism([(y + .02, 4.98), (y - .03, 5.0), (y - .05, 5.06), (y - .09, 5.09), (y - .09, 5.13), (y + .02, 5.13)], -half, half, LIME)
    st.box((-half - .33, y - .05, 0), (-half + .15, y + .1, 5.0), LIME, True)
    st.box((-half - .35, y - .09, 0), (-half + .17, y + .09, 1.04), STONE)
    st.box((-half - .35, y - .10, 4.96), (-half + .17, y + .09, 5.125), LIME)
    st.box((-half - .35, y - .075, 2.62), (-half + .17, y + .1, 2.74), LIME)
    # Phase 1 gilds carved lime, as in the marble halls. These court walls stay white.
    st.carved = [0. if s == LIME else c for s, c in zip(st.slot, st.carved)]
    return st.mesh('Arcade bay', open_wall=(LIME, (0, y + 5, 2.2)))


def clip(poly, at, way):
    """Keep the part of a convex outline that lies behind a line through at, facing way."""
    out, side = [], [(Vector(p) - at).dot(way) for p in poly]
    for i, p in enumerate(poly):
        j = (i + 1) % len(poly)
        if side[i] <= 0:
            out.append(p)
        if side[i] * side[j] < 0:
            t = side[i] / (side[i] - side[j])
            out.append((p[0] + (poly[j][0] - p[0]) * t, p[1] + (poly[j][1] - p[1]) * t))
    return out


def jali_mesh(name, width, height, mats, pitch=.085, thick=.040, frame=.075):
    """A marble slab pierced from both sides, in the YZ plane like the original lattice.

    Rounded four-lobed cells in staggered rows with rounded strands between, as in the deep screens of the Khas Mahal.
    Proportions follow photographs: rows .8 of the pitch apart, strands about a sixth of it.
    """
    W, H = width - 2 * frame, height - 2 * frame
    nx, nz = max(2, round(W / pitch)), max(2, round(H / pitch / .8))
    p, q = W / nx, H / nz
    sites = [Vector((frame + (i + (1. if j % 2 else .5)) * p, frame + (j + .5) * q)) for j in range(nz) for i in range(nx - j % 2)]
    field = rect(frame, frame, width - frame, height - frame)
    discs = [(.165 * p, 0., .252 * p), (-.165 * p, 0., .252 * p), (0., .205 * p, .240 * p), (0., -.205 * p, .240 * p)]
    st, t, strand = Stone(*mats), thick / 2, .16 * p
    for c in sites:                                            # every cell owns the stone that is nearer to it than to any other
        cell = field
        for other in sites:
            if other is not c and (other - c).length < 2.1 * p:
                cell = clip(cell, (c + other) / 2, other - c)
        turns = ray_angles(c, cell, n=28)
        def hole(x, grow, c=c, cell=cell, turns=turns):
            limit = around(inset(cell, strand / 2 - grow), c, turns)
            r = [min(reach(discs, a, grow), math.hypot(u - c.x, v - c.y)) for a, (u, v) in zip(turns, limit)]
            return [(x, c.x + math.cos(a) * k, c.y + math.sin(a) * k) for a, k in zip(turns, r)]
        face = around(cell, c, turns)
        half = [(t, .30), (t - .0025, .11), (t - .007, 0.)]
        st.loft([[(t, *v) for v in face]] + [hole(x, g * strand) for x, g in half]
                + [hole(-x, g * strand) for x, g in reversed(half)] + [[(-t, *v) for v in face]], 0)
    whole, T = rect(0, 0, width, height), thick * .85
    sides = [(0, T - .006), (.006, T), (frame * .55, T), (frame * .68, T - .010), (frame * .92, T - .010), (frame + .010, t - .004)]
    for s in (1, -1):
        st.loft([[(s * x, u, v) for u, v in inset(whole, d)] for d, x in sides], 0)
    st.loft([[(x, u, v) for u, v in whole] for x in (T - .006, .006 - T)], 0)
    return st.mesh(name, angle=40.)


# ---------------------------------------------------------------- plants

class Plant:
    """Collects leaves, petals and stems with a colour on every point."""
    def __init__(self, rng):
        self.rng, self.v, self.f, self.colour = rng, [], [], []

    def add(self, pts, faces, colour, tip=None):
        first = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f += [tuple(first + i for i in f) for f in faces]
        for i in range(len(pts)):
            t = i / max(len(pts) - 1, 1)
            self.colour.append(tuple(a + ((tip or colour)[k] - a) * t for k, a in enumerate(colour)) + (1.,))

    def blade(self, base, way, up, length, width, colour, tip=None, bend=0., fold=.25, widest=.45, fine=False):
        """A leaf or petal folded along its midrib. bend lowers the tip by that part of the length."""
        base, way, up = Vector(base), Vector(way).normalized(), Vector(up)
        side = way.cross(up)
        side = side.normalized() if side.length > 1e-6 else way.orthogonal().normalized()
        up = side.cross(way)
        def mid(t): return base + way * length * t - up * bend * length * t * t
        cuts = ((widest * .55, .80), (widest, 1.), (widest + (1 - widest) * .6, .62)) if fine else ((widest, 1.),)
        pts, faces = [base], []
        for t, w in cuts:
            c = mid(t)
            lift = up * width * fold * .5 * w
            pts += [c - side * width * .5 * w + lift, c, c + side * width * .5 * w + lift]
        pts.append(mid(1.))
        faces += [(0, 2, 1), (0, 3, 2)]
        for k in range(len(cuts) - 1):
            i = 1 + 3 * k
            faces += [(i, i + 1, i + 4, i + 3), (i + 1, i + 2, i + 5, i + 4)]
        i, end = 1 + 3 * (len(cuts) - 1), len(pts) - 1
        faces += [(i, i + 1, end), (i + 1, i + 2, end)]
        self.add(pts, faces, colour, tip)

    def stem(self, pts, r, colour):
        pts, rings = [Vector(p) for p in pts], []
        for i, p in enumerate(pts):
            way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = way.orthogonal().normalized()
            b, q = way.cross(a), r * (1 - .6 * i / (len(pts) - 1))
            rings += [p + (a * math.cos(k * math.tau / 3) + b * math.sin(k * math.tau / 3)) * q for k in range(3)]
        self.add(rings, [(3 * i + k, 3 * i + (k + 1) % 3, 3 * i + 3 + (k + 1) % 3, 3 * i + 3 + k)
                         for i in range(len(pts) - 1) for k in range(3)], colour)

    def bloom(self, at, way, r, colour, heart, petals=5, layers=1, cup=.5, width=.95, fine=False, widest=.62):
        """Petals round an axis. cup is how far they stand up; inner layers stand steeper."""
        way = Vector(way).normalized()
        a = way.orthogonal().normalized()
        b = way.cross(a)
        for layer in range(layers):
            lean = cup + (1.35 - cup) * layer / max(layers, 1)
            size = r * (1 - .20 * layer / max(layers, 1))
            for k in range(petals):
                q = math.tau * (k + .5 * (layer % 2)) / petals + self.rng.uniform(-.12, .12)
                out = a * math.cos(q) + b * math.sin(q)
                self.blade(at, out * math.cos(lean) + way * math.sin(lean), way, size, size * width * (2.6 / petals if petals > 5 else 1.),
                           heart, colour, self.rng.uniform(.05, .3), .2, widest, fine)

    def curve(self, base, tip, sag=.12):
        base, tip = Vector(base), Vector(tip)
        side = Vector((tip.x - base.x, tip.y - base.y, 0))
        return [base + (tip - base) * t - side * sag * math.sin(math.pi * t) + Vector((0, 0, abs(tip.z - base.z) * .10 * math.sin(math.pi * t)))
                for t in (0, .35, .7, 1.)]

    def shade(self, colour, spread=.25):
        k = 1 + self.rng.uniform(-spread, spread)
        return tuple(c * k for c in colour)

    def mesh(self, name, mat):
        me = bpy.data.meshes.new(PREFIX + name)
        me.from_pydata(self.v, [], self.f)
        me.polygons.foreach_set('use_smooth', [True] * len(self.f))
        me.attributes.new('qm_colour', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', [c for p in self.colour for c in p])
        me.materials.append(mat)
        me.update()
        return me


GREEN, DARK, FRESH, STRAW = (.088, .165, .036), (.048, .100, .026), (.140, .225, .042), (.300, .260, .100)


def clover(rng):
    """About a square metre of clover and unmown grass, thinning out at the rim so that patches run together."""
    p = Plant(rng)
    def spot():
        r, a = .62 * rng.random() ** .62, rng.uniform(0, math.tau)
        return r * math.cos(a), r * math.sin(a)
    for _ in range(150):
        x, y = spot()
        h, lean = rng.uniform(.025, .085), rng.uniform(0, math.tau)
        top = Vector((x + .02 * math.cos(lean), y + .02 * math.sin(lean), h))
        green = p.shade(rng.choice((GREEN, GREEN, FRESH, DARK)))
        size = rng.uniform(.013, .024)
        for k in range(3):
            a = lean + k * math.tau / 3 + rng.uniform(-.2, .2)
            p.blade(top, (math.cos(a), math.sin(a), rng.uniform(-.1, .35)), (0, 0, 1), size, size * .95, green, p.shade(green, .15), .15, .3, .64)
    for _ in range(170):
        x, y = spot()
        a, h = rng.uniform(0, math.tau), rng.uniform(.05, .17)
        green = p.shade(rng.choice((GREEN, FRESH, FRESH, STRAW)))
        lean = rng.uniform(.15, .7)
        way = Vector((math.cos(a) * lean, math.sin(a) * lean, 1.))
        p.blade((x, y, 0), way, (math.cos(a), math.sin(a), 0), h, rng.uniform(.004, .008), p.shade(DARK), green, -rng.uniform(.1, .5), .3, .35, True)
    if rng.random() < .75:                                     # a few white clover heads
        for _ in range(rng.randrange(3, 9)):
            x, y = spot()
            p.bloom((x, y, rng.uniform(.07, .12)), (0, 0, 1), .010, (.70, .66, .60), (.45, .42, .30), 7, 2, .3)
    return p


def marigold(rng, colour):
    p = Plant(rng)
    for i in range(rng.randrange(10, 14)):
        a, r, h = i * 2.4 + rng.uniform(-.3, .3), rng.uniform(.05, .24), rng.uniform(.26, .56)
        line = p.curve((r * .35 * math.cos(a), r * .35 * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), h))
        p.stem(line, .006, p.shade((.070, .110, .025)))
        for k in range(9):                                     # feathery leaves
            t = .06 + .84 * k / 9
            i0 = min(int(t * 3), 2)
            at, q = line[i0].lerp(line[i0 + 1], t * 3 - i0), k * 2.4 + a
            way = Vector((math.cos(q), math.sin(q), .35))
            length, green = rng.uniform(.08, .14), p.shade(rng.choice((GREEN, DARK, GREEN)))
            for j in range(1, 5):
                spot = at + way * length * j / 4
                for s in (-1, 1):
                    side = Vector((-way.y * s, way.x * s, .1)) + way * .55
                    p.blade(spot, side, (0, 0, 1), length * .46, length * .16, green, p.shade(green, .1), .2)
        p.bloom(line[-1], line[-1] - line[-2], rng.uniform(.026, .040), p.shade(colour, .12), tuple(c * .62 for c in colour), 11, 4, .10, widest=.86)
    return p


def rose(rng, colour, height=.95, r=.036, layers=2, leaf=.034):
    """A loose bush on arching canes: the white sewti rose, a red rose, or with larger parts a hibiscus."""
    p = Plant(rng)
    for i in range(rng.randrange(15, 19)):
        a, out, h = i * 2.4 + rng.uniform(-.4, .4), rng.uniform(.08, .40) * height, rng.uniform(.38, 1.) * height
        line = p.curve((.10 * math.cos(a), .10 * math.sin(a), 0), (out * math.cos(a), out * math.sin(a), h), -.12)
        p.stem(line, .007, p.shade((.075, .070, .028)))
        for k in range(18):
            t = .08 + .90 * k / 18
            i0 = min(int(t * 3), 2)
            at, q = line[i0].lerp(line[i0 + 1], t * 3 - i0), k * 2.4
            way, green = Vector((math.cos(q), math.sin(q), rng.uniform(-.1, .5))), p.shade(rng.choice((GREEN, DARK, DARK)))
            for j, s in ((1, -1), (1, 1), (2, -1), (2, 1), (3, 0)):
                side = Vector((-way.y * s, way.x * s, 0)) * .9 + way * (.45 if s else 1.)
                p.blade(at + way * leaf * .9 * j, side, (0, 0, 1), leaf * 1.35, leaf * .85, green, p.shade(green, .12), .2)
        for k in range(rng.choice((0, 1, 1, 2))):
            tip = line[-1] + Vector((rng.uniform(-.07, .07), rng.uniform(-.07, .07), rng.uniform(-.06, .05))) * (k > 0)
            face = Vector((math.cos(a) * .7 + rng.uniform(-.4, .4), math.sin(a) * .7 + rng.uniform(-.4, .4), .8))
            p.bloom(tip, face, r * rng.uniform(.8, 1.15), p.shade(colour, .10), tuple(c * .72 for c in colour), 5, layers, .35, 1.05, True)
            p.bloom(tip, face, r * .24, (.75, .50, .06), (.50, .30, .03), 6, 1, .9)
    return p


def noonflower(rng):
    """Dupahriya, Pentapetes phoenicea: upright stems, long narrow leaves, scarlet flowers up the stem."""
    p = Plant(rng)
    for i in range(rng.randrange(3, 5)):
        a, h = rng.uniform(0, math.tau), rng.uniform(.65, 1.05)
        line = p.curve((.03 * math.cos(a), .03 * math.sin(a), 0), (.13 * math.cos(a), .13 * math.sin(a), h))
        p.stem(line, .006, p.shade((.130, .135, .045)))
        for k in range(24):
            t = .05 + .92 * k / 24
            i0 = min(int(t * 3), 2)
            at, q = line[i0].lerp(line[i0 + 1], t * 3 - i0), k * 2.4
            way, green = Vector((math.cos(q), math.sin(q), .55)), p.shade(rng.choice((GREEN, FRESH, GREEN)))
            p.blade(at, way, (0, 0, 1), rng.uniform(.10, .15) * (1.15 - .5 * t), .024, green, p.shade(green, .1), .45, .3, .3, True)
            if t > .38 and rng.random() < .55:
                p.bloom(at + way * .035, way + Vector((0, 0, -.25)), rng.uniform(.017, .023), p.shade((.62, .028, .012), .12), (.30, .012, .010), 5, 1, .30, 1.05, True)
    return p


def basil(rng):
    """Raihan: a low dense mound with small purple flower spikes."""
    p = Plant(rng)
    for i in range(26):
        a, r = i * 2.4, .15 * (i / 26) ** .5
        h = rng.uniform(.15, .27) * (1 - 1.6 * r)
        foot, tip = Vector((r * .4 * math.cos(a), r * .4 * math.sin(a), 0)), Vector((r * math.cos(a), r * math.sin(a), h))
        for k in range(8):
            at, q, green = foot.lerp(tip, .30 + .08 * k), k * 1.57 + a, p.shade(rng.choice((GREEN, DARK, FRESH)))
            p.blade(at, (math.cos(q), math.sin(q), .5), (0, 0, 1), rng.uniform(.022, .034), .016, green, p.shade(green, .1), .25)
        if i % 3 == 0:
            for k in range(7):
                p.bloom(tip + Vector((0, 0, .008 * k)), (math.cos(k * 2.4), math.sin(k * 2.4), .4), .007, (.30, .10, .36), (.16, .05, .16), 3, 1, .3)
    return p


def sprig(rng, kind):
    """A twig that takes the place of one large shard of a tree crown. It runs along +X and faces +Z, 1 unit long."""
    p = Plant(rng)
    if kind == 'bough':                                        # for the big trees outside the gardens, whose shards are 2 to 4 m long
        for k in range(14):
            t, s = .02 + .80 * k / 14, 1 if k % 2 else -1
            foot = Vector((t, s * rng.uniform(0., .10), rng.uniform(-.06, .06)))
            way = Vector((rng.uniform(.3, .9), s * rng.uniform(.5, 1.), rng.uniform(-.35, .5))).normalized()
            for j in range(11):
                a, size = j * 2.4, rng.uniform(.085, .125)
                out = way * rng.uniform(.3, 1.) + way.orthogonal() * math.cos(a) + way.cross(way.orthogonal()) * math.sin(a)
                p.blade(foot + way * .036 * j, out, (rng.uniform(-.3, .3), rng.uniform(-.3, .3), 1), size, size * .42, GREEN, None, .3, .3, .42)
    elif kind == 'spray':
        for k in range(11):                                    # plumes of thin upright branchlets
            t, a = .02 + .80 * k / 11, k * 2.4
            way = Vector((1., .55 * math.cos(a), .55 * math.sin(a)))
            foot, size = Vector((t, 0, 0)), rng.uniform(.34, .50) * (1.1 - .55 * t)
            p.blade(foot, way, (0, 0, 1), size, .026, GREEN, None, 0., .6)
            for j in (.28, .60):
                for s in (-1, 1):
                    side = way.normalized() + Vector((0, -math.sin(a), math.cos(a))) * s * .62
                    p.blade(foot + way.normalized() * size * j, side, way.orthogonal(), size * (.62 - .42 * j), .025, GREEN, None, 0., .6)
    else:
        for k in range(8):
            t, s = .04 + .84 * k / 8, 1 if k % 2 else -1
            way = Vector((rng.uniform(.45, .95), s * rng.uniform(.6, 1.), rng.uniform(-.5, .35)))
            size = rng.uniform(.27, .40)
            p.blade((t, 0, .05 * math.sin(t * 3)), way, (rng.uniform(-.3, .3), rng.uniform(-.3, .3), 1), size, size * .36, GREEN, None, rng.uniform(.1, .5), .3, .42)
        p.blade((.80, 0, .02), (1, 0, -.1), (0, 0, 1), .36, .12, GREEN, None, .3, .3, .42)
    return p


# kind: seed function, least distance between plants, light and heavy of a kind can alternate along a walk
def species():
    orange, yellow = (.78, .200, .008), (.80, .440, .020)
    return [('marigold orange', lambda r: marigold(r, orange), .24), ('marigold yellow', lambda r: marigold(r, yellow), .24),
            ('sewti rose', lambda r: rose(r, (.74, .70, .62)), .46), ('red hibiscus', lambda r: rose(r, (.50, .012, .014), 1.25, .060, 1, .050), .60),
            ('noonflower', noonflower, .21), ('basil', basil, .22)]


def plant_material():
    """Leaves and petals coloured by the mesh, with their own tone on every leaf and every plant."""
    mat = bpy.data.materials.new(PREFIX + 'Leaf and petal')
    if not mat.node_tree:
        mat.use_nodes = True
    g = Graph(mat.node_tree)
    own = g.val(g.node('ShaderNodeNewGeometry').outputs['Random Per Island'])
    each = g.val(g.node('ShaderNodeObjectInfo').outputs['Random'])
    base = g.node('ShaderNodeAttribute', attribute_name='qm_colour').outputs['Color']
    tone = (own * .5 + .75) * (each * .35 + .82)
    colour = g.vec('SCALE', base, scale=tone)
    body = g.node('ShaderNodeBsdfPrincipled', {'Base Color': colour, 'Roughness': own * .2 + .42, 'IOR': 1.42, 'Diffuse Roughness': .3})
    through = g.node('ShaderNodeBsdfTranslucent', {'Color': g.vec('MULTIPLY', colour, (1.5, 1.6, .7))})
    g.node('ShaderNodeOutputMaterial', {0: g.node('ShaderNodeMixShader', {0: .34, 1: body.outputs[0], 2: through.outputs[0]}).outputs[0]})
    g.tidy()
    return mat


def soil_material():
    """Dark loam, freshly watered."""
    mat = bpy.data.materials.new(PREFIX + 'Watered soil')
    if not mat.node_tree:
        mat.use_nodes = True
    g = Graph(mat.node_tree)
    p = g.node('ShaderNodeNewGeometry').outputs['Position']
    clod, fine, damp = g.noise(p, 26., 6., .7), g.noise(p, 160., 3., .7), g.noise(p, 1.3, 3.)
    colour = g.mix(clod, (.055, .036, .022), g.mix(damp, (.105, .068, .041), (.200, .135, .082)))
    bump = g.node('ShaderNodeBump', {'Strength': .9, 'Distance': 1., 'Height': clod * .030 + fine * .004})
    g.node('ShaderNodeOutputMaterial', {0: g.node('ShaderNodeBsdfPrincipled', {
        'Base Color': colour, 'Roughness': g.ease(damp, .3, .7, .62, .92), 'Diffuse Roughness': 1., 'Normal': bump.outputs[0]}).outputs[0]})
    g.tidy()
    return mat


# ---------------------------------------------------------------- what is in the scene

def place(ob):
    """World matrix, also for objects switched off in the viewport: Blender does not keep matrix_world up to date there."""
    if ob.visible_get():
        return ob.matrix_world
    return place(ob.parent) @ ob.matrix_parent_inverse @ ob.matrix_basis if ob.parent else ob.matrix_basis


def is_tree(ob): return ob.name.startswith('SM_Crown') and ob.name[8:9].isdigit()


def changed(ob):
    """Has someone given this object modifiers or materials of its own? Then it keeps its look."""
    return any(not m.name.startswith('QM') for m in ob.modifiers) or any(s.link == 'OBJECT' and s.material for s in ob.material_slots)


# ---------------------------------------------------------------- the garden

class Turf:
    """The level turf of the char baghs as rectangles, and a way to ask whether a spot is free.

    Mesh objects count as obstacles. Collection instances do not.
    """
    def __init__(self, scene, beds):
        self.beds, me, world = beds, beds.data, place(beds)
        grass = [i for i, m in enumerate(me.materials) if m and m.name.split('.')[0].endswith('Meadow')]
        self.rects = []
        for p in me.polygons:
            if p.material_index in grass and (world.to_3x3() @ p.normal).z > .9:
                c = [world @ me.vertices[i].co for i in p.vertices]
                self.rects.append((min(v.x for v in c), min(v.y for v in c), max(v.x for v in c), max(v.y for v in c), c[0].z))
        self.trunks, verts, faces, self.on_turf = [], [], [], []
        for ob in scene.objects:
            if ob.type != 'MESH' or ob.hide_render or ob.name.startswith(PREFIX) or all(c.hide_render for c in ob.users_collection):
                continue
            world, name = place(ob), ob.name.split('.')[0]
            where = world.translation
            if is_tree(ob):
                if self.inside(where.x, where.y):
                    self.trunks.append((where.x, where.y))
                continue
            if any(k in name for k in ('Attendant', 'Flower border', 'Garden carpet', 'Kite', 'Lily')):
                continue
            box = [world @ Vector(c) for c in ob.bound_box]
            if not self.touches(box) or not self.stands(ob, world):
                continue
            self.on_turf.append(ob)
            first = len(verts)
            verts += [world @ v.co for v in ob.data.vertices]
            faces += [tuple(first + i for i in p.vertices) for p in ob.data.polygons]
        self.tree = BVHTree.FromPolygons(verts, faces)

    def inside(self, x, y): return any(a <= x <= c and b <= y <= d for a, b, c, d, _z in self.rects)

    def touches(self, pts):
        lo, hi = ([f(p[i] for p in pts) for i in range(3)] for f in (min, max))
        return any(lo[0] < c and hi[0] > a and lo[1] < d and hi[1] > b and lo[2] < z + 1 and hi[2] > z for a, b, c, d, z in self.rects)

    def stands(self, ob, world):
        """Does any face of this object reach into the metre of air above the turf?"""
        co = [world @ v.co for v in ob.data.vertices]
        return any(max(co[i].z for i in p.vertices) > self.rects[0][4] + .01 and self.touches([co[i] for i in p.vertices]) for p in ob.data.polygons)

    def free(self, pts, z, trunk=.3):
        for x, y in pts:
            if self.tree.ray_cast(Vector((x, y, z + .004)), Vector((0, 0, 1)), 1.2)[0]:
                return False
        cx, cy = (sum(p[i] for p in pts) / len(pts) for i in (0, 1))
        r = max(math.hypot(p[0] - cx, p[1] - cy) for p in pts)
        return not any(math.hypot(x - cx, y - cy) < r + trunk and self.hits(pts, x, y, trunk) for x, y in self.trunks)

    @staticmethod
    def hits(pts, x, y, r):
        """Is a round trunk inside the outline or within r of its edge?"""
        odd = False
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            ex, ey = bx - ax, by - ay
            t = min(1, max(0, ((x - ax) * ex + (y - ay) * ey) / max(ex * ex + ey * ey, 1e-9)))
            if math.hypot(ax + ex * t - x, ay + ey * t - y) < r:
                return True
            odd ^= (ay > y) != (by > y) and x < ax + (y - ay) * ex / (ey or 1e-9)
        return odd


def flower_beds(turf, rng):
    """Kerbed beds as one mesh. The planted faces carry their species in "qm_kind", bare soil and kerbs have -1.

    Along the walks a ladder of oblong beds, planted tall and low in turn, as measured on the restored causeways of
    Hayat Bakhsh. Between the trees eight-pointed star beds with one plant each, after those of the Taj: no parterre
    pattern of the Delhi garden survives, so these are an inference.
    """
    st = Stone(material('Flagstone'), None)
    kinds = []
    def bed(outline, z, kind):
        first = len(st.f)
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) < 0:
            outline = outline[::-1]                            # counter-clockwise, so the soil faces up
        kerb = ((0, -.05), (0, .085), (.012, .100), (.062, .100), (.075, .085), (.075, .005))
        st.loft([[(x, y, z + h) for x, y in inset(outline, d)] for d, h in kerb], 0)
        st.face(tuple(range(len(st.v), len(st.v) + len(outline))), 1, False)
        st.v += [(x, y, z + .018) for x, y in inset(outline, .06)]
        kinds.extend([-1] * (len(st.f) - first))
        st.face(tuple(range(len(st.v), len(st.v) + len(outline))), 1, False)
        st.v += [(x, y, z + .022) for x, y in inset(outline, .17)]
        kinds.append(kind)
    tall, low = (0, 4, 1, 3), (5, 2, 5, 2)
    for x0, y0, x1, y1, z in turf.rects:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for along_x in (True, False):
            reach = (x1 - x0 if along_x else y1 - y0) / 2 - 1.7
            for s in (-1, 1):
                for e in (-1, 1):
                    n = 0
                    while 8.35 + (n + 1) * 2.25 < reach:
                        a, b = 8.35 + n * 2.25, 8.35 + n * 2.25 + 2.25
                        shape = [(s * a, e * 5.06), (s * b, e * 5.06), (s * b, e * 6.50), (s * a, e * 6.50)]
                        shape = [(cx + u, cy + v) if along_x else (cx + v, cy + u) for u, v in shape]
                        if turf.free(shape + [tuple(sum(p[i] for p in shape) / 4 for i in (0, 1))], z, .2):
                            bed(shape, z, (low if n % 2 else tall)[(n // 2) % 4])
                        n += 1
        i = 0
        while 20.5 + 9 * i + 1.9 < (x1 - x0) / 2 - 1.5:
            j = 0
            while 21 + 10 * j + 1.9 < (y1 - y0) / 2 - 1.5:
                for s in (-1, 1):
                    for e in (-1, 1):
                        px, py = cx + s * (20.5 + 9 * i), cy + e * (21 + 10 * j)
                        star = [(px + r * math.cos(k * math.pi / 8), py + r * math.sin(k * math.pi / 8))
                                for k in range(16) for r in ((1.75 if k % 2 == 0 else 1.75 * .765),)]
                        if turf.free(star, z):
                            bed(star, z, (3, 0, 2, 1, 4, 5)[(i + 2 * j) % 6])
                j += 1
            i += 1
    if not kinds:
        return None
    return st, kinds


def garden_tree(turf, soil_ob, clovers, flowers):
    """Scatter clover over the open turf and flowers over the beds."""
    def build(g, given, amount, clover_density, seed):
        here = g.node('GeometryNodeIsViewport').outputs[0]
        share = amount * (1 - g.val(here) * (1 - VIEWPORT_SHARE))
        beds = g.object(turf.beds, space='RELATIVE')
        nz = g.split(g.node('GeometryNodeInputNormal').outputs[0])[2]
        pick = g.node('FunctionNodeBooleanMath', {0: g.math('GREATER_THAN', nz, .9),
            1: g.node('GeometryNodeMaterialSelection', {0: next(m for m in turf.beds.data.materials if m and m.name.split('.')[0].endswith('Meadow'))}).outputs[0]})
        top = g.node('GeometryNodeSeparateGeometry', {0: beds, 1: pick.outputs[0]}, domain='FACE').outputs[0]
        points = g.node('GeometryNodeDistributePointsOnFaces', {'Mesh': top, 'Density': share * clover_density, 'Seed': seed}).outputs['Points']
        # Paving, platforms, pavilions and beds all cover the turf from above: keep only points with open air over them,
        # and far enough from the kerbs that a patch does not grow through them.
        blockers = g.join(given, beds, *(g.object(ob, space='RELATIVE') for ob in turf.on_turf if ob != turf.beds))
        blockers = g.node('GeometryNodeRealizeInstances', {0: blockers}).outputs[0]      # rays do not see instances
        p = g.node('GeometryNodeInputPosition').outputs[0]
        cover = g.node('GeometryNodeRaycast', {'Target Geometry': blockers, 'Source Position': g.vec('ADD', p, (0, 0, .004)),
                                               'Ray Direction': (0, 0, 1), 'Ray Length': 1.2}).outputs['Is Hit']
        edge = g.node('GeometryNodeProximity', {0: given}, target_element='FACES').outputs['Distance']
        cover = g.node('FunctionNodeBooleanMath', {0: cover, 1: g.math('LESS_THAN', g.val(edge), .35)}, operation='OR').outputs[0]
        open_turf = g.node('GeometryNodeDeleteGeometry', {'Geometry': points, 'Selection': cover}, domain='POINT').outputs[0]
        lush = g.noise(p, .22, 3.)
        size = g.rand(.80, 1.25, 1) * g.ease(lush, .3, .7, .78, 1.18)
        sward = scatter(g, open_turf, clovers, g.xyz(size, size, size * g.ease(g.noise(p, .55, 2.), .3, .7, .55, 1.45)), 2)
        parts = [given, sward]
        kind = g.named('qm_kind', 'INT')
        for k, (collection, gap) in enumerate(flowers):
            same = g.node('FunctionNodeCompare', {'A': kind, 'B': k}, data_type='INT', operation='EQUAL').outputs[0]
            soil = g.node('GeometryNodeSeparateGeometry', {0: given, 1: same}, domain='FACE').outputs[0]
            plants = g.node('GeometryNodeDistributePointsOnFaces', {
                'Mesh': soil, 'Distance Min': gap, 'Density Max': 3. / gap ** 2,
                'Density Factor': share, 'Seed': seed + k}, distribute_method='POISSON').outputs['Points']
            size = g.rand(.78, 1.18, 11 + k)
            parts.append(scatter(g, plants, collection, g.xyz(size, size, size), 20 + k, .10))
        return g.join(*parts)
    return geometry_group('Charbagh planting', build, Planting=(min(GARDEN, 1.), 0., 1.), Clover_per_square_metre=(1.7, 0., 4.), Seed=(float(SEED % 97), 0., 999.))


def scatter(g, points, collection, scale, seed, lean=.04):
    """One random member of a collection on every point, turned at random and leaning a little."""
    group = g.node('GeometryNodeCollectionInfo', {'Separate Children': True, 'Reset Children': True})
    group.inputs['Collection'].default_value = collection
    turn = g.node('FunctionNodeEulerToRotation', {0: g.rand((-lean, -lean, 0), (lean, lean, math.tau), seed, 'FLOAT_VECTOR')}).outputs[0]
    return g.node('GeometryNodeInstanceOnPoints', {
        'Points': points, 'Instance': group.outputs[0], 'Pick Instance': True,
        'Instance Index': g.rand(0, len(collection.objects) - 1, seed + 50, 'INT'), 'Rotation': turn, 'Scale': scale}).outputs[0]


def crown_tree(kind, sprigs):
    """Puts a leafy twig on every shard of a tree crown and rounds its trunk and boughs."""
    def build(g, given):
        slot = g.node('GeometryNodeInputMaterialIndex').outputs[0]
        parts = g.node('GeometryNodeSeparateGeometry', {0: given, 1: g.math('GREATER_THAN', g.val(slot), .5)}, domain='FACE')
        shards, wood = parts.outputs[0], parts.outputs[1]
        face = g.node('GeometryNodeInputIndex').outputs[0]
        def corner(k):
            c = g.node('GeometryNodeCornersOfFace', {'Face Index': face, 'Sort Index': k}).outputs[0]
            v = g.node('GeometryNodeVertexOfCorner', {0: c}).outputs[0]
            return g.out(g.node('GeometryNodeFieldAtIndex', {'Value': g.node('GeometryNodeInputPosition').outputs[0], 'Index': v},
                                domain='POINT', data_type='FLOAT_VECTOR'), 'Value')
        foot, tip = corner(0), corner(2)
        way = g.vec('SUBTRACT', tip, foot)
        turn = g.node('FunctionNodeAxesToRotation', {0: way, 1: g.node('GeometryNodeInputNormal').outputs[0]}, primary_axis='X', secondary_axis='Z').outputs[0]
        # Field values are read on the faces before they become points.
        held = shards
        for name, kind, value in (('qm_turn', 'QUATERNION', turn), ('qm_long', 'FLOAT', g.vec('LENGTH', way)), ('qm_slot', 'INT', slot)):
            held = g.node('GeometryNodeStoreNamedAttribute', {'Geometry': held, 'Name': name, 'Value': value}, domain='FACE', data_type=kind).outputs[0]
        # Two faces share the midrib of a broad leaf, so every other face is enough there.
        odd = g.math('MODULO', g.val(face), 2.)
        points = g.node('GeometryNodeMeshToPoints', {'Mesh': held, 'Position': foot, **({'Selection': odd} if kind == 'twig' else {})}, mode='FACES').outputs[0]
        size = g.val(g.named('qm_long')) * g.rand(.95, 1.25, 3)
        info = g.node('GeometryNodeCollectionInfo', {'Separate Children': True, 'Reset Children': True})
        info.inputs['Collection'].default_value = sprigs
        leaves = g.node('GeometryNodeInstanceOnPoints', {
            'Points': points, 'Instance': info.outputs[0], 'Pick Instance': True, 'Instance Index': g.val(g.named('qm_slot', 'INT')) - 1,
            'Rotation': g.named('qm_turn', 'QUATERNION'), 'Scale': g.xyz(size, size, size)}).outputs[0]
        leaves = g.node('GeometryNodeRealizeInstances', {0: leaves}).outputs[0]
        # The boughs are open tubes with loose faces: weld them, round them and roughen the bark.
        bark = g.node('GeometryNodeMergeByDistance', {'Geometry': wood, 'Distance': .002}).outputs[0]
        bark = g.node('GeometryNodeSubdivideMesh', {0: bark, 1: 1}).outputs[0]
        bark = g.node('GeometryNodeSubdivisionSurface', {0: bark, 1: 2}).outputs[0]
        p = g.node('GeometryNodeInputPosition').outputs[0]
        ridges = g.noise(g.vec('MULTIPLY', p, (14., 14., 2.2)), 1., 3., .6) - .5
        bark = g.node('GeometryNodeSetPosition', {'Geometry': bark, 'Offset': g.vec('SCALE', g.node('GeometryNodeInputNormal').outputs[0], scale=ridges * .045)}).outputs[0]
        bark = g.node('GeometryNodeSetShadeSmooth', {0: bark}).outputs[0]
        # Every tree would slow the viewport down, so it keeps the simple crowns. Renders always have the leaves.
        return g.node('GeometryNodeSwitch', {'Switch': g.node('GeometryNodeIsViewport').outputs[0], 'False': g.join(bark, leaves), 'True': given},
                      input_type='GEOMETRY').outputs[0]
    return geometry_group(f'Leaves, {kind}', build)


# ---------------------------------------------------------------- water

JETS, JET_REACH = 12, 2.331    # the modelled arcs P(t) = (2.37 t, 1.31 + 5 t - 5.91 t2) meet the water here


def tank_water():
    """The canal water of the fort, except that its reflections also follow the slope of real waves."""
    old = material('Canal')
    if not old:
        return None
    mat = old.copy()
    mat.name = PREFIX + 'Tank water'
    for n in [n for n in mat.node_tree.nodes if n.type == 'GROUP' and n.node_tree]:
        n.node_tree = n.node_tree.copy()                       # phase 1 keeps its shader in a group
        n.node_tree.name = PREFIX + 'Tank water'
        nt = n.node_tree
        slope = nt.nodes.new('ShaderNodeNewGeometry')
        for b in nt.nodes:
            if b.type in ('BUMP', 'FRESNEL') and not b.inputs['Normal'].is_linked:
                nt.links.new(slope.outputs['Normal'], b.inputs['Normal'])
    return mat


def ripple_tree(half, water, spray, height):
    """Rings that spread from the twelve jets where they fall, over a fine sheet with a coarse rim."""
    rng = random.Random(SEED)
    def build(g, given, amount):
        fine, step = 3.8, .2
        inner = g.node('GeometryNodeMeshGrid', {0: 2 * fine, 1: 2 * fine, 2: 401, 3: 401}).outputs[0]
        n = round(2 * half / step)
        outer = g.node('GeometryNodeMeshGrid', {0: n * step, 1: n * step, 2: n + 1, 3: n + 1}).outputs[0]
        p = g.node('GeometryNodeInputPosition').outputs[0]
        x, y, _z = g.split(p)
        far = g.math('MAXIMUM', g.math('ABSOLUTE', x), g.math('ABSOLUTE', y))
        outer = g.node('GeometryNodeDeleteGeometry', {0: outer, 1: g.math('LESS_THAN', far, fine)}, domain='FACE').outputs[0]
        t = g.val(g.node('GeometryNodeInputSceneTime').outputs['Seconds'])
        z = 0.
        for k in range(JETS):
            a, wave = math.tau * k / JETS, rng.uniform(.095, .135)
            speed = math.sqrt(9.81 * wave / math.tau)          # deep-water waves
            d = g.vec('DISTANCE', p, (JET_REACH * math.cos(a), JET_REACH * math.sin(a), 0))
            turn = (d - t * speed) * (math.tau / wave) + rng.uniform(0, 6.28)
            fade = g.math('EXPONENT', d * -1.15) / g.math('SQRT', d * 7. + 1.)
            z = g.math('COSINE', turn) * fade * .0085 + z
        moving = g.node('ShaderNodeTexNoise', {'Vector': p, 'W': t * .55, 'Scale': 3.6, 'Detail': 2.}, noise_dimensions='4D').outputs[0]
        z = (z + (g.val(moving) - .5) * .0075) * g.ease(far, fine, fine - .9) * amount * height
        sheet = g.node('GeometryNodeSetPosition', {'Geometry': g.join(inner, outer), 'Offset': g.xyz(0., 0., z)}).outputs[0]
        sheet = g.node('GeometryNodeSetShadeSmooth', {0: sheet}).outputs[0]
        def finish(geo, mat, carved):
            geo = g.node('GeometryNodeStoreNamedAttribute', {'Geometry': geo, 'Name': 'qm_carved', 'Value': carved}, domain='FACE', data_type='FLOAT').outputs[0]
            return g.node('GeometryNodeSetMaterial', {'Geometry': geo, 'Material': mat}).outputs[0]
        # Drops thrown up where each jet lands. Every drop rises and falls on its own clock.
        seeds = g.node('GeometryNodeMeshGrid', {0: 1., 1: 1., 2: JETS, 3: 14}).outputs[0]
        i = g.val(g.node('GeometryNodeInputIndex').outputs[0])
        jet = g.math('FLOOR', i / 14.) * (math.tau / JETS)
        clock = t * g.rand(1.9, 2.8, 5) + g.rand(0., 1., 6)
        life, turn = g.math('FRACT', clock), g.rand(0., math.tau, 7) + g.math('FLOOR', clock) * 2.4
        out = life * g.rand(.03, .17, 8) + .015
        at = g.xyz(g.math('COSINE', jet) * JET_REACH + g.math('COSINE', turn) * out, g.math('SINE', jet) * JET_REACH + g.math('SINE', turn) * out,
                   life * (1 - life) * g.rand(.10, .42, 9) + .003)
        seeds = g.node('GeometryNodeSetPosition', {'Geometry': seeds, 'Position': at}).outputs[0]
        ball = finish(g.node('GeometryNodeMeshIcoSphere', {0: 1., 1: 2}).outputs[0], spray, 1.)
        r = g.rand(.0025, .0070, 10)
        drops = g.node('GeometryNodeInstanceOnPoints', {'Points': seeds, 'Instance': ball, 'Scale': g.xyz(r, r, r)}).outputs[0]
        tank = g.node('GeometryNodeGeometryToInstance', {0: g.join(finish(sheet, water, 0.), drops)}).outputs[0]
        places = g.node('GeometryNodeMeshToPoints', {0: given}).outputs[0]
        return g.node('GeometryNodeInstanceOnPoints', {'Points': places, 'Instance': tank}).outputs[0]
    return geometry_group('Tank ripples', build, Height=(1., 0., 3.))


# ---------------------------------------------------------------- putting it in place

class Work:
    def __init__(self, scene):
        self.scene, self.report = scene, []
        self.root = bpy.data.collections.new(PREFIX + 'Garden and water')
        self.store = bpy.data.collections.new(PREFIX + 'Masters')
        for c in (self.root, self.store):
            scene.collection.children.link(c)
        self.store.hide_render = self.store.hide_viewport = True

    def users(self, name):
        """Objects called name, name.001 and so on, that this scene draws from a mesh of its own file."""
        return [o for o in self.scene.objects if o.type == 'MESH' and o.library is None and o.name.split('.')[0] == name]

    def unchanged(self, objects, name):
        mine = [o for o in objects if not changed(o)]
        if len(mine) < len(objects):
            self.report.append(f'{len(objects) - len(mine)} x {name} left alone, with modifiers or materials of their own')
        return mine

    def add(self, name, data, collection=None):
        ob = bpy.data.objects.new(PREFIX + name, data)
        (collection or self.store).objects.link(ob)
        return ob

    def shelf(self, name, meshes):
        """A collection of variants for a scatter to choose from, in a fixed order."""
        c = bpy.data.collections.new(PREFIX + name)
        self.store.children.link(c)
        for i, me in enumerate(meshes):
            self.add(f'{name} {i:02d}', me, c)
        return c

    def show(self, objects, tree):
        """Give each object one more modifier. It is the only thing this script changes on them."""
        for ob in objects:
            ob.modifiers.new(PREFIX + 'Detail', 'NODES').node_group = tree

    def replace(self, name, size, build):
        """Swap every object called name for an instance of a new master, if its mesh is the one the master was cut for."""
        obs = self.users(name)
        if not obs:
            self.report.append(f'no {name} found')
        by_mesh = {}
        for ob in self.unchanged(obs, name):
            by_mesh.setdefault(ob.data, []).append(ob)
        for me, same in by_mesh.items():
            try:                                               # one odd mesh does not stop the others
                box = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
                if max(abs(a - b) for a, b in zip(box, size)) > .12:
                    self.report.append(f'{name} left alone, its mesh "{me.name}" has another size')
                    continue
                master = self.add(name + ' master', build(me))
                self.show(same, geometry_group(name, lambda g, _given: g.object(master, True)))
                self.report.append(f'{len(same)} x {name}, {len(master.data.polygons)} faces each')
            except Exception as err:
                self.report.append(f'{name} with mesh "{me.name}" skipped ({err})')

    def carving(self):
        def span(me, i): return min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices)
        def stone(me, name): return next((m for m in me.materials if m), None) or material(name)
        self.replace('SM_Merlon', (1.616, .741, 2.1), lambda me: merlon_mesh('Merlon', 1.616, 2.1, -.36, .36, [stone(me, 'Agra')]))
        self.replace('SM_Arcade', (5.835, 6., 6.61), lambda me: arcade_mesh())
        def screen(name, pitch):
            def build(me):
                (x0, x1), (y0, y1), (z0, z1) = (span(me, i) for i in range(3))
                flat = x1 - x0 < y1 - y0                       # it stands along Y, or along X
                new = jali_mesh(name, y1 - y0 if flat else x1 - x0, z1 - z0, [stone(me, 'Makrana')], pitch)
                new.transform(Matrix.Translation(((x0 + x1) / 2, y0, z0)) if flat else
                              Matrix.Translation((x0, (y0 + y1) / 2, z0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'))
                return new
            return build
        self.replace('SM_Pierced screen', (.03, 2.308, 1.732), screen('Pierced screen', .085))
        self.replace('SM_Trellis | pierced octagons', (1.51, .144, 2.42), screen('Pierced window', .11))

    def garden(self):
        found = self.users('SM_Garden beds')
        beds = found[0] if found else None
        if len(found) > 1:
            self.report.append(f'only "{beds.name}" is planted, not its {len(found) - 1} copies')
        turf = beds and Turf(self.scene, beds)
        if not turf or not turf.rects:
            self.report.append('no turf on "SM_Garden beds" found, garden skipped')
            return
        rng, leaf = random.Random(SEED), plant_material()
        st, kinds = flower_beds(turf, rng) or (Stone(None, None), [])
        st.mats = (material('Flagstone'), soil_material())
        me = bpy.data.meshes.new(PREFIX + 'Flower beds')
        me.from_pydata(st.v, [], st.f)
        me.polygons.foreach_set('material_index', st.slot)
        for m in st.mats:
            me.materials.append(m)
        me.attributes.new('qm_kind', 'INT', 'FACE').data.foreach_set('value', kinds)
        me.attributes.new('qm_carved', 'FLOAT', 'FACE').data.foreach_set('value', [1.] * len(kinds))
        me.update()
        clovers = self.shelf('Clover and grass', [clover(rng).mesh(f'Clover {i}', leaf) for i in range(5)])
        flowers = [(self.shelf(name, [grow(rng).mesh(f'{name} {i}', leaf) for i in range(3)]), gap) for name, grow, gap in species()]
        ob = self.add('Flower beds', me, self.root)
        ob.modifiers.new(PREFIX + 'Planting', 'NODES').node_group = garden_tree(turf, ob, clovers, flowers)
        # The old flower strips and grass blades make way.
        old = self.users('SM_Flower border') + self.users('SM_Garden carpet | blades')
        if old:
            self.show(old, geometry_group('Replaced', lambda g, _given: g.join()))
        self.report.append(f'{sum(k >= 0 for k in kinds)} flower beds')

    def trees(self):
        kinds, found = {}, [o for o in self.scene.objects if o.type == 'MESH' and o.library is None and is_tree(o) and len(o.data.materials) > 1]
        for ob in self.unchanged(found, 'SM_Crown'):
            kinds.setdefault(ob.data, []).append(ob)
        trees = {}
        for me, obs in kinds.items():
            size = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
            kind = 'spray' if max(size[:2]) < .5 * size[2] else 'twig' if len(me.polygons) > 3000 else 'bough'
            if kind not in trees:
                rng = random.Random(SEED)
                trees[kind] = crown_tree(kind, self.shelf(f'Leaves, {kind}', [sprig(rng, kind).mesh(f'{kind} {i}', m) for i, m in enumerate(list(me.materials)[1:])]))
            master = self.add(f'Tree {me.name}', me)
            master.modifiers.new(PREFIX + 'Leaves', 'NODES').node_group = trees[kind]
            self.show(obs, geometry_group(f'Tree {me.name}', lambda g, _given, m=master: g.object(m, True)))
        self.report.append(f'{sum(map(len, kinds.values()))} trees in leaf')

    def water(self):
        beds, rings = next(iter(self.users('SM_Garden beds')), None), self.users('SM_Carved waterline')
        water = tank_water()
        if not beds or not rings or not water:
            self.report.append('no tanks found, ripples skipped')
            return
        me, spots, world = beds.data, {}, place(beds)
        wet = [i for i, m in enumerate(me.materials) if m and m.name.split('.')[0].endswith('Canal')]
        for ring in rings:                                     # the widest level sheet of water under each lotus ring
            c, best = place(ring).translation, None
            for p in me.polygons:
                if p.material_index in wet and p.area > 30:
                    v = [world @ me.vertices[i].co for i in p.vertices]
                    x, y = [q.x for q in v], [q.y for q in v]
                    if min(x) < c.x < max(x) and min(y) < c.y < max(y) and max(q.z for q in v) - min(q.z for q in v) < .01:
                        best = max(best or (-9,), (v[0].z, min(max(x) - min(x), max(y) - min(y)) / 2))
            if best:
                spots.setdefault(round(best[1] - .2, 1), []).append((c.x, c.y, best[0] + .013))
        for half, places in spots.items():
            pts = bpy.data.meshes.new(PREFIX + 'Tank centres')
            pts.from_pydata(places, [], [])
            ob = self.add('Tank ripples', pts, self.root)
            ob.modifiers.new(PREFIX + 'Ripples', 'NODES').node_group = ripple_tree(half, water, material('Canal'), RIPPLES)
        self.report.append(f'ripples on {sum(map(len, spots.values()))} tanks')


# ---------------------------------------------------------------- undo, run

def revert(scene):
    """Remove everything this script made, in every scene. Nothing else needs putting back."""
    for ob in bpy.data.objects:
        if ob.library is None:
            for md in [m for m in ob.modifiers if m.type == 'NODES' and m.node_group and m.node_group.name.startswith(PREFIX)
                       or m.name.startswith(PREFIX)]:
                ob.modifiers.remove(md)
    cols = []
    for s in [s for s in bpy.data.scenes if KEEP in s and s.library is None]:
        for item in list(s[KEEP].values()):                    # also if it was renamed or filed elsewhere meanwhile
            if isinstance(item, bpy.types.Object):
                bpy.data.objects.remove(item)
            elif item and item not in cols:
                cols.append(item)
        del s[KEEP]
        if s != scene:
            shared = any(o.name in scene.objects for o in s.objects)
            print(f'{TAG}: {s.name} ' + ('shares objects with this scene and shows only part of phase 3' if shared else
                                         'is back to its original state, only one scene at a time can have phase 3'))
    cols += [c for c in bpy.data.collections if c.name.startswith(PREFIX) and c.library is None and c not in cols]
    for col in cols:
        home = next((s for s in bpy.data.scenes if col in s.collection.children_recursive), scene).collection
        for guest in [c for c in col.children if c not in cols]:
            if guest.name not in home.children:
                home.children.link(guest)                      # someone else's collection: keep it
        for ob in list(col.objects):
            if ob.name.startswith(PREFIX):
                bpy.data.objects.remove(ob)
            elif all(c in cols for c in ob.users_collection) and ob.name not in home.objects:
                home.objects.link(ob)                          # someone else's object: keep it
    for col in cols:
        bpy.data.collections.remove(col)
    for store in (bpy.data.node_groups, bpy.data.meshes, bpy.data.materials, bpy.data.node_groups):
        for item in [i for i in store if i.name.startswith(PREFIX) and i.library is None and not i.users]:
            store.remove(item)                                 # anything still used belongs to a copy someone made

def main():
    scene = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    switched_off = [v for v in scene.view_layers for c in v.layer_collection.children if c.exclude and c.name.startswith(PREFIX + 'Garden')]
    revert(scene)                                              # makes every run start from the original scene
    if MODE == 'REVERT':
        bpy.context.view_layer.update()
        print(f'{TAG}: garden, water and carving taken away again')
        return
    work = Work(scene)
    for what, wanted, build in (('carving', CARVING, work.carving), ('garden', GARDEN > 0, work.garden),
                                ('trees', TREE_LEAVES, work.trees), ('water', RIPPLES > 0, work.water)):
        if wanted:
            try:
                build()
            except Exception as err:
                print(f'{TAG}: {what} skipped ({err})')
    scene[KEEP] = {str(i): o for i, o in enumerate([*work.root.objects, *work.store.all_objects, work.root, work.store, *work.store.children])}
    for view_layer in switched_off:
        view_layer.layer_collection.children[work.root.name].exclude = True
    bpy.context.view_layer.update()
    print(f'{TAG}: ' + '; '.join(work.report))


main()
