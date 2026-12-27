"""overlaps.py : visible faces that lie in exactly the same plane and look the same way. Cycles shades such places black.

    blender -b "<the city>.blend" --factory-startup -P overlaps.py [-- report.csv]      lists them, and exits with 1 if there are any

build.py calls part_overlaps(), which sets the larger face of every such pair back by a millimetre and a half.
"""
import csv
import sys
from collections import defaultdict

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

NEAR, STEP = .0006, .0015                                           # m between two planes that count as one; m a face is set back


def shapes(scene):
    """The mesh objects that are rendered, without the masters of the instances. Blocks of town houses stand apart: one of each kind will do."""
    seen, out = set(), []
    for ob in scene.objects:
        if ob.type != 'MESH' or ob.hide_render or ob.name.startswith('QM1 master') or ob.data in seen and ob.data.name.startswith('QM6 Outside quarter'):
            continue
        seen.add(ob.data)
        out.append(ob)
    return out


def big_faces(me, least):
    n = len(me.polygons)
    area, normal, start, total = np.empty(n, np.float32), np.empty(n * 3, np.float32), np.empty(n, np.int32), np.empty(n, np.int32)
    me.polygons.foreach_get('area', area)
    me.polygons.foreach_get('normal', normal)
    me.polygons.foreach_get('loop_start', start)
    me.polygons.foreach_get('loop_total', total)
    co, ix = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops), np.int32)
    me.vertices.foreach_get('co', co)
    me.loops.foreach_get('vertex_index', ix)
    big = np.nonzero(area > least)[0]
    size = total[big]
    loops = np.repeat(start[big] - np.concatenate([[0], np.cumsum(size)[:-1]]), size) + np.arange(size.sum()) if len(big) else big
    return big, normal.reshape(-1, 3)[big], size, co.reshape(-1, 3)[ix[loops]], ix[loops]


def cut(poly, clip):
    """The part of one flat outline inside another that bulges outwards everywhere (Sutherland and Hodgman)."""
    for (x0, y0), (x1, y1) in zip(clip, clip[1:] + clip[:1]):
        side = [(x1 - x0) * (y - y0) - (y1 - y0) * (x - x0) for x, y in poly]
        out = []
        for i, (p, a) in enumerate(zip(poly, side)):
            q, b = poly[i - 1], side[i - 1]
            if (a >= 0) != (b >= 0):
                t = b / (b - a)
                out.append((q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t))
            if a >= 0:
                out.append(p)
        poly = out
        if len(poly) < 3:
            return None
    return np.array(poly)


def size_of(p): return .5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


class Faces:
    """All larger faces of some objects: each mesh for itself when `apart`, or else one object against another in the world."""

    def __init__(self, obs, least, apart=False):
        self.obs, store, N, count, P, owner, index, corner = [], {}, [], [], [], [], [], []
        for ob in obs:
            if ob.data in store and apart:
                continue
            if ob.data not in store:
                store[ob.data] = big_faces(ob.data, least)
            f, n, k, co, ix = store[ob.data]
            if not len(k):
                continue
            if not apart:
                M = np.array(ob.matrix_world)
                n, co = n @ np.linalg.inv(M[:3, :3]), co @ M[:3, :3].T + M[:3, 3]
            for a, b in zip((N, count, P, owner, index, corner), (n, k, co, np.full(len(k), len(self.obs)), f, ix)):
                a.append(b)
            self.obs.append(ob)
        self.N, self.count, self.P, self.owner, self.index, self.corner = (np.concatenate(a) for a in (N, count, P, owner, index, corner))
        self.N /= np.linalg.norm(self.N, axis=1)[:, None]
        self.begin = np.concatenate([[0], np.cumsum(self.count)[:-1]])
        self.apart = apart

    def pairs(self, common):
        """(face, face, m2, middle) wherever two of them share more than `common` square metres of a plane."""
        N, P, count, begin, owner = self.N, self.P, self.count, self.begin, self.owner
        way = np.round(N, 2) + 0.                                   # faces are compared along this common direction
        way /= np.linalg.norm(way, axis=1)[:, None]
        U = np.cross(way, np.where(np.abs(way[:, 2:]) < .9, (0., 0., 1.), (1., 0., 0.)))
        U /= np.linalg.norm(U, axis=1)[:, None]
        V = np.cross(way, U)
        face = np.repeat(np.arange(len(count)), count)
        flat = np.stack([np.einsum('ij,ij->i', P, U[face]), np.einsum('ij,ij->i', P, V[face])], 1)
        lo, hi = np.minimum.reduceat(flat, begin), np.maximum.reduceat(flat, begin)
        after = np.arange(len(P)) + 1
        after[begin + count - 1] = begin
        area = np.add.reduceat(flat[:, 0] * flat[after, 1] - flat[after, 0] * flat[:, 1], begin) / 2
        side = flat[after] - flat
        bulges = np.minimum.reduceat((side[:, 0] * side[after, 1] - side[:, 1] * side[after, 0]) * np.sign(area)[face], begin) > -1e-6
        oblong = np.abs(area) > (hi - lo).prod(1) * .999
        d = np.add.reduceat(np.einsum('ij,ij->i', P, N[face]), begin) / count
        kind = np.unique(np.concatenate([np.round(N * 100).astype(int), (owner if self.apart else owner * 0)[:, None]], 1), axis=0, return_inverse=True)[1].reshape(-1)
        order = np.lexsort((d, kind))
        plane = np.empty(len(order), np.int64)
        plane[order] = np.concatenate([[0], np.cumsum((np.diff(kind[order]) != 0) | (np.diff(d[order]) > NEAR))])
        # along each plane from left to right: whoever begins before a face ends may lie on it
        order = np.lexsort((lo[:, 0], plane))
        line = plane[order] * 1e6
        ends = np.searchsorted(line + lo[order, 0], line + hi[order, 0] - .02)
        many = np.maximum(ends - np.arange(len(order)) - 1, 0)
        lots = np.searchsorted(np.cumsum(many), np.arange(4e6, many.sum() + 4e6, 4e6))
        for first, last in zip(np.concatenate([[0], lots[:-1] + 1]), lots + 1):
            n = many[first:last]
            a = np.repeat(np.arange(first, first + len(n)), n)
            c = a + 1 + np.arange(len(a)) - np.repeat(np.cumsum(n) - n, n)
            I, J = order[a], order[c]
            ok = (np.minimum(hi[I, 1], hi[J, 1]) - np.maximum(lo[I, 1], lo[J, 1]) > .02) & (np.abs(d[I] - d[J]) < NEAR) & (self.apart | (owner[I] != owner[J]))
            I, J = I[ok], J[ok]
            x0, x1 = np.maximum(lo[I], lo[J]), np.minimum(hi[I], hi[J])
            room = (x1 - x0).prod(1)
            both, big = oblong[I] & oblong[J], room > common
            for i, j, shared, at in zip(I[both & big], J[both & big], room[both & big], ((x0 + x1) / 2)[both & big]):
                yield i, j, float(shared), U[i] * at[0] + V[i] * at[1] + way[i] * float(P[begin[i]] @ way[i])
            for i, j in zip(I[~both & big], J[~both & big]):
                if self.apart and not set(self.corner[begin[i]:begin[i] + count[i]].tolist()).isdisjoint(self.corner[begin[j]:begin[j] + count[j]].tolist()):
                    continue                                        # neighbours in one sheet
                p, q = (i, j) if bulges[j] else (j, i)
                if not bulges[q]:
                    continue                                        # two hollow outlines in one plane: rare, and left out
                c = cut(*(flat[begin[f]:begin[f] + count[f]][::1 if area[f] > 0 else -1].tolist() for f in (p, q)))
                if c is None or (shared := abs(size_of(c))) < common:
                    continue
                at = c.mean(0)
                yield i, j, shared, U[i] * at[0] + V[i] * at[1] + way[i] * float(P[begin[i]] @ way[i])


def levels(size, meets):
    """How many steps back each face goes: the smallest stays, and no two that meet end up level."""
    out = {}
    for a in sorted(meets, key=lambda a: (size[a], a)):
        used = {out[b] for b in meets[a] if b in out}
        out[a] = next(k for k in range(len(used) + 1) if k not in used)
    return out


def part_once(faces, common):
    """Sets faces back; where one face of a shape meets itself in another copy, that copy goes back instead."""
    mesh, name = {ob.data.name: ob.data for ob in faces.obs}, [ob.data.name for ob in faces.obs]
    size, meets, crowd, axes = {}, defaultdict(set), defaultdict(set), defaultdict(list)
    for i, j, _shared, _at in faces.pairs(common):
        a, b = ((name[faces.owner[f]], int(faces.index[f])) for f in (i, j))
        if a != b:
            size[a], size[b] = (mesh[m].polygons[f].area for m, f in (a, b))
            meets[a].add(b)
            meets[b].add(a)
            continue
        a, b, n = faces.owner[i], faces.owner[j], Vector(faces.N[i])
        crowd[a].add(b)
        crowd[b].add(a)
        for ob in (a, b):
            if all(abs(n.dot(m)) < .7 for m in axes[ob]):
                axes[ob].append(n if n.dot((1, .1, .01)) > 0 else -n)
    back = defaultdict(list)
    for (m, f), k in levels(size, meets).items():
        if k:
            back[m].append((f, k))
    for m, todo in back.items():
        bm = bmesh.new()
        bm.from_mesh(mesh[m])
        bm.faces.ensure_lookup_table()
        for f, k in todo:
            face = bm.faces[f]
            way = face.normal * STEP * k
            for loop in face.loops:                                 # with corners of its own the face leaves its neighbours in place
                if len(loop.vert.link_loops) > 1:
                    bmesh.utils.loop_separate(loop)
            for v in face.verts:
                v.co -= way
        bm.to_mesh(mesh[m])
        bm.free()
    for ob, k in levels(defaultdict(int), crowd).items():
        faces.obs[ob].location += sum(axes[ob], Vector()) * STEP * k
    bpy.context.view_layer.update()
    return sum(map(len, meets.values())) // 2 + sum(map(len, crowd.values())) // 2


def part_overlaps(scene):
    """Inside each shape, then between shapes, and again until nothing meets; returns the number of pairs met in each round."""
    met = []
    for _round in range(4):
        met += [part_once(Faces(shapes(scene), least, apart), common) for apart, least, common in ((True, .02, .004), (False, .08, .02))]
        if not sum(met[-2:]):
            break
    return met


def report(scene, path=None):
    obs = shapes(scene)
    world = Faces(obs, .25)
    tree = BVHTree.FromPolygons(world.P.tolist(), [range(a, a + n) for a, n in zip(world.begin.tolist(), world.count.tolist())])
    area, spots = defaultdict(float), defaultdict(list)
    for faces in (Faces(obs, .25, True), world):
        for i, j, shared, at in faces.pairs(.06):
            A, B = (faces.obs[faces.owner[f]] for f in (i, j))
            at, n = Vector(at), Vector(faces.N[i])
            if faces.apart:
                at, n = A.matrix_world @ at, (A.matrix_world.to_3x3().inverted().transposed() @ n).normalized()
            if tree.ray_cast(at + n * .02, n, .25)[0] or any(n.dot(m) < -.9 for _at, m, _f, _d in tree.find_nearest_range(at, .02)):
                continue                                            # nobody can see it: something stands before it or lies against it
            below = tree.ray_cast(at + n * .02, Vector((0, 0, -1)))[1]
            if below is None or below.z < 0:
                continue                                            # no floor or ground below it: it is buried
            key = tuple(sorted((A.data.name, B.data.name)))
            area[key] += shared * (A.data.users if faces.apart else 1)
            spots[key].append((tuple(round(c, 2) for c in at), tuple(round(c, 1) for c in n), A.name, B.name))
    found = sorted(area.items(), key=lambda p: -p[1])
    if path:
        with open(path, 'w', newline='', encoding='utf-8-sig') as f:
            csv.writer(f).writerows([('Shape', 'Other shape', 'Shared m2', 'Places', 'First place', 'Looks towards', 'Object', 'Other object'), *((*k, round(a, 2), len(spots[k]), *spots[k][0]) for k, a in found)])
    for k, a in found[:40]:
        print(f'OVERLAP {a:8.2f} m2 {len(spots[k]):4d} places', *k, spots[k][0][:2], sep=' | ')
    print(f'OVERLAPS: {len(found)} pairs of shapes, {sum(area.values()):.0f} m2, {sum(map(len, spots.values()))} places')
    return len(found)


if __name__ == '__main__':
    assert levels({'a': 1, 'b': 2, 'c': 3}, {'a': {'b'}, 'b': {'a', 'c'}, 'c': {'b'}}) == {'a': 0, 'b': 1, 'c': 0}
    sys.exit(bool(report(bpy.context.scene, sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else None)))
