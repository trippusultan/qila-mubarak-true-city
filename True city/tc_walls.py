"""tc_walls.py : the enclosure of the fort of about 1670, and the ground it stands in.

  land walls     high red wall on the measured line, wall-walk +15.4, tips of the merlons +18.8; the two great gates are left free
  lower walk     terrace at +8.5 over the guard rooms behind the wall (level and depth measured), stairs, ramps
  towers         16 of the measured 17 with pavilions; Shah Burj and Asad Burj in three storeys; of the Musamman Burj only the foot
  river wall     tall blind arches from the bank (-7.4) up to the palace terrace (+0.2), parapets where no palace stands
  ditch          25 gaz wide and 10 deep, faced in stone, round the wall and both outworks; landings for their bridges; flower strip
  Water Gate, Khizri gate, bridge gate, river postern, Jahangir's bridge, Salimgarh, river, banks and the general ground

Lengths along the wall are measured on its edges, which run clockwise as in city_data.WALL: the outside is on the left hand.
Shapes for the outside are drawn with their face towards -y, y = 0 being the measured wall face. Shapes for the inside are drawn
the same way and turned round.
"""
import random

from mathutils.geometry import tessellate_polygon

from tc_base import C, G, K, P1, P3, PART, PREFIX, Matrix, Vector, extent, math, material, mid
from tc_ground import zone

WALK, LOWER, TERRACE, FOOT = 15.4, 8.5, .2, -7.4                    # surveyed levels: wall-walk, lower walk, palace terrace, foot of the river wall
BED, MOAT, RIVER = -8.2, -7.05, -9.6                                # the water shader of the fort turns silty below -7
THICK, DEEP = 3.6, 10.7                                             # the high wall; wall and guard rooms together
DITCH = 21.0                                                        # wall face to counterscarp
BAY = 7 * G
IN, NORTH = -1.0, -.2                                               # ground inside; and north of y = 334


# ---------------------------------------------------------------- lines on the plan

def unit2(a, b):
    d = math.dist(a, b)
    return (b[0] - a[0]) / d, (b[1] - a[1]) / d


def heading(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])


def offset(path, d, fan=.22):
    """The line d metres to the left of a path. Outer corners are rounded, inner ones meet in a point."""
    if not d:
        return list(path)
    out = []
    for i, p in enumerate(path):
        dirs = [unit2(*s) for s in ([path[i - 1:i + 1]] if i else []) + ([path[i:i + 2]] if i + 1 < len(path) else [])]
        n = [(-y, x) for x, y in dirs]
        if len(n) == 1:
            out.append((p[0] + d * n[0][0], p[1] + d * n[0][1]))
            continue
        turn = dirs[0][0] * dirs[1][1] - dirs[0][1] * dirs[1][0]
        if turn * d < 0:                                            # the line runs round the outside of this corner
            a0, a1 = (math.atan2(y, x) for x, y in n)
            sweep = (a1 - a0 + math.pi) % math.tau - math.pi
            steps = max(1, round(abs(sweep) / fan))
            out += [(p[0] + d * math.cos(a0 + sweep * k / steps), p[1] + d * math.sin(a0 + sweep * k / steps)) for k in range(steps + 1)]
        else:
            s = d / (1 + n[0][0] * n[1][0] + n[0][1] * n[1][1])
            out.append((p[0] + s * (n[0][0] + n[1][0]), p[1] + s * (n[0][1] + n[1][1])))
    return out


def band(path, d0, d1): return offset(path, d0) + offset(path, d1)[::-1]


def away(p, path):
    """Distance from a point to a line of points."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        ux, uy = bx - ax, by - ay
        t = max(0., min(1., ((p[0] - ax) * ux + (p[1] - ay) * uy) / (ux * ux + uy * uy)))
        best = min(best, math.hypot(p[0] - ax - t * ux, p[1] - ay - t * uy))
    return best


def ease(t):
    t = max(0., min(1., t))
    return t * t * (3 - 2 * t)


def between(x, table):
    for (a, u), (b, v) in zip(table, table[1:]):
        if x <= b:
            return u + (v - u) * max(0., (x - a) / (b - a))
    return table[-1][1]


class Edge:
    """One straight piece of the wall, from p to q. at(s, d) = the point s metres along it and d metres inside its face."""
    def __init__(self, p, q):
        self.p, self.q, self.L, self.t = p, q, math.dist(p, q), unit2(p, q)
        self.n = -self.t[1], self.t[0]
        self.outer, self.inner = heading(q, p), heading(p, q)       # turns of the shapes for the two sides

    def at(self, s, d=0.): return self.p[0] + self.t[0] * s - self.n[0] * d, self.p[1] + self.t[1] * s - self.n[1] * d
    def along(self, c): return (c[0] - self.p[0]) * self.t[0] + (c[1] - self.p[1]) * self.t[1]
    def out(self, c): return (c[0] - self.p[0]) * self.n[0] + (c[1] - self.p[1]) * self.n[1]


W = C.WALL
E = [Edge(p, q) for p, q in zip(W, W[1:] + W[:1])]
WEST, NW, NW2, NW3, TIP, NE, NE2, EAST, SE, SOUTH, SW = 0, 1, 2, 3, 8, 10, 11, 12, 13, 14, 15
SHAH, ASAD, MUSAMMAN = (next(t for t in C.TOWERS if abs(t[0] - x) < 1 and abs(t[1] - y) < 1) for x, y in ((482.6, 323.8), (482.6, -323.8), (486.1, 49.8)))
g1, g23, o1, o23 = (extent(PART[c]['shape']) for c in ('1', '23', '1a', '23a'))
BRIDGE = PART['25']['shape']                                        # near end, far end, far end, near end
near, far = (tuple((a + b) / 2 for a, b in zip(p, q)) for p, q in ((BRIDGE[0], BRIDGE[3]), (BRIDGE[1], BRIDGE[2])))
axis = unit2(near, far)
hop = E[TIP].out(near) / (axis[0] * E[TIP].n[0] + axis[1] * E[TIP].n[1])
TIPGATE = E[TIP].along((near[0] - axis[0] * hop, near[1] - axis[1] * hop))      # the bridge gate stands on the line of the bridge
WATERGATE = 27.                                                     # on the south-east wall, in the middle of its outwork
RUNS = [                                                            # the high wall, cut at the gates and at the two river towers
    [(W[0][0], g1[3]), *W[1:9], E[TIP].at(TIPGATE - 6)],
    [E[TIP].at(TIPGATE + 6), *W[9:12], E[NE2].at(E[NE2].along(SHAH) - SHAH[2] / 2 + .05)],
    [E[SE].at(E[SE].along(ASAD) + ASAD[2] / 2 - .05), E[SE].at(WATERGATE - 6)],
    [E[SE].at(WATERGATE + 6), W[14], (g23[1], W[14][1])],
    [(g23[0], W[14][1]), W[15], W[0], (W[0][0], g1[2])]]
OUTWORK = [(484.6, -330.2), (484.6, -360), (449, -360)]
SCARP = [E[SE].at(28.4), W[14], (o23[1], W[14][1]), (o23[1], o23[2]), (o23[0], o23[2]), (o23[0], W[14][1]), W[15], W[0], (W[0][0], o1[2]), (o1[0], o1[2]),
         (o1[0], o1[3]), (W[0][0], o1[3]), *W[1:7]]                 # foot of wall and outworks: the ditch follows it
CROSS = {'west': (-25., o1[3]), 'south': (o23[0], -429.)}           # the gates of the two outworks (survey: north face, west face)
LAND = 5.5                                                          # half the width of the landings of their bridges


def counterscarp():
    """The far edge of the ditch, open at the two bridges. Both bridges end next to the corner between outwork and wall, so their
    landings stand out into the ditch of the wall."""
    line = offset(SCARP, DITCH)
    (bx, _), y1, (_, by), x1 = CROSS['west'], o1[3] + DITCH, CROSS['south'], o23[0] - DITCH
    xw, ys = W[0][0] - DITCH, W[14][1] - DITCH
    j, i = (min(range(len(line)), key=lambda n: math.dist(line[n], c)) for c in ((x1, ys), (xw, y1)))
    return [line[:j] + [(x1, by - LAND)], [(x1, by + LAND), (x1 - 8, by + LAND), (x1 - 8, ys), *line[j + 1:i], (bx - LAND, y1)], [(bx + LAND, y1), (bx + LAND, y1 + 8), (xw, y1 + 8), *line[i + 1:]]]


def tops():
    """Wall towers that get a pavilion: x, y, across, shape, certainty."""
    return [t for t in C.TOWERS if t not in (SHAH, ASAD, MUSAMMAN)]


def free(e, lo=0., hi=None):
    """Stretches of edge e that no tower or gate interrupts."""
    ed, hi = E[e], E[e].L if hi is None else hi
    cuts = [(ed.along(t) - t[2] * .545 - .35, ed.along(t) + t[2] * .545 + .35) for t in tops() if abs(ed.out(t)) < t[2] / 2]
    cuts += {WEST: [(g1[2] - W[0][1], g1[3] - W[0][1])], SOUTH: [(W[14][0] - g23[1], W[14][0] - g23[0])], TIP: [(TIPGATE - 6, TIPGATE + 6)],
             NE2: [(ed.along(SHAH) - 6.6, 1e3)], SE: [(-1e3, ed.along(ASAD) + 6.6), (WATERGATE - 6, WATERGATE + 6)]}.get(e, [])
    out = []
    for a, b in sorted(cuts):
        if a > lo:
            out.append((lo, min(a, hi)))
        lo = max(lo, b)
    return [(a, b) for a, b in out + [(lo, hi)] if b - a > 1.2]


# ---------------------------------------------------------------- the ground

ARM = [(570, 330), (515, 354), (470, 388), (416.4, 426.5), (219.9, 548.6), near, far, (168, 606), (163, 640), (190, 682), (232, 728), (300, 760), (400, 768), (500, 748), (580, 720)]
ARM[5:7] = [tuple((a + b) / 2 for a, b in zip(near, far))]          # the side channel passes under the middle of the bridge
TOWN_S = [(481.3, -360), (478, -376), (471, -394), (466, -430), (470, -520), (485, -640), (505, -900)]
TOWN_N = [offset(SCARP, DITCH)[-1], (132, 608), (122, 644), (100, 690), (20, 722), (-120, 770), (-300, 890), (-480, 1060), (-515, 1100)]


def rounded(line):
    """The same line with its corners cut twice."""
    for _cut in range(2):
        line = [line[0], *((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(line, line[1:]) for t in (.25, .75)), line[-1]]
    return line


BEND = [(-515, 1100), (-640, 1250), *rounded([(-900, 1560), (-1200, 1900), (-1560, 3000), (-2250, 4000), (-3050, 5000), (-3850, 6000), (-5045, 7453)])]      # on beyond the detailed ground: the river comes from the north-west,
                                                                    # along the city wall between the Water Bastion and the Nigambodh Gate
SALIM = [tuple(p) for p in C.SALIMGARH[:-1]][::-1]                  # clockwise, as the fort
SHORE = [(-900, 600), (-400, 556), (-200, 545), (0, 538), (200, 530), (300, 518), (380, 530), (460, 536), (620, 512), (730, 486), (745, 470), (770, -40), (890, -215), (1060, -395), (1100, -430),
         (1250, -555), *rounded([(1560, -810), (1900, -1110), (3000, -1400), (4000, -2090), (5000, -2890), (6000, -3690), (7453, -4885), (9000, -6100)])]


def shore(y): return between(y, SHORE) + 4.5 * math.sin(y * .021) + 2.2 * math.sin(y * .067 + 1)
def far_shore(y): return 1085 + 25 * math.sin(.006 * y) + 9 * math.sin(.023 * y + 2) - .8 * max(0, y - 800) ** 2 / (abs(y - 800) + 150)


def bank(x, y):
    """The river side: a flat sandy beach at the foot of walls, a natural slope up to the town, a shallow bed under the water."""
    if x > (shore(y) + far_shore(y)) / 2:
        d = x - far_shore(y)
        return RIVER + (min(5.4, .06 * d) + .25 * math.sin(x * .05) * math.sin(y * .04) * min(1, d / 40) if d > 0 else max(-2.2, .08 * d))
    p = x, y
    wet = min(away(p, ARM) - 14, shore(y) - x)
    if wet <= 0:
        return RIVER + max(-2.2, .09 * wet)
    wall = min(away(p, [*W[6:13], (484.6, -331), *OUTWORK[1:]]), away(p, SALIM + SALIM[:1]))
    town = min(away(p, [*TOWN_S[2:], (505, -9000)]), away(p, [*TOWN_N, *BEND[1:]]))                # from the outwork to the third point there is a quay wall instead
    beach = FOOT - 2.2 * ease(wall / (wall + wet)) ** 1.25
    t = town / (town + wet)
    slope = -7.6 * ease(t / .5) - 2. * ease((t - .4) / .6)
    return max(beach, slope) + .10 * math.sin(x * .19 + y * .05) * math.sin(y * .13) * min(1, wet / 8) * min(1, wall / 4, town / 4) + .32 * min(1, wet / 6) * max(0, 1 - wet / 40)       # a clear edge to the water


def fort_mound(x, y): return .8 + .5 * math.sin(x * .021) * math.sin(y * .017) + .22 * math.sin(x * .07 + y * .05)


def corner_at(e, y): return E[e].at((y - E[e].p[1]) / E[e].t[1])


def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def patch(e, s0, s1, d0, d1): return [E[e].at(s0, d0), E[e].at(s1, d0), E[e].at(s1, d1), E[e].at(s0, d1)]


ST0, ST1 = WATERGATE + 4.2, WATERGATE + 4.2 + 32 * .4               # the stair of the Water Gate, behind the wall
LOW = -7.0


def water_stair(x, y): return LOW + (E[SE].along((x, y)) - ST0) / (ST1 - ST0) * (IN - LOW) - .12


ZONES = [
    zone('Wall town ground', rect(-900, 1400, -900, 1100), 0., 'Loam', 'Agra', -1, 'Town', 'C'),
    zone('Wall inner ground', [W[0], W[1], corner_at(NW, 327), corner_at(NE2, 327), W[12], W[13], W[14], W[15]], IN, 'Loam', 'Agra', 0, 'Ground', 'A'),
    zone('Wall inner rise', [corner_at(NW, 327), corner_at(NW, 334), corner_at(NE2, 334), corner_at(NE2, 327)], lambda x, y: IN + (NORTH - IN) * (y - 327) / 7, 'Loam', 'Agra', 0, 'Ground', 'C'),
    zone('Wall north ground', [corner_at(NW, 334), *W[2:12], corner_at(NE2, 334)], NORTH, 'Loam', 'Agra', 0, 'Ground', 'A'),
    zone('Wall river terrace', rect(463.5, 484.6, ASAD[1] + 6.4, SHAH[1] - 6.4), TERRACE, 'Flagstone', 'Agra', .5, 'River wall', 'A'),
    zone('Wall ditch bed', band(SCARP, 0, DITCH), BED, 'Alluvial silt', 'Agra', 1.1, 'Ditch', 'B'),
    zone('Wall counterscarp', band(SCARP, DITCH, DITCH + 1.6), 0., 'Flagstone', 'Delhi quartzite', 1.2, 'Ditch', 'A'),
    zone('Wall ditch garden', band([E[SE].at(57), *SCARP[1:-1], (158, 555.3)], DITCH + 1.6, DITCH + 8), 0., 'Meadow', 'Delhi quartzite', 1.2, 'Ditch', 'B'),
    zone('Wall way to the west bridge', [(-25 - LAND, 57.7), (-25 + LAND, 57.7), (-25 + LAND, 65.7), (-24.4, 65.7), (-33.6, 76.9), (-42.4, 68.1)], 0., 'Flagstone', 'Delhi quartzite', 2, '1a', 'D'),
    zone('Wall way to the south bridge', [(112.1, -429 - LAND), (112.1, -429 + LAND), (104.1, -429 + LAND), (104.1, -426.2), (92.9, -435.4), (101.7, -444.2)],
         lambda x, y: -.3 * ease((x - 97) / 9), 'Flagstone', 'Delhi quartzite', 2, '23a', 'D'),        # the Delhi outwork lies .3 lower
    zone('Wall river bank', [(640, -900), (640, 1100), *TOWN_N[::-1], W[6], (300, 440), (470, 310), (470, -320), SCARP[0], offset(SCARP, DITCH)[0], *TOWN_S], bank, 'Alluvial silt', 'Alluvial silt', -.5,
         'River', 'C', grid=4.5, water=RIVER),
    zone('Wall river bed', rect(640, 1040, -900, 700), RIVER - 2.2, 'Alluvial silt', 'Alluvial silt', -.4, 'River', 'C'),
    zone('Wall far bank, bend', rect(640, 1040, 700, 1100), bank, 'Alluvial silt', 'Alluvial silt', -.4, 'River', 'C', grid=16, water=RIVER),
    zone('Wall far bank', rect(1040, 1400, -900, 1100), bank, 'Alluvial silt', 'Alluvial silt', -.4, 'River', 'C', grid=24, water=RIVER),
    zone('Wall Salimgarh ground', SALIM, fort_mound, 'Loam', 'Delhi quartzite', 1, 'Salimgarh', 'A', grid=14),
    zone('Wall bridge gate passage', patch(TIP, TIPGATE - 1.9, TIPGATE + 1.9, -1.5, 6), 0., 'Flagstone', 'Agra', 3, '25', 'C'),
    zone('Wall Water Gate court', [E[SE].at(8), *OUTWORK], PART['24']['floor'], 'Flagstone', 'Agra', 2, '24', 'A'),
    zone('Wall Water Gate passage', patch(SE, WATERGATE - 1.8, WATERGATE + 1.8, -1.2, THICK + .5), LOW, 'Flagstone', 'Agra', 3, '24', 'C'),
    zone('Wall Water Gate landing', patch(SE, WATERGATE - 3, ST0, THICK + .5, 9.6), LOW, 'Flagstone', 'Agra', 3, '24', 'C'),
    zone('Wall Water Gate stair bed', patch(SE, ST0, ST1, THICK + .5, 9.6), water_stair, 'Flagstone', 'Agra', 3, '24', 'C'),
]


# ---------------------------------------------------------------- drawing tools

def sweep(k, path, prof, caps=True):
    """Runs a profile along a line, mitred at its corners. prof = [(out, z, material of the face up to this point), ...], listed up
    the outside, over the top and down the inside; out is to the left of the line."""
    mitre = []
    for i, p in enumerate(path):
        n = [(-y, x) for x, y in [unit2(*s) for s in ([path[i - 1:i + 1]] if i else []) + ([path[i:i + 2]] if i + 1 < len(path) else [])]]
        s = 1 / (1 + n[0][0] * n[-1][0] + n[0][1] * n[-1][1])
        mitre.append((s * (n[0][0] + n[-1][0]), s * (n[0][1] + n[-1][1])))

    def P(i, j): return path[i][0] + mitre[i][0] * prof[j][0], path[i][1] + mitre[i][1] * prof[j][0], prof[j][1]
    for i in range(len(path) - 1):
        for j in range(1, len(prof)):
            k.face(prof[j][2], P(i + 1, j - 1), P(i, j - 1), P(i, j), P(i + 1, j))
    if caps:
        tris = tessellate_polygon([[Vector((o, z, 0)) for o, z, _m in prof]])
        for i in (0, len(path) - 1):
            for t in tris:
                k.face(prof[1][2], *(P(i, j) for j in t))


def straight(k, prof, x0, x1, caps=False): sweep(k, [(x1, 0.), (x0, 0.)], prof, caps)


def turned(k, prof, n):
    """A lathe whose courses can change stone: prof as in sweep, the first number is the radius, or for n = 8 the distance to the flat."""
    s = 1 / math.cos(math.pi / 8) if n == 8 else 1.
    for (r0, z0, _), (r1, z1, m) in zip(prof, prof[1:]):
        k.lat(m, 0, 0, 0, [(r0 * s, z0), (r1 * s, z1)], n)


def niche(k, m, w, sill, spring, rise, x0, x1, bottom, top, yf, yb, back=None, lobes=0, trim=None, d=.12, h=.05, cx=0., foot=True):
    """A piece of wall facing -y with an arched opening: face, reveals to yb, and a back wall if back names its stone.
    spring and rise as levels; top may be a function of x. trim = a raised band round the arch, d wide and h proud."""
    T = top if callable(top) else lambda x: top
    pts = [(cx + max(-w / 2, min(w / 2, u)), spring + v) for u, v in k.path(w, rise, lobes, 4)]
    xl, xr = pts[0][0], pts[-1][0]
    def F(x, z): return x, yf, z
    for a, c in ((x0, xl), (xr, x1)):
        if c - a > 1e-4:
            k.face(m, F(a, bottom), F(c, bottom), F(c, spring), F(a, spring))
            k.face(m, F(a, spring), F(c, spring), F(c, T(c)), F(a, T(a)))
    if sill > bottom + 1e-4:
        k.face(m, F(xl, bottom), F(xr, bottom), F(xr, sill), F(xl, sill))
    for (u, v), (U, V) in zip(pts, pts[1:]):
        if U - u > 1e-5:
            k.face(m, F(u, v), F(U, V), F(U, T(U)), F(u, T(u)))
            if back:
                k.face(back, (u, yb, sill), (U, yb, sill), (U, yb, V), (u, yb, v))
    line = [(xl, sill), *pts, (xr, sill)]
    for (u, v), (U, V) in zip(line, line[1:]):
        k.face(m, (u, yf, v), (u, yb, v), (U, yb, V), (U, yf, V))
    if foot:
        k.face(m, (xl, yf, sill), (xr, yf, sill), (xr, yb, sill), (xl, yb, sill))
    if trim:
        ring = [[], []]
        for i, p in enumerate(line):
            q, r = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
            L = math.hypot(r[0] - q[0], r[1] - q[1]) or 1
            nx, nz = -(r[1] - q[1]) / L, (r[0] - q[0]) / L
            ring[0].append(p)
            ring[1].append((p[0] + nx * d, max(sill, p[1] + nz * d) if 0 < i < len(line) - 1 else p[1]))
        for i in range(len(line) - 1):
            (a, b), (c, e) = ring[0][i:i + 2], ring[1][i:i + 2]
            k.face(trim, (a[0], yf - h, a[1]), (b[0], yf - h, b[1]), (e[0], yf - h, e[1]), (c[0], yf - h, c[1]))
            k.face(trim, (a[0], yf, a[1]), (b[0], yf, b[1]), (b[0], yf - h, b[1]), (a[0], yf - h, a[1]))
            k.face(trim, (c[0], yf - h, c[1]), (e[0], yf - h, e[1]), (e[0], yf, e[1]), (c[0], yf, c[1]))


def corbel(k, m, x, y, z, out, h, w):
    """A carved bracket on a face at y that looks to -y; its top is at z + h."""
    line = [(0, 0), (.16, .02), (.27, .10), (.30, .24), (.42, .33), (.58, .37), (.66, .48), (.68, .60), (.82, .67), (1., .74), (1., 1.)]
    for s in (-1, 1):
        for (a, b), (c, d) in zip(line, line[1:]):
            q = [(x + s * w / 2, y, z + b * h), (x + s * w / 2, y - a * out, z + b * h), (x + s * w / 2, y - c * out, z + d * h), (x + s * w / 2, y, z + d * h)]
            k.face(m, *(q if s < 0 else q[::-1]))
    for (a, b), (c, d) in zip(line, line[1:]):
        k.face(m, (x - w / 2, y - a * out, z + b * h), (x + w / 2, y - a * out, z + b * h), (x + w / 2, y - c * out, z + d * h), (x - w / 2, y - c * out, z + d * h))
    k.face(m, (x - w / 2, y - out, z + h), (x + w / 2, y - out, z + h), (x + w / 2, y, z + h), (x - w / 2, y, z + h))


def slit(k, x, y, z, h=.95, m=None):
    """A framed loophole with a small stone hood."""
    m = m or k.b
    k.box(k.dk, x, y, z, .15, .05, h)
    for s in (-1, 1):
        k.box(m, x + s * .15, y - .02, z - .08, .15, .13, h + .16)
    k.box(m, x, y - .03, z - .2, .56, .17, .12)
    corbel(k, m, x, y + .02, z + h - .06, .24, .3, .56)


def flower(k, m, x, y, z, r, petals=12):
    """A lotus roundel on a face at y that looks to -y."""
    def P(q, a, out): return x + q * r * math.cos(a), y - out * r, z + q * r * math.sin(a)
    n = petals * 2
    rings = [[P(q * (1 - f * (i % 2)), math.tau * i / n, o) for i in range(n)] for q, f, o in ((1.18, 0, 0), (1.18, 0, .14), (1.05, 0, .14), (1.0, .16, .04), (.62, .1, .17), (.3, 0, .05), (.27, 0, .15), (.02, 0, .22))]
    for a, c in zip(rings, rings[1:]):
        for i in range(n):
            k.face(m, a[i - 1], a[i], c[i], c[i - 1])


def post(k, m, x, y, z, H, r, n=12):
    """A baluster column with a lotus foot and a bell capital."""
    prof = [(1.75, 0), (1.75, .05), (1.45, .06), (1.6, .085), (1.5, .11), (1.05, .13), (1.3, .2), (1.38, .26), (1.2, .34), (.95, .46), (.82, .72), (.8, .8), (1., .815), (.85, .83), (1.05, .87), (1.6, .93), (1.75, .945), (1.75, 1.)]
    k.lat(m, x, y, z, [(a * r, b * H) for a, b in prof], n)


def fused(b, name, build):
    """A finished mesh cut with phase 3's stone tool. It needs no bevel later."""
    st = P3['Stone'](*(material(n) for n in ('Agra', 'Dholpur', 'Ochre')))
    build(st)
    me = st.mesh(name)
    me.name = PREFIX + name
    return me


def lay_out(e, s, d=0., z=0., stretch=1., inside=False):
    """Where a shape goes on edge e; stretch along the wall closes a row exactly."""
    x, y = E[e].at(s, d)
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(E[e].inner if inside else E[e].outer, 4, 'Z') @ Matrix.Diagonal((stretch, 1, 1, 1))


# ---------------------------------------------------------------- the high wall

def face_at(z): return .10 - .018 * z                               # the batter: the measured line is the face about 5 m up


def wall_profile(k):
    a, b, f = k.a, k.b, face_at
    p = [(3.1, -8.9, a), (3.1, -6.45, a), (3.32, -6.4, b), (3.32, -6.0, b), (3.02, -5.85, b), (.62, -.95, a), (.86, -.9, b), (.94, -.74, b), (.86, -.58, b), (.70, -.54, b), (.70, -.34, b),
         (.52, -.26, b), (.44, -.06, b), (.27, 0, b), (.27, .24, b), (f(.3), .32, b), (f(8.1), 8.1, a)]
    p += [(f(8.1) + d, z, b) for d, z in ((.10, 8.15), (.13, 8.24), (.13, 8.36), (.05, 8.42), (.05, 8.52), (0, 8.55))] + [(f(13.2), 13.2, a)]
    p += [(f(13.2) + d, z, b) for d, z in ((.09, 13.25), (.12, 13.36), (.09, 13.47), (0, 13.52))] + [(f(14.9), 14.9, a)]
    p += [(-.06, 14.96, b), (-.06, 15.1, b), (.10, 15.26, b), (.18, 15.34, b), (.18, 15.52, b), (.07, 15.6, b), (.02, 15.62, b), (.02, 16.52, a), (.10, 16.56, b), (.10, 16.66, b), (.02, 16.7, b),
          (-.76, 16.7, b), (-.76, WALK, a), (-THICK, WALK, k.rd), (-THICK, -9., a)]
    return p


def crest_ornament(k):
    """What repeats on the outside every five merlons: a stone hood for dropping things on people at the foot, and two rows of loopholes."""
    y = -face_at(14)
    for s in (-1, 1):
        corbel(k, k.b, s * .42, y, 13.36, .62, .66, .24)
    k.box(k.b, 0, y - .31, 14.0, 1.3, .68, .14)
    k.box(k.a, 0, y - .28, 14.14, 1.12, .58, .72)
    k.box(k.dk, 0, y - .585, 14.3, .14, .03, .42)
    for s in (-1, 1):
        k.box(k.b, s * .13, y - .6, 14.24, .1, .06, .54)
    v = [(-.66, y - .7, 14.84), (.66, y - .7, 14.84), (.66, y + .02, 15.2), (-.66, y + .02, 15.2)]
    k.face(k.b, *v)
    k.face(k.b, *[(p[0], p[1], p[2] - .1) for p in v[::-1]])
    for i in range(4):
        p, q = v[i], v[(i + 1) % 4]
        k.face(k.b, (*p[:2], p[2] - .1), (*q[:2], q[2] - .1), q, p)
    for x in (-3.82, -1.91, 1.91, 3.82):
        slit(k, x, y, 13.86, .62)
    for x in (-2.39, 2.39):
        slit(k, x, -face_at(9.8), 9.5, 1.05)


def merlons(b, n, block=None):
    """n carved merlons 1.91 apart. block = height of a piece of parapet under each (for the towers)."""
    def build(st):
        for i in range(n):
            P3['add_merlon'](st, b.mesh('Merlon'), ((i - (n - 1) / 2) * 1.91, 0, 0), 0)
        if block:
            w = n * 1.91 / 2 + .06
            st.prism([(-.36, -block), (.36, -block), (.36, -.02), (-.36, -.02)], -w, w, 1, True)
            for z in (-block, -.16):
                st.prism([(-.35, z), (-.40, z + .02), (-.45, z + .07), (-.45, z + .13), (-.41, z + .17), (.41, z + .17), (.41, z)], -w - .02, w + .02, 0)
    return fused(b, f'Wall merlons {n}{" on a parapet" if block else ""}', build)


def high_walls(b):
    with b.unit('Wall curtain') as k:
        for run in RUNS:
            sweep(k, run, wall_profile(k))
    b.put('Wall curtain', col='Walls/High wall', part='Wall', sure='A')
    with b.unit('Wall loopholes and hoods') as k:
        crest_ornament(k)
    five, one, hood = merlons(b, 5), merlons(b, 1), b.mesh('Wall loopholes and hoods')
    for e in range(len(E)):
        if e == EAST:
            continue
        for s0, s1 in free(e):
            s0, s1 = s0 + .12, s1 - .12
            n = max(1, round((s1 - s0) / 1.91))
            step, i = (s1 - s0) / n, 0
            while i < n:
                m = 5 if n - i >= 5 else 1
                s = s0 + (i + m / 2) * step
                b.add(five if m == 5 else one, lay_out(e, s, .36, 16.7, step / 1.91), 'Walls/Merlons', 'Wall', 'A')
                if m == 5:
                    b.add(hood, lay_out(e, s, stretch=step / 1.91), 'Walls/Loopholes', 'Wall', 'C')
                i += m


# ---------------------------------------------------------------- the lower walk and its guard rooms

def upper_blind_arch(k):
    """Inner face of the high wall above the lower walk: one shallow blind arch to a bay, with a loophole in it."""
    h, y = BAY / 2, -THICK - .24
    niche(k, k.a, 4.06, LOWER + .5, 11.7, 1.75, -h, h, LOWER - .02, 14.15, y, -THICK - .015, trim=k.b, d=.14, h=.04)
    k.box(k.b, 0, y - .04, LOWER, BAY, .16, .34)
    for d, z, t in ((.10, 14.12, .12), (.20, 14.24, .14), (.12, 14.38, .10)):
        k.box(k.b, 0, y + .1 - d / 2, z, BAY, .28 + d, t)
    slit(k, 0, -THICK - .02, 9.6, .95)
    for s in (-1, 1):
        flower(k, k.b, s * 2.02, y, 13.28, .26)


def leaf_door(k, w, z, h, y):
    """A closed timber door of planks with iron-bound rails."""
    n = round(w / .22)
    for i in range(n):
        k.box(k.wood, (i + .5 - n / 2) * w / n, y, z, w / n - .015, .07, h)
    for t in (.12, .45, .8):
        k.box(k.wood, 0, y - .05, z + t * h, w - .04, .06, .12)
    k.box(k.wood, 0, y - .06, z, .07, .08, h)


def guard_bay(k, floor, kind):
    """One bay of the lower walk, 7 gaz wide. White plaster below, red stone above, as the drawings of 1846 and 1854 show it:
    a tall arch, in it a door and two small windows. 'open' has a vaulted guard room without a front, 'blank' no arch,
    'landing' no arch and no parapet."""
    h, y, low = BAY / 2, -DEEP, floor - 1.1
    if kind in ('blank', 'landing'):
        k.face(k.iv, (-h, y, low), (h, y, low), (h, y, 7.45), (-h, y, 7.45))
        k.box(k.b, 0, y, low, BAY, .1, 1.1 + 2 * G / 2)
    else:
        w, deep = 5 * G, 1.7 if kind != 'open' else 6.
        niche(k, k.iv, w, low, floor + 3.7, 2.3, -h, h, low, 7.45, y, y + deep, back=k.iv, trim=k.b, d=.13, h=.05)
        for s in (-1, 1):                                           # red foot of the piers
            k.box(k.b, s * (w / 2 + (h - w / 2) / 2), y, low, h - w / 2, .12, 1.1 + G)
            k.box(k.b, s * (w / 2 + .03), y + .35, low, .1, .7, 1.1 + G)
            flower(k, k.b, s * 2.05, y, floor + 6.35 if floor < -.5 else floor + 6.1, .3)
        back = y + deep
        if kind == 'open':
            k.box(k.rd, 0, y + deep / 2 + .1, low, w, deep, 1.1 + .16)
            k.box(k.b, 0, y + .15, low, w, .4, 1.1 + .22)
            for s in (-1, 1):                                       # sleeping platforms along both sides, and a shelf niche at the back
                k.box(k.b, s * (w / 2 - .5), y + deep / 2 + .6, floor + .16, 1., deep - 1.4, .45)
                k.box(k.rd, s * (w / 2 - .5), y + deep / 2 + .6, floor + .61, 1.1, deep - 1.3, .07)
            niche(k, k.iv, 1.1, floor + 1.5, floor + 2.4, .6, -.8, .8, floor + 1.2, floor + 3.4, back - .1, back - .02, back=k.b)
        else:
            niche(k, k.b, 1.3, floor + .15, floor + 1.95, .62, -.95, .95, low, floor + 2.95, back - .16, back + .1, foot=True)
            leaf_door(k, 1.3, floor + .15, 2.45, back - .01)
            k.box(k.b, 0, back - .12, floor + 2.95, 2.1, .34, .12)
            k.box(k.rd, 0, y + deep / 2, low, w, deep, 1.1 + .13)
            for s in (-1, 1):
                k.frame(k.b, s * 1.02, back - .04, floor + 3.42, .86, 1.15, .1, .12)
                k.box(k.dk, s * 1.02, back - .012, floor + 3.5, .7, .02, 1.)
                for i in (-1, 0, 1):
                    k.box(k.b, s * 1.02 + i * .17, back - .05, floor + 3.5, .045, .05, 1.)
                for i in (1, 2, 3):
                    k.box(k.b, s * 1.02, back - .055, floor + 3.42 + i * .27, .7, .05, .045)
    for d, z, t in ((.12, 7.42, .14), (.26, 7.56, .16), (.16, 7.72, .1)):
        k.box(k.b, 0, y + .1 - d / 2, z, BAY, .2 + d, t)
    k.face(k.iv, (-h, y, 7.8), (h, y, 7.8), (h, y, LOWER - .12), (-h, y, LOWER - .12))
    k.box(k.b, 0, y + .05, LOWER - .16, BAY, .34, .16)
    k.face(k.rd, (-h, y, LOWER), (h, y, LOWER), (h, -THICK, LOWER), (-h, -THICK, LOWER))
    if kind != 'landing':
        k.box(k.a, 0, y + .16, LOWER, BAY, .32, .74)
        k.box(k.b, 0, y + .16, LOWER + .74, BAY, .44, .12)
    upper_blind_arch(k)


def climb(k, y0, width, z0, z1, run, steps, m, rail=.8):
    """A stair (or, with steps = 0, a ramp) against a wall face at y0, rising along +x from -run to 0, then a landing 2.6 long."""
    y1, yc, H = y0 - width, y0 - width / 2, z1 - z0
    def level(x): return z0 + H * max(0., min(1., (x + run) / run))
    if steps:
        for i in range(steps):
            k.box(k.rd, -run + (i + .5) * run / steps, yc, z0 - 1, run / steps + .03, width - .06, 1 + H * (i + 1) / steps)
    else:
        k.face(k.rd, (-run, y1, z0), (0, y1, z1), (0, y0, z1), (-run, y0, z0))
        for i in range(1, round(run / 1.2)):                        # low ribs give hooves a hold
            x = -run + i * 1.2
            k.box(k.b, x, yc, level(x) - .03, .16, width, .06)
    k.box(k.rd, 1.2, yc, z1 - .4, 2.4, width - .04, .4)
    n = max(2, round(run / 4.6))
    pitch, yo = run / n, y1 - .34
    def top(x): return level(x) + rail
    for i in range(n):                                              # the outer cheek with blind arches that grow with the stair
        a, c = -run + i * pitch, -run + (i + 1) * pitch
        room = level(a) - z0
        if room > 1.6:
            w = min(pitch - 1.2, 3.25)
            niche(k, m, w, z0 + .5, z0 + .5 + (room - .9) * .5, (room - .9) * .42, a, c, z0 - 1, top, yo, yo + .22, back=m, trim=k.b, d=.1, h=.03, cx=(a + c) / 2)
        else:
            k.face(m, (a, yo, z0 - 1), (c, yo, z0 - 1), (c, yo, top(c)), (a, yo, top(a)))
    k.face(m, (0, yo, z0 - 1), (2.6, yo, z0 - 1), (2.6, yo, z1 + rail), (0, yo, z1 + rail))
    k.face(m, (2.6, yo, z0 - 1), (2.6, y0, z0 - 1), (2.6, y0, z1 + rail), (2.6, yo, z1 + rail))
    k.face(m, (2.3, y0, z1), (2.3, y1, z1), (2.3, y1, z1 + rail), (2.3, y0, z1 + rail))
    k.face(m, (-run, y0, z0 - 1), (-run, yo, z0 - 1), (-run, yo, top(-run)), (-run, y0, z0))
    for (a, za), (c, zc) in (((-run, z0), (0, z1)), ((0, z1), (2.6, z1))):
        k.face(m, (c, y1, zc), (a, y1, za), (a, y1, za + rail), (c, y1, zc + rail))
        for o, t in ((.06, .12),):                                  # coping
            A, B = yo - o, y1 + o
            q = [(a, A, za + rail), (c, A, zc + rail), (c, B, zc + rail), (a, B, za + rail)]
            u = [(x, y, z + t) for x, y, z in q]
            k.face(k.b, *u)
            for i in range(4):
                k.face(k.b, q[i], q[(i + 1) % 4], u[(i + 1) % 4], u[i])
    k.box(k.b, 2.45, (y0 + yo) / 2, z1 + rail, .42, y0 - yo, .12)


# On which edge, how far along, and what: stairs and ramps from the ground to the lower walk, stairs from there to the wall-walk.
STAIRS = [(WEST, 270, 'stair'), (WEST, 190, 'ramp'), (WEST, 60, 'stair'), (WEST, 400, 'stair'), (WEST, 520, 'ramp'), (WEST, 600, 'stair'), (NW, 62, 'stair'), (NE, 120, 'ramp'),
          (NE2, 80, 'stair'), (SE, 88, 'stair'), (SOUTH, 110, 'ramp'), (SOUTH, 190, 'stair'), (SOUTH, 300, 'stair'), (SW, 60, 'stair')]
UPPER = [(WEST, 285), (WEST, 130), (WEST, 372), (WEST, 575), (NW, 80), (NE, 60), (NE, 180), (NE2, 60), (SE, 70), (SOUTH, 60), (SOUTH, 180), (SOUTH, 290), (SW, 80)]
ROWS = {WEST: None, NW: None, NW2: None, NW3: (0, 31), NE: (13, None), NE2: (None, 97), SE: (ST1 + 1.6, None), SOUTH: None, SW: None}


def corner(e, far):
    """How much a row of guard rooms must stop short of the end of an edge so that it meets the next row in one line."""
    a, c = (E[e], E[(e + 1) % len(E)]) if far else (E[e - 1], E[e])
    return max(0., DEEP * math.tan(((a.inner - c.inner + math.pi) % math.tau - math.pi) / 2))


def lower_walk(b):
    floors = {e: NORTH if e in (NW, NW2, NW3, NE, NE2) else IN for e in ROWS}
    for f, word in ((IN, ''), (NORTH, ' north')):
        for kind in ('door', 'open', 'blank', 'landing'):
            with b.unit(f'Wall guard room, {kind}{word}') as k:
                guard_bay(k, f, kind)
        for kind, (width, run, steps) in {'stair': (2.6, 15.4, 48), 'ramp': (4., 43., 0)}.items():
            with b.unit(f'Wall {kind} to the lower walk{word}') as k:
                climb(k, -DEEP + .02, width, f, LOWER, run, steps, k.iv)
    with b.unit('Wall stair to the wall-walk') as k:
        climb(k, -THICK - .02, 1.9, LOWER, WALK, 11.6, 36, k.a)
    ends = {}
    for e, lim in ROWS.items():
        lo, hi = lim or (None, None)
        lo, hi = corner(e, False) if lo is None else lo, E[e].L - corner(e, True) if hi is None else hi
        gate = {WEST: (g1[2] - W[0][1], g1[3] - W[0][1]), SOUTH: (W[14][0] - g23[1], W[14][0] - g23[0])}.get(e)
        ends[e] = lo, hi
        for a, c in ([(lo, gate[0]), (gate[1], hi)] if gate else [(lo, hi)]):
            n = max(1, round((c - a) / BAY))
            step = (c - a) / n
            kinds = [('door', 'door', 'open', 'door', 'door')[i % 5] for i in range(n)]
            for ee, s, kind in STAIRS:
                if ee == e and a < s < c:
                    j = min(n - 1, int((s - a) / step))
                    run, steps = (15.4, 48) if kind == 'stair' else (43., 0)
                    for i in range(max(0, int((a + (j + .5) * step - 1.3 - run - a) / step)), j):
                        kinds[i] = 'blank'
                    kinds[j] = 'landing'
                    word = '' if floors[e] == IN else ' north'
                    b.add(b.mesh(f'Wall {kind} to the lower walk{word}'), lay_out(e, a + (j + .5) * step - 1.3, inside=True), 'Supposition/Wall stairs', 'Wall', 'D')
            for i, kind in enumerate(kinds):
                word = '' if floors[e] == IN else ' north'
                b.add(b.mesh(f'Wall guard room, {kind}{word}'), lay_out(e, a + (i + .5) * step, stretch=step / BAY, inside=True), 'Walls/Lower walk', 'Lower walk', 'A')
    for e, s in UPPER:
        b.add(b.mesh('Wall stair to the wall-walk'), lay_out(e, s, inside=True), 'Supposition/Wall stairs', 'Wall', 'D')
    # Corners between two rows, and the closed ends of rows.
    for e, f in ((WEST, NW), (NW, NW2), (NW2, NW3), (NE, NE2), (SE, SOUTH), (SOUTH, SW), (SW, WEST)):
        s, t, z = ends[e][1], ends[f][0], min(floors[e], floors[f]) - .6
        v = E[e].at(E[e].L, THICK - .3), E[f].at(0, THICK - .3)
        poly = [E[e].at(s, THICK - .3), E[e].at(s, DEEP), E[f].at(t, DEEP), E[f].at(t, THICK - .3), v[0]]
        if math.dist(poly[1], poly[2]) < .05:
            poly.pop(2)
        b.prism(f'Wall corner of the lower walk {e}', poly, z, LOWER - .012, 'Flagstone', 'Walls/Lower walk', 'Lower walk', 'A', side='Lime')
        if len(poly) > 4:
            q = [E[e].at(s, DEEP), E[f].at(t, DEEP)]
            with b.unit(f'Wall corner parapet {e}') as k:
                sweep(k, q[::-1], [(0, LOWER, k.a), (0, LOWER + .74, k.a), (.06, LOWER + .75, k.b), (.06, LOWER + .86, k.b), (-.38, LOWER + .86, k.b), (-.38, LOWER + .75, k.b), (-.32, LOWER + .74, k.b), (-.32, LOWER, k.a)])
            b.put(f'Wall corner parapet {e}', col='Walls/Lower walk', part='Lower walk', sure='A')
    for e, s, d in ((NW3, ends[NW3][1], .4), (NE, ends[NE][0], -.4), (NE2, ends[NE2][1], .4), (SE, ends[SE][0], -.4)):
        b.prism(f'Wall end of the lower walk {e}', [E[e].at(s, THICK - .3), E[e].at(s, DEEP + .05), E[e].at(s + d, DEEP + .05), E[e].at(s + d, THICK - .3)], floors[e] - 1, LOWER + .86, 'Agra', 'Walls/Lower walk', 'Lower walk', 'C', side='Lime')
    # The low parapet on the inner edge of the wall-walk, open where a stair arrives.
    with b.unit('Wall-walk parapet') as k:
        for run in RUNS:
            pieces, cut = [[run[0]]], []
            for p, q in zip(run, run[1:]):
                e = next(i for i, ed in enumerate(E) if abs(ed.out(p)) < .02 and abs(ed.out(q)) < .02 and abs(heading(p, q) - ed.inner) < .01)
                for s in sorted(s for ee, s in UPPER if ee == e and E[e].along(p) < s < E[e].along(q)):
                    pieces[-1].append(E[e].at(s - .1))
                    pieces.append([E[e].at(s + 2.4)])
                pieces[-1].append(q)
            for piece in pieces:
                o = -THICK
                sweep(k, piece, [(o + .36, WALK - .1, k.a), (o + .36, WALK + .72, k.a), (o + .42, WALK + .73, k.b), (o + .42, WALK + .85, k.b), (o - .10, WALK + .85, k.b), (o - .10, WALK + .73, k.b),
                                 (o - .03, WALK + .72, k.b), (o - .03, WALK - .18, k.a), (o - .16, WALK - .2, k.b), (o - .16, WALK - .4, k.b), (o - .06, WALK - .5, k.b), (o + .1, WALK - .52, k.b)])
    b.put('Wall-walk parapet', col='Walls/High wall', part='Wall', sure='A')


# ---------------------------------------------------------------- towers

def chhatri(k, z, r, m, dome, trim, flutes=0):
    """An open pavilion: eight columns, cusped arches, deep eave, dome and gilt finial."""
    k.lat(m, 0, 0, z, [(0, 0), (1.12 * r, 0), (1.12 * r, .05 * r), (1.06 * r, .07 * r), (1.06 * r, .15 * r), (1.1 * r, .17 * r), (1.1 * r, .2 * r), (0, .2 * r)], 8)
    z += .2 * r
    a, side = .80 * r, 2 * .80 * r * math.tan(math.pi / 8)
    for i in range(8):
        t = (i + .5) * math.pi / 4
        post(k, m, .866 * r * math.cos(t), .866 * r * math.sin(t), z, 1.02 * r, .082 * r, 10)
        k.lat(m, .866 * r * math.cos(t), .866 * r * math.sin(t), z + 1.0 * r, [(.115 * r, 0), (.115 * r, .46 * r)], 8)
        j = len(k.F)
        k.arch(m, 0, -a, z, side - .19 * r, .98 * r, .30 * r, 1.46 * r, .12 * r, 5, trim)
        for x in (-side / 2 + .1 * r, 0, side / 2 - .1 * r):
            corbel(k, m, x, -a - .05 * r, z + 1.24 * r, .38 * r, .26 * r, .07 * r)
        k.box(m, 0, -a, z + .1 * r, side - .2 * r, .06 * r, .06 * r)
        k.box(m, 0, -a, z + .26 * r, side - .2 * r, .09 * r, .05 * r)
        for x in (-.2, 0, .2):
            k.box(m, x * side, -a, z, .05 * r, .06 * r, .28 * r)
        k.rot(j, r=i * math.pi / 4)
    q = r / math.cos(math.pi / 8)
    k.lat(m, 0, 0, z, [(0, 1.44 * r), (.80 * q, 1.44 * r), (1.30 * q, 1.36 * r), (1.32 * q, 1.37 * r), (1.32 * q, 1.42 * r), (.84 * q, 1.60 * r), (.84 * q, 1.70 * r), (.80 * q, 1.72 * r), (0, 1.72 * r)], 8)
    k.lat(trim, 0, 0, z, [(.845 * q, 1.61 * r), (.875 * q, 1.63 * r), (.875 * q, 1.66 * r), (.845 * q, 1.68 * r)], 8)
    k.lat(dome, 0, 0, z, [(.80 * r, 1.70 * r), (.80 * r, 1.86 * r)], 32)
    k.kupola(dome, 0, 0, z + 1.84 * r, .92 * r, 1.22 * r, flutes, False)


def tower(k, R, n, fr):
    """A wall tower, R to its face. Splayed foot, moulded plinth, string courses on a level with those of the wall, a head carried
    on brackets, and on it a raised pavilion. The deck is on a level with the wall-walk, so the round of the guard goes on."""
    a, b = k.a, k.b
    prof = [(2.9, -8.9, a), (2.9, -6.45, a), (3.12, -6.4, b), (3.12, -6.0, b), (2.82, -5.85, b), (.55, -.95, a), (.80, -.9, b), (.88, -.74, b), (.80, -.58, b), (.64, -.54, b), (.64, -.34, b), (.46, -.26, b),
            (.38, -.06, b), (.21, 0, b), (.21, .24, b), (.06, .32, b), (0, 8.1, a), (.12, 8.15, b), (.16, 8.24, b), (.16, 8.36, b), (.07, 8.42, b), (.07, 8.52, b), (0, 8.55, b), (-.04, 11.5, a),
            (.08, 11.55, b), (.12, 11.65, b), (.08, 11.75, b), (-.03, 11.8, b), (-.03, 13.0, a), (.10, 13.05, b), (.10, 13.2, b), (.70, 13.22, b), (.76, 13.28, b), (.76, 13.46, b), (.60, 13.54, b),
            (.60, 15.0, a), (.66, 15.05, b), (.72, 15.14, b), (.72, 15.3, b), (.62, 15.38, b), (-R, WALK, k.rd)]
    turned(k, [(R + o, z, m) for o, z, m in prof], n)
    parts = n if n == 8 else 16                                     # faces of the head
    head = 2 * (R + .6) * math.tan(math.pi / parts)
    for i in range(parts):
        j = len(k.F)
        per = round(head / 1.75)
        for q in range(per):
            x, w = (q + .5 - per / 2) * head / per, head / per
            for s in (-.25, .25):
                corbel(k, b, x + s * w, -R + .06 + (0 if n == 8 else .02), 12.02, .72, 1.2, .26)
            niche(k, b, w * .56, 13.92, 14.42, .34, x - w / 2 + .04, x + w / 2 - .04, 13.72, 14.92, -R - .70, -R - .605, back=a, lobes=5)
        if parts == 8 or i % 2 == 0:
            slit(k, 0, -R + .02, 9.4, 1.05)
            slit(k, 0, -R - .01, 3.6, 1.05)
        k.rot(j, r=i * math.tau / parts)
    d, start = fr * 1.12, len(k.F)                                  # the drum under the pavilion, with a door to the stair inside
    turned(k, [(d + .16, WALK - .02, b), (d + .16, WALK + .25, b), (d, WALK + .32, b), (d, 17.3, a), (d + .1, 17.36, b), (d + .1, 17.5, b), (0, 17.5, k.rd)], 8)
    s = 2 * d * math.tan(math.pi / 8)
    for i in range(8):
        j = len(k.F)
        if i == 4:
            niche(k, b, .84, WALK + .12, WALK + 1.2, .42, -s / 2 + .1, s / 2 - .1, WALK, 17.25, -d - .08, -d + .02, back=k.wood)
        else:
            niche(k, b, s * .5, WALK + .5, WALK + 1.1, .4, -s / 2 + .1, s / 2 - .1, WALK + .3, 17.25, -d - .06, -d - .005, back=a, lobes=5)
        k.rot(j, r=i * math.pi / 4)
    chhatri(k, 17.5, fr, b, b, k.c)
    k.rot(start, y=-1.)                                             # it stands towards the ditch, the walk behind it stays free


def wall_towers(b):
    sizes = {'round': 4.35, 'octagon': 4.85, 'great': 6.5}
    for kind, R in sizes.items():
        with b.unit(f'Wall tower, {kind}') as k:
            tower(k, R, 48 if kind == 'round' else 8, 2.9 if kind == 'great' else 2.2)
    crest = merlons(b, 1, 1.32)
    for t in tops():
        x, y, across, shape, sure = t
        kind = 'round' if shape == 'round' else 'great' if across > 12 else 'octagon'
        R, s = sizes[kind], across / 2 / sizes[kind]
        near_edges = sorted((away((x, y), [ed.p, ed.q]), i) for i, ed in enumerate(E) if i != EAST)[:2]
        ox, oy = (sum(E[i].n[a] for d, i in near_edges if d < R) for a in (0, 1))
        out = math.atan2(oy, ox)                                    # the way it looks
        turn = round((out + math.pi / 2) / (math.pi / 4)) * math.pi / 4
        b.add(b.mesh(f'Wall tower, {kind}'), Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Diagonal((s, s, 1, 1)), 'Walls/Towers', 'Towers', sure)
        parts = 16 if kind == 'round' else 8
        r = (R + .6 - .37) * s
        side = 2 * r * math.tan(math.pi / parts)
        per = 1 if parts == 16 else round(side / 1.95)
        for i in range(parts):
            a = i * math.tau / parts
            for q in range(per):
                u = (q + .5 - per / 2) * side / per
                px, py = x + r * math.sin(a) + u * math.cos(a), y - r * math.cos(a) + u * math.sin(a)
                if min(max(ed.out((px, py)), 0) + (0 if -1.2 < ed.along((px, py)) < ed.L + 1.2 else 9) for i2, ed in enumerate(E) if i2 in [j for _d, j in near_edges]) > .1 or all(
                        E[j].out((px, py)) > .1 or not -1 < E[j].along((px, py)) < E[j].L + 1 for _d, j in near_edges):
                    b.add(crest, Matrix.Translation((px, py, 16.72)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((side / per / 1.91, 1, 1, 1)), 'Walls/Towers', 'Towers', sure)


def rail(k, m, w, z, h, y, n):
    """A pierced stone balustrade between two posts: foot, handrail, and a lattice of crossed bars in two rows."""
    for s in (-1, 1):
        k.box(m, s * w / 2, y, z, .18, .22, h + .06)
        k.lat(m, s * w / 2, y, z + h + .06, [(.11, 0), (.12, .05), (.05, .08), (.085, .15), (.05, .22), (0, .27)], 8)
    lo, hi, step = z + .16, z + h - .12, (w - .18) / n
    k.box(m, 0, y, z, w - .18, .15, .16)
    k.box(m, 0, y, hi, w - .18, .17, .12)
    for i in range(n):
        x = (i + .5 - n / 2) * step
        for u, v in ((-1, 1), (1, -1)):
            for row in (0, 1):
                a, c = lo + (hi - lo) * row / 2, lo + (hi - lo) * (row + 1) / 2
                if (i + row) % 2 == (u > 0):
                    k.rod(m, (x + u * step / 2, y, a), (x + v * step / 2, y, c), .042, .042, 4)


def river_tower(k, m, wall, trim, dome, shut, arrive, side):
    """Shah Burj and its red twin: 16 gaz across, three storeys (Waris, Asar). Foot with blind arches; an eight-sided room behind
    double arches, 10 gaz high; an eight-sided room with a gallery of 24 columns; an open pavilion of 8 columns with a dome.
    shut = the faces (0 south, counter-clockwise) that get no balustrade, because a way or the canal passes there; arrive = the face
    where the wall-walk comes in, a little to the side of its middle."""
    A, a, b = SHAH[2] / 2, k.a, k.b
    turned(k, [(A + 1.0, -12, b), (A + 1.0, -7.2, b), (A + .85, -7.05, b), (A + .85, -6.65, b), (A + .55, -6.4, b), (A + .28, -6.2, b)], 8)
    turned(k, [(A + .28, -.95, b), (A + .42, -.9, b), (A + .42, -.7, b), (A + .33, -.64, b), (A + .33, -.46, a), (A + .52, -.32, b), (A + .74, -.12, b), (A + .74, .1, b), (A + .6, .2, b), (A - .4, .2, k.rd)], 8)
    S0, S = 2 * (A + .28) * math.tan(math.pi / 8), 2 * A * math.tan(math.pi / 8)
    # first storey
    turned(k, [(A + .14, .2, m), (A + .14, .62, m), (A + .02, .72, m)], 8)
    turned(k, [(A, 7.1, m), (A + .1, 7.14, trim), (A + .1, 7.26, trim), (A, 7.3, m), (A, 7.72, m), (A + 1.1, 7.36, m), (A + 1.14, 7.38, m), (A + 1.14, 7.48, m), (A + .02, 7.96, m), (A + .02, 8.32, m), (A + .1, 8.36, trim),
               (A + .1, 8.5, trim), (3.2, 8.5, k.rd)], 8)
    k.lat(k.ma, 0, 0, .30, [(0, .13), (A + .1, .13), (A + .1, 0)], 8)
    k.lat(wall, 0, 0, 6.35, [(3.6, 0), (3.3, .1), (3.0, .3), (2.2, .62), (1.1, .82), (0, .88)], 32)
    k.fountain(0, 0, .43, 1.5 * G, k.ma, 8)
    # second storey
    B = 5.85
    T = 2 * B * math.tan(math.pi / 8)
    turned(k, [(3.0, 13.0, wall), (B + .17, 13.0, wall), (B + .17, 13.34, m), (B + 1.22, 12.98, m), (B + 1.26, 13.0, m), (B + 1.26, 13.1, m), (B + .19, 13.58, m), (B + .19, 13.98, m), (B + .27, 14.02, trim), (B + .27, 14.2, trim),
               (0, 14.2, k.rd)], 8)
    for i in range(8):
        j = len(k.F)
        niche(k, a, 4 * G, -5.8, -3.2, 1.7, -S0 / 2, S0 / 2, -6.2, -.95, -A - .28, -A - .04, back=a, trim=b, d=.13, h=.05)
        for s in (-1, 1):
            flower(k, b, s * 1.95, -A - .28, -1.75, .3)
        k.box(b, 0, -A - .12, -5.8, 2.0, .16, .16)
        niche(k, m, 4 * G, .43, 3.7, 1.85, -S / 2, S / 2, .2, 7.12, -A, -A + .8, trim=trim, d=.15, h=.06, foot=False)
        niche(k, m, 2.03, .43, 3.05, 1.25, -1.63, 1.63, .43, 5.7, -A + .8, -3.3, lobes=7, trim=trim, d=.1, h=.04, foot=False)
        niche(k, wall, 2.03, .43, 3.05, 1.25, -1.37, 1.37, .43, 6.4, 3.25, 3.31, lobes=7, trim=trim, d=.08, h=.03, foot=False)
        k.frame(trim, 0, -A - .02, .9, S - .55, 5.95, .1, .1)
        for s in (-1, 1):
            flower(k, trim, s * 1.62, -A, 5.75, .3)
            k.box(m, s * (S / 2 - .02), -A + .02, .7, .2, .16, 6.4)
        if i not in shut:
            rail(k, m, 4 * G - .1, .43, .95, -A + .4, 9)
        for x in (-2.1, -1.26, -.42, .42, 1.26, 2.1):
            corbel(k, m, x, -A + .02, 6.86 + .46, .92, .3, .16)
            corbel(k, m, x * .92, -B - .15, 12.98, .95, .27, .15)
        for q in (-1, 0, 1):
            x = q * T / 3
            post(k, m, x - T / 6, -B, 8.5, 3.15, .14)
            k.box(m, x - T / 6, -B, 11.6, .30, .25, 1.42)
            k.arch(m, x, -B, 8.5, T / 3 - .24, 3.1, .62, 4.52, .26, 5, trim)
        rail(k, m, T - .3, 8.5, .72, -B, 9)
        niche(k, wall, 1.5, 8.5, 10.75, .85, -1.36, 1.36, 8.5, 13.02, -3.25, -2.95, back=k.wood if i % 2 else k.dk, lobes=5, trim=trim, d=.1, h=.04)
        if i == arrive:
            for q in range(6):
                k.box(k.rd, side * 1.45, -6.45 + .3 * q + .16, 14.2, 1.5, .34, 1.2 - .2 * q)
            for x in (side * 1.45 - .95, side * 1.45 + .95):
                k.box(m, x, -5.5, 14.2, .2, 1.9, 1.5)
        else:
            rail(k, m, 2 * (B + .1) * math.tan(math.pi / 8) - .1, 14.2, .7, -B - .1, 9)
        k.rot(j, r=i * math.pi / 4)
    chhatri(k, 14.2, 3.55, m, dome, trim, 24)


def cascade(k):
    """The water of the canal, after it has crossed the Shah Burj, falls down a carved slab to the river (Waris; Asar). Face to -y."""
    A = SHAH[2] / 2
    y0, y1, z0, z1, w = -A - .85, -A - 2.6, -.1, -6.7, 1.3
    for s in (-1, 1):
        k.face(k.b, *[(s * (w / 2 + .3), y, z) for y, z in ((y0 + .9, z0 + .35), (y0, z0 + .35), (y1, z1 + .35), (y1, -8.2), (y0 + .9, -8.2))][:4])
        k.face(k.b, *[(s * (w / 2 + .3), y, z) for y, z in ((y0 + .9, z0 + .35), (y1, -8.2), (y0 + .9, -8.2))])
        k.face(k.b, *[(s * x, y, z) for x, y, z in ((w / 2, y0, z0 + .35), (w / 2 + .3, y0, z0 + .35), (w / 2 + .3, y1, z1 + .35), (w / 2, y1, z1 + .35))])
        k.face(k.b, *[(s * w / 2, y, z) for y, z in ((y0, z0 + .35), (y1, z1 + .35), (y1, z1 - .1), (y0, z0 - .1))])
    k.face(k.b, (-w / 2 - .3, y1, -8.2), (w / 2 + .3, y1, -8.2), (w / 2 + .3, y1, z1), (-w / 2 - .3, y1, z1))
    n = 22
    for i in range(n):                                              # fish-scale steps break the sheet
        a, c = i / n, (i + 1) / n
        def P(x, t, up): return x, y0 + (y1 - y0) * t - up * .5, z0 + (z1 - z0) * t + up * .15
        for q in range(4):
            x = (q - 2) * w / 4 + (.5 * w / 4 if i % 2 else 0)
            if x + w / 4 <= w / 2 + 1e-6:
                k.face(k.w, P(x, a, 0), P(x + w / 8, c, .16), P(x + w / 4, a, 0))
        k.face(k.b, P(-w / 2, a, 0), P(w / 2, a, 0), P(w / 2, c, 0), P(-w / 2, c, 0))
    k.box(k.w, 0, y0 + .3, z0 - .12, w + .1, 1.3, .1)
    k.lat(k.b, 0, y1 - 1.0, -8.2, [(2.2, 0), (2.2, .85), (2.3, .9), (2.3, 1.05), (1.95, 1.1), (1.9, .8), (0, .8)], 8)


def river_towers(b):
    with b.unit('Wall Shah Burj') as k:
        river_tower(k, k.w, k.iv, k.w, k.w, (0, 5, 6), 5, 1)
    b.put('Wall Shah Burj', SHAH[0], SHAH[1], col='Walls/River towers', part='Shah Burj', sure='B')
    with b.unit('Wall Asad Burj') as k:
        river_tower(k, k.b, k.iv, k.c, k.w, (4, 5, 6, 7), 7, -1)
    b.put('Wall Asad Burj', ASAD[0], ASAD[1], col='Walls/River towers', part='Asad Burj', sure='B')
    with b.unit('Wall fall of the Shah Burj') as k:
        cascade(k)
    b.put('Wall fall of the Shah Burj', SHAH[0], SHAH[1], r=math.pi / 2, col='Walls/River towers', part='Shah Burj', sure='B')
    A = SHAH[2] / 2
    x0, x1 = SHAH[0] + A + .85, SHAH[0] + A + 2.6
    import bpy
    me = bpy.data.meshes.new(PREFIX + 'Wall falling water')
    n = 40
    me.from_pydata([(x0 + (x1 - x0) * i / n + .05 + .03 * (i % 2), SHAH[1] + s * .62, -.06 + (-6.66 + .06) * i / n) for i in range(n + 1) for s in (-1, 1)], [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)])
    me.materials.append(material('Canal'))
    me.attributes.new('qm_carved', 'FLOAT', 'FACE').data.foreach_set('value', [1.] * n)
    b.add(me, Matrix.Identity(4), 'Walls/River towers', 'Shah Burj', 'B')
    b.water('Wall basin of the fall', [(x1 + 1.0 + 1.95 * math.cos(i * math.pi / 4), SHAH[1] + 1.95 * math.sin(i * math.pi / 4)) for i in range(8)], -7.28, 'Walls/River towers', 'Shah Burj', 'D')


def musamman_foot(k):
    """Foot of the Musamman Burj, up to the terrace. Its lower storey is a portico, three of its five river sides open (List of
    Monuments); in it the Khizri gate, from which stairs lead up into the palace."""
    A, t = MUSAMMAN[2] / 2, math.tan(math.pi / 8)
    turned(k, [(A + .75, -10, k.b), (A + .75, -7.3, k.b), (A + .6, -7.2, k.b), (A + .6, -6.95, k.b), (A + .1, -6.9, k.b), (0, -6.9, k.rd)], 8)
    turned(k, [(A, -.95, k.b), (A + .14, -.9, k.b), (A + .14, -.7, k.b), (A + .05, -.64, k.b), (A + .05, -.46, k.a), (A + .22, -.32, k.b), (A + .4, -.12, k.b), (A + .4, .1, k.b), (A + .3, .2, k.b), (0, .2, k.rd)], 8)
    turned(k, [(A - .4, -1.0, k.iv), (2.6, -1.0, k.iv), (1.4, -.8, k.iv), (0, -.72, k.iv)], 8)
    S = 2 * A * t
    for i in range(8):                                              # 0 south, 2 east, 4 north
        j = len(k.F)
        pierced = i in (1, 2, 3)
        niche(k, k.a, 2.44, -6.9 if pierced else -6.1, -4.0, 1.5, -S / 2, S / 2, -6.95, -.95, -A, -A + (.95 if pierced else .24), back=None if pierced else k.a, trim=k.b, d=.12, h=.05, foot=not pierced)
        for s in (-1, 1):
            flower(k, k.b, s * 1.32, -A, -1.7, .24)
            k.box(k.b, s * (S / 2 - .01), -A + .03, -6.9, .2, .18, 5.95)
        if pierced:
            niche(k, k.iv, 2.44, -6.9, -4.0, 1.5, -1.42, 1.42, -6.9, -.95, A - .95, A - .9, foot=False)      # inner side of the opposite pier wall
        k.rot(j, r=i * math.pi / 4)
    # the gate itself, on the west side of the portico
    k.box(k.iv, -1.35, 0, -6.9, .5, 6.4, 5.95)
    j = len(k.F)
    niche(k, k.b, 1.9, -6.75, -4.75, .95, -1.6, 1.6, -6.9, -3.1, -.32, .2)
    leaf_door(k, 1.9, -6.75, 2.95, -.09)
    k.box(k.b, 0, -.1, -3.1, 3.4, .5, .16)
    k.box(k.b, 0, -.75, -6.9, 2.6, .5, .15)
    k.rot(j, x=-1.1, r=math.pi / 2)


# ---------------------------------------------------------------- the river wall

def river_bay(k, kind):
    """One bay of the river wall, 7 gaz wide: moulded plinth, a tall blind arch in two planes, cornice under the palace terrace."""
    h, a, b = BAY / 2, k.a, k.b
    straight(k, [(.66, -9.4, b), (.66, -7.15, b), (.58, -7.05, b), (.58, -6.7, b), (.48, -6.62, b), (.52, -6.5, b), (.48, -6.38, b), (.34, -6.3, b), (.30, -6.2, b)], -h, h)
    niche(k, a, 4.4, -5.75, -3.05, 1.95, -h, h, -6.2, -.93, -.30, -.17, trim=b, d=.13, h=.05)
    niche(k, a, 3.6, -5.55, -3.15, 1.72, -2.25, 2.25, -5.75, -1.0, -.17, -.03, back=a, trim=b, d=.09, h=.035)
    for s in (-1, 1):
        k.box(b, s * h, -.31, -6.2, .34, .10, 5.27)
        flower(k, b, s * 2.05, -.30, -1.62, .27)
    if kind == 'niche':
        niche(k, b, 1.05, -4.55, -3.55, .55, -.78, .78, -4.85, -2.65, -.11, -.045, back=a, lobes=5, trim=b, d=.07, h=.03)
        k.box(b, 0, -.12, -4.95, 1.8, .2, .1)
        k.box(b, 0, -.12, -2.65, 1.74, .16, .09)
    else:
        flower(k, b, 0, -.04, -3.3, .52, 16)
        slit(k, 0, -.04, -5.2, .8)
    k.scallop(b, 0, -.33, -.66, .14, .22, BAY * .96)
    straight(k, [(.30, -.95, b), (.44, -.90, b), (.44, -.72, b), (.33, -.67, b), (.33, -.44, a), (.48, -.33, b), (.62, -.14, b), (.62, .06, b), (.52, .13, b), (.45, .2, b), (-.5, .2, k.rd)], -h, h)


def river_wall(b):
    for kind in ('niche', 'roundel'):
        with b.unit(f'Wall river bay, {kind}') as k:
            river_bay(k, kind)
    ed, half = E[EAST], MUSAMMAN[2] / 2
    top = W[12][1]
    A, B = SHAH[1] - SHAH[2] / 2 - .1, ASAD[1] + ASAD[2] / 2 + .1
    i = 0
    for y1, y0 in ((A, MUSAMMAN[1] + half - .25), (MUSAMMAN[1] - half + .25, B)):
        n = round((y1 - y0) / BAY)
        step = (y1 - y0) / n
        for q in range(n):
            b.add(b.mesh('Wall river bay, ' + ('niche', 'roundel')[i % 2]), lay_out(EAST, top - y1 + (q + .5) * step, stretch=step / BAY), 'Walls/River wall', 'River wall', 'A')
            i += 1
    # Parapets where no palace stands at the edge.
    small = P3['merlon_mesh']('Wall small merlon', .66, .69, -.15, .15, [], False)

    def build(st):
        w = 4 * G / 2
        st.prism([(-.17, 0), (.17, 0), (.17, .54), (-.17, .54)], -w, w, 1, True)
        st.prism([(-.17, .04), (-.21, .06), (-.21, .12), (-.17, .15)], -w, w, 0)
        st.prism([(-.17, .44), (-.20, .45), (-.23, .49), (-.23, .54), (-.2, .56), (.2, .56), (.2, .52), (.17, .48)], -w, w, 0)
        for q in range(5):
            P3['add_merlon'](st, small, ((q - 2) * 4 * G / 5, 0, .555), 0)
    red = fused(b, 'Wall river parapet', build)
    with b.unit('Wall marble balustrade') as k:
        for z, h, t in ((0, .12, .28), (.12, .76, .14), (.88, .1, .24)):         # "solid", says the report of 1906
            k.box(k.w, 0, 0, z, 4 * G, t, h)
        for x in (-1, 0, 1):
            for y in (-.07, .07):
                k.frame(k.w, x * 4 * G / 3, y, .18, .98, .64, .06, .05)
        k.box(k.w, 2 * G, 0, 0, .2, .3, 1.02)
    with b.unit('Wall red balustrade') as k:
        rail(k, k.b, 4 * G, 0, .95, 0, 12)
        k.box(k.b, 0, 0, 0, 4 * G, .24, .1)
        k.box(k.b, 0, 0, .95, 4 * G, .2, .07)
    with b.unit('Wall purdah screen') as k:
        river_screen(k)
    stand = {'7': (-23.1, 23.8), '12': (-138.9, -116.2)}            # where the walls of these two really begin
    taken = sorted((stand.get(p['code'], extent(p['shape'])[2:]) for p in C.P if p['kind'] in ('palace',) and extent(p['shape'])[1] > 483.5))
    lo, gaps = B, []
    for a, c in taken:
        if a - lo > 1.:
            gaps.append((lo, a))
        lo = max(lo, c)
    if A - lo > 1.5:
        gaps.append((lo, A))
    screens = 0
    for a, c in gaps:
        south, north = PART['7']['shape'], PART['8']['shape']
        if abs(a - extent(south)[3]) < .1 and abs(c - extent(north)[2]) < .1:
            me, w, sure = b.mesh('Wall purdah screen'), 5.8, 'B'
        elif extent(PART['8']['shape'])[3] - .1 < a < extent(PART['10']['shape'])[2]:
            me, w, sure = b.mesh('Wall marble balustrade'), 4 * G, 'B'
        elif a > extent(PART['10']['shape'])[2]:
            me, w, sure = b.mesh('Wall red balustrade'), 4 * G, 'D'
        else:
            me, w, sure = red, 4 * G, 'D'
        n = max(1, round((c - a) / w))
        for q in range(n):
            y = a + (q + .5) * (c - a) / n
            b.add(me, Matrix.Translation((484.4, y, TERRACE)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Diagonal(((c - a) / n / w, 1, 1, 1)), 'Walls/River wall' if sure == 'B' else 'Supposition/River parapet', 'River wall', sure)
    with b.unit('Wall purdah end') as k:                            # joins the screen to the corner of the Rang Mahal
        for z, w, d, h in ((0, 1.42, .62, .4), (.4, 1.3, .5, 3.5), (3.9, 1.42, .62, .14)):
            k.box(k.b, 0, 0, z, w, d, h)
    b.put('Wall purdah end', 483.85, 23.32, TERRACE, col='Walls/River wall', part='River wall', sure='B')
    with b.unit('Wall foot of the Musamman Burj') as k:
        musamman_foot(k)
    b.put('Wall foot of the Musamman Burj', MUSAMMAN[0], MUSAMMAN[1], col='Walls/River wall', part='8', sure='A')
    print('river parapet between palaces:', [(round(a, 1), round(c, 1)) for a, c in gaps])


def river_screen(k):
    """The high red screen that hid the court between the Rang Mahal and the emperor's rooms: pierced panels between piers."""
    w, H = 5.8, 3.9
    for s in (-1, 1):
        k.box(k.b, s * w / 2, 0, 0, .5, .46, H)
        k.box(k.b, s * w / 2, 0, 0, .62, .58, .4)
    k.box(k.a, 0, 0, 0, w, .3, .75)
    k.box(k.b, 0, 0, .75, w, .42, .1)
    for q in (-1, 0, 1):
        x = q * 1.78
        k.arch(k.b, x, 0, .85, 1.5, 1.55, .62, 2.5, .3, 7, k.c)
        k.box(k.b, x - .89, 0, .85, .28, .32, 2.5)
        j = len(k.F)
        k.clerestory(0, .02, .85, 1.5, 2.15, 0, 7, k.b)
        k.rot(j, x=x)
    k.box(k.b, .89 + 1.78, 0, .85, .28, .32, 2.5)
    k.box(k.a, 0, 0, 3.35, w, .32, .4)
    k.box(k.b, 0, 0, 3.7, w, .5, .12)
    for q in range(8):
        k.batt(k.b, (q - 3.5) * w / 8, 0, 3.82, .66, .62, .24)


# ---------------------------------------------------------------- gates in the high wall, the Water Gate, the postern

def gate_block(k, sill, w, spring, rise, title):
    """A tall gate block that breaks forward on both sides of the high wall: a passage under two arches, open timber doors, over it a
    great blind arch, merlons on top. Outer side to -y. sill, spring as levels."""
    a, b, X, Y0, Y1, top = k.a, k.b, 6., -1.0, THICK + .7, 16.7
    split = spring + rise + 1.6
    for face, (yf, yb) in enumerate(((Y0, 1.5), (-Y1, -1.5))):
        j = len(k.F)
        niche(k, b, w + .9, sill, spring, rise + .35, -X, X, -9, split, yf, yf + .55, trim=k.c, d=.16, h=.06, foot=False)
        niche(k, b, w, sill, spring, rise, -w / 2 - .5, w / 2 + .5, sill, spring + rise + .4, yf + .55, yb + .02, foot=False)
        for s in (-1, 1):
            flower(k, k.c, s * (w / 2 + .75), yf, spring + rise + .1, .34)
            k.box(b, s * (X - .3), yf - .06, max(sill, -8.9), .6, .2, top - max(sill, -8.9))
        k.box(b, 0, yf - .05, split - .1, 2 * X, .22, .16)
        for s in (-1, 1):                                           # frame round the doorway, open at the foot
            k.box(b, s * (w / 2 + 1.62), yf - .02, sill, .16, .12, split - sill - .4)
        k.box(b, 0, yf - .02, split - .56, w + 3.08, .12, .16)
        rows = [(split, 14.2)] if 14.2 - split < 11 else [(split, split + (14.2 - split) * .62), (split + (14.2 - split) * .62, 14.2)]
        for lo, hi in rows:                                         # the storeys above the passage
            tall = hi - lo
            if tall > 6:
                niche(k, a, 5.2, lo + .7, lo + tall * .46, tall * .30, -X, X, lo, hi, yf, yf + .5, back=a, trim=b, d=.18, h=.06)
                k.box(b, 0, yf + .3, lo + .95, 2.3, .5, .12)
                niche(k, b, 1.5, lo + 1.1, lo + 2.5, .75, -1.15, 1.15, lo + 1.05, lo + 3.6, yf + .36, yf + .49, back=k.dk, lobes=7, trim=k.c, d=.08, h=.03)
                for s in (-1, 1):
                    flower(k, b, s * 3.6, yf, hi - 1.1, .42)
            else:
                for x in (-3.6, 0, 3.6):
                    niche(k, a, 2.2, lo + .5, lo + tall * .5, tall * .24, x - (2.4 if x < 0 else 1.8), x + (2.4 if x > 0 else 1.8), lo, hi, yf, yf + .3, back=a, trim=b, d=.12, h=.05, cx=x)
            k.box(b, 0, yf - .05, hi - .06, 2 * X, .24, .2)
        k.face(a, (-X, yf, 14.2), (X, yf, 14.2), (X, yf, top), (-X, yf, top))
        for z, o, t in ((14.95, .1, .12), (15.2, .26, .3), (16.52, .1, .16)):
            k.box(b, 0, yf - o / 2 + .1, z, 2 * X + 2 * o, .2 + o, t)
        for q in range(12):
            corbel(k, b, (q - 5.5) * .98, yf, 14.6, .24, .62, .22)
        if face:
            k.rot(j, r=math.pi)
    for s in (-1, 1):
        v = [(s * X, Y0, -9), (s * X, Y1, -9), (s * X, Y1, top), (s * X, Y0, top)]
        k.face(a, *(v if s > 0 else v[::-1]))
        k.box(k.wood, s * (w / 2 - .09), 2.6, sill + .02, .14, 1.9, spring - sill + .5)
        for z in (.4, 1.6, 2.8):
            k.box(k.wood, s * (w / 2 - .2), 2.6, sill + z, .1, 1.85, .16)
    k.box(k.rd, 0, (Y0 + Y1) / 2, WALK - .02, 2 * X, Y1 - Y0 - .1, .04)
    for y, h in ((Y0 + .36, top), (Y1 - .2, WALK + .85)):
        k.box(a, 0, y, WALK, 2 * X, .7 if h == top else .4, h - WALK)
    k.face(k.iv, (-w / 2 - .2, 1.4, spring + rise + .3), (w / 2 + .2, 1.4, spring + rise + .3), (w / 2 + .2, 1.6, spring + rise + .3), (-w / 2 - .2, 1.6, spring + rise + .3))


def water_gate(b):
    """The Water Gate behind the Asad Burj: passage in the south-east wall, a stair of 32 steps behind it up to the fort, and in
    front a low three-cornered outwork with its own gate to the river."""
    one = merlons(b, 1)
    for e, s, args, part in ((SE, WATERGATE, (LOW, 3.4, -3.6, 1.9), '24'), (TIP, TIPGATE, (0., 3.6, 3.4, 2.1), '25')):
        name = {'24': 'Wall Water Gate', '25': 'Wall gate to the bridge'}[part]
        with b.unit(name) as k:
            gate_block(k, *args, name)
        b.add(b.mesh(name), lay_out(e, s), 'Walls/Gates', part, 'C')
        for q in range(6):
            b.add(one, lay_out(e, s + (q - 2.5) * 1.97, -.62, 16.7), 'Walls/Gates', part, 'C')
    with b.unit('Wall Water Gate stair') as k:                      # inside frame: x along the wall, y = -depth
        n, y = 32, -(THICK + .5 + 9.6) / 2
        for i in range(n):
            k.box(k.rd, ST0 - WATERGATE + (i + .5) * .4, y, LOW - 1.5 + i * .19, .42, 9.6 - THICK - .5, 1.5 + (i + 1) * (IN - LOW) / n - i * .19)
        for y0 in (-9.6 - .2,):
            k.box(k.b, (ST1 - WATERGATE - 3) / 2, y0, IN - .3, ST1 - WATERGATE + 3.4, .4, 1.1)
            k.box(k.b, (ST1 - WATERGATE - 3) / 2, y0, IN + .8, ST1 - WATERGATE + 3.5, .52, .12)
        k.box(k.b, -3.2, -(THICK + .5 + 9.6) / 2, IN - .3, .4, 9.6 - THICK, 1.1)
        k.box(k.b, -3.2, -(THICK + .5 + 9.6) / 2, IN + .8, .52, 9.6 - THICK, .12)
    b.add(b.mesh('Wall Water Gate stair'), lay_out(SE, WATERGATE, inside=True), 'Walls/Gates', '24', 'C')
    gy, half = -345.6, 3.4
    top = PART['24']['floor'] + PART['24']['top']                   # tips of its merlons
    with b.unit('Wall Water Gate outwork') as k:
        a, b_ = k.a, k.b
        prof = [(.62, -11, b_), (.62, -7.1, b_), (.5, -6.95, b_), (.5, -6.7, b_), (.24, -6.5, b_), (.02, top - 1.95, a), (.14, top - 1.9, b_), (.2, top - 1.8, b_), (.2, top - 1.66, b_), (.02, top - 1.58, b_), (.02, top - .78, a),
                (.09, top - .76, b_), (.09, top - .69, b_), (-.42, top - .69, b_), (-.42, top - 1.8, a), (-2., top - 1.8, k.rd), (-2., -9, a)]
        sweep(k, [OUTWORK[0], (484.6, gy + half)], prof)
        sweep(k, [(484.6, gy - half), *OUTWORK[1:]], prof)
        j = len(k.F)                                                # its gate, face to the river
        for y, d in ((-.7, 1.2), (-2.3, 1.2)):
            q = len(k.F)
            niche(k, b_, 3.2, FOOT, -4.4, 1.75, -half, half, -9, 1.2, y, y + d + .6, trim=k.c, d=.16, h=.06, foot=False)
            for s in (-1, 1):
                flower(k, k.c, s * 2.2, y, -1.9, .32)
                k.box(b_, s * (half - .2), y - .05, -7.4, .4, .2, 8.6)
            for x in (-2., 0, 2.):
                niche(k, b_, 1.1, -1.05, -.25, .5, x - 1, x + 1, -1.3, .75, y - .05, y + .06, back=a, lobes=5, cx=x)
            k.box(b_, 0, y - .08, .8, 2 * half + .3, .4, .2)
            for i in range(7):
                k.batt(b_, (i - 3) * .95, y + .15, 1.2, .93, .95, .34)
            if y < -1:
                k.rot(q, r=math.pi)
        for s in (-1, 1):
            v = [(s * half, -.7, -9), (s * half, 2.3, -9), (s * half, 2.3, 1.2), (s * half, -.7, 1.2)]
            k.face(a, *(v if s > 0 else v[::-1]))
            k.box(k.wood, s * 1.5, 1.3, FOOT, .12, 1.5, 3.5)
        k.face(k.rd, (-half, -.7, 1.2), (half, -.7, 1.2), (half, 2.3, 1.2), (-half, 2.3, 1.2))
        k.rot(j, 484.6, gy, math.pi / 2)
        j = len(k.F)                                                # small turret on its south-east corner
        turned(k, [(2.9, -11, b_), (2.9, -7.1, b_), (2.7, -6.9, b_), (2.7, -6.6, b_), (2.45, -6.4, b_), (2.3, -1.9, a), (2.5, -1.8, b_), (2.5, -1.6, b_), (2.36, -1.5, b_), (2.36, .05, a), (2.55, .1, b_), (2.55, .3, b_), (0, .3, k.rd)], 8)
        for i in range(8):
            q = len(k.F)
            niche(k, b_, .8, -1.1, -.5, .4, -.85, .85, -1.35, -.02, -2.42, -2.365, back=a, lobes=5)
            k.rot(q, r=i * math.pi / 4)
        chhatri(k, .3, 1.7, b_, b_, k.c)
        k.rot(j, *OUTWORK[1])
    b.put('Wall Water Gate outwork', col='Walls/Gates', part='24', sure='C')
    small = P3['merlon_mesh']('Wall small merlon 2', .8, .69, -.17, .17, [], False)
    row = fused(b, 'Wall row of outwork merlons', lambda st: [P3['add_merlon'](st, small, ((q - 2) * .86, 0, 0), 0) for q in range(5)])
    for p, q in (((484.6, -331.2), (484.6, gy + half + .2)), ((484.6, gy - half - .2), (484.6, -357.6)), ((482.2, -360), (450, -360))):
        n = max(1, round(math.dist(p, q) / 4.3))
        t = unit2(p, q)
        for i in range(n):
            d = (i + .5) * math.dist(p, q) / n
            b.add(row, Matrix.Translation((p[0] + t[0] * d + t[1] * .2, p[1] + t[1] * d - t[0] * .2, top - .69)) @ Matrix.Rotation(heading(q, p), 4, 'Z') @ Matrix.Diagonal((math.dist(p, q) / n / 4.3, 1, 1, 1)), 'Walls/Gates', '24', 'C')


def postern(k):
    """The small gate to the side channel in the north-east wall (1639-48): a red porch before the wall, flame merlons, closed doors."""
    b, X, y = k.b, 3.1, -3.6
    niche(k, b, 2.4, -6.6, -4.3, 1.4, -X, X, -9.5, -.9, y, y + .7, trim=k.c, d=.14, h=.05)
    leaf_door(k, 2.4, -6.6, 3.7, y + .55)
    k.box(b, 0, y + .72, -6.8, 2.6, .1, 4.2)
    for s in (-1, 1):
        v = [(s * X, y, -9.5), (s * X, .3, -9.5), (s * X, .3, -.9), (s * X, y, -.9)]
        k.face(b, *(v if s > 0 else v[::-1]))
        flower(k, k.c, s * 1.75, y, -2.45, .3)
        k.box(b, s * (X - .18), y - .05, -7.5, .36, .18, 6.6)
    k.frame(k.c, 0, y - .01, -7.6, 4.9, 6.3, .1, .08)
    k.box(k.a, 0, y / 2, -.95, 2 * X, -y, .3)
    for z, o in ((-1.1, .12), (-.7, .22)):
        k.box(b, 0, y / 2 - .05, z, 2 * X + 2 * o, -y + o, .18)
    for i in range(7):
        k.batt(b, (i - 3) * .87, y + .12, -.52, .85, 1.0, .3)
    for i in range(3):
        k.box(k.rd, 0, y - .3 - .35 * i, -8.5, 3.4 + .7 * i, .7 + .0 * i, 1.75 - .25 * i)


# ---------------------------------------------------------------- the ditch

def ditch(b):
    outer, edges = offset(SCARP, DITCH), counterscarp()
    b.water('Wall water of the ditch', [(448.6, -360.4), *SCARP[1:], *offset(SCARP, DITCH + .3)[:0:-1], (479.4, -360.4)], MOAT, 'Ditch', 'Ditch', 'B')
    with b.unit('Wall counterscarp coping') as k:                   # the riser of the ground faces it; here its mouldings, on the ditch side
        q = [(o, z, m) for o, z, m in ((-.05, -1.2, k.b), (.10, -1.15, k.b), (.10, -.95, k.b), (0, -.9, k.b), (0, -.32, k.stonegrey), (.16, -.26, k.b), (.2, -.2, k.b), (.2, .16, k.b), (.12, .22, k.b), (-1., .22, k.b), (-1.06, .16, k.b), (-1.06, -.1, k.b))]
        for line in edges:
            sweep(k, line[::-1], q)
            sweep(k, line[::-1], [(-.05, -8.5, k.stonegrey), (.34, -8.5, k.stonegrey), (.34, -6.75, k.stonegrey), (.26, -6.62, k.b), (-.05, -6.5, k.b)])
        for p, q2 in [pq for line in edges for pq in zip(line, line[1:])]:      # flat buttresses
            L = math.dist(p, q2)
            if L < 20:
                continue
            n = round(L / 11.4)
            for i in range(n):
                j = len(k.F)
                k.box(k.stonegrey, 0, .1, -8.4, 1.1, .5, 7.3)
                x, y = (p[c] + (q2[c] - p[c]) * (i + .5) / n for c in (0, 1))
                k.rot(j, x, y, heading(p, q2))
    b.put('Wall counterscarp coping', col='Ditch', part='Ditch', sure='B')
    with b.unit('Wall quay beside the Water Gate') as k:            # holds the ground of the town where the river bank begins
        sweep(k, [(479.2, -361), *TOWN_S[1:3], (467.6, -412)], [(-.6, -12, k.a), (.5, -12, k.a), (.12, -.4, k.a), (.24, -.34, k.b), (.24, -.12, k.b), (.1, -.06, k.b), (.1, .7, k.a), (.2, .74, k.b), (.2, .9, k.b), (-.45, .9, k.b),
                                                                    (-.45, .74, k.b), (-.36, .7, k.b), (-.36, -.3, k.a)])
    b.put('Wall quay beside the Water Gate', col='Supposition/Quay', part='24', sure='D')
    # A stone sill closes the ditch against the lower water of the river's side channel.
    p, q = SCARP[-1], outer[-1]
    with b.unit('Wall sill of the ditch') as k:
        sweep(k, [p, q], [(-1.3, -12, k.stonegrey), (-1.1, -6.9, k.stonegrey), (-1.2, -6.85, k.b), (-1.2, -6.6, k.b), (1.2, -6.6, k.b), (1.2, -6.85, k.b), (1.1, -6.9, k.b), (1.3, -12, k.stonegrey)])
        for i in range(4):
            x, y = (p[c] + (q[c] - p[c]) * (i + .8) / 4.6 for c in (0, 1))
            k.cyl(k.b, x, y, -6.6, .32, .9, 8)
    b.put('Wall sill of the ditch', col='Ditch', part='Ditch', sure='D')
    # The strip of flowers beside the ditch that Bernier saw.
    inner = [E[SE].at(57), *SCARP[1:-1], (158, 555.3)]
    line, count = offset(inner, DITCH + 4.9), 0
    for p, q in zip(line, line[1:]):
        L, t = math.dist(p, q), unit2(p, q)
        n = int(L / 15)
        for i in range(n):
            s = (i + .5) * L / n
            x, y = p[0] + t[0] * s, p[1] + t[1] * s
            if any(math.dist((x, y), c) < 19 for c in ((CROSS['west'][0], o1[3] + DITCH + 4), (o23[0] - DITCH - 4, CROSS['south'][1]))):
                continue
            u, v = 3.2, .85
            b.bed([(x + a * t[0] - c * t[1], y + a * t[1] + c * t[0]) for a, c in ((-u, -v), (u, -v), (u, v), (-u, v))], 0., count % 6)
            x, y = x + t[0] * L / n / 2, y + t[1] * L / n / 2
            if i < n - 1:
                b.tree(x, y, 0, 'cypress' if count % 5 == 2 else 'broad', .55 if count % 5 == 2 else (.3, .38, .27, .33)[count % 4], 'Ditch/Trees', 'Ditch', 'D')
            count += 1


# ---------------------------------------------------------------- Jahangir's bridge and Salimgarh

def stone_bridge(k):
    """Five pointed arches of rubble with dressed rings, 1621-22. Drawn along x, the fort end at 0; deck at 0."""
    L, half = math.dist(near, far), math.dist(BRIDGE[0], BRIDGE[3]) / 2
    m, b, span, pier = k.stonegrey, k.rose, 6.4, 2.9
    end = (L - 5 * span - 4 * pier) / 2
    def deck(x): return .55 * math.sin(math.pi * max(0, min(1, x / L)))
    for side in (0, 1):
        j = len(k.F)
        x = -7.
        for i in range(5):
            c = end + span / 2 + i * (span + pier)
            if side:
                c = L - c
            x0, x1 = c - (span + pier) / 2, c + (span + pier) / 2
            x0, x1 = (-7. if x0 < end else x0), (L + 4 if x1 > L - end else x1)
            put = (lambda q: q - L / 2) if not side else (lambda q: -(q - L / 2))
            u0, u1 = sorted((put(x0), put(x1)))
            niche(k, m, span, -13, -6.6, 3.4, u0, u1, -13, lambda u, s=side: deck((u if not s else -u) + L / 2) - .5, -half, half if not side else -half + .1, trim=b, d=.55, h=.05, cx=put(c), foot=False)
        for lo, hi, o in ((-.5, -.28, .16), (-.28, .72, 0), (.72, .9, .1)):   # string course and parapet follow the hump
            n = 16
            for q in range(n):
                a, c = (-L / 2 - 6 + (L + 10) * (q + t) / n for t in (0, 1))
                da, dc = (deck((u if not side else -u) + L / 2) for u in (a, c))
                if side:
                    a, c = a + 2, c + 2
                    da, dc = (deck(-u + L / 2) for u in (a, c))
                y0, y1 = -half - o, -half + .55 + (o if hi == .9 else 0)
                k.face(b if o else m, (a, y0, da + lo), (c, y0, dc + lo), (c, y0, dc + hi), (a, y0, da + hi))
                k.face(b if o else m, (a, y0, da + hi), (c, y0, dc + hi), (c, y1, dc + hi), (a, y1, da + hi))
                k.face(b if o else m, (c, y1, dc + lo), (a, y1, da + lo), (a, y1, da + hi), (c, y1, dc + hi))
                k.face(b if o else m, (c, y0, dc + lo), (a, y0, da + lo), (a, y1, da + lo), (c, y1, dc + lo))
        for i in range(4):                                          # cutwaters with stepped caps
            c = end + span + pier / 2 + i * (span + pier) - L / 2
            for z0, z1, g_, mt in ((-13, -5.2, 1.9, m), (-5.2, -4.8, 2.05, b)):
                v = [(c - pier / 2 - (g_ - 1.9), -half), (c, -half - g_), (c + pier / 2 + (g_ - 1.9), -half)]
                for p, q in zip(v, v[1:]):
                    k.face(mt, (*p, z0), (*q, z0), (*q, z1), (*p, z1))
                k.face(mt, *[(*p, z1) for p in v])
            for p, q in ((-1, 0), (0, 1)):
                v = [(c + p * pier / 2, -half - (1.9 if p == 0 else 0), -4.8), (c + q * pier / 2, -half - (1.9 if q == 0 else 0), -4.8), (c, -half, -2.9)]
                k.face(m, *v)
        if side:
            k.rot(j, r=math.pi)
    n = 16
    for q in range(n):
        a, c = (-7 + (L + 11) * (q + t) / n for t in (0, 1))
        k.face(k.rd, (a - L / 2, -half, deck(a)), (c - L / 2, -half, deck(c)), (c - L / 2, half, deck(c)), (a - L / 2, half, deck(a)))
    k.rot(0, x=L / 2)


RUBBLE = [(1.5, -13), (1.15, -7.6), (.95, -7.3), (0, 3.2), (.14, 3.3), (.14, 3.55), (-.02, 3.65), (-.02, 4.4), (.07, 4.45), (.07, 4.62), (-.75, 4.62), (-.75, 3.3), (-2.8, 3.3), (-2.9, 0)]
BASTIONS = [(507, 405), (451, 434), (403, 468.5), (354, 504), (306, 535), (258, 562.8), (191.5, 628), (225, 662), (257, 702), (303, 726), (374, 729.6), (443, 727), (460, 684), (476, 651), (478, 615), (484.8, 575), (491.5, 533), (498, 495), (504, 458)]


def trimmed(path, d):
    """The line without its first d metres."""
    while (L := math.dist(path[0], path[1])) <= d:
        d, path = d - L, path[1:]
    p, q = path[:2]
    return [(p[0] + (q[0] - p[0]) * d / L, p[1] + (q[1] - p[1]) * d / L), *path[1:]]


def salimgarh(b):
    """The older river fort of 1546: rubble walls with round bastions, some trees on bare earth. Heights are a guess, the ring is measured."""
    rng = random.Random(1546)
    path = []
    for p, q in zip(SALIM, SALIM[1:] + SALIM[:1]):                  # small bends every few metres: this wall was not laid out with a cord
        n = max(1, round(math.dist(p, q) / 9))
        t = unit2(p, q)
        for i in range(n):
            o = rng.uniform(-.14, .14) if i else 0
            path.append((p[0] + (q[0] - p[0]) * i / n - t[1] * o, p[1] + (q[1] - p[1]) * i / n + t[0] * o))
    start = min(range(len(path)), key=lambda i: math.dist(path[i], (196, 600)))
    path = path[start:] + path[:start + 1]
    path = trimmed(trimmed(path, 5.9)[::-1], 5.9)[::-1]             # the gate towards the bridge stands in the gap
    with b.unit('Wall of Salimgarh') as k:
        sweep(k, path, [(o, z, k.stonegrey if j not in (5, 6, 9, 10) else k.rose) for j, (o, z) in enumerate(RUBBLE)])
    b.put('Wall of Salimgarh', col='Salimgarh', part='Salimgarh', sure='A')
    with b.unit('Wall row of Salimgarh merlons') as k:
        for i in range(5):
            k.batt(k.stonegrey, (i - 2) * 1.8, .36, 4.6, 1.72, 1.5 + .06 * math.sin(i * 4), .72)
            k.box(k.dk, (i - 2) * 1.8, -.015, 4.95, .16, .04, .55)
    with b.unit('Wall bastion of Salimgarh') as k:
        g_, r_ = k.stonegrey, k.rose
        turned(k, [(6.1, -13, g_), (5.7, -7.6, g_), (5.5, -7.3, g_), (4.75, 3.2, g_), (4.9, 3.3, r_), (4.9, 3.55, r_), (4.72, 3.65, r_), (4.72, 5.0, g_), (4.85, 5.05, r_), (4.85, 5.25, r_), (4.0, 5.25, r_), (4.0, 3.9, g_), (0, 3.9, k.rd)], 24)
        for i in range(16):
            j = len(k.F)
            k.batt(g_, 0, -4.4, 5.22, 1.62, 1.5, .7)
            k.box(k.dk, 0, -4.765, 5.6, .16, .05, .55)
            k.rot(j, r=i * math.tau / 16)
        for i in range(8):
            j = len(k.F)
            slit(k, 0, -5.04, -.6, .9, r_)
            k.rot(j, r=i * math.tau / 8)
    for p in BASTIONS:
        b.put('Wall bastion of Salimgarh', *p, 0, rng.uniform(0, 1), col='Salimgarh', part='Salimgarh', sure='C')
    row, one = b.mesh('Wall row of Salimgarh merlons'), 9.
    gate = SALIM.index((195, 599))
    for p, q in zip(SALIM, SALIM[1:] + SALIM[:1]):
        cuts = [q2 for q2 in (*BASTIONS, (196, 600)) if away(q2, [p, q]) < 3]
        L, t = math.dist(p, q), unit2(p, q)
        stops = sorted([(-9, 0.), (L, L + 9)] + [((c[0] - p[0]) * t[0] + (c[1] - p[1]) * t[1] - (4.9 if c != (196, 600) else 6.6), (c[0] - p[0]) * t[0] + (c[1] - p[1]) * t[1] + (4.9 if c != (196, 600) else 6.6)) for c in cuts])
        lo = 0.
        for a, c in stops:
            n = round((a - lo) / one)
            for i in range(n if a - lo > 5 else 0):
                s = lo + (i + .5) * (a - lo) / n
                b.add(row, Matrix.Translation((p[0] + t[0] * s, p[1] + t[1] * s, 0)) @ Matrix.Rotation(heading(q, p), 4, 'Z') @ Matrix.Diagonal(((a - lo) / n / one, 1, 1, 1)), 'Salimgarh', 'Salimgarh', 'C')
            lo = max(lo, c)
    with b.unit('Wall gate of Salimgarh') as k:                     # faces the bridge
        g_, r_, X = k.stonegrey, k.rose, 6.4
        for face, y in enumerate((-2.6, -5.2)):
            j = len(k.F)
            niche(k, g_, 4.4, 0, 3.3, 2.0, -X, X, -13, 8.6, y, y + 1., trim=r_, d=.3, h=.08, foot=False)
            niche(k, r_, 3.5, 0, 3.0, 1.7, -2.4, 2.4, 0, 5.6, y + 1., y + 4., foot=False)
            for x in (-4.4, 4.4):
                niche(k, r_, 1.7, 1., 3., .9, x - 1.2, x + 1.2, .6, 4.8, y - .06, y + .1, back=g_, cx=x)
            for z in (6.3, 8.4):
                k.box(r_, 0, y - .02, z, 2 * X + .2, .26, .24)
            for i in range(8):
                k.batt(g_, (i - 3.5) * 1.6, y + .36, 8.6, 1.54, 1.5, .7)
            if face:
                k.rot(j, r=math.pi)
        for s in (-1, 1):
            v = [(s * X, -2.6, -13), (s * X, 5.2, -13), (s * X, 5.2, 8.6), (s * X, -2.6, 8.6)]
            k.face(g_, *(v if s > 0 else v[::-1]))
            k.box(k.wood, s * 1.65, 1.6, .05, .14, 1.7, 3.6)
        k.face(k.rd, (-X, -2.6, 8.4), (X, -2.6, 8.4), (X, 5.2, 8.4), (-X, 5.2, 8.4))
        k.box(k.rd, 0, 1.3, -1.2, 4.4, 9., 1.2)
    b.put('Wall gate of Salimgarh', *far, 0, heading(near, far) - math.pi / 2, col='Salimgarh', part='Salimgarh', sure='D')
    trees = 0
    while trees < 46:
        x, y = rng.uniform(200, 505), rng.uniform(410, 725)
        if not_near(x, y):
            b.tree(x, y, fort_mound(x, y), 'broad', rng.uniform(.75, 1.3), 'Salimgarh/Trees', 'Salimgarh', 'D')
            trees += 1


def not_near(x, y):
    """Inside Salimgarh and well clear of its wall."""
    hit = False
    for (ax, ay), (bx, by) in zip(SALIM, SALIM[1:] + SALIM[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
    return hit and away((x, y), SALIM + SALIM[:1]) > 13


# ---------------------------------------------------------------- the river

def river(b):
    b.water('Wall water of the Yamuna', rect(484.7, 1135, -900, 1100), RIVER, 'River', 'River', 'C')
    b.water('Wall water of the side channel', [(484.7, 326), (404.5, 408), (208, 530.6), (185, 547.6), (170, 557), (164, 560), (162, 577), (100, 620), (100, 700), (-600, 760), (-600, 1100), (484.7, 1100)], RIVER, 'River', 'River', 'C')
    with b.unit('Wall landing steps') as k:                         # drawn towards +x, first tread at the top
        for i in range(12):
            k.box(k.rd, i * .42 + .2, 0, -13, .44, 9.8 + .0 * i, 13 - i * .19)
        for s in (-1, 1):
            k.box(k.b, 2.2, s * 5.2, -13, 5.2, .9, 13.25)
            k.box(k.b, 2.2, s * 5.2, .25, 5.4, 1.1, .14)
            k.lat(k.b, 5.2, s * 5.2, -13, [(1.1, 0), (1.0, 13.0), (1.15, 13.1), (1.15, 13.35), (.6, 13.5), (.35, 13.7), (.5, 13.95), (0, 14.5)], 8)
    x = shore(MUSAMMAN[1]) - 2.5
    b.put('Wall landing steps', x, MUSAMMAN[1], RIVER + .55, col='Supposition/River landing', part='River', sure='D')
    with b.unit('Wall river skiff') as k:                           # the old skiff with a stem at both ends and an awning that rests on its poles
        for old, new in zip(k.units['River skiff'], (k.F, k.A, k.UVs)):
            new.extend(old)
        arc = lambda x, a: (x, 1.12 * math.cos(a), 1.65 + .53 * math.sin(a))
        for s in (-1, 1):
            k.box(k.wood, s * 5.62, 0, .02, .16, .19, 1.14)
        for x in (-1.97, .48):
            for s in (-1, 1):
                k.rod(k.wood, (x, s * .843, 1.70), (x, s * .82, 2.03), .038)
            for i in range(12):
                k.rod(k.wood, arc(x, i * math.pi / 12), arc(x, (i + 1) * math.pi / 12), .025, n=5)
    rng = random.Random(1670)
    for (dx, y, r) in ((9, 58, 1.35), (13, 40, 1.8), (30, 20, 1.2), (16, -96, 1.75), (24, -118, 1.4), (12, 196, 1.5), (60, 120, .7), (11, -342, 1.5), (18, -330, 1.9), (150, -60, 1.1), (210, 170, 1.9)):
        b.put('Wall river skiff', shore(y) + dx, y, RIVER, r, col='Supposition/Boats', part='River', sure='D')
    for i in range(16):                                             # some trees below the ends of the river wall, as on the Jaipur plan
        y = (-300 + 11 * i) if i < 9 else (150 + 14 * (i - 9))
        x = 503 + rng.uniform(-4, 7)
        if shore(y) - x > 9:
            b.tree(x, y + rng.uniform(-3, 3), bank(x, y), 'broad', rng.uniform(.45, .75), 'River/Trees', 'River', 'D')
    for i in range(90):                                             # groves on the far bank
        y = -560 + 13.5 * i + rng.uniform(-6, 6)
        x = far_shore(y) + rng.uniform(26, 90)
        b.tree(x, y, bank(x, y), 'broad', rng.uniform(1., 1.7), 'River/Trees', 'River', 'D')


# ---------------------------------------------------------------- all together, and the check against the plan

def check(b):
    """Prints wanted and built sizes. Widths of towers are taken on the shaft, 8 m up."""
    import bpy
    bpy.context.view_layer.update()
    rows = []

    def near_level(ob, lo, hi): return [p for p in (ob.matrix_world @ v.co for v in ob.data.vertices) if lo <= p.z <= hi]
    curtain = b.col('Walls/High wall').objects[0]
    pts = near_level(curtain, 8.0, 8.12)
    worst = max(min(math.dist((p.x, p.y), c) for p in pts) for c in W[1:12] + W[14:] + W[:1])
    rows.append(('wall face at its corners', 0, round(worst, 2)))
    rows.append(('wall-walk / merlon tips', '15.4 / 18.8', f'{WALK} / {max((o.matrix_world @ Vector(c)).z for o in list(b.col("Walls/Merlons").objects)[:4] for c in o.bound_box):.2f}'))
    bad = []
    for ob in b.col('Walls/Towers').objects:
        if 'tower' in ob.data.name:
            p = near_level(ob, 8.08, 8.12)
            x, y = mid([q[:2] for q in p])
            t = min(tops(), key=lambda t: math.dist(t[:2], (x, y)))
            e = extent([q[:2] for q in p])
            bad.append((round(math.dist(t[:2], (x, y)), 2), round(max(abs(e[1] - e[0] - t[2]), abs(e[3] - e[2] - t[2])), 2)))
    rows.append((f'{len(bad)} towers: worst place, worst width', '0, 0', (max(q[0] for q in bad), max(q[1] for q in bad))))
    for name, t in (('Wall Shah Burj', SHAH), ('Wall Asad Burj', ASAD), ('Wall foot of the Musamman Burj', MUSAMMAN)):
        ob = next(o for o in b.root.all_objects if o.data and o.data.name == PREFIX + name)
        p = near_level(ob, .7, 7.) if t is not MUSAMMAN else near_level(ob, -6.2, -.94)
        e = extent([q[:2] for q in p])
        rows.append((name, t[:3], (round((e[0] + e[1]) / 2, 1), round((e[2] + e[3]) / 2, 1), round(e[1] - e[0], 1))))
    for col, part, name in (('Walls/Gates', '24', 'Wall Water Gate outwork'), ('Bridge', '25', "Wall Jahangir's bridge")):
        ob = next(o for o in b.root.all_objects if o.data and o.data.name == PREFIX + name)
        e = extent([(ob.matrix_world @ v.co)[:2] for v in ob.data.vertices])
        rows.append((name, tuple(round(v, 1) for v in extent(PART[part]['shape'])), tuple(round(v, 1) for v in e)))
    e = extent([(o.matrix_world @ v.co)[:2] for o in [b.col('Salimgarh').objects[0]] for v in o.data.vertices if -.5 < v.co.z < 3.5])
    rows.append(('Salimgarh ring', extent(SALIM), tuple(round(v, 1) for v in e)))
    rows.append(('river wall face x', W[12][0], round(max((o.matrix_world @ v.co).x for o in list(b.col('Walls/River wall').objects)[:1] for v in o.data.vertices if -6 < v.co.z < -1), 2)))
    kinds = {}
    for o in b.root.all_objects:
        c = o.users_collection[0].name.removeprefix(PREFIX)
        kinds[c] = kinds.get(c, 0) + 1
    for r in rows:
        print('CHECK', *r, sep=' | ')
    print('objects:', kinds)
    seen = {o.data for o in b.root.all_objects if o.type == 'MESH'}
    print('largest shapes:', sorted(((len(m.vertices), m.name.removeprefix(PREFIX)) for m in seen), reverse=True)[:14])


def build(b):
    high_walls(b)
    lower_walk(b)
    wall_towers(b)
    river_towers(b)
    river_wall(b)
    water_gate(b)
    with b.unit('Wall river postern') as k:
        postern(k)
    b.add(b.mesh('Wall river postern'), lay_out(NE, E[NE].along((290, 476))), 'Walls/Gates', 'Wall', 'C')
    ditch(b)
    with b.unit("Wall Jahangir's bridge") as k:
        stone_bridge(k)
    b.put("Wall Jahangir's bridge", *near, 0, heading(near, far), col='Bridge', part='25', sure='C')
    salimgarh(b)
    river(b)
    check(b)


VIEWS = {
    'overview': ((-420, -560, 300), (240, 20, -10), 30),
    'west_wall': ((-25.6, 300, 1.6), (-9.5, 180, 3.2), 24),
    'river_front': ((542, 98, -8.1), (484, 34, .5), 26),
    'river_long': ((556, 205, -8.0), (478, 336, 3.5), 30),
    'wall_walk': (((W[0][0] + 1.9), 196, WALK + 1.6), ((W[0][0] + 2.2), 330, WALK + 1.8), 24),
    'lower_walk': ((W[0][0] + 7.6, 132, LOWER + 1.6), (W[0][0] + 5.2, 220, LOWER + 2), 24),
    'inside': ((40, 226, .6), (4, 196, 5), 24),
    'shah_burj': ((528, 352, -7.4), (481, 322, 7), 28),
    'bridge': ((236, 552, -7.2), (186, 578, -2), 26),
}
VIEWS.update({
    'x_bays': ((498, 2, -5.7), (484.6, 20, -2.6), 26), 'x_musam': ((509, 66, -5.8), (486, 47, -2.5), 26), 'x_asad': ((545, -318, -7), (482, -332, 4), 30),
    'x_wgate': ((441, -331, 6.5), (459, -349, -4), 22), 'x_postern': ((312, 496, -6), (290, 476, -2), 28), 'x_salim': ((300, 690, 2.4), (420, 480, 4), 24),
    'x_landing': ((-46, 74, 6), (-22, 57, -2), 24), 'x_rail': ((476, 66, 1.8), (485, 76, 1), 30), 'x_ghat': ((548, 66, -7.4), (533, 49, -9), 28), 'x_deck': ((468, 345, 16.4), (483, 322, 16), 24), 'x_tip': ((168, 520, 1.4), (176, 548, 7), 24),
})
