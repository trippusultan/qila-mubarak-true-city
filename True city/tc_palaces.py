"""tc_palaces.py : the emperor's own rooms, the bath, and the marble terrace on which all river palaces stand, about 1670.

  8   Khas Mahal: Tasbih Khana (three rooms towards the hall of private audience), Khwabgah (sleeping suite), Baithak or Tosh Khana (the
      long south room), the Stream of Paradise through all of them under the pierced screen with the Scales of Justice, and the
      Musamman Burj, an open eight-sided tower over the river under a ribbed dome of gilded copper
  10  Hammam: dressing room on the river, middle room with its basin, hot room with the furnace behind it, porch and side rooms
  the terrace from y -141 to 135: marble paving, solid marble balustrades, the red screens that close the court between the Rang Mahal
      and the Khas Mahal, the low white ranges towards Jahanara's palace, stairs down to the courts

Outlines, floors and tops come from city_data.py. Rooms, doors and columns follow the drawn plans of the Archaeological Survey
(inventory of 2002), kept here as distances from the outer walls, good to about 0.2 m. What fills the walls, floors and ceilings between them
is improvised from the rooms that still stand at Delhi and Agra, and is tagged as supposition.

Walls are drawn in their own axes: x runs to the right as one faces the wall, y goes into the wall, z = 0 is the floor.
"""
import random

import bmesh
import bpy
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

import tc_reuse
from tc_base import C, G, K, P3, PART, Matrix, Vector, extent, material, math
from tc_ground import zone

rect, pi, tau, cos, sin = C.rect, math.pi, math.tau, math.cos, math.sin

# ---------------------------------------------------------------- the plan

KX0, KX1, KY0, KY1 = extent(PART['8']['shape'])
KF, KTOP = PART['8']['floor'], PART['8']['top']
HX0, HX1, HY0, HY1 = extent(PART['10']['shape'])
HF, HTOP = PART['10']['floor'], PART['10']['top']
HA, HB, HC = PART['10']['shape'][1][1], PART['10']['shape'][2][0], PART['10']['shape'][3][1]     # the steps of the L-shaped outline
HD = PART['10']['shape'][4][0]
BX, BY, BW = next(t[:3] for t in C.TOWERS if KY0 < t[1] < KY1 and t[0] > KX1)
SX = PART['22b']['shape'][0][0]                                     # the line of the stream
SW = 2 * G                                                          # half its width
WET = PART['22b']['floor']                                          # its water
WEST, EDGE = extent(PART['16']['shape'])[0], KX1 - .6
TZ = .15                                                            # the terrace between the palaces
CX = (KX0 + KX1) / 2


def kx(d): return KX1 - d                                           # distances from the river face and from the north front
def ky(d): return KY1 - d


E0, W1 = kx(1.3), KX0 + 1.3                                         # inner faces of the outer walls
CW0, CW1 = 5.35, 6.15                                               # the two cross walls, from the outer walls
N0, N1 = ky(1.6), ky(.7)                                            # north wall
S0, S1 = ky(6.8), ky(5.6)                                           # the thick wall with the Scales of Justice
T0, T1 = ky(13.3), ky(12.2)                                         # wall between the Khwabgah and the Baithak
F0, F1 = KY0 + .12, KY0 + .77                                       # the south arcade
IW = 1.46                                                           # half the channel inside the rooms, with a kerb on both sides
CEIL, HIGH, ROOF = 4.95, 5.35, 5.72                                 # ceilings, wall tops and roof over the floor

NEXT = [extent(PART[c]['shape'])[2:] for c in ('12', '7', '8', '9', '10')]
GAPS = [(a[1], c[0]) for a, c in zip(NEXT, NEXT[1:])]               # open terrace between the palaces, from south to north
SOUTH, MARBLE_COURT, AUDIENCE, BATH_GAP = GAPS

NAMES = ['Makrana', 'Lime', 'Vines', 'Lacunar', 'Jade', 'Lapis', 'Carnelian', 'Gilding', 'Gilt copper', 'Agra', 'Dholpur', 'Ochre', 'Flagstone', 'Paving', 'Chased silver', 'Slate']
W, LIME, VINE, STAR, JADE, LAPIS, RED, GOLD, COPPER, AGRA, PINK, OCHRE, FLAG, PAVING, SILVER, DARK = range(len(NAMES))
GLASS = {'ruby': (.62, .02, .015), 'amber': (.90, .42, .03), 'green': (.03, .38, .10), 'blue': (.03, .10, .62), 'clear': (.86, .88, .80)}
for _n, _c in GLASS.items():
    K.mat('Palace glass ' + _n, bytes(int(255 * v) for v in _c).hex(), -1, 1, .1)

# ---------------------------------------------------------------- the ground

BASIN = [(SX - 1.7, KY0 + .85), (SX + 1.7, KY0 + .85), (SX + 2.45, KY0 + 1.6), (SX + 2.45, T0 - .85), (SX + 1.7, T0 - .1), (SX - 1.7, T0 - .1), (SX - 2.45, T0 - .85), (SX - 2.45, KY0 + 1.6)]
OUT = 1.2                                                           # half the outlet under the middle arch of the south front


def grown(ring, d): return P3['inset'](ring, -d)


# the bath: rooms as (west, east, south, north), from the west face and from the north face
def bath_room(w, e, n, s): return HX0 + w, HX0 + e, HY1 - s, HY1 - n


ROOMS = {
    'furnace': bath_room(1.2, 3.7, 1.3, 13.8), 'hot': bath_room(6.3, 13.5, 6.2, 13.5), 'hot bath': bath_room(5.6, 14.2, 1.3, 5.2),
    'passage': bath_room(14.9, 16.4, 1.1, 13.8), 'middle': bath_room(17.8, 25.7, 6.0, 13.9), 'middle bath': bath_room(18.1, 25.2, 1.5, 4.7),
    'stream': bath_room(27.4, 30.4, 1.6, 14.3), 'river': bath_room(31.5, 39.2, 5.7, 14.3), 'river bath': bath_room(31.6, 38.8, 1.3, 4.9),
    'entrance': bath_room(14.45, 18.3, 15.75, 18.75), 'west': bath_room(19.6, 23.7, 15.7, 19.5), 'porch': bath_room(24.4, 33.5, 15.7, 19.75), 'east': bath_room(34.4, 38.6, 15.7, 19.5)}
ROUND = ('hot bath', 'middle bath', 'river bath')                   # rooms with rounded ends
CHANNEL = .8                                                        # half the stream inside the bath


def centre(name):
    x0, x1, y0, y1 = ROOMS[name]
    return (x0 + x1) / 2, (y0 + y1) / 2


def square(c, a, d=None):
    d = d or a
    return rect(c[0] - a, c[0] + a, c[1] - d, c[1] + d)


def terrace_zones():
    out, d = [], 1.65
    for (y0, y1), n in zip(GAPS + [(HY1, HY1 + .3)], 'abcde'):
        for side, x0, x1, rank in (('west', WEST, SX - d, 3), ('stream', SX - d, SX + d, 2), ('east', SX + d, EDGE, 3)):
            out.append(zone(f'Palace terrace {n} {side}', rect(x0, x1, y0, y1), TZ, 'Paving', 'Agra', rank, 'Terrace', 'A'))
            if rank == 3 and y1 - y0 > 5:                           # a long field of plain marble in a line of red, one gaz from the edges
                a, c = (x0 + G, x1 - 1.4) if side == 'west' else (x0 + 1.4, x1 - G)
                for q, mat in ((0, 'Dholpur'), (.14, 'Makrana'), (.62, 'Dholpur'), (.76, 'Paving')):
                    out.append(zone(f'Palace terrace {n} {side} band {q}', rect(a + q, c - q, y0 + G + q, y1 - G - q), TZ, mat, 'Agra', 3.1 + q / 10, 'Terrace', 'D'))
    return out


STAIRS = [(AUDIENCE, .5, 3 * G), (BATH_GAP, .5, 2 * G), (SOUTH, .24, 3 * G), (SOUTH, .76, 3 * G)]    # gap, place along it, half width
STEP, GO, LOWER = 6, .36, -1.0


def stair_zones():
    out = []
    for i, ((y0, y1), t, half) in enumerate(STAIRS):
        y = y0 + (y1 - y0) * t
        for k in range(STEP):
            out.append(zone(f'Palace stair {i} step {k}', rect(WEST, WEST + (STEP - k) * GO, y - half, y + half), TZ - (k + 1) * (TZ - LOWER) / (STEP + 1), 'Dholpur', 'Agra', 3.3 + k / 20, 'Terrace', 'D'))
    return out


def bath_zones():
    out = [zone('Palace Hammam floor', PART['10']['shape'], HF, 'Makrana', 'Agra', 3, '10', 'A')]
    m, h, r, b = (centre(n) for n in ('middle', 'hot', 'river', 'river bath'))
    x0, x1, y0, y1 = ROOMS['stream']
    pools = [('Palace stream in the bath', rect(SX - CHANNEL, SX + CHANNEL, y0 - .1, HY1), .45), ('Palace porch basin', rect(SX - 1.6, SX + 1.6, HY0, ROOMS['porch'][3] - .6), .4),
             ('Palace hot room basin', square(h, .85), .5), ('Palace plunge bath', square(centre('hot bath'), 1.55, 1.3), .9), ('Palace small basin', square(centre('middle bath'), .7, .5), .4),
             ('Palace river room basin', square(r, .65, 1.05), .4), ('Palace deep basin', square(b, .85), 1.0)]
    for name, ring, deep in pools:
        out.append(zone(name + ' kerb', grown(ring, .16), HF + (0 if 'stream' in name or 'porch' in name else .06), 'Makrana', 'Makrana', 4.8, '10', 'B'))
        out.append(zone(name, ring, HF - deep, 'Makrana', 'Makrana', 5, '10', 'B'))
    for i, a in enumerate((2.15, 1.8)):                             # the stepped platform round the middle basin
        out.append(zone(f'Palace middle platform {i}', square(m, a), HF + .11 * (i + 1), 'Makrana', 'Makrana', 4 + i / 10, '10', 'A'))
    return out


ZONES = [
    *terrace_zones(), *stair_zones(), *bath_zones(),
    zone('Palace Khas Mahal floor', PART['8']['shape'], KF, 'Makrana', 'Makrana', 3, '8', 'A'),
    zone('Palace channel kerb', rect(SX - SW, SX + SW, T0 - .3, KY1), KF, 'Makrana', 'Makrana', 3.9, '8', 'A'),
    zone('Palace channel', rect(SX - IW, SX + IW, T0 - .3, KY1), -.30, 'Paving', 'Makrana', 4, '8', 'A'),
    zone('Palace outlet', rect(SX - OUT, SX + OUT, KY0, KY0 + 1.2), -.30, 'Paving', 'Makrana', 4, '8', 'A'),
    zone('Palace basin kerb', grown(BASIN, .17), KF + .05, 'Makrana', 'Makrana', 4.4, '8', 'A'),
    zone('Palace basin', BASIN, -.40, 'Paving', 'Makrana', 5, '8', 'A'),
]


# ---------------------------------------------------------------- cutting stone

def stone(): return P3['Stone'](*(material(n) for n in NAMES))
def frame(p, q, z=0.): return Matrix.Translation((p[0], p[1], z)) @ Matrix.Rotation(math.atan2(q[1] - p[1], q[0] - p[0]), 4, 'Z')


def leave(st, b, name, origin, col, part, sure='A', white=False, angle=34.):
    """Finish a stone drawn in world coordinates: move it to its own origin, make the mesh, place it. white = its lime mouldings stay white."""
    st.move(0, Matrix.Translation([-c for c in origin]))
    if white:
        st.carved = [0. if s == LIME else c for s, c in zip(st.slot, st.carved)]
    return b.add(st.mesh('Palace ' + name, angle=angle), Matrix.Translation(origin), col, part, sure)


def arch_of(half, rise, x, z, box, s=1.):
    """The nine-foil arch of the phase 3 kit with half its rays: enough for spans under 4 m."""
    a = P3['Arch'](half, rise, x, z, box, [d * s for d, _g in P3['FRAME']])
    odd = {round(pi * k / 128, 5) for k in range(1, 128, 2)}
    a.turns = [t for t in a.turns if t not in odd]
    return a


def arch_side(st, a, y, out, slot, band, back=None, s=1.):
    """One face of an arch: a gilt or plain band along the cusps, a sunk spandrel, a stepped frame. s = size of the mouldings."""
    FR = P3['FRAME']

    def deep(d): return y + out * d * s
    st.loft([a.lobed(deep(g), d * s) for d, g in ((0., -.020), (.006, .010), (.018, .018), (.080, .018), (.092, .010), (.097, -.026))], band, False)
    st.loft([a.lobed(deep(-.026), .097 * s), a.square(deep(FR[0][1]), FR[0][0] * s)], slot, False)
    st.loft([a.square(deep(g), d * s) for d, g in FR], slot, False)
    if back is not None:
        st.loft([a.lobed(deep(-.020)), a.lobed(back)], slot, False)


def cusped(st, x, half, spring, rise, wide, top, y0, y1, slot=W, band=LIME, s=1.):
    """An arch through a wall, seen from both sides. wide = half the width of its frame."""
    a = arch_of(half, rise, x, spring, (x - wide, spring, x + wide, top), s)
    arch_side(st, a, y0, -1, slot, band, (y0 + y1) / 2, s)
    arch_side(st, a, y1, 1, slot, band, (y0 + y1) / 2, s)
    return a


def crown(spring, rise, s=1.): return spring + rise * 1.06 + .26 * s


def impost(st, x0, x1, y0, y1, z, slot=W, h=.11, out=.045):
    rings = [((-.0, -.02)), (out * .4, 0), (out, .03), (out, h - .02), (out * .7, h), (-.02, h)]
    st.loft([[(x0 - o, y0 - o, z - h + e), (x1 + o, y0 - o, z - h + e), (x1 + o, y1 + o, z - h + e), (x0 - o, y1 + o, z - h + e)] for o, e in rings], slot, caps=(True, True))


def surround(st, a, c, z0, z1, y, out, w=.16, slot=W, line=LIME):
    """A moulded frame round a door or window: open below for a door (z0 = 0)."""
    def ring(d, h):
        u = [(a - d, z0), (a - d, z1 + d), (c + d, z1 + d), (c + d, z0)] if z0 <= 0 else [(a - d, z0 - d), (a - d, z1 + d), (c + d, z1 + d), (c + d, z0 - d)]
        return [(x, y + out * h, z) for x, z in u]
    for part, m in ((((0, -.02), (0, .030), (.30, .030), (.36, .012)), slot), (((.36, .012), (.44, .020), (.56, .020), (.64, .012)), line), (((.64, .012), (.70, .042), (.94, .042), (1., -.01)), slot)):
        st.loft([ring(d * w, h) for d, h in part], m, closed=z0 > 0)


def hole(a, c, kind='door', sill=0., head=2.25, rise=0., margin=.3, s=1.):
    """An opening in a wall between two world coordinates along it. For an arch, head is the springing line."""
    return dict(a=a, c=c, kind=kind, sill=sill, head=head, rise=rise, margin=margin, s=s)


def top_of(h): return crown(h['head'], h['rise'], h['s']) if h['kind'] == 'arch' else h['head']


def along(p, q):
    """World coordinate along a wall that runs with an axis -> metres from its left end."""
    i = 0 if abs(q[0] - p[0]) > abs(q[1] - p[1]) else 1
    return lambda v: (v - p[i]) / (q[i] - p[i]) * math.dist(p, q)


def wall(st, p, q, t, z, H, holes=(), slot=W, band=LIME, flat=True, trim=True, foot=0.):
    """A wall from p to q, its face on the right-hand side of that way (y = 0) and its body t metres deep, with openings through it."""
    first, L, u, cur = len(st.v), math.dist(p, q), along(p, q), 0.
    for h in sorted(holes, key=lambda h: min(u(h['a']), u(h['c']))):
        a, c = sorted((u(h['a']), u(h['c'])))
        m = h['margin'] if h['kind'] == 'arch' else 0.
        if a - m > cur + 1e-3:
            st.box((cur, 0, foot), (a - m, t, H), slot, flat)
        cur = c + m
        if h['kind'] == 'arch':
            top = min(H, top_of(h))
            for x0, x1 in ((a - m, a), (c, c + m)):
                st.box((x0, 0, foot), (x1, t, h['head']), slot, flat)
            cusped(st, (a + c) / 2, (c - a) / 2, h['head'], h['rise'], (c - a) / 2 + m, top, 0, t, slot, band, h['s'])
            for x0, x1 in ((a - m * .8, a + .03), (c - .03, c + m * .8)):
                impost(st, x0, x1, 0, t, h['head'], slot)
            if H - top > .01:
                st.box((a - m, 0, top), (c + m, t, H), slot, flat)
        else:
            st.box((a, 0, h['head']), (c, t, H), slot, flat)
            if trim:
                for y, o in ((0, -1), (t, 1)):
                    surround(st, a, c, h['sill'], h['head'], y, o, .16, slot, band)
        if h['sill'] > 0:
            st.box((a, 0, foot), (c, t, h['sill']), slot, flat)
    if L - cur > 1e-3:
        st.box((cur, 0, foot), (L, t, H), slot, flat)
    st.move(first, frame(p, q, z))


def block(st, x0, x1, y0, y1, z, H, holes=(), slot=W, **more):
    """A straight wall from its footprint; the openings run through its short side."""
    if x1 - x0 >= y1 - y0:
        wall(st, (x0, y0), (x1, y0), y1 - y0, z, H, holes, slot, **more)
    else:
        wall(st, (x1, y0), (x1, y1), x1 - x0, z, H, holes, slot, **more)


def sweep(st, ring, prof, slot=W, closed=True, flat=False):
    """A moulding round an outline. prof = [(outwards, height)]."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) < 0:
        ring = ring[::-1]
    st.loft([[(x, y, z) for x, y in grown(ring, o)] for o, z in prof], slot, closed, flat)


def plate(st, outline, holes, z0, z1, slot=W, flat=True):
    """A slab with holes."""
    rings = [outline, *holes]
    pts = [p for r in rings for p in r]
    tris = tessellate_polygon([[Vector((x, y, 0)) for x, y in r] for r in rings])
    for z in (z0, z1):
        n = len(st.v)
        st.v += [(x, y, z) for x, y in pts]
        for t in tris:
            st.face(tuple(n + i for i in t), slot, flat)
    for r in rings:
        st.loft([[(x, y, z) for x, y in r] for z in (z0, z1)], slot, True, flat)


def run(st, m, x0, x1, section, slot=W, flat=False):
    """A moulding along a wall face. section = (out of the wall, height)."""
    first = len(st.v)
    st.prism([(-o, z) for o, z in section], x0, x1, slot, flat)
    st.move(first, m)


def lathe(st, prof, x, y, z, slot, n=24, lobes=0, deep=0., flat=False):
    """A turned shape; with lobes its section is scalloped like petals."""
    st.loft([[(x + r * (1 - deep * abs(sin(lobes * a / 2))) * cos(a), y + r * (1 - deep * abs(sin(lobes * a / 2))) * sin(a), z + h) for a in (tau * (k + .5) / n for k in range(n))] for r, h in prof], slot, True, flat)


# ---------------------------------------------------------------- inlay: flowers in coloured stone

def petal(k, m, x, z, a, L, w, y, lift=.004):
    """A pointed petal or leaf from (x, z) in direction a (0 = up), folded along the middle."""
    c, s = cos(a), sin(a)

    def at(u, v, d): return x + u * s + v * c, y - d, z + u * c - v * s
    side = [(0, 0), (.28, .36), (.60, .50), (.85, .30), (1, 0)]
    for g in (-1, 1):
        for (u, v), (U, V) in zip(side, side[1:]):
            k.face(m, at(u * L, 0, lift * (1 - u)), at(u * L, g * v * w, 0), at(U * L, g * V * w, 0), at(U * L, 0, lift * (1 - U)))


def ribbon(k, m, pts, w0, w1, y):
    old = None
    for i, (x, z) in enumerate(pts):
        (a, b), (c, d) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        n = math.hypot(c - a, d - b) or 1.
        w = (w0 + (w1 - w0) * i / (len(pts) - 1)) / 2
        row = [(x - (d - b) / n * w, y, z + (c - a) / n * w), (x + (d - b) / n * w, y, z - (c - a) / n * w)]
        if old:
            k.face(m, old[0], old[1], row[1], row[0])
        old = row


def blossom(k, kind, x, z, s, a, y, m1, m2):
    if kind == 0:                                                   # iris: three petals up, two that fall
        for d, L in ((-.62, .8), (.62, .8), (0, 1.)):
            petal(k, m1, x, z, a + d, s * L, s * .5, y - (.002 if d else .004))
        for d in (-1.75, 1.75):
            petal(k, m2, x, z, a + d, s * .72, s * .4, y - .001)
    elif kind == 1:                                                 # poppy: a broad cup
        for d in (-1.15, 1.15, -.58, .58, 0):
            petal(k, m1, x, z, a + d, s * .95, s * .78, y - .001 - .001 * (d == 0))
        for d in (-.5, 0, .5):
            petal(k, m2, x, z, a + d, s * .42, s * .18, y - .005)
    elif kind == 2:                                                 # tulip
        for d, m in ((-.32, m2), (.32, m2), (0, m1)):
            petal(k, m, x, z, a + d, s * 1.15, s * .52, y - (.004 if d == 0 else .002))
    else:                                                           # rose seen from above
        for i in range(8):
            petal(k, m1, x, z, a + i * pi / 4, s * .72, s * .46, y - .001)
        for i in range(8):
            petal(k, m2, x, z, a + (i + .5) * pi / 4, s * .42, s * .24, y - .004)
    k.oval(k.g, x, y - .005, z, s * .10, .008, s * .10, 6)


PLANTS = [('ruby', 'la', 0), ('la', 'pearl', 0), ('ruby', 'stone2', 1), ('stone1', 'ruby', 2), ('stone2', 'la', 3), ('pearl', 'ruby', 3)]


def plant(k, x, z, h, sort, y, pairs=2, tuft=True, spread=1.):
    """A flowering plant as on the dadoes of the Taj: one straight stem, side stems in pairs, long leaves at the foot."""
    m1, m2, kind = PLANTS[sort % len(PLANTS)]
    m1, m2, green = getattr(k, m1), getattr(k, m2), (k.ja, k.olive)
    sway = .03 * h * (1 if sort % 2 else -1)
    stems = [([(x + sway * sin(t * 4.), z + h * .84 * t) for t in (i / 7 for i in range(8))], 0., .19)]
    for j in range(pairs):
        for s in (-1, 1):
            reach, up = spread * h * (.30 - .07 * j), h * (.46 + .22 * j)
            root = h * (.06 + .20 * j)
            pts = [(x + s * reach * (1 - (1 - t) ** 1.9), z + root + (up - root) * t ** 1.35) for t in (i / 6 for i in range(7))]
            stems.append((pts, s * (.75 - .2 * j), .145 - .015 * j))
    for n, (pts, lean, size) in enumerate(stems):
        ribbon(k, green[0], pts, .011 * h, .006 * h, y - .001)
        for i in range(1, len(pts) - 1):
            (a, b), (c, d) = pts[i], pts[i + 1]
            way = math.atan2(c - a, d - b)
            side = 1 if (i + n) % 2 else -1
            petal(k, green[(i + n) % 2], a, b, way + side * .75, h * .115, h * .042, y - .0015)
        blossom(k, kind if n % 5 < 3 else (kind + 1) % 4, *pts[-1], h * size * (1 if n == 0 else spread ** .5), lean, y - .003, m1, m2)
    if tuft:
        for d in (-1.15, -.72, -.30, .30, .72, 1.15):
            petal(k, green[1 if abs(d) < .8 else 0], x, z, d * (.5 + .5 * spread), h * (.30 - .06 * abs(d)) * (.4 + .6 * spread), h * .05, y - .002)


def inlay_frame(k, z, w, h, m, t=.012, y=-.031): k.frame(m, 0, y, z, w, h, t, .005)


def panels(b):
    """Dado slabs, blind niches with vases, over-doors, friezes. One stone each, placed many times."""
    for tag, w, sorts in (('wide', 1.0, (0, 2, 3, 4)), ('slim', .6, (1, 5))):
        for i, sort in enumerate(sorts):
            with b.unit(f'Palace dado {tag} {i}') as k:             # 1.42 high
                k.box(k.w, 0, -.005, 0, w, .05, 1.42)
                k.frame(k.w, 0, -.036, 0, w, 1.42, .055, .03)
                k.frame(k.iv, 0, -.034, .062, w - .124, 1.296, .014, .014)
                inlay_frame(k, .10, w - .2, 1.22, k.ja)
                inlay_frame(k, .118, w - .236, 1.184, k.ruby if i % 2 else k.la, .006)
                plant(k, 0, .17, 1.02 if tag == 'wide' else .98, sort, -.031, 2 if tag == 'wide' else 1, True, .80 if tag == 'wide' else .34)
        # a blind niche, 2.05 high, and what stands in it
        half, rise, spring, wide = w * .5 - .15, .34 if w > .9 else .22, 1.42, w * .5
        st = stone()
        a = arch_of(half, rise, 0, spring, (-wide, spring, wide, spring + rise + .20), .4)
        arch_side(st, a, -.05, -1, W, LIME, 0., .4)
        for s in (-1, 1):
            x0, x1 = sorted((s * half, s * wide))
            st.box((x0, -.05, 0), (x1, 0, spring))
            P3['panel'](st, x0 + .02, .12, x1 - .02, spring - .08, -.05, -1, W, .02, .010)
            impost(st, x0 + .01, x1 - .01, -.05, .02, spring, W, .05, .015)
        st.box((-wide, -.055, -.02), (wide, .0, .07))
        st.box((-wide, -.05, spring + rise + .20), (wide, 0, spring + rise + .23))
        b.meshes[f'Palace niche {tag}'] = st.mesh(f'Palace niche {tag}')
        for i, sort in enumerate(sorts):
            with b.unit(f'Palace vase {tag} {i}') as k:
                s = half / .36
                prof = [(.05, .10), (.075, .12), (.035, .17), (.06, .21), (.115, .30), (.125, .37), (.085, .45), (.05, .49), (.05, .53), (.085, .56)]
                for j, ((r, z0), (R1, z1)) in enumerate(zip(prof, prof[1:])):
                    k.face(k.la if i % 2 else k.ja, (-r * s, -.004, z0), (r * s, -.004, z0), (R1 * s, -.004, z1), (-R1 * s, -.004, z1))
                for z in (.12, .33, .56):
                    r = {.12: .078, .33: .122, .56: .088}[z] * s
                    k.box(k.g, 0, -.004, z - .008, 2 * r, .008, .018)
                blossom(k, 3, 0, .335, .10 * s, 0, -.007, k.pearl, k.ruby)
                plant(k, 0, .56, .98, sort + 1, -.004, 2 if tag == 'wide' else 0, False, .66)
    with b.unit('Palace over-door') as k:                           # 1.24 x .74: a cartouche with a rose and two sprays
        k.box(k.w, 0, -.005, 0, 1.24, .05, .74)
        k.frame(k.w, 0, -.036, 0, 1.24, .74, .05, .03)
        k.frame(k.iv, 0, -.034, .055, 1.13, .63, .014, .014)
        inlay_frame(k, .085, 1.07, .57, k.la)
        blossom(k, 3, 0, .37, .20, 0, -.031, k.ruby, k.pearl)
        for s in (-1, 1):
            pts = [(s * (.13 + .33 * t), .37 + .10 * sin(t * 5.6)) for t in (i / 9 for i in range(10))]
            ribbon(k, k.ja, pts, .010, .005, -.031)
            for i in range(1, 9):
                petal(k, k.ja if i % 2 else k.olive, *pts[i], s * pi / 2 + (1 if i % 2 else -1) * .8, .10, .04, -.032)
            blossom(k, 0, *pts[-1], .10, s * pi / 2, -.033, k.la, k.stone2)
    with b.unit('Palace crest') as k:                               # 1.0 x .42: lotus and bud by turns between two gilt lines
        k.box(k.w, 0, -.002, 0, 1., .044, .42)
        for z, h, m, o in ((0, .035, k.w, .035), (.035, .014, k.iv, .028), (.055, .010, k.la, .024), (.345, .010, k.la, .024), (.36, .014, k.iv, .028), (.374, .046, k.w, .035)):
            k.box(m, 0, -o / 2, z, 1., o, h)
        for i in range(4):
            x = (i - 1.5) / 4
            for d in (-.95, .95, -.5, .5, 0):
                petal(k, (k.g, k.ruby, k.g)[int(abs(d) * 2)], x, .085, d, .20 - .05 * abs(d), .075, -.025 - .001 * (1 - abs(d)))
            petal(k, k.ja, x + .125, .085, 0, .16, .05, -.025)
            blossom(k, 2, x + .125, .23, .075, 0, -.026, k.la, k.pearl)


def fit(L, big=1.0, small=.6, gap=.05):
    """Which slabs fill a length: [(centre, wide?)], the slim ones at both ends."""
    best = None
    for n in range(int(L / big) + 1):
        for m in (0, 1, 2):
            if m == 1 and n:
                continue
            need = n * big + m * small + (n + m + 1) * gap
            if n + m and need <= L and (best is None or need > best[0] + 1e-6):
                best = need, n, m
    if not best:
        return []
    _need, n, m = best
    sizes = [small] * (m > 0) + [big] * n + [small] * (m > 1)
    gap, x, out = (L - sum(sizes)) / (len(sizes) + 1), 0., []
    for w in sizes:
        out.append((x + gap + w / 2, w == big))
        x += gap + w
    return out


def dress(b, st, p, q, z, holes, col, part, seed, frieze=4.0, ceiling=CEIL, dado='Palace dado', upper=True, paint=VINE):
    """The face of a wall inside a room: plinth, dado, blind niches, painted frieze, gilt cornice. The openings keep free."""
    m, L, u = frame(p, q, z), math.dist(p, q), along(p, q)
    old = dado.startswith('Hammam')
    high = 1.74 if old else 1.46
    cap = high + .14
    gaps, over = [], []
    for h in holes:
        a, c = sorted((u(h['a']), u(h['c'])))
        if c < .01 or a > L - .01:
            continue
        e = h['margin'] if h['kind'] == 'arch' else .17
        gaps.append((a - e, c + e))
        if h['kind'] != 'arch' and frieze - top_of(h) > 1.1:
            over.append(((a + c) / 2, top_of(h)))
    free, cur = [], 0.
    for a, c in sorted(gaps):
        if a - cur > .02:
            free.append((cur, a))
        cur = max(cur, c)
    if L - cur > .02:
        free.append((cur, L))
    for i, (x0, x1) in enumerate(free):
        run(st, m, x0, x1, [(-.02, 0), (.06, 0), (.06, .06), (.045, .075), (.045, .085), (-.02, .085)])
        run(st, m, x0, x1, [(-.02, high + .035), (.035, high + .035), (.055, high + .06), (.055, high + .09), (.03, high + .10), (.03, high + .115), (-.02, high + .13)])
        run(st, m, x0, x1, [(.028, high + .10), (.040, high + .103), (.040, high + .112), (.028, high + .115)], LIME)
        for j, (x, wide) in enumerate(fit(x1 - x0, 1.13 if old else 1.0)):
            pick = seed + i * 3 + j
            at = m @ Matrix.Translation((x0 + x, 0, .05 if old and wide else .07))
            if wide:
                b.add(b.mesh(dado if old else f'Palace dado wide {pick % 4}'), at, col, part, 'D')
            else:
                b.add(b.mesh(f'Palace dado slim {pick % 2}'), at @ Matrix.Diagonal((1, 1, 1.16 if old else 1, 1)), col, part, 'D')
        if upper:
            room = frieze - cap
            for j, (x, wide) in enumerate(fit(x1 - x0)):
                tag, pick = 'wide' if wide else 'slim', seed + i + j
                at = m @ Matrix.Translation((x0 + x, 0, cap + (room - 2.05) * .5))
                b.add(b.mesh('Palace niche ' + tag), at, col, part, 'D')
                b.add(b.mesh(f'Palace vase {tag} {pick % (4 if wide else 2)}'), at, col, part, 'D')
        elif x1 - x0 > .5 and frieze - cap > .5:                    # low walls: a painted field in a gilt frame
            first = len(st.v)
            for n in range(max(1, round((x1 - x0) / 1.7))):
                w = (x1 - x0) / max(1, round((x1 - x0) / 1.7))
                a, c = x0 + n * w + .10, x0 + (n + 1) * w - .10
                P3['panel'](st, a, cap + .10, c, frieze - .10, 0, -1, W, .045, .018)
                P3['panel'](st, a + .07, cap + .17, c - .07, frieze - .17, -.002, -1, LIME, .022, .010)
                st.box((a + .10, -.006, cap + .20), (c - .10, .01, frieze - .20), paint)
            st.move(first, m)
    for x, top in over:
        b.add(b.mesh('Palace over-door'), m @ Matrix.Translation((x, 0, top + .19 + (frieze - top - .19 - .74) * .5)), col, part, 'D')
    if upper is not None:
        n = max(1, round(L))
        for i in range(n):
            b.add(b.mesh('Palace crest'), m @ Matrix.Translation((L * (i + .5) / n, 0, frieze)) @ Matrix.Diagonal((L / n, 1, 1, 1)), col, part, 'D')
        z0 = frieze + .42
        if ceiling - z0 > .1:
            run(st, m, 0, L, [(-.01, z0), (.012, z0), (.012, ceiling), (-.01, ceiling)], paint)
        run(st, m, 0, L, [(0, ceiling - .16), (.03, ceiling - .16), (.05, ceiling - .12), (.05, ceiling - .10), (.11, ceiling - .05), (.11, ceiling), (0, ceiling)], LIME)


def room_sides(r):
    """The four walls of a room as seen from inside, left to right: north, east, south, west."""
    x0, x1, y0, y1 = r
    return [((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0)), ((x0, y0), (x0, y1))]


def rounded(r, n=6):
    """A room with half-round ends, clockwise from the north-west."""
    x0, x1, y0, y1 = r
    R, y = (y1 - y0) / 2, (y0 + y1) / 2
    right = [(x1 - R + R * sin(pi * i / n), y + R * cos(pi * i / n)) for i in range(n + 1)]
    return right + [(x0 + x1 - a, 2 * y - c) for a, c in right]


def vault(st, ring, z, rise, eye=None, gores=16, paint=VINE, ground=W, rows=9, full=.96):
    """A vault over any room: from the outline to a round, then a dome with painted gores between gilt ribs. eye = radius of an opening at the top."""
    x0, x1, y0, y1 = extent(ring)
    c, A, B = ((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2 * full, (y1 - y0) / 2 * full
    A, B = min(A, B * 1.75), min(B, A * 1.75)
    ang = sorted({round(tau * g / gores + d, 5) % tau for g in range(gores) for d in (-.018, .018, .09, tau / gores / 2, tau / gores - .09)} | {round(math.atan2(y - c[1], x - c[0]) % tau, 5) for x, y in ring})
    foot = P3['around'](ring, c, ang)

    def ellipse(a, k): return c[0] + A * k * cos(a), c[1] + B * k * sin(a)
    low, rings = rise * .26, []
    for t in (0, .35, .7, 1.):
        rings.append([(x + (ellipse(a, 1)[0] - x) * t, y + (ellipse(a, 1)[1] - y) * t, z + low * t ** 1.4) for a, (x, y) in zip(ang, foot)])
    last = math.acos((eye or .16) / max(A, B))
    for i in range(1, rows + 1):
        t = last * i / rows
        rings.append([(*ellipse(a, cos(t)), z + low + (rise - low) * sin(t)) for a in ang])
    first, n = len(st.v), len(ang)
    for r in rings:
        st.v += r
    for i in range(len(rings) - 1):
        for k in range(n):
            a = (ang[k] + ((ang[(k + 1) % n] - ang[k]) % tau) / 2) % tau
            g = a / tau * gores
            off = abs(g - round(g)) * tau / gores
            slot = ground if i < 2 else LIME if off < .02 or i == 2 else (paint if round(g - .5) % 2 else ground) if off > .09 else ground
            j = first + i * n
            st.face((j + k, j + (k + 1) % n, j + n + (k + 1) % n, j + n + k), slot, False)
    if eye:
        up = [(x, y, z + rise + .55) for x, y, _z in rings[-1]]
        st.loft([rings[-1], up], W)
    else:
        x, y, h = *c, z + rise
        lathe(st, [(.46, -.10), (.42, -.13), (.30, -.10), (.22, -.14), (.10, -.12), (.05, -.22), (.0, -.24)], x, y, h, LIME, 32, 16, .14)
    return rings[-1]


# ---------------------------------------------------------------- pierced marble

def pierced(name, polys, t, relief=None, m=W):
    """A slab pierced to the union of many small outlines in x, z. Its middle plane is y = 0."""
    pts, faces = [], []
    for ring in polys:
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) < 0:
            ring = ring[::-1]
        faces.append(list(range(len(pts), len(pts) + len(ring))))
        pts += [Vector(p) for p in ring]
    v, _e, f, _a, _b, src = delaunay_2d_cdt(pts, [], faces, 0, 2e-4)
    solid = [tri for tri, s in zip(f, src) if s]
    st, n = stone(), len(v)
    st.v = [(p.x, y, p.y) for y in (-t / 2, t / 2) for p in v]
    count = {}
    for tri in solid:
        st.face(tuple(tri), m, False)
        st.face(tuple(n + i for i in reversed(tri)), m, False)
        for a, c in zip(tri, (*tri[1:], tri[0])):
            count[a, c] = count.get((a, c), 0) + 1
    for a, c in count:
        if (c, a) not in count:
            st.face((a, c, n + c, n + a), m, False)
    if relief:
        relief(st)
    me, bm = st.mesh(name, angle=40.), bmesh.new()                  # where outlines crossed there are points left inside the flat faces
    bm.from_mesh(me)
    bmesh.ops.dissolve_limit(bm, angle_limit=.004, verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    return me


def flat_petal(x, z, a, L, w):
    c, s = cos(a), sin(a)
    side = [(0, .10), (.28, .36), (.60, .50), (.85, .30), (1, .03)]
    return [(x + u * L * s + g * v * w * c, z + u * L * c - g * v * w * s) for g, half in ((-1, side), (1, side[::-1])) for u, v in half]


def scroll_jali(name, w, h, cols, rows, t=.045):
    """The finest screen: a net of flame-shaped meshes, in each a flower of eight petals on a stalk with two leaves."""
    b0 = .05
    x0, x1, z0, z1 = -w / 2 + b0, w / 2 - b0, b0, h - b0
    dx, dz = (x1 - x0) / cols, (z1 - z0) / rows
    polys = [[(-w / 2, 0), (w / 2, 0), (w / 2, b0), (-w / 2, b0)], [(-w / 2, h - b0), (w / 2, h - b0), (w / 2, h), (-w / 2, h)], [(-w / 2, 0), (x0, 0), (x0, h), (-w / 2, h)], [(x1, 0), (w / 2, 0), (w / 2, h), (x1, h)]]
    spots, bar = [], .011
    for i in range(cols + 1):                                       # neighbouring lines swing against each other and touch
        s = 1 if i % 2 else -1
        line = [(x0 + (i + s * .5 * cos(tau * j / 10)) * dx, z0 + j * dz / 10) for j in range(rows * 10 + 1)]
        line = [(min(max(x, x0 - .01), x1 + .01), z) for x, z in line]
        polys.append([(x - bar / 2, z) for x, z in line] + [(x + bar / 2, z) for x, z in line[::-1]])
        for j in range(rows + 1):
            if i < cols:
                z = z0 + (j + (.5 if s < 0 else 0)) * dz
                if z0 < z - dz * .45 and z + dz * .45 < z1 + 1e-6:
                    spots.append((x0 + (i + .5) * dx, z))
    R = min(dx * .78, dz * .27)
    for x, z in spots:
        c = z + dz * .06
        polys += [flat_petal(x, c, q * pi / 4, R, R * .62) for q in range(8)]
        polys.append([(x - .006, z - dz * .47), (x + .006, z - dz * .47), (x + .006, c), (x - .006, c)])
        polys += [flat_petal(x, z - dz * .40, s * .75, dx * .95, dx * .30) for s in (-1, 1)]
        polys.append([(x - .006, c), (x + .006, c), (x + .004, z + dz * .49), (x - .004, z + dz * .49)])

    def relief(st):                                                 # the petals are raised on both faces, with a gilt eye
        for x, z in spots:
            c = z + dz * .06
            for g in (-1, 1):
                y = g * t / 2
                for q in range(8):
                    a, n = q * pi / 4, len(st.v)
                    ring = flat_petal(x, c, a, R * .94, R * .54)
                    st.v += [(u, y, v) for u, v in ring] + [(x + sin(a) * R * .55, y + g * .009, c + cos(a) * R * .55)]
                    for i in range(len(ring)):
                        st.face((n + i, n + (i + 1) % len(ring), n + len(ring)), W, False)
                st.turn([(R * .24, 0), (R * .20, .010), (.0004, .014)], (x, y, c), LIME, 8, (0, g, 0))
    return pierced(name, polys, t, relief)


def honeycomb(name, w, h, pitch=.072, t=.045):
    """A tile of the plain screens: a net of six-sided holes in a flat border."""
    st, nx = stone(), round(w / pitch)
    p = w / nx
    dz = p * .866
    nz = round(h / dz)
    dz = h / nz
    r = p / math.sqrt(3)
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, z = -w / 2 + (i + (.5 if j % 2 else 0)) * p, j * dz
            if abs(x) > w / 2 - p * .42 or not p * .42 < z < h - p * .42:
                continue
            ring = [(cos(pi / 6 + q * pi / 3), sin(pi / 6 + q * pi / 3)) for q in range(6)]
            st.loft([[(x + r * s * a, y, z + r * s * c * dz / p / .866) for a, c in ring] for s, y in ((1, -t / 2), (.86, -t / 2), (.78, -t * .22), (.78, t * .22), (.86, t / 2), (1, t / 2))], W)
    e = p * .75
    for lo, hi in (((-w / 2, 0), (w / 2, e)), ((-w / 2, h - e), (w / 2, h)), ((-w / 2, e), (-w / 2 + e, h - e)), ((w / 2 - e, e), (w / 2, h - e))):
        st.box((lo[0], -t * .56, lo[1]), (hi[0], t * .56, hi[1]))
    return st.mesh(name, angle=40.)


def screen(b, m, w, h, col, part, sure='B', unit='Palace jali', size=(1.0, 1.04)):
    """Fill an opening with pierced slabs. m puts x along it, z = 0 at the sill."""
    nx, nz = max(1, round(w / size[0])), max(1, round(h / size[1]))
    for i in range(nx):
        for j in range(nz):
            b.add(b.meshes[unit], m @ Matrix.Translation(((i + .5) * w / nx - w / 2, 0, j * h / nz)) @ Matrix.Diagonal((w / nx / size[0], 1, h / nz / size[1], 1)), col, part, sure)


def glass_materials():
    """Coloured panes that let the sun through and throw its colour on the floor."""
    for n, colour in GLASS.items():
        m = bpy.data.materials.new('Palace glass ' + n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix, through, shine = (nt.nodes.new('ShaderNode' + t) for t in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfPrincipled'))
        through.inputs[0].default_value = (*colour, 1)
        shine.inputs['Base Color'].default_value = (*(c * .6 for c in colour), 1)
        shine.inputs['Roughness'].default_value = .12
        shine.inputs['Emission Color'].default_value = (*colour, 1)
        shine.inputs['Emission Strength'].default_value = .25      # the sky behind it, seen from a dark room
        mix.inputs[0].default_value = .30
        for a, c in ((through.outputs[0], mix.inputs[1]), (shine.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
            nt.links.new(a, c)


def stained(b):
    """A window of coloured glass in a plaster net, 1.5 x 1.9 m: flowers in a trellis of diamonds."""
    w, h, nx, nz = 1.5, 1.9, 6, 7
    with b.unit('Palace stained window') as k:
        dx, dz = (w - .16) / nx, (h - .16) / nz
        k.frame(k.w, 0, 0, 0, w, h, .08, .11)
        pane = ['Palace glass ' + n for n in GLASS]
        for i in range(nx + 1):
            for j in range(2 * nz + 1):
                if (i + j) % 2:
                    continue
                x, z = -w / 2 + .08 + i * dx, .08 + j * dz / 2
                ring = [(x - dx, z), (x, z - dz / 2), (x + dx, z), (x, z + dz / 2)]
                ring = [(min(max(a, -w / 2 + .08), w / 2 - .08), min(max(c, .08), h - .08)) for a, c in ring]
                colour = pane[(i // 2 + j // 2 * 2 + (i % 2)) % 4]
                k.face(colour, *[(a, 0, c) for a, c in ring])
                if 0 < i < nx and 0 < j < 2 * nz:
                    for q in range(6):
                        petal(k, k.w, x, z, q * pi / 3, .078, .038, -.028, .006)
                    k.oval(k.g, x, -.034, z, .017, .008, .017, 6)
        for s in (-1, 1):
            for i in range(-nz, nx + nz + 1):                       # the bars of the net, both ways
                pts = [(-w / 2 + .08 + (i + t) * dx, .08 + (t if s > 0 else 2 * nz - t) * dz / 2) for t in range(0, 2 * nz + 1)]
                pts = [p for p in pts if -w / 2 + .07 < p[0] < w / 2 - .07]
                if len(pts) > 1:
                    k.rod(k.w, (pts[0][0], 0, pts[0][1]), (pts[-1][0], 0, pts[-1][1]), .017, n=6)


# ---------------------------------------------------------------- Khas Mahal

def column(name, H, r):
    """A twelve-sided marble column on a lotus foot, as Shah Jahan's masons cut them: swelling shaft, two gilt rings, petals under the block."""
    st = stone()

    def facet(rad, z, n=12, sharp=1.): return [(rad * (1 + .028 * sharp * cos(n * a)) * cos(a), rad * (1 + .028 * sharp * cos(n * a)) * sin(a), z) for a in (tau * k / 48 for k in range(48))]

    def sq(a, z, c=.02): return [(x, y, z) for x, y in ((a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c), (-a + c, -a), (a - c, -a))]
    st.loft([sq(a * r, z) for a, z in ((1.42, 0), (1.42, .13), (1.36, .15), (1.30, .15), (1.30, .22), (1.22, .24))], W, caps=(True, True))
    lathe(st, [(r * a, z) for a, z in ((1.16, .235), (1.22, .27), (1.20, .32), (1.02, .36), (.92, .38))], 0, 0, 0, W, 48, 12, .10)
    lathe(st, [(r * a, z) for a, z in ((.92, .375), (1.08, .42), (1.16, .50), (1.10, .60), (.98, .68), (.90, .70))], 0, 0, 0, W, 48, 12, .12)
    lathe(st, [(r * a, z) for a, z in ((.90, .695), (.97, .705), (.97, .725), (.90, .735))], 0, 0, 0, LIME, 24)
    st.loft([facet(r * a, z) for a, z in ((.90, .73), (.98, .95), (1.0, 1.25), (.96, H * .62), (.84, H - .62), (.80, H - .52))], W)
    lathe(st, [(r * a, H + z) for a, z in ((.80, -.525), (.90, -.515), (.90, -.49), (.82, -.48))], 0, 0, 0, LIME, 24)
    lathe(st, [(r * a, H + z) for a, z in ((.82, -.485), (.88, -.44), (1.06, -.37), (1.24, -.32), (1.30, -.27), (1.18, -.25))], 0, 0, 0, W, 48, 12, .13)
    st.loft([sq(a * r, H + z) for a, z in ((1.12, -.26), (1.22, -.23), (1.22, -.18), (1.32, -.15), (1.44, -.11), (1.44, 0))], W, caps=(True, True))
    return st.mesh(name)


def colonnade(st, xs, y0, y1, z, spring, H, ends=(.12, .12), mid=.27, rises=None):
    """Arches on columns at xs[1:-1] between piers at both ends; the wall over them up to H."""
    first = len(st.v)
    bays = list(zip(xs, xs[1:]))
    top = max(crown(spring, r) for r in rises)
    for i, (a, c) in enumerate(bays):
        la, lc = (ends[0] if i == 0 else mid), (ends[1] if i == len(bays) - 1 else mid)
        half = min((c - a) / 2 - la, (c - a) / 2 - lc)
        cusped(st, (a + c) / 2, half, spring, rises[i], (c - a) / 2, top, y0, y1)
    st.box((xs[0], y0, top), (xs[-1], y1, H), W, True)
    for x in xs[1:-1]:
        impost(st, x - .33, x + .33, y0 - .02, y1 + .02, spring, W, .10, .02)
    for x, s in ((xs[0], 1), (xs[-1], -1)):
        a, c = sorted((x - .02 * s, x + s * (ends[0] + .03)))
        st.box((a, y0 + .02, 0), (c, y1 - .02, spring))
        impost(st, a, c, y0 + .02, y1 - .02, spring, W, .10, .04)
    st.move(first, Matrix.Translation((0, 0, z)))


def khas_walls():
    """Every wall of the ground floor: footprint, openings, height it starts at."""
    side = [hole(ky(4.05), ky(2.95)), ]
    e0, e1, w0, w1 = kx(CW1 + .3), kx(CW0 + .3), KX0 + CW0, KX0 + CW1
    win = dict(kind='window', sill=2.85, head=3.65)
    doors_n = [(kx(4.0), kx(2.9)), (KX0 + 2.9, KX0 + 4.0)]
    return {
        'north east': (CX + 4.4, KX1, N0, N1, [hole(*doors_n[0], head=2.2)]), 'north west': (KX0, CX - 4.4, N0, N1, [hole(*doors_n[1], head=2.2)]),
        'east a': (E0, KX1, S0 - .6, N0, [hole(ky(4.1), ky(3.0), 'window', .75, 2.25)]),
        'east b': (E0, KX1, T0, S0 - .6, [hole(BY - 1.5, BY + 1.5, 'arch', 0, 2.55, 1.15)]),
        'west': (KX0, W1, T0, N0, [hole(ky(3.8), ky(2.6)), hole(ky(9.9), ky(8.6))]),
        'cross ne': (e0, e1, S1, N0, side), 'cross nw': (w0, w1, S1, N0, side),
        'scales': (W1, E0, S0, S1, [hole(SX - SW, SX + SW, 'arch', 0, 2.95, 1.42, .34), hole(kx(4.1), kx(3.0)), hole(KX0 + 2.85, KX0 + 3.95)]),
        'cross se': (e0, e1, T1, S0, [hole(ky(10.1), ky(8.9))]), 'cross sw': (w0, w1, T1, S0, [hole(ky(10.1), ky(8.9))]),
        'south': (W1, E0, T0, T1, [hole(SX - SW, SX + SW, 'arch', 0, 2.55, 1.35, .32), hole(CX + 2.95, CX + 4.2), hole(CX - 4.65, CX - 3.4), hole(kx(4.2), kx(3.0)), hole(KX0 + 2.6, KX0 + 3.8)]),
        'end east': (KX1 - .65, KX1, KY0 + 1.3, T0, [hole(KY0 + 1.6, KY0 + 3.9, 'arch', .0, 2.45, .95)]), 'end west': (KX0, KX0 + .65, KY0 + 1.3, T0, [hole(KY0 + 1.6, KY0 + 3.9, 'arch', .0, 2.45, .95)]),
        'pier east': (KX1 - 1.8, KX1, F0, KY0 + 1.3, []), 'pier west': (KX0, KX0 + 1.8, F0, KY0 + 1.3, [])}


KHAS = 'River palaces/Khas Mahal'
GUESS = 'Supposition/Khas Mahal fittings'


def holes_on(walls, p, q):
    """Openings of the walls that touch the line p to q."""
    i = 0 if abs(q[0] - p[0]) > abs(q[1] - p[1]) else 1
    out, line, lo, hi = [], p[1 - i], *sorted((p[i], q[i]))
    for x0, x1, y0, y1, hs in walls.values():
        if (0 if x1 - x0 >= y1 - y0 else 1) == i and min(abs(line - v) for v in ((y0, y1) if i == 0 else (x0, x1))) < .08:
            out += [h for h in hs if h['c'] > lo and h['a'] < hi]
    return out


def tower_outline(d):
    """The five river sides of the tower, d metres out from its middle, joined to the rectangle of the palace: for eaves that run round both."""
    t = d * math.tan(pi / 8)
    return [(KX0, F0), (KX1, F0), (KX1, BY - d), (BX + t, BY - d), (BX + d, BY - t), (BX + d, BY + t), (BX + t, BY + d), (KX1, BY + d), (KX1, N1), (KX0, N1)]


CHAJJA = [(-.02, -.10), (.05, -.10), (.09, -.04), (.13, -.02), (.90, -.31), (.94, -.30), (.95, -.23), (.92, -.20), (.12, .15), (.0, .17)]


def bracket(name, reach, h, t, mat=W):
    """A bracket under an eave: x across, it reaches towards -y and hangs from z = 0."""
    st = stone()
    side = [(0, 0), (0, -h), (.06, -h), (.10, -.92 * h), (.10, -.80 * h), (.24, -.72 * h), (.34, -.55 * h), (.38, -.42 * h), (.55, -.36 * h), (.70, -.20 * h), (.74, -.10 * h), (1., -.05 * h), (1., 0)]
    st.prism([(-reach * a, z) for a, z in side], -t / 2, t / 2, mat)
    st.turn([(t * .62, 0), (t * .62, .02), (t * .3, .05), (.0005, .06)], (0, -reach * .16, -h * .98), mat, 12, (0, 0, -1))
    return st.mesh(name)


def around_eaves(b, unit, ring, z, gap, col, part, sure='D', skip=()):
    """Brackets along the sides of an outline that runs anticlockwise; they point outwards."""
    for i, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
        L = math.dist(p, q)
        if i in skip or L < .5:
            continue
        n = max(1, round(L / gap))
        for j in range(n):
            b.add(b.meshes[unit], frame(p, q, z) @ Matrix.Translation((L * (j + .5) / n, 0, 0)), col, part, sure)


def khas_mahal(b):
    o, walls = (CX, (KY0 + KY1) / 2, KF), khas_walls()
    st = stone()
    for x0, x1, y0, y1, holes in walls.values():
        block(st, x0, x1, y0, y1, KF, HIGH, holes)
    # north front: three arches on two columns; south front: five arches on four
    nx, sx = [CX - 4.4, CX - 2.05, CX + 2.05, CX + 4.4], [CX - 9.25, CX - 5.75, CX - 2.05, CX + 2.05, CX + 5.75, CX + 9.25]
    colonnade(st, nx, N1 - .65, N1, KF, 2.40, HIGH, (.24, .24), rises=(.92, 1.46, .92))
    colonnade(st, sx, F0, F1, KF, 2.45, HIGH, (.20, .20), rises=(1.22, 1.30, 1.42, 1.30, 1.22))
    leave(st, b, 'Khas Mahal walls', o, KHAS, '8', 'A')
    b.meshes['Palace column'] = column('Palace column', 2.40, .20)
    b.meshes['Palace south column'] = column('Palace south column', 2.45, .20)
    for x in nx[1:-1]:
        b.add(b.meshes['Palace column'], Matrix.Translation((x, N1 - .325, KF)), KHAS, '8', 'A')
    for x in sx[1:-1]:
        b.add(b.meshes['Palace south column'], Matrix.Translation((x, (F0 + F1) / 2, KF)), KHAS, '8', 'A')
    khas_outside(b, o)
    khas_rooms(b, o, walls)
    scales_of_justice(b)
    musamman_burj(b)


def khas_outside(b, o):
    """Panels in the marble of the outer walls, cornice, eaves, roof and parapet."""
    st = stone()
    ring = tower_outline(3.62)
    pan = P3['panel']
    faces = [((CX + 4.4, N1), (KX1, N1)), ((KX0, N1), (CX - 4.4, N1))]
    holes = {0: (kx(4.0), kx(2.9)), 1: (KX0 + 2.9, KX0 + 4.0)}
    for i, (p, q) in enumerate(faces):                              # north walls, seen from outside: right to left
        first, L = len(st.v), math.dist(p, q)
        a, c = sorted(L - abs(v - p[0]) for v in holes[i])
        for x0, x1 in ((.16, a - .34), (c + .34, L - .16)):
            if x1 - x0 > .3:
                for z0, z1 in ((.25, 1.35), (1.55, 2.55), (2.8, 3.75)):
                    pan(st, x0, z0, x1, z1, 0, -1, W, .06, .022)
        pan(st, a - .16, 2.72, c + .16, 3.75, 0, -1, W, .06, .022)
        pan(st, .16, 3.95, L - .16, 4.55, 0, -1, W, .06, .022)
        st.move(first, frame(q, p, KF))
    first = len(st.v)                                               # west wall, facing -x: left end is the north
    L = N1 - KY0 - 1.3
    doors = sorted((N1 - v for v in (ky(3.8), ky(2.6), ky(9.9), ky(8.6))))
    doors = [(doors[0], doors[1]), (doors[2], doors[3])]
    cuts = [.16, doors[0][0] - .34, doors[0][1] + .34, doors[1][0] - .34, doors[1][1] + .34, N1 - T0 - .1]
    for x0, x1 in zip(cuts[::2], cuts[1::2]):
        n = max(1, round((x1 - x0) / 1.6))
        for j in range(n):
            a, c = x0 + (x1 - x0) * j / n + .05, x0 + (x1 - x0) * (j + 1) / n - .05
            for z0, z1 in ((.25, 1.35), (1.55, 2.55), (2.8, 3.75)):
                pan(st, a, z0, c, z1, 0, -1, W, .06, .022)
    for j in range(5):
        pan(st, .16 + j * (L - .32) / 5 + .05, 3.95, .16 + (j + 1) * (L - .32) / 5 - .05, 4.55, 0, -1, W, .06, .022)
    st.move(first, frame((KX0, N1), (KX0, KY0), KF))
    first = len(st.v)                                               # river wall either side of the tower, facing +x
    for y0, y1 in ((KY0 + 5.0, BY - 3.7), (BY + 3.7, ky(4.45)), (ky(2.65), N1 - .15)):
        if y1 - y0 > .4:
            for z0, z1 in ((.25, 1.35), (1.55, 2.55), (2.8, 3.75), (3.95, 4.55)):
                pan(st, y0, z0, y1, z1, 0, -1, W, .06, .022)
    st.move(first, frame((KX1, 0), (KX1, 1), KF))
    h = KF + 4.72                                                   # cornice bands, all round with the tower
    sweep(st, ring, [(-.02, h), (.03, h), (.05, h + .03), (.05, h + .05), (.02, h + .06)])
    sweep(st, ring, [(.02, h + .06), (.035, h + .065), (.035, h + .09), (.02, h + .095)], LIME)
    sweep(st, ring, [(.012, h + .095), (.012, h + .36)], VINE)
    sweep(st, ring, [(.012, h + .36), (.035, h + .365), (.035, h + .385), (.02, h + .39)], LIME)
    sweep(st, ring, [(.02, h + .39), (.10, h + .47), (.12, h + .50), (.0, h + .53)])
    sweep(st, ring, [(-.015, h + .40), (-.015, KF + ROOF + .02)])     # closes the tower between its cornice and its eave
    z = KF + ROOF - .12
    sweep(st, ring, [(a, z + e) for a, e in CHAJJA[:4]])
    sweep(st, ring, [(a, z + e) for a, e in CHAJJA[3:5]], VINE)     # colour is left under the south eaves
    sweep(st, ring, [(a, z + e) for a, e in CHAJJA[4:]])
    # roof, open under the dome of the tower
    d = 3.30
    t = d * math.tan(pi / 8)
    notch = [(KX1, BY + d), (BX - t, BY + d), (BX - d, BY + t), (BX - d, BY - t), (BX - t, BY - d), (KX1, BY - d)]
    plate(st, [(KX0, F0), (KX1, F0), *notch[::-1], (KX1, N1), (KX0, N1)], [], KF + HIGH, KF + ROOF, LIME)
    for x0, x1, y0, y1 in ((KX0 + .3, BX - d - .1, S0 + .4, S1 - .4), (KX0 + .3, BX - d - .1, T0 + .4, T1 - .3), (KX0 + CW0 + .2, KX0 + CW1 - .2, F0 + .3, N1 - .3), (BX - d - .5, BX - d - .1, F0 + .3, N1 - .3)):
        st.loft([[(x0 - o, y0 - o, z), (x1 + o, y0 - o, z), (x1 + o, y1 + o, z), (x0 - o, y1 + o, z)] for o, z in ((.10, KF + ROOF - .01), (.03, KF + ROOF + .09), (.0, KF + ROOF + .11))], LIME, caps=(False, True))
    par = [((KX0, F0), (KX1, F0)), ((KX1, F0), (KX1, BY - 3.62)), ((KX1, BY + 3.62), (KX1, N1)), ((KX1, N1), (KX0, N1)), ((KX0, N1), (KX0, F0))]
    for p, q in par:
        first, L = len(st.v), math.dist(p, q)
        st.box((0, 0, ROOF), (L, .34, KTOP - .16), W, True)
        n = max(1, round(L / (3 * G)))
        for i in range(n):
            pan(st, L * i / n + .07, ROOF + .20, L * (i + 1) / n - .07, KTOP - .27, 0, -1, W, .05, .02)
            pan(st, L * i / n + .07, ROOF + .20, L * (i + 1) / n - .07, KTOP - .27, .34, 1, W, .05, .02)
        st.prism([(.36, -.17 + KTOP), (-.03, -.17 + KTOP), (-.07, -.13 + KTOP), (-.07, -.06 + KTOP), (-.03, KTOP), (.37, KTOP), (.41, -.06 + KTOP), (.41, -.13 + KTOP)], -.0, L)
        st.move(first, frame(p, q, KF))
    leave(st, b, 'Khas Mahal cornice and roof', o, KHAS, '8', 'B')
    b.meshes['Palace bracket'] = bracket('Palace bracket', .66, .50, .13)
    around_eaves(b, 'Palace bracket', ring, KF + ROOF - .20, 1.0, GUESS, '8', skip=(1, 7))
    # a small window over each north door, and stairs up to the doors in the west wall
    with b.unit('Palace small window') as k:
        k.frame(k.w, 0, -.03, 0, .92, .82, .07, .07)
        k.box(k.dk, 0, .0, .07, .78, .012, .68)
        k.clerestory(0, -.025, .06, .80, .70, 0, 7)
    for x in (kx(3.45), KX0 + 3.45):
        b.put('Palace small window', x, N1, KF + 2.83, pi, col=KHAS, part='8', sure='B')
    with b.unit('Palace marble steps') as k:                        # from the court, 1.26 m lower
        rise = KF - LOWER
        for i in range(6):
            H = rise * (6 - i) / 7
            k.box(k.w, 0, -(i + .5) * .34, -.12, 1.9, .35, H + .12)
            k.box(k.w, 0, -(i + .5) * .34 - .015, H - .05, 1.96, .38, .05)
    for y in (ky(3.2), ky(9.25)):
        b.put('Palace marble steps', KX0, y, LOWER, -pi / 2, col=GUESS, part='8', sure='D')


KHAS_ROOMS = {
    'tasbih': (KX0 + CW1, kx(CW1 + .3), S1, N0), 'tasbih east': (kx(CW0 + .3), E0, S1, N0), 'tasbih west': (W1, KX0 + CW0, S1, N0),
    'khwabgah': (KX0 + CW1, kx(CW1 + .3), T1, S0), 'khwabgah east': (kx(CW0 + .3), E0, T1, S0), 'khwabgah west': (W1, KX0 + CW0, T1, S0),
    'baithak': (KX0 + .65, KX1 - .65, F1, T0)}


def khas_rooms(b, o, walls):
    """What fills the rooms: dadoes, niches, friezes, ceilings, lines of inlay in the floors."""
    st = stone()
    for i, (name, r) in enumerate(KHAS_ROOMS.items()):
        for j, (p, q) in enumerate(room_sides(r)):
            if (name, j) in (('tasbih', 0), ('baithak', 2)):        # open to the arcades
                continue
            dress(b, st, p, q, KF, holes_on(walls, p, q), GUESS, '8', i * 5 + j * 2)
        x0, x1, y0, y1 = r
        if name in ('tasbih east', 'tasbih west', 'khwabgah east', 'khwabgah west'):
            vault(st, rect(*r), KF + CEIL - .55, .92, paint=(VINE, STAR)[i % 2])
    # Khwabgah: silver coffers in a gilt frame. Two layers, so the sky never shows between them.
    x0, x1, y0, y1 = KHAS_ROOMS['khwabgah']
    st.box((x0, y0, KF + CEIL + .06), (x1, y1, KF + CEIL + .12), W, True)
    nx, ny, s = 11, 6, .82
    ax, ay = (x1 - x0 - nx * s) / 2, (y1 - y0 - ny * s) / 2
    for a, c, d, e in ((x0, x1, y0, y0 + ay), (x0, x1, y1 - ay, y1), (x0, x0 + ax, y0 + ay, y1 - ay), (x1 - ax, x1, y0 + ay, y1 - ay)):
        st.box((a, d, KF + CEIL - .10), (c, e, KF + CEIL + .08), VINE)
    sweep(st, rect(x0 + ax, x1 - ax, y0 + ay, y1 - ay), [(0, KF + CEIL), (0, KF + CEIL - .13), (.05, KF + CEIL - .13), (.05, KF + CEIL - .09)], LIME)
    for i in range(nx):
        for j in range(ny):
            b.put('Coffered silver', x0 + ax + (i + .5) * s, y0 + ay + (j + .5) * s, KF + CEIL - .02, col=GUESS, part='8', sure='B')
    # Tasbih Khana and Baithak: painted ceilings between gilt beams, a sunk rosette in every bay
    for name, xs in (('tasbih', [CX - 4.75, CX - 2.05, CX + 2.05, CX + 4.45]), ('baithak', [KX0 + .65, CX - 5.75, CX - 2.05, CX + 2.05, CX + 5.75, KX1 - .65])):
        x0, x1, y0, y1 = KHAS_ROOMS[name]
        if name == 'tasbih':
            y1 = N1 - .65
        xs[0], xs[-1] = x0, x1
        st.box((x0, y0, KF + CEIL + .02), (x1, y1, KF + CEIL + .10), W, True)
        for i, (a, c) in enumerate(zip(xs, xs[1:])):
            field = rect(a + .10, c - .10, y0 + .10, y1 - .10)
            for q, (d, e, m) in enumerate(((.0, .32, VINE), (.40, .50, LAPIS), (.56, 9, STAR))):
                inner = P3['inset'](field, min(e, 9)) if e < 9 else None
                plate(st, P3['inset'](field, d), [inner] if inner else [], KF + CEIL - .012 - .004 * q, KF + CEIL + .03, m, False)
            for d in (.36, .53):
                sweep(st, P3['inset'](field, d), [(.03, KF + CEIL), (.03, KF + CEIL - .035), (.015, KF + CEIL - .05), (-.015, KF + CEIL - .05), (-.03, KF + CEIL - .035), (-.03, KF + CEIL)], LIME)
            b.put('Mumtaz | sunken ceiling rosette', (a + c) / 2, (y0 + y1) / 2, KF + CEIL + .0, s=.80, col=GUESS, part='8', sure='D')
        for x in xs[1:-1]:
            st.prism([(y0, KF + CEIL - .20), (y1, KF + CEIL - .20), (y1, KF + CEIL + .04), (y0, KF + CEIL + .04)], x - .12, x + .12, VINE)
            for s in (-1, 1):
                st.prism([(y0, KF + CEIL - .215), (y1, KF + CEIL - .215), (y1, KF + CEIL - .17), (y0, KF + CEIL - .17)], x + s * .12 - .02, x + s * .12 + .02, LIME)
    # the inside of both arcades, over the arches
    for p, q in (((CX + 4.4, N1 - .65), (CX - 4.4, N1 - .65)), ((KX1 - 1.8, F1), (KX0 + 1.8, F1))):
        m, L = frame(q, p, KF) if p[1] > KY0 + 5 else frame(p, q, KF), math.dist(p, q)
        run(st, m, 0, L, [(-.01, 4.44), (.012, 4.44), (.012, CEIL), (-.01, CEIL)], VINE)
        run(st, m, 0, L, [(0, CEIL - .16), (.05, CEIL - .12), (.11, CEIL - .05), (.11, CEIL), (0, CEIL)], LIME)
    leave(st, b, 'Khas Mahal inner mouldings', o, GUESS, '8', 'D')
    with b.unit('Palace floor inlay') as k:                         # coloured lines let into the marble floor
        for name, r in KHAS_ROOMS.items():
            x0, x1, y0, y1 = r
            parts = [(x0, x1)] if name not in ('tasbih', 'khwabgah', 'baithak') else [(x0, SX - (2.7 if name == 'baithak' else SW)), (SX + (2.7 if name == 'baithak' else SW), x1)]
            for a, c in parts:
                k.tileborder((a + c) / 2, (y0 + y1) / 2, KF - .001, c - a - .24, y1 - y0 - .24)
                nx, ny = max(1, int((c - a - 1.3) / 1.1)), max(1, int((y1 - y0 - 1.3) / 1.1))
                for i in range(nx):
                    for j in range(ny):
                        k.star_tile((a + c) / 2 + (i - (nx - 1) / 2) * 1.1, (y0 + y1) / 2 + (j - (ny - 1) / 2) * 1.1, KF + .003, .34, (k.ja, k.la)[(i + j) % 2], k.pearl)
        for s in (-1, 1):                                           # two lines along the channel, waves between them
            for d, m, w in ((IW + .03, k.ja, .02), (SW - .03, k.la, .02)):
                k.box(m, SX + s * d, (T0 + KY1) / 2, KF - .004, w, KY1 - T0 - .02, .008)
    b.put('Palace floor inlay', col=GUESS, part='8', sure='D')
    for name in ('end east', 'end west'):                           # pierced screens at both ends of the south room
        x0, x1, y0, y1, (h, ) = walls[name]
        screen(b, frame(((x0 + x1) / 2, (h['a'] + h['c']) / 2), ((x0 + x1) / 2, h['c']), KF), h['c'] - h['a'], h['head'] + 1.0, KHAS, '8')
    x0, x1, y0, y1, (h, ) = walls['east a']
    b.put('Palace stained window', KX1 - .5, (h['a'] + h['c']) / 2, KF + .72, pi / 2, .78, GUESS, '8', 'D')
    channel_water(b)


def channel_water(b):
    ring = [(SX + OUT, KY0), (SX + OUT, KY0 + .85), *BASIN[1:5], (SX + IW, T0 - .1), (SX + IW, KY1), (SX - IW, KY1), (SX - IW, T0 - .1), *BASIN[5:], BASIN[0], (SX - OUT, KY0 + .85), (SX - OUT, KY0)]
    b.water('Palace stream in the Khas Mahal', ring, WET, KHAS, '8', 'A')
    st = stone()                                                    # a lotus in the basin of the south room, just over the water
    x, y = SX, (BASIN[0][1] + BASIN[4][1]) / 2
    for n, (r, h, lift) in enumerate(((1.15, .10, .0), (.82, .17, .02), (.50, .24, .05))):
        for i in range(12):
            a, first = tau * (i + n / 2) / 12, len(st.v)
            for u, w, z in ((.30, .10, -.10), (.55, .20, .02), (.80, .19, .6), (1., .02, 1.)):
                st.v += [(x + r * u * cos(a) - s * r * w * sin(a), y + r * u * sin(a) + s * r * w * cos(a), WET + lift + h * z + .03 * abs(s)) for s in (-1, 0, 1)]
            for j in range(3):
                for q in range(2):
                    c = first + j * 3 + q
                    st.face((c, c + 1, c + 4, c + 3), W if n < 2 else LIME, False)
    lathe(st, [(.20, -.5), (.20, .12), (.26, .16), (.24, .22), (.10, .26), (.06, .34), (.0, .35)], x, y, WET, COPPER, 16, 8, .1)
    leave(st, b, 'lotus fountain', (x, y, WET), KHAS, '8', 'D')


# ---------------------------------------------------------------- the screen with the Scales of Justice

def pointed(r, n=24, z=0., tip=.10):
    """Half a circle that comes to a slight point, from right to left, in x and z."""
    return [(r * cos(pi * i / n), z + r * sin(pi * i / n) * (1 + tip * sin(pi * i / n) ** 6)) for i in range(n + 1)]


def cloud(k, x, z, s, flip, y):
    """A cloud as the court painters drew them: three curled heads on a trailing tail, white with a gilt edge."""
    def curl(cx, cz, r, start, turns, d=1):
        return [(x + flip * s * (cx + r * (1 - .72 * t) * cos(start + d * t * turns * tau)), z + s * (cz + r * (1 - .72 * t) * sin(start + d * t * turns * tau))) for t in (i / 14 for i in range(15))]
    for cx, cz, r in ((-.30, .02, .17), (0, .10, .22), (.29, .0, .16)):
        k.lat(k.w, x + flip * s * cx, y, z + s * cz, [(0, -r * s), (r * s * .72, -r * s * .72), (r * s, 0), (r * s * .72, r * s * .72), (0, r * s)], 14, 0, .22)
        ribbon(k, k.g, curl(cx, cz, r * .98, -.4, 1.35), .030 * s, .016 * s, y - .03 * s - .012)
    tail = [(x + flip * s * (.38 + .62 * t), z + s * (-.12 + .10 * sin(t * 5))) for t in (i / 10 for i in range(11))]
    ribbon(k, k.g, tail, .055 * s, .004, y - .006)
    ribbon(k, k.g, [(x + flip * s * (-.44 + .9 * t), z + s * (-.16 - .03 * sin(t * 9))) for t in (i / 12 for i in range(13))], .034 * s, .012 * s, y - .008)


def star(k, x, z, r, y, n=8):
    for i in range(n):
        petal(k, k.g, x, z, i * tau / n, r, r * .42, y, r * .14)


def lunette(b):
    """The gilded half-round over the screen: scales over a crescent among stars and clouds. Centre of the arch at 0, 0; it faces -y."""
    with b.unit('Palace scales of justice') as k:
        y, R = -.055, 1.44
        out, ring = pointed(R), pointed(R - .19)
        k.box(k.w, 0, 0, -.06, 3.42, .11, 1.78)                     # the slab; its edges stand in the wall
        sky = pointed(R - .30, 32)
        for p, q in zip(sky, sky[1:]):                              # a thin blue ground behind the emblem
            k.face(k.la, (0, y - .004, 0.), (q[0], y - .004, q[1]), (p[0], y - .004, p[1]))
        for a, w, m, d in ((R + .015, .05, k.w, .022), (R - .035, .024, k.g, .026), (R - .215, .024, k.g, .026), (R - .265, .05, k.w, .03)):
            pts = pointed(a, 32)
            inner = pointed(a - w, 32)
            for i in range(32):
                f0, f1 = [(p[0], y - d, p[1]) for p in (pts[i], pts[i + 1])], [(p[0], y - d, p[1]) for p in (inner[i], inner[i + 1])]
                k.face(m, f0[0], f1[0], f1[1], f0[1])
                for (e0, e1) in (f0, f1):
                    k.face(m, e0, e1, (e1[0], y, e1[2]), (e0[0], y, e0[2]))
        for i in range(17):                                         # a garland between two gilt lines
            a = pi * (i + .5) / 17
            r = R - .125
            x, z = r * cos(a), r * sin(a) * (1 + .10 * sin(a) ** 6)
            blossom(k, 3, x, z, .085, a, y - .004, k.ruby if i % 2 else k.la, k.pearl)
            for s in (-1, 1):
                e = a + s * .092
                petal(k, k.ja, r * cos(e), r * sin(e) * (1 + .10 * sin(e) ** 6), pi / 2 - a - s * pi / 2, .055, .03, y - .004)
        y -= .010
        # the balance: a hook in the crown, a swelling beam, two pans on three chains each
        k.rod(k.g, (0, y - .03, 1.13), (0, y - .03, .93), .010, n=8)
        ribbon(k, k.g, [(.035 * cos(t), 1.10 + .035 * sin(t)) for t in (i * tau / 10 for i in range(11))], .014, .014, y - .035)
        beam = [(-.60 + .1 * i, .885 + .035 * cos((i - 6) / 6 * pi)) for i in range(13)]
        for (x, z), (X, Z), i in zip(beam, beam[1:], range(12)):
            k.rod(k.g, (x, y - .035, z), (X, y - .035, Z), .012 + .012 * (1 - abs(i - 6) / 6), .012 + .012 * (1 - abs(i + 1 - 6) / 6), 10)
        k.oval(k.g, 0, y - .035, .92, .05, .03, .05, 12)
        petal(k, k.g, 0, .95, 0, .15, .035, y - .05, .008)
        for s in (-1, 1):
            k.oval(k.g, s * .60, y - .035, .855, .028, .024, .028, 10)
            for d in (-.185, .0, .185):
                k.rod(k.g, (s * .60, y - .035, .84), (s * .60 + d, y - .035 - (.03 if not d else 0), .47), .0055, n=5)
            i = len(k.F)
            k.lat(k.g, 0, 0, 0, [(0, -.105), (.07, -.098), (.14, -.065), (.19, -.012), (.205, .0), (.205, .014), (.185, .010), (.12, -.045), (0, -.075)], 28, 0, .28)
            k.rot(i, s * .60, y - .035, 0, .47)
            k.oval(k.g, s * .60, y - .035, .355, .016, .014, .022, 8)
        # the crescent, horns up, and what lies in it
        o, c = [(.335 * cos(t), .345 + .335 * sin(t)) for t in (pi * (1.06 + .5 * .88 * 0) + i * pi * .88 / 20 for i in range(21))], []
        for i in range(21):
            t = pi * 1.06 + i * pi * .88 / 20
            c.append((.285 * cos(t) * 1.13, .455 + .285 * sin(t) * 1.13))
        for i in range(20):
            mid = [((a[0] + d[0]) / 2, y - .034, (a[1] + d[1]) / 2) for a, d in ((o[i], c[i]), (o[i + 1], c[i + 1]))]
            k.face(k.g, (o[i][0], y, o[i][1]), (o[i + 1][0], y, o[i + 1][1]), mid[1], mid[0])
            k.face(k.g, mid[0], mid[1], (c[i + 1][0], y, c[i + 1][1]), (c[i][0], y, c[i][1]))
        star(k, 0, .36, .105, y - .012, 12)
        k.oval(k.g, 0, y - .025, .36, .030, .02, .030, 10)
        for x, z, s, f in ((-.86, .16, .30, 1), (.86, .16, .30, -1), (-.30, .66, .21, -1), (.30, .66, .21, 1), (-.55, 1.03, .22, 1), (.55, 1.03, .22, -1), (-.44, .10, .17, -1), (.44, .10, .17, 1)):
            cloud(k, x, z, s, f, y)
        rng = random.Random(12)
        spots = [(0, .66), (-.13, .80), (.13, .80), (-.31, 1.05), (.31, 1.05), (-.17, 1.18), (.17, 1.18), (-.80, .70), (.80, .70), (-.92, .42), (.92, .42), (-1.04, .26), (1.04, .26), (-.36, .52), (.36, .52), (-.84, .90),
                 (.84, .90), (-1.06, .08), (1.06, .08), (-.20, .08), (.20, .08), (-.66, .30), (.66, .30), (0, .08)]
        for x, z in spots:
            star(k, x, z, rng.uniform(.026, .045), y - .004, 6)
        for s in (-1, 1):                                           # suns in the corners over the round
            for d in range(24):
                petal(k, k.g, s * 1.36, 1.30, d * tau / 24, .25 if d % 2 else .17, .045, y - .004, .010)
            k.oval(k.g, s * 1.36, y - .010, 1.30, .085, .035, .085, 16)


def scales_of_justice(b):
    """The pierced screen stands across the stream in the thick wall, near its north face. The water runs under its small arches."""
    y, z, w = S1 - .28, KF, 2 * SW
    lunette(b)
    for r, d in ((0, 0), (pi, 0)):
        b.add(b.mesh('Palace scales of justice'), Matrix.Translation((SX, y, z + 2.95)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((1, 1, .92, 1)), KHAS, '8', 'A')      # a little flatter, to end below the vault
    b.meshes['Palace scroll screen'] = scroll_jali('Palace scroll screen', .96, 1.92, 11, 8)
    st = stone()
    n, sp = 5, w / 5
    holes = [hole(SX - SW + (i + .5) * sp - .22, SX - SW + (i + .5) * sp + .22, 'arch', 0, .12, .17, .06, .22) for i in range(n)]
    wall(st, (SX - SW - .03, y - .045), (SX + SW + .03, y - .045), .09, z, .44, holes, foot=-.32, flat=False)
    p, q = (SX - SW - .04, y), (SX + SW + .04, y)
    for g, (a, c) in ((1, (p, q)), (-1, (q, p))):                   # rails and stiles, the same on both faces
        m, L = frame(a, c, z), math.dist(p, q)
        run(st, m, 0, L, [(-.01, .42), (.075, .42), (.085, .45), (.085, .485), (.06, .50), (.06, .52), (-.01, .52)])
        run(st, m, 0, L, [(.055, .497), (.07, .50), (.07, .512), (.055, .516)], LIME)
        run(st, m, 0, L, [(-.01, 2.44), (.055, 2.44), (.075, 2.47), (.075, 2.50), (.05, 2.52), (.045, 2.86), (.07, 2.875), (.09, 2.90), (.09, 2.95), (-.01, 2.96)])
        run(st, m, 0, L, [(.045, 2.518), (.064, 2.524), (.064, 2.54), (.045, 2.546)], LIME)
        run(st, m, 0, L, [(.045, 2.838), (.064, 2.844), (.064, 2.858), (.045, 2.864)], LIME)
        for i in range(4):
            x = .04 + i * (w / 3)
            first = len(st.v)
            st.prism([(-.062, .50), (.0, .50), (.0, 2.46), (-.062, 2.46)], x - .06, x + .06)
            P3['panel'](st, x - .045, .60, x + .045, 2.36, -.062, -1, W, .014, .008)
            for h in (.56, 2.40):
                st.turn([(.042, 0), (.038, .010), (.018, .016), (.0005, .020)], (x, -.062, h), LIME, 16, (0, -1, 0))
            st.move(first, m)
    leave(st, b, 'frame of the scales screen', (SX, y, z), KHAS, '8', 'A')
    for i in range(3):
        b.add(b.meshes['Palace scroll screen'], Matrix.Translation((SX + (i - 1) * w / 3, y, z + .50)) @ Matrix.Diagonal((1, 1, 1.02, 1)), KHAS, '8', 'A')
    with b.unit('Palace frieze of tulips') as k:                    # between the pierced slabs and the round, .30 high
        for i in range(13):
            x = (i - 6) * .245
            blossom(k, (2, 0)[i % 2], x, .09, .13, 0, -.004, k.ruby if i % 2 else k.la, k.stone2)
            for s in (-1, 1):
                petal(k, k.ja, x, .02, s * .9, .12, .04, -.003)
            ribbon(k, k.ja, [(x, 0), (x, .09)], .008, .006, -.003)
            if i < 12:
                petal(k, k.g, x + .1225, .27, pi, .11, .05, -.003)
    for r, g in ((0, -1), (pi, 1)):
        b.put('Palace frieze of tulips', SX, y + g * .047, z + 2.545, r, col=KHAS, part='8', sure='D')


# ---------------------------------------------------------------- Musamman Burj

def musamman_burj(b):
    """Five open sides over the river: pierced slabs between columns, a shallow arch over each, eaves shared with the palace, the gilt dome."""
    o, half, ap = (BX, BY, KF), 3.5 * math.tan(pi / 8), 3.5
    st = stone()                                                    # one side, facing -y, from the middle of the tower
    y0, y1, w = -ap - .15, -ap + .15, 1.02
    L = half + .06
    st.box((-L, y0, -.02), (L, y1, .42), W, True)
    P3['panel'](st, -w, .10, w, .36, y0, -1, W, .04, .018)
    P3['panel'](st, -w, .10, w, .36, y1, 1, W, .04, .018)
    for s in (-1, 1):
        a, c = sorted((s * w, s * L))
        st.box((a, y0, .42), (c, y1, 5.0), W, True)
    st.box((-w, y0, 2.50), (w, y1, 2.80), W, True)
    top = crown(2.80, .62, .7)
    ar = arch_of(w - .20, .62, 0, 2.80, (-w, 2.80, w, top), .7)
    for y, out in ((y0, -1), (y1, 1)):
        arch_side(st, ar, y, out, W, LIME, -ap + out * .06, .7)
        surround(st, -w, w, .42, 2.50, y, out, .12)
        P3['panel'](st, -w + .03, top + .12, w - .03, 4.50, y, out, W, .05, .02)
    st.box((-w, -ap - .06, 2.80), (w, -ap + .06, top), W, False)
    st.box((-w, y0, top), (w, y1, 5.0), W, True)
    for y, out in ((y0, -1), (y1, 1)):
        run(st, Matrix.Translation((0, y, 0)) @ (Matrix.Identity(4) if out < 0 else Matrix.Rotation(pi, 4, 'Z')), -w, w, [(-.01, 2.52), (.05, 2.54), (.06, 2.58), (.06, 2.70), (.04, 2.74), (.04, 2.77), (-.01, 2.79)])
        run(st, Matrix.Translation((0, y, 0)) @ (Matrix.Identity(4) if out < 0 else Matrix.Rotation(pi, 4, 'Z')), -w, w, [(.055, 2.61), (.07, 2.615), (.07, 2.665), (.055, 2.67)], LIME)
    b.meshes['Palace side of the Burj'] = st.mesh('Palace side of the Burj')
    with b.unit('Palace spray over a Burj window') as k:            # inlay in the hollow of the arch, on both faces
        for r in (0, pi):
            j = len(k.F)
            plant(k, 0, 2.82, .56, 4, -.064, 2, True)
            k.rot(j, 0, -ap, r)
    b.meshes['Palace Burj column'] = column('Palace Burj column', 2.62, .19)
    for i in range(5):                                              # south, south-east, east, north-east, north
        m = Matrix.Translation(o) @ Matrix.Rotation(i * pi / 4, 4, 'Z')
        b.add(b.meshes['Palace side of the Burj'], m, KHAS, '8', 'A')
        b.add(b.mesh('Palace spray over a Burj window'), m, GUESS, '8', 'D')
        screen(b, m @ Matrix.Translation((0, -ap, .42)), 2 * w, 2.08, KHAS, '8', 'A')
        if i < 4:
            m = Matrix.Translation(o) @ Matrix.Rotation(i * pi / 4 + pi / 8, 4, 'Z')
            for d in (-1, 1):                                       # a column inside and one outside every corner
                b.add(b.meshes['Palace Burj column'], m @ Matrix.Translation((0, -(ap + d * .20) / cos(pi / 8), 0)), KHAS, '8', 'A')

    def octa(d, z, n=64):
        return [(x, y, z) for x, y in P3['around'](C.octagon(0, 0, 2 * d), (0, 0), [tau * (k + .5) / n for k in range(n)])]

    def ring(r, z, lobes=0, deep=0., n=192):
        return [(r * (1 - deep * (1 - abs(sin(lobes * a / 2)) ** .55)) * cos(a), r * (1 - deep * (1 - abs(sin(lobes * a / 2)) ** .55)) * sin(a), z) for a in (tau * (k + .5) / n for k in range(n))]
    st = stone()
    # sill round the foot (8.7 across, the measured size), floor, corner posts over the columns
    outer = [(x, y) for x, y in ((KX1 - BX - .02, -BW / 2), (BW / 2 * math.tan(pi / 8), -BW / 2), (BW / 2, -BW / 2 * math.tan(pi / 8)), (BW / 2, BW / 2 * math.tan(pi / 8)), (BW / 2 * math.tan(pi / 8), BW / 2), (KX1 - BX - .02, BW / 2))]
    for (o0, z0), (o1, z1), s in (((-.10, -.12), (0, -.10), W), ((0, -.10), (0, -.02), W), ((0, -.02), (-.05, .0), W), ((-.05, .0), (-.60, .02), W)):
        st.loft([[(x, y, z) for x, y in grown(outer, d)] for d, z in ((o0, z0), (o1, z1))], s)
    plate(st, grown(outer, -.55), [], -.10, .0, W)
    for i in range(4):
        a = i * pi / 4 - pi / 2 + pi / 8
        r = ap / cos(pi / 8)
        first = len(st.v)
        st.box((-.17, -.17, 2.60), (.17, .17, 5.0), W, False)
        for h in (3.5, 4.4):
            P3['panel'](st, -.12, h - .75, .12, h, .17, 1, W, .03, .012)
        st.move(first, Matrix.Translation((r * cos(a), r * sin(a), 0)) @ Matrix.Rotation(a - pi / 2, 4, 'Z'))
    # drum: eight sides, then sixteen, then round
    st.loft([octa(d, z, 192) for d, z in ((3.72, ROOF + .02), (3.55, ROOF + .16), (3.46, ROOF + .20), (3.46, ROOF + .62), (3.52, ROOF + .66), (3.52, ROOF + .74))] + [ring(3.30, ROOF + .78), ring(3.24, ROOF + .84)], W)
    st.loft([ring(r, ROOF + z) for r, z in ((3.24, .835), (3.31, .85), (3.31, .89), (3.20, .905))], LIME)
    R, H, base = 3.12, 3.95, ROOF + .90
    prof = [(.955, 0), (.985, .045), (1.012, .10), (1.03, .17), (1.035, .24), (1.02, .32), (.985, .40), (.93, .48), (.85, .56), (.745, .64), (.62, .71), (.49, .77), (.385, .815), (.32, .85), (.285, .885)]
    st.loft([ring(R * r, base + H * z, 28, .045 * min(1., z * 14) * min(1., (1 - z) * 5) + .004) for r, z in prof], COPPER)
    # the turned-over lotus on top and the finial of beads
    n = 96
    for r0, r1, z0, z1, m, q in ((.27, .50, .885, .835, COPPER, 16), (.24, .40, .895, .862, GOLD, 16)):
        first = len(st.v)
        for u in range(5):
            t = u / 4
            for i in range(n):
                a = tau * (i + .5) / n
                e = abs(sin(q * a / 2))
                rad = R * (r0 + (r1 - r0) * t * (.80 + .20 * e))
                st.v.append((rad * cos(a), rad * sin(a), base + H * (z0 + (z1 - z0) * t ** 1.8 + .018 * sin(pi * t))))
        for u in range(4):
            for i in range(n):
                j = first + u * n
                st.face((j + i, j + (i + 1) % n, j + n + (i + 1) % n, j + n + i), m, False)
    z = base + H * .90
    beads = [(.30 * R, -.02), (.27 * R, .06), (.20 * R, .11), (.13, .16), (.11, .22), (.20, .30), (.30, .42), (.30, .52), (.20, .66), (.09, .74), (.08, .80), (.16, .87), (.21, .96), (.16, 1.06), (.07, 1.12), (.06, 1.18), (.12, 1.24), (.145, 1.31), (.11, 1.39), (.05, 1.45),
             (.045, 1.52), (.075, 1.58), (.075, 1.64), (.03, 1.74), (.018, 2.0), (.0005, 2.25)]
    lathe(st, beads, 0, 0, z, GOLD, 32)
    leave(st, b, 'dome of the Musamman Burj', (0, 0, 0), KHAS, '8', 'B').matrix_world = Matrix.Translation(o)
    st = stone()                                                    # inside: from eight sides to a round vault, and the flat wall towards the palace
    q = [tuple(p) for p in C.octagon(0, 0, 2 * (ap - .15))]
    vault(st, q, CEIL - .35, 2.15, gores=16, paint=VINE)
    A, low = (ap - .15) * .96, 2.15 * .26
    x = KX1 - BX - .02
    cut = [(yy, CEIL - .35 + low + (2.15 - low) * math.sqrt(max(0., 1 - (x * x + yy * yy) / A / A))) for yy in (math.sqrt(A * A - x * x) * .985 * cos(pi * i / 16) for i in range(17))]
    st.loft([[(x - d, yy, h) for yy, h in [(-3.1, HIGH - .05), (3.1, HIGH - .05), *[(v, max(h, HIGH - .05)) for v, h in cut]]] for d in (0, .10)], VINE, caps=(True, True))
    leave(st, b, 'vault of the Musamman Burj', (0, 0, 0), GUESS, '8', 'D').matrix_world = Matrix.Translation(o)


# ---------------------------------------------------------------- Hammam

BATH = 'River palaces/Hammam'
BATHG = 'Supposition/Hammam fittings'
LINING, SPRING, BROOF = .20, 3.42, 4.62                             # thickness of the marble lining, springing of the vaults, roof over the floor


def ry(d): return HY1 - d
def rx(d): return HX0 + d


# (first room, second room, axis of the way, from, to, kind, height of the head or the springing line, rise)
LINKS = [
    ('hot', 'hot bath', 'y', rx(8.35), rx(11.35), 'arch', 2.05, 1.0), ('hot bath', 'out', 'y', rx(8.9), rx(10.9), 'window', 1.1, 2.7), ('out', 'hot', 'y', rx(9.35), rx(10.45), 'door', 2.1, 0),
    ('hot', 'passage', 'x', ry(10.3), ry(9.2), 'door', 2.1, 0), ('passage', 'middle', 'x', ry(10.3), ry(9.2), 'door', 2.1, 0), ('entrance', 'passage', 'y', rx(15.1), rx(16.2), 'door', 2.1, 0),
    ('middle', 'middle bath', 'y', rx(20.25), rx(23.05), 'arch', 2.05, .95), ('middle bath', 'out', 'y', rx(20.75), rx(22.55), 'window', 1.1, 2.6), ('middle', 'stream', 'x', ry(10.3), ry(9.2), 'door', 2.1, 0),
    ('stream', 'river', 'x', ry(7.6), ry(6.5), 'door', 2.1, 0), ('stream', 'river', 'x', ry(13.5), ry(12.4), 'door', 2.1, 0), ('river', 'river bath', 'y', rx(34.0), rx(36.4), 'arch', 2.05, .85),
    ('river', 'out', 'x', ry(13.65), ry(12.15), 'window', .75, 2.65), ('river', 'out', 'x', ry(10.75), ry(9.25), 'window', .75, 2.65), ('river', 'out', 'x', ry(7.85), ry(6.35), 'window', .75, 2.65),
    ('porch', 'stream', 'y', SX - 1.0, SX + 1.0, 'arch', 2.0, .75), ('west', 'porch', 'x', ry(18.2), ry(17.1), 'door', 2.1, 0), ('porch', 'east', 'x', ry(18.2), ry(17.1), 'door', 2.1, 0),
    ('entrance', 'west', 'x', ry(18.0), ry(16.9), 'door', 2.1, 0), ('out', 'west', 'y', rx(21.1), rx(22.2), 'door', 2.1, 0), ('out', 'east', 'y', rx(35.9), rx(37.0), 'window', .9, 2.2), ('east', 'out', 'x', ry(18.2), ry(17.1), 'window', .9, 2.2),
    ('out', 'furnace', 'x', ry(3.6), ry(2.6), 'door', 2.0, 0), ('out', 'furnace', 'x', ry(10.2), ry(9.2), 'door', 2.0, 0), ('out', 'entrance', 'y', rx(16.0), rx(17.0), 'door', 2.0, 0),
]


def link_hole(link):
    a, c, kind, h, rise = link[3], link[4], link[5], link[6], link[7]
    if kind == 'arch':
        return hole(a, c, 'arch', 0, h, rise, .26, .8)
    return hole(a, c, 'window', h, rise) if kind == 'window' else hole(a, c, 'door', 0, h)


def bath_links(name):
    """Openings of a room on its north, east, south and west side."""
    out = [[], [], [], []]
    for link in LINKS:
        first, second, axis = link[:3]
        if first == name:
            out[1 if axis == 'x' else 0].append(link_hole(link))
        if second == name:
            out[3 if axis == 'x' else 2].append(link_hole(link))
    return out


def outer_line(link, first):
    """Where the way through the wall meets the outer face."""
    if link[2] == 'x':
        return HX1 if first else HX0
    y = (link[3] + link[4]) / 2
    return HY1 if first else HA if y < HB else HC if y < HD else HY0


def tunnels(st):
    """Jambs and heads of the doors between the linings of two rooms, or of a room and the outer wall."""
    for link in LINKS:
        a, c, axis, u0, u1, kind, h, rise = link
        i = 0 if axis == 'x' else 1
        lo = ROOMS[a][1 + 2 * i] + LINING if a != 'out' else outer_line(link, False) + .30
        hi = ROOMS[c][2 * i] - LINING if c != 'out' else outer_line(link, True) - .30
        if hi - lo < .02:
            continue
        lo, hi = lo - .02, hi + .02
        head = crown(h, rise, .8) - .1 if kind == 'arch' else rise if kind == 'window' else h
        sill = h if kind == 'window' else 0.
        for x0, x1, z0, z1 in ((u0 - .15, u0, 0, head + .15), (u1, u1 + .15, 0, head + .15), (u0, u1, head, head + .15), *([(u0, u1, -.05, sill)] if sill else [])):
            p, q = ((lo, x0), (hi, x1)) if axis == 'x' else ((x0, lo), (x1, hi))
            st.box((*p, HF + z0), (*q, HF + z1), W, True)


def hammam(b):
    o = ((HX0 + HX1) / 2, (HY0 + HY1) / 2, HF)
    lining, dressing = stone(), stone()
    for i, (name, r) in enumerate(ROOMS.items()):
        links = bath_links(name)
        ring = rounded(r) if name in ROUND else [p for p, _q in room_sides(r)]
        plain = name in ('furnace', 'passage')
        slot = LIME if plain else W
        big = name in ('middle', 'hot', 'river')
        spring = SPRING if big or name in ('hot bath', 'middle bath', 'river bath', 'porch') else 3.1
        n = len(ring)
        for j in range(n):
            p, q = ring[j], ring[(j + 1) % n]
            if math.dist(p, q) < 1e-3:
                continue
            side = None
            if name in ROUND:                                       # only the two long sides have openings
                side = 0 if j == n - 1 else 2 if j == n // 2 - 1 else None
            else:
                side = j
            holes = links[side] if side is not None else []
            if name == 'porch' and side == 2:                       # open to the south through three arches, see below
                continue
            bays = recesses(name, side)
            wall(lining, p, q, LINING, HF, spring + .02, holes + bays, slot, W if plain else LIME)
            if plain:
                continue
            dress(b, dressing, p, q, HF, holes + bays, BATHG, '10', i * 3 + j, spring - .42, spring, 'Hammam | floral dado', False if spring > 3 else None, (VINE, STAR)[i % 2])
        eye = {'middle': .42, 'hot': .38, 'river': .38}.get(name)
        top = 1.42 if big else .95 if spring > 3.2 else .85
        vault(dressing, ring[::-1], HF + spring, top, eye, 24 if big else 16, (VINE, STAR)[(i + 1) % 2], W if not plain else LIME)
    tunnels(lining)
    leave(lining, b, 'Hammam walls of the rooms', o, BATH, '10', 'A')
    leave(dressing, b, 'Hammam vaults and mouldings', o, BATHG, '10', 'D')
    recess_backs(b)
    bath_outside(b, o)
    bath_waters(b)
    bath_floors(b)


def recesses(name, side):
    """The broad shallow bays in the walls of the middle and the hot room (they are on the drawn plan)."""
    if name == 'middle' and side == 2:
        x = rx(21.75)
        return [hole(x - 1.55, x + 1.55, 'arch', 0, 2.0, 1.0, .26, .8)]
    if name == 'hot' and side == 3:
        y = ry(9.85)
        return [hole(y - 1.05, y + 1.05, 'arch', 0, 1.95, .85, .26, .8)]
    return []


def recess_backs(b):
    """The bay in the south wall of the middle room is a marble seat under a coloured window; the one in the hot room holds the heating wall."""
    st = stone()
    x0, x1, y0, y1 = ROOMS['middle']
    x, y = rx(21.75), y0 - LINING
    for a, c, d, e, z0, z1 in ((x - 1.60, x - 1.55, y - .75, y, 0, 3.2), (x + 1.55, x + 1.60, y - .75, y, 0, 3.2), (x - 1.6, x + 1.6, y - .80, y - .75, 0, 3.2), (x - 1.6, x + 1.6, y - .8, y, 3.15, 3.2)):
        st.box((a, d, HF + z0), (c, e, HF + z1), W, True)
    st.box((x - 1.55, y - .75, HF), (x + 1.55, y + .02, HF + .40), W, True)
    st.loft([[(u, v, HF + h) for u, v in ((x - 1.55, y - .75), (x + 1.55, y - .75), (x + 1.55, y + e), (x - 1.55, y + e))] for e, h in ((.02, .40), (.06, .41), (.07, .44), (.05, .47), (.0, .475))], W, caps=(False, True))
    m = frame((x + 1.55, y - .75), (x - 1.55, y - .75), HF)         # its back wall faces north
    for i in range(3):
        b.add(b.mesh('Palace niche wide'), m @ Matrix.Translation((.52 + i * 1.03, 0, .72)), BATHG, '10', 'D')
        b.add(b.mesh(f'Palace vase wide {i}'), m @ Matrix.Translation((.52 + i * 1.03, 0, .72)), BATHG, '10', 'D')
    # the heating wall: a copper boiler face behind a marble grille, warmed from the furnace room
    x0, x1, y0, y1 = ROOMS['hot']
    x, y = x0 - LINING, ry(9.85)
    st.box((ROOMS['furnace'][1] + .1, y - 1.10, HF), (x, y - 1.05, HF + 3.1), W, True)
    st.box((ROOMS['furnace'][1] + .1, y + 1.05, HF), (x, y + 1.10, HF + 3.1), W, True)
    st.box((ROOMS['furnace'][1] + .1, y - 1.1, HF + 3.05), (x, y + 1.1, HF + 3.1), W, True)
    st.box((x - .95, y - 1.05, HF), (x - .85, y + 1.05, HF + 3.1), W, True)
    st.box((x - .95, y - 1.05, HF), (x + .02, y + 1.05, HF + .55), W, True)
    leave(st, b, 'Hammam recesses', ((HX0 + HX1) / 2, (HY0 + HY1) / 2, HF), BATH, '10', 'B')
    with b.unit('Palace boiler front') as k:                        # faces -y; a copper cauldron in a round-headed marble frame, taps, a gilt rose
        k.arch(k.w, 0, 0, 0, 1.36, .55, .62, 1.62, .16, 0, k.iv)
        for s in (-1, 1):
            k.box(k.w, s * .82, 0, 0, .28, .20, 1.72)
        k.box(k.w, 0, 0, 1.60, 1.94, .24, .14)
        k.lat(k.cu, 0, .10, .62, [(0, -.62), (.40, -.55), (.62, -.25), (.66, .05), (.60, .30), (.42, .46), (.40, .52)], 32, 0, .30)
        for i in range(16):
            a = i * tau / 16
            k.oval(k.cu, .56 * cos(a), -.10 + .04, .62 + .46 * sin(a), .022, .02, .022, 6)
        for s in (-1, 1):
            k.rod(k.g, (s * .34, -.10, .30), (s * .34, -.30, .26), .022, .016, 8)
            k.oval(k.g, s * .34, -.13, .34, .035, .03, .035, 8)
        blossom(k, 3, 0, .74, .20, 0, -.115, k.g, k.cu)
    b.put('Palace boiler front', x - .72, y, HF + .55, pi / 2, .95, BATHG, '10', 'D')


def bath_outside(b, o):
    """White plaster over red stone: panelled walls, three arches to the south, eaves, slim merlons, and low domes with skylights on the roof."""
    st, t = stone(), .30
    ring = PART['10']['shape']
    ring = ring if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(ring, ring[1:] + ring[:1])) > 0 else ring[::-1]
    walk = list(zip(ring, ring[1:] + ring[:1]))
    pan = P3['panel']
    bx = [SX - 1.72, SX + 1.72]
    xs = [ROOMS['porch'][0] + .1, *bx, ROOMS['porch'][1] - .1]      # the three arches of the porch
    for p, q in walk:
        L, i = math.dist(p, q), 0 if abs(p[0] - q[0]) > .01 else 1
        out = []
        for link in LINKS:
            if 'out' not in link[:2]:
                continue
            first = link[1] == 'out'
            line = outer_line(link, first)
            if (link[2] == 'y') == (i == 0) and abs(line - p[1 - i]) < .01 and min(p[i], q[i]) < link[3] and link[4] < max(p[i], q[i]):
                out.append(link_hole(link))
        south = i == 0 and abs(p[1] - HY0) < .01
        H = HTOP - 1.0
        if south:                                                   # the wall left and right of the porch
            wall(st, p, (xs[0], p[1]), t, HF, H, [h for h in out if h['c'] < xs[0]], LIME, LIME)
            wall(st, (xs[-1], p[1]), q, t, HF, H, [h for h in out if h['a'] > xs[-1]], LIME, LIME)
        else:
            wall(st, p, q, t, HF, H, out, LIME, LIME)
        first, u = len(st.v), along(p, q)                           # sunk-looking fields between the openings, in three rows
        busy = sorted([tuple(sorted((u(h['a']) - .3, u(h['c']) + .3))) for h in out] + ([(u(xs[0]) - .1, u(xs[-1]) + .1)] if south else []))
        cur = .18
        for a, c in [*busy, (L - .18, L)]:
            if a - cur > .5:
                n = max(1, round((a - cur) / 2.0))
                for j in range(n):
                    e, f = cur + (a - cur) * j / n + .06, cur + (a - cur) * (j + 1) / n - .06
                    for z0, z1 in ((.30, 1.5), (1.68, 2.9)):
                        pan(st, e, z0, f, z1, 0, -1, LIME, .06, .024)
            cur = c
        n = max(1, round(L / 2.4))
        for j in range(n):
            pan(st, L * j / n + .10, 3.12, L * (j + 1) / n - .10, 3.85, 0, -1, LIME, .06, .024)
        st.move(first, frame(p, q, HF))
    # the porch: arches on two columns, whose foot stands beside the basin
    z = HF
    first = len(st.v)
    rises, top = (.95, 1.25, .95), crown(2.25, 1.25)
    for (a, c), r in zip(zip(xs, xs[1:]), rises):
        e = .24
        cusped(st, (a + c) / 2, (c - a) / 2 - e, 2.25, r, (c - a) / 2, top, HY0 + .02, HY0 + .62, LIME, LIME)
    st.box((xs[0], HY0 + .02, top), (xs[-1], HY0 + .62, HTOP - 1.0), LIME, True)
    for x, s in ((xs[0], 1), (xs[-1], -1)):
        a, c = sorted((x - .02 * s, x + s * .26))
        st.box((a, HY0 + .04, 0), (c, HY0 + .60, 2.25), LIME)
    st.move(first, Matrix.Translation((0, 0, z)))
    b.meshes['Palace bath column'] = column('Palace bath column', 2.25, .19)
    for x in bx:
        b.add(b.meshes['Palace bath column'], Matrix.Translation((x, HY0 + .32, HF)), BATH, '10', 'B')
    # cornice, roof with the holes of the skylights, parapet
    h = HF + HTOP - 1.0
    sweep(st, ring, [(-.02, h - .52), (.04, h - .52), (.06, h - .48), (.06, h - .44), (.02, h - .42)], LIME)
    sweep(st, ring, [(-.02, h - .14), (.05, h - .12), (.10, h - .04), (.16, h - .02), (.16, h + .05), (.10, h + .08), (-.05, h + .10)], LIME)
    eyes = {n: centre(n) for n in ('middle', 'hot', 'river')}
    plate(st, ring, [C.octagon(*c, 1.1) for c in eyes.values()], h - .12, h, LIME)
    sweep(st, ring, [(-.0, h + .05), (.0, h + .42), (.03, h + .44), (.03, h + .50), (-.30, h + .50), (-.30, h - .02)], LIME)
    for name in ROOMS:                                              # shallow domes: the vaults show through the roof
        if name in ('furnace', 'passage', 'stream', 'porch', 'entrance'):
            continue
        x0, x1, y0, y1 = ROOMS[name]
        a, c = (x1 - x0) / 2 * .92, (y1 - y0) / 2 * .92
        eye = .60 if name in eyes else .0
        peak = .52 if name in eyes else .34
        cx, cy = centre(name)
        st.loft([[(cx + (a * k + eye * (1 - k)) * cos(w), cy + (c * k + eye * (1 - k)) * sin(w), h - .02 + e) for w in (tau * i / 48 for i in range(48))] for k, e in ((1., 0), (1., .06), (.93, .13), (.80, .26 * peak / .5), (.60, .38 * peak / .5), (.35, .46 * peak / .5), (.12, .50 * peak / .5), (0.0, peak))],
                LIME, caps=(False, not eye))
    leave(st, b, 'Hammam outer walls and roof', o, BATH, '10', 'A', white=True)
    with b.unit('Palace skylight') as k:                            # an eight-sided lantern of coloured glass over each eye
        for i in range(8):
            a, c = pi / 8 + i * pi / 4, pi / 8 + (i + 1) * pi / 4
            p, q = (.52 * cos(a), .52 * sin(a)), (.52 * cos(c), .52 * sin(c))
            k.rod(k.iv, (*p, 0), (*p, .46), .045, n=8)
            k.face('Palace glass ' + ('amber', 'ruby', 'blue', 'green')[i % 4], (*p, .06), (*q, .06), (*q, .42), (*p, .42))
            k.face('Palace glass clear', (*p, .46), (*q, .46), (.0, .0, .70))
            k.rod(k.iv, (*p, .46), (0, 0, .70), .022, n=6)
        k.ring_floor(.0, .62, .46, .07, k.iv)
        k.ring_floor(.42, .60, .46, .06, k.iv)
        k.fin(0, 0, .68, .30)
    for c in eyes.values():
        b.put('Palace skylight', *c, h + .48, 0, .9, BATH, '10', 'B')
    m = P3['merlon_mesh']('Palace slim merlon', .42, HTOP - (HTOP - 1.0 + .49), -.11, .11, [material('Lime')], False)
    m.attributes['qm_carved'].data.foreach_set('value', [0.] * len(m.polygons))
    for p, q in walk:
        L = math.dist(p, q)
        n = max(2, round(L / .93))
        for j in range(n):
            b.add(m, frame(p, q, h + .49) @ Matrix.Translation((L * (j + .5) / n, .15, 0)), BATH, '10', 'B')
    b.meshes['Palace plaster bracket'] = bracket('Palace plaster bracket', .60, .42, .12, LIME)
    me = b.meshes['Palace plaster bracket']
    me.attributes['qm_carved'].data.foreach_set('value', [0.] * len(me.polygons))
    st = stone()                                                    # eaves over the porch only
    a, c, y = xs[0] - .9, xs[-1] + .9, HY0
    st.prism([(y + .04, h - .16), (y - .10, h - .18), (y - .80, h - .42), (y - .84, h - .41), (y - .84, h - .35), (y - .80, h - .33), (y + .04, h - .06)], a, c, LIME, True)
    leave(st, b, 'Hammam porch eaves', o, BATH, '10', 'B', white=True)
    for j in range(11):
        b.add(me, Matrix.Translation((a + .15 + j * (c - a - .3) / 10, y, h - .28)), BATHG, '10', 'D')
    with b.unit('Palace red steps') as k:                           # from the court up to the doors, 1.2 m
        rise = HF - LOWER
        for i in range(6):
            H = rise * (6 - i) / 7
            k.box(k.b, 0, -(i + .5) * .32, -.15, 1.7, .33, H + .15)
            k.box(k.a, 0, -(i + .5) * .32 - .012, H - .05, 1.76, .35, .05)
        for s in (-1, 1):
            k.box(k.b, s * .98, -.98, -.15, .24, 1.98, .60)
    for x, y, r in ((rx(9.9), HA, 0), (rx(16.5), HC, 0), (HX0, ry(3.1), -pi / 2), (HX0, ry(9.7), -pi / 2)):
        b.put('Palace red steps', x, y, LOWER, r, col=BATHG, part='10', sure='D')
    for link in LINKS:                                              # coloured windows and timber doors in the outer openings
        if 'out' not in link[:2]:
            continue
        first = link[1] == 'out'
        line, mid = outer_line(link, first), (link[3] + link[4]) / 2
        inward = -1 if first else 1
        x, y = (line + inward * .22, mid) if link[2] == 'x' else (mid, line + inward * .22)
        turn = {('x', True): -pi / 2, ('x', False): pi / 2, ('y', True): 0, ('y', False): pi}[link[2], first]
        if link[5] == 'window':
            w, hh = link[4] - link[3], link[7] - link[6]
            b.add(b.mesh('Palace stained window'), Matrix.Translation((x, y, HF + link[6])) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Diagonal((w / 1.5, 1, hh / 1.9, 1)), BATHG, '10', 'D')
        else:
            b.put('Palace bath door', x, y, HF, turn, (link[4] - link[3]) / 1.1, BATHG, '10', 'D')


def bath_door(b):
    with b.unit('Palace bath door') as k:                           # two leaves of teak, 1.1 x 2.1, a little open
        for s in (-1, 1):
            i = len(k.F)
            k.box(k.wood, -s * .272, 0, .02, .535, .05, 2.05)
            for z, h in ((.12, .50), (.72, .34), (1.16, .78)):
                k.frame(k.wood, -s * .272, -.032, z, .43, h, .05, .03)
                k.frame(k.wood, -s * .272, .032, z, .43, h, .05, .03)
                star(k, -s * .272, z + h / 2, .10, -.028, 8)
            for z in (.06, .66, 1.10, 1.98):
                for q in range(6):
                    k.oval(k.cu, -s * (.05 + q * .088), -.034, z, .013, .010, .013, 6)
            k.rot(i, s * .545, 0, s * (.0 if s > 0 else .55))


def bath_waters(b):
    """Water in the basins, and what it runs from."""
    def sheet(name, ring, z): b.water('Palace ' + name, ring, z, BATH, '10', 'B')
    m, h, r, p = (centre(n) for n in ('middle', 'hot', 'river', 'river bath'))
    x0, x1, y0, y1 = ROOMS['stream']
    sheet('stream in the bath', rect(SX - CHANNEL, SX + CHANNEL, y0 - .1, HY1), WET)
    sheet('water of the porch', rect(SX - 1.6, SX + 1.6, HY0, ROOMS['porch'][3] - .6), WET)
    sheet('water of the hot room', square(h, .85), HF - .06)
    sheet('water of the plunge bath', square(centre('hot bath'), 1.55, 1.3), HF - .10)
    sheet('water of the small basin', square(centre('middle bath'), .7, .5), HF - .04)
    sheet('water of the river room', square(r, .65, 1.05), HF - .02)
    sheet('water of the deep basin', square(p, .85), HF - .16)
    st, n = stone(), 96                                             # the middle basin: a many-petalled marble bowl on its platform, 1.9 m wide
    z = HF + .22

    def bowl(rad, h, deep): return [(m[0] + rad * (1 - deep * (1 - abs(sin(8 * a)) ** .6)) * cos(a), m[1] + rad * (1 - deep * (1 - abs(sin(8 * a)) ** .6)) * sin(a), z + h) for a in (tau * (k + .5) / n for k in range(n))]
    st.loft([bowl(*q) for q in ((1.02, -.02, .04), (1.05, .05, .05), (1.0, .10, .06), (.94, .13, .07), (.95, .22, .08), (1.0, .30, .08), (1.04, .34, .07), (1.02, .365, .07), (.95, .37, .07), (.90, .34, .09), (.80, .20, .11), (.55, .10, .10), (.0005, .07, 0))], W)
    st.loft([bowl(*q) for q in ((1.045, .345, .07), (1.055, .352, .07), (1.045, .362, .07))], LIME)
    lathe(st, [(.20, .06), (.16, .12), (.10, .16), (.09, .30), (.17, .38), (.22, .44), (.20, .47), (.07, .48), (.05, .56), (.075, .60), (.0005, .64)], *m, z, W, 32, 8, .12)
    lathe(st, [(.225, .435), (.232, .445), (.222, .455)], *m, z, LIME, 32, 8, .12)
    leave(st, b, 'basin of the middle room', (*m, HF), BATH, '10', 'B')
    me = [(m[0] + .86 * cos(tau * k / 48), m[1] + .86 * sin(tau * k / 48)) for k in range(48)]
    sheet('water of the middle basin', me, z + .285)
    with b.unit('Palace jets') as k:                                # thin arcs from the spout
        for j in range(8):
            a = j * tau / 8

            def q(t): return .60 * t * cos(a), .60 * t * sin(a), .60 + .75 * t - 1.09 * t * t
            for i in range(9):
                k.rod(k.water, q(i / 9), q((i + 1) / 9), .0075, .006, 5)
    b.put('Palace jets', *m, z, col=BATHG, part='10', sure='D')
    b.put('Palace jets', *r, HF - .16, s=.9, col=BATHG, part='10', sure='D')
    st = stone()                                                    # a small lotus spout in the other basins
    lathe(st, [(.15, -.5), (.15, .02), (.21, .08), (.24, .13), (.10, .16), (.05, .22), (.0005, .24)], 0, 0, 0, W, 32, 8, .14)
    b.meshes['Palace small spout'] = st.mesh('Palace small spout')
    for c, zz in ((r, HF + .0), (p, HF - .14), (h, HF - .04), ((SX, HY0 + 1.9), WET + .02)):
        b.add(b.meshes['Palace small spout'], Matrix.Translation((*c, zz)), BATH, '10', 'B')


def steam(b):
    """Warm air that catches the light from the eye of the vault, in the hot room only."""
    m = bpy.data.materials.new('Palace steam')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    air, out = nt.nodes.new('ShaderNodeVolumeScatter'), nt.nodes.new('ShaderNodeOutputMaterial')
    air.inputs['Density'].default_value, air.inputs['Anisotropy'].default_value = .035, .35
    nt.links.new(air.outputs[0], out.inputs['Volume'])
    x0, x1, y0, y1 = ROOMS['hot']
    lo, hi = (x0 + .03, y0 + .03, HF + .02), (x1 - .03, y1 - .03, HF + SPRING + .3)
    v = [(x, y, z) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
    me = bpy.data.meshes.new('Palace steam')
    me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m)
    b.add(me, Matrix.Identity(4), BATHG, '10', 'D')


def bath_floors(b):
    """Floors inlaid with coloured flowers, as every visitor wrote."""
    with b.unit('Palace Hammam floor inlay') as k:
        for name, (x0, x1, y0, y1) in ROOMS.items():
            if name in ('furnace', 'stream', 'porch', *ROUND):
                continue
            k.tileborder((x0 + x1) / 2, (y0 + y1) / 2, HF - .001, x1 - x0 - .24, y1 - y0 - .24)
        x0, x1, y0, y1 = ROOMS['stream']
        for s in (-1, 1):
            for d, mt in ((.06, k.ja), (.15, k.ruby), (.24, k.ja)):
                k.box(mt, SX + s * (CHANNEL + d), (y0 + y1) / 2, HF - .004, .022, y1 - y0 - .1, .008)

        c = centre('middle')                                        # on the steps of the platform
        for a, z, m1, m2 in ((2.02, HF + .11, k.ja, k.la), (1.42, HF + .22, k.la, k.ruby)):
            for i in range(4):
                j = len(k.F)
                k.box(m1, 0, a, -.004, 2 * a - .1, .03, .008)
                n = int(2 * a / .30)
                for q in range(n):
                    x = (q - (n - 1) / 2) * .30
                    k.face(m2 if q % 2 else m1, (x - .10, a - .13, .003), (x, a - .19, .003), (x + .10, a - .13, .003), (x, a - .07, .003))
                k.rot(j, *c, i * pi / 2, z)
        for i in range(16):                                         # rays of flowers round the basin itself
            a = i * tau / 16
            j = len(k.F)
            for d, m in ((-.32, k.ruby), (.32, k.ruby), (0, k.la)):
                e = .30
                k.face(m, (0, 1.10, .003), (sin(d) * .10 + .05, 1.24, .003), (sin(d) * e, 1.10 + e * cos(d), .003 + .001 * (d == 0)), (sin(d) * .10 - .05, 1.24, .003))
            k.rot(j, *c, a, HF + .22)
    b.put('Palace Hammam floor inlay', col=BATHG, part='10', sure='D')

    def flat(k):                                                    # lay what was drawn upright on the floor
        for i in range(len(k.F)):
            k.F[i] = tuple((u, w, .002 - v * .5) for u, v, w in k.F[i])
    for i, sort in enumerate((0, 2, 4)):
        with b.unit(f'Palace floor plant {i}') as k:
            plant(k, 0, -.36, .74, sort, 0, 1, True, .9)
            flat(k)
    with b.unit('Palace floor rose') as k:
        blossom(k, 3, 0, 0, .36, 0, 0, k.la, k.pearl)
        for q in range(8):
            petal(k, k.ruby, 0, 0, (q + .5) * pi / 4, .33, .05, .002)
        flat(k)
    for name, inner, gap in (('middle', 2.35, .98), ('hot', 1.25, .98), ('river', 1.45, 1.1)):
        x0, x1, y0, y1 = ROOMS[name]
        c = centre(name)
        nx, ny = int((x1 - x0 - 1.1) / gap), int((y1 - y0 - 1.1) / gap)
        for i in range(nx):
            for j in range(ny):
                dx, dy = (i - (nx - 1) / 2) * gap, (j - (ny - 1) / 2) * gap
                if max(abs(dx), abs(dy)) > inner + .1:
                    r = (0 if dy > 0 else pi) if abs(dy) >= abs(dx) else (-pi / 2 if dx > 0 else pi / 2)
                    b.put('Palace floor rose' if (i + j) % 2 else f'Palace floor plant {(i + 2 * j) % 3}', c[0] + dx, c[1] + dy, HF, r, col=BATHG, part='10', sure='D')


# ---------------------------------------------------------------- the terrace

TERR = 'River palaces/Terrace'
TERRG = 'Supposition/Terrace'


def terrace(b):
    marble_balustrade(b)
    red_screens(b)
    ranges(b)


def marble_balustrade(b):
    """Solid slabs of white marble along the river, 4 gaz long, with a lobed cartouche on the inside and lotus buds on the posts.
    They stand against the inner side of the wall's own parapet."""
    w, H = 4 * G, .98
    st = stone()
    st.box((-w / 2, -.09, 0), (w / 2, .12, H - .10), W, True)
    st.prism([(-.09, 0), (-.15, 0), (-.15, .09), (-.12, .12), (-.09, .13)], -w / 2, w / 2)
    st.prism([(-.09, H - .19), (-.12, H - .17), (-.15, H - .12), (-.15, H - .05), (-.11, H), (.13, H), (.14, H - .10), (.10, H - .12)], -w / 2, w / 2)
    a = arch_of(.95, .24, 0, .50, (-1.24, .50, 1.24, .80), .30)
    first = len(st.v)                                               # a lobed field: the arch and its mirror image
    arch_side(st, a, -.092, -1, W, LIME, None, .30)
    st.v[first:] = [(x, y, .5 + .82 * (z - .5)) for x, y, z in st.v[first:]]      # clear of the coping
    top = st.v[first:]
    nf = len(st.f)
    n0 = len(st.v)
    st.v += [(x, y, 1.0 - z) for x, y, z in top]
    for idx, slot in [(st.f[i], st.slot[i]) for i in range(nf) if min(st.f[i]) >= first]:
        st.face(tuple(i - first + n0 for i in reversed(idx)), slot, False)
    for s in (-1, 1):
        P3['panel'](st, s * 1.44 - .12, .18, s * 1.44 + .12, .76, -.09, -1, W, .03, .012)
    b.meshes['Palace balustrade'] = st.mesh('Palace balustrade')
    with b.unit('Palace balustrade flowers') as k:
        blossom(k, 3, 0, .50, .15, 0, -.118 + .03, k.ruby, k.pearl)
        for s in (-1, 1):
            pts = [(s * (.12 + .62 * t), .50 + .07 * sin(t * 7)) for t in (i / 10 for i in range(11))]
            ribbon(k, k.ja, pts, .010, .005, -.0885)
            for i in range(1, 10):
                petal(k, k.ja if i % 2 else k.olive, *pts[i], s * pi / 2 + (1 if i % 2 else -1) * .8, .11, .045, -.0895)
            blossom(k, 0, *pts[-1], .10, s * pi / 2, -.09, k.la, k.stone2)
        k.box(k.w, 0, -.05, .06, .05, .05, .05)
    st = stone()
    st.box((-.12, -.17, 0), (.12, .14, H + .06), W, False)
    P3['panel'](st, -.08, .16, .08, H - .16, -.17, -1, W, .02, .010)
    lathe(st, [(.13, 0), (.15, .02), (.15, .05), (.09, .07), (.08, .09), (.13, .14), (.145, .20), (.11, .28), (.04, .34), (.0005, .37)], 0, -.015, H + .06, W, 32, 8, .12)
    b.meshes['Palace balustrade post'] = st.mesh('Palace balustrade post')
    for y0, y1 in (AUDIENCE, BATH_GAP):
        n = max(1, round((y1 - y0) / w))
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            if 0 < i < n:
                b.add(b.meshes['Palace balustrade post'], Matrix.Translation((EDGE - .14, y, TZ)) @ Matrix.Rotation(-pi / 2, 4, 'Z'), TERR, 'Terrace', 'B')
            if i < n:
                m = Matrix.Translation((EDGE - .14, y + (y1 - y0) / n / 2, TZ)) @ Matrix.Rotation(-pi / 2, 4, 'Z') @ Matrix.Diagonal(((y1 - y0) / n / w, 1, 1, 1))
                b.add(b.meshes['Palace balustrade'], m, TERR, 'Terrace', 'B')
                b.add(b.mesh('Palace balustrade flowers'), m, TERRG, 'Terrace', 'D')


def red_screens(b):
    """The high bare screens of red stone that hid the marble court between the Rang Mahal and the Khas Mahal from the garden."""
    y0, y1 = MARBLE_COURT
    x, H, n = WEST + .32, 6 * G, 7
    w = (y1 - y0) / n
    st = stone()                                                    # one bay: plain ashlar, a blind arch in two planes, a pierced light above
    t = .22
    a = arch_of(w / 2 - .38, .72, 0, 2.15, (-w / 2 + .14, 2.15, w / 2 - .14, crown(2.15, .72, .9)), .9)
    top = crown(2.15, .72, .9)
    for y, out in ((-t, -1), (t, 1)):
        arch_side(st, a, y, out, AGRA, PINK, out * .10, .9)
    st.box((-w / 2, -.10, 0), (w / 2, .10, 3.35), AGRA, True)
    for s in (-1, 1):
        p, q = sorted((s * (w / 2), s * (w / 2 - .38)))
        st.box((p, -t, 0), (q, t, 2.15), AGRA, True)
        p, q = sorted((s * (w / 2), s * (w / 2 - .14)))
        st.box((p, -t, 2.15), (q, t, H - .55), AGRA, True)
    st.box((-w / 2 + .14, -t, top), (w / 2 - .14, t, 3.42), AGRA, True)
    st.box((-w / 2, -t, 4.10), (w / 2, t, H - .55), AGRA, True)
    for y, out in ((-t, -1), (t, 1)):
        m = Matrix.Translation((0, y, 0)) @ (Matrix.Identity(4) if out < 0 else Matrix.Rotation(pi, 4, 'Z'))
        run(st, m, -w / 2, w / 2, [(-.02, 0), (.10, 0), (.10, .30), (.07, .34), (.05, .42), (-.02, .44)], PINK)
        run(st, m, -w / 2, w / 2, [(-.02, 3.36), (.05, 3.38), (.05, 3.44), (-.02, 3.46)], PINK)
        run(st, m, -w / 2, w / 2, [(-.02, 4.06), (.05, 4.08), (.05, 4.14), (.10, 4.22), (.16, 4.26), (.16, 4.34), (-.02, 4.38)], PINK)
        P3['panel'](st, -w / 2 + .52, .62, w / 2 - .52, 2.02, out * .10, out, AGRA, .06, .022)
    b.meshes['Palace red screen'] = st.mesh('Palace red screen')
    st = stone()                                                    # one bay of the row of pierced lights: stars and crosses, .64 high
    hh, ww, nx = .66, w - .28, 9
    p = ww / nx
    polys = [[(-ww / 2, 0), (ww / 2, 0), (ww / 2, .05), (-ww / 2, .05)], [(-ww / 2, hh - .05), (ww / 2, hh - .05), (ww / 2, hh), (-ww / 2, hh)]]
    for i in range(nx + 1):
        for j in range(3):
            x0, z0 = -ww / 2 + i * p, .05 + (hh - .10) * j / 2
            for s in (-1, 1):
                for e in (-1, 1):
                    q = [(x0, z0), (x0 + s * p / 2, z0 + e * (hh - .1) / 4)]
                    c = math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1])
                    nxx, nz = -(q[1][1] - q[0][1]) / c * .016, (q[1][0] - q[0][0]) / c * .016
                    ringp = [(q[0][0] + nxx, q[0][1] + nz), (q[1][0] + nxx, q[1][1] + nz), (q[1][0] - nxx, q[1][1] - nz), (q[0][0] - nxx, q[0][1] - nz)]
                    if all(-ww / 2 - .001 <= u <= ww / 2 + .001 and -.001 <= v <= hh + .001 for u, v in ringp) or 0 < i < nx:
                        polys.append([(min(max(u, -ww / 2), ww / 2), min(max(v, 0), hh)) for u, v in ringp])
            polys.append([(x0 + .042 * cos(k * pi / 4 + pi / 8), min(max(z0 + .042 * sin(k * pi / 4 + pi / 8), 0), hh)) for k in range(8)])
    polys = [[(min(max(u, -ww / 2), ww / 2), v) for u, v in r] for r in polys]
    b.meshes['Palace red light'] = pierced('Palace red light', polys, .10, m=AGRA)
    small = P3['merlon_mesh']('Palace red merlon', .60, .66, -.12, .12, [material('Agra')], False)
    for i in range(n):
        y = y0 + (i + .5) * w
        m = Matrix.Translation((x, y, TZ)) @ Matrix.Rotation(-pi / 2, 4, 'Z')
        if i != n // 2:
            b.add(b.meshes['Palace red screen'], m, TERR, 'Terrace', 'B')
        b.add(b.meshes['Palace red light'], m @ Matrix.Translation((0, 0, 3.44)), TERRG, 'Terrace', 'D')
        for j in range(4):
            b.add(small, m @ Matrix.Translation(((j - 1.5) * w / 4, 0, 4.33)), TERRG, 'Terrace', 'D')
    st = stone()                                                    # the middle bay has the door from the garden
    wall(st, (-w / 2, -t), (w / 2, -t), 2 * t, 0, 3.42, [dict(hole(-.72, .72, 'arch', 0, 1.75, .62, .34, .9))], AGRA, W)
    st.box((-w / 2, -t, 4.10), (w / 2, t, H - .55), AGRA, True)
    for s in (-1, 1):
        a, c = sorted((s * (w / 2), s * (w / 2 - .14)))
        st.box((a, -t, 3.40), (c, t, 4.12), AGRA, True)
    for y, out in ((-t, -1), (t, 1)):
        m = Matrix.Translation((0, y, 0)) @ (Matrix.Identity(4) if out < 0 else Matrix.Rotation(pi, 4, 'Z'))
        for a, c in ((-w / 2, -.80), (.80, w / 2)):
            run(st, m, a, c, [(-.02, 0), (.10, 0), (.10, .30), (.07, .34), (.05, .42), (-.02, .44)], PINK)
        run(st, m, -w / 2, w / 2, [(-.02, 3.36), (.05, 3.38), (.05, 3.44), (-.02, 3.46)], PINK)
        run(st, m, -w / 2, w / 2, [(-.02, 4.06), (.05, 4.08), (.05, 4.14), (.10, 4.22), (.16, 4.26), (.16, 4.34), (-.02, 4.38)], PINK)
    b.add(st.mesh('Palace red screen door'), Matrix.Translation((x, (y0 + y1) / 2, TZ)) @ Matrix.Rotation(-pi / 2, 4, 'Z'), TERR, 'Terrace', 'B')
    b.put('Palace bath door', x, (y0 + y1) / 2, TZ, -pi / 2, 1.12, TERRG, 'Terrace', 'D')
    st = stone()                                                    # a short piece of wall to the corner of the Rang Mahal
    st.box((x - .25, y0 - 1.1, TZ), (x + .75, y0 - .1, TZ + H - .55), AGRA, True)
    st.box((x - .33, y0 - 1.12, TZ + H - .55), (x + .80, y0 - .1, TZ + H - .43), PINK, True)
    b.add(st.mesh('Palace red screen end'), Matrix.Identity(4), TERR, 'Terrace', 'D')
    b.meshes['Palace red pier'] = red_pier(H)                       # slender piers at the joints
    for y in (y0 + w * i for i in range(n + 1)):
        b.add(b.meshes['Palace red pier'], Matrix.Translation((x, y, TZ)), TERR, 'Terrace', 'B')


def red_pier(H):
    st = stone()

    def ring(r, z): return [(r * cos(k * pi / 4 + pi / 8), r * sin(k * pi / 4 + pi / 8), z) for k in range(8)]
    st.loft([ring(r, z) for r, z in ((.34, 0), (.34, .34), (.29, .42), (.27, .46), (.25, .52), (.25, 4.02), (.28, 4.06), (.28, 4.12), (.33, 4.24), (.38, 4.27), (.38, 4.36), (.27, 4.40), (.25, 4.42), (.25, H - .02), (.30, H + .02), (.30, H + .08))], AGRA, caps=(True, True))
    lathe(st, [(.27, .08), (.25, .11), (.18, .13), (.17, .16), (.27, .24), (.29, .32), (.24, .42), (.12, .50), (.05, .56), (.0005, .62)], 0, 0, H, PINK, 24, 8, .08)
    return st.mesh('Palace red pier')


def ranges(b):
    """Low white ranges between Jahanara's palace and the Rang Mahal, set back from the edge: galleries open to the stream, a curved Bengal roof
    in the middle of each. Only a river view of about 1800 shows them, so all of this is likely at best."""
    col, part = 'Supposition/Linking ranges', 'Terrace'
    D, x1 = 6 * G, EDGE - 3 * G                                     # depth, back wall 3 gaz from the edge
    x0, w, H = x1 - D, 5 * G, 4.15
    n = 9
    span = n * w
    lo, hi = SOUTH
    starts = (lo + 3 * G, hi - 3 * G - span)
    white = lambda me: (me.attributes['qm_carved'].data.foreach_set('value', [0. if me.materials[p.material_index].name.split('.')[0].endswith('Lime') else 1. for p in me.polygons]), me)[1]

    def shell(st, H, kind):
        """One bay: front towards -y at y = 0, back wall at y = D, from z = 0."""
        if kind == 'open':
            wall(st, (-w / 2, 0), (w / 2, 0), .5, 0, H, [hole(-1.62, 1.62, 'arch', 0, 2.1, 1.05, .36)], LIME, LIME)
        else:
            wall(st, (-w / 2, 0), (w / 2, 0), .5, 0, H, [hole(-1.45, -.55, 'window', .8, 2.2), hole(-.0, 1.1, 'door', 0, 2.25)], LIME, LIME)
            for a, c in ((-1.6, -.4), (-.15, 1.25)):
                P3['panel'](st, a, 2.55, c, 3.35, 0, -1, LIME, .05, .02)
            st.box((w / 2 - .30, .5, 0), (w / 2, D - .5, H), LIME, True)
            st.box((-w / 2, .5, 0), (-w / 2 + .30, D - .5, H), LIME, True)
        wall(st, (-w / 2, D - .5), (w / 2, D - .5), .5, 0, H, [hole(-.55, .55, 'window', 1.0, 2.3)], LIME, LIME)
        if kind == 'open':
            for s in (-1, 1):
                P3['panel'](st, s * 1.35 - .42, .35, s * 1.35 + .42, 2.6, D - .5, -1, LIME, .05, .02)
        st.box((-w / 2, 0, H - .32), (w / 2, D, H), LIME, True)
        for y, s in ((0, 1), (D, -1)):                              # eaves and a low parapet, front and back
            st.prism([(y + s * .05, H - .30), (y - s * .10, H - .32), (y - s * .72, H - .56), (y - s * .75, H - .55), (y - s * .75, H - .49), (y - s * .72, H - .47), (y + s * .05, H - .16)], -w / 2, w / 2, LIME, True)
            st.prism([(y, H - .02), (y + s * .26, H - .02), (y + s * .26, H + .46), (y - s * .04, H + .46), (y - s * .04, H + .40), (y, H + .37)], -w / 2, w / 2, LIME, True)
            for i in range(3):
                P3['panel'](st, -w / 2 + i * w / 3 + .10, H + .08, -w / 2 + (i + 1) * w / 3 - .10, H + .33, y, -s, LIME, .035, .014)
        st.box((-w / 2 - .20, -.05, 0), (-w / 2 + .20, .12, H - .32), LIME, True)
        st.box((-w / 2 - .20, D - .12, 0), (-w / 2 + .20, D + .05, H - .32), LIME, True)
    for kind in ('open', 'room'):
        st = stone()
        shell(st, H, kind)
        b.meshes['Palace range ' + kind] = white(st.mesh('Palace range ' + kind))
    st = stone()                                                    # the middle bay: higher, under a curved roof
    HB = H + .55
    wall(st, (-w / 2, -.45), (w / 2, -.45), .5, 0, HB, [hole(-1.45, 1.45, 'arch', 0, 2.35, 1.25, .40)], LIME, LIME)
    for s in (-1, 1):
        a, c = sorted((s * w / 2, s * (w / 2 - .35)))
        st.box((a, .05, 0), (c, D, HB), LIME, True)
    wall(st, (-w / 2, D - .5), (w / 2, D - .5), .5, 0, HB, [hole(-.9, .9, 'window', .9, 2.5)], LIME, LIME)
    st.box((-w / 2, .05, HB - .4), (w / 2, D - .5, HB - .3), LIME, True)
    rows = []
    for i in range(13):                                             # Bengal roof: ridge and eaves both bend down at the ends
        t = (i - 6) / 6
        sag, out = .62 * t * t, .62
        x = t * (w / 2 + .55)
        rows.append([(x, y, HB + z - sag) for y, z in ((-.45 - out, -.12), (-.45 - out, -.04), (-.1, .42), (.75, .92), (1.6, 1.15), (D / 2, 1.24), (D - 1.6, 1.15), (D - .75, .92), (D - .1, .42), (D + out - .2, -.04), (D + out - .2, -.12), (D - .3, .20), (D / 2, .80), (.6, .20))])
    st.loft(rows, LIME, caps=(True, True))
    b.meshes['Palace range pavilion'] = white(st.mesh('Palace range pavilion'))
    st = stone()
    st.box((-.26, 0, 0), (0, D, H + .36), LIME, True)
    b.meshes['Palace range end'] = white(st.mesh('Palace range end'))
    for s0 in starts:
        for i in range(n):
            y = s0 + (i + .5) * w
            kind = 'pavilion' if i == n // 2 else 'room' if i in (0, 1, n - 2, n - 1) else 'open'
            m = Matrix.Translation((x0, y, TZ)) @ Matrix.Rotation(-pi / 2, 4, 'Z')
            b.add(b.meshes['Palace range ' + kind], m, col, part, 'C')
            if kind == 'room':
                b.add(b.mesh('Palace stained window'), m @ Matrix.Translation((-1.0, .25, .8)) @ Matrix.Diagonal((.6, 1, 1.4 / 1.9, 1)), col, part, 'D')
                b.put('Palace bath door', x0 + .25, y - .55, TZ, -pi / 2, 1., col, part, 'D')
            if kind == 'pavilion':
                screen(b, m @ Matrix.Translation((0, D - .25, .9)), 1.8, 1.6, col, part, 'D')
                for t in (-.9, 0, .9):
                    with_fin(b, m @ Matrix.Translation((t, D / 2, HB + 1.22 - .62 * (t / (w / 2 + .55)) ** 2)), col, part)
            else:
                b.add(b.mesh('Palace stained window'), m @ Matrix.Translation((0, D - .25, 1.0)) @ Matrix.Diagonal((1.1 / 1.5, 1, 1.3 / 1.9, 1)), col, part, 'D')
        for y, r in ((s0 + span, 0), (s0, pi)):
            m = Matrix.Translation((x0, y, TZ)) @ Matrix.Rotation(-pi / 2, 4, 'Z')
            b.add(b.meshes['Palace range end'], m @ Matrix.Translation((0 if r else .26, 0, 0)), col, part, 'C')


def with_fin(b, m, col, part):
    if 'Palace small finial' not in K.units:
        with b.unit('Palace small finial') as k:
            k.fin(0, 0, 0, .75)
    b.add(b.mesh('Palace small finial'), m, col, part, 'D')


# ---------------------------------------------------------------- furniture and lamps

def furniture(b):
    """Pieces of the present Khas Mahal and Hammam, each moved in one piece to its new place. Every lamp moves with its light."""
    def lamps(kind, box, places, col, part):
        old = [ob for ob in found if ob.name.startswith('QM2 ' + kind) and box[0] <= ob.matrix_basis.translation.x <= box[1] and box[2] <= ob.matrix_basis.translation.y <= box[3]]
        sticks, lights = [ob for ob in old if ob.type == 'MESH'], [ob for ob in old if ob.type != 'MESH']
        for ob, at in zip(sorted(sticks, key=lambda ob: ob.name), places):
            home = ob.matrix_basis.translation.copy()
            light = min(lights, key=lambda e: (e.matrix_basis.translation - home).xy.length)
            for piece in (ob, light):
                piece.matrix_world = Matrix.Translation(Vector(at) - home) @ piece.matrix_basis
                piece['part'], piece['certainty'] = part, 'supposition'
                b.col(col).objects.link(piece)
        return len(sticks)
    found = tc_reuse.load(lambda names: [n for n in names if n.startswith(('QM2 Candlestick', 'QM2 Lantern'))])
    a, c, d, e = KHAS_ROOMS['khwabgah']
    n = lamps('Candlestick', (474, 502, 29, 57), [(SX - 2.3, S0 - .55, KF), (SX + 2.3, S0 - .55, KF), (a + .5, T1 + .5, KF), (c - .5, T1 + .5, KF), (CX - 5.75, T0 - .55, KF), (CX + 5.75, T0 - .55, KF)], GUESS, '8')
    m = centre('middle')
    n += lamps('Lantern', (474, 500, 112, 146), [(m[0] - 2.75, m[1] + 2.75, HF), (m[0] + 2.75, m[1] - 2.75, HF), (centre('hot')[0] - 2.4, centre('hot')[1] + 2.6, HF), (centre('river')[0] + 2.4, centre('river')[1] - 3.4, HF)], BATHG, '10')
    for ob in found:
        if not ob.users_collection:
            bpy.data.objects.remove(ob)
    print('lamps moved with their lights:', n)

    def lay(unit, x, y, r=0., s=1., z=KF, col=GUESS, part='8'): return b.put(unit, x, y, z, r, s, col, part, 'D')
    with b.unit('Palace carpet') as k:                              # 2.4 x 3.6, a red field with a border
        k.box(k.car, 0, 0, 0, 2.4, 3.6, .018, True)
        k.face(k.car, (-1.2, -1.8, .019), (1.2, -1.8, .019), (1.2, 1.8, .019), (-1.2, 1.8, .019), uv=True)
    ty = (S1 + N0) / 2
    for x, y, r in ((CX - 7.35, (T0 + F1) / 2, pi / 2), (CX + 7.35, (T0 + F1) / 2, pi / 2), (a + 1.75, (d + e) / 2, 0), (c - 1.70, (d + e) / 2, 0), (kx(3.45), (T1 + S0) / 2, 0), (BX - .1, BY, pi / 2), (KX0 + 3.4, (T1 + S0) / 2, 0)):
        lay('Palace carpet', x, y, r)
    for x, y, r in ((CX - 7.9, T0 - 1.25, 0), (CX + 7.9, T0 - 1.25, 0), (a + 1.75, S0 - 1.35, 0), (c - 1.70, S0 - 1.35, 0), (BX + 1.6, BY, -pi / 2), (KX0 + 3.4, S0 - 1.4, 0)):
        lay('Floor cushions', x, y, r, z=KF + .018)
    for x, y in ((CX - 5.9, T0 - 1.2), (CX + 5.95, T0 - 1.5), (BX + .3, BY + 1.6)):
        lay('Palace | chased ewer and drinking cups', x, y, .4)
    for x, y in ((CX - 7.5, T0 - 1.95), (CX + 7.5, T0 - 1.95), (CX - 3.9, T0 - 1.95), (CX + 3.9, T0 - 1.95), (a + 1.75, (d + e) / 2), (c - 1.70, (d + e) / 2), (CX - 3.3, ty), (CX + 3.3, ty)):
        lay('Pendant | glass and brass', x, y, z=KF + CEIL - 1.93)
    lay('Pendant | glass and brass', BX, BY, s=1.3, z=KF + CEIL - .35 + 2.15 - 1.3 * 1.93 - .18)
    for x, y in ((centre('river')[0], centre('river')[1] - 3.0), (centre('river')[0], centre('river')[1] + 3.0), (centre('porch')[0] - 2.9, centre('porch')[1]), (centre('porch')[0] + 2.9, centre('porch')[1])):
        lay('Pendant | glass and brass', x, y, z=HF + SPRING - 1.35, col=BATHG, part='10')
    x0, x1, y0, y1 = ROOMS['river']
    for x, y, r in ((x0 + 1.55, y0 + 1.2, 0), (x0 + 1.55, y1 - 1.25, pi)):
        lay('Floor cushions', x, y, r, z=HF, col=BATHG, part='10')


def measure(b):
    """Plan against model, in metres."""
    bpy.context.view_layer.update()

    def box(names):
        pts = [ob.matrix_world @ v.co for ob in b.root.all_objects if ob.type == 'MESH' and any(n in ob.name for n in names) for v in ob.data.vertices]
        return [(min(p[i] for p in pts), max(p[i] for p in pts)) for i in range(3)]
    rows = []
    for code, names, want in (('8 walls', ['Palace Khas Mahal walls'], (KX0, KX1, KY0, KY1)), ('10 walls', ['Palace Hammam outer walls'], (HX0, HX1, HY0, HY1))):
        got = box(names)
        rows.append((code, want, [round(v, 2) for r in got[:2] for v in r]))
    got = box(['Palace Khas Mahal cornice'])
    rows.append(('8 top', KF + KTOP, round(got[2][1], 2)))
    rows.append(('10 top', HF + HTOP, round(box(['Palace slim merlon'])[2][1], 2)))
    got = box(['Palace side of the Burj'])
    rows.append(('Burj sides reach', (BX + 3.65, BY - 3.65, BY + 3.65), (round(got[0][1], 2), round(got[1][0], 2), round(got[1][1], 2))))
    for r in rows:
        print('CHECK', *r)
    heavy = sorted({ob.data for ob in b.root.all_objects if ob.type == 'MESH'}, key=lambda me: -len(me.vertices))[:14]     # TEMP
    print('HEAVY', [(me.name[4:], len(me.vertices)) for me in heavy])


def build(b):
    glass_materials()
    panels(b)
    stained(b)
    bath_door(b)
    b.meshes['Palace jali'] = honeycomb('Palace jali', 1.0, 1.04)
    khas_mahal(b)
    hammam(b)
    steam(b)
    terrace(b)
    furniture(b)
    measure(b)


_m, _k = centre('middle'), 1.6
VIEWS = {
    'above': ((560, 6, 62), (470, 86, -2), 32),
    'scales': ((SX + 1.95, T1 + .75, KF + _k), (SX - .1, S1, KF + 2.35), 24),
    'south_room': ((KX0 + 1.5, F1 + .9, KF + _k), (CX + 4, (F1 + T0) / 2 + .5, KF + 1.9), 22),
    'burj': ((520, 32, -7.6), (BX - 2, BY + .5, 4.6), 40),
    'court': ((467.2, AUDIENCE[1] - 1.2, TZ + _k), (474.6, KY1, 2.6), 24),
    'bath_middle': ((_m[0] + 3.3, _m[1] - 3.2, HF + 1.75), (_m[0] - 1.2, _m[1] + 1.6, HF + 1.55), 20),
    'bath_outside': ((453.5, 103.5, .9), (468, 116, 2.4), 26),
    'red_screens': ((444, 24, .6), (464, 33.5, 2.0), 30),
    'x_hot': ((457.7, 122.1, HF + _k), (450.5, 126.2, HF + 1.6), 20),
    'x_river': ((483.4, 121.2, HF + _k), (478, 127.5, HF + 1.5), 20),
    'x_range': ((470.6, -62, TZ + _k), (478.5, -36, 2.4), 26),
    'x_burj_in': ((482.2, 49.0, KF + _k), (488, 50.4, KF + 2.4), 20),
    'x_tasbih': ((470.2, 56.6, KF + _k), (476.8, 53.4, KF + 2.2), 20),
}
