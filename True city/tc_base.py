"""tc_base.py : what every part of the true city shares.

Loads three things that already exist in this project and lets them build at true positions:
  K    the original building kit (kit.py and the 36 files after it): halls, doorways, domes, stairs, screens, wells
  P1   phase 1: masonry mask, live bevels, hidden masters for shapes used more than once
  P3   phase 3: carved arcade bays, merlons, pierced screens, planting

World axes: metres, x = 0 at the Lahori Gate, +x east to the river, +y north, palace axis y = 0.
z = 0 is today's roadway through the Lahori Gate (survey 211.60 m). 1 gaz = 0.812 m.
All positions and levels come from "City research/Working/city_data.py".
"""
import json
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
IMPERIAL = os.path.dirname(HERE)
RESEARCH = os.path.join(IMPERIAL, 'City research', 'Working')
for p in (IMPERIAL, HERE, RESEARCH):
    if p not in sys.path:
        sys.path.insert(0, p)
import city_data as C                                               # noqa: E402  the measured plan

TAG = 'QM6'
PREFIX = TAG + ' '
G = C.G                                                             # one gaz in metres
PART = {p['code']: p for p in C.P}
SURE = {'A': 'measured', 'B': 'recorded', 'C': 'likely', 'D': 'supposition'}


def _library(name):
    """A phase script as a library: everything it defines, without running it."""
    with open(os.path.join(IMPERIAL, name), encoding='utf8') as f:
        text = f.read()
    body, call = text.rsplit('\nmain()', 1)
    assert not call.strip(), name + ' does not end with main()'
    space = {'__name__': name}
    exec(compile(body, name, 'exec'), space)
    return space


def _kit():
    here = os.getcwd()
    try:
        import scene
        return scene.K
    finally:
        os.chdir(here)


K, P1, P3 = _kit(), _library('phase1_stone_water_bevel.py'), _library('phase3_garden_water_carving.py')
OLD_UNITS = set(K.units)
material = P3['material']
FAMILY = {n: f for f, names in (('sandstone', P1['SANDSTONE']), ('marble', P1['MARBLE']), ('plaster', P1['PLASTER']), ('water', P1['WATER']),
                                ('turf', P1['TURF']), ('earth', P1['EARTH']), ('leaf', P1['LEAF'])) for n in names}


def mid(shape):
    xs, ys = zip(*shape)
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def extent(shape):
    xs, ys = zip(*shape)
    return min(xs), max(xs), min(ys), max(ys)


class Builder:
    """Turns kit shapes into meshes and places them. Every object is tagged with its part code and how sure its place is."""

    def __init__(self, scene=None):
        self.scene = scene or bpy.context.scene
        self.root = bpy.data.collections.new(PREFIX + 'True city')
        self.scene.collection.children.link(self.root)
        self.cols, self.meshes, self.arcades, self.beds, self.crowns = {}, {}, {}, [], {}

    # ---- collections and objects

    def col(self, name):
        """A collection under the city, made on first use. 'Quarters/Workshops' nests."""
        if name not in self.cols:
            parent = self.col(name.rsplit('/', 1)[0]) if '/' in name else self.root
            c = self.cols[name] = bpy.data.collections.new(PREFIX + name.rsplit('/', 1)[-1])
            parent.children.link(c)
        return self.cols[name]

    def add(self, data, at, col, part='', sure='C', name=None):
        """Place a mesh (or light) datablock. Same data, many objects: Cycles stores it once."""
        ob = bpy.data.objects.new(PREFIX + (name or data.name.removeprefix(PREFIX)), data)
        ob.matrix_world = at
        ob['part'], ob['certainty'] = part, SURE[sure]
        self.col(col).objects.link(ob)
        return ob

    def put(self, unit, x=0., y=0., z=0., r=0., s=1., col='Loose', part='', sure='C'):
        """Place a unit (one made with unit() or any unit of the old kit) at x, y, z, turned by r radians."""
        return self.add(self.mesh(unit), Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(s, 4), col, part, sure)

    # ---- shapes

    @contextmanager
    def unit(self, name):
        """with b.unit('Court wall'): K.box(...); K.arch(...)   Names must be new."""
        assert name not in K.units, f'unit "{name}" exists already'
        K.start(name)
        yield K
        assert K.units[name][0], f'unit "{name}" is empty'

    def mesh(self, unit):
        """The Blender mesh of a kit unit, welded, with the fort's own materials."""
        if unit in self.meshes:
            return self.meshes[unit]
        carved = {'Merlon': 'QM3 SM_Merlon master', 'Trellis | pierced octagons': 'QM3 SM_Trellis | pierced octagons master', 'Pierced screen': 'QM3 SM_Pierced screen master'}.get(unit)
        ready = next((m for m in bpy.data.meshes if carved and m.name.startswith((carved, carved.replace(' master', '')))), None)
        if ready:                                                   # phase 3 already cut a finer one
            self.meshes[unit] = ready
            return ready
        p, _n, t, ids = K.arrays(unit)
        verts, idx = np.unique(p.reshape(-1, 3).round(5), axis=0, return_inverse=True)
        q = idx.reshape(-1, 4)
        mask = q != np.roll(q, -1, axis=1)
        keep = mask.sum(1) > 2
        me = bpy.data.meshes.new(PREFIX + unit)
        me.from_pydata(verts.tolist(), [], [row[ok].tolist() for row, ok in zip(q[keep], mask[keep])])
        used, slot = np.unique(ids[keep], return_inverse=True)
        names = list(K.mats)
        for i in used:
            m = material(names[i])
            assert m, f'{unit}: material {names[i]} is not in this file'
            me.materials.append(m)
        smooth = np.zeros(len(p), bool)
        for a, b in K.smooth[id(K.units[unit][0])]:
            smooth[a:b] = True
        me.polygons.foreach_set('material_index', slot.astype(np.int32))
        me.polygons.foreach_set('use_smooth', smooth[keep])
        me.uv_layers.new(name='Stone • metres').data.foreach_set('uv', t[keep][mask[keep]].astype(np.float32).ravel())
        me.validate()
        me.update()
        self.meshes[unit] = me
        return me

    @contextmanager
    def old_kit(self, col, part='', sure='C', move=Matrix.Identity(4)):
        """Run old kit code that places its own pieces (K.hall, K.put). They land in col, moved by a rigid matrix."""
        before = len(K.places)
        yield K
        made, K.places[before:] = K.places[before:], []
        for _group, unit, x, y, z, r, s, _motion in made:
            self.add(self.mesh(unit), move @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(s, 4), col, part, sure)

    def prism(self, name, outline, z0, z1, mat, col, part='', sure='C', side=None):
        """A solid from an outline (any simple polygon) between two levels. side = another material for its faces."""
        from mathutils.geometry import tessellate_polygon
        pts = [Vector((x, y, 0)) for x, y in outline]
        if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
            pts.reverse()
        n = len(pts)
        v = [(p.x, p.y, z) for z in (z0, z1) for p in pts]
        tris = [t if (pts[t[1]] - pts[t[0]]).cross(pts[t[2]] - pts[t[0]]).z > 0 else t[::-1] for t in tessellate_polygon([pts])]
        f = [tuple(n + i for i in t) for t in tris] + [tuple(reversed(t)) for t in tris] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        me = bpy.data.meshes.new(PREFIX + name)
        me.from_pydata(v, [], f)
        me.materials.append(material(mat))
        me.materials.append(material(side or mat))
        me.polygons.foreach_set('material_index', [0] * (2 * len(tris)) + [1] * n)
        me.update()
        return self.add(me, Matrix.Identity(4), col, part, sure)

    def arcade(self, p, q, z, col, part='', sure='C'):
        """A row of carved one-storey arcade bays (phase 3) from p to q. It opens to the RIGHT of p to q; its back wall stands
        4.7 m to the left. 6.6 m high with its small merlons, 5.5 to the roof. Ends exactly at p and q."""
        L, r = math.dist(p, q), math.atan2(q[1] - p[1], q[0] - p[0])
        n = max(1, round(L / 5.37))
        bay = L / n
        key = min(self.arcades, key=lambda k: abs(k - bay), default=None)
        if key is None or abs(key / bay - 1) > .004:                # stretched by less than 0.4 %, else cut a new one
            key = round(bay, 3)
            self.arcades[key] = P3['arcade_mesh'](key)
            self.arcades[key].name = PREFIX + f'Arcade bay {key:.2f}'
        for i in range(n):
            t = (i + .5) * bay
            at = Matrix.Translation((p[0] + t * math.cos(r), p[1] + t * math.sin(r), z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((bay / key, 1, 1, 1))
            self.add(self.arcades[key], at, col, part, sure)

    def water(self, name, outline, z, col, part='', sure='C', mat='Canal'):
        """A still sheet of water. Give the ground below it a zone with a bed 0.3 to 1 m lower."""
        me = bpy.data.meshes.new(PREFIX + name)
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(outline, [*outline[1:], outline[0]]))
        me.from_pydata([(x, y, z) for x, y in (outline if area > 0 else outline[::-1])], [], [tuple(range(len(outline)))])
        me.materials.append(material(mat))
        me.attributes.new('qm_carved', 'FLOAT', 'FACE')
        return self.add(me, Matrix.Identity(4), col, part, sure)

    # ---- planting

    def roots(self):
        """The spreading foot of a trunk; the old trees went into the ground like poles."""
        name = PREFIX + 'Tree roots'
        if name not in bpy.data.objects:
            n, rings = 40, [(2.5, -.12), (1.9, .03), (1.45, .16), (1.18, .36), (1.02, .62), (.94, .8)]
            pts = [(.23 * r * (1 + (r - .94) * .28 * math.cos(5 * a + math.sin(2 * a))) * math.cos(a), .23 * r * (1 + (r - .94) * .28 * math.cos(5 * a + math.sin(2 * a))) * math.sin(a), z)
                   for r, z in rings for a in (math.tau * i / n for i in range(n))]
            me = bpy.data.meshes.new(name)
            me.from_pydata(pts, [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)])
            uv = me.uv_layers.new(name='Stone • metres')
            for loop in me.loops:
                x, y, z = pts[loop.vertex_index]
                uv.data[loop.index].uv = math.atan2(y, x) * .23, z
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
            me.materials.append(bpy.data.materials['MAT_Teak'])
            bpy.data.objects.new(name, me)
        return bpy.data.objects[name]

    def tree(self, x, y, z, kind='broad', s=1., col='Trees', part='', sure='D'):
        """A tree in full leaf. kind: 'broad' (about 9 m high at s = 1; orange trees s = .4, mangoes 1.2) or 'cypress' (about 9 m).
        Which of the crowns, and the turn and exact size, follow from the position, so every run gives the same garden."""
        rng = random.Random(f'{x:.2f} {y:.2f}')
        i = 4 if kind == 'cypress' else rng.randrange(4)
        if i not in self.crowns:
            c = self.crowns[i] = bpy.data.collections.new(PREFIX + f'Tree {i}')
            c.objects.link(next(o for o in bpy.data.objects if o.name.startswith(f'QM3 Tree Crown{i}')))
            if i < 4:
                c.objects.link(self.roots())
        ob = bpy.data.objects.new(PREFIX + ('Cypress' if i == 4 else 'Tree'), None)
        ob.instance_type, ob.instance_collection, ob.empty_display_size = 'COLLECTION', self.crowns[i], .5
        ob.matrix_world = Matrix.Translation((x, y, z - .05)) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z') @ Matrix.Scale(s * rng.uniform(.88, 1.12), 4)
        ob['part'], ob['certainty'] = part, SURE[sure]
        self.col(col).objects.link(ob)
        return ob

    def bed(self, outline, z, kind=0):
        """A flower bed with a stone kerb on turf at level z, planted in finish(). kind 0 to 5 = the species in FLOWERS.
        Keep it 0.3 m clear of walls, trunks and other beds."""
        self.beds.append((outline, z, kind))

    def plant(self):
        """All flower beds in one mesh, their flowers, and clover over every zone of the ground that is made of Meadow."""
        v, f, holder = [], [], lambda name, me: bpy.data.objects.new(PREFIX + name, me)
        for ob in self.root.all_objects:
            if ob.type == 'MESH' and ob.data.name.startswith(PREFIX + 'Ground | ') and ob.data.materials[0].name.split('.')[0] == 'MAT_Meadow':
                n = len(v)
                v += [p.co[:] for p in ob.data.vertices]
                f += [tuple(n + i for i in p.vertices) for p in ob.data.polygons if p.material_index == 0]
        if not f:
            return
        turf = type('Turf', (), {})()
        me = bpy.data.meshes.new(PREFIX + 'Open turf')
        me.from_pydata(v, [], f)
        me.materials.append(material('Meadow'))
        turf.beds, turf.on_turf = holder('Open turf', me), []
        store = bpy.data.collections.new(PREFIX + 'Planting stock')
        self.scene.collection.children.link(store)
        store.hide_render = store.hide_viewport = True
        store.objects.link(turf.beds)
        st, kinds = P3['Stone'](material('Flagstone'), P3['soil_material']()), []
        for outline, z, kind in self.beds:
            first = len(st.f)
            if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) < 0:
                outline = outline[::-1]
            kerb = ((0, -.05), (0, .085), (.012, .100), (.062, .100), (.075, .085), (.075, .005))
            st.loft([[(x, y, z + h) for x, y in P3['inset'](outline, d)] for d, h in kerb], 0)
            for d, h in ((.06, .018), (.17, .022)):
                st.face(tuple(range(len(st.v), len(st.v) + len(outline))), 1, False)
                st.v += [(x, y, z + h) for x, y in P3['inset'](outline, d)]
            kinds += [-1] * (len(st.f) - first - 1) + [kind]
        me = bpy.data.meshes.new(PREFIX + 'Flower beds')
        me.from_pydata(st.v, [], st.f)
        for m in st.mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', st.slot)
        me.attributes.new('qm_kind', 'INT', 'FACE').data.foreach_set('value', kinds)
        me.attributes.new('qm_carved', 'FLOAT', 'FACE').data.foreach_set('value', [1.] * len(kinds))
        rng, leaf = random.Random(P3['SEED']), P3['plant_material']()

        def shelf(name, meshes):
            c = bpy.data.collections.new(PREFIX + name)
            store.children.link(c)
            for i, m in enumerate(meshes):
                c.objects.link(holder(f'{name} {i:02d}', m))
            return c
        clovers = shelf('Clover and grass', [P3['clover'](rng).mesh(f'Clover {i}', leaf) for i in range(5)])
        flowers = [(shelf(name, [grow(rng).mesh(f'{name} {i}', leaf) for i in range(3)]), gap) for name, grow, gap in P3['species']()]
        ob = self.add(me, Matrix.Identity(4), 'Trees', '', 'D')
        ob.modifiers.new(PREFIX + 'Planting', 'NODES').node_group = P3['garden_tree'](turf, ob, clovers, flowers)

    # ---- the last step

    def finish(self):
        """The planting; then phase 1's masonry mask, corrected faces and live bevels, on the new meshes only."""
        self.plant()
        fam = {m.name: FAMILY[n] for m in bpy.data.materials for n in [m.name.split('.')[0].removeprefix('MAT_')] if n in FAMILY}
        fam.update({m.name: 'sandstone' for m in bpy.data.materials if m.name.split('.')[0] in ('MAT_Red sandstone',)})
        users = {}
        for ob in self.root.all_objects:
            if ob.type == 'MESH' and not ob.modifiers and ob.data.name.startswith(PREFIX):
                users.setdefault(ob.data, []).append(ob)
        scales = P1['mesh_scales'](users)
        for me in list(users):
            f = [fam.get(m.name) if m else None for m in me.materials]
            if me.attributes.get('qm_carved') or me.name.startswith(PREFIX + 'Arcade bay'):
                del users[me]                                       # cut by phase 3, finished
            elif any(x in ('sandstone', 'marble', 'plaster', 'water') for x in f):
                carved = ~P1['flat_faces'](me, f, scales[me])
                me.attributes.new('qm_carved', 'FLOAT', 'FACE').data.foreach_set('value', carved.astype(np.float32))
        targets = P1['modifier_targets']
        P1['modifier_targets'] = lambda scene: set()                # nothing new is a target, and the scan is slow on a big scene
        bpy.context.view_layer.update()
        try:
            return P1['bevel_everything'](self.scene, fam, users, scales)
        finally:
            P1['modifier_targets'] = targets


def self_check():
    """Shapes land where they are told to."""
    b = Builder()
    with b.unit('check post') as k:
        k.box(k.b, 0, 0, 0, 1, 2, 3)
    ob = b.put('check post', 10, 20, 1, math.pi / 2)
    bpy.context.view_layer.update()
    lo, hi = (np.array(f([ob.matrix_world @ Vector(c) for c in ob.bound_box], axis=0)) for f in (np.min, np.max))
    assert np.allclose(lo, (9, 19.5, 1)) and np.allclose(hi, (11, 20.5, 4)), (lo, hi)
    b.arcade((0, 0), (0, 53), 2, 'Courts')
    bays = [o for o in b.col('Courts').objects]
    bpy.context.view_layer.update()
    assert len(bays) == 10 and abs(bays[0].matrix_world.translation.y - 2.65) < 1e-4
    back = min((bays[0].matrix_world @ v.co).x for v in bays[0].data.vertices)
    assert -5.1 < back < -4.6, back                                 # heading north, the back wall stands to the west
    print('tc_base self-check passed', b.finish())


if __name__ == '__main__':
    self_check()
