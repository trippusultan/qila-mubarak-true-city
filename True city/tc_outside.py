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
from tc_ground import zone

Stone, around, kangura, rect = (P3[n] for n in 'Stone around kangura rect'.split())
MATS = ('Dholpur', 'Agra', 'Ochre', 'Makrana', 'Lime', 'Slate', 'Teak', 'Rose quartzite', 'Flagstone', 'Gilt copper', 'Vines')
RED, AGRA, PALE, WHITE, LIME, DARK, WOOD, ROSE, FLAG, COPPER, VINES = range(len(MATS))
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
    b.meshes['Outside stair to the walk'] = stair()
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
                c.quad((q * .72, 0, 0), (q * h, 0, 0), (q * h, 0, .42), (q * .72, 0, .42), slot=AGRA)
            for i in range(7):                                      # stair to the rooms above
                c.box((-.72, -.16 + i * .30, 0), (.72, 2.6, .21 * (i + 1)), FLAG)
            o = Opening(1.22, 2.30, .80, (-h, h, 3.62), sill=.42, lobes=7)
            arch(c, o, 0, -1, .34, LIME, PALE, PALE, .8, line=AGRA)
            c.sheet([o.ring(.34), o.ring(2.6)], LIME, True)
            cover(c, o, 2.6, DARK)
            c.run([(0, 3.62), (-.05, 3.64), (-.08, 3.71), (-.08, 3.80), (-.03, 3.86), (0, 3.88)], -h, h, PALE)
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

def ring(x0, x1, y0, y1, r, corners):
    """A rectangle grown by r on all sides, with round corners where corners says so (order: SW, SE, NE, NW)."""
    out = []
    for i, (x, y, on) in enumerate(((x0, y0, corners[0]), (x1, y0, corners[1]), (x1, y1, corners[2]), (x0, y1, corners[3]))):
        a = math.pi + i * QUARTER
        out += [(x + r * math.cos(a + k * QUARTER / 8), y + r * math.sin(a + k * QUARTER / 8)) for k in range(9)] if on else [(x, y)]
    return out


def box(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


LX0, LX1, LY0, LY1 = extent(PART['1a']['shape'])
DX0, DX1, DY0, DY1 = extent(PART['23a']['shape'])
FLOOR_D = PART['23a']['floor']
ZONES = [
    zone('Lahori outwork, court', box(LX0 + 1, -1.0, LY0 + 1, LY1 - 1), PART['1a']['floor'], 'Flagstone', rank=3, part='1a', sure='A'),
    zone('Delhi outwork, court', box(DX0 + 1, DX1 - 1, DY0 + 1, -403.0), FLOOR_D, 'Flagstone', rank=3, part='23a', sure='A'),
]
if PREVIEW:                                                         # the ditch belongs to tc_walls.py; a plain one to look at this module alone
    ZONES += [zone('Ditch W', [(-3.4, LY0 - DITCH), *ring(LX0, LX1, LY0, LY1, DITCH, (1, 0, 0, 0))[:9], *ring(LX0, LX1, LY0, LY1, DITCH, (0, 0, 0, 1))[3:], (-3.4, LY1 + DITCH)], BED, 'Alluvial silt', 'Delhi quartzite'),
              zone('Ditch S', [*ring(DX0, DX1, DY0, DY1, DITCH, (1, 1, 0, 0))[:18], (DX1 + DITCH, -405.2), (DX0 - DITCH, -405.2)], BED, 'Alluvial silt', 'Delhi quartzite')]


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
