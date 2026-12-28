"""overlaps.py : visible faces that lie in exactly the same plane. Cycles shades such places black, or picks one of the two at random.

    blender -b "<the city>.blend" --factory-startup -P overlaps.py [-- report.csv]      lists them, and exits with 1 if there are any

build.py calls part_overlaps(). It first takes out every face that others of the same stone cover whole, as where a strip folds back over itself
because the small curves of an arch swing back below their own spandrel; then it sets the larger face of every pair back by a millimetre and a half. Two faces that look opposite ways come forward instead, so that from
either side the one that looks at the viewer is seen.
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
    return big, normal.reshape(-1, 3)[big], size, co.reshape(-1, 3)[ix[loops]]


def half(poly, a, b):
    """The part of a flat outline to the left of the line from a to b."""
    (x0, y0), (x1, y1) = a, b
    side, out = [(x1 - x0) * (y - y0) - (y1 - y0) * (x - x0) for x, y in poly], []
    for i, (p, s) in enumerate(zip(poly, side)):
        q, r = poly[i - 1], side[i - 1]
        if (s >= 0) != (r >= 0):
            t = r / (r - s)
            out.append((q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t))
        if s >= 0:
            out.append(p)
    return np.array(out) if len(out) > 2 else None


def cut(poly, clip):
    """The part of one flat outline inside another that bulges outwards everywhere (Sutherland and Hodgman)."""
    for a, b in zip(clip, clip[1:] + clip[:1]):
        if (poly := half(poly, a, b)) is None:
            return None
        poly = poly.tolist()
    return np.array(poly)


def size_of(p): return .5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


class Faces:
    """All larger faces of some objects: each mesh for itself when `apart`, or else one object against another in the world.
    Within a mesh faces also meet when they look opposite ways: N then points the same way for both, and `back` tells them apart."""

    def __init__(self, obs, least, apart=False):
        self.obs, store, N, count, P, owner, index = [], {}, [], [], [], [], []
        for ob in obs:
            if ob.data in store and apart:
                continue
            if ob.data not in store:
                store[ob.data] = big_faces(ob.data, least)
            f, n, k, co = store[ob.data]
            if not len(k):
                continue
            if not apart:
                M = np.array(ob.matrix_world)
                n, co = n @ np.linalg.inv(M[:3, :3]), co @ M[:3, :3].T + M[:3, 3]
            for a, b in zip((N, count, P, owner, index), (n, k, co, np.full(len(k), len(self.obs)), f)):
                a.append(b)
            self.obs.append(ob)
        self.N, self.count, self.P, self.owner, self.index = (np.concatenate(a) for a in (N, count, P, owner, index))
        self.N /= np.linalg.norm(self.N, axis=1)[:, None]
        self.back = apart & (self.N @ np.array([1, .1, .01]) < 0)
        self.N[self.back] *= -1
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
                p, q = (i, j) if bulges[j] else (j, i)
                if not bulges[q]:
                    continue                                        # two hollow outlines in one plane: rare, and left out
                c = cut(*(flat[begin[f]:begin[f] + count[f]][::1 if area[f] > 0 else -1].tolist() for f in (p, q)))
                if c is None or (shared := abs(size_of(c))) < common:
                    continue
                at = c.mean(0)
                yield i, j, shared, U[i] * at[0] + V[i] * at[1] + way[i] * float(P[begin[i]] @ way[i])


    def meetings(self, common):
        """The pairs without those where two solid pieces of one shape only touch, so that neither side can be seen."""
        trees = {}
        for i, j, shared, at in self.pairs(common):
            if self.back[i] != self.back[j]:
                me, n = self.obs[self.owner[i]].data, Vector(self.N[i])
                if me not in trees:
                    bm = bmesh.new()
                    bm.from_mesh(me)
                    trees[me] = BVHTree.FromBMesh(bm)
                    bm.free()
                hits = [(w, trees[me].ray_cast(Vector(at) + w * .02, w)[1]) for w in (n, -n)]
                if all(m is not None and m.dot(w) > 0 for w, m in hits):
                    continue
            yield i, j, shared, at

    def outline(self, f, axes):
        """A face as a flat outline, counter-clockwise."""
        p = self.P[self.begin[f]:self.begin[f] + self.count[f]][:, axes].astype(float)
        return p if size_of(p) > 0 else p[::-1]

    def covered(self, f, others):
        """Whether the others together hide the whole of a face in their plane. Hollow outlines do not count as cover."""
        axes = [a for a in range(3) if a != np.argmax(np.abs(self.N[f]))]
        ring = self.outline(f, axes)
        return uncovered(ring, [self.outline(g, axes) for g in others]) < np.linalg.norm(ring - np.roll(ring, 1, 0), axis=1).sum() * 2e-4


def uncovered(ring, others):
    """What the others leave of a flat outline, in square metres: everything outside each edge of each cover is kept, the rest is hidden."""
    left = [ring.tolist()]
    for cover in others:
        ahead = np.roll(cover, -1, 0) - cover
        if (np.cross(np.c_[ahead, ahead[:, 0] * 0], np.c_[np.roll(ahead, -1, 0), ahead[:, 0] * 0])[:, 2] < -1e-6).any():
            continue
        parts = left
        left = []
        for whole in parts:
            part, rest = whole, []
            for a, b in zip(cover, np.roll(cover, -1, 0)):
                if np.hypot(*(b - a)) < 1e-6:
                    continue                                        # a corner that stands twice
                rest += [out.tolist()] if (out := half(part, b, a)) is not None and abs(size_of(out)) > 1e-10 else []
                if (part := half(part, a, b)) is None or abs(size_of(part)) < 1e-10:
                    rest = [whole]                                  # the cover lies beside it: do not cut it up
                    break
                part = part.tolist()
            left += rest
    return sum(abs(size_of(np.array(p))) for p in left)


def levels(size, meets):
    """How many steps back each face goes: the smallest stays, and no two that meet end up level."""
    out = {}
    for a in sorted(meets, key=lambda a: (size[a], a)):
        used = {out[b] for b in meets[a] if b in out}
        out[a] = next(k for k in range(len(used) + 1) if k not in used)
    return out


def forward(level, meets, facing):
    """How many steps faces come forward: a whole group that meets, if any two in it look opposite ways, far enough to pass each other."""
    out, todo = {}, set(facing)
    while todo:
        group, look = set(), [todo.pop()]
        while look:
            if (a := look.pop()) not in group:
                group.add(a)
                look += (meets.get(a, set()) | facing.get(a, set())) - group
        todo -= group
        out.update(dict.fromkeys(group, max(level[a] for a in group) + .5))
    return out


def part_once(faces, common, step=STEP):
    """Sets faces back; where one face of a shape meets itself in another copy, that copy goes back instead."""
    mesh, name = {ob.data.name: ob.data for ob in faces.obs}, [ob.data.name for ob in faces.obs]
    size, meets, facing, crowd, axes = {}, defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(list)
    for i, j, _shared, _at in faces.meetings(common):
        a, b = ((name[faces.owner[f]], int(faces.index[f])) for f in (i, j))
        if a != b:
            size[a], size[b] = (mesh[m].polygons[f].area for m, f in (a, b))
            opposite = faces.back[i] != faces.back[j]
            for f, g in ((a, b), (b, a)):
                meets[f] |= set() if opposite else {g}
                if opposite:
                    facing[f].add(g)
            continue
        a, b, n = faces.owner[i], faces.owner[j], Vector(faces.N[i])
        crowd[a].add(b)
        crowd[b].add(a)
        for ob in (a, b):
            if all(abs(n.dot(m)) < .7 for m in axes[ob]):
                axes[ob].append(n if n.dot((1, .1, .01)) > 0 else -n)
    back, level = defaultdict(list), levels(size, meets)
    ahead = forward(level, meets, facing)
    for (m, f), k in level.items():
        if k := k - ahead.get((m, f), 0):
            back[m].append((f, k))
    for m, todo in back.items():
        bm = bmesh.new()
        bm.from_mesh(mesh[m])
        bm.faces.ensure_lookup_table()
        for f, k in todo:
            face = bm.faces[f]
            way = face.normal * step * k
            for loop in face.loops:                                 # with corners of its own the face leaves its neighbours in place
                if len(loop.vert.link_loops) > 1:
                    bmesh.utils.loop_separate(loop)
            for v in face.verts:
                v.co -= way
        bm.to_mesh(mesh[m])
        bm.free()
    for ob, k in levels(defaultdict(int), crowd).items():
        faces.obs[ob].location += sum(axes[ob], Vector()) * step * k
    bpy.context.view_layer.update()
    return sum(len(s) for kind in (meets, facing, crowd) for s in kind.values()) // 2


def unfold(obs):
    """Takes out every face that the rest of its shape covers whole with the same stone, the smallest first; returns their number."""
    F = Faces(obs, .01, True)
    mates, gone, out = defaultdict(set), set(), defaultdict(list)

    def of(f): return F.obs[F.owner[f]].data.polygons[F.index[f]]
    for i, j, _shared, _at in F.meetings(.002):
        if of(i).material_index == of(j).material_index:
            mates[i].add(j)
            mates[j].add(i)
    for f in sorted(mates, key=lambda f: of(f).area):
        if F.covered(f, mates[f] - gone):
            gone.add(f)
            out[F.obs[F.owner[f]].data].append(F.index[f])
    for me, faces in out.items():
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[f] for f in faces], context='FACES')
        bm.to_mesh(me)
        bm.free()
    bpy.context.view_layer.update()
    return len(gone)


def part_overlaps(scene):
    """Folds first, then inside each shape, then between shapes, and again until nothing meets; returns the number of pairs met in each round."""
    met = []
    print('faces that others cover, taken out:', unfold(shapes(scene)), flush=True)
    for turn in range(6):                                           # every other time by half a step more, to end up between faces already set back
        met += [part_once(Faces(shapes(scene), least, apart), common, STEP * (1 + turn % 2 / 2)) for apart, least, common in ((True, .02, .004), (False, .08, .02))]
        if not sum(met[-2:]):
            break
    return met


def report(scene, path=None):
    obs = shapes(scene)
    world = Faces(obs, .25)
    tree = BVHTree.FromPolygons(world.P.tolist(), [range(a, a + n) for a, n in zip(world.begin.tolist(), world.count.tolist())])
    area, spots = defaultdict(float), defaultdict(list)
    for faces, common in ((Faces(obs, .02, True), .01), (world, .06)):
        for i, j, shared, at in faces.meetings(common):
            A, B = (faces.obs[faces.owner[f]] for f in (i, j))
            at, n, folded = Vector(at), Vector(-faces.N[i] if faces.back[i] else faces.N[i]), faces.back[i] != faces.back[j]
            if faces.apart:
                at, n = A.matrix_world @ at, (A.matrix_world.to_3x3().inverted().transposed() @ n).normalized()
            if folded and tree.ray_cast(at + n * .02, n, .25)[0]:
                n = -n                                              # it may be open towards the other side
            if tree.ray_cast(at + n * .02, n, .25)[0] or not folded and any(n.dot(m) < -.9 for _at, m, _f, _d in tree.find_nearest_range(at, .02)):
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
    trial = bpy.data.meshes.new('trial')                            # a strip to the right, back to the left, and on to the right again
    trial.from_pydata([(x, 0, z) for x in (0, 2, 1, 3) for z in (0, 1)], [], [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5)])
    assert unfold([bpy.data.objects.new('trial', trial)]) == 1 and len(trial.polygons) == 2
    trial = bpy.data.meshes.new('trial')                            # a strip of 5 mm stands out from under the large face: both stay
    trial.from_pydata([(x, 0, z) for x in (0, 2, 1.005, 2.005) for z in (0, 1)], [], [(0, 2, 3, 1), (4, 6, 7, 5)])
    assert unfold([bpy.data.objects.new('trial', trial)]) == 0
    trial = bpy.data.meshes.new('trial')                            # two sheets back to back, a small one before the first: all looked at in turn
    trial.from_pydata([(x, y, 0) for a, b in ((0, 2), (1, 3), (.2, .8)) for x, y in ((a, 0), (b, 0), (b, 1), (a, 1))], [], [(0, 1, 2, 3), (7, 6, 5, 4), (8, 9, 10, 11)])
    assert part_once(Faces([bpy.data.objects.new('trial', trial)], .02, True), .004) == 2
    up, down, small = (p.center.z for p in trial.polygons)
    assert small > up + NEAR and up > down + NEAR, (up, down, small)
    sys.exit(bool(report(bpy.context.scene, sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else None)))
