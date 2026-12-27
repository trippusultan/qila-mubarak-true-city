"""tc_ground.py : the ground of the whole fort as one exact map of levels.

Every court, garden, street, tank or ditch is a zone: an outline, a level and a surface. Where zones overlap, the one with the
higher rank wins. Neighbours meet exactly, and a step in level gets a vertical stone riser, so there are no gaps and nothing floats.

zone(name, outline, z, mat, side='Agra', rank=1, part='', sure='C', holes=(), grid=0, water=None)
  outline  list of (x, y), any order, not closed. holes = outlines cut out of it.
  z        a level in metres, or a function of (x, y) for slopes and ramps. For anything that is not one flat plane give
           grid = spacing in metres of the extra points that follow the function.
           water = level of the water on it: more points follow the edge of the water, or it would run in zigzags.
  mat      surface material: Flagstone, Agra, Paving, Makrana, Loam, Meadow, Alluvial silt, 'QM3 Watered soil', Delhi quartzite ...
  side     material of the risers below its edge.
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tc_base as T                                                # noqa: E402


def zone(name, outline, z, mat, side='Agra', rank=1, part='', sure='C', holes=(), grid=0, water=None):
    return dict(name=name, outline=[tuple(p) for p in outline], z=z, mat=mat, side=side, rank=rank, part=part, sure=sure, holes=[list(h) for h in holes], grid=grid, water=water)


def inside(p, ring):
    x, y, hit = p[0], p[1], False
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
    return hit


def shoreline(z, x, y, step, water):
    """Points at the edge of the water in the square of 2 x 2 steps that begins at x, y."""
    if abs(z(x, y) - water) > 1.2:
        return
    for i in (0, 1):
        for j in (0, 1):
            p = x + i * step, y + j * step
            for q in ((p[0] + step, p[1]), (p[0], p[1] + step)):
                a, c, wet = p, q, z(*p) < water
                if (z(*q) < water) == wet:
                    continue
                for _ in range(12):
                    m = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2
                    a, c = (m, c) if (z(*m) < water) == wet else (a, m)
                yield a


def lay(b, zones, col='Ground'):
    """Build the ground. Returns level(x, y) for the finished surface."""
    pts, faces, owner = [], [], []
    for i, zn in enumerate(zones):
        for ring, sign in [(zn['outline'], 1)] + [(h, -1) for h in zn['holes']]:
            ring = [p for p, q in zip(ring, ring[1:] + ring[:1]) if math.dist(p, q) > 1e-3]
            if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(ring, ring[1:] + ring[:1])) < 0:
                ring = ring[::-1]
            faces.append(list(range(len(pts), len(pts) + len(ring))))
            pts += ring
            owner.append((i, sign))
    order = sorted(range(len(zones)), key=lambda i: -zones[i]['rank'])

    def top(p):
        return next((i for i in order if inside(p, zones[i]['outline']) and not any(inside(p, h) for h in zones[i]['holes'])), None)
    for i, zn in enumerate(zones):
        if zn['grid']:
            x0, x1, y0, y1 = T.extent(zn['outline'])
            g = zn['grid']
            for a in range(math.ceil(x0 / g), math.floor(x1 / g) + 1):
                for c in range(math.ceil(y0 / g), math.floor(y1 / g) + 1):
                    p = (a * g + .013 * (c % 3), c * g + .011 * (a % 3))
                    if top(p) == i:
                        pts.append(p)
                        if zn['water'] is not None:
                            pts += [q for q in shoreline(zn['z'], *p, g / 2, zn['water']) if top(q) == i]
    # Measured from the middle of the fort, so single-precision points stay exact to a tenth of a millimetre.
    v, _e, f, _ov, _oe, of = delaunay_2d_cdt([Vector((x - 240, y)) for x, y in pts], [], faces, 0, 2e-4)
    v = [(p.x + 240, p.y) for p in v]
    own = []
    for tri, src in zip(f, of):
        cover = {}
        for k in src:
            i, s = owner[k]
            cover[i] = min(cover.get(i, 1), s)
        own.append(max((i for i, s in cover.items() if s > 0), key=lambda i: (zones[i]['rank'], i), default=None))

    def height(i, k): return zones[i]['z'](*v[k]) if callable(zones[i]['z']) else zones[i]['z']
    mesh = {i: ([], [], [], {}) for i in range(len(zones))}         # verts, faces, slot, index of (point, level)

    def corner(i, k, z):
        verts, _f, _s, idx = mesh[i]
        key = (k, round(z, 4))
        if key not in idx:
            idx[key] = len(verts)
            verts.append((*v[k], z))
        return idx[key]
    edges = {}
    for t, (tri, i) in enumerate(zip(f, own)):
        if i is None:
            continue
        (ax, ay), (bx, by), (cx, cy) = (v[k] for k in tri)
        if (bx - ax) * (cy - ay) - (cx - ax) * (by - ay) < 0:
            tri = tri[::-1]
        mesh[i][1].append(tuple(corner(i, k, height(i, k)) for k in tri))
        mesh[i][2].append(0)
        for a, c in zip(tri, (*tri[1:], tri[0])):
            edges.setdefault((min(a, c), max(a, c)), []).append((i, a, c))
    for sides in edges.values():
        if len(sides) != 2 or sides[0][0] == sides[1][0]:
            continue
        (i, a, c), (j, _c, _a) = sides
        za, zc, wa, wc = height(i, a), height(i, c), height(j, a), height(j, c)
        if (za - wa) + (zc - wc) < 0:
            i, j, a, c, za, zc, wa, wc = j, i, c, a, wc, wa, zc, za
        if max(za - wa, zc - wc) < 1e-3:
            continue
        ring = [corner(i, a, za), corner(i, a, min(wa, za)), corner(i, c, min(wc, zc)), corner(i, c, zc)]
        ring = [q for n, q in enumerate(ring) if q != ring[n - 1]]
        if len(ring) > 2:
            mesh[i][1].append(tuple(ring))
            mesh[i][2].append(1)
    for i, (verts, fs, slots, _idx) in mesh.items():
        zn = zones[i]
        if not fs:
            print('ground: nothing left of zone', zn['name'])
            continue
        me = bpy.data.meshes.new(T.PREFIX + 'Ground | ' + zn['name'])
        me.from_pydata(verts, [], fs)
        for m in (zn['mat'], zn['side']):
            assert T.material(m), 'no material ' + m
            me.materials.append(T.material(m))
        me.polygons.foreach_set('material_index', slots)
        me.attributes.new('qm_carved', 'FLOAT', 'FACE')             # 0 everywhere: broad surfaces, coursed or paved
        if callable(zn['z']):
            me.polygons.foreach_set('use_smooth', [s == 0 for s in slots])
        me.update()
        b.add(me, T.Matrix.Identity(4), col, zn['part'], zn['sure'])

    def level(x, y):
        i = top((x, y))
        return None if i is None else zones[i]['z'](x, y) if callable(zones[i]['z']) else zones[i]['z']
    return level


def self_check():
    b = T.Builder()
    sq = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    level = lay(b, [zone('base', sq(0, 100, 0, 100), 0, 'Loam', rank=0), zone('court', sq(20, 60, 20, 60), -1, 'Flagstone'),
                    zone('tank', sq(30, 40, 30, 40), -2, 'Paving', rank=2), zone('isle', sq(33, 35, 33, 35), .5, 'Agra', rank=3),
                    zone('ramp', sq(60, 70, 30, 40), lambda x, y: (x - 70) / 10, 'Loam', grid=2),
                    zone('ring', sq(70, 90, 70, 90), 1, 'Agra', holes=[sq(75, 85, 75, 85)])])
    assert [level(*p) for p in ((5, 5), (25, 25), (32, 32), (34, 34), (72, 72), (80, 80))] == [0, -1, -2, .5, 1, 0]
    assert abs(level(65, 35) + .5) < 1e-6
    area = {o.data.name.split('| ')[1]: sum(p.area for p in o.data.polygons if p.material_index == 0) for o in b.col('Ground').objects}
    for name, want in (('court', 1600 - 100), ('tank', 96), ('isle', 4), ('ring', 300)):
        assert abs(area[name] - want) < .1, (name, area[name])
    risers = sum(p.area for o in b.col('Ground').objects for p in o.data.polygons if p.material_index == 1)
    # 1 m steps: court edge 150 (the ramp meets the other 10), ramp sides 10, tank 40, ring 80 + 40; and the isle 8 x 2.5
    assert abs(risers - (150 + 10 + 40 + 20 + 80 + 40)) < .2, risers
    print('tc_ground self-check passed')


if __name__ == '__main__':
    self_check()
