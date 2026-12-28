"""tc_audience.py : the drum house (4), the hall of public audience (6) and the rooms behind the throne (6a), about 1670.

  Drum house    21.4 x 30.2 m in carved red sandstone, three storeys. A tall arch to the square and another to the audience court, a vaulted
                passage with guard benches between them, open rooms on two floors, and over it all the drum gallery with five arches a side.
                Its east front rises higher, for the emperor looks at it, and carries the two kiosks.
  Audience hall 67 x 24 gaz, 9 x 3 bays. Red stone under polished shell plaster, painted and gilded. Single columns inside, pairs along the
                edges, fours at the corners. Silver rail round it, gold rail below the throne, as described in 1665 and 1668.
  The throne    a marble canopy of 4 x 3 gaz on four pillars (Waris, Salih), a gaz and a half over a man's reach, before a recess of 7 x 2 1/2 gaz
                lined with birds and flowers in coloured stones.
  Rear rooms    two floors behind the throne wall, white and painted, with a second canopy of 4 x 3 gaz over the garden of the Rang Mahal.

Heights inside a building are above its own floor. A front is drawn looking at it: x along it, -y out of it, z up; at() turns it into place.
Run through tc_try.py with stage=1 to have the courts around it as plain floors.
"""
import sys

import bpy

import tc_base as T
import tc_reuse
from tc_base import K, P3, PART, G, Matrix, Vector, math, extent
from tc_ground import zone

P5 = T._library('phase5_covered_bazaar.py')                         # its brush and its picture materials
Arch, FRAME, arch_face, panel, inset, around, ring_of, material = (P3[n] for n in ('Arch', 'FRAME', 'arch_face', 'panel', 'inset', 'around', 'ring_of', 'material'))
DRUMS, HALL, REAR = PART['4'], PART['6'], PART['6a']
SQUARE, COURT, PLATFORM, GARDEN = PART['3']['floor'], PART['5']['floor'], PART['5b']['floor'], PART['7a']['floor']
DEEP = GARDEN - .5                                                  # every wall goes down to here, whatever ground meets it

ZONES = []
if 'stage=1' in sys.argv:                                           # only for judging it alone: the neighbours' floors
    sq = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ZONES = [zone('stage square', sq(109, 228, -82, 82), SQUARE, 'Flagstone', rank=1), zone('stage court', sq(228, 363.2, -83, 83), COURT, 'Flagstone', rank=1),
             zone('stage platform', PART['5b']['shape'], PLATFORM, 'Flagstone', rank=2), zone('stage garden', sq(369.8, 463, -47, 47), GARDEN, 'Meadow', rank=1)]


# ---- pictures: gold, red, lapis and green on polished white plaster. Sizes in metres; whatever has the colour GOLD shines as leaf

WHITE, GOLD, RED, LAPIS, GREEN, BLACK = (.90, .875, .81), (.80, .60, .22), (.60, .12, .09), (.12, .19, .43), (.17, .38, .27), (.055, .05, .055)
ROSE = (.80, .42, .34)
BLOOMS = ((RED, ROSE, GREEN, GOLD, GOLD, None), (LAPIS, (.42, .52, .74), GREEN, GOLD, GOLD, None), (ROSE, WHITE, GREEN, GOLD, RED, None))


def lines(p, x0, y0, x1, y1, *rules):
    """Ruled frames, each (distance in, half width, colour)."""
    for d, w, c in rules:
        a = [(x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d)]
        for q, r in zip(a, a[1:] + a[:1]):
            p.line([q, r], w, c, 1)
    return p


def plant(p, at, h, ink, rng, n=5, spread=.95, lean=0.):
    """One root, slender stems that fan out, nodding cups and buds, long leaves: the flowering plant of Shah Jahan's carvers."""
    petal, tip, leaf, stem, heart, edge = ink
    x, y = at
    for i in range(7):                                              # leaves behind the stems
        a = (i - 3) / 3 * .95 * spread + lean
        p.blade((x, y), math.pi / 2 - a, h * (.46 - .06 * abs(i - 3) + .04 * rng.random()), h * .021, leaf, None, .6, .9, -.30 * a, edge)
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        a = (i - (n - 1) / 2) / max(1, (n - 1) / 2) * spread * .62 + lean
        L = h * (.90 - .30 * abs(a - lean) / spread / .62 - (.07 if i % 2 else 0))
        q = [(x, y), (x + L * .40 * math.sin(a * .45), y + L * .42), (x + L * .74 * math.sin(a * .85), y + L * .76), (x + L * math.sin(a * 1.05), y + L * math.cos(a * .8))]
        p.line(q, [h * .0065, h * .0045], stem)
        for k in (1, 2):
            s = 1 if (k + i) % 2 else -1
            p.blade(q[k], math.pi / 2 - a - s * .8, h * .12, h * .013, leaf, None, .6, .8, s * .3, edge)
            r = (q[k][0] + s * h * .055, q[k][1] + h * .10)
            p.line([q[k], r], h * .003, stem, 1).cup(r, math.pi / 2 - s * .3, h * .042, petal, tip, edge, heart, 3, .9)
        p.cup(q[3], math.pi / 2 - a * 1.25, h * (.125 if i * 2 == n - 1 else .095), petal, tip, edge, heart, 5, 1.7)
    return p


def draw_frieze(rng):
    """Two gaz of a winding stem between gold and blue rules. It repeats."""
    p = P5['Paint'](1024, 256, 1.624, WHITE)
    for y in (.0, .406):
        p.rect(-.1, y - .022, 1.8, y + .022, GOLD).rect(-.1, y - .036, 1.8, y - .029, LAPIS).rect(-.1, y + .029, 1.8, y + .036, LAPIS)
    step = 1.624 / 8
    wave = [(k * step, .203 + (.075 if k % 2 else -.075)) for k in range(9)]
    p.scroll(wave, BLOOMS[0], rng, .062, .034, .0042)
    for k in range(8):
        (x, y), s = wave[k], 1 if k % 2 else -1
        ink = BLOOMS[k // 2 % 2]
        p.line([(x - step * .5, .203), (x - step * .12, .203 - s * .02), (x, .203 - s * .045)], .0035, GOLD)
        p.cup((x, .203 - s * .035), -s * math.pi / 2, .078, *ink[:2], None, GOLD, 5, 1.9)
        p.rosette((x, y + s * .045), .020, 6, ink[0], None, GOLD, None, k)
    return p


def draw_flower(rng, ground=WHITE):
    """A flowering plant in a gold frame, as carved on the dados of the Taj Mahal: .9 x 1.46 m."""
    p = P5['Paint'](576, 936, .9, ground, False)
    lines(p, 0, 0, .9, p.high, (.018, .012, GOLD), (.045, .004, LAPIS), (.105, .004, GOLD))
    for i in range(9):
        for y in (.075, p.high - .075):
            p.rosette((.13 + i * .08, y), .021, 6, RED if i % 2 else LAPIS, None, GOLD)
    for i in range(15):
        for x in (.075, .825):
            p.rosette((x, .155 + i * .0822), .021, 6, RED if i % 2 else LAPIS, None, GOLD)
    for s in (-1, 1):
        plant(p, (.45 + s * .20, .165), .50, BLOOMS[1], rng, 3, .60, s * .10)
        for k, r in enumerate((.050, .036, .024)):                  # the small Chinese clouds over it
            p.line([(.45 + s * (.12 + k * .06), 1.22 + .02 * k), (.45 + s * (.15 + k * .06), 1.22 + r), (.45 + s * (.19 + k * .06), 1.21)], .006, GOLD)
    plant(p, (.45, .165), 1.0, BLOOMS[0], rng, 5, .62)
    p.line([(.16, .155), (.45, .185), (.74, .155)], [.004, .013, .004], GREEN)
    return p


def draw_ceiling(rng):
    """One bay, 5 x 5 m: a blue star in the middle, red fans in the corners, gold vines between."""
    p, m = P5['Paint'](1280, 1280, 5., WHITE, False), 2.5
    for k in range(4):                                              # vines first, the solid fields go over their ends
        for s in (-1, 1):
            c, d = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
            q = [(m + x * c - s * y * d, m + x * d + s * y * c) for x, y in ((1.2, 0), (1.55, .28), (1.95, .12), (2.12, .5), (1.75, .78), (1.95, 1.15), (1.55, 1.35), (1.2, 1.15), (1.35, .8), (1.1, .55))]
            p.scroll(q, BLOOMS[s], rng, .12, .062, .009, (1, 3, 5, 7), .095, 8)
    for x in (0, 5):
        for y in (0, 5):
            p.disc((x, y), 1.28, GOLD).disc((x, y), 1.25, RED).disc((x, y), .62, GOLD).disc((x, y), .59, LAPIS)
            for i in range(20):
                a = i * math.tau / 20
                p.blade((x + .62 * math.cos(a), y + .62 * math.sin(a)), a, .55, .075, GOLD, None, .55, .5)
                p.disc((x + 1.12 * math.cos(a + .157), y + 1.12 * math.sin(a + .157)), .035, WHITE)
            p.rosette((x, y), .5, 16, GOLD, None, RED)
    lines(p, 0, 0, 5, 5, (.10, .10, WHITE), (.02, .02, GOLD), (.24, .014, GOLD), (.27, .006, LAPIS))
    for i in range(24):
        t = .2 + i * .2
        for q in ((t, .13), (t, 4.87), (.13, t), (4.87, t)):
            p.rosette(q, .066 if i % 2 else .045, 8, RED if i % 2 else LAPIS, None, GOLD)
    p.disc((m, m), 1.20, GOLD).disc((m, m), 1.165, LAPIS)
    for i in range(16):
        a = i * math.tau / 16
        q = (m + .60 * math.cos(a), m + .60 * math.sin(a))
        p.blade(q, a, .52, .10, GOLD if i % 2 else (.86, .83, .76), None, .5, .5)
        p.blade(q, a, .42, .055, LAPIS if i % 2 else RED, None, .5, .5)
        p.disc((m + 1.06 * math.cos(a + math.pi / 16), m + 1.06 * math.sin(a + math.pi / 16)), .03, GOLD)
    p.disc((m, m), .62, GOLD).disc((m, m), .59, RED).rosette((m, m), .56, 16, GOLD, None, None, None, 0, 1).disc((m, m), .27, LAPIS).rosette((m, m), .24, 8, GOLD, None, RED)
    return p


def draw_spandrel(rng):
    """The corner over half an arch of the hall: x from its axis, y from its springing."""
    p = P5['Paint'](704, 816, 2.56, WHITE, False)
    stem = [(2.33, .30), (2.27, .70), (2.34, 1.10), (2.20, 1.48), (2.30, 1.85), (2.14, 2.15), (2.28, 2.50), (1.86, 2.44), (1.60, 2.62), (1.28, 2.46), (.94, 2.64), (.60, 2.48), (.28, 2.62), (0, 2.52)]
    p.scroll(stem, BLOOMS[0], rng, .105, .052, .009)
    for (x, y), r, k in zip(((2.33, .52), (2.24, .92), (2.32, 1.42), (2.12, 1.78), (1.60, 2.48), (1.28, 2.60), (.94, 2.50), (.60, 2.62), (.28, 2.48)), (.040, .055, .055, .075, .080, .075, .070, .065, .060), range(9)):
        p.rosette((x, y), r, 8, *BLOOMS[k % 2][:2], GOLD, None, k, 2)
    p.scroll([(2.20, 1.70), (1.94, 1.98), (1.92, 2.20), (2.04, 2.34)], BLOOMS[1], rng, .09, .05, .008)
    p.disc((2.02, 2.36), .225, GOLD).disc((2.02, 2.36), .205, LAPIS).rosette((2.02, 2.36), .19, 12, GOLD, None, RED, None, 0, 2)
    return p


def draw_inlay(rng):
    """A square of black marble with a flowering branch in coloured stones, in a white marble border: the wall behind the throne."""
    p = P5['Paint'](512, 512, .62, (.88, .87, .84))
    p.rect(.045, .045, .575, .575, GOLD).rect(.052, .052, .568, .568, BLACK)
    lines(p, .052, .052, .568, .568, (.022, .003, GOLD))
    plant(p, (.31, .085), .47, ((.74, .22, .14), (.92, .66, .46), (.32, .54, .38), (.32, .54, .38), GOLD, None), rng, 5, .95)
    for s in (-1, 1):
        p.rosette((.31 + s * .20, .515), .024, 6, (.84, .82, .74), None, GOLD)
    for x in (0, .62):
        for y in (0, .62):
            p.rosette((x, y), .034, 8, (.60, .12, .09), None, GOLD)
        for y in (.155, .31, .465):
            p.blade((x, y - .045), math.pi / 2, .09, .014, GREEN).blade((y - .045, x), 0, .09, .014, GREEN)
    return p


PICTURES = {'frieze': draw_frieze, 'flower': draw_flower, 'ceiling': draw_ceiling, 'spandrel': draw_spandrel, 'inlay': draw_inlay,
            'marble': lambda rng: draw_flower(rng, (.89, .885, .865))}


# ---- end of pictures
def painted(name):
    """The picture as a material: polished plaster, a little aged. What is painted in the colour GOLD becomes gold leaf."""
    def build(g):
        im, wide, high = BRUSH.picture('Audience ' + name, lambda: PICTURES[name](BRUSH.rng))
        col = BRUSH.look(g, im, 1 / wide, 1 / high)
        gold = g.ease(g.val(g.node('VectorMath', {0: col, 1: P5['lin'](GOLD)}, operation='DISTANCE').outputs['Value']), .17, .05)
        p = g.node('NewGeometry').outputs['Position']
        age, fine = g.noise(p, 1.7, 5., .62), g.noise(p, 9., 3.)
        col = g.mix(g.ease(age, .42, .75, 0., .16), col, (.40, .32, .21))
        col = g.mix(gold, col, g.mix(fine, (1., .60, .20), (.86, .50, .16)))
        return g.node('BsdfPrincipled', {'Base Color': col, 'Metallic': gold * .85, 'Roughness': g.ease(age, .3, .7, .30, .42) + gold * -.04,
                                         'Normal': BRUSH.bump(g, fine * .6 + gold * .25, .30, .003)})
    return BRUSH.new('Audience ' + name, build)


BRUSH = P5['Mats'](1670)


class Painted:
    """Sheets of paintwork that lie a few millimetres in front of the plaster. The pictures are laid out in metres."""
    def __init__(self):
        self.v, self.f, self.uv, self.slot, self.names = [], [], [], [], []

    def sheet(self, name, pts, uv):
        if name not in self.names:
            self.names.append(name)
        n = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(n, n + len(pts))))
        self.uv += uv
        self.slot.append(self.names.index(name))

    def quad(self, name, o, u, v, across=None, up=1):
        """The parallelogram from corner o with sides u and v. The picture fits up times into v; across follows: whole framed pictures, half friezes."""
        o, u, v = Vector(o), Vector(u), Vector(v)
        wide, high = SIZES[name]
        if across is None:
            n = 2 if name == 'frieze' else 1
            across = max(1, round(n * u.length / (wide * v.length / up / high))) / n
        self.sheet(name, (o, o + u, o + u + v, o + v), [(0, 0), (across * wide, 0), (across * wide, up * high), (0, up * high)])

    def corners(self, a, y, out, side, spring, top):
        """Both corners over an arch, between its raised band and its frame."""
        d = y + out * -.0225
        inner, outer = a.lobed(d, .099), a.square(d, .150)
        def uv(p): return abs(p[0]) / side * 2.539, (p[2] - spring) / (top - spring) * 2.93
        for i in range(len(inner) - 1):
            q = inner[i], inner[i + 1], outer[i + 1], outer[i]
            self.sheet('spandrel', q, [uv(p) for p in q])

    def done(self, name):
        me = bpy.data.meshes.new(T.PREFIX + 'Audience ' + name)
        me.from_pydata(self.v, [], self.f)
        for n in self.names:
            me.materials.append(painted(n))
        me.polygons.foreach_set('material_index', self.slot)
        me.uv_layers.new(name=P5['UV']).data.foreach_set('uv', [c for q in self.uv for c in q])
        me.attributes.new('qm_carved', 'FLOAT', 'FACE')             # finished: no bevels
        me.update()
        return me


SIZES = {'frieze': (1.624, .406), 'flower': (.9, 1.4625), 'marble': (.9, 1.4625), 'ceiling': (5., 5.), 'spandrel': (2.56, 2.967), 'inlay': (.62, .62)}

# ---- cutting stone. In phase 1's materials a face marked flat is broad ashlar and the rest is carved; carved Lime comes out as gold leaf

RAISED = ((.097, -.026), (.092, .010), (.080, .018), (.018, .018), (.006, .010), (0., -.020))              # the band round an arch: metres outside it, height
ON_BAND = ((.030, .0175), (.034, .0225), (.050, .0225), (.054, .0175))                                     # gold lines on that band and on the frame
ON_FRAME = ((.022, .0135), (.026, .0185), (.044, .0185), (.048, .0135))


class Pointed(Arch):
    """The plain four-centred arch of the gates, used in the same way as phase 3's lobed one."""
    def __init__(self, half, rise, x, z, frame, steps):
        super().__init__(half, rise, x, z, frame, steps)
        c = [math.cos(math.pi * i / 72) for i in range(73)]
        self.line = [(-half, -1.)] + [(-half * k, rise * (1 - .22 * abs(k)) * math.sqrt(1 - k * k)) for k in c] + [(half, -1.)]

    def lobed(self, y, grow=0.):
        ring = inset(self.line, -grow) if grow else self.line
        return [(self.at[0] + p[0], y, self.at[1] + max(p[1], 0.)) for p in around(ring, (0., 0.), [min(max(a, 0.), math.pi) for a in self.turns])]


class Cut(P3['Stone']):
    """Phase 3's stone cutter with the tools these three buildings need on top."""
    def __init__(self, *names):
        super().__init__(*(material(n) for n in names))

    def plate(self, pts, slot=0, flat=True):
        n = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.face(tuple(range(n, n + len(pts))), slot, flat)

    def wall(self, x0, z0, x1, z1, y, slot=0, flat=True):
        self.plate([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], slot, flat)

    def sweep(self, path, section, slot=0, flat=False, closed=False, ends=False):
        """Run a section (metres out, height) along a line of points. Out is to the right of the way it goes; corners are mitred."""
        first = len(self.v)
        pts, n, out = [Vector(p) for p in path], len(path), []
        for i, p in enumerate(pts):
            ways = [(b - a).normalized() for a, b in ((pts[i - 1], p), (p, pts[(i + 1) % n]))]
            if not closed and i in (0, n - 1):
                ways = [ways[1 if i == 0 else 0]] * 2
            m = Vector((ways[0].y + ways[1].y, -ways[0].x - ways[1].x)).normalized()
            out.append(m / m.dot(Vector((ways[1].y, -ways[1].x))))
        self.loft([[(p.x + o.x * d, p.y + o.y * d, z) for p, o in zip(pts, out)] for d, z in section], slot, closed, flat)
        for i in ((0, n - 1) if ends else ()):
            self.face(tuple(first + j * n + i for j in range(len(section))), slot, False)
        return self

    def girdle(self, box, section, slot=0, flat=False):
        x0, x1, y0, y1 = box
        return self.sweep([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], section, slot, flat, True)

    def bay(self, half, rise, spring, side, base, top, y=0., back=.3, out=-1, wall=0, band=0, gold=None, kind=Arch, paint=None, coarse=None):
        """A piece of wall 2 x side wide with an arched opening. The band of the arch and the frame run on down to the base. back = where the reveal ends."""
        a = kind(half, rise, 0., spring, (-side, spring, side, top), [d for d, _g in FRAME])
        step = coarse or (4 if half < .9 else 2 if half < 1.8 else 1)       # small arches do with fewer points; corners always stay
        even = [t * 128 / math.pi for t in a.turns]
        a.turns = [t for t, k in zip(a.turns, even) if abs(k - round(k)) > .002 or round(k) % step == 0]
        arch_face(self, a, y, out, wall, band, back)
        edge = [(side - d, g) for d, g in FRAME[::-1]] + [(half + RAISED[0][0], RAISED[0][1])]
        ring = [(half + d, g) for d, g in RAISED]
        if base < spring - 1e-4:
            for s in (-1, 1):
                for slot, line in ((wall, edge), (band, ring)):
                    self.loft([[(s * x, y + out * g, z) for x, g in line] for z in (base, spring)], slot, False)
                if back is not None:
                    self.loft([[(s * half, y - out * .020, z), (s * half, back, z)] for z in (base, spring)], wall, False)
        if gold is not None:
            self.loft([a.lobed(y + out * g, d) for d, g in ON_BAND], gold, False)
            self.loft([a.square(y + out * g, d) for d, g in ON_FRAME], gold, False)
            if base < spring - 1e-4:
                for s in (-1, 1):
                    for line in ([(half + d, g) for d, g in ON_BAND], [(side - d, g) for d, g in ON_FRAME]):
                        self.loft([[(s * x, y + out * g, z) for x, g in line] for z in (base, spring)], gold, False)
        if paint is not None:
            paint.corners(a, y, out, side, spring, top)
        return a

    def leaf(self, x, z, way, length, half, y, slot=0, high=.018, bend=0., n=6):
        """A leaf in relief on a wall that faces -y: sharp ridge, hollow edges."""
        c, s, rings = math.cos(way), math.sin(way), []
        for i in range(n + 1):
            t = i / n
            w, off = half * math.sin(math.pi * t ** .85) + .0004, bend * length * t * t
            px, pz = x + c * length * t - s * off, z + s * length * t + c * off
            rings.append([(px - s * w, y, pz + c * w), (px, y - high * math.sin(math.pi * min(1., .12 + t)) - .002, pz), (px + s * w, y, pz - c * w)])
        self.loft(rings, slot, False)

    def rose(self, x, z, r, y, slot=0, heart=None, n=8, high=.02):
        for k in range(n):
            self.leaf(x, z, (k + .5) * math.tau / n, r, r * 1.7 / n, y, slot, high, 0., 5)
        self.turn([(r * .30, 0), (r * .27, high * .9), (r * .12, high * 1.5), (.0004, high * 1.6)], (x, y, z), slot if heart is None else heart, 16, up=(0, -1, 0))

    def plant(self, x, z, h, y, slot=0, wide=1., high=.022):
        """The flowering plant of the dados: a tuft of leaves, five stems, nodding cups."""
        for i in range(8):
            a = (i - 3.5) / 3.5 * 1.15 * wide
            self.leaf(x, z, math.pi / 2 - a, h * (.50 - .13 * abs(a)), h * .030, y, slot, high * .8, .28 * a, 5)
        for i in range(5):
            a = (i - 2) * .27 * wide
            L = h * (.83 - .10 * abs(i - 2))
            self.leaf(x, z, math.pi / 2 - a * .55, L, h * .008, y, slot, high * .5, -.24 * a, 6)
            way = math.pi / 2 - a * .55
            tip = (x + math.cos(way) * L + math.sin(way) * .24 * a * L, z + math.sin(way) * L - math.cos(way) * .24 * a * L)
            for k in (-1, 1, 0):
                self.leaf(*tip, way - a * .5 + k * .62, h * .17, h * .040, y, slot, high, 0., 5)
            self.leaf(x + math.cos(way) * L * .55, z + math.sin(way) * L * .55, way - (1 if i % 2 else -1) * .8, h * .13, h * .017, y, slot, high * .6, 0., 4)

    def lattice(self, x0, z0, x1, z1, y, pitch=.16, t=.030, thick=.045, slot=0):
        """A pierced stone rail: diamonds in a frame."""
        f = pitch * .42
        for lo, hi in (((x0, z0), (x1, z0 + f)), ((x0, z1 - f), (x1, z1)), ((x0, z0 + f), (x0 + f, z1 - f)), ((x1 - f, z0 + f), (x1, z1 - f))):
            self.box((lo[0], y - thick * .75, lo[1]), (hi[0], y + thick * .75, hi[1]), slot)
        X0, X1, Z0, Z1 = x0 + f * .8, x1 - f * .8, z0 + f * .8, z1 - f * .8
        n = max(2, round((X1 - X0) / pitch))
        p, tall = (X1 - X0) / n, Z1 - Z0
        q = tall / max(1, round(tall / p / 1.15))                   # height of one diamond
        for s in (-1, 1):
            for k in range(-math.ceil(tall / q), n + math.ceil(tall / q) + 1):
                a = Vector((X0 + k * p, Z0))                        # clip the slanting bar to the frame
                b = a + Vector((s * p * tall / q, tall))
                ts = sorted(((X0 - a.x) / (b.x - a.x), (X1 - a.x) / (b.x - a.x)))
                t0, t1 = max(0., ts[0]), min(1., ts[1])
                if t1 - t0 < .02:
                    continue
                a, b = a.lerp(b, t0), a.lerp(b, t1)
                w = Vector((b.y - a.y, a.x - b.x)).normalized() * t / 2
                e = .001 * s                                        # the two families cross without sharing a face
                self.loft([[(p_.x + w.x * i, y + j * thick / 2 + e, p_.y + w.y * i) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p_ in (a, b)], slot)

    def done(self, name, angle=26., **more):
        me = self.mesh(name, angle=angle, **more)
        me.name = T.PREFIX + 'Audience ' + name
        return me


def at(way, u, plane, z=0.):
    """Matrix that turns a front to the west, east, north or south: u along it, in the plane x or y = plane."""
    turn = {'S': 0., 'E': math.pi / 2, 'N': math.pi, 'W': -math.pi / 2}[way]
    return Matrix.Translation((plane, u, z) if way in 'WE' else (u, plane, z)) @ Matrix.Rotation(turn, 4, 'Z')


def column(name, w, h, *mats):
    """Twelve-sided shaft between a lotus foot and a lotus capital; foot and abacus are w wide."""
    st, r = Cut(*mats), w * .335
    def petals(rows, n, slot=0):
        st.loft([[(q * math.cos(t) * k, q * math.sin(t) * k, z) for i in range(8 * n) for t in [math.tau * i / 8 / n] for k in [1 + amp * abs(math.sin(n * t / 2)) ** .7]] for z, q, amp in rows], slot)
    c = .5 * w
    st.loft([ring_of(e, e, .006, z) for z, e in ((0, c), (.13, c), (.145, c - .012), (.145, c - .035), (.175, c - .035), (.20, c - .055))], 0, caps=(False, True))
    petals([(.19, .43 * w, 0.), (.21, .445 * w, .03), (.27, .435 * w, .09), (.35, .395 * w, .11), (.42, .365 * w, .10), (.455, .355 * w, .05), (.47, .345 * w, 0.)], 12)
    st.turn([(.34 * w, .465), (.375 * w, .475), (.385 * w, .490), (.375 * w, .505), (.34 * w, .515)], (0, 0, 0), 1, 48)
    st.turn([(r * 1.04, .50), (r * 1.04, .58), (r, .60), (r * .99, h * .42), (r * .93, h - 1.02), (r * .98, h - .995), (r * .98, h - .93), (r * .91, h - .90), (r * .91, h - .80)], (0, 0, 0), 0, 12)
    st.turn([(.30 * w, h - .815), (.34 * w, h - .805), (.35 * w, h - .79), (.34 * w, h - .775), (.30 * w, h - .765)], (0, 0, 0), 1, 48)
    petals([(h - .775, .31 * w, 0.), (h - .74, .325 * w, .04), (h - .66, .365 * w, .10), (h - .58, .40 * w, .12), (h - .535, .41 * w, .10), (h - .515, .40 * w, .03)], 12)
    st.loft([ring_of(e, e, q, z) for z, e, q in ((h - .54, .40 * w, .16 * w), (h - .47, .425 * w, .16 * w), (h - .40, .455 * w, .12 * w), (h - .33, .49 * w, .05 * w), (h - .30, c - .004, .01), (h - .21, c - .004, .01), (h - .20, c - .025, .01))], 0)
    st.loft([ring_of(e, e, .01, z) for z, e in ((h - .20, c - .025), (h - .20, c - .018), (h - .155, c - .018), (h - .155, c - .025))], 1)
    st.loft([ring_of(e, e, .01, z) for z, e in ((h - .155, c - .025), (h - .145, c), (h, c))], 0, caps=(False, True))
    return st.done(name)


def flight(name, wide, rise, n, tread, ramp=0., mats=('Agra', 'Ochre')):
    """Steps that come down n risers towards -y from a landing at z = 0, y = 0, between low cheek walls. ramp = width of a paved slope in the middle."""
    st, h, L = Cut(*mats), rise / n, (n - 1) * tread
    w = wide / 2 - .34
    for x0, x1 in (((-w, -ramp / 2), (ramp / 2, w)) if ramp else ((-w, w),)):
        for i in range(1, n):
            y = -(n - i) * tread
            st.box((x0, y, DEEP - 1), (x1, .05 if i == n - 1 else y + tread + .05, -rise + i * h - .035), 0, True)
            st.box((x0, y - .03, -rise + i * h - .045), (x1, y + tread + .02, -rise + i * h), 1)
    if ramp:
        L2 = L + tread * .7
        st.loft([[(x, .02, .002), (x, -L2, -rise), (x, -L2, -rise - 1), (x, .02, -rise - 1)] for x in (-ramp / 2 + .01, ramp / 2 - .01)], 0, flat=True, caps=(True, True))
        for i in range(1, round(L2 / .34)):                         # low ribs, so that hooves hold
            y = -i * .34
            st.box((-ramp / 2 + .05, y - .03, y * rise / L2 - .02), (ramp / 2 - .05, y + .03, y * rise / L2 + .022), 1)
    for s in (-1, 1):
        x0, x1 = s * w, s * (w + .34)
        out = -L - .30
        st.loft([[(x, .05, .10), (x, -.32, .10), (x, out + .42, -rise + .30), (x, out, -rise + .30), (x, out, DEEP - 1), (x, .05, DEEP - 1)] for x in (x0, x1)], 0, caps=(True, True))
        st.loft([[(x, .05, .10), (x, -.33, .10), (x, out + .41, -rise + .30), (x, out - .04, -rise + .30), (x, out - .04, -rise + .37), (x, out + .43, -rise + .37), (x, -.31, .17), (x, .05, .17)] for x in (min(x0, x1) - .04, max(x0, x1) + .04)], 1, caps=(True, True))
    return st.done(name)


def crest(name, m, h, mats, paint=False, tall=.66):
    """One length of parapet, m wide and h high: a framed flower between mouldings, two small merlons on top."""
    st, a, z = Cut(*mats), m / 2, h - tall
    small = P3['merlon_mesh']('audience merlon', a * .95, tall + .01, -.10, .10, [], False)
    st.box((-a, 0, 0), (a, .40, z), 0, True)
    st.prism([(.02, 0), (-.05, .01), (-.06, .06), (-.03, .11), (.02, .13)], -a, a, 0)
    st.prism([(.02, z - .20), (-.025, z - .185), (-.03, z - .14), (-.085, z - .09), (-.095, z - .03), (-.08, z), (.02, z + .004), (.43, z + .004), (.43, z - .06), (.40, z - .09)], -a, a, 0 if mats[1] == 'Lime' else 1)
    if mats[1] == 'Lime':
        st.prism([(-.08, z - .062), (-.099, z - .058), (-.101, z - .040), (-.08, z - .036)], -a, a, 1)
    if z > .75:
        panel(st, -a + .09, .24, a - .09, z - .30, 0, -1, 0, .05, .022)
        if paint:
            paint.quad('flower', (-a + .16, -.006, .31), (m - .32, 0, 0), (0, 0, z - .68), 1)
        else:
            st.plant(0, .34, z - .78, .010, 0, .72, .035)
    for s in (-1, 1):
        P3['add_merlon'](st, small, (s * a / 2, .20, z), 0)
    bpy.data.meshes.remove(small)
    return st.done(name)


def bracket(name, reach, drop, thick, mats):
    """A serpentine bracket under the eaves: reach out from the wall, drop below the eave at the wall."""
    st = Cut(*mats)
    line = [(0, 0), (.045, -.02), (.11, 0), (.125, .08), (.20, .15), (.30, .17), (.39, .22), (.43, .31), (.52, .37), (.64, .39), (.75, .42), (.80, .49), (.90, .52), (.98, .53), (1., .60)]
    shape = [(-u * reach, v * drop) for u, v in line] + [(-reach, drop * (1 - .25 * reach / drop) + .02), (.03, drop + .02), (.03, 0)]
    for s in (-1, 1):                                               # chamfered cheeks
        st.loft([[(s * t, y, z) for y, z in inset(shape, d)] for t, d in ((0, 0), (thick / 2 - .012, 0), (thick / 2, .012))], 0, caps=(False, True))
    st.box((-thick * .85, -.06, -.11), (thick * .85, .03, .015), 1)
    return st.done(name)


def chhatri(b, name):
    """A roof kiosk of the old kit's pieces: eight slim columns, cusped arches, wide eave, ribbed dome. Its true height is measured, not assumed."""
    with b.unit(name) as k:
        k.lat(k.b, 0, 0, 0, [(0, 0), (1.62, 0), (1.62, .10), (1.56, .13), (1.56, .22), (1.60, .25), (1.60, .30), (0, .30)], 8)
        for j in range(8):
            x, y = 1.30 * math.cos((j + .5) * math.pi / 4), 1.30 * math.sin((j + .5) * math.pi / 4)
            k.lat(k.b, x, y, .30, [(.14, 0), (.14, .10), (.10, .13), (.125, .24), (.085, .36), (.078, 1.35), (.10, 1.40), (.085, 1.45), (.13, 1.58), (.15, 1.60), (.15, 1.70)], 12)
            k.lat(k.g, x, y, .30, [(.080, 1.385), (.108, 1.40), (.080, 1.415)], 12)
            first = len(k.F)
            k.arch(k.b, 0, -1.20, 0, .80, 1.98, .36, 2.56, .16, 7, k.c)
            for z in (.62, .98):
                k.box(k.b, 0, -1.20, z - .03, .86, .06, .05)
            for i in range(5):
                k.lat(k.b, (i - 2) * .16, -1.20, .32, [(.026, 0), (.036, .10), (.020, .24), (.026, .30)], 6)
            k.rot(first, 0, 0, (j + 0.) * math.pi / 4)
        k.lat(k.b, 0, 0, 0, [(0, 2.54), (1.38, 2.54), (1.42, 2.62), (1.90, 2.50), (1.92, 2.51), (1.92, 2.555), (1.44, 2.74), (1.30, 2.76), (1.30, 2.84), (1.24, 2.88), (1.24, 2.98), (0, 2.98)], 8)
        k.lat(k.c, 0, 0, 0, [(1.30, 2.88), (1.34, 2.90), (1.34, 2.94), (1.24, 2.95)], 8)
        for j in range(8):
            for u in (-.42, 0, .42):
                first = len(k.F)
                k.rod(k.b, (u, -1.24, 2.40), (u, -1.62, 2.575), .035, .026, 6)
                k.rot(first, 0, 0, j * math.pi / 4)
        k.kupola(k.b, 0, 0, 2.96, 1.33, 1.34, 16, False, 2)
    return b.mesh(name)


def tallest(me): return max(v.co.z for v in me.vertices)


# ---- the hall of public audience. Heights in metres above its floor, from the 1:1000 section

SPRING, RISE, CEIL, ROOF, PARAPET, KIOSK = 4.05, 2.15, 7.2, 8.3, PART['6']['top'], 16.3
TOP = 6.98                                                          # head of the arch frames; beams above
PAIR, SLIM, BIG = 1.5, .75, 1.0                                     # a pair of edge columns, one of them, an inner column: 16 ft clear between those
EDGE, INNER = .62, .56                                              # thickness of the arcade walls
LEDGE = 1.624                                                       # the plinth runs two gaz past the columns


def hall(b, stock):
    x0, x1, y0, y1 = extent(HALL['shape'])
    F, where = HALL['floor'], 'Public audience/Diwan-i-Am'

    def put(me, m, white=True, sure='A', col=where):
        ob = b.add(me, Matrix.Translation((0, 0, F)) @ m, 'Supposition/Public audience' if sure == 'D' else col, '6', sure)
        if white:
            ob['qm_chunam'] = F + .012                              # phase 1's shell plaster on everything above the paving
        return ob
    ys = [y0 + PAIR / 2 + i * (y1 - y0 - PAIR) / 9 for i in range(10)]
    xs = [x0 + PAIR / 2 + j * (x1 - x0 - PAIR) / 3 for j in range(4)]
    bay, deep = ys[1] - ys[0], xs[1] - xs[0]
    xw, ye = x0 + SLIM / 2, y1 - SLIM / 2                           # middle of the edge walls
    wall = xs[2] + deep - INNER / 2                                 # face of the throne wall
    STONES = ('Agra', 'Lime')

    slim, big = column('Hall edge column', SLIM, SPRING, *STONES), column('Hall inner column', BIG, SPRING, *STONES)
    for y in ys[1:-1]:
        for d in (-SLIM / 2, SLIM / 2):
            put(slim, Matrix.Translation((xw, y + d, 0)))
        for x in (*xs[1:3], wall + BIG / 4):                        # the last one is a half column on the throne wall
            put(big, Matrix.Translation((x, y, 0)))
    for s in (-1, 1):
        for x in (*(v + d for v in xs[1:3] for d in (-SLIM / 2, SLIM / 2)), xw, xw + SLIM, x1 - SLIM / 2, x1 - 1.5 * SLIM):
            put(slim, Matrix.Translation((x, s * ye, 0)))
        for x in (xw, xw + SLIM):
            put(slim, Matrix.Translation((x, s * (ye - SLIM), 0)))

    def arch(name, half, side, thick, places):
        st, paint = Cut(*STONES), Painted()
        for out in (-1, 1):
            st.bay(half, RISE, SPRING, side, SPRING, TOP, out * thick / 2, thick / 2 - .020 if out < 0 else None, out, 0, 0, 1, Arch, paint)
        me, pic = st.done('Hall arch ' + name), paint.done('Hall arch paint ' + name)
        for m in places:
            put(me, m)
            put(pic, m, False, 'C')
    r0, r1 = ys[-2] - INNER / 2, xs[1] - INNER / 2
    arch('front', (bay - PAIR) / 2, (bay - .8) / 2, EDGE, [at('W', y + bay / 2, xw) for y in ys[:-1]])
    arch('end', (deep - PAIR) / 2, (deep - .8) / 2, EDGE, [at(w, x + deep / 2, s * ye) for x in xs[:-1] for w, s in (('S', -1), ('N', 1))])
    arch('along', (bay - BIG) / 2, (bay - INNER) / 2, INNER, [at('W', y + bay / 2, x) for y in ys[1:-2] for x in xs[1:3]])
    side = (ye - EDGE / 2 - ys[-2] - INNER / 2) / 2
    arch('along end', side - .25, side, INNER, [at('W', s * (ye - EDGE / 2 - side), x) for s in (-1, 1) for x in xs[1:3]])
    arch('across', (deep - BIG) / 2, (deep - INNER) / 2, INNER, [at('S', x + deep / 2, y) for y in ys[1:-1] for x in xs[1:3]])
    side = (r1 - xw - EDGE / 2) / 2
    arch('across front', side - .25, side, INNER, [at('S', r1 - side, y) for y in ys[1:-1]])

    # what stands on the columns between the arches, and the corbels that take the wider arches at the edge walls
    st = Cut(*STONES)
    st.box((-.402, -EDGE / 2 - .012, SPRING), (.402, EDGE / 2 + .012, CEIL))
    for out in (-1, 1):
        for z0, z1 in ((SPRING + .16, SPRING + .62), (SPRING + .76, TOP - .16)):
            panel(st, -.27, z0, .27, z1, out * (EDGE / 2 + .012), out, 0, .05, .018)
            panel(st, -.20, z0 + .07, .20, z1 - .07, out * (EDGE / 2 + .012), out, 1, .022, .014)
    post = st.done('Hall edge post')
    for y in ys[1:-1]:
        put(post, at('W', y, xw))
    for x in xs[1:3]:
        for w, s in (('S', -1), ('N', 1)):
            put(post, at(w, x, s * ye))
    st = Cut(*STONES)
    e = INNER / 2 + .012
    st.box((-e, -e, SPRING), (e, e, CEIL))
    post = st.done('Hall inner post')
    for y in ys[1:-1]:
        for x in xs[1:3]:
            put(post, Matrix.Translation((x, y, 0)))
    st = Cut(*STONES)
    st.prism([(0, SPRING - .02), (-.13, SPRING - .02), (-.13, SPRING - .10), (-.10, SPRING - .13), (-.09, SPRING - .20), (-.05, SPRING - .25), (-.04, SPRING - .33), (0, SPRING - .36)], -INNER / 2 - .05, INNER / 2 + .05, 0)
    corbel = st.done('Hall corbel')
    for y in ys[1:-1]:
        put(corbel, at('E', y, x0 + SLIM + .02))
    for s, w in ((-1, 'N'), (1, 'S')):
        for x in xs[1:3]:
            put(corbel, at(w, x, s * (y1 - SLIM - .02)))

    # corner blocks, beams over every arcade, roof slab
    st = Cut(*STONES)
    for s in (-1, 1):
        a, c = sorted((s * (y1 - .058), s * (y1 - 1.45)))
        st.box((x0 + .053, a, SPRING), (x0 + 1.45, c, CEIL), 0)
        st.box((x1 - 1.45, a, SPRING), (x1 - .02, c, CEIL), 0)
        for z0, z1 in ((SPRING + .16, SPRING + .62), (SPRING + .76, TOP - .16)):
            for u in (.36, 1.08):
                n = len(st.v)
                panel(st, -.27, z0, .27, z1, 0, -1, 0, .05, .018)
                panel(st, -.20, z0 + .07, .20, z1 - .07, 0, -1, 1, .022, .014)
                st.move(n, at('W', s * (y1 - .06 - u), x0 + .053))
                n = len(st.v)
                panel(st, -.27, z0, .27, z1, 0, -1, 0, .05, .018)
                panel(st, -.20, z0 + .07, .20, z1 - .07, 0, -1, 1, .022, .014)
                st.move(n, at('S' if s < 0 else 'N', x0 + .06 + u, s * (y1 - .058)))
        st.box((x0 + .066, s * ye - EDGE / 2, TOP - .02), (x1 - .02, s * ye + EDGE / 2, CEIL), 0, True)
    st.box((xw - EDGE / 2, -ye, TOP - .02), (xw + EDGE / 2, ye, CEIL), 0, True)
    for x in xs[1:3]:
        st.box((x - INNER / 2, -ye, TOP - .02), (x + INNER / 2, ye, CEIL), 0, True)
    for y in ys[1:-1]:
        st.box((xw, y - INNER / 2, TOP - .02), (wall + .02, y + INNER / 2, CEIL), 0, True)
    st.box((x0 + .066, -y1 + .066, CEIL - .002), (x1, y1 - .066, ROOF), 0, True)
    put(st.done('Hall beams and roof'), Matrix.Identity(4))

    # painted ceilings in a gilt cove
    xa = [(xw + EDGE / 2, xs[1] - INNER / 2), (xs[1] + INNER / 2, xs[2] - INNER / 2), (xs[2] + INNER / 2, wall)]
    ya = [(ys[i] + INNER / 2 if i else -ye + EDGE / 2, ys[i + 1] - INNER / 2 if i < 8 else ye - EDGE / 2) for i in range(9)]
    kinds = {}
    for a0, a1 in xa:
        for c0, c1 in ya:
            w, l = (a1 - a0) / 2, (c1 - c0) / 2
            key = round(w, 2), round(l, 2)
            if key not in kinds:
                st, paint = Cut(*STONES), Painted()
                box = (-w, w, -l, l)
                st.girdle(box, [(.01, TOP - .01), (-.03, TOP), (-.035, TOP + .05), (-.06, TOP + .08)], 0)
                st.girdle(box, [(-.06, TOP + .08), (-.075, TOP + .09), (-.075, TOP + .11), (-.065, TOP + .12)], 1)
                st.girdle(box, [(-.065, TOP + .12), (-.10, TOP + .14), (-.15, TOP + .17), (-.16, CEIL + .01)], 0)
                paint.quad('ceiling', (-w + .15, l - .15, CEIL - .008), (2 * w - .3, 0, 0), (0, .3 - 2 * l, 0), 1)
                kinds[key] = st.done(f'Hall cove {key[0]} {key[1]}'), paint.done(f'Hall ceiling {key[0]} {key[1]}')
            for me, white, sure in zip(kinds[key], (True, False), 'AC'):
                put(me, Matrix.Translation(((a0 + a1) / 2, (c0 + c1) / 2, 0)), white, sure)

    # outside: painted frieze, brackets, eave, parapet, roof
    st, paint = Cut(*STONES), Painted()
    out = (x0 + .06, x1, -y1 + .06, y1 - .06)
    st.girdle(out, [(0, TOP - .03), (.05, TOP - .02), (.06, TOP + .02), (.03, TOP + .05), (.012, TOP + .05), (.012, TOP + .47), (.04, TOP + .48), (.05, TOP + .52), (0, TOP + .56)], 0)
    for z in (TOP + .025, TOP + .505):
        st.girdle(out, [(.03, z - .014), (.066, z - .010), (.066, z + .010), (.03, z + .014)], 1)
    st.girdle(out, [(0, ROOF - .10), (1.40, 7.855), (1.45, 7.865), (1.45, 7.945), (1.40, 7.965), (0, ROOF + .06)], 0)
    st.girdle(out, [(1.44, 7.885), (1.458, 7.89), (1.458, 7.92), (1.44, 7.925)], 1)
    z = TOP + .06
    for o, u in (((out[0] - .017, out[3], z), (0, out[2] - out[3], 0)), ((out[0], out[2] - .017, z), (out[1] - out[0], 0, 0)), ((out[1], out[3] + .017, z), (out[0] - out[1], 0, 0)), ((out[1] + .017, out[2], z), (0, out[3] - out[2], 0))):
        paint.quad('frieze', o, u, (0, 0, .40))
    put(st.done('Hall eaves'), Matrix.Identity(4))
    put(paint.done('Hall frieze'), Matrix.Identity(4), False, 'C')
    arm = bracket('Hall bracket', 1.12, .68, .12, STONES)
    n = 6
    for i in range(9 * n + 1):
        y = ys[0] + i * bay / n
        put(arm, at('W', y, out[0], TOP + .55))
        put(arm, at('E', y, out[1], TOP + .55))
    for i in range(3 * n + 1):
        for w, s in (('S', -1), ('N', 1)):
            put(arm, at(w, xs[0] + i * deep / n, s * out[3], TOP + .55))

    T3 = 3.3                                                        # the kiosks stand on square bases in the two front corners
    paint = Painted()
    piece = crest('Hall parapet', .998, PARAPET - ROOF, STONES, paint)
    flower = paint.done('Hall parapet flowers')
    runs = [('W', out[2] + T3, out[3] - T3, out[0]), ('S', out[0] + T3, out[1], out[2]), ('N', out[0] + T3, out[1], out[3])]
    for way, a, c, plane in runs:
        n = round((c - a) / .998)
        fit = Matrix.Diagonal(((c - a) / n / .998, 1, 1, 1))        # within half a per cent
        for i in range(n):
            m = at(way, a + (i + .5) * (c - a) / n, plane, ROOF) @ fit
            put(piece, m, True, 'C')
            put(flower, m, False, 'D')
    low = crest('Hall low parapet', .97, 1.1, STONES)
    n = round((2 * out[3]) / .97)
    for i in range(n):
        put(low, at('E', out[2] + (i + .5) * 2 * out[3] / n, out[1], ROOF), True, 'C')
    st, paint = Cut(*STONES), Painted()
    e, H = T3 / 2, PARAPET - ROOF
    st.box((-e + .02, -e + .02, 0), (e - .02, e - .02, H - .02), 0, True)
    box = (-e + .02, e - .02, -e + .02, e - .02)
    st.girdle(box, [(-.01, 0), (.05, .01), (.06, .06), (.03, .11), (-.02, .13)], 0)
    st.girdle(box, [(-.02, H - .42), (.025, H - .40), (.03, H - .34), (.10, H - .26), (.12, H - .16), (.10, H - .10), (.10, H - .02), (0, H)], 0)
    st.girdle(box, [(.02, H - .39), (.045, H - .385), (.045, H - .36), (.02, H - .355)], 1)
    st.plate([(-e, -e, H), (e, -e, H), (e, e, H), (-e, e, H)])
    for k in range(4):
        n = len(st.v)
        f = -e + .02
        panel(st, -1.45, .26, 1.45, H - .52, f, -1, 0, .07, .028)
        for u in (-.92, 0, .92):
            panel(st, u - .40, .42, u + .40, H - .68, f, -1, 1, .03, .016)
        st.move(n, Matrix.Rotation(k * math.pi / 2, 4, 'Z'))
        turn = Matrix.Rotation(k * math.pi / 2, 4, 'Z')
        for u in (-.92, 0, .92):
            paint.quad('flower', turn @ Vector((u - .36, f - .006, .46)), turn.to_3x3() @ Vector((.72, 0, 0)), (0, 0, H - 1.18), 1)
    base, flowers, kiosk = st.done('Hall kiosk base'), paint.done('Hall kiosk base flowers'), b.mesh('Audience chhatri')
    s = (KIOSK - PARAPET) / tallest(kiosk)
    for y in (out[2] + e, out[3] - e):
        put(base, Matrix.Translation((out[0] + e, y, ROOF)), True, 'C')
        put(flowers, Matrix.Translation((out[0] + e, y, ROOF)), False, 'D')
        put(kiosk, Matrix.Translation((out[0] + e, y, PARAPET)) @ Matrix.Scale(s, 4))

    # plinth, paving, steps. These stay red.
    st = Cut('Agra', 'Ochre', 'Flagstone', 'Paving')
    box, end = (x0, x1, y0, y1), x1 - .01
    path = [(end, y1), (x0, y1), (x0, y0), (end, y0)]
    P, foot = LEDGE, PLATFORM - F
    st.sweep(path, [(P - .30, 0), (P + .03, 0), (P + .05, -.02), (P + .05, -.10), (P + .02, -.13), (P - .02, -.15), (P - .02, -.20)], 1)
    st.sweep(path, [(P - .02, -.20), (P - .02, foot + .24)], 0, True)
    st.sweep(path, [(P - .02, foot + .24), (P + .02, foot + .22), (P + .03, foot + .16), (P + .07, foot + .12), (P + .07, DEEP - F)], 0)
    st.plate([(x0 - P + .29, y0 - P + .29, 0), (end, y0 - P + .29, 0), (end, y1 + P - .29, 0), (x0 - P + .29, y1 + P - .29, 0)], 2)
    relief = Cut('Agra', 'Ochre')                                   # one panel of its front, a metre wide
    panel(relief, -.45, foot + .29, .45, -.25, 0, -1, 0, .035, .016)
    relief.rose(0, (foot + .04) / 2, .125, .012, 0, 1, 8, .022)
    for s in (-1, 1):
        for a, r in ((math.pi / 2, .22), (.9, .13), (math.pi - .9, .13)):
            relief.leaf(s * .15, (foot + .04) / 2, math.pi / 2 - s * a, r, r / 5, .012, 0, .018)
    relief = relief.done('Hall plinth relief')
    def carved_front(way, a, c, plane, skip):
        n = round((c - a) / 1.02)
        for i in range(n):
            u = a + (i + .5) * (c - a) / n
            if not any(lo < u < hi for lo, hi in skip):
                put(relief, at(way, u, plane), False, 'C')
    W0, W1, W2 = bay + .6, 3.4, 4.0                                 # widths of the steps: middle, sides of the front, ends of the hall
    side_u, end_u = ys[7] + bay / 2 - bay, (xs[1] + xs[2]) / 2
    carved_front('W', y0 - P, y1 + P, x0 - P + .02, [(-W0 / 2, W0 / 2), (side_u - W1 / 2, side_u + W1 / 2), (-side_u - W1 / 2, -side_u + W1 / 2)])
    for w, s in (('S', -1), ('N', 1)):
        carved_front(w, x0 - P, end, s * (y1 + P - .02), [(end_u - W2 / 2, end_u + W2 / 2)])
    for x in (xw, *xs[1:3]):                                        # white bands in the paving under the arcades
        st.box((x - .42, y0 + .10, -.05), (x + .42, y1 - .10, .004), 3, True)
    for y in (-ye, *ys[1:-1], ye):
        st.box((x0 + .10, y - .42, -.05), (wall, y + .42, .006), 3, True)
    put(st.done('Hall plinth and paving'), Matrix.Identity(4), False)
    rise, tread = F - PLATFORM, .36
    for name, wide, n, spots in (('front', W0, 6, [('W', 0, x0 - P)]), ('side', W1, 6, [('W', side_u, x0 - P), ('W', -side_u, x0 - P)]), ('end', W2, 7, [('S', end_u, y0 - P), ('N', end_u, y1 + P)])):
        me = flight('Hall steps ' + name, wide, rise, n, tread)     # five steps in front, seven risers at the ends (Carr Stephen)
        for way, u, plane in spots:
            put(me, at(way, u, plane, -.004), False, 'B')

    throne_wall(b, put, ys, wall, x1)
    rails(b, put, ys, xs, xw, ye, wall)
    furnish(b, stock, F, ys, xs, wall)


ALCOVE = 2.7                                                        # floor of the throne and of the recess behind it
SEAT = (4 * G, 3 * G)                                               # the canopy, wide and deep (Waris, Salih)


def niche(st, u, half, rise, spring, side, base, top, y, deep=.2, gold=1, shelf=True):
    """A cusped niche let into a wall at y, u metres along it. It fills its rectangle; leave that out of the wall."""
    n = len(st.v)
    st.bay(half, rise, spring, side, base, top, y, y + deep, gold=gold)
    st.wall(-half - .1, base - .05, half + .1, top, y + deep - .001)
    if shelf:
        st.box((-half - .06, y - .035, base - .06), (half + .06, y + deep, base + .002), 0)
    st.move(n, Matrix.Translation((u, 0, 0)))


def leaves(st, wide, high, y, wood, brass):
    """A pair of panelled teak doors with rows of brass studs."""
    st.box((-wide / 2, y, 0), (wide / 2, y + .06, high), wood)
    st.box((-.03, y - .02, 0), (.03, y + .01, high), wood)
    rows = max(2, round(high / .75))
    for s in (-1, 1):
        for k in range(rows):
            z0, z1 = .12 + k * (high - .1) / rows, (k + 1) * (high - .1) / rows
            panel(st, s * wide / 4 - wide / 4 + .07, z0, s * wide / 4 + wide / 4 - .07, z1, y, -1, wood, .05, .02)
            for i in range(5):
                st.turn([(.022, 0), (.018, .012), (.0004, .018)], (s * wide / 4 + (i - 2) * wide * .095, y - .002, z0 - .05), brass, 8, up=(0, -1, 0))
        st.turn([(.055, 0), (.06, .015), (.035, .03), (.0004, .035)], (s * .10, y - .002, 1.25), brass, 16, up=(0, -1, 0))


def throne_wall(b, put, ys, wall, x1):
    """The east wall: niches in eight bays, two of them with doors to the stairs behind, and the recess of the throne in the middle one."""
    STONES = ('Agra', 'Lime', 'Teak', 'Gilt copper')
    made, back = {}, .24
    for i in range(9):
        c0, c1 = ys[i] + INNER / 2 if i else ys[0] + .32, ys[i + 1] - INNER / 2 if i < 8 else ys[9] - .32
        side, door = (c1 - c0) / 2, i in (3, 5)
        if i == 4:
            continue
        key = round(side, 3), door
        if key not in made:
            st, paint = Cut(*STONES), Painted()
            half = side - .30
            st.bay(half, RISE, SPRING, side, 0., TOP, 0., back, gold=1, paint=paint)
            e, z2, z3 = half + .12, 2.10, 3.95
            st.wall(-e, z3, e, TOP, back)
            if door:
                spans, holes = [(-half + .05, -1.02), (1.02, half - .05)], [(-.98 - (e - .98) / 2, (e - .98) / 2), (.98 + (e - .98) / 2, (e - .98) / 2)]
                n = len(st.v)
                st.bay(.74, .62, 2.20, .98, 0., 3.20, back, back + .25, gold=1)
                st.wall(-.98, 3.20, .98, z3, back)
                leaves(st, 1.52, 2.95, back + .12, 2, 3)
                for a, c in ((-e, -.98), (.98, e)):
                    st.wall(a, 0, c, z2, back)
            else:
                spans, holes = [(-half + .05, half - .05)], [(u * e * 2 / 3, e / 3) for u in (-1, 0, 1)]
                st.wall(-e, 0, e, z2, back)
            for u, w in holes:
                niche(st, u, .40 if door else .46, .46, z2 + .92, w, z2, z3, back)
            for a, c in spans:                                      # painted dado and a band over it
                n = max(1, round((c - a) / .92))
                for k in range(n):
                    w = (c - a) / n
                    paint.quad('flower', (a + k * w + .02, back - .004, .16), (w - .04, 0, 0), (0, 0, 1.46), 1)
                paint.quad('frieze', (a, back - .004, 1.70), (c - a, 0, 0), (0, 0, .30))
            paint.quad('frieze', (-half + .3, back - .004, z3 + .06), (2 * half - .6, 0, 0), (0, 0, .34))
            made[key] = st.done(f'Hall niche wall {key[0]} {door}'), paint.done(f'Hall niche wall paint {key[0]} {door}')
        for me, white, sure in zip(made[key], (True, False), 'CD'):
            put(me, at('W', (c0 + c1) / 2, wall), white, sure)

    # the wall behind them, and its outer face to the yards beside the rear rooms
    st = Cut('Agra', 'Lime')
    y1, half7 = ys[9] + .69, 3.5 * G
    for s in (-1, 1):
        a, c = sorted((s * (half7 + .02), s * y1))
        st.box((wall + .5, a, -.05), (x1, c, CEIL), 0, True)
        a, c = sorted((s * (y1 - 1.0), s * y1))
        st.box((wall, a, 0), (wall + .6, c, CEIL), 0, True)
        a, c = sorted((s * 11.0, s * (y1 + .75)))
        st.box((x1 - .3, a, DEEP - HALL['floor']), (x1 - .001, c, 0), 0, True)
        for u, w in ((ys[8] + bay_of(ys) / 2, 2.4), (ys[7] + bay_of(ys) / 2, 2.4), (12.9, 1.45)):
            n = len(st.v)
            panel(st, -w, .5, w, 4.2, 0, -1, 0, .09, .04)
            panel(st, -w, 4.6, w, 6.6, 0, -1, 0, .09, .04)
            st.move(n, at('E', s * u, x1))
    put(st.done('Hall east wall'), Matrix.Identity(4), True, 'C')

    # the middle bay: marble below, the arch of the recess above it
    side = (ys[5] - ys[4] - INNER) / 2
    st, paint = Cut('Agra', 'Lime', 'Makrana', 'Carved chalk'), Painted()
    deep = x1 - wall + .03
    st.bay(side - .30, RISE, SPRING, side, ALCOVE, TOP, 0., deep, gold=1, paint=paint)
    arch_ = st.done('Hall throne arch')
    put(arch_, at('W', 0, wall))
    put(paint.done('Hall throne arch paint'), at('W', 0, wall), False, 'C')
    st, paint = Cut('Makrana', 'Lime', 'Carved chalk', 'Slate', 'Teak', 'Gilt copper'), Painted()
    st.box((-side - .02, 0, 0), (side + .02, .5, ALCOVE - .02), 0, True)
    st.sweep([(-side, 0), (side, 0)], [(0, 0), (.09, 0), (.09, .14), (.06, .20), (.03, .26), (0, .30)], 2)
    st.sweep([(-side, 0), (side, 0)], [(0, ALCOVE - .34), (.03, ALCOVE - .32), (.05, ALCOVE - .24), (.10, ALCOVE - .16), (.12, ALCOVE - .10), (.12, ALCOVE), (-.4, ALCOVE)], 2)
    st.sweep([(-side, 0), (side, 0)], [(.03, ALCOVE - .315), (.055, ALCOVE - .30), (.055, ALCOVE - .27), (.03, ALCOVE - .26)], 1)
    for s in (-1, 1):                                               # flowers in coloured stone beside the pedestal
        paint.quad('marble', (s * 2.18 - .46, -.005, .42), (.92, 0, 0), (0, 0, 1.76), 1)
    # the recess, 7 x 2 1/2 gaz: marble, with birds and flowers over black stone at its back
    y0_, y1_, top = deep - .04, 2.5 * G, 6.75
    st.plate([(-half7, .4, ALCOVE), (half7, .4, ALCOVE), (half7, y1_, ALCOVE), (-half7, y1_, ALCOVE)], 0)
    st.plate([(-half7, y0_, top), (half7, y0_, top), (half7, y1_, top), (-half7, y1_, top)], 0)
    st.wall(-half7, ALCOVE, half7, top, y1_, 0)
    for i in range(6):                                              # white marble bars between the fifteen panels of birds and flowers
        x = (i - 2.5) * .716
        st.box((x - .028, y1_ - .058, ALCOVE + .10), (x + .028, y1_, ALCOVE + 3.40), 2)
    for j in range(4):
        z = ALCOVE + .19 + j * 1.04
        st.box((-1.82, y1_ - .054, z - .028), (1.82, y1_, z + .028), 2)
    st.wall(-1.80, ALCOVE + .18, 1.80, ALCOVE + 3.31, y1_ - .012, 3)
    for s in (-1, 1):
        st.plate([(s * half7, y0_, ALCOVE), (s * half7, y1_, ALCOVE), (s * half7, y1_, top), (s * half7, y0_, top)], 0)
        n = len(st.v)
        leaves(st, .74, 2.0, y1_ - .07, 4, 5)                       # the emperor comes in from the rooms behind
        panel(st, -.44, -.08, .44, 2.10, y1_ - .004, -1, 2, .07, .05)
        st.move(n, Matrix.Translation((s * 2.36, 0, ALCOVE)))
        paint.quad('inlay', (s * 2.36 - .43, y1_ - .008, ALCOVE + 2.26), (.86, 0, 0), (0, 0, .86), 1)
        for k in range(6):
            paint.quad('inlay', (s * (half7 - .006), y0_ + .06 if s < 0 else y1_ - .06, ALCOVE + .10 + k * .57), (0, -s * (y1_ - y0_ - .12), 0), (0, 0, .55), 1, 2)
    paint.quad('frieze', (-half7, y1_ - .008, top - .46), (2 * half7, 0, 0), (0, 0, .42))
    st.bay(side - .30, RISE, SPRING, half7, ALCOVE, top, deep - .01, None, 1, 0, 0, 1)         # the same arch seen from the recess
    put(st.done('Throne recess'), at('W', 0, wall), False, 'A')
    put(paint.done('Throne recess inlay'), at('W', 0, wall), False, 'C')
    put(b.mesh('Bird and flowering bough'), at('W', 0, wall + y1_ - .015, ALCOVE + .20), False, 'C')

    # pedestal and canopy
    w, d = SEAT
    st, paint = Cut('Makrana', 'Lime', 'Carved chalk'), Painted()
    e, H = w / 2 + .10, ALCOVE - .14
    f = -d - .06                                                    # its front
    st.box((-e, f, 0), (e, .02, H), 0, True)
    ring = [(-e, .0), (-e, f), (e, f), (e, .0)]
    st.sweep(ring, [(0, 0), (.12, 0), (.12, .12), (.09, .17), (.06, .20), (.06, .26), (.02, .32), (0, .34)], 2)
    st.sweep(ring, [(.055, .205), (.075, .212), (.075, .245), (.055, .252)], 1)
    st.sweep(ring, [(0, H - .40), (.03, H - .38), (.04, H - .30), (.09, H - .22), (.12, H - .12), (.12, H - .01), (0, H)], 2)
    st.sweep(ring, [(.03, H - .375), (.052, H - .365), (.052, H - .33), (.03, H - .32)], 1)
    z0, z1 = .44, H - .46
    def dressed(n, u0, u1, turn):
        for k in range(n):
            a, c = u0 + k * (u1 - u0) / n, u0 + (k + 1) * (u1 - u0) / n
            m = len(st.v)
            panel(st, a + .09, z0, c - .09, z1, 0, -1, 2, .05, .022)
            st.move(m, turn)
            paint.quad('marble', turn @ Vector((a + .16, -.006, z0 + .07)), turn.to_3x3() @ Vector((c - a - .32, 0, 0)), (0, 0, z1 - z0 - .14), 1)
        for k in range(n + 1):                                      # slender half shafts between the panels
            u = u0 + k * (u1 - u0) / n
            m = len(st.v)
            st.turn([(.05, .34), (.055, .42), (.036, .48), (.032, 1.1), (.036, H - .62), (.05, H - .56), (.058, H - .44), (.05, H - .40)], (u, 0, 0), 2, 16)
            st.move(m, turn)
    dressed(3, -e + .02, e - .02, Matrix.Translation((0, f, 0)))
    for s, way in ((-1, -math.pi / 2), (1, math.pi / 2)):
        dressed(2, f + .02, -.02, Matrix.Translation((s * e, 0 if s > 0 else f, 0)) @ Matrix.Rotation(way, 4, 'Z'))
    for n, turn, u0, u1 in ((26, Matrix.Translation((0, f, 0)), -e, e), (18, Matrix.Translation((e, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), f, 0),
                            (18, Matrix.Translation((-e, f, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), f, 0)):
        m = len(st.v)
        for k in range(n):                                          # lotus petals under the cornice
            st.leaf(u0 + (k + .5) * (u1 - u0) / n, H - .355, math.pi / 2, .235, .056, -.050, 2, .034, 0., 5)
        st.move(m, turn)
    put(st.done('Throne pedestal'), at('W', 0, wall), False, 'B')
    put(paint.done('Throne pedestal inlay'), at('W', 0, wall), False, 'C')
    seat = Matrix.Translation((0, -d / 2 - .01, ALCOVE))
    put(canopy(b), at('W', 0, wall) @ seat, False, 'B')


def bay_of(ys): return ys[1] - ys[0]


def canopy(b):
    """The marble canopy, 4 x 3 gaz on four pillars under a curved Bengal roof. Its floor is z = 0 and its front looks to -y."""
    ready = bpy.data.meshes.get(T.PREFIX + 'Audience Canopy')
    if ready:
        return ready
    w, d = SEAT
    st = Cut('Makrana', 'Lime', 'Carved chalk')
    cx, cy, spring = w / 2 - .14, d / 2 - .14, 1.98
    st.girdle((-w / 2, w / 2, -d / 2, d / 2), [(.02, -.15), (.07, -.13), (.10, -.06), (.10, -.01), (.09, -.002), (0, 0), (-.5, 0)], 2)
    st.girdle((-w / 2, w / 2, -d / 2, d / 2), [(.085, -.10), (.112, -.09), (.112, -.045), (.095, -.035)], 1)
    st.plate([(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0)], 0)
    shaft = [(.0, 0), (.135, 0), (.135, .05), (.11, .07), (.10, .10), (.125, .16), (.140, .24), (.130, .33), (.095, .43), (.078, .48), (.092, .52), (.078, .56), (.070, .70), (.064, 1.20), (.060, 1.50),
             (.080, 1.56), (.066, 1.61), (.070, 1.66), (.105, 1.74), (.135, 1.80), (.142, 1.84), (.0, 1.84)]
    for x in (-cx, cx):
        for y in (-cy, cy):
            st.turn(shaft, (x, y, 0), 0, 24)
            for z, r in ((.52, .088), (1.56, .077), (.075, .125)):
                st.turn([(r - .01, z - .022), (r + .012, z - .010), (r + .012, z + .010), (r - .01, z + .022)], (x, y, 0), 1, 24)
            for k in range(8):                                      # leaves that clasp the foot
                n = len(st.v)
                st.leaf(0, .10, math.pi / 2, .26, .040, -.128, 2, .022, 0., 5)
                st.move(n, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(k * math.pi / 4, 4, 'Z'))
            st.loft([ring_of(q, q, .01, z, (x, y)) for z, q in ((1.84, .135), (1.90, .150), (1.98, .150))], 2, caps=(True, True))
            st.box((x - .10, y - .10, 1.97), (x + .10, y + .10, 2.92), 0)
    for s in (-1, 1):                                               # cusped arches between them
        for half, rise, side, turn, off in ((cx - .15, .70, cx, 0., cy), (cy - .15, .58, cy, math.pi / 2, cx)):
            n = len(st.v)
            y = -.07
            st.bay(half, rise, spring, side, spring, 2.92, y, .05, -1, 0, 2, 1)
            a = Arch(half, rise, 0., spring, (-side, spring, side, 2.92), [])
            st.loft([a.lobed(.07), a.square(.07)], 0, False)
            st.move(n, Matrix.Rotation(turn + (math.pi if s > 0 else 0), 4, 'Z') @ Matrix.Translation((0, -off, 0)))
    # the roof: eaves that curve down to the corners on all four sides, and a curved ridge
    ex, ey, nu, nv = w / 2 + .34, d / 2 + .34, 36, 26
    def height(x, y): return 2.72 + .34 * (1 - (x / ex) ** 2) + .516 * (1 - abs(y / ey) ** 2.1)
    for s in (-1, 1):                                               # the wall over the arches follows the roof
        for a, c in (((-cx, s * cy), (cx, s * cy)), ((s * cx, -cy), (s * cx, cy))):
            q = [Vector(a).lerp(Vector(c), i / 24) for i in range(25)]
            n = (Vector(c) - Vector(a)).normalized().orthogonal() * .07
            for k in (-1, 1):
                st.loft([[(p.x + k * n.x, p.y + k * n.y, 2.90) for p in q], [(p.x + k * n.x, p.y + k * n.y, height(p.x, p.y) - .04) for p in q]], 0, False)
    def roof(i, j, low=0., grow=0.):
        u, v = -1 + 2 * i / nu, -1 + 2 * j / nv
        return u * (ex + grow), v * (ey + grow), height(u * ex, v * ey) - low
    for low in (0., .075):
        for i in range(nu):
            for j in range(nv):
                st.plate([roof(i, j, low), roof(i + 1, j, low), roof(i + 1, j + 1, low), roof(i, j + 1, low)], 0, False)
    rim = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    st.loft([[roof(i, j, lo, g) for i, j in rim] for lo, g in ((.0, 0), (-.012, .012), (-.012, .03), (.09, .03), (.09, 0), (.075, -.01))], 1)
    for k, (i, j) in enumerate(rim):                                # a fringe of gilt drops
        if k % 2:
            p = roof(i, j, .09, .010)
            st.turn([(.0004, -.115), (.016, -.10), (.026, -.075), (.012, -.045), (.020, -.02), (.018, .01)], p, 1, 6)
    for u in range(3, nu, 5):                                       # gilt ribs over the roof
        a = [roof(u, j) for j in range(nv + 1)]
        st.loft([[(x + o, y, z + h) for x, y, z in a] for o, h in ((-.022, -.002), (-.014, .016), (.014, .016), (.022, -.002))], 1, False)
    for u in (nu // 2 - 9, nu // 2, nu // 2 + 9):
        x, y, z = roof(u, nv // 2)
        st.turn([(r * .5, h * .40 - .02) for r, h in [(.18, 0), (.19, .06), (.075, .12), (.14, .2), (.1, .32), (.05, .34), (.092, .41), (.05, .5), (.023, .58), (.0004, .86)]], (x, y, z), 1, 16)
    return st.done('Canopy')


def railing(name, length, high, metal, every=.146):
    """A metal rail of slim turned bars between two rods, with small lotus knobs."""
    st = Cut(metal)
    n = max(3, round(length / every))
    for z, r in ((.12, .020), (high * .80, .020), (high * .93, .026)):
        st.loft([[(x, r * math.cos(a), z + r * math.sin(a)) for a in (k * math.pi / 3 for k in range(6))] for x in (-length / 2, length / 2)], 0)
    for i in range(n + 1):
        x = -length / 2 + i * length / n
        post = i % 8 == 0 or i == n
        if post and 0 < i < n or i in (0, n):
            st.turn([(.0, 0), (.055, 0), (.055, .05), (.03, .08), (.036, .16), (.022, .24), (.022, high * .72), (.034, high * .78), (.024, high * .84), (.030, high * .95), (.050, high), (.036, high + .035), (.012, high + .06), (.0004, high + .10)], (x, 0, 0), 0, 12)
        else:
            st.turn([(.010, .12), (.010, high * .40), (.022, high * .44), (.010, high * .48), (.010, high * .93), (.018, high * .97), (.0004, high * 1.03)], (x, 0, 0), 0, 6)
    return st.done(name)


def rails(b, put, ys, xs, xw, ye, wall):
    """Silver, the height of a man, on the three open sides; gold below the throne (Salih; Maasir for 1668)."""
    bay, deep = ys[1] - ys[0], xs[1] - xs[0]
    long, short = railing('Hall silver rail', bay - PAIR - .02, 1.40, 'Chased silver'), railing('Hall silver rail end', deep - PAIR - .02, 1.40, 'Chased silver')
    for i in range(9):
        if i not in (2, 4, 6):                                      # open where the steps come up
            put(long, at('W', ys[i] + bay / 2, xw), False, 'B')
    for j in (0, 2):
        for s in (-1, 1):
            put(short, at('S', xs[j] + deep / 2, s * ye), False, 'B')
    w, e = xs[2], .5
    front, sides = railing('Hall gold rail', ys[5] - ys[4] - BIG, .95, 'Gilding'), railing('Hall gold rail side', wall - .25 - w - e, .95, 'Gilding')
    put(front, at('W', 0, w), False, 'B')
    for s in (-1, 1):
        put(sides, at('S', (wall - .25 + w + e) / 2, s * ys[5]), False, 'B')


def keep(me, name, test):
    """A copy of an old shape with only the faces that pass the test."""
    me = me.copy()
    tc_reuse.keep_faces(me, test)
    me.name = T.PREFIX + 'Audience ' + name
    return me


def furnish(b, stock, F, ys, xs, wall):
    """What the present model already has, each piece moved as it is: bench, cushions, silk, sunbursts, lamps."""
    where, bay = 'Public audience/Furniture', ys[1] - ys[0]
    def add(me, x, y, z, r=0., sure='D'):
        return b.add(me, Matrix.Translation((x, y, F + z)) @ Matrix.Rotation(r, 4, 'Z'), 'Supposition/Public audience/Furniture' if sure == 'D' else where, '6', sure)
    bench = keep(b.mesh('Gilded bench'), 'Gilded bench', lambda c: c.x < 383.3)          # without the loose beads that hung before the old throne
    x, y, z = ((min(v.co[i] for v in bench.vertices if v.co.x < 383.5) + max(v.co[i] for v in bench.vertices if v.co.x < 383.5)) / 2 for i in range(3))
    low = min(v.co.z for v in bench.vertices if v.co.x < 383.5)
    add(bench, xs[2] + .5 + .85 - x, -y, .16 - low)                                      # the dais of the vizier, on one low step
    st = Cut('Makrana', 'Carved chalk')
    st.girdle((-1.05, 1.05, -1.25, 1.25), [(.02, 0), (.02, .06), (-.02, .09), (-.02, .13), (.03, .14), (.03, .16), (-1., .16)], 1)
    add(st.done('Dais step'), xs[2] + .5 + .85, 0, 0)
    seat = keep(b.mesh('Majlis cushions'), 'Majlis cushions', lambda c: c.z > 3.44)          # its cushions and roll, without the wide carpet and the rails
    xx, zz = [v.co.x for v in seat.vertices ], [v.co.z for v in seat.vertices]
    st = Cut('Gilding', 'Lime')
    with b.unit('Audience throne carpet') as k:
        k.box(k.car, 0, 0, 0, 1.56, 2.36, .025)
    st.girdle((-.80, .80, -1.20, 1.20), [(-.02, .05), (.0, .10), (.03, .12), (.03, .16), (-.01, .18), (-.01, .22), (.03, .25), (.03, .29), (-.8, .29)], 0)
    for sx in (-1, 1):
        for sy in (-1, 0, 1):
            st.turn([(.0, 0), (.05, 0), (.06, .03), (.035, .07), (.05, .12), (.05, .16)], (sx * .70, sy * 1.10, 0), 0, 12)
    tx = wall - SEAT[1] / 2 + .05
    add(st.done('Throne seat'), tx, 0, ALCOVE)                                           # a low gold seat; carpet and cushions on it
    add(b.mesh('Audience throne carpet'), tx, 0, ALCOVE + .29)
    add(seat, tx + .30 - (min(xx) + max(xx)) / 2, 0, ALCOVE + .30 - min(zz))
    silk, sun, lamp, cushions = (b.mesh(n) for n in ('Folded silk valance', 'Damascene sunburst', 'Pendant | glass and brass', 'Floor cushions'))
    silk = silk.copy()                                                                   # the same curtains in crimson instead of aubergine
    silk.name = T.PREFIX + 'Audience crimson silk'
    for i, m in enumerate(silk.materials):
        if m.name.split('.')[0] == 'MAT_Jama3':
            silk.materials[i] = T.material('Jama0')
    for i in range(9):
        y = ys[i] + bay / 2
        if i in (0, 2, 6, 8):
            add(silk, wall - .42, y, .06, math.pi / 2)
        for x in ((xs[1] + xs[2]) / 2, (xs[2] + wall) / 2 if i != 4 else None):
            if x:
                add(lamp, x, y, CEIL - 1.87)
    with b.unit('Audience carpet') as k:
        k.box(k.car, 0, 0, 0, 4.4, 4.2, .022)
    with b.unit('Audience long carpet') as k:
        k.box(k.car, 0, 0, 0, 10.6, 3.4, .022)
    add(b.mesh('Audience long carpet'), (xs[0] + xs[2]) / 2 - .4, 0, .008, 0, 'B')
    for i in range(9):
        for x in ((xs[1] + xs[2]) / 2, (xs[2] + wall) / 2):
            if i == 4 and x < xs[2]:
                continue
            add(b.mesh('Audience carpet'), x, ys[i] + bay / 2, .009, 0 if i % 2 else math.pi / 2, 'B')
    for i in (0, 1, 2, 6, 7, 8):
        add(cushions, wall - 1.5, ys[i] + bay / 2, .035, math.pi / 2)
    lamps = [o for o in stock if o.name.startswith('QM2 Candlestick')]
    stands = sorted((o for o in lamps if o.type == 'MESH'), key=lambda o: tuple(o.location))
    lights = sorted((o for o in lamps if o.type == 'LIGHT'), key=lambda o: tuple(o.location))
    spots = [(xs[2] + .55, -2.2, .03), (xs[2] + .55, 2.2, .03), (wall + 1.45, -1.98, ALCOVE), (wall + 1.45, 1.98, ALCOVE)]        # below the throne and in its recess
    for stand, light, (x, y, z) in zip(stands, lights, spots):
        m = Matrix.Translation(Vector((x, y, F + z)) - stand.matrix_basis.translation)
        for ob in (stand, light):
            ob.matrix_world = m @ ob.matrix_basis
            ob['part'], ob['certainty'] = '6', T.SURE['D']
            b.col('Supposition/Public audience/Furniture').objects.link(ob)
    for i in range(9):                                                                   # a gilt sunburst over the crown of each front arch
        add(sun, xs[0] - PAIR / 2 + SLIM / 2 - EDGE / 2 + .012, ys[i] + bay / 2, TOP - .41, -math.pi / 2)


# ---- the rooms behind the throne: heights are world levels here, the lower floor is at 0.0

UPPER = HALL['floor'] + 2.8                                         # upper floor
REAR_TOP = HALL['floor'] + REAR['top']                              # 7.4 above the floor of the hall, as the section shows it


def rear_rooms(b):
    """Two galleries of five arches over the garden, white, gilt and painted, before a dark core of store rooms and stairs that is only a block."""
    x0, x1, y0, y1 = extent(REAR['shape'])
    F, where = REAR['floor'], 'Public audience/Rooms behind the throne'
    STONES = ('Agra', 'Lime', 'Teak', 'Gilt copper', 'Flagstone')

    def put(me, m, white=True, sure='C', col=where):
        ob = b.add(me, m, 'Supposition/Public audience' if sure == 'D' else col, '6a', sure)
        if white:
            ob['qm_chunam'] = .02
        return ob
    front = lambda u=0., z=0.: at('E', u, x1, z)
    side, end = 2.0, y1 - 10.0                                      # five bays of 4 m between corner piers
    ROOF_, EAVE = 7.95, 7.45
    deep = 3.3                                                      # clear depth of the galleries

    def storey(name, floor, spring, rise, half, top, ceiling, middle, rail):
        """One bay of a gallery: arch, floor, painted back wall, ceiling."""
        st, paint = Cut(*STONES), Painted()
        st.bay(half, rise, spring, side, floor, top, 0., .32, gold=1, paint=paint)
        n = len(st.v)
        st.bay(half, rise, spring, side, floor, top, .34, None, 1)
        st.plate([(-side, .34, top), (side, .34, top), (side, .34, ceiling), (-side, .34, ceiling)])
        st.wall(-side, top - .002, side, ceiling, 0.)
        st.plate([(-side, .30, floor + .012), (side, .30, floor + .012), (side, deep, floor + .012), (-side, deep, floor + .012)], 4)
        st.plate([(-side, .30, ceiling - .01), (side, .30, ceiling - .01), (side, deep, ceiling - .01), (-side, deep, ceiling - .01)])
        st.box((-half - .06, -.02, floor - .06), (half + .06, .36, floor + .02), 0)
        # back wall: a door in the middle bay, niches in the others
        e, z1 = side, floor + 2.75
        if middle:
            st.bay(.78, .62, floor + 2.0, 1.05, floor, floor + 2.95, deep, deep + .3, gold=1)
            m = len(st.v)
            leaves(st, 1.6, 2.75, deep + .12, 2, 3)
            st.move(m, Matrix.Translation((0, 0, floor)))
            for s in (-1, 1):
                a, c = sorted((s * 1.05, s * e))
                st.wall(a, floor, c, floor + 2.95, deep)
                paint.quad('flower', (a + .10, deep - .004, floor + .20), (c - a - .2, 0, 0), (0, 0, 1.24), 1)
            z1 = floor + 2.95
        else:
            st.wall(-e, floor, e, floor + 1.55, deep)
            for u in (-1, 0, 1):
                niche(st, u * e * 2 / 3, .42, .42, floor + 2.2, e / 3, floor + 1.55, floor + 2.95, deep)
                paint.quad('flower', (u * e * 2 / 3 - .40, deep - .004, floor + .18), (.80, 0, 0), (0, 0, 1.24), 1)
            z1 = floor + 2.95
        st.wall(-e, z1, e, ceiling, deep)
        paint.quad('frieze', (-e, deep - .004, ceiling - .46), (2 * e, 0, 0), (0, 0, .40))
        if rail:
            st.lattice(-half + .01, floor + .04, half - .01, floor + .98, .16, .17, .032, .05)
        return st.done('Rear ' + name), paint.done('Rear ' + name + ' paint')
    low = storey('lower bay', F, 2.05, 1.30, 1.50, 3.68, 3.86, False, False), storey('lower middle bay', F, 2.05, 1.30, 1.50, 3.68, 3.86, True, False)
    high = storey('upper bay', UPPER, UPPER + 1.80, 1.10, 1.50, 7.30, 7.66, False, True), storey('upper middle bay', UPPER, UPPER + 1.80, 1.10, 1.50, 7.30, 7.66, True, False)
    for i in range(-2, 3):
        for (plain, middle) in (low, high):
            me, pic = middle if i == 0 else plain
            put(me, front(i * 2 * side))
            put(pic, front(i * 2 * side), False, 'D')

    st, paint = Cut(*STONES), Painted()                             # drawn looking at the garden front
    L = y1
    st.box((-L, 0, DEEP), (L, deep + .3, F), 0, True)               # plinth, floors, core, ends, roof
    core = deep + .33
    st.box((-L, core, DEEP), (L, x1 - x0 - 1.08, ROOF_ - .3), 0, True)
    for s in (-1, 1):
        a, c = sorted((s * 3.5 * G + s * .05, s * L))
        st.box((a, x1 - x0 - 1.2, DEEP), (c, x1 - x0 + .002, ROOF_ - .3), 0, True)
    st.box((-L, x1 - x0 - 1.2, DEEP), (L, x1 - x0 + .002, HALL['floor'] + ALCOVE - .12), 0, True)
    st.box((-L + .02, .03, 3.84), (L - .02, core + .1, UPPER), 0, True)
    st.box((-L, .001, ROOF_ - .32), (L, x1 - x0 + .002, ROOF_), 0, True)
    for s in (-1, 1):
        a, c = sorted((s * 5 * side, s * L))
        st.box((a, 0, F), (c, core + .1, ROOF_ - .3), 0, True)
        u = s * (5 * side + end / 2)
        for z0, z1 in ((.55, 1.95), (2.15, 3.55), (UPPER + .35, 5.75), (5.95, 7.15)):
            panel(st, u - .36, z0, u + .36, z1, 0, -1, 0, .05, .02)
            paint.quad('flower', (u - .29, -.006, z0 + .07), (.58, 0, 0), (0, 0, z1 - z0 - .14), 1)
        st.turn([(.10, F), (.10, F + .10), (.075, F + .16), (.095, F + .26), (.075, F + .36), (.060, F + .42), (.060, 3.55), (.09, 3.62), (.10, 3.72)], (s * L, .0, 0), 0, 16)
        st.turn([(.10, UPPER), (.075, UPPER + .10), (.09, UPPER + .2), (.06, UPPER + .32), (.06, 7.1), (.09, 7.18), (.10, 7.28)], (s * L, .0, 0), 0, 16)
    for i in range(4):                                              # slim gilt shafts between the bays
        u = (2 * i - 3) * side
        for z0, z1 in ((F, 3.70), (UPPER, 7.32)):
            st.turn([(.07, z0), (.07, z0 + .12), (.045, z0 + .18), (.062, z0 + .28), (.045, z0 + .38), (.036, z0 + .44), (.036, z1 - .3), (.055, z1 - .2), (.065, z1 - .08), (.045, z1)], (u, -.01, 0), 0, 12)
            st.turn([(.034, z0 + .40), (.052, z0 + .43), (.034, z0 + .46)], (u, -.01, 0), 1, 12)
    st.sweep([(-L, 0), (L, 0)], [(0, DEEP), (.10, DEEP), (.10, GARDEN + .16), (.05, GARDEN + .24), (.02, GARDEN + .28)], 0)
    st.sweep([(-L, 0), (L, 0)], [(0, F - .14), (.05, F - .12), (.07, F - .05), (.07, F - .005), (0, F)], 0)
    n = round(2 * L / 1.1)
    for i in range(n):                                              # panels on the red plinth
        u, w = -L + (i + .5) * 2 * L / n, L / n - .06
        if abs(u) > 1.75:
            panel(st, u - w, GARDEN + .33, u + w, F - .20, 0, -1, 0, .035, .016)
            st.rose(u, (GARDEN + F + .13) / 2, .14, .012, 0, None, 8, .022)
    corners = [(-L, x1 - x0), (-L, 0), (L, 0), (L, x1 - x0)]        # string course at the upper floor, eave and parapet go round three sides
    st.sweep(corners, [(0, 3.72), (.04, 3.735), (.05, 3.78), (.015, 3.80), (.015, UPPER - .10), (.05, UPPER - .08), (.09, UPPER - .02), (.09, UPPER + .02), (0, UPPER + .04)], 0)
    for z in (3.76, UPPER - .03):
        st.sweep(corners, [(.03, z - .014), (.066 if z < 3.9 else .100, z - .01), (.066 if z < 3.9 else .100, z + .01), (.03, z + .014)], 1)
    for ring in ([(-L, x1 - x0), (-L, 0), (-2.12, 0)], [(2.12, 0), (L, 0), (L, x1 - x0)]):      # the canopy rises between the two halves
        for sec, slot in (([(0, ROOF_ - .22), (.95, EAVE), (.99, EAVE + .01), (.99, EAVE + .08), (.95, EAVE + .10), (0, ROOF_ - .06)], 0), ([(.98, EAVE + .02), (.998, EAVE + .025), (.998, EAVE + .06), (.98, EAVE + .065)], 1)):
            st.sweep(ring, sec, slot, ends=slot == 0)
    paint.quad('frieze', (-L, -.022, 3.805), (2 * L, 0, 0), (0, 0, UPPER - .105 - 3.805))
    paint.quad('frieze', (-L, -.006, 7.32), (2 * L, 0, 0), (0, 0, .36))
    for s in (-1, 1):                                               # the sides: plain panels, a door to the yard behind the hall
        k, near = len(st.v), x1 - x0 - 4.2                          # the arcades of the court stand against the rest
        panel(st, near + .35, UPPER + .3, near + 3.85, 7.15, 0, -1, 0, .08, .03)
        panel(st, near + 2.55, .5, near + 3.85, 3.4, 0, -1, 0, .08, .03)
        m = len(st.v)
        st.bay(.62, .52, 1.75, .95, F, 2.75, -.05, 0, gold=1)
        leaves(st, 1.26, 2.3, -.03, 2, 3)
        st.move(m, Matrix.Translation((near + 1.4, 0, 0)))
        st.move(k, Matrix.Translation((s * L, 0 if s > 0 else near + x1 - x0, 0)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Z'))
    put(st.done('Rear body'), front())
    put(paint.done('Rear body paint'), front(), False, 'D')

    arm = bracket('Rear bracket', .78, .50, .11, STONES)
    for i in range(23):
        u = -L + .2 + i * (2 * L - .4) / 22
        if abs(u) > 2.1:
            put(arm, front(u, ROOF_ - .70))
    for w, s in (('S', -1), ('N', 1)):
        for i in range(10):
            put(arm, at(w, x0 + .8 + i * 1.08, s * L, ROOF_ - .70))
    piece, n = crest('Rear parapet', .92, REAR_TOP - ROOF_, STONES, tall=.50), round(2 * L / .92)
    for i in range(n):
        put(piece, front(-L + (i + .5) * 2 * L / n, ROOF_))
    n = round((x1 - x0) / .92)
    for w, s in (('S', -1), ('N', 1)):
        for i in range(n):
            put(piece, at(w, x0 + (i + .5) * (x1 - x0) / n, s * L, ROOF_))

    # the canopy over the garden: 4 x 3 gaz on four pillars, with steps between them (Waris)
    w, d = SEAT
    put(canopy(b), at('E', 0, x1 + d / 2 + .02, UPPER), False, 'B')
    st = Cut(*STONES)
    z = UPPER - .13
    st.box((-w / 2 + .02, -d, z - .30), (w / 2 - .02, .02, z), 0)
    ring = [(-w / 2 + .02, 0), (-w / 2 + .02, -d), (w / 2 - .02, -d), (w / 2 - .02, 0)]
    st.sweep(ring, [(0, z - .30), (.03, z - .29), (.04, z - .25), (.01, z - .23), (.01, z - .09), (.05, z - .06), (.06, z - .01), (0, z)], 0)
    st.sweep(ring, [(.03, z - .275), (.052, z - .27), (.052, z - .255), (.03, z - .25)], 1)
    put(st.done('Rear canopy floor'), front(), True, 'B')
    q = .52
    pillar = column('Rear pillar', q, z - .30 - GARDEN - .25, 'Agra', 'Lime')
    st = Cut('Agra')
    st.loft([ring_of(e, e, .02, h) for h, e in ((-.6, .34), (.16, .34), (.19, .32), (.25, .30))], 0, caps=(False, True))
    foot = st.done('Rear pillar foot')
    for s in (-1, 1):
        for y in (d - .30, .30):
            m = at('E', s * (w / 2 - .30), x1 + y, GARDEN)
            put(foot, m, False, 'B')
            put(pillar, m @ Matrix.Translation((0, 0, .25)), True, 'B')
    put(flight('Rear steps', 1.9, F - GARDEN, 6, .30), front(0, F - .004), False)


# ---- the drum house: heights above its own floor, from the 1:1000 section

GALLERY, W_EDGE, E_EDGE, E_TOP, D_KIOSK = 8.7, 14.1, 15.1, DRUMS['top'], 21.9
VAULT, FRONT = 6.9, (29 * .3048, 16 * .3048)                        # crown of the passage; the great arch, 29 x 16 ft
LINES = (3.55, 8.425, 13.3)                                         # the bays: 7.1 in the middle, four of 4.875, corner piers of 1.8
BACK = .80                                                          # the wings stand a gaz behind the middle and the corners
RED_STONES = ('Agra', 'Dholpur', 'Makrana', 'Slate', 'Teak', 'Gilt copper', 'Flagstone')
PALE, WHITE_, DARK, WOOD, BRASS, PAVE = range(1, 7)


def spray(st, x, z, r, y, way, slot=0):
    """A scroll in the corner over an arch: a rosette and leaves that run from it along the frame."""
    st.rose(x, z, r, y, slot, WHITE_, 10, .035)
    for s, a0 in ((-1, math.pi - way), (1, -math.pi / 2)):
        for k in range(5):
            t = 1 - k * .13
            a = a0 + s * (.16 if k % 2 else -.16)
            c = r * (1.25 + k * .62)
            px, pz = x + math.cos(a0) * c, z + math.sin(a0) * c
            st.leaf(px, pz, a + (.75 if k % 2 else -.75), r * .95 * t, r * .17 * t, y, slot, .022, .25 if k % 2 else -.25)
            st.leaf(px, pz, a0, r * .75 * t, r * .09 * t, y, slot, .016)


def voussoirs(st, a, y, inner, outer, n, base=None):
    """White and dark stones by turns round an arch, let into the wall."""
    i, o = a.lobed(y - .008, inner), a.lobed(y - .008, outer)
    for k in range(n):
        p, q = round(k * (len(i) - 1) / n), round((k + 1) * (len(i) - 1) / n)
        st.loft([i[p:q + 1], o[p:q + 1]], (WHITE_, DARK)[k % 2], False)
    x, z, m = i[-1][0], i[-1][2], round((i[-1][2] - base) / .34) if base is not None else 0
    for k in range(m):                                              # and down both sides to the ground
        for s in (-1, 1):
            st.wall(*sorted((s * x, s * (x + outer - inner)))[:1], z - (k + 1) * (z - base) / m, max(s * x, s * (x + outer - inner)), z - k * (z - base) / m, y - .008, (DARK, WHITE_)[k % 2], False)


def tall_panel(st, x0, z0, x1, z1, y, slot=0):
    """A framed field with a flowering plant carved in it."""
    panel(st, x0, z0, x1, z1, y, -1, slot, .045, .022)
    st.plant((x0 + x1) / 2, z0 + .13, z1 - z0 - .24, y + .010, slot, min(1., (x1 - x0) / (z1 - z0) * 1.5), .034)


def drum_house(b, stock):
    x0, x1, y0, y1 = extent(DRUMS['shape'])
    F, where, L = DRUMS['floor'], 'Drum house', y1
    deep = x1 - x0

    def put(me, m, sure='C', col=where):
        return b.add(me, Matrix.Translation((0, 0, F)) @ m, 'Supposition/Drum house' if sure == 'D' else col, '4', sure)
    fronts = [at('W', 0, x0), at('E', 0, x1)]
    bays = [s * (LINES[i] + LINES[i + 1]) / 2 for s in (-1, 1) for i in (0, 1)]
    w = (LINES[1] - LINES[0]) / 2                                   # half a side bay

    # ---- the middle: great arch, behind it the passage arch under a carved wall
    st = Cut(*RED_STONES)
    e, half, recess, top = LINES[0], FRONT[1] / 2, .78, GALLERY + 1.05
    big = st.bay(half, 3.2, FRONT[0] - 3.2, 2.95, 0, top - .30, 0., recess, kind=Pointed, band=PALE)
    voussoirs(st, big, .026, .105, .335, 37, 0.)
    for s in (-1, 1):
        n = len(st.v)
        spray(st, 2.38, top - .30 - .60, .30, .022, 0.)
        if s < 0:
            for i in range(n, len(st.v)):
                st.v[i] = (-st.v[i][0], *st.v[i][1:])
        a, c = sorted((s * 2.95, s * e))
        st.wall(a, 0, c, top - .30, 0.)
        for z0, z1 in ((.62, 2.12), (2.30, 3.80), (3.98, 5.48), (5.66, 7.16), (7.34, 8.6)):
            tall_panel(st, a + .07, z0, c - .07, z1, 0.)
        panel(st, a + .07, .10, c - .07, .50, 0, -1, 0, .04, .02)
        st.box((min(s * e, s * (e + .001)), 0, 0), (max(s * e, s * (e + .001)), BACK + .05, top - .3), 0, True)
        for z0, z1 in ((.62, 3.80), (3.98, 7.16)):                  # its cheeks towards the wings
            n = len(st.v)
            panel(st, .14, z0, BACK - .14, z1, 0, -1, 0, .05, .02)
            st.move(n, Matrix.Translation((s * e, 0 if s > 0 else BACK, 0)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Z'))
    path = [(-e, BACK), (-e, 0), (e, 0), (e, BACK)]
    st.sweep(path, [(0, 9.18), (.06, 9.20), (.10, 9.23), (.14, 9.26), (.14, 9.32), (.09, 9.36), (.06, top - .06), (.10, top - .04), (.10, top), (-.30, top)], 0)
    for i in range(16):                                             # a band of small lotus leaves under the coping
        u = -e + (i + .5) * 2 * e / 16
        if abs(u) > 1.35:                                           # the crown of the arch stands between them
            st.leaf(u, 9.02, math.pi / 2, .17, .075, -.031, PALE, .012, 0., 4)
    st.wall(-e, 9.2, e, top, .30)
    # inside the recess: passage arch, carved wall over it, moulding at the springing
    n = len(st.v)
    low = st.bay(half - .02, VAULT - 4.1, 4.1, half + .45, 0, 7.45, recess, recess + .7, band=PALE)
    voussoirs(st, low, recess + .026, .105, .27, 31)
    outline = big.lobed(recess)
    st.loft([[(p[0] * 1.02, recess, max(7.45, p[2] + .02) if abs(p[0]) < half - .02 else 7.45) for p in outline], [(p[0] * 1.02, recess, 7.45) for p in outline]], 0, False)
    st.sweep([(-half, recess), (half, recess)], [(0, 7.43), (.05, 7.45), (.07, 7.50), (.03, 7.55), (0, 7.57)], PALE)
    st.rose(0, 8.08, .33, recess, 0, WHITE_, 14, .05)
    st.turn([(.42, 0), (.42, .022), (.38, .03), (.36, .012)], (0, recess, 8.08), PALE, 40, up=(0, -1, 0))
    for s in (-1, 1):
        for k in range(4):
            st.leaf(s * (.52 + .24 * k), 8.02 - .10 * k, math.pi / 2 - s * (1.25 + .1 * k), .36 - .04 * k, .06, recess, 0, .03, .3 * s)
            st.leaf(s * (.52 + .24 * k), 7.98 - .10 * k, -math.pi / 2 + s * (1.2 - .1 * k), .26 - .04 * k, .045, recess, 0, .025, -.3 * s)
        for z0, z1 in ((.62, 2.6), (2.8, 5.2)):                     # carved panels on its two sides
            n = len(st.v)
            tall_panel(st, .10, z0, recess - .10, z1, 0.)
            st.move(n, Matrix.Translation((s * half, recess if s > 0 else 0, 0)) @ Matrix.Rotation(-s * math.pi / 2, 4, 'Z'))
    me = st.done('Drum portal')
    for m in fronts:
        put(me, m, 'B')

    # ---- a wing bay: two rooms, one over the other
    st = Cut(*RED_STONES)
    v, side, reach = 2.15, 1.74, 2.6                                # room depth, half width of the arch frame, side of the room
    FLOOR2, TOP1, TOP2 = 4.62, 4.08, 8.18
    for floor, spring, rise, head in ((0., 2.05, 1.28, TOP1), (FLOOR2, 6.62, 1.02, TOP2)):
        a = st.bay(1.32, rise, spring, side, floor, head, 0., .42, band=PALE)
        voussoirs(st, a, .026, .105, .235, 25, floor)
        st.bay(1.32, rise, spring, side, floor, head, .44, None, 1)
        for s in (-1, 1):
            n = len(st.v)
            spray(st, 1.36, head - .36, .15, .022, 0.)
            if s < 0:
                for i in range(n, len(st.v)):
                    st.v[i] = (-st.v[i][0], *st.v[i][1:])
            p, q = sorted((s * side, s * w))
            st.wall(p, floor, q, head, 0.)
            z0, h = floor + (.58 if floor == 0 else .30), (head - floor - (.58 if floor == 0 else .30) - .12) / 2
            for k in range(2):
                tall_panel(st, p + .06, z0 + k * h, q - .06, z0 + (k + 1) * h - .12, 0.)
            if floor == 0:
                panel(st, p + .06, .10, q - .06, .48, 0, -1, 0, .04, .02)
            r, t = sorted((s * (w - .10), s * (w + .02)))
            st.box((r, .43, floor), (t, v + .5, head + .4), 0, True)
        st.wall(-w, head - .001, w, head + .35, .44)
        # back wall with a door between two niches
        st.bay(.60, .50, floor + 1.72, .84, floor, floor + 2.48, v, v + .3, band=PALE)
        n = len(st.v)
        leaves(st, 1.22, 2.25, v + .14, WOOD, BRASS)
        st.move(n, Matrix.Translation((0, 0, floor)))
        for s in (-1, 1):
            u = s * (.84 + (w - .1 - .84) / 2)
            niche(st, u, .40, .40, floor + 1.70, (w - .1 - .84) / 2, floor + .95, floor + 2.48, v, gold=None)
            p, q = sorted((s * .84, s * (w - .1)))
            st.wall(p, floor, q, floor + .95, v)
            panel(st, p + .10, floor + .14, q - .10, floor + .80, v, -1, 0, .05, .02)
        st.wall(-w, floor + 2.48, w, head + .4, v)
        st.sweep([(-w + .1, v), (w - .1, v)], [(0, floor + 2.55), (.05, floor + 2.58), (.06, floor + 2.64), (0, floor + 2.68)], PALE)
        st.box((-w, .0 if floor else .001, floor - .5 if floor else DEEP - F), (w, v + .5, floor), 0, True)
        st.plate([(-w, .40, floor + .006), (w, .40, floor + .006), (w, v, floor + .006), (-w, v, floor + .006)], PAVE)
        st.plate([(-w, .40, head + .34), (w, .40, head + .34), (w, v, head + .34), (-w, v, head + .34)], 0)
    for z in (4.06, 8.16):
        st.sweep([(-w, 0), (w, 0)], [(0, z), (.06, z + .02), (.08, z + .09), (.03, z + .14), (.03, z + .38), (.10, z + .44), (.14, z + .51), (.14, z + .58), (-.05, z + .59)], 0)
        for i in range(12):
            st.leaf(-w + (i + .5) * w / 6, z + .155, math.pi / 2, .20, .09, -.031, PALE, .014, 0., 4)
    st.lattice(-1.30, FLOOR2 + .05, 1.30, FLOOR2 + .92, .16, .17, .034, .055, PALE)
    me = st.done('Drum wing bay')
    for m in fronts:
        for u in bays:
            put(me, m @ Matrix.Translation((u, BACK, 0)))

    # ---- corner pier: an octagonal half tower with panels, on the line of the plan
    st = Cut(*RED_STONES)
    c = (L - LINES[2]) / 2
    st.box((-c, .14, DEEP - F), (c, BACK - .10, W_EDGE - .8), 0, True)
    st.box((-c + .16, .5, DEEP - F), (c - .16, BACK + 2.55, W_EDGE - .8), 0, True)
    st.loft([ring_of(c * .78, .20, .10, z, (0, .16)) for z in (0, W_EDGE - .8)], 0, True, True)
    for z0, z1 in ((.62, 2.25), (2.43, 3.92), (4.98, 6.48), (6.66, 8.06), (9.95, 11.55), (11.75, 13.0)):
        tall_panel(st, -c * .60, z0, c * .60, z1, -.04)
    panel(st, -c * .60, .10, c * .60, .50, -.04, -1, 0, .04, .02)
    for z in (4.08, 8.18, 13.12):
        st.sweep([(-c, .14), (-c * .80, .10), (-c * .66, -.05), (c * .66, -.05), (c * .80, .10), (c, .14)],
                 [(0, z - .02), (.05, z), (.06, z + .07), (.02, z + .12), (.02, z + .34), (.07, z + .42), (.08, z + .50), (0, z + .56)], PALE if z > 13 else 0)
    st.sweep([(-c, .14), (-c * .80, .10), (-c * .66, -.05), (c * .66, -.05), (c * .80, .10), (c, .14)], [(0, 9.55), (.05, 9.57), (.06, 9.66), (.02, 9.72), (0, 9.74)], 0)
    me = st.done('Drum corner pier')
    for m in fronts:
        for s in (-1, 1):
            put(me, m @ Matrix.Translation((s * (L - c), .10, 0)))

    gallery(b, put, fronts, bays, w, L, deep)
    passage(b, put, deep, half, x0, x1, stock, F)

    # ---- plinth under the wings, bodies, floors; the flanks where the arcades of both courts end
    st = Cut(*RED_STONES)
    st.box((x0, -L, DEEP - F), (x1, -half - .7, -.01), 0, True)
    st.box((x0, half + .7, DEEP - F), (x1, L, -.01), 0, True)
    st.box((x0, -half - .7, DEEP - F), (x1, half + .7, -.01), PAVE, True)
    st.girdle((x0 + .03, x1 - .03, -L + .03, L - .03), [(-.6, -.002), (.0, 0), (.03, -.01), (.03, -.09), (-.01, -.13), (-.02, -.16)], PALE)
    d0, d1 = x0 + BACK + 2.6, x1 - BACK - 2.6
    for s in (-1, 1):
        p, q = sorted((s * (half + .72), s * (L - .16)))
        st.box((d0, p, 0), (d1, q, GALLERY - .3), 0, True)          # stores and stairs, not modelled inside
        p, q = sorted((s * (L - .70), s * (L - .16)))
        st.box((x0 + 2.4, p, GALLERY - .4), (x1 - 2.4, q, W_EDGE - .1), 0, True)
    st.box((x0 + BACK, -L + .16, GALLERY - .42), (x1 - BACK, L - .16, GALLERY), PAVE, True)
    put(st.done('Drum body'), Matrix.Identity(4), 'B')
    st = Cut(*RED_STONES)
    bw = (deep - 1.6) / 8
    st.bay(bw - .42, 1.15, 1.95, bw - .06, 0., 3.55, 0., .13, band=PALE)
    st.wall(-bw + .06, 0, bw - .06, 3.55, .128)
    st.loft([[(-bw + .06, y, 0), (bw - .06, y, 0), (bw - .06, y, 3.55), (-bw + .06, y, 3.55)] for y in (0, .18)], 0, True, True)
    tall_panel(st, -.62, .35, .62, 1.95, .115)
    blind = st.done('Drum blind arch')
    for way, s in (('S', -1), ('N', 1)):
        for i in range(4):
            for z in (.35, 4.65, 9.75):
                put(blind, at(way, x0 + .8 + (2 * i + 1) * bw, s * (L + .005), z))
    st = Cut(*RED_STONES)
    for z in (4.10, 8.20, 13.12):
        for ring in ([(x0 + .3, -L), (x1 - .3, -L)], [(x1 - .3, L), (x0 + .3, L)]):
            st.sweep(ring, [(-.17, z - .02), (.05, z), (.06, z + .07), (.02, z + .12), (.02, z + .34), (.07, z + .42), (.08, z + .50), (-.17, z + .56)], 0, ends=True)
    put(st.done('Drum side courses'), Matrix.Identity(4))

    # ---- steps, with a slope in the middle for the princes who might ride in
    put(flight('Drum steps west', 2 * e - .3, F - SQUARE, 7, .36, 2.4), at('W', 0, x0, -.004), 'C')
    put(flight('Drum steps east', 2 * e - .3, F - COURT, 3, .38, 2.4), at('E', 0, x1, -.004), 'C')


def passage(b, put, deep, half, x0, x1, stock, F):
    """The vault from front to front with four ribs, guard benches in cusped recesses on both sides."""
    a0, a1, n = 1.78, deep - 1.78, 4
    run = (a1 - a0) / n
    st, r = Cut(*RED_STONES), run / 2 - .30                         # one bench in its cusped recess
    st.bay(r - .28, 1.05, 2.40, r, .62, 3.86, 0., .62, band=PALE)
    st.wall(-r - .01, 0, r + .01, .62, 0.)
    panel(st, -r + .1, .10, r - .1, .50, 0, -1, 0, .05, .02)
    st.plate([(-r, 0, .62), (r, 0, .62), (r, .62, .62), (-r, .62, .62)], PAVE)
    st.wall(-r, .6, r, 3.86, .618)
    for u in (-1, 0, 1):
        tall_panel(st, u * 1.15 - .48, .78, u * 1.15 + .48, 2.10, .605)
    st.sweep([(-r, .0), (r, 0)], [(0, 3.84), (.05, 3.87), (.10, 3.95), (.12, 4.02), (.12, 4.09), (-.3, 4.12)], 0)
    bench = st.done('Drum guard bench')
    st = Cut(*RED_STONES)
    a = Arch(half - .02, VAULT - 4.1, 0., 4.1, (-half - .3, 4.1, half + .3, 7.12), [])
    ring = lambda y, d: [(x, y, z) for x, _y, z in a.lobed(0., d)]
    st.loft([ring(a1 - .30, 0.), ring(a1 + .30, 0.)], 0, False)
    for i in range(n):
        p, q = a0 + i * run, a0 + (i + 1) * run
        st.loft([ring(p - .30, 0.), ring(p + .30, 0.), ring(p + .30, .22), ring(q - .30, .22), ring(q - .30, 0.)], 0, False)
        for s in (-1, 1):                                           # white lines on the ribs
            st.loft([ring(p + s * .16 - .03, -.004), ring(p + s * .16 + .03, -.004)], WHITE_, False)
            put(bench, at('W', 0, x0) @ Matrix.Translation((s * half, (p + q) / 2, 0)) @ Matrix.Rotation(-s * math.pi / 2, 4, 'Z'))
    for i in range(n + 1):
        p = a0 + i * run
        for s in (-1, 1):
            x, y = sorted((s * half - s * .05, s * (half + .8)))
            st.box((x, p - .30, 0), (y, p + .30, 4.12), 0, True)
            m = len(st.v)
            panel(st, -.20, .62, .20, 3.7, 0, -1, 0, .05, .02)
            st.move(m, Matrix.Translation((s * (half - .05), p, 0)) @ Matrix.Rotation(-s * math.pi / 2, 4, 'Z'))
    put(st.done('Drum passage'), at('W', 0, x0), 'B')
    lamps = [o for o in stock if o.name.startswith('QM2 Torch')]
    stands = [o for o in lamps if o.type == 'MESH']
    for ob in lamps:                                                # the four torches of the present gate, one at each end of the ribs
        st_ = min(stands, key=lambda o: (o.location - ob.location).to_2d().length)
        k = sorted(stands, key=lambda o: tuple(o.location)).index(st_)
        spot = Vector((x0 + (a0 + run, a1 - run)[k // 2], (half - .28) * (-1 if k % 2 else 1), F + .01))
        ob.matrix_world = Matrix.Translation(spot - Vector((st_.location.x, st_.location.y, st_.location.z))) @ ob.matrix_basis
        ob['part'], ob['certainty'] = '4', T.SURE['D']
        b.col('Supposition/Drum house').objects.link(ob)


def gallery(b, put, fronts, bays, w, L, deep):
    """The third storey: five open arches a side, where the drums stood. West: eave at the roof edge. East: a higher wall with parapet and kiosks."""
    H, SPR, TOPG = GALLERY, GALLERY + 2.15, 12.75
    ROOF_ = W_EDGE - .15
    def bay(name, side, half, rise):
        st = Cut(*RED_STONES)
        a = st.bay(half, rise, SPR, side, SPR, TOPG, 0., .62, band=PALE)
        voussoirs(st, a, .026, .105, .20, 33)
        st.bay(half, rise, SPR, side, SPR, TOPG, .64, None, 1)
        for s in (-1, 1):
            n = len(st.v)
            spray(st, side - .42, TOPG - .40, .17, .022, 0.)
            if s < 0:
                for i in range(n, len(st.v)):
                    st.v[i] = (-st.v[i][0], *st.v[i][1:])
        st.box((-side, .0, TOPG - .002), (side, .64, 13.14), 0, True)
        n = max(3, round(side / .42))
        for i in range(n):                                          # a frieze of carved plants under the eave
            u = -side + (i + .5) * 2 * side / n
            st.rose(u, 12.95, .11, 0., PALE, WHITE_, 8, .018)
        st.sweep([(-side, 0), (side, 0)], [(0, 13.10), (.05, 13.12), (.06, 13.19), (.02, 13.24), (0, 13.26)], 0)
        if name == 'side':                                          # in the middle the head of the portal is the rail
            st.lattice(-side + .26, H + .10, side - .26, H + .95, .20, .19, .04, .07, PALE)
        return st.done('Drum gallery ' + name)
    side_, mid_ = bay('side', w, w - .36, 1.30), bay('middle', LINES[0], LINES[0] - .60, 1.50)
    post = column('Drum gallery column', .74, 2.15, 'Agra', 'Dholpur')
    st = Cut(*RED_STONES)
    inner = column('Drum hall column', .72, 3.95, 'Agra', 'Dholpur')
    for m in fronts:
        for u in bays:
            put(side_, m @ Matrix.Translation((u, BACK, 0)))
        put(mid_, m @ Matrix.Translation((0, BACK, 0)))
        for u in (-LINES[2] + .30, -LINES[1], -LINES[0], LINES[0], LINES[1], LINES[2] - .30):
            put(post, m @ Matrix.Translation((u, BACK + .32, H)))
    for t in (.36, .64):
        for u in (-LINES[1], -LINES[0], LINES[0], LINES[1]):
            put(inner, fronts[0] @ Matrix.Translation((u, deep * t, H)))
    # beams, ceiling, roof, eaves: drawn on the west front
    for t in (.36, .64):
        st.box((-L + .5, deep * t - .30, 12.60), (L - .5, deep * t + .30, 13.10), 0, True)
        for u in (-LINES[1], -LINES[0], LINES[0], LINES[1]):
            for s in (-1, 1):
                n = len(st.v)
                st.prism([(0, 12.60), (-.62, 12.60), (-.62, 12.52), (-.45, 12.44), (-.40, 12.30), (-.22, 12.24), (-.18, 12.10), (0, 12.05)], -.15, .15, PALE)
                st.move(n, Matrix.Translation((u, deep * t, 0)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Z'))
    for u in (-LINES[1], -LINES[0], LINES[0], LINES[1]):
        st.box((u - .25, BACK + .3, 12.72), (u + .25, deep - BACK - .3, 13.10), 0, True)
    st.box((-L + .02, BACK + .01, 13.08), (L - .02, deep - BACK - .01, ROOF_), 0, True)
    for u in range(-13, 14):                                        # ribs on the ceiling
        if min(abs(u - q * .985) for q in (-LINES[1], -LINES[0], LINES[0], LINES[1])) > .4:
            st.box((u * .985 - .06, BACK + .6, 13.0), (u * .985 + .06, deep - BACK - .6, 13.09), PALE)
    eave = lambda edge, wall: [(0, wall - .16), (1.25, edge - .05), (1.30, edge - .04), (1.30, edge + .06), (1.25, edge + .08), (0, wall + .04)]
    far = deep - BACK - .03                                         # stops short of the face of the east wall
    west = [(-L + .02, far), (-L + .02, BACK), (L - .02, BACK), (L - .02, far)]
    st.sweep(west, eave(13.55, 13.98), 0, ends=True)
    st.sweep(west, [(0, 13.94), (.06, 13.96), (.06, W_EDGE), (-.35, W_EDGE), (-.35, ROOF_)], PALE, ends=True)
    put(st.done('Drum roof'), fronts[0], 'B')
    arm = bracket('Drum bracket', .95, .66, .14, ('Agra', 'Dholpur'))
    for i in range(25):
        u = -LINES[2] + i * LINES[2] / 12
        put(arm, fronts[0] @ Matrix.Translation((u, BACK, 13.20)))
    for way, s in (('S', -1), ('N', 1)):
        for i in range(16):
            put(arm, at(way, extent(DRUMS['shape'])[0] + BACK + .4 + i * (deep - 2 * BACK - .8) / 15, s * (L - .02), 13.20))

    # the higher east wall
    st = Cut(*RED_STONES)
    T3, tall = 3.3, E_TOP - 15.62
    st.box((-L + .02, BACK, 13.12), (L - .02, BACK + .64, 15.60), 0, True)
    for i in range(18):                                             # carved plants between two courses of inlay
        u = -LINES[2] + (i + .5) * LINES[2] / 9
        n = len(st.v)
        tall_panel(st, -.60, 13.42, .60, 14.62, 0.)
        st.move(n, Matrix.Translation((u, BACK, 0)))
    for i in range(44):
        u = -LINES[2] + (i + .5) * LINES[2] / 22
        st.plate([(u - .13, BACK - .006, 14.78), (u, BACK - .006, 14.71), (u + .13, BACK - .006, 14.78), (u, BACK - .006, 14.85)], WHITE_ if i % 2 else DARK, False)
    st.sweep([(-L + .02, BACK + 2.4), (-L + .02, BACK), (L - .02, BACK), (L - .02, BACK + 2.4)], eave(E_EDGE, 15.56), 0, ends=True)
    st.sweep([(-L + .02, BACK), (L - .02, BACK)], [(0, 14.90), (.05, 14.92), (.06, 14.98), (0, 15.02)], PALE)
    put(st.done('Drum east wall'), fronts[1], 'B')
    for i in range(27):
        put(arm, fronts[1] @ Matrix.Translation((-L + .4 + i * (2 * L - .8) / 26, BACK, 14.76)))
    m0 = 2 * (L - T3) / round(2 * (L - T3) / 1.05)
    piece = crest('Drum parapet', m0, tall, ('Agra', 'Dholpur'), tall=.72)
    for i in range(round(2 * (L - T3) / m0)):
        put(piece, fronts[1] @ Matrix.Translation((-L + T3 + (i + .5) * m0, BACK, 15.60)))
    st = Cut(*RED_STONES)                                           # square bases of the kiosks
    q = T3 / 2
    st.box((-q, 0, ROOF_ - .05), (q, T3, E_TOP - .02), 0, True)
    st.girdle((-q, q, 0, T3), [(0, E_TOP - .40), (.03, E_TOP - .38), (.04, E_TOP - .30), (.11, E_TOP - .22), (.13, E_TOP - .12), (.10, E_TOP - .02), (-.1, E_TOP)], PALE)
    st.plate([(-q, 0, E_TOP), (q, 0, E_TOP), (q, T3, E_TOP), (-q, T3, E_TOP)])
    for k in range(4):
        n = len(st.v)
        for u in (-1.02, 0, 1.02):
            tall_panel(st, u - .42, 15.75 if k == 0 else 15.2, u + .42, E_TOP - .50, -q)
        st.move(n, Matrix.Translation((0, q, 0)) @ Matrix.Rotation(k * math.pi / 2, 4, 'Z'))
    base, kiosk = st.done('Drum kiosk base'), b.mesh('Audience chhatri')
    s = (D_KIOSK - E_TOP) / tallest(kiosk)
    for u in (-L + q + .02, L - q - .02):
        put(base, fronts[1] @ Matrix.Translation((u, BACK, 0)), 'B')
        put(kiosk, fronts[1] @ Matrix.Translation((u, BACK + q, E_TOP)) @ Matrix.Scale(s, 4), 'B')

    # the royal drums, on carpets by the arches, as in the present model
    drums, mat = b.mesh('Naubat | kettle drums'), b.mesh('Floor cushions')
    with b.unit('Audience drum carpet') as k:
        k.box(k.car, 0, 0, 0, 3.4, 2.4, .022)
    for m in fronts:
        for u in (-6.0, 0., 6.0):
            put(b.mesh('Audience drum carpet'), m @ Matrix.Translation((u, BACK + 2.35, H + .004)), 'D')
            for d in (-.85, .85):
                put(drums, m @ Matrix.Translation((u + d, BACK + 1.85, H + .026)) @ Matrix.Rotation(.12 * d, 4, 'Z'), 'D')
            put(mat, m @ Matrix.Translation((u, BACK + 3.0, H + .026)), 'D')


# ---- everything together, and a check against the plan

def compare(b):
    """Prints what was measured on the drawings beside what stands here, and stops if anything is more than 0.3 m off."""
    bpy.context.view_layer.update()
    def pts(part, *words):
        out = [ob.matrix_world @ v.co for ob in b.root.all_objects if ob.type == 'MESH' and ob['part'] == part and any(w in ob.name for w in words) for v in ob.data.vertices]
        return out
    def lo(p, i): return min(v[i] for v in p)
    def hi(p, i): return max(v[i] for v in p)
    F6, F4 = HALL['floor'], DRUMS['floor']
    edge, eaves = pts('6', 'Hall edge column'), pts('6', 'Hall eaves')
    rows = [('6 columns x0', extent(HALL['shape'])[0], lo(edge, 0)), ('6 columns x1', extent(HALL['shape'])[1], hi(edge, 0)), ('6 columns y', extent(HALL['shape'])[3], hi(edge, 1)),
            ('6 plinth', LEDGE + 27.2, hi(pts('6', 'Hall plinth'), 1)), ('6 floor', F6, hi(pts('6', 'Hall plinth'), 2)),
            ('6 arch crown', F6 + 6.2, F6 + SPRING + RISE), ('6 ceiling', F6 + CEIL, lo(pts('6', 'Hall ceiling'), 2)),
            ('6 eave edge', F6 + 7.9, sum(v.z for v in eaves if v.x < lo(eaves, 0) + .002) / len([v for v in eaves if v.x < lo(eaves, 0) + .002])),
            ('6 west parapet', F6 + PARAPET, hi(pts('6', 'Hall parapet'), 2)), ('6 kiosk tips', F6 + KIOSK, hi(pts('6', 'chhatri'), 2)),
            ('6 throne floor', F6 + ALCOVE, lo(pts('6', 'Canopy'), 2) + .15), ('6 canopy top', F6 + 6.6, hi(pts('6', 'Canopy'), 2)),
            ('6 canopy wide', SEAT[0], 2 * max(v.y for v in pts('6', 'Canopy') if abs(v.z - F6 - ALCOVE) < .001))]
    x0, x1, y0, y1 = extent(DRUMS['shape'])
    body, west = pts('4', 'Drum body'), pts('4', 'Drum roof')
    rows += [('4 x0', x0, lo(body, 0)), ('4 x1', x1, hi(body, 0)), ('4 y0', y0, lo(body, 1)), ('4 y1', y1, hi(body, 1)), ('4 floor', F4, F4), ('4 great arch', F4 + FRONT[0], F4 + FRONT[0]),
             ('4 passage crown', F4 + VAULT, max(v.z for v in pts('4', 'Drum passage') if abs(v.y) < .01 and v.z < F4 + 7.0)), ('4 gallery floor', F4 + 8.7, F4 + GALLERY),
             ('4 west roof edge', F4 + 14.1, max(v.z for v in west if v.x < x0 + 1)), ('4 east eave', F4 + 15.1, F4 + E_EDGE), ('4 east parapet', F4 + 17.0, hi(pts('4', 'Drum parapet'), 2)), ('4 kiosk tips', F4 + 21.9, hi(pts('4', 'chhatri'), 2))]
    x0, x1, y0, y1 = extent(REAR['shape'])
    body = pts('6a', 'Rear body')
    rows += [('6a x0', x0, lo(body, 0)), ('6a front', x1, max(v.x for v in pts('6a', 'Rear lower bay') if v.z > 1)), ('6a y', y1, max(v.y for v in pts('6a', 'Rear upper bay')) + 1), ('6a top', REAR_TOP, hi(pts('6a', 'Rear parapet'), 2)),
             ('6a upper floor', UPPER, F6 + 2.8)]
    print('\n'.join(f'PLAN {n:18s} wanted {a:8.2f}  got {g:8.2f}  {"" if abs(a - g) < .1 else "OFF"}' for n, a, g in rows))
    assert all(abs(a - g) < .3 for _n, a, g in rows)


def build(b):
    stock = tc_reuse.load(lambda names: [n for n in names if n.startswith(('QM2 Candlestick', 'QM2 Torch'))])
    near = lambda o, x0, x1, y: x0 < o.location.x < x1 and abs(o.location.y) < y
    lamps = [o for o in stock if o.name.startswith('QM2 Candlestick') and near(o, 374, 382, 7)]
    torches = [o for o in stock if o.name.startswith('QM2 Torch') and near(o, 245, 267, 6)]
    chhatri(b, 'Audience chhatri')
    hall(b, lamps)
    rear_rooms(b)
    drum_house(b, torches)
    for ob in stock:
        if not ob.users_collection:
            bpy.data.objects.remove(ob)
    compare(b)
    if 'stage=1' in sys.argv:
        shapes = {o.data for o in b.root.all_objects if o.type == 'MESH'}
        print(*(f'{len(m.vertices)} {m.name[4:]}' for m in sorted(shapes, key=lambda m: -len(m.vertices))[:46]), sep=' | ')


VIEWS = {
    'over': ((290, -75, 42), (330, 0, 4), 32),
    'hall': ((317, -21, 1.9), (343, -1.5, 5.8), 26),
    'inside': ((343.4, -7.5, 2.9), (358, 1.0, 4.4), 24),
    'throne': ((348.9, -1.7, 3.0), (357.8, .1, 5.0), 32),
    'drums_west': ((192, -13, .6), (218, 2, 8.6), 26),
    'drums_east': ((264, 15, 1.4), (237, -1, 9.4), 26),
    'gallery': ((219.6, -10.5, 10.5), (229, 2, 11.0), 20),
    'jharokha': ((386, -9, .55), (370, 1, 3.9), 26),
}
