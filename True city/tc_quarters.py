"""tc_quarters.py : the quarters nobody described closely, parts 29 to 34 and the zones Z1 to Z5.

What the sources give, and what is built on it:
  29-32  outlines on the Jaipur plan and the plan of the 1840s (likely, C). Bernier (1663): every apartment has its water, gardens, shade,
         terraces to sleep on and deep rooms against the heat. So: halls on low plinths with grilles to rooms below, tanks, roof kiosks.
  Z2     women's quarter. Fergusson counts 13 or 14 courts, three of them large, between the river gardens and the south street. The old plans
         show a closed passage with an eight-sided lobby at its north edge. The houses themselves are invented here.
  Z1     workshops. Bernier saw large halls for embroiderers, goldsmiths, painters, lacquer workers, joiners, turners, tailors, shoemakers and
         weavers of silk, brocade and fine muslin. A lane led there from the open octagon of the bazaar. The yards are invented.
  Z3     open ground on the Jaipur plan. Bernier has guard tents and offices in tents: a camp, a parade ground, an orchard and its well.
  Z4     stables by tradition: elephant hall, litter court, hay and carts.
  Z5     the vineyard Angur Bagh, 170 x 130 gaz in Waris.

Everything stands under 'Supposition/<quarter>', so each quarter can be switched off. Whole gaz throughout (G = 0.812 m). No people, no animals.

How it is made: shared shapes (arcade bays in four families, gates, pavilions, tents, looms ...) are cut once in library(). Every court then
has one shape of its own for walls and roofs, and shared bays along its sides. A bay faces -y, a side opens to the right of its direction.
"""
import random
import sys
from contextlib import contextmanager

import bpy

from tc_base import G, K, P3, C, PART, Matrix, Vector, extent, material, math
from tc_ground import inside, zone

pi, cos, sin, hypot, atan2 = math.pi, math.cos, math.sin, math.hypot, math.atan2
PLASTER, MARBLE, RED, PALE, OCHRE, PAVE, FLAG, WOOD, GILT = K.iv, K.w, K.b, K.a, K.c, K.ma, K.rd, K.wood, K.g
SLATE, WATER, VINES, FLORA, RUG, SILK, VELVET, COPPER = K.dk, K.water, K.sc, K.fl, K.car, K.silk, K.redcloth, K.cu
WHITE, CRIMSON, SAFFRON, INDIGO, CREAM = SILK[6], SILK[0], SILK[1], SILK[5], SILK[4]
GROUND = -1.0
ONLY = next((a[8:].split(',') for a in sys.argv if a.startswith('quarter=')), None)     # quarter=29,Workshops builds a part of it, for quick tests

ZONES = []


def R(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def grow(r, d): x0, x1, y0, y1 = extent(r); return R(x0 - d, x1 + d, y0 - d, y1 + d)
def octagon(x, y, across): return C.octagon(x, y, across)


def lay(name, outline, z, mat, rank=1, part='', sure='D', side='Agra', holes=(), grid=0):
    ZONES.append(zone('Quarter ' + name, outline, z, mat, side, rank, part, sure, holes, grid))


# ------------------------------------------------------------------ drawing in the current shape

def skin(k, m, rings, closed=False):
    """Faces between lines that all have the same number of points."""
    for a, c in zip(rings, rings[1:]):
        for i in range(len(a) if closed else len(a) - 1):
            j = (i + 1) % len(a)
            k.face(m, a[i], a[j], c[j], c[i])


@contextmanager
def moved(k, x=0., y=0., r=0., z=0.):
    """Draw round the origin; the faces are then turned by r and moved."""
    i = len(k.F)
    yield
    k.rot(i, x, y, r, z)


PLAIN = ((1., 0.), (1., .03), (1.05, .03), (1.06, 0.))              # (scale of the arch line, how far it stands out)
RICH = ((1., -.03), (1.012, .012), (1.032, .02), (1.046, .006), (1.056, .03), (1.07, 0.))


def head(k, m, band, x, y, z, w, rise, top, t, lobes=9, res=4, prof=PLAIN):
    """The arched top of an opening w wide that springs at z: a raised band along the cusps, a flat spandrel up to z + top, the soffit."""
    pts = [(max(-.47 * w, min(.47 * w, u)), max(v, 0.)) for u, v in (k.ogee(.93 * w, rise, lobes, res) if lobes else k.path(.94 * w, rise))]
    turns = [atan2(v, u) for u, v in pts]
    rim = []
    for a in turns:
        r = min(w / 2 / abs(cos(a)) if abs(cos(a)) > 1e-9 else 1e9, top / sin(a) if sin(a) > 1e-9 else 1e9)
        rim.append((r * cos(a), r * sin(a)))
    for sx in (-1, 1):                                              # one ray each goes exactly into the corners
        a = atan2(top, sx * w / 2)
        rim[min(range(len(turns)), key=lambda i: abs(turns[i] - a))] = (sx * w / 2, top)
    edge = []
    for s in (-1, 1):
        rings = [[(x + max(-w / 2, min(w / 2, u * f)), y + s * (t / 2 + p), z + v * f) for u, v in pts] for f, p in prof]
        skin(k, band, rings)
        skin(k, m, [rings[-1], [(x + u, y + s * t / 2, z + v) for u, v in rim]])
        edge.append(rings[0])
    skin(k, m, edge)


def panel(k, m, x, z, w, h, y, s=-1, t=.05, p=.025, fill=None, art=False):
    """A raised picture-frame moulding on a wall that faces s along y, with a painted or dark field."""
    def ring(d, q): return [(x - s * (w / 2 - d) * e, y + s * q, z + v) for e, v in ((1, d), (-1, d), (-1, h - d), (1, h - d))]
    skin(k, m, [ring(0, 0), ring(t * .3, p), ring(t * .7, p), ring(t, .004)], True)
    if fill:
        a, b_, c, d = ring(t, .004)
        k.face(fill, a, b_, c, d, uv=art)


def lattice(k, m, x0, x1, z0, z1, y, p=.2, r=.016, frame=.05):
    """A pierced screen of crossed bars in a frame."""
    W, H = x1 - x0, z1 - z0
    for i in range(1, int((W + H) / p)):
        o = i * p - H
        a, c = max(0., -o), min(H, W - o)
        if c - a > .03:
            k.rod(m, (x0 + o + a, y, z0 + a), (x0 + o + c, y, z0 + c), r, n=4)
            k.rod(m, (x1 - o - a, y, z0 + a), (x1 - o - c, y, z0 + c), r, n=4)
    k.frame(m, (x0 + x1) / 2, y, z0, W, H, frame, .09)


def leaves(k, x, w, h, y, z, ang=.25, m=None):
    """A pair of timber doors with brass straps, standing ajar by ang."""
    for s in (-1, 1):
        with moved(k, x + s * w / 2, y, -s * ang, z):
            k.box(m or WOOD, -s * w / 4, 0, 0, w / 2 - .01, .07, h)
            for v in (.12, .5, .85):
                k.box(COPPER, -s * w / 4, 0, h * v, w / 2 - .06, .095, .06)
            panel(k, WOOD, -s * w / 4, h * .2, w / 2 - .14, h * .28, -.035)
            panel(k, WOOD, -s * w / 4, h * .55, w / 2 - .14, h * .28, -.035)


def wall(k, m, x0, x1, y, t, z, h, holes=(), band=None, lobes=0, res=3, prof=PLAIN):
    """A wall along x with arched holes, each (centre, width, sill, spring, rise, what fills it)."""
    at = x0
    for c, w, sill, spring, rise, fill in sorted(holes, key=lambda q: q[0]):
        if c - w / 2 - at > .01:
            k.box(m, (at + c - w / 2) / 2, y, z, c - w / 2 - at, t, h)
        at = c + w / 2
        if sill:
            k.box(m, c, y, z, w, t, sill)
        for s in (-1, 1):
            k.box(m, c + s * .485 * w, y, z + sill, .03 * w, t, spring)
        head(k, m, band or m, c, y, z + sill + spring, w, rise, h - sill - spring, t, lobes, res, prof)
        if fill == 'door':
            leaves(k, c, .94 * w, spring + .3 * rise, y, z + sill)
            k.box(WOOD, c, y, z + sill + spring + .3 * rise, .94 * w, .1, .7 * rise)
        elif fill == 'jali':
            lattice(k, MARBLE, c - .47 * w, c + .47 * w, z + sill, z + sill + spring + .96 * rise, y, .17)
        elif fill == 'lattice':
            lattice(k, m, c - .47 * w, c + .47 * w, z + sill, z + sill + spring + .9 * rise, y, .44, .032, .07)
        elif fill == 'grille':
            for i in range(max(3, round(w / .16))):
                u = c + ((i + .5) / max(3, round(w / .16)) - .5) * .94 * w
                k.rod(WOOD, (u, y, z + sill), (u, y, z + sill + spring + rise * .9), .022, n=4)
            for v in (.33, .72):
                k.box(WOOD, c, y, z + sill + spring * v, .94 * w, .05, .05)
        elif fill:                                                  # a painted back
            k.face(fill, (c - w / 2, y + t / 2 - .01, z + sill), (c + w / 2, y + t / 2 - .01, z + sill),
                   (c + w / 2, y + t / 2 - .01, z + sill + spring + rise), (c - w / 2, y + t / 2 - .01, z + sill + spring + rise), uv=fill == FLORA)
    if x1 - at > .01:
        k.box(m, (at + x1) / 2, y, z, x1 - at, t, h)


def boss(k, m, x, y, z, r, s):
    """A lotus boss in low relief on a wall that faces s along y."""
    for i in range(8):
        a, d = i * pi / 4, pi / 8
        def p(q, f, h): return x + q * r * cos(a + f * d), y + s * h * r, z + q * r * sin(a + f * d)
        k.face(m, p(.3, 0, .30), p(.72, -1, .10), p(1., 0, .02), p(.72, 1, .10))
        k.face(m, (x, y + s * .42 * r, z), p(.34, -1, .3), p(.34, 1, .3))
        k.face(m, p(1., 0, .0), p(1.12, 1, .12), p(1.12, 3, .12), p(1., 2, .0))


def corbel(k, m, x, y, z, out, drop, th=.13, slope=0.):
    """A carved bracket in the yz plane under an eave that stands out by out towards -y. slope = how far the eave falls on the way."""
    low = [(0, -drop), (.10, -drop * .97), (.20, -drop * .80), (.24, -drop * .62), (.40, -drop * .56), (.52, -drop * .44), (.60, -drop * .28), (.80, -drop * .24), (1., -drop * .13)]
    a = [[(x + s * th / 2, y - out * u, z + v - slope * u) for u, v in low] for s in (-1, 1)]
    c = [[(x + s * th / 2, y - out * u, z - slope * u) for u, v in low] for s in (-1, 1)]
    skin(k, m, [c[0], a[0], a[1], c[1]])


def eave(k, m, trim, w, z, y=0., out=1.1, fall=.36, step=.8, drop=.62, x=0.):
    """A sloping chajja on brackets along the front of a bay w wide."""
    e = [(y, z), (y - out, z - fall), (y - out, z - fall - .07), (y, z - .11)]
    ends = [[(x + s * w / 2, p, q) for p, q in e] for s in (-1, 1)]
    skin(k, m, ends, True)
    for q in ends:
        k.face(m, *q)
    k.box(trim, x, y - out + .02, z - fall - .115, w, .055, .05)
    n = max(1, round(w / step))
    for i in range(n):
        corbel(k, m, x + ((i + .5) / n - .5) * w, y, z - .09, out * .82, drop, .11, fall * .82)


def crest(k, m, w, z, h, y=0., n=6, t=.24, x=0.):
    """Parapet: a low wall with string and coping, and a row of small merlons."""
    b_ = h * (.52 if n else .86)
    k.box(m, x, y, z, w, t, b_)
    k.box(m, x, y, z + .08, w, t + .07, .05)
    k.box(m, x, y, z + b_, w, t + .09, h * .14 if not n else .06)
    for i in range(n):
        k.batt(m, x + ((i + .5) / n - .5) * w, y, z + b_ + .06, w / n * .98, h - b_ - .06, t * .75)


def post(k, m, x, y, z, H, r, n=20, trim=None):
    """The bulbous column of Shah Jahan's buildings: square foot, leafed bulb, fluted taper, lotus capital."""
    k.box(m, x, y, z, 2.7 * r, 2.7 * r, .045 * H)
    k.lat(m, x, y, z, [(q * r, h * H) for q, h in ((1.22, .045), (1.22, .06), (1.0, .072), (1.0, .086), (1.13, .10), (1.13, .115), (.84, .13))], n)
    k.lat(m, x, y, z, [(q * r, h * H) for q, h in ((.80, .128), (1.02, .165), (1.10, .21), (1.03, .27), (.85, .36), (.72, .52), (.64, .78), (.66, .815))], n, .045)
    k.lat(trim or m, x, y, z, [(q * r, h * H) for q, h in ((.70, .805), (.86, .82), (.70, .838))], n)
    k.lat(m, x, y, z, [(q * r, h * H) for q, h in ((.70, .838), (.80, .87), (1.05, .92), (1.24, .945), (1.2, .96), (0, .96))], n, .05)
    k.box(m, x, y, z + .955 * H, 2.7 * r, 2.7 * r, .045 * H)
    for i in range(10 if n > 12 else 0):                            # leaves round the foot of the bulb
        a, d = i * math.tau / 10, .27
        def p(q, f, h): return (x + q * r * cos(a + f * d), y + q * r * sin(a + f * d), z + h * H)
        for s in (-1, 1):
            k.face(m, p(.86, 0, .13), p(1.02, s, .145), p(1.17, s * .75, .185), p(1.24, 0, .235))


def pier(k, m, x, y, z, H, w, t, trim=None):
    """A square pier with moulded foot, impost and sunk panels."""
    k.box(m, x, y, z, w, t, H)
    for h, g_, d in ((0, .06, .14), (.14, .03, .06), (H - .22, .03, .06), (H - .16, .07, .16)):
        k.box(trim if trim and h in (.14, H - .22) else m, x, y, z + h, w + 2 * g_, t + 2 * g_, d)
    for s in (-1, 1):
        panel(k, m, x, z + .28, w - .1, H - .62, y + s * t / 2, s, .04, .018)


def bangla(k, m, x, y, z, L, W, rise, droop, over=.5, under=None, n=14):
    """A Bengal roof over L (along x) by W: the ridge and both eaves bow down towards the ends. Returns its underside as a function."""
    a, c = L / 2 + over, W / 2 + over
    def at(u, v, d=0.):
        low, top = -droop * u * u, rise - droop * .62 * u * u
        return (x + a * u, y + c * v, z + low + (top - low) * max(0., cos(v * pi / 2)) ** .8 - d)
    vs = [sin(j / 6 * pi / 2) for j in range(-6, 7)]
    us = [2 * i / n - 1 for i in range(n + 1)]
    for mat, d in ((m, 0.), (under or m, .10)):
        i = len(k.F)
        skin(k, mat, [[at(u, v, d) for v in vs] for u in us])
        k.smooth[id(k.F)].append((i, len(k.F)))
    for v in (-1, 1):
        skin(k, m, [[at(u, v, d) for u in us] for d in (0, .10)])
        for p, q in zip(us, us[1:]):
            k.rod(GILT, at(p, v, .05), at(q, v, .05), .035, n=5)
    for u in (-1, 1):
        skin(k, m, [[at(u, v, d) for v in vs] for d in (0, .10)])
    for p, q in zip(us, us[1:]):
        k.rod(m, at(p, 0), at(q, 0), .06, n=6)
    for u in (-.55, 0, .55):
        px, py, pz = at(u, 0)
        k.fin(px, py, pz - .02, .62)
    def edge(X, Y): return at((X - x) / a, (Y - y) / c, .10)[2]
    return edge


def pavilion(k, m, roof, L, W, n, H, rise=1.15, r=.17, q=1, rail=True, over=.6, lobes=9):
    """An open pavilion with cusped arches on bulbous columns under a Bengal roof: n arches along x, q along y."""
    sp, top = H * .64, H * .36
    for s in (-1, 1):
        for i in range(n):
            w = L / n
            head(k, m, m, (i + .5 - n / 2) * w, s * W / 2, sp, w - 2.2 * r, min(top - .22, w * .36), top, .28, lobes, 3, RICH)
            if rail and (i != n // 2 or n < 3):
                X = (i + .5 - n / 2) * w
                lattice(k, m, X - w / 2 + r, X + w / 2 - r, .06, .62, s * W / 2, .2, .015)
        for i in range(q):
            w = W / q
            with moved(k, s * L / 2, (i + .5 - q / 2) * w, pi / 2):
                head(k, m, m, 0, 0, sp, w - 2.2 * r, min(top - .22, w * .36), top, .28, lobes, 3, RICH)
                if rail:
                    lattice(k, m, -w / 2 + r, w / 2 - r, .06, .62, 0, .2, .015)
    spots = {((i - n / 2) * L / n, s * W / 2) for i in range(n + 1) for s in (-1, 1)} | {(s * L / 2, (i - q / 2) * W / q) for i in range(q + 1) for s in (-1, 1)}
    for x, y in sorted(spots):
        post(k, m, x, y, 0, sp + .02, r, 12)
        k.box(m, x, y, sp, 2.3 * r, 2.3 * r, top)
    for s in (-1, 1):
        k.box(m, 0, s * W / 2, H, L + .36, .36, .12)
        k.box(m, s * L / 2, 0, H, .36, W + .36, .12)
    edge = bangla(k, roof, 0, 0, H + .55, L, W, rise, .5, over, m)
    us = [(i / 14 - .5) for i in range(15)]                         # the strip between the straight beam and the bowed eave
    for s in (-1, 1):
        skin(k, m, [[(u * (L + .3), s * (W / 2 + .14), H + .1) for u in us], [(u * (L + .3), s * (W / 2 + .14), edge(u * (L + .3), s * (W / 2 + .14))) for u in us]])
        skin(k, m, [[(s * (L / 2 + .14), u * (W + .3), H + .1) for u in us], [(s * (L / 2 + .14), u * (W + .3), edge(s * (L / 2 + .14), u * (W + .3))) for u in us]])


def rug(k, x, y, z, w, d, r=0.):
    with moved(k, x, y, r, z):
        k.box(VELVET, 0, 0, 0, w, d, .018)
        k.face(RUG, (-w / 2 + .04, -d / 2 + .04, .02), (w / 2 - .04, -d / 2 + .04, .02), (w / 2 - .04, d / 2 - .04, .02), (-w / 2 + .04, d / 2 - .04, .02), uv=True)


def jar(k, m, x, y, z, h, n=12):
    i = len(k.F)
    k.lat(m, x, y, z, [(h * r, h * u) for r, u in ((.16, 0), (.30, .16), (.34, .40), (.27, .62), (.12, .78), (.12, .90), (.17, .97), (.17, 1.), (.12, 1.), (.10, .85))], n)
    k.smooth[id(k.F)].append((i, len(k.F)))


# ------------------------------------------------------------------ the shared arcade bays, in four families
# W white halls on bulbous columns · S small white houses on square piers · T red Jahangir work with brackets · P plain pointed workshop arches
# d = whole depth of a range, from the front columns to the outer face of the wall behind

PAIRS = 'W AA', 'S AA', 'S LL', 'P AA', 'P HH', 'T UU', 'T aa', 'S ND', 'S DN'
FAM = {'W': dict(w=4.7, H=4.3, top=5.4, d=6.0), 'S': dict(w=4 * G, H=3.5, top=4.5, d=6 * G),
       'T': dict(w=4.5 * G, H=3.55, top=4.75, d=6.0), 'P': dict(w=7 * G, H=5.0, top=6.1, d=8 * G)}


def bay_white(k, kind):
    """W: bay 4.7 m. A open with a painted back wall, O open gateway, J pierced screen, D door, N blind, U open for an upper floor."""
    w, H, d = (FAM['W'][q] for q in 'wHd')
    post(k, MARBLE, -w / 2, 0, 0, 2.62, .235, 18)
    k.box(PLASTER, -w / 2, 0, 2.6, .60, .5, 1.7)
    for s in (-1, 1):
        panel(k, PLASTER, -w / 2, 2.78, .46, 1.36, s * .25, s, .04, .018)
    head(k, PLASTER, PLASTER, 0, 0, 2.6, w - .60, 1.30, 1.7, .46, 9, 5, RICH)
    for s in (-1, 1):
        for u in (-1, 1):
            k.rosette(u * 1.58, s * .24, 3.98, .17, s)
    k.box(PLASTER, 0, 0, H, w, .56, .24)
    k.face(VINES, (-w / 2, -.285, H + .03), (w / 2, -.285, H + .03), (w / 2, -.285, H + .20), (-w / 2, -.285, H + .20))
    eave(k, PLASTER, OCHRE, w, H + .36, -.26, 1.15, .40, .94)
    crest(k, PLASTER, w, H + .24, .86, 0, 7)
    if kind == 'A':
        y = d - .72
        k.box(RED, 0, y + .04, 0, w, .3, .13)
        k.box(PLASTER, 0, y + .06, .13, w, .22, 1.07)
        for i in range(4):
            panel(k, MARBLE, (i - 1.5) * w / 4, .17, w / 4 - .14, .93, y - .05, -1, .045, .02, FLORA, True)
        k.box(PLASTER, 0, y, 1.10, w, .34, .07)
        wall(k, PLASTER, -w / 2, w / 2, y + .06, .22, 1.17, H - 1.17, [(0, 1.9, .12, 1.25, .75, FLORA), (-1.72, .66, .42, .62, .32, VINES), (1.72, .66, .42, .62, .32, VINES)], OCHRE, 7)
        k.box(PLASTER, 0, y, H - .26, w, .36, .1)
        k.box(OCHRE, 0, y - .06, H - .16, w, .34, .05)
        for x in (-w / 2, 0.):
            k.box(PLASTER, x, d / 2 - .3, H - .24, .22, d - 1., .24)
            k.box(OCHRE, x, d / 2 - .3, H - .265, .10, d - 1., .03)
        k.star_tile(w / 4, 2.4, H - .012, .62, GILT, K.ja)
        k.star_tile(-w / 4, 2.4, H - .012, .62, GILT, K.la)
    elif kind == 'J':
        k.box(PLASTER, 0, 0, 0, w - .6, .3, .82)
        for i in range(3):
            panel(k, MARBLE, (i - 1) * 1.28, .09, 1.18, .62, -.15, -1, .04, .02, FLORA, True)
        k.box(MARBLE, 0, 0, .82, w - .62, .36, .07)
        k.box(MARBLE, 0, 0, 2.55, w - .62, .16, .09)
        for u in (-1.95, -.62, .62, 1.95):
            k.box(MARBLE, u, 0, .89, .10, .13, 1.7)
        for u0, u1 in ((-1.9, -.67), (.67, 1.9)):
            lattice(k, MARBLE, u0, u1, .89, 2.55, 0, .155, .014, .03)
        lattice(k, MARBLE, -.57, .57, 1.75, 2.55, 0, .155, .014, .03)
        lattice(k, MARBLE, -1.75, 1.75, 2.64, 3.85, 0, .155, .014, .03)
        k.box(WOOD, 0, .06, .89, 1.14, .05, .86)
    elif kind == 'D':
        wall(k, PLASTER, -w / 2 + .3, w / 2 - .3, .16, .22, 0, H, [(0, 1.62, 0, 2.05, .7, 'door'), (-1.45, .7, 1.15, .7, .36, VINES), (1.45, .7, 1.15, .7, .36, VINES)], OCHRE, 7)
        for u in (-1.45, 1.45):
            panel(k, MARBLE, u, .16, .72, .72, .05, -1, .04, .02, FLORA, True)
    elif kind == 'N':
        k.box(PLASTER, 0, .16, 0, w - .5, .22, H)
        panel(k, MARBLE, 0, .16, 3.7, .86, .05, -1, .05, .02)
        for i in range(4):
            panel(k, MARBLE, (i - 1.5) * .9, .22, .78, .74, .045, -1, .04, .02, FLORA, True)
        panel(k, PLASTER, 0, 1.25, 1.9, 1.9, .05, -1, .06, .03, VINES)
        for u in (-1.5, 1.5):
            panel(k, PLASTER, u, 1.25, .8, 1.9, .05, -1, .05, .025)


def bay_small(k, kind):
    """S: bay 4 gaz. As W, but on square piers, with seven cusps and a painted line. A opens on a niche wall, L the same for a 6 m range."""
    w, H = FAM['S']['w'], FAM['S']['H']
    pier(k, PLASTER, -w / 2, 0, 0, 2.1, .44, .42, RED)
    k.box(PLASTER, -w / 2, 0, 2.1, .44, .38, H - 2.1)
    head(k, PLASTER, RED, 0, 0, 2.1, w - .44, .88, H - 2.1, .36, 7, 4)
    k.box(PLASTER, 0, 0, H, w, .46, .2)
    k.box(RED, 0, 0, H + .05, w, .48, .05)
    eave(k, RED, PLASTER, w, H + .28, -.2, .86, .30, .82, .5)
    crest(k, PLASTER, w, H + .2, .8, 0, 0)
    for i in range(4):
        k.batt(RED, ((i + .5) / 4 - .5) * w, -.13, H + .33, .50, .42, .05)
    if kind in 'AL':
        y = (FAM['S']['d'] if kind == 'A' else 6.) - .7
        k.box(RED, 0, y, 0, w, .28, .95)
        for i in range(3):
            panel(k, PLASTER, (i - 1) * w / 3, .12, w / 3 - .16, .72, y - .14, -1, .04, .02, FLORA, True)
        k.box(PLASTER, 0, y, .95, w, .32, .06)
        wall(k, PLASTER, -w / 2, w / 2, y + .04, .2, 1.01, H - 1.01, [(0, 1.05, .18, .95, .5, VINES), (-1.08, .5, .3, .5, .25, None), (1.08, .5, .3, .5, .25, None)], RED, 5)
        k.box(WOOD, 0, y / 2, H - .2, .16, y, .2)
        k.box(WOOD, -w / 2, y / 2, H - .2, .16, y, .2)
    elif kind == 'J':
        k.box(PLASTER, 0, 0, 0, w - .4, .28, .8)
        panel(k, RED, 0, .12, w - .75, .56, -.14, -1, .05, .02)
        k.box(RED, 0, 0, .8, w - .44, .34, .06)
        for u0, u1 in ((-1.34, -.02), (.02, 1.34)):
            lattice(k, PLASTER, u0, u1, .86, 2.86, 0, .19, .016, .04)
    elif kind == 'D':
        wall(k, PLASTER, -w / 2 + .2, w / 2 - .2, .1, .2, 0, H, [(0, 1.3, 0, 1.9, .5, 'door')], RED)
        for u in (-1.02, 1.02):
            panel(k, RED, u, .15, .5, .8, 0, -1, .04, .02)
            panel(k, RED, u, 1.1, .5, 1.1, 0, -1, .04, .02)
    elif kind == 'N':
        k.box(PLASTER, 0, .1, 0, w - .4, .2, H)
        panel(k, RED, 0, .14, w - .8, .8, 0, -1, .05, .02)
        panel(k, RED, 0, 1.12, 1.2, 1.5, 0, -1, .05, .02, VINES)
        for u in (-1.02, 1.02):
            panel(k, RED, u, 1.12, .5, 1.1, 0, -1, .04, .02)


def bay_red(k, kind):
    """T: bay 4.5 gaz in red stone, beams on carved brackets. U is the upper storey with a pierced rail, V the same with a closed screen.
    Small letters are for a storey that carries another: no parapet."""
    w, H, last, kind = FAM['T']['w'], FAM['T']['H'], kind.isupper(), kind.upper()
    x = -w / 2
    k.box(RED, x, 0, 0, .56, .56, .16)
    k.box(RED, x, 0, .16, .46, .46, .16)
    k.lat(PALE, x, 0, 0, [(.27, .32), (.25, .40), (.235, .42), (.235, 1.0), (.262, 1.02), (.262, 1.08), (.235, 1.10), (.225, 2.2), (.27, 2.24), (.27, 2.30), (.23, 2.33)], 8)
    for h, q in ((2.33, .50), (2.45, .62), (2.55, .52)):
        k.box(RED, x, 0, h, q, q, .11)
    k.box(PALE, x, 0, 2.6, .44, .44, H - 2.6)
    for s in (-1, 1):                                               # paired brackets that carry the beam
        with moved(k, x + s * .2, 0, s * pi / 2):
            corbel(k, RED, 0, 0, 3.02, .98, .66, .26)
            corbel(k, OCHRE, 0, 0, 3.0, .60, .40, .32)
    k.box(PALE, 0, 0, 3.02, w, .44, .32)
    for i in range(3):
        for s in (-1, 1):
            panel(k, OCHRE, (i - 1) * w / 3, 3.05, w / 3 - .1, .25, s * .22, s, .03, .02)
    k.box(RED, 0, 0, 3.34, w, .52, .1)
    k.box(PALE, 0, 0, 3.44, w, .44, H - 3.44 + .2)
    eave(k, RED, OCHRE, w, H + .24, -.2, 1.25, .30, .9, .85)
    if last:
        crest(k, RED, w, H + .2, 1.0, 0, 5)
    if kind == 'A':
        y = 6. - .72
        k.box(RED, 0, y, 0, w, .3, .9)
        k.box(OCHRE, 0, y, .9, w, .36, .08)
        wall(k, PALE, -w / 2, w / 2, y + .05, .2, .98, H - .98, [(0, 1.3, .1, 1.0, .5, VINES), (-1.2, .62, .1, .8, .32, None), (1.2, .62, .1, .8, .32, None)], OCHRE, 7)
        for i in range(3):
            panel(k, OCHRE, (i - 1) * w / 3, .12, w / 3 - .16, .66, y - .15, -1, .05, .025)
        for u in (-w / 2, 0.):
            k.box(RED, u, y / 2, H - .26, .26, y, .26)
    elif kind in 'UV':
        k.box(RED, 0, -.04, 0, w - .5, .2, .09)
        lattice(k, OCHRE, -w / 2 + .24, w / 2 - .24, .09, .80, -.04, .17, .018)
        k.box(RED, 0, -.04, .80, w - .5, .24, .08)
        if kind == 'V':
            lattice(k, PALE, -w / 2 + .24, w / 2 - .24, .88, 2.45, 0, .16, .018, .06)
            k.box(RED, 0, 0, .88, .1, .12, 1.57)
    elif kind == 'D':
        wall(k, PALE, -w / 2 + .2, w / 2 - .2, .1, .24, 0, 3.02, [(0, 1.45, 0, 1.75, .55, 'door')], OCHRE, 7)
        for u in (-1.16, 1.16):
            panel(k, OCHRE, u, .2, .56, .9, -.02, -1, .05, .025)
            panel(k, OCHRE, u, 1.25, .56, 1.0, -.02, -1, .05, .025)
    elif kind == 'N':
        k.box(PALE, 0, .1, 0, w - .4, .2, 3.02)
        for i in range(3):
            panel(k, OCHRE, (i - 1) * 1.02, .14, .9, .72, 0, -1, .05, .025)
            panel(k, OCHRE, (i - 1) * 1.02, 1.0, .9, 1.7, 0, -1, .05, .025, VINES if i == 1 else None)
    elif kind == 'J':
        k.box(PALE, 0, 0, 0, w - .4, .26, .9)
        for i in range(3):
            panel(k, OCHRE, (i - 1) * 1.02, .14, .9, .62, -.13, -1, .05, .025)
        k.box(RED, 0, 0, .9, w - .44, .34, .08)
        lattice(k, OCHRE, -w / 2 + .24, w / 2 - .24, .98, 2.5, 0, .19, .02, .07)
        k.box(RED, 0, 0, .98, .12, .14, 1.5)


def bay_plain(k, kind):
    """P: bay 7 gaz, a broad pointed arch in brick and lime with red edges. A open, D great door, J grilled window over a work bench, O and H bare."""
    w, H = FAM['P']['w'], FAM['P']['H']
    pier(k, RED, -w / 2, 0, 0, 2.7, .95, .7, OCHRE)
    k.box(PALE, -w / 2, 0, 2.7, .95, .6, H - 2.7)
    for s in (-1, 1):
        panel(k, RED, -w / 2, 2.9, .7, H - 3.2, s * .3, s, .05, .025)
    head(k, PLASTER, OCHRE, 0, 0, 2.7, w - .95, 1.75, H - 2.7, .56, 0, 4, RICH)
    for s in (-1, 1):
        for u in (-1.85, 1.85):
            boss(k, RED, u, s * .28, H - .52, .22, s)
    k.box(RED, 0, 0, H, w, .74, .16)
    k.box(OCHRE, 0, 0, H + .16, w, .82, .07)
    crest(k, PLASTER, w, H + .23, .86, 0, 0, .3)
    for i in range(round(w / .8)):
        k.box(RED, ((i + .5) / round(w / .8) - .5) * w, -.36, H - .16, .18, .2, .16)
    if kind == 'A':
        y = FAM['P']['d'] - .7
        k.box(RED, 0, y, 0, w, .24, 1.1)
        k.box(OCHRE, 0, y, 1.1, w, .3, .06)
        wall(k, PLASTER, -w / 2, w / 2, y + .02, .18, 1.16, H - 1.16, [(-1.5, 1.2, .1, 1.1, .5, None), (0, 1.2, .1, 1.1, .5, None), (1.5, 1.2, .1, 1.1, .5, None)], RED)
        for u in (-1.5, 0, 1.5):
            k.box(WOOD, u, y - .06, 1.9, 1.1, .3, .05)
        for u in (-w / 2, 0.):
            k.box(WOOD, u, y / 2, H - .3, .24, y, .3)
    elif kind == 'D':
        wall(k, PLASTER, -w / 2 + .4, w / 2 - .4, .12, .26, 0, H - .1, [(0, 2.5, 0, 2.3, .95, 'door')], RED)
    elif kind == 'J':
        wall(k, PLASTER, -w / 2 + .4, w / 2 - .4, .12, .26, 0, H - .1, [(-1.15, 1.7, 1.1, 1.2, .7, 'grille'), (1.15, 1.7, 1.1, 1.2, .7, 'grille')], RED)
        k.box(RED, 0, -.02, 0, w - .9, .18, 1.0)


def end_post(k, fam):
    """The last support of a row."""
    if fam == 'W':
        post(k, MARBLE, 0, 0, 0, 2.62, .235, 18)
        k.box(PLASTER, 0, 0, 2.6, .60, .5, 1.7)
    elif fam == 'S':
        pier(k, PLASTER, 0, 0, 0, 2.1, .44, .42, RED)
        k.box(PLASTER, 0, 0, 2.1, .44, .38, 1.4)
    elif fam == 'T':
        k.box(RED, 0, 0, 0, .56, .56, .32)
        k.box(PALE, 0, 0, .32, .44, .44, 3.2)
        k.box(RED, 0, 0, 2.33, .6, .6, .33)
    else:
        pier(k, RED, 0, 0, 0, 2.7, .95, .7, OCHRE)
        k.box(PALE, 0, 0, 2.7, .95, .6, 2.3)


# ------------------------------------------------------------------ courts
# A court is described first: levels, water, beds, trees and shared shapes are noted down when this file is read, and built in build().

COURTS, SHAPES = [], {}
EDGE_STEP = .45
CLASS = {'A': 1, 'L': 1, 'U': 1, 'V': 1, 'H': 1, 'O': 2}                    # open bays; every other letter has a closed room behind it


GATES = {2.0: (2.1, .8), 2.4: (2.3, .9), 2.8: (2.5, 1.05), 3.2: (2.7, 1.2)}      # width of the opening: height of its spring, rise of its arch


class Court:
    """A piece of ground with a middle, a level and a direction. x and y in all its methods are metres from its middle."""
    def __init__(s, name, rect, part, col, sure='D', z=GROUND, r=0.):
        x0, x1, y0, y1 = extent(rect)
        s.name, s.part, s.sure, s.col, s.z, s.r = name, part, sure, 'Supposition/' + col, z, r
        s.x, s.y, s.W, s.D = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        s.X, s.Y = s.W / 2, s.D / 2
        s.M = Matrix.Translation((s.x, s.y, z)) @ Matrix.Rotation(r, 4, 'Z')
        s.sides, s.drawn, s.todo, s.waters, s.kerbs, s.gates, s.ring_part, s.count = None, [], [], [], [], [], part, 0
        s.up, s.paved = [], False                                   # what stands on the roofs; whether a tree needs a pit in the paving
        COURTS.append(s)

    def out(s, pts): return [(s.x + x * cos(s.r) - y * sin(s.r), s.y + x * sin(s.r) + y * cos(s.r)) for x, y in pts]

    def lay(s, name, outline, up, mat, rank=2, side='Agra', holes=(), part=None, sure=None):
        ZONES.append(zone(f'Quarter {s.name} {name}', s.out(outline), s.z + up, mat, side, rank, part or s.part, sure or s.sure, [s.out(h) for h in holes]))

    def plan(s, hf=.6, gates=(), court='Flagstone', floor='Paving', out=PLASTER, base=RED, bare=4.5, top=None, part=None, side='Agra', **sides):
        """Ranges round the court: N='W DAAD' means family W with these bays, 'T AAA/UVU' two floors, a missing side is a plain wall.
        hf = height of the floors, bare = height of a plain wall. gates = (side, metres from the middle, width, spring, rise)."""
        s.sides = {q: (sides[q].split()[0], sides[q].split()[1].split('/')) if sides.get(q) else None for q in 'NESW'}
        s.hf, s.cloth, s.base, s.bare, s.top, s.ring_part = hf, out, base, bare, top, part or s.part
        s.gates = [(q, at, w, *GATES[w], *extra) for q, at, wide, _s, _r, *extra in gates for w in [min(list(GATES)[1:] if extra else GATES, key=lambda g: abs(g - wide))]]
        s.dep = {q: FAM[v[0]]['d'] if v else .6 for q, v in s.sides.items()}
        if s.ring_part != s.part:
            s.dep = {q: PART[s.ring_part]['shape'][2] if v else .6 for q, v in s.sides.items()}
        s.paved = court not in ('Loam', 'Meadow', None)
        s.i = s.x0, s.x1, s.y0, s.y1 = -s.X + s.dep['W'], s.X - s.dep['E'], -s.Y + s.dep['S'], s.Y - s.dep['N']
        e = {q: EDGE_STEP if v and hf > .1 else 0. for q, v in s.sides.items()}     # the floor stands a little in front of the columns
        hole = R(s.x0 + e['W'], s.x1 - e['E'], s.y0 + e['S'], s.y1 - e['N'])
        if court:
            s.lay('court', hole, 0, court, 2, side)
        s.lay('floors', R(-s.X, s.X, -s.Y, s.Y), hf, floor, 3, side, [hole], s.ring_part)
        for q, at, w, *_ in s.gates:
            w = max(w + .3, FAM[s.sides[q][0]]['w'] - .5) if s.sides[q] else w
            s.lay(f'way {q}{at:.0f}', dict(N=R(at - w / 2, at + w / 2, s.y1 - .6, s.Y), S=R(at - w / 2, at + w / 2, -s.Y, s.y0 + .6),
                                           E=R(s.x1 - .6, s.X, at - w / 2, at + w / 2), W=R(-s.X, s.x0 + .6, at - w / 2, at + w / 2))[q], 0, 'Flagstone', 4, side)

    def draw(s, f):
        """Decorator: f(k) adds to the court's own shape."""
        s.drawn.append(f)
        return f

    def put(s, shape, x, y, z=0., r=0., size=1., part=None):
        if z > 3:
            s.up.append((x, y))
        s.todo.append(lambda: B.add(B.mesh('Quarter ' + shape), s.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(size, 4), s.col, part or s.part, s.sure))

    def row(s, shape, spots, z=0., r=0., size=1.):
        for x, y in spots:
            s.put(shape, x, y, z, r, size)

    def tree(s, x, y, size=.4, kind='broad', z=0., pit=False):
        if pit or 0 <= z < .3 and (z or s.paved):
            s.count += 1
            for r, up, mat, rank in ((.8 if kind == 'broad' else .6, .12, 'Agra', 8), (.62 if kind == 'broad' else .44, .05, 'Loam', 8.1)):
                s.lay(f'tree pit {s.count} {mat}', R(x - r, x + r, y - r, y + r), z + up, mat, rank)
        s.todo.append(lambda: B.tree(*s.out([(x, y)])[0], s.z + z, kind, size, s.col, s.part, 'D'))

    def bed(s, outline, z, kind):
        s.todo.append(lambda: B.bed(s.out(outline), s.z + z, kind))

    def plot(s, x0, x1, y0, y1, up=-.3, kinds=(0, 1), w=1.1, side='Agra', rank=3):
        """A sunk plot of clover with a flower border along each long side (or, with four kinds, along all sides)."""
        s.count += 1
        s.lay(f'plot {s.count}', R(x0, x1, y0, y1), up, 'Meadow', rank, side)
        g, long = .34, (x1 - x0) > (y1 - y0)
        for i, kind in enumerate(kinds):
            if (i < 2) == long:
                y = (y0 + g + w / 2, y1 - g - w / 2)[i % 2]
                e = 0 if i < 2 else w + g
                s.bed(R(x0 + g + e, x1 - g - e, y - w / 2, y + w / 2), up, kind)
            else:
                x = (x0 + g + w / 2, x1 - g - w / 2)[i % 2]
                e = 0 if i < 2 else w + g
                s.bed(R(x - w / 2, x + w / 2, y0 + g + e, y1 - g - e), up, kind)

    def pool(s, outline, level=0., deep=.7, kerb=.36, high=.14, mat='Makrana', rank=5, part=None, sure=None):
        """Water in a stone kerb. outline is the water itself; level is the ground round it. deep = 0: a shallow runnel on the ground."""
        s.count += 1
        n = f'pool {s.count}'
        ccw = outline if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(outline, outline[1:] + outline[:1])) > 0 else outline[::-1]
        if kerb:
            s.kerbs.append((ccw, kerb, level, high, dict(Makrana=MARBLE, Dholpur=PALE)[mat]))
        if deep:
            s.lay(n, ccw, level - deep, 'Paving', rank, mat, part=part, sure=sure)
        s.waters.append((ccw, level + high - (.11 if deep else .05), part or s.part))

    def channel(s, x0, x1, y0, y1, level=0., kerb=.2, high=.06):
        s.pool(R(x0, x1, y0, y1), level, .35, kerb, high, rank=4)

    def high(s, q):
        """Height of the outer wall on side q above the court."""
        v = s.sides[q]
        if not v:
            return s.bare
        tall = s.top / FAM[v[0]]['top'] if s.top else 1.
        return s.hf + FAM[v[0]]['top'] * tall + (len(v[1]) - 1) * (FAM[v[0]]['H'] * tall + .45)

    def front(s, q, at, w, spring, rise, extra=None):
        """The gate front in the outer wall: a tall panelled one if extra is given (how far it rises above the wall), else a modest one."""
        H = max(math.ceil(s.high(q) + extra), math.ceil(spring + rise + 1.2)) if extra is not None else spring + rise + 1.
        red = extra is None and s.cloth != PLASTER
        unit = f'Quarter gate {w} {H:.1f} {red} {extra is None}'
        if unit not in B.meshes:
            with B.unit(unit) as k:
                if extra is None:
                    portal(k, w, spring, rise, w + 1.1, H, s.cloth, s.base, .3, False)
                else:
                    portal(k, w, spring, rise, w + 2.6, H, PALE, OCHRE)
        x, y, r = dict(N=(at, s.Y, pi), S=(at, -s.Y, 0), E=(s.X, at, pi / 2), W=(-s.X, at, -pi / 2))[q]
        B.add(B.mesh(unit), s.M @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, 'Z'), s.col, s.part, s.sure)

    def build(s):
        if s.sides or s.drawn or s.kerbs:
            unit = f'Quarter {s.name} walls'
            with B.unit(unit) as k:
                for ccw, w, z, h, m in s.kerbs:
                    line = P3['inset'](ccw, -w), P3['inset'](ccw, -w * .85), P3['inset'](ccw, -w * .12), ccw
                    skin(k, m, [[(x, y, z + v) for x, y in q] for q, v in zip((line[0], *line, line[3]), (-.15, h - .025, h, h, h - .025, -.3))], True)
                if s.sides:
                    ring(s, k)
                for f in s.drawn:
                    f(k)
            B.add(B.mesh(unit), s.M, s.col, s.ring_part, s.sure)
        for g in s.gates:
            s.front(*g)
        for code in dict.fromkeys(w[2] for w in s.waters):          # all still water of a court is one sheet per part
            pts, faces = [], []
            for outline, z, part in s.waters:
                if part == code:
                    faces.append(tuple(range(len(pts), len(pts) + len(outline))))
                    pts += [(x, y, z) for x, y in outline]
            me = bpy.data.meshes.new(f'QM6 Quarter {s.name} water {code}')
            me.from_pydata(pts, [], faces)
            me.materials.append(material('Canal'))
            me.attributes.new('qm_carved', 'FLOAT', 'FACE')
            B.add(me, s.M, s.col, code, s.sure)
        for f in s.todo:
            f()


def side(c, k, fam, pat, p, q, up, d, last=True):
    """One side of a court: the bays named by the letters of pat from p to q, cross walls between open bays and rooms, solid piers in the rest."""
    f, L, r, n = FAM[fam], math.dist(p, q), atan2(q[1] - p[1], q[0] - p[0]), len(pat)
    s = L / (n * f['w'])
    s = s if abs(s - 1) < .11 else 1.
    w, m = f['w'] * s, PALE if fam == 'T' else PLASTER
    gap, high = max(0., (L - n * w) / 2), c.tall
    trim = RED if fam in 'ST' else PLASTER
    pieces, i = [], 0
    while i < n:                                                    # two equal neighbours come as one shape
        two = pat[i:i + 2]
        two = two if f'{fam} {two}' in PAIRS else pat[i]
        pieces.append((two, i + len(two) / 2))
        i += len(two)
    for letter, i in pieces + ([('end', n)] if last or gap > .05 else []):
        t = gap + i * w
        at = c.M @ Matrix.Translation((p[0] + t * cos(r), p[1] + t * sin(r), up)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((1. if letter == 'end' else s, 1, high, 1))
        B.add(B.mesh(f'Quarter {fam} {letter}'), at, c.col, c.ring_part, c.sure)
    H, top = f['H'] * high, f['top'] * high
    with moved(k, p[0], p[1], r, up):
        if gap > .05:
            for x in (gap / 2, L - gap / 2):
                k.box(m, x, .05, 0, gap, .5, H + .2)
                if gap > .8:
                    panel(k, RED if fam in 'ST' else MARBLE, x, .3, gap - .3, H * .55, -.2, -1, .05, .02)
                    panel(k, RED if fam in 'ST' else MARBLE, x, H * .62, gap - .3, H * .3, -.2, -1, .05, .02)
                if fam != 'P':
                    eave(k, trim, OCHRE, gap, H + .28 * high, -.2, .86 if fam == 'S' else 1.15, .3, .8, .6, x)
                crest(k, RED if fam == 'T' else PLASTER, gap, H + .2, top - H - .2, 0, 0, .24, x)
        kinds = [CLASS.get(a.upper(), 0) for a in pat]
        for i, (a, e) in enumerate(zip([0, *kinds], [*kinds, 0])):
            if a != e or 2 in (a, e):
                k.box(m, gap + i * w, d / 2 + .1, 0, .34, d - .6, H)


def lane_wall(k, p, q, h, m=PLASTER, base=RED, holes=(), t=.6, pitch=7 * G, foot=1.0):
    """An outer wall from p to q, seen from the lane on its left: red foot, sunk panels, high grilled windows, string course and coping."""
    L, r = math.dist(p, q), atan2(q[1] - p[1], q[0] - p[0])
    with moved(k, p[0], p[1], r):
        pieces, at, held = [], 0., []                               # a low wall rises over its gates, and its string course stops beside them
        for hole in sorted(holes):
            x, w, sp, ri = hole
            if sp + ri + 1.3 < h:
                held.append(hole)
                continue
            pieces += [(at, x - w / 2 - .7, h, held), (x - w / 2 - .7, x + w / 2 + .7, max(h + .3, sp + ri + .75), [hole])]
            at, held = x + w / 2 + .7, []
        for a, e, H, inside in pieces + [(at, L, h, held)]:
            wall(k, m, a, e, -t / 2, t, -.1, H + .1, [(x, w, 0, sp + .1, ri, None) for x, w, sp, ri in inside], None, 7)
            for u in (H - .16,) if H > h else (H - 1.0, H - .16):
                k.box(base, (a + e) / 2, -t / 2, u, e - a + .06, t + .14, .1)
            k.box(m, (a + e) / 2, -t / 2, H - .06, e - a + .1, t + .2, .1)
        at, runs = 0., []
        for a, e in [*sorted((x - w / 2 - 1.1, x + w / 2 + 1.1) for x, w, _s, _r in holes), (L, L)]:
            if a - at > 1.:
                runs.append((at, a))
            at = max(at, e)
        for a, e in runs:
            k.box(base, (a + e) / 2, .02, -.1, e - a, .06, foot)
            n = max(1, round((e - a) / pitch))
            for i in range(n):
                x, w = a + (i + .5) * (e - a) / n, (e - a) / n - .7
                panel(k, m, x, foot + .15, w, max(.5, h - foot - 1.45), 0, 1, .09, .05)
                if i % 2 and h > 3.6:
                    panel(k, base, x, h * .56, .62, .78, .01, 1, .09, .07, SLATE)
                    for u in (-.1, .1):
                        k.box(base, x + u, .05, h * .56 + .08, .035, .04, .62)


def portal(k, w, spring, rise, W, H, m=PALE, trim=OCHRE, out=.7, tops=True, open_=1.35):
    """A gate front facing -y, standing in front of a wall at y = 0: deep cusped arch in a panelled frame, benches, small finial towers, doors."""
    s = (W - w) / 2
    for u in (-1, 1):
        k.box(m, u * (w + s) / 2, -out / 2, -.1, s, out, H - .4)     # up to the beam, or one looks through beside the arch
        if H - .5 - spring > .9:
            panel(k, trim, u * (w + s) / 2, spring + .1, s - .24, H - .7 - spring, -out, -1, .07, .035)
        for h, hh in ((.15, spring * .42), (spring * .5, spring * .45)):
            panel(k, trim, u * (w + s) / 2, h, s - .24, hh, -out, -1, .07, .035)
        k.box(m, u * (w + s) / 2, -out - .3, -.1, s + .1, .62, .5)
        x = u * W / 2
        k.lat(RED, x, -out + .05, 0, [(.24, -.1), (.24, .5), (.17, .56), (.16, H + .3), (.22, H + .36), (.22, H + .44)], 8)
        if tops:
            for i in range(4):
                a = i * pi / 2 + pi / 4
                k.lat(MARBLE, x + .17 * cos(a), -out + .05 + .17 * sin(a), H + .44, [(.045, 0), (.035, .55)], 6)
            k.lat(MARBLE, x, -out + .05, H + .98, [(.30, 0), (.30, .05), (.2, .08), (.23, .2), (.19, .34), (.07, .46), (0, .5)], 12)
            k.fin(x, -out + .05, H + 1.46, .42)
    head(k, trim, m, 0, -out / 2, spring, w, rise, H - spring - .5, out, 9, 4, RICH)
    for u in (-1, 1):
        k.rosette(u * w * .36, -out - .01, H - .82, .2, -1)
    k.box(m, 0, -out / 2, H - .5, W, out, .5)
    k.box(trim, 0, -out / 2, H - .46, W + .1, out + .12, .07)
    n = max(3, round(W / .8))
    for i in range(n):
        panel(k, trim, ((i + .5) / n - .5) * W, H - .36, W / n - .08, .26, -out, -1, .03, .018, VINES)
    k.box(trim, 0, -out / 2, H - .05, W + .14, out + .16, .09)
    for i in range(n):
        k.batt(m, ((i + .5) / n - .5) * W, -out + .12, H + .04, W / n * .96, .52, .16)
    leaves(k, 0, w * .97, spring + .1, .1, 0, open_)


def roof(k, x0, x1, y0, y1, z, m=PLASTER, t=.22):
    k.box(m, (x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, t)


def steps(k, x, y, r, h, w=2.4, m=MARBLE, n=3, out=0.):
    """Steps down from a floor h high whose edge is out metres in front of x, y; along -y before turning by r."""
    with moved(k, x, y, r):
        for i in range(n):
            k.box(m, 0, -out - .17 - .34 * i, -.05, w, .36, .05 + h * (n - i) / (n + 1))


def ring(c, k):
    """Walls, roofs and bays of a court laid down with plan()."""
    X, Y, x0, x1, y0, y1 = c.X, c.Y, *c.i
    inner = dict(N=((x0, y1), (x1, y1)), E=((x1, y1), (x1, y0)), S=((x1, y0), (x0, y0)), W=((x0, y0), (x0, y1)))
    outer = dict(N=((-X, Y), (X, Y)), E=((X, Y), (X, -Y)), S=((X, -Y), (-X, -Y)), W=((-X, -Y), (-X, Y)))
    for s, v in c.sides.items():
        f = FAM[v[0]] if v else None
        c.tall = c.top / f['top'] if c.top and f else 1.
        storey = f['H'] * c.tall + .45 if v else 0
        L, e = math.dist(*outer[s]), 1 if s in 'NW' else -1
        lane_wall(k, *outer[s], c.high(s), c.cloth, c.base, [(L / 2 + g[1] * e, g[2], g[3], g[4]) for g in c.gates if g[0] == s])
        if not v:
            continue
        nxt = c.sides[dict(N='E', E='S', S='W', W='N')[s]]
        for n, pat in enumerate(v[1]):
            up, z = c.hf + n * storey, c.hf + n * storey + f['H'] * c.tall + .02
            side(c, k, v[0], pat, *inner[s], up, c.dep[s], not nxt)
            m = PLASTER if c.cloth == PLASTER else FLAG
            if s in 'NS':
                roof(k, -X + .3, X - .3, *((y1 - .1, Y - .3) if s == 'N' else (-Y + .3, y0 + .1)), z, m)
            else:
                roof(k, *((x1 - .1, X - .3) if s == 'E' else (-X + .3, x0 + .1)), y0 - .1, y1 + .1, z, m)
        (ax, ay), (bx, by) = inner[s]
        if any(q in v[1][0].upper() for q in 'AL') and not any(g[0] == s and abs(g[1]) < 2.5 for g in c.gates):
            steps(k, (ax + bx) / 2, (ay + by) / 2, atan2(by - ay, bx - ax), c.hf, 3, MARBLE if c.cloth == PLASTER else RED, out=EDGE_STEP)
        for i in range(2, round(math.dist((ax, ay), (bx, by)) / 4.) - 1, 3):         # grilles of the cool rooms below
            t = i * 4. / math.dist((ax, ay), (bx, by))
            if abs(t - .5) > .08 and c.hf > .5 and v[0] in 'WS':
                with moved(k, ax + (bx - ax) * t, ay + (by - ay) * t, atan2(by - ay, bx - ax)):
                    panel(k, RED, 0, .08, 1.3, .42, -EDGE_STEP, -1, .06, .04, SLATE)
                    for j in range(6):
                        k.box(RED, (j - 2.5) * .18, -EDGE_STEP - .03, .12, .035, .04, .34)


# ------------------------------------------------------------------ shared shapes: furniture, tools, tents, plants

def shape(name, *more):
    """Decorator: the function draws 'Quarter <name>'; more = arguments for it."""
    def keep(f):
        SHAPES['Quarter ' + name] = lambda k: f(k, *more)
        return f
    return keep


def cloth(k, m, at, nu=8, nv=6, edge=None):
    """A sheet of cloth from a function of u and v (0 to 1), with a coloured hem."""
    i = len(k.F)
    g = [[at(u / nu, v / nv) for u in range(nu + 1)] for v in range(nv + 1)]
    skin(k, m, g)
    k.smooth[id(k.F)].append((i, len(k.F)))
    if edge:
        for row in (g[0], g[-1], [r[0] for r in g], [r[-1] for r in g]):
            for a, c in zip(row, row[1:]):
                k.rod(edge, a, c, .02, n=4)


def bolster(k, m, x, y, z, L, r, along='x'):
    d = (L / 2, 0) if along == 'x' else (0, L / 2)
    k.rod(m, (x - d[0], y - d[1], z + r), (x + d[0], y + d[1], z + r), r, n=10)
    for s in (-1, 1):
        k.oval(GILT, x + s * d[0], y + s * d[1], z + r, r * .9, r * .9, r * .9, 8)


@shape('Swing')
def _(k):
    """Hangs from the ceiling of a white arcade, 4.2 m up."""
    for x in (-.95, .95):
        for y in (-.36, .36):
            k.rod(CRIMSON, (x, y, .55), (x * .96, y * .7, 4.25), .022, n=5)
            for h in (1.3, 2.4, 3.5):
                k.oval(GILT, x * (1 - .04 * (h - .55) / 3.7), y * (1 - .3 * (h - .55) / 3.7), h, .045, .045, .06, 6)
        k.box(WOOD, x, 0, .5, .09, .86, .08)
        for j in range(5):
            k.lat(WOOD, x, -.3 + .15 * j, .58, [(.02, 0), (.028, .1), (.016, .2), (.022, .3)], 6)
        k.box(GILT, x, 0, .88, .06, .8, .04)
    k.box(WOOD, 0, 0, .48, 2.0, .8, .07)
    k.box(CRIMSON, 0, 0, .55, 1.8, .74, .12)
    bolster(k, SAFFRON, 0, .3, .66, 1.3, .13)
    for x in (-.6, .6):
        bolster(k, INDIGO, x, 0, .66, .5, .1, 'y')


@shape('Divan', CRIMSON, SAFFRON)
@shape('Divan blue', INDIGO, WHITE)
def _(k, m, trim):
    rug(k, 0, -.3, 0, 3.6, 2.8)
    for x in (-1.05, 1.05):
        for y in (-.6, .6):
            k.lat(WOOD, x, y, .02, [(.09, 0), (.11, .06), (.05, .16), (.10, .3), (.10, .36)], 8)
    k.box(WOOD, 0, 0, .32, 2.3, 1.4, .1)
    k.box(m, 0, 0, .42, 2.2, 1.32, .13)
    k.box(trim, 0, -.67, .38, 2.24, .03, .12)
    bolster(k, trim, 0, .5, .55, 1.5, .17)
    for x in (-.85, .85):
        bolster(k, m, x, .05, .55, .7, .13, 'y')
    k.lat(COPPER, 1.35, -.9, .02, [(.2, 0), (.22, .03), (.06, .08), (.05, .2), (.16, .28), (.18, .32), (0, .3)], 12)


@shape('Roof bed')
def _(k):
    """A string bed under a mosquito canopy for the hot nights."""
    for x in (-.95, .95):
        for y in (-.5, .5):
            k.lat(WOOD, x, y, 0, [(.05, 0), (.06, .1), (.035, .2), (.055, .42), (.055, .5)], 8)
            k.rod(WOOD, (x, y, .5), (x, y, 2.0), .02, n=5)
    for y in (-.5, .5):
        k.rod(WOOD, (-.95, y, .42), (.95, y, .42), .04, n=6)
    k.box(CREAM, 0, 0, .42, 1.86, .96, .07)
    k.box(WHITE, 0, 0, .49, 1.7, .9, .06)
    bolster(k, CRIMSON, -.72, 0, .54, .7, .1, 'y')
    cloth(k, WHITE, lambda u, v: ((u - .5) * 1.96, (v - .5) * 1.06, 2.0 - .10 * sin(pi * u) * sin(pi * v)), 6, 4, SAFFRON)


@shape('Awning red', CRIMSON, CREAM)
@shape('Awning blue', INDIGO, SAFFRON)
@shape('Awning gold', SAFFRON, CRIMSON)
def _(k, m, trim):
    """Cloth on four silvered poles, 6 by 4.5 m, with a scalloped hanging border."""
    for x in (-3, 3):
        for y in (-2.25, 2.25):
            k.lat(GILT, x, y, 0, [(.09, 0), (.07, .08), (.035, .12), (.03, 2.75), (.06, 2.8), (.03, 2.86)], 8)
            k.fin(x, y, 2.85, .3)
            k.rod(CREAM, (x, y, 2.75), (x * 1.35, y * 1.42, 0), .012, n=4)
    def at(u, v): return (u - .5) * 6, (v - .5) * 4.5, 2.78 - .26 * sin(pi * u) * sin(pi * v)
    cloth(k, m, at, 10, 8, trim)
    for r in range(3):
        cloth(k, trim, lambda u, v, r=r: (lambda p: (p[0], p[1], p[2] + .012))(at(.12 + .28 * r + u * .2, .15 + .7 * v)), 3, 8)
    for (px, py), (qx, qy) in zip(((0, 0), (1, 0), (1, 1), (0, 1)), ((1, 0), (1, 1), (0, 1), (0, 0))):
        n = 12 if py == qy else 9
        for i in range(n):
            a, c = (at(px + (qx - px) * t, py + (qy - py) * t) for t in (i / n, (i + 1) / n))
            low = tuple((u + v) / 2 - (0, 0, .42)[j] for j, (u, v) in enumerate(zip(a, c)))
            k.face(trim if i % 2 else m, a, c, (c[0], c[1], c[2] - .22), low)
            k.face(trim if i % 2 else m, a, low, (a[0], a[1], a[2] - .22))


@shape('Chhatri', PLASTER)
@shape('Chhatri red', PALE)
def _(k, m):
    k.box(m, 0, 0, 0, 3.5, 3.5, .3)
    with moved(k, z=.3):
        k.kiosk(m, 0, 0, 0, 1.6)


@shape('Bangla small', 5 * G, 4 * G, 2.5, PLASTER)
@shape('Bangla gilt', 9 * G, 5 * G, 3.2, COPPER)
def _(k, L, W, H, top):
    k.box(MARBLE, 0, 0, 0, L + .9, W + .9, .3)
    with moved(k, z=.3):
        pavilion(k, MARBLE, top, L, W, 3, H, 1.25 if L > 6 else .95, .15 if L > 6 else .11, lobes=9 if L > 6 else 7)


@shape('Baradari')
def _(k):
    """Garden house of 12 openings, 12 by 9 gaz, flat roof with a small Bengal kiosk."""
    L, W, H = 12 * G, 9 * G, 3.6
    for s in (-1, 1):
        for n, w0, turn, off in ((4, L, 0, W / 2), (3, W, pi / 2, L / 2)):
            for i in range(n):
                w = w0 / n
                with moved(k, *(((i + .5 - n / 2) * w, s * off) if not turn else (s * off, (i + .5 - n / 2) * w)), turn):
                    head(k, PLASTER, MARBLE, 0, 0, 2.25, w - .4, .95, H - 2.25, .34, 7, 4, RICH)
                    k.box(PLASTER, 0, 0, H, w, .42, .16)
                with moved(k, *(((i + .5 - n / 2) * w, s * off) if not turn else (s * off, (i + .5 - n / 2) * w)), (0 if s < 0 else pi) if not turn else s * pi / 2):
                    eave(k, PLASTER, OCHRE, w, H + .3, -.18, 1.0, .34, 1.2)
                    crest(k, PLASTER, w, H + .16, .72, 0, 3, .2)
    spots = {(round((i - 2) * L / 4, 3), s * W / 2) for i in range(5) for s in (-1, 1)} | {(s * L / 2, round((i - 1.5) * W / 3, 3)) for i in range(4) for s in (-1, 1)}
    for x, y in sorted(spots):
        post(k, MARBLE, x, y, 0, 2.27, .16, 10)
        k.box(PLASTER, x, y, 2.25, .4, .4, H - 2.25)
    k.box(PLASTER, 0, 0, H, L, W, .2)
    k.star_tile(0, 0, H - .01, 1.3, GILT, K.la)
    rug(k, 0, 0, .005, 5.2, 3.8)


@shape('Fountain')
def _(k): k.fountain(0, 0, 0, .85, MARBLE, 16)


@shape('Flower jar')
def _(k):
    jar(k, INDIGO, 0, 0, 0, .8, 14)
    k.lat(WHITE, 0, 0, .3, [(.275, 0), (.282, .03), (.275, .06)], 14)
    with moved(k, 0, 0, 0, .72):
        k.bouquet(0, 0, 0, .9, 0)


@shape('Jars')
def _(k):
    for x, y, h, m in ((0, 0, .95, RED), (.62, .1, .7, RED), (.3, .55, .8, OCHRE), (-.5, .35, .55, COPPER), (-.35, -.35, .4, COPPER)):
        jar(k, m, x, y, 0, h)


@shape('Baskets')
def _(k):
    for x, y, r, m in ((0, 0, .42, SAFFRON), (.9, .1, .38, CRIMSON), (.4, .75, .4, K.leaf[1]), (-.7, .5, .36, WHITE), (-.65, -.4, .3, SILK[8])):
        k.lat(OCHRE, x, y, 0, [(r * .7, 0), (r, .3), (r * 1.05, .33), (r * .95, .33), (r * .9, .26)], 12, .03)
        k.oval(m, x, y, .27, r * .9, r * .9, .2, 10)


@shape('Cloth rolls')
def _(k):
    k.box(WOOD, 0, 0, 0, 2.4, 1.0, .3)
    for i in range(8):
        k.rod(SILK[i], (-1.0 + .28 * i, -.42, .42), (-1.0 + .28 * i, .42, .42), .13, n=9)
    for i in range(7):
        k.rod(SILK[(i * 3 + 1) % 8], (-.86 + .28 * i, -.40, .65), (-.86 + .28 * i, .40, .65), .12, n=9)
    for i in range(3):
        k.box(SILK[(5, 3, 1)[i]], .2 + .5 * i, 0, .76, .42, .6, .10)


@shape('Bales')
def _(k):
    for x, y, z, w, m in ((0, 0, 0, 1.1, CREAM), (1.25, .1, 0, 1.0, WHITE), (.55, .05, .72, 1.05, CREAM), (-.1, 1.1, 0, .9, SILK[8]), (1.1, 1.15, 0, 1., CREAM)):
        k.lat(m, x, y, z, [(w * .4, 0), (w * .54, .08), (w * .57, .36), (w * .54, .64), (w * .4, .72), (0, .74)], 8, 0, .8)
        for u in (-.25, .25):
            k.box(WOOD, x + u * w, y, z + .02, .035, w * .84, .70)


@shape('Loom')
def _(k):
    """Pit loom with a cloth half woven: warp stretched low to a post, heddles hung from a frame."""
    k.box(SLATE, 0, -1.0, .01, 1.3, .8, .02)
    for x in (-.85, .85):
        k.box(WOOD, x, -.4, 0, .1, .1, 1.9)
        k.box(WOOD, x, .5, 0, .1, .1, 1.9)
        k.box(WOOD, x, .05, 1.84, .1, 1.1, .1)
        k.box(WOOD, x, -.62, 0, .12, .12, .5)
    for y, z, r in ((-.62, .46, .09), (3.6, .42, .06)):
        k.rod(WOOD, (-1.0, y, z), (1.0, y, z), r, n=8)
    for x in (-.8, .8):
        k.box(WOOD, x, 3.6, 0, .09, .09, .6)
    for y, z in ((.0, 1.8), (.28, 1.8)):
        k.rod(WOOD, (-.95, y, z), (.95, y, z), .035, n=6)
        k.box(CREAM, 0, y, .28, 1.35, .02, .55)
        for x in (-.6, .6):
            k.rod(CREAM, (x, y, .8), (x, y, 1.8), .01, n=4)
        k.box(WOOD, 0, y, .8, 1.4, .04, .05)
    k.box(WOOD, 0, -.2, .36, 1.6, .06, .28)
    k.face(CRIMSON, (-.62, -.62, .55), (.62, -.62, .55), (.62, -.2, .5), (-.62, -.2, .5))
    for u in (-.42, 0, .42):
        k.face(GILT, (u - .06, -.62, .556), (u + .06, -.62, .556), (u + .06, -.2, .506), (u - .06, -.2, .506))
    for i in range(16):
        x = (i - 7.5) * .08
        k.face(CREAM if i % 3 else SAFFRON, (x - .012, -.2, .5), (x + .012, -.2, .5), (x + .012, 3.6, .48), (x - .012, 3.6, .48))
    for i in range(3):
        k.lat(SILK[(0, 1, 5)[i]], .95, -1.2 + .22 * i, 0, [(.08, 0), (.09, .14), (.03, .2), (0, .2)], 7)


@shape('Warp', 0)
@shape('Warp dark', 2)
def _(k, c):
    """The long warp stretched and brushed in the open, 14 m on forked sticks."""
    a, d = SILK[c + 1], SILK[(c * 2 + 6) % 10]
    for i in range(8):
        y = -7 + 2 * i
        for s in (-1, 1):
            k.rod(WOOD, (s * .55, y + s * .3, 0), (s * .1, y - s * .06, 1.14), .025, n=5)
        k.rod(WOOD, (-.65, y, 1.0), (.65, y, 1.0), .02, n=5)
    for i in range(20):
        x = (i - 9.5) * .056
        for j in range(7):
            p, q = -7 + 2 * j, -5 + 2 * j
            k.face(a if i % 5 else d, (x - .016, p, 1.02), (x + .016, p, 1.02), (x + .016, (p + q) / 2, .96), (x - .016, (p + q) / 2, .96))
            k.face(a if i % 5 else d, (x - .016, (p + q) / 2, .96), (x + .016, (p + q) / 2, .96), (x + .016, q, 1.02), (x - .016, q, 1.02))
    for s in (-1, 1):
        k.box(WOOD, 0, 7.4 * s, 0, .12, .12, 1.1)
        k.rod(CREAM, (0, 7.4 * s, 1.02), (0, 7.0 * s, 1.02), .02, n=4)


@shape('Spinning wheel')
def _(k):
    k.box(WOOD, 0, 0, .04, 1.1, .16, .06)
    for s in (-1, 1):
        k.box(WOOD, -.3, s * .12, .08, .06, .04, .6)
    for s in (-1, 1):
        for i in range(12):
            a, c = i * math.tau / 12, (i + 1) * math.tau / 12
            k.rod(WOOD, (-.3 + .38 * cos(a), s * .06, .62 + .38 * sin(a)), (-.3 + .38 * cos(c), s * .06, .62 + .38 * sin(c)), .016, n=4)
            if i % 2:
                k.rod(WOOD, (-.3, s * .06, .62), (-.3 + .38 * cos(a), s * .06, .62 + .38 * sin(a)), .012, n=4)
    k.rod(COPPER, (.46, -.2, .3), (.46, .2, .3), .015, n=4)
    k.box(WOOD, .46, 0, .08, .05, .2, .26)
    k.lat(WHITE, .8, .4, 0, [(.2, 0), (.3, .12), (.26, .24), (0, .32)], 9, .05)


@shape('Dye rack', (0, 1, 6, 3))
@shape('Dye rack blue', (5, 7, 2, 6))
@shape('Dye rack mixed', (1, 9, 4, 0))
def _(k, cs):
    """Bamboo frame 3.6 m high with lengths of dyed cloth thrown over it."""
    for x in (-3.6, 0, 3.6):
        for s in (-1, 1):
            k.rod(WOOD, (x, s * .8, 0), (x, -s * .08, 3.7), .045, n=6)
    for z in (3.5,):
        k.rod(WOOD, (-4.1, 0, z), (4.1, 0, z), .05, n=6)
    rng = random.Random(str(cs))
    for i, c in enumerate(cs):
        w, x0, f, b_ = 1.55, -3.55 + 1.82 * i, 2.4 + rng.uniform(-.5, .6), 1.8 + rng.uniform(-.4, .9)
        def at(u, v, x0=x0, f=f, b_=b_, w=w, i=i):
            drop, y = (f * (1 - 2 * v), -1) if v < .55 else (b_ * (v - .6) / .4, 1)      # flat over the pole, then down on both sides
            fold = (.055 * sin(u * 19 + i) + .05 * sin(v * 5 + u * 3)) * min(1., drop)
            return x0 + u * w * (1 - .04 * sin(pi * v)), y * (.06 + .06 * drop) + fold, 3.56 - drop
        cloth(k, SILK[c], at, 14, 10)


@shape('Cloth lengths', (0, 6, 1, 5))
@shape('Cloth lengths printed', (2, 3, 4, 7))
def _(k, cs):
    """Four printed lengths of 7 m laid on the ground in the sun, weighted with stones."""
    for i, c in enumerate(cs):
        x, y0 = -2.4 + 1.6 * i, -.5 * (i % 2)
        cloth(k, SILK[c], lambda u, v: (x + (u - .5) * 1.25 + .05 * sin(v * 9 + i), y0 + (v - .5) * 7, .035 + .02 * sin(u * 9 + v * 14)), 4, 12)
        for q in (-.42, .42):
            k.face(SILK[(c + 6) % 10], *[(x + q + e * .05, y0 + f * 3.4, .062) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for j in range(9):
            for q in (-.17, .17):
                k.star_tile(x + q, y0 - 2.9 + .72 * j + (.36 if q > 0 else 0), .064, .13, SILK[(c + 6) % 10], SILK[(c + 1) % 10], 5)
        for q in (-1, 1):
            for e in (-.5, .5):
                k.oval(PALE, x + e, y0 + q * 3.45, .08, .1, .08, .06, 6)


@shape('Dye vat', 5)
@shape('Dye vat red', 0)
@shape('Dye vat yellow', 1)
def _(k, c):
    k.lat(RED, 0, 0, 0, [(.95, 0), (.95, .62), (1.02, .64), (1.02, .74), (.78, .74), (.76, .5)], 18)
    k.lat(SILK[c], 0, 0, .56, [(.77, 0), (0, .004)], 18)
    k.lat(K.dirt, 0, 0, 0, [(1.35, 0), (1.2, .02), (.95, .03)], 18)
    k.rod(WOOD, (-.6, -.1, .16), (1.5, .2, 1.13), .03, n=5)         # stirring pole, resting on the rim


@shape('Timber stack')
def _(k):
    for i in range(4):
        k.box(WOOD, -1.8 + 1.2 * i, 0, 0, .15, 1.9, .14)
    for j in range(6):
        for i in range(6 - j % 2):
            k.box(WOOD if (i + j) % 3 else OCHRE, .05 * ((i * 7 + j * 3) % 5 - 2), (i - 2.5 + .5 * (j % 2)) * .31, .14 + .17 * j, 4.4 + .1 * ((i * 3 + j) % 4), .27, .13)
        for x in (-1.6, 0, 1.6):
            k.box(WOOD, x, 0, .27 + .17 * j, .07, 1.8, .04)


@shape('Logs')
def _(k):
    for y, z, r, d in ((-.62, .3, .30, .1), (0, .28, .28, -.2), (.6, .32, .32, .15), (-.3, .8, .26, -.1), (.32, .82, .27, .2)):
        k.rod(WOOD, (-2.4 + d, y, z), (2.3 + d, y, z + .02), r, r * .85, n=11)
        for s in (-2.4 + d, 2.3 + d):
            k.rod(OCHRE, (s - .01, y, z), (s + .01, y, z), r * .86, n=11)


@shape('Saw pit')
def _(k):
    k.box(SLATE, 0, 0, .012, 4.2, 1.2, .01)
    for y in (-.75, .75):
        k.box(WOOD, 0, y, 0, 4.8, .22, .2)
    for x in (-1.5, 1.5):
        k.box(WOOD, x, 0, .2, .25, 2.0, .22)
    k.box(OCHRE, 0, 0, .42, 5.2, .46, .46)
    for i in range(4):
        k.box(SLATE, -1.6, -.12 + .08 * i, .885, 2.0, .012, .006)
    k.box(K.si, -.6, .04, -.1, .28, .012, 1.9)
    for z in (-.12, 1.8):
        k.rod(WOOD, (-.6, -.3, z), (-.6, .38, z), .03, n=6)
    for i in range(9):
        k.oval(OCHRE, -1.9 + .5 * i, .95 + .12 * (i % 3), .03, .3, .22, .1, 7)


@shape('Bench')
def _(k):
    """Joiner's bench with a carved door leaf on trestles and a bow lathe beside it."""
    for x in (-1.0, 1.0):
        for s in (-1, 1):
            k.rod(WOOD, (x, s * .42, 0), (x, s * .2, .62), .04, n=5)
        k.box(WOOD, x, 0, .6, .1, .9, .08)
    k.box(WOOD, 0, 0, .68, 2.6, .95, .07)
    for i in range(3):
        for j in range(2):
            k.box(OCHRE, -.82 + .82 * i, -.21 + .42 * j, .75, .66, .32, .025)
            k.oval(WOOD, -.82 + .82 * i, -.21 + .42 * j, .775, .2, .11, .03, 8)
    for y in (1.2, 1.9):
        k.box(WOOD, 0, y, 0, 1.6, .1, .09)
    for x in (-.7, .7):
        k.box(WOOD, x, 1.55, 0, .14, .5, .5)
    k.rod(OCHRE, (-.7, 1.55, .36), (.7, 1.55, .36), .075, n=8)
    for x in (-.35, 0, .35):
        k.rod(CRIMSON, (x - .06, 1.55, .36), (x + .06, 1.55, .36), .095, n=8)
    for i in range(7):
        k.oval(OCHRE, -1.2 + .37 * i, .8 + .1 * (i % 2), .02, .16, .12, .05, 6)


@shape('Kiln')
def _(k):
    """Updraught kiln 3.4 m across with a stoke hole and stacked pots."""
    i = len(k.F)
    k.lat(RED, 0, 0, 0, [(1.75, 0), (1.7, .9), (1.62, 1.5), (1.35, 2.1), (.9, 2.6), (.55, 2.8), (.5, 3.2), (.42, 3.2), (.42, 2.9)], 24)
    k.lat(SLATE, 0, 0, 2.95, [(.43, 0), (0, 0)], 24)
    for h, r in ((.5, 1.74), (1.0, 1.71), (1.5, 1.64)):
        k.lat(OCHRE, 0, 0, h, [(r, 0), (r + .05, .03), (r, .06)], 24)
    head(k, RED, RED, 0, -1.6, .55, .8, .42, .55, .5, 0, 4)
    for s in (-1, 1):
        k.box(RED, s * .6, -1.6, 0, .42, .5, 1.1)
    k.box(SLATE, 0, -1.42, 0, .84, .1, .98)
    for j in range(7):
        jar(k, (RED, OCHRE)[j % 2], 1.6 + .42 * (j % 4), -1.7 + .45 * (j // 4), 0, .5, 9)
    for j in range(6):
        k.rod(WOOD, (-2.6 + .05 * j, -1.6 + .13 * (j % 3), .08 + .12 * (j // 3)), (-1.3 + .04 * j, -1.75 + .13 * (j % 3), .08 + .12 * (j // 3)), .06, n=5)


@shape('Forge')
def _(k):
    """Goldsmith's hearth: raised fire with hood and flue, bellows, anvil on a block, tools."""
    k.box(RED, 0, 0, 0, 1.6, 1.1, .7)
    k.box(SLATE, 0, -.1, .7, 1.2, .7, .03)
    for i in range(8):
        k.oval(SLATE if i % 3 else CRIMSON, -.3 + .2 * (i % 4), -.2 + .2 * (i // 4), .76, .1, .1, .07, 6)
    for s in (-1, 1):
        k.box(PLASTER, s * .72, .3, .7, .16, .5, .9)
    skin(k, PLASTER, [[(-.85, -.4, 1.6), (.85, -.4, 1.6), (.85, .55, 1.6), (-.85, .55, 1.6)], [(-.25, .1, 2.5), (.25, .1, 2.5), (.25, .5, 2.5), (-.25, .5, 2.5)]], True)
    k.box(PLASTER, 0, .3, 2.5, .5, .4, 1.5)
    for s in (-1, 1):
        k.lat(VELVET, -1.2, .1 + s * .28, .1, [(.05, 0), (.24, .08), (.2, .2), (.24, .32), (.18, .44), (.05, .5)], 10)
    k.rod(COPPER, (-1.05, 0, .3), (-.75, 0, .62), .035, n=6)
    k.lat(WOOD, 1.35, -.5, 0, [(.24, 0), (.22, .45), (0, .45)], 10)
    k.box(K.si, 1.35, -.5, .45, .3, .16, .12)
    k.rod(K.si, (1.5, -.5, .52), (1.72, -.5, .54), .05, .015, n=6)
    k.box(WOOD, 1.2, .5, 0, .8, .5, .4)
    for i in range(5):
        k.lat(GILT if i % 2 else COPPER, .92 + .14 * i, .5, .4, [(.05, 0), (.06, .06), (.02, .1), (.03, .16), (0, .16)], 8)


@shape('Painting desk')
def _(k):
    """Low writing desk on a mat, folios, shell cups of colour, a cushion."""
    rug(k, 0, 0, 0, 2.2, 1.7)
    k.face(WOOD, (-.42, -.1, .24), (.42, -.1, .24), (.42, .42, .42), (-.42, .42, .42))
    for x in (-.4, .4):
        k.box(WOOD, x, .16, .02, .04, .5, .24)
    k.face(CREAM, (-.24, -.04, .272), (.24, -.04, .272), (.24, .36, .41), (-.24, .36, .41))
    k.face(FLORA, (-.19, .0, .29), (.19, .0, .29), (.19, .32, .40), (-.19, .32, .40), uv=True)
    k.oval(CRIMSON, 0, -.5, .12, .36, .3, .13, 10)
    for i in range(7):
        k.oval(SILK[(0, 1, 5, 2, 6, 3, 9)[i]], .62 + .13 * (i % 3), .1 + .13 * (i // 3), .05, .05, .05, .035, 7)
    k.box(WOOD, -.75, .3, .02, .4, .6, .14)
    k.box(CREAM, -.75, .3, .16, .32, .46, .07)


@shape('Paper line')
def _(k):
    """Marbled and sized sheets hung to dry."""
    for x in (-2.4, 2.4):
        k.rod(WOOD, (x, 0, 0), (x, 0, 2.1), .04, n=6)
        k.rod(WOOD, (x, -.5, 0), (x, 0, 1.0), .025, n=5)
    k.rod(CREAM, (-2.4, 0, 2.0), (2.4, 0, 2.0), .008, n=4)
    for i in range(8):
        x, t = -2.0 + .57 * i, .06 * sin(i * 2.1)
        m = (CREAM, WHITE, SILK[7], SAFFRON)[i % 4]
        for s in (-1, 1):
            k.face(m, (x - .2, 0, 2.0), (x + .2, 0, 2.0), (x + .2, s * .05 + t, 1.36), (x - .2, s * .05 + t, 1.36))


@shape('Embroidery frame', 3)
@shape('Embroidery frame white', 6)
def _(k, c):
    """Cloth laced on a horizontal frame at the height of someone sitting on the floor, gold thread work half done."""
    rug(k, 0, 0, 0, 3.6, 2.6)
    for x in (-1.3, 1.3):
        k.rod(WOOD, (x, -.62, .5), (x, .62, .5), .04, n=6)
        for y in (-.5, .5):
            k.box(WOOD, x, y, 0, .07, .07, .5)
    for y in (-.55, .55):
        k.rod(WOOD, (-1.45, y, .5), (1.45, y, .5), .045, n=7)
    k.box(SILK[c], 0, 0, .48, 2.4, 1.0, .012)
    for i in range(3):
        k.star_tile(-.8 + .55 * i, 0, .4935, .24, GILT, SILK[(0, 1, 5)[i]])
        k.star_tile(-.8 + .55 * i, .36, .4935, .1, GILT, GILT)
        k.star_tile(-.8 + .55 * i, -.36, .4935, .1, GILT, GILT)
    for i in range(4):
        k.oval((CRIMSON, INDIGO)[i % 2], -.9 + .6 * i, -.95 if i % 2 else .95, .1, .3, .24, .1, 8)


@shape('Shoe bench')
def _(k):
    k.box(WOOD, 0, 0, 0, 2.6, .8, .12)
    for j in range(2):
        k.box(WOOD, 0, .3 + .12 * j, .12 + .3 * j, 2.4, .26, .04)
        for i in range(7):
            for s in (-1, 1):
                x = -1.05 + .3 * i + s * .055
                k.oval((CRIMSON, GILT, SILK[2], VELVET)[(i + j) % 4], x, .3 + .12 * j, .19 + .3 * j, .045, .12, .035, 5)
                k.rod(GILT, (x, .19 + .12 * j, .19 + .3 * j), (x, .16 + .12 * j, .26 + .3 * j), .014, .004, n=4)
    for x, m in ((-.9, SILK[8]), (-.3, CRIMSON), (.5, SILK[8])):
        k.box(m, x, -.25, .12, .45, .35, .02)
    k.lat(WOOD, 1.0, -.25, .12, [(.12, 0), (.12, .3), (0, .3)], 9)


@shape('Tent state')
def _(k):
    """The commander's tent, 12 by 7 gaz: two poles, striped roof, scalloped border, side walls rolled up in front."""
    L, W, e, h = 12 * G, 7 * G, 2.2, 4.8
    def at(u, v):
        x, y = (u - .5) * (L + 1.2), (v - .5) * (W + 1.2)
        ridge = max(0., 1 - abs(y) / (W / 2 + .6)) ** 1.25
        ends = min(1., (L / 2 + .6 - abs(x)) / 2.6)
        return x, y, e + (h - e) * ridge * max(0., ends) ** .85 - .16 * sin(pi * max(0., ends)) * ridge ** .5
    n = 18
    g = [[at(u / n, v / 12) for u in range(n + 1)] for v in range(13)]
    for i in range(n):
        s = len(k.F)
        skin(k, CRIMSON if i % 2 else CREAM, [r[i:i + 2] for r in g])
        k.smooth[id(k.F)].append((s, len(k.F)))
    rim = [*g[0], *[r[-1] for r in g[1:]], *g[-1][::-1][1:], *[r[0] for r in g[::-1][1:]]]
    for i, (a, c) in enumerate(zip(rim, rim[1:])):
        low = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, e - .55)
        k.face(INDIGO if i % 2 else SAFFRON, a, c, (c[0], c[1], e - .28), low)
        k.face(INDIGO if i % 2 else SAFFRON, a, low, (a[0], a[1], e - .28))
    for x in (-L / 4 - .3, L / 4 + .3):
        k.rod(WOOD, (x, 0, 0), (x, 0, h + .2), .07, n=8)
        k.fin(x, 0, h + .05, .7)
    for x in [(i / 4 - .5) * L for i in range(5)]:
        for y in (-W / 2, W / 2):
            k.rod(GILT, (x, y, 0), (x, y, e + .5), .035, n=6)
            k.rod(CREAM, (x, y * 1.16, e), (x * 1.06, y * 1.9, 0), .014, n=4)
            k.rod(WOOD, (x * 1.06, y * 1.9, .25), (x * 1.06, y * 1.93, -.1), .03, n=4)
    def fold(p, q, n, z1):                                          # hanging cloth walls with folds
        d = Vector((q[0] - p[0], q[1] - p[1])).normalized()
        cloth(k, CREAM, lambda u, v: (p[0] + (q[0] - p[0]) * u - d.y * .06 * sin(u * n * 2.5), p[1] + (q[1] - p[1]) * u + d.x * .06 * sin(u * n * 2.5), v * z1), n * 3, 2)
    fold((-L / 2, W / 2), (L / 2, W / 2), 9, e + .3)
    for s in (-1, 1):
        fold((s * L / 2, -W / 2), (s * L / 2, W / 2), 5, e)
        fold((s * L / 2, -W / 2), (s * L / 4, -W / 2), 3, e)
    rug(k, 0, 0, .01, L - 1, W - .8)
    k.box(CRIMSON, 0, 1.4, .02, 3.2, 1.8, .22)
    bolster(k, SAFFRON, 0, 2.1, .24, 2.2, .2)


@shape('Tent ridge', CREAM, CRIMSON)
@shape('Tent ridge blue', CREAM, INDIGO)
@shape('Tent ridge brown', SILK[8], SAFFRON)
def _(k, m, trim):
    """Guard tent: ridge pole, sagging roof, cloth ends, one flap tied back."""
    L, W, h = 5.2, 4.0, 2.7
    def at(u, v):
        t = abs(v - .5) * 2
        return (u - .5) * L * (1 + .05 * t), (v - .5) * W, h - (h - .55) * t ** .86 - .1 * sin(pi * u) * t * (1.4 - .8 * t)      # no sag over the ridge pole
    cloth(k, m, at, 10, 10, trim)
    for v in (.12, .88):
        cloth(k, trim, lambda u, w, v=v: (lambda p: (p[0], p[1], p[2] + .012))(at(u, v - .04 + .08 * w)), 10, 1)
    for s in (-1, 1):
        x = s * L / 2
        k.rod(WOOD, (x * .96, 0, 0), (x * .96, 0, h + .25), .05, n=6)
        k.fin(x * .96, 0, h + .2, .35)
        for q in (-1, 1):
            if s < 0 and q < 0:
                k.face(m, (x, 0, h - .1), (x, q * .25, h - .35), (x + .1, q * W * .48, .3), (x, q * W * .30, h * .52))
            else:
                k.face(m, (x, 0, h - .05), (x + .06, q * .03, 0), (x * 1.04, q * W / 2, 0), (x * 1.05, q * W / 2, .52))
        k.rod(CREAM, (x * .96, 0, h), (x * 1.75, 0, 0), .012, n=4)
        for t in (-.8, 0, .8):
            k.rod(CREAM, (t * L / 2, s * W / 2, .56), (t * L / 2, s * W * .78, 0), .012, n=4)
    k.rod(WOOD, (-L / 2, 0, h - .04), (L / 2, 0, h - .04), .035, n=5)
    k.box(SILK[2], .6, .7, .02, 2.0, .8, .1)
    k.box(SILK[3], .6, -.7, .02, 2.0, .8, .1)


@shape('Tent bell')
def _(k):
    """Round tent on one pole."""
    n, prof = 24, ((.06, 3.5), (.45, 2.75), (1.1, 2.2), (1.9, 1.8), (2.35, 1.62))
    for i in range(n):
        a, c = i * math.tau / n, (i + 1) * math.tau / n
        m = CREAM if i % 3 else SAFFRON
        for (r, z), (s, y) in zip(prof, prof[1:]):
            k.face(m, (r * cos(a), r * sin(a), z), (r * cos(c), r * sin(c), z), (s * cos(c), s * sin(c), y), (s * cos(a), s * sin(a), y))
        q = (a + c) / 2
        k.face(CRIMSON, (2.35 * cos(a), 2.35 * sin(a), 1.62), (2.35 * cos(c), 2.35 * sin(c), 1.62), (2.36 * cos(q), 2.36 * sin(q), 1.28))
        if i not in (17, 18, 19):
            f = .05 * (-1) ** i
            k.face(CREAM, ((2.3 + f) * cos(a), (2.3 + f) * sin(a), 0), ((2.3 - f) * cos(c), (2.3 - f) * sin(c), 0), (2.3 * cos(c), 2.3 * sin(c), 1.64), (2.3 * cos(a), 2.3 * sin(a), 1.64))
        if i % 3 == 0:
            k.rod(CREAM, (2.35 * cos(a), 2.35 * sin(a), 1.62), (3.6 * cos(a), 3.6 * sin(a), 0), .012, n=4)
    k.rod(WOOD, (0, 0, 0), (0, 0, 3.7), .06, n=7)
    k.fin(0, 0, 3.55, .5)
    k.lat(VELVET, 0, 0, .01, [(2.1, 0), (2.1, .03), (0, .03)], 24)


@shape('Cloth screen')
def _(k):
    """A piece of the cloth wall that closes a camp: 6 gaz long, 1.9 m high, red with an arch pattern, on bamboo."""
    L = 6 * G
    for i in range(4):
        x = -L / 2 + i * L / 3
        k.rod(WOOD, (x, .03, 0), (x, .03, 2.05), .03, n=5)
        k.oval(GILT, x, .03, 2.08, .05, .05, .07, 6)
    for i in range(6):
        x, w = -L / 2 + (i + .5) * L / 6, L / 6
        k.box(CRIMSON, x, 0, .06, w, .02, 1.84)
        pts = k.ogee(w * .72, .34, 5, 3)
        for s in (-1, 1):
            k.face(SAFFRON, (x - w * .34, s * .014, .3), (x + w * .34, s * .014, .3), (x + w * .34, s * .014, 1.2), (x - w * .34, s * .014, 1.2))
            for a, c in zip(pts, pts[1:]):
                k.face(SAFFRON, (x + a[0] * .94, s * .014, 1.2 + max(0, a[1])), (x + c[0] * .94, s * .014, 1.2 + max(0, c[1])), (x, s * .014, 1.2))
            k.face(CRIMSON, (x - .03, s * .02, .4), (x + .03, s * .02, .4), (x + .03, s * .02, 1.0), (x - .03, s * .02, 1.0))
            k.oval(CRIMSON, x, s * .015, 1.05, .14, .012, .14, 8)
    for z in (.02, 1.82):
        k.box(INDIGO, 0, 0, z, L, .03, .12)


@shape('Weapon rack')
def _(k):
    for x in (-1.3, 1.3):
        k.rod(WOOD, (x, -.4, 0), (x, 0, 1.5), .04, n=5)
        k.rod(WOOD, (x, .4, 0), (x, 0, 1.5), .04, n=5)
    k.rod(WOOD, (-1.45, 0, 1.45), (1.45, 0, 1.45), .04, n=6)
    for i in range(9):
        x = -1.15 + .28 * i
        k.rod(WOOD, (x, -.35, 0), (x + .02, .16, 2.7), .018, n=5)
        k.lat(K.si, x + .02, .16, 2.68, [(.03, 0), (.045, .06), (0, .34)], 5)
        k.oval(CRIMSON, x + .02, .15, 2.62, .05, .05, .09, 6)
    for i in range(3):
        with moved(k, -.8 + .8 * i, -.36, 0, .62):
            for a, c, r0, r1 in ((0, .05, .31, .27), (.05, .10, .27, .16), (.10, .12, .16, 0)):
                ring_ = [[(r * cos(t * math.tau / 14), -y, r * sin(t * math.tau / 14)) for t in range(14)] for r, y in ((r0, a), (r1, c))]
                skin(k, SLATE if a == 0 else VELVET, ring_, True)
            for q in range(4):
                k.oval(GILT, .13 * cos(q * pi / 2 + .8), -.1, .13 * sin(q * pi / 2 + .8), .035, .03, .035, 6)


@shape('Standard')
def _(k):
    k.rod(WOOD, (0, 0, 0), (0, 0, 6.6), .06, .04, n=7)
    k.lat(RED, 0, 0, 0, [(.5, 0), (.5, .2), (.32, .24), (.32, .44), (0, .44)], 8)
    k.fin(0, 0, 6.5, .7)
    cloth(k, SILK[2], lambda u, v: (.05 + 2.2 * u, .16 * sin(u * 6 + v), 6.3 - 1.5 * v * (1 - .85 * u) - .75 * u + .2 * u * u), 10, 5, GILT)


@shape('Hearth')
def _(k):
    for i in range(3):
        a = i * math.tau / 3
        k.box(RED, .3 * cos(a), .3 * sin(a), 0, .22, .22, .24)
    k.lat(SLATE, 0, 0, .24, [(.12, 0), (.36, .1), (.40, .26), (.32, .4), (.37, .44), (.34, .44), (.28, .3)], 14)
    k.lat(SLATE, 0, 0, .01, [(.42, 0), (0, .04)], 10)
    for i in range(5):
        k.rod(WOOD, (.9, -.4 + .14 * i, .06), (1.8, -.35 + .14 * i, .06 + .02 * (i % 2)), .05, n=5)
    jar(k, COPPER, -.9, .2, 0, .55, 10)
    jar(k, RED, -.8, -.4, 0, .6, 10)
    k.lat(COPPER, -1.3, -.1, 0, [(.24, 0), (.3, .1), (.31, .12), (.25, .1)], 12)


@shape('Drums')
def _(k):
    for x, r in ((-.62, .5), (.62, .44)):
        k.lat(COPPER, x, 0, .16, [(.12, 0), (r * .7, .14), (r, .42), (r * 1.02, .62)], 18)
        k.lat(CREAM, x, 0, .77, [(r * 1.02, 0), (0, .02)], 18)
        for i in range(12):
            a = i * math.tau / 12
            k.rod(CRIMSON, (x + r * cos(a), r * sin(a), .76), (x + .3 * r * cos(a + .26), .3 * r * sin(a + .26), .2), .012, n=4)
        k.lat(WOOD, x, 0, 0, [(.34, 0), (.3, .06), (.26, .2)], 10)


@shape('Saddle rack')
def _(k):
    for x in (-1.5, 1.5):
        for s in (-1, 1):
            k.rod(WOOD, (x, s * .42, 0), (x, 0, 1.2), .045, n=5)
    k.rod(WOOD, (-1.7, 0, 1.2), (1.7, 0, 1.2), .06, n=7)
    for i, m in enumerate((CRIMSON, INDIGO, VELVET)):
        x = -1.0 + i
        cloth(k, m, lambda u, v, x=x: (x + (u - .5) * .74, sin((v - .5) * pi) * .4, 1.28 - .72 * abs(v - .5) ** 1.3 * 1.6), 3, 8, GILT)
        for s in (-1, 1):
            k.oval(WOOD, x + s * .24, 0, 1.42, .07, .2, .16, 8)
        k.oval(m, x, 0, 1.33, .26, .2, .09, 8)
        for s in (-1, 1):
            k.rod(K.si, (x, s * .38, .85), (x, s * .40, .4), .012, n=4)


def wheel(k, x, y, r, spokes=8, m=WOOD):
    """A cart wheel standing in the xz plane."""
    for i in range(16):
        a, c = i * math.tau / 16, (i + 1) * math.tau / 16
        for s in (-1, 1):
            k.face(m, *[(x + q * cos(t), y + s * .05, r + q * sin(t)) for q, t in ((r, a), (r, c), (r * .84, c), (r * .84, a))])
        k.face(SLATE, *[(x + r * cos(t), y + s * .05, r + r * sin(t)) for t, s in ((a, -1), (c, -1), (c, 1), (a, 1))])
        k.face(m, *[(x + r * .84 * cos(t), y + s * .05, r + r * .84 * sin(t)) for t, s in ((a, -1), (a, 1), (c, 1), (c, -1))])
    for i in range(spokes):
        a = i * math.tau / spokes
        k.rod(m, (x, y, r), (x + r * .86 * cos(a), y, r + r * .86 * sin(a)), .035, n=5)
    k.rod(m, (x, y - .13, r), (x, y + .13, r), .11, n=9)


@shape('Ox cart')
def _(k):
    for s in (-1, 1):
        wheel(k, 0, s * .85, .72)
        k.rod(WOOD, (-1.5, s * .55, .82), (3.2, s * .12, .7), .055, n=6)
        for i in range(8):
            k.rod(WOOD, (-1.4 + .38 * i, s * .62, .85), (-1.4 + .38 * i, s * .78, 1.6), .022, n=4)
        k.rod(WOOD, (-1.5, s * .77, 1.55), (1.4, s * .77, 1.55), .03, n=5)
    k.rod(WOOD, (0, -.9, .72), (0, .9, .72), .06, n=6)
    k.box(WOOD, -.1, 0, .82, 2.9, 1.2, .06)
    k.rod(WOOD, (3.2, -.75, .72), (3.2, .75, .72), .05, n=6)
    k.rod(WOOD, (2.7, 0, 0), (2.7, 0, .72), .04, n=5)
    for i, (x, m) in enumerate(((-.9, CREAM), (-.05, SILK[8]), (.75, CREAM))):
        k.lat(m, x, 0, .88, [(.3, 0), (.46, .1), (.46, .5), (.34, .66), (0, .7)], 9, .02, 1.1)


@shape('Covered cart')
def _(k):
    """A lady's travelling cart: domed canopy with curtains on four wheels."""
    for x, r in ((-.85, .62), (.95, .5)):
        for s in (-1, 1):
            wheel(k, x, s * .72, r)
        k.rod(WOOD, (x, -.75, r), (x, .75, r), .05, n=6)
    k.box(WOOD, 0, 0, .95, 2.9, 1.25, .1)
    k.box(CRIMSON, 0, 0, 1.05, 2.0, 1.16, .16)
    for x in (-.95, .95):
        for y in (-.54, .54):
            k.lat(GILT, x, y, 1.05, [(.05, 0), (.03, .1), (.03, 1.25), (.05, 1.3)], 7)
    for s in (-1, 1):
        cloth(k, CRIMSON, lambda u, v, s=s: (-.95 + 1.9 * u, s * (.56 + .035 * sin(u * 26)), 2.32 - 1.05 * v * (1 - .72 * sin(pi * u) ** 3)), 20, 4, GILT)
    i = len(k.F)
    skin(k, SAFFRON, [[(1.12 * cos(t * pi / 8) * cos(q * pi / 12), .68 * cos(t * pi / 8) * sin(q * pi / 12), 2.32 + .72 * sin(t * pi / 8)) for q in range(24)] for t in range(5)], True)
    k.smooth[id(k.F)].append((i, len(k.F)))
    k.fin(0, 0, 3.0, .5)
    k.rod(WOOD, (1.2, -.3, .95), (3.6, 0, .75), .05, n=6)
    k.rod(WOOD, (1.2, .3, .95), (3.6, 0, .75), .05, n=6)
    k.rod(WOOD, (3.4, -.7, .8), (3.4, .7, .8), .045, n=6)
    k.rod(WOOD, (3.0, 0, 0), (3.0, 0, .8), .035, n=5)


@shape('Litter')
def _(k):
    """A palanquin set down on its feet: lacquered box, curved roof, curtains, long carrying poles."""
    k.box(CRIMSON, 0, 0, .22, 1.9, .95, .42)
    for s in (-1, 1):
        for i in range(4):
            panel(k, GILT, -.71 + .47 * i, .28, .42, .3, s * .476, s, .03, .015, FLORA, True)
        k.rod(WOOD, (-2.7, s * .5, .62), (2.7, s * .5, .62), .05, n=8)
        for x in (-2.7, 2.7):
            k.oval(GILT, x, s * .5, .62, .1, .075, .075, 8)
        for x in (-.92, .92):
            k.lat(WOOD, x, s * .42, 0, [(.05, 0), (.08, .06), (.05, .22)], 7)
            k.lat(GILT, x, s * .44, .64, [(.04, 0), (.022, .08), (.022, .95), (.04, 1.0)], 7)
    cloth(k, CRIMSON, lambda u, v: ((u - .5) * 2.25, (v - .5) * 1.25, 1.62 + .42 * sin(pi * v) ** .8 - .22 * (2 * u - 1) ** 2), 10, 8, GILT)
    for s in (-1, 1):
        for a, e in ((-.92, -.3), (.3, .92)):
            cloth(k, SAFFRON, lambda u, v, s=s, a=a, e=e: (a + (e - a) * u, s * (.46 + .03 * sin(u * 16)), 1.64 - 1.0 * v), 9, 2)
    k.box(SAFFRON, 0, 0, .64, 1.8, .85, .1)
    bolster(k, INDIGO, -.75, 0, .74, .7, .13, 'y')


@shape('Howdah')
def _(k):
    """An elephant's howdah on a trestle, 1.4 m up, with its cloths and pads folded underneath."""
    for x in (-1.0, 1.0):
        for s in (-1, 1):
            k.rod(WOOD, (x, s * .75, 0), (x * .92, s * .5, 1.35), .06, n=6)
        k.rod(WOOD, (x, -.8, 1.35), (x, .8, 1.35), .06, n=6)
    k.box(WOOD, 0, 0, 1.38, 2.3, 1.3, .1)
    for x, L in ((.32, 1.2), (-.82, .6)):
        k.box(VELVET, x, 0, 1.48, L, 1.1, .1)
        for s in (-1, 1):
            k.box(GILT, x, s * .54, 1.48, L, .06, .55)
            for i in range(round(L / .3)):
                panel(k, COPPER, x + ((i + .5) / round(L / .3) - .5) * L, 1.54, .26, .4, s * .57, s, .03, .015, FLORA, True)
        k.box(GILT, x - L / 2, 0, 1.48, .06, 1.1, .8)
    for x in (-.2, .85):
        for y in (-.48, .48):
            k.lat(GILT, x, y, 2.0, [(.045, 0), (.025, .06), (.025, .95), (.05, 1.0)], 7)
    i = len(k.F)
    skin(k, CRIMSON, [[(.33 + .78 * cos(t * pi / 8) * cos(q * pi / 10), .66 * cos(t * pi / 8) * sin(q * pi / 10), 3.0 + .55 * sin(t * pi / 8)) for q in range(20)] for t in range(5)], True)
    k.smooth[id(k.F)].append((i, len(k.F)))
    k.fin(.33, 0, 3.5, .5)
    for i, m in enumerate((CRIMSON, SAFFRON, SILK[2])):
        k.box(m, -.1, 0, .02 + .16 * i, 1.7 - .1 * i, .95, .14)
    cloth(k, CRIMSON, lambda u, v: ((u - .5) * 1.9, (v - .5) * 1.75, 1.5 - .75 * max(0, abs(v - .5) * 2 - .74) * 3.6), 6, 14, GILT)


@shape('Trough')
def _(k):
    for y in (-.42, .42):
        k.box(RED, 0, y, 0, 3.2, .16, .72)
    for x in (-1.52, 1.52):
        k.box(RED, x, 0, 0, .16, .7, .72)
    k.box(PALE, 0, 0, .1, 2.9, .7, .1)
    k.box(WATER, 0, 0, .5, 2.9, .7, .06)
    k.box(PALE, 0, -.42, .72, 3.3, .24, .07)
    k.box(PALE, 0, .42, .72, 3.3, .24, .07)


@shape('Haystack')
def _(k):
    i, rng = len(k.F), random.Random(4)
    k.lat(OCHRE, 0, 0, 0, [(2.0, 0), (2.25, .7), (2.3, 1.4), (2.0, 2.2), (1.35, 3.0), (.6, 3.6), (0, 3.85)], 22, .02)
    k.smooth[id(k.F)].append((i, len(k.F)))
    for _j in range(420):
        a, t = rng.uniform(0, math.tau), rng.random() ** 1.3
        z = 3.7 * t
        r = 2.28 if z < 1.5 else 2.28 * max(0, 1 - ((z - 1.5) / 2.36) ** 1.7)
        p = (r * cos(a), r * sin(a), z)
        q = (r * cos(a) + rng.uniform(.05, .3) * cos(a), r * sin(a) + rng.uniform(.05, .3) * sin(a), z - rng.uniform(.1, .5))
        k.face(CREAM if _j % 3 else SAFFRON, p, (p[0] + .03, p[1] + .03, p[2]), q)
    k.rod(WOOD, (0, 0, 3.6), (0, 0, 4.5), .05, n=5)


@shape('Fodder')
def _(k):
    for i in range(3):
        for j in range(3 - i):
            k.box(K.leaf[2] if (i + j) % 2 else OCHRE, (j - (2 - i) / 2) * .9, .06 * (j % 2), .42 * i, .84, .6, .4)
            for u in (-.2, .2):
                k.box(WOOD, (j - (2 - i) / 2) * .9 + u, .06 * (j % 2), .42 * i - .005, .03, .62, .415)


@shape('Well')
def _(k):
    """Round well 4 gaz across: stone kerb, four posts, beam with pulley, bucket and wash stones."""
    k.lat(RED, 0, 0, -.02, [(2.3, 0), (2.3, .3), (1.75, .32), (1.75, .85), (1.85, .87), (1.85, .97), (1.4, .97), (1.38, -.2)], 24)
    k.lat(WATER, 0, 0, .05, [(1.4, 0), (0, .001)], 24)
    for s in (-1, 1):
        k.box(PALE, s * 1.62, 0, .95, .34, .34, 2.3)
        k.box(RED, s * 1.62, 0, .95, .44, .44, .25)
        with moved(k, s * 1.62, 0, s * pi / 2, 3.2):
            corbel(k, RED, 0, 0, 0, .55, .45, .2)
    k.box(PALE, 0, 0, 3.2, 4.0, .3, .26)
    k.rod(WOOD, (-1.5, 0, 2.9), (1.5, 0, 2.9), .035, n=8)           # axle from post to post, the drum on it
    k.rod(WOOD, (-.28, 0, 2.9), (.28, 0, 2.9), .16, n=12)
    for s in (-1, 1):
        k.rod(OCHRE, (s * .28, 0, 2.9), (s * .285, 0, 2.9), .16, .01, n=12)
    k.rod(CREAM, (0, -.165, 2.9), (0, -.165, .5), .014, n=4)
    jar(k, COPPER, 0, -.165, .15, .5, 10)
    for i in range(3):
        k.box(PALE, 2.6 + .7 * (i % 2), -.8 + .8 * i, -.02, .8, .6, .16)
    jar(k, COPPER, -2.0, .8, .3, .5, 10)


@shape('Oven')
def _(k):
    """Four cooking hearths under one hood with a tall flue; bread oven beside them."""
    k.box(RED, 0, 0, 0, 4.2, 1.3, .8)
    for i in range(4):
        x = -1.5 + i
        head(k, RED, RED, x, -.655, .3, .5, .22, .35, .06, 0, 4)
        k.box(SLATE, x, -.63, .05, .5, .06, .5)
        k.lat(COPPER if i % 2 else SLATE, x, -.1, .8, [(.16, 0), (.33, .1), (.37, .3), (.30, .42), (.34, .46), (.3, .46), (.26, .3)], 14)
    skin(k, PLASTER, [[(-2.1, -.5, 1.9), (2.1, -.5, 1.9), (2.1, .65, 1.9), (-2.1, .65, 1.9)], [(-.5, .1, 3.1), (.5, .1, 3.1), (.5, .65, 3.1), (-.5, .65, 3.1)]], True)
    k.box(PLASTER, 0, .38, 3.1, 1.0, .55, 3.6)
    k.box(RED, 0, .38, 6.6, 1.15, .7, .12)
    k.box(PLASTER, 0, .5, .8, 4.2, .3, 1.1)
    k.lat(RED, 2.9, -.1, 0, [(.62, 0), (.66, .5), (.5, .85), (.32, .95), (.28, .95), (.28, .7)], 14)


@shape('Grindstones')
def _(k):
    for x in (0, 1.1):
        k.lat(PALE, x, 0, 0, [(.42, 0), (.42, .12), (.36, .13), (.36, .27), (.1, .3), (.08, .24)], 14)
        k.rod(WOOD, (x + .26, 0, .27), (x + .26, 0, .46), .03, n=5)
    k.lat(OCHRE, .5, .9, 0, [(.4, 0), (.46, .24), (.42, .24), (0, .2)], 12)
    k.oval(CREAM, .5, .9, .2, .36, .36, .16, 9)
    for i in range(3):
        k.lat(CREAM, -1.0, -.5 + .6 * i, 0, [(.2, 0), (.28, .15), (.26, .5), (.12, .6), (.14, .68), (0, .66)], 9)


@shape('Shed bay')
def _(k):
    """Open shed of timber posts with a tiled lean-to roof, bay 4 m wide and 5 m deep, open to -y."""
    for y, h in ((-2.3, 2.7), (2.3, 3.9)):
        k.box(RED, -2.0, y, 0, .4, .4, .3)
        k.lat(WOOD, -2.0, y, .3, [(.13, 0), (.11, .3), (.11, h - .5), (.15, h - .35), (.15, h - .3)], 8)
        k.box(WOOD, 0, y, h, 4.0, .2, .22)
        for s in (-1, 1):
            k.rod(WOOD, (-2.0, y, h - .7), (-2.0 + s * .7, y, h), .05, n=5)
    for i in range(5):
        k.rod(WOOD, (-1.8 + .9 * i, -2.9, 2.75), (-1.8 + .9 * i, 2.6, 4.2), .05, n=5)
    n, dz = 14, .27
    def at(x, y): return x, y, 2.86 + (y + 3.0) * dz
    skin(k, RED, [[at(-2, -3.0), at(2, -3.0)], [at(-2, 2.8), at(2, 2.8)]])
    for i in range(n):
        x = -2 + (i + .5) * 4 / n
        k.rod(RED, (x, -3.02, 2.89), (x, 2.8, 2.89 + 5.82 * dz), .07, n=6)
    k.box(PLASTER, 0, 2.55, 0, 4.0, .16, 4.2)


@shape('Shade red', CRIMSON, CREAM)
@shape('Shade blue', INDIGO, CREAM)
@shape('Shade gold', SAFFRON, VELVET)
def _(k, m, trim):
    """Striped sun cloth in front of a booth, 3.1 m wide, on two poles."""
    def at(u, v): return (u - .5) * 3.1, -2.3 * v - .3, 2.95 - .75 * v - .12 * sin(pi * u) * sin(pi * v)
    for i in range(6):
        cloth(k, m if i % 2 else trim, lambda u, v, i=i: at((i + u) / 6, v), 1, 5)
        a, c = at(i / 6, 1), at((i + 1) / 6, 1)
        k.face(trim if i % 2 else m, a, c, (c[0], c[1], c[2] - .16), ((a[0] + c[0]) / 2, a[1], a[2] - .3), )
        k.face(trim if i % 2 else m, a, ((a[0] + c[0]) / 2, a[1], a[2] - .3), (a[0], a[1], a[2] - .16))
    for x in (-1.5, 1.5):
        k.rod(WOOD, (x, -2.6, 0), (x, -2.6, 2.25), .03, n=6)


@shape('Stair head')
def _(k):
    """The little house over the stair to the roof."""
    k.box(PLASTER, 0, 0, 0, 2.2, 3.0, 2.3)
    k.box(RED, 0, 0, 2.3, 2.5, 3.3, .12)
    k.box(PLASTER, 0, 0, 2.42, 2.0, 2.8, .2)
    panel(k, RED, 0, 0, 1.0, 1.95, -1.5, -1, .1, .05, SLATE)
    for s in (-1, 1):
        k.box(RED, s * 1.0, 0, 2.42, .2, 3.0, .32)


@shape('Lane gate')
def _(k):
    """Wall with an arch across a lane 6 m wide."""
    wall(k, PLASTER, -3.1, 3.1, 0, .7, -.1, 4.7, [(0, 3.0, 0, 2.6, 1.1, None)], RED, 7, 4, RICH)
    for s in (-1, 1):
        for x in (-2.3, 2.3):
            panel(k, RED, x, .2, 1.1, 3.6, s * .35, s, .08, .04)
        k.rosette(1.1, s * .37, 3.75, .18, s)
        k.rosette(-1.1, s * .37, 3.75, .18, s)
    k.box(RED, 0, 0, 4.1, 6.3, .9, .1)
    crest(k, PLASTER, 6.2, 4.2, .9, 0, 9, .3)
    leaves(k, 0, 2.9, 2.6, .1, 0, 1.4)


@shape('Plane tree seat')
def _(k):
    """Eight-sided stone seat round a tree."""
    k.lat(RED, 0, 0, -.02, [(2.6, 0), (2.6, .5), (2.75, .52), (2.75, .64), (1.15, .64), (1.1, .5)], 8)
    k.lat(K.dirt, 0, 0, .5, [(1.15, 0), (0, .06)], 8)


@shape('Swing frame')
def _(k):
    """Two carved posts and a beam for the big garden swing, 4.6 m high."""
    for x in (-1.7, 1.7):
        k.box(RED, x, 0, 0, .6, .6, .5)
        k.lat(WOOD, x, 0, .5, [(.17, 0), (.21, .1), (.13, .25), (.13, 3.3), (.2, 3.45), (.15, 3.6), (.15, 4.0)], 10)
        k.fin(x, 0, 4.5, .5)
        for s in (-1, 1):
            k.rod(WOOD, (x, s * 1.2, 0), (x, 0, 3.0), .06, n=6)
        with moved(k, x, 0, -pi / 2 if x > 0 else pi / 2, 4.2):
            corbel(k, WOOD, 0, 0, 0, .8, .5, .12)
    k.rod(CRIMSON, (-1.9, 0, 4.3), (1.9, 0, 4.3), .11, n=10)


def vine_row(rng, n_leaves=1050):
    """Leaves, canes and grapes of one row 12 m long on its trellis: a flat pergola 1.9 m up and shoots hanging to both sides."""
    p, (GREEN, DARK, FRESH, STRAW) = P3['Plant'](rng), (P3[q] for q in ('GREEN', 'DARK', 'FRESH', 'STRAW'))
    bark = (.115, .075, .045)
    for i in range(6):
        x = -5 + 2 * i + rng.uniform(-.15, .15)
        y, pts = rng.uniform(-.06, .06), []
        for j in range(8):
            t = j / 7
            pts.append((x + .10 * sin(5 * t + i), y + .09 * sin(4 * t + 2 * i), 1.95 * t))
        p.stem(pts, .045, bark)
        for s in (-1, 1):
            arm = [(x + .1 * sin(5 + i) + s * .16 * j, y + .05 * sin(j + i), 1.95 + .04 * sin(j * 1.7)) for j in range(8)]
            p.stem(arm, .026, bark)
        for j in range(3):
            s, q = rng.choice((-1, 1)), x + rng.uniform(-.9, .9)
            cane = [(q + .06 * sin(3 * h), s * (.1 + .85 * min(1, h * 1.6)), 2.0 + .1 * sin(h * 3) - max(0, h - .5) * 1.5) for h in (0, .15, .3, .45, .6, .75, .9)]
            p.stem(cane, .012, (.13, .12, .05))
    for i in range(n_leaves):                                       # five-lobed vine leaves out of three folded blades
        x, roll = rng.uniform(-6, 6), rng.random()
        if roll < .62:
            y = rng.uniform(-.95, .95)
            z = 2.04 + rng.uniform(-.05, .16) - .08 * abs(y)
        else:
            s = rng.choice((-1, 1))
            y, z = s * (.9 + rng.uniform(-.08, .12)), 2.0 - rng.random() ** 1.6 * 1.25 * (.6 + .4 * sin(x * 2.7 + s))
        out = Vector((rng.uniform(-1, 1), (1 if y > 0 else -1) * rng.uniform(.2, 1), rng.uniform(-.7, .1))).normalized()
        c = p.shade(STRAW if rng.random() < .03 else rng.choice((GREEN, GREEN, FRESH, DARK, FRESH)))
        vine_leaf(p, rng, (x, y, z), out, Vector((rng.uniform(-.3, .3), rng.uniform(-.3, .3), 1)), rng.uniform(.17, .25), c, i % 5 == 0)
    for i in range(16):                                             # bunches of grapes
        x, y = rng.uniform(-5.7, 5.7), rng.uniform(-.8, .8)
        z, tone = 1.84, rng.choice(((.10, .03, .09), (.22, .27, .05), (.16, .05, .07)))
        for j in range(16):
            t = j / 16
            r, a = .068 * (1 - .75 * t), j * 2.4
            o = Vector((x + r * cos(a), y + r * sin(a), z - .26 * t))
            q = .021
            pts = [o + Vector(v) * q for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            p.add(pts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], p.shade(tone, .2))
    return p


@shape('Vine posts 1', 1)
@shape('Vine posts 2', 2)
@shape('Vine posts 3', 3)
@shape('Vine posts 4', 4)
@shape('Vine posts 5', 5)
def _(k, n):
    """Stone posts with timber cross arms and laths for a row of n pieces of vine, 12.6 m each."""
    L = 12.6 * n
    for i in range(4 * n + 1):
        x = (i - 2 * n) * 3.12
        k.box(RED, x, 0, -.1, .3, .3, .35)
        k.box(PALE, x, 0, .25, .2, .2, 1.55)
        k.box(RED, x, 0, 1.76, .3, .3, .09)
        k.box(WOOD, x, 0, 1.85, .1, 2.1, .1)
    for j in range(7):
        k.box(WOOD, 0, (j - 3) * .32, 1.96, L - .2, .035, .03)
    for i in range(12 * n):
        k.box(WOOD, (i + .5) * L / 12 / n - L / 2, 0, 1.99, .025, 2.04, .02)


@shape('Vine arch')
def _(k):
    """Two bays of the vine-covered walk, 4 gaz wide and 6 gaz long: timber arches on stone posts."""
    w, L = 4 * G, 6 * G
    pts = [(w / 2 * cos(i * pi / 10), 2.4 + 1.15 * sin(i * pi / 10)) for i in range(11)]
    for y in (-L / 4, L / 4):
        for s in (-1, 1):
            k.box(RED, s * w / 2, y, -.1, .34, .34, .45)
            k.box(PALE, s * w / 2, y, .35, .22, .22, 1.95)
            k.box(RED, s * w / 2, y, 2.3, .32, .32, .12)
        for a, c in zip(pts, pts[1:]):
            k.rod(WOOD, (a[0], y, a[1]), (c[0], y, c[1]), .05, n=5)
    for x, z in pts:
        k.rod(WOOD, (x, -L / 2, z + .03), (x, L / 2, z + .03), .02, n=4)
    for y in (-L / 2.4, 0, L / 2.4):
        for a, c in zip(pts, pts[1:]):
            k.rod(WOOD, (a[0], y, a[1] + .05), (c[0], y, c[1] + .05), .015, n=4)


def vine_leaf(p, rng, at, out, up, size, c, lobes):
    """A vine leaf: one broad folded blade, or three for a lobed leaf where one can look closely."""
    if lobes:
        aside = out.cross(up).normalized()
        for a in (-.75, 0, .75):
            p.blade(at, out * cos(a) + aside * sin(a), up, size * (1 if a == 0 else .8), size * .75, c, bend=.35, fold=.3, widest=.5)
    else:
        p.blade(at, out, up, size * 1.1, size * 1.25, c, bend=.4, fold=.3, widest=.42)


def vine_arch_leaves(rng):
    p, (GREEN, DARK, FRESH) = P3['Plant'](rng), (P3[q] for q in ('GREEN', 'DARK', 'FRESH'))
    w, L = 4 * G, 6 * G
    for y in (-L / 4, L / 4):
        for s in (-1, 1):
            p.stem([(s * (w / 2 - .16 + .05 * sin(j)), y + .14 * sin(j * .8), .32 * j) for j in range(9)], .04, (.115, .075, .045))
    for i in range(1000):
        a, y = rng.uniform(-.12, pi + .12), rng.uniform(-L / 2, L / 2)
        q = 1 + rng.uniform(-.06, .06)
        x, z = q * w / 2 * cos(a), 2.42 + q * 1.2 * sin(a) - (rng.random() ** 2 * 1.1 if abs(cos(a)) > .93 else 0)
        n = Vector((cos(a), 0, sin(a) + .2)).normalized()
        out = (n.cross(Vector((0, 1, 0))) * rng.uniform(-1, 1) + Vector((0, rng.uniform(-1, 1), -.3))).normalized()
        vine_leaf(p, rng, (x, y, z), out, n, rng.uniform(.17, .26), p.shade(rng.choice((GREEN, FRESH, DARK, FRESH))), i % 5 == 0)
    return p


def library():
    """Cut the shared shapes. Only those that are placed end up in the file."""
    for fam, draw, letters in (('W', bay_white, 'AOJDN'), ('S', bay_small, 'ALOJDN'), ('T', bay_red, 'AUVDJONadjno'), ('P', bay_plain, 'ADJOH')):
        for a in letters:
            with B.unit(f'Quarter {fam} {a}') as k:
                draw(k, a)
        with B.unit(f'Quarter {fam} end') as k:
            end_post(k, fam)
        for two in [q[2:] for q in PAIRS if q[0] == fam]:
            with B.unit(f'Quarter {fam} {two}') as k:
                for a, s in zip(two, (-.5, .5)):
                    with moved(k, s * FAM[fam]['w']):
                        draw(k, a)
    for name, f in SHAPES.items():
        with B.unit(name) as k:
            f(k)
    leaf = bpy.data.materials.get('QM3 Leaf and petal') or P3['plant_material']()
    for i in range(2):
        B.meshes[f'Quarter Vine {i}'] = vine_row(random.Random(i + 7)).mesh(f'Quarter Vine {i}', leaf)
    B.meshes['Quarter Vine arch leaves'] = vine_arch_leaves(random.Random(5)).mesh('Quarter Vine arch leaves', leaf)


# ------------------------------------------------------------------ helpers for laying out gardens and roofs

def outline_of(code):
    s = PART[code]['shape']
    return s[1] if isinstance(s[0], str) else s


def garden(c, hx, hy, core, walk, up=-.35, kinds=(0, 1, 2, 3), w=1.1, tree=.4, mid_=(0, 0), side='Agra'):
    """Four sunk plots round a core that is kept free: flower borders along the outer edges and the walks, a tree in the middle of each."""
    mx, my = mid_
    for n, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        def box_(a, e, f, g): return R(*sorted((mx + sx * a, mx + sx * e)), *sorted((my + sy * f, my + sy * g)))
        g = .34
        c.lay(f'garden {n}', box_(walk / 2, hx, walk / 2, hy), up, 'Meadow', 3, side)
        c.bed(box_(walk / 2 + g, hx - g, hy - g - w, hy - g), up, kinds[0])
        c.bed(box_(hx - g - w, hx - g, walk / 2 + g, hy - 2 * g - w), up, kinds[1])
        if hx - core > 5:
            c.bed(box_(core + g, hx - 2 * g - w, walk / 2 + g, walk / 2 + g + w), up, kinds[2])
        if hy - core > 5:
            c.bed(box_(walk / 2 + g, walk / 2 + g + w, core + g, hy - 2 * g - w), up, kinds[3])
        if tree:
            c.tree(mx + sx * (core + hx) / 2, my + sy * (core + hy) / 2, tree, z=up)
            c.tree(mx + sx * (hx - 3.2), my + sy * (walk / 2 + 3.2), tree * .8, z=up)


def terrace(c, seed, things, sides='NESW'):
    """Beds, awnings and stair heads on the flat roofs, set out by chance but the same every time."""
    rng = random.Random(seed)
    x0, x1, y0, y1 = c.i
    lines = dict(N=((x0, (y1 + c.Y) / 2), (x1, (y1 + c.Y) / 2), pi), S=((x0, (y0 - c.Y) / 2), (x1, (y0 - c.Y) / 2), 0),
                 E=(((x1 + c.X) / 2, y0), ((x1 + c.X) / 2, y1), pi / 2), W=(((x0 - c.X) / 2, y0), ((x0 - c.X) / 2, y1), -pi / 2))
    spots = []
    for s in sides:
        if c.sides[s]:
            f, (p, q, r) = c.sides[s], lines[s]
            tall = c.top / FAM[f[0]]['top'] if c.top else 1.
            z = c.hf + (len(f[1]) - 1) * (FAM[f[0]]['H'] * tall + .45) + FAM[f[0]]['H'] * tall + .24
            n = max(1, int(math.dist(p, q) / 7.5))
            spots += [(p[0] + (q[0] - p[0]) * (i + .5) / n, p[1] + (q[1] - p[1]) * (i + .5) / n, z, r) for i in range(n)]
    rng.shuffle(spots)
    for what in things:                                             # clear of the kiosks that stand there already
        spot = next((p for p in spots if all(math.dist(p[:2], q) > 6 for q in c.up)), None)
        if spot:
            spots.remove(spot)
            c.put(what, *spot)


# ------------------------------------------------------------------ the women's quarter: parts 29, 30, 31

lay('women ground', PART['Z2']['shape'], GROUND, 'Agra', 1, 'Z2', 'C')

GARDEN = Court('Garden court', outline_of('29'), '29', 'Women garden court', 'C')
GARDEN.plan(gates=[('W', 0, 2.6, 2.3, 1.0, .9), ('E', 23.2, 1.7, 1.9, .7)], part='29a', court='Flagstone',
            N='W DJAAAAAAJD', E='W OJNAAAAANJD', S='W NJAAAAAAJN', W='W DAAJJOJJAAD')
tank = [(x - GARDEN.x, y - GARDEN.y) for x, y in outline_of('29b')]
garden(GARDEN, 20.2, 22.0, 11.2, 3 * G, kinds=(2, 0, 4, 1), mid_=(.5, .5))
GARDEN.lay('tank walk', grow(tank, 2.7), .02, 'Paving', 4, 'Makrana')
GARDEN.pool(tank, .02, .9, .4, .16, rank=6, part='29b', sure='C')
GARDEN.lay('fountain stand', octagon(.5, .5, 2.6), .25, 'Makrana', 7, 'Makrana')
GARDEN.put('Fountain', .5, .5, .25)
for x0, x1, y0, y1 in ((.1, .9, 10.8, 25.2), (.1, .9, -25.2, -9.8), (10.8, 23.2, .1, .9), (-23.2, -9.8, .1, .9)):
    GARDEN.channel(x0, x1, y0, y1)
for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    GARDEN.put('Flower jar', .5 + a * 9.2, .5 + e * 9.2, .02)
GARDEN.row('Swing', [(-7.1, -28.2), (7.1, -28.2)], .6)
GARDEN.row('Divan', [(-2.35, 28.6), (7.05, 28.6)], .6)
GARDEN.row('Divan blue', [(26.6, 0.), (26.6, 9.2)], .6, -pi / 2)
GARDEN.put('Divan', -26.6, -16., .6, pi / 2)
GARDEN.put('Bangla gilt', 26.6, 0, 5.12, pi / 2, .95)
GARDEN.row('Bangla small', [(-20, 28.6), (20, 28.6)], 5.12)
GARDEN.row('Chhatri', [(-26.6, -4.6), (-26.6, 4.6), (-26.6, 28.6), (-26.6, -28.6)], 5.12, 0, .8)
terrace(GARDEN, 1, ['Roof bed', 'Awning red', 'Roof bed', 'Stair head', 'Awning gold'], 'NS')

BEDS = Court('Court of the four beds', outline_of('30'), '30', 'Women long court', 'C')
BEDS.plan(gates=[('W', 0, 2.2, 2.1, .8), ('E', 0, 2.2, 2.1, .8)], part='30a', top=5.4, court='Agra',
          N='S JLLLLLLLLLJ', E='S NDLLLLOLLLLDN', S='S DLLJJJJJLLD', W='S NDLLLLOLLLLDN')
for n, (y0, y1) in enumerate(((3.1, 8.5), (10.9, 16.3), (-8.5, -3.1), (-16.3, -10.9))):
    BEDS.plot(-14.6, 14.6, y0, y1, kinds=((0, 1), (3, 2), (1, 0), (2, 3))[n])
    for i in range(7):
        BEDS.tree(-12.3 + 4.1 * i, (y0 + y1) / 2, .42 if i % 2 else .3, 'broad' if i % 2 else 'cypress', -.3)
BEDS.channel(-15.2, 15.2, -.4, .4)
BEDS.pool(octagon(0, 0, 3.4), 0, .6, .3, .3, rank=6)
BEDS.put('Fountain', 0, 0, .1)
BEDS.row('Divan blue', [(-6.5, 22.4), (6.5, 22.4)], .6)
BEDS.row('Swing', [(-3.27, 22.4)], .55, 0, .96)
terrace(BEDS, 2, ['Awning blue', 'Roof bed', 'Bangla small', 'Stair head', 'Roof bed', 'Bangla small', 'Awning red'])

ENTRY = Court('Entrance court', outline_of('31'), '31', 'Women entrance court', 'C')
ENTRY.plan(gates=[('W', -7.09, 2.6, 2.4, 1.0, .8), ('E', 0, 2.6, 2.4, 1.0)], part='31a', top=5.4, court='Flagstone', floor='Flagstone', out=PALE,
           N='T DAAAAAD', E='T NDJJJOJJJDN', S='T DAAAAAD', W='T NDAOAAAAADN')
for s in (-1, 1):
    ENTRY.put('Plane tree seat', 0, 11 * s)
    ENTRY.tree(0, 11 * s, .85, z=.5)
ENTRY.put('Litter', -7.5, 6.5, 0, .1)
ENTRY.put('Litter', -7.6, 9.4, 0, .03)
ENTRY.put('Covered cart', 6.5, -6.5, 0, 2.7)
ENTRY.row('Jars', [(-10.5, -16.8), (10.6, 16.9)])
ENTRY.row('Divan', [(-3.7, 22.6), (3.7, -22.6)], .6)
terrace(ENTRY, 3, ['Stair head', 'Awning gold', 'Chhatri red', 'Roof bed', 'Chhatri red'])


@ENTRY.draw
def _(k):
    """A pierced wall just inside the gate, so that nobody sees into the court from the street."""
    with moved(k, -9.2, -7.09, pi / 2):
        k.box(PALE, 0, 0, 0, 5.2, .4, .9)
        for i in range(5):
            panel(k, RED, (i - 2) * 1.0, .12, .86, .66, -.2, -1, .05, .02)
        k.box(RED, 0, 0, .9, 5.3, .5, .08)
        for i in range(3):
            lattice(k, PALE, (i - 1.5) * 1.7 + .1, (i - .5) * 1.7 - .1, .98, 2.5, 0, .19, .02, .08)
        for x in (-2.5, -.85, .85, 2.5):
            k.box(RED, x, 0, .98, .2, .3, 1.55)
        k.box(RED, 0, 0, 2.5, 5.3, .5, .12)
        for i in range(8):
            k.batt(PALE, (i - 3.5) * .65, 0, 2.62, .62, .5, .16)


# ---- the gate from the south street, the house of its guard, the lanes and covered ways

GATE = Court('Guard gate', R(197, 208, -230.5, -214.5), 'Z2', 'Women gate and lanes', 'D')
GATE.lay('floor', R(-5.5, 5.5, -8, 8), 0, 'Flagstone', 3)
GATE.row('Chhatri red', [(-2.6, 5.4), (-2.6, -5.4)], 8.75)
GATE.put('Awning gold', 1.6, 0, 8.75, pi / 2, .9)
GATE.put('Weapon rack', -6.6, 6.6, 0, pi / 2)
GATE.put('Drums', -6.7, -6.4, 0, pi / 2)


@GATE.draw
def _(k):
    """Vaulted way through the middle, two guard rooms on each side, an upper hall with a bay window on brackets over the street."""
    for s in (-1, 1):
        k.box(PALE, 0, s * 5.0, -.1, 11, 6.0, 4.2)
        k.box(PALE, 0, s * 1.9, -.1, 11, .5, 4.2)
        for x in (-3.2, 0, 3.2):                                    # side niches and doors of the guard rooms
            with moved(k, x, s * 1.65, pi if s < 0 else 0):
                panel(k, RED, 0, .4, 1.5, 2.6, -.01, -1, .1, .06, SLATE if x == 0 else VINES)
    vault = [(1.65 * cos(i * pi / 14), 2.7 + 1.2 * sin(i * pi / 14)) for i in range(15)]
    skin(k, PLASTER, [[(x, y, z) for y, z in vault] for x in (-5.5, 5.5)])
    k.box(RED, 0, 0, 4.1, 11.3, 16.3, .16)
    k.box(PALE, 0, 0, 4.26, 10.6, 15.6, 4.2)
    k.box(RED, 0, 0, 8.4, 11.2, 16.2, .14)
    for r, L, n, off in ((-pi / 2, 15.6, 5, 5.3), (pi / 2, 15.6, 5, 5.3), (0, 10.6, 3, 7.8), (pi, 10.6, 3, 7.8)):
        with moved(k, off * sin(r), -off * cos(r), r):
            for i in range(n):
                x, w = ((i + .5) / n - .5) * L, L / n
                if r == -pi / 2 and i == n // 2:
                    continue
                panel(k, RED, x, 4.6, w - .5, 2.9, 0, -1, .1, .06)
                head(k, OCHRE, PALE, x, -.05, 6.3, w * .5, .6, .9, .14, 7, 2)
                lattice(k, OCHRE, x - w * .24, x + w * .24, 5.3, 6.3, -.06, .3, .025, .06)
                k.box(SLATE, x, -.01, 5.3, w * .5, .03, 1.5)
            eave(k, RED, OCHRE, L + 1.4, 8.3, 0, 1.1, .3, 1.3, .7)
        with moved(k, (off + .3) * sin(r), -(off + .3) * cos(r), r):
            crest(k, PALE, L + .5, 8.54, 1.0, .1, round(L / 1.), .24)
    with moved(k, -5.5, 0, -pi / 2):
        portal(k, 3.2, 2.7, 1.2, 6.4, 4.7, PALE, OCHRE, .8, False)
        for x in (-1.5, -.5, .5, 1.5):
            corbel(k, RED, x, -.1, 5.0, 1.3, 1.0, .2)
        k.box(RED, 0, -.75, 5.0, 3.6, 1.6, .16)
        k.box(PALE, 0, -.8, 5.16, 3.2, 1.36, .75)
        for i in range(3):
            panel(k, OCHRE, i - 1, 5.24, .9, .56, -1.48, -1, .05, .02)
            head(k, PALE, PALE, i - 1, -1.42, 7.0, .8, .36, .55, .1, 7, 3)
        for x in (-1.5, -.5, .5, 1.5):
            k.lat(PALE, x, -1.42, 5.9, [(.08, 0), (.1, .1), (.06, .2), (.05, .95), (.09, 1.1)], 8)
        bangla(k, PLASTER, 0, -.8, 7.9, 3.2, 1.5, .8, .35, .4)
    with moved(k, 5.5, 0, pi / 2):
        portal(k, 3.2, 2.7, 1.2, 5.6, 4.7, PALE, OCHRE, .5, False)


LANES = Court('Lanes', PART['Z2']['shape'], 'Z2', 'Women gate and lanes')
for y in (-109, -180, -249, -311):
    LANES.put('Lane gate', 197.35 - LANES.x, y - LANES.y, 0, -pi / 2)


@LANES.draw
def _(k):
    """The high wall between the street arcade and the courts, on both sides of the guard gate."""
    x = 197. - LANES.x
    for a, e in ((-246, -230.5), (-214.5, -183)):
        lane_wall(k, (x, a - LANES.y), (x, e - LANES.y), 5.0, PLASTER, RED)
        lane_wall(k, (x + .7, e - LANES.y), (x + .7, a - LANES.y), 5.0, PLASTER, RED)


WAY = Court('Covered way', R(208, 304, -190, -184), 'Z2', 'Women gate and lanes')
WAY.lay('floor', R(-48, 48, -3, 3), .3, 'Paving', 3)


@WAY.draw
def _(k):
    """An arcade along the north side of the two courts, so that one could go from the gate to the garden in the shade."""
    WAY.tall = 1.
    side(WAY, k, 'S', 'LLLLJ' * 6, (48, 2.7), (-48, 2.7), .3, 5.7)
    roof(k, -48, 48, -3, 2.8, .3 + 3.52)
    lane_wall(k, (-48, 3.), (-48, -3), 4.6)
    lane_wall(k, (48, -3), (48, 3.), 4.6)


CLOSED = Court('Closed passage', R(197, 330, -106, -98), 'Z2', 'Women gate and lanes', 'C')
CLOSED.lay('floor', R(-66.5, 66.5, -4, 4), .15, 'Flagstone', 3)
CLOSED.put('Chhatri', 0, 0, 9.0, 0, .8)


@CLOSED.draw
def _(k):
    """The walled passage of the 1840s plan with its eight-sided lobby in the middle."""
    for s in (-1, 1):
        a, e = sorted((s * 6.2, s * 66.5))
        lane_wall(k, (a, 3.2), (e, 3.2), 4.6)
        lane_wall(k, (e, -3.2), (a, -3.2), 4.6)
        lane_wall(k, *(((66.5, 3.2), (66.5, -3.2)) if s > 0 else ((-66.5, -3.2), (-66.5, 3.2))), 4.6, holes=[(3.2, 2.0, 2.1, .8)])
        for q in (-1, 1):                                           # walled in on both sides and open to the sky
            with moved(k, (a + e) / 2, q * 2.6, 0 if q > 0 else pi):
                k.box(RED, 0, -.03, -.1, e - a, .06, 1.0)
                k.box(RED, 0, -.04, 3.6, e - a, .08, .1)
                for i in range(18):
                    panel(k, RED, (i - 8.5) * (e - a) / 18, 1.15, 1.7, 2.15, -.01, -1, .1, .06, *((VINES,) if i % 3 == 1 else ()))
    R8 = 6.6
    for i in range(8):
        a = i * pi / 4 + pi / 8
        with moved(k, 0, 0, i * pi / 4):
            y, w = -R8 * cos(pi / 8), 2 * R8 * sin(pi / 8)
            hole = i not in (2, 6)
            wall(k, PLASTER, -w / 2, w / 2, y, .5, 0, 5.4, [(0, 2.4, 0 if i in (0, 2, 4, 6) else 1., 2.4 if i in (0, 2, 4, 6) else 1.4, 1.0, 'door' if i in (0, 4) else 'jali' if hole else None)], RED, 9, 3, RICH)
            eave(k, PLASTER, RED, w + .5, 5.3, y - .1, 1.0, .3, .9, .7)
            crest(k, PLASTER, w, 5.4, .9, y, 5)
        k.box(RED, R8 * cos(a - pi / 2), R8 * sin(a - pi / 2), 0, .7, .7, 5.45)
    k.lat(PLASTER, 0, 0, 5.4, [(6.4, 0), (5.2, .02), (5.2, 1.5), (5.35, 1.52), (5.35, 1.66), (5.0, 1.68), (4.4, 2.5), (3.2, 3.2), (1.8, 3.6), (0, 3.7)], 32)
    for i in range(16):
        with moved(k, 0, 0, i * pi / 8, 5.4):
            panel(k, RED, 0, .35, 1.4, 1.0, -5.12, -1, .08, .05, SLATE if i % 2 else VINES)


# ---- north row: the women's bazaar, the queen's mansion, the palace on the water

FAIR = Court('Womens bazaar', R(197, 246, -177, -112), 'Z2', 'Women bazaar')
FAIR.plan(hf=.45, gates=[('W', 0, 2.4, 2.0, .9, .7), ('E', 0, 2.2, 2.0, .8)], court='Flagstone',
          N='S AAAAAAAAAAAA', E='S AAAAAAAAOAAAAAAAA', S='S AAAAAAAAAAAA', W='S AAAAAAAAOAAAAAAAA')
FAIR.lay('cross walk', R(-19, 19, -1.7, 1.7), .02, 'Paving', 3)
FAIR.lay('long walk', R(-1.7, 1.7, -27, 27), .02, 'Paving', 3)
FAIR.lay('platform', octagon(0, 0, 17), .45, 'Paving', 4, 'Makrana')
FAIR.pool(octagon(0, 0, 9), .45, .7, .35, .14, rank=5)
for s in (-1, 1):
    for q in (-1, 1):
        FAIR.put(('Awning gold', 'Awning red', 'Awning blue')[(s + q) // 2], s * 11.4, q * 18.6, 0, pi / 2, .8)
        FAIR.put(('Cloth rolls', 'Jars', 'Baskets')[(s + 2 * q) % 3], s * 11.4, q * 18.8, 0, pi / 2 * s)
FAIR.lay('isle', R(-1.9, 1.9, -1.9, 1.9), .75, 'Makrana', 6, 'Makrana')
FAIR.lay('isle bridge', R(-.6, .6, -4.9, -1.8), .66, 'Makrana', 6, 'Makrana')
FAIR.put('Chhatri', 0, 0, .75)
for s in (-1, 1):
    FAIR.put('Awning red' if s < 0 else 'Awning blue', 0, 18.5 * s)
    FAIR.put('Cloth rolls', -1.3, 18.5 * s, 0, .05)
    FAIR.put('Baskets', 1.5, 18.3 * s)
    for q in (-1, 1):
        FAIR.tree(q * 10.5, 11 * s, .5)
        FAIR.put('Flower jar', q * 5.2, 11.5 * s)
for i in range(17):                                                 # goods in the booths, and sun cloths before some of them
    y = (i - 8) * 3.25
    for s in (-1, 1):
        if i != 8:
            goods = ('Cloth rolls', 'Jars', 'Baskets', 'Flower jar', 'Cloth rolls', 'Divan', 'Baskets')[(i * 2 + (s > 0) * 3) % 7]
            FAIR.put(goods, s * 21.3, y, .45, -s * pi / 2)
            if (i + (s > 0)) % 3 != 1:
                FAIR.put(('Shade red', 'Shade blue', 'Shade gold')[(i + s) % 3], s * 19.6, y, 0, -s * pi / 2)
for i in range(12):
    x = (i - 5.5) * 3.27
    for s in (-1, 1):
        FAIR.put(('Baskets', 'Jars', 'Cloth rolls', 'Flower jar', 'Jars')[(i + s) % 5], x, s * 29.2, .45, 0 if s > 0 else pi)
        if i % 3 != 1:
            FAIR.put(('Shade gold', 'Shade red', 'Shade blue')[(i // 2 + s) % 3], x, s * 27.6, 0, 0 if s > 0 else pi)
terrace(FAIR, 4, ['Stair head', 'Awning blue', 'Stair head', 'Bangla small', 'Roof bed', 'Awning gold', 'Bangla small'])

QUEEN = Court('Queens house', R(252, 306, -177, -112), 'Z2', 'Women mansions')
QUEEN.plan(gates=[('S', 0, 2.2, 2.2, .9, .8)], court='Paving', floor='Makrana',
           N='W DJAAAAAJD', E='S NDAAAAJJJJAAAADN', S='W NNJAOAJNN', W='S NDAAAAJJJJAAAADN')
QUEEN.lay('tank walk', octagon(0, 0, 24), .3, 'Flagstone', 4, 'Makrana')
QUEEN.pool(octagon(0, 0, 16.2), .3, 1.0, .45, .16, rank=6)
QUEEN.lay('fountain stand', octagon(0, 0, 3.2), .7, 'Makrana', 7, 'Makrana')
QUEEN.put('Fountain', 0, 0, .7)
for s in (-1, 1):
    QUEEN.channel(-.4, .4, *sorted((s * 12.4, s * 26.3)), kerb=.25)
    for q in (-1, 1):
        QUEEN.plot(*sorted((q * 2.4, q * 19.6)), *sorted((s * 14.2, s * 24.6)), kinds=((2, 4), (0, 3))[s > 0])
        QUEEN.tree(q * 7, s * 19.4, .42, z=-.3)
        QUEEN.tree(q * 15, s * 19.4, .5, z=-.3)
        QUEEN.tree(q * 16.8, s * 10, .5, 'cypress')
        QUEEN.put('Flower jar', q * 8.4, s * 8.4, .3)
QUEEN.put('Bangla gilt', 0, 29.6, 5.12)
QUEEN.row('Chhatri', [(-14.5, 29.6), (14.5, 29.6), (-24, -29.4), (24, -29.4)], 5.12, 0, .85)
QUEEN.row('Swing', [(-4.92, 29)], .6)
QUEEN.row('Divan', [(4.92, 29.4)], .6)
QUEEN.put('Divan blue', 0, 29.6, .6)
QUEEN.row('Baskets', [(23.6, -14.9), (-23.6, 14.9)], .6)
terrace(QUEEN, 5, ['Roof bed', 'Awning gold', 'Roof bed', 'Stair head', 'Awning red', 'Roof bed'], 'EW')

FORE = Court('Senior queens forecourt', R(312, 336, -177, -112), 'Z2', 'Women mansions')
FORE.plan(gates=[('S', 0, 2.2, 2.1, .8, .8), ('E', 0, 2.4, 2.2, .9)], bare=5.4, court='Flagstone', N='S DAAAAAD', S='S NDAOADN')
FORE.lay('raised walk', R(-2.4, 2.4, -27, 27), .02, 'Paving', 3)
FORE.channel(-.4, .4, 4, 26.5)
FORE.channel(-.4, .4, -26.5, -4)
FORE.pool(octagon(0, 0, 4.4), .02, .6, .35, .3, rank=6)
FORE.put('Fountain', 0, 0, .12)
for s in (-1, 1):
    for q in (-1, 1):
        FORE.plot(*sorted((q * 3, q * 10.6)), *sorted((s * 4.5, s * 25.6)), kinds=(3, 0) if s * q > 0 else (1, 2))
        for i in range(4):
            FORE.tree(q * 6.8, s * (7 + 5.4 * i), .52 if i % 2 else .42, 'cypress' if i % 2 else 'broad', -.3)
FORE.row('Litter', [(-9.1, 0)], 0, pi / 2)
FORE.put('Divan blue', 0, 29.8, .6)

WATERS = Court('Palace on the water', R(336, 394, -177, -112), 'Z2', 'Women mansions')
WATERS.plan(gates=[('W', 0, 2.4, 2.2, .9)], court='Paving', floor='Makrana', N='W NJAAAAAAJN', E='W JJJAAAAAJJJ', S='W JAAAJJAAAJ', W='W NNJDAOADJNN')
WATERS.pool(R(-14.6, 14.6, -14.6, 14.6), 0, 1.2, .5, .2, rank=5)
WATERS.lay('isle', octagon(0, 0, 13), .5, 'Makrana', 7, 'Makrana')
for x0, x1, y0, y1 in ((-.9, .9, 6, 15.2), (-.9, .9, -15.2, -6), (6, 15.2, -.9, .9), (-15.2, -6, -.9, .9)):
    WATERS.lay(f'bridge {x0:.0f} {y0:.0f}', R(x0, x1, y0, y1), .36, 'Makrana', 6, 'Makrana')
WATERS.put('Bangla gilt', 0, 0, .5, 0, 1.15)
WATERS.put('Divan', 0, .3, .85)
for s in (-1, 1):
    for q in (-1, 1):
        WATERS.put('Fountain', q * 9.6, s * 9.6, -.14)
        WATERS.lay(f'jet stand {q}{s}', octagon(q * 9.6, s * 9.6, 2.3), -.14, 'Makrana', 7, 'Makrana')
        WATERS.plot(*sorted((q * 3, q * 21.4)), *sorted((s * 18.0, s * 24.6)), kinds=((4, 0), (1, 3))[q > 0])
        for i in range(4):
            WATERS.tree(q * (6 + 4.4 * i), s * 21.3, .5 if i % 2 else .38, 'cypress' if i % 2 else 'broad', -.3)
        WATERS.put('Flower jar', q * 16.6, s * 16.4)
WATERS.row('Bangla small', [(-20, 29.4), (20, 29.4), (-20, -29.4), (20, -29.4)], 5.12)
WATERS.row('Swing', [(-7., -29.2), (7., -29.2)], .6)
WATERS.row('Divan blue', [(26, 4.8), (26, -4.8)], .6, -pi / 2)
terrace(WATERS, 6, ['Roof bed', 'Awning blue', 'Roof bed', 'Stair head', 'Awning red', 'Roof bed', 'Awning gold'], 'NES')

# ---- the baths, east of the garden court

BATHYARD = Court('Baths court', R(375, 404, -201, -183), 'Z2', 'Women baths')
BATHYARD.plan(gates=[('W', 3, 2.0, 2.1, .8, .5)], court='Paving', floor='Makrana', bare=4.8, S='S NAAAAAAN')
BATHYARD.pool(R(-5, 5, .5, 4.6), 0, .8, .4, .16, rank=5)
BATHYARD.put('Fountain', 0, 2.55, -.12)
for s in (-1, 1):
    BATHYARD.tree(s * 10.5, 5.2, .55)
    BATHYARD.put('Flower jar', s * 6.6, 6.2)
    BATHYARD.put('Divan' if s < 0 else 'Divan blue', s * 5, -6, .6, pi)

BATHS = Court('Baths', R(375, 404, -246, -201), 'Z2', 'Women baths')
BATHS.lay('floor', R(-14.5, 14.5, -22.5, 22.5), .6, 'Paving', 3)
BATHS.lay('furnace yard', R(-13.9, 13.9, -21.9, -9), 0, 'Flagstone', 4)
BATHS.put('Well', -8.5, -16.5, 0, .4)
BATHS.row('Logs', [(4, -18.5), (9.5, -18.2)])
BATHS.put('Jars', -3, -12)
BATHS.tree(-11, -11.5, .7)


@BATHS.draw
def _(k):
    """Three warm rooms by three under low domes with glass eyes; water tank and furnace on the south side."""
    box_ = ((-14.5, 22.5), (14.5, 22.5), (14.5, -9), (-14.5, -9))
    for p, q in zip(box_, box_[1:] + box_[:1]):
        lane_wall(k, p, q, 5.6)
    for p, q in (((14.5, -9), (14.5, -22.5)), ((14.5, -22.5), (-14.5, -22.5)), ((-14.5, -22.5), (-14.5, -9))):
        lane_wall(k, p, q, 3.6, holes=[(10., 2.4, 2., .8)] if p[1] == q[1] else ())
    roof(k, -14.2, 14.2, -8.7, 22.2, 4.7)
    xs, ys = (-9.4, 0, 9.4), (-3.6, 7, 17.4)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            r = 3.6 if (i, j) == (1, 1) else 2.5 if 1 in (i, j) else 1.9
            k.lat(PLASTER, x, y, 4.85, [(r * 1.22, 0), (r * 1.22, .35), (r * 1.1, .45), (r * 1.06, .7), (r * 1.1, .72), (r * 1.1, .82), (r, .85),
                                        (r * .97, .85 + r * .2), (r * .83, .85 + r * .42), (r * .6, .85 + r * .58), (r * .3, .85 + r * .67), (0, .85 + r * .7)], 24)
            for ring_, n in ((.35, 6), (.70, 10)):                  # the glass eyes
                for a in range(n):
                    t = a * math.tau / n + ring_
                    z = 4.85 + .85 + r * (.66 if ring_ < .5 else .52)
                    k.lat(RED, x + r * ring_ * cos(t), y + r * ring_ * sin(t), z - .05, [(.2, 0), (.2, .14), (.13, .14), (0, .10)], 7)
            k.fin(x, y, 4.85 + .85 + r * .69, .55)
    k.box(PLASTER, 6, -11.3, 0, 12, 4.6, 3.4)                       # tank of the boiler, its stoke hole and flue
    k.box(WATER, 6, -11.3, 3.2, 11.4, 4.0, .02)
    k.box(PLASTER, 6, -13.5, 3.4, 12, .3, .4)
    k.box(RED, 6, -13.62, 0, 12.1, .1, .8)
    head(k, RED, PLASTER, 4, -13.66, .9, 1.3, .6, .9, .16, 0)
    k.box(SLATE, 4, -13.62, 0, 1.2, .04, 1.3)
    k.box(PLASTER, 11, -11, 3.4, 1.3, 1.3, 5.6)
    k.box(RED, 11, -11, 8.9, 1.6, 1.6, .2)
    for i in range(8):
        k.rod(COPPER, (-4 + i, -9.3, 2.6), (-3 + i, -9.3, 2.6), .07, n=7)


# ---- south rows: kitchens, sunk garden house, red house, channel court; household court, mosque, two small houses, orchard house

COOKS = Court('Kitchens', R(197, 238, -308, -252), 'Z2', 'Women kitchens')
COOKS.plan(hf=.3, gates=[('N', 0, 2.6, 2.3, .9, .6), ('S', 0, 2.2, 2.1, .8)], court='Flagstone', floor='Flagstone', bare=4.6, E='P AAAJDAAAAA', W='P AAAADAAAJA')
for i, y in enumerate((-21.5, -16., -10.4, 5.6, 11.2, 22.4)):
    COOKS.put('Oven', -19.0, y, .3, pi / 2)
for y in (-19, 2.7, 8.2, 14):
    COOKS.put(('Grindstones', 'Jars')[int(y) % 2], 17, y, .3, -pi / 2)
COOKS.row('Bales', [(17.2, -13.5), (17.4, -7.6)], .3, -pi / 2)
COOKS.pool(R(-5, 5, -8, -5), .0, .45, .5, .3, 'Dholpur')
COOKS.channel(-.25, .25, -27, -9.2, 0, .2, .02)
COOKS.put('Well', 0, 4.5)
COOKS.row('Logs', [(-6, 17), (-6.2, 19.4)])
COOKS.put('Plane tree seat', 7, 15)
COOKS.tree(7, 15, 1.0, z=.5)
COOKS.row('Hearth', [(7.5, -14), (4.2, -17.5), (-6.5, -15)])
COOKS.row('Jars', [(8, -5.5), (-8.4, 5)])
COOKS.put('Fodder', 9.8, -21, 0, pi / 2)

SUNK = Court('House of the sunk garden', R(244, 298, -308, -252), 'Z2', 'Women mansions')
SUNK.plan(gates=[('S', 0, 2.2, 2.2, .8, .8)], court='Flagstone', floor='Makrana',
          N='W JAAAAAAAJ', E='S NAAAADNNDAAAAN', S='S NDJAAAOAAAJDN', W='S NDAAAAAAAAAADN')
for s in (-1, 1):
    for q in (-1, 1):
        SUNK.plot(*sorted((q * 2.0, q * 17.6)), *sorted((-.6 + s * 2.0, -.6 + s * 17.4)), -1.5, (0, 3, 4, 1) if q > 0 else (2, 1, 5, 0), 1.2, 'Dholpur')
        for i, (x, y) in enumerate(((5.6, 5.6), (13.6, 5.8), (5.7, 13.4), (13.8, 13.6))):
            if (i + (s > 0)) % 4:
                SUNK.tree(q * x, -.6 + s * y, .5, z=-1.5)
SUNK.channel(-.4, .4, 2.2, 21.8)
SUNK.channel(-.4, .4, -22.8, -3.4)
SUNK.channel(2.2, 21.8, -1.0, -.2)
SUNK.channel(-21.8, -2.2, -1.0, -.2)
SUNK.pool(R(-2.0, 2.0, -2.6, 1.4), 0, .7, .35, .16, rank=6)
SUNK.put('Fountain', 0, -.6, -.1)
SUNK.row('Bangla gilt', [(-18.4, 24.9), (18.4, 24.9)], 5.12, 0, .85)
SUNK.row('Divan', [(-4.9, 24.6), (9.8, 24.6)], .6)
SUNK.put('Divan blue', 0, 25, .6)
SUNK.put('Swing', 4.9, 24.4, .6)
terrace(SUNK, 7, ['Stair head', 'Roof bed', 'Awning red', 'Roof bed', 'Bangla small', 'Roof bed', 'Awning blue'], 'ESW')


@SUNK.draw
def _(k):
    """Rows of small niches for lamps and flowers in the walls that hold up the walks."""
    for s in (-1, 1):
        for q in (-1, 1):
            cx, cy = q * 9.8, -.6 + s * 9.7
            with moved(k, z=-1.5):
                steps(k, q * 3.4, -.6 + s * 2.0, pi if s > 0 else 0, 1.5, 1.4, RED, 6)
            for r, d, L in ((0, 7.7, 15.6), (pi, 7.7, 15.6), (pi / 2, 7.8, 15.4), (-pi / 2, 7.8, 15.4)):
                with moved(k, cx - d * sin(r), cy + d * cos(r), r, -1.5):
                    for i in range(9):
                        panel(k, PLASTER, ((i + .5) / 9 - .5) * L, .35, 1.0, .85, -.01, -1, .07, .03, SLATE if i % 2 else VINES)
                    k.box(PLASTER, 0, 0, 1.3, L, .16, .12)


REDHOUSE = Court('Red house', R(304, 352, -308, -252), 'Z2', 'Women mansions')
REDHOUSE.plan(gates=[('S', 9, 2.2, 2.2, .7, .6)], court='Flagstone', floor='Agra', out=PALE,
              N='T naaaaaaaan/UUUVVVVUUU', E='T ndaaaajjaadn/UUVVUUUUVVUU', S='T dnojaaaajn/VVUUUUUUVV', W='T ndaajjaaaadn/VVUUUUUUUUVV')
REDHOUSE.lay('step 1', R(-8, 8, -8, 8), -.25, 'Agra', 3, 'Dholpur')
REDHOUSE.lay('step 2', R(-7.2, 7.2, -7.2, 7.2), -.5, 'Agra', 4, 'Dholpur')
REDHOUSE.pool(R(-6.4, 6.4, -6.4, 6.4), -.5, .8, 0, .0, 'Dholpur', rank=5)
REDHOUSE.lay('seat', R(-1.6, 1.6, -1.6, 1.6), .1, 'Makrana', 7, 'Dholpur')
REDHOUSE.lay('seat bridge', R(-.6, .6, -8.1, -1.5), .02, 'Agra', 6, 'Dholpur')
REDHOUSE.put('Chhatri red', 0, 0, .1, 0, .85)
for s in (-1, 1):
    for q in (-1, 1):
        REDHOUSE.put('Plane tree seat', q * 13, s * 16.5, 0, 0, .7)
        REDHOUSE.tree(q * 13, s * 16.5, .6, z=.35)
        REDHOUSE.put('Chhatri red', q * 20.4, s * 24.6, 8.4)
REDHOUSE.row('Divan', [(-1.8, 24.6)], .6)
REDHOUSE.row('Divan blue', [(5.4, 24.6), (-9, 24.6)], 4.6)
REDHOUSE.put('Swing', 5.4, 24.4, .3)
REDHOUSE.put('Bangla small', 0, 24.8, 8.4)
terrace(REDHOUSE, 8, ['Roof bed', 'Awning gold', 'Stair head', 'Roof bed', 'Awning red'], 'ESW')

CHUTES = Court('Court of the long channel', R(358, 404, -308, -252), 'Z2', 'Women mansions')
CHUTES.plan(gates=[('S', 5.2, 2.2, 2.2, .8, .7)], court='Paving', floor='Makrana', N='W NJAAAJN', E='S AAAANDDDNAAAA', S='W NJODDJN', W='S NDAAAAAAAAADN')
CHUTES.lay('middle terrace', R(-9, 9, -7, 7), .5, 'Makrana', 4, 'Dholpur')
CHUTES.pool(R(-.8, .8, 7.0, 21.8), 0, .4, .3, .12, rank=6)
CHUTES.pool(R(-.8, .8, -15, -7.0), 0, .4, .3, .12, rank=6)
CHUTES.pool(R(-4, 4, -20.6, -15), 0, .8, .4, .16, rank=7)
CHUTES.put('Fountain', 0, -17.8, -.1)
CHUTES.put('Baradari', 0, 0, .5, pi / 2)
for s in (-1, 1):
    CHUTES.plot(*sorted((s * 2.2, s * 8.4)), 8.0, 21, kinds=(2, 0) if s > 0 else (3, 1))
    CHUTES.plot(*sorted((s * 2.2, s * 8.4)), -14.4, -8, kinds=(1, 4))
    for i in range(3):
        CHUTES.tree(s * 5.3, 10.6 + 3.9 * i, .5, 'cypress', -.3)
    CHUTES.tree(s * 5.3, -11.2, .5, z=-.3)
    for y in (-18, -9, 9, 18):
        CHUTES.tree(s * 13.6, y, .55)
        CHUTES.put('Flower jar', s * 10.6, y)
    CHUTES.put('Chhatri', s * 19.6, 25, 5.12, 0, .9)
CHUTES.row('Divan', [(-5.2, 24.8)], .6)
CHUTES.put('Swing', 0, 24.6, .6)
terrace(CHUTES, 9, ['Roof bed', 'Bangla small', 'Awning blue', 'Stair head', 'Roof bed', 'Awning red', 'Bangla small'])

SERVANTS = Court('Court of the household', R(197, 250, -372, -314), 'Z2', 'Women service')
SERVANTS.plan(hf=.3, gates=[('N', 0, 2.4, 2.1, .8, .5)], court='Loam', floor='Flagstone', N='S NDNDNAOANDNDN', E='S NDNDNDNANDNDNDN', S='S DNDNAAAAANDND', W='S NDNDNDNANDNDNDN')
SERVANTS.lay('way in', R(-1.6, 1.6, 3.2, 24.5), .02, 'Flagstone', 3)
SERVANTS.lay('long platform', R(-11, 11, -3.2, 3.2), .45, 'Flagstone', 3, 'Dholpur')
for x in (-8, 0, 8):
    SERVANTS.tree(x, 0, .95, z=.45, pit=True)
SERVANTS.put('Well', -10, 12)
SERVANTS.pool(R(-1.5, 6, 10.6, 13.6), 0, .5, .4, .35, 'Dholpur')
SERVANTS.row('Roof bed', [(-13.5, -11), (-10.5, -13), (14.5, -5), (14.5, 9.4)], 0, .3)
SERVANTS.row('Hearth', [(9.5, -14), (-15, 3)], 0, 1.)
SERVANTS.put('Dye rack mixed', 3, -14, 0, 0, .75)
SERVANTS.row('Jars', [(12, 13.6), (-19, -19.5), (19, 20)])
SERVANTS.row('Spinning wheel', [(3, 1.8), (5.4, -1.6)], .45, 1.)
SERVANTS.row('Baskets', [(-4, 1.7)], .45)
terrace(SERVANTS, 10, ['Stair head', 'Roof bed', 'Roof bed', 'Stair head', 'Awning gold', 'Roof bed', 'Roof bed', 'Roof bed'])

PRAYER = Court('Small mosque', R(256, 300, -372, -314), 'Z2', 'Women mosque')
PRAYER.plan(gates=[('E', 0, 2.2, 2.2, .8, .7)], court='Paving', floor='Makrana', N='S NAAAAAAAAN', E='S NDNNAAAOAAANNDN', S='S NAAAAAAAAN', W='W JNNAAAAANNJ')
PRAYER.lay('prayer ground', R(-15.4, -6.6, -21, 21), .03, 'Flagstone', 3)
PRAYER.lay('way from the gate', R(4.4, 17.6, -1.6, 1.6), .03, 'Flagstone', 3)
PRAYER.pool(R(-3.6, 3.6, -5.6, 5.6), 0, .7, .45, .2, rank=5)
PRAYER.put('Fountain', 0, 0, -.1)
for s in (-1, 1):
    PRAYER.tree(10, s * 14, .6)
    PRAYER.put('Flower jar', 6, s * 8.6)
    for i in range(2):
        PRAYER.tree(-8 + 6 * i, s * 17, .42, 'cypress')
terrace(PRAYER, 11, ['Stair head', 'Bangla small'], 'E')


@PRAYER.draw
def _(k):
    """Three domes over the prayer hall, a taller middle arch, slender corner towers, the niche towards Mecca in the back wall."""
    for y, r in ((-7.9, 1.75), (0, 2.35), (7.9, 1.75)):
        k.box(PLASTER, -19.2, y, 4.9, r * 2.5, r * 2.5, .5)
        k.lat(PLASTER, -19.2, y, 5.4, [(r * 1.02, 0), (r * 1.02, .8), (r * 1.1, .84), (r * 1.1, .96), (0, 1)], 32)
        for i in range(12):
            with moved(k, -19.2, y, i * pi / 6, 5.4):
                panel(k, RED, 0, .16, r * .42, .52, -r * 1.02, -1, .04, .03, VINES)
        k.dome(MARBLE, -19.2, y, 6.4, r, r * 1.5)
    with moved(k, -16.35, 0, pi / 2):                               # raised front over the middle bay
        k.box(PLASTER, 0, 0, 5.75, 5.2, .5, 1.5)
        panel(k, RED, 0, 5.95, 4.6, 1.0, -.25, -1, .08, .04, VINES)
        crest(k, PLASTER, 5.2, 7.2, .7, 0, 7)
        for s in (-1, 1):
            k.lat(PLASTER, s * 2.6, 0, 5.1, [(.24, 0), (.22, 2.6), (.34, 2.75), (.34, 2.85), (.2, 2.9), (.24, 3.1), (.12, 3.4), (0, 3.5)], 8)
            k.fin(s * 2.6, 0, 8.5, .5)
    for s in (-1, 1):
        x, y = -21.6, s * 28.6
        k.lat(PLASTER, x, y, 0, [(.75, 0), (.75, 1.), (.62, 1.1), (.55, 6.4), (.8, 6.6), (.8, 6.75), (.5, 6.8), (.45, 8.2), (.7, 8.35), (.62, 8.45), (.6, 8.8), (.3, 9.4), (0, 9.6)], 8)
        k.fin(x, y, 9.5, .7)
    with moved(k, -20.95, 0, pi / 2):
        head(k, GILT, MARBLE, 0, 0, 2.6, 1.6, .9, 1.4, .3, 9, 4, RICH)
        k.box(MARBLE, 0, .12, .6, 1.6, .04, 3)
        panel(k, MARBLE, 0, .75, 1.3, 1.6, .10, -1, .06, .03, FLORA, True)
        for s in (-1, 1):
            k.lat(MARBLE, s * .95, -.1, .6, [(.14, 0), (.09, .2), (.08, 1.8), (.14, 2.0)], 10)
    for i in range(3):                                              # the three steps of the preacher
        k.box(MARBLE, -20.7, 1.9, .6, .9, .9 - .3 * i, .3 * (i + 1))


LONGHOUSE = Court('House of the vine walk', R(306, 326.4, -372, -314), 'Z2', 'Women small houses')
LONGHOUSE.plan(gates=[('W', -20.5, 2.0, 2.1, .7, .5)], court='Flagstone', bare=3.9, N='S DAAAAD', S='S NDAADN')
LONGHOUSE.channel(-.3, .3, -14, 13.4)
LONGHOUSE.pool(R(-3, 3, 13.4, 18.6), 0, .7, .35, .16, rank=5)
LONGHOUSE.put('Fountain', 0, 16, -.1)
for s in (-1, 1):
    LONGHOUSE.plot(*sorted((s * 2.4, s * 8.9)), -13.6, 12.6, kinds=(0, 2) if s > 0 else (4, 3))
    for i in range(4):
        LONGHOUSE.tree(s * 6.6, -10.4 + 6.6 * i, .42, z=-.3)
LONGHOUSE.row('Vine arch', [(0, -11 + 6 * G * i) for i in range(5)])
LONGHOUSE.row('Vine arch leaves', [(0, -11 + 6 * G * i) for i in range(5)])
LONGHOUSE.put('Divan', 1.6, 26.6, .6)
LONGHOUSE.put('Bangla small', -4.5, 26.6, 4.32)
LONGHOUSE.put('Roof bed', 3, 26.6, 4.32)

TWOYARDS = Court('House of the two yards', R(331.6, 352, -372, -314), 'Z2', 'Women small houses')
TWOYARDS.plan(gates=[('E', -20, 2.0, 2.1, .7, .5)], court='Agra', out=PALE, bare=4.2, N='T DAAAD')
TWOYARDS.pool(R(-2.6, 2.6, 6, 11.2), 0, .7, .4, .2, 'Dholpur')
TWOYARDS.put('Fountain', 0, 8.6, -.06)
TWOYARDS.put('Plane tree seat', -4.4, -16)
TWOYARDS.tree(-4.4, -16, .9, z=.5)
TWOYARDS.put('Covered cart', 4.4, -13.6, 0, .4)
TWOYARDS.put('Well', 5.2, -24.6, 0, 0, .8)
TWOYARDS.row('Flower jar', [(-7, 3), (7, 3), (-7, 14), (7, 14)])
for s in (-1, 1):
    TWOYARDS.tree(s * 6.6, 8.6, .5)
TWOYARDS.put('Chhatri red', 0, 26, 4.45)
TWOYARDS.put('Divan', -3.8, 26.4, .6)
TWOYARDS.put('Swing', 0, 26, .6, 0, .83)


@TWOYARDS.draw
def _(k):
    wall(k, PALE, -9.6, 9.6, -2.6, .6, 0, 4.0, [(0, 2.2, 0, 2.1, .8, 'door')], RED, 9, 4, RICH)
    for s in (-1, 1):
        for x in (-7.6, -4.8, -2.4, 2.4, 4.8, 7.6):
            panel(k, RED, x, .4, 1.9, 2.6, -2.6 + s * .3, s, .08, .04, VINES if abs(x) == 4.8 else None)
        k.box(RED, 0, -2.6, 3.2, 19.2, .74, .1)
    crest(k, PALE, 19.2, 4.0, .8, -2.6, 24, .3)


ORCHARD = Court('Orchard house', R(358, 400, -372, -314), 'Z2', 'Women orchard house')
ORCHARD.plan(gates=[('W', 0, 2.2, 2.2, .8, .6)], court=None, floor='Flagstone', bare=4.2, N='S NDAAAAAAAADN')
ORCHARD.lay('ground', R(*ORCHARD.i), 0, 'Loam', 2)
ORCHARD.lay('terrace', R(-8.2, 8.2, -6.6, 6.6), .8, 'Paving', 4, 'Dholpur')
ORCHARD.put('Baradari', 0, 0, .8)
for r, x, y in ((0, 0, -6.6), (pi, 0, 6.6), (pi / 2, 8.2, 0), (-pi / 2, -8.2, 0)):
    ORCHARD.drawn.append(lambda k, r=r, x=x, y=y: steps(k, x, y, r, .8, 2.4, RED, 4))
for n, (x0, x1, y0, y1) in enumerate(((-20.2, -8.2, -1.6, 1.6), (8.2, 20.2, -1.6, 1.6), (-1.6, 1.6, 6.6, 23.6), (-1.6, 1.6, -28.2, -6.6))):
    ORCHARD.lay(f'walk {n}', R(x0, x1, y0, y1), .02, 'Flagstone', 3)
    ORCHARD.channel(*((x0, x1, -.3, .3) if x1 - x0 > 5 else (-.3, .3, y0, y1)), level=.02)
for x in (-16.4, -10.4, -4.6, 4.6, 10.4, 16.4):
    for y in (-25, -18.4, -11.6, 11.6, 18.4):
        if not (x == 10.4 and y == -18.4):
            ORCHARD.tree(x, y, .62 + .1 * ((x * 7 + y) % 3))
ORCHARD.put('Swing frame', 10.4, -17.6, 0, .5)
ORCHARD.put('Swing', 10.4, -17.6, 0, .5)
ORCHARD.row('Divan', [(-1.6, 26.8), (5, 26.8)], .6)
terrace(ORCHARD, 12, ['Roof bed', 'Bangla small', 'Awning blue', 'Stair head'], 'N')


# ------------------------------------------------------------------ the workshops, Z1

lay('workshop ground', PART['Z1']['shape'], GROUND, 'Loam', 1, 'Z1', 'C')
lay('workshop street', R(73, 83, 100, 318), GROUND + .02, 'Flagstone', 2, 'Z1')
lay('workshop lane south', R(57, 67, 84, 100), GROUND + .01, 'Flagstone', 2, 'Z1')
lay('workshop lane 1', R(24, 139.6, 166, 173), GROUND + .02, 'Flagstone', 2, 'Z1')
lay('workshop lane 2', R(24, 139.6, 241, 248), GROUND + .02, 'Flagstone', 2, 'Z1')


def hall(c, x, y, r, n, top='vault', floor=True, doors=()):
    """One of Bernier's great halls: n broad arches open to the yard (-y before turning), a nave 8 gaz wide lit by high lattice windows,
    aisles on both sides. 18 gaz deep. x, y = middle of its front."""
    L, D, a, e = n * FAM['P']['w'], 18 * G, 6 * G, 14 * G

    def at(u, v): return x + u * cos(r) - v * sin(r), y + u * sin(r) + v * cos(r)
    if floor:
        c.lay(f'hall floor {len(c.drawn)}', [at(-L / 2, -.5), at(L / 2, -.5), at(L / 2, D), at(-L / 2, D)], .3, 'Flagstone', 3)

    @c.draw
    def _(k):
        c.tall = 1.
        for v, d in ((0, D), (a, .7), (e, .7)):
            side(c, k, 'P', 'H' * n, at(-L / 2, v), at(L / 2, v), .3, d)
        lane_wall(k, at(-L / 2, D), at(L / 2, D), 6.0)
        lane_wall(k, at(L / 2, D), at(L / 2, 0), 6.0)
        lane_wall(k, at(-L / 2, 0), at(-L / 2, D), 6.0)
        with moved(k, x, y, r):
            roof(k, -L / 2, L / 2, .1, a, 5.32)
            roof(k, -L / 2, L / 2, e, D - .3, 5.32)
            w = L / n
            for v, s in ((a, -1), (e, 1)):
                k.box(PLASTER, 0, v, 5.3, L, .5, .95)
                k.box(PLASTER, 0, v, 7.55, L, .5, .65)
                for i in range(n):                                  # three high lights to a bay, with stone bars
                    for u in (-1, 0, 1):
                        X = (i + .5) * w - L / 2 + u * 1.3
                        for q in (-.3, 0, .3):
                            k.box(MARBLE, X + q, v, 6.25, .05, .08, 1.3)
                        for q in (.33, .8):
                            k.box(MARBLE, X, v, 6.25 + q, 1.06, .07, .05)
                    for u in (-2.4, -.65, .65, 2.4):
                        k.box(PLASTER, (i + .5) * w - L / 2 + u, v, 6.25, .24 if abs(u) < 1 else .92, .5, 1.3)
                k.box(RED, 0, v + s * .1, 5.95, L, .5, .12)
                k.box(RED, 0, v + s * .16, 8.1, L + .3, .75, .14)
                for i in range(n + 1):
                    k.box(RED, i * w - L / 2, v + s * .25, 5.3, .5, .3, 2.8)
                for i in range(n * 2):
                    k.batt(PLASTER, ((i + .5) / n / 2 - .5) * L, v + s * .32, 8.24, w / 2 * .5, .62, .14)
            m, h = (a + e) / 2, (e - a) / 2 + .1
            if top == 'domes':
                for i in range(n):
                    u, q = (i + .5) * w - L / 2, 2.35 if i % 2 == n // 2 % 2 else 2.0
                    k.lat(PLASTER, u, m, 8.1, [(3.1, 0), (3.1, .3), (q * 1.12, .32), (q * 1.12, .8), (q, .84), (q * .98, .84 + q * .25), (q * .84, .84 + q * .52),
                                               (q * .6, .84 + q * .72), (q * .3, .84 + q * .83), (0, .84 + q * .87)], 32)
                    k.fin(u, m, 8.1 + .8 + q * .86, .6)
                roof(k, -L / 2, L / 2, a, e, 8.1)
            else:
                skins = ((FLAG if top == 'tiles' else PLASTER, 0.), (PLASTER, -.16))
                rise = 3.1 if top == 'vault' else 2.7
                pts = k.path(2 * h, rise)[::2] if top == 'vault' else [(-h, 0), (0, rise), (h, 0)]
                for mt, d in skins:
                    i = len(k.F)
                    skin(k, mt, [[(u, m + p * (1 + d / h), 8.16 + max(0., q) + d) for p, q in pts] for u in (-L / 2 - .2, L / 2 + .2)])
                    if top == 'vault':
                        k.smooth[id(k.F)].append((i, len(k.F)))
                if top == 'tiles':
                    for i in range(round(L / .8)):
                        u = (i + .5) / round(L / .8) * L - L / 2
                        for q in (-1, 1):
                            k.rod(RED, (u, m + q * h, 8.24), (u, m, 8.24 + rise), .09, n=5)
                    k.rod(RED, (-L / 2 - .3, m, 8.25 + rise), (L / 2 + .3, m, 8.25 + rise), .16, n=7)
                else:
                    for i in range(1, n):                           # ribs over the vault, and finials
                        u = i * w - L / 2
                        for (p, q), (p2, q2) in zip(pts, pts[1:]):
                            k.rod(RED, (u, m + p, 8.2 + max(0, q)), (u, m + p2, 8.2 + max(0, q2)), .11, n=5)
                    for u in (-L / 2 + 1, 0, L / 2 - 1):
                        k.fin(u, m, 8.15 + rise, .8)
                for s in (-1, 1):                                   # gable ends with a window
                    for (p, q), (p2, q2) in zip(pts, pts[1:]):
                        k.face(PLASTER, (s * L / 2, m + p, 8.16 + max(0, q)), (s * L / 2, m + p2, 8.16 + max(0, q2)), (s * L / 2, m + p2, 8.1), (s * L / 2, m + p, 8.1))
                    with moved(k, s * L / 2, m, s * pi / 2, 8.3):
                        panel(k, RED, 0, 0, 1.6, 1.5, 0, -1, .1, .07, SLATE)
                        lattice(k, RED, -.7, .7, .1, 1.4, -.05, .35, .03, .06)
            for s in (-1, 1):                                       # upper end walls of the nave
                with moved(k, s * L / 2, m, s * pi / 2):
                    k.box(PLASTER, 0, .1, 5.3, 2 * h, .4, 2.86)
                    for u in (-1.7, 1.7):
                        panel(k, RED, u, 6.0, 2.2, 1.7, -.1, -1, .1, .06, SLATE)
    return at


WEAVERS = Court('Weavers yard', R(83, 134, 173, 241), 'Z1', 'Workshops weavers')
WEAVERS.plan(hf=.3, gates=[('E', -4, 3.0, 2.5, 1.0, .8), ('W', -4, 2.4, 2.3, .9, .6)], court='Loam', floor='Flagstone', bare=4.6, S='P AAJADAJAA')
at = hall(WEAVERS, 0, WEAVERS.Y - .6 - 18 * G, 0, 8)
for i in range(8):                                                  # two rows of looms in the hall, a third under the south arches
    u = (i - 3.5) * FAM['P']['w']
    WEAVERS.put('Loom', *at(u, 7.6), .3)
    if i % 2:
        WEAVERS.put('Loom', *at(u, 1.2), .3)
    else:
        WEAVERS.put(('Spinning wheel', 'Cloth rolls')[i // 2 % 2], *at(u, 2.6), .3, .4)
WEAVERS.row('Bales', [at(-20, 12.4), at(8, 12.6)], .3)
WEAVERS.row('Cloth rolls', [(-20, -30.2), (19.6, -30.3)], .3)
WEAVERS.row('Spinning wheel', [(-8.6, -29.6), (-7, -28.8), (8.2, -29.4), (9.8, -30.2), (12.4, -28.8)], .3, .5)
WEAVERS.lay('paved cross', R(-25, 25, -5.8, -2.2), .03, 'Flagstone', 3)
WEAVERS.lay('paved axis', R(-1.8, 1.8, -27.5, 18.7), .03, 'Flagstone', 3)
for x, w in ((-18.5, 'Warp'), (-14.6, 'Warp dark'), (14.8, 'Warp'), (18.6, 'Warp dark')):
    WEAVERS.put(w, x, 8.2)
for x, w in ((-18.6, 'Warp dark'), (-14.8, 'Warp'), (18.4, 'Warp')):
    WEAVERS.put(w, x, -15.4)
WEAVERS.put('Dye rack blue', -8.2, 6.2, 0, .12)
WEAVERS.put('Dye rack mixed', 8.2, 10.6, 0, -.1)
WEAVERS.put('Dye rack', 8.6, -10, 0, .06)
WEAVERS.put('Well', -7.4, -14.4)
WEAVERS.pool(R(5.4, 11.4, -19.6, -17), 0, .5, .35, .35, 'Dholpur')
for x, y, s in ((-8, 13.4, .85), (7.4, 2.4, .8), (-22.8, -25, .7), (22.6, -24.6, .75), (12.8, -4 - 6, .7)):
    WEAVERS.tree(x, y, s)
WEAVERS.put('Plane tree seat', -8, 13.4, -.12)

PAINTERS = Court('Painters court', R(83, 134, 100, 166), 'Z1', 'Workshops painters')
PAINTERS.plan(gates=[('W', 0, 2.2, 2.2, .8, .8), ('E', 0, 2.2, 2.2, .8, .6)], court='Flagstone', floor='Paving',
              N='S DAAAJJJJJAAAD', E='S NAAAADAOADAAAAN', S='W NAAAAAAN', W='S NAAAADAOADAAAAN')
garden(PAINTERS, 15.6, 22.4, 4.6, 3 * G, kinds=(4, 1, 0, 2), tree=.45)
PAINTERS.pool(octagon(0, 0, 6), 0, .7, .4, .2, rank=6)
PAINTERS.put('Fountain', 0, 0, -.1)
for i in range(6):
    PAINTERS.put('Painting desk', (i - 2.5) * 4.7, -29.6, .6, pi + .15 * (-1) ** i)
for i in range(5):
    y = (-17, -13.5, 9.5, 13, 19)[i]
    PAINTERS.put('Painting desk', -23, y, .6, pi / 2)
    PAINTERS.put('Painting desk', 23, -y, .6, -pi / 2)
PAINTERS.row('Paper line', [(-9.5, -24.6), (9.5, -24.6)], 0)
PAINTERS.row('Paper line', [(-17.6, 8), (17.6, -8)], 0, pi / 2)
PAINTERS.row('Flower jar', [(-4.6, -4.6), (4.6, 4.6), (4.6, -4.6), (-4.6, 4.6)], -.35)
PAINTERS.row('Bangla small', [(-20, -30), (20, -30)], 5.12)
terrace(PAINTERS, 21, ['Awning blue', 'Stair head', 'Awning gold', 'Roof bed', 'Stair head'])

DYERS = Court('Dyers yard', R(24, 73, 173, 241), 'Z1', 'Workshops dyers')
DYERS.plan(hf=.3, gates=[('E', 6, 3.0, 2.5, 1.0, .8)], court='Flagstone', floor='Flagstone', bare=4.2, N='P AAAAAAAA')
DYERS.lay('vat terrace', R(-17, -3, -22, 18), .45, 'Agra', 3)
DYERS.channel(-10.3, -9.7, -21.4, 17.4, .45, .15, .02)
for i in range(6):
    y = -18.5 + 6.6 * i
    DYERS.put(('Dye vat', 'Dye vat red', 'Dye vat yellow')[i % 3], -13.4, y, .45, i)
    DYERS.put(('Dye vat red', 'Dye vat yellow', 'Dye vat')[(i + i // 2) % 3], -6.6, y + 1.2, .45, -i)
DYERS.put('Well', -10, 24.6, 0, pi / 2)
DYERS.pool(R(-16.8, -14, 21.6, 27), 0, .6, .4, .5, 'Dholpur')
for i, y in enumerate((-22.4, -17.6, -7.2, -2.4, 12.4, 17.4)):
    DYERS.put(('Dye rack', 'Dye rack blue', 'Dye rack mixed')[(i * 2) % 3], 6.6 + 1.2 * (i % 2), y, 0, .04 * (-1) ** i)
    if i != 2:
        DYERS.put(('Dye rack mixed', 'Dye rack', 'Dye rack blue')[i % 3], 16.6 + (i % 2), y + 1.4, 0, .05)
for i, (x, y) in enumerate(((15.6, -12.4), (6.2, 5.4), (13.6, 5.6), (20.4, 5.2), (7.6, -30))):
    DYERS.put(('Cloth lengths', 'Cloth lengths printed')[i % 2], x, y, 0, 0 if i else pi / 2)
DYERS.row('Cloth rolls', [(-14, 31), (3, 31), (14.4, 31)], .3)
DYERS.row('Bales', [(-8.4, 31), (8.6, 31.2)], .3)
for i in range(6):                                                  # a timber shed along the wall towards the fort wall: indigo cakes, madder, jars
    DYERS.put('Shed bay', -21.2, -26 + 4 * i, 0, pi / 2)
    DYERS.put(('Jars', 'Baskets', 'Bales')[i % 3], -21.4, -26 + 4 * i, 0, .5 * i)
DYERS.row('Logs', [(18, -30), (12, -30.4)])
for x, y, s in ((2, 27, .8), (20.4, 25, .8), (1, -29, .7), (-1, 6, .5)):
    DYERS.tree(x, y, s)

TAILORS = Court('Tailors and embroiderers', R(24, 73, 100, 166), 'Z1', 'Workshops tailors')
TAILORS.plan(hf=.45, gates=[('E', 0, 2.8, 2.5, 1.0, .8), ('S', 13, 2.4, 2.3, .9, .7)], court='Flagstone', floor='Flagstone', bare=4.6,
             E='P AAAJOJAAAD', W='S NAAAAAAAAAAAAAAAAN')
at = hall(TAILORS, -.6, 33 - .6 - 18 * G, 0, 6, 'domes')
for i in range(6):
    TAILORS.put(('Embroidery frame', 'Embroidery frame white')[i % 2], *at((i - 2.5) * FAM['P']['w'], 2.4), .3)
    TAILORS.put(('Embroidery frame white', 'Embroidery frame')[i % 2], *at((i - 2.5) * FAM['P']['w'], 8.0), .3)
for i, y in enumerate((-25, -19.4, -13.7, -8, 8, 13.8)):
    TAILORS.put(('Cloth rolls', 'Embroidery frame', 'Cloth rolls')[i % 3], 21, y, .45, -pi / 2)
for i in range(7):
    TAILORS.put(('Shoe bench', 'Shoe bench', 'Bales')[i % 3], -21.6, -26 + 6.5 * i, .45, pi / 2)
TAILORS.lay('cross walk', R(-20, 18, -1.6, 1.6), .02, 'Paving', 3)
TAILORS.lay('platform', R(-9, 5, -20, -6), .45, 'Flagstone', 3, 'Dholpur')
TAILORS.pool(R(-4, 0, -15, -11), .45, .6, .35, .2, rank=5)
for x, y in ((-6.6, -8.6), (2.6, -8.6), (-6.6, -17.4), (2.6, -17.4)):
    TAILORS.tree(x, y, .7, z=.45, pit=True)
TAILORS.put('Awning red', -2, 5.5, 0)
TAILORS.put('Awning gold', -2, -26, 0)
TAILORS.put('Cloth rolls', -2.6, 5.6)
TAILORS.put('Cloth rolls', -2, -26.2)
terrace(TAILORS, 22, ['Stair head', 'Awning blue', 'Roof bed'], 'W')

JOINERS = Court('Joiners and turners', R(24, 73, 248, 316), 'Z1', 'Workshops joiners')
JOINERS.plan(hf=.3, gates=[('E', -10, 3.6, 2.7, 1.1, .8)], court='Loam', floor='Flagstone', bare=4.2)
at = hall(JOINERS, -24.4 + 18 * G, 6, pi / 2, 7, 'vault')
for i in range(7):
    JOINERS.put(('Bench', 'Bench', 'Timber stack')[i % 3], *at((i - 3) * FAM['P']['w'], 2.6), .3, pi / 2)
    JOINERS.put(('Bench', 'Jars', 'Bench')[i % 3], *at((i - 3) * FAM['P']['w'], 8.4), .3, pi / 2)
for i in range(7):                                                  # open sheds of the turners and lacquer workers along the north wall
    JOINERS.put('Shed bay', -4.4 + 4 * i, 30.6)
    JOINERS.put(('Bench', 'Timber stack', 'Cloth rolls', 'Bench')[i % 4], -4.2 + 4 * i, 30.8, 0, 0, .85)
JOINERS.row('Saw pit', [(4, 10), (13, 14)], 0, .2)
JOINERS.row('Timber stack', [(17, 4), (17.4, -1), (0, 20.4), (6.4, 21), (-1.6, -18)], 0, .06)
JOINERS.row('Logs', [(3, 1), (4.2, 3.2), (15.6, 22.6), (-2, -24)], 0, -.1)
JOINERS.put('Kiln', 15, -24)
JOINERS.put('Kiln', 8, -25.6, 0, .4, .8)
JOINERS.row('Jars', [(18.6, -17), (12, -19), (3, -28)])
JOINERS.put('Well', 5, -14)
JOINERS.lay('way in', R(-7, 24.4, -11.8, -8.2), .03, 'Flagstone', 3)
for x, y, s in ((9, -2, .9), (-3, 8, .8), (20.4, -30, .7), (19.8, 12, .85)):
    JOINERS.tree(x, y, s)

SMITHS = Court('Goldsmiths and enamellers', R(83, 134, 248, 316), 'Z1', 'Workshops goldsmiths')
SMITHS.plan(gates=[('W', -10, 2.0, 2.2, .8, 1.2)], court='Paving', floor='Flagstone', out=PLASTER, bare=6.0,
            N='P AAJJAA', E='P JAJAADAJAJ', S='P JADDAJ', W='P JAAOJADAAJ')
SMITHS.lay('treasury plinth', R(-6.5, 6.5, 3.5, 16.5), .9, 'Makrana', 3, 'Dholpur')
SMITHS.pool(R(-4, 4, -17, -9), 0, .7, .4, .18, rank=5)
SMITHS.put('Fountain', 0, -13, -.1)
for i, y in enumerate((-22.6, -17, 0, 5.6, 17)):
    SMITHS.put('Forge', 22.2, y - .4, .6, -pi / 2)
    SMITHS.put('Forge' if i % 2 else 'Painting desk', -22, y, .6, pi / 2)
SMITHS.row('Forge', [(-14.2, 30.8), (14.2, 30.8)], .6)
SMITHS.row('Painting desk', [(-8.6, 30), (8.6, 30)], .6)
SMITHS.row('Jars', [(-9, -31), (9, -31)], .6)
for s in (-1, 1):
    SMITHS.tree(s * 13, -20, .6)
    SMITHS.tree(s * 13, 22.4, .6)
    SMITHS.tree(s * 13, -5, .5, 'cypress')
    SMITHS.put('Flower jar', s * 5.6, -7.6)
    SMITHS.put('Weapon rack', s * 9.4, 10, 0, s * pi / 2)
SMITHS.row('Chhatri', [(x, 10 + y) for x in (-3.2, 3.2) for y in (-3.2, 3.2)], 6.25, 0, .58)
terrace(SMITHS, 23, ['Stair head', 'Awning red', 'Stair head', 'Roof bed'])


@SMITHS.draw
def _(k):
    """The strong house where the finished pieces were kept: square, thick walls, one barred door, ribbed dome, four corner kiosks."""
    k.box(PALE, 0, 10, .9, 9, 9, 5.2)
    k.box(RED, 0, 10, .9, 9.3, 9.3, .7)
    k.box(RED, 0, 10, 5.0, 9.3, 9.3, .14)
    for i in range(4):
        with moved(k, 4.5 * sin(i * pi / 2), 10 - 4.5 * cos(i * pi / 2), i * pi / 2):
            if i == 0:
                portal(k, 1.5, 3.0, .7, 3.4, 5.2, PALE, OCHRE, .5, False, .0)
                leaves(k, 0, 1.45, 2.1, -.22, .9, 0)                # the wall is solid behind it, so the door stands in the arch
            for x in (-2.9, 2.9) if i == 0 else (-2.9, 0, 2.9):
                panel(k, OCHRE, x, 1.9, 2.2, 2.8, 0, -1, .1, .06, None)
                panel(k, RED, x, 3.0, .7, .9, -.02, -1, .08, .05, SLATE)
                for u in (-.18, 0, .18):
                    k.box(SLATE, x + u, -.06, 3.06, .04, .04, .8)
            eave(k, RED, OCHRE, 9.8, 6.1, 0, 1.2, .34, .9, .8)
            crest(k, PALE, 9.2, 6.2, .95, .1, 9)
            for j in range(4):
                k.box(MARBLE, 0, -2.17 - .32 * j, -.05, 2.4, .34, .05 + .9 * (4 - j) / 5) if i == 0 else None
    k.lat(PALE, 0, 10, 6.1, [(3.0, 0), (3.0, 1.3), (3.15, 1.35), (3.15, 1.5), (0, 1.55)], 16)
    k.dome(MARBLE, 0, 10, 7.6, 2.6, 3.8)


LANE1 = Court('Workshop street', R(73, 83, 100, 316), 'Z1', 'Workshops street')
LANE1.put('Lane gate', 0, -107.6, 0, 0, 1.35)
for i in range(10):
    LANE1.tree(3.9 * (-1) ** i, -96 + 21 * i, .7)
LANE1.row('Ox cart', [(-3.2, -60), (3., 30), (-3.1, 82)], 0, pi / 2)
LANE1.row('Bales', [(-3.6, -52), (3.8, 40)], 0, .2)
LANE1.row('Jars', [(3.9, -20), (-3.8, 12)])
LANE1.put('Trough', 3.8, 58, 0, pi / 2)
for y in (-38.5, 36.5):
    LANE1.put('Lane gate', 56, y, 0, pi / 2, 1.12)

# ------------------------------------------------------------------ the south-west: the Nazir's court, guard camp, parade ground, orchard

lay('south ground', PART['Z3']['shape'], GROUND, 'Loam', 1, 'Z3', 'C')

NAZIR = Court('Court of the Nazir', outline_of('32'), '32', 'Court of the Nazir', 'C')
NAZIR.plan(hf=.15, gates=[('E', 0, 3.0, 2.6, 1.1, 1.0)], part='32a', court='Flagstone', floor='Flagstone', out=PALE, bare=6.0, S='W NDAAAAADN')
NAZIR.lay('hall floor', R(-26.5, 26.5, -24.5, -18.5), .6, 'Paving', 4, 'Dholpur')
NAZIR.lay('north floor', R(-20.5, 20.5, 18.5, 24.5), .15, 'Flagstone', 4)
NAZIR.lay('west floor', R(-26.5, -20.5, -18.5, 24.5), .15, 'Flagstone', 4)
for y0, y1 in ((2.6, 24.5), (-18.5, -2.6)):
    NAZIR.lay(f'east floor {y0:.0f}', R(20.5, 26.5, y0, y1), .15, 'Flagstone', 5)
NAZIR.lay('east way', R(18.4, 26.5, -2.6, 2.6), 0, 'Flagstone', 6)
NAZIR.lay('platform', R(-7, 7, -9, 1), .6, 'Paving', 3, 'Dholpur')
NAZIR.put('Awning red', 0, -4, .6, 0, 1.3)
NAZIR.put('Divan blue', 0, -3.6, .6)
NAZIR.pool(R(-3, 3, 6, 12), 0, .7, .4, .18, rank=5)
NAZIR.put('Fountain', 0, 9, -.1)
for s in (-1, 1):
    NAZIR.plot(*sorted((s * 8, s * 17.4)), 4.4, 14.6, kinds=(1, 3))
    NAZIR.tree(s * 12.8, 9.5, .9, z=-.3)
    NAZIR.tree(s * 14.6, -10, .55, 'cypress')
    NAZIR.put('Flower jar', s * 8, -12)
    NAZIR.put('Chhatri red', s * 23, -21.5, 5.2)
    NAZIR.put('Divan', s * 4.6, -21.6, .6, pi)
NAZIR.row('Painting desk', [(-15.4, 21), (-5.1, 21), (5.1, 21)], .15)
NAZIR.row('Weapon rack', [(18.6, 6.4), (18.6, -6.4)], 0, pi / 2)
NAZIR.put('Drums', 14.6, 3.6, 0, -pi / 2)


@NAZIR.draw
def _(k):
    """Three sides are the carved red arcade of the great courts, lowered to 6 m; the fourth is the white hall of five arches."""
    up, tall = .15, (PART['32a']['top'] - .15) / 6.6
    key = min(B.arcades, key=lambda q: abs(q - 5.28), default=None)
    if key is None or abs(key / 5.28 - 1) > .04:
        key = 5.28
        B.arcades[key] = P3['arcade_mesh'](key)
        B.arcades[key].name = 'QM6 Arcade bay 5.28'
    for p, q, n in (((-20.5, 18.5), (20.5, 18.5), 8), ((20.5, 18.5), (20.5, -18.5), 7), ((-20.5, -18.5), (-20.5, 18.5), 7)):
        L, r = math.dist(p, q), atan2(q[1] - p[1], q[0] - p[0])
        for i in range(n):
            t = (i + .5) * L / n
            at_ = NAZIR.M @ Matrix.Translation((p[0] + t * cos(r), p[1] + t * sin(r), up)) @ Matrix.Rotation(r, 4, 'Z')
            if r < 0 and i == n // 2:                               # the way in
                B.add(B.mesh('Quarter P O'), at_ @ Matrix.Diagonal((L / n / FAM['P']['w'], 1, .94, 1)), NAZIR.col, '32a', 'C')
                with moved(k, p[0] + t * cos(r), p[1] + t * sin(r), r, 0):
                    for s in (-1, 1):
                        k.box(PALE, s * L / n / 2, 3.1, 0, .5, 5.4, 5.1)
            else:
                B.add(B.arcades[key], at_ @ Matrix.Diagonal((L / n / key, 1, tall, 1)), NAZIR.col, '32a', 'C')
    z = up + 5.5 * tall
    roof(k, -26.2, 26.2, 18.4, 24.2, z - .05, FLAG)
    roof(k, 20.4, 26.2, -18.6, 18.6, z - .05, FLAG)
    roof(k, -26.2, -20.4, -18.6, 18.6, z - .05, FLAG)


CAMP = Court('Guard camp', R(26, 134, -190, -106), 'Z3', 'Guard camp')
CAMP.lay('street', R(-54, 54, -3, 3), .02, 'Alluvial silt', 2)
CAMP.lay('cross street', R(-3, 3, -42, 42), .02, 'Alluvial silt', 2)
CAMP.lay('state ground', R(-15, 15, 9, 37), .12, 'Alluvial silt', 3)
CAMP.put('Tent state', 0, 27, .12)
CAMP.row('Awning red', [(0, 18.4)], .12, 0, 1.25)
CAMP.put('Divan', 0, 18.6, .14)
CAMP.row('Standard', [(-5.4, 11), (5.4, 11)], .1)
CAMP.put('Drums', 8.6, 12.4, .12, .1)
CAMP.row('Weapon rack', [(-9, 13), (-9, 17)], .12, .1)
CAMP.row('Tent bell', [(-11.4, 31.4), (11.4, 31.4)], .12)
for i in range(6):                                                  # the cloth wall round the commander's tents, open towards the street
    x = (i - 2.5) * 6 * G
    CAMP.put('Cloth screen', x, 37.4, .1, pi)
    if i not in (2, 3):
        CAMP.put('Cloth screen', x, 8.6, .1)
    if i < 6:
        for s in (-1, 1):
            CAMP.put('Cloth screen', s * 14.6, 10.9 + i * 6 * G, .1, s * pi / 2)
for s in (-1, 1):                                                   # the companies: rows of tents along the streets, cooking behind them
    for i in range(5):
        x = s * (21 + 7.1 * i)
        kind = ('Tent ridge', 'Tent ridge blue', 'Tent ridge brown')[i // 2 if s > 0 else 2 - i // 2]
        CAMP.put(kind, x, 8.6, 0, pi / 2 + .05 * (-1) ** i)
        CAMP.put(kind, x + s * .4, -8.8, 0, -pi / 2 + .06 * (-1) ** i)
        if i % 2 == 0:
            CAMP.put('Hearth', x + 3, 17, 0, i)
            CAMP.put('Hearth', x + 3, -17, 0, 2 * i)
        else:
            CAMP.put('Weapon rack', x + 3.4, 15.6 * s, 0, .2 * i)
    for i in range(4):
        x = s * (22 + 8.2 * i)
        CAMP.put(('Tent ridge brown', 'Tent ridge')[(i + (s > 0)) % 2], x, 26, 0, pi / 2 * (1 if i % 2 else -1) + .1)
        CAMP.put(('Tent ridge', 'Tent bell', 'Tent ridge blue', 'Tent bell')[i], x, -26.5, 0, -pi / 2)
    CAMP.put('Saddle rack', s * 9, -14, 0, .1)
    CAMP.put('Saddle rack', s * 9, -18.4, 0, -.1)
    CAMP.put('Trough', s * 14, -30, 0, pi / 2)
    CAMP.put('Ox cart', s * 27, -36.5, 0, .3 * s)
    CAMP.put('Fodder', s * 17.4, -33.6, 0, .4)
    CAMP.put('Standard', s * 17, 3.8)
    for x, y, z in ((18, 33.6, 1.), (36, 36.4, 1.1), (50, 20, 1.), (50.6, -20, 1.05), (38, -35, 1.1), (17.6, -38, .9)):
        CAMP.tree(s * x, y - 1.4 * (s > 0), z)
CAMP.put('Haystack', 33, -36.6, 0, 0, .8)
CAMP.put('Well', 0, -34)
CAMP.row('Jars', [(3.6, -33), (-3.8, -36)])
CAMP.row('Tent bell', [(-9.5, -26), (9.5, -26)])

PARADE = Court('Parade ground', R(26, 80, -250, -196), 'Z3', 'Parade ground')
PARADE.lay('field', R(-25, 25, -25, 25), .03, 'Alluvial silt', 2)
PARADE.lay('stand', R(-26, -18, -7, 7), 1.0, 'Flagstone', 3)
PARADE.drawn.append(lambda k: steps(k, -18, 0, pi / 2, 1.0, 4.0, RED, 5))
PARADE.put('Awning blue', -22, 0, 1.0, pi / 2, 1.3)
PARADE.put('Divan', -22.6, 0, 1.0, pi / 2)
PARADE.row('Chhatri red', [(-22, -9.6), (-22, 9.6)], -.02, 0, .95)
PARADE.row('Standard', [(-17, -5), (-17, 5)], 0, 1.2)
PARADE.row('Weapon rack', [(16.4, 22.8), (10, 22.8), (-14, -23)], 0, .1)
PARADE.row('Saddle rack', [(22.8, 16), (22.8, 11)], 0, pi / 2)
PARADE.put('Drums', -16.6, 8.6, 0, pi / 2)
for x in (-6, 0, 6, 12):
    PARADE.put('Archery butt', x, -22.5, 0, pi)
for i in range(7):
    PARADE.tree(-23 + 7.6 * i, 25.6, .95)
    if i not in (2, 3, 4):
        PARADE.tree(25.6, -23 + 7.6 * i, .95)


@shape('Archery butt')
def _(k):
    """Earth mound with a painted leather target."""
    k.lat(K.dirt, 0, .5, -.05, [(1.9, 0), (1.7, .6), (1.3, 1.4), (.8, 2.0), (0, 2.25)], 14, .03, .55)
    for i, (r, m) in enumerate(((.62, CREAM), (.44, CRIMSON), (.26, SAFFRON), (.1, SLATE))):
        for j in range(16):
            a, c = j * math.tau / 16, (j + 1) * math.tau / 16
            k.face(m, (0, -.56 - .012 * i, 1.0), (r * cos(a), -.56 - .012 * i, 1.0 + r * sin(a)), (r * cos(c), -.56 - .012 * i, 1.0 + r * sin(c)))
    for s in (-1, 1):
        k.rod(WOOD, (s * .7, -.6, 0), (s * .7, -.5, 1.75), .04, n=5)
    k.rod(WOOD, (-.8, -.5, 1.7), (.8, -.5, 1.7), .04, n=5)


GROVE = Court('Orchard of the guard', R(40, 134, -374, -258), 'Z3', 'Orchard and ramp well')
GROVE.lay('walk', R(9, 13, -58, 58), .15, 'Flagstone', 3)
GROVE.lay('cross walk', R(-30, 47, -2, 2), .15, 'Flagstone', 3)
GROVE.pool(octagon(11, 0, 7), .15, .7, .4, .2, rank=6)
GROVE.lay('round place', octagon(11, 0, 15), .15, 'Flagstone', 4)
GROVE.put('Fountain', 11, 0, .1)
for y0, y1 in ((5, 57), (-57, -5)):
    GROVE.pool(R(10.7, 11.3, y0, y1), .15, .35, .15, .04, rank=5)
GROVE.pool(R(16, 46, -.3, .3), .15, .35, .15, .04, rank=5)
GROVE.pool(R(-34, 6, -.3, .3), .15, .35, .15, .04, rank=5)
for i in range(10):
    for j in range(12):
        x, y = -34 + 8.7 * i + (.6 if j % 2 else -.6), -53 + 9.6 * j
        if abs(x - 11) > 3.4 and abs(y) > 3.4 and math.dist((x, y), (11, 0)) > 9:
            wx, wy = GROVE.x + x, GROVE.y + y
            if wy - (-405.2 + 25) > 0 and (wx * .906 + (wy + 326) * 1.0) > 40 and not (wx < 84 and wy > -293):
                GROVE.tree(x, y, .95 + .06 * ((i * 5 + j * 3) % 5))
for s in (-1, 1):
    GROVE.row('Divan' if s > 0 else 'Divan blue', [(11 + 5.8 * s, 5.6)], .17, .6 * s)

RAMP = Court('Ramp well', R(42, 80, -290, -262), 'Z3', 'Orchard and ramp well')
RAMP.lay('platform', R(-9, 3, -5, 5), 1.7, 'Flagstone', 3)
RAMP.lay('upper tank bed', R(-8.2, -4.6, -4.2, 4.2), 1.2, 'Paving', 5)
ZONES.append(zone('Quarter ramp', RAMP.out(R(3, 19, -3.2, 3.2)), lambda x, y: GROUND + 1.7 * max(0., (RAMP.x + 19 - x) / 16), 'Loam', 'Agra', 3, 'Z3', 'D', grid=2))
RAMP.lay('lower tank kerb', R(-14.2, -9, -3.4, 3.4), .5, 'Dholpur', 4, 'Dholpur')
RAMP.lay('lower tank', R(-13.8, -9.4, -3, 3), -.4, 'Paving', 5, 'Dholpur')
RAMP.todo.append(lambda: B.water('Quarter ramp well upper tank', RAMP.out(R(-8.2, -4.6, -4.2, 4.2)), RAMP.z + 1.55, RAMP.col, 'Z3', 'D'))
RAMP.todo.append(lambda: B.water('Quarter ramp well lower tank', RAMP.out(R(-13.8, -9.4, -3, 3)), RAMP.z + .38, RAMP.col, 'Z3', 'D'))
RAMP.tree(-3.4, 8.6, 1.2)
RAMP.tree(12, -7, 1.1)
RAMP.put('Trough', -11.6, 6.4)
RAMP.row('Jars', [(-15.2, -2), (4, 7)])


@RAMP.draw
def _(k):
    """Draw well for oxen: they walked down the ramp and pulled the leather bags up over two wheels. Rope, yoke and bags lie ready."""
    k.lat(RED, .6, 0, 1.6, [(2.0, 0), (2.0, .42), (2.1, .44), (2.1, .56), (1.45, .56), (1.42, -3)], 24)
    k.lat(SLATE, .6, 0, 1.72, [(1.44, 0), (0, 0)], 24)
    for s in (-1, 1):
        k.box(PALE, .6, s * 2.3, 1.7, .5, .5, 2.4)
        k.box(RED, .6, s * 2.3, 1.7, .64, .64, .4)
        k.box(RED, .6, s * 2.3, 3.6, .64, .64, .14)
    k.box(WOOD, .6, 0, 4.1, .34, 5.4, .3)
    for y in (-.8, .8):
        for s in (-1, 1):
            k.box(WOOD, .6, y + s * .2, 3.3, .12, .08, .9)
        with moved(k, .6, y, 0, 3.0):
            wheel(k, 0, 0, .42, 6)
        k.rod(CREAM, (.6, y, 3.8), (17, y * 1.5, .5), .02, n=4)
        k.rod(CREAM, (.2, y, 3.4), (.2, y, 2.2), .02, n=4)
        k.lat(SILK[8], .2, y, 1.75, [(.1, 0), (.34, .15), (.38, .45), (.3, .6), (.24, .6)], 10)
    k.box(WOOD, 17, 0, .35, .14, 2.6, .12)
    for s in (-1, 1):
        k.box(RED, 11, s * 3.4, -.1, 16, .4, 1.0)
        k.box(PALE, 11, s * 3.4, .9, 16, .5, .08)
    with moved(k, -9.02, 0, -pi / 2):                               # water runs from the upper tank over a carved slab
        k.box(MARBLE, 0, -.1, .2, 1.4, .2, 1.4)
        for i in range(5):
            k.box(PALE, 0, -.22, .35 + .24 * i, 1.2, .05, .08)
    steps(k, -3, -5, 0, 1.7, 2.6, RED, 6)


# ------------------------------------------------------------------ gardens beside the bazaar, parts 33 and 34

SOUTHGARDEN = Court('South bazaar garden', outline_of('33'), '33', 'Bazaar gardens', 'C')
gx = 58.2 - SOUTHGARDEN.x                                           # the side door of the bazaar's open octagon
SOUTHGARDEN.plan(hf=.02, gates=[('N', gx, 2.6, 2.4, 1.0, 1.1), ('E', 0, 2.0, 2.1, .8, .6)], court='Loam', floor='Flagstone', bare=3.4)
for i in range(5):
    SOUTHGARDEN.lay(f'walk {i}', R(*((-40, 40, *((i - 1) * 14 - 1.6, (i - 1) * 14 + 1.6)) if i < 3 else ((i * 2 - 7) * 20 - 1.6, (i * 2 - 7) * 20 + 1.6, -28.6, 28.6))), .12, 'Flagstone', 3)
SOUTHGARDEN.lay('axis', R(gx - 3, gx + 3, -28.6, 28.9), .13, 'Paving', 4)
for y0, y1 in ((-26, -17), (-11, -7.4), (7.4, 11), (17, 27)):
    SOUTHGARDEN.pool(R(gx - .4, gx + .4, y0, y1), .13, .35, .2, .05, rank=6)
SOUTHGARDEN.lay('middle', octagon(gx, 0, 21), .45, 'Paving', 5, 'Makrana')
SOUTHGARDEN.pool(octagon(gx, 0, 15.5), .45, .9, .4, .14, rank=7)
SOUTHGARDEN.lay('isle', R(gx - 5.4, gx + 5.4, -4.2, 4.2), .75, 'Makrana', 8, 'Makrana')
SOUTHGARDEN.lay('isle bridge', R(gx - .9, gx + .9, -10, 10), .7, 'Makrana', 8, 'Makrana')
SOUTHGARDEN.put('Baradari', gx, 0, .75)
for i, (x0, x1) in enumerate(((-39.2, -21.8), (-18.2, -3.6 + gx), (gx + 3.6, 18.2), (21.8, 39.2))):
    for j, (y0, y1) in enumerate(((-28, -16), (-12.2, -1.8), (1.8, 12.2), (16, 28))):
        if x1 - x0 > 5 and not (i in (1, 2) and j in (1, 2)):
            SOUTHGARDEN.plot(x0, x1, y0, y1, -.3, ((0, 2), (3, 1), (2, 4), (1, 5))[(i + 2 * j) % 4], 1.2)
            for q in (.25, .75):
                SOUTHGARDEN.tree(x0 + (x1 - x0) * q, (y0 + y1) / 2, .55 if (i + j) % 2 else .75, z=-.3)
        elif x1 - x0 > 5:
            SOUTHGARDEN.lay(f'inner plot {i}{j}', R(x0, x1, y0, y1), -.02, 'Meadow', 3)
for y in (-26, -20.5, -15, 15, 20.5, 26):
    for s in (-1, 1):
        SOUTHGARDEN.tree(gx + s * 2.3, y, .42, 'cypress', .13)
SOUTHGARDEN.row('Chhatri', [(-37.6, -26.4), (37.6, -26.4), (37.6, 26.4), (-37.6, 26.4)], -.3, 0, .95)
SOUTHGARDEN.row('Flower jar', [(gx + 6.6, 6.6), (gx - 6.6, 6.6), (gx + 6.6, -6.6), (gx - 6.6, -6.6)], .45)

ROSES = Court('Rose garden', outline_of('34'), '34', 'Bazaar gardens', 'C')
gx = 58.2 - ROSES.x
ROSES.plan(hf=.02, gates=[('S', gx, 2.6, 2.4, 1.0, 1.1), ('E', 0, 2.4, 2.2, .9, .6), ('N', gx, 2.2, 2.2, .9, .5)], court='Flagstone', floor='Flagstone', bare=3.4)
for sx, x0, x1 in ((0, -24.6, -2.6), (1, 1.4, gx - 2.4)):
    for j in range(4):
        y0 = -24.8 + 12.7 * j
        ROSES.plot(x0, x1, y0 + (1.2 if j == 2 else 0), y0 + 10.6 + (1.2 if j == 2 else 0) - (1.2 if j == 2 else 0), -.55, ((2, 2), (4, 2), (2, 0), (2, 3))[(j + sx) % 4], 1.6, 'Dholpur')
for j in range(8):
    for what in ('Vine arch', 'Vine arch leaves'):
        ROSES.put(what, gx, (j - 3.5) * 6 * G + (2.4 if j > 3 else -2.4), 0, pi * (j % 2))
ROSES.plot(gx + 2.6, 24.6, -24.8, -3, -.3, (2, 1), 1.2)
ROSES.plot(gx + 2.6, 24.6, 3, 24.8, -.3, (4, 2), 1.2)
ROSES.channel(-24.6, gx - 2.8, -1.0, -.4)
for x, y in ((-20, -19.5), (-7, -19.5), (-20, 18.6), (-7, 18.6), (-13.6, 6), (-13.6, -7.2)):
    ROSES.tree(x, y, .5, z=-.55)
ROSES.row('Bangla small', [(-.6, .3)], .0)
ROSES.row('Flower jar', [(-2.0, 2.9), (.8, 2.9), (-2.0, -2.9), (.8, -2.9)])
ROSES.row('Chhatri', [(-23.0, -23.2), (-23.0, 22.3)], -.55, 0, .85)
lay('bazaar garden lane 33', R(55, 61.4, -26, -12.9), GROUND + .02, 'Flagstone', 2, 'Z3', 'D')
lay('bazaar garden lane 34', R(55, 61.4, 12.9, 27), GROUND + .02, 'Flagstone', 2, 'Z1', 'D')

# ------------------------------------------------------------------ the northern yards, Z4, along the north-east wall

NORTH = PART['Z4']['floor']
lay('north yards', PART['Z4']['shape'], NORTH, 'Loam', 1, 'Z4', 'C')
W4 = max(range(1, len(C.WALL)), key=lambda i: math.dist(C.WALL[i - 1], C.WALL[i]) if C.WALL[i][1] < 430 and C.WALL[i - 1][1] > 500 else 0)
(ax_, ay_), (bx_, by_) = C.WALL[W4 - 1], C.WALL[W4]
TILT = atan2(by_ - ay_, bx_ - ax_)                                  # the direction of the north-east wall


def along(t, d):
    """A point t metres along the north-east wall from its northern corner and d metres inside it."""
    return ax_ + t * cos(TILT) + d * sin(TILT), ay_ + t * sin(TILT) - d * cos(TILT)


def tilted(name, t0, t1, d0, d1, col):
    x, y = along((t0 + t1) / 2, (d0 + d1) / 2)
    return Court(name, R(x - (t1 - t0) / 2, x + (t1 - t0) / 2, y - (d1 - d0) / 2, y + (d1 - d0) / 2), 'Z4', col, z=NORTH, r=TILT)


ELEPHANTS = tilted('Elephant hall', -12, 58, 26, 59, 'Elephant hall')
ELEPHANTS.lay('yard', R(-35, 35, -16.5, 16.5), .02, 'Alluvial silt', 2)
ELEPHANTS.lay('hall floor', R(-33.4, 33.4, 4.6, 16.5), .2, 'Flagstone', 3)
ELEPHANTS.row('Elephant bay', [((i - 3.5) * 10 * G, 4.8) for i in range(8)], .2)
for i, x in enumerate((-28.4, -20.3, -12.2, 12.2, 20.3, 28.4)):
    ELEPHANTS.put('Howdah' if i in (1, 4) else 'Fodder', x, 12.4, .2, 0 if i in (1, 4) else .2)
ELEPHANTS.row('Howdah', [(-29, -2), (22, -1.6)], 0, .15)
ELEPHANTS.pool(R(-9, 9, -13.4, -8.2), 0, 1.1, .7, .5, 'Dholpur')
ELEPHANTS.row('Trough', [(-22, -9), (-17, -9.6), (17, -9), (22.4, -9.4)], 0, .05)
ELEPHANTS.row('Haystack', [(29.6, -10)])
ELEPHANTS.row('Fodder', [(-29, -10), (13, -2)], 0, .3)
for x in (-32, -13.4, 13.4, 33):
    ELEPHANTS.tree(x, -14.4, 1.05)


@shape('Elephant bay')
def _(k):
    """One stand of the elephant hall, 10 gaz wide: a pointed opening 5.6 m wide and 6.6 high between buttresses, deep vaulted stall behind."""
    w, H, D = 10 * G, 8.4, 11.4
    for s in (-1, 1):
        k.box(PALE, s * w / 2, .45, -.3, 2.5 / 2 + .02, 1.5, 4.4) if s < 0 else None
        k.box(PLASTER, s * (w / 2 - .62), D / 2 + .235, -.3, .1, D - .73, 8.6)
        for z, h in ((.4, 1.4), (2.0, 1.8)):
            panel(k, RED, s * (w / 2 - .98), z, .7, h, -.02, -1, .07, .04)
        k.box(PALE, s * (w / 2 - .98), .3, -.3, .74, .7, 4.4)
    k.box(RED, -w / 2, -.35, -.3, 1.0, .9, 7.8)
    skin(k, RED, [[(-w / 2 - .5, -.8, 7.5), (-w / 2 + .5, -.8, 7.5), (-w / 2 + .5, .1, 7.5), (-w / 2 - .5, .1, 7.5)], [(-w / 2 - .3, -.1, 8.2), (-w / 2 + .3, -.1, 8.2), (-w / 2 + .3, .1, 8.2), (-w / 2 - .3, .1, 8.2)]], True)
    head(k, PLASTER, PALE, 0, .3, 4.1, w - 2.7 + .0, 2.7, H - 4.1, .7, 0, 4, RICH)
    for s in (-1, 1):
        k.box(PALE, s * (w / 2 - .685), .3, 4.1, 1.37, .7, H - 4.1)
        boss(k, RED, s * 2.4, -.05, 7.15, .36, -1)
    k.box(RED, 0, .3, H - .5, w, .9, .14)
    k.box(RED, 0, .3, H, w, .94, .14)
    crest(k, PALE, w, H + .14, 1.2, .3, 7, .4)
    i, pts = len(k.F), k.path(w - 1.4, 2.6)                         # the vault of the stall
    skin(k, PLASTER, [[(u, y, 4.4 + max(0., v)) for u, v in pts] for y in (.6, D)])
    k.smooth[id(k.F)].append((i, len(k.F)))
    k.box(PLASTER, 0, D, -.3, w, .8, H + .3)
    k.box(PLASTER, 0, D / 2 + .5, H - .1, w, D - .4, .3)
    k.box(RED, 0, D - .52, 0, w - 1.4, .3, 1.6)
    panel(k, RED, 0, 4.4, 1.6, 1.3, D - .4, -1, .12, .08, SLATE)
    k.box(RED, 0, D + .43, 0, w, .06, 1.2)
    for x in (-1.6, 1.6):                                           # stone rings and posts for the foot chains, the manger
        k.lat(RED, x, 3.4, 0, [(.24, 0), (.24, .5), (.32, .55), (.3, .72), (0, .8)], 8)
    k.box(PALE, 0, D - 1.3, 0, w - 1.6, 1.2, .9)
    k.box(OCHRE, 0, D - 1.3, .9, w - 2.2, .8, .16)


LITTERS = tilted('Litter hall', 62, 90, 26, 43, 'Litter hall')
LITTERS.plan(hf=.3, gates=[('W', -4, 3.0, 2.5, 1.0, .8), ('E', -4, 2.4, 2.3, .9, .6)], court='Flagstone', floor='Flagstone', bare=4.0, N='P AAAAA')
for i in range(5):
    LITTERS.put(('Litter', 'Covered cart', 'Litter')[i % 3], (i - 2) * 5.36, 5.2, .3, pi / 2 if i % 3 != 1 else -pi / 2)
LITTERS.put('Litter', -5, -4.4, 0, .1)
LITTERS.put('Saddle rack', 11.6, -1.8, 0, pi / 2)
LITTERS.put('Plane tree seat', 5.4, -3.6, 0, 0, .8)
LITTERS.tree(5.4, -3.6, .9, z=.4)

HAY = Court('Hay and cart yard', R(140, 176, 452, 482), 'Z4', 'Hay and cart yard', z=NORTH, r=0.)
HAY.lay('yard', R(-18, 18, -15, 15), .01, 'Alluvial silt', 2)
HAY.row('Haystack', [(-13, 9), (-7.2, 10.4), (-12, 2.6)])
HAY.row('Shed bay', [(1 + 4 * i, 11) for i in range(5)])
for i in range(5):
    HAY.put(('Ox cart', 'Fodder', 'Fodder', 'Ox cart', 'Bales')[i], 1 + 4 * i, 11, 0, pi / 2 if i in (0, 3) else 0)
HAY.row('Ox cart', [(6, -2), (12.4, -3.4)], 0, .3)
HAY.put('Well', -10, -9)
HAY.row('Trough', [(-3, -10), (2.4, -10.4)])
HAY.row('Fodder', [(14, 4)], 0, .4)
for x, y in ((16.5, -12), (-16.4, -3), (6, -13.4)):
    HAY.tree(x, y, 1.05)

# ------------------------------------------------------------------ the vineyard, Z5

v0, v1, v2, v3 = extent(PART['Z5']['shape'])
VINEYARD = Court('Vineyard', R(v0, v0 + 170 * G, v2, v2 + 130 * G), 'Z5', 'Vineyard', 'C', PART['Z5']['floor'])
VX, VY = VINEYARD.X, VINEYARD.Y
EDGE = [(-VX, -VY), (VX, -VY), (VX, 14.8), (14.0, VY), (-VX, VY)]   # its north-east corner gives way to the lane along the fort wall
VINEYARD.lay('ground', EDGE, 0, 'QM3 Watered soil', 2, part='Z5', sure='C')
VINEYARD.lay('axis', R(-1.6, 1.6, -VY, VY - 6), .15, 'Flagstone', 4)
VINEYARD.lay('cross walk', R(-VX + 1, VX - 1, -1.6, 1.6), .15, 'Flagstone', 4)
VINEYARD.lay('middle', octagon(0, 0, 26), .45, 'Paving', 5, 'Makrana')
VINEYARD.pool(octagon(0, 0, 19.5), .45, .9, .4, .14, rank=7)
VINEYARD.lay('isle', R(-4.6, 4.6, -5.8, 5.8), .75, 'Makrana', 8, 'Makrana')
VINEYARD.lay('isle bridge', R(-12, 12, -.9, .9), .7, 'Makrana', 8, 'Makrana')
VINEYARD.put('Baradari', 0, 0, .75, pi / 2)
VINEYARD.pool(R(-.4, .4, -VY + 2, -13.6), .15, .35, .2, .05, rank=6)
VINEYARD.pool(R(-.4, .4, 13.6, VY - 9), .15, .35, .2, .05, rank=6)
GAP = 5 * G                                                         # between two rows; a water runnel in every second gap
for j in range(-12, 13):
    y, row = GAP * j, []
    for i in range(10):
        x = (8.4 + 12.6 * (i // 2)) * (-1) ** i
        if abs(j) > 0 and hypot(max(0, abs(x) - 6), y) > 14 and all(inside((x + q, y + 1.5 * e), EDGE) for q in (-6.6, 6.6) for e in (-1, 1)):
            VINEYARD.put(f'Vine {(i // 2 + j) % 2}', x, y, 0, pi * ((i // 2 + j // 2) % 2))
            row.append(i)
    for s in (0, 1):                                                # the posts of the row, east and west of the walk
        half = [i // 2 for i in row if i % 2 == s]
        if half:
            assert len(half) == half[-1] - half[0] + 1
            VINEYARD.put(f'Vine posts {len(half)}', (8.4 + 6.3 * (half[0] + half[-1])) * (-1) ** s, y)
    y = GAP * (j + .5)
    if j % 2 and 15 < abs(y) < VY - 2:
        for s in (-1, 1):
            far = VX - 2 if s < 0 or y < 13 else VX - 2 - (y - 12) * 1.45
            if far > 8:
                VINEYARD.pool(R(*sorted((s * 2.4, s * far)), y - .2, y + .2), 0, 0, .14, .12, 'Dholpur')
for i in range(20):                                                 # vine-covered walks to both sides of the garden house
    x = (17.5 + 6 * G * (i // 2)) * (-1) ** i
    VINEYARD.put('Vine arch', x, 0, .15, pi / 2)
    VINEYARD.put('Vine arch leaves', x, 0, .15, pi / 2 * (-1) ** (i // 2))
for x in (-60, -45, -30, -15, 15, 30, 45, 60):
    VINEYARD.tree(x, -VY + 2.4, .8)


VINEYARD.row('Chhatri red', [(-VX + 1.6, -VY + 1.6), (VX - 1.6, -VY + 1.6), (-VX + 1.6, VY - 1.6)], 3.34, 0, .95)


@VINEYARD.draw
def _(k):
    """Garden wall 4 gaz high all round, with a gate on the axis towards the canal."""
    pts = EDGE[::-1]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        L = math.dist(p, q)
        south = abs(p[1] + VY) < .1 and abs(q[1] + VY) < .1
        lane_wall(k, p, q, 3.25, PALE, RED, [(L / 2, 2.8, 2.4, 1.0)] if south else [], pitch=8 * G)
        r = atan2(q[1] - p[1], q[0] - p[0])
        with moved(k, *p, r):
            n = max(2, round(L / (8 * G)))
            for i in range(n):
                x = (i + .5) * L / n
                if not south or abs(x - L / 2) > 4:
                    panel(k, RED, x, .5, L / n - .7, 2.0, -.6, -1, .09, .05, VINES if i % 4 == 1 else None)
    with moved(k, 0, -VY, 0):
        portal(k, 2.8, 2.4, 1.0, 6.0, 4.9, PALE, OCHRE, .9)
    for x, y in EDGE[:2] + EDGE[4:]:
        with moved(k, x + (1.6 if x < 0 else -1.6), y + (1.6 if y < 0 else -1.6)):
            k.box(PALE, 0, 0, 0, 3.4, 3.4, 3.2)
            k.box(RED, 0, 0, 3.2, 3.7, 3.7, .14)


# ------------------------------------------------------------------ putting it together

def wall_distance(p):
    """Metres from the outer face of the fort wall."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(C.WALL, C.WALL[1:]):
        t = max(0., min(1., ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2 + 1e-9)))
        best = min(best, math.dist(p, (ax + t * (bx - ax), ay + t * (by - ay))))
    return best


def build(b):
    global B
    B = b
    library()
    for c in COURTS:
        if not ONLY or any(o in c.name or o in c.col or o == c.part for o in ONLY):
            c.build()


def spot(c, x, y, z, tx, ty, tz, lens):
    """A view given in metres from the middle of a court; heights are above its ground."""
    return (*c.out([(x, y)])[0], c.z + z), (*c.out([(tx, ty)])[0], c.z + tz), lens


VIEWS = {
    'womens_garden_court': spot(GARDEN, -7.6, -29.4, 2.2, 3, 12, 2.6, 24),
    'womens_quarter_above': ((262, -455, 120), (300, -235, 0), 30),
    'bangla_on_the_water': spot(WATERS, -21, -19.6, 1.6, 2, 3, 3.0, 24),
    'weavers_yard': spot(WEAVERS, -21, -21, 1.6, 6, 14, 3.2, 24),
    'guard_camp': spot(CAMP, -30, -1.5, 1.6, 4, 14, 2.4, 26),
    'vineyard': spot(VINEYARD, 2.2, -39, 1.75, -4, -8, 2.2, 26),
    'dyers_yard': spot(DYERS, 1, -26, 1.6, 0, 8, 2.4, 24),
    'elephant_hall': spot(ELEPHANTS, -14, -13, 1.6, 6, 8, 3.6, 24),
    'x_sunk': spot(SUNK, 19.4, -20, 1.6, -4, 8, 1.6, 24),
    'x_red': spot(REDHOUSE, -14, -19, 1.6, 4, 10, 3.6, 22),
    'x_gate': spot(GATE, -25, .6, 1.6, -4, 0, 4.4, 24),
    'x_fair': spot(FAIR, -13, -24, 1.6, 4, 4, 2.0, 24),
    'x_beds': spot(BEDS, -16.5, -.9, 1.6, 6, 3, 2.0, 24),
    'x_entry': spot(ENTRY, -10, -16, 1.6, 4, 8, 2.6, 22),
    'x_mosque': spot(PRAYER, 14.5, -10, 1.6, -14, 1, 4.4, 24),
    'x_baths': spot(BATHYARD, 11, 7, 1.6, -6, -9, 3.4, 22),
    'x_kitchen': spot(COOKS, 9, -23, 1.6, -8, 4, 2.8, 24),
    'x_chutes': spot(CHUTES, 5.2, -22, 1.6, -1, 0, 2.8, 24),
    'x_painters': spot(PAINTERS, 12, 15, 1.6, -4, -20, 2.6, 24),
    'x_smiths': spot(SMITHS, 12, -22, 1.6, -2, 8, 4, 24),
    'x_joiners': spot(JOINERS, 20, -14, 1.6, -4, 6, 3, 24),
    'x_tailors': spot(TAILORS, 14, -24, 1.6, -4, 10, 3.4, 24),
    'x_nazir': spot(NAZIR, 14, 14, 1.6, -4, -14, 3, 22),
    'x_parade': spot(PARADE, 18, -16, 1.6, -14, 2, 2.4, 24),
    'x_ramp': spot(RAMP, 18, -13, 1.6, 0, 1, 2, 28),
    'x_33': spot(SOUTHGARDEN, 9, 20, 1.6, -4, -2, 2.2, 24),
    'x_34': spot(ROSES, -20, 2.4, 1.6, 6, -3, 1.6, 22),
    'x_litters': spot(LITTERS, -11, -6, 1.6, 6, 6, 2, 22),
    'x_works_above': ((-50, 60, 130), (80, 215, 0), 26),
    'x_south_above': ((20, -440, 110), (85, -230, 0), 26),
    'x_north_above': ((150, 340, 90), (240, 440, 0), 24),
    'x_passage': spot(CLOSED, -14, 0, 1.7, 0, 0, 2.4, 22),
}
