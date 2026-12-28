"""repair_quarter.py : keeps the bevels of a few shapes from going wrong.

Blender's rounded outer corners (arc and patch) shoot off where two bevelled edges are nearly parallel or where three faces share an edge. The
wrong point is whatever the memory held before, another one each time; so every shape with such an edge gets plain outer corners, also when it
looks right today. Beside a very thin face a bevel can also draw a corner so far back that a gap opens in the wall. A shape where that shows
gives up its live bevel; the stone material rounds its edges in the render, as it does for every shape too fine to bevel.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

SAMPLES = 48                                                        # places looked at round every corner that has moved


def bevel(ob):
    return next((m for m in ob.modifiers if m.type == 'BEVEL'), None)


def shapes(scene):
    """One object for every bevelled mesh."""
    return list({ob.data: ob for ob in scene.objects if ob.type == 'MESH' and len(ob.data.polygons) and bevel(ob)}.values())


def surfaces(obs):
    bpy.context.view_layer.update()
    graph, out = bpy.context.evaluated_depsgraph_get(), {}
    for ob in obs:
        me = ob.evaluated_get(graph).data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3).astype(np.float64)
        ok = np.isfinite(co).all(1) & (np.abs(co) < 1e4).all(1)
        out[ob] = ok.all(), co[ok], BVHTree.FromPolygons(np.where(ok[:, None], co, 0.).tolist(), [tuple(p.vertices) for p in me.polygons])
    return out


def faults(drawn, made, width):
    """Corners that stand off the drawn surface, and places of the drawn surface that the bevelled one leaves open."""
    (_, old, wall), (sound, new, skin) = drawn, made
    if not sound:
        return 1
    tree, rng, bad = KDTree(len(old)), np.random.default_rng(1), 0
    for i, c in enumerate(old):
        tree.insert(c, i)
    tree.balance()
    for c in new:
        bad += wall.find_nearest(c)[3] > 1.2 * width + .002
        moved = tree.find(c)[2]
        if moved > 3 * width + .004:
            for r in rng.normal(size=(SAMPLES, 3)):
                bad += skin.find_nearest(wall.find_nearest(c + r / np.linalg.norm(r) * moved * rng.random())[0])[3] > .6 * width + .002
    return bad


def faulty(scene):
    obs = shapes(scene)
    made, shown = surfaces(obs), [(m, m.show_viewport) for ob in obs for m in ob.modifiers if m.type != 'NODES']
    for m, _ in shown:
        m.show_viewport = False
    drawn = surfaces(obs)
    for m, on in shown:
        m.show_viewport = on
    return [ob for ob in obs if faults(drawn[ob], made[ob], bevel(ob).width)]


def crowded(me):
    """Whether three or more faces share an edge."""
    edge = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('edge_index', edge)
    return len(edge) and np.bincount(edge).max() > 2


def change(scene, meshes, what):
    for ob in scene.objects:
        if ob.type == 'MESH' and ob.data in meshes and bevel(ob):
            what(ob)


def plain(ob):
    bevel(ob).miter_outer = 'MITER_SHARP'


def drop(ob):
    for m in [m for m in ob.modifiers if m.type in ('BEVEL', 'WEIGHTED_NORMAL')]:
        ob.modifiers.remove(m)


def repair_bevel_spikes(scene):
    first = {ob.data for ob in shapes(scene) if crowded(ob.data)} | {ob.data for ob in faulty(scene)}
    change(scene, first, plain)
    second = {ob.data for ob in faulty(scene)}
    change(scene, second, drop)
    print('plain outer corners:', len(first), 'shapes; no live bevel:', sorted(me.name for me in second), flush=True)
    left = [ob.name for ob in faulty(scene)]
    assert not left, f'bevels still go wrong: {left}'
    return len(first)
