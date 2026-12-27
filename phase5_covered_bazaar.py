"""Qila Mubarak, phase 5: the covered bazaar (Chhatta Chowk) about 1670, with its shops open and the court in residence.

Run it from Blender's Text Editor (Alt+P) with the fort file open, or headless:
    blender -b "Qila Mubarak - Pavilions.blend" -P phase5_covered_bazaar.py
Order: phase 1, 2, 3, this one, then phase 4 to render. It also works alone. For phase 4's EXPORT take this one off first
(MODE = 'REVERT'): the export knows phases 1 to 3 only. Building takes a few minutes, most of it for sculpting the figures.

What it adds, and how to undo it
  Building   White lime fronts with nine-lobed arches, steps and plinth, the ribbed and painted vault, niches and doors
             inside the shops, the painted faces of the open court, trodden earth on the street.
  Shops      32 of them, 20 trades, each with its own stock: about 80 kinds of things, sized after dated museum pieces.
  People     None for now: the plain "SM_Attendant" figures stay exactly as they are. With PEOPLE = True shopkeepers, customers
             and passers-by from 14 sculpted poses take their place.
  Light      One soft white lamp to a bay (DAYLIGHT below) against the orange of the lamps that were there.
  Undo       Set MODE = 'REVERT' and run again. Running 'APPLY' twice does not stack anything.

An existing object is only ever given one more modifier, which shows new geometry, a new paint or nothing in its place.
Its mesh, transform, animation, collection and other modifiers stay as they are, and REVERT takes the modifier off again.
Everything that repeats shares one mesh. The file is never saved.
Written for Blender 5.x and tested on 5.3.1. World axes: metres, +X east to the river, +Y north along the palace, +Z up.

How sure the details are
  Written down   A roofed street of shops on two storeys with an open court in its middle, plinth about 4 feet high (Carr
                 Stephen 1876). Bernier (1660s): the long vaulted street of shops, fruit laid out with grapes in cotton,
                 cotton mattresses with white sheets and bolsters, shops that keep fine stock out of sight in a store.
                 The court was away from November 1669 to November 1671, so a full bazaar means just before or after.
  Measured       Painting on white lime found under later coats in 2017, from photographs, so sizes can be 10 % off and its
                 exact date is open. Vessels, arms, boxes, book and scales: published sizes of dated museum pieces.
  Pictured       How goods were laid out and traders dressed: Mughal and Deccan bazaar paintings of the 1600s.
  Supposed       Which trade had which shop. No source of the time lists them; "silks, brocades, velvets, gold, silver,
                 jewels" comes from the modern sign at the gate. Also shutters, earth on the street, all persons shown.
  Left out       The later lattice wall at the east end, so that the view to the audience hall stays open.
"""
import math
import random
import time
from functools import lru_cache

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

MODE = 'APPLY'             # 'APPLY' or 'REVERT'
PEOPLE = False             # True also swaps the plain figures for sculpted people
DAYLIGHT = 170.            # watts of soft white light over each bay
FLAME = 26.                # watts of the second oil lamp in each shop
SEED = 1670
KEEP = 'qm5_made'          # scene property that points at everything this script added
TAG = 'QM5'
PREFIX = TAG + ' '         # every datablock and modifier this script makes starts with this
UV = 'Pattern'

# ---------------------------------------------------------------- materials

class Val:
    """A float socket that supports arithmetic, so shader maths reads like maths."""
    def __init__(self, g, sock):
        self.g, self.sock = g, sock

    def __add__(self, o): return self.g.math('ADD', self, o)
    def __sub__(self, o): return self.g.math('SUBTRACT', self, o)
    def __mul__(self, o): return self.g.math('MULTIPLY', self, o)
    __radd__, __rmul__ = __add__, __mul__


class Graph:
    def __init__(self, tree):
        self.tree, self.made = tree, []
        tree.nodes.clear()

    def node(self, kind, ins=(), **props):
        n = self.tree.nodes.new(kind if kind.startswith(('Geometry', 'NodeGroup', 'Function')) else 'ShaderNode' + kind)
        self.made.append(n)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in dict(ins).items():
            self.put(n.inputs[k], v)
        return n

    def put(self, sock, v):
        v = v.sock if isinstance(v, Val) else v
        if isinstance(v, bpy.types.NodeSocket):
            self.tree.links.new(v, sock)
        elif hasattr(v, '__len__') and hasattr(sock.default_value, '__len__') and len(sock.default_value) == 4 and len(v) == 3:
            sock.default_value = (*v, 1)
        else:
            sock.default_value = v

    def val(self, sock): return Val(self, sock)
    def math(self, op, a, b=0., c=0.): return self.val(self.node('Math', {0: a, 1: b, 2: c}, operation=op).outputs[0])

    def ease(self, x, lo, hi, a=0., b=1.):
        return self.val(self.node('MapRange', {0: x, 1: lo, 2: hi, 3: a, 4: b}, interpolation_type='SMOOTHSTEP').outputs[0])

    def mix(self, f, a, b, blend='MIX'):
        n = self.node('Mix', data_type='RGBA', clamp_factor=True, blend_type=blend)
        for key, v in (('Factor_Float', f), ('A_Color', a), ('B_Color', b)):         # visible names repeat for every data type
            self.put(next(s for s in n.inputs if s.identifier == key), v)
        return next(s for s in n.outputs if s.identifier == 'Result_Color')

    def noise(self, v, scale=1., detail=2., rough=.5):
        return self.val(self.node('TexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Roughness': rough}).outputs[0])

    def tidy(self):
        """Lay nodes out by distance from the output."""
        depth, rows = {}, {}
        def walk(n, d):
            if depth.get(n, -1) < d:
                depth[n] = d
                for s in n.inputs:
                    for l in s.links:
                        walk(l.from_node, d + 1)
        for n in self.made:
            if not any(s.is_linked for s in n.outputs):
                walk(n, 0)
        for n in self.made:
            d = depth.get(n, 0)
            n.location, n.hide = (-d * 190, -rows.get(d, 0) * 46), True
            rows[d] = rows.get(d, 0) + 1


def lin(c): return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


class Mats:
    """Makes every material once. Colours are given as seen on a screen."""
    def __init__(self, seed):
        self.rng, self.made, self.pictures = random.Random(seed), {}, {}

    def picture(self, name, draw, colour=True):
        if name not in self.pictures:
            p = draw()
            self.pictures[name] = p.image(name, colour), p.wide, p.high
        return self.pictures[name]

    def new(self, name, build):
        if name not in self.made:
            m = bpy.data.materials.new(PREFIX + name)
            g = Graph(m.node_tree)
            shader = build(g)
            g.node('OutputMaterial', {0: shader.outputs[0]})
            g.tidy()
            self.made[name] = m
        return self.made[name]

    @staticmethod
    def look(g, picture, sx, sy, at=(0, 0)):
        uv = g.node('UVMap', uv_map=UV).outputs[0]
        m = g.node('Mapping', {'Vector': uv, 'Location': (*at, 0), 'Scale': (sx, sy, 1)}).outputs[0]
        return g.node('TexImage', {0: m}, image=picture).outputs[0]

    @staticmethod
    def vary(g, colour, amount=.16):
        """Every copy of an object a little lighter or darker."""
        r = g.val(g.node('ObjectInfo').outputs['Random'])
        return g.node('HueSaturation', {'Color': colour, 'Value': g.math('MULTIPLY_ADD', r, amount * 2, 1 - amount), 'Hue': g.math('MULTIPLY_ADD', r, .012, .494)}).outputs[0]

    @staticmethod
    def bump(g, height, strength=.3, distance=.002):
        return g.node('Bump', {'Height': height, 'Strength': strength, 'Distance': distance}).outputs[0]

    def plain(self, name, colour, rough=.6, metal=0., mottle=.12, scale=14., grit=0., **more):
        def build(g):
            p = g.node('TexCoord').outputs['Object']
            n = g.noise(p, scale, 4., .6)
            c = lin(colour)
            ins = {'Base Color': self.vary(g, g.mix(n, tuple(v * (1 - mottle * 1.6) for v in c), tuple(min(1, v * (1 + mottle)) for v in c)), .08),
                   'Roughness': g.ease(n, .25, .75, rough * .85, min(1, rough * 1.15)), 'Metallic': metal, **more}
            if grit:
                ins['Normal'] = self.bump(g, g.noise(p, 90., 3., .6), grit, .003)
            return g.node('BsdfPrincipled', ins)
        return self.new(name, build)

    def lime(self, name, tone=(.80, .755, .68)):
        """Polished lime plaster: hairline patches, yellowed where hands and backs rub, dusty at the foot of a wall."""
        def build(g):
            geo = g.node('NewGeometry').outputs
            p, z = geo['Position'], g.val(g.node('SeparateXYZ', {0: geo['Position']}).outputs[2])
            broad, mid, fine = g.noise(p, .8, 5., .6), g.noise(p, 4.5, 5., .62), g.noise(p, 38., 3., .6)
            col = g.mix(g.ease(broad, .35, .7), lin(tone), lin(tuple(v * .93 for v in tone)))
            col = g.mix(g.ease(mid, .52, .78, 0., .38), col, lin((.70, .61, .48)))
            runs = g.noise(g.node('Mapping', {'Vector': p, 'Scale': (5.5, 5.5, .32)}).outputs[0], 1., 4., .65)       # rain and washing leave upright streaks
            col = g.mix(g.ease(runs, .54, .78, 0., .40), col, lin((.60, .52, .42)))
            rub = g.ease(z, .95, 1.25, 0., 1.) * g.ease(z, 2.35, 1.7, 0., 1.) * g.ease(mid, .42, .66, 0., .30)              # hands and shoulders
            col = g.mix(rub, col, lin((.60, .49, .36)))
            foot = g.ease(z + mid * .5, .15, .75, .75, 0.)
            col = g.mix(foot, col, lin((.60, .48, .34)))
            edge = g.ease(g.val(g.node('VectorMath', {0: g.node('Bevel', {'Radius': .012}, samples=4).outputs[0], 1: geo['Normal']}, operation='DOT_PRODUCT').outputs['Value']), .97, .75, 0., .35)
            col = g.mix(edge, col, lin((.70, .58, .43)))
            return g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': g.ease(mid, .3, .7, .30, .48) + foot * .4, 'Normal': self.bump(g, broad * 1.2 + mid * .35 + fine * .035, .35, .010)})
        return self.new(name, build)

    def wood(self, name, colour, rough=.55, along=0):
        """Old teak, the grain running along x, or z with along=2."""
        def build(g):
            p = g.node('Mapping', {'Vector': g.node('TexCoord').outputs['Object'], 'Scale': tuple(.07 if i == along else 1. for i in range(3))}).outputs[0]
            rings, pores = g.noise(p, 26., 4., .6), g.noise(p, 160., 2.)
            c = lin(colour)
            col = g.mix(g.ease(rings, .3, .7), tuple(v * .55 for v in c), tuple(min(1, v * 1.25) for v in c))
            return g.node('BsdfPrincipled', {'Base Color': self.vary(g, col, .10), 'Roughness': g.ease(rings, .3, .7, rough * .85, rough * 1.2), 'Normal': self.bump(g, rings * .6 + pores * .4, .35, .0015)})
        return self.new(name, build)

    def metal(self, name, colour, rough=.22, chased=False, dull=(.10, .07, .05)):
        def build(g):
            p = g.node('TexCoord').outputs['Object']
            wear, fine = g.noise(p, 11., 5., .65), g.noise(p, 60., 3.)
            tarnish = g.ease(wear, .50, .74, 0., .55)
            colour_ = g.mix(tarnish, lin(colour), lin(tuple(v * .55 for v in colour)))
            ins = {'Metallic': 1.}
            if chased:
                cut = g.val(g.node('RGBToBW', {0: self.look(g, self.picture('Chasing', lambda: chasing(self.rng), False)[0], 1, 1)}).outputs[0])
                colour_ = g.mix(cut, lin(dull), colour_)
                ins['Normal'] = self.bump(g, cut, .35, .0012)
            else:
                ins['Normal'] = self.bump(g, g.noise(p, 24., 2.), .10, .003)            # hammer marks
            return g.node('BsdfPrincipled', {**ins, 'Base Color': self.vary(g, colour_, .07), 'Roughness': g.ease(fine, .3, .7, rough, rough * 1.5) + tarnish * .25})
        return self.new(name, build)

    def cloth(self, name, weave, ground, a=(.6, .1, .1), b=(.2, .3, .15), c=(.80, .60, .28), gold=True, sheen=.35, rough=.8, silk=0.):
        """weave: name and painter of a mask picture, or None for plain cloth. c is gold thread, or a third dye when gold is off."""
        def build(g):
            p = g.node('TexCoord').outputs['Object']
            base, metal, shine = lin(ground), 0., rough
            if weave:
                im, wide, high = self.picture(weave[0], lambda: weave[1](self.rng), False)
                ink = g.node('SeparateColor', {0: self.look(g, im, 1 / wide, 1 / high)}).outputs
                base = g.mix(ink[2], g.mix(ink[1], g.mix(ink[0], base, lin(a)), lin(b)), lin(c))
                if gold:
                    metal = g.val(ink[2]) * .85
                    shine = g.math('MULTIPLY_ADD', ink[2], .34 - rough, rough)
            soil = g.noise(p, 5., 3.)
            hang = g.node('Mapping', {'Vector': p, 'Scale': (1., 1., .38)}).outputs[0]                       # creases: sharp ridges that mostly run downwards
            crease = g.math('ABSOLUTE', g.noise(hang, 9., 2., .5) - .5) + g.math('ABSOLUTE', g.noise(hang, 24., 2., .5) - .5) * .45
            folds = g.node('Bump', {'Height': g.noise(p, 420., 2.), 'Strength': .22, 'Distance': .0006, 'Normal': self.bump(g, crease, .75, .013)}).outputs[0]
            base = g.mix(g.ease(soil, .35, .8, 0., .16), base, lin(tuple(v * .72 for v in ground)))
            return g.node('BsdfPrincipled', {'Base Color': self.vary(g, base, .09), 'Metallic': metal, 'Roughness': shine if metal else rough - silk * .35, 'Sheen Weight': sheen, 'Sheen Roughness': .4,
                                             'Sheen Tint': lin(tuple(min(1, v * 1.1 + .08) for v in ground)), 'Normal': folds})
        return self.new(name, build)

    def painted(self, name, draw, sx=None, sy=None, rough=.42, relief=.0, soil=.10, **more):
        """A picture on a surface. sx, sy: repeats per unit of pattern coordinate, by default once per width and height of the picture."""
        def build(g):
            im, wide, high = self.picture(name, draw)
            col = self.look(g, im, 1 / wide if sx is None else sx, 1 / high if sy is None else sy)
            p = g.node('NewGeometry').outputs['Position']
            age = g.noise(p, 1.7, 5., .62)
            col = g.mix(g.ease(age, .42, .75, 0., soil), col, (.30, .24, .17))
            if sx is None:                                                       # on a wall: the same upright streaks as the lime
                runs = g.noise(g.node('Mapping', {'Vector': p, 'Scale': (5.5, 5.5, .32)}).outputs[0], 1., 4., .65)
                col = g.mix(g.ease(runs, .54, .78, 0., .34), col, lin((.60, .52, .42)))
            ins = {'Base Color': col, 'Roughness': g.ease(age, .3, .7, rough * .85, rough * 1.3), **more}
            fine = g.noise(p, 9., 3.) * .6 + g.noise(p, 70., 2.) * .1
            ins['Normal'] = self.bump(g, fine + g.val(g.node('RGBToBW', {0: col}).outputs[0]) * relief if relief else fine, .35, .004)
            return g.node('BsdfPrincipled', ins)
        return self.new(name, build)

    def inlay(self, name, ground, bright):
        """Blackened alloy with bright metal let in where the chasing picture is dark."""
        def build(g):
            cut = g.val(g.node('RGBToBW', {0: self.look(g, self.picture('Chasing', lambda: chasing(self.rng), False)[0], 1, 1)}).outputs[0])
            on = g.ease(cut, .75, .45)
            return g.node('BsdfPrincipled', {'Base Color': g.mix(on, lin(ground), lin(bright)), 'Metallic': on * .9 + .1, 'Roughness': on * -.30 + .55})
        return self.new(name, build)

    def crust(self, name):
        def build(g):
            p = g.node('TexCoord').outputs['Object']
            broad, spots = g.noise(p, 22., 4., .6), g.noise(p, 75., 3., .6)
            col = g.mix(g.ease(broad, .35, .7), lin((.86, .70, .46)), lin((.68, .42, .20)))
            col = g.mix(g.ease(spots, .62, .72, 0., .8), col, lin((.28, .14, .07)))
            return g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': .75, 'Normal': self.bump(g, broad + spots * .5, .5, .004)})
        return self.new(name, build)

    def skin(self, name, colour):
        def build(g):
            p = g.node('TexCoord').outputs['Object']
            c = lin(colour)
            n = g.noise(p, 16., 4., .6)
            col = g.mix(n, tuple(v * .72 for v in c), (min(1, c[0] * 1.22), c[1] * 1.08, c[2] * 1.02))
            return g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': g.ease(g.noise(p, 40., 2.), .3, .7, .42, .58), 'Subsurface Weight': .18, 'Subsurface Radius': (1., .35, .2), 'Subsurface Scale': .006,
                                             'Normal': self.bump(g, g.noise(p, 330., 3.), .20, .0006)})
        return self.new(name, build)

    def glass(self, name, colour, rough=.06):
        def build(g):
            p = g.node('TexCoord').outputs['Object']
            return g.node('BsdfPrincipled', {'Base Color': self.vary(g, lin(colour), .12), 'Roughness': rough, 'Transmission Weight': 1., 'IOR': 1.5, 'Normal': self.bump(g, g.noise(p, 28., 2.), .12, .003)})
        return self.new(name, build)

    def wicker(self, name, colour, sx=26, sy=5):
        def build(g):
            h = g.val(g.node('RGBToBW', {0: self.look(g, self.picture('Basket weave', wicker, False)[0], sx / 4, sy)}).outputs[0])
            c, n = lin(colour), g.noise(g.node('TexCoord').outputs['Object'], 40., 3.)
            col = g.mix(h, tuple(v * .22 for v in c), g.mix(n, tuple(v * .75 for v in c), tuple(min(1, v * 1.2) for v in c)))
            return g.node('BsdfPrincipled', {'Base Color': self.vary(g, col), 'Roughness': .72, 'Normal': self.bump(g, h, .9, .005)})
        return self.new(name, build)

    def earth(self, name):
        def build(g):
            p = g.node('NewGeometry').outputs['Position']
            broad, mid, fine = g.noise(p, .55, 5., .6), g.noise(p, 5., 4., .6), g.noise(p, 140., 3., .7)
            im = self.picture('Footprints', lambda: draw_prints(self.rng), False)[0]
            print_ = g.val(g.node('RGBToBW', {0: self.look(g, im, 1 / 3, 1 / 3)}).outputs[0])
            col = g.mix(g.ease(broad, .3, .7), lin((.53, .43, .31)), lin((.65, .55, .41)))
            col = g.mix(g.ease(mid, .45, .8, 0., .45), col, lin((.44, .34, .24)))
            col = g.mix(g.ease(fine, .5, .75, 0., .5), col, lin((.73, .65, .52)))
            col = g.mix(g.ease(print_, .5, .32, 0., .16), col, lin((.40, .31, .22)))
            h = print_ * 1. + fine * .06 + mid * .12
            return g.node('BsdfPrincipled', {'Base Color': col, 'Roughness': .93, 'Normal': self.bump(g, h, .8, .035)})
        return self.new(name, build)

# ---------------------------------------------------------------- turned, bent and folded forms

def curve(pts, n=8, closed=False):
    """A smooth line through the points (Catmull-Rom), n steps between two of them. Repeat a point for a sharp corner."""
    p = np.array(pts, float)
    m = len(p)
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] if closed else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        if np.allclose(b, c):
            continue
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1:])
    return np.concatenate(out)


class Form:
    """Collects surfaces that carry pattern coordinates: metres on sheets, 0 to 1 around and up turned pieces."""
    def __init__(self, *mats):
        self.mats, self.v, self.uv, self.f, self.slot, self.n = mats, [], [], [], [], 0

    def sheet(self, p, slot=0, around=False, loop=False, uv=None, flip=False, keep=None):
        """Skin a grid of points p[rows, columns, 3]. around joins the last column to the first, loop the last row."""
        p = np.asarray(p, float)
        r, c = p.shape[:2]
        if uv is None:
            du = np.linalg.norm(np.diff(p, axis=1, append=p[:, :1] if around else p[:, -1:]), axis=2).mean(0)
            dv = np.linalg.norm(np.diff(p, axis=0), axis=2).mean(1)
            uv = np.stack(np.meshgrid(np.concatenate(([0], np.cumsum(du)[:-1])), np.concatenate(([0], np.cumsum(dv)))), 2)
        i, j = np.meshgrid(np.arange(r if loop else r - 1), np.arange(c if around else c - 1), indexing='ij')
        a, b, d, e = i * c + j, i * c + (j + 1) % c, (i + 1) % r * c + (j + 1) % c, (i + 1) % r * c + j
        q = np.stack([a, b, d, e], 2).reshape(-1, 4) + self.n
        if keep is not None:
            q = q[np.broadcast_to(keep, a.shape).ravel()]
        self.f += (q[:, ::-1] if flip else q).tolist()
        self.slot += [slot] * len(q)
        self.v.append(p.reshape(-1, 3))
        self.uv.append(np.asarray(uv, float).reshape(-1, 2))
        self.n += r * c
        return self

    def turn(self, profile, at=(0, 0, 0), slot=0, n=40, steps=6, flute=None):
        """Spin a smooth (radius, height) profile. flute(angle, t) scales the radius, for gadroons and lobes."""
        p = curve(profile, steps)
        p[:, 0] = np.maximum(p[:, 0], 0)
        a = np.arange(n + 1) * math.tau / n                              # the last column lies on the first, so that a pattern closes
        r = p[:, :1] * (flute(a[None], np.linspace(0, 1, len(p))[:, None]) if flute else np.ones((1, n + 1)))
        g = np.stack([at[0] + r * np.cos(a), at[1] + r * np.sin(a), at[2] + np.repeat(p[:, 1:], n + 1, 1)], 2)
        run = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))))
        return self.sheet(g, slot, uv=np.stack(np.broadcast_arrays(a[None] / math.tau, run[:, None] / run[-1]), 2))

    def tube(self, path, r, slot=0, n=8, steps=4, shape=None):
        """A bent rod through the points. r is a radius or one per point; the ends are closed."""
        p = curve(path, steps) if steps > 1 else np.array(path, float)
        r = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r) if hasattr(r, '__len__') else np.full(len(p), r)
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        side = np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < .9 else (1, 0, 0))
        rows, a = [], np.arange(n) * math.tau / n
        for q, w, k in zip(p, t, r):
            side = side - w * side.dot(w)
            side /= np.linalg.norm(side)
            up = np.cross(w, side)
            rows.append(q + k * (np.cos(a)[:, None] * side + np.sin(a)[:, None] * up * (shape or 1)))
        rows = [np.repeat(p[:1], n, 0), *rows, np.repeat(p[-1:], n, 0)]
        return self.sheet(rows, slot, True, flip=True)

    def block(self, lo, hi, slot=0, r=.004):
        """A box with rounded edges and corners."""
        lo, hi = np.array(lo, float), np.array(hi, float)
        r = min(r, (hi - lo).min() * .45)
        x0, y0, x1, y1 = lo[0], lo[1], hi[0], hi[1]
        def ring(d, z):
            pts = []
            for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)):
                for k in range(3):
                    b = (a + k / 2) * math.pi / 2
                    pts.append((cx + (r - d) * math.cos(b), cy + (r - d) * math.sin(b), z))
            return pts
        rows = [ring(r, lo[2])] + [ring(r - r * math.sin(b), lo[2] + r - r * math.cos(b)) for b in (.5, 1., math.pi / 2)]
        rows += [ring(r - r * math.cos(b), hi[2] - r + r * math.sin(b)) for b in (0, .57, 1.07)] + [ring(r, hi[2])]
        rows = [np.repeat([[(x0 + x1) / 2, (y0 + y1) / 2, lo[2]]], 12, 0), *rows, np.repeat([[(x0 + x1) / 2, (y0 + y1) / 2, hi[2]]], 12, 0)]
        return self.sheet(rows, slot, True)

    def rose_head(self):
        """A small full rose, one unit across."""
        for r, z, turn in ((1., 0, 0), (.72, .22, .6), (.42, .38, 1.2)):
            self.turn([(0, z), (r * .55, z + .08), (r, z + .50), (r * .92, z + .66), (r * .60, z + .40), (0, z + .30)], n=15, steps=2, flute=lambda a, t, turn=turn: 1 + .16 * np.cos((a + turn) * 5) * (t > .3))
        return self

    def put(self, other, at=None, slots=None):
        """Add a copy of another form, moved by a matrix."""
        if other.n:
            m = np.array(at if at is not None else Matrix.Identity(4), float)
            self.v += [v @ m[:3, :3].T + m[:3, 3] for v in other.v]
            self.uv += other.uv
            self.f += [[i + self.n for i in f] for f in other.f]
            self.slot += [slots[s] if slots else s for s in other.slot]
            self.n += other.n
        return self

    def mesh(self, name, angle=40.):
        me = bpy.data.meshes.new(PREFIX + name)
        v = np.concatenate(self.v)
        key, back = np.unique(np.round(v, 5), axis=0, return_inverse=True)       # weld seams, keep the pattern per corner
        back = back.reshape(-1)
        faces, slots, uvs, uv = [], [], [], np.concatenate(self.uv)
        for f, s in zip(self.f, self.slot):
            g, h = [], []
            for i in f:
                if back[i] not in g:
                    g.append(int(back[i]))
                    h.append(i)
            if len(g) > 2:
                faces.append(g)
                slots.append(s)
                uvs += h
        first = np.full(len(key), -1)
        first[back[::-1]] = np.arange(len(v))[::-1]
        me.from_pydata(v[first].tolist(), [], faces)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', slots)
        me.polygons.foreach_set('use_smooth', [True] * len(faces))
        me.uv_layers.new(name=UV).data.foreach_set('uv', uv[uvs].ravel().astype(np.float32))
        me.update()
        bm = bmesh.new()                                         # one winding for every connected piece
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.set_sharp_from_angle(angle=math.radians(angle))
        return me


def ribbon(line, half, x0, x1, rng, form, slot=0, cross=10, sway=.004):
    """Cloth seen edge on: a (y, z) line with a thickness, drawn out along x with a little sway."""
    line = np.array(line, float)
    t = np.gradient(line, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.stack([-t[:, 1], t[:, 0]], 1) * half
    ring = np.concatenate([line + n, line[::-1] - n[::-1]])
    run = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
    run = np.concatenate([run, run[::-1]])
    x = np.linspace(x0, x1, cross)
    phase = rng.uniform(0, 9)
    def wave(x, y, z): return sway * (np.sin(x * 9 + phase + y * 4) + .6 * np.sin(x * 23 + phase * 2 + z * 9))
    rows = [np.stack([np.full(len(ring), a) + (sway * .8 * np.sin(run * 40 + phase) if i in (0, cross - 1) else 0),
                      ring[:, 0] + wave(a, 0, ring[:, 1]) * .5, ring[:, 1] + wave(a, ring[:, 0], 0) * .35], 1) for i, a in enumerate(x)]
    form.sheet(rows, slot, True, uv=np.stack(np.broadcast_arrays(run[None], x[:, None]), 2))
    ends = len(line)                                             # close both ends between the two sides of the cloth
    for row, flip in ((rows[0], False), (rows[-1], True)):
        form.sheet(np.stack([row[:ends], row[ends:][::-1]]), slot, uv=np.stack([np.stack([run[:ends], np.full(ends, x0)], 1)] * 2), flip=flip)
    return form


def folded(w, d, layers, rng, thick=.0055, slot=0, form=None, mats=()):
    """A folded length of cloth: one strip laid to and fro, round folds in front and behind."""
    form = form or Form(*mats)
    line, z = [], thick * .5
    for i in range(layers):
        a, b = -d / 2 + rng.uniform(-.006, .006), d / 2 + rng.uniform(-.006, .006)
        ys = np.linspace(a, b, 7) if i % 2 == 0 else np.linspace(b, a, 7)
        line += [(y, z + .0012 * math.sin(y * 31 + i)) for y in ys]
        if i < layers - 1:
            s = 1 if i % 2 == 0 else -1
            line += [(ys[-1] + s * thick * .62 * math.sin(k * math.pi / 4), z + thick * .56 * (1 - math.cos(k * math.pi / 4))) for k in (1, 2, 3)]
        z += thick * 1.12
    return ribbon(line, thick * .44, -w / 2, w / 2, rng, form, slot)


def bolt(w, r, rng, thick=.0045, tail=0., slot=0, core=None, form=None, mats=()):
    """A roll of cloth with its spiral showing at the ends and, with tail, a loose end lying on the ground."""
    form = form or Form(*mats)
    turns = min(5, max(2, r * .55 / thick))
    a = np.linspace(0, turns * math.tau, int(turns * (26 if r > .04 else 13)))
    rad = r - (turns * math.tau - a) / math.tau * thick * 1.25
    way = a - turns * math.tau - math.pi / 2
    line = np.stack([rad * np.cos(way), r + rad * np.sin(way)], 1)
    if tail:
        line = np.concatenate([line, [(s * tail, thick * .5 + .004 * math.sin(s * 7)) for s in np.linspace(.12, 1, 8)]])
    ribbon(line, thick * .46, -w / 2, w / 2, rng, form, slot, 10 if r > .04 else 4)
    inner = r - turns * thick * 1.25
    form.tube([(-w / 2 - .004, 0, r), (w / 2 + .004, 0, r)], inner, slot if core is None else core, 20 if r > .04 else 9, 1)
    return form

# ---------------------------------------------------------------- sculpting: soft forms as distance fields

def lerp(a, b, t): return a + (b - a) * t


def smooth(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def grain(x, y, z=0., seed=0):
    """Smooth random field from -1 to 1 with features about 1 unit wide."""
    x, y, z = np.broadcast_arrays(*(np.asarray(c, np.float32) for c in (x, y, z)))
    i, j, k = (np.floor(c).astype(np.int32) for c in (x, y, z))
    f, g, h = (c - np.floor(c) for c in (x, y, z))
    f, g, h = (c * c * (3 - 2 * c) for c in (f, g, h))
    def at(a, b, c):
        n = (a * 374761393 + b * 668265263 + c * 1274126177 + seed * 974711) & 0x7fffffff
        n = ((n ^ (n >> 13)) * 1103515245) & 0x7fffffff
        return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    i, j, k = (c.astype(np.int64) for c in (i, j, k))
    return lerp(lerp(lerp(at(i, j, k), at(i + 1, j, k), f), lerp(at(i, j + 1, k), at(i + 1, j + 1, k), f), g),
                lerp(lerp(at(i, j, k + 1), at(i + 1, j, k + 1), f), lerp(at(i, j + 1, k + 1), at(i + 1, j + 1, k + 1), f), g), h).astype(np.float32)


class Clay:
    """A lump of clay in a box: add and cut round shapes that blend into each other, then turn it into a mesh."""
    def __init__(self, lo, hi, h):
        self.lo, self.h = np.array(lo, np.float32), h
        self.n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1
        self.d = np.full(self.n, .2, np.float32)

    def grid(self, box=None):
        a, b = box or ((0, 0, 0), self.n)
        return [(self.lo[i] + self.h * np.arange(a[i], b[i], dtype=np.float32)).reshape([-1 if j == i else 1 for j in range(3)]) for i in range(3)]

    def part(self, lo, hi, dist, k=0., cut=False):
        """Blend dist(x, y, z) into the clay inside a box. k is the width of the blend, cut takes away instead."""
        pad = k + 4 * self.h + .012
        a = np.clip(np.floor((np.array(lo) - pad - self.lo) / self.h).astype(int), 0, self.n)
        b = np.clip(np.ceil((np.array(hi) + pad - self.lo) / self.h).astype(int) + 1, 0, self.n)
        if (b <= a).any():
            return self
        s = tuple(slice(p, q) for p, q in zip(a, b))
        new, old = dist(*self.grid((a, b))), self.d[s]
        new = -new if cut else new
        m = np.maximum(k - np.abs(new - old), 0) / k if k else 0.
        m = m * m * k * .25
        out = np.maximum(new, old) + m if cut else np.minimum(new, old) - m
        self.d[s] = out
        return self

    def ball(self, at, r, k=0., cut=False, turn=None):
        """An ellipsoid with radii r, turned by a Matrix or Euler angles."""
        r = np.array([r] * 3 if np.isscalar(r) else r, np.float32)
        m = np.array(Euler(turn).to_matrix() if turn else Matrix.Identity(3), np.float32)
        def dist(x, y, z):
            p = [x - at[0], y - at[1], z - at[2]]
            q = [m[0, i] * p[0] + m[1, i] * p[1] + m[2, i] * p[2] for i in range(3)]
            a = np.sqrt(sum((c / s) ** 2 for c, s in zip(q, r)))
            b = np.sqrt(sum((c / s ** 2) ** 2 for c, s in zip(q, r)))
            return a * (a - 1) / np.maximum(b, 1e-6)
        big = float(r.max()) if turn else r
        return self.part(np.array(at) - big, np.array(at) + big, dist, k, cut)

    def limb(self, pts, k=0., cut=False):
        """A chain of cones with round ends through (x, y, z, radius) points."""
        for p, q in zip(pts, pts[1:]):
            a, b = np.array(p[:3], np.float32), np.array(q[:3], np.float32)
            ab, L = b - a, max(float(((b - a) ** 2).sum()), 1e-9)
            def dist(x, y, z, a=a, ab=ab, L=L, r0=p[3], r1=q[3]):
                t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / L, 0, 1)
                return np.sqrt((x - a[0] - ab[0] * t) ** 2 + (y - a[1] - ab[1] * t) ** 2 + (z - a[2] - ab[2] * t) ** 2) - (r0 + (r1 - r0) * t)
            r = max(p[3], q[3])
            self.part(np.minimum(a, b) - r, np.maximum(a, b) + r, dist, k, cut)
        return self

    def push(self, f, near=.024):
        """Raise or lower the surface by f(x, y, z) metres. Only looks at the clay close to the surface."""
        where = np.nonzero(np.abs(self.d) < near)
        self.d[where] -= np.asarray(f(*(c.ravel()[i] for c, i in zip(self.grid(), where))), np.float32)
        return self

    def keep(self, f):
        """Cut away everything where f(x, y, z) is positive."""
        self.d = np.maximum(self.d, np.broadcast_to(f(*self.grid()), self.d.shape).astype(np.float32))
        return self

    def ridge(self, pts, high, wide):
        """Raise a seam or ribbon on the front of the body along a line of (x, z) points."""
        p = np.array(pts, np.float32)
        def f(x, y, z):
            far = np.full(x.shape, 9., np.float32)
            for a, b in zip(p, p[1:]):
                ab = b - a
                t = np.clip(((x - a[0]) * ab[0] + (z - a[1]) * ab[1]) / (ab @ ab), 0, 1)
                far = np.minimum(far, np.hypot(x - a[0] - ab[0] * t, z - a[1] - ab[1] * t))
            return high * smooth(far, wide, wide * .45) * (y < .01)
        return self.push(f)

    def mesh(self, adaptivity=.02):
        """(points, faces) with the outside facing out."""
        import openvdb                                          # ships with Blender
        d = self.d
        for ax in range(3):                                     # a closed skin even where the clay leaves its box
            for end in (0, -1):
                s = [slice(None)] * 3
                s[ax] = end
                d[tuple(s)] = np.maximum(d[tuple(s)], self.h * .5)
        g = openvdb.FloatGrid()
        g.copyFromArray(d)
        g.transform = openvdb.createLinearTransform(self.h)
        v, tri, quad = g.convertToPolygons(isovalue=0., adaptivity=adaptivity)
        v = v + self.lo
        tri, quad = tri.astype(int), quad.astype(int)
        t = np.concatenate([tri, quad[:, :3], quad[:, [0, 2, 3]]]) if len(quad) else tri
        if np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() < 0:
            tri, quad = tri[:, ::-1], quad[:, ::-1]
        return v, [tuple(f) for f in tri.tolist()] + [tuple(f) for f in quad.tolist()]

# ---------------------------------------------------------------- people

class Body:
    """Collects sculpted parts into one mesh. Each part has a material slot and pattern coordinates in metres."""
    def __init__(self):
        self.v, self.f, self.slot, self.uv, self.n = [], [], [], [], 0

    def add(self, mesh, slot, at=None, uv=None):
        v, f = mesh
        w = np.asarray(uv(*v.T) if uv else np.stack([np.arctan2(v[:, 0], -v[:, 1]) * .16, v[:, 2]], 1), np.float32)
        if at is not None:
            m = np.array(at, np.float32)
            v = v @ m[:3, :3].T + m[:3, 3]
        self.v.append(v)
        self.uv.append(w.reshape(-1, 2))
        self.f += [tuple(i + self.n for i in p) for p in f]
        self.slot += [slot] * len(f)
        self.n += len(v)
        return self

    def mesh(self, name, mats, faces=None):
        """faces: thin the mesh out to about so many, where it is flattest first."""
        me = bpy.data.meshes.new(PREFIX + name)
        me.from_pydata(np.concatenate(self.v).tolist(), [], self.f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', self.slot)
        me.polygons.foreach_set('use_smooth', [True] * len(self.f))
        lay = me.uv_layers.new(name=UV)
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get('vertex_index', idx)
        lay.data.foreach_set('uv', np.concatenate(self.uv)[idx].ravel().astype(np.float32))
        me.update()
        if not faces or faces >= len(self.f):
            return me
        ob = bpy.data.objects.new(PREFIX + 'thinning', me)
        try:
            bpy.context.scene.collection.objects.link(ob)
            ob.modifiers.new('thin', 'DECIMATE').ratio = faces / sum(len(p) - 2 for p in self.f)
            thin = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        thin.name = PREFIX + name
        return thin


SKIN, HAIR, EYE, COAT, SASH, WRAP, SHOE, LEGS, IRIS, EXTRA = range(10)


@lru_cache(None)
def sculpt_head(beard='full', nose=1., heavy=0., look=-.004):
    """Head and neck, facing -Y, the centre of the skull at the origin. Returns [(mesh, slot)]."""
    def base(c):
        c.ball((0, .020, .030), (.0745, .093, .082))
        c.ball((0, -.026, -.030), (.0575 + heavy * .006, .060, .080), .03)
        c.limb([(-.047, .004, -.055, .017), (-.020, -.056, -.094, .016), (.020, -.056, -.094, .016), (.047, .004, -.055, .017)], .03)
        c.ball((0, -.068, -.099), (.019, .014, .014), .02)
        for s in (-1, 1):
            c.ball((s * .041, -.054, -.014), (.020 + heavy * .004, .018, .015), .022)
            c.ball((s * .034, -.052, -.050), (.020 + heavy * .008, .018, .024), .03)
        c.limb([(-.046, -.060, .021, .009), (-.020, -.077, .024, .010), (.020, -.077, .024, .010), (.046, -.060, .021, .009)], .014)
        for s in (-1, 1):
            c.ball((s * .031, -.090, .001), (.0165, .016, .0115), .012, cut=True)
        c.limb([(0, .022, -.075, .050), (0, .026, -.205, .050)], .035)
        c.limb([(-.030, .026, -.19, .034), (-.080, .020, -.225, .030)], .03).limb([(.030, .026, -.19, .034), (.080, .020, -.225, .030)], .03)
        return c
    c = base(Clay((-.13, -.135, -.24), (.13, .125, .125), .0021))
    c.limb([(0, -.080, .014, .0068), (0, -.094 - .003 * nose, -.008, .0072), (0, -.1035 - .004 * nose, -.030, .0092)], .011)
    for s in (-1, 1):
        c.ball((s * .0112, -.0925, -.0345), (.0072, .0100, .0068), .005)
        c.ball((s * .0058, -.0985, -.0412), (.0033, .0055, .0035), .003, cut=True)
        c.limb([(s * .017, -.088, -.036, .004), (s * .030, -.076, -.058, .003)], .010, cut=True)
        c.ball((s * .031, -.0665, look + .003), (.0150, .0128, .0118), .004)                    # lids over the eye
        c.limb([(s * .0180, -.0730, look - .0012, .0018), (s * .031, -.0800, look - .0010, .0045), (s * .0440, -.0705, look - .0004, .0018)], .0014, cut=True)
        c.limb([(s * .018, -.078, look + .0115, .0012), (s * .031, -.0815, look + .0135, .0012), (s * .045, -.070, look + .0095, .0012)], .004, cut=True)
        c.ball((s * .0765, .014, -.004), (.0075, .0175, .030), .006, turn=(0, 0, s * .35))
        c.ball((s * .0835, .010, -.002), (.0050, .0100, .018), .004, cut=True, turn=(0, 0, s * .35))
    c.limb([(-.023, -.0745, -.0625, .0030), (-.007, -.0850, -.0595, .0044), (0, -.0855, -.0605, .0040), (.007, -.0850, -.0595, .0044), (.023, -.0745, -.0625, .0030)], .005)
    c.limb([(-.019, -.0755, -.0690, .0036), (0, -.0848, -.0708, .0066), (.019, -.0755, -.0690, .0036)], .005)
    c.limb([(-.023, -.0815, -.0655, .0010), (0, -.0915, -.0650, .0012), (.023, -.0815, -.0655, .0010)], .002, cut=True)
    out = [(c.mesh(.12), SKIN)]
    for y, r, slot in ((-.0655, .0126, EYE), (-.0685, .0100, IRIS)):                       # the iris is a smaller ball that looks out of the white one
        e = Clay((-.05, -.085, -.02), (.05, -.04, .02), .0011)
        out.append((e.ball((-.031, y, look), r).ball((.031, y, look), r).mesh(.05), slot))
    # Hair is the face pushed out, kept where hair grows and combed into strands.
    def strands(x, y, z):
        a = np.arctan2(x, -y - .01)
        return .0022 * grain(a * 42, z * 26, 3.) + .0016 * grain(a * 95, z * 40, 9.) + .0025 * grain(a * 14, z * 14, 5.)
    if beard and beard != 'boy':
        thick, low = {'full': (.0135, .055), 'short': (.0045, .012), 'long': (.016, .13)}[beard]
        b = base(Clay((-.11, -.15, -.26), (.11, .07, .03), .0023))
        if beard != 'short':
            b.limb([(-.030, -.045, -.088, .026), (0, -.066, -.100 - low * .35, .024), (.030, -.045, -.088, .026)], .02)
            b.limb([(0, -.062, -.100, .028), (0, -.066, -.105 - low, .010)], .03)
        def edge(x, y, z):                                      # cheek line from the ear down to the mouth
            side = np.abs(x)
            line = lerp(-.047, -.006, smooth(side, .022, .074)) + .003 * grain(x * 160, y * 160, 2.)
            lips = .0125 - np.sqrt((x / 2.1) ** 2 + ((z + .066) / 1.) ** 2)
            behind = y - (.020 if beard != 'short' else .012)
            return np.maximum(np.maximum(z - line, np.where(y < -.05, lips, -1)), np.maximum(behind, -.118 - low - z))
        def full(x, y, z): return smooth(-edge(x, y, z), 0, .015)                       # it thins out and dives under the skin at its edge
        b.d -= (thick * .45 + .0015) * full(*b.grid()) - .0015
        b.push(lambda x, y, z: strands(x, y, z) * full(x, y, z))
        out.append((b.keep(edge).mesh(.12), HAIR))
    n = base(Clay((-.11, -.02, -.12), (.11, .14, .07), .0026))                          # cropped hair below the turban
    def nape(x, y, z): return np.maximum(.022 - y + .10 * z, -.082 + .25 * np.abs(x) - z)
    n.d -= .0045 * smooth(-nape(*n.grid()), 0, .014) - .0015
    n.push(lambda x, y, z: strands(x, y, z) * .5 * smooth(-nape(x, y, z), 0, .014))
    out.append((n.keep(nape).mesh(.15), HAIR))
    m = Clay((-.07, -.12, -.09), (.07, -.04, -.03), .0017)
    for s in (-1, 1) if beard != 'boy' else ():
        m.limb([(s * .003, -.0925, -.0500, .0052), (s * .016, -.0885, -.0545, .0058), (s * .029, -.0785, -.0640, .0042), (s * .037, -.0700, -.0660, .0016)], .004)
    if beard != 'boy':
        m.push(lambda x, y, z: .0011 * grain(np.abs(x) * 260 + z * 160, z * 420 - np.abs(x) * 120, 3.))
        out.append((m.mesh(.12), HAIR))
    e = Clay((-.06, -.10, .015), (.06, -.05, .045), .0016)
    for s in (-1, 1):
        e.limb([(s * .012, -.0868, .0225, .0030), (s * .024, -.0862, .0275, .0038), (s * .036, -.0790, .0290, .0034), (s * .049, -.0655, .0225, .0020)], .003)
    e.push(lambda x, y, z: .0010 * grain(np.abs(x) * 500 + z * 240, z * 260, 5.))
    out.append((e.mesh(.12), HAIR))
    return out


@lru_cache(None)
def sculpt_turban(kind='flat', seed=0):
    """A turban for that head. Aurangzeb's time wore it low and close, with one band across the folds."""
    c = Clay((-.16, -.17, 0), (.16, .20, .20), .0028)
    c.ball((0, .018, .066), (.091, .110, .056))
    c.ball((0, .030, .088), (.101, .122, .052), .02)
    c.ball((0, .066, .112), (.084, .088, .060), .03)
    if kind == 'high':
        c.ball((0, .045, .150), (.066, .080, .048), .03)
    skin_ = c.d.copy()
    def folds(x, y, z):
        a = np.arctan2(x, -(y - .03))
        h = (z - .06) - .040 * np.cos(a) - (.40 + .08 * (seed % 3)) * np.abs(x) * smooth(a, 2.6, 1.2) * smooth(a, -2.6, -1.2)
        r = h / .0128 + .70 * grain(a * 1.3, h * 20, seed)
        top = smooth(z - .30 * (y - .03), .140, .165) * .6
        w = np.abs(np.mod(r, 1) - .5) * 2
        return (.0064 * (1 - w ** 2.6) - .0036) * (1 - top) + top * .0020 * grain(x * 34 + y * 21, y * 72 - x * 30, 2, seed) + .0010 * grain(a * 7, z * 60, 4 + seed)
    c.push(folds)
    b = Clay((-.16, -.17, 0), (.16, .20, .20), .0028)             # a band of finer cloth goes round over the folds
    x, y, z = b.grid()
    lift = .32 if seed % 2 else -.26
    def tilt(x, y, z): return (z - .108) - .30 * (y - .03) - lift * x
    b.d = np.maximum(skin_ - .0052, np.abs(tilt(x, y, z)) - .0105).astype(np.float32)
    b.push(lambda x, y, z: .0011 * np.sin(tilt(x, y, z) * 900))
    wear = lambda x, y, z: np.stack([np.arctan2(x, -(y - .03)) * .11, z], 1)
    out = [(c.mesh(.1), WRAP, wear), (b.mesh(.1), SASH, wear)]
    return out


@lru_cache(None)
def sculpt_hand(curl=.35, spread=.1, thumb=.4):
    """A right hand, palm down, fingers along -Y, the wrist at the origin."""
    c = Clay((-.075, -.215, -.10), (.075, .045, .045), .0021)
    c.limb([(0, .040, 0, .0235), (0, -.004, 0, .0205), (0, -.030, -.002, .0215)], .012)
    c.ball((0, -.052, -.003), (.040, .044, .0145), .016)
    c.ball((.024, -.038, -.010), (.016, .030, .014), .012)
    for i, (x, L, r) in enumerate(((-.030, .062, .0076), (-.011, .078, .0084), (.0085, .083, .0087), (.028, .074, .0084))):
        a, y, z = x * spread * 14, -.086 + abs(x - .005) * .22, -.002
        p, pts, bend = Vector((x, y, z)), [(x, y + .012, z, r * 1.12), (x, y, z, r * 1.08)], 0.
        for part, share, w in ((.46, .75, 1.), (.30, 1.25, .94), (.24, .85, .82)):
            bend += curl * share
            p = p + Vector((math.sin(a) * math.cos(bend), -math.cos(a) * math.cos(bend), -math.sin(bend))) * L * part
            pts.append((*p, r * w))
        c.limb(pts, .0035)
    c.limb([(.026, -.020, -.010, .0125), (.046, -.045, -.018 - thumb * .02, .0108), (.050, -.072, -.022 - thumb * .04, .0095), (.047, -.094, -.026 - thumb * .055, .0080)], .007)
    return c.mesh(.12)


def mirror(mesh):
    v, f = mesh
    return v * np.array((-1, 1, 1), np.float32), [p[::-1] for p in f]


def wrinkle(pts, amp=.0027, freq=62., seed=0):
    """Rings of creases across a sleeve that follows pts, strongest at the elbow and above the wrist."""
    p = [Vector(q[:3]) for q in pts]
    def f(x, y, z):
        out, run = 0., 0.
        for i, (a, b) in enumerate(zip(p, p[1:])):
            ab, L = b - a, (b - a).length
            t = ((x - a.x) * ab.x + (y - a.y) * ab.y + (z - a.z) * ab.z) / L ** 2
            tc = np.clip(t, 0, 1)
            far = np.sqrt((x - a.x - ab.x * tc) ** 2 + (y - a.y - ab.y * tc) ** 2 + (z - a.z - ab.z * tc) ** 2)
            s = run + tc * L
            wave = np.sin(s * freq * math.tau / 1.7 + 1.6 * grain(x * 22, y * 22, z * 22, seed) + i)
            near = (far < .075) * (np.exp(-((tc - 1) * L / .10) ** 2) + np.exp(-(tc * L / .07) ** 2) * (i > 0) + .22)
            out = out + wave * near * amp * (t > -.05) * (t < 1.05)
            run += L
        return out
    return f


def dressed(b, turn, beard, turban, seed, build, arms, hands, wrists):
    """Head, turban and hands onto a sculpted coat."""
    for mesh, slot in sculpt_head(beard, nose=.4 + .6 * (seed % 2), heavy=float(round(build))):
        v = mesh[0]                                              # the neck stays upright when the head bends
        m, t = np.array(turn, np.float32), smooth(v[:, 2:], -.20, -.09)
        b.add((lerp(v, v @ m[:3, :3].T, t) + m[:3, 3], mesh[1]), slot)
    if turban:
        for mesh, slot, uv in sculpt_turban(turban, seed % 3):
            b.add(mesh, slot, turn, uv)
    for i, (s, (elbow, wrist)) in enumerate(zip((-1, 1), arms)):
        hand = sculpt_hand(hands[i][0], thumb=hands[i][1])
        hand = hand if s < 0 else mirror(hand)                   # -X is the person's right hand, where the thumb points inwards
        way = Vector(wrist) - Vector(elbow)
        roll = wrists[i] if wrists else (0, 0, 0)
        m = way.to_track_quat('-Y', 'Z').to_matrix().to_4x4() @ Euler(roll).to_matrix().to_4x4()
        b.add(hand, SKIN, Matrix.Translation(Vector(wrist) + way.normalized() * .010) @ m)
    return b


def bodice(c, z, lean, side, seed):
    """Seams that a close look finds: low collar, the flap across the chest, two pairs of ribbon ties. side is the wearer's side they tie on."""
    c.limb([(.062 * math.sin(a), .030 + lean - .058 * math.cos(a), z + .066 + .016 * (1 - math.cos(a)), .0075) for a in np.linspace(-2.6, 2.6, 13)], .010)
    k = -side                                                      # the wearer's right is -X
    c.push(lambda x, y, zz: (np.abs(x) < .17) * smooth(zz, z - .33, z - .22) * smooth(zz, z + .02, z - .05) * (.0042 * np.sin(((zz - z) * .75 + k * x * 1.1) * 62 + 2.4 * grain(x * 9, y * 7, zz * 8, seed))
                                    * smooth(np.abs(x), .0, .10) + .0040 * grain(x * 15, y * 10, zz * 11, seed + 3)), .02)
    c.ridge([(-k * .052, z + .062), (-k * .020, z + .010), (k * .045, z - .080), (k * .105, z - .165), (k * .140, z - .225)], .0078, .0095)
    for x, dz in ((.106, -.070), (.128, -.150)):
        for d in (-.012, .010):
            c.ridge([(k * x, z + dz), (k * (x + d), z + dz - .040), (k * (x + d * 1.9), z + dz - .088)], .0040, .0075)
        c.ridge([(k * x - .006, z + dz + .002), (k * x + .006, z + dz - .002)], .0050, .0095)


def cut_cloth(body, sleeves, top):
    """Pattern coordinates as a tailor cuts a coat: body(x, y, z) for the skirt, flat panels over chest and back, the pattern along each sleeve. top is the height of the shoulders."""
    def uv(x, y, z):
        front = y < .03
        panel = np.stack([np.where(front, x, np.sign(x) * .46 - x) * 1.4, z + .5 * np.maximum(.13 - np.abs(y - .03), 0)], 1)
        out = lerp(body(x, y, z), panel, smooth(z, top - .16, top - .08)[:, None])
        p = np.stack([x, y, z], 1)
        for pts in sleeves:
            near, run = np.full(len(x), 9.), 0.
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                a, r0, b, r1 = np.array(a[:3]), a[3], np.array(b[:3]), b[3]
                L = np.linalg.norm(b - a)
                w = (b - a) / L
                along = (p - a) @ w
                t = np.clip(along, .045 if i == 0 else 0, L)
                off = p - a - t[:, None] * w
                far = np.linalg.norm(off, axis=1) - lerp(r0, r1, t / L)
                side = np.cross(w, (0, 1, 0))
                side /= np.linalg.norm(side)
                on = (far < .014) & (far < near)
                out[on] = np.stack([np.arctan2(off @ side, -(off @ np.cross(side, w))) * .058, 1.2 - run - (along if i == 0 else t)], 1)[on]
                near, run = np.minimum(near, far), run + L
        return out
    return uv


def drapery(x, y, z, seed, amp, a, n):
    """Folds that run down from the waist, broad ones with sharp ridges and finer ones between."""
    broad = np.sin(a * n + 1.8 * grain(a * 2.2, z * 3, 1., seed) + seed)
    fine = np.sin(a * n * 2.7 + 2 * grain(a * 5, z * 5, 2., seed))
    return amp * (np.abs(broad) ** .7 * 1.5 - .9 + .28 * fine)


def seated(name, mats, arms, head=(.30, 0., 0.), beard='full', turban='flat', build=0., hands=((.35, .4), (.35, .4)), wrists=None, seed=0, lean=0., side=1, faces=42000):
    """A person sitting cross-legged on the floor, facing -Y. arms: for right and left (elbow, wrist)."""
    b, h = Body(), .0060
    c = Clay((-.56, -.60, -.012), (.56, .32, .72), h)
    for s in (-1, 1):
        c.limb([(s * .10, .02, .105, .100), (s * .335, -.235, .098, .070)], .045)
        c.limb([(s * .335, -.235, .088, .062), (s * -.03, -.335, .056, .050)], .016)
    c.ball((0, .02, .10), (.205, .170, .110), .06)
    def hem(x, y, z):                                              # the skirt spread on the floor, its edge in waves
        a = np.arctan2(x, -(y + .13))
        r = np.sqrt((x / .395) ** 2 + ((y + .13) / .285) ** 2) - .06 * np.sin(a * 5 + seed) - .045 * np.sin(a * 11 + 2 * seed) - .02 * np.sin(a * 23)
        return np.maximum((r - 1) * .30, np.abs(z - .008 - .006 * np.sin(a * 11 + 2 * seed)) - .012)
    c.part((-.47, -.50, -.01), (.47, .22, .03), hem, .022)
    c.ball((0, -.012 + lean * .3, .275), (.140 + build * .03, .115 + build * .045, .15), .07)
    c.ball((0, .005 + lean * .7, .455), (.150 + build * .015, .102 + build * .02, .175), .07)
    c.limb([(-.138, .018 + lean, .572, .058), (0, .025 + lean, .604, .060), (.138, .018 + lean, .572, .058)], .055)
    sleeves = [[(s * .162, .018 + lean, .566, .057), (*elbow, .043), (*wrist, .029)] for s, (elbow, wrist) in zip((-1, 1), arms)]
    for pts in sleeves:
        c.limb(pts, .026)
    def skirt(x, y, z):
        a, r = np.arctan2(x, -(y + .02)), np.sqrt(x * x + (y + .02) ** 2)
        knee = np.exp(-(((np.abs(x) - .335) / .085) ** 2 + ((y + .235) / .085) ** 2) * (z > .06))
        return smooth(z, .27, .12) * smooth(r, .10, .26) * (drapery(x, y, r, seed, .0105, a, 11) + .0030 * grain(x * 14, y * 14, z * 14, seed)) * (1 - .7 * knee) + np.exp(-((z - .215) / .035) ** 2) * .0035 * np.sin(a * 44)
    c.push(skirt)
    for i, pts in enumerate(sleeves):
        c.push(wrinkle(pts, seed=seed + i))
    c.push(lambda x, y, z: smooth(z, .27, .32) * smooth(z, .56, .48) * (np.abs(x) < .15) * .0032 * np.sin((z + np.abs(x) * .6) * 88 + 3 * grain(x * 11, y * 11, z * 14, seed)))
    bodice(c, .570, lean, side, seed)
    c.keep(lambda x, y, z: -z)
    b.add(c.mesh(.05), COAT, uv=cut_cloth(lambda x, y, z: np.stack([np.arctan2(x, -y) * np.maximum(.16, np.sqrt(x * x + y * y)), z - np.sqrt(x * x + y * y) * (z < .2)], 1), sleeves, .57))
    waistband(b, .262, -.012 + lean * .3, build, seed, (.150, .128), [(.035, -.150, .255, .018), (.048, -.186, .215, .022), (.056, -.215, .165, .027)])
    turn = Matrix.Translation((0, .012 + lean - .025 * math.sin(head[0]), .765)) @ Euler(head).to_matrix().to_4x4()
    return dressed(b, turn, beard, turban, seed, build, arms, hands, wrists).mesh(name, mats, faces)


def waistband(b, z0, y0, build, seed, size, *ends):
    """The sash: wound twice, its ends hanging in front."""
    reach = min((q[2] for e in ends for q in e), default=z0) - .06
    w = Clay((-.26, -.30, min(reach, z0 - .07)), (.26, .22, z0 + .08), .0042)
    rx, ry = size[0] + .004 + build * .032, size[1] + .004 + build * .046
    def sash(x, y, z):
        d, e = (np.sqrt((x / rx) ** 2 + ((y - y0) / ry) ** 2) - 1) * ry, np.abs(z - z0 + .05 * x) - .036
        return np.maximum(np.sqrt(np.maximum(d + .011, 0) ** 2 + np.maximum(e + .011, 0) ** 2) - .011 + np.minimum(np.maximum(d, e) + .011, 0), -d - .036)
    w.d = np.maximum(np.minimum(w.d, np.broadcast_to(sash(*w.grid()), w.d.shape)), -.2).astype(np.float32)
    w.push(lambda x, y, z: .0042 * np.sin((z + .10 * np.sin(np.arctan2(x, -y) * 2)) * 330 + 1.5 * grain(x * 14, y * 14, 0, seed)) * smooth(np.abs(z - z0 + .05 * x), .034, .020) + .002)
    for e in ends:
        w.limb([(x, y - build * .05, z, r) for x, y, z, r in e], .010)
    def flat(x, y, z): return .0045 * np.sin(x * 420 + 2 * grain(x * 9, 0, z * 9, seed)) * (z < z0 - .05)
    w.push(flat)
    b.add(w.mesh(.08), SASH, uv=lambda x, y, z: np.stack([np.where(z > z0 - .045, z * 1., x), np.where(z > z0 - .045, np.arctan2(x, -y) * .16, z)], 1))


def standing(name, mats, arms, head=(.10, 0., 0.), beard='full', turban='flat', build=0., hands=((.35, .4), (.35, .4)), wrists=None, seed=0, stride=0., hem=.36, side=1, faces=42000, lean=0., extra=None, bare=False):
    """A person on their feet, facing -Y, about 1.68 m tall. stride puts the right foot forward by so much. extra: more parts as (mesh, slot). bare: legs and feet."""
    b, h = Body(), .0068
    c = Clay((-.52, -.52, hem - .03), (.52, .46, max(1.56, *(p[2] + .07 for arm in arms for p in arm))), h)
    wide = .150 * ((1.04 - hem) / .68) ** 1.4
    def robe(x, y, z):                                             # a skirt gathered at the waist, opening to the hem
        t = np.clip((1.04 - z) / (1.04 - hem), 0, 1.2)
        rx, ry = .138 + build * .03 + wide * t ** .9, .112 + build * .045 + (wide * .93 + stride * .32) * t ** .9
        d = (np.sqrt((x / rx) ** 2 + ((y + .01 * t) / ry) ** 2) - 1) * np.minimum(rx, ry) * .93
        return np.maximum(np.maximum(d, z - 1.05), hem - z)
    c.part((-.42, -.42, hem), (.42, .42, 1.05), robe)
    c.ball((0, .004 + lean * .3, 1.10), (.138 + build * .03, .110 + build * .045, .15), .05)
    c.ball((0, .005 + lean * .7, 1.28), (.152 + build * .015, .104 + build * .02, .175), .07)
    c.limb([(-.142, .018 + lean, 1.402, .058), (0, .025 + lean, 1.434, .060), (.142, .018 + lean, 1.402, .058)], .055)
    sleeves = [[(s * .166, .018 + lean, 1.396, .057), (*elbow, .043), (*wrist, .029)] for s, (elbow, wrist) in zip((-1, 1), arms)]
    for pts in sleeves:
        c.limb(pts, .024)
    def folds(x, y, z):
        a = np.arctan2(x, -y)
        t = np.clip((1.02 - z) / (1.02 - hem), 0, 1)
        return (z < 1.03) * (drapery(x, y, z, seed, .0040 + .0110 * t, a, 9) * smooth(t, .0, .12) + .003 * grain(x * 10, y * 10, z * 6, seed) * t) + np.exp(-((z - 1.0) / .03) ** 2) * .003 * np.sin(a * 40)
    c.push(folds, .03)
    for i, pts in enumerate(sleeves):
        c.push(wrinkle(pts, seed=seed + i))
    c.push(lambda x, y, z: smooth(z, 1.08, 1.13) * smooth(z, 1.38, 1.30) * (np.abs(x) < .15) * .0032 * np.sin((z + np.abs(x) * .6) * 88 + 3 * grain(x * 11, y * 11, z * 14, seed)))
    bodice(c, 1.40, lean, side, seed)
    c.keep(robe_hollow(hem, build, stride, wide))
    b.add(c.mesh(.05), COAT, uv=cut_cloth(lambda x, y, z: np.stack([np.arctan2(x, -y) * .22, z], 1), sleeves, 1.40))
    legs, shoes = Clay((-.22, -.42, .03), (.22, .42, hem + .12), .0050), Clay((-.24, -.62, -.005), (.24, .50, .16), .0048)
    for s, fy in ((-1, -stride), (1, stride)):
        heel = .10 * max(0, fy) * 1.1                               # the back foot lifts its heel
        if bare:
            legs.limb([(s * .085, fy * .35, hem + .10, .068), (s * .088, fy * .62, .49, .051), (s * .090, fy * .82 + .018, .35, .053), (s * .090, fy + .016, .16 + heel, .032), (s * .090, fy + .014, .07 + heel, .034)], .03)
            shoes.limb([(s * .091, fy + .036, .034 + heel, .032), (s * .095, fy - .045, .034 + heel * .6, .031), (s * .099, fy - .115, .022 + heel * .2, .030)], .02).ball((s * .099, fy - .125, .018), (.045, .035, .017), .02)
            for k, L in enumerate((.196, .194, .187, .178, .166)):                    # big toe on the inside
                x = s * (.066 + .0165 * k)
                shoes.limb([(x, fy - .140, .018, .011), (x, fy - L, .012, .0105 if k == 0 else .0082)], .005)
            continue
        legs.limb([(s * .085, fy * .35, hem + .10, .070), (s * .088, fy * .72, hem - .08, .062), (s * .090, fy + .012, .115 + heel, .042), (s * .090, fy + .010, .075 + heel, .040)], .02)
        shoes.limb([(s * .092, fy + .035, .036 + heel, .036), (s * .096, fy - .050, .030 + heel * .6, .038), (s * .102, fy - .120, .022 + heel * .2, .034), (s * .102, fy - .162, .020, .022), (s * .100, fy - .192, .034, .009), (s * .100, fy - .186, .047, .005)], .016)
        shoes.ball((s * .090, fy + .012, .100 + heel), (.036, .042, .040), .006, cut=True)
    if not bare:
        legs.push(lambda x, y, z: .0034 * np.sin(z * 210 + 2.5 * grain(x * 18, y * 18, z * 10, seed)) * smooth(z, .34, .20) + .002 * grain(x * 20, y * 20, z * 20, seed))
    shoes.keep(lambda x, y, z: -z + .001)
    b.add(legs.mesh(.08), SKIN if bare else LEGS)
    b.add(shoes.mesh(.08), SKIN if bare else SHOE)
    front = -.130 - build * .02
    waistband(b, 1.035, lean * .3, build, seed, (.150, .124), [(.030, front - .012, 1.02, .017), (.040, front - .050, .90, .022), (.044, front - .085, .72, .028), (.046, front - .098, .62, .030)], [(-.005, front - .012, 1.02, .015), (-.012, front - .056, .92, .020), (-.018, front - .080, .80, .026)])
    for mesh, slot in extra or ():
        b.add(mesh, slot)
    turn = Matrix.Translation((0, .012 + lean - .025 * math.sin(head[0]), 1.596)) @ Euler(head).to_matrix().to_4x4()
    return dressed(b, turn, beard, turban, seed, build, arms, hands, wrists).mesh(name, mats, faces)


def robe_hollow(hem, build, stride, wide):
    """Takes the inside out of the skirt, so that legs show under a real hem."""
    def f(x, y, z):
        t = np.clip((1.04 - z) / (1.04 - hem), 0, 1.2)
        rx, ry = .138 + build * .03 + wide * t ** .9 - .034, .112 + build * .045 + (wide * .93 + stride * .32) * t ** .9 - .034
        return np.minimum(-(np.sqrt((x / rx) ** 2 + (y / ry) ** 2) - 1) * np.minimum(rx, ry), hem + .22 - z)
    return f

# ---------------------------------------------------------------- painting: ornament drawn into small pictures

class Paint:
    """A picture w x h pixels. With tile it repeats without a seam. Units: the picture is `wide` units across, y runs up."""
    def __init__(self, w, h, wide=1., ground=(0, 0, 0), tile=True):
        self.tile, self.px, self.w, self.h, self.wide, self.high = tile, wide / w, w, h, wide, wide * h / w
        self.a = np.empty((h, w, 3), np.float32)
        self.a[:] = ground

    def lay(self, dist, lo, hi, colour, soft=1.):
        """Lay colour wherever dist(x, y) is negative. colour may be a function of x and y. Runs over the edge and round."""
        i0, i1 = int(lo[0] / self.px) - 2, int(hi[0] / self.px) + 3
        j0, j1 = int(lo[1] / self.px) - 2, int(hi[1] / self.px) + 3
        if not self.tile:
            i0, i1, j0, j1 = max(i0, 0), min(i1, self.w), max(j0, 0), min(j1, self.h)
            if i0 >= i1 or j0 >= j1:
                return self
        x, y = np.meshgrid((np.arange(i0, i1) + .5) * self.px, (np.arange(j0, j1) + .5) * self.px)
        cover = np.clip(.5 - dist(x, y) / (self.px * soft), 0, 1)[..., None]
        value = np.broadcast_to(np.stack(np.broadcast_arrays(*colour(x, y)), -1) if callable(colour) else np.array(colour, np.float32), (*x.shape, 3))
        jj, ii = np.arange(j0, j1), np.arange(i0, i1)
        for b in np.unique(jj // self.h):                        # one round at a time, or strokes longer than the picture would undo themselves
            for a in np.unique(ii // self.w):
                m, n = jj // self.h == b, ii // self.w == a
                cut, here = np.ix_(jj[m] % self.h, ii[n] % self.w), np.ix_(m, n)
                self.a[cut] = self.a[cut] * (1 - cover[here]) + value[here] * cover[here]
        return self

    def disc(self, at, r, colour, ring=0.):
        def d(x, y):
            q = np.hypot(x - at[0], y - at[1]) - r
            return np.abs(q) - ring if ring else q
        return self.lay(d, (at[0] - r - ring, at[1] - r - ring), (at[0] + r + ring, at[1] + r + ring), colour)

    def rect(self, x0, y0, x1, y1, colour):
        return self.lay(lambda x, y: np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)), (x0, y0), (x1, y1), colour)

    def line(self, pts, w, colour, n=10):
        """A brush line through the points; w is its half width, or one per point."""
        p = curve(pts, n) if n > 1 else np.array(pts, float)
        ws = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(w)), w) if hasattr(w, '__len__') else np.full(len(p), w)
        ws = np.maximum(ws, self.px * .75)                       # a stem never gets thinner than the picture can show
        for a, b, r0, r1 in zip(p, p[1:], ws, ws[1:]):
            ab, L = b - a, max(((b - a) ** 2).sum(), 1e-12)
            def d(x, y):
                t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / L, 0, 1)
                return np.hypot(x - a[0] - ab[0] * t, y - a[1] - ab[1] * t) - (r0 + (r1 - r0) * t)
            r = max(r0, r1)
            self.lay(d, np.minimum(a, b) - r, np.maximum(a, b) + r, colour)
        return self

    def blade(self, at, way, length, width, colour, tip=None, a=.6, b=.6, bend=0., edge=None):
        """A leaf or petal from a point outwards. a and b set how fast it opens and closes, bend curves it."""
        if edge is not None:
            e = self.px * 1.6
            self.blade((at[0] - math.cos(way) * e, at[1] - math.sin(way) * e), way, length + 2 * e, width + e, edge, None, a, b, bend)
        c, s, top = math.cos(way), math.sin(way), a / (a + b)
        peak = top ** a * (1 - top) ** b
        def local(x, y):
            u, v = (x - at[0]) * c + (y - at[1]) * s, -(x - at[0]) * s + (y - at[1]) * c
            t = u / length
            return t, v - bend * length * t * t
        def d(x, y):
            t, v = local(x, y)
            q = np.clip(t, 1e-4, 1 - 1e-4)
            half = width * q ** a * (1 - q) ** b / peak
            return np.where((t < 0) | (t > 1), length, np.abs(v) - half)
        def shade(x, y):
            t, v = local(x, y)
            t = np.clip(t, 0, 1)
            return [colour[i] + (tip[i] - colour[i]) * t if tip is not None else np.full_like(t, colour[i]) for i in range(3)]
        r = length + width + abs(bend) * length
        return self.lay(d, (at[0] - r, at[1] - r), (at[0] + r, at[1] + r), shade)

    def rosette(self, at, r, n, colour, tip=None, heart=None, edge=None, turn=0., layers=1, fat=1.):
        """A flower seen from above."""
        for k in range(layers):
            q = r * (1 - k * .36)
            for i in range(n):
                self.blade(at, turn + (i + k * .5) * math.tau / n, q, q * 1.75 / n * fat, colour, tip, .75, .30, 0, edge)
        if heart is not None:
            self.disc(at, r * .24, heart)
        return self

    def cup(self, at, way, r, colour, tip=None, edge=None, heart=None, petals=5, spread=1.9):
        """A flower seen from the side: poppy, lily or tulip."""
        order = sorted(range(petals), key=lambda i: -abs(i - (petals - 1) / 2))
        for i in order:
            a = (i / (petals - 1) - .5) * spread
            self.blade(at, way + a, r * (1 - .12 * abs(a)), r * .34, colour, tip, .62, .34, .10 * a, edge)
        if heart is not None:
            self.blade((at[0] - math.cos(way) * r * .1, at[1] - math.sin(way) * r * .1), way, r * .36, r * .15, heart, None, .4, .8)
        return self

    def plant(self, at, h, ink, rng, side=1, flowers=3, wide=1.):
        """The flowering plant of Shah Jahan's time: one root, nodding blooms, long leaves. ink: petal, tip, leaf, stem, heart, edge."""
        petal, tip, leaf, stem, heart, edge = ink
        x, y = at
        heads = []
        for i in range(flowers):
            lean = (i - (flowers - 1) / 2) * .30 * wide * side
            top = h * (.80 - .16 * abs(i - (flowers - 1) / 2) - .05 * (i % 2))
            pts = [(x, y), (x + lean * h * .25, y + top * .45), (x + lean * h * .9, y + top * .82), (x + lean * h * 1.25, y + top)]
            self.line(pts, [h * .017, h * .011], stem)
            heads.append((pts[-1], math.pi / 2 - lean * 1.1))
        for s, z, L in ((-1, .04, .42), (1, .02, .46), (-1, .26, .30), (1, .33, .27), (-1, .0, .24), (1, .0, .22)):
            self.blade((x, y + z * h), math.pi / 2 - s * (.62 + .25 * rng.random()), h * L, h * .046, leaf, None, .7, .8, s * -.28, edge)
        for i, (p, way) in enumerate(heads):
            if i == flowers // 2 or flowers < 3:
                self.cup(p, way, h * .22, petal, tip, edge, heart)
            else:
                self.cup(p, way, h * .155, petal, tip, edge, heart, 3, 1.2)
        return self

    def scroll(self, pts, ink, rng, leaf=.05, every=.09, w=.006, blooms=(), r=.07, kinds=6):
        """A winding stem with leaves on both sides and flowers at some of its points."""
        petal, tip, green, stem, heart, edge = ink
        self.line(pts, w, stem)
        p = curve(pts, 12)
        run = np.concatenate(([0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))))
        for k, s in enumerate(np.arange(every * .5, run[-1], every)):
            i = min(int(np.searchsorted(run, s)), len(p) - 2)
            way = math.atan2(*(p[i + 1] - p[i])[::-1])
            side = 1 if k % 2 else -1
            self.blade(p[i], way + side * 1.0, leaf * rng.uniform(.8, 1.15), leaf * .26, green, None, .7, .75, side * -.35, edge)
        for k, b in enumerate(blooms):
            self.rosette(pts[b] if isinstance(b, int) else b, r * rng.uniform(.85, 1.1), kinds, petal, tip, heart, edge, rng.uniform(0, 1))
        return self

    def image(self, name, colour=True):
        """Store it in the file. Masks for cloth keep their numbers, pictures are colours as seen on a screen."""
        im = bpy.data.images.new(PREFIX + name, self.w, self.h, alpha=False)
        im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        px = np.ones((self.h, self.w, 4), np.float32)
        px[..., :3] = np.clip(self.a, 0, 1)
        im.pixels.foreach_set(px.ravel())
        im.pack()
        return im


RED, GREEN, GOLD = (1, 0, 0), (0, 1, 0), (0, 0, 1)               # a cloth picture is a mask for three inks on a ground
MASK = (RED, RED, GREEN, GREEN, GOLD, None)


def sprig_cloth(rng, size=512):
    """Small flowering plants in staggered rows, .18 m apart."""
    p = Paint(size, size, .18)
    for x, y in ((.045, .006), (.135, .096)):
        p.plant((x, y), .078, MASK, rng, 1 if x < .1 else -1)
    return p


def dot_cloth(rng, size=256):
    """Rosettes and leaves no bigger than a thumbnail."""
    p = Paint(size, size, .06)
    for x, y in ((.015, .015), (.045, .045)):
        p.rosette((x, y), .0085, 5, RED, None, GOLD)
        for s in (-1, 1):
            p.blade((x + s * .003, y - .007), -math.pi / 2 + s * .9, .010, .0025, GREEN)
    return p


def lattice_cloth(rng, size=512):
    """A net of leafy stems with a flower in every mesh, as on velvets and brocades."""
    p = Paint(size, size, .24)
    for x0, y0 in ((0, 0), (.12, .12)):
        for s in (-1, 1):
            p.scroll([(x0, y0 - .12), (x0 + s * .034, y0 - .095), (x0 + s * .060, y0 - .055), (x0 + s * .060, y0), (x0 + s * .060, y0 + .055), (x0 + s * .034, y0 + .095), (x0, y0 + .12)],
                     (GOLD, GOLD, GREEN, GOLD, RED, None), rng, .018, .022, .0017)
        p.rosette((x0, y0 - .12), .013, 6, GOLD, None, RED)
        p.plant((x0, y0 - .062), .125, (RED, RED, GREEN, GOLD, GOLD, None), rng, 1 if x0 else -1, 3)
    return p


def chintz(rng, size=512):
    """Large flowers on a wandering stem, the painted cotton of the coast."""
    p = Paint(size, size, .42)
    for dy, flip in ((0, 1), (.21, -1)):
        pts = [(x, .105 + dy + flip * .052 * math.sin(x / .42 * math.tau)) for x in np.linspace(-.02, .44, 12)]
        p.scroll(pts, (RED, RED, GREEN, GREEN, GOLD, None), rng, .046, .031, .0024)
        for x, r, n in ((.105, .050, 7), (.315, .043, 5)):
            y = .105 + dy + flip * .052 * math.sin(x / .42 * math.tau)
            p.rosette((x, y), r, n, RED, None, None, None, rng.random(), 1, 1.1)
            p.rosette((x, y), r * .55, n, GOLD, None, GREEN, None, rng.random())
        for x in (.0, .21):
            p.cup((x + .02, .105 + dy - flip * .045), -flip * math.pi / 2, .036, RED, GOLD, None, GREEN)
    return p


def stripe_cloth(rng, size=256):
    """Broad and narrow stripes with a wavy leaf between them, the silk and cotton called mashru."""
    p = Paint(size, size, .10)
    for x in (0, .05):
        p.rect(x, -.02, x + .022, .12, RED).rect(x + .0235, -.02, x + .0255, .12, GOLD).rect(x + .0465, -.02, x + .0485, .12, GOLD)
    for x in (.0360, .0860):
        for k in range(5):
            p.blade((x, k * .02), math.pi / 2 + (.6 if k % 2 else -.6), .014, .0032, GREEN)
    return p


def pallu(rng, size=512):
    """The end of a sash or shawl: a row of tall flowering plants between narrow borders. .30 m square."""
    p = Paint(size, size, .30)
    for x in (.05, .15, .25):
        p.plant((x, .062), .190, (RED, RED, GREEN, GREEN, GOLD, None), rng, 1 if x < .2 else -1, 5, .8)
    for y in (.022, .278):
        p.rect(-.05, y - .016, .35, y - .0145, GOLD).rect(-.05, y + .0145, .35, y + .016, GOLD)
        for k in range(10):
            p.rosette((k * .03 + .015, y), .0088, 6, RED, None, GOLD)
            p.blade((k * .03 + .0225, y), .5, .012, .003, GREEN)
    return p


def carpet(rng, ground=(.42, .035, .045), border=(.035, .07, .16), size=512):
    """A pile carpet 1.5 x 2.3 m: rows of flowering plants on red, a scrolling border. Drawn once per quarter and mirrored."""
    w, h = 1.5, 2.3
    half = Paint(size // 2, int(size / w * h / 2), w / 2, ground, False)
    cream, rose, green, blue, gold, dark = (.80, .72, .52), (.70, .25, .22), (.16, .27, .13), (.10, .18, .33), (.72, .50, .17), (.05, .025, .03)
    for j in range(4):
        for i in range(3):
            x, y = .30 + i * .21 + (j % 2) * .105, .33 + j * .225
            pet = (cream, rose, gold)[(i + j) % 3]
            half.plant((x, y), .185, (pet, rose if pet != rose else cream, green, green, blue, dark), rng, 1 if (i + j) % 2 else -1, 3)
    half.rect(-.02, -.02, .235, 1.2, border).rect(-.02, -.02, .8, .235, border)
    for d, e, c in ((.0, .012, dark), (.026, .031, gold), (.205, .210, gold), (.222, .235, cream)):
        half.rect(d, d, e, 1.3, c).rect(d, d, .8, e, c)
    def go(a, b, n):
        a, b = Vector(a), Vector(b)
        side = Vector((-(b - a).y, (b - a).x)).normalized()
        pts = [tuple(a.lerp(b, k / n) + side * (.042 * (1 if k % 2 else -1))) for k in range(n + 1)]
        half.scroll(pts, (rose, cream, (.30, .42, .22), gold, gold, dark), rng, .058, .055, .0045)
        for k, q in enumerate(pts):
            half.rosette(q, .042, 7, (rose, cream, gold)[k % 3], (cream, rose, rose)[k % 3], blue, dark, k)
    go((.118, .118), (.118, 1.22), 8)
    go((.118, .118), (.84, .118), 5)
    half.a[:] = half.a * (1 + .05 * np.random.default_rng(3).normal(size=half.a.shape[:2])[..., None])       # hand-knotted wool is never even
    q = np.concatenate([half.a, half.a[::-1]])
    out = Paint(q.shape[1] * 2, q.shape[0], w)
    out.a = np.concatenate([q, q[:, ::-1]], 1).astype(np.float32)
    return out


def dari(size=256):
    """The striped flat rug under the shopkeepers in the painted row of shops: dark red and black."""
    p = Paint(size, size, .24, (.21, .035, .03))
    for x, w, c in ((.0, .030, (.045, .025, .022)), (.060, .030, (.045, .025, .022)), (.120, .030, (.045, .025, .022)), (.180, .030, (.045, .025, .022)), (.042, .004, (.55, .40, .24)), (.162, .004, (.55, .40, .24))):
        p.rect(x, -.05, x + w, .30, c)
    p.a *= 1 + .10 * np.random.default_rng(5).normal(size=(size, size, 1)).astype(np.float32)
    return p


def porcelain(rng, size=512):
    """Blue scrolls under a clear glaze; u runs once around the vessel, v is 0 at the foot and 1 at the rim."""
    white, blue, pale = (.80, .82, .80), (.035, .075, .30), (.24, .34, .58)
    p = Paint(size, size, 1., white)
    ink = (blue, pale, blue, blue, white, None)
    p.scroll([(x, .52 + .11 * math.sin(x * math.tau * 2)) for x in np.linspace(-.02, 1.02, 18)], ink, rng, .085, .058, .006)
    for k in range(4):
        x = .125 + k * .25
        p.rosette((x, .52 + .11 * (1 if k % 2 == 0 else -1)), .10, 8, blue, pale, white, None, k, 2)
    for y, h in ((.05, .008), (.20, .004), (.22, .008), (.82, .008), (.85, .004), (.96, .010)):
        p.rect(-.1, y, 1.1, y + h, blue)
    for k in range(16):
        p.blade((k / 16, .085), math.pi / 2, .10, .024, blue, pale, .4, .8)
        p.blade((k / 16 + .03, .94), -math.pi / 2, .07, .018, blue, pale, .4, .8)
    return p


def chasing(rng, size=512):
    """Engraving for metal: a scroll between bands. White is untouched metal, black is cut."""
    p = Paint(size, size, 1., (1, 1, 1))
    cut, mid = (.12,) * 3, (.45,) * 3
    p.scroll([(x, .5 + .10 * math.sin(x * math.tau * 3)) for x in np.linspace(-.02, 1.02, 24)], (cut, mid, mid, cut, (1, 1, 1), None), rng, .075, .042, .006)
    for k in range(6):
        p.rosette(((k + .5) / 6, .5 + .10 * (1 if k % 2 == 0 else -1)), .066, 7, cut, mid, (1, 1, 1), None, k)
    for y in (.28, .305, .695, .72):
        p.rect(-.1, y, 1.1, y + .008, cut)
    for k in range(24):
        p.blade((k / 24, .27), -math.pi / 2, .10, .017, mid, None, .4, .8)
        p.blade((k / 24, .735), math.pi / 2, .10, .017, mid, None, .4, .8)
    return p


def binding(rng, w=192, h=288):
    """A stamped and gilt book cover: almond medallion, pendants, corner pieces."""
    leather, gold, dark = (.23, .045, .03), (.72, .50, .18), (.10, .02, .015)
    p = Paint(w, h, .2, leather, False)
    for d, e, c in ((.008, .010, gold), (.013, .0165, dark), (.0185, .020, gold)):
        p.rect(d, d, .2 - d, .3 - d, c)
        p.rect(e, e, .2 - e, .3 - e, leather)
    p.lay(lambda x, y: ((np.abs(x - .1) / .046) ** 1.6 + (np.abs(y - .15) / .078) ** 1.35 - 1) * .03, (.03, .05), (.17, .25), gold)
    p.lay(lambda x, y: ((np.abs(x - .1) / .041) ** 1.6 + (np.abs(y - .15) / .071) ** 1.35 - 1) * .03, (.03, .05), (.17, .25), dark)
    p.rosette((.1, .15), .034, 8, gold, None, leather, None, 0, 2)
    for s in (-1, 1):
        p.blade((.1, .15 + s * .080), s * math.pi / 2, .036, .010, gold)
        p.rosette((.1, .15 + s * .052), .013, 6, gold)
        for q in (-1, 1):
            p.lay(lambda x, y: np.abs(x - .1 - q * .080) + np.abs(y - .15 - s * .130) - .036,
                  (.1 + q * .08 - .04, .15 + s * .13 - .04), (.1 + q * .08 + .04, .15 + s * .13 + .04), gold)
    return p


def page(rng, w=256, h=384):
    """A written page: slanting lines of script inside ruled borders. The strokes only look like writing."""
    ink, gold, blue = (.05, .035, .03), (.75, .55, .22), (.12, .2, .42)
    p = Paint(w, h, .2, (.80, .71, .52), False)
    for d, c in ((.020, blue), (.0225, gold), (.026, (.45, .08, .05)), (.0275, (.83, .75, .57))):
        p.rect(d, d + .01, .2 - d, .3 - d - .01, c)
    p.rect(.036, .222, .164, .254, gold)
    p.scroll([(x, .238 + .006 * math.sin(x * 160)) for x in np.linspace(.040, .160, 12)], ((.6, .1, .08), None, blue, blue, gold, None), rng, .010, .010, .0010)
    for j in range(9):
        y, x = .205 - j * .0185, .160
        while x > .046:
            n = rng.uniform(.006, .020)
            q = [(x, y + rng.uniform(.002, .007)), (x - n * .5, y - rng.uniform(.000, .004)), (x - n, y + rng.uniform(-.001, .004))]
            p.line(q, [.0005, .0013, .0004], ink, 5)
            if rng.random() < .5:
                p.disc((x - n * .5, y + rng.choice((-.0055, .0075))), .0008, ink)
            if rng.random() < .22:
                p.line([(x - n * .3, y), (x - n * .45, y + .011)], [.0010, .0006], ink, 1)
            x -= n + rng.uniform(.001, .004)
    return p


def wicker(size=128):
    """Height of a basket weave."""
    y, x = np.mgrid[0:size, 0:size] / size * 4
    over = (np.floor(x) + np.floor(y)) % 2
    h = np.where(over, np.sin((y % 1) * math.pi) * (.6 + .4 * np.sin((x % 1) * math.pi)), np.sin((x % 1) * math.pi) * .55)
    p = Paint(size, size)
    p.a = np.repeat(h[..., None], 3, 2).astype(np.float32)
    return p

# ---------------------------------------------------------------- the building: plinth, fronts, vault, shop interiors
# A bay is 4.375 m of street, x from -HALF to HALF, y counted from the middle of the street, z from the ground.

HALF, FLOOR = 2.1875, 1.05       # the plinth stood "about 4 feet" high in 1876 (Carr Stephen)
EDGE, FACE, BACK = 3.50, 3.80, 7.45             # front of the plinth, of the shop front and of the shop's rear wall
SPRING, RISE, OPEN = 2.72, 1.24, 1.40           # nine-lobed arch of the shop: springing, rise, half width
LEFT, RIGHT = -1.735, 2.170      # side walls of a shop, where the old masonry stands
LEDGE, SKY = 4.60, 8.00          # floor of the upper storey, springing of the vault
DOOR, DOOR_W, DOOR_H = .20, .46, 1.86           # rear door: middle, half width, height above the floor
VAULT = [(4.02, 8.0), (3.975, 8.72), (3.74, 9.52), (3.22, 10.32), (2.44, 10.97), (1.50, 11.46), (.62, 11.79), (0, 11.94)]
CUSPS = [(.45, 1.74), (1.02, 1.61), (1.55, 1.32), (1.95, .86)]          # half of the nine lobes, from the public audience hall
TOE = [(2.20, 0.), (2.00, .40), (2.16, .73), (1.95, .86)]


def lobe(a, b, sag):
    """Circle through a and b that bulges by sag to the left of a -> b, as (x, z, radius)."""
    a, b = Vector(a), Vector(b)
    half, n = (b - a).length / 2, Vector((a.y - b.y, b.x - a.x)).normalized()
    r = (half * half + sag * sag) / (2 * sag)
    c = (a + b) / 2 + n * (sag - r)
    return c.x, c.y, r


def cusped(x, spring, half, rise, sill, grow=0., n=128):
    """Closed outline of a nine-lobed opening from its sill up, grown outwards by grow."""
    def fit(p): return p[0] * half / 2.20, p[1] * rise / 2.15
    cusps, toe = [fit(p) for p in CUSPS], [fit(p) for p in TOE]
    discs = [lobe((-cusps[0][0], cusps[0][1]), cusps[0], .33 * cusps[0][0] * 2)]
    discs += [lobe(a, b, .27 * (Vector(a) - Vector(b)).length) for a, b in zip(cusps, cusps[1:])]
    toe = [(math.atan2(q, p), math.hypot(p, q)) for p, q in toe]
    tip = .15 * rise / 2.15
    turns = sorted({round(math.pi * k / n, 5) for k in range(n + 1)} | {round(b, 5) for p, q in cusps for b in (math.atan2(q, p), math.pi - math.atan2(q, p))})
    out = []
    for a in turns:
        u, w = abs(math.cos(a)), math.sin(a)
        low, r = math.atan2(w, u), 0.
        for cx, cz, rad in discs:
            along = u * cx + w * cz
            under = along * along - cx * cx - cz * cz + (rad + grow) ** 2
            if under > 0:
                r = max(r, along + math.sqrt(under))
        for (a0, r0), (a1, r1) in zip(toe, toe[1:]):
            if a0 <= low < a1:                                  # the foot curls outwards on the impost
                t = (low - a0) / (a1 - a0)
                r = max(r, r0 + (r1 - r0) * t * t * (3 - 2 * t) + grow)
        r += tip * max(0., 1 - u * r / (1.3 * tip)) ** 1.6
        out.append((x + math.cos(a) * r, spring + w * r))
    return out + [(x - half - grow, sill - grow), (x + half + grow, sill - grow)]


def pointed(x, spring, half, rise, sill, grow=0., n=20):
    """Closed outline of a pointed opening, full at the haunch and nearly straight at the top."""
    side = curve([(1, 0), (.985, .24), (.90, .50), (.70, .74), (.38, .92), (0, 1)], n // 5)
    side = side * (half + grow, rise + grow * 1.15)
    right = [(x + u, spring + w) for u, w in side]
    return right + [(2 * x - u, w) for u, w in right[-2::-1]] + [(x - half - grow, sill - grow), (x + half + grow, sill - grow)]


def rect(x0, z0, x1, z1): return [(x1, z0), (x1, z1), (x0, z1), (x0, z0)]


def around(poly, centre, angles):
    """Where rays from centre leave an outline."""
    p = np.array(poly)
    q = np.roll(p, -1, 0)
    e, a = q - p, np.asarray(angles)[:, None]
    dx, dy = np.cos(a), np.sin(a)
    det = e[:, 0] * dy - e[:, 1] * dx
    det = np.where(np.abs(det) < 1e-12, np.nan, det)
    w = p - centre
    with np.errstate(invalid='ignore'):
        t = (e[:, 0] * w[:, 1] - e[:, 1] * w[:, 0]) / det
        s = (dx * w[:, 1] - dy * w[:, 0]) / det
        t = np.where((s >= -1e-6) & (s <= 1 + 1e-6) & (t > 0), t, 0)
    t = np.nanmax(np.nan_to_num(t), 1)
    return np.stack([centre[0] + dx[:, 0] * t, centre[1] + dy[:, 0] * t], 1)


def rays(centre, *polys, n=96):
    """Even angles, plus one through every sharp corner so that no corner is cut off."""
    found = {round(math.tau * k / n, 5) for k in range(n)}
    for p in polys:
        for i, b in enumerate(p):
            u, v = Vector(b) - Vector(p[i - 1]), Vector(p[(i + 1) % len(p)]) - Vector(b)
            if u.length > 1e-6 and v.length > 1e-6 and u.angle(v) > .3:
                found.add(round(math.atan2(b[1] - centre[1], b[0] - centre[0]) % math.tau, 5))
    out = []
    for a in sorted(found):
        if not out or a - out[-1] > 1.5e-3:
            out.append(a)
    return out


def skin(form, centre, angles, steps, uv=lambda x, y, z: (x, z), ground=-9.):
    """Faces between outlines at different depths: steps = [(outline, y, slot of the face that leads there)].
    Faces lying on the ground level are left out, something else is there already."""
    rows = [(around(p, centre, angles), y, s) for p, y, s in steps]
    for (a, ya, _s), (b, yb, slot) in zip(rows, rows[1:]):
        g = np.stack([np.column_stack([a[:, 0], np.full(len(a), ya), a[:, 1]]), np.column_stack([b[:, 0], np.full(len(b), yb), b[:, 1]])])
        low = (g[..., 2] < ground + 1e-3).all(0)
        form.sheet(g, slot, True, uv=np.stack(np.broadcast_arrays(*uv(g[..., 0], g[..., 1], g[..., 2])), -1), flip=True, keep=~(low & np.roll(low, -1))[None])


def cap(form, outline, centre, angles, y, slot, uv=None):
    p = around(outline, centre, angles)
    g = np.stack([np.column_stack([p[:, 0], np.full(len(p), y), p[:, 1]]), np.tile((centre[0], y, centre[1]), (len(p), 1))])
    form.sheet(g, slot, True, uv=np.stack([g[..., 0], g[..., 2]], -1) if uv is None else uv(g), flip=True)


def extrude(form, section, x0, x1, slot=0, n=2, flip=False):
    """Run a (y, z) line along x."""
    s = np.array(section, float)
    x = np.linspace(x0, x1, n)
    form.sheet(np.stack([np.column_stack([np.full(len(s), a), s]) for a in x]), slot, flip=flip)


LIME, LINE, PANEL, NET, RIB, DADO, WOOD, DARK, CELL, FRESCO = range(10)      # slots of the hall's meshes


def make_front(mats):
    """Plinth, steps, shop front and ledge of one bay."""
    f = Form(*mats)
    extrude(f, [(EDGE, 0), (EDGE, .865), (EDGE - .012, .880), (EDGE - .045, .893), (EDGE - .055, .905), (EDGE - .055, 1.030), (EDGE - .040, FLOOR), (4.6, FLOOR), (BACK + .45, FLOOR)], -HALF, HALF, LIME, 12)
    for x in (-HALF - .015, HALF + .015):                       # ends of the plinth, seen at the gate and the court
        f.sheet([[(x, EDGE, 0), (x, BACK + .45, 0)], [(x, EDGE, FLOOR - .19), (x, BACK + .45, FLOOR - .19)]], LIME)
        f.sheet([[(x, EDGE - .055, FLOOR - .145), (x, BACK + .45, FLOOR - .145)], [(x, EDGE - .055, FLOOR - .005), (x, BACK + .45, FLOOR - .005)]], LIME)
    h, d = FLOOR / 4, .265                                      # four risers up to the plinth, worn round at the nosing
    y, z, side = EDGE - .055 - 3 * d, 0., [(EDGE - .055 - 3 * d, 0.)]
    for k in range(3):
        side += [(y, z + h - .035), (y - .012, z + h - .026), (y - .012, z + h - .010), (y + .004, z + h), (y + d * .5, z + h - .005)]
        y, z = y + d, z + h
        side.append((y, z))
    x0, x1 = -1.36, -.36
    extrude(f, side, x0, x1, LIME, 9)
    for x, flip in ((x0, False), (x1, True)):                   # cheeks of the flight
        for k in range(3):
            q = EDGE - .055 - (3 - k) * d - .003
            f.sheet([[(x, q, 0), (x, q + d, 0)], [(x, q, (k + 1) * h - .002), (x, q + d, (k + 1) * h - .002)]], LIME, flip=flip)
    centre = (0., SPRING - .05)
    outer, panel = rect(-HALF, FLOOR, HALF, 4.37), rect(-1.70, FLOOR, 1.70, 4.205)
    def hole(g): return cusped(0, SPRING, OPEN, RISE, FLOOR + g, g)
    def frame(d): return rect(-1.70 + d, FLOOR, 1.70 - d, 4.205 - d)
    a = rays(centre, outer, panel, hole(0), n=200)
    skin(f, centre, a, [(outer, FACE, 0), (frame(-.012), FACE, LIME), (frame(-.002), FACE + .004, LIME), (frame(.003), FACE + .034, LIME), (hole(.050), FACE + .034, PANEL),
                        (hole(.044), FACE + .024, LINE), (hole(.024), FACE + .022, LINE), (hole(.016), FACE + .032, LIME), (hole(.004), FACE + .036, LIME), (hole(0), FACE + .050, LIME),
                        (hole(0), 4.28, LIME), (hole(.015), 4.30, LIME), (outer, 4.30, LIME)], lambda x, y, z: (np.abs(x), z - FLOOR), FLOOR)
    ledge = [(FACE, 4.36), (3.765, 4.368), (3.752, 4.392), (3.752, 4.41), (3.70, 4.44), (3.675, 4.452), (3.655, 4.475), (3.655, 4.565), (3.672, 4.585), (3.70, LEDGE), (4.35, LEDGE)]
    extrude(f, ledge, -HALF, HALF, LIME, 3)
    return f.mesh('Shop front', 32)


def make_upper(mats):
    """Panelled parapet, pointed opening and ribs of the upper storey, and the vault up to the crown on this side."""
    f = Form(*mats)
    wall, top = 4.02, 5.26
    # Parapet: three sunk panels between the ribs.
    for i in range(3):
        c = (i - 1) * 1.215
        o = rect(c - .6075, LEDGE, c + .6075, top - .07)
        def q(d, p=(c, )): return rect(p[0] - .47 + d, LEDGE + .14 + d, p[0] + .47 - d, top - .19 - d)
        m = (c, (LEDGE + top - .05) / 2)
        a = rays(m, o, *(q(d) for d in (-.03, -.008, .004, .055, .062, .075, .082)), n=8)
        skin(f, m, a, [(o, 3.86, 0), (q(-.03), 3.86, LIME), (q(-.024), 3.848, LIME), (q(-.008), 3.848, LIME), (q(.004), 3.878, LIME), (q(.055), 3.878, LIME), (q(.062), 3.872, LINE), (q(.075), 3.872, LINE), (q(.082), 3.878, LIME)])
        cap(f, q(.082), m, a, 3.878, LIME)
    extrude(f, [(3.86, top - .07), (3.835, top - .06), (3.83, top - .045), (3.83, top - .015), (3.845, top), (3.99, top), (4.005, top - .015), (4.005, LEDGE)], -1.84, 1.84, LIME)
    for x in (-1.84, 1.84):
        f.sheet([[(x, 3.845, LEDGE), (x, 4.02, LEDGE)], [(x, 3.845, top), (x, 4.02, top)]], LIME)
    # Wall with the pointed opening.
    centre, outer = (0., 6.5), rect(-1.84, LEDGE, 1.84, SKY)
    def hole(g): return pointed(0, 6.42, 1.34, 1.20, LEDGE + .02 + g, g, 60)
    a = rays(centre, outer, hole(0), n=120)
    skin(f, centre, a, [(outer, wall, 0), (hole(.115), wall, LIME), (hole(.095), wall, LINE), (hole(.03), wall, LIME), (hole(.022), wall - .012, LIME), (hole(.004), wall - .012, LIME), (hole(0), wall + .004, LIME), (hole(0), 4.30, LIME), (outer, 4.30, LIME)])
    # Vault and ribs.
    path = np.concatenate([[(wall, SKY)], curve(VAULT, 8)[1:]])
    run = np.concatenate(([0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))))
    xs = np.linspace(-1.84, 1.84, 5)
    f.sheet(np.stack([np.column_stack([np.full(len(path), x), path]) for x in xs]), NET, uv=np.stack(np.broadcast_arrays(xs[:, None] + 1.84, run[None]), -1), flip=True)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    inward = np.column_stack([-t[:, 1], t[:, 0]])
    inward[-1] = (0, -1)
    low = np.array([(wall, LEDGE), (wall, 5.4), (wall, 6.6), (wall, 7.6)])
    line, into = np.concatenate([low, path]), np.concatenate([np.tile((-1., 0.), (4, 1)), inward])
    along = np.concatenate([[0, .8, 2., 3.], run + 3.4])
    for s in (-1, 1):
        rows, cross = [], [(1.840, .0, .347), (1.840, .10, .347), (1.848, .118, .339), (1.862, .125, .325), (HALF, .125, 0.)]
        rows = np.stack([np.column_stack([np.full(len(line), s * x), line + into * d]) for x, d, _u in cross])
        f.sheet(rows, RIB, uv=np.stack(np.broadcast_arrays(np.array([u for *_q, u in cross])[:, None], along[None]), -1), flip=s < 0)
    # The cell behind: ceiling and a painted rear wall.
    f.sheet([[(LEFT, 4.02, SKY + .02), (LEFT, 7.87, SKY + .02)], [(RIGHT, 4.02, SKY + .02), (RIGHT, 7.87, SKY + .02)]], LIME, flip=False)
    for x in (LEFT, RIGHT):
        f.sheet([[(x, 4.28, LEDGE), (x, 7.87, LEDGE)], [(x, 4.28, SKY + .02), (x, 7.87, SKY + .02)]], LIME)
    f.sheet([[(LEFT, 7.865, 4.76), (RIGHT, 7.865, 4.76)], [(LEFT, 7.865, SKY + .02), (RIGHT, 7.865, SKY + .02)]], CELL, uv=[[(0, 0), (1, 0)], [(0, 1), (1, 1)]])
    return f.mesh('Upper storey and vault', 32)


def make_inside(mats):
    """Rear wall of a shop with its door opening and thirteen niches, side walls with a painted dado."""
    f = Form(*mats)
    niches, deep = [], .215
    def niche(x, z, half, high, x0, z0, x1, z1):
        spring, centre = z + high * .52, (x, z + high * .5)
        def hole(g): return cusped(x, spring, half, high * .46, z, g, 28)
        o = rect(x0, z0, x1, z1)
        def frame(d): return rect(x - half - .055 + d, z - .05 + d, x + half + .055 - d, z + high + .055 - d)
        a = rays(centre, o, frame(0), hole(0), n=56)
        skin(f, centre, a, [(o, BACK, 0), (frame(-.008), BACK, LIME), (frame(0), BACK + .012, LIME), (hole(.004), BACK + .012, LIME), (hole(0), BACK + .018, LIME), (hole(0), BACK + deep, LIME)])
        cap(f, hole(0), centre, a, BACK + deep, LIME)
        niches.append((x, z, half, high))
    rows = [(FLOOR + 1.16, .42), (FLOOR + 1.80, .42), (FLOOR + 2.44, .40)]
    cuts = [FLOOR + .98, FLOOR + 1.68, FLOOR + 2.32, FLOOR + 3.00]
    left, right = DOOR - DOOR_W - .09, DOOR + DOOR_W + .09
    for x0, x1 in ((LEFT, left), (right, RIGHT)):
        mid = (x0 + x1) / 2
        for i, (z, high) in enumerate(rows):
            for a, b in ((x0, mid), (mid, x1)):
                niche((a + b) / 2, z, .185, high, a, cuts[i], b, cuts[i + 1])
        f.sheet([[(x0, BACK, cuts[3]), (x1, BACK, cuts[3])], [(x0, BACK, 4.56), (x1, BACK, 4.56)]], LIME)
    top = FLOOR + DOOR_H + .09
    niche(DOOR, rows[2][0], .40, rows[2][1], left, top, right, cuts[3])
    f.sheet([[(left, BACK, cuts[3]), (right, BACK, cuts[3])], [(left, BACK, 4.56), (right, BACK, 4.56)]], LIME)
    # Door frame and the dark store behind it.
    for x0, z0, x1, z1 in ((left, FLOOR, left + .09, top), (right - .09, FLOOR, right, top), (left, top - .09, right, top)):
        f.block((x0, BACK - .022, z0), (x1, BACK + .10, z1), WOOD, .008)
    f.block((left + .06, BACK - .015, FLOOR - .01), (right - .06, BACK + .12, FLOOR + .035), WOOD, .008)
    x0, x1, z1 = left + .09, right - .09, top - .09
    f.sheet([[(x0, BACK + .09, FLOOR), (x0, 7.87, FLOOR), (x1, 7.87, FLOOR), (x1, BACK + .09, FLOOR)], [(x0, BACK + .09, z1), (x0, 7.87, z1), (x1, 7.87, z1), (x1, BACK + .09, z1)]], DARK)
    # Dado: framed rectangles drawn in blue-green line, waist high.
    def dado(p, q):
        p, q = Vector(p), Vector(q)
        L = (q - p).length
        n = max(1, round(L / .72))
        f.sheet([[(*p, FLOOR), (*q, FLOOR)], [(*p, FLOOR + .98), (*q, FLOOR + .98)]], DADO, uv=[[(0, 0), (n, 0)], [(0, 1), (n, 1)]])
    dado((LEFT, BACK), (left, BACK))
    dado((right, BACK), (RIGHT, BACK))
    dado((LEFT, 4.30), (LEFT, BACK))
    dado((RIGHT, BACK), (RIGHT, 4.30))
    for x, flip in ((LEFT, False), (RIGHT, True)):
        f.sheet([[(x, 4.30, FLOOR + .98), (x, BACK, FLOOR + .98)], [(x, 4.30, 4.56), (x, BACK, 4.56)]], LIME, flip=flip)
    return f.mesh('Shop inside', 32), niches


def make_leaf(mats):
    """One leaf of the rear door, hinged at x = 0, opening towards -Y: planks, rails, ring bosses."""
    w, h, f = DOOR_W - .004, DOOR_H - .03, Form(*mats)
    f.block((0, -.016, .02), (w, .016, h), 0, .004)
    for z0, z1 in ((.02, .13), (.60, .70), (1.16, 1.26), (h - .10, h)):
        f.block((.0, -.030, z0), (w, .030, z1), 0, .006)
    for x0, x1 in ((0, .075), (w - .075, w)):
        f.block((x0, -.028, .02), (x1, .028, h), 0, .006)
    for z in (.365, .93, 1.49):
        f.block((.125, -.024, z - .17), (w - .125, .024, z + .17), 0, .010)
        g = Form(*mats).turn([(0, .018), (.012, .017), (.017, .010), (.020, .006), (.030, .005), (.034, .0)], n=14, steps=2, slot=1)
        f.put(g, Matrix.Translation((w / 2, -.023, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    return f.mesh('Door leaf')


def make_portal(mats):
    """The face of the street towards the open court: painted border and a red spandrel around the vault's mouth."""
    f = Form(*mats)
    path = curve(VAULT, 8)
    inner = [(3.66, 0.), (3.66, SKY)] + [(y - .36 * (1 - k / (len(path) - 1)) - .02, z - .16 * k / (len(path) - 1)) for k, (y, z) in enumerate(path.tolist())][2:]
    inner = [p for i, p in enumerate(inner) if i == 0 or p != inner[i - 1]]
    line = inner + [(-y, z) for y, z in inner[-2::-1]]
    def frame(d): return rect(-4.93 + d, 0, 4.93 - d, 12.62 - d)
    centre = (0., 7.4)
    def hole(g):
        p = np.array(line)
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        q = p + np.column_stack([t[:, 1], -t[:, 0]]) * g
        q[len(p) // 2] = (0, p[len(p) // 2][1] + g * 1.15)
        return q.tolist()
    a = rays(centre, frame(0), hole(0), n=160)
    uv = lambda x, y, z: (np.abs(x), z)
    skin(f, centre, a, [(frame(0), .35, 0), (frame(0), 0, LIME), (hole(.10), 0, FRESCO), (hole(.085), -.018, LINE), (hole(.02), -.018, LINE), (hole(0), 0, LIME), (hole(0), 1.05, LIME)], uv, 0.)
    return f.mesh('Court portal', 32)


def street_height(x, y):
    """Height of the trodden earth: ruts of light carts, a rise towards the plinths, a little more in the court."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    court = smooth(x, 43.0, 43.9) * smooth(x, 53.6, 52.7)
    side = np.abs(y) / np.where((x > 44.7) & (x < 51.9), 4.55, EDGE + .02)
    z = .058 + .026 * court + .010 * grain(x * .7, y * .9, 0., 1) + .005 * grain(x * 2.6, y * 2.6, 3., 2) + .014 * side ** 3
    for r in (-.78, .74):
        z = z - .010 * np.exp(-((y - r - .08 * grain(x * .16, 0. * y, 5., 4)) / .06) ** 2)
    edge = np.minimum(smooth(x, 8.78, 9.4), smooth(x, 87.4, 86.8))
    return lerp(.036, z, edge * lerp(1, smooth(side, 1, .93), court))


def make_ground(mats):
    """Trodden sandy earth over the paving of the covered street and its court."""
    x, y = np.linspace(8.78, 87.4, 420), np.linspace(-1, 1, 37)
    X, Y = np.broadcast_arrays(x[:, None], y[None] * np.where((x > 44.7) & (x < 51.9), 4.55, EDGE + .02)[:, None])
    f = Form(*mats)
    f.sheet(np.stack([X, Y, street_height(X, Y)], -1), uv=np.stack([X, Y], -1), flip=False)
    return f.mesh('Street earth', 60)


def make_litter(rng, mats, n=3400):
    """What a market drops: straw, leaves, petals and crumbs of plaster, most of it swept against the plinths."""
    f = Form(*mats)
    x = np.array([rng.uniform(9.4, 86.8) for _ in range(n)])
    y = np.array([rng.choice((-1, 1)) * (3.44 - min(3.4, rng.expovariate(1.6 if rng.random() < .7 else .6))) for _ in range(n)])
    for a, b, z in zip(x, y, street_height(x, y)):
        k = rng.choices(range(5), (9, 4, 2, 1, 2))[0]
        turn, c = rng.uniform(0, math.tau), rng.uniform(.7, 1.3)
        if k == 0:                                                   # a stalk of straw, slightly bent
            L, w, up = .060 * c, .0024, rng.uniform(.001, .012)
            rows = [[(-L, -w, .002), (-L, w, .002)], [(0, -w, .003 + up), (0, w, .004 + up)], [(L, -w, .002), (L, w, .003)]]
        elif k == 4:                                                 # a crumb
            L = .007 * c
            rows = [[(-L, -L, 0), (-L, L, 0)], [(-L * .4, -L * .5, L), (-L * .5, L * .4, L * 1.1)], [(L * .5, -L * .6, L * .9), (L * .4, L * .5, L)], [(L, -L, 0), (L, L, 0)]]
        else:                                                        # leaf or petal, curled
            L, w = (.026, .011) if k == 1 else (.012, .009)
            rows = [[(-L * c, 0, .004), (-L * c, .001, .004)], [(-L * .2, -w * c, .009), (-L * .2, w * c, .007)], [(L * .5, -w * .8 * c, .007), (L * .5, w * .8 * c, .010)], [(L * c, 0, .005), (L * c, .001, .005)]]
        f.sheet((np.array(rows) @ np.array(Matrix.Rotation(turn, 3, 'Z')).T) + (a, b, z), k)
    return f.mesh('Litter')


def make_lamp(mats):
    """Hanging oil lamp: glass bowl in a brass ring on three chains, its flame at the origin."""
    f = Form(*mats)
    f.turn([(0, -.128), (.010, -.126), (.030, -.112), (.052, -.080), (.062, -.040), (.066, .012), (.070, .030), (.067, .031), (.062, .010), (.058, -.040), (.047, -.080), (.026, -.106), (0, -.114)], slot=1, n=30, steps=3)
    f.turn([(0, -.052), (.054, -.052)], slot=2, n=24, steps=1)                                   # oil
    f.turn([(.0665, .012), (.0735, .014), (.0745, .024), (.0725, .034), (.0675, .034)], n=36, steps=2)
    f.turn([(0, -.158), (.006, -.152), (.009, -.144), (.005, -.136), (.014, -.128), (.030, -.113), (.028, -.110)], n=20, steps=3)
    f.tube([(0, 0, -.060), (0, 0, -.036)], .0028, 3, 8, 1)
    for k in range(3):
        a = k * math.tau / 3 + .4
        p, q = Vector((.072 * math.cos(a), .072 * math.sin(a), .024)), Vector((.012 * math.cos(a), .012 * math.sin(a), .44))
        for i in range(17):                                          # links, every other one turned
            m = p.lerp(q, (i + .5) / 17)
            f.tube([m - (q - p) / 34 * 1.15, m + (q - p) / 34 * 1.15], .0026 if i % 2 else .0036, 0, 5, 1)
    f.turn([(0, .490), (.008, .484), (.010, .470), (.020, .452), (.030, .440), (.028, .436), (0, .444)], n=24, steps=3)
    for i in range(26):
        f.tube([(0, 0, .488 + i * .054), (0, 0, .488 + (i + 1.12) * .054)], .0030 if i % 2 else .0044, 0, 6, 1)
    return f.mesh('Hanging lamp')


def make_corner(mats):
    """Slim pilaster that covers a seam between two walls of the court; above the springing of the arch the seam is wider."""
    return Form(*mats).block((-.115, -.022, 3.30), (.115, .03, 4.42), 0, .008).block((-.225, -.034, 4.40), (.225, .03, 4.47), 0, .010).block((-.205, -.022, 4.46), (.205, .03, 8.22), 0, .008).mesh('Court pilaster')


# ---- pictures for the hall. Red, yellow, green and black on white, as uncovered in 2017; blue only towards the court.

CREAM, MAROON, OXIDE, OCHRE, MOSS, INKY = (.80, .755, .68), (.33, .13, .10), (.60, .17, .12), (.74, .53, .20), (.27, .41, .33), (.12, .09, .08)
LEAFY = (OXIDE, (.78, .40, .30), MOSS, MOSS, OCHRE, None)


def white(w, h, wide, rng, tone=CREAM):
    """Polished lime with a little age in it."""
    p = Paint(w, h, wide, tone, False)
    y, x = np.mgrid[0:h, 0:w] * p.px
    p.a = p.a * (1 + .022 * grain(x * 1.6, y * 1.6, 1., 5) + .012 * grain(x * 7, y * 7, 2., 6))[..., None]
    return p


def draw_panel(rng):
    """Half of a shop front, 1.7 x 3.2 m: ochre border line, small scattered sprigs above the arch."""
    p = white(640, 1205, 1.7, rng)
    x1, z1 = 1.70 - .055, 4.205 - FLOOR - .055
    for d, w, c in ((0, .011, OCHRE), (.030, .004, MAROON)):
        p.line([(x1 - d, -.05), (x1 - d, z1 - d)], w, c, 1).line([(x1 - d, z1 - d), (-.05, z1 - d)], w, c, 1)
    s = SPRING - FLOOR
    for x, z, h, way in ((1.38, s + 1.17, .17, 1), (1.02, s + 1.21, .13, -1), (.62, s + 1.27, .10, 1), (1.42, s + .80, .15, -1), (1.17, s + .98, .12, 1), (1.44, s + .46, .12, 1), (1.50, s + .18, .09, -1), (.80, s + 1.20, .09, 1)):
        k = (OXIDE, (.80, .48, .36), MOSS, MOSS, OCHRE, None)
        p.plant((x, z - h * .5), h, k, rng, way, 3, .9)
    for x, z in ((1.27, s + 1.28), (.40, s + 1.31), (1.50, s + .64), (1.31, s + .72), (.92, s + 1.12), (1.52, s + 1.00), (1.53, s + .32)):
        p.rosette((x, z), .020, 5, OXIDE, None, OCHRE, None, rng.random())
    return p


def draw_net(rng, sunflower):
    """Half of a vault bay, 3.68 m x 6 m of arc: maroon net on white, a painted rosette at the crown."""
    p = white(736, 1240, 3.68, rng)
    crown = float(np.hypot(*np.diff(curve(VAULT, 8), axis=0).T).sum())
    def net(pts, c=MAROON):
        for w, k in ((.017, c), (.0045, CREAM)):
            p.line(pts, w, k, 1)
    m = 1.84
    for s in (-1, 1):
        def q(*pts): return [(m + s * x, z) for x, z in pts]
        # fans that rise from both springings, a five-pointed knot on each haunch, kites up to the crown
        net(q((1.78, .05), (1.52, 1.35), (1.62, 2.55), (1.20, 3.35)))
        net(q((1.78, .05), (1.02, 1.55), (1.20, 2.50), (1.62, 2.55)))
        net(q((1.70, .02), (.58, 1.28), (0, 1.95)))
        net(q((1.02, 1.55), (.58, 1.28)))
        net(q((1.02, 1.55), (.46, 2.42), (0, 1.95)))
        net(q((1.20, 2.50), (.46, 2.42), (.62, 3.18), (1.20, 3.35), (1.20, 2.50)))
        net(q((.46, 2.42), (0, 2.92), (.62, 3.18), (.36, 3.98), (0, 3.62), (0, 2.92)))
        net(q((1.20, 3.35), (1.22, 4.15), (.36, 3.98)))
        net(q((1.84, 3.72), (1.20, 3.35)))
        net(q((1.84, 4.62), (1.22, 4.15), (1.10, 5.05), (1.84, 5.30)))
        net(q((1.10, 5.05), (.72, 4.66), (.36, 3.98)))
        p.plant(q((.80, 2.62))[0], .34, (OXIDE, OCHRE, MOSS, MOSS, OCHRE, None), rng, s, 3)
        p.plant(q((1.42, 4.28))[0], .26, (OXIDE, OCHRE, MOSS, MOSS, OCHRE, None), rng, -s, 3)
        for x, z in ((1.40, 1.75), (.62, 1.86), (.30, 3.30), (.80, 4.05), (1.50, 3.05)):
            p.rosette((m + s * x, z), .050, 6, OXIDE, OCHRE, MOSS, None, x)
    p.plant((m, .42), .30, (OXIDE, OXIDE, OXIDE, OXIDE, OCHRE, None), rng, 1, 3, .7)                          # red sprig over the arch below
    c = (m, crown)
    if sunflower:
        for k in range(22):
            a = k * math.tau / 22
            p.blade((c[0] + .30 * math.cos(a), c[1] + .30 * math.sin(a)), a, .66, .105, OCHRE, (.86, .70, .42), .5, .22, 0, MAROON)
        p.disc(c, .33, MAROON).disc(c, .29, CREAM)
        p.rosette(c, .27, 12, OXIDE, OCHRE, MOSS, None, 0, 2)
    else:
        for k in range(16):
            a = (k + .5) * math.tau / 16
            p.blade((c[0] + .55 * math.cos(a), c[1] + .55 * math.sin(a)), a, .42, .10, (.80, .70, .58), CREAM, .5, .3, 0, OXIDE)
        p.disc(c, .575, OCHRE).disc(c, .535, CREAM)
        for k in range(8):
            a = k * math.tau / 8
            p.cup((c[0] + .20 * math.cos(a), c[1] + .20 * math.sin(a)), a, .27, OXIDE if k % 2 else MOSS, OCHRE, None, OCHRE, 5, 1.5)
        p.disc(c, .20, OCHRE).rosette(c, .185, 8, OXIDE, (.8, .4, .3), MOSS)
    return p


def draw_rib():
    """Across half a rib, .35 m: paired maroon lines near its edge."""
    p = Paint(128, 16, .35, CREAM)
    for x, w in ((.292, .013), (.255, .006)):
        p.rect(x - w, -.2, x + w, .3, MAROON)
    return p


def draw_dado(rng):
    p = white(256, 344, .72, rng)
    for d, w, c in ((.050, .008, MOSS), (.075, .003, MOSS)):
        for a, b in (((d, d), (.72 - d, d)), ((.72 - d, d), (.72 - d, .90 - d)), ((.72 - d, .90 - d), (d, .90 - d)), ((d, .90 - d), (d, d))):
            p.line([a, b], w, c, 1)
    p.rect(-.1, .905, .9, .921, MOSS).rect(-.1, .932, .9, .938, MAROON)
    return p


def draw_cell(rng):
    """Rear wall of an upper cell, 3.9 x 3.26 m: a tall blind pointed panel over a rectangular one, net above."""
    p = white(512, 428, 3.905, rng)
    c = 1.735
    for d, w in ((0, .013), (.045, .006)):
        arch = pointed(c, 2.05, .62 - d, .55, .98 + d, 0, 20)
        p.line(arch + arch[:1], w, MOSS, 1)
        for x0, x1 in ((c - .62, c + .62), (c - 1.52, c - .80), (c + .80, c + 1.95)):
            q = rect(x0 + d, .16 + d, x1 - d, .82 - d)
            p.line(q + q[:1], w, MOSS, 1)
    for s in (-1, 1):
        p.line([(c, 2.66), (c + s * .8, 3.25)], .010, MOSS, 1).line([(c + s * .62, 2.35), (c + s * 1.25, 2.85), (c + s * .8, 3.25)], .010, MOSS, 1).line([(c + s * 1.25, 2.85), (c + s * 1.7, 3.25)], .010, MOSS, 1)
    p.plant((c, 1.14), .95, (OXIDE, OCHRE, MOSS, MOSS, OCHRE, None), rng, 1, 5)
    return p


def draw_fresco(rng):
    """Half of the court portal, 4.93 x 12.62 m: border of rosettes and crossed leaves, flowers on a red ground over the arch."""
    p = white(720, 1843, 4.93, rng, (.82, .775, .705))
    blue, teal = (.16, .24, .42), (.20, .42, .42)
    path = curve(VAULT, 8)
    x0 = 4.93 - .78
    # the red field over the vault
    def field(x, y):
        edge = np.interp(y, path[:, 1], path[:, 0], left=9, right=0)
        return np.maximum(np.maximum(edge + .10 - x, 8.6 - y), np.maximum(x - x0 + .10, y - 11.98))
    p.lay(field, (-.05, 8.5), (x0, 12.05), (.56, .11, .10))
    y, x = np.mgrid[0:p.h, 0:p.w] * p.px
    inside = (field(x, y) < -.03)[..., None]
    art = Paint(p.w, p.h, p.wide)
    art.a = p.a.copy()
    ink = ((.90, .86, .78), (.62, .70, .80), (.86, .82, .72), (.86, .82, .72), blue, None)
    for pts in ([(4.05, 8.7), (3.75, 9.5), (4.0, 10.3), (3.45, 10.9), (3.9, 11.6), (3.2, 11.8), (2.8, 11.35), (2.2, 11.75), (1.6, 11.6), (1.0, 11.85), (.4, 11.8)], [(3.45, 10.9), (3.0, 11.0), (2.6, 11.75)], [(3.75, 9.5), (4.05, 9.9)]):
        art.scroll(pts, ink, rng, .20, .155, .014, range(1, len(pts), 2), .16, 7)
    for q, r in (((3.86, 10.75), .15), ((3.42, 11.35), .17), ((2.45, 11.55), .12), ((1.9, 11.82), .10), ((3.95, 9.2), .12), ((3.70, 11.80), .13), ((4.02, 11.15), .10)):
        art.rosette(q, r, 6, blue if r < .13 else (.90, .86, .78), (.62, .70, .80), OCHRE, None, r * 40)
    p.a = np.where(inside, art.a, p.a)
    # upright and crossing borders
    for a, w, c in ((x0, .010, MAROON), (x0 + .045, .005, blue), (4.93 - .20, .005, blue), (4.93 - .155, .010, MAROON)):
        p.line([(a, -.2), (a, 12.02 + (a - x0) * .7)], w, c, 1).line([(a, 12.02 + (a - x0) * .7), (-.2, 12.02 + (a - x0) * .7)], w, c, 1)
    mid = (x0 + .045 + 4.93 - .20) / 2
    for k in range(21):
        z = .32 + k * .565
        if k % 2 == 0:
            p.disc((mid, z), .165, OXIDE, .012).rosette((mid, z), .145, 8, OXIDE, (.80, .42, .34), OCHRE, None, 0, 2)
        else:
            for a in (.8, 2.35, 3.94, 5.49):
                p.blade((mid, z), a, .20, .038, teal, blue, .6, .7)
            p.disc((mid, z), .028, OXIDE)
    for k in range(12):
        z = 12.30
        p.rosette((.25 + k * .36, z), .085 if k % 2 else .06, 7, OXIDE if k % 2 else blue, None, OCHRE, None, k)
        p.blade((.43 + k * .36, z), .5, .13, .025, teal).blade((.43 + k * .36, z), math.pi + .5, .13, .025, teal)
    for k in range(40):
        p.disc((x0 - .055, .3 + k * .21), .016, OXIDE if k % 2 else blue)
    return p


def draw_prints(rng, size=1024):
    """Height of trodden earth, 3 x 3 m: feet, hooves, drag marks. Mid grey is level."""
    p = Paint(size, size, 3., (.5,) * 3)
    y, x = np.mgrid[0:size, 0:size] / size
    def ring(k, s): return grain(np.cos(x * math.tau) * k, np.sin(x * math.tau) * k, np.cos(y * math.tau) * k * 1.0, s) + grain(np.sin(y * math.tau) * k, np.cos(x * math.tau) * k, np.sin(x * math.tau) * k, s + 9)
    p.a += (.05 * ring(3, 1) + .035 * ring(11, 2) + .025 * ring(34, 3))[..., None]
    for _ in range(90):
        at, way = (rng.uniform(0, 3), rng.uniform(0, 3)), rng.choice((0, math.pi)) + rng.gauss(0, .45)
        c, s, deep = math.cos(way), math.sin(way), rng.uniform(.04, .16)
        shoe = rng.random() < .85
        def at_(u, v): return at[0] + u * c - v * s, at[1] + u * s + v * c
        if shoe:
            p.lay(lambda X, Y: np.hypot((X - at[0]) * c + (Y - at[1]) * s - .055, (-(X - at[0]) * s + (Y - at[1]) * c) * 1.85) - .064, (at[0] - .3, at[1] - .3), (at[0] + .3, at[1] + .3), (.5 - deep,) * 3, 7)
            heel = at_(-.075, 0)
            p.lay(lambda X, Y: np.hypot(X - heel[0], Y - heel[1]) - .029, (at[0] - .3, at[1] - .3), (at[0] + .3, at[1] + .3), (.5 - deep * 1.1,) * 3, 7)
        else:
            p.disc(at, .054, (.5 + deep * .15,) * 3).disc(at, .046, (.5 - deep * .6,) * 3).disc(at_(-.022, 0), .026, (.5 - deep * .3,) * 3)
    return p

# ---------------------------------------------------------------- goods. Sizes come from dated museum pieces where a line says so

def at(x=0., y=0., z=0., turn=0., tilt=0., roll=0., size=1.):
    """Matrix for a thing: tilted about its x axis, rolled about y, then turned about the upright and moved."""
    return Matrix.Translation((x, y, z)) @ Euler((tilt, roll, turn)).to_matrix().to_4x4() @ Matrix.Diagonal((size, size, size, 1))


CLOTHS = {                                                          # weave, ground, two inks, gold or third ink
    'white': (None, (.90, .87, .80)), 'cream': (None, (.84, .76, .62)), 'crimson': (None, (.50, .07, .09)), 'saffron': (None, (.85, .50, .14)), 'indigo': (None, (.13, .18, .33)), 'black cloth': (None, (.10, .085, .08)),
    'pink': (None, (.80, .47, .47)), 'green': (None, (.17, .32, .21)), 'lilac': (None, (.55, .42, .55)), 'buff': (None, (.68, .54, .36)), 'sacking': (None, (.56, .46, .32)),
    'red dots': ('dots', (.88, .84, .76), (.62, .13, .12), (.25, .36, .24), (.62, .13, .12), False), 'gold dots': ('dots', (.20, .33, .24), (.80, .62, .30), (.75, .58, .28), (.80, .60, .28), True),
    'sprigs': ('sprig', (.90, .86, .77), (.68, .16, .15), (.26, .40, .28), (.78, .56, .22), False), 'gold sprigs': ('sprig', (.45, .06, .10), (.86, .66, .34), (.70, .56, .30), (.88, .68, .34), True),
    'brocade': ('lattice', (.74, .55, .26), (.66, .16, .20), (.22, .36, .26), (.88, .68, .32), True), 'velvet': ('lattice', (.42, .04, .07), (.80, .36, .30), (.24, .36, .22), (.86, .66, .32), True),
    'chintz': ('chintz', (.88, .83, .72), (.60, .12, .11), (.20, .30, .36), (.76, .52, .22), False), 'stripes': ('stripe', (.86, .78, .60), (.58, .12, .12), (.22, .34, .24), (.76, .54, .20), False),
    'silk stripes': ('stripe', (.72, .52, .20), (.52, .07, .14), (.20, .32, .24), (.90, .70, .36), True), 'sash': ('pallu', (.90, .86, .76), (.70, .17, .18), (.22, .38, .32), (.84, .62, .28), True)}
WEAVES = {'dots': dot_cloth, 'sprig': sprig_cloth, 'lattice': lattice_cloth, 'chintz': chintz, 'stripe': stripe_cloth, 'pallu': pallu}


class Goods:
    """Builds every kind of thing once. goods('Lota', 'brass') gives the same mesh each time."""
    def __init__(self, mats):
        self.m, self.made, self.rng = mats, {}, random.Random(SEED + 5)

    def __call__(self, kind, *args):
        key = (kind, *args)
        if key not in self.made:
            got = getattr(self, kind.lower().replace(' ', '_'))(*args)
            if isinstance(got, Form):
                got = got.mesh(' '.join((kind, *map(str, args))))
            self.made[key] = got
        return self.made[key]

    # ---- materials by name

    def mat(self, name):
        m = self.m
        if name in CLOTHS:
            weave, ground, *inks = CLOTHS[name]
            silk = name in ('brocade', 'silk stripes', 'gold sprigs', 'pink', 'saffron', 'lilac')
            return m.cloth(name.capitalize() + ' cloth', weave and (weave.capitalize() + ' weave', WEAVES[weave]), ground, *inks, sheen=1. if name == 'velvet' else .3, silk=silk)
        metals = {'brass': ((.88, .67, .30), .20), 'old brass': ((.60, .44, .20), .34), 'copper': ((.78, .40, .25), .24), 'tin': ((.62, .60, .56), .34), 'silver': ((.86, .85, .82), .18),
                  'gold': ((.98, .76, .32), .16), 'iron': ((.24, .22, .20), .45), 'steel': ((.58, .58, .60), .24), 'bronze': ((.34, .27, .17), .36)}
        if name in metals:
            return m.metal(name.capitalize(), *metals[name])
        if name.startswith('chased '):
            return m.metal(name.capitalize(), *metals[name[7:]], True)
        glass = {'green glass': (.42, .66, .46), 'amber glass': (.72, .46, .16), 'clear glass': (.86, .90, .88), 'blue glass': (.25, .38, .66), 'smoke glass': (.30, .22, .16)}
        if name in glass:
            return m.glass(name.capitalize(), glass[name])
        plain = {'celadon': dict(colour=(.55, .64, .52), rough=.12, mottle=.05), 'turquoise': dict(colour=(.16, .47, .47), rough=.12, mottle=.10), 'clay': dict(colour=(.62, .33, .20), rough=.85, mottle=.18), 'black glaze': dict(colour=(.09, .07, .06), rough=.14),
                 'jade': dict(colour=(.66, .72, .60), rough=.20, mottle=.08, **{'Subsurface Weight': .4, 'Subsurface Scale': .02}), 'ivory': dict(colour=(.88, .81, .66), rough=.35), 'paper': dict(colour=(.80, .71, .54), rough=.85),
                 'leather': dict(colour=(.30, .15, .09), rough=.5), 'black hide': dict(colour=(.07, .055, .05), rough=.24, mottle=.2), 'red leather': dict(colour=(.55, .11, .09), rough=.45), 'rope': dict(colour=(.60, .49, .33), rough=.9, scale=60), 'jute': dict(colour=(.57, .45, .30), rough=.95, scale=40, mottle=.2, grit=.3),
                 'pearl': dict(colour=(.90, .87, .80), rough=.16, mottle=.04), 'ruby': dict(colour=(.62, .05, .09), rough=.06, mottle=.2), 'emerald': dict(colour=(.06, .42, .22), rough=.06, mottle=.2), 'ghee': dict(colour=(.90, .72, .32), rough=.3), 'lime paste': dict(colour=(.92, .90, .86), rough=.6),
                 'touchstone': dict(colour=(.05, .05, .055), rough=.3), 'tobacco': dict(colour=(.21, .11, .06), rough=.7), 'reed': dict(colour=(.72, .56, .33), rough=.5), 'sandalwood': dict(colour=(.72, .50, .29), rough=.6), 'aloes': dict(colour=(.17, .11, .08), rough=.7), 'charcoal': dict(colour=(.05, .045, .04), rough=.95)}
        if name in plain:
            return m.plain(name.capitalize(), **plain[name])
        if name == 'porcelain':
            return m.painted('Blue and white', lambda: porcelain(self.rng), 1, 1, .09, soil=.02)
        if name == 'wicker':
            return m.wicker('Cane basket', (.62, .43, .24), 76, 11)
        if name == 'dark wicker':
            return m.wicker('Old basket', (.40, .25, .13), 60, 9)
        if name == 'teak':
            return m.wood('Teak box', (.36, .21, .12))
        if name == 'pale wood':
            return m.wood('Pale wood', (.62, .45, .28))
        if name == 'bidri':
            return m.inlay('Bidri', (.045, .042, .045), (.80, .79, .77))
        raise KeyError(name)

    def food(self, name, colour, rough=.6, **more): return self.m.plain(name, colour, rough, mottle=.22, scale=30, **more)

    # ---- vessels, spun from (radius, height)

    def lota(self, metal='brass'):                                  # V&A IS.21-1889: .154 across, .123 high
        return Form(self.mat(metal)).turn([(0, .004), (.030, .004), (.034, 0), (.036, .004), (.031, .010), (.040, .016), (.068, .034), (.077, .055), (.069, .077), (.050, .091), (.044, .098), (.046, .106), (.054, .119), (.0555, .123), (.0535, .1235), (.043, .108), (.040, .098), (.060, .078), (.070, .055), (.0, .020)], n=44, steps=4)

    def gourd(self, metal='brass'):                                 # double-bellied flask of the Mandi painting
        return Form(self.mat(metal)).turn([(0, .003), (.040, .003), (.042, 0), (.044, .006), (.034, .014), (.050, .026), (.082, .062), (.086, .088), (.070, .122), (.040, .146), (.034, .156), (.040, .166), (.048, .184), (.044, .204), (.026, .222), (.018, .240), (.016, .286), (.018, .300), (.027, .312), (.028, .316), (.022, .315), (.012, .296), (.0, .28)], n=40, steps=4)

    def ewer(self, metal='chased brass'):                           # V&A 1479-1904: .285 high
        f = Form(self.mat(metal))
        f.turn([(0, .003), (.050, .003), (.054, 0), (.054, .007), (.046, .012), (.030, .032), (.024, .044), (.030, .052), (.066, .078), (.086, .112), (.084, .138), (.060, .176), (.032, .204), (.019, .220), (.022, .223), (.0235, .226), (.022, .229), (.019, .233), (.0195, .252), (.026, .270), (.028, .273), (.024, .272), (.014, .25), (.0, .24)], n=48, steps=4)
        f.tube([(.078, 0, .100), (.098, 0, .122), (.106, 0, .165), (.108, 0, .208), (.116, 0, .240), (.130, 0, .258), (.137, 0, .252)], [.017, .0135, .010, .0080, .0070, .0065, .0050], 0, 12, 5)
        f.tube([(-.022, 0, .262), (-.046, 0, .278), (-.080, 0, .262), (-.097, 0, .215), (-.092, 0, .160), (-.072, 0, .128)], [.0045, .0055, .0055, .0052, .0052, .0042], 0, 10, 5)
        return f.turn([(0, .27), (.022, .274), (.024, .280), (.012, .288), (.005, .296), (.007, .302), (0, .309)], n=24, steps=3)

    def basin(self, metal='tin'):                                   # Cleveland 2020.205: .345 across, .17 high
        return Form(self.mat(metal)).turn([(0, .004), (.070, .004), (.078, 0), (.078, .013), (.070, .018), (.102, .032), (.120, .055), (.108, .080), (.083, .096), (.082, .110), (.100, .124), (.140, .145), (.1725, .162), (.174, .166), (.170, .168), (.120, .142), (.078, .112), (.076, .096), (.0, .04)], n=56, steps=4)

    def spittoon(self, metal='bronze'):                             # V&A IS.10-1987: .078 high, .109 across
        return Form(self.mat(metal)).turn([(0, .002), (.020, .002), (.0215, 0), (.0215, .009), (.018, .012), (.030, .022), (.033, .031), (.028, .042), (.020, .049), (.0205, .052), (.018, .057), (.028, .064), (.050, .073), (.0545, .075), (.0545, .078), (.048, .076), (.018, .060), (.016, .05), (0, .03)], n=40, steps=4)

    def sprinkler(self, metal='silver'):                            # V&A IS.46-1988: .32 high, .077 across
        return Form(self.mat(metal)).turn([(0, .003), (.028, .003), (.032, 0), (.032, .005), (.024, .016), (.020, .026), (.032, .038), (.0385, .054), (.034, .072), (.018, .090), (.009, .103), (.012, .106), (.020, .115), (.012, .124), (.008, .130), (.013, .140), (.010, .150), (.0065, .20), (.004, .27), (.003, .300), (.006, .309), (.0045, .315), (0, .320)], n=28, steps=3)

    def pot(self, metal='copper', r=.16):                           # cooking pot, round belly and wide lip
        return Form(self.mat(metal), self.mat('tin')).turn([(0, 0), (r * .45, r * .02), (r * .86, r * .28), (r, r * .62), (r * .93, r * .96), (r * .74, r * 1.16), (r * .72, r * 1.22), (r * .90, r * 1.30), (r * .92, r * 1.32), (r * .90, r * 1.325), (r * .70, r * 1.23)], n=44, steps=4).turn([(r * .70, r * 1.23), (r * .71, r * 1.15), (r * .90, r * .95), (r * .96, r * .62), (r * .8, r * .28), (0, r * .05)], slot=1, n=44, steps=4)

    def lidded(self, metal='chased brass', r=.075):                 # round box with a domed lid and a bud
        k = r / .075
        return Form(self.mat(metal)).turn([(a * k, z * k) for a, z in ((0, .002), (.050, .002), (.056, 0), (.056, .006), (.070, .014), (.075, .030), (.074, .046), (.076, .048), (.0775, .050), (.076, .053), (.066, .068), (.040, .084), (.014, .092), (.006, .097), (.009, .103), (.007, .110), (0, .114))], n=44, steps=4)

    def tray(self, metal='brass', r=.24, high=.028):
        return Form(self.mat(metal)).turn([(0, .003), (r * .5, .003), (r * .90, .002), (r * .90, .002), (r * .95, .006), (r, high), (r * 1.025, high + .002), (r * 1.02, high + .004), (r * .985, high + .001), (r * .93, .009), (r * .88, .006), (0, .006)], n=56, steps=3)

    def bowl(self, stuff='brass', r=.075):
        return Form(self.mat(stuff)).turn([(0, .004), (r * .42, .004), (r * .46, 0), (r * .47, r * .10), (r * .70, r * .22), (r * .93, r * .55), (r, r * .82), (r * 1.01, r * .84), (r * .97, r * .84), (r * .88, r * .55), (r * .62, r * .24), (0, r * .16)], n=40, steps=4)

    def flask(self, stuff='green glass', h=.26):                    # globe with a long slim neck
        k = h / .26
        return Form(self.mat(stuff)).turn([(a * k, z * k) for a, z in ((0, .010), (.034, .004), (.040, 0), (.046, .004), (.070, .034), (.079, .070), (.066, .108), (.034, .134), (.019, .150), (.015, .172), (.0145, .225), (.018, .245), (.023, .257), (.021, .260), (.012, .246), (.010, .20), (.012, .16), (.030, .128), (.060, .10), (.072, .070), (.062, .036), (0, .016))], n=36, steps=4)

    def phial(self, stuff='clear glass', h=.11, cork='gold'):       # scent bottle with stopper
        k = h / .11
        return Form(self.mat(stuff), self.mat(cork)).turn([(a * k, z * k) for a, z in ((0, .004), (.016, .002), (.019, 0), (.021, .004), (.027, .020), (.028, .038), (.022, .054), (.011, .064), (.008, .074), (.0085, .084), (.012, .088), (.010, .089), (.005, .080), (.014, .058), (.022, .038), (.018, .012), (0, .008))], n=24, steps=3).turn([(a * k, z * k) for a, z in ((0, .080), (.0048, .082), (.0052, .089), (.0095, .092), (.0080, .100), (.004, .106), (0, .110))], slot=1, n=14, steps=2)

    def jar(self, stuff='porcelain', h=.24, lid=True):              # shouldered jar with a cap
        k = h / .24
        f = Form(self.mat(stuff)).turn([(a * k, z * k) for a, z in ((0, .006), (.044, .004), (.047, 0), (.050, .004), (.058, .040), (.076, .100), (.084, .142), (.078, .176), (.054, .196), (.040, .200), (.039, .214), (.041, .216), (.036, .215), (.035, .198), (.0, .19))], n=44, steps=4)
        if lid:
            f.turn([(a * k, z * k) for a, z in ((.046, .203), (.0475, .204), (.047, .222), (.036, .233), (.012, .238), (.009, .243), (.011, .250), (0, .254))], n=36, steps=3)
        return f

    def dish(self, stuff='porcelain', r=.16):                       # stands on its edge, face to -Y, bottom at z = 0
        g = Form(self.mat(stuff)).turn([(0, .006), (r * .48, .006), (r * .5, 0), (r * .52, .008), (r * .78, r * .17), (r, r * .30), (r * 1.005, r * .305), (r * .98, r * .312), (r * .74, r * .20), (r * .5, .018), (0, .014)], n=52, steps=3)
        return Form(self.mat(stuff)).put(g, at(0, .01, r * .98, tilt=math.pi / 2 - .22) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'))

    def lamp_stand(self, metal='brass'):                            # .425 high, five wicks
        f = Form(self.mat(metal), self.mat('charcoal')).turn([(0, .004), (.078, .004), (.084, 0), (.085, .010), (.070, .020), (.040, .032), (.020, .050), (.014, .070), (.022, .086), (.013, .100), (.012, .118), (.030, .126), (.098, .134), (.102, .142), (.098, .143), (.030, .134), (.014, .150), (.011, .20), (.020, .228), (.010, .250), (.009, .330), (.018, .346), (.010, .360), (.016, .372), (.050, .384), (.066, .402), (.067, .406), (.060, .402), (.030, .390), (.007, .392), (.006, .412), (.009, .420), (0, .427)], n=44, steps=3)
        for k in range(5):
            a = k * math.tau / 5
            f.put(Form(self.mat(metal), self.mat('charcoal')).tube([(.055, 0, .398), (.080, 0, .402), (.094, 0, .409)], [.014, .010, .004], 0, 10, 3).tube([(.07, 0, .404), (.092, 0, .412), (.099, 0, .418)], .0018, 1, 6, 2), Matrix.Rotation(a, 4, 'Z'))
        return f

    def huqqa(self):                                                # Met painting of c.1670: globe on a stand in a tray, straight reed
        f = Form(self.mat('bidri'), self.mat('tin'), self.mat('teak'), self.mat('clay'), self.mat('reed'), self.mat('silver'))
        f.turn([(0, .004), (.108, .004), (.114, 0), (.117, .018), (.115, .019), (.108, .008), (.050, .010), (.034, .022), (.018, .038), (.026, .056), (.018, .070), (.030, .084), (.058, .096), (.060, .100), (.050, .104)], slot=1, n=44, steps=3)
        f.turn([(0, .090), (.030, .092), (.064, .106), (.0835, .152), (.066, .200), (.030, .222), (.020, .228), (.028, .240), (.026, .246), (.032, .262), (.020, .262)], slot=0, n=48, steps=4)
        f.turn([(.018, .255), (.012, .270), (.018, .290), (.010, .304), (.016, .324), (.009, .340), (.012, .352), (.020, .358)], slot=2, n=24, steps=3)
        f.turn([(.008, .352), (.022, .358), (.029, .378), (.030, .392), (.026, .392)], slot=3, n=24, steps=3).turn([(.030, .392), (.027, .405), (.014, .418), (.005, .424), (.006, .431), (0, .436)], slot=5, n=24, steps=3)
        return f.tube([(-.060, 0, .195), (-.40, -.02, .36), (-.95, -.06, .60)], [.0042, .0042, .0034], 4, 8, 6).tube([(-.93, -.058, .592), (-1.0, -.064, .622)], [.006, .004], 5, 8, 2)

    def surahi(self):                                               # clay water bottle, a cup over its mouth
        f = Form(self.mat('clay'), self.mat('tin')).turn([(0, .003), (.058, .003), (.062, 0), (.064, .008), (.090, .050), (.110, .110), (.098, .170), (.056, .214), (.032, .238), (.027, .262), (.026, .320), (.031, .338), (.037, .346), (.032, .347), (.020, .330), (0, .3)], n=40, steps=4)
        return f.turn([(.036, .336), (.040, .335), (.043, .350), (.038, .382), (.022, .392), (0, .394)], slot=1, n=28, steps=3)

    # ---- baskets, sacks and what is heaped in them

    def basket(self, r=.18, h=.20, stuff='wicker'):
        f = Form(self.mat(stuff), self.mat('rope')).turn([(0, .004), (r * .60, 0), (r * .66, 0), (r * .80, h * .30), (r * .93, h * .72), (r, h), (r * .955, h), (r * .89, h * .72), (r * .76, h * .3), (0, .012)], n=48, steps=5)
        ring = [(r * .98 * math.cos(a), r * .98 * math.sin(a), h + .004 * math.sin(a * 24)) for a in np.linspace(0, math.tau, 97)]
        for turn in (0, .13):
            f.put(Form(self.mat(stuff), self.mat('rope')).tube(ring, .0085, 1, 7, 1), Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation((0, 0, turn * .03)))
        return f

    def sack(self, r=.21, h=.46, stuff='jute'):                      # open mouth, rim rolled outwards
        ph = self.rng.uniform(0, 9)
        def slump(a, t): return 1 + .035 * np.sin(a * 3 + ph) * np.sin(t * 5) + .018 * np.sin(a * 7 + ph * 2 + t * 9) + .010 * np.sin(a * 17 + t * 30)
        return Form(self.mat(stuff)).turn([(0, .004), (r * .82, 0), (r * .98, h * .07), (r * 1.06, h * .30), (r * 1.0, h * .62), (r * .92, h * .86), (r * .95, h * .92), (r * 1.10, h * .93), (r * 1.13, h * .98), (r * 1.06, h * 1.03), (r * .93, h * 1.01), (r * .86, h * .93), (r * .84, h * .80), (0, h * .78)], n=60, steps=5, flute=slump)

    def grain_of(self, name):
        """One seed or nut as (form, its half sizes)."""
        k = {'chickpeas': ((.80, .62, .36), (.0048, .0052, .0046)), 'rice': ((.90, .86, .74), (.0014, .0044, .0013)), 'mung': ((.38, .42, .18), (.0026, .0034, .0026)), 'red lentils': ((.80, .37, .19), (.0030, .0030, .0014)), 'black gram': ((.10, .085, .08), (.0030, .0040, .0030)), 'wheat': ((.76, .56, .30), (.0020, .0044, .0019)),
             'pepper': ((.10, .075, .06), (.0027, .0027, .0027)), 'coriander': ((.60, .48, .27), (.0026, .0026, .0028)), 'cardamom': ((.55, .62, .37), (.0036, .0078, .0036)), 'cloves': ((.23, .12, .08), (.0019, .0078, .0019)), 'turmeric': ((.80, .50, .10), (.0068, .0200, .0066)), 'ginger': ((.72, .60, .42), (.0100, .0210, .0085)),
             'almonds': ((.62, .37, .19), (.0070, .0120, .0045)), 'pistachios': ((.80, .70, .50), (.0056, .0088, .0055)), 'walnuts': ((.58, .41, .25), (.0165, .0185, .0170)), 'raisins': ((.22, .11, .07), (.0050, .0072, .0042)), 'apricots': ((.84, .50, .17), (.0165, .0180, .0085)), 'areca': ((.55, .33, .19), (.0115, .0115, .0135))}[name]
        rough = .42 if name in ('raisins', 'apricots', 'chickpeas', 'black gram') else .6
        r = k[1]
        f = Form(self.food(name.capitalize(), k[0], rough, **({'Subsurface Weight': .2, 'Subsurface Scale': .004} if name in ('apricots', 'raisins') else {})))
        ridge = (lambda a, t: 1 + .10 * np.sin(a * 5) + .06 * np.sin(a * 9 + t * 14)) if name in ('walnuts', 'raisins', 'ginger') else None
        big = r[1] > .010
        n, prof = (7, [(0, -1), (.80, -.62), (.96, .30), (0, 1)]) if big else (5, [(0, -1), (.95, 0), (0, 1)])
        f.turn(prof, n=n, steps=1, flute=ridge)
        f.v[0] = f.v[0] * np.array((r[0], r[2], r[1])) @ np.array(Matrix.Rotation(math.pi / 2, 3, 'X')).T       # lying down, long side along y
        return f, r

    def heap(self, name, r=.16, high=.09):
        """A cone of seeds or nuts, thick enough for a close look; the inside is a plain mound."""
        rng = self.rng
        seed, (a, b, c) = self.grain_of(name)
        size = max(a, (a + b) / 2) * 1.05
        n = int(min(1700, 1.25 * (r / size) ** 2 * math.sqrt(1 + (high / r) ** 2)))
        size = max(size, r / math.sqrt(n / 1.25))                    # very small seeds are drawn a little larger
        grow = size / (max(a, (a + b) / 2) * 1.05)
        f = Form(*seed.mats)
        def z(q): return high * (1 - (q / r) ** 1.35) * (1 - .22 * math.exp(-(q / r / .16) ** 2))
        f.turn([(q * r, z(q * r) - c * grow * .8) for q in (0, .1, .25, .5, .75, .92, 1.0)] + [(r * 1.01, -.02)], n=40, steps=3)
        for i in range(n):
            q, w = r * math.sqrt((i + .5) / n), i * 2.399963
            slope = -math.atan((z(min(q + .004, r)) - z(max(q - .004, 0))) / (.008 if .004 < q < r - .004 else .006))
            up = Euler((rng.gauss(0, .30), slope + rng.gauss(0, .30), 0)).to_matrix().to_4x4()
            f.put(seed, Matrix.Translation(((q + rng.gauss(0, size * .22)) * math.cos(w), (q + rng.gauss(0, size * .22)) * math.sin(w), z(q) + rng.uniform(-.2, .5) * c * grow)) @ Matrix.Rotation(w, 4, 'Z') @ up @ Matrix.Rotation(rng.uniform(0, math.tau), 4, 'Z') @ Matrix.Diagonal((grow, grow, grow, 1)))
        return f

    def full_basket(self, name, r=.18, h=.17, stuff='wicker'):
        f = Form(*self('Basket', r, h, stuff).materials, self.grain_of(name)[0].mats[0])
        f.put(self.form_of('basket', r, h, stuff))
        return f.put(self.form_of('heap', name, r * .93, r * .50), Matrix.Translation((0, 0, h - .012)), [2])

    def full_sack(self, name, r=.21, h=.46):
        f = Form(self.mat('jute'), self.grain_of(name)[0].mats[0])
        return f.put(self.form_of('sack', r, h)).put(self.form_of('heap', name, r * .88, r * .34), Matrix.Translation((0, 0, h * .90)), [1])

    def form_of(self, kind, *args):
        key = ('form', kind, *args)
        if key not in self.made:
            self.made[key] = getattr(self, kind)(*args)
        return self.made[key]

    def fruit(self, name):
        def ball(profile, colour, r, rough=.4, ribs=0, amp=.0, stem=True, **more):
            f = Form(self.food(name.capitalize(), colour, rough, **more), self.mat('teak'))
            f.turn([(a * r, z * r) for a, z in profile], n=40 if ribs else 18, steps=4 if ribs else 2, flute=(lambda a, t: 1 + amp * np.abs(np.cos(a * ribs / 2)) * np.sin(t * math.pi)) if ribs else None)
            return f.tube([(0, 0, profile[-1][1] * r - .004), (.002, 0, profile[-1][1] * r + r * .18)], [.0032, .0024] if r > .05 else .0014, 1, 6, 2) if stem else f
        round_, apple = [(0, 0), (.55, .06), (.98, .70), (.86, 1.45), (.40, 1.86), (0, 1.94)], [(0, .10), (.20, .02), (.62, .14), (.96, .80), (.90, 1.36), (.52, 1.70), (.16, 1.66), (0, 1.52)]
        return {'pomegranate': lambda: ball([(0, 0), (.55, .06), (1, .75), (.86, 1.48), (.36, 1.82), (.24, 1.90), (.42, 2.22), (.35, 2.24), (.14, 1.97), (0, 1.94)], (.64, .32, .21), .042, .52, 6, .03, False),
                'apple': lambda: ball(apple, (.74, .58, .27), .034, .40), 'pear': lambda: ball([(0, .08), (.24, .02), (.72, .20), (.98, .86), (.78, 1.50), (.46, 2.04), (.36, 2.44), (.16, 2.62), (0, 2.58)], (.66, .62, .24), .033, .42),
                'melon': lambda: ball([(0, 0), (.50, .05), (.96, .62), (1.0, 1.0), (.90, 1.46), (.46, 1.84), (0, 1.90)], (.78, .62, .26), .092, .6, 10, .055, True, grit=.4), 'orange': lambda: ball(round_, (.86, .45, .10), .034, .42, stem=False, grit=.35)}[name]()

    def fruit_basket(self, name, r=.20, h=.14, stuff='dark wicker'):
        one = self.form_of('fruit', name)
        size = max(np.abs(v[:, :2]).max() for v in one.v) * 1.02
        f = Form(*one.mats, self.mat(stuff), self.mat('rope')).put(self.form_of('basket', r, h, stuff), None, [2, 3])
        return self.pile(f, one, size, h - size * .55, r * .93)

    def pile(self, f, one, size, z, room, step=1.05):
        """Round things packed into a heap, layer on layer."""
        rng, layer = self.rng, 0
        while room > size * .8:
            for i in range(-9, 10):
                for j in range(-9, 10):
                    x, y = (i + (j % 2) * .5 + layer * .5) * size * 2.03, (j + layer * .33) * size * 1.76
                    if math.hypot(x, y) < room - size * .75:
                        f.put(one, at(x + rng.gauss(0, .002), y + rng.gauss(0, .002), z + size, rng.uniform(0, 6), rng.gauss(0, .7), rng.gauss(0, .7)) @ Matrix.Translation((0, 0, -size)))
            layer, z, room = layer + 1, z + size * 1.55, room - size * step
        return f

    def grapes(self, colour='black'):                                # a bunch in a nest of cotton, as Bernier saw in winter
        rng = self.rng
        f = Form(self.food('Black grapes', (.13, .06, .11), .25) if colour == 'black' else self.food('White grapes', (.62, .66, .30), .22, **{'Subsurface Weight': .4, 'Subsurface Scale': .006}), self.mat('white'), self.mat('teak'))
        berry = Form(*f.mats).turn([(0, -1), (.75, -.66), (1, 0), (.75, .66), (0, 1)], n=9, steps=2)
        for i in range(74):
            t = (i + .5) / 74
            w, wide = i * 2.4, .046 * math.sin(math.pi * min(1, t * .86 + .10)) ** .8 * (1 - .35 * t)
            f.put(berry, Matrix.Translation(((wide + rng.gauss(0, .003)) * math.cos(w), .10 - t * .20, .036 + max(-.018, wide * .75 * math.sin(w)))) @ Matrix.Diagonal((.0092, .0098, .0092, 1)))
        def fluff(a, t): return 1 + .08 * np.sin(a * 5 + 1) + .045 * np.sin(a * 9 + t * 7) + .02 * np.sin(a * 17 + t * 14)
        nest = Form(*f.mats).turn([(0, .004), (.72, 0), (1.02, .14), (1.08, .34), (.96, .50), (.78, .44), (.5, .18), (0, .10)], n=90, steps=6, slot=1, flute=fluff)
        f.put(nest, Matrix.Diagonal((.092, .150, .10, 1)))
        return f.tube([(0, .09, .040), (.006, .13, .052)], .0022, 2, 6, 2)

    # ---- cloth

    def stack(self, k, n=6):                                         # folded lengths, round folds to the front
        rng = random.Random(100 + k)
        sets = (('white', 'red dots', 'sprigs', 'white', 'stripes', 'chintz'), ('crimson', 'saffron', 'stripes', 'indigo', 'white', 'green'), ('brocade', 'velvet', 'gold sprigs', 'silk stripes', 'gold dots', 'crimson'),
                ('white', 'cream', 'white', 'white', 'cream', 'white'), ('chintz', 'sprigs', 'red dots', 'chintz', 'buff', 'indigo'), ('pink', 'lilac', 'saffron', 'green', 'silk stripes', 'gold sprigs'), ('stripes', 'buff', 'crimson', 'red dots', 'cream', 'green'))
        names = sets[k % len(sets)]
        f, z = Form(*[self.mat(q) for q in names]), 0.
        for i in range(n):
            layers = rng.choice((3, 4, 5, 6))
            g = Form(*f.mats)
            folded(rng.uniform(.40, .47), rng.uniform(.27, .32), layers, rng, .0062, (i * 5 + k) % len(names), g)
            f.put(g, at(rng.uniform(-.010, .010), rng.uniform(-.010, .010), z, rng.uniform(-.035, .035)))
            z += layers * .0070 + .0012
        return f

    def small_pile(self, k):                                          # the same for a niche: short lengths, .24 wide and .19 deep
        f = self.form_of('stack', k, 7)
        return Form(*f.mats).put(f, Matrix.Diagonal((.56, .64, .95, 1)))

    def book_pile(self, k):
        return self.joined([(self.form_of('book', .20, .17, .036, (i + k) % 2), at(.004 * (i % 3), .003 * (i % 2), i * .0365, .05 * math.sin(i * 2 + k))) for i in range(5 + k)])

    def length(self, name, layers=4):
        return folded(.44, .17, layers, self.rng, .0062, mats=(self.mat(name),))

    def bolt(self, name, w=.92, r=.055, tail=0.):
        return bolt(w, r, self.rng, tail=tail, mats=(self.mat(name), self.mat('pale wood')), core=1)

    def gift_tray(self, k=0):                                         # painting of about 1615: small lengths fanned in a gilt tray
        f = Form(self.mat('brass'), *[self.mat(q) for q in (('saffron', 'pink', 'lilac', 'gold dots', 'indigo', 'buff'), ('gold sprigs', 'silk stripes', 'green', 'pink', 'brocade', 'white'))[k]])
        f.put(self.form_of('tray', 'brass', .33, .030), None, [0])
        for i in range(6):
            g = folded(.17, .29, 2, self.rng, .0062, i + 1, Form(*f.mats))
            f.put(g, at(-.205 + i * .082, .01 * math.cos(i), .010 + i * .0022, .05 * (i - 2.5) * -1, roll=.070))
        return f

    def spread(self, name, wide=.80, long=1.0, seed=0):
        """An opened length lying on the floor, rumpled where it was thrown down. The buyers' end is at y = 0."""
        X, R = np.meshgrid(np.linspace(-wide / 2, wide / 2, 70), np.linspace(0, long, 80))
        ridge = np.clip(np.sin(R * 15 + 3.6 * grain(X * 2.4, R * 1.6, 1, seed) + X * 2.5), .05, 1) - .05
        z = .006 + .046 * ridge ** 1.5 * (.35 + .65 * smooth(R, .15, .8)) + .006 * np.abs(grain(X * 9, R * 7, seed, 3))
        return Form(self.mat(name)).sheet(np.stack([X + .03 * grain(R * 2.2, X, seed, 4) + .012 * np.sin(R * 9), R + .02 * grain(X * 4, R, 2, seed), z], -1), uv=np.stack([X + 1, R], -1))

    def bundles(self, k=0, rows=4, wide=.92):
        """Rows of small rolled packets, ends to the street, a dark cloth between the rows (Mandi painting)."""
        rng = random.Random(70 + k)
        names = (('white', 'pink', 'saffron', 'crimson', 'stripes', 'red dots'), ('white', 'indigo', 'green', 'sprigs', 'crimson', 'cream'), ('brocade', 'velvet', 'silk stripes', 'gold sprigs', 'pink', 'gold dots'))[k % 3]
        one = [bolt(.36, .031, rng, thick=.0055, slot=i, core=i, mats=[self.mat(n) for n in names] + [self.mat('leather')]) for i in range(len(names))]
        f = Form(*one[0].mats)
        for row in range(rows):
            n = 13 - row % 2
            for i in range(n):
                x = (i - (n - 1) / 2) * (wide - .062) / 12.4
                f.put(one[rng.choices(range(6), (4, 2, 2, 1, 1, 1))[0]], at(x, rng.uniform(-.014, .014), row * .060, math.pi / 2 + rng.gauss(0, .015)) @ at(0, 0, 0) @ Matrix.Translation((0, 0, .031)) @ Matrix.Rotation(rng.uniform(0, 6), 4, 'X') @ Matrix.Translation((0, 0, -.031)))
        return f

    def rug(self, wide=1.9, deep=1.15):                              # flat-woven, dark red and black stripes, short fringe
        f = Form(self.m.painted('Striped rug', dari, rough=.95, relief=.5, soil=.07), self.mat('cream'))
        u, v = np.linspace(-wide / 2, wide / 2, 40), np.linspace(-deep / 2, deep / 2, 26)
        U, V = np.meshgrid(u, v)
        z = .009 + .005 * grain(U * 4, V * 4, 1, 2) + .010 * np.clip(np.sin(U * 3.1 + V * 1.3), .9, 1) - .009
        f.sheet(np.stack([U + .008 * np.sin(V * 7), V + .010 * np.sin(U * 5), z + .002], -1))
        for s in (-1, 1):
            for q in np.linspace(-deep / 2 + .01, deep / 2 - .01, 58):
                f.tube([(s * wide / 2, q, .009), (s * (wide / 2 + .03), q + self.rng.gauss(0, .004), .005), (s * (wide / 2 + .055), q + self.rng.gauss(0, .009), .003)], [.0022, .0018, .0010], 1, 4, 1)
        return f

    def reed_mat(self, wide=3.3, deep=2.65):                         # split-reed matting over the shop floor
        f = Form(self.m.wicker('Reed mat', (.66, .55, .36), 44, 11), self.mat('red leather'))
        X, Y = np.meshgrid(np.linspace(-wide / 2, wide / 2, 40), np.linspace(-deep / 2, deep / 2, 30))
        f.sheet(np.stack([X, Y, .0022 + .0012 * grain(X * 3, Y * 3, 1, 6)], -1))
        for s in (-1, 1):                                             # bound edges
            f.block((-wide / 2, s * deep / 2 - .02, 0), (wide / 2, s * deep / 2 + .02, .005), 1, .002).block((s * wide / 2 - .02, -deep / 2, 0), (s * wide / 2 + .02, deep / 2, .005), 1, .002)
        return f

    def mattress(self, wide=1.7, deep=1.1):                          # cotton pad four inches thick under a white sheet (Bernier)
        x, y = np.linspace(-1, 1, 60), np.linspace(-1, 1, 44)
        X, Y = np.meshgrid(x, y)
        e = np.maximum(np.abs(X) ** 14, np.abs(Y) ** 12)
        z = .098 * (1 - e) ** .45 + .006 * grain(X * 5, Y * 4, 2, 1) * (1 - e) + .004 * np.abs(np.sin(X * 21 + 3 * grain(X * 3, Y * 3, 1))) * (1 - e) + .004
        return Form(self.mat('white')).sheet(np.stack([X * wide / 2, Y * deep / 2, z], -1))

    def bolster(self, name='velvet', L=.72, r=.13):
        def soft(a, t): return 1 + .05 * np.sin(a * 11) * (np.abs(t - .5) > .42) + .012 * np.sin(a * 3 + t * 12)
        g = Form(self.mat(name), self.mat('gold')).turn([(0, -L / 2 + .010), (r * .25, -L / 2 + .004), (r * .72, -L / 2 + .012), (r * .97, -L / 2 + .07), (r, -L * .25), (r, L * .25), (r * .97, L / 2 - .07), (r * .72, L / 2 - .012), (r * .25, L / 2 - .004), (0, L / 2 - .010)], n=44, steps=5, flute=soft)
        for s in (-1, 1):
            g.turn([(0, s * (L / 2 + .006)), (.016, s * (L / 2 + .002)), (.018, s * (L / 2 - .010))], slot=1, n=12, steps=2)
        for uv in g.uv[:1]:
            uv *= (math.tau * r, L)
        return Form(*g.mats).put(g, at(0, 0, r * .93, 0, 0, math.pi / 2) @ Matrix.Diagonal((.93, 1, 1, 1)))

    def bale(self, k=0):                                              # stock wrapped in cloth and corded
        c = Clay((-.42, -.30, -.02), (.42, .30, .50), .011)
        def box(x, y, z):
            q = [np.abs(x) - .30, np.abs(y) - .19, np.abs(z - .22) - .15]
            return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - .06
        c.part((-.38, -.27, 0), (.38, .27, .44), box)
        def dent(x, y, z): return -.018 * (np.exp(-((np.abs(x) - .17) / .022) ** 2) + np.exp(-(y / .022) ** 2)) + .010 * grain(x * 7, y * 7, z * 7, k) + .005 * grain(x * 24, y * 24, z * 24, k + 1)
        c.push(dent)
        c.keep(lambda x, y, z: .004 - z)
        v, faces = c.mesh(.05)
        b = Form(self.mat(('jute', 'buff', 'cream')[k]), self.mat('rope'))
        b.v, b.uv, b.f, b.slot, b.n = [v], [v[:, :2]], [list(q) for q in faces], [0] * len(faces), len(v)
        for x in (-.17, .17):
            b.tube([(x, -.237, .03), (x, -.243, .22), (x, -.20, .415), (x, 0, .432), (x, .20, .415), (x, .243, .22), (x, .237, .03)], .0075, 1, 7, 4)
        return b.tube([(-.35, 0, .03), (-.353, 0, .22), (-.31, 0, .415), (0, 0, .434), (.31, 0, .415), (.353, 0, .22), (.35, 0, .03)], .0075, 1, 7, 4)

    def carpet_picture(self, k):
        look = (dict(), dict(ground=(.05, .10, .19), border=(.42, .04, .05)), dict(ground=(.38, .03, .05), border=(.10, .20, .13)))[k]
        return self.m.painted(f'Carpet {k + 1}', lambda: carpet(self.rng, **look), 1, 1, .95, relief=.4, soil=.12, **{'Sheen Weight': .4})

    def carpet_roll(self, k=0):                                       # 4.3 m of 6 mm pile makes a roll .2 across
        r, w = .105, 1.7
        f = bolt(w, r, self.rng, thick=.0085, mats=(self.carpet_picture(k), self.mat('cream'), self.mat('rope')))
        for uv in f.uv:
            uv[:] = uv[:, ::-1] / np.array((1.5, 2.3))
        for x in (-w * .28, w * .27):
            f.tube([(x, (r + .003) * math.cos(a), r + (r + .003) * math.sin(a)) for a in np.linspace(0, math.tau, 25)], .005, 2, 6, 1)
        for s in (-1, 1):                                             # fringe of the warps
            for a in np.linspace(0, math.tau * 2.6, 90):
                q = r * (.40 + .23 * a / math.tau)
                f.tube([(s * w / 2, q * math.cos(a), r + q * math.sin(a)), (s * (w / 2 + .04), q * math.cos(a) * 1.05, r + q * math.sin(a) * 1.05 - .008)], [.0022, .001], 1, 4, 1)
        return f

    def carpet_flat(self, k=0, wide=1.5, long=2.3):
        """A carpet unrolled on the floor, its short end to the buyers."""
        X, Y = np.meshgrid(np.linspace(-wide / 2, wide / 2, 40), np.linspace(-long / 2, long / 2, 60))
        z = .008 + .004 * np.abs(grain(X * 3, Y * 3, k)) + .010 * np.clip(np.sin(Y * 2.3 + X + k), .93, 1) - .0093
        f = Form(self.carpet_picture(k), self.mat('cream')).sheet(np.stack([X + .006 * np.sin(Y * 5), Y, z], -1), uv=np.stack([X / wide + .5, Y / long + .5], -1))
        for s in (-1, 1):
            for q in np.linspace(-wide / 2, wide / 2, 110):
                f.tube([(q, s * long / 2, .007), (q + self.rng.gauss(0, .004), s * (long / 2 + .03), .004), (q + self.rng.gauss(0, .009), s * (long / 2 + .055), .003)], [.0026, .002, .0012], 1, 4, 1)
        return f

    def carpet_folded(self, k=0):
        f = folded(.80, .55, 4, self.rng, .013, mats=(self.carpet_picture(k),))
        for uv in f.uv:
            uv[:] = uv[:, ::-1] / np.array((1.5, 2.3))
        return f

    # ---- boxes, furniture, tools

    def chest(self, w=.72, d=.42, h=.40, open_=0.):                   # teak, iron straps, ring handles
        f = Form(self.mat('teak'), self.mat('iron'), self.mat('brass'))
        body, lid = .80 * h, .20 * h
        f.block((-w / 2, -d / 2, .035), (w / 2, d / 2, .195 if open_ else body), 0, .006)
        for lo, hi in (((-w / 2, -d / 2), (w / 2, -d / 2 + .022)), ((-w / 2, d / 2 - .022), (w / 2, d / 2)), ((-w / 2, -d / 2), (-w / 2 + .022, d / 2)), ((w / 2 - .022, -d / 2), (w / 2, d / 2))) if open_ else ():
            f.block((*lo, .18), (*hi, body), 0, .006)
        for x in (-w / 2 + .05, w / 2 - .05):
            for y in (-d / 2 + .05, d / 2 - .05):
                f.block((x - .03, y - .03, 0), (x + .03, y + .03, .045), 0, .008)
        top = Form(*f.mats).block((-w / 2 - .008, -d - .008, 0), (w / 2 + .008, .004, lid * .55), 0, .008)
        top.block((-w / 2 + .03, -d + .03, lid * .5), (w / 2 - .03, -.03, lid), 0, .02)
        for x in (-w * .32, w * .32):
            f.block((x - .017, -d / 2 - .004, .03), (x + .017, -d / 2 + .01, body), 1, .0015)
            top.block((x - .017, -d - .012, -.012), (x + .017, .006, lid * .55 + .004), 1, .0015)
            for z in (.07, body * .5, body - .03):
                f.put(Form(*f.mats).turn([(0, .006), (.006, .004), (.008, 0)], slot=1, n=10, steps=2), at(x, -d / 2 - .004, z, 0, math.pi / 2))
        top.block((-.028, -d - .014, -.05), (.028, -d - .006, lid * .4), 2, .003)
        f.block((-.045, -d / 2 - .006, body - .115), (.045, -d / 2 + .004, body - .015), 2, .004)
        for s in (-1, 1):
            f.tube([(s * (w / 2 + .004), -.045, body * .62), (s * (w / 2 + .020), -.040, body * .50), (s * (w / 2 + .022), 0, body * .44), (s * (w / 2 + .020), .040, body * .50), (s * (w / 2 + .004), .045, body * .62)], .005, 1, 8, 4)
        return f.put(top, Matrix.Translation((0, d / 2, body)) @ Matrix.Rotation(-open_, 4, 'X'))

    def cabinet(self):                                                 # V&A W.10-1935: .84 x .462 x .55, ivory flowers on dark wood
        m = self.m.painted('Ivory inlay', lambda: ivory_inlay(self.rng), 1, 1, .32, soil=.05)
        f = Form(self.mat('teak'), m, self.mat('brass'))
        f.block((-.42, -.231, .02), (.42, .231, .57), 0, .004)
        for s in (-1, 1):
            f.sheet([[(s * .21 - .205, -.2325, .030), (s * .21 + .205, -.2325, .030)], [(s * .21 - .205, -.2325, .560), (s * .21 + .205, -.2325, .560)]], 1, uv=[[(0, 0), (1, 0)], [(0, 1), (1, 1)]])
            f.sheet([[(s * .4215, -.225, .030), (s * .4215, .225, .030)], [(s * .4215, -.225, .560), (s * .4215, .225, .560)]], 1, uv=[[(0, 0), (1, 0)], [(0, 1), (1, 1)]])
            f.tube([(s * .424, -.05, .36), (s * .440, -.045, .325), (s * .442, 0, .312), (s * .440, .045, .325), (s * .424, .05, .36)], .005, 2, 8, 4)
        f.sheet([[(-.415, -.226, .5715), (.415, -.226, .5715)], [(-.415, .226, .5715), (.415, .226, .5715)]], 1, uv=[[(0, 0), (2, 0)], [(0, 1), (2, 1)]])
        f.block((-.030, -.238, .27), (.030, -.231, .35), 2, .003)
        for x in (-.37, .37):
            for y in (-.18, .18):
                f.put(Form(*f.mats).turn([(0, 0), (.020, 0), (.026, .010), (.018, .022)], slot=2, n=16, steps=2), at(x, y))
        return f

    def casket(self, k=0):                                              # small box, .28 x .20 x .16
        m = self.m.painted('Ivory inlay', lambda: ivory_inlay(self.rng), 1, 1, .32, soil=.05) if k else self.m.painted('Lacquer', lambda: lacquer(self.rng), 1, 1, .20, soil=.03)
        f = Form(self.mat('teak'), m, self.mat('brass')).block((-.138, -.098, 0), (.138, .098, .156), 0, .004)
        for a, w, d in ((0, .134, .099), (math.pi, .134, .099), (math.pi / 2, .094, .139), (-math.pi / 2, .094, .139)):
            g = Form(*f.mats).sheet([[(-w, -d, .005), (w, -d, .005)], [(-w, -d, .150), (w, -d, .150)]], 1, uv=[[(0, .1), (1, .1)], [(0, .75), (1, .75)]])
            f.put(g, Matrix.Rotation(a, 4, 'Z'))
        f.sheet([[(-.134, -.094, .1568), (.134, -.094, .1568)], [(-.134, .094, .1568), (.134, .094, .1568)]], 1, uv=[[(0, .1), (1, .1)], [(0, .8), (1, .8)]])
        return f.block((-.014, -.104, .085), (.014, -.097, .125), 2, .002).tube([(-.04, 0, .157), (-.030, 0, .180), (.030, 0, .180), (.04, 0, .157)], .0035, 2, 8, 4)

    def pan_box(self):                                                  # octagon .145 across, .092 high (V&A IS.2066-1883)
        def eight(a, t): return math.cos(math.pi / 8) / np.cos(np.mod(a, math.pi / 4) - math.pi / 8)
        return Form(self.mat('bidri')).turn([(0, .002), (.070, .002), (.070, .002), (.0785, 0), (.0785, 0), (.0785, .046), (.0785, .046), (.081, .047), (.081, .058), (.081, .058), (.076, .060), (.060, .080), (.044, .089), (.030, .091), (.030, .091), (0, .092)], n=48, steps=2, flute=eight)

    def balance(self, wide=.40, pan=.075, laid=False):                   # hand scales: hung from a cord at the origin, or laid down on the floor
        f, z = Form(self.mat('brass'), self.mat('rope'), self.mat('iron')), .009 if laid else -.11
        f.tube([(0, 0, z), (.03, .04, .003), (.02, .09, .003), (-.03, .08, .003)] if laid else [(0, 0, z), (0, 0, 0)], .0022, 1, 6, 4)
        f.tube([(-wide / 2, 0, z + .004), (-wide / 4, 0, z - .002), (0, 0, z + .006), (wide / 4, 0, z - .002), (wide / 2, 0, z + .004)], [.0032, .0045, .0075, .0045, .0032], 2, 8, 4)
        f.tube([(0, 0, z), (0, .05, z)] if laid else [(0, -.008, z), (0, -.008, z + .055)], [.004, .001], 2, 6, 1)
        for s, dz in ((-1, .012), (1, -.012)):
            x, y, low = s * wide / 2, -pan * 1.5 if laid else 0, 0 if laid else z - .24 + dz
            for k in range(3):
                a = k * math.tau / 3 + .5
                f.tube([(x, 0, z + .002), (x + pan * .96 * math.cos(a), y + pan * .96 * math.sin(a), low + pan * .27)], .0011, 1, 5, 1)
            f.turn([(0, .0), (pan * .5, .002), (pan * .86, pan * .12), (pan, pan * .28), (pan * .985, pan * .28), (pan * .82, pan * .14), (0, .004)], (x, y, low), n=28, steps=3)
        return f

    def weights(self):                                                    # a row of round weights
        f, x = Form(self.mat('iron')), 0
        for r in (.036, .029, .023, .018, .013):
            f.turn([(0, 0), (r * .9, 0), (r, r * .15), (r, r * .75), (r * .86, r * .95), (r * .34, r), (r * .30, r * 1.2), (r * .40, r * 1.35), (0, r * 1.45)], (x, self.rng.uniform(-.01, .01), 0), n=20, steps=2)
            x += r * 1.95 + .008
        return f

    def ledger(self):                                                     # long account book in red cloth, open
        f = Form(self.mat('crimson'), self.m.painted('Written page', lambda: page(self.rng), 1, 1, .85, soil=.05), self.mat('paper'))
        f.block((-.105, -.31, 0), (.105, .31, .004), 0, .0015)
        for s in (-1, 1):
            u = np.linspace(0, 1, 10)
            v = np.linspace(-1, 1, 3)
            U, V = np.meshgrid(u, v)
            f.sheet(np.stack([(U - .5) * .196, s * (.004 + (V + 1) * .148), .006 + .012 * np.exp(-((V + 1) * 1.6 - .35) ** 2 * 3) + .001 * np.sin(U * 9)], -1), 1, uv=np.stack([U, (V + 1) / 2 if s > 0 else 1 - (V + 1) / 2], -1))
        return f

    def book(self, w=.20, h=.29, thick=.036, k=0):
        f = Form(self.m.painted(f'Book cover {k + 1}', lambda: binding(self.rng), 1, 1, .42, soil=.08), self.mat('paper'))
        f.block((-w / 2 + .003, -h / 2 + .004, .003), (w / 2 - .005, h / 2 - .004, thick - .003), 1, .001)
        for z in (0, thick - .0035):
            f.block((-w / 2, -h / 2, z), (w / 2, h / 2, z + .0035), 0, .0012)
            f.uv[-1][:] = np.stack([f.v[-1][:, 0] / w + .5, f.v[-1][:, 1] / h + .5], 1)
        f.sheet([[(-w / 2, -h / 2, z) for z in (0, thick)], [(-w / 2, h / 2, z) for z in (0, thick)]], 0, uv=[[(.30, .17), (.30, .18)], [(.31, .17), (.31, .18)]])
        return f

    def reading_stand(self):                                                # folding stand with an open book on it
        f = Form(self.mat('teak'), self.m.painted('Written page', lambda: page(self.rng), 1, 1, .85, soil=.05), self.m.painted('Book cover 1', lambda: binding(self.rng), 1, 1, .42, soil=.08), self.mat('paper'))
        lean = math.radians(48)
        for s in (-1, 1):
            m = Matrix.Translation((0, 0, .131)) @ Matrix.Rotation(s * lean, 4, 'Y')
            board = Form(*f.mats)
            for y0, y1, z0, z1 in ((-.13, .13, .004, .185), (-.13, -.045, -.19, .01), (.045, .13, -.19, .01)):
                board.block((-.007, y0, z0), (.007, y1, z1), 0, .003)
            f.put(board, m)
            u, v = np.meshgrid(np.linspace(0, 1, 12), np.linspace(0, 1, 3))
            x = .200 * u
            lift = .012 + .020 * np.exp(-((u - .13) / .16) ** 2) * (u > .0) + .010 * (1 - u)
            leaf = np.stack([-s * lift, (v - .5) * .27, x], -1)
            f.put(Form(*f.mats).sheet(leaf, 1, uv=np.stack([u if s > 0 else 1 - u, v], -1)), m)
            f.put(Form(*f.mats).block((-.0065 - .0075, -.140, -.004) if s > 0 else (.007, -.140, -.004), (-.0075, .140, .206) if s > 0 else (.0140, .140, .206), 2, .0012), m)
        return f

    def pen_box(self):
        m = self.m.painted('Lacquer', lambda: lacquer(self.rng), 1, 1, .20, soil=.03)
        f = Form(m, self.mat('brass'), self.mat('reed'), self.mat('charcoal')).block((-.12, -.0375, 0), (.12, .0375, .045), 0, .008)
        f.uv[-1][:] = np.stack([f.v[-1][:, 0] * 4 + .5, f.v[-1][:, 1] * 4 + .5 + f.v[-1][:, 2] * 4], 1)
        for x in (-.075, .075):
            f.block((x - .005, -.0385, -.0005), (x + .005, .0385, .0465), 1, .002)
        f.turn([(0, 0), (.022, 0), (.026, .012), (.020, .030), (.012, .034), (.010, .034), (.010, .026), (0, .024)], (.17, .02, 0), 1, 20, 3)
        return f.tube([(.05, -.075, .004), (.21, -.055, .004)], [.0042, .0036], 2, 6, 1).tube([(.03, -.090, .004), (.19, -.094, .004)], [.0040, .0036], 2, 6, 1)

    def slippers(self, k=0):                                                # crushed heels, curled toes
        f = Form(self.mat(('red leather', 'leather', 'buff')[k]), self.mat('gold'))
        for s, dx, dy, a in ((-1, -.055, 0, .10), (1, .060, .035, -.22)):
            g = Form(*f.mats)
            t = np.linspace(0, 1, 15)
            half = .038 * np.sin(np.clip(t * .93 + .07, 0, 1) * math.pi) ** .55 * (1 + .18 * np.sin(t * math.pi * 1.6))
            y = .13 - t * .27
            for flip, high in ((False, 0.), (True, 1.)):
                rows = []
                for i, ti in enumerate(t):
                    w = np.linspace(-1, 1, 9)
                    rise = (.052 * smooth(ti, .42, .72) * (1 - .55 * smooth(ti, .72, 1)) + .012) if high else .004
                    curl = .030 * smooth(ti, .86, 1.) ** 2
                    rows.append(np.stack([w * half[i] + s * -.006 * math.sin(ti * 3), np.full(9, y[i]), curl + (rise * np.sqrt(np.clip(1 - w ** 2, 0, 1)) if high else np.zeros(9)) + .003], 1))
                g.sheet(rows, 0, flip=flip)
            g.tube([(0, -.138, .034), (0, -.150, .046), (0, -.147, .058), (0, -.136, .058)], [.006, .004, .003, .001], 0, 6, 4)
            g.tube([(-.030, .010, .026), (-.016, -.006, .050), (0, -.012, .057), (.016, -.006, .050), (.030, .010, .026)], .0022, 1, 6, 4)
            f.put(g, at(dx, dy, 0, a))
        return f

    # ---- arms

    def sword(self, bare=False, cover='red leather'):                         # talwar V&A IS.227-1964: .966 long. Lies along x, hilt at -x, edge down
        f = Form(self.mat('steel'), self.mat(cover), self.mat('gold'))
        t = np.linspace(0, 1, 26)
        x, z = -.36 + t * .84, .098 * np.sin(t * math.pi * .62) ** 1.3
        slope = np.gradient(z, x)
        half = (.0165 if bare else .0205) * (1 + .12 * smooth(t, .6, .85)) * (1 - smooth(t, .90 if bare else .97, 1.01) * .92)
        a = np.linspace(0, math.tau, 12, endpoint=False)
        thick = .0028 if bare else .0085
        rows = [np.stack([x[i] - np.cos(a) * half[i] * slope[i], np.sin(a) * thick, z[i] + np.cos(a) * half[i]], 1) for i in range(26)]
        f.sheet([np.repeat(rows[0].mean(0)[None], 12, 0), *rows, np.repeat(rows[-1].mean(0)[None], 12, 0)], 0 if bare else 1, True)
        if not bare:
            for i, r in ((1, .012), (8, .011), (24, .010)):
                f.tube([(x[i] - .012, 0, z[i] - .012 * slope[i]), (x[i] + .014, 0, z[i] + .014 * slope[i])], half[i] * 1.10, 2, 14, 1, shape=.52)
        f.tube([(-.375, 0, .0), (-.40, 0, .0), (-.43, 0, .001), (-.462, 0, .0)], [.0095, .0125, .0135, .008], 2, 12, 4)                 # swelling grip
        f.put(Form(*f.mats).turn([(0, 0), (.034, .002), (.037, .005), (.030, .009), (.010, .012), (.008, .018), (0, .023)], slot=2, n=26, steps=3), at(-.464, 0, 0, -math.pi / 2, 0, 0) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(.15, 4, 'X'))
        f.tube([(-.372, 0, -.046), (-.372, 0, -.030), (-.372, 0, 0), (-.372, 0, .030), (-.372, 0, .046)], [.0095, .0060, .0090, .0060, .0095], 2, 10, 4)
        return f.tube([(-.372, 0, -.036), (-.392, 0, -.050), (-.425, 0, -.048), (-.452, 0, -.034), (-.464, 0, -.040)], [.0045, .0036, .0032, .0032, .0045], 2, 8, 5)

    def katar(self, sheathed=False):                                          # V&A IS.56-1985: .45 long. Point down, in the xz plane
        f = Form(self.mat('crimson' if sheathed else 'steel'), self.mat('gold'), self.mat('steel'))
        rows = [[(-w, 0, z), (-w * .35, -d, z), (0, -d * 1.25, z), (w * .35, -d, z), (w, 0, z), (w * .35, d, z), (0, d * 1.25, z), (-w * .35, d, z)] for w, d, z in ((.0405, .0045, 0), (.039, .0048, -.02), (.028, .0045, -.13), (.0135, .0055, -.225), (.0055, .0055, -.25), (.0005, .0010, -.268))]
        f.sheet(rows, 0, True)
        for s in (-1, 1):
            f.tube([(s * .040, 0, -.012), (s * .043, 0, .03), (s * .043, 0, .11), (s * .046, 0, .180)], [.0055, .0040, .0036, .0050], 1, 8, 3)
        for z in (.048, .078):
            f.tube([(-.043, 0, z), (-.020, 0, z), (0, 0, z), (.020, 0, z), (.043, 0, z)], [.0035, .0062, .0045, .0062, .0035], 1, 8, 4)
        return f.tube([(-.043, 0, .004), (0, 0, .010), (.043, 0, .004)], .0048, 1, 8, 4)

    def dagger(self, hilt='jade', cover='green'):                              # Met, about 1640: .365 long. Point down
        f = Form(self.mat(cover), self.mat(hilt), self.mat('gold'))
        z = np.linspace(0, -.235, 14)
        a = np.linspace(0, math.tau, 12, endpoint=False)
        half = np.interp(z, [-.235, -.21, -.10, 0], [.0025, .009, .0165, .0185])
        bend = .014 * np.sin(z / -.235 * math.pi * 1.35)
        f.sheet([np.stack([bend[i] + np.cos(a) * half[i], np.sin(a) * .0065, np.full(12, z[i])], 1) for i in range(14)], 0, True)
        f.tube([(-.001, 0, .003), (.001, 0, -.018)], [.0195, .0192], 2, 14, 1, shape=.45).tube([(bend[12], 0, z[12] + .012), (bend[13], 0, z[13] - .012)], [.0105, .003], 2, 10, 3, shape=.8)
        f.tube([(-.026, 0, .010), (0, 0, .006), (.026, 0, .010)], [.004, .007, .004], 1, 10, 4)
        return f.tube([(0, 0, .004), (0, 0, .040), (0, 0, .080), (.006, 0, .108), (.020, 0, .120), (.026, 0, .112)], [.0105, .0082, .0100, .0105, .0085, .003], 1, 12, 5)

    def shield(self, k=0):                                                       # .50 across, four bosses; its face looks to -Y, lowest point at z = 0
        r = .25
        f = Form(self.mat(('black hide', 'chased steel', 'red leather')[k]), self.mat('brass' if k != 1 else 'gold'))
        g = Form(*f.mats).turn([(0, .085), (.08, .079), (.16, .055), (.225, .016), (.246, .001), (.252, .003), (.250, .010), (.240, .008), (.16, .046), (0, .076)], n=60, steps=4)
        g.turn([(.198, .0375), (.200, .0390), (.212, .0310), (.212, .0290)], slot=1, n=60, steps=2)
        for i in range(4):
            a = (i + .5) * math.pi / 2
            g.put(Form(*f.mats).turn([(.036, -.006), (.036, 0), (.028, .003), (.024, .005), (.022, .014), (.010, .024), (.003, .027), (0, .031)], slot=1, n=24, steps=3, flute=lambda b, t: 1 + .10 * np.abs(np.cos(b * 4)) * (t < .4)), at(.066 * math.cos(a), .066 * math.sin(a), .0745, 0, .18 * math.sin(a) * -1, .18 * math.cos(a)))
        return f.put(g, at(0, 0, r, 0, math.pi / 2 - .16))

    def bow(self):                                                                # recurved composite bow, leaning; along z
        f = Form(self.m.painted('Lacquer', lambda: lacquer(self.rng), 1, 1, .20, soil=.03), self.mat('leather'), self.mat('white'))
        side = [(0, 0), (.004, .10), (-.05, .28), (-.125, .44), (-.115, .53), (-.060, .60), (-.030, .64)]
        pts = [(x, 0, -z) for x, z in side[::-1]] + [(x, 0, z) for x, z in side[1:]]
        f.tube(pts, [.006, .010, .016, .018, .017, .013, .015, .013, .017, .018, .016, .010, .006], 0, 10, 5, shape=.7)
        f.uv[-1][:] = np.stack([f.v[-1][:, 0] * 8, f.v[-1][:, 2] * 3], 1)
        return f.tube([(.003, 0, -.055), (.003, 0, .055)], .0175, 1, 12, 1).tube([(-.045, 0, -.62), (-.045, 0, .62)], .0016, 2, 6, 1)

    def arms_board(self, k=0):                                                     # white board, .9 x 1.1, with three rows, as in the Mandi painting
        f, rng = Form(self.mat('lime paste'), self.mat('teak')), random.Random(k)
        f.block((-.45, 0, 0), (.45, .022, 1.10), 0, .004)
        for z in (.935, .560, .245):
            f.block((-.45, -.014, z - .008), (.45, .002, z + .008), 1, .003)
        items = [(f, None)]
        for row in range(3):
            for i in range(8):
                blade = self.form_of('katar', bool(i % 2)) if row == 0 else self.form_of('dagger', ('jade', 'ivory', 'gold', 'steel')[(i * 3 + k + row) % 4], ('green', 'crimson', 'velvet', 'black hide')[(i + k) % 4])
                items.append((blade, at(-.385 + i * .110 + rng.uniform(-.006, .006), -.026, (.888, .520, .205)[row], 0, 0, rng.uniform(-.05, .05), 1. if row == 0 else .85)))
        return self.joined(items)

    def joined(self, items):
        """One form out of several, with their materials side by side."""
        mats = []
        for f, _m in items:
            mats += [m for m in f.mats if m not in mats]
        out = Form(*mats)
        for f, m in items:
            out.put(f, m, [mats.index(q) for q in f.mats])
        return out

    # ---- jewels, coins

    def beads(self, path, r, slot, form, every=2.02, second=None):
        p = curve(path, 24)
        run = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))))
        ball = Form(*form.mats).turn([(0, -1), (.86, -.5), (.86, .5), (0, 1)], n=7, steps=2)
        for i, s in enumerate(np.arange(0, run[-1], r * every)):
            q = [np.interp(s, run, p[:, k]) for k in range(3)]
            big = second and i % second[1] == 0
            form.put(ball, Matrix.Translation(q) @ Matrix.Diagonal((r, r, r, 1)) @ Matrix.Diagonal((1.35, 1.35, 1.35, 1) if big else (1, 1, 1, 1)), [second[0]] * len(form.mats) if big else [slot] * len(form.mats))
        return form

    def jewel_tray(self, k=0):                                                      # .45 x .30, lined with red or gold cloth
        rng = random.Random(40 + k)
        f = Form(self.mat('teak'), self.mat(('velvet', 'brocade', 'green')[k % 3]), self.mat('gold'), self.mat('pearl'), self.mat('ruby'), self.mat('emerald'))
        f.block((-.235, -.16, 0), (.235, .16, .010), 0, .003)
        for lo, hi in (((-.235, -.16, 0), (-.222, .16, .030)), ((.222, -.16, 0), (.235, .16, .030)), ((-.235, -.16, 0), (.235, -.147, .030)), ((-.235, .147, 0), (.235, .16, .030))):
            f.block(lo, hi, 0, .003)
        X, Y = np.meshgrid(np.linspace(-.223, .223, 24), np.linspace(-.148, .148, 16))
        f.sheet(np.stack([X, Y, .0125 + .0025 * grain(X * 26, Y * 26, k)], -1), 1, uv=np.stack([X, Y], -1))
        def ring(x, y, r, w, tilt=0.):
            f.put(Form(*f.mats).tube([(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, math.tau, 25)], w, 2, 7, 1), at(x, y, .016 + w, 0, tilt))
        def stone(x, y, r, slot, z=.017):
            f.put(Form(*f.mats).turn([(0, 1), (.62, .80), (1, .22), (1.15, .1), (1.2, 0)], n=12, steps=2), at(x, y, z) @ Matrix.Diagonal((r, r, r * .8, 1)), [slot] * 6)
        if k % 3 == 0:                                                               # ropes of pearls laid in loops, and pendants
            for i in range(4):
                x = -.165 + i * .110
                self.beads([(x - .030, .125, .017), (x - .040, .04, .017), (x - .020, -.045, .017), (x, -.062, .018), (x + .020, -.045, .017), (x + .040, .04, .017), (x + .030, .125, .017)], (.0032, .0040, .0028, .0036)[i], 3, f, 2.02, (4 if i % 2 else 5, 7))
                f.put(Form(*f.mats).turn([(0, .008), (.012, .007), (.016, .003), (.017, 0)], slot=2, n=20, steps=2), at(x, -.088, .014))
                stone(x, -.088, .0085, 4 if i % 2 else 5, .020)
                f.turn([(0, 0), (.0040, .004), (.0046, .008), (.0014, .015), (0, .017)], (x, -.114, .014), 5 if i % 2 else 3, 10, 2)
        elif k % 3 == 1:                                                              # bangles, rings, earrings
            for i in range(5):
                ring(-.165 + i * .083, .075, .032, .0034 + .0008 * (i % 2))
                ring(-.160 + i * .083, .070, .030, .0030, .10)
            for i in range(8):
                x, y = -.185 + i * .053, -.030
                ring(x, y, .0098, .0014)
                stone(x, y - .0115, .0050, 4 + i % 2, .018)
            for i in range(6):
                x = -.170 + i * .068
                f.put(Form(*f.mats).turn([(0, .010), (.006, .009), (.0115, .004), (.012, 0)], slot=2, n=16, steps=2), at(x, -.095, .014))
                self.beads([(x + .013 * math.cos(a), -.095 + .013 * math.sin(a), .017) for a in np.linspace(0, math.tau, 13)], .0024, 3, f)
        else:                                                                          # loose stones in rows, graded pearls on strings
            for j in range(4):
                for i in range(14 - j * 2):
                    stone(-.19 + i * (.028 + j * .004), .11 - j * .042, .0050 + j * .0016, 4 + (j % 2), .0145)
            for j in range(5):
                y = -.050 - j * .019
                self.beads([(-.18, y, .017), (0, y - .003, .017), (.17, y + .002, .017)], .0021 + j * .0006, 3, f)
                f.block((.176, y - .005, .013), (.190, y + .005, .019), 4, .002)
        return f

    def coins(self, metal='silver', n=150, r=.10):                                       # a heap of thick hammered coins
        rng = self.rng
        f = Form(self.m.plain('Rupee', (.82, .81, .77), .36, metal=.55) if metal == 'silver' else self.m.plain('Mohur', (.92, .73, .33), .33, metal=.55))
        coin = Form(*f.mats).turn([(0, .0002), (.0088, .0000), (.0100, .0004), (.0104, .0012), (.0101, .0020), (.0088, .0023), (.0070, .0020), (0, .0021)], n=14, steps=1)
        for i in range(n):
            q = r * math.sqrt((i + .5) / n)
            z = .042 * max(0, 1 - q / r) ** 1.1
            w = i * 2.4
            f.put(coin, at(q * math.cos(w) + rng.gauss(0, .004), q * math.sin(w) + rng.gauss(0, .004), z + .0012 * (i % 3), rng.uniform(0, 6), rng.gauss(0, .13) * (z > .004), rng.gauss(0, .13) * (z > .004)))
        for x, y in ((r + .035, -.01), (r + .038, .022), (r + .062, .004)):                  # and some counted off
            for k in range(rng.randint(7, 12)):
                f.put(coin, at(x + rng.gauss(0, .0006), y + rng.gauss(0, .0006), k * .0023, rng.uniform(0, 6)))
        return f

    def money_bag(self):
        def pleat(a, t): return 1 + .16 * np.cos(a * 9) * smooth(t, .50, .72) + .025 * np.sin(a * 3 + 1) + .02 * np.sin(a * 5 + t * 8)
        f = Form(self.mat('white'), self.mat('crimson')).turn([(0, .002), (.050, 0), (.075, .020), (.082, .052), (.066, .092), (.030, .118), (.018, .128), (.020, .134), (.038, .156), (.046, .172), (.030, .166), (.010, .140)], n=54, steps=5, flute=pleat)
        return f.tube([(.0215 * math.cos(a), .0215 * math.sin(a), .128 + .003 * math.sin(a)) for a in np.linspace(0, math.tau, 21)], .0036, 1, 7, 1).tube([(.020, -.008, .128), (.040, -.030, .110), (.044, -.040, .075)], .0024, 1, 6, 4)

    # ---- sweets, bread, betel, flowers, shoes, perfume

    def sweets(self, k=0):                                                               # on a tray: round, square, coiled, white drops
        rng = self.rng
        f = Form(self.mat('brass'), self.food('Laddu', (.84, .55, .18), .5, grit=.6), self.food('Milk sweet', (.90, .82, .64), .45), self.food('Jalebi', (.88, .45, .08), .18), self.food('Sugar drops', (.94, .91, .85), .5), self.food('Green nuts', (.40, .52, .20), .7))
        f.put(self.form_of('tray', 'brass', .20, .022), None, [0])
        if k == 0:
            ball = Form(*f.mats).turn([(0, 0), (.6, .1), (1, .85), (.75, 1.55), (0, 1.9)], n=14, steps=3, slot=1, flute=lambda a, t: 1 + .05 * np.sin(a * 5 + t * 19) + .04 * np.sin(a * 9 - t * 23))
            self.pile(f, Form(*f.mats).put(ball, Matrix.Diagonal((.0235, .0235, .0235, 1))), .0235, .008, .155)
        elif k == 1:
            for lay in range(4):
                m = 5 - lay
                for i in range(m):
                    for j in range(m):
                        x, y, z = (i - (m - 1) / 2) * .052, (j - (m - 1) / 2) * .052, .008 + lay * .0215
                        g = Form(*f.mats).block((-.0225, -.0225, 0), (.0225, .0225, .021), 2, .003)
                        g.block((-.004, -.002, .020), (.005, .004, .0235), 5, .001)
                        f.put(g, at(x, y, z, rng.gauss(0, .06)))
        elif k == 2:
            for i in range(26):
                a = i * 2.4
                q = .145 * math.sqrt((i % 13 + .5) / 13)
                t = np.linspace(0, math.tau * 2.3, 40)
                f.put(Form(*f.mats).tube(np.stack([(.012 + .0085 * t / math.tau) * np.cos(t), (.012 + .0085 * t / math.tau) * np.sin(t), .005 + .002 * np.sin(t * 2.1)], 1), .0052, 3, 7, 1), at(q * math.cos(a), q * math.sin(a), .008 + (i // 13) * .012 + .02 * max(0, 1 - q / .10) * (i // 13), a, rng.gauss(0, .15), rng.gauss(0, .15)))
        else:
            drop = Form(*f.mats).turn([(0, 0), (.95, .02), (1, .25), (.72, .62), (0, .80)], n=10, steps=2, slot=4)
            for i in range(150):
                q = .165 * math.sqrt((i + .5) / 150)
                f.put(drop, at(q * math.cos(i * 2.4), q * math.sin(i * 2.4), .008 + .055 * (1 - q / .165), rng.uniform(0, 6), rng.gauss(0, .3), rng.gauss(0, .3)) @ Matrix.Diagonal((.0135, .0135, .0135, 1)))
        return f

    def bread(self, n=9, r=.135):                                                          # flat loaves from the clay oven
        m = self.m.crust('Bread')
        f = Form(m)
        for i in range(n):
            ph = self.rng.uniform(0, 9)
            def puff(a, t, ph=ph): return 1 + .03 * np.sin(a * 3 + ph) + .015 * np.sin(a * 7 + ph * 2)
            g = Form(m).turn([(0, .004), (r * .6, .002), (r * .95, .003), (r, .010), (r * .95, .018), (r * .80, .015), (r * .62, .011), (r * .55, .014), (r * .40, .010), (r * .30, .014), (r * .14, .011), (0, .014)], n=36, steps=3, flute=puff)
            f.put(g, at(self.rng.gauss(0, .008), self.rng.gauss(0, .008), i * .0145, self.rng.uniform(0, 6), self.rng.gauss(0, .025), self.rng.gauss(0, .025)))
        return f

    def betel_leaves(self, r=.13, n=70):                                                    # heart-shaped leaves fanned in rings
        f = Form(self.food('Betel leaf', (.20, .36, .13), .32))
        t, w = np.linspace(0, 1, 9), np.linspace(-1, 1, 7)
        half = .046 * np.sin(np.clip(t * .97 + .03, 0, 1) ** .62 * math.pi) ** .8
        leaf = np.stack([w[None] * half[:, None], np.broadcast_to(-t[:, None] * .125 + .014 * np.abs(w[None]) ** 1.5 * (t[:, None] < .25), (9, 7)), .004 + .012 * np.abs(w[None]) + .010 * np.sin(t[:, None] * 3) - .0035 * (np.abs(w[None]) < .1)], -1)
        one = Form(*f.mats).sheet(leaf)
        for i in range(n):
            q = i / n
            f.put(one, at(0, 0, 0, i * 2.39996) @ at(0, -.02 - r * .75 * (1 - q) ** .8, .002 + q * .085, self.rng.gauss(0, .15), .16 + .3 * (1 - q) * -1 + self.rng.gauss(0, .08), self.rng.gauss(0, .12)))
        return f

    def betel_drum(self):                                                                     # tall basket under a maroon and a white cloth
        r, h = .30, .56
        def drop(a, t): return 1 + .035 * np.sin(a * 13 + 1) * smooth(t, .45, .0) + .02 * np.sin(a * 5) * (1 - t)
        f = Form(self.mat('dark wicker'), self.mat('crimson'), self.mat('white'), self.mat('rope')).turn([(0, .004), (r * .78, 0), (r * .84, .02), (r * .94, h * .6), (r * .96, h - .02), (0, h - .02)], n=48, steps=4)
        f.turn([(r * 1.10, h * .34), (r * 1.06, h * .60), (r * 1.01, h * .92), (r * .97, h + .002), (r * .8, h + .006), (0, h + .008)], slot=1, n=96, steps=5, flute=drop)
        f.turn([(r * 1.12, h * .72), (r * 1.06, h * .86), (r * 1.0, h + .004), (r * .92, h + .012), (0, h + .014)], slot=2, n=96, steps=5, flute=lambda a, t: 1 + .04 * np.sin(a * 11 + 2) * smooth(t, .5, .0) + .06 * np.sin(a * 2 + 1) * smooth(t, .4, .0))
        for uv in f.uv[1:]:
            uv *= (1.9, .7)
        return self.joined([(f, None), (self.form_of('betel_leaves', .20, 120), at(0, 0, h + .010)), (self.form_of('bowl', 'tin', .05), at(-.17, -.17, h + .012)), (self.form_of('bowl', 'copper', .045), at(.19, -.15, h + .012))])

    def garland(self, flower='jasmine', n=5):                                                    # strings of flower heads, laid in coils
        rng = self.rng
        f = Form(self.food('Jasmine', (.93, .91, .82), .6) if flower == 'jasmine' else self.food('Champa', (.90, .70, .24), .55) if flower == 'champa' else self.food('Rose', (.80, .28, .36), .6), self.food('Calyx', (.36, .46, .20), .6))
        head = Form(*f.mats).rose_head() if flower == 'rose' else Form(*f.mats).turn([(0, 0), (.30, .10), (.42, .7), (1., 1.25), (.62, 1.22), (0, .8)], n=10, steps=2, flute=lambda a, t: 1 + .32 * np.cos(a * 5) * (t > .45))
        for k in range(n):
            r = .055 + .017 * k
            m = int(math.tau * r / .0105)
            for i in range(m):
                a = i * math.tau / m
                f.put(head, at(r * math.cos(a), r * math.sin(a), .010 + .003 * math.sin(a * 5 + k), a + math.pi / 2 * (1 if i % 2 else -1), rng.gauss(.9, .3), rng.gauss(0, .3)) @ Matrix.Diagonal((.0095, .0095, .0095, 1)))
        return f

    def petals(self, r=.17):                                                                       # a basket of rose petals
        rng = self.rng
        pink = self.food('Rose petals', (.82, .30, .40), .6, **{'Subsurface Weight': .2, 'Subsurface Scale': .004})
        f = Form(*self.form_of('basket', r, .13, 'wicker').mats, pink).put(self.form_of('basket', r, .13, 'wicker'))
        w, t = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, 5))
        one = Form(*f.mats).sheet(np.stack([w * .011 * np.sin(np.clip(t * .9 + .08, 0, 1) * math.pi) ** .6, t * .024 - .012, .005 * (w ** 2) + .006 * (t - .5) ** 2 * 4], -1), 2)
        f.turn([(0, .185), (r * .5, .170), (r * .92, .124)], n=30, steps=3, slot=2)
        for i in range(900):
            q = r * .95 * math.sqrt((i + .5) / 900)
            f.put(one, at(q * math.cos(i * 2.4), q * math.sin(i * 2.4), .128 + .062 * (1 - (q / r) ** 1.6) + rng.uniform(0, .006), rng.uniform(0, 6), rng.gauss(0, .6), rng.gauss(0, .6)))
        return f

    def billets(self):                                                                                # sandalwood, corded
        f, rng = Form(self.mat('sandalwood'), self.mat('rope')), self.rng
        for i, (x, z) in enumerate(((-.055, .024), (0, .024), (.055, .024), (-.028, .070), (.028, .070), (0, .116))):
            f.tube([(x, -.17 + rng.uniform(-.02, .02), z), (x + rng.gauss(0, .004), 0, z + rng.gauss(0, .003)), (x, .17 + rng.uniform(-.02, .02), z)], [.024, .026, .023], 0, 9, 2)
        return f.tube([(-.092, -.05, .015), (-.075, -.05, .085), (0, -.05, .152), (.075, -.05, .085), (.092, -.05, .015)], .005, 1, 6, 5)

    def shelf_unit(self):                                                                              # white shelves of the Mandi glass seller: .60 x .98
        f = Form(self.mat('lime paste'))
        for lo, hi in (((-.30, 0, 0), (-.278, .20, .98)), ((.278, 0, 0), (.30, .20, .98)), ((-.30, .185, 0), (.30, .20, .98)), *(((-.281, .003, z + .001), (.281, .188, z + .019)) for z in (0, .32, .56, .76, .96))):
            f.block(lo, hi, 0, .004)
        return f

    def cloth_chest(self, name='velvet'):                               # box in patterned cloth under the bundles, 1.0 x .42 x .34
        f = Form(self.mat(name), self.mat('gold')).block((-.50, -.21, 0), (.50, .21, .34), 0, .022)
        v = f.v[-1]
        f.uv[-1][:] = np.stack([v[:, 0] + v[:, 1], v[:, 2] + v[:, 1] * (v[:, 2] > .3)], 1)
        for z in (.045, .295):
            f.block((-.503, -.213, z - .008), (.503, .213, z + .008), 1, .006)
        return f

    def pad(self, name='indigo', wide=.9, deep=.5):                      # a cloth laid under small wares
        X, Y = np.meshgrid(np.linspace(-wide / 2, wide / 2, 50), np.linspace(-deep / 2, deep / 2, 30))
        z = .004 + .004 * np.abs(grain(X * 8, Y * 8, 1, 7)) + .012 * np.clip(np.sin(X * 7 + 4 * grain(X * 2, Y * 2, 2, 7)), .88, 1) - .0105
        return Form(self.mat(name)).sheet(np.stack([X + .012 * grain(Y * 6, X, 3), Y + .012 * grain(X * 5, Y, 4), z], -1))

    def vase(self, stuff='celadon', flower='champa'):                     # small bottle with a spray of orange flowers
        f = Form(self.mat(stuff), self.food('Champa', (.90, .70, .24), .55) if flower == 'champa' else self.food('Orange flower', (.88, .42, .12), .55), self.food('Leaf', (.24, .38, .16), .5))
        f.put(self.form_of('flask', stuff, .16), None, [0])
        for i in range(9):
            a, lean = i * 2.4, .010 + .032 * (i % 3) / 2
            top = (lean * 1.5 * math.cos(a), lean * 1.5 * math.sin(a), .235 - .020 * (i % 3) + .008 * math.sin(i))
            f.tube([(0, 0, .14), (lean * .6 * math.cos(a), lean * .6 * math.sin(a), .19), top], .0012, 2, 5, 3)
            f.put(Form(*f.mats).rose_head(), Matrix.Translation(top) @ Euler((.5 * math.sin(a), .5, a)).to_matrix().to_4x4() @ Matrix.Diagonal((.013, .013, .013, 1)), [1, 1, 1])
        return f

    def embroidery_frame(self):                                            # .60 x 1.0, velvet stretched on low trestles
        f = Form(self.mat('pale wood'), self.mat('velvet'), self.mat('white'))
        for x in (-.52, .52):
            f.block((x - .022, -.36, .19), (x + .022, .36, .225), 0, .006)
            for y in (-.30, .30):
                f.block((x - .020, y - .02, 0), (x + .020, y + .02, .195), 0, .005)
        for y in (-.31, .31):
            f.tube([(-.58, y, .235), (.58, y, .235)], .019, 0, 12, 1)
        X, Y = np.meshgrid(np.linspace(-.44, .44, 30), np.linspace(-.305, .305, 16))
        f.sheet(np.stack([X * (1 - .025 * np.cos(Y / .305 * 1.5)), Y, .243 - .008 * np.cos(Y / .305 * 1.5) * np.cos(X / .44 * 1.5)], -1), 1)
        for s in (-1, 1):
            for q in np.linspace(-.27, .27, 13):
                f.tube([(s * .432, q, .240), (s * .50, q + .02, .228)], .0014, 2, 4, 1)
        return f

    def spools(self):                                                       # reels of silk and gold thread in a shallow basket
        names = ('crimson', 'saffron', 'indigo', 'green', 'gold', 'pink', 'white')
        f = Form(self.mat('dark wicker'), self.mat('rope'), self.mat('pale wood'), *[self.mat(n) for n in names]).put(self.form_of('basket', .13, .06, 'dark wicker'))
        for i in range(13):
            q = .092 * math.sqrt((i + .4) / 13)
            g = Form(*f.mats).turn([(0, 0), (.017, 0), (.017, .004), (.0085, .006), (.0085, .044), (.017, .046), (.017, .050), (0, .050)], n=14, steps=1, slot=2).turn([(.009, .007), (.0145, .010), (.0155, .025), (.0145, .040), (.009, .043)], n=16, steps=2, slot=3 + i % 7)
            f.put(g, at(q * math.cos(i * 2.4), q * math.sin(i * 2.4), .030, i, .25 * math.sin(i * 3), .25 * math.cos(i * 5)))
        return f

    def staff(self, metal='silver'):                                          # mace-bearer's or watchman's staff, 1.62 m
        f = Form(self.mat('teak'), self.mat(metal)).tube([(0, 0, 0), (0, 0, 1.52)], [.015, .013], 0, 12, 1)
        return f.turn([(.016, 1.46), (.020, 1.48), (.015, 1.50), (.030, 1.53), (.036, 1.565), (.026, 1.60), (.008, 1.615), (.010, 1.625), (0, 1.635)], slot=1, n=24, steps=3).turn([(.016, 0), (.018, .002), (.017, .07), (.0145, .075)], slot=1, n=16, steps=1)

    def covered_tray(self):                                                    # carried on the head: tray, pots, a cloth against flies
        def drop(a, t): return 1 + .05 * np.sin(a * 9 + 1) * smooth(t, .5, .0) + .05 * np.sin(a * 3) * smooth(t, .7, .2)
        f = Form(self.mat('copper'), self.mat('white'), self.mat('cream')).put(self.form_of('tray', 'copper', .27, .030), None, [0])
        f.turn([(.292, -.075), (.280, -.02), (.272, .036), (.22, .075), (.16, .145), (.10, .170), (0, .176)], slot=1, n=80, steps=5, flute=drop)
        f.uv[-1][:] = f.v[-1][:, :2]
        return f.turn([(.055, -.028), (.095, -.022), (.105, -.010), (.095, .002), (.060, .004)], slot=2, n=30, steps=3)       # ring pad on the head

    def water_skin(self):                                                       # a goat's skin full of water, slung on the hip along Y
        c = Clay((-.22, -.46, -.20), (.22, .46, .22), .0085)
        c.ball((0, .02, 0), (.135, .27, .125)).limb([(0, -.20, .02, .075), (0, -.36, .07, .030), (0, -.42, .085, .022)], .05)
        for x, y in ((-.09, .20), (.09, .20), (-.09, -.12), (.09, -.12)):
            c.limb([(x, y, -.06, .035), (x * 1.5, y * 1.25, -.135, .016), (x * 1.6, y * 1.35, -.165, .013)], .035)
        c.push(lambda x, y, z: .006 * grain(x * 9, y * 9, z * 9, 2) + .003 * grain(x * 30, y * 30, z * 30, 3))
        v, faces = c.mesh(.06)
        f = Form(self.mat('leather'), self.mat('rope'))
        f.v, f.uv, f.f, f.slot, f.n = [v], [v[:, :2]], [list(q) for q in faces], [0] * len(faces), len(v)
        band = [(.21, -.13, 1.00), (.13, -.135, 1.12), (.02, -.142, 1.26), (-.075, -.108, 1.39), (-.112, -.030, 1.462), (-.108, .050, 1.462), (-.06, .118, 1.38), (.05, .140, 1.24), (.15, .170, 1.08), (.21, .30, .98)]
        return f.tube([(x - .22, y - .15, z - .90) for x, y, z in band], .0105, 1, 8, 4)

    def pigeon(self):
        c = Clay((-.075, -.17, 0), (.075, .20, .24), .0042)
        c.ball((0, 0, .095), (.050, .088, .054), turn=(.35, 0, 0)).ball((0, -.070, .150), (.027, .030, .045), .035).ball((0, -.088, .190), (.021, .025, .021), .012)
        c.limb([(0, .06, .075, .032), (0, .165, .045, .015)], .03)
        for s in (-1, 1):
            c.ball((s * .038, .025, .092), (.018, .088, .036), .008, turn=(.30, 0, s * -.08))
        c.push(lambda x, y, z: .0012 * grain(x * 90, y * 60, z * 90, 4))
        v, faces = c.mesh(.08)
        f = Form(self.food('Pigeon', (.40, .42, .47), .6), self.food('Pigeon neck', (.20, .34, .33), .35), self.food('Coral', (.70, .28, .22), .5), self.mat('charcoal'))
        mid = np.array([v[list(q)].mean(0) for q in faces])
        f.v, f.uv, f.f, f.n = [v], [v[:, :2]], [list(q) for q in faces], len(v)
        f.slot = np.where((mid[:, 1] < -.055) & (mid[:, 2] < .175), 1, np.where((mid[:, 1] > .145) | (np.abs(mid[:, 1] - .075) < .009) & (mid[:, 2] > .07), 3, 0)).tolist()
        f.tube([(0, -.108, .190), (0, -.130, .184)], [.006, .0015], 3, 7, 1)
        for s in (-1, 1):
            f.tube([(s * .018, .005, .055), (s * .020, .000, .004)], .0032, 2, 6, 1)
            for d in (-.5, 0, .5, math.pi):
                f.tube([(s * .020, 0, .004), (s * .020 + .024 * math.sin(d), -.024 * math.cos(d), .003)], [.003, .0015], 2, 5, 1)
            f.put(Form(*f.mats).turn([(0, -1), (1, 0), (0, 1)], n=8, steps=2), at(s * .0185, -.094, .195) @ Matrix.Diagonal((.0035, .0035, .0035, 1)), [3] * 4)
        return f

    def lime_cup(self):                                                       # slaked lime for the leaves, with its little stick
        f = Form(self.mat('brass'), self.mat('lime paste'), self.mat('teak')).put(self.form_of('bowl', 'brass', .042), None, [0])
        f.turn([(.034, .026), (.022, .030), (.008, .027), (0, .031)], slot=1, n=20, steps=2)
        return f.tube([(-.010, 0, .026), (.046, .012, .050)], [.0032, .0022], 2, 7, 1)

    def touch_kit(self):                                                      # black stone with streaks of gold, a ball of wax, two test needles
        f = Form(self.mat('touchstone'), self.mat('gold'), self.food('Wax', (.38, .22, .10), .4)).block((-.045, -.022, 0), (.045, .022, .018), 0, .005)
        for i in range(5):
            f.block((-.032 + i * .013, -.012, .0178), (-.028 + i * .013, .011 - .004 * (i % 2), .0184), 1, .0002)
        f.turn([(0, 0), (.012, .002), (.019, .014), (.013, .028), (0, .032)], at=(.085, .010, 0), slot=2, n=18, steps=3)
        return f.tube([(-.085, -.03, .003), (-.062, .035, .003)], .002, 1, 6, 1).tube([(-.098, -.02, .003), (-.080, .038, .003)], .002, 1, 6, 1)

    def work_block(self):                                                     # shoemaker's block, hammer, awl, knife, a half-made sole
        f = Form(self.mat('teak'), self.mat('iron'), self.mat('leather'), self.mat('pale wood')).turn([(0, 0), (.150, 0), (.156, .010), (.150, .085), (.143, .095), (0, .097)], n=36, steps=2)
        f.tube([(-.10, -.02, .108), (.06, -.05, .108)], [.010, .008], 3, 10, 2).block((.052, -.088, .098), (.080, -.012, .122), 1, .004)
        f.tube([(-.06, .06, .106), (.0, .075, .106)], [.010, .007], 3, 10, 2).tube([(.0, .075, .106), (.06, .088, .103)], [.0025, .0006], 1, 6, 1)
        return f.block((-.03, .005, .0975), (.085, .045, .1015), 2, .0018)

    def leather_roll(self):
        return bolt(.55, .055, self.rng, thick=.0035, tail=.10, mats=[self.mat('red leather'), self.mat('leather')])

    def ghee_pot(self):                                                       # round clay jar with a cloth tied over its mouth
        def frill(a, t): return 1 + .10 * np.sin(a * 11) * smooth(t, .45, .0) + .02 * np.sin(a * 5 + 1)
        f = Form(self.mat('clay'), self.mat('cream'), self.mat('rope')).turn([(0, .004), (.045, 0), (.085, .025), (.112, .085), (.100, .145), (.066, .178), (.058, .190), (.070, .206), (.074, .210)], n=40, steps=4)
        f.turn([(.088, .172), (.080, .182), (.068, .190), (.078, .206), (.066, .217), (.03, .220), (0, .218)], slot=1, n=66, steps=4, flute=frill)
        a = np.linspace(0, math.tau, 25)
        return f.tube([(.070 * math.cos(q), .070 * math.sin(q), .191) for q in a], .0035, 2, 6, 1)

    def tied_sack(self, k=0):
        def pleat(a, t): return 1 + .15 * np.cos(a * 8 + k) * smooth(t, .60, .80) + .05 * np.sin(a * 3 + k) + .03 * np.sin(a * 5 + t * 7)
        f = Form(self.mat(('jute', 'cream')[k % 2]), self.mat('rope')).turn([(0, .004), (.17, 0), (.225, .05), (.24, .20), (.20, .38), (.105, .49), (.052, .53), (.056, .55), (.105, .60), (.115, .64), (.05, .61), (.0, .58)], n=60, steps=5, flute=pleat)
        return f.tube([(.060 * math.cos(a), .060 * math.sin(a), .535) for a in np.linspace(0, math.tau, 21)], .008, 1, 7, 1)


def ivory_inlay(rng, size=512):
    """Dark wood set with ivory: staggered plants inside a scrolling border."""
    p = Paint(size, int(size * 1.3), 1., (.13, .075, .05), False)
    ink = ((.86, .79, .64), (.80, .70, .52), (.84, .77, .62), (.84, .77, .62), (.35, .12, .08), (.05, .03, .02))
    for j in range(4):
        for i in range(3 - j % 2):
            p.plant((.26 + i * .24 + (j % 2) * .12, .20 + j * .235), .19, ink, rng, 1 if i % 2 else -1, 3)
    for d in (.035, .135):
        for a, b in (((d, d), (1 - d, d)), ((1 - d, d), (1 - d, 1.3 - d)), ((1 - d, 1.3 - d), (d, 1.3 - d)), ((d, 1.3 - d), (d, d))):
            p.line([a, b], .0042, ink[0], 1)
    for a, b, n in (((.085, .085), (.915, .085), 9), ((.915, .085), (.915, 1.215), 12), ((.915, 1.215), (.085, 1.215), 9), ((.085, 1.215), (.085, .085), 12)):
        a, b = Vector(a), Vector(b)
        side = Vector((-(b - a).y, (b - a).x)).normalized()
        pts = [tuple(a.lerp(b, k / n) + side * (.020 if k % 2 else -.020)) for k in range(n + 1)]
        p.scroll(pts, ink, rng, .036, .045, .0032, range(0, n + 1, 2), .026, 5)
    return p


def lacquer(rng, size=384):
    """Painted and varnished box: flowers on red and gold."""
    p = Paint(size, size, 1., (.45, .06, .05), False)
    ink = ((.90, .72, .40), (.95, .88, .72), (.22, .38, .24), (.75, .55, .25), (.14, .22, .42), (.16, .02, .02))
    for d in (.03, .055, .15):
        for a, b in (((d, d), (1 - d, d)), ((1 - d, d), (1 - d, 1 - d)), ((1 - d, 1 - d), (d, 1 - d)), ((d, 1 - d), (d, d))):
            p.line([a, b], .005, ink[0], 1)
    for i in range(3):
        for j in range(2):
            p.plant((.27 + i * .23, .19 + j * .33), .29, ink, rng, 1 if (i + j) % 2 else -1, 3)
    for k in range(12):
        for x, y in ((.10 + k * .073, .10), (.10 + k * .073, .90), (.10, .10 + k * .073), (.90, .10 + k * .073)):
            p.rosette((x, y), .026, 6, ink[1] if k % 2 else ink[0], None, ink[4], None, k)
    return p

# ---------------------------------------------------------------- who is there

SKINS = {'fair': (.70, .54, .43), 'wheat': (.60, .445, .345), 'brown': (.49, .345, .26), 'dark': (.38, .265, .20)}
HAIRS = {'black': (.085, .07, .06), 'grey': (.42, .39, .36), 'white': (.80, .77, .72)}
KNEES = (((-.262, -.050, .330), (-.262, -.262, .200)), ((.262, -.050, .330), (.262, -.262, .200)))
SIDES = (((-.232, .010, 1.135), (-.215, -.120, .905)), ((.232, .010, 1.135), (.215, -.10, .905)))


def sack_on_head():
    c = Clay((-.28, -.60, 1.68), (.28, .62, 2.16), .0078)                       # sags over the head at both ends, its corners stand out as ears
    c.limb([(0, -.35, 1.850, .078), (0, -.20, 1.915, .128), (0, .02, 1.930, .160), (0, .24, 1.912, .132), (0, .39, 1.845, .082)], .05)
    for s in (-1, 1):
        for end in (-1, 1):
            c.limb([(s * .055, .02 + end * .37, 1.842, .052), (s * .105, .02 + end * .435, 1.822, .024), (s * .128, .02 + end * .475, 1.826, .015)], .05)
    def pleats(x, y, z):
        far = smooth(np.abs(y - .02), .10, .36)
        return .010 * grain(x * 7, y * 7, z * 7, 5) + .0085 * far * np.sin(np.arctan2(x, z - 1.86) * 9 + 3 * grain(x * 5, y * 5, z * 5, 6)) + .0030 * grain(x * 22, y * 9, z * 22, 8)
    return c.push(pleats, .03).mesh(.06)


def shield_on_shoulder():
    c = Clay((-.40, .02, .92), (.40, .34, 1.62), .0085)
    c.ball((.02, .155, 1.26), (.255, .055, .255))
    for x, z in ((-.045, 1.215), (.085, 1.215), (-.045, 1.305), (.085, 1.305)):
        c.ball((x, .208, z), (.022, .018, .022), .003)
    return c.mesh(.06)


PALM, FIST = (-.122, -.410, .456), (-.186, -.400, .655)                  # the raised hands of 'offer' and 'weigh'

# name: (sitting or standing, arms right and left, more)
POSES = {
    'rest': ('sit', KNEES, dict(head=(.18, 0, .12), seed=1)),
    'offer': ('sit', (((-.262, -.130, .400), (-.150, -.355, .430)), KNEES[1]), dict(head=(.16, 0, -.18), beard=None, build=.7, seed=2, side=-1, hands=((.15, .2), (.35, .4)), wrists=((0, 2.6, 0), (0, 0, 0)))),
    'weigh': ('sit', (((-.275, -.110, .480), (-.200, -.350, .640)), ((.255, -.110, .360), (.120, -.330, .300))), dict(head=(.10, 0, -.10), beard=None, seed=3, hands=((.95, .5), (.4, .4)))),
    'helper': ('sit', (((-.250, -.100, .370), (-.120, -.320, .330)), ((.250, -.100, .370), (.110, -.330, .300))), dict(head=(.20, 0, .22), beard='boy', seed=8, hands=((.4, .4), (.4, .4)))),
    'write': ('sit', (((-.250, -.100, .350), (-.100, -.335, .235)), ((.250, -.100, .350), (.115, -.320, .220))), dict(head=(.55, 0, -.06), beard='short', seed=4, lean=-.05, hands=((.8, .8), (.25, .3)))),
    'talk': ('sit', (((-.262, -.090, .400), (-.215, -.330, .470)), ((.250, -.110, .370), (.080, -.290, .300))), dict(head=(.05, .05, .35), beard='full', build=.3, seed=5, side=-1, hands=((.12, .2), (.4, .4)), wrists=((0, 1.4, 0), (0, 0, 0)))),
    'buyer': ('sit', (KNEES[0], ((.262, -.130, .420), (.175, -.350, .460))), dict(head=(.22, 0, -.22), beard='short', seed=6, hands=((.35, .4), (.2, .3)))),
    'stroll': ('stand', (SIDES[0], ((.245, -.040, 1.14), (.175, -.215, 1.00))), dict(head=(.02, 0, .10), seed=1, stride=.17, hands=((.45, .4), (.5, .4)))),
    'ask': ('stand', (((-.245, -.120, 1.16), (-.150, -.345, 1.17)), SIDES[1]), dict(head=(.20, 0, .06), beard='short', seed=2, side=-1, hands=((.2, .2), (.4, .4)))),
    'listen': ('stand', (((-.238, -.045, 1.150), (-.050, -.205, 1.140)), ((.238, -.045, 1.150), (.060, -.200, 1.075))), dict(head=(.12, 0, -.20), beard='long', build=.5, seed=3, hands=((.35, .3), (.35, .3)))),
    'bearer': ('stand', (((-.330, -.020, 1.500), (-.235, -.045, 1.735)), SIDES[1]), dict(head=(-.02, 0, 0), beard=None, seed=4, stride=.14, hem=.52, bare=True, hands=((.25, .2), (.45, .4)))),
    'guard': ('stand', (((-.262, -.110, 1.170), (-.265, -.325, 1.230)), ((.236, -.030, 1.145), (.140, -.175, 1.040))), dict(head=(.0, 0, -.12), beard='full', turban='high', build=.3, seed=5, hands=((1.15, .9), (.6, .4)), extra=shield_on_shoulder)),
    'porter': ('stand', (((-.350, -.040, 1.510), (-.262, -.070, 1.775)), ((.350, -.020, 1.510), (.262, -.010, 1.775))), dict(head=(.03, 0, 0), beard='short', seed=6, stride=.15, hem=.62, bare=True, hands=((.22, .2), (.22, .2)), extra=sack_on_head)),
    'noble': ('stand', (((-.255, -.030, 1.150), (-.130, -.225, 1.075)), ((.240, -.015, 1.145), (.205, -.165, .960))), dict(head=(-.04, 0, .08), beard='full', turban='high', build=1., seed=7, stride=.13, hem=.24, faces=52000, hands=((.5, .4), (.35, .3))))}


class People:
    """Figures are sculpted once per pose. Everyone gets skin, hair and clothes of their own on top of that."""
    def __init__(self, goods, rng): self.goods, self.rng, self.made = goods, rng, {}

    def look(self, coat, sash, turban, skin, hair, shoes, legs, extra=None):
        m, g = self.goods.m, self.goods
        return [m.skin(f'Skin, {skin}', SKINS[skin]), m.plain(f'Hair, {hair}', HAIRS[hair], .55), m.plain('Eyes', (.74, .70, .64), .15), *(g.mat(n) for n in (coat, sash, turban, shoes, legs)), m.plain('Iris', (.13, .075, .045), .10), g.mat(extra or 'sacking')]

    def body(self, pose):
        if pose not in self.made:
            kind, arms, more = POSES[pose]
            more = {'faces': 34000, **more}
            if 'extra' in more:
                more['extra'] = [(more['extra'](), EXTRA)]
            self.made[pose] = (seated if kind == 'sit' else standing)(f'Person, {pose}', self.look('white', 'crimson', 'white', 'wheat', 'black', 'red leather', 'cream'), arms, **more)
        return self.made[pose]

    def outfit(self, pose, **fixed):
        """Two thirds in white, the rest in one strong colour or small flowers; most turbans white."""
        r = self.rng
        look = dict(coat=r.choices(('white', 'cream', 'sprigs', 'saffron', 'crimson', 'green', 'pink', 'red dots', 'lilac', 'indigo'), (13, 3, 2, 1, 1, 1, 1, 1, 1, 1))[0], sash=r.choice(('crimson', 'saffron', 'green', 'indigo', 'sash', 'pink', 'red dots', 'stripes')),
                    turban=r.choices(('white', 'cream', 'crimson', 'saffron', 'stripes', 'green', 'red dots', 'gold dots'), (12, 3, 2, 2, 1, 1, 1, 1))[0], skin=r.choices(('fair', 'wheat', 'brown', 'dark'), (2, 5, 5, 2))[0], hair=r.choices(('black', 'grey', 'white'), (6, 2, 1))[0],
                    shoes=r.choice(('red leather', 'leather', 'buff')), legs=r.choices(('white', 'cream', 'buff', 'stripes', 'crimson'), (5, 4, 2, 1, 1))[0])
        return self.look(**{**look, **({'extra': 'black hide'} if pose == 'guard' else {}), **fixed})


# ---------------------------------------------------------------- a shop

class Shop:
    """Places things in one bay. x runs along the street, y away from its middle, z up from the floor of the shop. Things face the street."""
    def __init__(self, work, x, side, number):
        self.work, self.x, self.side, self.number = work, x, side, number
        self.g, self.rng, self.floor, self.rug = work.goods, random.Random(SEED * 7 + number), [], None

    def world(self, m): return Matrix.Translation((self.x, 0, 0)) @ Matrix.Diagonal((1, self.side, 1, 1)) @ m @ Matrix.Diagonal((self.side, 1, 1, 1))

    def put(self, kind, *args, x=0., y=4., z=0., turn=0., tilt=0., roll=0., size=1., base=FLOOR, part='Goods'):
        ob = self.work.add(self.g(kind, *args), self.world(at(x, y, z + base, turn, tilt, roll, size)), part)
        return ob if kind in ('Rug', 'Spread', 'Pad', 'Reed mat', 'Mattress', 'Carpet flat') else self.note(ob)

    def note(self, ob):
        """Remember the floor that a thing takes up."""
        q = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box]) * (1, self.side, 1) - (self.x, 0, FLOOR)
        if -.1 < q[:, 2].min() < .3:
            self.floor.append((q.min(0), q.max(0)))
        return ob

    def free(self, x, y, wide, deep):
        """Is there room for something so many metres to each side of x, y?"""
        return all(abs(x - (a[0] + b[0]) / 2) > wide + (b[0] - a[0]) / 2 or abs(y - (a[1] + b[1]) / 2) > deep + (b[1] - a[1]) / 2 for a, b in self.floor)

    def who(self, pose, x, y, turn=0., base=None, size=None, **fixed):
        size = size or self.rng.uniform(.95, 1.04)
        if not PEOPLE:
            return None
        ob = self.work.add(self.work.people.body(pose), self.world(at(x, y, (FLOOR + .014 if POSES[pose][0] == 'sit' else float(street_height(self.x + x, self.side * y))) if base is None else base, turn, size=size)), 'People')
        for slot, m in zip(ob.material_slots, self.work.people.outfit(pose, **fixed)):
            slot.link = 'OBJECT'
            slot.material = m
        return self.note(ob)

    def give(self, ob, palm, kind, *args, **more):
        """Put a thing into the hand of a figure. palm: the place in the figure's own space. Without people only scales are left, lying on the rug."""
        if ob is None:
            return self.put(kind, *args, True, x=self.rug[0] + .05, y=self.rug[1] - .12, z=.012, turn=.3) if kind == 'Balance' else None
        p = ob.matrix_world @ Vector(palm)
        return self.put(kind, *args, x=p.x - self.x, y=p.y * self.side, z=p.z - FLOOR, **more)

    def niches(self, items, fill=.85):
        """One or more small things in each niche. items: (kind, args..., half its width, its height)."""
        for x, z, half, high in self.work.niches:
            if self.rng.random() > fill:
                continue
            fit = [q for q in items if q[-1] < high * .92 and q[-2] < half]
            kind, *args, wide, _high = self.rng.choice(fit)
            n = max(1, min(4, int(half * 2 / (wide * 2.25))))
            across, deep, _h = self.box(kind, *args)                 # the niche is .21 deep: long things lie along the wall
            for i in range(n):
                self.put(kind, *args, x=x + (i - (n - 1) / 2) * wide * 2.2, y=BACK + .105 + self.rng.uniform(-.01, .01) * (wide < .1), z=z, turn=self.rng.uniform(-.5, .5) * (1 if wide < .1 else .08) + (math.pi / 2 if deep > across * 1.1 else 0), size=min(1, .19 / min(across, deep)), base=0)

    def row(self, items, x0, x1, y, z=0., wave=.02, turn=.5):
        for i, it in enumerate(items):
            self.put(*it, x=x0 + (x1 - x0) * (i + .5) / len(items) + self.rng.uniform(-wave, wave), y=y + self.rng.uniform(-wave, wave), z=z, turn=self.rng.uniform(-turn, turn))

    def seat(self, x=0., y=5.05, rich=False):
        """A striped rug, or in the two richest trades a white mattress with a bolster, over reed matting in most shops."""
        if self.number % 4:
            self.put('Reed mat', x=.22, y=5.78, turn=self.rng.uniform(-.012, .012))
        if rich:
            self.put('Mattress', x=x, y=y + .12)
            self.put('Bolster', self.rng.choice(('velvet', 'brocade')), x=x + .06, y=y + .50, z=.10)
        else:
            self.put('Rug', x=x, y=y, turn=self.rng.uniform(-.04, .04))
        self.rug = x, y
        return .100 if rich else 0.

    def slippers(self):
        """The keeper's shoes, taken off on the first clear spot beside the rug."""
        x, y = self.rug
        s = self.rng.choice((-1, 1))
        for dy in (-.30, -.10, -.50, .15, .40, .70, 1.0, 1.4):
            for q in (s * 1.08, -s * 1.08, s * 1.26, -s * 1.26, s * 1.5, -s * 1.5):
                if LEFT + .16 < x + q < RIGHT - .16 and self.free(x + q, y + dy, .13, .19):
                    return self.put('Slippers', self.rng.randrange(3), x=x + q, y=y + dy, turn=self.rng.uniform(2.9, 3.4))

    def store(self, n, *tops):
        """What is not on show: chests and corded bales against the walls, stock of the trade stacked on them. Keeps clear of what stands there."""
        r = self.rng
        spots = [(1.74, 7.12, 0.), (.98, 7.16, 0.), (1.80, 5.85, -math.pi / 2), (-1.12, 7.14, 0.), (-1.42, 5.32, math.pi / 2), (1.80, 6.50, -math.pi / 2)]
        for x, y, a in spots:
            if n and self.free(x, y, *((.25, .39) if a else (.39, .25))):
                n -= 1
                z = 0.
                for layer in range(r.choice((1, 2, 2))):
                    kind = r.choice((('Chest', ), ('Bale', r.randrange(3)))) if layer == 0 else r.choice((('Chest', .60, .38, .30), ('Chest', .66, .36, .24)))
                    self.put(*kind, x=x, y=y, z=z, turn=a + r.uniform(-.06, .06))
                    z += self.box(*kind)[2] - .004
                for layer in range(r.choice((1, 2, 3))):
                    top = r.choice(tops) if tops else ('Stack', r.randrange(7))
                    wide, _deep, high = self.box(*top)
                    m = max(1, min(4, int(.66 / wide)))
                    for i in range(m):
                        o = (i - (m - 1) / 2) * .66 / m
                        self.put(*top, x=x + o * math.cos(a), y=y + o * math.sin(a), z=z, turn=a + r.uniform(-.07, .07))
                    z += high
                    if top[0] not in ('Stack', 'Chest', 'Casket', 'Book', 'Tray', 'Carpet folded', 'Small pile') or z > 1.15:
                        break                                        # nothing can stand on that

    def box(self, kind, *args):
        """Width, depth and height of a thing."""
        me = self.g(kind, *args)
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', v)
        v = v.reshape(-1, 3)
        return (*np.ptp(v[:, :2], 0).tolist(), float(v[:, 2].max()))

    def comfort(self, x, y):
        """Something to drink, spit in or smoke."""
        r = self.rng
        kind = r.choice(('Surahi', 'Spittoon', 'Huqqa', 'Pan box'))
        self.put(kind, x=x, y=y, turn=r.uniform(-.3, .3))
        if kind != 'Spittoon':
            self.put('Spittoon', r.choice(('bronze', 'silver', 'brass')), x=x + .20, y=y - .12)

    # ---- the trades. Which bay held which is not recorded anywhere, see the notes at the top

    def cloth(self):
        r, k = self.rng, self.number
        self.seat(-.05, 5.15)
        self.put('Cloth chest', ('velvet', 'brocade')[k % 2], x=.86, y=3.90)
        self.put('Bundles', k % 2, x=.86, y=3.90, z=.34)
        self.put('Spread', ('sprigs', 'chintz', 'red dots', 'stripes')[k % 4], .80, 1.0, k % 5, x=-.28, y=3.60, turn=r.uniform(-.12, .12))
        for i, (x, y) in enumerate(((1.42, 4.75), (1.46, 5.20), (.96, 4.98), (-1.32, 4.72))):
            self.put('Stack', (k * 2 + i) % 7, 6 if i % 2 else 5, x=x, y=y, turn=(math.pi / 2 if i == 3 else 0) + r.uniform(-.06, .06))
        self.put('Bolt', ('chintz', 'white', 'indigo')[k % 3], .50, x=-1.05, y=4.30, turn=.35)
        self.niches([('Small pile', n, .135, .20) for n in (0, 1, 3, 4, 6)] + [('Length', n, .22, .05) for n in ('sprigs', 'white', 'indigo')] + [('Jar', 'celadon', .20, .075, .22)], .88)
        self.who(('offer', 'talk')[k % 2], -.10, 5.02, .10)
        if k % 3 == 0:
            self.who('rest', 1.05, 5.75, .5)
        self.store(5)
        return -.30

    def brocade(self):
        k = self.number
        z = self.seat(.05, 5.34, True)
        self.put('Gift tray', 0, x=-.72, y=3.92, turn=.2)
        self.put('Gift tray', 1, x=.02, y=3.78, turn=-.1)
        self.put('Spread', 'brocade', .72, .95, 3, x=.62, y=3.66, turn=-.12)
        self.put('Cloth chest', 'velvet', x=1.44, y=4.84, turn=-math.pi / 2)
        self.put('Bundles', 2, x=1.44, y=4.84, z=.34, turn=-math.pi / 2)
        for i, (x, y) in enumerate(((-1.25, 4.55), (-1.26, 5.02))):
            self.put('Stack', (2, 5)[i], x=x, y=y, turn=math.pi / 2)
        self.put('Chest', .72, .42, .40, 1.75, x=1.52, y=6.95)
        self.put('Stack', 2, 4, x=1.52, y=6.95, z=.20)
        self.put('Casket', k % 2, x=.66, y=5.10, z=z)
        self.niches([('Length', n, .22, .05) for n in ('gold sprigs', 'silk stripes', 'velvet')] + [('Vase', .06, .26), ('Casket', 0, .14, .19), ('Small pile', 2, .135, .20), ('Small pile', 5, .135, .20)], .95)
        self.who('talk', .05, 5.28, -.05, base=FLOOR + z, coat='white', sash='sash', turban='gold dots')
        self.who('buyer', -.64, 4.46, 2.6, coat='gold sprigs', sash='silk stripes', turban='white')
        self.store(4, ('Stack', 2), ('Stack', 5), ('Small pile', 2))
        return .30

    def brass(self):
        r = self.rng
        self.seat(-.05, 5.15)
        big = [('Pot', 'copper', .17), ('Basin', 'tin'), ('Gourd', 'brass'), ('Ewer', 'chased brass'), ('Pot', 'brass', .14), ('Gourd', 'chased brass'), ('Basin', 'brass'), ('Pot', 'tin', .15), ('Ewer', 'brass')]
        r.shuffle(big)
        self.row(big[:8], -1.27, 1.27, 3.84, turn=1.5)
        self.row([('Lota', 'brass'), ('Lidded', 'chased brass'), ('Lota', 'chased brass'), ('Bowl', 'copper'), ('Lota', 'copper'), ], .30, 1.27, 4.14, turn=2)
        self.row([('Bowl', 'brass'), ('Lidded', 'copper'), ('Bowl', 'copper'), ('Spittoon', 'brass'), ('Lota', 'chased brass')], -1.28, -.42, 4.16, turn=2)
        self.row([('Pot', 'brass', .13), ('Gourd', 'brass'), ('Pot', 'copper', .13)], 1.05, 1.72, 4.44, turn=2)
        for i, y in enumerate((4.62, 5.12, 5.62)):                      # trays stood against the side wall
            self.put('Tray', ('brass', 'copper', 'brass')[i], .24, .028, x=RIGHT - .045, y=y, z=.245, roll=-math.pi / 2 + .12)
        self.put('Lamp stand', x=1.70, y=4.85)
        self.put('Lamp stand', x=1.45, y=6.55)
        for i in range(3):                                               # nested cooking pots
            self.put('Pot', 'copper', (.21, .17, .13)[i], x=1.22, y=6.90, z=(0, .210, .375)[i], turn=i)
            self.put('Pot', ('copper', 'brass', 'tin')[i], (.19, .16, .12)[i], x=.98 + .02 * i, y=6.42, z=(0, .190, .340)[i])
        self.niches([('Gourd', 'brass', .086, .32), ('Gourd', 'chased brass', .086, .32), ('Ewer', 'brass', .12, .31), ('Lota', 'brass', .078, .13), ('Lidded', 'brass', .078, .12), ('Flask', 'brass', .30, .092, .30), ('Sprinkler', 'silver', .04, .32)], .99)
        self.put('Balance', .56, .12, True, x=.66, y=4.78, turn=.25)
        self.put('Weights', x=.42, y=4.36, turn=.1)
        self.give(self.who('offer', -.10, 5.02, .05, coat='white', sash='crimson', turban='white'), PALM, 'Lota', 'chased brass')
        self.store(3, ('Pot', 'copper', .15), ('Tray', 'copper', .27, .030), ('Gourd', 'brass'), ('Basin', 'tin'))
        return -.55

    def silver(self):                                                    # black inlaid ware of the Deccan and a few silver pieces
        self.seat(0, 5.15)
        self.put('Pad', 'crimson', 1.2, .56, x=.40, y=3.92)
        for i, it in enumerate((('Pan box',), ('Ewer', 'bidri'), ('Spittoon', 'bidri'), ('Bowl', 'silver'), ('Sprinkler',), ('Lidded', 'chased silver'), ('Bowl', 'bidri'), ('Sprinkler', 'gold'), ('Lidded', 'bidri'), ('Spittoon', 'silver'))):
            self.put(*it, x=-.10 + (i % 5) * .25, y=3.80 + .24 * (i // 5) + .04 * (i % 2), z=.012, turn=i)
        self.put('Huqqa', x=-.78, y=4.05, turn=math.pi - 1.2)
        self.put('Huqqa', x=1.42, y=4.78, turn=1.9)
        self.put('Basin', 'bidri', x=1.42, y=5.40)
        self.put('Ewer', 'bidri', x=1.42, y=5.40, z=.075)
        self.put('Shelf unit', x=1.55, y=7.20)
        for i, it in enumerate((('Pan box',), ('Bowl', 'bidri'), ('Lidded', 'bidri'), ('Spittoon', 'bidri'), ('Pan box',), ('Spittoon', 'silver'), ('Ewer', 'silver'), ('Sprinkler',), ('Ewer', 'bidri'))):
            self.put(*it, x=1.37 + .18 * (i % 3), y=7.29, z=(.341, .581, .981)[i // 3], turn=.3 * i)
        self.niches([('Lidded', 'bidri', .078, .12), ('Spittoon', 'bidri', .055, .08), ('Sprinkler', 'silver', .04, .32), ('Ewer', 'bidri', .12, .31)], .8)
        self.who('rest', .0, 5.05, .05, coat='cream', turban='white')
        self.store(3, ('Lidded', 'bidri'), ('Ewer', 'silver'), ('Casket', 0))
        return .35

    def jeweller(self):
        r, k = self.rng, self.number
        z = self.seat(.14, 5.22, True)
        for i, x in enumerate((-.62, -.06, .50)):
            self.put('Jewel tray', (k + i) % 3, x=x, y=3.86 + .05 * (i % 2), turn=r.uniform(-.08, .08))
        self.put('Balance', .22, .040, True, x=.92, y=4.25, turn=-.2)
        self.put('Casket', 1, x=1.28, y=4.55, turn=-.4)
        self.put('Money bag', x=1.20, y=4.95, turn=1)
        self.put('Jewel tray', (k + 2) % 3, x=.78, y=4.92, z=z, turn=-.3)
        self.niches([('Casket', 0, .14, .19), ('Casket', 1, .14, .19), ('Sprinkler', 'gold', .04, .32), ('Vase', .06, .26), ('Lidded', 'chased silver', .078, .12)], .78)
        self.who('rest', .10, 5.17, -.05, base=FLOOR + z, coat='white', sash='sash', turban=('gold dots', 'white', 'stripes')[k % 3])
        self.who('buyer', -1.14, 4.50, 2.2, coat=('sprigs', 'saffron', 'white')[k % 3])
        if k % 2:
            self.who('helper', 1.22, 5.60, .8, size=.84, hair='black')
        self.comfort(-1.15, 5.35)
        self.store(3, ('Casket', 0), ('Casket', 1), ('Lidded', 'chased silver'))
        return .10

    def sarraf(self):
        k = self.number
        self.seat(0, 5.10)
        self.put('Pad', ('white', 'green')[k % 2], 1.15, .62, x=.10, y=4.18)
        self.put('Coins', 'silver', 320, .125, x=-.12, y=4.20, z=.010)
        self.put('Coins', 'silver', 160, .09, x=-.40, y=4.02, z=.010, turn=2)
        self.put('Coins', 'gold', 110, .07, x=.30, y=4.05, z=.010, turn=1)
        self.put('Weights', x=.40, y=4.28, z=.008, turn=.2)
        self.put('Touch kit', x=.05, y=3.96, z=.010, turn=.4)
        for i, (x, y) in enumerate(((.96, 4.82), (1.17, 4.95), (.97, 5.08), (1.24, 4.68), (1.04, 4.95))):
            self.put('Money bag', x=x, y=y, z=.15 if i == 4 else 0, turn=i * 1.3, size=(1, .92, 1.08, .85, .9)[i])
        self.put('Ledger', x=-.72, y=4.62, turn=.5)
        self.put('Pen box', x=-1.02, y=4.42, turn=1.1)
        self.put('Chest', .60, .38, .36, x=1.45, y=5.60, turn=-1.2)
        self.niches([('Money bag', .09, .18), ('Lidded', 'brass', .078, .12)], .72)
        self.give(self.who('weigh', .06, 5.04, 0, coat='white', turban='white', hair='white'), FIST, 'Balance', .36, .065)
        self.who('write', -.84, 5.24, .30, coat='cream')
        self.store(3, ('Money bag', ), ('Book', .24, .33, .044, 1))
        return -.10

    def fruit(self):                                                      # one season only: dried stock, and late grapes, pears, apples, melons
        r = self.rng
        self.seat(0, 5.30)
        front = [('Full basket', 'almonds'), ('Fruit basket', 'pomegranate'), ('Grapes', 'white'), ('Fruit basket', 'pear'), ('Grapes', 'black'), ('Fruit basket', 'apple')]
        back = [('Full basket', 'walnuts'), ('Fruit basket', 'orange'), ('Full basket', 'apricots'), ('Full basket', 'raisins'), ('Full basket', 'pistachios')]
        r.shuffle(front)
        self.row(front, -1.27, 1.27, 3.80, turn=3)
        for i, it in enumerate(back):
            x = -.92 + i * .47 + (.10 if i > 2 else 0)
            self.put('Basket', .165, .15, 'dark wicker', x=x, y=4.24, z=.155, tilt=math.pi)            # upturned baskets lift the second row
            self.put(*it, x=x, y=4.23, z=.158, turn=i)
        for i in range(5):
            self.put('Fruit', 'melon', x=1.52 + .17 * (i % 2), y=4.65 + i * .185, turn=i * 2, roll=.2)
        for i in range(4):
            self.put('Grapes', ('black', 'white')[i % 2], x=-1.28 + .05 * (i % 2), y=4.62 + i * .23, turn=1.4 + r.uniform(-.2, .2))
        self.put('Weights', x=.34, y=4.66)
        self.niches([('Jar', 'celadon', .24, .085, .26), ('Bowl', 'porcelain', .09, .09, .08), ('Jar', 'porcelain', .24, .085, .26)], .8)
        self.put('Tied sack', 0, x=1.55, y=6.90)
        self.put('Tied sack', 1, x=1.05, y=6.98, turn=1)
        self.put('Basket', .24, .26, 'wicker', x=1.62, y=6.25)
        self.give(self.who('weigh', -.06, 5.12, .1), FIST, 'Balance', .44, .10)
        self.store(2, ('Full basket', 'walnuts'), ('Basket', .20, .20), ('Full basket', 'raisins'))
        return .25

    def sweets(self):
        self.seat(0, 5.20)
        self.put('Pad', 'black cloth', 2.35, .42, x=0, y=3.80)
        for i in range(6):
            self.put('Sweets', (1, 0, 2, 1, 3, 0)[i], x=-1.02 + i * .41, y=3.80 + .02 * (i % 2), z=.010, turn=i * .4, size=.96)
        for i in range(4):
            self.put('Sweets', (3, 1, 0, 2)[i], x=-.62 + i * .44, y=4.28, turn=i)
        for i, (x, y) in enumerate(((1.30, 4.55), (1.62, 4.85), (1.30, 5.08))):
            self.put('Pot', ('brass', 'copper', 'tin')[i], (.15, .18, .13)[i], x=x, y=y)
        self.put('Pot', 'copper', .24, x=1.45, y=6.70)
        self.put('Tray', 'copper', .30, .03, x=-1.20, y=4.80)
        self.put('Bowl', 'copper', .11, x=-1.20, y=4.80, z=.01)
        self.niches([('Lota', 'brass', .078, .13), ('Jar', 'celadon', .16, .06, .18), ('Bowl', 'brass', .076, .07)], .82)
        self.put('Tied sack', 1, x=1.70, y=6.10)
        self.who('offer', .0, 4.98, -.05, coat='white', sash='crimson')
        self.store(3, ('Tray', 'copper', .27, .03), ('Basket', ), ('Bowl', 'copper', .11))
        return .05

    def bread(self):
        r = self.rng
        self.seat(.1, 5.25)
        self.put('Pad', 'white', 1.9, .55, x=-.15, y=3.86)
        for i in range(9):
            self.put('Bread', (9, 5, 12, 3, 7)[i % 5], x=-.98 + (i % 5) * .33 + (i // 5) * .16, y=3.76 + (i // 5) * .30, z=.010, turn=r.uniform(0, 6))
        self.put('Bread', 7, .16, x=1.12, y=3.88)
        self.put('Basket', .24, .14, 'wicker', x=1.38, y=4.58)
        self.put('Bread', 12, x=1.38, y=4.58, z=.05)
        for i, (x, y) in enumerate(((1.30, 5.00), (1.68, 5.20), (1.36, 5.48))):
            self.put('Pot', 'tin' if i else 'copper', (.18, .16, .15)[i], x=x, y=y)
            self.put('Tray', 'tin', (.16, .145, .135)[i], .02, x=x, y=y, z=(.238, .212, .198)[i])
        self.put('Ghee pot', x=.86, y=4.50)
        self.put('Ghee pot', x=1.02, y=4.66, turn=2, size=.8)
        self.put('Tied sack', 0, x=1.50, y=6.90)
        self.put('Full sack', 'wheat', x=1.00, y=6.95)
        self.niches([('Bowl', 'clay', .085, .09, .08), ('Lota', 'tin', .078, .13)], .8)
        self.who('rest', .02, 5.08, 0, coat='cream', turban='white')
        self.store(2, ('Basket', .22, .16), ('Tray', 'tin', .27, .03))
        return -.40

    def paan(self):
        self.seat(0, 5.10)
        self.put('Betel drum', x=.62, y=3.05, base=.075)
        self.put('Pad', 'crimson', .9, .5, x=-.42, y=3.90)
        self.put('Betel leaves', x=-.60, y=3.88, z=.012)
        self.put('Betel leaves', .10, 50, x=-.22, y=3.92, z=.012, turn=1)
        for i, it in enumerate((('Pan box',), ('Lime cup',), ('Bowl', 'copper', .055), ('Pan box',))):
            self.put(*it, x=.22 + .17 * i, y=3.80 + .06 * (i % 2), turn=i)
        self.put('Full basket', 'areca', .13, .10, x=.42, y=4.20)
        self.put('Basket', .24, .30, 'dark wicker', x=1.11, y=4.30)
        self.put('Betel leaves', .20, 120, x=1.11, y=4.30, z=.27)
        self.put('Spittoon', 'brass', x=-.98, y=4.35)
        self.niches([('Vase', 'celadon', 'orange', .07, .26), ('Vase', 'celadon', 'champa', .07, .26), ('Lota', 'brass', .078, .13)], .92)
        self.who('offer', -.05, 4.95, .1, coat='stripes', sash='green', turban='white')
        self.store(3, ('Basket', ), ('Vase', 'celadon', 'orange'), ('Lota', 'brass'))
        return -.15

    def glass(self):
        self.seat(-.05, 5.15)
        self.put('Shelf unit', x=1.58, y=7.18)
        self.put('Shelf unit', x=1.94, y=5.70, turn=-math.pi / 2)
        jars = [('Jar', 'porcelain', .15), ('Jar', 'celadon', .15), ('Jar', 'turquoise', .15)]
        small = [('Flask', q, .17) for q in ('green glass', 'amber glass', 'blue glass', 'clear glass')]
        for (x, y, a), kk in (((1.58, 7.28, 0), 0), ((2.04, 5.70, 1), 1)):
            for lev, (z, items, n) in enumerate(((.021, [('Flask', 'black glaze', .27), ('Flask', 'smoke glass', .27)], 3), (.341, [('Flask', 'smoke glass', .21), ('Flask', 'black glaze', .21)], 4), (.581, small, 4), (.781, jars, 5), (.981, [('Bowl', 'porcelain', .05), ('Bowl', 'celadon', .05)], 4))):
                for i in range(n):
                    o = (i - (n - 1) / 2) * .50 / n
                    self.put(*items[(i + kk + lev) % len(items)], x=x + (0 if a else o), y=y + (o if a else 0), z=z, turn=i * 1.7)
        self.row([('Flask', 'black glaze', .32), ('Flask', 'smoke glass', .32), ('Jar', 'porcelain', .30), ('Flask', 'green glass', .30), ('Flask', 'black glaze', .32), ('Jar', 'celadon', .26), ('Flask', 'amber glass', .30), ('Jar', 'turquoise', .24)], -1.26, 1.26, 3.82, turn=3)
        self.row([('Bowl', 'porcelain', .09), ('Flask', 'amber glass', .22), ('Bowl', 'porcelain', .07), ('Flask', 'clear glass', .24), ('Phial', 'blue glass', .13), ('Phial', 'amber glass', .14), ('Jar', 'porcelain', .18), ('Bowl', 'celadon', .08), ('Flask', 'blue glass', .22), ('Phial', 'clear glass', .13)], -1.20, 1.28, 4.10, turn=3)
        self.row([('Flask', 'smoke glass', .30), ('Jar', 'celadon', .24), ('Flask', 'green glass', .26), ('Jar', 'porcelain', .26)], .72, 1.62, 4.40, turn=3)
        self.niches([('Dish', 'porcelain', .15, .16, .31), ('Jar', 'porcelain', .24, .085, .26), ('Vase', 'celadon', 'orange', .07, .26), ('Flask', 'blue glass', .24, .075, .25), ('Jar', 'turquoise', .20, .072, .22)], .94)
        self.give(self.who('offer', -.12, 5.02, .12, coat='crimson', turban='white', sash='saffron'), PALM, 'Phial', 'green glass', .13)
        self.store(3, ('Jar', 'porcelain', .26), ('Basket', .20, .24), ('Flask', 'green glass', .28), ('Jar', 'celadon', .26))
        return .45

    def arms(self):
        k = self.number
        self.seat(-.05, 5.15)
        self.put('Arms board', k % 2, x=1.55, y=7.30, tilt=-.06)
        self.put('Pad', 'crimson', 2.1, .50, x=0, y=3.88)
        for i in range(4):
            self.put('Sword', i == 1, ('red leather', 'green', 'velvet', 'black hide')[i], x=-.40 + .06 * i, y=3.70 + i * .115, z=.024, tilt=math.pi / 2, turn=.03 * (i - 1))
        for i in range(4):
            self.put('Katar', bool(i % 2), x=.52 + i * .17, y=3.98, z=.022, tilt=math.pi / 2, turn=math.pi)
        for i in range(3):
            self.put('Dagger', ('jade', 'ivory', 'gold')[i], ('green', 'crimson', 'velvet')[i], x=.66 + i * .19, y=4.34, z=.014, tilt=math.pi / 2, turn=2.6 + i * .2)
        for y, a in ((4.75, 1), (5.35, 0), (5.95, 2)):                      # leaning on the side walls
            self.put('Shield', a, x=RIGHT - .048, y=y, turn=-math.pi / 2 + .1, tilt=.0)
        self.put('Bow', x=LEFT + .082, y=4.62, z=.645, tilt=-.10, turn=math.pi / 2)
        self.put('Bow', x=LEFT + .082, y=4.95, z=.645, tilt=-.10, turn=math.pi / 2)
        self.niches([('Lota', 'brass', .078, .13), ('Lidded', 'brass', .078, .12)], .7)
        self.who('rest', -.08, 5.05, .08, coat='white', turban='white')
        self.who('helper', .72, 5.35, .35, size=.84, coat='crimson', turban='white', hair='black')
        self.store(3, ('Casket', 0), ('Leather roll', ), ('Casket', 1))
        return .20

    def perfume(self):
        self.seat(0, 5.15)
        self.put('Pad', 'gold sprigs', 1.5, .50, x=0, y=3.88)
        for i in range(15):
            self.put('Phial', ('clear glass', 'amber glass', 'green glass', 'blue glass')[i % 4], (.11, .09, .13)[i % 3], ('gold', 'silver')[i % 2], x=-.60 + (i % 5) * .13, y=3.74 + (i // 5) * .12, z=.012, turn=i)
        for i in range(4):
            self.put('Sprinkler', ('silver', 'gold')[i % 2], x=.18 + i * .13, y=3.90, z=.012)
        self.put('Billets', x=-1.08, y=4.18, turn=.3)
        self.put('Petals', x=1.05, y=3.86)
        self.put('Petals', .14, x=1.27, y=4.32, size=.8)
        self.put('Garland', 'jasmine', x=.82, y=4.22)
        self.put('Garland', 'champa', x=.52, y=4.26, turn=1)
        self.put('Lamp stand', x=-1.22, y=4.75)
        self.put('Casket', 0, x=.98, y=4.72, turn=-.3)
        for i, h in enumerate((.32, .28, .32)):
            self.put('Flask', ('green glass', 'clear glass', 'amber glass')[i], h, x=1.45 + .06 * (i % 2), y=4.72 + i * .24)
        self.niches([('Sprinkler', 'silver', .04, .32), ('Flask', 'green glass', .30, .092, .30), ('Flask', 'amber glass', .24, .075, .25), ('Jar', 'porcelain', .24, .085, .26), ('Phial', 'clear glass', .14, .036, .15)], .96)
        self.who('talk', .0, 5.05, -.1, coat='sprigs', turban='saffron')
        self.store(4, ('Flask', 'amber glass', .28), ('Jar', 'porcelain', .26), ('Casket', 0), ('Flask', 'clear glass', .28))
        return .10

    def books(self):
        r = self.rng
        self.seat(0, 5.15)
        self.put('Reading stand', x=-.30, y=4.10, turn=math.pi)
        self.put('Reading stand', x=.98, y=3.92, turn=math.pi - .2, size=.8)
        for x, y, n in ((.22, 3.86, 4), (.55, 3.98, 3), (-.86, 3.90, 5), (1.38, 4.70, 6)):
            z = 0
            for i in range(n):
                k = r.randrange(3)
                self.put('Book', (.20, .17, .24)[k], (.29, .25, .33)[k], (.036, .028, .044)[k], i % 2, x=x + r.uniform(-.01, .01), y=y, z=z, turn=r.gauss(0, .10))
                z += (.036, .028, .044)[k] + .0005
        self.put('Pen box', x=-.62, y=4.52, turn=.4)
        self.put('Ledger', x=.36, y=4.56, turn=-.2, size=.8)
        self.niches([('Book pile', 0, .115, .24), ('Book pile', 1, .115, .24), ('Casket', 0, .14, .19), ('Pen box', .16, .06), ('Vase', .06, .26)], .88)
        self.who('write', .0, 5.00, 0, coat='white', turban='white', hair='white')
        self.store(4, ('Book', .24, .33, .044, 0), ('Book', .20, .29, .036, 1), ('Casket', 0))
        return -.35

    def shoes(self):
        r = self.rng
        self.seat(0, 5.20)
        self.put('Pad', 'cream', 2.2, .75, x=0, y=3.98)
        for i in range(18):
            self.put('Slippers', (i * 2 + i // 6) % 3, x=-.95 + (i % 6) * .38 + r.uniform(-.01, .01), y=3.74 + (i // 6) * .27, z=.010, turn=r.gauss(0, .05), size=.86)
        self.put('Work block', x=.10, y=4.57)
        self.put('Spools', x=.62, y=4.72)
        self.put('Leather roll', x=1.35, y=4.70, turn=.8)
        self.put('Leather roll', x=1.50, y=5.05, turn=.5)
        self.niches([('Slippers', 0, .15, .07), ('Slippers', 1, .15, .07)], .92)
        self.who('write', .10, 5.20, 0, coat='red dots', turban='crimson')
        self.store(4, ('Leather roll', ), ('Slippers', 1), ('Slippers', 0))
        return .55

    def embroidery(self):
        self.put('Rug', x=0, y=4.90)
        self.put('Embroidery frame', x=.05, y=4.35)
        self.put('Spools', x=.92, y=3.92)
        self.put('Spools', x=-.95, y=3.98, turn=2)
        self.put('Stack', 2, 4, x=1.40, y=4.60)
        self.put('Spread', 'velvet', .62, .75, 2, x=-1.02, y=4.40, turn=.3)
        self.niches([('Small pile', 2, .135, .20), ('Small pile', 5, .135, .20), ('Casket', 0, .14, .19)], .8)
        self.who('write', -.30, 5.02, 0, coat='white')
        self.who('helper', .50, 5.05, .05, size=.84, coat='pink', turban='white', hair='black')
        self.put('Slippers', 0, x=1.05, y=5.05, turn=3)
        self.store(4, ('Stack', 2, 4), ('Stack', 5), ('Small pile', 2))
        return .70

    def carpets(self):
        for i in range(6):                                                # rolled stock against the side wall
            lay = 0 if i < 3 else 1 if i < 5 else 2
            self.put('Carpet roll', i % 3, x=RIGHT - .14 - .215 * (i - (0, 3, 5)[lay]) - .108 * lay, y=5.50 + .05 * (i % 2), z=lay * .186, turn=math.pi / 2)
        self.put('Carpet flat', 0, x=.02, y=4.98, turn=.03)
        for i in range(4):
            self.put('Carpet folded', (2, 1, 0, 2)[i], x=-1.085, y=4.02, z=i * .060, turn=.02 * i + math.pi / 2)
        self.put('Carpet folded', 1, x=.96, y=3.98, turn=.1)
        self.niches([('Lota', 'brass', .078, .13), ('Jar', 'celadon', .20, .075, .22)], .7)
        self.who('talk', .05, 5.25, .05, coat='white')
        self.comfort(.72, 5.05)
        self.store(3, ('Carpet folded', 0), ('Carpet folded', 1), ('Carpet folded', 2))
        return -.20

    def cabinets(self):                                                     # inlaid and lacquered boxes from Gujarat and Sindh
        self.seat(0, 5.20)
        self.put('Cabinet', x=.98, y=4.62, turn=-.5)
        for i, (x, y) in enumerate(((-.72, 3.85), (-.30, 3.90), (.12, 3.84), (.52, 3.92))):
            self.put('Casket', i % 2, x=x, y=y, turn=.15 * (i - 1.5))
        self.put('Casket', 0, x=1.02, y=4.60, z=.575, turn=-.4)
        self.put('Pen box', x=-.52, y=4.28, turn=.2)
        self.put('Pen box', x=.22, y=4.30, turn=-.2)
        self.put('Lidded', 'ivory', x=.86, y=3.80, size=.8)
        self.put('Casket', 1, x=1.62, y=5.75, turn=-1.4, size=1.5)
        self.niches([('Casket', 0, .14, .19), ('Casket', 1, .14, .19), ('Lidded', 'ivory', .078, .12), ('Pen box', .16, .06)], .88)
        self.who('rest', -.12, 5.05, .1)
        self.store(4, ('Casket', 0), ('Casket', 1), ('Casket', 0))
        return .05

    def grain(self):
        self.seat(0, 5.25)
        kinds = ('rice', 'chickpeas', 'mung', 'wheat', 'red lentils', 'black gram', 'coriander')
        for i, n in enumerate(kinds):
            a = math.pi * (i + .5) / 7
            self.put('Full basket', n, x=-1.18 * math.cos(a), y=4.62 - .80 * math.sin(a) ** .8, turn=i)
        self.put('Weights', x=.0, y=4.30, turn=.2, size=1.3)
        for i, (x, y) in enumerate(((1.60, 4.95), (1.62, 5.45), (1.48, 6.95), (.92, 7.02))):
            self.put(*(('Full sack', ('wheat', 'rice')[i % 2]) if i < 2 else ('Tied sack', i % 2)), x=x, y=y, turn=i)
        self.put('Ghee pot', x=-1.30, y=5.05)
        self.put('Ghee pot', x=-1.12, y=5.32, turn=1.5, size=1.25)
        self.niches([('Lota', 'copper', .078, .13), ('Bowl', 'clay', .085, .09, .08)], .72)
        self.give(self.who('weigh', .0, 5.10, 0, coat='white', turban='white', sash='crimson'), FIST, 'Balance', .46, .11)
        self.store(2, ('Tied sack', 1), ('Basket', .20, .20))
        return -.10

    def storeroom(self):                                                      # nothing on show: stock kept for a palace buyer, a clerk with his book
        self.put('Rug', x=-.1, y=4.85)
        for i, (x, y, z, a) in enumerate(((1.45, 6.95, 0, 0), (.70, 7.05, 0, .05), (1.55, 6.25, 0, 1.6), (1.44, 6.95, .435, .1), (1.62, 5.52, 0, 1.5), (1.55, 6.10, .435, 1.5))):
            self.put('Bale', i % 3, x=x, y=y, z=z, turn=a)
        self.put('Chest', x=1.40, y=4.70, turn=-1.3)
        self.put('Chest', .60, .38, .36, x=-1.02, y=4.15, turn=.3)
        self.put('Tied sack', 1, x=.66, y=4.02)
        self.put('Tied sack', 0, x=1.15, y=3.95, turn=1.2, size=.9)
        self.put('Ledger', x=-.12, y=4.52, turn=0)
        self.put('Pen box', x=.22, y=4.52, turn=.5)
        self.who('write', -.12, 5.02, 0)
        return -.60


NORTH = 'carpets brass cloth jeweller glass sweets brocade arms fruit cloth perfume books cloth sarraf shoes storeroom'.split()
SOUTH = 'bread cloth paan brass fruit jeweller sarraf embroidery brocade silver cloth glass grain jeweller arms cabinets'.split()


def street_life(work):
    """People and birds on the road. Everyone keeps out of the middle of the view along the axis."""
    def who(pose, x, y, turn, *held, size=1., **fixed):
        shop = Shop(work, 0, 1, round(x * 10))
        shop.who(pose, x, y, turn, size=size, **fixed)
        for kind, args, m in held if PEOPLE else ():
            work.add(work.goods(kind, *args), shop.world(at(x, y, float(street_height(x, y)), turn, size=size) @ m), 'Goods')
    staff, tray = ('Staff', ('silver',), at(-.262, -.405, 0, tilt=.03)), ('Covered tray', (), at(0, .012, 1.782))
    sword, katar = ('Sword', (False, 'black hide'), at(.225, .05, .985, math.pi / 2, 0, .42)), ('Katar', (True,), at(.035, -.186, 1.075, roll=-.55))
    # a nobleman with his people: staff ahead, spittoon, papers and shield behind
    who('noble', 26.6, -1.25, 1.62, katar, coat='gold sprigs', sash='silk stripes', turban='gold dots', legs='pink', shoes='red leather', hair='grey')
    who('guard', 31.5, -1.75, 1.55, staff, sword, coat='saffron', sash='crimson', turban='crimson')
    who('stroll', 25.1, -1.75, 1.50, ('Spittoon', ('silver',), at(.175, -.30, .962)), coat='white', sash='green')
    who('guard', 24.6, -.75, 1.66, sword, coat='crimson', sash='gold dots', turban='white')
    who('listen', 23.2, -1.45, 1.6, coat='white', sash='sash', hair='white')
    who('porter', 17.3, 1.35, -1.45, coat='cream', turban='white', skin='dark', legs='white')
    who('bearer', 14.6, 1.95, 1.45, ('Full basket', ('walnuts',), at(0, .012, 1.760)), coat='buff', turban='crimson', skin='brown')
    who('bearer', 34.6, 1.30, 1.50, tray, coat='white', turban='cream', skin='brown')
    who('stroll', 37.4, -1.6, -1.45, ('Water skin', (), at(.22, .15, .90)), coat='buff', sash='crimson', turban='indigo', skin='dark')
    who('stroll', 39.2, 1.5, 1.7, coat='sprigs')
    who('listen', 32.2, .95, -1.2, coat='white')
    who('ask', 31.2, 1.05, 1.9, coat='lilac')
    who('guard', 45.2, 3.35, -.6, staff, coat='white', sash='crimson', turban='white')
    who('guard', 51.5, -3.3, 2.3, staff, coat='white', sash='crimson', turban='white')
    who('bearer', 49.6, 1.9, -1.3, tray, coat='cream', turban='white', skin='dark')
    who('listen', 47.6, -2.3, .5, coat='saffron')
    who('ask', 48.4, -3.0, -2.6, coat='white')
    who('stroll', 57.5, -1.35, 1.5, coat='white', turban='green')
    who('porter', 62.8, 1.5, -1.5, coat='cream', skin='brown')
    who('stroll', 66.1, 1.2, 1.55, coat='pink')
    who('noble', 71.4, 1.55, -1.5, coat='green', sash='sash', turban='gold sprigs')
    who('stroll', 72.9, 2.05, -1.55, coat='white')
    who('guard', 73.4, 1.15, -1.5, coat='saffron')
    who('listen', 78.7, -1.4, 1.2, coat='cream')
    who('stroll', 82.6, 1.4, -1.6, coat='white')
    who('guard', 85.9, -2.6, 1.6, staff, coat='white', sash='crimson', turban='white')
    rng = random.Random(SEED + 9)
    for x, y, z in [(q, w, float(street_height(q, w)) + .002) for q, w in [(47.1 + rng.uniform(-1.3, 1.3), 1.0 + rng.uniform(-1.4, .8)) for _ in range(9)]] + [(q, s * 3.70, 4.60) for q, s in ((22.6, 1), (22.95, 1), (30.4, -1), (40.3, 1), (40.6, 1), (56.8, -1), (69.0, 1))]:
        work.add(work.goods('Pigeon'), at(x, y, z, rng.uniform(0, 6.3)), 'Goods')

# ---------------------------------------------------------------- putting it into the fort

def geometry_group(name, build):
    """A Geometry Nodes group with geometry in and geometry out."""
    t = bpy.data.node_groups.new(PREFIX + name, 'GeometryNodeTree')
    t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = Graph(t)
    g.node('NodeGroupOutput', {0: build(g, g.node('NodeGroupInput').outputs[0])})
    g.tidy()
    return t


def pieces(me):
    """Connected pieces of a mesh as (faces, lowest corner, highest corner, material name). Points that coincide count as joined."""
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    root = np.unique(np.round(co, 4), axis=0, return_inverse=True)[1].reshape(-1).tolist()
    up = list(range(max(root) + 1))
    def find(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    for p in me.polygons:
        a = find(root[p.vertices[0]])
        for i in p.vertices[1:]:
            up[find(root[i])] = a
    found = {}
    for p in me.polygons:
        found.setdefault(find(root[p.vertices[0]]), []).append(p.index)
    for faces in found.values():
        v = co[sorted({i for f in faces for i in me.polygons[f].vertices})]
        m = me.materials[me.polygons[faces[0]].material_index]
        yield faces, v.min(0), v.max(0), m.name.split('.')[0].removeprefix('MAT_') if m else ''


def old_bay_keeps(lo, hi, stuff):
    """What stays of an old bay: piers, rear wall, floor of the upper storey, ladder, lamp chain and roof."""
    y0, y1 = sorted((abs(lo[1]), abs(hi[1])))
    tall = hi[2] - lo[2]
    return (stuff == 'Dholpur' or stuff == 'Gilding' or stuff == 'Lime' and (y0 > 7.8 or 4.5 < lo[2] < 4.6 and tall < .3 and y1 - y0 > 1)
            or stuff == 'Teak' and lo[0] > -1.7 and hi[0] < -.84 and y0 > 5.8 and y1 < 6.95 and (tall > 3 or tall < .12))


def old_fittings_keeps(lo, hi, stuff): return stuff in ('Gilt copper', 'Gilding') and lo[2] > 1.9 and abs(lo[1]) < 3        # the lanterns over the street


def place(ob):
    """World matrix, also of objects that are switched off in the viewport, where Blender does not keep matrix_world up to date."""
    if ob.visible_get():
        return ob.matrix_world
    return place(ob.parent) @ ob.matrix_parent_inverse @ ob.matrix_basis if ob.parent else ob.matrix_basis


class Work:
    def __init__(self, scene):
        self.scene, self.report, self.rng = scene, [], random.Random(SEED)
        self.root, self.store = (bpy.data.collections.new(PREFIX + n) for n in ('Covered bazaar', 'Masters'))
        for c in (self.root, self.store):
            scene.collection.children.link(c)
        self.store.hide_render = self.store.hide_viewport = True
        self.parts, self.mats = {}, Mats(SEED)
        self.goods = Goods(self.mats)
        self.people = People(self.goods, self.rng)

    def part(self, name):
        """A collection under the bazaar's own."""
        if name not in self.parts:
            c = self.parts[name] = bpy.data.collections.new(PREFIX + name)
            self.root.children.link(c)
        return self.parts[name]

    def add(self, data, at=Matrix.Identity(4), part='Building', name=None):
        ob = bpy.data.objects.new(PREFIX + (name or data.name.removeprefix(PREFIX)), data)
        ob.matrix_world = at
        self.part(part).objects.link(ob)
        return ob

    def users(self, name):
        """Objects called name, name.001 and so on, that this scene draws from a mesh of its own file."""
        return [o for o in self.scene.objects if o.type == 'MESH' and o.library is None and o.name.split('.')[0] == name]

    def show(self, objects, tree, name='Detail'):
        """Give each object one more modifier. It is the only thing this script changes on them."""
        for ob in objects:
            ob.modifiers.new(PREFIX + name, 'NODES').node_group = tree

    def thin_out(self, name, keeps, fix=None):
        """Show an object without the pieces that make way. Its own mesh stays as it is."""
        by_mesh = {}
        for ob in self.users(name):
            by_mesh.setdefault(ob.data, []).append(ob)
        if not by_mesh:
            self.report.append(f'no {name} found')
        for me, same in by_mesh.items():
            new = me.copy()
            new.name = PREFIX + 'Kept of ' + name.removeprefix('SM_')
            out = [f for faces, lo, hi, stuff in pieces(me) if not keeps(lo, hi, stuff) for f in faces]
            bm = bmesh.new()
            bm.from_mesh(new)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in out], context='FACES')
            if fix:
                fix(bm)
            bm.to_mesh(new)
            bm.free()
            master = bpy.data.objects.new(new.name, new)
            self.store.objects.link(master)
            dressed = bpy.data.objects.get('QM1 master | ' + me.name)
            # phase 1 stone, if it is there: on its master, or on the bay itself if phase 1 was run after this script; phase 1 takes it off again itself
            for md in [m for m in (dressed or same[0]).modifiers if m.name in ('QM1 Prepare', 'QM1 Bevel', 'QM1 Weighted Normal')]:
                twin = master.modifiers.new(md.name, md.type)
                for p in md.bl_rna.properties:
                    if not p.is_readonly and p.identifier not in ('name', 'type'):
                        setattr(twin, p.identifier, getattr(md, p.identifier))
            self.show(same, geometry_group('Kept of ' + name.removeprefix('SM_'), lambda g, _old, m=master: g.node('GeometryNodeObjectInfo', {'Object': m, 'As Instance': True}, transform_space='ORIGINAL').outputs['Geometry']))
            self.report.append(f'{len(same)} x {name.removeprefix("SM_")} cleared of {len(out)} faces')

    def repaint(self, name, new, stuff, lo, hi):
        """Show some materials of an object as another one, inside a box in world space."""
        tree = None
        for ob in self.users(name):
            def build(g, old):
                p = g.node('SeparateXYZ', {0: g.node('GeometryNodeInputPosition').outputs[0]}).outputs
                inside = None
                back = place(ob).inverted()
                a, b = back @ Vector(lo), back @ Vector(hi)
                for i in range(3):
                    q = g.math('MULTIPLY', g.math('GREATER_THAN', p[i], min(a[i], b[i])), g.math('LESS_THAN', p[i], max(a[i], b[i])))
                    inside = q if inside is None else inside * q
                for m in ob.data.materials:
                    if m and m.name.split('.')[0].removeprefix('MAT_') in stuff:
                        pick = g.node('GeometryNodeMaterialSelection', {'Material': m}).outputs[0]
                        old = g.node('GeometryNodeSetMaterial', {'Geometry': old, 'Selection': g.math('MULTIPLY', inside, pick), 'Material': new}).outputs[0]
                return old
            tree = geometry_group('Limewash ' + name.removeprefix('SM_'), build)
            self.show([ob], tree, 'Limewash')
        if not tree:
            self.report.append(f'no {name} found')

    # ------------------------------------------------------------ the building

    def building(self):
        m = self.mats
        lime = m.lime('Lime wash')
        def fix(bm):                                               # old piers step back behind the new front
            for v in bm.verts:
                if abs(abs(v.co.y) - 4.) < .06 and v.co.z < 9:
                    v.co.y = math.copysign(4.12, v.co.y)
        self.thin_out('SM_Bazaar bay', old_bay_keeps, fix)
        self.thin_out('SM_Chandeliers and display', old_fittings_keeps)
        ochre, maroon = m.plain('Ochre line', OCHRE, .7), m.plain('Maroon line', MAROON, .7)
        wood = m.wood('Door wood', (.30, .19, .115), along=2)
        slots = [lime, ochre, m.painted('Shop front painting', lambda: draw_panel(self.rng)), None, m.painted('Rib painting', draw_rib), m.painted('Dado painting', lambda: draw_dado(self.rng), 1, 1),
                 wood, m.plain('Dark store', (.05, .042, .035), .95), m.painted('Upper cell painting', lambda: draw_cell(self.rng), 1, 1), None]
        nets = [m.painted(f'Vault painting {k}', lambda k=k: draw_net(self.rng, k)) for k in (0, 1)]
        front, (inside, self.niches) = make_front(slots), make_inside(slots)
        slots[LINE] = maroon
        upper = [make_upper([*slots[:NET], n, *slots[NET + 1:]]) for n in nets]
        leaf = make_leaf([wood, m.metal('Old iron', (.23, .20, .18), .45)])
        for k, (x, side) in enumerate(self.bays):
            turn = Matrix.Translation((x, 0, 0)) @ Matrix.Diagonal((1, side, 1, 1))
            for me in (front, upper[(k // 2) % 2], inside):
                self.add(me, turn)
            for s, a in ((-1, self.rng.choice((0, .10, .35, 1.3))), (1, self.rng.choice((0, .06, 1.0, 1.75)))):          # the leaves open into the store behind
                self.add(leaf, turn @ Matrix.Translation((DOOR + s * DOOR_W, BACK + .055, FLOOR)) @ Matrix.Diagonal((-s, 1, 1, 1)) @ Matrix.Rotation(a, 4, 'Z'))
        slots[FRESCO] = m.painted('Court painting', lambda: draw_fresco(self.rng))
        portal = make_portal(slots)
        for x, a in ((44.66, -math.pi / 2), (51.965, math.pi / 2)):
            self.add(portal, Matrix.Translation((x, 0, .03)) @ Matrix.Rotation(-a, 4, 'Z'))
        self.add(make_ground([m.earth('Trodden earth')]))
        self.add(make_litter(self.rng, [m.plain('Straw', (.70, .57, .34), .8), m.plain('Dry leaf', (.33, .33, .15), .7), m.plain('Marigold', (.86, .42, .08), .6), m.plain('Rose', (.66, .16, .20), .6), m.plain('Crumb', (.66, .58, .47), .9)]))
        corner = make_corner([lime])
        for x in (47.035, 49.585):
            for y, a in ((6.60, 0), (-6.60, math.pi)):
                self.add(corner, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'))
        self.repaint('SM_Chowk | open octagonal lantern', lime, ('Dholpur', 'Agra', 'Ochre'), (42.4, -9.2, .06), (54.6, 9.2, 14.))
        self.repaint('SM_Covered market | roof drainage and lightwell', lime, ('Dholpur', 'Agra', 'Ochre'), (43.5, -7.6, 8.1), (53.3, 7.6, 12.7))
        self.repaint('SM_Market | east gable', lime, ('Dholpur', 'Agra', 'Ochre', 'Rose quartzite'), (80, -7.9, .02), (87.85, 7.9, 12.3))
        self.report.append(f'{len(self.bays)} shop fronts, vault, court and street')


    # ------------------------------------------------------------ what goes on in it

    def shops(self):
        """Goods and people of all 32 shops, a customer standing at every third."""
        for k, (x, side) in enumerate(self.bays):
            trade = (NORTH if side > 0 else SOUTH)[k // 2 % 16]
            shop = Shop(self, x, side, k)
            try:
                front = getattr(shop, trade)()
                if shop.rug and PEOPLE:
                    shop.slippers()
                if k % 3 == 0:
                    shop.who(('ask', 'listen')[k // 3 % 2], max(front, .12), 2.86,                       # beside the steps, not in them
                             math.pi + shop.rng.uniform(-.25, .25))
            except Exception as e:                                   # one shop with a problem must not stop the rest
                self.report.append(f'{trade} at x {x:.1f} left unfinished: {e!r}')

    def street(self):
        """Lamps, birds and, if wanted, people on the road; then the plain figures that stood in for them are not shown any more."""
        gone = geometry_group('Nothing', lambda g, old: g.node('GeometryNodeJoinGeometry').outputs[0])
        def there(name, fits):
            return [o for o in self.scene.objects if o.type == 'MESH' and o.library is None and o.name.startswith(name) and 8.8 < place(o).translation.x < 87.6 and fits(place(o).translation)]
        old = there('SM_Attendant', lambda p: abs(p.y) < 7.5 and p.z < 2) if PEOPLE else []
        self.show(old, gone, 'Replaced')
        self.show(there('SM_Pendant', lambda p: 4 < abs(p.y) < 5), gone, 'Replaced')
        lamp = make_lamp([self.goods.mat('old brass'), self.goods.mat('clear glass'), self.goods.mat('ghee'), self.goods.mat('charcoal')])
        for x, side in self.bays:
            for s in (-1, 1):
                self.add(lamp, Matrix.Translation((x + s * 1.55, side * 4.41, 2.652)), 'Light').visible_shadow = False       # its own flame light must get out of the glass
        street_life(self)
        self.report.append(f'{len(old)} plain figures replaced, {len(self.part("People").objects)} people' if PEOPLE else 'people left as they were')

    def daylight(self):
        """Soft white light from high in the vault, one lamp to a bay. It only lights: neither camera nor reflections see it."""
        lamp = bpy.data.lights.new(PREFIX + 'Vault daylight', 'AREA')
        lamp.shape, lamp.size, lamp.size_y, lamp.energy, lamp.color = 'RECTANGLE', 3.6, 3.4, DAYLIGHT, (.74, .87, 1.)
        for x, side in self.bays:
            if side > 0:
                ob = self.add(lamp, Matrix.Translation((x, 0, 7.7)), 'Light')
                ob.visible_camera = ob.visible_glossy = False
        flame = bpy.data.lights.new(PREFIX + 'Lamp flame', 'POINT')               # phase 2 lights only one of the two lamps in a shop
        flame.energy, flame.color, flame.shadow_soft_size = FLAME, (1., .70, .40), .03
        for x, side in self.bays:
            self.add(flame, Matrix.Translation((x - 1.55, side * 4.41, 2.74)), 'Light')


# ---------------------------------------------------------------- undo, run

def revert(scene):
    """Remove everything this script made, in every scene. Nothing else needs putting back."""
    for ob in bpy.data.objects:
        if ob.library is None:
            for md in [m for m in ob.modifiers if m.type == 'NODES' and m.node_group and m.node_group.name.startswith(PREFIX) or m.name.startswith(PREFIX)]:
                ob.modifiers.remove(md)
    cols = []
    for s in [s for s in bpy.data.scenes if KEEP in s and s.library is None]:
        for item in list(s[KEEP].values()):                        # also if it was renamed or filed elsewhere meanwhile
            if isinstance(item, bpy.types.Object):
                bpy.data.objects.remove(item)
            elif item and item not in cols:
                cols.append(item)
        del s[KEEP]
    cols += [c for c in bpy.data.collections if c.name.startswith(PREFIX) and c.library is None and c not in cols]
    for col in cols:
        home = next((s for s in bpy.data.scenes if col in s.collection.children_recursive), scene).collection
        for guest in [c for c in col.children if c not in cols]:
            if guest.name not in home.children:
                home.children.link(guest)                          # someone else's collection: keep it
        for ob in list(col.objects):
            if ob.name.startswith(PREFIX):
                bpy.data.objects.remove(ob)
            elif all(c in cols for c in ob.users_collection) and ob.name not in home.objects:
                home.objects.link(ob)                              # someone else's object: keep it
    for col in cols:
        bpy.data.collections.remove(col)
    for store in (bpy.data.node_groups, bpy.data.meshes, bpy.data.lights, bpy.data.materials, bpy.data.images):
        for item in [i for i in store if i.name.startswith(PREFIX) and i.library is None and not i.users]:
            store.remove(item)                                     # anything still used belongs to a copy someone made


def main():
    scene = bpy.context.scene
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    switched_off = [v for v in scene.view_layers for c in v.layer_collection.children if c.exclude and c.name.startswith(PREFIX + 'Covered')]
    revert(scene)                                                  # makes every run start from the original scene
    if MODE == 'REVERT':
        bpy.context.view_layer.update()
        print(f'{TAG}: the covered bazaar is as it was')
        return
    work = Work(scene)
    work.bays = [(x, side) for x in sorted(place(o).translation.x for o in work.users('SM_Bazaar bay')) for side in (1, -1)]
    if not work.bays:
        revert(scene)
        print(f'{TAG}: no SM_Bazaar bay in this scene, nothing added')
        return
    for what in (work.building, work.shops, work.street, work.daylight):
        t = time.time()
        what()
        print(f'{TAG}: {what.__name__} {time.time() - t:.1f} s')
    scene[KEEP] = {str(i): o for i, o in enumerate([*work.root.all_objects, *work.store.all_objects, work.root, work.store, *work.root.children_recursive, *work.store.children_recursive])}
    for v in switched_off:
        v.layer_collection.children[work.root.name].exclude = True
    bpy.context.view_layer.update()
    print(f'{TAG}: ' + '; '.join(work.report))


main()
