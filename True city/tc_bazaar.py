"""tc_bazaar.py : the covered bazaar (Chhatta Chowk) at its measured size.

The goods, lamps, painted fronts and vault come from "Qila Mubarak - Covered Bazaar.blend" (read only). There the bays were 4.375 m
wide, the upper floor stood 0.4 m and the vault 1.4 m too high, and the open court was 9 m across. Against the measured drawing:

  bays      8 + 8 at 4.17 m. Goods move rigidly with their shop, fronts and vault are drawn anew to the lower heights
  heights   above the road: upper floor 4.2, crowns of the upper arches 7.9, vault 10.5, roof 11.4, parapet of the court 11.9
  court     eight-sided, 15.1 m along the street and 15.5 across, great arches 8.7 m wide on the north and south sides
  portal    towards the great square, x 100.3 to 109.6, 31.2 m wide, passage 4.45 m wide, parapet 10.9

New and only likely: the outside walls, the rooms behind the shops, the drawing of the portal's front and of the walls round the court.
"""
import math
import re

import bpy
import numpy as np

import tc_base as T
import tc_reuse
from tc_base import K, Matrix, PART, Vector
from tc_ground import zone

P5 = T._library('phase5_covered_bazaar.py')
Form, skin, cap, rays, rect, curve, pointed, cusped, extrude = (P5[n] for n in 'Form skin cap rays rect curve pointed cusped extrude'.split())
PITCH, ROAD = 4.17, .15                                             # length of a bay; the street stands this much above the zero level
MID = T.mid(PART['2a']['shape'])[0]                                 # middle of the open court
WEST, EAST = MID - 7.55, MID + 7.55                                 # its ends, where the vaults open
X0, X1 = T.extent(PART['2']['shape'])[:2]
GATE = T.extent(PART['2b']['shape'])[0]                             # west side of the portal
WALL = 3.95                                                         # half the clear street
OLD = [11 + i * 4.375 + (9 if i >= 8 else 0) for i in range(16)]    # middles of the bays in the present model
NEW = [WEST - (8 - i - .5) * PITCH if i < 8 else EAST + (i - 8 + .5) * PITCH for i in range(16)]
FRONT_Z = [(0, 0), (1.05, 1.05), (3.96, 3.66), (4.205, 3.86), (4.37, 3.98), (4.6, 4.2)]
INSIDE_Z = [(0, 0), (4.05, 4.05), (4.56, 4.17)]
UPPER_Z = [(4.6, 4.2), (5.26, 4.86), (7.62, 7.86), (8.0, 8.2), (11.94, 10.5)]
LAMP_Z = [(-1, -1), (.6, .6), (1.90, 1.51)]
FRONT_X = [(-2.21, -2.10), (-2.1875, -PITCH / 2), (-1.84, -1.84), (1.84, 1.84), (2.1875, PITCH / 2), (2.21, 2.10)]
SHOP_X = [(-3, -3), (.75, .75), (2.17, 2.0675), (3, 2.9)]           # a shop loses 10 cm at its east wall
UPPER_Y = [(0, .07), (.5, .5), (9, 9)]                              # each half moves 7 cm towards the street, the crown stays

ZONES = [zone('Bazaar floor', PART['2']['shape'], ROAD, 'Flagstone', rank=2, part='2', sure='A'),
         zone('Bazaar portal floor', PART['2b']['shape'], ROAD, 'Flagstone', rank=3, part='2b', sure='A'),
         zone('Bazaar ramp to the square', [(109.6, -4.4), (117.8, -4.4), (117.8, 4.4), (109.6, 4.4)], lambda x, y: ROAD - (x - 109.6) / 8.2 * (1 + ROAD), 'Flagstone', rank=4, part='2b', sure='D', grid=2)]


def bent(points, v): return np.interp(v, *zip(*points))


def remap(me, x=None, y=None, z=None):
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    for i, points in enumerate((x, y, z)):
        if points:
            co[:, i] = bent(points, co[:, i])
    me.vertices.foreach_set('co', co.ravel())
    me.update()


def goods(b):
    """Everything in and on the 32 shops."""
    def wanted(names):
        skip = re.compile(r'Kept|Street earth|Litter|pilaster|Vault daylight')
        return [n for n in names if n.startswith('QM5 ') and not skip.search(n) or n.startswith(('QM2 Shop flame', 'LGT_Practical_Copper', 'SM_Chandeliers and display'))]
    objects = tc_reuse.load(wanted)
    done, stock = set(), {}
    for ob in objects:
        name = re.sub(r'\.\d{3}$', '', ob.name)
        if name.startswith('QM5 Court portal'):                     # only its painted plaster is needed
            stock.update({m.name.removeprefix('QM5 '): m for m in ob.data.materials if m})
            bpy.data.objects.remove(ob)
            continue
        if ob.type == 'MESH' and ob.data not in done:
            done.add(ob.data)
            if name == 'QM5 Shop front':
                remap(ob.data, FRONT_X, None, FRONT_Z)
            elif name == 'QM5 Upper storey and vault':
                remap(ob.data, FRONT_X, UPPER_Y, UPPER_Z)
            elif name == 'QM5 Shop inside':
                remap(ob.data, SHOP_X, None, INSIDE_Z)
            elif name == 'QM5 Hanging lamp':
                remap(ob.data, None, None, LAMP_Z)
        lo, hi = tc_reuse.box(ob)
        x, y, z = (lo + hi) / 2
        i = min(range(16), key=lambda k: abs(OLD[k] - x))
        side = 0 if abs(y) < 2 else math.copysign(1, y)
        whole = name in ('QM5 Shop front', 'QM5 Upper storey and vault', 'QM5 Shop inside', 'QM5 Door leaf')
        if abs(OLD[i] - x) > 2.25:                                  # a bird in the court
            move = (MID - 48.31, 0, ROAD)
        else:
            local = x - OLD[i]
            up = bent([(0, 0), (4.05, 4.05), *UPPER_Z], z) - z if not whole and z > 4.05 else 0
            move = (NEW[i] - OLD[i] + (0 if whole else bent(SHOP_X, local) - local), -side * .07, ROAD + up)
        ob.matrix_world = Matrix.Translation(move) @ ob.matrix_basis
        ob['part'], ob['certainty'] = '2', T.SURE['A' if whole else 'D']
        b.col('Covered bazaar/' + ('Fronts and vault' if whole else 'Lamps' if ob.type == 'LIGHT' or 'lamp' in name or 'flame' in name or 'Chandelier' in name else 'Goods')).objects.link(ob)
    return stock


def mouth(grow=0.):
    """Outline of the vaulted street as seen from its end, from the ground on the right over the crown to the left."""
    path = np.array(curve(P5['VAULT'], 8))
    path = np.column_stack([bent(UPPER_Y, path[:, 0]) - .07, bent(UPPER_Z, path[:, 1])])
    path[:, 0] *= (WALL - .13) / path[0, 0]
    path[:, 1] -= .12 * np.linspace(0, 1, len(path))
    line = np.concatenate([[(path[0, 0], 0)], path, path[-2::-1] * (-1, 1), [(-path[0, 0], 0)]])
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    return (line + np.column_stack([t[:, 1], -t[:, 0]]) * grow).tolist()


LIME, LINE, FRESCO, STONE = range(4)
TOP = 11.75                                                         # parapet of the court above the road


def court_walls(b, mats):
    """The eight walls of the open court, drawn from the inside: x to the right, y away from the viewer, z up from the road."""
    uv = lambda x, y, z: (np.abs(x), z)

    def crest(f, half):
        """Cornice and coping along the top, a string course at the upper floor."""
        s = np.array([(0, 10.72), (-.05, 10.74), (-.09, 10.80), (-.16, 10.86), (-.16, 10.93), (-.05, 10.97), (-.02, 11.0), (-.02, 11.52), (-.07, 11.55), (-.07, 11.70), (-.03, TOP), (.42, TOP), (.42, 10.9)])
        f.sheet(np.stack([np.column_stack([e * (half + s[:, 0] * math.tan(math.pi / 8)), s]) for e in (-1, 1)]), LIME)       # mitred at the corners

    def band(f, x0, x1, y=0., z=4.2):
        extrude(f, [(y + q, z + h) for q, h in ((0, -.24), (-.05, -.22), (-.07, -.16), (-.15, -.13), (-.15, -.03), (-.13, 0), (0, 0))], x0, x1, LIME)

    def street():
        f = Form(*mats)
        frame = rect(-WALL, 0, WALL, 10.75)
        c = (0., 6.8)
        a = rays(c, frame, mouth(), n=160)
        skin(f, c, a, [(frame, 0, 0), (mouth(.10), 0, FRESCO), (mouth(.085), -.018, LINE), (mouth(.02), -.018, LINE), (mouth(), 0, LIME), (mouth(), .5, LIME)], uv, 0.)
        crest(f, WALL + .005)
        return f.mesh('Court wall to the street', 32)

    def great_arch():
        """Towards the side lanes: an arch as wide as the wall allows, behind it a half-vaulted porch with a door and a window over it."""
        f, half, deep = Form(*mats), 4.55, 2.6
        frame, c = rect(-half, 0, half, 10.75), (0., 4.)
        def hole(g): return pointed(0, 5.3, 4.05, 4.1, g, g, 60)
        a = rays(c, frame, hole(0), n=180)
        skin(f, c, a, [(frame, 0, 0), (hole(.26), 0, FRESCO), (hole(.24), -.03, LINE), (hole(.17), -.03, LINE), (hole(.15), -.045, LIME), (hole(.03), -.045, LIME), (hole(0), 0, LIME), (hole(0), deep, LIME)], uv, 0.)
        door, window = lambda g: cusped(0, 2.65, 1.25, 1.15, 0, g, 64), lambda g: pointed(0, 6.1, 1.1, 1.25, 4.45, g, 40)
        for opening, z0, z1, mid in ((door, 0, 4.1, 2.), (window, 4.1, 9.4, 6.2)):
            o = rect(-4.05, z0, 4.05, z1)
            a = rays((0., mid), o, opening(0), n=120)
            skin(f, (0., mid), a, [(o, deep, 0), (opening(.16), deep, LIME), (opening(.14), deep - .02, LINE), (opening(.05), deep - .02, LINE), (opening(.03), deep - .035, LIME), (opening(0), deep, LIME), (opening(0), deep + .55, LIME)], uv, 0.)
            if opening is window:
                cap(f, window(0), (0., mid), a, deep + .55, LIME)
        for s in (-1, 1):                                           # tall blind niches beside the door
            n = lambda g, s=s: pointed(s * 2.75, 2.7, .62, .8, .75, g, 40)
            o = rect(s * 2.75 - .95, .45, s * 2.75 + .95, 3.85)
            a = rays((s * 2.75, 2.2), o, n(0), n=72)
            skin(f, (s * 2.75, 2.2), a, [(o, deep - .01, 0), (n(.09), deep - .02, LINE), (n(.02), deep - .02, LINE), (n(0), deep - .02, LIME), (n(0), deep + .22, LIME)], uv, 0.)
            cap(f, n(0), (s * 2.75, 2.2), a, deep + .22, FRESCO, lambda g: np.stack([np.abs(g[..., 0]), g[..., 2]], -1))
        band(f, -4.05, 4.05, deep)
        crest(f, half + .005)
        return f.mesh('Court wall with the great arch', 32)

    def corner():
        """The slanting sides: a raised shop-like niche below, an open pointed arch above."""
        f, half = Form(*mats), math.dist((4.55, 7.75), (7.55, WALL)) / 2
        lower, upper = lambda g: cusped(0, 2.5, 1.35, 1.1, 1.05 + g, g, 90), lambda g: pointed(0, 6.35, 1.3, 1.45, 4.25 + g, g, 50)
        for opening, z0, z1, mid, deep in ((lower, 0, 4.2, 2.45, 1.5), (upper, 4.2, 10.75, 6.4, 1.3)):
            o = rect(-half, z0, half, z1)
            c = (0., mid)
            a = rays(c, o, opening(0), n=130)
            skin(f, c, a, [(o, 0, 0), (opening(.22), 0, FRESCO), (opening(.20), -.02, LINE), (opening(.12), -.02, LINE), (opening(.10), -.035, LIME), (opening(.02), -.035, LIME), (opening(0), 0, LIME), (opening(0), deep, LIME)], uv, 0.)
            cap(f, opening(0), c, a, deep, LIME)
        band(f, -half, half)
        extrude(f, [(0, .82), (-.05, .85), (-.06, .97), (-.03, 1.05), (0, 1.05)], -half, half, LIME)
        crest(f, half + .005)
        return f.mesh('Court wall, slanting', 32)
    s, g, c = street(), great_arch(), corner()
    turn = math.atan2(7.75 - WALL, 7.55 - 4.55)
    col = 'Covered bazaar/Open court'
    for me, x, y, a in ((s, 7.55, 0, -math.pi / 2), (s, -7.55, 0, math.pi / 2), (g, 0, 7.75, 0), (g, 0, -7.75, math.pi)):
        b.add(me, Matrix.Translation((MID + x, y, ROAD)) @ Matrix.Rotation(a, 4, 'Z'), col, '2a', 'A')
    for sx in (-1, 1):
        for sy in (-1, 1):                                          # the wall looks towards the middle of the court
            way = Vector((sx * (7.75 - WALL), sy * (7.55 - 4.55), 0)).normalized()
            b.add(c, Matrix.Translation((MID + sx * 6.05, sy * (7.75 + WALL) / 2, ROAD)) @ Matrix.Rotation(math.atan2(way.y, way.x) - math.pi / 2, 4, 'Z'), col, '2a', 'C')
    return turn


def street_floor(b, earth):
    """Trodden earth over the paving, with cart ruts, wider in the court."""
    grain, smooth = P5['grain'], P5['smooth']
    x, v = np.linspace(X0, GATE + .4, 460), np.linspace(-1, 1, 45)
    side = np.where(np.abs(x - MID) < 7.55, np.minimum(7.75, WALL + (7.55 - np.abs(x - MID)) * (7.75 - WALL) / 3.), 3.45)
    X, Y = np.broadcast_arrays(x[:, None], v[None] * side[:, None])
    z = .058 + .010 * grain(X * .7, Y * .9, 0., 1) + .005 * grain(X * 2.6, Y * 2.6, 3., 2) + .014 * np.abs(v[None]) ** 3
    for r in (-.78, .74):
        z = z - .010 * np.exp(-((Y - r - .08 * grain(X * .16, 0. * Y, 5., 4)) / .06) ** 2)
    f = Form(earth)
    f.sheet(np.stack([X, Y, z], -1), uv=np.stack([X, Y], -1), flip=False)
    b.add(f.mesh('Street earth, true size', 60), Matrix.Translation((0, 0, ROAD)), 'Covered bazaar/Fronts and vault', '2', 'D')


def lattice(k, m, plane, x0, x1, z0, z1, step, r, along_y=False):
    """Stone lattice of crossing bars, cut off at the edges of its opening."""
    h, w = z1 - z0, x1 - x0
    for way in (-1, 1):
        for i in range(int((w + h) / step) + 1):
            t = i * step
            a, c = max(0., t - h), min(w, t)
            if c - a < .05:
                continue
            p, q = (x0 + a, z0 + t - a), (x0 + c, z0 + t - c)
            if way > 0:
                p, q = (x1 - a, p[1]), (x1 - c, q[1])
            k.rod(m, *(((plane, u, v) if along_y else (u, plane, v)) for u, v in (p, q)), r, n=4)


def shell(b):
    """Walls, back rooms and roofs round the shops, and the rooms behind the open court. Brick under lime plaster on a red stone foot."""
    col = 'Covered bazaar/Outside'
    with b.unit('Bazaar | outside of one bay') as k:                # y from the wall of the shop outwards, the lane at 4.75
        w = PITCH
        k.box(k.iv, 0, .16, 4.9, w, .32, 6.2)                       # upper wall over the roof of the back room
        k.arch(k.iv, 0, .40, 6.3, 1.5, 1.55, .85, 3.0, .22, 7, k.c)
        for s in (-1, 1):
            k.box(k.iv, s * (w / 2 + .75) / 2, .40, 6.3, w / 2 - .75, .20, 3.0)
        k.box(k.iv, 0, .40, 5.3, w, .22, 1.0)
        k.box(k.iv, 0, .40, 9.3, w, .22, 1.8)
        k.box(k.dk, 0, .33, 6.3, 1.5, .02, 2.3)
        lattice(k, k.iv, .36, -.75, .75, 6.3, 8.6, .19, .016)
        k.box(k.b, 0, .62, 6.18, 1.9, .30, .12)
        k.box(k.iv, 0, .30, 10.55, w, .60, .10)
        k.box(k.iv, 0, .16, 10.65, w, .32, .60)
        k.box(k.iv, 0, .16, 11.2, w, .42, .09)
        k.box(k.iv, 0, 2.4, 4.9, w, 4.8, .28)                       # roof of the back room, its wall to the lane
        k.box(k.iv, 0, 4.66, 5.1, w, .28, .55)
        k.box(k.iv, 0, 4.66, 5.65, w, .36, .08)
        k.box(k.iv, 0, 4.78, 4.72, w, .20, .10)
        k.arch(k.iv, 0, 4.62, -1.1, 2.7, 3.05, 1.45, 5.9, .30, 0, k.c)
        for s in (-1, 1):
            k.box(k.iv, s * (w / 2 + 1.35) / 2, 4.62, -1.1, w / 2 - 1.35, .30, 5.9)
        k.box(k.iv, 0, 4.36, -1.1, w, .22, 6.0)
        k.box(k.b, 0, 4.70, -1.15, w, .30, .95)
        k.box(k.b, 0, 4.72, -.22, w, .40, .10)
        k.arch(k.iv, 0, 4.44, -.1, 1.15, 1.7, .55, 2.6, .10, 5, k.c)
        for s in (-1, 1):
            k.box(k.iv, s * .75, 4.44, -.1, .35, .09, 2.6)
        k.box(k.wood, 0, 4.465, -.1, 1.15, .05, 2.0)
        for i in range(4):
            k.box(k.b, 0, 4.98 + i * .28, -1.15, 1.7 + i * .3, .30, .92 - i * .23)
    with b.unit('Bazaar | roof over one bay') as k:
        k.box(k.iv, 0, 0, 10.62, PITCH, 16.3, .50)
        k.box(k.iv, 0, 0, 11.1, PITCH, .30, .06)
        k.rod(k.g, (0, 0, 7.55), (0, 0, 10.45), .008, n=6)          # chain of the lantern over the street
        for s in (-1, 1):                                           # masonry between two shops
            for e in (-1, 1):
                k.box(k.iv, e * (PITCH / 2 - .008), s * 6.15, 0, .012, 3.7, 10.7)
            k.box(k.iv, 0, s * 6.05, 4.06, PITCH, 3.4, .15)         # ceiling of the shop and floor of the room above
    for x in NEW:
        b.put('Bazaar | roof over one bay', x, 0, ROAD, col=col, part='2', sure='A')
        for r, y in ((0, 8.05), (math.pi, -8.05)):
            b.put('Bazaar | outside of one bay', x, y, ROAD, r, col=col, part='2', sure='D')
    with b.unit('Bazaar | masonry at the ends and round the court') as k:
        for x0, x1 in ((X0, NEW[0] - PITCH / 2), (NEW[-1] + PITCH / 2, GATE)):
            m, d = (x0 + x1) / 2, x1 - x0
            for s in (-1, 1):
                k.box(k.iv, m, s * (WALL - .09), 0, d, .22, 4.86)     # level with the front of the shops
                k.box(k.iv, m, s * 3.775, 3.92, d, .40, .30)                # and the moulding under the balcony goes on
                k.box(k.iv, m, s * (WALL + 12.8) / 2, -1.1, d, 12.8 - WALL, 6.4)
                k.box(k.iv, m, s * (WALL + 8.45) / 2, 5.3, d, 8.45 - WALL, 5.95)
            pts = mouth(.13)
            for (y, z), (Y, Z) in zip(pts, pts[1:]):                # the vault goes on through the wall
                k.face(k.iv, (x0, y, z), (x1, y, z), (x1, Y, Z), (x0, Y, Z))
                for x in (x0, x1):
                    if z > 5 or Z > 5:
                        k.face(k.iv, (x, y, max(z, 5)), (x, Y, max(Z, 5)), (x, Y, 11.25), (x, y, 11.25))
            k.box(k.iv, m, 0, 10.62, d, 16.9, .63)
        for sx in (-1, 1):                                          # behind the slanting and the great walls
            for sy in (-1, 1):
                q = lambda pts: [(MID + sx * x, sy * y) for x, y in pts]
                for pts, z0, z1 in ((q([(4.62, 10.9), (4.62, 9.9), (7.55, WALL + 1.9), (7.55, 12.8), (2.6, 12.8), (2.6, 11.6), (1.25, 11.6), (1.25, 10.9)]), -1.1, 5.2),     # the inner corner first: the top is a fan
                                    (q([(7.55, WALL + 1.9), (7.55, 10.9), (4.62, 10.9), (4.62, 9.9)]), 5.2, TOP),
                                    (q([(4.08, 7.75), (4.62, 7.75), (4.62, 10.9), (4.08, 10.9)]), 0, 10.7)):
                    n = len(pts)
                    for i in range(n):
                        (x, y), (X, Y) = pts[i], pts[(i + 1) % n]
                        k.face(k.iv, (x, y, z0), (X, Y, z0), (X, Y, z1), (x, y, z1))
                    c = pts[1]
                    for i in range(2, n):
                        k.face(k.iv, (*pts[0], z1), (*pts[i - 1], z1), (*pts[i], z1))
        for sx in (-1, 1):                                          # roof of the corners, up to the slanting walls
            for sy in (-1, 1):
                k.face(k.iv, *[(MID + sx * 7.55, sy * y, z) for y, z in ((WALL, 11.12), (WALL + 1.9, 11.12), (WALL + 1.9, TOP - .02), (WALL, TOP - .02))])
                x = MID + sx * 6.09                                 # the lane wall goes on to the side entrance
                for y, z, wide, high, m in ((12.71, 5.1, .28, .55, k.iv), (12.71, 5.65, .36, .08, k.iv), (12.83, 4.72, .20, .10, k.iv), (12.75, -1.15, .30, .95, k.b), (12.77, -.22, .40, .10, k.b)):
                    k.box(m, x, sy * y, z, 2.92, wide, high)
                k.face(k.iv, *[(MID + sx * x, sy * y, TOP - .02) for x, y in ((4.5, 7.8), (7.5, WALL + .05), (7.55, 10.9), (4.5, 10.9))])
        for s in (-1, 1):
            k.box(k.iv, MID, s * 9.4, 9.45, 9.3, 3.2, TOP - .02 - 9.45)       # over the porch
            # The side entrance seen from the lane: a tall arched recess with the door and a lattice window in it.
            k.arch(k.iv, MID, s * 12.45, 0, 5.2, 4.7, 2.5, TOP - .5, .75, 0, k.c, False, True)
            for e in (-1, 1):
                k.box(k.iv, MID + e * 3.61, s * 11.86, -1.1, 2.02, 1.93, TOP + .6)
                k.box(k.iv, MID + e * 2.02, s * 11.85, 0, 1.44, .42, TOP - .5)
                k.lat(k.b, MID + e * 4.62, s * 12.86, -1.1, [(.20, 0), (.20, .9), (.13, 1.0), (.12, TOP + 1.1), (.19, TOP + 1.2), (.19, TOP + 1.3), (.10, TOP + 1.4), (0, TOP + 1.45)], 8)
            k.arch(k.iv, MID, s * 11.85, 0, 2.6, 2.6, 1.2, 4.9, .42, 9, k.c, False, True)
            k.box(k.iv, MID, s * 11.85, 4.85, 2.7, .42, .55)
            k.box(k.iv, MID, s * 11.27, 4.05, 2.6, .78, .8)            # ceiling between the two doors
            k.arch(k.iv, MID, s * 11.85, 5.4, 1.7, 1.2, .8, TOP - 5.9, .42, 7, k.c, False, True)
            for e in (-1, 1):
                k.box(k.iv, MID + e * 1.10, s * 11.85, 5.4, .52, .42, TOP - 5.9)
            lattice(k, k.iv, s * 11.95, MID - .85, MID + .85, 5.4, 7.4, .19, .016)
            k.box(k.dk, MID, s * 11.6, 5.4, 1.75, .02, 2.1)
            k.box(k.b, MID, s * 12.1, 5.24, 2.1, .5, .14)
            k.box(k.iv, MID, s * 11.95, TOP - .5, 9.3, 2.1, .48)
            k.box(k.iv, MID, s * 12.86, TOP - .62, 9.3, .16, .12)
            k.box(k.iv, MID, s * 12.86, TOP - .10, 9.3, .20, .12)
            j = len(k.F)
            k.frame(k.c, 0, 0, 0, 6.6, TOP - .95, .09, .05)
            k.rot(j, MID, s * 12.83, 0, -.15)
            k.box(k.b, MID, s * 13.0, -1.15, 3.4, .5, 1.1)
            for i in range(4):
                k.box(k.b, MID, s * (13.35 + i * .3), -1.15, 3.4, .32, .92 - i * .23)
    b.put('Bazaar | masonry at the ends and round the court', 0, 0, ROAD, col=col, part='2', sure='D')


def portal(b):
    """The gate building between bazaar and great square: a tall arched recess with the passage in it, wings of two storeys."""
    x0, x1, _y0, y1 = T.extent(PART['2b']['shape'])
    front, top = x1 - .45, 10.9                                     # face of the wings; parapet above the road
    with b.unit('Bazaar | portal') as k:
        def slab(m, xa, xb, ya, yb, za, zb):
            k.box(m, (xa + xb) / 2, (ya + yb) / 2, za, xb - xa, yb - ya, zb - za)
        for s in (-1, 1):
            def side(ya, yb): return sorted((s * ya, s * yb))
            slab(k.b, x0, x1 - 2.6, *side(2.225, 4.7), -1.2, 9.0)    # masses beside the passage
            slab(k.b, x1 - 2.6, x1, *side(3.3, 4.7), -1.2, 9.4)
            slab(k.b, x0, front - .75, *side(4.7, y1), -1.2, 9.0)
            for i in range(3):                                      # three bays to a wing, two storeys
                y = s * (4.7 + (i + .5) * (y1 - 4.7) / 3)
                w = (y1 - 4.7) / 3
                for z, wide, spring, rise, high, lobes in ((-.05, 2.55, 2.35, 1.25, 4.25, 0), (4.5, 2.1, 2.0, 1.05, 4.5, 9)):
                    k.arch(k.b, front - .15, y, z, wide, spring, rise, high, .32, lobes, k.w, True, True)
                    for e in (-1, 1):
                        slab(k.b, front - .31, front + .01, *sorted((y + e * wide / 2, y + e * w / 2)), z, z + high)
                        k.lat(k.w, front + .03, y + e * (wide / 2 + .10), z, [(.055, 0), (.075, .1), (.05, .18), (.045, spring - .25), (.08, spring - .12), (.06, spring)], 10)
                    j = len(k.F)
                    k.frame(k.a, 0, 0, 0, w - .22, high - .16, .10, .07)
                    k.rot(j, front + .03, y, math.pi / 2, z + .06)
                slab(k.a, front - .8, front - .42, y - w / 2, y + w / 2, -1.2, 9.0)
                k.arch(k.a, front - .32, y, -.05, 1.25, 1.55, .6, 3.0, .12, 7, k.c, True)
                for e in (-1, 1):
                    slab(k.a, front - .38, front - .26, *sorted((y + e * .625, y + e * 1.28)), -.05, 2.95)
                slab(k.wood, front - .40, front - .36, y - .63, y + .63, -.05, 2.2)
                lattice(k, k.iv, front - .24, y - 1.05, y + 1.05, 4.5, 7.5, .21, .018, True)
                slab(k.b, front - .1, front + .42, y - 1.35, y + 1.35, 4.38, 4.50)       # shallow balcony
                for e in range(-3, 4):
                    k.lat(k.b, front + .36, y + e * .42, 4.5, [(.05, 0), (.07, .08), (.035, .2), (.06, .42), (.04, .62)], 8)
                slab(k.b, front + .30, front + .42, y - 1.35, y + 1.35, 5.1, 5.2)
                for e in (-1, -.33, .33, 1):
                    k.box(k.b, front + .1, y + e * 1.15, 4.1, .4, .14, .30)
            slab(k.b, front - .3, front + .06, *side(4.7, y1), -1.2, -.05)
            slab(k.w, front - .3, front + .08, *side(4.7, y1), -.12, -.05)
            slab(k.w, front - .3, front + .05, *side(4.7, y1), 4.22, 4.38)
            j = len(k.F)                                            # eaves on brackets and the crest of the wing
            for i in range(14):
                y = 4.95 + i * (y1 - 5.1) / 13
                k.box(k.b, front + .22, s * y, 8.35, .55, .12, .34)
                k.box(k.b, front + .08, s * y, 8.05, .28, .12, .32)
            ys = side(4.6, y1 + .7)
            k.face(k.b, (front, ys[0], 8.98), (front + .95, ys[0], 8.62), (front + .95, ys[1], 8.62), (front, ys[1], 8.98))
            k.face(k.b, (front, ys[0], 8.86), (front, ys[1], 8.86), (front + .95, ys[1], 8.54), (front + .95, ys[0], 8.54))
            k.face(k.b, (front + .95, ys[0], 8.54), (front + .95, ys[1], 8.54), (front + .95, ys[1], 8.62), (front + .95, ys[0], 8.62))
            slab(k.b, front - .35, front + .02, *side(4.7, y1), 9.0, 9.35)
            for i in range(14):
                k.batt(k.b, front - .16, s * (4.7 + (i + .5) * (y1 - 4.7) / 14), 9.35, .86, .82, .26, True)
            slab(k.b, x0, front - .3, *side(y1 - .3, y1), 9.0, 9.7)
            for i in range(3):                                      # framed fields on the short sides
                for z, high in ((.1, 4.0), (4.55, 4.1)):
                    k.frame(k.a, x0 + 1.55 + i * 2.75, s * (y1 + .02), z, 2.45, high, .14, .08)
                    k.arch(k.b, x0 + 1.55 + i * 2.75, s * (y1 + .02), z + .1, 1.7, high * .5, .85, high - .25, .05, 0, k.w)
            slab(k.w, x0, front, *side(y1 - .02, y1 + .06), 4.22, 4.38)
            # slim posts at the edges of the middle part, with their buds
            for y, z in ((4.7, top + .5), (y1, 9.9)):
                k.lat(k.b, x1 - (.0 if y < 5 else .42), s * y, -1.2, [(.30, 0), (.30, .9), (.22, 1.05), (.20, z), (.28, z + .15), (.28, z + .3), (.16, z + .4)], 8)
                k.kupola(k.w, x1 - (.0 if y < 5 else .42), s * y, z - .85, .26, .5, 0, False)
        # The recess and its great arch, the inner wall with the passage arch and a window over it.
        k.arch(k.b, x1 - .45, 0, 0, 6.6, 4.7, 2.95, 9.4, .9, 0, k.w, True, True)
        pts = k.path(6.6, 2.95)
        for (y, z), (Y, Z) in zip(pts, pts[1:]):
            k.face(k.iv, (x1 - .9, y, z + 4.7), (x1 - .9, Y, Z + 4.7), (x1 - 2.6, Y, Z + 4.7), (x1 - 2.6, y, z + 4.7))
        inner = x1 - 2.75
        k.arch(k.b, inner, 0, 0, 4.45, 3.1, 1.75, 5.2, .5, 9, k.w, True, True)
        for s in (-1, 1):
            slab(k.b, inner - .25, inner + .25, *sorted((s * 2.225, s * 3.4)), 0, 5.2)
        slab(k.w, inner - .2, inner + .29, -3.3, 3.3, 5.14, 5.26)
        slab(k.a, inner - .25, inner + .1, -3.4, 3.4, 5.2, 8.6)
        k.arch(k.b, inner + .16, 0, 5.4, 1.9, 1.15, .7, 2.3, .14, 7, k.w, True, True)
        for s in (-1, 1):
            slab(k.b, inner + .09, inner + .23, *sorted((s * .95, s * 3.3)), 5.4, 7.7)
            k.lat(k.w, inner + .3, s * 2.35, 0, [(.10, 0), (.13, .15), (.09, .28), (.08, 2.7), (.14, 2.9), (.10, 3.05)], 12)
        # spandrels: a sunk field framed in marble, with a lotus boss each side
        j = len(k.F)
        k.frame(k.w, 0, 0, 0, 7.5, 9.02, .11, .05)                  # its lower bar lies under the road
        k.rot(j, x1 + .02, 0, math.pi / 2, -.12)
        for s in (-1, 1):
            j = len(k.F)
            k.lat(k.w, 0, 0, 0, [(.42, 0), (.44, .04), (.34, .07), (.30, .05), (.16, .10), (0, .13)], 24, .07)
            k.F[j:] = [tuple((x1 + z, s * 2.55 + x, 7.45 + y) for x, y, z in f) for f in k.F[j:]]
        slab(k.b, x1 - 1.1, x1 + .03, -4.7, 4.7, 9.4, 9.62)
        slab(k.w, x1 - 1.1, x1 + .06, -4.7, 4.7, 9.62, 9.70)
        slab(k.b, x1 - 1.1, x1 + .01, -4.7, 4.7, 9.70, 10.0)
        for i in range(9):
            k.batt(k.b, x1 - .2, (i - 4) * 1.03, 10.0, 1.15, .9, .3, True)
        slab(k.iv, x0, x1 - 1.0, -4.8, 4.8, 8.6, 9.05)              # roof
        # The passage behind: a pointed barrel in white plaster, guard benches along both sides.
        pts = k.path(4.45, 1.75)                                    # it rises towards the square, clear of the cusps of the arch
        for (y, z), (Y, Z) in zip(pts, pts[1:]):
            k.face(k.iv, (x0, y, z + 3.1), (inner, y, z * 1.25 + 3.1), (inner, Y, Z * 1.25 + 3.1), (x0, Y, Z + 3.1))
        for s in (-1, 1):
            slab(k.iv, x0, inner, *sorted((s * 2.20, s * 2.24)), 0, 3.1)
            slab(k.b, x0 + .4, inner - .5, *sorted((s * 1.72, s * 2.25)), 0, .45)
            slab(k.c, x0, inner, *sorted((s * 2.17, s * 2.21)), .45, 1.15)
        slab(k.iv, x0 - .02, x0 + .1, -WALL - .1, -2.2, 0, 10.7)    # the end wall of the bazaar street round the passage mouth
        slab(k.iv, x0 - .02, x0 + .1, 2.2, WALL + .1, 0, 10.7)
        k.arch(k.iv, x0 + .04, 0, 0, 4.45, 3.1, 1.75, 10.7, .12, 0, k.c, True, True)
    b.put('Bazaar | portal', 0, 0, ROAD, col='Covered bazaar/Portal', part='2b', sure='B')


def build(b):
    stock = goods(b)
    lime = stock['Lime wash']
    line, fresco = stock.get('Maroon line') or stock.get('Ochre line'), stock['Court painting']
    court_walls(b, [lime, line, fresco, T.material('Agra')])
    earth = next((m for m in bpy.data.materials if m.name.startswith('QM5 Trodden earth')), None) or T.material('Loam')
    street_floor(b, earth)
    shell(b)
    portal(b)
    lamp = bpy.data.lights.new(T.PREFIX + 'Vault daylight', 'AREA')   # soft daylight in the vault, as before
    lamp.shape, lamp.size, lamp.size_y, lamp.energy, lamp.color = 'RECTANGLE', 3.6, 3.4, P5['DAYLIGHT'], (.74, .87, 1.)
    for x in NEW:
        ob = b.add(lamp, Matrix.Translation((x, 0, 7.4 + ROAD)), 'Covered bazaar/Lamps', '2', 'D')
        ob.visible_camera = ob.visible_glossy = False


VIEWS = {
    'street': ((20, 0, 1.8), (60, 0, 3.2), 26), 'shop': ((35.2, -2.6, 1.9), (36.4, 5, 2.2), 24), 'court': ((52.5, -5.5, 1.8), (62, 6, 4.6), 20),
    'court_top': ((50, -26, 34), (59, 0, 4), 30), 'portal': ((138, 14, .7), (108, 0, 4.4), 30), 'side': ((70, 42, 4), (62, 10, 4), 26), 'above': ((150, -60, 45), (62, 0, 3), 32),
}
