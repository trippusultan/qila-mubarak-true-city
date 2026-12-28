"""tc_outside.py : everything before the two great gates, and the town.

  outworks     1a before the Lahori Gate and 23a before the Delhi Gate: one design in two sizes. Walls eight gaz thick with rooms in them,
               round corner towers with kiosks, a gate in the side wall, a timber drawbridge over the ditch
  joins        the inner hall of the Lahori Gate up to the covered bazaar; the inner front of the Delhi Gate with its ramp to the street
  Delhi Gate   the two pedestals of the stone elephants that were taken away in 1668
  town         the squares before the gates, Chandni Chowk, the Jami Masjid, houses, gardens along the ditch, the far bank of the river

cut_outwork(b) takes the old, too short outworks off the two gates that tc_reuse.py brings from the present model.

The outworks and joins are drawn in the frame of their gate: x across, y inwards through the gate, z up from its roadway.
"""
import os
import random

import bpy
import numpy as np

import tc_base as T
import tc_reuse
from tc_base import G, K, Matrix, P3, PART, Vector, extent, math, mid
from tc_ground import inside, zone
from tc_walls import BEND, bank, far_shore, heading, sweep, unit2

Stone, around, kangura, rect = (P3[n] for n in 'Stone around kangura rect'.split())
MATS = ('Dholpur', 'Agra', 'Ochre', 'Makrana', 'Lime', 'Slate', 'Teak', 'Rose quartzite', 'Flagstone', 'Gilt copper', 'Meadow', 'Loam', 'Canal',
        'Kermes velvet', 'Jama6', 'Jama5', 'Jama1', 'Jama4')
RED, AGRA, PALE, WHITE, LIME, DARK, WOOD, ROSE, FLAG, COPPER, TURF, SOIL, WATER, CLOTH = range(14)      # cloth: red, then cotton, blue, saffron, sand
BED = -8.2                                                  # bed of the ditch, from the survey
DITCH = 21.                                                         # its width
THICK = 8 * G                                                       # outwork wall with the rooms in it; leaves 60.4 m clear, the taped 197 ft
WALK, CREST = 8.9, PART['1a']['top']
QUARTER = math.pi / 2
# Where tc_reuse.py puts the passage of the Delhi Gate (old place plus its move), so the join follows if that is changed.
DELHI = (203 + tc_reuse.MOVES['delhi'][1][0], -362 + tc_reuse.MOVES['delhi'][1][1])
PREVIEW = os.environ.get('TC_PREVIEW')                              # only for looking at this module alone: brings the two gates along


# ---------------------------------------------------------------- the old outworks

def cut_outwork(b):
    """Leaves only the gate block with its towers of the two placed gates. b is the Builder or a list of objects. May run twice.

    Both gates and the hidden master with their bevels use one mesh, so it is cut once, in its own coordinates: every connected part
    that reaches beyond the gate block belongs to the old outwork."""
    if hasattr(b, 'cols'):
        objects = [o for name in ('Gates/Lahori Gate', 'Gates/Delhi Gate') if name in b.cols for o in b.cols[name].objects]
    else:
        objects = list(b)
    for me in {o.data for o in objects if o.type == 'MESH' and o.name.startswith('SM_Portal')}:
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        edges = np.empty(len(me.edges) * 2, int)
        me.edges.foreach_get('vertices', edges)
        part = P1_islands(len(co), *edges.reshape(-1, 2).T)
        out = (abs(co[:, 0]) > 26) | (abs(co[:, 1]) > 10.2)
        gone = np.bincount(part, out, len(co))[part] > 0
        if not gone.any():
            continue
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v, g in zip(bm.verts, gone) if g], context='VERTS')
        bm.to_mesh(me)
        bm.free()
        me.update()
        print(f'old outwork cut off: {int(gone.sum())} of {len(co)} points')
    for ob in objects:
        if ob.name.startswith(('SM_Barbican turrets', 'SM_Gate turrets')):
            bpy.data.objects.remove(ob)


def P1_islands(n, a, b): return T.P1['islands'](n, a, b)


# ---------------------------------------------------------------- carving tools

class Carving(Stone):
    """Phase 3's stone cutter with the shapes that come back everywhere here. Walls lie along x; out = -1 looks towards -y."""

    def __init__(self):
        super().__init__(*(T.material(n) for n in MATS))

    def sheet(self, rings, slot=RED, flat=False):
        return self.loft(rings, slot, closed=False, flat=flat)

    def run(self, line, x0, x1, slot=RED, flat=False):
        """A moulding or wall: the line (y, z) drawn along x."""
        return self.sheet([[(x, y, z) for y, z in line] for x in (x0, x1)], slot, flat)

    def quad(self, *pts, slot=RED, flat=True):
        return self.sheet([pts[:2], (pts[3], pts[2])], slot, flat)

    def tube(self, pts, r, slot, n=4):
        """A rib or rod along a line of points."""
        pts, rings = [Vector(p) for p in pts], []
        for i, p in enumerate(pts):
            way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = way.cross(Vector((0, 0, 1)) if abs(way.z) < .95 else Vector((1, 0, 0))).normalized()
            v = way.cross(u)
            rings.append([p + r * (math.cos((k + .5) * math.tau / n) * u + math.sin((k + .5) * math.tau / n) * v) for k in range(n)])
        return self.loft(rings, slot, caps=(True, True))

    def rosette(self, x, y, z, r, out, slot=WHITE, petals=12):
        """A flower in relief on a wall."""
        n = petals * 2
        def ring(q, wave, h): return [(x + r * q * (1 - wave * (i % 2)) * math.cos(i * math.tau / n), y + out * h * r, z + r * q * (1 - wave * (i % 2)) * math.sin(i * math.tau / n)) for i in range(n)]
        self.loft([ring(1, .16, -.02), ring(.93, .16, .13), ring(.42, .10, .05), ring(.36, 0, .16), ring(.16, 0, .24)], slot, caps=(False, True))

    def merlon(self, x, z, w, h, y0, y1, slot=AGRA):
        """A small merlon of a parapet."""
        line = kangura(w, h)[::3]
        c = (0, h * .4)
        def at(s, y): return [(x + c[0] + (px - c[0]) * s, y, z + max(0, c[1] + (pz - c[1]) * s)) for px, pz in line]
        self.loft([at(.93, y0), at(1, y0 + .03), at(1, y1 - .03), at(.93, y1)], slot, caps=(True, True))

    def frame(self, hx, z0, z1, wide, y, out, profile, slot, flat=False):
        """A band left, over and right of a gate front. profile = (part of the width, relief); measured from the outer edge inwards."""
        rings = []
        for d, h in profile:
            d *= wide
            rings.append([(-hx + d, y + out * h, z0), (-hx + d, y + out * h, z1 - d), (hx - d, y + out * h, z1 - d), (hx - d, y + out * h, z0)])
        return self.sheet(rings, slot, flat)

    def done(self, name, **more):
        me = self.mesh(name, **more)
        slots = np.empty(len(me.polygons), int)
        me.polygons.foreach_get('material_index', slots)
        used, new = np.unique(slots, return_inverse=True)
        me.materials.clear()
        for i in used:
            me.materials.append(self.mats[i])
        me.polygons.foreach_set('material_index', new)
        me.name = T.PREFIX + 'Outside ' + name
        me['verts'] = len(me.vertices)
        return me


class Opening:
    """An arched opening in a rectangular field. All its rings have the same number of points, so any two can be skinned.
    field = left, right, top. lobes = 0 for the plain four-centred arch, 5 to 9 for a cusped one."""

    def __init__(self, wide, spring, rise, field, x=0., sill=0., lobes=0, steps=4):
        self.w, self.spring, self.rise, self.field, self.x, self.sill, self.lobes, self.steps = wide, spring, rise, field, x, sill, lobes, steps
        base = self.line(0)
        turns = {min(round(math.atan2(max(0., z), u), 4), math.pi) for u, z in base}
        turns |= {round(math.atan2(field[2] - spring, f - x), 4) for f in field[:2]}
        self.turns = []
        for a in sorted(turns, reverse=True):
            if not self.turns or self.turns[-1] - a > 3e-3:
                self.turns.append(a)

    def line(self, d):
        if self.lobes:
            k = (self.w + 2 * d) / self.w, (self.rise + d) / self.rise
            return [(u * k[0], v * k[1]) for u, v in K.ogee(self.w, self.rise, self.lobes, self.steps)]
        return K.path(self.w + 2 * d, self.rise + d * 1.1)

    def ring(self, y, d=0.):
        """The opening itself, or a line d outside it."""
        half = self.w / 2 + d
        return [(self.x - half, y, self.sill)] + [(self.x + u, y, self.spring + v) for u, v in around(self.line(d), (0, 0), self.turns)] + [(self.x + half, y, self.sill)]

    def edge(self, y, d=0.):
        """The field, or a line d inside it."""
        x0, x1, top = self.field
        out = [(x0 + d, y, self.sill)]
        for a in self.turns:
            u, v = math.cos(a), math.sin(a)
            t = min((x1 - self.x if u > 0 else x0 - self.x) / u if abs(u) > 1e-6 else 1e9, (top - self.spring) / v if v > 1e-6 else 1e9)
            out.append((min(max(self.x + u * t, x0 + d), x1 - d), y, min(self.spring + v * t, top - d)))
        return out + [(x1 - d, y, self.sill)]


def arch(c, o, y, out, deep, field=RED, frame=AGRA, band=PALE, scale=1., soffit=None, back=None, line=None, fine=True):
    """One carved face of an arched opening: stepped frame, sunk field, raised band round the arch, soffit. back closes it.
    fine = False leaves out the small steps, for what is only seen from afar."""
    k = scale
    def s(sunk): return y - out * sunk * k
    if not fine:
        c.sheet([o.edge(y), o.edge(y, .09 * k), o.edge(s(.055), .15 * k)], frame)
        c.sheet([o.edge(s(.055), .15 * k), o.ring(s(.055), .30 * k)], field, flat=k > .6)
        c.sheet([o.ring(s(.055), .30 * k), o.ring(s(0), .25 * k), o.ring(s(0), .16 * k)], band)
        c.sheet([o.ring(s(0), .16 * k), o.ring(y)], band if line is None else line)
        c.sheet([o.ring(y), o.ring(y - out * deep)], frame if soffit is None else soffit, flat=deep > .6)
        if back is not None:
            cover(c, o, y - out * deep, back)
        return
    c.sheet([o.edge(y), o.edge(y, .07 * k), o.edge(s(.02), .09 * k), o.edge(s(.02), .12 * k), o.edge(s(.055), .15 * k)], frame)
    c.sheet([o.edge(s(.055), .15 * k), o.ring(s(.055), .30 * k)], field, flat=k > .6)
    c.sheet([o.ring(s(.055), .30 * k), o.ring(s(.012), .28 * k), o.ring(s(0), .24 * k), o.ring(s(0), .20 * k)], band)
    c.sheet([o.ring(s(0), .20 * k), o.ring(s(.018), .185 * k), o.ring(s(.018), .125 * k), o.ring(s(0), .11 * k)], band if line is None else line)
    c.sheet([o.ring(s(0), .11 * k), o.ring(s(0), .06 * k), o.ring(s(.03), .02 * k), o.ring(s(.06), 0)], band)
    c.sheet([o.ring(s(.06)), o.ring(y - out * deep)], frame if soffit is None else soffit, flat=deep > .6)
    if back is not None:
        cover(c, o, y - out * deep, back)


def cover(c, o, y, slot, d=0., flat=True):
    """Fills the opening with a flat panel."""
    ring = o.ring(y, d)
    c.sheet([ring, [(x, y, o.sill) for x, _y, _z in ring]], slot, flat)


def cover_round(c, o, y, niche, slot, d=0.):
    """Fills the opening but leaves out the field of a niche that is cut into this back wall."""
    line, (x0, x1, top) = o.ring(y, d), niche.field
    half = o.w / 2 + d
    c.sheet([line, [(x0, y, o.sill), *((x0 + (x1 - x0) * (x - o.x + half) / (2 * half), y, top) for x, _y, _z in line[1:-1]), (x1, y, o.sill)]], slot, True)
    c.quad((x0, y, o.sill), (x1, y, o.sill), (x1, y, niche.sill), (x0, y, niche.sill), slot=slot)


def turned(c, first, x, y, r, z=0.):
    """Move what was cut since point number first."""
    c.move(first, Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z'))


# ---------------------------------------------------------------- the walls of the outworks
# Mouldings are lists of (how far they stand out, height). The same ones run round walls, towers and gates.
TALUS = [(1.75, BED - .2), (.46, -.62)]
FOOT = [(.46, -.62), (.46, -.40), (.41, -.31), (.34, -.28), (.34, -.12), (.29, -.03), (.17, .04), (.13, .11), (.13, .48), (.10, .55), (.03, .61), (0, .66)]
STRING = [(0, 6.05), (.05, 6.07), (.10, 6.14), (.11, 6.22), (.10, 6.30), (.05, 6.37), (.03, 6.40)]
FRIEZE = [(.03, 6.40), (.03, 7.62)]
ROLL = [(.03, 7.62), (.08, 7.64), (.17, 7.72), (.22, 7.83), (.22, 7.95), (.17, 8.06), (.10, 8.11), (.10, 8.17), (.28, 8.24), (.33, 8.31), (.33, 8.46), (.25, 8.52)]
BREAST = [(.25, 8.52), (.25, 8.84)]
COPING = [(.25, 8.84), (.32, 8.87), (.34, 8.92), (.34, 8.97), (.31, 9.0), (-.62, 9.0), (-.62, WALK)]
BRACKET = [(0, 7.30), (.05, 7.29), (.09, 7.32), (.11, 7.40), (.16, 7.47), (.25, 7.49), (.32, 7.53), (.35, 7.62), (.41, 7.69), (.52, 7.71), (.60, 7.76), (.64, 7.86), (.70, 7.91), (.76, 7.95), (.76, 8.08), (0, 8.25)]


def hood(c, x, y, wide=.86, z=6.42, slot=AGRA):
    """A hooded loophole: a stone box on the wall through which defenders shot down at the foot of the wall."""
    h = wide / 2
    c.loft([[(x - a, y + .05, z + dz), (x - a, y - e, z + dz), (x + a, y - e, z + dz), (x + a, y + .05, z + dz)] for dz, a, e in
            ((-.34, h * .35, .04), (-.20, h * .8, .20), (-.06, h, .30), (0, h + .04, .38), (.09, h + .04, .38), (.12, h, .34), (.78, h, .34), (.80, h + .07, .42), (.87, h + .07, .42), (1.16, h * .55, .04))], slot, closed=False)
    c.quad((x - .06, y - .342, z + .20), (x + .06, y - .342, z + .20), (x + .06, y - .342, z + .66), (x - .06, y - .342, z + .66), slot=DARK)


def eaves(c, x0, x1, y, steps):
    """Sloping stone eaves on carved brackets on the court side (they stand out towards +y), and the wall over them."""
    c.prism([(y + e, z) for e, z in ((-.05, 8.27), (.96, 8.04), (.99, 8.05), (.99, 8.11), (.97, 8.13), (-.05, 8.42))], x0, x1, AGRA)
    for i in range(steps):
        x = x0 + (i + .5) * (x1 - x0) / steps
        c.prism([(y + e, z) for e, z in BRACKET], x - .075, x + .075, PALE)
        c.box((x - .13, y - .02, 7.12), (x + .13, y + .10, 7.29), PALE)


def wall_bay(L):
    """One length of wall: blind arch and hooded loophole outside, vaulted room, twin niches and eaves towards the court, wall-walk on top."""
    c, h, y = Carving(), L / 2, THICK
    for line, slot, flat in ((TALUS, AGRA, True), (FOOT, AGRA, False), (STRING, PALE, False), (FRIEZE, RED, True), (ROLL, AGRA, False), (BREAST, RED, True), (COPING, PALE, False)):
        c.run([(-e, z) for e, z in line], -h, h, slot, flat)
    o = Opening(L - 1.62, 3.55, 1.85, (-h + .38, h - .38, 6.05), sill=.66)
    arch(c, o, 0, -1, .30)
    slit = Opening(.24, 2.75, .16, (-.36, .36, 3.12), sill=1.95)
    cover_round(c, o, .30, slit, RED)
    for s in (-1, 1):
        c.quad(*[(s * a, 0, z) for a, z in ((h - .38, .66), (h, .66), (h, 6.05), (h - .38, 6.05))], slot=AGRA)
    arch(c, slit, .30, -1, .5, AGRA, PALE, PALE, .55, back=DARK)
    hood(c, 0, -.03)
    # the walk, and the court side
    c.quad((-h, .62, WALK), (h, .62, WALK), (h, y - .2, WALK), (-h, y - .2, WALK), slot=FLAG)
    c.run([(y + .34, -.15), (y + .34, .30), (y + .30, .38), (y + .24, .41), (y + .10, .41)], -h, h, AGRA)
    c.quad((-h, 2.03, .41), (h, 2.03, .41), (h, y + .12, .41), (-h, y + .12, .41), slot=FLAG)
    o = Opening(4 * G, 2.75, 1.62, (-h + .38, h - .38, 5.05), sill=.41)
    arch(c, o, y, 1, .81, line=WHITE)
    for s in (-1, 1):
        c.rosette(s * 1.62, y - .055, 4.35, .21, 1)
        post = [(s * (h - .38), y), (s * (h - .32), y), (s * (h - .32), y + .09), (s * h, y + .09)]
        c.sheet([[(a, q, z) for a, q in post] for z in (.41, 5.05)], AGRA, True)
    c.sheet([o.ring(y - .81), o.ring(y - .81, .20)], LIME)
    c.sheet([o.ring(y - .81, .20), o.ring(2.05, .20)], LIME, True)
    niche = Opening(.74, 2.0, .42, (-.72, .72, 2.78), sill=1.25, lobes=5)
    cover_round(c, o, 2.05, niche, LIME, .20)
    arch(c, niche, 2.05, 1, .34, LIME, PALE, PALE, .6, back=LIME)
    c.run([(y, 5.05), (y + .15, 5.07), (y + .20, 5.14), (y + .20, 5.23), (y + .12, 5.30), (y, 5.34)], -h, h, PALE)
    c.quad((-h, y, 5.34), (h, y, 5.34), (h, y, 5.62), (-h, y, 5.62), slot=AGRA)
    for s in (-1, 1):
        a = Opening(h - .92, 6.42, .74, (*sorted((0, s * h)), 7.42), x=s * h / 2, sill=5.62, lobes=7)
        arch(c, a, y, 1, .30, band=PALE, scale=.75, back=LIME)
    c.run([(y, 7.42), (y, 8.72), (y + .06, 8.76), (y + .07, 8.86), (y + .03, WALK), (y - .3, WALK)], -h, h, AGRA)
    eaves(c, -h, h, y, 4)
    return c.done(f'wall bay {L:.2f}')


def rail(L):
    """Low parapet between the wall-walk and the court."""
    c, h, y = Carving(), L / 2, THICK
    c.prism([(y - .30, WALK), (y + .02, WALK), (y + .02, WALK + .72), (y - .30, WALK + .72)], -h, h, AGRA)
    c.prism([(y - .35, WALK + .70), (y + .07, WALK + .70), (y + .07, WALK + .78), (y + .01, WALK + .84), (y - .29, WALK + .84), (y - .35, WALK + .78)], -h, h, PALE)
    n = max(2, round(L / .8))
    for i in range(n):
        x = -h + (i + .5) * L / n
        for q, out in ((y + .02, 1), (y - .30, -1)):
            P3['panel'](c, x - L / n / 2 + .06, WALK + .10, x + L / n / 2 - .06, WALK + .64, q, out, AGRA, .05, .02)
    return c.done(f'walk parapet {L:.2f}')


def corner():
    """A round corner tower. It stands with its middle 1.7 m inside both faces of the walls, as on the survey."""
    c, r, n = Carving(), 4.9, 32
    top = 9.8                                                       # its floor lies two steps higher than the walk
    def turn(line, slot, flat=False):
        c.loft([[((r + e) * math.cos((k + .5) * math.tau / n), (r + e) * math.sin((k + .5) * math.tau / n), z) for k in range(n)] for e, z in line], slot, flat=flat)
    for line, slot, flat in ((TALUS, AGRA, True), (FOOT, AGRA, False), ([(0, .66), (0, 6.05)], RED, True), (STRING, PALE, False), (FRIEZE, RED, True), (ROLL, AGRA, False),
                             ([(.25, 8.52), (.25, 9.62)], RED, True), ([(.25, 9.62), (.33, 9.66), (.35, 9.72), (.35, 9.78), (.31, top), (-.55, top)], PALE, False)):
        turn(line, slot, flat)
    c.loft([[(q * math.cos((k + .5) * math.tau / n), q * math.sin((k + .5) * math.tau / n), top) for k in range(n)] for q in (r - .5, 2.5)], FLAG, flat=True)
    for i in range(7):                                              # hooded loopholes on the outer side, which looks to -x, -y
        first = len(c.v)
        hood(c, 0, -r + .02)
        turned(c, first, 0, 0, -math.pi / 4 + (i - 3) * math.pi / 8)
    for q0, q1, z0, z1 in ((3.05, 2.98, top - .02, top + .36), (2.72, 2.66, top + .36, top + .72), (2.42, 2.36, top + .72, 10.90)):       # eight-sided steps under the kiosk
        ring = lambda q, z: [(q * 1.0824 * math.cos((k + .5) * math.pi / 4), q * 1.0824 * math.sin((k + .5) * math.pi / 4), z) for k in range(8)]
        c.loft([ring(q0 - .05, z0), ring(q0 - .05, z1 - .13), ring(q0, z1 - .10), ring(q0, z1 - .03), ring(q1, z1)], AGRA, caps=(False, True))
    s = THICK - 1.7                                                 # the square core that joins the two walls, and steps up from the walk
    c.loft([[(-1.68, -1.68, z), (s, -1.68, z), (s, s, z), (-1.68, s, z)] for z in (BED - .2, WALK)], RED, flat=True, caps=(False, False))
    c.quad((-1.6, -1.6, WALK), (s, -1.6, WALK), (s, s, WALK), (-1.6, s, WALK), slot=FLAG)
    for i in range(4):
        first = len(c.v)
        c.box((-1.1 - .0, -r - .02 - .32 * (4 - i), WALK - .1), (1.1, -r + .6, WALK + .225 * (i + 1)), FLAG)
        turned(c, first, 0, 0, 3 * math.pi / 4)
    return c.done('corner tower')


# ---------------------------------------------------------------- the gate in the side wall

def recess_vault(c, outline, z, rise, slot, ribs, steps=10, thick=.035):
    """A half dome over a polygonal recess. outline runs from one end of the front arch round the back to the other; the vault rises to
    the middle between the two ends, so its front edge is exactly the soffit of the arch. Ribs cross on it like a net."""
    pts = [Vector(p) for p in outline]
    middle = (pts[0] + pts[-1]) / 2
    total = [0]
    for p, q in zip(pts, pts[1:]):
        total.append(total[-1] + (q - p).length)

    def foot(s):
        s = min(max(s, 0), 1) * total[-1]
        i = max(k for k in range(len(pts) - 1) if total[k] <= s + 1e-9)
        return pts[i].lerp(pts[i + 1], (s - total[i]) / (total[i + 1] - total[i]))

    def at(s, t, inwards=0.):
        a = t * QUARTER
        p = middle + (foot(s) - middle) * (math.cos(a) * (1 - inwards))
        return p.x, p.y, z + rise * (1 - .22 * math.cos(a)) * math.sin(a) * (1 - inwards * .5)
    marks = sorted({q / total[-1] for q in total} | {i / 24 for i in range(25)})
    c.sheet([[at(s, t / steps) for s in marks] for t in range(steps + 1)], slot)
    n = ribs
    for i in range(n + 1):
        for way in (-1, 1):
            line = [at(i / n + way * t / steps * 2.5 / n, t / steps, .006) for t in range(steps) if -1e-6 <= i / n + way * t / steps * 2.5 / n <= 1 + 1e-6]
            if len(line) > 1:
                c.tube(line, thick, slot)
    return at


def gateway():
    """The gate of an outwork: a tall arched recess with a ribbed half vault, the door in it, a vaulted passage with benches for the guard."""
    c, HW, F, R = Carving(), 8 * G, -1.0, THICK + .8
    base = lambda e, z: [(-HW - e, 1.5, z), (-HW - e, F - e, z), (HW + e, F - e, z), (HW + e, 1.5, z)]
    c.sheet([base(e, z) for e, z in TALUS], AGRA, True).sheet([base(e, z) for e, z in FOOT[:5]] + [base(.30, .015), base(-1, .015)], AGRA)
    c.quad((-HW, F - .32, .02), (HW, F - .32, .02), (HW, R + .3, .02), (-HW, R + .3, .02), slot=FLAG)
    for s in (-1, 1):                                               # foot mouldings of the two piers, outside and towards the court
        c.sheet([[(s * 3.66, F - e, z), (s * (HW + e), F - e, z), (s * (HW + e), .2, z)] for e, z in FOOT[4:]], AGRA)
        c.sheet([[(s * 2.52, R + e, z), (s * (HW + e), R + e, z), (s * (HW + e), THICK - .2, z)] for e, z in FOOT[4:]], AGRA)
        c.quad((s * HW, F, .6), (s * HW, R, .6), (s * HW, R, 9.9), (s * HW, F, 9.9), slot=RED)
        c.quad((s * HW, F, 9.9), (s * HW, F + .9, 9.9), (s * HW, F + .9, 11.8), (s * HW, F, 11.8), slot=RED)
        c.quad(*[(s * a, F, z) for a, z in ((5.95, .6), (HW, .6), (HW, 11.8), (5.95, 11.8))], slot=AGRA)
    # the front: frame with flowers, white lines, great arch
    c.frame(5.95, 0, 11.8, .95, F, -1, ((0, 0), (0, .05), (.06, .07), (.13, .05), (.13, .02)), AGRA)
    c.frame(5.95 - .1235, 0, 11.8 - .1235, .95, F, -1, ((0, .02), (.05, .035), (.10, .02)), WHITE)
    c.frame(5.95 - .2185, 0, 11.8 - .2185, .95, F, -1, ((0, .02), (.04, -.03), (.50, -.03), (.54, .02)), ROSE)
    c.frame(5.95 - .7315, 0, 11.8 - .7315, .95, F, -1, ((0, .02), (.05, .035), (.10, .02)), WHITE)
    c.frame(5.95 - .8265, 0, 11.8 - .8265, .95, F, -1, ((0, .02), (.02, .05), (.10, .06), (.13, 0)), AGRA)
    for i in range(14):
        for s in (-1, 1):
            c.rosette(s * 5.475, F + .03, 1.02 + i * .76, .19, -1, PALE, 8)
    for i in range(13):
        c.rosette((i - 6) * .79, F + .03, 11.325, .19, -1, PALE, 8)
    o = Opening(7.3, 6.0, 4.0, (-5.0, 5.0, 10.85))
    y0, y1 = F + .75, F + 2.65
    arch(c, o, F, -1, .75, scale=1.5, line=WHITE)
    for s in (-1, 1):
        c.rosette(s * 3.95, F + .075, 9.75, .46, -1, WHITE, 16)
    outline = [(-3.65, y0), (-2.42, y1), (2.42, y1), (3.65, y0)]
    recess_vault(c, outline, 6.0, 4.0, LIME, 12)
    run = math.dist(*outline[:2])
    for s in (-1, 1):                                               # niches in the slanting sides
        first = len(c.v)
        for sill, spring, rise, top, z0 in ((.95, 2.35, .72, 3.30, .02), (3.75, 4.95, .68, 5.86, 3.30)):
            n = Opening(1.34, spring, rise, (-run / 2, run / 2, top), sill=sill, lobes=7)
            arch(c, n, 0, -1, .30, scale=.8, back=LIME)
            c.quad((-run / 2, 0, z0), (run / 2, 0, z0), (run / 2, 0, sill), (-run / 2, 0, sill), slot=AGRA)
        c.run([(0, 5.86), (-.05, 5.88), (-.08, 5.94), (-.08, 6.0), (0, 6.05)], -run / 2, run / 2, PALE)
        turned(c, first, s * 3.035, (y0 + y1) / 2, -s * math.atan2(y1 - y0, 3.65 - 2.42))
    door = Opening(5 * G, 3.55, 2.25, (-2.42, 2.42, 6.0))           # inner arch, crown 5.8
    arch(c, door, y1, -1, .90, line=WHITE)
    c.sheet([door.ring(y1 + .9), door.ring(y1 + .9, .47)], LIME)
    c.sheet([door.ring(y1 + .9, .47), door.ring(R - .85, .47)], LIME, True)
    for s in (-1, 1):                                               # benches of the guard
        c.box(*[tuple(map(f, *q)) for q in [((s * 2.0, 4.95, 0), (s * 2.6, R - .95, .44))] for f in (min, max)], AGRA)
        c.box(*[tuple(map(f, *q)) for q in [((s * 1.94, 4.90, .44), (s * 2.6, R - .92, .52))] for f in (min, max)], PALE)
    # towards the court
    inner = Opening(5.0, 3.55, 2.72, (-3.3, 3.3, 7.0))
    arch(c, inner, R, 1, .87, scale=1.2, line=WHITE)
    for s in (-1, 1):
        c.rosette(s * 2.62, R - .066, 6.25, .33, 1)
        x = s * 4.9
        a = Opening(1.9, 2.55, 1.05, (*sorted((s * 3.3, s * HW)), 4.05), x=x, sill=.66)
        arch(c, a, R, 1, .6, line=WHITE, back=LIME)
        c.quad(*[(q, R, z) for q, z in ((s * 3.3, 4.05), (s * HW, 4.05), (s * HW, 4.65), (s * 3.3, 4.65))], slot=RED)
        c.run([(R, 4.18), (R + .06, 4.20), (R + .10, 4.27), (R + .10, 4.38), (R + .04, 4.44), (R, 4.46)], *sorted((s * 3.36, s * HW)), PALE)
        a = Opening(1.75, 5.65, .85, (*sorted((s * 3.3, s * HW)), 7.0), x=x, sill=4.65, lobes=7)
        arch(c, a, R, 1, .35, back=LIME)
    c.run([(R, 7.0), (R + .06, 7.02), (R + .08, 7.08), (R + .03, 7.14), (R, 7.16), (R, 9.55), (R + .07, 9.60), (R + .09, 9.68), (R + .09, 9.80), (R + .04, 9.90), (R - .4, 9.90)], -HW, HW, AGRA)
    eaves(c, -HW - .05, HW + .05, R, 10)
    for i in range(12):
        c.merlon((i - 5.5) * 2 * HW / 12, 9.88, 1.0, .92, R - .30, R + .02)
    # roof, back of the front screen, crest
    c.quad((-HW, F + .8, 9.9), (HW, F + .8, 9.9), (HW, R - .2, 9.9), (-HW, R - .2, 9.9), slot=FLAG)
    c.quad((-HW, F + .9, 9.9), (HW, F + .9, 9.9), (HW, F + .9, 11.8), (-HW, F + .9, 11.8), slot=AGRA)
    c.prism([(F - .02, 11.78), (F - .10, 11.80), (F - .13, 11.86), (F - .13, 11.93), (F - .08, 11.97), (F + .98, 11.97), (F + .98, 11.80), (F + .88, 11.78)], -HW - .02, HW + .02, PALE)
    for i in range(12):
        c.merlon((i - 5.5) * 12.2 / 12, 11.95, .98, .86, F + .02, F + .36)
    for s in (-1, 1):                                               # slender shafts at the corners, their tips ten feet above the crest
        shaft = [(.44, .60), (.44, .80), (.36, .92), (.33, 1.0), (.33, 4.0), (.40, 4.05), (.43, 4.14), (.40, 4.23), (.33, 4.28), (.33, 7.9), (.40, 7.95), (.43, 8.04), (.40, 8.13), (.33, 8.18),
                 (.33, 11.7), (.42, 11.78), (.47, 11.9), (.47, 12.0), (.36, 12.1), (.32, 12.2), (.32, 12.62), (.44, 12.74), (.48, 12.84), (.30, 12.92), (.22, 13.0), (.20, 13.7), (.27, 13.76), (.31, 13.85), (.20, 13.93)]
        c.turn(shaft, (s * HW, F, 0), PALE, 8)
        c.turn([(.20, 13.90), (.33, 14.02), (.37, 14.18), (.33, 14.36), (.20, 14.52), (.07, 14.64), (.045, 14.72)], (s * HW, F, 0), AGRA, 16)
        c.turn([(.045, 14.70), (.10, 14.76), (.10, 14.82), (.04, 14.88), (.03, 14.94), (.055, 14.99), (.02, 15.06), (.003, 15.2)], (s * HW, F, 0), COPPER, 10)
        c.turn([(.0, .0), (.20, 0.0), (.20, .05), (.11, .06), (.10, .02), (0, .02)], (s * 4.45, F + .05, 8.35), COPPER, 16, up=(0, -1, 0))         # where the chain goes in
        c.box((min(s * HW, s * (HW + 1.6)), 2.2, WALK - .05), (max(s * HW, s * (HW + 1.6)), 4.4, WALK + .33), FLAG)                               # steps from the walk to the roof
        c.box((min(s * HW, s * (HW + .8)), 2.2, WALK - .05), (max(s * HW, s * (HW + .8)), 4.4, WALK + .66), FLAG)
    return c.done('gate of the outwork')


def leaf():
    """One leaf of a gate, hinged at x = 0: teak planks with iron straps and brass spikes against elephants."""
    c, W, H, rng = Carving(), 2.02, 4.75, random.Random(5)
    for i in range(7):
        x = i * W / 7
        c.box((x + .006, -.035, .04), (x + W / 7 - .006, .035 + rng.uniform(-.006, .006), H), WOOD)
    for z in (.30, 1.05, 1.80, 2.55, 3.30, 4.05, 4.55):
        c.box((0, -.10, z), (W, -.03, z + .16), WOOD)
        c.box((0, -.118, z + .045), (W, -.10, z + .115), DARK)
        for i in range(9):
            c.turn([(.045, 0), (.05, .02), (.03, .045), (.003, .17)], ((i + .5) * W / 9, -.115, z + .08), COPPER, 6, up=(0, -1, 0))
    c.box((-.03, -.12, 0), (.05, .06, H + .15), WOOD)
    return c.done('gate leaf')


def stair(rise=WALK, going=14.0, wide=2.4):
    """Straight flight along a wall up to its walk: starts at x = 0 and climbs towards +x, the wall on its +y side."""
    c, n = Carving(), 44
    h, t = rise / n, going / n
    line = [(0, 0)]
    for i in range(n):
        line += [(i * t, (i + 1) * h), ((i + 1) * t, (i + 1) * h)]
    c.sheet([[(x, y, z) for x, z in line] for y in (0, wide)], FLAG)
    def top(x): return min(x / going, 1) * rise + .95
    bays = [(1.2, 4.2), (4.2, 8.6), (8.6, going)]
    c.quad((0, -.28, 0), (1.2, -.28, 0), (1.2, -.28, top(1.2)), (0, -.28, top(0)), slot=RED)
    for x0, x1 in bays:                                             # blind arches grow with the flight
        spring = top(x0) * .48
        o = Opening((x1 - x0) * .66, spring, (x1 - x0) * .36, (x0, x1, top(x0) - .35), x=(x0 + x1) / 2, sill=.35)
        if o.field[2] > spring + o.rise + .32:
            arch(c, o, -.28, -1, .22, back=RED)
        else:
            c.quad(*[(x, -.28, z) for x, z in ((x0, .35), (x1, .35), (x1, o.field[2]), (x0, o.field[2]))], slot=RED)
        c.quad(*[(x, -.28, z) for x, z in ((x0, 0), (x1, 0), (x1, .35), (x0, .35))], slot=AGRA)
        c.quad((x0, -.28, top(x0) - .35), (x1, -.28, top(x0) - .35), (x1, -.28, top(x1)), (x0, -.28, top(x0)), slot=RED)
    ends = [(0, top(0)), (going, top(going))]
    for (x0, z0), (x1, z1) in zip(ends, ends[1:]):                  # sloping coping of the side wall
        prof = [(-.36, 0), (.08, 0), (.08, .10), (.02, .16), (-.30, .16), (-.36, .10)]
        c.loft([[(x, y, z + dz) for y, dz in prof] for x, z in ((x0, z0), (x1, z1))], PALE, caps=(True, True))
    c.quad((0, 0, 0), (going, 0, rise), (going, 0, top(going)), (0, 0, top(0)), slot=RED)
    c.quad((0, -.28, 0), (0, 0, 0), (0, 0, top(0)), (0, -.28, top(0)), slot=RED)
    c.quad((going, -.28, 0), (going, wide, 0), (going, wide, rise), (going, -.28, rise), slot=RED)
    c.quad((going, -.28, rise), (going, 0, rise), (going, 0, top(going)), (going, -.28, top(going)), slot=RED)
    return c.done('stair to the walk')


# ---------------------------------------------------------------- the drawbridge

def drawbridge(b):
    """Timber bridge, y = 0 at the gate sill running out to -21: a lifting leaf of seven gaz on chains, then a fixed part on three trestles."""
    rng, W, L = random.Random(7), 7.0, DITCH + 1.0
    end = 7 * G
    with b.unit('Outside drawbridge') as k:
        def planks(y0, y1, w, z):
            n = round((y1 - y0) / .27)
            for i in range(n):
                y = -(y0 + (i + .5) * (y1 - y0) / n)
                d = rng.uniform(-.05, .05)
                k.box(k.wood, d, y, z - .075 + rng.uniform(-.006, .006), w + rng.uniform(-.06, .06), (y1 - y0) / n - rng.uniform(.012, .03), .075)
        planks(.12, end - .04, W - .3, 0)
        planks(end + .03, L + .3, W, 0)
        for x in (-3.1, -1.55, 0, 1.55, 3.1):                       # beams under the leaf and under the fixed part
            k.box(k.wood, x, -(end + .1) / 2, -.33, .22, end - .3, .25)
            k.box(k.wood, x * 1.03, -(end + L) / 2, -.43, .30, L - end + .5, .35)
        for q in (.3, end - .25):
            k.box(k.wood, 0, -q, -.40, W - .2, .20, .26)
        for x in (-1, 1):
            for q in (.8, 2.6, 4.4):                                # iron straps over the leaf
                k.box(k.dk, x * 2.2, -q, .0, 1.5, .07, .012)
            k.box(k.dk, x * (W / 2 - .25), -end / 2, .0, .10, end - .3, .014)
        for i, y in enumerate((end + .55, 11.3, 16.4)):             # trestles on stone sills in the bed of the ditch
            k.box(k.stonegrey, 0, -y, BED - .3, 8.6, 1.1, .75)
            for x in (-3.45, -1.2, 1.2, 3.45):
                lean = .32 * (x > 3) - .32 * (x < -3)
                k.rod(k.wood, (x + lean, -y, BED + .4), (x, -y, -.75), .17, .16, 8)
            k.box(k.wood, 0, -y, -.78, W + .9, .36, .36)
            for z0, z1 in ((-7.2, -4.2), (-4.0, -1.1)):
                for s in (-1, 1):
                    k.rod(k.wood, (-3.6 * s, -y - .2 * s, z0), (3.6 * s, -y - .2 * s, z1), .085, .085, 6)
            k.box(k.wood, 0, -y, -4.2, 7.6, .16, .2)
        for s in (-1, 1):                                           # railing of the fixed part
            n = 9
            ys = [end + .35 + i * (L - end - .5) / n for i in range(n + 1)]
            for y in ys:
                k.box(k.wood, s * (W / 2 - .02), -y, -.35, .15, .15, 1.52)
                k.box(k.wood, s * (W / 2 - .02), -y, 1.17, .20, .20, .06)
            for z, h in ((1.02, .10), (.12, .09)):
                k.box(k.wood, s * (W / 2 - .02), -(ys[0] + ys[-1]) / 2, z, .09, ys[-1] - ys[0], h)
            for i, (p, q) in enumerate(zip(ys, ys[1:])):
                for u, v in ((.2, 1.02), (1.02, .2)):
                    k.rod(k.wood, (s * (W / 2 - .02), -p - .06, u), (s * (W / 2 - .02), -q + .06, v), .035, .035, 6)
        # chains from the tip of the leaf up into the gate front
        for s in (-1, 1):
            p, q = Vector((s * (W / 2 - .28), -end + .3, .10)), Vector((s * 4.45, .02, 8.35))
            n = round((q - p).length / .21)
            way = (q - p).normalized()
            for i in range(n):
                t = (i + .5) / n
                m = p.lerp(q, t) - Vector((0, 0, .35 * math.sin(math.pi * t)))
                side = way.cross(Vector((0, 0, 1))).normalized()
                other = side if i % 2 else way.cross(side)
                ring = [m + way * (.135 * math.cos(a * math.tau / 8)) + other * (.062 * math.sin(a * math.tau / 8)) for a in range(8)]
                for e, f in zip(ring, ring[1:] + ring[:1]):
                    k.rod(k.dk, tuple(e), tuple(f), .019, .019, 4)
            k.cyl(k.dk, p.x, p.y, 0, .09, .10, 10)
    c = Carving()                                                   # head of the bridge on the town side
    for s in (-1, 1):
        for z0, z1, h in ((-.05, .22, .50), (.22, 1.25, .40), (1.25, 1.42, .47)):
            c.loft([[(s * 4.15 + h * 1.08 * math.cos((i + .5) * math.pi / 4), h * 1.08 * math.sin((i + .5) * math.pi / 4), z) for i in range(8)] for z in (z0, z1)], AGRA if h == .4 else PALE, caps=(True, True))
        c.turn([(.38, 1.42), (.40, 1.52), (.34, 1.66), (.18, 1.80), (.05, 1.88), (.003, 1.98)], (s * 4.15, 0, 0), AGRA, 16)
        c.loft([[(s * 4.15 - .16, y, 0), (s * 4.15 + .16, y, 0), (s * 4.15 + .16, y, .95), (s * 4.15, y, 1.06), (s * 4.15 - .16, y, .95)] for y in (-.4, -3.2)], AGRA, flat=False, caps=(True, True))
    c.box((-5.2, -.2, BED), (5.2, 1.6, -.10), RED, True)
    c.quad((-4.2, -3.4, .03), (4.2, -3.4, .03), (4.2, .3, .03), (-4.2, .3, .03), slot=FLAG)
    b.meshes['Outside bridge head'] = c.done('bridge head')


# ---------------------------------------------------------------- the two outworks

def outwork(b, code, frame, half, front, back, gate_at, col):
    """Puts the pieces together. frame turns the plan of the gate into the world; half = half the width across, front and back = y of the
    outer face and of the great wall of the fort, gate_at = y of the middle of the gate in the side wall at -x."""
    def put(me, x, y, r=0., z=0., group='Walls', sure='A'):
        b.add(b.mesh(me), frame @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z'), f'{col}/{group}', code, sure)

    def bays(p, r, length, gap=0.):
        """Wall bays from p along the direction r, the outer side on the right. gap = length at the end that a stair takes."""
        n = round(length / 4.9)
        L = length / n
        key = min((k for k in b.outwork_bays if abs(k / L - 1) < .015), key=lambda k: abs(k - L), default=None)
        if key is None:
            key = L
            b.outwork_bays[L] = wall_bay(L), rail(L)
        for i in range(n):
            at = frame @ Matrix.Translation((p[0] + (i + .5) * L * math.cos(r), p[1] + (i + .5) * L * math.sin(r), 0)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((L / key, 1, 1, 1))
            b.add(b.outwork_bays[key][0], at, col + '/Walls', code, 'A')
            if (i + .5) * L < length - gap:
                b.add(b.outwork_bays[key][1], at, col + '/Walls', code, 'D')
        m = round(length / 1.91)
        for i in range(m):
            t = (i + .5) * length / m
            put('Merlon', p[0] + t * math.cos(r) - .10 * math.sin(r), p[1] + t * math.sin(r) + .10 * math.cos(r), r, 9.0, 'Merlons')
    side, HW = front + THICK, 8 * G
    bays((-half + THICK, front), 0, 2 * (half - THICK))
    bays((half, side), QUARTER, back - side, 2.6)
    bays((-half, back), -QUARTER, back - gate_at - HW)
    bays((-half, gate_at - HW), -QUARTER, gate_at - HW - side)
    for s in (-1, 1):
        x, y, r = s * (half - 1.7), front + 1.7, 0 if s < 0 else QUARTER
        put('Outside corner tower', x, y, r)
        put('Outside corner kiosk', x, y, r, 10.89, 'Kiosks')
        for i in range(16):
            a = -3 * math.pi / 4 + (i + .5) * math.pi / 8 + r
            inner = a - r - math.pi / 4                             # the open side looks into the court
            if math.cos(inner) < .9:
                put('Merlon', x + 4.77 * math.cos(a), y + 4.77 * math.sin(a), a + QUARTER, 9.8, 'Merlons')
    put('Outside gate of the outwork', -half, gate_at, -QUARTER, 0, 'Gate')
    for s in (-1, 1):                                               # the leaves stand open against the walls of the passage
        put('Outside gate leaf' if s > 0 else 'Outside gate leaf left', -half + 2.62, gate_at + s * 2.40, 0, .03, 'Gate', 'D')
    if 'Supposition/Timber bridges' not in b.cols:                  # tc_walls.py may have laid its own bridge here already
        put('Outside drawbridge', -half - 1.0, gate_at, -QUARTER, 0, 'Drawbridge', 'B')
        put('Outside bridge head', -half - DITCH - .3, gate_at, -QUARTER, 0, 'Drawbridge', 'D')
    put('Outside stair to the walk', half - THICK - 2.4, back - 14.0, QUARTER, 0, 'Walls', 'D')


def outworks(b):
    b.outwork_bays = {}
    b.meshes['Outside corner tower'], b.meshes['Outside gate of the outwork'] = corner(), gateway()
    b.meshes['Outside gate leaf'] = leaf()
    left = b.meshes['Outside gate leaf left'] = b.meshes['Outside gate leaf'].copy()
    left.name = T.PREFIX + 'Outside gate leaf left'
    left.transform(Matrix.Diagonal((1, -1, 1, 1)))
    left.flip_normals()
    st = b.meshes['Outside stair to the walk'] = stair()
    st.transform(Matrix.Diagonal((1, -1, 1, 1)))                    # its carved side looks into the court
    st.flip_normals()
    with b.unit('Outside corner kiosk') as k:
        k.kiosk(k.b, 0, 0, 0, 2.49)
    drawbridge(b)
    for code, frame, gate_at, back, col in (('1a', Matrix.Rotation(-QUARTER, 4, 'Z'), -25., -3.4, 'Gates/Lahori outwork'),
                                            ('23a', Matrix.Translation((mid(PART['23a']['shape'])[0], 0, PART['23a']['floor'])), -429., -405.2, 'Gates/Delhi outwork')):
        x0, x1, y0, y1 = extent(PART[code]['shape'])
        half, front = ((y1 - y0) / 2, x0) if code == '1a' else ((x1 - x0) / 2, y0)
        outwork(b, code, frame, half, front, back, gate_at, col)


# ---------------------------------------------------------------- behind the gates: inner hall and inner front

def court_eaves(c, x0, x1, up, steps):
    """The eaves of the outworks (drawn for the wall face y = 0 looking to +y), lifted by up."""
    first = len(c.v)
    eaves(c, x0, x1, 0, steps)
    c.move(first, Matrix.Translation((0, 0, up)))


ROOF = 12.9                                                         # of the rooms behind the gates; parapet and merlons up to 14.2


def parapet(c, x0, x1, n):
    """Moulding, breast wall and small merlons over a wall that looks to +y."""
    c.run([(0, 12.45), (0, 12.62), (.05, 12.64), (.09, 12.71), (.09, 12.82), (.03, 12.88), (.02, 13.22), (.07, 13.25), (.08, 13.33), (.03, 13.38), (-.32, 13.38), (-.32, ROOF)], x0, x1, AGRA)
    for i in range(n):
        c.merlon(x0 + (i + .5) * (x1 - x0) / n, 13.36, (x1 - x0) / n * .95, .86, -.30, -.02)


def inner_bay(W):
    """One bay of the two-storeyed front that the gate rooms turn to the fort. The wall face is y = 0 and looks to +y."""
    c, h = Carving(), W / 2
    c.run([(.34, -1.3), (.34, -.45), (.28, -.33), (.22, -.28), (.22, .10), (.16, .18), (.05, .24), (.03, .34), (0, .38)], -h, h, AGRA)
    o = Opening(min(W - 1.35, 3.1), 3.35, 1.5, (-h, h, 5.75), sill=.38)
    arch(c, o, 0, 1, .75, line=WHITE)
    door = Opening(1.46, 2.35, .72, (-h, h, 5.75), sill=.38, lobes=7)      # smaller door in the back of the recess
    arch(c, door, -.75, 1, .4, LIME, PALE, PALE, .7, back=DARK)
    for s in (-1, 1):
        c.rosette(s * (o.w / 2 - .02), -.055, 4.95, .24, 1)
        c.box((min(s * .02, s * .70), -1.12, .40), (max(s * .02, s * .70), -1.06, 2.42), WOOD)
        for z in (.75, 1.5, 2.2):
            c.box((min(s * .04, s * .68), -1.06, z), (max(s * .04, s * .68), -1.035, z + .06), COPPER)
    c.run([(0, 5.75), (.06, 5.77), (.12, 5.85), (.13, 5.95), (.12, 6.04), (.05, 6.11), (0, 6.14), (0, 6.95), (.07, 6.98), (.11, 7.04), (.11, 7.12), (0, 7.17)], -h, h, AGRA)
    for i in range(3):
        P3['panel'](c, -h + .10 + i * (W - .2) / 3 + .05, 6.24, -h + .10 + (i + 1) * (W - .2) / 3 - .05, 6.86, 0, 1, RED, .07, .03)
    o = Opening(W * .50, 8.95, W * .29, (-h, h, 11.25), sill=7.17, lobes=9)
    arch(c, o, 0, 1, .55, back=LIME)
    for x0, x1 in ((-W * .25 + .06, -.05), (.05, W * .25 - .06)):     # shutters of the upper room
        c.box((x0, -.545, 7.20), (x1, -.50, 8.9), WOOD)
        P3['panel'](c, x0 + .07, 7.28, x1 - .07, 8.02, -.50, 1, WOOD, .05, .02)
        P3['panel'](c, x0 + .07, 8.10, x1 - .07, 8.82, -.50, 1, WOOD, .05, .02)
    c.quad((-h, 0, 11.25), (h, 0, 11.25), (h, 0, 12.45), (-h, 0, 12.45), slot=RED)
    court_eaves(c, -h, h, 3.72, max(3, round(W / 1.25)))
    parapet(c, -h, h, round(W / .98))
    return c.done(f'inner front bay {W:.2f}')


def octagon(d, z):
    """The plan of the inner hall, moved inwards by d: 11.2 by 6.6 m, its two long sides are the arches of the passage."""
    pts = [(3.95, 9.55), (5.6, 11.2), (5.6, 14.5), (3.95, 16.15), (-3.95, 16.15), (-5.6, 14.5), (-5.6, 11.2), (-3.95, 9.55)]
    return [(x, y, z) for x, y in (P3['inset'](pts, d) if d else pts)]


def inner_hall():
    """The domed eight-sided hall between the gate and the covered bazaar, in polished plaster. Gate frame; crown at 8.5."""
    c, top = Carving(), 6.95
    A, B, y0, y1 = 9.55, 16.15, 8.93, 16.78
    # the two arches of the passage, as wide as the street of the bazaar
    wide = 7.9, 4.0, 2.62
    arch(c, Opening(*wide, (-6.3, 6.3, 12.8)), y0, -1, A - y0, scale=1.2, line=WHITE)
    arch(c, Opening(*wide, (-4.6, 4.6, 11.9)), y1, 1, y1 - B, LIME, LIME, PALE, 1.2, soffit=LIME)
    for y in (A, B):
        o = Opening(*wide, (-3.95, 3.95, top))
        c.sheet([o.ring(y), o.ring(y + (.05 if y == A else -.05), .02), o.ring(y + (.05 if y == A else -.05), .16), o.ring(y, .18)], PALE)
        c.sheet([o.ring(y, .18), [(x, q, min(z, top)) for x, q, z in o.edge(y)]], LIME)
    for s in (-1, 1):
        c.rosette(s * 4.55, y0 - .066, 6.9, .42, -1, WHITE, 16)
    # the end walls with the guards' platforms, and the slanting sides with doors to the stairs
    for s in (-1, 1):
        first = len(c.v)
        o = Opening(2.44, 2.95, 1.35, (-1.65, 1.65, 4.72))
        arch(c, o, 0, -1, .50, LIME, LIME, PALE, .8, line=AGRA)
        c.sheet([o.ring(.50), o.ring(2.30)], LIME, True)
        niche = Opening(.70, 2.05, .42, (-.72, .72, 2.85), sill=1.35, lobes=5)       # for a lamp
        cover_round(c, o, 2.30, niche, LIME)
        arch(c, niche, 2.30, -1, .32, LIME, PALE, PALE, .55, back=LIME)
        c.prism([(.34, 0), (.34, .70), (.28, .74), (.28, .81), (2.3, .81), (2.3, 0)], -1.22, 1.22, AGRA)                              # platform, one gaz high
        for i in range(3):
            P3['panel'](c, -1.16 + i * .78, .10, -1.16 + (i + 1) * .78 - .04, .64, .34, -1, RED, .06, .02)
        for q in (-1, 1):
            c.box((min(q * .72, q * 1.22), -.42, 0), (max(q * .72, q * 1.22), .34, .40), AGRA)                                        # mounting steps
        c.run([(0, 4.72), (-.05, 4.74), (-.08, 4.81), (-.08, 4.90), (-.03, 4.96), (0, 5.02)], -1.65, 1.65, PALE)
        arch(c, Opening(1.75, 5.72, .74, (-1.65, 1.65, top), sill=5.02, lobes=9), 0, -1, .42, LIME, PALE, PALE, .7, back=LIME)
        turned(c, first, s * 5.6, (A + B) / 2, -s * QUARTER)
        for t in (-1, 1):
            first = len(c.v)
            h = 1.65 * math.sqrt(.5)
            for q in (-1, 1):
                c.box((min(q * .72, q * h), 0, 0), (max(q * .72, q * h), .2, .42), AGRA)
            for i in range(7):                                      # stair to the rooms above
                c.box((-.72, -.16 + i * .30, 0), (.72, 2.6, .21 * (i + 1)), FLAG)
            o = Opening(1.22, 2.30, .80, (-h, h, 3.62), sill=.42, lobes=7)
            arch(c, o, 0, -1, .34, LIME, PALE, PALE, .8, line=AGRA)
            c.sheet([o.ring(.34), o.ring(2.6)], LIME, True)
            cover(c, o, 2.6, DARK)
            c.prism([(0, 3.62), (-.05, 3.64), (-.08, 3.71), (-.08, 3.80), (-.03, 3.86), (0, 3.88)], -h - .1, h + .1, PALE)
            arch(c, Opening(1.1, 5.35, .62, (-h, h, top), sill=4.30, lobes=7), 0, -1, .36, LIME, PALE, PALE, .7, back=LIME)
            c.quad((-h, 0, 3.88), (h, 0, 3.88), (h, 0, 4.30), (-h, 0, 4.30), slot=LIME)
            turned(c, first, s * 4.775, (A + B) / 2 + t * 2.475, math.atan2(-s, t))
    # cornice and ribbed vault
    c.loft([octagon(d, z) for d, z in ((0, 6.72), (.05, 6.74), (.10, 6.80), (.11, 6.88), (.18, 6.93), (.20, 7.0), (.20, 7.04), (.10, 7.05))], PALE)
    n, steps, middle = 48, 12, (0, (A + B) / 2)
    turns = [(k + .5) * math.tau / n for k in range(n)]
    foot = [(x, y) for x, y, _z in octagon(.10, 0)]

    def vault(a, t, low=0.):
        (u, v), = around(foot, middle, [a % math.tau])
        k = min(1, t * 1.5)
        u, v = u * (1 - k) + 5.3 * math.cos(a) * k, (v - middle[1]) * (1 - k) + 3.1 * math.sin(a) * k
        r = math.cos(t * QUARTER) ** .85 if t < 1 else 0
        return u * r, middle[1] + v * r, 7.04 + (8.5 - 7.04) * math.sin(t * QUARTER) ** .8 - low
    c.loft([[vault(a, t / steps) for a in turns] for t in range(steps + 1)], LIME)
    for i in range(24):                                             # the ribs cross like a net and leave a star in the middle
        for way in (-1, 1):
            c.tube([vault((i + .5) * math.tau / 24 + way * t / 9 * 1.05, t / 9 * .80, .008) for t in range(10)], .036, PALE)
    c.loft([[vault(a, t, low) for a in turns] for t, low in ((.77, 0), (.78, .05), (.82, .05), (.83, 0))], PALE)
    for i in range(12):
        a = i * math.tau / 12
        c.tube([vault(a + d, t, .01) for d, t in ((-.13, .83), (-.10, .93), (0, .985), (.10, .93), (.13, .83))], .022, AGRA)
    return c.done('inner hall')


def block_roof(c, y1, half=24.7):
    """Flat roof over the rooms behind a gate. Its outline closes the corners between the two towers and the wall."""
    line = [(-half, 3.4), (-19.3, 8.8), (19.3, 8.8), (half, 3.4), (half, y1 - .1), (-half, y1 - .1)]
    c.loft([[(x, y, z) for x, y in line] for z in (ROOF - .3, ROOF)], FLAG, flat=True, caps=(True, True))


def joins(b):
    """The parts between each great gate and the street behind it."""
    bays = {}

    def fronts(frame, code, col, spans):
        """spans = end points of walls, seen from outside from left to right, and the number of bays."""
        for p, q, n in spans:
            L, r = math.dist(p, q), math.atan2(q[1] - p[1], q[0] - p[0]) + math.pi
            W = round(L / n, 3)
            if W not in bays:
                bays[W] = inner_bay(W)
            for i in range(n):
                t = (i + .5) / n
                b.add(bays[W], frame @ Matrix.Translation((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 0)) @ Matrix.Rotation(r, 4, 'Z'), col, code, 'C')
    # Lahori Gate: from the block of the old model (inner face at x = 9) to the bazaar (x = 16.8)
    turn = Matrix.Rotation(-QUARTER, 4, 'Z')
    x0, x1, y0, y1 = extent(PART['1']['shape'])
    half, col = y1, 'Gates/Lahori inner hall'
    b.meshes['Outside inner hall'] = inner_hall()
    b.add(b.mesh('Outside inner hall'), turn, col, '1', 'B')
    c = Carving()
    block_roof(c, x1, half)
    c.quad((-12.8, x1, 10.6), (12.8, x1, 10.6), (12.8, x1, 12.45), (-12.8, x1, 12.45), slot=RED)       # over the roof of the bazaar
    for x in (-12.8, 8.3):                                          # and beside its hall, which is narrower than the front
        c.quad((x, x1, 5.), (x + 4.5, x1, 5.), (x + 4.5, x1, 10.6), (x, x1, 10.6), slot=RED)
    first = len(c.v)
    parapet(c, -12.8, 12.8, 26)
    court_eaves(c, -12.8, 12.8, 3.72, 20)
    c.move(first, Matrix.Translation((0, x1, 0)))
    b.add(c.done('roof of the Lahori inner hall'), turn, col, '1', 'C')
    fronts(turn, '1', col, [((half, x1), (12.8, x1), 3), ((-12.8, x1), (-half, x1), 3), ((half, 3.6), (half, x1), 3), ((-half, x1), (-half, 3.6), 3)])
    if 'Pendant | glass and brass' in K.units:
        b.add(b.mesh('Pendant | glass and brass'), turn @ Matrix.Translation((0, 12.85, 6.52)), col, '1', 'D')
    for x, z, watts in ((0, 6.3, 90), (-6.6, 2.6, 26), (6.6, 2.6, 26)):
        lamp = bpy.data.lights.new(T.PREFIX + 'Outside hall lamp', 'POINT')
        lamp.energy, lamp.shadow_soft_size, lamp.color = watts, .12, (1., .62, .28)
        b.add(lamp, turn @ Matrix.Translation((x, 12.85, z)), col, '1', 'D')
    # Delhi Gate: its rooms are 2.6 m deep, so this is a front with one great arch towards the street
    x0, x1, y0, y1 = extent(PART['23']['shape'])
    half, deep, col = (x1 - x0) / 2, y1 - DELHI[1], 'Gates/Delhi inner front'
    here = Matrix.Translation((*DELHI, PART['23']['floor']))
    c, face = Carving(), deep - .25
    o = 7.9, 4.75, 3.55
    arch(c, Opening(*o, (-6.3, 6.3, 12.4)), 8.93, -1, .3, scale=1.2, line=WHITE)
    q = Opening(*o, (-5.2, 5.2, 11.0))
    arch(c, q, deep, 1, deep - 9.2, scale=1.5, line=WHITE)
    c.frame(6.4, 0, 12.2, 1.2, deep, 1, ((0, 0), (0, .05), (.06, .07), (.13, .05), (.13, .02), (.19, .035), (.25, .02), (.29, -.03), (.74, -.03), (.79, .02), (.85, .035), (.90, .02), (.92, .05), (.98, .06), (1, 0)), AGRA)
    for s in (-1, 1):
        c.rosette(s * 4.1, deep - .07, 9.55, .5, 1, WHITE, 16)
        for i in range(13):
            c.rosette(s * 5.78, deep - .03, 1.0 + i * .82, .2, 1, PALE, 8)
        c.quad((s * 6.4, face - .1, -1.0), (s * 6.4, deep, -1.0), (s * 6.4, deep, 13.2), (s * 6.4, face - .1, 13.2), slot=AGRA)
        c.turn([(.38, -1.2), (.38, .5), (.30, .6), (.30, 4.6), (.37, 4.66), (.40, 4.76), (.37, 4.86), (.30, 4.92), (.30, 9.2), (.37, 9.26), (.40, 9.36), (.37, 9.46), (.30, 9.52), (.30, 13.4), (.42, 13.5), (.44, 13.62), (.24, 13.72)], (s * 6.4, deep, 0), PALE, 8)
        c.turn([(.24, 13.7), (.36, 13.84), (.40, 14.02), (.35, 14.22), (.18, 14.42), (.05, 14.55), (.03, 14.7), (.07, 14.78), (.003, 15.0)], (s * 6.4, deep, 0), AGRA, 16)
    for i in range(14):
        c.rosette((i - 6.5) * .80, deep - .03, 11.58, .2, 1, PALE, 8)
    first = len(c.v)
    c.quad((-6.4, 0, 12.2), (6.4, 0, 12.2), (6.4, 0, 12.5), (-6.4, 0, 12.5), slot=AGRA)
    parapet(c, -6.4, 6.4, 13)
    c.move(first, Matrix.Translation((0, deep, 0)))
    block_roof(c, deep, half)
    b.add(c.done('inner front of the Delhi Gate'), here, col, '23', 'C')
    fronts(here, '23', col, [((half, face), (6.4, face), 4), ((-6.4, face), (-half, face), 4), ((half, 3.6), (half, face), 2), ((-half, face), (-half, 3.6), 2)])


def pedestals(b):
    """The two elephants of black stone were ordered away in 1668. Their pedestals stay, in the angles of the wall beside the Delhi Gate."""
    c, w, d, h = Carving(), G, 2.25 * G, 2 * G                      # half the width, half the length, height
    def ring(e, z): return [(-w - e, -d - e, z), (w + e, -d - e, z), (w + e, d + e, z), (-w - e, d + e, z)]
    c.loft([ring(e, z) for e, z in ((.42, -.3), (.42, .16), (.36, .20), (.26, .20), (.26, .34), (.20, .42), (.08, .47), (.05, .54), (.0, .57))], AGRA)
    c.loft([ring(0, .57), ring(0, 1.22)], RED, flat=True)
    c.loft([ring(e, z) for e, z in ((0, 1.22), (.05, 1.24), (.06, 1.30), (.10, 1.36), (.19, 1.42), (.21, 1.48), (.21, h - .04), (.17, h))], AGRA, caps=(False, True))
    for s in (-1, 1):
        for n, half_side, at in ((2, w, d), (4, d, w)):
            first = len(c.v)
            for i in range(n):
                a = -half_side + .06 + i * (2 * half_side - .12) / n
                P3['panel'](c, a + .03, .63, a + (2 * half_side - .12) / n - .03, 1.16, 0, -1, PALE if (i % 2) else RED, .06, .025)
                c.rosette(a + (half_side - .06) / n, .0, .895, .17, -1, WHITE, 8)
            turned(c, first, 0 if n == 2 else s * at, s * at if n == 2 else 0, (0 if s < 0 else math.pi) if n == 2 else s * QUARTER)
    for x, y in ((-.42, -1.15), (.42, -.95), (-.42, .85), (.42, 1.10)):       # rough beds where the feet stood, with the stubs of the dowels
        c.turn([(.27, h - .004), (.27, h + .012), (.25, h + .012), (.245, h - .01), (0, h - .006)], (x, y, 0), DARK, 14)
        c.turn([(.035, h - .02), (.035, h + .07), (.02, h + .085), (0, h + .085)], (x, y, 0), COPPER, 8)
    b.meshes['Outside empty pedestal'] = c.done('empty pedestal')
    for s in (-1, 1):
        b.put('Outside empty pedestal', DELHI[0] + s * 8.95, DELHI[1] - 9.6, FLOOR_D, 0, col='Gates/Delhi pedestals', part='23', sure='B')


# ---------------------------------------------------------------- ground

def box(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def octo(x, y, r): return [(x + r * 1.0824 * math.cos((i + .5) * math.pi / 4), y + r * 1.0824 * math.sin((i + .5) * math.pi / 4)) for i in range(8)]


LX0, LX1, LY0, LY1 = extent(PART['1a']['shape'])
DX0, DX1, DY0, DY1 = extent(PART['23a']['shape'])
FLOOR_D = PART['23a']['floor']


# ---------------------------------------------------------------- the plan of the town
# West of the fort lies the royal square with a garden on either side (Manucci), and from it Chandni Chowk runs west: 40 gaz wide, the canal
# in its middle (texts of the time). South of the Delhi Gate the square of Sa'dullah Khan, from it Faiz Bazaar, 30 gaz wide, runs south and
# the Khas Bazaar west to the Jami Masjid. The mosque stands where the map shows it, 770 m from the Lahori Gate.
SQUARE_W = -112.                                                    # west side of the royal square, where Chandni Chowk begins
CHOWK, CHOWK_END = 20 * G, -1541.                                   # half its width; west end, in front of the Fatehpuri mosque, whose site is known.
                                                                    # The texts give 1520 gaz; on the ground it is longer
POOL = -884.                                                        # the eight-sided square with the pool
SOUTH_SQ = 55., 274., -600., -486.                                  # square of Sa'dullah Khan
FAIZ, FAIZ_END = 15 * G, -1560.
MASJID, TILT = (-480., -604.), math.radians(6.4)
KHAS = (55., -550.4), (-398., -595.)                                # the Khas Bazaar, from the square to the stairs of the mosque
FX = mid(PART['23a']['shape'])[0]
GARDENS = [(-108., -37., 150., 318.), (-108., -37., -318., -150.)]
WALL = T.C.WALL
FAR_OFF = 9000.                                                     # where the plain ends, hidden by the haze
FAR = -4.2                                                          # level of the plain on the far bank


def rim(a, b, step=4.):
    """The edge of the plain, a part of a great circle, counter-clockwise from one place on it to another."""
    a, b = (math.atan2(p[1], p[0]) for p in (a, b))
    n = math.ceil((b - a) % math.tau / math.radians(step))
    return [(FAR_OFF * math.cos(a + (b - a) % math.tau * i / n), FAR_OFF * math.sin(a + (b - a) % math.tau * i / n)) for i in range(n + 1)]


def on_rim(x): return x, math.copysign(math.sqrt(FAR_OFF ** 2 - x * x), -1 if x > 0 else 1)


FAR_BANK = [(1400, 1100), *((min(1400, far_shore(y) + 400), y) for y in (1500, 2000, 2500, 3000, 4000, 5000, 6000, 7000)), on_rim(-4185)]       # where the bank of the river turns into the plain


# The city wall, clockwise from the river south of the fort. The Delhi, Turkman, Ajmeri and Kashmiri Gates still stand and the site of the
# Lahori Gate of the city is known (all from the open street map); the Kabul, Mori and Nigambodh Gates and the line between are approximate.
CITY = [(462, -560), (470, -640), (484, -900), (486, -1400), (470, -1660), (-516, -1543), (-1385, -1143), (-1840, -560), (-1976, -80), (-1976, 90),
        (-1950, 417), (-1508, 851), (-1005, 1139), (-712, 1212), (-390, 902), (-185, 742), (30, 676), (84, 628)]
CITY_GATES = {'Delhi': (4, 211), 'Turkman': (5, 24), 'Ajmeri': (6, 24), 'Lahori': (8, 88), 'Kabul': (10, 24), 'Mori': (11, 24), 'Kashmiri': (12, 24), 'Nigambodh': (15, 24)}


def segment(p, a, b):
    a, b, p = Vector(a), Vector(b), Vector(p)
    t = min(1, max(0, (p - a).dot(b - a) / (b - a).length_squared))
    return (p - a - t * (b - a)).length


def rect_gap(p, x0, x1, y0, y1):
    """Distance from a point to a rectangle, 0 inside."""
    return math.hypot(max(x0 - p[0], 0, p[0] - x1), max(y0 - p[1], 0, p[1] - y1))


def open_ground(x, y):
    """How far it is from here to the nearest thing that must stay free of houses: fort, ditch, squares, streets, mosques, river."""
    p = x, y
    fort = min(segment(p, a, c) for a, c in zip(WALL, WALL[1:] + WALL[:1]))
    if inside(p, WALL):
        return 0
    out = [fort - 31, rect_gap(p, LX0, LX1, LY0, LY1) - 31, rect_gap(p, DX0, DX1, DY0, DY1) - 31,
           rect_gap(p, SQUARE_W - 11, -30, -320, 320), rect_gap(p, CHOWK_END, SQUARE_W, -CHOWK - 11.5, CHOWK + 11.5),
           rect_gap(p, SOUTH_SQ[0] - 11, SOUTH_SQ[1] + 11, SOUTH_SQ[2] - 11, -430), rect_gap(p, FX - FAIZ - 11.5, FX + FAIZ + 11.5, FAIZ_END, -600),
           segment(p, *KHAS) - 20.5, math.dist(p, MASJID) - 112, math.dist(p, (POOL, 0)) - 62]
    out += [math.dist(p, m[:2]) - m[3] for m in MOSQUES]
    if not inside(p, CITY):
        return 0
    out.append(min(segment(p, a, c) for a, c in zip(CITY, CITY[1:])) - 13)
    return max(0, min(out))


MOSQUES = [(FX + 58, -655, 0, 34, 1.), (CHOWK_END - 34, 0, 0, 44, 1.45), (-330, 128, .05, 26, .72), (-655, -150, -.04, 28, .8), (-250, -345, .06, 24, .66), (-700, 210, .1, 26, .7), (-95, 470, -.12, 27, .75), (330, -720, .08, 24, .66)]


GX0, GX1, GY0, GY1 = extent(PART['1']['shape'])
SX0, SX1, SY0, SY1 = extent(PART['23']['shape'])
STREET = .15                                                        # road of the covered bazaar, where the hall floor ends
ZONES = [
    zone('Lahori outwork, court', box(LX0 + 1, -1., LY0 + 1, LY1 - 1), PART['1a']['floor'], 'Flagstone', rank=3, part='1a', sure='A'),
    zone('Delhi outwork, court', box(DX0 + 1, DX1 - 1, DY0 + 1, -403.), FLOOR_D, 'Flagstone', rank=3, part='23a', sure='A'),
    zone('Lahori Gate, rooms behind it', box(4., GX1 - .3, GY0 + .4, GY1 - .4), 0., 'Flagstone', rank=3, part='1', sure='A'),
    zone('Lahori Gate, floor of the inner hall', box(8.6, GX1, -7.95, 7.95), lambda x, y: .036 + (STREET - .036) * (x - 8.6) / (GX1 - 8.6), 'Flagstone', rank=4, part='1', sure='A'),
    zone('Delhi Gate, floor', box(SX0 + 1.5, SX1 - .5, -403., SY1), PART['23']['floor'], 'Flagstone', rank=3, part='23', sure='A'),
    # the town and the country beyond what tc_walls.py lays out
    zone('Outside ground', [(505, -900), (-900, -900), (-900, 1100), *BEND, *rim(BEND[-1], on_rim(505))[1:]], 0., 'Loam', 'Loam', -1.5, 'Town', 'C'),
    zone('Outside plain', [*rim(on_rim(1400), FAR_BANK[-1]), *FAR_BANK[-2::-1]], FAR, 'Loam', 'Loam', -1.5, 'River', 'C'),
    zone('Outside banks, south', [*rim(on_rim(505), on_rim(1400), .15), (1400, -900), (505, -900)], bank, 'Alluvial silt', 'Alluvial silt', -1.5, 'River', 'C', grid=22, water=-9.6),
    zone('Outside banks, north', [*BEND[::-1], *FAR_BANK, *rim(FAR_BANK[-1], BEND[-1], .15)[1:-1]], bank, 'Alluvial silt', 'Alluvial silt', -1.5, 'River', 'C', grid=20, water=-9.6),
    zone('Outside way to the Lahori Gate', [(-29, 65.7), (-21, 65.7), (-21, 79), (-92, 79), (-92, 4), (SQUARE_W, 4), (SQUARE_W, -4), (-84, -4), (-84, 71), (-29, 71)], 0., 'Flagstone', rank=2, part='Town', sure='D'),
    zone('Outside way to the Delhi Gate', [(104.1, -433), (104.1, -425), (88, -425), (88, -540), (FX - 4, -540), (FX - 4, SOUTH_SQ[2]), (FX + 4, SOUTH_SQ[2]), (FX + 4, -532), (96, -532), (96, -433)], 0., 'Flagstone', rank=2, part='Town', sure='D'),
    zone('Chandni Chowk, footways', box(CHOWK_END, SQUARE_W, -4.1, 4.1), .02, 'Flagstone', rank=2, part='Town', sure='C'),
    zone('Chandni Chowk, kerb', box(CHOWK_END - .8, SQUARE_W, -2 * G - .8, 2 * G + .8), .15, 'Flagstone', rank=3, part='Town', sure='C'),
    zone('Chandni Chowk, canal', box(CHOWK_END, SQUARE_W + 6, -2 * G, 2 * G), -1.1, 'Flagstone', rank=4, part='Town', sure='B'),
    zone('Chandni Chowk, pool', octo(POOL, 0, 15.), -1.4, 'Flagstone', rank=5, part='Town', sure='C'),
    zone('Chandni Chowk, kerb of the pool', octo(POOL, 0, 16.6), .15, 'Flagstone', rank=3, part='Town', sure='C'),
    zone('Chandni Chowk, paving round the pool', octo(POOL, 0, 22.), .02, 'Flagstone', rank=2.5, part='Town', sure='D'),
    zone('Royal square, basin', octo(SQUARE_W + 10, 0, 5.), -1.2, 'Flagstone', rank=5, part='Town', sure='D'),
    zone('Royal square, kerb of the basin', octo(SQUARE_W + 10, 0, 5.8), .15, 'Flagstone', rank=3.5, part='Town', sure='D'),
]
for n, (x0, x1, y0, y1) in enumerate(GARDENS):
    m = mid(box(x0, x1, y0, y1))
    ZONES += [zone(f'Garden on the ditch {n}', box(x0, x1, y0, y1), 0., 'Flagstone', rank=1.5, part='Town', sure='D'),
              zone(f'Garden on the ditch {n}, kerb of the tank', octo(*m, 9.8), .15, 'Flagstone', rank=3, part='Town', sure='D'),
              zone(f'Garden on the ditch {n}, tank', octo(*m, 9.), -1.1, 'Flagstone', rank=5, part='Town', sure='D')]
def ring(x0, x1, y0, y1, r, corners):
    """A rectangle grown by r on all sides, with round corners where corners says so (order: SW, SE, NE, NW)."""
    out = []
    for i, (x, y, on) in enumerate(((x0, y0, corners[0]), (x1, y0, corners[1]), (x1, y1, corners[2]), (x0, y1, corners[3]))):
        a = math.pi + i * QUARTER
        out += [(x + r * math.cos(a + k * QUARTER / 8), y + r * math.sin(a + k * QUARTER / 8)) for k in range(9)] if on else [(x, y)]
    return out


if PREVIEW:                                                         # the ditch belongs to tc_walls.py; a plain one to look at this module alone
    ZONES += [zone('Ditch W', [(-3.4, LY0 - DITCH), *ring(LX0, LX1, LY0, LY1, DITCH, (1, 0, 0, 0))[:9], *ring(LX0, LX1, LY0, LY1, DITCH, (0, 0, 0, 1))[3:], (-3.4, LY1 + DITCH)], BED, 'Alluvial silt', 'Delhi quartzite'),
              zone('Ditch S', [*ring(DX0, DX1, DY0, DY1, DITCH, (1, 1, 0, 0))[:18], (DX1 + DITCH, -405.2), (DX0 - DITCH, -405.2)], BED, 'Alluvial silt', 'Delhi quartzite')]


# ---------------------------------------------------------------- shapes of the town

def shop_row(seed, wall, trim, upper, lobes):
    """Ten shops of five gaz: a platform along the street, an arcade with its terrace, and rooms set back above. The front looks to -y."""
    c, rng, n, B = Carving(), random.Random(seed), 10, 5 * G
    L, P = n * B, .81                                               # the platform is one gaz high
    c.run([(-1.75, -.3), (-1.75, .26), (-1.35, .26), (-1.35, .52), (-1.0, .52), (-1.0, .70), (-1.05, .72), (-1.05, P), (3.3, P)], -L / 2, L / 2, FLAG)
    for i in range(n):
        x = (i - (n - 1) / 2) * B
        o = Opening(3.05, P + 2.2, 1.02, (x - B / 2, x + B / 2, 4.95), x=x, sill=P, lobes=lobes, steps=3)
        c.sheet([o.edge(0), o.edge(0, .12), o.edge(.05, .15)], trim)
        c.sheet([o.edge(.05, .15), o.ring(.05, .17)], wall)
        c.sheet([o.ring(.05, .17), o.ring(-.01, .15), o.ring(-.01, .03), o.ring(.04)], trim)
        c.sheet([o.ring(.04), o.ring(.55)], wall)
        c.quad((x - 1.52, .55, P), (x - B / 2, 3.3, P), (x - B / 2, 3.3, 5), (x - 1.52, .55, 5), slot=wall)
        c.quad((x + 1.52, .55, P), (x + B / 2, 3.3, P), (x + B / 2, 3.3, 5), (x + 1.52, .55, 5), slot=wall)
        shut = rng.random()
        c.quad((x - B / 2, 3.3, P), (x + B / 2, 3.3, P), (x + B / 2, 3.3, 4.95), (x - B / 2, 3.3, 4.95), slot=wall)
        c.quad((x - 1.3, 3.27, P), (x + 1.3, 3.27, P), (x + 1.3, 3.27, P + 2.5), (x - 1.3, 3.27, P + 2.5), slot=WOOD if shut < .3 else DARK)
        for q in (-1.42, 1.42):
            c.box((x + q - .11, 3.10, P), (x + q + .11, 3.30, P + 2.72), WOOD)
        c.box((x - 1.6, 3.10, P + 2.52), (x + 1.6, 3.30, P + 2.74), WOOD)
        if shut >= .3:
            for q in (-1, 1):                                       # shutters folded back against the side walls
                c.box((x + q * 1.36 - .04, 2.2, P + .02), (x + q * 1.36 + .04, 3.1, P + 2.48), WOOD)
            for z in (P + .55, P + 1.15, P + 1.7):                  # shelves with goods
                c.box((x - 1.28, 2.95, z), (x + 1.28, 3.26, z + .05), WOOD)
                for k in range(3):
                    q = x - .95 + k * .92 + rng.uniform(-.1, .1)
                    c.box((q - .3, 2.98, z + .05), (q + .3, 3.24, z + rng.uniform(.2, .42)), rng.choice((CLOTH, CLOTH + 1, CLOTH + 2, CLOTH + 3, PALE)))
        for q in (-B / 2, -B / 4, B / 4):
            c.prism([(.05, 4.28), (-.12, 4.32), (-.22, 4.46), (-.50, 4.60), (-.72, 4.70), (-.76, 4.86), (.05, 5.06)], x + q - .07, x + q + .07, trim)
    c.quad((-L / 2, .3, 4.97), (L / 2, .3, 4.97), (L / 2, 3.3, 4.97), (-L / 2, 3.3, 4.97), slot=wall)
    c.run([(.0, 4.95), (-.05, 5.02), (-1.12, 4.76), (-1.15, 4.78), (-1.15, 4.85), (-.02, 5.24), (0, 5.32), (0, 5.42), (-.05, 5.44), (-.05, 5.54), (0, 5.56), (0, 6.12), (-.05, 6.14), (-.05, 6.24), (0, 6.28), (.24, 6.28), (.24, 5.40)], -L / 2, L / 2, trim if trim != WHITE else wall)
    c.quad((-L / 2, .2, 5.42), (L / 2, .2, 5.42), (L / 2, 2.9, 5.42), (-L / 2, 2.9, 5.42), slot=LIME)
    top = 8.95
    for i in range(n):
        x, Y = (i - (n - 1) / 2) * B, 2.8
        o = Opening(1.42, 7.35, .62, (x - B / 2, x + B / 2, top - .3), x=x, sill=5.42, lobes=5 if lobes else 7, steps=3)
        c.sheet([o.edge(Y), o.ring(Y, .20)], upper)
        c.sheet([o.ring(Y, .20), o.ring(Y - .05, .18), o.ring(Y - .05, .03), o.ring(Y)], trim)
        c.sheet([o.ring(Y), o.ring(Y + .28)], upper)
        cover(c, o, Y + .28, WOOD if rng.random() < .55 else DARK)
        for q in (-1, 1):                                           # small shuttered windows beside the door
            a = x + q * 1.38
            c.quad((a - .27, Y - .02, 6.35), (a + .27, Y - .02, 6.35), (a + .27, Y - .02, 7.5), (a - .27, Y - .02, 7.5), slot=WOOD if rng.random() < .6 else DARK)
            c.prism([(Y, 7.56), (Y - .30, 7.50), (Y - .30, 7.55), (Y, 7.74)], a - .40, a + .40, trim)
    Y = 2.8
    c.run([(Y, top - .55), (Y - .72, top - .74), (Y - .75, top - .72), (Y - .75, top - .66), (Y - .02, top - .34), (Y, top - .3), (Y, top + .1), (Y - .06, top + .13), (Y - .06, top + .24), (Y, top + .28), (Y, top + .85), (Y - .05, top + .88), (Y - .05, top + .97), (Y + .24, top + .97), (Y + .24, top + .05)], -L / 2, L / 2, trim if trim != WHITE else upper)
    c.quad((-L / 2, Y + .2, top + .08), (L / 2, Y + .2, top + .08), (L / 2, 10, top + .08), (-L / 2, 10, top + .08), slot=LIME)
    c.box((-L / 2, 9.7, 0), (L / 2, 10, top + .9), upper, True)
    for i in range(round(L / 3.7)):                                 # towards the lane behind: back doors, windows with shutters
        x = (i + .5) * 3.7 - L / 2
        if i % 2:
            c.box((x - .62, 9.98, -.3), (x + .62, 10.03, 2.35), trim)
            c.box((x - .48, 9.98, -.3), (x + .48, 10.05, 2.2), WOOD)
        else:
            c.box((x - .45, 9.98, 2.2), (x + .45, 10.03, 3.1), DARK)
        c.box((x - .55, 9.98, 5.95), (x + .55, 10.04, 7.45), trim)
        c.box((x - .42, 9.98, 6.05), (x + .42, 10.06, 7.35), WOOD if rng.random() < .7 else DARK)
        c.prism([(9.98, 7.5), (9.98, 7.7), (10.35, 7.56), (10.35, 7.5)], x - .62, x + .62, trim)
    for z in (4.95, top - .05):
        c.box((-L / 2, 9.98, z), (L / 2, 10.09, z + .16), trim)
    for s in (-1, 1):
        a, e = sorted((s * (L / 2 - .02), s * (L / 2 + .04)))
        for y, z, h in ((5.0, 6.05, 1.3), (7.6, 6.05, 1.3), (6.3, 1.9, 1.0)):
            c.box((a, y - .5, z - .1), (e, y + .5, z + h + .1), trim)
            c.box((a - .02 * (s < 0), y - .38, z), (e + .02 * (s > 0), y + .38, z + h), WOOD)
        for y0, y1, z in ((0, 2.8, 5.45), (2.8, 9.9, top + .9)):
            c.quad((s * L / 2, y0, -.3), (s * L / 2, y1, -.3), (s * L / 2, y1, z), (s * L / 2, y0, z), slot=upper)
    return c.done(f'shop row {seed}')


def corner_house():
    """A square house of two storeys at the mouth of a street, with an arch on every side. A kiosk stands on its roof."""
    c, h = Carving(), 5.0
    for i in range(4):
        first = len(c.v)
        o = Opening(4.4, 2.9, 1.75, (-h, h, 6.0), sill=.0)
        arch(c, o, -h, -1, 1.3, line=WHITE, back=LIME)
        c.quad((-.75, -h + 1.27, 0), (.75, -h + 1.27, 0), (.75, -h + 1.27, 2.5), (-.75, -h + 1.27, 2.5), slot=WOOD)
        for s in (-1, 1):
            c.rosette(s * 2.6, -h - .05 + .1, 4.75, .32, -1)
        c.run([(-h, 6.0), (-h - .08, 6.03), (-h - .13, 6.14), (-h - .13, 6.28), (-h - .04, 6.36), (-h, 6.4)], -h - .1, h + .1, PALE)
        for x in (-3.2, 0, 3.2):
            arch(c, Opening(1.7, 8.0, .9, (x - (1.8 if x else 1.4), x + (1.8 if x else 1.4), 9.3), x=x, sill=6.4, lobes=7), -h, -1, .5, back=LIME, fine=False)
        c.run([(-h, 9.3), (-h - 1.0, 9.08), (-h - 1.04, 9.1), (-h - 1.04, 9.18), (-h, 9.6), (-h, 9.9), (-h - .07, 9.93), (-h - .07, 10.05), (-h, 10.1), (-h, 10.75), (-h - .06, 10.78), (-h - .06, 10.9), (-h + .3, 10.9), (-h + .3, 10.0)], -h - .3, h + .3, AGRA)
        for x in (-4.2, -1.5, 1.5, 4.2):
            c.prism([(-h - e, z + 1.18) for e, z in BRACKET], x - .09, x + .09, PALE)
        c.move(first, Matrix.Rotation(i * QUARTER, 4, 'Z'))
    c.box((-h, -h, 9.8), (h, h, 10.0), FLAG, True)
    return c.done('corner house')


def house(c, rng, x0, y0, w, d, near, level=0.):
    """A house round a court, its street side at y0 (looking to -y). near adds the doorway, windows with hoods and an oriel."""
    wall = rng.choice((LIME, LIME, LIME, LIME, PALE, PALE, SOIL, SOIL, RED))
    front, side, back = rng.uniform(6.2, 8.8), rng.uniform(3.8, 7.5), rng.uniform(3.8, 8.4)
    t, m = rng.uniform(.27, .36), .28
    depth, wing = d * t, w * rng.uniform(.24, .32)
    for i, (ax, bx, ay, by, h) in enumerate(((0, w, 0, depth, front), (0, w, d - d * t, d, back), (0, wing, depth, d - d * t, side), (w - wing, w, depth, d - d * t, side - rng.uniform(0, 1.8)))):
        ax, bx, ay, by = x0 + ax, x0 + bx, y0 + ay, y0 + by
        def ring(e, z): return [(ax + e, ay + e, level + z), (bx - e, ay + e, level + z), (bx - e, by - e, level + z), (ax + e, by - e, level + z)]
        c.loft([ring(0, -.4), ring(0, h + .95), ring(m, h + .95), ring(m, h)], wall, flat=True, caps=(False, False))
        c.loft([ring(m, h)], LIME, caps=(True, False))
        if near and i < 2 and h > 5:                                # a line of eaves under the parapet
            c.prism([(ay - .55, level + h - .22), (ay - .55, level + h - .14), (ay, level + h + .16), (ay, level + h - .02)], ax - .1, bx + .1, AGRA)
    if not near:                                                    # seen from afar: only dark openings and a room on the roof
        for i in range(3):
            q, z = x0 + w * (i + rng.uniform(.35, .65)) / 3, level + front - rng.uniform(2.3, 3.0)
            for u, z0, z1 in ((.45, z, z + 1.3), (.5 if i != 1 else .8, level - .1, level + (1.9 if i != 1 else 2.5))):
                if rng.random() < .85:
                    c.quad((q - u, y0 - .04, z0), (q + u, y0 - .04, z0), (q + u, y0 - .04, z1), (q - u, y0 - .04, z1), slot=DARK if rng.random() < .5 else WOOD)
        if rng.random() < .55:
            q, y, z = x0 + rng.choice((.08, .55)) * w, y0 + d - depth * .92, level + back
            c.loft([[(q, y, h), (q + w * .33, y, h), (q + w * .33, y + depth * .8, h), (q, y + depth * .8, h)] for h in (z, z + 2.7)], wall, flat=True, caps=(False, True))
        return
    x = x0 + w * rng.uniform(.3, .7)
    o = Opening(2.1, level + 2.0, 1.0, (x - 1.75, x + 1.75, level + 3.75), x=x, sill=level, lobes=7)
    c.sheet([o.edge(y0 - .02), o.edge(y0 - .16), o.edge(y0 - .16, .16), o.ring(y0 - .10, .12), o.ring(y0 - .10)], AGRA)
    c.sheet([o.ring(y0 - .10), o.ring(y0 + .5)], PALE)
    cover(c, o, y0 + .5, WOOD)
    n = max(2, round(w / 3.2))
    for i in range(n):
        q = x0 + (i + .5) * w / n
        for z in ((1.7, 4.75) if abs(q - x) > 2.6 else (4.75,)):
            if rng.random() < .85:
                c.quad((q - .42, y0 - .02, level + z), (q + .42, y0 - .02, level + z), (q + .42, y0 - .02, level + z + 1.25), (q - .42, y0 - .02, level + z + 1.25), slot=WOOD if rng.random() < .6 else DARK)
                c.prism([(y0, level + z + 1.32), (y0 - .42, level + z + 1.22), (y0 - .42, level + z + 1.28), (y0, level + z + 1.55)], q - .6, q + .6, AGRA)
    if rng.random() < .6:                                           # an oriel over the door
        c.loft([[(x - e, y0 - f, level + z), (x + e, y0 - f, level + z), (x + e, y0, level + z), (x - e, y0, level + z)] for e, f, z in
                ((.5, .05, 3.8), (.9, .75, 4.3), (.95, .8, 4.4), (.85, .72, 4.45), (.85, .72, 5.2), (.80, .68, 5.25), (.80, .68, 6.2), (1.2, 1.12, 6.18), (1.2, 1.12, 6.26), (.7, .45, 6.75), (.1, .02, 6.95))], WOOD if wall == LIME else wall)
    for i in range(3):                                              # openings of the rooms towards the court
        q = x0 + wing + (i + .5) * (w - 2 * wing) / 3
        c.quad((q - .8, y0 + d - d * t - .02, level), (q + .8, y0 + d - d * t - .02, level), (q + .8, y0 + d - d * t - .02, level + 2.6), (q - .8, y0 + d - d * t - .02, level + 2.6), slot=DARK)


def quarter(seed, w, d, cols, rows):
    """A block of houses back to back with narrow lanes, in one shape: this is what most of the town is made of."""
    c, rng = Carving(), random.Random(seed)
    for r in range(rows):
        x = -w / 2
        cells = [rng.uniform(.8, 1.25) for _ in range(cols)]
        for q in cells:
            cw = q / sum(cells) * w
            if rng.random() < .94:
                house(c, rng, x + rng.uniform(.2, .9), -d / 2 + r * d / rows + rng.uniform(.2, 1.6), cw - rng.uniform(1., 2.4), d / rows - rng.uniform(1.8, 3.6), False)
            x += cw
    return c.done(f'quarter {seed}')


def small_mosque():
    """A neighbourhood mosque: hall with three domes and a court in front. Its front looks to +x (away from Mecca)."""
    c = Carving()
    c.box((-15, -15, -.3), (17, 15, 1.2), AGRA, True)
    for i in range(4):
        c.box((17, -3.5, -.3), (17 + .45 * (4 - i), 3.5, .3 * i), FLAG)
    for s in (-1, 1):                                               # wall round the court
        c.box((-6, min(s * 14.4, s * 15), 1.2), (17, max(s * 14.4, s * 15), 3.6), RED, True)
        c.box((16.4, min(s * 3, s * 15), 1.2), (17, max(s * 3, s * 15), 3.6), RED, True)
        c.box((15.8, min(s * 2.6, s * 4), 1.2), (17.4, max(s * 2.6, s * 4), 5.6), AGRA, True)
    c.box((-15, -13, 1.2), (-6.2, 13, 8.6), RED, True)
    for x, wide, spring, rise, top in ((0, 5.2, 5.4, 2.7, 9.8), (-8.6, 4.2, 4.6, 1.9, 8.2), (8.6, 4.2, 4.6, 1.9, 8.2)):
        first, h = len(c.v), 4.0 if x == 0 else 4.3
        o = Opening(wide, spring, rise, (-h, h, top), sill=1.2, lobes=0 if x == 0 else 9)
        arch(c, o, 0, -1, 1.6, line=WHITE, soffit=LIME, back=DARK, fine=False)
        c.move(first, Matrix.Translation((-5.4 if x == 0 else -6.0, x, 0)) @ Matrix.Rotation(QUARTER, 4, 'Z'))
    c.box((-7, -4.0, 1.2), (-5.42, 4.0, 10.9), RED, True)
    for i in range(16):
        first = len(c.v)
        c.merlon(0, 0, 1.5, 1.0, -.2, .1)
        c.move(first, Matrix.Translation((-6.3, (i - 7.5) * 1.62, 8.6 if abs(i - 7.5) > 2.6 else 10.9)) @ Matrix.Rotation(QUARTER, 4, 'Z'))
    dome(c, (-10.8, 0, 8.6), 3.6), dome(c, (-10.8, 8.4, 8.6), 2.75), dome(c, (-10.8, -8.4, 8.6), 2.75)
    for s in (-1, 1):
        c.turn([(1.15, 0), (1.05, 1.5), (.85, 11.5), (1.25, 11.9), (1.25, 12.3), (.8, 12.4), (.72, 16.0), (1.05, 16.3), (.8, 16.5), (.85, 17.0), (.6, 17.8), (.1, 18.4), (.02, 19.3)], (-6.2, s * 13.2, 0), RED, 12)
    return c.done('small mosque')


DOME = [(.94, 0), (.94, .42), (1.0, .46), (.95, .54), (1.0, .72), (1.045, .95), (1.04, 1.18), (.98, 1.42), (.86, 1.65), (.68, 1.85), (.46, 2.02), (.24, 2.15), (.10, 2.24), (.03, 2.34)]


def dome(c, at, r, stripes=0):
    """A bulbous dome of white marble with its drum; stripes = thin lines of black marble."""
    if not stripes:
        c.turn([(q * r, h * r) for q, h in DOME], at, WHITE, 32)
    for k in range(stripes):
        a0, da = k * math.tau / stripes, math.tau / stripes
        def strip(u, v, slot, e=0.):
            c.sheet([[(at[0] + (q * r + e) * math.cos(a), at[1] + (q * r + e) * math.sin(a), at[2] + h * r) for a in (a0 + da * (u + (v - u) * i / 2) for i in range(3))] for q, h in DOME], slot)
        strip(0, .86, WHITE)
        strip(.86, 1, DARK)
    top = at[2] + 2.2 * r
    c.turn([(.26 * r, 0), (.30 * r, .06 * r), (.16 * r, .12 * r), (.06 * r, .2 * r)], (at[0], at[1], top), WHITE, 16)
    c.turn([(.05 * r, .18 * r), (.13 * r, .27 * r), (.05 * r, .36 * r), (.09 * r, .44 * r), (.03 * r, .52 * r), (.05 * r, .60 * r), (.004, .85 * r)], (at[0], at[1], top), COPPER, 10)


def masjid():
    """The Jami Masjid of 1650 to 1656: court on a hill, three striped domes, two striped minarets. Its front looks to +x (east)."""
    hill = 9.0
    c = Carving()
    def ring(e, z, hx=64., hy=63.5): return [(-hx - e, -hy - e, z), (hx + e, -hy - e, z), (hx + e, hy + e, z), (-hx - e, hy + e, z)]
    c.loft([ring(e, z) for e, z in ((1.5, -.4), (1.1, 1.2), (.7, 1.4), (.1, hill - .9))], AGRA, flat=True)
    c.loft([ring(e, z) for e, z in ((.1, hill - .9), (.4, hill - .7), (.4, hill - .4), (.05, hill - .3), (0, hill))], PALE, caps=(False, False))
    c.loft([ring(-.05, hill - .02), ring(-.5, hill)], FLAG, flat=True, caps=(False, True))
    for side in range(4):                                           # blind arches round the hill
        first, L = len(c.v), (64., 63.5)[side % 2] * 2 - 6
        for i in range(20):
            x = (i + .5) * L / 20 - L / 2
            if abs(x) > (17 if side != 3 else 0):
                c.sheet([[(x + u, y, z) for u, z in ((-2.1, 1.6), (-2.1, 5.0), (-1.4, 6.1), (0, 6.9), (1.4, 6.1), (2.1, 5.0), (2.1, 1.6))] for y in (-.75, -.70)], PALE)
                c.sheet([[(x + u, -.70, z) for u, z in ((-1.7, 1.6), (-1.7, 4.9), (-1.1, 5.8), (0, 6.5), (1.1, 5.8), (1.7, 4.9), (1.7, 1.6))], [(x + u, -.70, 1.6) for u in (-1.7, -1.7, -1.1, 0, 1.1, 1.7, 1.7)]], RED)
        c.move(first, Matrix.Rotation(side * QUARTER, 4, 'Z') @ Matrix.Translation((0, -(63.5, 64.)[side % 2], 0)))
    for x, y, r, wide, n in ((64, 0, QUARTER, 21., 35), (0, 63.5, math.pi, 15., 39), (0, -63.5, 0, 15., 33)):      # three great stairs, narrowing upwards
        for i in range(0, n, 2):
            k = 1 - i / n
            first = len(c.v)
            c.loft([[(-wide + 5 * (1 - k), -15 * k, z), (wide - 5 * (1 - k), -15 * k, z), (wide - 5 * (1 - k), 0, z), (-wide + 5 * (1 - k), 0, z)] for z in (hill * i / n - .3, hill * min(1, (i + 2) / n))], FLAG, caps=(False, True))
            c.move(first, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, 'Z'))
    # the prayer hall: 61 by 27.5 m on a plinth, a tall gate in the middle, five cusped arches on either side
    X, F, H = -34.5, hill + 1.4, hill + 1.4 + 12.2                  # its front, floor and roof
    c.box((-63.5, -31.5, hill - .1), (X + 4, 31.5, F), AGRA, True)
    c.box((-62, -30.5, F), (X - 4.4, 30.5, H + 1.2), RED, True)
    for s in (-1, 1):
        for i in range(5):
            y, first = s * (9.3 + 4.13 * (i + .5)), len(c.v)
            o = Opening(3.05, F + 6.2, 1.55, (-2.065, 2.065, F + 9.3), sill=F, lobes=7, steps=3)
            arch(c, o, 0, -1, 1.1, WHITE, RED, WHITE, 1., line=RED, soffit=LIME, fine=False)
            c.quad((-2.065, 0, F + 9.3), (2.065, 0, F + 9.3), (2.065, 0, H - .4), (-2.065, 0, H - .4), slot=RED)
            c.quad((-1.6, -.03, F + 9.75), (1.6, -.03, F + 9.75), (1.6, -.03, F + 10.95), (-1.6, -.03, F + 10.95), slot=WHITE)
            c.quad((-2.065, 4.3, F), (2.065, 4.3, F), (2.065, 4.3, H), (-2.065, 4.3, H), slot=LIME)
            c.turn([(2.0, 0), (1.9, .9), (1.4, 1.5), (0, 1.8)], (0, 2.6, H - .5), LIME, 8)
            c.move(first, Matrix.Translation((X, y, 0)) @ Matrix.Rotation(QUARTER, 4, 'Z'))
    first = len(c.v)
    c.run([(0, H - .4), (-1.3, H - .75), (-1.35, H - .72), (-1.35, H - .6), (0, H), (0, H + .3), (-.08, H + .35), (-.08, H + .5), (0, H + .55), (0, H + 1.1), (4.5, H + 1.1)], -30.5, 30.5, RED)
    for i in range(38):
        if abs(i - 18.5) > 6:
            c.merlon((i - 18.5) * 1.6, H + 1.05, 1.5, 1.35, 0, .35, WHITE)
    c.box((-9.3, -1.6, F), (-5.6, 4.6, F + 19.6), RED, True)
    c.box((5.6, -1.6, F), (9.3, 4.6, F + 19.6), RED, True)
    c.box((-5.7, .4, F + 14.6), (5.7, 4.6, F + 19.6), RED, True)
    o = Opening(10.2, F + 8.4, 5.6, (-7.4, 7.4, F + 17.0), sill=F)
    arch(c, o, -1.62, -1, 1.4, RED, WHITE, WHITE, 1.8, line=DARK, soffit=LIME, fine=False)
    recess_vault(c, [(-5.1, -.22, 0), (-3.4, 3.0, 0), (3.4, 3.0, 0), (5.1, -.22, 0)], F + 8.4, 5.6, LIME, 8, 8, .06)
    for s in (-1, 1):
        c.quad((s * 5.1, -.22, F), (s * 3.4, 3.0, F), (s * 3.4, 3.0, F + 8.4), (s * 5.1, -.22, F + 8.4), slot=WHITE)
        c.turn([(.62, 0), (.55, 1.), (.55, 18.6), (.8, 18.9), (.8, 19.3), (.5, 19.4), (.45, 21.6), (.7, 21.9), (.62, 22.5), (.3, 23.2), (.03, 24.2)], (s * 9.3, -1.6, F), WHITE, 10)
    arch(c, Opening(4.2, F + 4.6, 2.1, (-3.4, 3.4, F + 8.4), sill=F), 3.0, -1, .6, WHITE, RED, WHITE, 1.2, back=DARK, fine=False)
    c.frame(9.3, F, F + 19.6, 1.9, -1.62, -1, ((0, .0), (0, .1), (.12, .1), (.12, .03), (.2, .03), (.2, .09), (.8, .09), (.8, .03), (.9, .1), (1, 0)), WHITE)
    for i in range(9):
        c.merlon((i - 4) * 2.05, F + 19.55, 1.95, 1.5, -1.5, -1.1, WHITE)
    c.move(first, Matrix.Translation((X, 0, 0)) @ Matrix.Rotation(QUARTER, 4, 'Z'))
    c.quad((-34, -8, hill + .03), (-19, -8, hill + .03), (-19, 8, hill + .03), (-34, 8, hill + .03), slot=FLAG)
    c.loft([[(x, y, z) for x, y in ((2 - e, -7.5 - e), (17 + e, -7.5 - e), (17 + e, 7.5 + e), (2 - e, 7.5 + e))] for e, z in ((1.2, hill), (1.2, hill + .4), (0, hill + .4), (0, hill + .1))], WHITE)
    c.quad((2, -7.5, hill + .2), (17, -7.5, hill + .2), (17, 7.5, hill + .2), (2, 7.5, hill + .2), slot=WATER)       # the pool for washing
    for y, r in ((0, 7.7), (-18.6, 6.2), (18.6, 6.2)):
        c.turn([(r * 1.0, 0), (r * 1.0, r * .34), (r * 1.06, r * .36), (r * 1.06, r * .44), (r * .94, r * .46)], (-49, y, H + 1.0), RED, 32)
        dome(c, (-49, y, H + 1.0 + r * .4), r, 24)
    for s in (-1, 1):                                               # minarets, 40 m above the court
        x, y, R0, R1, z0, z1 = X + 1.2, s * 33.2, 3.1, 2.1, hill, hill + 32.2
        for k in range(12):
            for j, slot in ((0, WHITE), (.5, RED)):
                c.sheet([[(x + r * math.cos(a), y + r * math.sin(a), z) for a in ((k + j) * math.tau / 12, (k + j + .5) * math.tau / 12)] for r, z in ((R0 + .5, z0), (R0 + .5, z0 + 1.6), (R0, z0 + 2.2), (R1, z1))], slot)
        for z in (z0 + 13., z0 + 23.2, z1):
            r = R0 + (R1 - R0) * (z - z0 - 2.2) / (z1 - z0 - 2.2)
            c.turn([(r, -1.1), (r + .3, -.8), (r + .95, -.2), (r + 1.05, 0), (r + 1.05, .9), (r + .9, .9), (r + .9, .1), (r - .3, .1)], (x, y, z), PALE, 24)
        for k in range(8):
            a = k * math.tau / 8
            c.turn([(.2, 0), (.15, .2), (.13, 2.5), (.24, 2.8)], (x + 1.55 * math.cos(a), y + 1.55 * math.sin(a), z1 + .1), WHITE, 6)
        c.turn([(1.4, 2.7), (1.9, 2.7), (2.6, 2.85), (2.6, 2.95), (1.7, 3.2), (1.7, 3.5), (1.85, 3.9), (1.9, 4.4), (1.6, 5.1), (1.0, 5.7), (.3, 6.1), (.1, 6.3), (.22, 6.6), (.05, 6.8), (.02, 7.6)], (x, y, z1 + .1), WHITE, 16)
    for s in (-1, 1):
        for x, y in ((-62, 30.5), ):
            c.turn([(1.3, 0), (1.2, H + 2 - hill), (1.6, H + 2.4 - hill), (1.1, H + 2.8 - hill), (1.1, H + 4.6 - hill), (1.5, H + 4.8 - hill), (1.1, H + 5.6 - hill), (.3, H + 6.8 - hill), (.02, H + 7.8 - hill)], (x, s * y, hill), WHITE, 12)
    return c.done('Jami Masjid')


def masjid_gate():
    """One of its three gates, seen over the stair: a tall arch between canted sides, small domes along the top. The front looks to -y."""
    c, H = Carving(), 15.
    plan = [(-9, 0), (-5.6, -3.4), (5.6, -3.4), (9, 0), (9, 6), (5.6, 9.4), (-5.6, 9.4), (-9, 6)]
    c.loft([[(x, y, z) for x, y in plan[-1:] + plan[:2]] for z in (0, H)], RED, closed=False, flat=True)
    c.loft([[(x, y, z) for x, y in plan[2:6]] for z in (0, H)], RED, closed=False, flat=True)
    c.loft([[(x, y, H - .1) for x, y in plan]], FLAG, caps=(True, False))
    for y, out in ((-3.4, -1), (9.4, 1)):
        o = Opening(6.6, 6.4, 3.7, (-5.6, 5.6, 12.6))
        arch(c, o, y, out, 3.4, line=WHITE, scale=1.5, soffit=LIME, fine=False)
        c.quad((-5.6, y, 12.6), (5.6, y, 12.6), (5.6, y, H), (-5.6, y, H), slot=RED)
        for i in range(6):
            c.merlon((i - 2.5) * 1.8, H - .05, 1.7, 1.2, y - .1 if out < 0 else y - .3, y + .3 if out < 0 else y + .1, WHITE)
    c.quad((-3.3, 3, 0), (3.3, 3, 0), (3.3, 3, 10.5), (-3.3, 3, 10.5), slot=LIME)
    c.quad((-1.6, 2.95, 0), (1.6, 2.95, 0), (1.6, 2.95, 4.6), (-1.6, 2.95, 4.6), slot=DARK)
    for s in (-1, 1):
        for z, top in ((.6, 5.6), (6.6, 11.4)):
            first = len(c.v)
            arch(c, Opening(2.4, z + 2.8, 1.2, (-2.1, 2.1, top), sill=z, lobes=7), 0, -1, .5, line=WHITE, back=LIME, fine=False)
            turned(c, first, s * 7.3, -1.72, s * math.pi / 4)
        c.turn([(.5, 0), (.42, 1), (.42, H), (.7, H + .3), (.45, H + .7), (.42, H + 2.4), (.7, H + 2.7), (.5, H + 3.4), (.02, H + 4.6)], (s * 5.6, -3.4, 0), WHITE, 10)
    for i in range(7):
        c.turn([(.55, 0), (.62, .3), (.55, .7), (.25, 1.05), (.04, 1.2), (.02, 1.6)], ((i - 3) * 1.55, 0, H + 1.3), WHITE, 12)
        c.box(((i - 3) * 1.55 - .6, -.6, H - .1), ((i - 3) * 1.55 + .6, .6, H + 1.3), RED)
    return c.done('gate of the Jami Masjid')


def cloister():
    """Five open bays of the arcades round the court of the Jami Masjid. They open to both sides."""
    c, B, D, H = Carving(), 4.6, 6.4, 5.6
    for i in range(5):
        x = (i - 2) * B
        for y, out in ((0, -1), (D, 1)):
            o = Opening(3.3, 2.7, 1.35, (x - B / 2, x + B / 2, 4.7), x=x, lobes=7)
            c.sheet([o.edge(y), o.ring(y, .2)], RED)
            c.sheet([o.ring(y, .2), o.ring(y + out * .05, .16), o.ring(y + out * .05, .03), o.ring(y), o.ring(y - out * .6)], PALE)
    for y, out in ((0, -1), (D, 1)):
        c.run([(y, 4.7), (y + out * .9, 4.45), (y + out * .95, 4.5), (y + out * .95, 4.58), (y, 4.95), (y, 5.9), (y + out * .06, 5.95), (y + out * .06, 6.1), (y - out * .3, 6.1), (y - out * .3, H)], -2.5 * B, 2.5 * B, RED)
    c.quad((-2.5 * B, .2, H), (2.5 * B, .2, H), (2.5 * B, D - .2, H), (-2.5 * B, D - .2, H), slot=FLAG)
    return c.done('cloister of the Jami Masjid')


# ---------------------------------------------------------------- tents, carts and other things on the squares

def tents():
    """Camp tents of cotton and dyed cloth, with poles, ropes and pegs."""
    out = []
    for kind, (main, second) in enumerate(((CLOTH + 1, CLOTH), (CLOTH, CLOTH + 1), (CLOTH + 4, CLOTH + 1))):
        c, hx, hy, eave, top = Carving(), (3.2, 2.6, 4.2)[kind], (2.4, 2.6, 2.6)[kind], 1.9, (3.9, 4.6, 4.3)[kind]
        ridge = (1.8, .02, 2.6)[kind]
        n, sag = 6, .22
        for s in (-1, 1):                                           # long sides of the roof, in stripes, and the walls below them
            for i in range(n):
                u0, u1 = (-1 + 2 * k / n for k in (i, i + 1))
                grid = [[(u * (hx * t + ridge * (1 - t)), s * hy * t, top + (eave - top) * t - sag * math.sin(math.pi * t)) for u in (u0, u1)] for t in (0, .25, .5, .75, 1)]
                c.sheet(grid, second if i % 2 else main)
            c.sheet([[(-hx, s * hy, eave), (hx, s * hy, eave)], [(-hx, s * (hy + .02), eave - .22), (hx, s * (hy + .02), eave - .22)]], second)
        for s in (-1, 1):
            grid = [[(s * (hx * t + ridge * (1 - t)), u * hy * t, top + (eave - top) * t - sag * math.sin(math.pi * t)) for u in (-1, -.5, 0, .5, 1)] for t in (0, .25, .5, .75, 1)]
            c.sheet(grid, main)
            c.sheet([[(s * hx, -hy, eave), (s * hx, hy, eave)], [(s * (hx + .02), -hy, eave - .22), (s * (hx + .02), hy, eave - .22)]], second)
        for a, d, gap in (((-hx, hy), (hx, hy), 0), ((-hx, -hy), (-hx, hy), 0), ((hx, -hy), (hx, hy), 0), ((-hx, -hy), (-.7, -hy), 0), ((.9, -hy), (hx, -hy), 0)):    # side walls, open in front
            m = max(2, round(math.dist(a, d) / .35))
            pts = [(a[0] + (d[0] - a[0]) * k / m + (.05 * (-1) ** k if a[0] == d[0] else 0), a[1] + (d[1] - a[1]) * k / m + (.05 * (-1) ** k if a[1] == d[1] else 0)) for k in range(m + 1)]
            c.sheet([[(x, y, z) for x, y in pts] for z in (0, eave - .04)], main)
        for x in ((-ridge, ridge) if ridge > .1 else (0,)):
            c.turn([(.05, 0), (.045, top + .25), (.09, top + .3), (.07, top + .42), (.01, top + .5)], (x, 0, 0), WOOD, 6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                c.turn([(.035, 0), (.035, eave)], (sx * hx, sy * hy, 0), WOOD, 5)
                c.tube([(sx * hx, sy * hy, eave), (sx * (hx + 1.5), sy * (hy + 1.5), 0)], .012, PALE, 3)
                c.box((sx * (hx + 1.5) - .03, sy * (hy + 1.5) - .03, -.1), (sx * (hx + 1.5) + .03, sy * (hy + 1.5) + .03, .18), WOOD)
        out.append(c.done(f'tent {kind}'))
    c = Carving()                                                   # a flat canopy on ten poles over a carpet
    for i in range(6):
        u0, u1 = (-3.5 + 7 * k / 6 for k in (i, i + 1))
        c.sheet([[(u, v, 2.9 - .20 * math.sin(math.pi * (v + 2.4) / 4.8) - .12 * math.sin(math.pi * (u + 3.5) / 7)) for u in (u0, u1)] for v in (-2.4, -1.2, 0, 1.2, 2.4)], CLOTH + (i % 2) * 4)
    for (x0, y0), (x1, y1) in zip(((-3.5, -2.4), (3.5, -2.4), (3.5, 2.4), (-3.5, 2.4)), ((3.5, -2.4), (3.5, 2.4), (-3.5, 2.4), (-3.5, -2.4))):
        m = 14
        c.sheet([[(x0 + (x1 - x0) * k / m, y0 + (y1 - y0) * k / m, z - (.16 if k % 2 and z < 2.8 else 0)) for k in range(m + 1)] for z in (2.9, 2.62)], CLOTH + 1)
    for x in (-3.5, 0, 3.5):
        for y in (-2.4, 2.4):
            c.turn([(.045, 0), (.04, 2.95), (.08, 3.0), (.02, 3.18)], (x, y, 0), WOOD, 6)
            c.tube([(x, y, 2.9), (x * 1.2, y + math.copysign(1.5, y), 0)], .012, PALE, 3)
    c.box((-3.0, -2.0, .0), (3.0, 2.0, .03), CLOTH)
    c.box((-1.4, .4, .03), (1.4, 1.8, .20), CLOTH + 4)
    out.append(c.done('canopy'))
    return out


def cart(load):
    """An ox cart, unyoked, resting on its pole. load 0 = bales of cloth, 1 = straw."""
    c, r = Carving(), .78
    for s in (-1, 1):
        y = s * .92
        n = 20
        rim = [[(q * math.cos(k * math.tau / n), y + e, r + q * math.sin(k * math.tau / n)) for q, e in ((r, -.05), (r, .05), (r - .13, .05), (r - .13, -.05))] for k in range(n)]
        c.loft(rim + rim[:1], WOOD)
        c.turn([(0, -.16), (.13, -.16), (.17, 0), (.13, .16), (0, .16)], (0, y, r), WOOD, 10, up=(0, 1, 0))
        for k in range(8):
            a = k * math.tau / 8
            c.tube([(.12 * math.cos(a), y, r + .12 * math.sin(a)), ((r - .1) * math.cos(a), y, r + (r - .1) * math.sin(a))], .04, WOOD)
    c.tube([(0, -1.05, r), (0, 1.05, r)], .055, WOOD, 6)
    first = len(c.v)
    for i in range(6):
        c.box((-1.45, -.68 + i * .23, 1.0), (1.45, -.48 + i * .23, 1.05), WOOD)
    for s in (-1, 1):
        c.tube([(-1.55, s * .70, .98), (1.5, s * .62, .98), (3.6, s * .05, .90)], .055, WOOD)
        for i in range(7):
            c.tube([(-1.4 + i * .46, s * .70, 1.0), (-1.4 + i * .46, s * .82, 1.62)], .025, WOOD)
        c.tube([(-1.5, s * .82, 1.62), (1.45, s * .82, 1.62)], .032, WOOD)
    c.tube([(3.45, -.75, .95), (3.45, .75, .95)], .05, WOOD)
    if load:
        c.loft([[(x * q, y * q2, z) for x, y in ((-1.4, -.7), (0, -.82), (1.4, -.7), (1.5, 0), (1.4, .7), (0, .82), (-1.4, .7), (-1.5, 0))] for q, q2, z in ((.95, .9, 1.05), (1.08, 1.12, 1.6), (.95, 1.05, 2.1), (.6, .7, 2.5), (.15, .2, 2.62))], PALE, caps=(False, True))
    else:
        rng = random.Random(3)
        for x in (-1., -.2, .6):
            for y in (-.32, .32):
                for z in (1.05, 1.45):
                    c.loft([[(x + e * u, y + f * v, zz) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, f, zz in ((.30, .24, z), (.36, .30, z + .1), (.36, .30, z + .28), (.28, .23, z + .38))], rng.choice((CLOTH, CLOTH + 2, CLOTH + 3, CLOTH + 4)), caps=(True, True))
    c.move(first, Matrix.Translation((0, 0, r)) @ Matrix.Rotation(.20, 4, 'Y') @ Matrix.Translation((0, 0, -r)))
    return c.done(f'cart {load}')


def goods(seed):
    """What stands on the platform before a shop: bales, baskets of grain or fruit, jars, a stool."""
    c, rng = Carving(), random.Random(seed)
    x = -1.35
    while x < 1.3:
        kind, y = rng.random(), rng.uniform(-.55, -.25)
        if kind < .4:
            for z in range(rng.randrange(1, 4)):
                c.box((x - .28, y - .2, z * .17), (x + .28 + rng.uniform(-.05, .05), y + .2, z * .17 + .155), CLOTH + rng.randrange(5))
            x += .72
        elif kind < .75:
            c.turn([(.0, .0), (.17, 0), (.25, .22), (.27, .24), (.24, .24), (.10, .34), (.0, .37)], (x, y, 0), PALE if rng.random() < .6 else CLOTH + 1, 12)
            x += .62
        else:
            h = rng.uniform(.8, 1.3)
            c.turn([(0, 0), (.09, 0), (.20, .16), (.21, .26), (.12, .38), (.07, .43), (.11, .48), (.09, .48), (.06, .44)], (x, y, 0), COPPER if rng.random() < .4 else AGRA, 14)
            x += .50 * h
    return c.done(f'shop goods {seed}')


def awning():
    """Cloth stretched from the eaves of a shop to two poles in the street."""
    c = Carving()
    c.sheet([[(u * 1.85, -1.0 - 2.3 * t, 4.62 - 1.75 * t - .20 * math.sin(math.pi * t) - .10 * math.cos(u * QUARTER) * math.sin(math.pi * t)) for u in (-1, -.5, 0, .5, 1)] for t in (0, .25, .5, .75, 1)], CLOTH)
    c.sheet([[(-1.85 + 3.7 * k / 12, -3.31, z - (.13 if k % 2 and z < 2.8 else 0)) for k in range(13)] for z in (2.87, 2.66)], CLOTH + 4)
    for s in (-1, 1):
        c.turn([(.045, -.1), (.04, 3.0), (.01, 3.08)], (s * 1.85, -3.3, 0), WOOD, 6)
        c.tube([(s * 1.85, -3.3, 2.9), (s * 2.1, -4.3, 0)], .012, PALE, 3)
    return c.done('awning')


def arms_rack():
    """Spears and round shields of the gate guard on a teak stand. The front looks to -y."""
    c = Carving()
    for x in (-1.3, 1.3):
        c.box((x - .05, -.05, 0), (x + .05, .05, 1.5), WOOD)
        c.box((x - .06, -.4, 0), (x + .06, .4, .09), WOOD)
    for z in (.55, 1.42):
        c.box((-1.4, -.04, z), (1.4, .04, z + .08), WOOD)
    for i in range(9):
        x = -1.15 + i * .29
        c.tube([(x, -.22, .03), (x + .02, .09, 2.35)], .017, WOOD, 5)
        c.turn([(.016, 0), (.045, .06), (.03, .2), (.002, .36)], (x + .02, .09, 2.35), COPPER, 6)
    for x in (-.8, 0, .8):
        c.turn([(.33, 0), (.32, .02), (.22, .07), (.05, .10), (.05, .13), (0, .14)], (x, -.10, .98), DARK, 20, up=(0, -1, .12))
        for k in range(4):
            c.turn([(.035, 0), (.025, .03), (0, .035)], (x + .15 * math.cos(k * QUARTER + .8), -.18, .98 + .15 * math.sin(k * QUARTER + .8)), COPPER, 8, up=(0, -1, 0))
    return c.done('arms rack')


def well():
    """A round well with a stone kerb, a trough and a draw beam."""
    c = Carving()
    c.turn([(2.0, -.1), (2.0, .18), (1.9, .22), (1.45, .22), (1.45, .78), (1.52, .84), (1.52, .92), (1.45, .96), (1.12, .96), (1.12, -.3)], (0, 0, 0), AGRA, 24)
    c.turn([(1.15, -.25), (0, -.25)], (0, 0, 0), DARK, 24)
    for s in (-1, 1):
        c.box((s * 1.28 - .11, -.11, .9), (s * 1.28 + .11, .11, 3.0), WOOD)
    c.tube([(-1.6, 0, 2.95), (1.6, 0, 2.95)], .075, WOOD, 6)
    c.turn([(.3, -.07), (.3, -.05), (.22, 0), (.3, .05), (.3, .07), (0, .07)], (0, 0, 2.95), WOOD, 14, up=(1, 0, 0))
    c.tube([(0, -.24, 2.95), (0, -.24, .98)], .015, PALE, 3)
    c.loft([[(x, y, z) for x, y in ((2.3 + e, -1.1 + e), (3.2 - e, -1.1 + e), (3.2 - e, 1.1 - e), (2.3 + e, 1.1 - e))] for e, z in ((0, -.1), (0, .62), (.12, .62), (.12, .25))], AGRA)
    c.quad((2.42, -.98, .5), (3.08, -.98, .5), (3.08, .98, .5), (2.42, .98, .5), slot=WATER)
    return c.done('well')


# ---------------------------------------------------------------- laying out the town

def town(b):
    rng = random.Random(1656)
    made = b.meshes
    def put(name, x, y, r=0., z=0., s=1., col='Shops', sure='D', part='Town'):
        return b.put('Outside ' + name, x, y, z, r, s, 'Supposition/Town/' + col if sure == 'D' else 'Town/' + col, part, sure)
    styles = ((1, LIME, PALE, LIME, 7), (2, RED, PALE, LIME, 0), (3, PALE, AGRA, LIME, 7))
    for st in styles:
        made[f'Outside shop row {st[0]}'] = shop_row(*st)
    made['Outside corner house'], made['Outside small mosque'], made['Outside awning'] = corner_house(), small_mosque(), awning()
    for i, new in enumerate((CLOTH + 1, CLOTH + 2, CLOTH + 3)):     # the same awning in other colours
        me = made[f'Outside awning {i + 1}'] = made['Outside awning'].copy()
        me.name = T.PREFIX + f'Outside awning {i + 1}'
        for k, m in enumerate(me.materials):
            if m == T.material(MATS[CLOTH]):
                me.materials[k] = T.material(MATS[new])
    for i in range(4):
        made[f'Outside shop goods {i}'] = goods(i)
    for i, me in enumerate(tents()):
        made[f'Outside tent {i}'] = me
    made['Outside cart 0'], made['Outside cart 1'], made['Outside well'], made['Outside arms rack'] = cart(0), cart(1), well(), arms_rack()
    for i in range(6):
        c, g = Carving(), random.Random(40 + i)
        w, d = (15.5, 14.2, 16.4, 13.4, 15.0, 16.0)[i], (15.0, 16.4, 14.4, 15.6, 13.8, 16.6)[i]
        house(c, g, -w / 2, -d / 2, w, d, True)
        made[f'Outside house {i}'] = c.done(f'house {i}')
    for i, size in enumerate(((52, 44, 3, 3), (52, 44, 4, 3), (52, 44, 3, 3), (108, 92, 6, 6), (108, 92, 7, 6))):
        made[f'Outside quarter {i}'] = quarter(70 + i, *size)
    with b.unit('Outside roof pavilion') as k:
        k.kiosk(k.b, 0, 0, 0, 1.28)
    with b.unit('Outside roof pavilion, lime') as k:
        k.kiosk(k.iv, 0, 0, 0, 1.28)

    # rows of shops. A row is 40.6 m long; r = where its front looks
    busy = lambda x, y: min(math.dist((x, y), v[0][:2]) for v in VIEWS.values()) < 190
    def row(x, y, r, s=1., sure='C'):
        """Front in the middle at x, y."""
        kind = rng.choice((1, 1, 2, 3))
        put(f'shop row {kind}', x, y, r, 0, s, 'Shops', sure)
        way = Vector((math.cos(r), math.sin(r)))
        for i in range(10):
            t = (i - 4.5) * 5 * G * s
            if s == 1 and busy(x, y) and rng.random() < .62:
                put(f'shop goods {rng.randrange(4)}', x + way.x * t, y + way.y * t, r, .81, 1, 'Goods')
            if s == 1 and rng.random() < (.42 if busy(x, y) else .07):
                put(rng.choice(('awning', 'awning 1', 'awning 2', 'awning 3')), x + way.x * t, y + way.y * t, r, 0, 1, 'Goods')
        if rng.random() < .45:
            t = (rng.randrange(1, 9) - 4.5) * 5 * G * s
            put('roof pavilion' + rng.choice(('', ', lime')), x + way.x * t - way.y * 6.2 * s, y + way.y * t + way.x * 6.2 * s, r, 9.02 * s, s, 'Shops')
    L = 50 * G
    def corner(x, y):
        put('corner house', x, y, 0, 0, 1, 'Shops', 'C')
        put('roof pavilion', x, y, 0, 10., 1.6, 'Shops')
    # Chandni Chowk from the royal square to the eight-sided square and on to the west
    for s in (-1, 1):
        r = 0 if s > 0 else math.pi
        x = SQUARE_W - 10.2
        corner(SQUARE_W - 5.1, s * (CHOWK + 5.0))
        i = 0
        while x - L > CHOWK_END - 20:
            if abs(x - L / 2 - POOL) > 62:
                row(x - L / 2, s * CHOWK, r)
            x -= L + (0. if i % 2 else 3.2)
            i += 1
        for a in (QUARTER / 2, QUARTER, 3 * QUARTER / 2):           # round the pool
            row(POOL + 46 * math.cos(a), s * 46 * math.sin(a), s * a - QUARTER, .9)
        # the west side of the royal square
        for j in range(7):
            y = s * (CHOWK + 10.2 + (j + .5) * L + (j // 2) * 3.2)
            if abs(y) < 312:
                row(SQUARE_W, y, QUARTER)
    # the square of Sa'dullah Khan and Faiz Bazaar
    x0, x1, y0, y1 = SOUTH_SQ
    for y in (y0 + L / 2, y0 + L * 1.5 + 18, y0 + L * 2.5 + 18):
        row(x0, y, QUARTER)
    for y in (y0 + L / 2, y0 + L * 1.5):
        row(x1, y, -QUARTER)
    for s in (-1, 1):
        corner(FX + s * (FAIZ + 5.0), y0 - 5.1)
        for j in range(2):
            row(FX + s * (FAIZ + 10.2 + (j + .5) * L), y0, math.pi)
        y, i = y0 - 10.3, 0
        while y - L > FAIZ_END:
            row(FX + s * FAIZ, y - L / 2, -s * QUARTER)
            y -= L + (0. if i % 2 else 3.2)
            i += 1
    a, z = (Vector(p) for p in KHAS)
    way = (z - a).normalized()
    r = math.atan2(way.y, way.x)
    for i in range(10):
        p = a + way * (12 + (i + .5) * (L + 2.8))
        for s in (-1, 1):
            q = p + s * 9 * Vector((-way.y, way.x))
            row(q.x, q.y, r + (0 if s > 0 else math.pi))

    # the Jami Masjid
    here = Matrix.Translation((*MASJID, 0)) @ Matrix.Rotation(TILT, 4, 'Z')
    def mosque(name, me, x, y, z, r, s=1.):
        made['Outside ' + name] = me
        b.add(me, here @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(s, 4), 'Town/Jami Masjid', 'Town', 'B')
    mosque('Jami Masjid', masjid(), 0, 0, 0, 0)
    gate, arcade = masjid_gate(), cloister()
    for x, y, r, s in ((59, 0, QUARTER, 1.18), (0, 57.5, math.pi, 1.), (0, -57.5, 0, 1.)):
        mosque('gate of the Jami Masjid', gate, x, y, 9., r, s)
    for s in (-1, 1):
        for x in (-23.5, 23.5, 46.5):
            mosque('cloister of the Jami Masjid', arcade, x, s * 62.8, 9., 0 if s < 0 else math.pi)
        for y in (24.5, 47.5):
            mosque('cloister of the Jami Masjid', arcade, 63.2, s * y, 9., QUARTER)
        mosque('corner kiosk', made.get('Outside corner kiosk') or b.mesh('Outside corner kiosk'), 60.5, s * 60, 14.6, 0)
    for x, y, r, _clear, s in MOSQUES:
        put('small mosque', x, y, r, 0, s, 'Mosques', 'C')

    # houses: large quarters far away, small ones near, single houses along squares and streets
    singles = [f'house {i}' for i in range(6)]
    for i, slot in ((1, 'Lime'), (2, 'Ochre'), (4, 'Dholpur'), (5, 'Lime')):       # four of the old houses in brick, stone and limewash
        me = b.mesh(f'Haveli {i}').copy()
        me.name = T.PREFIX + f'Outside Haveli {i}'
        me.materials[max(range(len(me.materials)), key=lambda k: sum(p.area for p in me.polygons if p.material_index == k and abs(p.normal.z) < .1))] = T.material(slot)
        made[f'Outside Haveli {i}'] = me
        singles.append(f'Haveli {i}')
    counts = dict.fromkeys(('large', 'small', 'single'), 0)
    X, Y = 114., 97.
    near = lambda x, y: min(math.dist((x, y), v[0][:2]) for v in VIEWS.values())
    for i in range(-19, 5):
        for j in range(-17, 13):
            x, y = (i + .5 * (j % 2)) * X + 9 * math.sin(j * 1.7), j * Y + 9 * math.sin(i * 2.1 + j)
            free, far = open_ground(x, y), math.hypot(x + 60, y + 150)
            if free > 74 and far > 480:
                put(f'quarter {3 + rng.randrange(2)}', x, y, rng.choice((0, math.pi)) + rng.uniform(-.05, .05), col='Houses')
                counts['large'] += 1
                continue
            for u in (-1, 1):
                for v in (-1, 1):
                    p, q = x + u * X / 4, y + v * Y / 4
                    free = open_ground(p, q)
                    if free > 34.5:
                        put(f'quarter {rng.randrange(3)}', p, q, rng.choice((0, math.pi)) + rng.uniform(-.06, .06), col='Houses')
                        counts['small'] += 1
                        if rng.random() < .45:
                            b.tree(p + 27.5, q + 23.5, 0, 'broad', rng.uniform(.75, 1.25), 'Supposition/Town/Trees', 'Town')
                        continue
                    if free == 0 and all(open_ground(p + a, q + c) == 0 for a in (-19, 0, 19) for c in (-16, 0, 16)):
                        continue
                    for a in (-1, 0, 1):
                        for c in (-1, 0, 1):
                            m, n = p + a * 18.6 + rng.uniform(-.6, .6), q + c * 16.6 + rng.uniform(-.6, .6)
                            gap = open_ground(m, n)
                            if gap > 11.2 and rng.random() < (1.05 if near(m, n) < 330 else .55):
                                put(rng.choice(singles), m, n, rng.choice((0, 1, 2, 3)) * QUARTER + rng.uniform(-.04, .04), 0, rng.uniform(.88, .97), 'Houses')
                                counts['single'] += 1
                            elif 11.2 > gap > 4.5 and rng.random() < .6:
                                b.tree(m, n, 0, 'broad', rng.uniform(.5, .95), 'Supposition/Town/Trees', 'Town')
    print('town:', counts)

    # trees: two rows along the canal of Chandni Chowk, and Faiz Bazaar
    x, i = SQUARE_W - 16, 0
    while x > CHOWK_END:
        for s in (-1, 1):
            if abs(x - POOL) > 24 and not (s > 0 and -272 < x < -246):      # one gap, where the camera of picture 21 stands
                b.tree(x + rng.uniform(-.5, .5), s * 6.6, 0, 'broad', rng.uniform(.62, .82), 'Town/Trees of Chandni Chowk', 'Town', 'B')
        x -= 11.5 if x > -520 else 19
    for i in range(24):
        for s in (-1, 1):
            b.tree(FX + s * 6., y0 - 24 - i * 31, 0, 'broad', rng.uniform(.6, .85), 'Town/Trees of Faiz Bazaar', 'Town', 'C')

    # water of the canal and its slab bridges
    water = -.32
    for a, z in ((CHOWK_END, POOL - 13), (POOL + 13, SQUARE_W + 6)):
        b.water('Outside canal', box(a, z, -2 * G, 2 * G), water, 'Town/Canal of Chandni Chowk', 'Town', 'B')
    for x, r in ((POOL, 15.), (SQUARE_W + 10, 5.)):
        b.water('Outside pool', octo(x, 0, r), water, 'Town/Canal of Chandni Chowk', 'Town', 'B')
    c = Carving()
    c.prism([(-2.6, .14), (-2.6, .20), (-1.2, .42), (1.2, .42), (2.6, .20), (2.6, .14), (1.2, .22), (-1.2, .22)], -2., 2., FLAG)
    for s in (-1, 1):
        c.box((s * 1.88 - .12, -2.1, .15), (s * 1.88 + .12, 2.1, .78), AGRA)
    made['Outside slab over the canal'] = c.done('slab over the canal')
    for x in (-205, -330, -470, -610, -745, -1010, -1150, -1290, -1430):
        put('slab over the canal', x, 0, 0, 0, 1, 'Canal', 'D')
    squares(b, put, rng)
    gardens(b, put, rng)
    far_bank(b, put, rng)
    if 'Wall bastion of Salimgarh' in K.units:                      # its shapes come from tc_walls.py
        city_wall(b)


def squares(b, put, rng):
    """Camp and traffic of the two squares and the courts of the outworks. No figures and no animals."""
    camp = [(-96, 44, .1, 0), (-99, 58, 1.7, 2), (-92, 71, .2, 1), (-71, 88, 2.9, 3), (-80, 101, .4, 0), (-60, 104, 3.3, 1), (-98, 110, 1.5, 2), (-49, 118, .1, 3), (-78, 124, 3.0, 0), (-97, 132, 1.6, 1),
            (-95, -40, 1.5, 1), (-99, -62, 1.4, 0), (-75, -84, .3, 3), (-62, -99, 3.0, 2), (-88, -101, 1.2, 0), (-50, -112, .2, 1), (-74, -122, 2.8, 0), (-99, -129, 1.7, 3),
            (72, -470, 1.6, 0), (70, -496, 1.4, 2), (84, -520, .2, 1), (108, -500, 2.9, 3), (131, -512, .1, 0), (76, -578, 1.5, 1), (112, -574, 3.2, 0), (216, -506, .3, 3), (238, -520, 2.8, 0), (254, -544, 1.5, 1),
            (228, -556, .1, 2), (250, -580, 3.1, 0), (205, -580, .2, 1), (150, -585, 3.0, 0)]
    for x, y, r, k in camp:
        put(f'tent {k}', x, y, r, 0, rng.uniform(.95, 1.12), 'Tents')
    for x, y, r, k in ((-88, 22, 1.2, 0), (-102, 30, 2.3, 1), (-66, 79, .3, 0), (-91, -21, 4.4, 1), (-103, -30, 1.0, 0), (-84, -90, 5.4, 1), (92, -452, .8, 0), (97, -478, 2.0, 1), (140, -545, .2, 0), (190, -560, 3.5, 1), (238, -500, 5.0, 0),
                       (-135, 11.2, 0.1, 1), (-171, -11.4, 3.3, 0), (-243, 12.0, .15, 0), (178, -640, 1.4, 1), (152, -700, 4.6, 0)):
        put(f'cart {k}', x, y, r, 0, 1, 'Carts')
    put('well', -70, 74, .4, 0, 1, 'Carts'), put('well', 100, -552, 2., 0, 1, 'Carts')
    for x, y, s in ((-101, 82, 1.1), (-58, 84, .95), (-104, 139, 1.2), (-44, 139, 1.0), (-101, -80, 1.15), (-55, -84, 1.0), (-103, -141, 1.1), (-42, -138, .9), (66, -450, 1.1), (64, -535, 1.2), (128, -494, .9), (262, -495, 1.1), (262, -590, 1.2), (66, -592, 1.1)):
        b.tree(x, y, 0, 'broad', s, 'Supposition/Town/Trees', 'Town')
    # the guard in the outworks
    for x, y, r, k in ((-40.5, -21, QUARTER * .98, 0), (-40.8, -10.5, QUARTER * 1.03, 2), (-12.5, 25.2, math.pi, 1)):
        b.put(f'Outside tent {k}', x, y, 0, r, 1, 'Supposition/Camp of the gate guard', '1a', 'D')
    for x, y, r in ((-45.7, 9.2, QUARTER), (-45.7, 14., QUARTER), (-33, -29.1, math.pi), (-28.2, -29.1, math.pi)):
        b.put('Outside arms rack', x, y, 0, r, 1, 'Supposition/Camp of the gate guard', '1a', 'D')
    b.put('Outside well', -36.5, 24.4, 0, 2.6, 1, 'Supposition/Camp of the gate guard', '1a', 'D')
    b.put('Outside cart 0', -20.5, -26.2, 0, .25, 1, 'Supposition/Camp of the gate guard', '1a', 'D')
    for x, y, r, k in ((151, -444.3, math.pi, 1), (175.5, -444.6, math.pi, 0), (185.6, -436, -QUARTER, 2)):
        b.put(f'Outside tent {k}', x, y, FLOOR_D, r, 1, 'Supposition/Camp of the gate guard', '23a', 'D')
    for x, y, r in ((162., -447.6, 0), (166.6, -447.6, 0), (188.6, -427, -QUARTER)):
        b.put('Outside arms rack', x, y, FLOOR_D, r, 1, 'Supposition/Camp of the gate guard', '23a', 'D')
    b.put('Outside well', 146.5, -416.5, FLOOR_D, .5, 1, 'Supposition/Camp of the gate guard', '23a', 'D')
    b.put('Outside cart 1', 181, -417, FLOOR_D, 2.4, 1, 'Supposition/Camp of the gate guard', '23a', 'D')


def gardens(b, put, rng):
    """The two gardens on the town side of the ditch: raised walks in a cross, sunk plots, a tank with a pavilion, rows of trees."""
    c = Carving()
    with b.unit('Outside garden pavilion') as k:
        k.lat(k.a, 0, 0, -1.1, [(4.2, 0), (4.2, 1.65), (4.0, 1.7), (4.0, 1.85), (0, 1.85)], 8)
        k.box(k.a, 6.9, 0, -1.1, 6.6, 1.6, 1.6)                     # the way over the water
        for s in (-1, 1):
            k.box(k.b, 6.9, s * .74, .5, 6.6, .12, .3)
        k.kiosk(k.b, 0, 0, .75, 3.1)
    for x0, x1, y0, y1 in GARDENS:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ys = [y0 + 4, y0 + 34, y0 + 37, my - 14, my - 9, my + 9, my + 14, y1 - 37, y1 - 34, y1 - 4]
        for s in (-1, 1):
            for ay, by in zip(ys[::2], ys[1::2]):
                ax, bx = sorted((mx + s * (13. if by - ay < 19 else 3.5), mx + s * (x1 - mx - 4)))
                c.loft([[(x, y, z) for x, y in ((ax + e, ay + e), (bx - e, ay + e), (bx - e, by - e), (ax + e, by - e))] for e, z in ((0, .0), (0, .20), (.25, .20), (.25, .06))], FLAG)
                c.quad((ax + .2, ay + .2, .08), (bx - .2, ay + .2, .08), (bx - .2, by - .2, .08), (ax + .2, by - .2, .08), slot=TURF)
                n, m = 3, 3
                for i in range(n):
                    for j in range(m):
                        if rng.random() < .93:
                            b.tree(ax + (i + .5) * (bx - ax) / n + rng.uniform(-.5, .5), ay + (j + .5) * (by - ay) / m + rng.uniform(-.5, .5), .08, 'broad', rng.uniform(.5, .95), 'Supposition/Gardens on the ditch/Trees', 'Town')
        for i in range(12):
            y = y0 + 8 + i * (y1 - y0 - 16) / 11
            if abs(y - my) > 12:
                for s in (-1, 1):
                    b.tree(mx + s * 2.7, y, 0, 'cypress', .8, 'Supposition/Gardens on the ditch/Trees', 'Town')
        b.put('Outside garden pavilion', mx, my, 0, 0, 1, 'Supposition/Gardens on the ditch', 'Town', 'D')
        b.water('Outside garden tank', octo(mx, my, 9.), -.28, 'Supposition/Gardens on the ditch', 'Town', 'D')
    b.meshes['Outside garden plots'] = c.done('garden plots')
    b.put('Outside garden plots', col='Supposition/Gardens on the ditch', part='Town', sure='D')


def city_wall(b):
    """The wall of Shahjahanabad: rubble and brick with round bastions, some 8 m high, and eight of its gates. Outside it fields and groves."""
    from tc_walls import RUBBLE
    rng, up, col = random.Random(1658), 3.2, 'Town/City wall'
    pieces, now = [], [CITY[0]]
    for i, (p, q) in enumerate(zip(CITY, CITY[1:])):
        L, t = math.dist(p, q), unit2(p, q)
        at = lambda s: (p[0] + t[0] * s, p[1] + t[1] * s)
        gate = next((s for k, s in CITY_GATES.values() if k == i), None)
        r = heading(p, q)
        if gate:
            pieces.append(now + [at(gate - 7.6)])
            now = [at(gate + 7.6)]
            b.put('Wall gate of Salimgarh', *at(gate), 0, r + math.pi, 1.3, col, 'Town', 'C')
        now.append(q)
        towers = [s for s in ((gate - 12.6, gate + 12.6) if gate else ()) if 0 <= s <= L]
        n = max(1, round(L / 112))
        towers += [L * k / n for k in range(1 if i else 0, n + 1) if all(abs(L * k / n - s) > 30 for s in towers)]
        for s in towers:
            b.put('Wall bastion of Salimgarh', *at(s), up, rng.uniform(0, 1), 1, col, 'Town', 'C')
        stops = sorted([(s - 4.9, s + 4.9) for s in towers] + ([(gate - 9, gate + 9)] if gate else []) + [(-9, 0), (L, L + 9)])
        lo = 0.
        for a, c in stops:
            n = round((a - lo) / 9)
            for k in range(n):
                s = lo + (k + .5) * (a - lo) / n
                b.add(b.mesh('Wall row of Salimgarh merlons'), Matrix.Translation((*at(s), up)) @ Matrix.Rotation(r + math.pi, 4, 'Z') @ Matrix.Diagonal(((a - lo) / n / 9, 1, 1, 1)), col, 'Town', 'C')
            lo = max(lo, c)
    with b.unit('Outside city wall') as k:
        for path in [*pieces, now]:
            sweep(k, path, [(o, z + up, k.stonegrey if j not in (5, 6, 9, 10) else k.rose) for j, (o, z) in enumerate(RUBBLE)])
    b.put('Outside city wall', col=col, part='Town', sure='C')
    for x, y, r in ((-4670, -1900, 0), (-4245, 1700, 0), (-1050, -605, -QUARTER)):
        b.put('Outside fields', x, y, -FAR, r, 1, 'Supposition/Country outside the wall', 'Town', 'D')
    groves = 0
    while groves < 60:
        x, y = rng.uniform(-3600, 440), rng.uniform(-3000, 2600)
        bank_x = next((a[0] + (y - a[1]) * (c[0] - a[0]) / (c[1] - a[1]) for a, c in zip(BEND, BEND[1:]) if a[1] <= y < c[1]), 440 if y < -1700 else -800)
        if x > bank_x - 90 or inside((x, y), CITY) or min(segment((x, y), a, c) for a, c in zip(CITY, CITY[1:])) < 70:
            continue
        groves += 1
        for _ in range(rng.randrange(6, 16)):
            b.tree(x + rng.gauss(0, 26), y + rng.gauss(0, 26), 0, 'broad', rng.uniform(.9, 1.6), 'Supposition/Country outside the wall/Trees', 'Town')


def far_bank(b, put, rng):
    """The low country across the river: fields, groves and two villages, meant to be seen through the haze."""
    c = Carving()
    for i in range(110):
        x, y = rng.uniform(1190, 2100), rng.uniform(-1500, 1500)
        w, d = rng.uniform(25, 70), rng.uniform(30, 95)
        c.box((x, y, FAR - .5), (x + w, y + d, FAR + .32 + .004 * (i % 9)), (TURF, TURF, FLAG, PALE, SOIL)[i % 5])
    b.meshes['Outside fields'] = c.done('fields')
    b.put('Outside fields', col='Supposition/Far bank', part='River', sure='D')
    for i in range(150):
        row = i // 10
        x, y = max(1170, 1230 + (row * 137) % 620 + rng.gauss(0, 34)), -1080 + row * 160 + rng.gauss(0, 48)
        b.tree(x, y, FAR, 'broad', rng.uniform(1., 1.7), 'Supposition/Far bank/Trees', 'River')
    for x, y, r, k in ((1236, 250, .3, 0), (1262, 300, .5, 1), (1290, -330, -.2, 2), (1330, -300, .1, 0)):
        b.put(f'Outside quarter {k}', x, y, FAR - .2, r, .9, 'Supposition/Far bank', 'River', 'D')
    b.water('Outside river, south', [on_rim(505), on_rim(1135), (1135, -900), (505, -900)], -9.6, 'Supposition/Far bank', 'River', 'C')
    b.water('Outside river, north', [(-515, 1100), (1130, 1100), *((far_shore(y) + 60, y) for y in range(1400, 7800, 400)), on_rim(-4430), *BEND[:0:-1]], -9.6, 'Supposition/Far bank', 'River', 'C')


# ---------------------------------------------------------------- all together

def build(b):
    if PREVIEW:
        tc_reuse.MOVES = {k: tc_reuse.MOVES[k] for k in ('lahori', 'delhi', 'moti', 'rang', 'diwan', 'jahanara')}
        tc_reuse.build(b)
        for name in [n for n in b.cols if n.split('/')[0] in ('River palaces', 'Moti Masjid')]:
            for ob in list(b.cols[name].objects):
                bpy.data.objects.remove(ob)
    before = set(b.root.all_objects)
    cut_outwork(b)
    outworks(b)
    joins(b)
    pedestals(b)
    town(b)
    count(b, before)


def count(b, before):
    """What this package costs."""
    mine = [o for o in b.root.all_objects if o not in before]
    shapes = {o.data for o in mine if o.type == 'MESH'}
    print(f'OUTSIDE: {len(mine)} objects, {len(shapes)} shapes, {sum(len(d.vertices) for d in shapes)} vertices stored')
    for d in sorted(shapes, key=lambda d: -len(d.vertices))[:14]:
        print('   ', d.name, len(d.vertices))


VIEWS = {
    'lahori_nw': ((-92, 74, 1.6), (-34, 12, 7.5), 28),
    'lahori_court': ((-44, 22, 1.6), (-14, -4, 9), 20),
    'hall': ((8.2, 1.6, 1.62), (14.6, -1.6, 4.3), 15),
    'hall_side': ((12.9, 4.6, 1.62), (12.7, -5, 3.9), 17),
    'delhi_sw': ((104, -492, 1.6), (158, -430, 8), 28),
    'delhi_court': ((152, -433, 1.3), (165, -400, 7), 22),
    'delhi_street': ((158, -352, .6), (165.5, -390, 6), 24),
    'bridge': ((-33, 66, 1.7), (-24.5, 36, 6), 24),
    'chandni_chowk': ((-262, 3.3, 1.65), (-60, -.5, 9), 32),
    'royal_square': ((-104, 60, 1.65), (-60, 0, 9), 24),
    'town': ((-70, -250, 78), (-480, -604, 6), 30),
    'overview': ((210, -760, 230), (-160, -120, 0), 26),
}
