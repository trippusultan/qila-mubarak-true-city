"""tc_reuse.py : the finished buildings of the present model whose size is right, moved to their true places and levels.

Each building keeps its own shapes, stone, lamps and furniture. Everything of one building gets one and the same rigid move, so nothing
inside it shifts. They are copies: "Qila Mubarak - Covered Bazaar.blend" is read and never written.

  Lahori Gate, Delhi Gate                     the outworks are cut off and built new in tc_halls.py, they were 10 m too short
  Rang Mahal, Jahanara's palace, Diwan-i-Khas  river face on the wall line, floors at the surveyed level
  Moti Masjid                                  its domes made smaller: before 1857 they were of gilt metal, and lower
"""
import os
import re

import bmesh
import bpy
import numpy as np

import tc_base as T
from tc_base import Matrix, Vector

SOURCE = os.path.join(T.IMPERIAL, 'Qila Mubarak - Covered Bazaar.blend')
RIVER = 484.6                                                       # the outer face of the river wall
LEAVE = re.compile(r'Attendant|Kite|Crown|^CAM_|^QM4|^LGT_|haze|Floodplain|Sloped plain|Retaining|Circuit|Axial|Arcade|Garden|Merlon|Paradise bank'
                   r'|Baths and retreats|channel head|revetment|footings|blind panel|River burj|northern return|causeway|bent lane|approach|Darbar rail|Curtain')
MOVES = {                                                           # old box x0, x1, y0, y1; move; collection; part; sure
    'lahori': ((-50, 10.2, -37, 64), (0, 0, 0), 'Gates/Lahori Gate', '1', 'A'),
    'delhi': ((136, 242, -412, -350), (-37.55, -37.5, -.3), 'Gates/Delhi Gate', '23', 'A'),
    'rang': ((474, 500, -26, 26), (-13.9, 0, -.95), 'River palaces/Rang Mahal', '7', 'A'),
    'diwan': ((472, 501, 66, 100), (-13.9, 4.5, -1.10), 'River palaces/Diwan-i-Khas', '9', 'A'),
    'jahanara': ((472, 502, -164, -134), (-13.9, 21.35, -1.15), 'River palaces/Palace of Jahanara', '12', 'A'),
    'moti': ((434, 462, 119, 139), (-19.0, -2.0, -1.0), 'Moti Masjid', '11', 'A'),
}
SUITES = 'SM_River | partitioned suites'                            # rooms of three palaces in one mesh: cut apart below


def names_wanted(names):
    return [n for n in names if n.startswith(('SM_', 'QM2 ')) and not LEAVE.search(n)]


def load(names=names_wanted):
    """Copies of the objects, not yet in any collection."""
    with bpy.data.libraries.load(SOURCE, link=False) as (src, dst):
        dst.objects = names(src.objects)
    for m in [m for m in bpy.data.materials if re.search(r'\.\d{3}$', m.name)]:      # in a test file the materials are there already
        if m.name[:-4] in bpy.data.materials:
            m.user_remap(bpy.data.materials[m.name[:-4]])
            bpy.data.materials.remove(m)
    return [o for o in dst.objects if o]


def box(ob):
    if ob.type != 'MESH':
        return ob.matrix_basis.translation.copy(), ob.matrix_basis.translation.copy()
    pts = [ob.matrix_basis @ v.co for v in ob.data.vertices] if len(ob.data.vertices) < 2000 else [ob.matrix_basis @ Vector(c) for c in ob.bound_box]
    return Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))


def keep_faces(me, test):
    """Take away the polygons whose middle fails the test."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not test(f.calc_center_median())], context='FACES')
    bm.to_mesh(me)
    bm.free()


def coordinates(me):
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    return co.reshape(-1, 3)


def smaller_domes(b, ob):
    """The three domes of the mosque stood 14.3 high; the marble ones of after 1857 reach 11.3 and the first, of gilt metal, were smaller.
    Outer shells shrink evenly and stand on low marble drums, the inner ones become shallow vaults inside those drums."""
    me, co = ob.data, coordinates(ob.data)
    up = list(range(len(co)))

    def find(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    metal = {i for i, m in enumerate(me.materials) if m and any(k in m.name for k in ('Gilt copper', 'Gilding', 'Parcel gilt'))}
    faces = {}
    for p in me.polygons:
        for i in p.vertices[1:]:
            up[find(i)] = find(p.vertices[0])
    for p in me.polygons:
        if p.material_index in metal:
            faces.setdefault(find(p.vertices[0]), set()).update(p.vertices)
    foot, base, factor, y = 7.11, 8.5, .571, 3.29                   # local heights, 1 m above the true ones
    for part in faces.values():
        part = np.array(sorted(part))
        lo, hi = co[part].min(0), co[part].max(0)
        x = min((-4.04, 0, 4.04), key=lambda c: abs(c - (lo[0] + hi[0]) / 2))
        if lo[2] < 7.05 or abs((lo[1] + hi[1]) / 2 - y) > 2.3 or abs((lo[0] + hi[0]) / 2 - x) > 1.9:
            continue
        shell = lo[2] > 7.6 and hi[0] - lo[0] > 3.8
        if shell or lo[2] >= (11.3 if x == 0 else 10.45):
            co[part] = (co[part] - (x, y, 7.84 if x == 0 else 7.71)) * factor + (x, y, base if x == 0 else base - .25)
        else:
            co[part, 2] = foot + (co[part, 2] - foot) * .30
    me.vertices.foreach_set('co', co.ravel())
    me.update()
    with b.unit('Moti Masjid | drum of a dome') as k:
        k.lat(k.w, 0, 0, 0, [(1.98, -.9), (1.98, -.1), (1.90, 0), (1.86, .06), (1.80, .10), (1.80, .72), (1.86, .78), (1.92, .84), (1.86, .92), (1.45, .99), (1.1, 1.02), (0, 1.02)], 48)
        for i in range(16):
            k.lat(k.g, 1.84 * T.math.cos(i * T.math.pi / 8), 1.84 * T.math.sin(i * T.math.pi / 8), .40, [(0, -.05), (.05, -.03), (.05, .03), (0, .05)], 8)
    for x in (-4.04, 0, 4.04):
        at = ob.matrix_world @ Vector((x, y, base - 1.0 if x == 0 else base - 1.25))
        b.put('Moti Masjid | drum of a dome', *at, col='Moti Masjid', part='11', sure='D')


def loose_stems(me):
    """Two thin stems without leaf or flower lie half sunk in each upper panel of the old piers. Returns how many faces went."""
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, gone = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        part, todo = {v}, [v]
        while todo:
            for e in todo.pop().link_edges:
                for w in e.verts:
                    if w not in part:
                        part.add(w)
                        todo.append(w)
        seen |= part
        z = [w.co.z for w in part]
        if len(part) in (10, 64) and min(z) > 1.9 and max(z) - min(z) < .25:
            gone += {f for w in part for f in w.link_faces}
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(me)
    bm.free()
    return len(gone)


def flush_with_wall(ob, floor):
    """The old plinths reached up to 1.1 m over the river wall. Below the floor nothing may stand out from the wall."""
    w, co = ob.matrix_world, coordinates(ob.data)
    at = co @ np.array(w.to_3x3()).T + np.array(w.translation)
    out = (at[:, 2] < floor + .06) & (at[:, 0] > RIVER + .05)
    if out.any():
        at[out, 0] = RIVER + .05
        back = w.inverted()
        ob.data.vertices.foreach_set('co', (at @ np.array(back.to_3x3()).T + np.array(back.translation)).ravel())
        ob.data.update()
    return int(out.sum())


def build(b):
    objects = load()
    placed = {k: 0 for k in MOVES}
    print('loose stems:', {me.name: loose_stems(me) for me in {ob.data for ob in objects if ob.type == 'MESH'} if me.name.endswith('| shaft') or me.name.startswith('Khas • marble')})
    for ob in objects:
        lo, hi = box(ob)
        for key, ((x0, x1, y0, y1), move, col, part, sure) in MOVES.items():
            if ob.name.startswith(SUITES):
                if key not in ('rang', 'jahanara'):
                    continue
                me = ob.data.copy()
                w = ob.matrix_basis.copy()
                keep_faces(me, lambda c: y0 < (w @ c).y < y1)
                me.name = SUITES + ' ' + key
                piece = ob.copy()
                piece.data = me
            elif x0 - .7 <= lo.x and hi.x <= x1 + .7 and y0 - .7 <= lo.y and hi.y <= y1 + .7:
                piece = ob
            else:
                continue
            piece.matrix_world = Matrix.Translation(move) @ ob.matrix_basis
            piece['part'], piece['certainty'] = part, T.SURE[sure]
            b.col(col).objects.link(piece)
            placed[key] += 1
            if piece is ob:
                break
    for ob in objects:
        if not ob.users_collection:
            bpy.data.objects.remove(ob)
    bpy.context.view_layer.update()
    smaller_domes(b, next(o for o in b.col('Moti Masjid').objects if 'inner sanctuary' in o.name))
    for key in ('rang', 'diwan', 'jahanara'):
        for ob in b.col(MOVES[key][2]).objects:
            if ob.type == 'MESH' and ob.data.users == 1:
                flush_with_wall(ob, T.PART[MOVES[key][3]]['floor'])
    print('reused:', placed)


VIEWS = {
    'lahori': ((-120, 60, 12), (-20, 10, 8), 32), 'lahori_in': ((60, 30, 14), (4, 0, 9), 32),
    'rang': ((425, 22, 3), (470, 0, 3), 26), 'diwan': ((436, 70, 2), (472, 88, 3), 26), 'moti': ((455, 150, 9), (428, 127, 4), 32), 'moti_in': ((436, 127, 1.7), (424, 127, 3.4), 22),
    'jahanara': ((436, -150, 3), (470, -128, 3), 26), 'river': ((540, 40, 1), (480, 20, 2), 26),
}
