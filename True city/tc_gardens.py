"""tc_gardens.py : the palace gardens and their running water, about 1670.

  15, 15a-d     Hayat Bakhsh, the great garden: sunk beds, raised red causeways with fountain channels, the great tank, and the two
                marble pavilions (Sawan and Bhadon) where water falls over rows of candle niches
  16, 16a-c     the river terrace, the white-plastered pavilion later called Moti Mahal, the Shah Burj pavilion and its red-stone twin
  22a, 22b      the canal that feeds the palaces and the Stream of Paradise along the river front
  7a-7d         the Rang Mahal garden, its tank, and two arcades under a railing of small gilt domes
  12a, 12b      Jahanara's garden court with the eight-sided tank;  13, 13a, 14  the two gardens south of it and the red hall
  17, 17a-b, 18 the Moonlight garden with white flowers only, the red pavilion over its stream, and the long garden

Outlines, floors and heights come from city_data.py. Every shape is drawn in its own axes: x along the front, the front looks to -y,
z = 0 is the floor. Two arches and one column are cut in each stone and stretched to the bays, so rich carving is stored only once.
"""
import math
import random
from math import cos, pi, sin, tau

from tc_base import C, G, K, PART, Matrix, extent, mid
from tc_ground import zone

rect, box, octagon = C.rect, C.box, C.octagon
Q = pi / 2
RED, PALE, PAVE, MARBLE, TURF, MIXED = 'Agra', 'Dholpur', 'Flagstone', 'Makrana', 'Meadow', 'Paving'
ZONES, SHEETS, BEDS, TREES = [], [], [], []


def shape(code): return PART[code]['shape']
def floor(code): return PART[code]['floor']
def top(code): return PART[code]['top']


# ================================================================ the ground: walks, plots, tanks

def ground(name, outline, z, mat, rank, part, sure, side=RED, holes=()):
    ZONES.append(zone('Garden ' + name, outline, z, mat, side, rank, part, sure, holes))


def grow(ring, d):
    """The outline moved outwards by d (inwards if d < 0), corners kept sharp."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) < 0:
        ring = ring[::-1]
    out = []
    for i, (x, y) in enumerate(ring):
        (ax, ay), (bx, by) = ring[i - 1], ring[(i + 1) % len(ring)]
        la, lb = math.hypot(x - ax, y - ay), math.hypot(bx - x, by - y)
        nx, ny, mx, my = (y - ay) / la, (ax - x) / la, (by - y) / lb, (x - bx) / lb
        k = d / (1 + nx * mx + ny * my)
        out.append((x + k * (nx + mx), y + k * (ny + my)))
    return out


def pool(name, outline, water, bed, part, sure, kerb=None, wide=.35, rank=4., edge=None):
    """Water in a stone edge. kerb = level of its top; edge = outline of the kerb where it does not run all round."""
    if kerb is not None:
        ground(name + ' kerb', edge or grow(outline, wide), kerb, MARBLE, rank - .2, part, sure, MARBLE)
    ground(name, outline, bed, MIXED, rank, part, sure, MARBLE)
    SHEETS.append((name, outline, water, part, sure))


def canal(name, x0, x1, y0, y1, walk, part, sure, deep=.55, wide=.35, up=.06):
    """A straight channel whose kerbs run along its two long sides only."""
    edge = rect(x0, x1, y0 - wide, y1 + wide) if x1 - x0 > y1 - y0 else rect(x0 - wide, x1 + wide, y0, y1)
    pool(name, rect(x0, x1, y0, y1), walk - .06, walk - .06 - deep, part, sure, walk + up, edge=edge)


def star(x, y, r, n=8, waist=.765):
    return [(x + s * cos(k * pi / n), y + s * sin(k * pi / n)) for k in range(2 * n) for s in [r if k % 2 == 0 else r * waist]]


def plot(name, outline, z, walk, part, sure, border=G / 2):
    """A planted plot. A band of paler stone runs round it in the walk."""
    if border:
        ground(name + ' band', grow(outline, border), walk, PALE, 2.5, part, 'D')
    ground(name, outline, z, TURF, 3, part, sure)


def ladder(x0, x1, y0, y1, z, side, kinds, deep=1.5 * G, off=.55, unit=3 * G, gap=G):
    """A row of small flower beds along one side of a plot: 'w', 'e', 's' or 'n'."""
    along = (y0, y1) if side in 'we' else (x0, x1)
    n = int((along[1] - along[0] - 2 * off + gap) / (unit + gap))
    start = (along[0] + along[1] - n * (unit + gap) + gap) / 2
    for i in range(n):
        a = start + i * (unit + gap)
        c = {'w': x0 + off, 'e': x1 - off - deep, 's': y0 + off, 'n': y1 - off - deep}[side]
        BEDS.append((rect(c, c + deep, a, a + unit) if side in 'we' else rect(a, a + unit, c, c + deep), z, kinds[i % len(kinds)]))


def row(p, q, gap, z, kind, s, part):
    """Trees from p to q, both ends included."""
    n = max(1, round(math.dist(p, q) / gap))
    TREES.extend((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z, kind, s, part) for i in range(n + 1))


# ---------------------------------------------------------------- Hayat Bakhsh and the river terrace

HX0, HX1, HY0, HY1 = extent(shape('15'))
CX, CY, _, _, CYA, CYB, CW, WW = shape('15b')                       # centre, ends of the channels, their width, the walks' width
LOW, WALK = floor('15'), floor('15b')
TX, TY = (extent(shape('15a'))[1] - extent(shape('15a'))[0]) / 2, (extent(shape('15a'))[3] - extent(shape('15a'))[2]) / 2
A0, A1, B0, B1 = WW / 2, WW / 2 + 43 * G, WW / 2 + 49 * G, WW / 2 + 92 * G      # beds of 43 gaz (34.9 m), side paths of 6 gaz (4.9 m)
SIDE = (A1 + B0) / 2                                                # middle of the side paths, from the centre
FALL = WALK - .16                                                   # water of the great tank; the channels run over its lip
SX = shape('22b')[0][0]                                             # the line of the stream
SW = 2 * G                                                          # half its width
RX0, RX1 = extent(shape('16'))[:2]
RZ = floor('16')
OPEN = [(101.3, 114.1, 9), (59.3, 73.7, 9), (23.8, 41.3, 9), (-114.3, -23.8, 9)]     # river front between the palaces, south of the garden


def lobed(y0, y1, bays, half=SW, r=.72):
    """Outline of the stream: straight sides that open into a round bay on both sides at each y in bays."""
    right = [(SX + half, y0)]
    for y in bays:
        right += [(SX + half + r * .8 * sin(a), y - r * cos(a)) for a in (i * pi / 8 for i in range(9))]
    right.append((SX + half, y1))
    return right + [(2 * SX - x, y) for x, y in reversed(right)]


def bays_between(y0, y1, gap=9.):
    n = max(1, round((y1 - y0) / gap))
    return [y0 + (y1 - y0) * (i + .5) / n for i in range(n)]


def great_garden():
    ground('great walks', shape('15'), WALK, PAVE, 2, '15b', 'A')
    ground('tank walk', box(CX, CY, 2 * (TX + 8 * G), 2 * (TY + 8 * G)), WALK, PAVE, 2.6, '15a', 'B')
    ground('tank walk band', box(CX, CY, 2 * (TX + 7 * G), 2 * (TY + 7 * G)), WALK, PALE, 2.7, '15a', 'D', holes=[box(CX, CY, 2 * (TX + 6.4 * G), 2 * (TY + 6.4 * G))])
    for sx in (-1, 1):
        for sy in (-1, 1):
            def at(u, v): return CX + sx * u, CY + sy * v
            tag = ('south' if sy < 0 else 'north') + (' west' if sx < 0 else ' east')
            for i, (u0, u1) in enumerate(((A0, A1), (B0, B1))):
                for j, (v0, v1) in enumerate(((A0, A1), (B0, B1))):
                    px, py = TX + 8 * G, TY + 8 * G
                    ring = [(px, v0), (u1, v0), (u1, v1), (u0, v1), (u0, py), (px, py)] if i == j == 0 else rect(u0, u1, v0, v1)
                    plot(f'great bed {tag} {i}{j}', [at(*p) for p in ring], LOW, WALK, '15', 'A')
                    plant_great(at, sx, sy, i, j, u0, u1, v0, v1, px, py)
            # the side paths carry a channel of 2 gaz and meet in a small square tank
            x, y = at(SIDE, SIDE)
            r, t = G, 3.4 * G
            ue, ve = (HX1 - CX if sx > 0 else CX - HX0) - 1.3, B1
            xs, ys = sorted((CX + sx * (A0 + 1.2), CX + sx * min(ue, B1))), sorted((CY + sy * (A0 + 1.2), CY + sy * ve))
            pool(f'side channels {tag}', cross(x, y, r, t, *xs, *ys), WALK - .06, WALK - .5, '15', 'B', WALK + .06, .3)
    for name, *r in (('west', HX0, CX - TX, CY - CW / 2, CY + CW / 2), ('east', CX + TX, HX1, CY - CW / 2, CY + CW / 2),
                     ('south', CX - CW / 2, CX + CW / 2, CYA, CY - TY), ('north', CX - CW / 2, CX + CW / 2, CY + TY, CYB)):
        canal('great channel ' + name, *r, WALK, '15b', 'A')
    pool('great tank', shape('15a'), FALL, WALK - 1., '15a', 'A', rank=5)


def cross(cx, cy, a, t, x0, x1, y0, y1):
    """Outline of two channels of half width a that meet in a square of half width t."""
    return [(cx - a, y0), (cx + a, y0), (cx + a, cy - t), (cx + t, cy - t), (cx + t, cy - a), (x1, cy - a), (x1, cy + a), (cx + t, cy + a), (cx + t, cy + t), (cx + a, cy + t),
            (cx + a, y1), (cx - a, y1), (cx - a, cy + t), (cx - t, cy + t), (cx - t, cy + a), (x0, cy + a), (x0, cy - a), (cx - t, cy - a), (cx - t, cy - t), (cx - a, cy - t)]


SAFFRON, CRIMSON = (0, 4, 1, 3), (3, 5, 4, 0)                       # marigold, noonflower, hibiscus, basil


def plant_great(at, sx, sy, i, j, u0, u1, v0, v1, px, py):
    """Flower beds in ladders at the foot of the causeways, cypress along them, oranges round a star; mangoes in the far corners."""
    inner = i == j == 0
    x0, x1 = sorted((at(u0, 0)[0], at(u1, 0)[0]))
    y0, y1 = sorted((at(0, v0)[1], at(0, v1)[1]))
    near_x, near_y = ('w' if sx > 0 else 'e'), ('s' if sy > 0 else 'n')                  # the sides towards the two great causeways
    if i == 0:
        a, c = sorted((at(0, py if inner else v0)[1], at(0, v1)[1]))
        ladder(x0, x1, a, c, LOW, near_x, SAFFRON)
        row(at(u0 + 3.2, (py if inner else v0) + 2.4), at(u0 + 3.2, v1 - 2.4), 5.4, LOW, 'cypress', .74, '15')
    if j == 0:
        a, c = sorted((at(px if inner else u0, 0)[0], at(u1, 0)[0]))
        ladder(a, c, y0, y1, LOW, near_y, SAFFRON)
        row(at((px if inner else u0) + 2.4, v0 + 3.2), at(u1 - 2.4, v0 + 3.2), 5.4, LOW, 'cypress', .74, '15')
    if inner:                                                       # the short piece at the corner of the tank walk
        for u, v in ((px + 6.6, v0 + 10), (px + 6.6, v0 + 17), (px + 6.6, v1 - 6.6), (u0 + 10, v1 - 6.6), (u0 + 17, v1 - 6.6)):
            TREES.append((*at(u, v), LOW, 'broad', .42, '15'))
        BEDS.append((star(*at(px + 7.2, py + 7.0), 1.9), LOW, 3))
        return
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    BEDS.append((star(*at(um, vm), 2.6), LOW, 3 if (i + j) % 2 else 4))
    for k in range(4):
        a = pi / 4 + k * Q
        BEDS.append((star(at(um, 0)[0] + 5.6 * cos(a), at(0, vm)[1] + 5.6 * sin(a), 1.15), LOW, (0, 1)[k % 2]))
    if i and j:                                                     # far corner: mangoes, wide apart, so the view stays open
        for u, v in ((-9.5, -9.5), (9.5, -9.5), (-9.5, 9.5), (9.5, 9.5)):
            TREES.append((*at(um + u, vm + v), LOW, 'broad', .92, '15'))
        for s in 'wens':
            ladder(x0, x1, y0, y1, LOW, s, CRIMSON, unit=5 * G, gap=3 * G)
    else:
        for a in range(4):
            for c in range(4):
                if not (0 < a < 3 and 0 < c < 3):
                    TREES.append((*at(um + (a - 1.5) * 7., vm + (c - 1.5) * 7.), LOW, 'broad', .40 + .05 * ((a * c) % 2), '15'))


def river_terrace():
    ground('river terrace', shape('16'), RZ, MIXED, 2, '16', 'A')
    for y0, y1, _ in OPEN:
        ground(f'river front {y0:.0f}', rect(RX0, RX1, y0, y1), RZ, MIXED, 1.8, '22b', 'C')
        pool(f'stream {y0:.0f}', lobed(y0, y1, bays_between(y0, y1)), floor('22b'), -.4, '22b', 'A', RZ + .05, .3)
    s0, n1 = extent(shape('10'))[3], shape('22b')[0][1]
    mx, my = mid(shape('16a'))
    md = (extent(shape('16a'))[3] - extent(shape('16a'))[2]) / 2
    twin, burj = extent(shape('16b')), extent(shape('16c'))
    pool('stream', lobed(s0, n1, bays_between(twin[3], my - md) + bays_between(my + md, burj[2])), floor('22b'), -.4, '22b', 'A', RZ + .05, .3)
    for code, (x0, x1, y0, y1) in (('16b', twin), ('16c', burj)):   # their floors are zones, so the stream can run through
        ground(PART[code]['name'], rect(x0, x1, y0, y1), floor(code), MIXED, 3, code, PART[code]['cert'], MARBLE if code == '16c' else RED)
        ground(PART[code]['name'] + ' kerb', rect(SX - SW - .3, SX + SW + .3, y0, min(y1, n1)), floor(code) + .04, MARBLE, 3.9, code, 'D', MARBLE)


# ---------------------------------------------------------------- the smaller gardens

def rang_garden():
    x0, x1, y0, y1 = extent(shape('7a'))
    z, (cx, cy), part = floor('7a'), mid(shape('7b')), '7a'
    tx, ty = (extent(shape('7b'))[1] - extent(shape('7b'))[0]) / 2, (extent(shape('7b'))[3] - extent(shape('7b'))[2]) / 2
    low, front = z - .25, extent(shape('7c'))[2]
    ground('Rang walks', shape('7a'), z, PAVE, 2, part, 'A')
    pool('Rang tank', shape('7b'), z - .1, z - .9, '7b', 'A', z + .1, .6, rank=5)
    canal('Rang channel west', x0, cx - tx - .6, cy - SW, cy + SW, z, part, 'B')
    canal('Rang channel east', cx + tx + .6, x1 - 3.5, cy - SW, cy + SW, z, part, 'B')
    basin = 10.25 * .3048                                           # 10 ft 3 in square, 3 ft 10 in deep, dug up in 1907
    pool('Rang basin', rect(x1 - .36 - basin, x1 - .36, cy - basin / 2, cy + basin / 2), z - .1, z - 1.17, part, 'A', z + .1, .4, rank=4.6)
    a, c, e, f = tx + 3.4, x1 - cx - 4 * G, cx - x0 - 4 * G, front - 4 * G
    g, h = SW + 3 * G, ty + 3.4
    for s in (-1, 1):
        def r(u0, u1, v0, v1): return rect(cx + u0, cx + u1, *sorted((cy + s * v0, cy + s * v1)))
        for n, q in (('west', r(-e, -a, g, h - G)), ('east', r(a, c, g, h - G)), ('south-west', r(-e, -a, h + G, f)), ('south-east', r(a, c, h + G, f)),
                     ('middle west', r(-a + 2 * G, -3 * G, h, f)), ('middle east', r(3 * G, a - 2 * G, h, f))):
            plot(f'Rang plot {n} {s}', q, low, z, part, 'C')
            qx0, qx1, qy0, qy1 = extent(q)
            mx, my = (qx0 + qx1) / 2, (qy0 + qy1) / 2
            BEDS.append((star(mx, my, 2.1), low, 3))
            for side in 'we' if 'middle' in n else 'sn':
                ladder(qx0, qx1, qy0, qy1, low, side, SAFFRON)
            for u in (-1, 1):
                for v in (-1, 1):
                    TREES.append((mx + u * (qx1 - qx0) * .27, my + v * (qy1 - qy0) * .25, low, 'broad', .4, part))
                    if 'middle' not in n:
                        TREES.append((mx + u * ((qx1 - qx0) / 2 - 1.3), my + v * (qy1 - qy0) * .22, low, 'cypress', .62, part))


def quarters(name, cx, cy, x0, x1, y0, y1, wx, wy, edge, z, low, part, sure, cut=None):
    """Four plots round two walks that cross (half widths wx, wy). cut = outline taken out of each, for the walk round a tank."""
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = (x1 if sx > 0 else x0) - sx * edge, (y1 if sy > 0 else y0) - sy * edge
            q = [(cx + sx * wx, cy + sy * wy), (px, cy + sy * wy), (px, py), (cx + sx * wx, py)]
            if cut:                                                 # an oblique corner, as beside an eight-sided tank
                u, v = cut
                q = [(cx + sx * u, cy + sy * wy), (px, cy + sy * wy), (px, py), (cx + sx * wx, py), (cx + sx * wx, cy + sy * v)]
            plot(f'{name} plot {sx}{sy}', q, low, z, part, sure)
            out.append((q, sx, sy, px, py))
    return out


def jahanara_garden():
    x0, x1, y0, y1 = extent(shape('12a'))
    z, (cx, cy), part = floor('12a'), mid(shape('12b')), '12a'
    ground('Jahanara walks', shape('12a'), z, PAVE, 2, part, 'B')
    eight, r = shape('12b'), (extent(shape('12b'))[1] - extent(shape('12b'))[0]) / 2
    pool('Jahanara tank', eight, z - .12, z - 1.2, '12b', 'B', z + .12, .55, rank=5)
    ground('Jahanara tank band', grow(eight, 3 * G), z, PALE, 2.6, part, 'D', holes=[grow(eight, 2.4 * G)])
    canal('Jahanara channel', cx + r + .55, x1, cy - G, cy + G, z, part, 'C')
    for q, sx, sy, px, py in quarters('Jahanara', cx, cy, x0, x1, y0, y1, 4 * G, 4 * G, 4 * G, z, z - .25, part, 'C', cut=(r + 5.6, r + 5.6)):
        low = z - .25
        BEDS.append((star(cx + sx * 16.6, cy + sy * 16.6, 2.4), low, 4))
        a, c = sorted((cx + sx * 4 * G, px)), sorted((cy + sy * 4 * G, py))
        ladder(*a, *c, low, 'e' if sx > 0 else 'w', CRIMSON)
        ladder(*a, *c, low, 'n' if sy > 0 else 's', CRIMSON)
        for u, v in ((9.4, 21), (21, 9.4), (12, 13.6), (21, 15.6), (15.6, 21)):
            TREES.append((cx + sx * u, cy + sy * v, low, 'broad', .42, part))
        for u, v in ((5.0, 17.6), (17.6, 5.0), (5.0, 22.4), (22.4, 5.0)):
            TREES.append((cx + sx * u, cy + sy * v, low, 'cypress', .62, part))


def south_gardens():
    x0, x1, y0, y1 = extent(shape('13'))
    z, part, (cx, cy) = floor('13'), '13', mid(shape('13'))
    ground('second walks', shape('13'), z, PAVE, 2, part, 'C')
    pool('second water', cross(cx, cy, G, 5 * G, x0 + 3 * G, x1 - 3.2, y0 + 3 * G, y1 - 3 * G), z - .06, z - .7, part, 'D', z + .08, .35)
    for q, sx, sy, px, py in quarters('second', cx, cy, x0, x1, y0, y1, 4 * G, 4 * G, 3 * G, z, z - .25, part, 'D'):
        low = z - .25
        a, c = sorted((q[0][0], px)), sorted((q[0][1], py))
        mx, my = sum(a) / 2, sum(c) / 2
        for d in (-7.2, 7.2):
            BEDS.append((star(mx, my + d, 1.9), low, 1 if d * sy > 0 else 3))
        ladder(*a, *c, low, 'w' if sx > 0 else 'e', (1, 5, 0, 3))
        for u in (-1, 1):
            for v in (-1.5, -.5, .5, 1.5):
                TREES.append((mx + u * 5.2, my + v * 7.2, low, 'broad', .44, part))
    sx0, sx1, sy0, sy1 = extent(shape('13a'))
    ground('red hall floor', shape('13a'), floor('13a'), PAVE, 3, '13a', 'C')
    # the garden by the south river tower: four beds, a small tank, one channel from south to north (Jaipur plan)
    x0, x1, y0, y1 = extent(shape('14'))
    z, part, (cx, cy) = floor('14'), '14', mid(shape('14'))
    ground('tower garden walks', shape('14'), z, PAVE, 2, part, 'C')
    pool('tower garden tank', octagon(cx, cy, 8 * G), z - .06, z - .9, part, 'C', z + .1, .4, rank=5)
    canal('tower garden channel south', cx - G, cx + G, y0 + 3 * G, cy - 4 * G - .4, z, part, 'C')
    canal('tower garden channel north', cx - G, cx + G, cy + 4 * G + .4, y1 - 11.6, z, part, 'C')
    ground('tower garden pavilion', box(cx, y1 - 7.2, 10 * G, 10 * G), z + .45, PAVE, 3, part, 'D')
    for q, sx, sy, px, py in quarters('tower garden', cx, cy, x0, x1, y0, y1, 6 * G, 3 * G, 3 * G, z, z - .25, part, 'C'):
        low = z - .25
        mx, my = (q[0][0] + px) / 2, (q[0][1] + py) / 2
        BEDS.append((star(mx, my, 1.9), low, 0))
        ladder(*sorted((q[0][0], px)), *sorted((q[0][1], py)), low, 'w' if sx > 0 else 'e', (4, 1, 3, 1))
        for u in (-1, 0, 1):
            for v in (-1, 1):
                TREES.append((mx + u * 5.4, my + v * 4.7, low, 'cypress' if u == 0 else 'broad', .55 if u == 0 else .46, part))


def moonlight_garden():
    """White flowers only, in sixteen beds round the long tank and the channel that crosses it."""
    x0, x1, y0, y1 = extent(shape('17'))
    cx, cy, _, _, ya, yb, cw, ww = shape('17a')
    z, part = floor('17'), '17'
    low = z - .25
    ground('moonlight walks', shape('17'), z, PAVE, 2, part, 'C')
    ground('moonlight strip east', rect(x1, HX0 - .8, y0, y1), z, PAVE, 1.9, part, 'D')
    px, py = [(b - a) / 2 for a, b in zip(extent(shape('17b'))[::2], extent(shape('17b'))[1::2])]
    canal('moonlight channel west', x0, cx - px, cy - cw / 2, cy + cw / 2, z, '17a', 'C')
    canal('moonlight channel east', cx + px, x1, cy - cw / 2, cy + cw / 2, z, '17a', 'C')
    canal('moonlight passage', x1, HX0, cy - cw / 2, cy + cw / 2, z, '17a', 'D')
    canal('moonlight tank south', cx - cw / 2, cx + cw / 2, ya, cy - py - 2 * G, z, '17a', 'C')
    canal('moonlight tank north', cx - cw / 2, cx + cw / 2, cy + py + 2 * G, yb, z, '17a', 'C')
    # the red pavilion: its floor is a platform that the stream cuts in two
    ground('Lal Mahal floor', shape('17b'), floor('17b'), PAVE, 3, '17b', 'B')
    pool('Lal Mahal stream', rect(cx - px, cx + px, cy - cw / 2, cy + cw / 2), z - .06, z - .6, '17b', 'B', floor('17b') + .03, .3, edge=rect(cx - px, cx + px, cy - cw / 2 - .3, cy + cw / 2 + .3))
    ground('Lal Mahal walk', box(cx, cy, 2 * (px + 4 * G), 2 * (py + 4 * G)), z, PALE, 2.6, '17b', 'D')
    w2, e, mid_walk = ww / 2, 2 * G, 1.5 * G
    for sx in (-1, 1):
        for sy in (-1, 1):
            us = [w2, None, None, (x1 - cx if sx > 0 else cx - x0) - e]
            vs = [w2 + 2 * G, None, None, (y1 - cy if sy > 0 else cy - y0) - e]
            us[1], us[2] = (us[0] + us[3]) / 2 - mid_walk, (us[0] + us[3]) / 2 + mid_walk
            vs[1], vs[2] = (vs[0] + vs[3]) / 2 - mid_walk, (vs[0] + vs[3]) / 2 + mid_walk
            for i in (0, 2):
                for j in (0, 2):
                    a, c = sorted((cx + sx * us[i], cx + sx * us[i + 1])), sorted((cy + sy * vs[j], cy + sy * vs[j + 1]))
                    plot(f'moonlight plot {sx}{sy}{i}{j}', rect(*a, *c), low, z, part, 'C')
                    mx, my = sum(a) / 2, sum(c) / 2
                    BEDS.append((star(mx, my, 2.6), low, 2))
                    for d in (-7.8, 7.8):
                        BEDS.append((star(mx, my + d, 1.5), low, 2))
                    ladder(*a, *c, low, 'w' if (sx > 0) == (i == 0) else 'e', (2,), unit=4 * G)
                    if j == 0:
                        ladder(a[0] + 2.4, a[1] - 2.4, *c, low, 's' if sy > 0 else 'n', (2,))
                    for u in (-1, 1):
                        for v in (-1, 1):
                            TREES.append((mx + u * 4.9, my + v * 6.2, low, 'broad', .40, part))
                    if i == 0:
                        x = cx + sx * (us[0] + 3.0)
                        row((x, c[0] + 2.2), (x, c[1] - 2.2), 7.4, low, 'cypress', .66, part)


def long_garden():
    x0, x1, y0, y1 = extent(shape('18'))
    x1 = HX0 - .8                                                   # the wall of the great garden stands on its last 0.8 m
    z, cy, part = floor('18'), (y0 + y1) / 2, '18'
    low = z - .25
    ground('long garden walks', shape('18'), z, PAVE, 2, part, 'B')
    canal('long garden channel', x0 + 6 * G, x1 - 4 * G, cy - G, cy + G, z, part, 'D')
    e, m = 3 * G, (x0 + x1) / 2
    for i, (a, c) in enumerate(((x0 + 5 * G, m - 2 * G), (m + 2 * G, x1 - e))):
        for s in (-1, 1):
            v = sorted((cy + s * 4 * G, (y1 if s > 0 else y0) - s * 3 * G))
            plot(f'long plot {i} {s}', rect(a, c, *v), low, z, part, 'C')
            ladder(a, c, *v, low, 's' if s > 0 else 'n', (0, 5, 1, 5) if i else (3, 1, 4, 1), unit=5 * G)
            my = sum(v) / 2 + s * 1.4
            row((a + 3, my), (c - 3, my), 7.6, low, 'broad', .5, part)


# ---------------------------------------------------------------- the canal from the north-west

FEED = shape('22a')
AQ = FEED[3][1]                                                     # the line of the aqueduct, just outside the garden wall
LIFT = 194.6                                                        # middle of the water house, east of the north street
HIGH = 2.45                                                         # water on the aqueduct: it must reach the ledge of the chute in the Shah Burj pavilion


def ribbon(line, half):
    """Outline of a band along a line, mitred at the bends."""
    left, right = [], []
    for i, (x, y) in enumerate(line):
        a, c = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        u = [((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q)) for p, q in ((a, (x, y)), ((x, y), c)) if p != q]
        nx, ny = -sum(v[1] for v in u) / len(u), sum(v[0] for v in u) / len(u)
        k = half / (nx * nx + ny * ny)
        left.append((x + k * nx, y + k * ny))
        right.append((x - k * nx, y - k * ny))
    return left + right[::-1]


def feeding_canal():
    line = [*FEED[:3], (LIFT - 3.2, AQ)]
    z, cx = floor('22a'), PART['22']['shape'][0][0]
    mouth = rect(cx - SW, cx + SW, AQ - SW - .6, AQ)                # here the canal of the north street branches off
    ground('canal bank', ribbon(line, SW + .5), z, PAVE, 3.8, '22a', 'C')
    ground('canal mouth', mouth, z - .9, MIXED, 3.9, '22a', 'C')
    ground('canal', ribbon(line, SW), z - .9, MIXED, 4, '22a', 'C')
    SHEETS.append(('canal', ribbon(line, SW), z - .12, '22a', 'C'))


for part_of_ground in (great_garden, river_terrace, rang_garden, jahanara_garden, south_gardens, moonlight_garden, long_garden, feeding_canal):
    part_of_ground()


# ================================================================ mouldings and small pieces

def sweep(k, mats, x0, x1, y0, y1, prof):
    """A moulding round a rectangle with mitred corners. prof = [(outwards, z)]; mats = one material, or one for each strip."""
    rings = [[(x0 - o, y0 - o, z), (x1 + o, y0 - o, z), (x1 + o, y1 + o, z), (x0 - o, y1 + o, z)] for o, z in prof]
    for i, (a, c) in enumerate(zip(rings, rings[1:])):
        for j in range(4):
            k.face(mats if isinstance(mats, str) else mats[i], a[j], a[(j + 1) % 4], c[(j + 1) % 4], c[j])


def run(k, mats, x0, x1, prof):
    """A moulding along x. prof = [(y, z)]."""
    for i, ((y, z), (Y, Z)) in enumerate(zip(prof, prof[1:])):
        k.face(mats if isinstance(mats, str) else mats[i], (x0, y, z), (x1, y, z), (x1, Y, Z), (x0, Y, Z))


def bracket(k, m, x, y, z, r, reach, h, t=.11):
    """A carved bracket under an eave, hanging from z, pointing to -y before it is turned by r."""
    i = len(k.F)
    pts = [(0, 0), (0, -h), (.10, -h), (.22, -.80 * h), (.27, -.58 * h), (.50, -.50 * h), (.62, -.30 * h), (.80, -.26 * h), (1, -.10 * h), (1, 0)]
    a, c = [[(s * t / 2, -reach * o, v) for o, v in pts] for s in (-1, 1)]
    for q in (a, c[::-1]):
        for j in range(1, len(q) - 1):
            k.face(m, q[0], q[j], q[j + 1])
    for j in range(len(a) - 1):
        k.face(m, a[j], c[j], c[j + 1], a[j + 1])
    k.rot(i, x, y, r, z)


def eave(k, m, trim, x0, x1, y0, y1, z, out=1.05, drop=.34, gap=.8, reach=.75):
    """A sloping stone eave on brackets round a rectangle. Its root is at z."""
    sweep(k, [m, m, trim, m, m, m], x0, x1, y0, y1, [(0, z - .05), (out * .55, z - .05 - drop * .42), (out, z - .05 - drop), (out + .03, z + .03 - drop), (out * .55, z + .11 - drop * .36), (.02, z + .16), (0, z + .16)])
    for a, c, y, r in ((x0, x1, y0, 0), (x0, x1, y1, pi)):
        n = max(2, round((c - a) / gap))
        for i in range(n + 1):
            bracket(k, m, a + .1 + (c - a - .2) * i / n, y, z - .1, r, reach, .62)
    for x, r in ((x0, -Q), (x1, Q)):
        n = max(2, round((y1 - y0) / gap))
        for i in range(1, n):
            bracket(k, m, x, y0 + (y1 - y0) * i / n, z - .1, r, reach, .62)


def crest(k, m, x0, x1, y0, y1, z, h=.34, gap=.42):
    """A row of small leaf merlons cut in low relief along a parapet."""
    leaf = [(-.36, 0), (.36, 0), (.36, .42), (.20, .66), (0, 1), (-.20, .66), (-.36, .42)]
    for L, cx, cy, r in ((x1 - x0, (x0 + x1) / 2, y0, 0), (x1 - x0, (x0 + x1) / 2, y1, pi), (y1 - y0, x0, (y0 + y1) / 2, -Q), (y1 - y0, x1, (y0 + y1) / 2, Q)):
        i, n = len(k.F), round(L / gap)
        for j in range(n):
            x = (j + .5) * L / n - L / 2
            pts = [(x + u * gap, -.02, v * h) for u, v in leaf]
            k.face(m, *pts[:4])
            k.face(m, pts[0], pts[3], pts[4], pts[5])
            k.face(m, pts[0], pts[5], pts[6])
        k.rot(i, cx, cy, r, z)


def parapet(k, m, trim, inlay, x0, x1, y0, y1, z, h, thick=.28, panel=1.6):
    """A parapet with a moulded foot, framed panels, a row of inlaid leaves and a coping. It ends at z + h."""
    sweep(k, [m, trim, m, m, trim, m, m, m, m], x0, x1, y0, y1,
          [(0, z), (.05, z + .02), (.05, z + .10), (0, z + .15), (0, z + h - .20), (.05, z + h - .16), (.08, z + h - .10), (.08, z + h), (-thick, z + h), (-thick, z)])
    if h > .9:
        crest(k, inlay, x0, x1, y0, y1, z + h - .56)
        fh = h - .56 - .27
        for L, cx, cy, r in ((x1 - x0, (x0 + x1) / 2, y0, 0), (x1 - x0, (x0 + x1) / 2, y1, pi), (y1 - y0, x0, (y0 + y1) / 2, -Q), (y1 - y0, x1, (y0 + y1) / 2, Q)):
            i, n = len(k.F), max(1, round(L / panel))
            for j in range(n):
                k.frame(trim, (j + .5) * L / n - L / 2, -.01, .21, L / n - .16, fh, .035, .05)
            k.rot(i, cx, cy, r, z)


def steps(k, m, nose, x, y, z0, z1, w, tread=.34, rise=.2):
    """A flight that climbs towards +y and arrives at z1 on the line y. Its cheeks are solid."""
    n = max(1, round((z1 - z0) / rise))
    for i in range(1, n):
        h, d = (z1 - z0) * i / n, (n - i) * tread
        k.box(m, x, y - d + tread / 2, z0 - .05, w, tread, h + .01)
        k.box(nose, x, y - d + tread / 2 - .015, z0 + h - .05, w + .02, tread + .03, .055)


def niches(k, m, W, H, n, count, deep=.34):
    """Rows of small cusped niches in a slab whose front is y = 0. Gold vases with flowers stand in one row, white candles in the next."""
    p, h = W / n, (H - .06) / count
    k.box(k.iv, 0, deep - .03, 0, W, .06, H)
    for r in range(count + 1):
        k.box(m, 0, deep / 2 - .02, r * h, W, deep + .04, .06)
    for i in range(n + 1):
        k.box(m, max(-W / 2 + p * .1, min(W / 2 - p * .1, i * p - W / 2)), deep / 2, 0, p * (.36 if 0 < i < n else .2), deep, H)
    for r in range(count):
        for i in range(n):
            x, z = (i + .5) * p - W / 2, r * h + .06
            k.arch(m, x, .05, z, p * .64, h * .40, h * .30, h - .05, .09, 5, k.g)
            y = deep * .55
            if (r + i) % 2:                                         # a gold vase with three flowers
                k.lat(k.g, x, y, z, [(.030, 0), (.034, .015), (.018, .03), (.045, .07), (.050, .10), (.022, .135), (.030, .155)], 8)
                for j in range(3):
                    a = j * tau / 3 + i
                    c = (x + .045 * cos(a), y - .02 + .03 * sin(a), z + .22 + .02 * j)
                    k.rod(k.olive, (x, y, z + .15), c, .004, n=3)
                    k.oval((k.stone2, k.g, k.stone1)[j], *c, .026, .026, .020, 6)
            else:                                                   # a candle of white camphor wax in a silver cup
                k.lat(k.si, x, y, z, [(.034, 0), (.036, .012), (.010, .03), (.010, .05), (.028, .065), (.028, .08)], 8)
                k.cyl(k.pearl, x, y, z + .07, .015, .13, 6)
                k.oval(k.g, x, y, z + .222, .008, .008, .020, 5)


def veil(k, W, H, out=.16, strands=46):
    """Water that falls in strands from a lip at height H."""
    rng = random.Random(7)
    x = -W / 2
    while x < W / 2 - .02:
        w = rng.uniform(.6, 1.25) * W / strands
        o, end = out * rng.uniform(.7, 1.15), rng.uniform(0, .04)
        pts = [(-o * t ** .55, H + .02 - (H - end) * t * t) for t in (i / 6 for i in range(7))]
        for (y, z), (Y, Z) in zip(pts, pts[1:]):
            k.face(k.water, (x, y, z), (x + w * .8, y - .01, z), (x + w * .8, Y - .01, Z), (x, Y, Z))
        x += w


def column(k, m, trim, h, r, H=None, square=None):
    """A pillar of Shah Jahan's halls: square foot, vase in a ring of leaves, tapering twelve-sided shaft, leaf capital.
    h = where the arch springs, H = where the block above the capital ends."""
    d = square or 2.9 * r
    k.box(m, 0, 0, 0, d, d, .16)
    k.box(trim, 0, 0, .16, d * .92, d * .92, .03)
    k.lat(m, 0, 0, .19, [(1.25 * r, 0), (1.32 * r, .05), (1.02 * r, .10), (1.42 * r, .24), (1.50 * r, .36), (1.26 * r, .52), (.92 * r, .62), (1.12 * r, .67), (1.12 * r, .72), (.98 * r, .77),
                        (.80 * r, h - 1.02), (.98 * r, h - .97), (.98 * r, h - .90), (.80 * r, h - .85), (.94 * r, h - .72), (1.32 * r, h - .52), (1.42 * r, h - .40)], 12)
    for i in range(12):                                             # leaves round the vase and under the capital
        a = i * tau / 12
        for z0, z1, low, middle, high, wide in ((.30, .74, 1.02, 1.49, 1.30, .30), (h - .62, h - .24, .80, 1.16, 1.50, .26)):
            u, v = (cos(a), sin(a)), (-sin(a), cos(a))
            p = [(r * (q * u[0] + s * wide * v[0]), r * (q * u[1] + s * wide * v[1]), z) for q, s, z in ((low, 0, z0), (middle, 1, (z0 + z1) / 2), (high, 0, z1), (middle, -1, (z0 + z1) / 2))]
            k.face(m, *p)
    k.box(m, 0, 0, h - .22, d * .98, d * .98, .06)
    k.box(trim, 0, 0, h - .16, d * 1.06, d * 1.06, .04)
    k.box(m, 0, 0, h - .12, d * 1.14, d * 1.14, .12)
    if H:
        k.box(m, 0, 0, h, d * .98, d * .8, H - h)


class Hall:
    """Pillars and cusped arches of one building, set out on lines. Two arches and one pillar per stone serve every building."""
    WIDE, NARROW, DEEP = (4.2, 2.2, 1.70), (2.0, 1.95, 1.22), .42    # clear width, height, rise

    def __init__(self, b, stone, h, H, r, at, col, part, sure):
        self.b, self.h, self.H, self.at, self.tag = b, h, H, at, (col, part, sure)
        self.m, self.trim = dict(marble=(K.w, K.g), white=(K.pearl, K.g), red=(K.b, K.w))[stone]
        self.stone, self.d = stone, 2.9 * r * .98
        self.post = f'Garden | {stone} pillar {h:.2f} {r:.2f}'
        if self.post not in K.units:
            with b.unit(self.post) as k:
                column(k, self.m, self.trim, h, r, H)

    def put(self, unit, m):
        return self.b.add(self.b.mesh(unit), self.at @ m, *self.tag)

    def pillar(self, x, y): self.put(self.post, Matrix.Translation((x, y, 0)))

    def arch(self, x, y, clear, along_y=False):
        """An arch whose middle stands at x, y. clear = free width between the pillars."""
        W, T, rise = self.WIDE if clear > 2.8 else self.NARROW
        name = f'Garden | {self.stone} arch {W:.0f}'
        if name not in K.units:
            with self.b.unit(name) as k:
                k.carved(self.m, W, self.DEEP, 0, rise, T, False, 9)
                for s in (-1, 1):
                    for u in (-1, 1):
                        k.rosette(u * W * .40, s * (self.DEEP / 2 + .012), T * .80, min(.17, W * .055), s)
        self.put(name, Matrix.Translation((x, y, self.h)) @ Matrix.Rotation(Q if along_y else 0, 4, 'Z') @ Matrix.Diagonal((clear / W, 1, (self.H - self.h) / T, 1)))

    def door(self, x, y, wide, along_y=False):
        """A piece of wall with a cusped door in it, wide metres long, from floor to ceiling."""
        name = f'Garden | {self.stone} door bay'
        if name not in K.units:
            with self.b.unit(name) as k:
                k.doorway(self.m, 0, 0, 0, 4., 4.8, 1.7, 2.05, 1.0, .44, 0, True)
        self.put(name, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(Q if along_y else 0, 4, 'Z') @ Matrix.Diagonal((wide / 4., 1, self.H / 4.8, 1)))

    def line(self, pts, gap=None, posts=True):
        """Pillars at pts (in one row along x or y) with arches between them. gap = indices of bays without an arch."""
        for p in pts if posts else ():
            self.pillar(*p)
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            if i not in (gap or ()):
                self.arch((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.dist(p, q) - self.d, abs(p[0] - q[0]) < .01)


def roof(k, st, x0, x1, y0, y1, H, top, out=1.05, bays=(1, 1)):
    """Ceiling with painted fields, sloping eave, parapet to the height given by the plan. st = stone, trim, leaves, paint."""
    m, trim, inlay, paint = st
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k.box(m, cx, cy, H, w, d, .30)
    for i in range(bays[0]):
        for j in range(bays[1]):
            bw, bd = w / bays[0], d / bays[1]
            x, y = x0 + (i + .5) * bw, y0 + (j + .5) * bd
            k.box(paint, x, y, H - .03, bw - .7, bd - .7, .03, True)
            for e, t, mt in ((.62, .05, trim), (.80, .03, m)):
                f = len(k.F)
                k.frame(mt, 0, 0, 0, bw - e, bd - e, t, .05)
                for q in range(f, len(k.F)):                        # the frame lies flat under the ceiling
                    k.F[q] = tuple((x + a, y + v - (bd - e) / 2, H - .03 + c) for a, c, v in k.F[q])
    sweep(k, [m, trim, m], x0, x1, y0, y1, [(0, H - .02), (.04, H), (.04, H + .06), (0, H + .10)])
    eave(k, m, trim, x0, x1, y0, y1, H + .42, out)
    k.box(k.iv, cx, cy, H + .30, w - .1, d - .1, .36)
    parapet(k, m, trim, inlay, x0, x1, y0, y1, H + .56, top - H - .56)


def chattri(b, stone):
    """A square roof kiosk (chaukhandi): four slender pillars, cusped arches, bent eave, bulbous dome with a gilt finial."""
    name = f'Garden | {stone} roof kiosk'
    if name not in K.units:
        m, dome, trim = dict(marble=(K.w, K.w, K.g), white=(K.pearl, K.pearl, K.g), red=(K.b, K.w, K.w))[stone]
        s, h, H = 1.05, 1.15, 2.0
        with b.unit(name) as k:
            sweep(k, [m, trim, m, m], -s, s, -s, s, [(.22, -.05), (.22, .10), (.16, .14), (.16, .20), (-s, .20)])
            for x in (-s, s):
                for y in (-s, s):
                    k.lat(m, x, y, .2, [(.13, 0), (.13, .08), (.09, .12), (.11, .22), (.07, .32), (.06, h - .30), (.10, h - .22), (.12, h - .12), (.12, h - .06)], 8)
                    k.box(m, x, y, h + .1, .24, .24, H - h - .1)
            for side in (0, 1):
                for t in (-s, s):
                    k.arch(m, *((0, t) if not side else (t, 0)), h + .1, 2 * s - .24, .05, .52, H - h - .1, .18, 7, trim, bool(side))
            sweep(k, [m, m, trim, m, m], -s, s, -s, s, [(.09, H), (.32, H - .05), (.56, H - .22), (.58, H - .16), (.30, H + .08), (-.10, H + .14)])
            sweep(k, [m, trim, m], -s, s, -s, s, [(-.10, H + .10), (-.10, H + .30), (-.06, H + .36), (-s, H + .38)])
            k.kupola(dome, 0, 0, H + .36, 1.02, 1.30, 0, False)
    return name


def bangla(k, m, trim, x0, x1, y0, y1, z, rise, droop, t=.13, nx=28, ny=14):
    """The bent roof of a Bengal hut in stone: the eaves curve down to the corners. Returns its under side as a function of x, y."""
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def H(x, y):
        u, v = abs(x - cx) / hx, abs(y - cy) / hy
        return z - droop * u * u + rise * (1 - min(1, v) ** 1.8) * (1 - min(1, u) ** 6)
    xs, ys = [cx + hx * sin(Q * (2 * i / nx - 1)) for i in range(nx + 1)], [cy + hy * sin(Q * (2 * j / ny - 1)) for j in range(ny + 1)]
    for up, flip in ((0, True), (t, False)):
        i0 = len(k.F)
        for a, c in zip(xs, xs[1:]):
            for d, e in zip(ys, ys[1:]):
                q = [(a, d, H(a, d) + up), (c, d, H(c, d) + up), (c, e, H(c, e) + up), (a, e, H(a, e) + up)]
                k.face(m, *(q[::-1] if flip else q))
        k.smooth[id(k.F)].append((i0, len(k.F)))
    for y, s in ((y0, 1), (y1, -1)):
        for a, c in list(zip(xs, xs[1:]))[::s]:
            k.face(trim, (a, y, H(a, y)), (c, y, H(c, y)), (c, y, H(c, y) + t), (a, y, H(a, y) + t))
            k.rod(trim, (a, y - s * .02, H(a, y) + t), (c, y - s * .02, H(c, y) + t), .035, n=5)
    for x in (x0, x1):
        for d, e in zip(ys, ys[1:]):
            k.face(trim, (x, d, H(x, d)), (x, e, H(x, e)), (x, e, H(x, e) + t), (x, d, H(x, d) + t))
    for i in range(-2, 3):
        x = cx + i * hx * .36
        k.fin(x, cy, H(x, cy) + t - .03, .62 if i == 0 else .46)
    return H


MARBLE_ST, WHITE_ST, RED_ST = (K.w, K.g, K.la, K.sc), (K.pearl, K.g, K.ruby, K.sc), (K.b, K.w, K.w, K.sc)


# ================================================================ water furniture

def furniture(b):
    """Shapes of the water that are used many times."""
    with b.unit('Garden | fountain jet') as k:
        k.lat(k.si, 0, 0, -.12, [(.16, 0), (.05, .03), (.04, .10), (.11, .15), (.13, .19), (.07, .20), (.03, .26), (.018, .30)], 12, .10)
        k.lat(k.water, 0, 0, .16, [(.012, 0), (.018, .35), (.030, .62), (.055, .74), (.045, .82), (.0, .86)], 6)
        for i in range(7):
            a, o = i * tau / 7, .20 + .05 * (i % 3)
            p = [(o * t * cos(a), o * t * sin(a), .16 + .84 - .9 * (t - .12) ** 2 * (1.15 + .1 * (i % 2))) for t in (.05, .35, .6, .8, .95, 1.05)]
            for q, r in zip(p, p[1:]):
                k.rod(k.water, q, r, .012, .015, 3)
    L = (2 * TX + 2 * TY) / 56                                      # 28 petals on each side of the great tank, a fountain on each: 112
    with b.unit('Garden | tank petal') as k:
        def edge(t): return .10 + .36 * abs(sin(pi * t)) ** .62
        n = 14
        ts = [i / n for i in range(n + 1)]
        for lift, back, inner in ((0, -.42, 0), (.045, -.10, .09)):
            outer = [((t - .5) * L * (1 - inner), edge(t) - inner, lift) for t in ts]
            for p, q in zip(outer, outer[1:]):
                k.face(k.w, (p[0], back, lift), (q[0], back, lift), q, p)
                k.face(k.w if lift == 0 else k.iv, p, q, (q[0], q[1] - .03, -.16 if lift == 0 else 0), (p[0], p[1] - .03, -.16 if lift == 0 else 0))
            k.face(k.iv, ((-.5) * L * (1 - inner), back, -.16 if lift == 0 else 0), (.5 * L * (1 - inner), back, -.16 if lift == 0 else 0), (.5 * L * (1 - inner), back, lift), (-.5 * L * (1 - inner), back, lift))
        for i in range(5):                                          # the veins of the petal, inlaid in red
            a = (i - 2) * .30
            k.rod(k.ruby, (0, -.02, .05), (.46 * L * sin(a) * .8, .02 + .30 * cos(a), .05), .010, n=4)
        k.lat(k.si, 0, .02, .04, [(.09, 0), (.10, .03), (.05, .05), (.03, .12), (.016, .15)], 8)
        k.lat(k.water, 0, .02, .18, [(.012, 0), (.016, .22), (.026, .36), (.040, .42), (.0, .47)], 5)
        for i in range(5):
            a = i * tau / 5
            p = [(.17 * t * cos(a), .02 + .17 * t * sin(a), .64 - .55 * (t - .1) ** 2) for t in (.05, .4, .7, .95)]
            for q, r in zip(p, p[1:]):
                k.rod(k.water, q, r, .010, .013, 3)
    with b.unit('Garden | candle niches') as k:                     # 11 across in two rows, as in the fall before the Rang Mahal
        niches(k, k.w, 3.76, 1.20, 11, 2)
    with b.unit('Garden | falling water') as k:
        veil(k, 3.70, 1.20)
        k.face(k.water, (-1.85, .36, 1.215), (1.85, .36, 1.215), (1.85, 0, 1.215), (-1.85, 0, 1.215))
    with b.unit('Garden | water slope') as k:                       # chadar: a marble slab cut like fish scales, so the water glitters
        W, D, H = 2.6, .95, 1.2
        nx, ny = 52, 30

        def s(i, j):
            u, v = i / nx, j / ny
            a = u * 13 + (.5 if int(v * 10) % 2 else 0)
            f, g = a % 1, (v * 10) % 1
            r = .030 * max(0, 1 - ((f - .5) ** 2 * 3.2 + (g - 1) ** 2 * .8)) ** .5
            return (u - .5) * W, v * D - r * .7, v * H + r
        for i in range(nx):
            for j in range(ny):
                k.face(k.w, s(i, j), s(i + 1, j), s(i + 1, j + 1), s(i, j + 1))
        for x in (-1, 1):
            a, c = x * W / 2, x * (W / 2 + .16)
            p = [(-.12, 0), (D + .3, 0), (D + .3, H + .14), (D - .02, H + .14), (-.12, .14)]
            for q in (a, c):
                for i in range(1, 4):
                    k.face(k.w, (q, *p[0]), (q, *p[i]), (q, *p[i + 1]))
            for (y, z), (Y, Z) in zip(p, p[1:] + p[:1]):
                k.face(k.iv if z != Z and y != Y else k.w, (a, y, z), (c, y, z), (c, Y, Z), (a, Y, Z))
        k.face(k.w, (-W / 2, D, H), (W / 2, D, H), (W / 2, D + .3, H), (-W / 2, D + .3, H))
        rng = random.Random(3)
        for i in range(26):                                         # thin runs of water on the scales
            x = (i + rng.random()) * W / 26 - W / 2
            for t in range(5):
                v, V = t / 5, (t + 1) / 5
                k.face(k.water, (x, v * D - .045, v * H + .03), (x + .05, v * D - .045, v * H + .03), (x + .05, V * D - .045, V * H + .03), (x, V * D - .045, V * H + .03))
    with b.unit('Garden | channel bridge') as k:                    # a low slab, bent a little, over the 6-gaz channels
        W, D = CW + 1.0, 4 * G
        pts = [(-W / 2 + W * i / 12, .09 + .20 * sin(pi * i / 12)) for i in range(13)]
        for (x, z), (X, Z) in zip(pts, pts[1:]):
            for a, c, m in ((-D / 2, D / 2, k.rd), (-D / 2, -D / 2 + .3, k.w), (D / 2 - .3, D / 2, k.w)):
                u = .012 if m == k.w else 0
                k.face(m, (x, a, z + u), (X, a, Z + u), (X, c, Z + u), (x, c, z + u))
            for y in (-D / 2, D / 2):
                k.face(k.w, (x, y, z - .20), (X, y, Z - .20), (X, y, Z + .012), (x, y, z + .012))
            k.face(k.b, (x, -D / 2, z - .20), (X, -D / 2, Z - .20), (X, D / 2, Z - .20), (x, D / 2, z - .20))
    with b.unit('Garden | walk star') as k:                         # white and red star let into the walks, flush with the stone
        k.star_tile(0, 0, .006, 1.5 * G, k.w, k.b, 8)
        k.star_tile(0, 0, .010, .62 * G, k.ja, k.c, 8)


# ================================================================ Hayat Bakhsh

def rain_pavilion(b):
    """Sawan and Bhadon, one shape for both. Water slides down a carved slab at the back, runs in a film round a square tank, falls into it
    on all four sides over candle niches, and leaves over a wide chute with two more rows of niches into the garden channel."""
    x0, x1, y0, y1 = extent(shape('15c'))
    w, d, H, T = (x1 - x0) / 2, (y1 - y0) / 2, 5.2, top('15c')
    pit, ring, low = 3.76 / 2, 2.30, -1.62                          # tank 4 gaz 15 tasu square, 1 1/2 gaz deep
    with b.unit('Garden | rain pavilion') as k:
        m = k.w
        for s in (-1, 1):                                           # plinth in marble with sunk panels, open in the middle for the chute
            sweep(k, [m, k.iv, m, m, m, k.g, m, m], *sorted((s * 2.24, s * w)), -d, d,
                  [(0, low), (0, low + .28), (-.03, low + .32), (-.05, low + .34), (-.05, -.30), (-.03, -.28), (0, -.24), (0, -.10), (-.3, -.10)])
            k.box(m, s * (pit + .21), -d + .17, low, .42, .36, 1.52)
            for y, r in ((-d + .05, 0), (d - .05, pi)):
                f = len(k.F)
                for i in range(4):
                    k.frame(k.iv, (i - 1.5) * 1.22, -.01, low + .44, 1.08, .78, .04, .05)
                    k.rosette((i - 1.5) * 1.22, -.012, low + .83, .20, -1)
                k.rot(f, s * (2.24 + w) / 2, y, r)
            f = len(k.F)
            for i in range(7):
                k.frame(k.iv, (i - 3) * 1.48, -.01, low + .44, 1.32, .78, .04, .05)
                k.rosette((i - 3) * 1.48, -.012, low + .83, .20, -1)
            k.rot(f, s * (w - .05), 0, s * Q)
            k.box(k.ma, s * (ring + w) / 2, 0, -.10, w - ring, 2 * d, .10)      # floor
            k.box(k.ma, s * (pit + ring) / 2, -(d + ring) / 2, -.10, ring - pit, d - ring, .10)
            k.box(k.ma, s * (1.0 + ring) / 2, (d + ring) / 2, -.10, ring - 1.0, d - ring, .10)
            k.tileborder(s * 4.55, 0, .0, 3.9, 9.9)
            steps(k, k.rd, k.w, s * 4.75, -d, -1.52, 0, 3.0, .36, .216)
            for x in (3.1, 6.4):                                    # cheeks of the stairs
                k.box(k.w, s * x, -d - 1.08, low, .22, 2.16, .62)
                k.lat(k.w, s * x, -d - 2.05, low + .62, [(.12, 0), (.14, .06), (.07, .12), (.15, .28), (.10, .40), (0, .52)], 10)
        k.box(m, 0, -(d - .36 + 2.24) / 2, low, 4.48, d - .36 - 2.24, 1.52)      # under the front channel
        k.box(m, 0, (d + 2.24) / 2, low, 4.48, d - 2.24, 1.52)
        for s in (-1, 1):                                           # bed of the film of water round the tank
            k.box(m, s * (pit + .18), 0, -.14, .36, 4.48, .04)
            k.box(m, 0, s * (pit + .18), -.14, 3.76, .36, .04)
        k.box(k.ma, 0, 0, low, 4.5, 4.5, .20)
        k.box(m, 0, -d + .18, -.14, 3.76, .36, .10)
        roof(k, MARBLE_ST, -w + .15, w - .15, -d + .15, d - .15, H, T, bays=(3, 3))
        k.box(m, 0, d - .42, 0, 4.7, .20, H - .5)                    # screen behind the water slope
        for s in (-1, 1):
            k.frame(k.g, s * 1.75, d - .54, .5, .9, 2.4, .03, .04)
            k.box(k.fl, s * 1.75, d - .53, .56, .78, .02, 2.28, True)
        k.frame(k.g, 0, d - .54, 2.2, 2.2, 1.5, .04, .05)
        k.box(k.fl, 0, d - .53, 2.25, 2.08, .02, 1.40, True)
    for code, turn in (('15c', 0), ('15d', pi)):
        (cx, cy), z = mid(shape(code)), floor(code)
        at = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(turn, 4, 'Z')
        tag = 'Hayat Bakhsh/' + ('North pavilion' if code == '15c' else 'South pavilion')
        b.add(b.mesh('Garden | rain pavilion'), at, tag, code, 'A')
        hall = Hall(b, 'marble', 3.15, H, .175, at, tag, code, 'B')
        xs, ys = (-w + .42, -2.62, 2.62, w - .42), (-d + .42, -2.62, 2.62, d - .42)
        for y in ys:
            hall.line([(x, y) for x in xs])
        for x in xs:
            hall.line([(x, y) for y in ys], posts=False)
        for x in (-w + 1.6, w - 1.6):
            for y in (-d + 1.6, d - 1.6):
                b.add(b.mesh(chattri(b, 'marble')), at @ Matrix.Translation((x, y, T - .62)), tag, code, 'B')
        for r, dist in ((0, d), (0, -pit), (Q, -pit), (pi, -pit), (-Q, -pit)):      # the chute, and the four falls into the tank
            turned = at @ Matrix.Rotation(r, 4, 'Z')
            if dist > 0:
                place = Matrix.Translation((0, -d, -1.61)) @ Matrix.Diagonal((1, 1, 1.24, 1))       # down to the water of the channel
            else:
                place = Matrix.Translation((0, pit, -1.02)) @ Matrix.Diagonal((1, 1, .74, 1))
            b.add(b.mesh('Garden | candle niches'), turned @ place, tag, code, 'B')
            b.add(b.mesh('Garden | falling water'), turned @ place, tag, code, 'B')
        b.add(b.mesh('Garden | water slope'), at @ Matrix.Translation((0, d - 1.55, .05)) @ Matrix.Diagonal((.74, 1.0, 1.45, 1)), tag, code, 'D')
        for s in (-1, 1):                                           # pierced marble screens at the back
            for i in (-1, 1):
                b.add(b.mesh('Trellis | pierced octagons'), at @ Matrix.Translation((s * 4.72 + i * .95, d - .42, .55)) @ Matrix.Diagonal((1.20, 1, 1.02, 1)), tag, code, 'D')

        def film(name, u0, u1, v0, v1, h):
            c, s = cos(turn), sin(turn)
            b.water(f'Garden {code} {name}', [(cx + c * u - s * v, cy + s * u + c * v) for u, v in rect(u0, u1, v0, v1)], z + h, tag, code, 'B')
        film('tank', -pit - .02, pit + .02, -pit - .02, pit + .02, -1.05)
        film('front film', -pit, pit, -d + .05, -ring, -.035)
        film('back film', -1., 1., ring, d - 1.5, -.035)
        film('film west', -ring, -pit, -ring, ring, -.035)
        film('film east', pit, ring, -ring, ring, -.035)
        film('film south', -pit, pit, -ring, -pit, -.035)
        film('film north', -pit, pit, pit, ring, -.035)
        for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)):
            b.add(b.mesh('Garden | fountain jet'), at @ Matrix.Translation((u * .95, v * .95, -1.05)) @ Matrix.Scale(1.15 if u else 1.6, 4), tag, code, 'B')


def great_tank(b):
    """112 petals with a small fountain on each round the edge, 49 jets inside, 30 in each channel (Waris)."""
    col, L = 'Hayat Bakhsh/Great tank', (2 * TX + 2 * TY) / 56
    for half, other, r in ((TX, TY, 0), (TX, TY, pi), (TY, TX, Q), (TY, TX, -Q)):
        step = 2 * half / 28
        for i in range(28):
            u = (i + .5) * step - half
            mouth = abs(u) < CW / 2 + .5                            # where a channel enters, the lip lies lower and the water runs over it
            at = Matrix.Translation((CX, CY, WALK + (-.10 if mouth else .08))) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Translation((u, -other, 0)) @ Matrix.Diagonal((step / L, 1, 1, 1))
            b.add(b.mesh('Garden | tank petal'), at, col, '15a', 'B')
    for i in range(7):
        for j in range(7):
            b.put('Garden | fountain jet', CX + (i - 3) * TX / 3.7, CY + (j - 3) * TY / 3.7, FALL, i + j, 1.9 if i == j == 3 else 1.45, col, '15a', 'B')
    for ax, ay, p, q in ((1, 0, CX + TX, HX1), (-1, 0, CX - TX, HX0), (0, 1, CY + TY, CYB), (0, -1, CY - TY, CYA)):
        for i in range(30):
            t = p + (q - p) * (i + .7) / 30.4
            if abs(t - (CX if ax else CY) - (SIDE if ax + ay > 0 else -SIDE)) < 2 * G + .3:
                continue                                            # here the bridge crosses
            b.put('Garden | fountain jet', t if ax else CX, t if ay else CY, WALK - .06, i, 1.05, 'Hayat Bakhsh/Channels', '15b', 'B')
        for s in (-1, 1):                                           # stars let into the walks
            for i in range(6):
                t = p + (q - p) * (i + 1.1) / 7.
                x, y = (t, CY + s * (CW + WW) / 4) if ax else (CX + s * (CW + WW) / 4, t)
                if not ax and abs(t - CY) > SIDE + 30:
                    continue
                b.put('Garden | walk star', x, y, WALK, 0, 1., 'Supposition/Gardens/Inlay in the walks', '15b', 'D')
        d = SIDE if ax + ay > 0 else -SIDE
        b.put('Garden | channel bridge', CX + d if ax else CX, CY if ax else CY + d, WALK, Q if ax else 0, 1., 'Hayat Bakhsh/Channels', '15b', 'D')
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.put('Garden | fountain jet', CX + sx * SIDE, CY + sy * SIDE, WALK - .06, 0, 1.3, 'Hayat Bakhsh/Channels', '15', 'D')


# ================================================================ river terrace

def moti_mahal(b):
    """The red pavilion later called Moti Mahal: red stone under white polished plaster, painted and gilt. Two porches of five arches, 30 x 7 gaz,
    a room 15 x 8 between them with two end rooms, four roof kiosks, and the one-stone marble tank 4 x 4 x 1 1/2 gaz (Waris).
    The stream passes under its floor; a fall with candle niches comes down in front and again at the edge of the terrace."""
    (cx, cy), z = mid(shape('16a')), floor('16a')
    x0, x1, y0, y1 = extent(shape('16a'))
    w, d, H, T, low = (y1 - y0) / 2, (x1 - x0) / 2, 4.9, top('16a'), RZ - z - .05
    at = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(-Q, 4, 'Z')
    under, bay, wy = SX - cx, (2 * w - .7) / 5, 4 * G + .3
    with b.unit('Garden | Moti Mahal') as k:
        m = k.pearl
        k.box(k.ma, 0, 0, -.22, 2 * w - .1, 2 * d - .1, .22)          # podium
        for s in (-1, 1):
            for a, c in (((-w, -1.88), (1.88, w)) if s < 0 else ((-w, w),)):
                k.box(k.b, (a + c) / 2, s * (d - .25), low, c - a, .5, -low - .05)
                n = round((c - a) / 2.2)
                for i in range(n):
                    X = a + (c - a) * (i + .5) / n
                    if s > 0 or abs(X) > 6.6:
                        k.frame(k.w, X, s * (d + .01), low + .24, (c - a) / n - .22, .76, .05, .05)
                        k.rosette(X, s * (d + .012), low + .62, .24, s)
            for a, c in ((-d, under - 1.65), (under + 1.65, d)):     # ends, with the mouth of the stream between
                k.box(k.b, s * (w - .25), (a + c) / 2, low, .5, c - a, -low - .05)
                n = max(1, round((c - a) / 2.2))
                f = len(k.F)
                for i in range(n):
                    X = (a + c) / 2 + ((i + .5) / n - .5) * (c - a)
                    k.frame(k.w, X * s, -.01, low + .24, (c - a) / n - .22, .76, .05, .05)
                    k.rosette(X * s, -.012, low + .62, .24, -1)
                k.rot(f, s * w, 0, s * Q)
            k.arch(k.b, s * (w - .25), under, low, 3.3, .42, .56, 1.2, .5, 9, k.w, True)
        sweep(k, [k.w, k.w, k.g, k.w], -w, w, -d, d, [(0, -.20), (.07, -.15), (.07, -.05), (.03, 0), (-.4, .004)])
        for s in (-1, 1):
            steps(k, k.rd, k.w, s * 4.35, -d, RZ - z, 0, 3.0, .26, .2)
            for i in range(5):                                      # walls behind the porches; the three middle doors lead to the room
                X = (i - 2) * bay
                for u in (-1, 1):
                    f, wide = len(k.F), .84
                    for base, h, paint in ((.25, .95, k.sc), (1.45, 1.75, k.sc)):
                        k.box(paint, 0, -.02, base, wide, .03, h, True)
                        k.frame(k.g, 0, -.035, base - .03, wide + .06, h + .06, .03, .03)
                    k.rot(f, X + u * (bay / 2 - wide / 2 - .16), s * (wy + .22), 0 if s < 0 else pi)
            k.box(k.sc, 0, s * (wy + .26), H - .62, 2 * w - 1., .02, .42, True)
            k.box(k.g, 0, s * (wy + .27), H - .66, 2 * w - 1., .02, .04)
            k.box(m, s * (w - .3), 0, 0, .3, 1.7, .85)
            k.tileborder(0, s * (d - 2.6), .004, 2 * w - 1.6, 4.0)
        # the tank cut from one block of Makrana marble, on four short feet
        q = 2 * G
        for u in (-1, 1):
            for v in (-1, 1):
                k.lat(k.w, u * (q - .3), v * (q - .3), 0, [(.20, 0), (.22, .05), (.14, .12), (.20, .22)], 10)
        sweep(k, [k.w, k.w, k.la, k.w, k.w, k.g, k.w, k.w, k.w], -q, q, -q, q, [(-.5, .20), (-.05, .20), (0, .28), (0, .36), (0, .92), (0, .98), (.06, 1.04), (.06, 1.22), (-.24, 1.22), (-.24, .5)])
        for r in range(4):
            f = len(k.F)
            for i in range(4):
                k.frame(k.iv, (i - 1.5) * .78, -.01, .42, .66, .44, .03, .04)
                k.bouquet((i - 1.5) * .78, -.02, .44, .42, i % 3)
            k.rot(f, 0, 0, r * Q)
            for j in range(f, len(k.F)):
                k.F[j] = tuple((x + q * sin(r * Q), y - q * cos(r * Q), c) for x, y, c in k.F[j])
        k.box(k.w, 0, 0, .40, 2 * q - .4, 2 * q - .4, .1)
        k.box(k.w, 0, -(wy + d) / 2 - .2, .0, 2.5, d - wy + 1.9, .035)   # shallow rill from the tank to the fall
        for s in (-1, 1):
            k.box(k.w, s * 1.32, -(wy + d) / 2 - .2, 0, .16, d - wy + 1.9, .10)
        roof(k, WHITE_ST, -w + .1, w - .1, -d + .1, d - .1, H, T, bays=(5, 3))
    col = 'River terrace/Moti Mahal'
    b.add(b.mesh('Garden | Moti Mahal'), at, col, '16a', 'B')
    hall = Hall(b, 'white', 3.0, H, .19, at, col, '16a', 'B')
    for s in (-1, 1):
        xs = [(i - 2.5) * bay for i in range(6)]
        hall.line([(x, s * (d - .38)) for x in xs])
        for x in (xs[0], xs[-1]):
            hall.arch(x, s * (d - .38 + wy + .25) / 2, d - .38 - wy - .25 - hall.d / 2, True)
        for i in range(5):
            hall.door((i - 2) * bay, s * wy, bay)
        hall.door(s * 6.6, 0, 2 * wy, True)
        hall.door(s * (w - .3), 0, 2 * wy + .5, True)
    for x in (-w + 1.85, w - 1.85):
        for y in (-d + 1.85, d - 1.85):
            b.add(b.mesh(chattri(b, 'white')), at @ Matrix.Translation((x, y, T - .55)) @ Matrix.Scale(1.25, 4), col, '16a', 'B')
    b.water('Garden Moti rill', rect(x0 + .3, x0 + d - wy + 1.9, cy - 1.24, cy + 1.24), z + .075, col, '16a', 'D')
    b.water('Garden Moti tank', box(cx, cy, 2 * q - .48, 2 * q - .48), z + 1.10, col, '16a', 'B')
    b.put('Garden | fountain jet', cx, cy, z + 1.10, 0, 1.1, col, '16a', 'B')
    for name in ('Garden | candle niches', 'Garden | falling water'):
        b.add(b.mesh(name), Matrix.Translation((x0, cy, RZ - .02)) @ Matrix.Rotation(-Q, 4, 'Z') @ Matrix.Diagonal((1, 1, (z - RZ + .02) / 1.2 * (.84 if 'candle' in name else .99), 1)), col, '16a', 'D')


def burj_body(b, name, st, c, chute):
    """Hall of five arches, 15 x 6 gaz, with a room on each side and service rooms behind. A bent Bengal roof rises over the middle.
    c = where the stream passes, from the middle of the plan. The twin has an open passage in place of the marble slope."""
    m, trim, inlay, paint = st
    x0, x1, y0, y1 = extent(shape('16c'))
    w, d, H = (x1 - x0) / 2, (y1 - y0) / 2, 4.2
    back = -d + .32 + 6 * G + .25                                   # front of the wall behind the hall
    hw = 7.5 * G + .1
    with b.unit(name) as k:
        for s in (-1, 1):
            o = s * w                                               # outer wall, part wall, front of the side room
            k.box(m, o - s * .3, 0, 0, .6, 2 * d, H)
            i = c + s * hw
            a, e = sorted((i, o - s * .55))
            k.box(m, (a + e) / 2, -d + .3, 0, 1.7, .3, .75)
            for y, r in ((-d + .06, 0),):
                for u in (-1, 1):
                    f = len(k.F)
                    k.box(paint if m != k.w else k.fl, 0, -.02, .3, .62, .03, 1.9, True)
                    k.frame(trim, 0, -.03, .26, .70, 1.98, .03, .04)
                    k.rot(f, (a + e) / 2 + u * 1.42, y, r)
            f = len(k.F)                                            # outer sides: blind niches
            for j in range(4):
                Y = (j - 1.5) * 2.55
                k.arch(m, Y, -.05, .3, 1.7, 1.7, .95, 3.5, .12, 9, trim)
                k.frame(trim, Y, -.06, .22, 2.25, 3.55, .045, .06)
            k.rot(f, s * w, 0, s * Q)
            # wall behind the hall
            a, e = sorted((c + s * 1.75, i))
            k.box(k.wood, (a + e) / 2, back + .32, .02, 1.3, .07, 2.6)
            for u in (-1, 1):
                for v in range(4):
                    k.frame(k.cu, (a + e) / 2 + u * .33, back + .275, .15 + v * .5, .5, .4, .035, .03)
                f = len(k.F)                                        # two rows of little niches beside each door
                k.box(paint if m != k.w else k.fl, 0, -.02, .3, .8, .03, 1.0, True)
                k.frame(trim, 0, -.03, .26, .86, 1.08, .03, .04)
                for v in range(3):
                    k.arch(m, 0, -.02, 1.6 + v * .55, .30, .2, .14, .46, .07, 5, trim)
                    k.box(k.iv, 0, .0, 1.6 + v * .55, .30, .02, .40)
                k.rot(f, (a + e) / 2 + u * 1.36, back, 0)
            k.box(m, c + s * 1.75, (back + d) / 2, 0, .3, d - back, H)
            k.box(m, (c + s * 1.75 + o) / 2, d - .25, 0, abs(o - c - s * 1.75), .5, H)
            f = len(k.F)
            for j in range(3):
                X = (j - 1) * 2.7
                k.arch(m, X, -.05, .3, 1.7, 1.7, .95, 3.5, .12, 9, trim)
                k.frame(trim, X, -.06, .22, 2.25, 3.55, .045, .06)
            k.rot(f, (c + s * 1.75 + o) / 2, d, pi)
        k.arch(m, c, back + .2, 0, 3.4, 1.95, 1.45, H, .42, 9, trim, False, True)
        if chute:
            k.box(m, c, back + 2.35, 0, 3.4, .3, H)                  # end wall of the recess, painted, and the ledge under the slope
            k.box(m, c, back + 1.45, 0, 3.4, 1.7, 1.02)
            k.box(k.fl, c, back + 2.18, 2.15, 2.6, .03, 1.7, True)
            k.frame(k.g, c, back + 2.17, 2.1, 2.7, 1.8, .05, .05)
            k.box(m, c, d - .25, 0, 3.4, .5, H)
            ripple = [(c + (1.62 + .16 * abs(sin(4.5 * a))) * sin(a - Q), back + .75 - (1.15 + .16 * abs(sin(4.5 * a))) * abs(cos(a - Q)) ** .7) for a in (i * pi / 54 for i in range(55))]
            for (x, y), (X, Y) in zip(ripple, ripple[1:]):          # scalloped basin
                k.face(m, (x, y, -.4), (X, Y, -.4), (X, Y, .32), (x, y, .32))
                u, v, U, V = c + (x - c) * .90, back + .75 + (y - back - .75) * .88, c + (X - c) * .90, back + .75 + (Y - back - .75) * .88
                k.face(k.iv, (x, y, .32), (X, Y, .32), (U, V, .32), (u, v, .32))
                k.face(m, (u, v, .32), (U, V, .32), (U, V, .05), (u, v, .05))
                k.face(k.water, (u, v, .22), (U, V, .22), (c, back + .75, .22))
        else:
            k.arch(m, c, d - .25, 0, 3.4, 1.95, 1.45, H, .5, 9, trim, False, True)
        b0, b1 = c - 4.6, c + 4.6                                    # the bent roof covers the three middle bays
        k.box(m, 0, 0, H, 2 * w - .1, 2 * d - .1, .28)
        for X, wide in ((c, 2 * hw - .4), (c + (w - hw) / 2 + hw - .2, w - hw - 1.), (c - (w - hw) / 2 - hw + .2, w - hw - 1.)):
            k.box(paint, X, (back - d) / 2 + .1, H - .03, wide, back + d - .9, .03, True)
        top_flat = 5.55
        for a, e in ((-w + .05, b0 + .25), (b1 - .25, w - .05)):
            eave(k, m, trim, a, e, -d + .05, d - .05, H + .40, 1.0)
            parapet(k, m, trim, inlay, a, e, -d + .05, d - .05, H + .54, top_flat - H - .54)
        k.box(m, c, (back + .4 + d) / 2, H + .2, 2 * 4.4, d - back - .4, top_flat - H - .2)
        T = top('16c') - .13
        under = bangla(k, m, trim, b0 - .5, b1 + .5, -d - 1.05, back + 1.1, 5.35, T - 5.35, .62)
        for y in (-d + .05, back + .1):                             # the wall under its curve
            n = 30
            for i in range(n):
                X, X1 = b0 + (b1 - b0) * i / n, b0 + (b1 - b0) * (i + 1) / n
                k.face(m, (X, y, H + .2), (X1, y, H + .2), (X1, y, under(X1, y) + .02), (X, y, under(X, y) + .02))
                if y < 0:
                    k.rod(trim, (X, y - .03, under(X, y) - .16), (X1, y - .03, under(X1, y) - .16), .03, n=5)
                    if i % 3 == 1:
                        bracket(k, m, X, y, under(X, y) - .12, 0, .8, .6)
        for X in (b0, b1):
            n = 10
            for i in range(n):
                Y, Y1 = -d + .05 + (back + d) * i / n, -d + .05 + (back + d) * (i + 1) / n
                k.face(m, (X, Y, H + .2), (X, Y1, H + .2), (X, Y1, under(X, Y1) + .02), (X, Y, under(X, Y) + .02))
        k.rosette(c, -d + .02, H + .72, .30, -1)
        for s in (-1, 1):
            k.rosette(c + s * 1.5, -d + .02, H + .62, .20, -1)
    return hw, back


def burj_pavilions(b):
    x0, x1, y0, y1 = extent(shape('16c'))
    d = (y1 - y0) / 2
    for code, stone, st, turn, chute in (('16c', 'marble', MARBLE_ST, 0, True), ('16b', 'white', (K.pearl, K.g, K.ruby, K.sc), pi, False)):
        (cx, cy), z = mid(shape(code)), floor(code)
        c = (SX - cx) * (1 if turn == 0 else -1)
        name = 'Garden | Shah Burj pavilion' + ('' if chute else ' twin')
        hw, back = burj_body(b, name, st, c, chute)
        at, col, sure = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(turn, 4, 'Z'), 'River terrace/' + ('Shah Burj pavilion' if chute else 'Twin of the Shah Burj pavilion'), PART[code]['cert']
        b.add(b.mesh(name), at, col, code, sure)
        hall = Hall(b, stone, 2.6, 4.2, .15, at, col, code, sure)
        hall.line([(c + u, -d + .32) for u in (-hw, -2.12 - (hw - 2.12) / 2, -2.12, 2.12, 2.12 + (hw - 2.12) / 2, hw)])
        for s in (-1, 1):
            hall.door(c + s * hw, (-d + .55 + back) / 2, back + d - .5, True)
            hall.door((c + s * hw + s * ((x1 - x0) / 2 - .55)) / 2, -d + .3, abs(s * ((x1 - x0) / 2 - .55) - c - s * hw))
            hall.door(c + s * (1.75 + hw) / 2, back + .2, hw - 1.75)
        if chute:
            b.add(b.mesh('Garden | water slope'), at @ Matrix.Translation((c, back + .85, 1.02)) @ Matrix.Diagonal((1, 1, .68, 1)), col, code, 'A')
            for i in (-1, 0, 1):
                b.add(b.mesh('Garden | fountain jet'), at @ Matrix.Translation((c + i * .9, back - .05, .22)) @ Matrix.Scale(.8, 4), col, code, 'B')


def terrace(b):
    """Red niches along the retaining wall, stairs, the fall under the Moti Mahal, and the 24 silver fountains of the stream."""
    H = RZ - WALK
    with b.unit('Garden | terrace niches') as k:
        W = 5 * G
        k.box(k.b, 0, .06, -.4, W, .12, .4 + H - .14)
        for i in range(3):
            x = (i - 1) * W / 3
            k.arch(k.b, x, -.03, .14, W / 3 - .34, .36, .34, H - .30, .08, 7, k.w)
            k.box(k.a, x, .0, .14, W / 3 - .34, .012, .80)
            for s in (-1, 1):
                k.box(k.b, x + s * (W / 6 - .085), -.03, .0, .172, .08, H - .16)
            k.box(k.b, x, -.03, 0, W / 3, .08, .14)
        run(k, [k.b, k.w, k.w, k.w], -W / 2, W / 2, [(-.07, H - .16), (-.13, H - .11), (-.13, H - .02), (-.10, H + .006), (.3, H + .006)])
    x, col = RX0, 'River terrace/Retaining wall'
    stair = [CY + s * SIDE for s in (-1, 1)]
    free = [(HY0, stair[0] - 2.6), (stair[0] + 2.6, CY - 8.2), (CY + 8.2, stair[1] - 2.6), (stair[1] + 2.6, HY1)]
    for y0, y1 in free + [(-114.3, -47.6)]:
        n = round((y1 - y0) / (5 * G))
        for i in range(n):
            b.add(b.mesh('Garden | terrace niches'), Matrix.Translation((x, y0 + (y1 - y0) * (i + .5) / n, WALK)) @ Matrix.Rotation(-Q, 4, 'Z') @ Matrix.Diagonal(((y1 - y0) / n / (5 * G), 1, 1, 1)), col, '16' if y0 > 0 else '22b', 'C')
    with b.unit('Garden | terrace stairs') as k:
        steps(k, k.rd, k.w, 0, 0, 0, H, 5.0, .36, .2)
        for s in (-1, 1):
            k.box(k.b, s * 2.62, -.9, -.1, .28, 1.9, H * .62)
            k.box(k.w, s * 2.62, -.9, H * .62 - .1, .34, 1.96, .07)
            k.box(k.b, s * 2.62, .06, -.1, .4, .3, H + .1)
    for y in (*stair, CY - 5.55, CY + 5.55):
        b.put('Garden | terrace stairs', x, y, WALK, -Q, 1., col, '16', 'C')
    for name in ('Garden | candle niches', 'Garden | falling water'):
        b.add(b.mesh(name), Matrix.Translation((x - .36, CY, WALK - .06)) @ Matrix.Rotation(-Q, 4, 'Z') @ Matrix.Diagonal((1, 1, (H + .04) / 1.2, 1)), 'River terrace/Moti Mahal', '16', 'D')
    x0 = extent(shape('16a'))[0]
    b.water('Garden terrace fall', rect(x - .36, x0 - .1, CY - 1.88, CY + 1.88), RZ + .02, 'River terrace/Moti Mahal', '16', 'D')
    lo, hi = extent(shape('16a'))[2:]
    ys = [lo - (lo - 147) * (i + .5) / 11.5 for i in range(11)] + [hi + (306.4 - hi) * (i + .5) / 13 for i in range(13)]
    for i, y in enumerate(ys):
        b.put('Garden | fountain jet', SX, y, floor('22b'), i, .95, 'River terrace/Stream of Paradise', '22b', 'B')
    with b.unit('Garden | stream bridge') as k:                     # one slab of marble with low rails, between the Rang Mahal and the Khas Mahal
        W, D = 2 * SW + 1.2, 3 * G
        k.box(k.w, 0, 0, .05, W, D, .16)
        for s in (-1, 1):
            k.box(k.w, s * (W / 2 - .12), 0, -.05, .22, D - .08, .12)   # a stone under each end
            k.box(k.w, 0, s * (D / 2 - .07), .21, W, .14, .10)
            k.box(k.iv, 0, s * (D / 2 - .07), .62, W + .1, .18, .08)
            for i in range(9):
                k.lat(k.w, (i - 4) * W / 9, s * (D / 2 - .07), .31, [(.05, 0), (.06, .04), (.035, .09), (.05, .17), (.035, .25), (.055, .31)], 8)
    for y in (mid(rect(0, 1, 23.8, 41.3))[1], 176., 275.):
        b.put('Garden | stream bridge', SX, y, RZ, 0, 1., 'River terrace/Stream of Paradise', '22b', 'C')


# ================================================================ Rang Mahal garden

def rang_arcades(b):
    """Arcades 7 gaz deep north and south of the garden. Along the top a railing of red stone with small gilt domes: 44 a bay, 2,024 in all."""
    x0, x1, y0, y1 = extent(shape('7d'))
    D, T, z = y1 - y0, top('7d'), floor('7d')
    n, end = 23, extent(shape('8'))[0]                              # the north range ends where the Khas Mahal begins
    L = (x1 - x0) / n
    fy, H, F = -D / 2 + .42, 3.95, .42
    with b.unit('Garden | gilt arcade bay') as k:
        k.box(k.b, 0, .06, -.3, L, D - .12, F + .24)
        run(k, [k.b, k.w, k.w, k.w], -L / 2, L / 2, [(-D / 2 + .06, F - .12), (-D / 2, F - .08), (-D / 2, F - .01), (-D / 2 + .03, F), (-D / 2 + .5, F)])
        k.box(k.rd, 0, .2, F - .07, L, D - .5, .07)
        for i in range(4):
            k.frame(k.a, (i - 1.5) * L / 4, -D / 2 + .05, -.02, L / 4 - .12, F - .14, .03, .03)
        clear = L - .98
        for s in (-1, 1):                                           # half of the twin pillars at each side; the next bay brings the rest
            f = len(k.F)
            column(k, k.pearl, k.g, 2.45, .105, None, .31)
            k.rot(f, s * (L / 2 - .23), fy, 0, F)
            k.box(k.pearl, s * (L / 2 - .235), fy, F + 2.45, .47, .36, H - 2.45 - F)
            k.rosette(s * (L / 2 - .04), fy - .19, F + 3.0, .16, -1)
        f = len(k.F)
        k.carved(k.pearl, clear, .34, 0, 1.12, H - F - 2.45, False, 9)
        k.rot(f, 0, fy, 0, F + 2.45)
        by = D / 2 - .30                                            # back wall: a painted niche, two tiers of small niches, a high band
        k.box(k.pearl, 0, by, F, L, .5, H - F)
        k.arch(k.pearl, 0, by - .30, F, 2.1, 1.5, 1.0, 2.95, .12, 9, k.g)
        k.box(k.sc, 0, by - .255, F + .5, 2.0, .012, 1.95, True)
        k.box(k.b, 0, by - .27, F, 2.1, .06, .42)
        for s in (-1, 1):
            k.box(k.pearl, s * (1.05 + (L / 2 - 1.05) / 2), by - .30, F, L / 2 - 1.05, .12, 2.95)
            for v in range(3):
                k.arch(k.pearl, s * 1.52, by - .39, F + .55 + v * .74, .36, .28, .18, .60, .06, 5, k.g)
                k.box(k.c, s * 1.52, by - .37, F + .55 + v * .74, .36, .01, .42)
            k.box(k.b, s * (1.05 + (L / 2 - 1.05) / 2), by - .37, F, L / 2 - 1.05, .03, .42)
        k.box(k.sc, 0, by - .27, H - .46, L, .02, .30, True)
        k.box(k.g, 0, by - .28, H - .50, L, .03, .03)
        k.box(k.pearl, 0, 0, H, L, D - .1, .22)
        for i in range(4):
            k.box(k.c, (i - 1.5) * L / 4, .1, H - .12, .12, D - .9, .12)
        yb = -D / 2 + .22
        run(k, [k.b, k.b, k.w, k.b, k.b, k.b], -L / 2, L / 2, [(yb, H + .22), (yb - .55, H + .06), (yb - .95, H - .18), (yb - .98, H - .10), (yb - .55, H + .20), (yb, H + .36)])
        for i in range(5):
            bracket(k, k.b, (i - 2) * L / 5, yb, H + .18, 0, .72, .60)
        k.box(k.b, 0, .1, H + .22, L, D - .5, .20)
        zr = H + .42
        for y in (-D / 2 + .34, D / 2 - .24):                       # the railing
            k.box(k.b, 0, y, zr - .1, L, .22, .20)
            k.box(k.b, 0, y, T - .30, L, .20, .10)
            for i in range(4):
                X = (i - 1.5) * L / 4 - L / 8
                k.box(k.b, X, y, zr, .14, .16, T - .30 - zr)
                for s in (-1, 1):
                    k.rod(k.b, (X + .07, y, zr + .22 + s * .20), (X + L / 4 - .07, y, zr + .22 - s * .20), .032, n=4)
                k.lat(k.b, X + L / 8, y - .02, zr + .10, [(.09, 0), (.09, .24)], 8)
            for i in range(22):
                k.lat(k.g, (i - 10.5) * L / 22, y, T - .20, [(.050, 0), (.074, .045), (.066, .10), (.028, .145), (.0, .20)], 7)
    with b.unit('Garden | gilt arcade end') as k:
        k.box(k.b, 0, 0, -.3, .5, D, T - .02 + .1)
        for s in (-1, 1):
            f = len(k.F)
            for i in range(2):
                k.frame(k.w, (i - .5) * 2.6, -.02, .7, 2.2, 2.9, .06, .06)
                k.arch(k.b, (i - .5) * 2.6, -.03, .85, 1.5, 1.4, .8, 2.6, .08, 9, k.w)
            k.rot(f, s * .25, 0, s * Q)
        k.lat(k.w, 0, -D / 2 + .3, T - .22, [(.2, 0), (.24, .06), (.12, .12), (.22, .3), (.12, .45), (0, .62)], 10)
    for code, r, cy, X1 in (('7c', 0, 1, end), ('7d', pi, -1, x1)):
        a0, a1, b0, b1 = extent(shape(code))
        step = (X1 - x0 - .5) / n
        for i in range(n):
            b.add(b.mesh('Garden | gilt arcade bay'), Matrix.Translation((x0 + .5 + (i + .5) * step, (b0 + b1) / 2, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((step / L, 1, 1, 1)), 'Rang Mahal garden/Arcades', code, 'B')
        b.put('Garden | gilt arcade end', x0 + .25, (b0 + b1) / 2, z, r, 1., 'Rang Mahal garden/Arcades', code, 'B')


def rang_water(b):
    x0, x1, y0, y1 = extent(shape('7a'))
    z, (cx, cy), col = floor('7a'), mid(shape('7b')), 'Rang Mahal garden/Water'
    hx, hy = [(q - p) / 2 for p, q in zip(extent(shape('7b'))[::2], extent(shape('7b'))[1::2])]
    for i in range(5):
        for j in range(5):
            b.put('Garden | fountain jet', cx + (i - 2) * hx * .4, cy + (j - 2) * hy * .4, z - .1, i, 1.5 if i == j == 2 else 1.25, col, '7b', 'B')
    for p, q in ((x0 + 2.1, cx - hx - 1), (cx + hx + 1.4, x1 - 5)):
        for x in (p + (q - p) * i / 24 for i in range(25)):
            if min(abs(x - 387), abs(x - 446)) < 1.4:               # under the slabs
                continue
            b.put('Garden | fountain jet', x, cy, z - .06, x, .85, col, '7a', 'B')
    lip = floor('7') - .06                                          # the water leaves the palace just under its floor
    for name in ('Garden | candle niches', 'Garden | falling water'):
        b.add(b.mesh(name), Matrix.Translation((x1 - .36, cy, z - .12)) @ Matrix.Rotation(-Q, 4, 'Z') @ Matrix.Diagonal((3.0 / 3.76, 1, (lip - z + .12) / 1.2, 1)), col, '7b', 'A')
    b.water('Garden Rang lip', rect(x1 - .36, x1, cy - 1.45, cy + 1.45), lip + .02, col, '7b', 'D')
    with b.unit('Garden | slender kiosk') as k:                     # seen by the palace corners on views of the 1850s; four thin pillars, bent pyramid roof
        s, H = .95, 3.2
        sweep(k, [k.b, k.w, k.b, k.b], -s, s, -s, s, [(.35, -.2), (.35, .30), (.28, .36), (.28, .42), (-s, .42)])
        for x in (-s, s):
            for y in (-s, s):
                k.lat(k.w, x, y, .42, [(.16, 0), (.16, .10), (.11, .16), (.14, .34), (.085, .52), (.065, 2.0), (.10, 2.1), (.13, 2.25), (.13, 2.32)], 8)
                k.box(k.b, x, y, 2.70, .24, .24, H - 2.70)
        for side in (0, 1):
            for t in (-s, s):
                k.arch(k.b, *((0, t) if not side else (t, 0)), 2.55, 2 * s - .2, .0, .48, H - 2.55, .18, 7, k.w, bool(side))
        sweep(k, [k.b, k.b, k.w, k.b, k.b, k.w, k.b], -s, s, -s, s, [(.09, H), (.35, H - .05), (.62, H - .25), (.64, H - .17), (.30, H + .10), (.10, H + .16), (.10, H + .24), (.04, H + .30)])
        prev = None
        for t in (i / 10 for i in range(11)):
            q, c = (s + .06) * (1 - t) ** 1.25 + .05, H + .28 + 1.25 * t ** .8
            ring = [(-q, -q, c), (q, -q, c), (q, q, c), (-q, q, c)]
            for j in range(4 if prev else 0):
                k.face(k.b, prev[j], prev[(j + 1) % 4], ring[(j + 1) % 4], ring[j])
            prev = ring
        k.fin(0, 0, H + 1.5, .9)
    for s in (-1, 1):
        b.put('Garden | slender kiosk', x1 - 3.2, s * 28.4, z, 0, 1., 'Rang Mahal garden/Kiosks', '7a', 'C')


# ================================================================ smaller buildings in red stone

def lal_mahal(b):
    """The red pavilion of the Moonlight garden, 16 x 10 gaz: porches on 16 pillars round one room, and the stream runs through it (Waris)."""
    (cx, cy), z = mid(shape('17b')), floor('17b')
    x0, x1, y0, y1 = extent(shape('17b'))
    w, d, H, T = (x1 - x0) / 2, (y1 - y0) / 2, 4.0, top('17b')
    at, col = Matrix.Translation((cx, cy, z)), 'Moonlight garden/Lal Mahal'
    xs = [(-w + .36) + (2 * w - .72) * i / 5 for i in range(6)]
    ys = (-d + .36, -SW - .55, SW + .55, d - .36)
    with b.unit('Garden | Lal Mahal') as k:
        rx, ry = xs[4], ys[2]
        for s in (-1, 1):
            for i in range(3):                                      # the room: three doors each way along the stream, one wide arch over it
                for u in (-1, 1):
                    f = len(k.F)
                    k.box(k.sc, 0, -.02, 1.35, .42, .03, 1.2, True)
                    k.frame(k.w, 0, -.03, 1.31, .48, 1.28, .03, .04)
                    k.rot(f, (i - 1) * 2 * rx / 3 + u * 1.0, s * (ry + .22), 0 if s < 0 else pi)
            k.arch(k.b, s * rx, 0, 0, 2 * ry - .35, 1.9, 1.35, H, .34, 9, k.w, True, True)
            for u in (-1, 1):
                k.box(k.b, s * rx, u * ry, 0, .5, .5, H)
            f = len(k.F)
            for u in (-1, 1):
                steps(k, k.rd, k.w, u * 3.9, 0, -.6, 0, 2.6, .34, .2)
            k.rot(f, 0, s * d, 0 if s < 0 else pi)
        roof(k, RED_ST, -w + .1, w - .1, -d + .1, d - .1, H, T, bays=(5, 3))
        H2 = bangla(k, k.w, k.b, -2.5, 2.5, -1.7, 1.7, T + .72, .95, .30, .10, 20, 10)      # small bent roof over the light well
        for x in (-2.1, 0, 2.1):
            for y in (-1.35, 1.35):
                k.lat(k.b, x, y, T - .9, [(.14, 0), (.14, .1), (.09, .2), (.08, 1.2), (.13, 1.35), (.13, H2(x, y) - T + .9)], 8)
        k.box(k.b, 0, 0, T - 1.45, 5.0, 3.4, .6)
    b.add(b.mesh('Garden | Lal Mahal'), at, col, '17b', 'B')
    hall = Hall(b, 'red', 2.45, H, .14, at, col, '17b', 'B')
    for y in (ys[0], ys[-1]):
        hall.line([(x, y) for x in xs])
    for x in (xs[0], xs[-1]):
        hall.line([(x, y) for y in ys], posts=False)
        for y in ys[1:3]:
            hall.pillar(x, y)
    for s in (-1, 1):
        for i in (-1, 0, 1):
            hall.door(i * 2 * xs[4] / 3, s * ys[2], 2 * xs[4] / 3)
    for i in (-1, 0, 1):
        b.put('Garden | fountain jet', cx + i * 2.4, cy, floor('17') - .06, 0, 1.2 if i else 1.6, col, '17b', 'D')


def red_hall(b):
    """The red hall over the river in Jahanara's second garden: 20 x 30 m, open porches to garden and river, a cool room at each end."""
    (cx, cy), z = mid(shape('13a')), floor('13a')
    x0, x1, y0, y1 = extent(shape('13a'))
    w, d, H, T = (y1 - y0) / 2, (x1 - x0) / 2, 5.0, top('13a')
    at, col = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(-Q, 4, 'Z'), 'Jahanara gardens/Red hall'
    xs = [-w + .4 + (2 * w - .8) * i / 7 for i in range(8)]
    ys = [-d + .4 + (2 * d - .8) * i / 4 for i in range(5)]
    with b.unit('Garden | red hall') as k:
        for s in (-1, 1):
            for y in (ys[1] / 2, ys[3] / 2):                        # low screens in the outer doors of the end rooms
                k.box(k.b, s * (w - .3), y, 0, .3, 1.8, .8)
            k.tileborder(0, s * (d - 2.7), .004, 2 * w - 1.6, 4.1)
        for s in (-1, 1):
            steps(k, k.rd, k.w, s * 4.3, -d, floor('13') - z, 0, 3.6, .34, .2)
        k.fountain(0, 0, 0, 1.9, k.w, 8)
        roof(k, RED_ST, -w + .1, w - .1, -d + .1, d - .1, H, T, 1.15, bays=(7, 4))
    b.add(b.mesh('Garden | red hall'), at, col, '13a', 'C')
    hall = Hall(b, 'red', 3.05, H, .18, at, col, '13a', 'C')
    for y in (ys[0], ys[4]):
        hall.line([(x, y) for x in xs])
    for y in ys[1:4]:
        hall.line([(x, y) for x in xs[2:6]])
    for s in (-1, 1):                                               # a cool room at each end
        for y in (ys[1], ys[3]):
            hall.door(s * (xs[5] + xs[6]) / 2, y, xs[1] - xs[0])
            hall.door(s * (xs[6] + xs[7]) / 2, y, xs[1] - xs[0])
        for y in (ys[1] / 2, ys[3] / 2):
            hall.door(s * xs[5], y, ys[1] - ys[0], True)
            hall.door(s * (w - .3), y, ys[1] - ys[0], True)
    for x in (xs[0], xs[7]):
        hall.arch(x, (ys[0] + ys[1]) / 2, ys[1] - ys[0] - hall.d, True)
        hall.arch(x, (ys[3] + ys[4]) / 2, ys[1] - ys[0] - hall.d, True)
    for x in (-w + 1.7, w - 1.7):
        for y in (-d + 1.7, d - 1.7):
            b.add(b.mesh(chattri(b, 'red')), at @ Matrix.Translation((x, y, T - .55)) @ Matrix.Scale(1.2, 4), col, '13a', 'D')


def tower_garden_pavilion(b):
    """A small open pavilion at the head of the channel in garden 14. The Jaipur plan marks a building there and no more, so its form is invented."""
    x0, x1, y0, y1 = extent(shape('14'))
    cx, cy, z = (x0 + x1) / 2, y1 - 7.2, floor('14') + .45
    at, col = Matrix.Translation((cx, cy, z)), 'Supposition/Gardens/Pavilion by the south river tower'
    s, H = 4.4 * G, 3.6
    with b.unit('Garden | tower garden pavilion') as k:
        k.box(k.b, 0, 0, H, 2 * s + .4, 2 * s + .4, .3)
        eave(k, k.b, k.w, -s - .2, s + .2, -s - .2, s + .2, H + .42, 1.0)
        bangla(k, k.w, k.b, -s - .1, s + .1, -s - .1, s + .1, H + .95, 1.5, .45, .12, 24, 14)
        k.box(k.b, 0, 0, H + .3, 2 * s + .3, 2 * s + .3, .32)
        for r in range(4):
            f = len(k.F)
            steps(k, k.rd, k.w, 0, -5 * G, -.45, 0, 2.4, .34, .2)
            k.rot(f, 0, 0, r * Q)
        k.star_tile(0, 0, .01, 1.9, k.w, k.b, 8)
    b.add(b.mesh('Garden | tower garden pavilion'), at, col, '14', 'D')
    hall = Hall(b, 'red', 2.45, H, .14, at, col, '14', 'D')
    line = (-s, -s * .36, s * .36, s)
    for y in line[::3]:
        hall.line([(x, y) for x in line])
    for x in line[::3]:
        hall.line([(x, y) for y in line], posts=False)
        for y in line[1:3]:
            hall.pillar(x, y)


# ================================================================ garden walls and gates

WALL_H, BAY = 6 * G, 5 * G


def wall_shapes(b):
    """Red garden walls 6 gaz high. Inside, each bay has a cusped niche: one kind plastered and painted, one with rows of lamp niches."""
    for kind in (0, 1):
        with b.unit(f'Garden | wall bay {kind}') as k:
            H = WALL_H
            k.box(k.b, 0, .52, -.4, BAY, .56, H + .4 - .3)
            for s in (-1, 1):
                k.box(k.b, s * (BAY / 2 - .42), .12, -.4, .84, .28, H + .1)
                k.frame(k.w, s * (BAY / 2 - .42), -.03, .75, .56, H - 1.55, .035, .04)
            k.arch(k.b, 0, .12, .45, BAY - 1.68, 1.75, 1.15, H - .75, .28, 9, k.w)
            k.box(k.b, 0, .10, -.4, BAY, .30, .85)
            run(k, [k.b, k.a, k.b], -BAY / 2, BAY / 2, [(-.10, -.4), (-.10, .34), (-.04, .42), (.0, .45)])
            inner = BAY - 1.68
            if kind == 0:
                k.box(k.pearl, 0, .235, .45, inner, .02, 3.0)
                k.box(k.sc, 0, .22, .85, 1.15, .02, 1.75, True)
                k.frame(k.c, 0, .215, .80, 1.25, 1.85, .05, .03)
            else:
                for r in range(3):
                    for i in range(3):
                        X, Z = (i - 1) * .70, .65 + r * .66
                        k.arch(k.a, X, .21, Z, .42, .28, .20, .56, .08, 5, k.w)
                        k.box(k.iv, X, .245, Z, .42, .01, .50)
                        for s in (-1, 1):
                            k.box(k.a, X + s * .28, .21, Z, .14, .08, .56)
                    k.box(k.a, 0, .20, .59 + r * .66, 2.12, .10, .07)
                k.box(k.a, 0, .21, .59 + 3 * .66, 2.12, .08, .6)
            for y0, s in ((0, -1), (.80, 1)):                       # string course and coping on both faces
                run(k, [k.b, k.w, k.b, k.b], -BAY / 2, BAY / 2, [(y0, H - .62), (y0 + s * .08, H - .56), (y0 + s * .08, H - .48), (y0 + s * .02, H - .44), (y0 + s * .02, H - .30)][::1 if s < 0 else -1])
            for s in (-1, 1):
                k.frame(k.b, s * BAY / 4, .82, .6, BAY / 2 - .4, H - 1.5, .10, .06)
            k.box(k.b, 0, .40, H - .30, BAY, .92, .12)
            for i in range(5):
                k.batt(k.b, (i - 2) * BAY / 5, .40, H - .18, BAY / 5 - .03, .62, .30)
    with b.unit('Garden | garden gate') as k:                       # a gate two gaz deep that rises over the wall
        W, H, D, o = 6 * G, 8 * G, 2 * G, 3 * G
        for s in (-1, 1):
            k.box(k.b, s * (o + W) / 4, D / 2 - .4, -.4, (W - o) / 2, D, H + .4)
            for y, r in ((-.4, 0), (D - .4, pi)):
                f = len(k.F)
                k.frame(k.w, 0, -.02, .55, (W - o) / 2 - .24, 2.3, .05, .06)
                k.arch(k.a, 0, -.03, .75, .62, 1.1, .45, 1.9, .06, 7, k.w)
                k.frame(k.w, 0, -.02, 3.1, (W - o) / 2 - .24, 2.0, .05, .06)
                k.box(k.sc, 0, -.015, 3.3, (W - o) / 2 - .5, .02, 1.6, True)
                k.rot(f, s * (o + W) / 4, y, r)
            k.box(k.wood, s * (o / 2 - .06), D * .55, .02, .09, o / 2 - .1, 2.9)      # open door leaves
            for v in range(5):
                k.box(k.cu, s * (o / 2 - .115), D * .55, .25 + v * .55, .03, o / 2 - .16, .07)
        k.arch(k.b, 0, D / 2 - .4, 0, o, 2.25, 1.45, H, D, 9, k.w, False, True)
        for y in (-.42, D - .38):
            k.frame(k.w, 0, y, 0, o + .5, 4.35, .07, .06)
            for s in (-1, 1):
                k.rosette(s * o * .40, y - .02 if y < 0 else y + .02, 3.75, .19, -1 if y < 0 else 1)
            k.box(k.sc, 0, y, 4.55, o + .2, .03, .62, True)
        k.box(k.rd, 0, D / 2 - .4, -.3, o, D, .32)
        eave(k, k.b, k.w, -W / 2, W / 2, -.4, D - .4, H - .72, .75, .26, .7, .55)
        k.box(k.b, 0, D / 2 - .4, H, W + .1, D + .1, .10)
        for i in range(7):
            for y in (-.3, D - .5):
                k.batt(k.b, (i - 3) * W / 7, y, H + .10, W / 7 - .03, .60, .20)
    with b.unit('Garden | water gate') as k:                        # over the channel between the two gardens: water in the middle, a door for people on each side
        D, H = 2 * G, 8 * G
        for s in (-1, 1):
            k.doorway(k.b, s * (SW + .55 + 1.45), D / 2 - .4, 0, 2.9, H - 1.2, 1.5, 2.2, .95, D, 0, True)
            k.box(k.b, s * (SW + .32), D / 2 - .4, -.8, .55, D + .1, H + .8)
            k.box(k.b, s * (SW + .55 + 2.7), D / 2 - .4, -.4, .5, D + .1, H - .6)
        k.arch(k.b, 0, D / 2 - .4, 0, 2 * SW + .1, 2.1, 1.65, H, D, 9, k.w, False, True)
        for y in (-.42, D - .38):
            k.frame(k.w, 0, y, 0, 2 * SW + .5, 4.6, .07, .06)
            k.box(k.sc, 0, y, 4.85, 2 * SW, .03, .62, True)
        eave(k, k.b, k.w, -SW - .6, SW + .6, -.4, D - .4, H - .62, .75, .26, .7, .55)
        k.box(k.b, 0, D / 2 - .4, H - .05, 2 * SW + 1.3, D + .1, .15)
        for i in range(6):
            k.batt(k.b, (i - 2.5) * .75, D / 2 - .4, H + .10, .70, .66, .30)
        for s in (-1, 1):
            k.box(k.b, s * (SW + 2.), D / 2 - .4, H - 1.2, 3.4, D + .1, .12)
            for i in range(4):
                k.batt(k.b, s * (SW + .9 + i * .78), D / 2 - .4, H - 1.08, .74, .60, .30)


def wall(b, p, q, z, col, part, sure, gates=(), high=1., water=None):
    """A garden wall from p to q. The garden lies to the RIGHT, the wall stands on the left of the line. gates = distances from p."""
    L, r = math.dist(p, q), math.atan2(q[1] - p[1], q[0] - p[0])
    cuts, i = [], 0
    for g in sorted([*gates, *([water] if water else [])]):
        cuts.append((g, (2 * SW + 7.) / 2 if g == water else 3 * G))
    t0 = 0.
    for g, half in [*cuts, (L + 9, 9)]:
        t1 = min(L, g - half)
        n = max(1, round((t1 - t0) / BAY)) if t1 - t0 > .3 else 0
        for j in range(n):
            t = t0 + (t1 - t0) * (j + .5) / n
            at = Matrix.Translation((p[0] + t * cos(r), p[1] + t * sin(r), z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal(((t1 - t0) / n / BAY, 1, high, 1))
            b.add(b.mesh(f'Garden | wall bay {i % 2}'), at, col, part, sure)
            i += 1
        if g < L:
            b.add(b.mesh('Garden | water gate' if g == water else 'Garden | garden gate'), Matrix.Translation((p[0] + g * cos(r), p[1] + g * sin(r), z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(high, 4), col, part, 'D')
        t0 = g + half


def walls(b):
    wall_shapes(b)
    x0, x1, _, _ = extent(shape('15c'))
    great, moon = 'Hayat Bakhsh/Garden wall', 'Moonlight garden/Garden wall'
    wall(b, (HX0 - .8, HY1), (x0 + .1, HY1), WALK, great, '15', 'C', gates=[46])
    wall(b, (x1 - .1, HY1), (463.5, HY1), WALK, great, '15', 'C', gates=[44])
    wall(b, (HX0, HY0), (HX0, HY1), WALK, great, '15', 'C', water=CY - HY0, gates=[12.4, 169])
    mosque, bath = extent(shape('11')), extent(shape('10'))
    wall(b, (x0 + .1, HY0), (HX0 - .8, HY0), WALK, great, '15', 'C', gates=[40])
    wall(b, (mosque[0] - .3, HY0), (x1 - .1, HY0), WALK, great, '15', 'C', gates=[18])
    wall(b, (bath[0] - .1, HY0), (mosque[1] + .1, HY0), WALK, great, '15', 'C')
    x0, x1, y0, y1 = extent(shape('17'))
    wall(b, (x0, y0), (x0, y1), floor('17'), moon, '17', 'C', gates=[CY - y0], high=.94)
    wall(b, (x0 - .8, y1), (HX0 - .8, y1), floor('17'), moon, '17', 'C', gates=[mid(shape('17'))[0] - x0 + .8], high=.94)
    wall(b, (HX0 - .8, y0), (x0 - .8, y0), floor('17'), moon, '17', 'C', gates=[HX0 - .8 - mid(shape('17'))[0]], high=.94)
    a0, a1, c0, c1 = extent(shape('18'))
    wall(b, (a0, c0 - 1.6), (a0, c1), floor('18'), moon, '18', 'C', gates=[304.3 - c0 + 1.6], high=.94)
    wall(b, (a0 - .8, c1), (HX0 - .8, c1), floor('18'), moon, '18', 'C', high=.94)
    x0, x1, y0, y1 = extent(shape('12a'))
    col, z, cx = "Jahanara gardens/Garden wall", floor('12a'), mid(shape('12a'))[0]
    wall(b, (x0 + .8, y0 + .8), (x0 + .8, y1), z, col, '12a', 'C', gates=[(y1 - y0) / 2 - .8], high=.9)
    wall(b, (x0, y1 - .8), (x1, y1 - .8), z, col, '12a', 'C', gates=[(x1 - x0) / 2], high=.9)
    wall(b, (x1, y0 + .8), (x0, y0 + .8), z, col, '12a', 'C', gates=[(x1 - x0) / 2], high=.9)
    x0, x1, y0, y1 = extent(shape('13'))
    z = floor('13')
    wall(b, (x0 + .8, y0), (x0 + .8, y1), z, col, '13', 'D', gates=[(y1 - y0) / 2], high=.9)
    wall(b, (x0, y1 - .8), (x1, y1 - .8), z, col, '13', 'D', high=.9)
    wall(b, (x1, y0 + .8), (x0, y0 + .8), z, col, '13', 'D', high=.9)
    x0, x1, y0, y1 = extent(shape('14'))
    wall(b, (x0 + .8, y0), (x0 + .8, y1), floor('14'), col, '14', 'D', gates=[(y1 - y0) / 2], high=.9)


# ================================================================ the canal from the north-west

def feed(b):
    """The canal comes in on the level of the plan (-0.5) as far as a water house east of the north street. From there an aqueduct on
    arches carries it along the north side of the great garden to the Shah Burj pavilion, whose ledge lies at +2.3 (measured)."""
    z, L, top_z = floor('22a'), 6 * G, HIGH + .15
    col = 'Canal of the palaces'
    with b.unit('Garden | aqueduct bay') as k:
        D, base = 2.2, -1.1
        k.arch(k.b, 0, 0, base, L - 1.4, 1.55, 1.10, top_z - .75 - base, D, 0, k.a)
        for s in (-1, 1):
            k.box(k.b, s * (L / 2 - .35), 0, base, .70, D, top_z - .75 - base)
            k.box(k.b, s * (L / 2 - .35), 0, base, .72, D + .16, .35)
            y = s * (D / 2 - .22)
            k.box(k.b, 0, y, top_z - .75, L, .44, .68)
            k.box(k.a, 0, y, top_z - .07, L, .54, .07)
            run(k, [k.b, k.a, k.b], -L / 2, L / 2, [(s * D / 2, top_z - .80), (s * (D / 2 + .07), top_z - .74), (s * (D / 2 + .07), top_z - .66), (s * D / 2, top_z - .62)][::1 if s < 0 else -1])
            f = len(k.F)
            for i in range(3):
                k.frame(k.a, (i - 1) * L / 3, -.01, top_z - .52, L / 3 - .2, .36, .03, .03)
            k.rot(f, 0, s * D / 2, 0 if s < 0 else pi)
        k.box(k.ma, 0, 0, top_z - .75, L, D - .8, .06)
    a, e = LIFT + 3.4, SX + 1.6
    n = round((e - a) / L)
    for i in range(n):
        b.add(b.mesh('Garden | aqueduct bay'), Matrix.Translation((a + (e - a) * (i + .5) / n, AQ, 0)) @ Matrix.Diagonal(((e - a) / n / L, 1, 1, 1)), col, '22a', 'C')
    b.water('Garden aqueduct water', rect(a, e, AQ - .66, AQ + .66), HIGH, col, '22a', 'C')
    for x, y1 in ((mid(shape('15c'))[0], extent(shape('15c'))[3]), (SX, extent(shape('16c'))[3])):      # short arms to the backs of the two pavilions
        y0 = AQ - 1.1
        b.add(b.mesh('Garden | aqueduct bay'), Matrix.Translation((x, (y0 + y1) / 2, 0)) @ Matrix.Rotation(Q, 4, 'Z') @ Matrix.Diagonal(((y0 - y1) / L, .72, .995, 1)), col, '22a', 'C')
        b.water(f'Garden arm {x:.0f}', rect(x - .45, x + .45, y1, y0 + .45), HIGH - .01, col, '22a', 'C')
    with b.unit('Garden | water house') as k:
        s, H = 3.1, 5.4
        for x in (-s, s):
            for y in (-s, s):
                k.box(k.b, x, y, -1.1, 1.0, 1.0, H + 1.1)
                for zz in (.6, 3.0):
                    k.frame(k.w, x, y - .52 if y < 0 else y + .52, zz, .7, 2.1, .05, .05)
        for t in (-s, s):
            k.arch(k.b, 0, t, -.45, 2 * s - 1., 2.7, 1.9, H + .45, .7, 9, k.w)
            k.arch(k.b, t, 0, -.45, 2 * s - 1., 2.7, 1.9, H + .45, .7, 9, k.w, True)
        k.box(k.b, 0, 0, H, 2 * s + 1.1, 2 * s + 1.1, .3)
        eave(k, k.b, k.w, -s - .55, s + .55, -s - .55, s + .55, H + .1, .95)
        parapet(k, k.b, k.w, k.w, -s - .45, s + .45, -s - .45, s + .45, H + .28, 1.1)
        R, c = 2.35, 1.45                                           # the wheel: two rims, spokes, clay pots
        for y in (-.42, .42):
            for i in range(24):
                p, q = [(R * cos(j * tau / 24), y, c + R * sin(j * tau / 24)) for j in (i, i + 1)]
                k.rod(k.wood, p, q, .07, n=5)
                if i % 3 == 0:
                    k.rod(k.wood, (0, y, c), p, .055, n=5)
        k.rod(k.wood, (0, -s, c), (0, s, c), .14, n=8)
        for i in range(24):
            t = i * tau / 24
            k.rod(k.wood, (R * cos(t), -.42, c + R * sin(t)), (R * cos(t), .42, c + R * sin(t)), .03, n=4)
            f = len(k.F)
            k.lat(k.c, 0, 0, -.16, [(.05, 0), (.13, .08), (.15, .18), (.09, .28), (.11, .32)], 8)
            k.rot(f, (R - .1) * cos(t), 0, 0, c + (R - .1) * sin(t))
        k.box(k.b, 2.2, 0, top_z - .75, 2.4, 1.9, .10)               # trough that takes the water to the aqueduct
        for y in (-.85, .85):
            k.box(k.b, 2.2, y, top_z - .7, 2.4, .2, .66)
    b.put('Garden | water house', LIFT, AQ, 0, 0, 1., 'Supposition/Gardens/Water house', '22a', 'D')
    b.water('Garden trough', rect(LIFT + 1.0, a, AQ - .75, AQ + .75), HIGH - .02, col, '22a', 'D')
    cx = PART['22']['shape'][0][0]                                  # the branch to the north street falls out of this canal
    b.add(b.mesh('Garden | falling water'), Matrix.Translation((cx, AQ - SW - .6, z - .72)) @ Matrix.Diagonal((2 * SW / 3.76, 1, .5, 1)), col, '22a', 'C')
    b.water('Garden canal mouth', rect(cx - SW, cx + SW, AQ - SW - .6, AQ - SW), z - .125, col, '22a', 'C')


def small_fountains(b):
    col = 'Jahanara gardens/Water'
    (cx, cy), z = mid(shape('12b')), floor('12a')
    r = (extent(shape('12b'))[1] - extent(shape('12b'))[0]) / 2
    spots = [(0, 0, 1.9)] + [(r * .42 * cos(i * pi / 4), r * .42 * sin(i * pi / 4), 1.4) for i in range(8)] + [(r * .82 * cos((i + .5) * pi / 8), r * .82 * sin((i + .5) * pi / 8), 1.15) for i in range(16)]
    for x, y, s in spots:                                           # 25 fountains (Waris)
        b.put('Garden | fountain jet', cx + x, cy + y, z - .12, x, s, col, '12b', 'B')
    for i in range(4):
        b.put('Garden | fountain jet', cx + r + 3 + i * 3.6, cy, z - .06, i, .8, col, '12a', 'D')
    for name in ('Garden | candle niches', 'Garden | falling water'):      # the water comes out of the palace
        b.add(b.mesh(name), Matrix.Translation((extent(shape('12a'))[1], cy, z - .1)) @ Matrix.Rotation(-Q, 4, 'Z') @ Matrix.Diagonal((.44, 1, (floor('12') - z) / 1.2, 1)), col, '12a', 'D')
    for code, spots in (('13', [(0, 0, 1.6)] + [(u * 2.3, v * 2.3, 1.) for u in (-1, 1) for v in (-1, 1)] + [(0, v * 6. * s, .8) for v in (1.6, 2.6, 3.6) for s in (-1, 1)]), ('14', [(0, 0, 1.6), (0, 9, .8), (0, -9, .8), (0, -13, .8)])):
        x, y = mid(shape(code))
        for u, v, s in spots:
            b.put('Garden | fountain jet', x + u, y + v, floor(code) - .06, u, s, col, code, 'D')
    cx, cy, _, _, ya, yb, *_ = shape('17a')
    for s, end in ((-1, ya), (1, yb)):
        for i in range(6):
            y = cy + (end - cy) * (.24 + .14 * i)
            if min(abs(y - 199), abs(y - 251)) > 1.7:               # not under the slabs
                b.put('Garden | fountain jet', cx, y, floor('17') - .06, i, 1.05, 'Moonlight garden/Water', '17a', 'D')
    y = mid(shape('18'))[1]
    for i in range(6):
        b.put('Garden | fountain jet', 204 + i * 13.6, y, floor('18') - .06, i, .9, 'Moonlight garden/Water', '18', 'D')
    for x, y, r in ((205, CY, 0), (264, CY, 0), (cx, 199, Q), (cx, 251, Q)):                                   # slabs over the 4-gaz channels
        b.add(b.mesh('Garden | channel bridge'), Matrix.Translation((x, y, floor('17'))) @ Matrix.Rotation(r + Q, 4, 'Z') @ Matrix.Diagonal((.72, .8, 1, 1)), 'Moonlight garden/Water', '17a', 'D')
    for x in (387, 446):
        b.add(b.mesh('Garden | channel bridge'), Matrix.Translation((x, 0, floor('7a'))) @ Matrix.Rotation(Q, 4, 'Z') @ Matrix.Diagonal((.72, .8, 1, 1)), 'Rang Mahal garden/Water', '7a', 'D')


# ================================================================ all of it

def stream_mouths(b):
    """Where the Stream of Paradise passes under a palace: a low cusped water arch with a marble grille before its end wall."""
    with b.unit('Garden | mouth of the stream') as k:
        w = 2 * SW + .1
        k.arch(k.w, 0, .475, 0, w, .80, .75, 2.30, .95, 9, k.g)
        for s in (-1, 1):
            k.box(k.w, s * (w / 2 + .3), .475, 0, .6, .95, 2.30)
            k.frame(k.g, s * (w / 2 + .3), -.012, .25, .36, 1.75, .025, .02)
        k.box(k.w, 0, .43, 2.30, w + 1.4, 1.1, .12)
        k.box(k.w, 0, .47, 2.42, w + 1.2, .96, .10)
        k.box(k.dk, 0, .90, 0, w, .06, 2.2)
        for i in range(11):
            k.rod(k.w, ((i - 5) * w / 11, .42, .02), ((i - 5) * w / 11, .42, 2.), .028, n=6)
        k.box(k.w, 0, .42, .62, w, .05, .05)
    for s in (-1, 1):                                               # both ends of the Rang Mahal
        b.put('Garden | mouth of the stream', SX, s * 23.82, RZ + .03, 0 if s < 0 else pi, 1, 'Supposition/Gardens/Mouths of the stream', '22b', 'D')
        b.water(f'Garden stream mouth {s}', box(SX, s * 23.74, 2 * SW, 1.66), RZ + .092, 'Supposition/Gardens/Mouths of the stream', '22b', 'D')


def build(b):
    furniture(b)
    great_tank(b)
    rain_pavilion(b)
    moti_mahal(b)
    burj_pavilions(b)
    terrace(b)
    rang_arcades(b)
    rang_water(b)
    lal_mahal(b)
    red_hall(b)
    tower_garden_pavilion(b)
    walls(b)
    feed(b)
    small_fountains(b)
    stream_mouths(b)
    for name, outline, z, part, sure in SHEETS:
        b.water('Garden ' + name, outline, z, 'Water of the gardens', part, sure)
    for x, y, z, kind, s, part in TREES:
        b.tree(x, y, z, kind, s, 'Supposition/Gardens/Trees', part, 'D')
    for outline, z, kind in BEDS:
        b.bed(outline, z, kind)


VIEWS = {
    'overview': ((262, 92, 92), (392, 232, -4), 27),
    'from_south_pavilion': ((371.2, 142.6, 2.15), (373.1, 200, .2), 24),
    'chute': ((370.2, 149.9, .25), (373.0, 144.0, -.25), 32),
    'terrace': ((470.6, 243, 1.8), (474.2, 306, 3.2), 26),
    'moti_mahal': ((442, 221.4, .65), (466, 226.4, 3.6), 26),
    'rang_garden': ((398, -44.3, .97), (424, 8, -.4), 24),
    'jahanara': ((416.4, -141.5, .4), (436, -124, .1), 26),
    'moonlight': ((217, 209, .4), (237, 227.5, 1.4), 26),
}
