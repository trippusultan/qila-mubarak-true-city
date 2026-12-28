"""tc_courts.py : the open courts and the two long streets of the fort, about 1670.

  3, 3a, 3b     the great square before the drum house, its tank, and the arcades of the noble guard round it
  21a-c, 22     the three triple gates, and the canal that runs through the square and both streets
  19, 20        the south street with its raised walk (Bernier) and the north street with the royal stables (Waris)
  5, 5a, 5b     the court of public audience, its two-deep arcades and the great red railing round the hall
  9a, 9b, 9c    the court of private audience with the red curtain in its west gate, and the lesser court before it
  26            the old step-well, two stairs that meet at a tank, and the eight-sided shaft
  27, 28        two working courts north of the audience court and the drum house

Outlines, floors and heights come from city_data.py. Its floor for 5a is the ground of the court; the rooms stand 1.07 m above
the court, as the note there says. Every shape is drawn in its own axes: x along the front, the front looks to -y, rooms to +y.
"""
import math
import random
import sys

import bpy
import numpy as np
from mathutils.geometry import tessellate_polygon

import tc_base as T
from tc_base import C, G, K, P3, PART, Matrix, Vector, extent, mid
from tc_ground import zone

# ---------------------------------------------------------------- places, all from the plan

PALE, RED, OCHRE, LIME, WHITE, TEAK, SLATE = 'Dholpur', 'Agra', 'Ochre', 'Lime', 'Makrana', 'Teak', 'Slate'
PEARL, GOLD, COPPER, FLAG, VELVET, VINES, RUG, GREY, LOAM = 'Carved chalk', 'Gilding', 'Gilt copper', 'Flagstone', 'Kermes velvet', 'Vines', 'Lahore pile', 'Delhi quartzite', 'Loam'
SILK = [f'Jama{i}' for i in range(10)]
SLOTS = [PEARL, PALE, RED, OCHRE, LIME, WHITE, TEAK, SLATE, GOLD, COPPER, FLAG, VELVET, VINES, RUG, GREY, LOAM, *SILK]
SLOT = {n: i for i, n in enumerate(SLOTS)}

SX0, SX1, _, SY = extent(PART['3']['shape'])                        # the great square; SY = half its length
SD, SZ = PART['3b']['shape'][2], PART['3']['floor']                 # depth of its arcades, its ground
AX0, AX1, _, AY = extent(PART['5']['shape'])                        # the audience court
AD, AXE, AZ = PART['5a']['shape'][2], PART['5a']['shape'][3], PART['5']['floor']
AF = AZ + 1.07                                                      # floor of its rooms
HX0, HX1, _, HY = extent(PART['4']['shape'])                        # the drum house
PF = PART['2']['floor']
PY = extent(PART['2b']['shape'])[3]                                 # half width of the bazaar portal
RY = extent(PART['6a']['shape'])[3]                                 # half width of the rooms behind the throne
CX = PART['22']['shape'][0][0]                                      # the line of the canal
CW = 2 * G                                                          # half its width, 4 gaz in all
ST0, ST1, S0, S1 = extent(PART['19']['shape'])                      # south street: its sides, south and north end
_, _, N0, N1 = extent(PART['20']['shape'])
SA = PART['19b']['shape'][1][0] - ST1                               # depth of the street arcades
TX0, TX1, TY0, TY1 = extent(PART['3a']['shape'])
BX0, BX1, BY0, BY1 = extent(PART['5b']['shape'])                    # railed platform
QX0, QX1, QY0, QY1 = extent(PART['9a']['shape'])                    # court of private audience
QD, QZ = PART['9b']['shape'][2], PART['9a']['floor']
QM = (QY0 + QY1) / 2
LX0, LX1, LY0, LY1 = extent(PART['9c']['shape'])
GH = extent(PART['21a']['shape'])[1] - CX                           # half width of a triple gate
AB = 5 * G                                                          # one bay of every arcade cut here: 5 gaz
RB = 5.37                                                           # one bay of the ready arcade of phase 3
WALK, WALKH = 1.5 * G, 1.5                                          # Bernier's raised walk
AGX = (AX0 + AX1) / 2                                               # north and south gate of the audience court
LESSER_TREES = [(LX0 + a * G, y) for a in (19, 33) for y in (62, 74, 101)]
WGY = 81.2 - RB - 4.85                                              # small gate seen in a photograph of 1858 about y 71 to 74
NEY = LY0 + 4                                                       # door from the audience court to the lesser court
SGATES = (-107., -165.5, -222.5, -298., -372.)                      # side gates of the south street: 1st, 3rd and 5th on the old plans
NGATES = (154.7, 225.4, 304.3)                                      # north street: lane, cross axis of the Moonlight garden, long garden
GW = 11 * G                                                         # width of a side gate
STABLES = (NGATES[0], NGATES[2])


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def eight(cx, cy, across):
    return C.octagon(cx, cy, across)


# ---------------------------------------------------------------- ground

ZONES = []


def flat(name, x0, x1, y0, y1, z, mat, rank, part, sure, side=RED, **more):
    ZONES.append(zone('Court ' + name, rect(x0, x1, y0, y1), z, mat, side, rank, part, sure, **more))


def ramp(name, x0, x1, y0, y1, za, zb, along, mat, rank, part, sure):
    """A plane that runs from za to zb along 'x' or 'y'."""
    if along == 'x':
        flat(name, x0, x1, y0, y1, lambda x, y: za + (zb - za) * (x - x0) / (x1 - x0), mat, rank, part, sure)
    else:
        flat(name, x0, x1, y0, y1, lambda x, y: za + (zb - za) * (y - y0) / (y1 - y0), mat, rank, part, sure)


def border(name, x0, x1, y0, y1, w, z, mat, rank, part, sure):
    flat(name, x0, x1, y0, y1, z, mat, rank, part, sure, holes=[rect(x0 + w, x1 - w, y0 + w, y1 - w)])


KERB = CW + .5 * G
BRIDGES = [(s * 22 * G, 8 * G) for s in (-1, 1)] + [(s * 64 * G, 6 * G) for s in (-1, 1)] + [(y, 6 * G) for y in SGATES[:-1] + NGATES]
BASINS = [(a + b) / 2 for a, b in zip(SGATES, SGATES[1:])] + [(NGATES[0] + N0) / 2, *((a + b) / 2 for a, b in zip(NGATES, NGATES[1:]))]
BASIN = 3.5 * G
NWATER, SWATER = SZ - .12, SZ - .35                                 # the canal falls into the tank and runs on lower
CULVERT = S0 + 8 * G                                                # here the canal goes under the ramp of the Delhi Gate
CROSS = PART['22a']['shape'][3][1]                                  # the canal to the palaces crosses the north gate
SLABZ = PART['22a']['floor'] + .25                                  # slabs over it, for the two side passages
MOUTH = CROSS - CW - .6                                             # here its branch falls into the canal of the streets
TREES = [(CX + s * 3.62 * G, y, .5 + .1 * ((i * 7 + s) % 3)) for y0, y1 in ((CULVERT + 6, -SY - SD - 8), (SY + SD + 8, N1 - 6)) for i in range(int((y1 - y0) / 13)) for s in (-1, 1)
         for y in [y0 + (i + .5 + s * .25) * 13] if all(abs(y - c) > w / 2 + 1.6 for c, w in BRIDGES + [(c, 2 * BASIN + G) for c in BASINS])]


def ground_of_the_square():
    flat('square', SX0, SX1, -SY, SY, SZ, FLAG, 2, '3', 'B')
    for s, n in ((-1, 'south'), (1, 'north')):                      # paving: four fields, each with a band of grey stone
        for x0, x1, m in ((SX0, CX - 20 * G, 'west'), (CX + 20 * G, SX1, 'east')):
            y0, y1 = sorted((s * 12 * G, s * SY))
            border(f'square band {n} {m}', x0 + 2 * G, x1 - 2 * G, y0 + 2 * G, y1 - 2 * G, G, SZ, GREY, 2.2, '3', 'D')
            border(f'square band {n} {m} inner', x0 + 6 * G, x1 - 6 * G, y0 + 6 * G, y1 - 6 * G, .5 * G, SZ, PALE, 2.3, '3', 'D')
        for x0, x1, m in ((CX - 16 * G, CX - 5 * G, 'west'), (CX + 5 * G, CX + 16 * G, 'east')):
            y0, y1 = sorted((s * 24 * G, s * (SY + SD)))
            flat(f'square carriage way {n} {m}', x0, x1, y0, y1, SZ, GREY, 2.4, '3', 'D')
    flat('square road west', SX0, TX0 - 6 * G, -5 * G, 5 * G, SZ, GREY, 2.4, '3', 'D')
    flat('square road east', TX1 + 6 * G, SX1, -5 * G, 5 * G, SZ, GREY, 2.4, '3', 'D')
    zp = SZ + .2                                                    # the guard rooms: one low step up
    flat('guard rooms north-west', SX0 - SD, CX - GH, SY, SY + SD, zp, FLAG, 3, '3b', 'B')
    flat('guard rooms north-east', CX + GH, SX1, SY, SY + SD, zp, FLAG, 3, '3b', 'B')
    flat('guard rooms south-west', SX0 - SD, CX - GH, -SY - SD, -SY, zp, FLAG, 3, '3b', 'B')
    flat('guard rooms south-east', CX + GH, SX1, -SY - SD, -SY, zp, FLAG, 3, '3b', 'B')
    for s, n in ((-1, 'south'), (1, 'north')):
        y0, y1 = sorted((s * PY, s * SY))
        flat(f'guard rooms west {n}', SX0 - SD, SX0, y0, y1, zp, FLAG, 3, '3b', 'B')
        y0, y1 = sorted((s * HY, s * AY))
        flat(f'guard rooms east {n}', SX1, SX1 + SD / 2, y0, y1, zp, FLAG, 3, '3b', 'B')
        flat(f'triple gate {n}', CX - GH, CX + GH, *sorted((s * SY, s * (SY + SD))), SZ, FLAG, 2.6, '21a' if s > 0 else '21b', 'C')
    # tank: a kerb, steps all round, bed; a small island for the fountain
    for i, (d, z) in enumerate(((0, SZ + .18), (.75 * G, SZ - .12), (1.5 * G, SZ - .42), (2.25 * G, SZ - .75), (3 * G, SZ - 1.8))):
        flat(f'tank {i}', TX0 + d, TX1 - d, TY0 + d, TY1 - d, z, 'Paving' if i == 4 else FLAG, 5 + i / 10, '3a', 'C')
    ZONES.append(zone('Court tank island', eight(CX, 0, 7 * G), SZ + .05, 'Paving', RED, 6, '3a', 'D'))
    flat('tank inlet', CX - CW, CX + CW, TY1 - 3 * G, TY1, SZ - .75, FLAG, 5.5, '3a', 'C')
    flat('tank outlet', CX - CW, CX + CW, TY0, TY0 + 3 * G, SZ - 1.2, FLAG, 5.5, '3a', 'C')
    # the steps on both sides of the drum house come with that building
    ramp('bazaar ramp', SX0, SX0 + 8.2, -4.4, 4.4, PF, SZ, 'x', FLAG, 3.3, '3', 'D')         # the bazaar lays the same one over it


def ground_of_the_streets():
    for n, part, y0, y1, ya in (('south', '19', S0, S1, S1), ('north', '20', N0, N1, N0)):
        flat(f'{n} street', ST0, ST1, y0, y1, SZ, FLAG, 2, part, 'B')
        for s, m, side in ((-1, 'west', 'a'), (1, 'east', 'b')):
            x0, x1 = sorted((CX + s * 4 * G, CX + s * 15 * G))
            flat(f'{n} carriage way {m}', x0, x1, y0, y1, SZ, GREY, 2.1, part, 'D')
            x0, x1 = sorted((CX + s * 20 * G, CX + s * (20 * G + SA)))
            flat(f'{n} street rooms {m}', x0, x1, y0, y1, SZ, FLAG, 2, part + side, 'B')
    for y0, y1, bed, n in ((TY1, MOUTH, NWATER - .75, 'north'), (CULVERT - G, TY0, SWATER - .75, 'south')):
        flat(f'canal kerb {n}', CX - KERB, CX + KERB, y0, y1, SZ + .15, FLAG, 3.2, '22', 'B')
        flat(f'canal {n}', CX - CW, CX + CW, y0, y1, bed, 'Paving', 4, '22', 'B')
        for i, y in enumerate(y for y in BASINS if y0 < y < y1):    # Tavernier 1665: small basins at equal distances
            flat(f'canal basin kerb {n} {i}', CX - BASIN - .5 * G, CX + BASIN + .5 * G, y - BASIN - .5 * G, y + BASIN + .5 * G, SZ + .15, FLAG, 3.3, '22', 'B')
            flat(f'canal basin {n} {i}', CX - BASIN, CX + BASIN, y - BASIN, y + BASIN, bed - .2, 'Paving', 4.1, '22', 'B')
    ramp('Delhi Gate ramp', CX - 9 * G, CX + 9 * G, S0, CULVERT, PART['23']['floor'], SZ, 'y', GREY, 4.5, '19', 'D')
    flat('north gate', CX - GH, CX + GH, N1, N1 + 10, SZ, FLAG, 2.6, '21c', 'C')
    for s, n in ((-1, 'west'), (1, 'east')):                        # over the palace canal inside the gate: up, a slab, down
        x0, x1 = sorted((CX + s * 7.5 * G, CX + s * 13.5 * G))
        ramp(f'north gate {n} up', x0, x1, N1, CROSS - CW - .75, SZ, SLABZ, 'y', GREY, 3.5, '21c', 'D')
        flat(f'north gate {n} out', x0, x1, CROSS + CW + .75, 333.1, SLABZ, GREY, 3.5, '21c', 'D')       # level until it meets the rise of the ground
    for i, (x, y, _s) in enumerate(TREES):
        flat(f'tree kerb {i}', x - .8, x + .8, y - .8, y + .8, SZ + .12, FLAG, 2.9, '19' if y < 0 else '20', 'D')
        flat(f'tree pit {i}', x - .62, x + .62, y - .62, y + .62, SZ + .05, LOAM, 3, '19' if y < 0 else '20', 'D')


def ground_of_the_audience_court():
    flat('audience', AX0, AX1, -AY, AY, AZ, FLAG, 2, '5', 'B')
    border('audience frame', AX0 + 4 * G, AX1 - 62 * G, -AY + 4 * G, AY - 4 * G, G, AZ, GREY, 2.1, '5', 'D')
    border('audience frame inner', AX0 + 5.5 * G, AX1 - 63.5 * G, -AY + 5.5 * G, AY - 5.5 * G, .5 * G, AZ, PALE, 2.1, '5', 'D')
    flat('audience axis', AX0, BX0, -8 * G, 8 * G, AZ, GREY, 2.3, '5', 'D')
    border('audience axis edge', AX0 + G, BX0 - G, -7 * G, 7 * G, .5 * G, AZ, PALE, 2.4, '5', 'D')
    for s, n in ((-1, 'south'), (1, 'north')):
        y0, y1 = sorted((s * 8 * G, s * AY))
        flat(f'audience cross walk {n}', AGX - 4 * G, AGX + 4 * G, y0, y1, AZ, GREY, 2.3, '5', 'D')
        for i, x in enumerate((AX0 + 19 * G, AX0 + 38 * G)):        # stars of pale stone in the four fields, whole gaz
            star = [(x + r * math.cos(a), s * 52 * G + r * math.sin(a)) for k in range(16) for a, r in [(k * math.pi / 8, (7 if k % 2 == 0 else 5) * G)]]
            ZONES.append(zone(f'Court audience star {n} {i}', star, AZ, PALE, RED, 2.5, '5', 'D'))
        y0, y1 = sorted((s * HY, s * AY))
        flat(f'audience rooms west {n}', SX1 + SD / 2, AX0, y0, y1, AF, FLAG, 3, '5a', 'B')
        y0, y1 = sorted((s * AY, s * (AY + AD)))
        flat(f'audience rooms {n}', SX1, AXE, y0, y1, AF, FLAG, 3, '5a', 'B')
        y0, y1 = sorted((s * RY, s * AY))
        flat(f'audience rooms east {n}', AX1, AXE, y0, y1, AF, FLAG, 3, '5a', 'B')
        zs = (AZ, SZ) if s > 0 else (SZ, AZ)
        ramp(f'audience gate {n}', AGX - 3 * G, AGX + 3 * G, *sorted((s * AY, s * (AY + AD))), *zs, 'y', GREY, 3.5, '5a', 'C')
        ramp(f'small gate {n}', SX1, AX0, s * WGY - 2 * G, s * WGY + 2 * G, SZ, AZ, 'x', GREY, 3.5, '5a', 'B' if s > 0 else 'D')
    flat('door to the lesser court', AX1, AXE, NEY - 2 * G, NEY + 2 * G, AZ, FLAG, 3.5, '5a', 'C')
    flat('lane to the lesser court', AXE, LX0, NEY - 4 * G, NEY + 4 * G, SZ, FLAG, 2, '9c', 'D')
    flat('railed platform', BX0, BX1, BY0, BY1, PART['5b']['floor'], FLAG, 3.1, '5b', 'B')
    e = (BX0 + BX1) / 2
    for i, (d, z) in enumerate(((.8, AZ + .17), (.4, AZ + .34))):   # two low steps at the three openings of the rail
        flat(f'platform step west {i}', BX0 - d, BX0, -4 * G - d, 4 * G + d, z, FLAG, 2.9 + i / 100, '5b', 'D')
        flat(f'platform step south {i}', e - 3 * G - d, e + 3 * G + d, BY0 - d, BY0, z, FLAG, 2.9 + i / 100, '5b', 'D')
        flat(f'platform step north {i}', e - 3 * G - d, e + 3 * G + d, BY1, BY1 + d, z, FLAG, 2.9 + i / 100, '5b', 'D')
    border('railed platform edge', BX0 + G, BX1 + 2 * G, BY0 + G, BY1 - G, .5 * G, PART['5b']['floor'], GREY, 3.15, '5b', 'D')
    flat('line of the visitors', AGX + 6 * G, AGX + 6.25 * G, -AY, AY, AZ - .12, FLAG, 4, '5', 'B')      # Tavernier: a runnel 6 inches wide


def ground_of_the_private_court():
    flat('private', QX0, QX1, QY0, QY1, QZ, FLAG, 2, '9a', 'B')
    border('private frame', QX0 + QD + G, QX1 - G, QY0 + QD + G, QY1 - QD - G, .5 * G, QZ, 'Paving', 2.1, '9a', 'D')
    flat('private axis', QX0 - .8, QX1, QM - 5 * G, QM + 5 * G, QZ, GREY, 2.2, '9a', 'D')
    border('private axis edge', QX0 + QD + G, QX1 - G, QM - 4.5 * G, QM + 4.5 * G, .5 * G, QZ, 'Paving', 2.3, '9a', 'D')
    for s, n in ((-1, 'south'), (1, 'north')):
        y = QM + s * (QY1 - QY0) / 4 - s * .5
        ZONES.append(zone(f'Court private star {n}', [(440 + r * math.cos(a), y + r * math.sin(a)) for k in range(16) for a, r in [(k * math.pi / 8, (5 if k % 2 == 0 else 3.6) * G)]],
                          QZ, 'Paving', RED, 2.4, '9a', 'D'))
        y0, y1 = (QY0, QY0 + QD) if s < 0 else (QY1 - QD, QY1)
        flat(f'private rooms {n}', QX0, QX1, y0, y1, QZ + .4, FLAG, 3, '9b', 'B')
        a = QY0 + QD if s < 0 else QY1 - QD - .45
        flat(f'private step {n}', QX0 + QD, QX1, a, a + .45, QZ + .2, FLAG, 2.9, '9b', 'D')
        y0, y1 = (QY0 + QD, QM - 5 * G) if s < 0 else (QM + 5 * G, QY1 - QD)
        flat(f'private step west {n}', QX0 + QD, QX0 + QD + .45, y0, y1, QZ + .2, FLAG, 2.95, '9b', 'D')
        flat(f'private rooms west {n}', QX0, QX0 + QD, y0, y1, QZ + .4, FLAG, 3, '9b', 'B')
    flat('lesser', LX0, LX1, LY0, LY1, PART['9c']['floor'], FLAG, 2, '9c', 'C')
    border('lesser frame', LX0 + 3 * G, LX1 - 3 * G, LY0 + 3 * G, LY1 - 3 * G, .5 * G, SZ, GREY, 2.1, '9c', 'D')
    flat('lesser way', LX0, LX1, QM - 4 * G, QM + 4 * G, SZ, GREY, 2.2, '9c', 'D')
    flat('lesser way south', LX0 + 6 * G, LX0 + 12 * G, NEY - 3 * G, QM - 4 * G, SZ, GREY, 2.2, '9c', 'D')
    flat('lesser way in', LX0, LX0 + 6 * G, NEY - 3 * G, NEY + 3 * G, SZ, GREY, 2.2, '9c', 'D')
    flat('lesser wall foot', LX1, QX0, LY0, LY1, SZ, PALE, 1.9, '9c', 'D')
    for i, (x, y) in enumerate(LESSER_TREES):
        flat(f'lesser tree kerb {i}', x - 1., x + 1., y - 1., y + 1., SZ + .16, PALE, 2.5, '9c', 'D')
        flat(f'lesser tree pit {i}', x - .8, x + .8, y - .8, y + .8, SZ + .09, LOAM, 2.6, '9c', 'D')


W7, W8 = extent(PART['27']['shape']), extent(PART['28']['shape'][1])
RD7, RD8 = 6 * G, PART['28']['shape'][2]
WZ = PART['28']['floor']


def ground_of_the_working_courts():
    x0, x1, y0, y1 = W7
    flat('kitchens', x0, x1, y0, y1, PART['27']['floor'], FLAG, 2, '27', 'C')
    flat('kitchens yard', x0 + RD7 + G, x1 - RD7 - G, y0 + G, y1 - RD7 - G, PART['27']['floor'], GREY, 2.1, '27', 'D')
    c = (x0 + x1) / 2
    ramp('kitchens gate', c - 1.7 * G, c + 1.7 * G, y1 - RD7, y1, PART['27']['floor'], SZ, 'y', GREY, 3, '27', 'D')
    x0, x1, y0, y1 = W8
    c, d = (x0 + x1) / 2, (y0 + y1) / 2
    ramp('stores gate west', x0, x0 + RD8, d - 1.7 * G, d + 1.7 * G, SZ, WZ, 'x', GREY, 3, '28', 'D')
    ramp('stores gate south', c - 1.7 * G, c + 1.7 * G, y0, y0 + RD8, SZ, WZ, 'y', GREY, 3, '28', 'D')
    flat('stores', x0, x1, y0, y1, WZ, FLAG, 2, '28', 'C')
    flat('stores yard', x0 + RD8 + G, x1 - RD8 - G, y0 + RD8 + G, y1 - RD8 - G, WZ, LOAM, 2.1, '28', 'D')
    for i in (1, 2):                                                # a low kerbed platform under a tree
        flat(f'stores platform {i}', 231 - (4 - i * .4) * G, 231 + (4 - i * .4) * G, 126 - (4 - i * .4) * G, 126 + (4 - i * .4) * G, WZ + .22 * i, FLAG if i == 1 else LOAM, 3 + i / 10, '28', 'D')


# The step-well. The pit is cut with zones, so its walls are one with the ground. City data gives the outer line of the masonry.
W6 = PART['26']['shape']
W6Z = PART['26']['floor']
TANK, SHAFT, SHAFT_ACROSS, SHAFT_DEEP = (205., 343.5), (206., 334.5), 6.5, 14.3        # from the note of part 26
TW = 6.1                                                            # tank 20 ft square (List of Monuments)
WET = W6Z - 8.2                                                     # water, just under the 27 ft 5 in where the arch opens
RISE, RISERS = .2, 10                                               # four flights of ten risers on each stair
FLIGHTS = {}                                                        # stair -> [(start of flight, end of flight, level at the foot)]


def ground_of_the_step_well():
    x0, x1, y0, y1 = extent(W6)
    m = 3.5 * G
    ZONES.append(zone('Court step-well terrace', [(x0 - 1, 340 - m), (199, 340 - m), (199, y0 - .5), (x1 + m, y0 - .5), (x1 + m, y1 + 1), (201.5 - m, y1 + 1), (201.5 - m, 348 + m), (x0 - 1, 348 + m)],
                      W6Z, GREY, GREY, 2.5, '26', 'A'))
    tx, ty, h = *TANK, TW / 2
    flat('step-well tank', tx - h, tx + h, ty - h, ty + h, WET - 1.9, GREY, 5, '26', 'A', side=GREY)
    ZONES.append(zone('Court step-well shaft', eight(*SHAFT, SHAFT_ACROSS), W6Z - SHAFT_DEEP, GREY, GREY, 5.1, '26', 'A'))
    flat('step-well link', 204.2, 206.8, SHAFT[1] + SHAFT_ACROSS / 2 - .3, ty - h + .05, WET - 1.9, GREY, 4.9, '26', 'A', side=GREY)
    for n, end, edge in (('north', y1, ty + h), ('west', x0, tx - h)):
        s = 1 if n == 'north' else -1                               # up the stair means north, or west
        reach = abs(end - edge)
        tread = .40 if n == 'north' else .34
        run = tread * RISERS
        stop = (reach - 4 * run - .9 - 1.5) / 3                     # what is left over goes to three landings
        at, z, FLIGHTS[n] = edge + s * .9, WET + .1, []
        def pit(name, a, b, za, zb, rank):
            a, b = sorted((a, b)) if s > 0 else sorted((a, b), reverse=True)
            if n == 'north':
                f = za if za == zb else lambda x, y: za + (zb - za) * (y - a) / (b - a)
                flat(f'step-well {n} {name}', tx - h, tx + h, *sorted((a, b)), f, GREY, rank, '26', 'A', side=GREY)
            else:
                f = za if za == zb else lambda x, y: za + (zb - za) * (x - a) / (b - a)
                flat(f'step-well {n} {name}', *sorted((a, b)), ty - h, ty + h, f, GREY, rank, '26', 'A', side=GREY)
        pit('foot', edge, at, z, z, 4.5)
        for i in range(4):
            FLIGHTS[n].append((at, at + s * run, z, tread))
            pit(f'flight {i}', at, at + s * run, z - .5, z + RISE * RISERS - .5, 4.6)
            at += s * run
            z += RISE * RISERS
            if i < 3:
                pit(f'landing {i}', at, at + s * stop, z, z, 4.5)
                if i < 2:                                           # rooms off the two lower landings, under the terrace
                    c = at + s * stop / 2
                    for u, far in ((-1, 2.6), (1, 2.6)):
                        if n == 'north':
                            flat(f'step-well room {n} {i} {u}', *sorted((tx + u * h, tx + u * (h + far))), c - 1.3, c + 1.3, z + .15, GREY, 4.4, '26', 'C', side=LIME)
                        elif not (u < 0 and c > 199):
                            flat(f'step-well room {n} {i} {u}', c - 1.3, c + 1.3, *sorted((ty + u * h, ty + u * (h + far))), z + .15, GREY, 4.4, '26', 'C', side=LIME)
                        else:
                            continue
                        ROOMS.append((n, c, u, z + .15, far))
                at += s * stop


ROOMS = []                                                          # chambers of the step-well: stair, place along it, side, floor, depth
for make in (ground_of_the_square, ground_of_the_streets, ground_of_the_audience_court, ground_of_the_private_court, ground_of_the_working_courts, ground_of_the_step_well):
    make()


# ---------------------------------------------------------------- drawing tools

def opening(cx, z0, w, spring, rise, lobes=0, res=3):
    """Outline (x, z) of an arched opening, from its left foot over the crown to its right foot."""
    top = K.path(w, rise, lobes, res)
    top = top if lobes else top[::2]
    return [(cx - w / 2, z0)] + [(cx + u, spring + v) for u, v in top] + [(cx + w / 2, z0)]


def wall(out, m, x0, x1, z0, z1, y0, y1, doors=(), holes=(), edge=None, back=True):
    """A wall between the planes y0 and y1, cut from one sheet, so no joint shows round its openings.
    doors reach the foot of the wall; holes do not."""
    outer = [(x0, z0)] + [p for d in sorted(doors) for p in d] + [(x1, z0), (x1, z1), (x0, z1)]
    rings = [outer, *map(list, holes)]
    pts = [p for r in rings for p in r]
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in r] for r in rings])
    for y in (y0, y1) if back else (y0,):
        for t in tris:
            out(m, [(pts[i][0], y, pts[i][1]) for i in t])
    for ring in rings:
        for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
            if math.dist((ax, az), (bx, bz)) > 1e-5:
                out(edge or m, [(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)])


def strip(out, m, loop, d0, d1, y, way, proud, foot=True):
    """A raised band that follows an outline, from d0 to d1 outside it. way = -1 when the wall looks to -y. foot=False leaves its lowest side out."""
    n, last = len(loop), len(loop) - 1
    a, b = P3['inset'](loop, -d0), P3['inset'](loop, -d1)
    if not foot:                                                    # the feet stay on the ground
        for r in (a, b):
            r[0], r[last] = (r[0][0], loop[0][1]), (r[last][0], loop[last][1])
    top, low = y + way * proud, y - way * .01
    for i in range(n if foot else last):
        j = (i + 1) % n
        out(m, [(a[i][0], top, a[i][1]), (a[j][0], top, a[j][1]), (b[j][0], top, b[j][1]), (b[i][0], top, b[i][1])])
        for r in (a, b):
            out(m, [(r[i][0], top, r[i][1]), (r[j][0], top, r[j][1]), (r[j][0], low, r[j][1]), (r[i][0], low, r[i][1])])


def plate(out, m, loop, y):
    """A flat sheet that fills an outline."""
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in loop]]):
        out(m, [(loop[i][0], y, loop[i][1]) for i in t])


def recess(out, m, loop, y, d, back=None):
    """The sides of a niche or window d deep, and its back."""
    for (ax, az), (bx, bz) in zip(loop, loop[1:] + loop[:1]):
        out(m, [(ax, y, az), (bx, y, bz), (bx, y + d, bz), (ax, y + d, az)])
    if back:
        plate(out, back, loop, y + d)


def ink(k):
    """Lets the tools above draw into a unit of the kit."""
    def out(m, pts): k.face(m, *pts)
    return out


def chisel(st, flat_face=True):
    """Lets the same tools draw into a cut-stone mesh."""
    def out(m, pts):
        first = len(st.v)
        st.v += [tuple(p) for p in pts]
        st.face(tuple(range(first, first + len(pts))), SLOT[m], flat_face)
    return out


def bx(st, m, x0, x1, y0, y1, z0, z1, flat_face=False):
    st.box((x0, y0, z0), (x1, y1, z1), SLOT[m], flat_face)


def bk(k, m, x0, x1, y0, y1, z0, z1):
    k.box(m, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0)


def cut(b, name, draw, angle=34.):
    """Make one cut-stone shape. Lime keeps its plain white surface, as in phase 3."""
    st = P3['Stone']()
    draw(st)
    used = sorted(set(st.slot))
    st.carved = [0. if s == SLOT[LIME] else c for s, c in zip(st.slot, st.carved)]
    st.slot, st.mats = [used.index(s) for s in st.slot], [T.material(SLOTS[s]) for s in used]
    me = st.mesh(name, angle=angle)
    me.name = T.PREFIX + name
    assert name not in b.meshes, name
    b.meshes[name] = me


def place(b, name, x, y, z, r=0., col='Courts', part='', sure='C', sx=1., s=1.):
    """Put a shape down, stretched along its own front by sx."""
    at = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Diagonal((sx * s, s, s, 1))
    return b.add(b.mesh(name), at, col, part, sure)


class Line:
    """A front from p to q that looks to the RIGHT of p to q. at(t, d) = the point t along it and d behind it."""
    def __init__(self, p, q):
        self.p, self.L, self.r = p, math.dist(p, q), math.atan2(q[1] - p[1], q[0] - p[0])
        self.c, self.s = math.cos(self.r), math.sin(self.r)

    def at(self, t, d=0.): return self.p[0] + t * self.c - d * self.s, self.p[1] + t * self.s + d * self.c


def row(b, p, q, bays, z, col, part, sure, bay=AB, end=None, plain=None):
    """A range from p to q. bays(i, n) names the shape of each bay. What does not divide goes into a plain strip at both ends.
    Returns the places of the bays, for fittings."""
    ln = Line(p, q)
    n = round(ln.L / bay)
    sx, side = ln.L / (n * bay), 0.
    if not plain or abs(sx - 1) < .03:
        pass
    else:
        n = int(ln.L / bay)
        sx, side = 1., (ln.L - n * bay) / 2
        for t in (side / 2, ln.L - side / 2):
            place(b, plain, *ln.at(t), z, ln.r, col, part, sure, sx=side)
    spots = []
    for i in range(n):
        t = side + (i + .5) * bay * sx
        spots.append((*ln.at(t), ln.r))
        name = bays(i, n) if callable(bays) else bays
        if name:
            place(b, name, *ln.at(t), z, ln.r, col, part, sure, sx=sx)
    if end:
        place(b, end, *ln.at(ln.L - side), z, ln.r, col, part, sure)
    return spots


def beside(spot, along, behind):
    """A point next to a bay returned by row()."""
    x, y, r = spot
    return x + along * math.cos(r) - behind * math.sin(r), y + along * math.sin(r) + behind * math.cos(r)


# ---------------------------------------------------------------- cut stone: the parts of an arcade

class Cusped(P3['Arch']):
    """The nine-foil arch of the audience hall with a third of the points: enough for a bay seen from three metres and more."""
    def __init__(self, half, rise, x, z, frame, steps):
        super().__init__(half, rise, x, z, frame, steps)
        cusps = [(p * half / 2.2, q * rise / 2.15) for p, q in P3['CUSPS']]
        keep = {round(a, 4) for p, q in cusps for a in (math.atan2(q, p), math.pi - math.atan2(q, p))}
        keep |= {round(math.atan2(frame[3] - d - z, px - x), 4) for d in steps for px in (frame[0] + d, frame[2] - d)}
        near = set()
        for a in keep:                                              # the ray that stands for each corner
            near.add(min(range(len(self.turns)), key=lambda i: abs(self.turns[i] - a)))
        self.turns = [a for i, a in enumerate(self.turns) if i in near or i % 3 == 0 or i == len(self.turns) - 1]


STEPS = ((.110, -.024), (.102, -.002), (.066, -.002), (.056, .012), (.012, .012), (0., 0.))


def arch_front(st, arch, y, out, stone, pale, through=None):
    """One face of an arch: a raised band along the cusps, a sunk spandrel and a stepped frame."""
    def deep(d): return y + out * d
    st.loft([arch.lobed(deep(g), d) for d, g in ((0., -.022), (.010, .014), (.068, .014), (.080, -.026))], SLOT[pale], False)
    st.loft([arch.lobed(deep(-.026), .080), arch.square(deep(STEPS[0][1]), STEPS[0][0])], SLOT[stone], False)
    st.loft([arch.square(deep(g), d) for d, g in STEPS], SLOT[stone], False)
    if through is not None:
        st.loft([arch.lobed(deep(-.022)), arch.lobed(through)], SLOT[stone], False)


def flower(st, x, y, z, r, out, petal, eye, n=8):
    """A rosette in a spandrel: folded petals round a boss."""
    for k in range(n):
        a = math.tau * k / n
        def at(rad, turn, lift): return x + rad * r * math.cos(a + turn), y + out * lift, z + rad * r * math.sin(a + turn)
        first, w = len(st.v), math.pi / n * .92
        st.v += [at(.22, 0, .02), at(.68, -w, .006), at(1., 0, .010), at(.68, w, .006), at(.66, 0, .030)]
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
            st.face((first + i, first + j, first + 4), SLOT[petal], False)
    st.turn([(.26 * r, .004), (.24 * r, .028), (.12 * r, .040), (.0002, .042)], (x, y, z), SLOT[eye], 8, up=(0, out, 0))


def merlon(st, x, y0, y1, z, w, h, stone, inlay=None):
    """A small rampart merlon with a sunk or inlaid heart."""
    line = P3['kangura'](w, h)[::3]
    def ring(d, y): return [(x + p, y, z + q) for p, q in (P3['inset'](line, d) if d else line)]
    st.loft([ring(0, y1), ring(0, y0 + .02), ring(.018, y0), ring(.075, y0)], SLOT[stone], caps=(True, False))
    st.loft([ring(.075, y0), ring(.085, y0 + .016)], SLOT[inlay or stone], caps=(False, True))


def pier(st, x, hx, hy, z0, zs, zt, stone, pale, respond=False):
    """A square pier: moulded base, chamfered shaft with framed panels, lotus capital, plain block up to the roof."""
    s, q, c = (zs - z0) / 2.51, hx / .35, .05
    ring = P3['ring_of']
    prof = [(.12, 0, 0), (.12, .30, 0), (.105, .33, .01), (.075, .345, .02), (.075, .40, .02), (.045, .45, .03), (.02, .47, .05), (0, .53, c),
            (0, 2.02, c), (.022, 2.035, c), (.022, 2.075, c), (0, 2.09, c), (0, 2.17, c)]
    st.loft([ring(hx + d * q, hy + d * q, e, z0 + h * s, (x, 0)) for d, h, e in prof], SLOT[stone])
    bell = []
    for h, grow in ((2.17, 0.), (2.21, .028), (2.29, .088), (2.345, .096), (2.36, .070)):
        pts = []
        for i in range(32):
            a = math.tau * (i + .5) / 32
            r = max(abs(math.cos(a)) / hx, abs(math.sin(a)) / hy) ** -1
            r = r * (1 - .10 * abs(math.sin(2 * a)) ** 6) + grow * q * (.45 + .55 * abs(math.cos(8 * a)))
            pts.append((x + r * math.cos(a), r * math.sin(a), z0 + h * s))
        bell.append(pts)
    st.loft(bell, SLOT[pale])
    st.loft([ring(hx + d * q, hy + d * q, e, z0 + h * s, (x, 0)) for d, h, e in ((.07, 2.355, .02), (.07, 2.42, .02), (.105, 2.45, .01), (.105, 2.51, .01), (.01, 2.515, .02))],
            SLOT[stone], caps=(True, False))
    st.loft([ring(hx, hy, .03, z, (x, 0)) for z in (zs, zt)], SLOT[stone], caps=(False, True))
    for out in (-1, 1):
        P3['panel'](st, x - hx * .68, z0 + .62 * s, x + hx * .68, z0 + 1.94 * s, out * hy, out, SLOT[stone])
        P3['panel'](st, x - hx * .68, zs + .15, x + hx * .68, zt - .62, out * hy, out, SLOT[stone])
    if not respond:
        for sgn in (-1, 1):                                         # the two sides that look along the arcade
            first = len(st.v)
            P3['panel'](st, -hy * .68, z0 + .62 * s, hy * .68, z0 + 1.94 * s, hx, 1, SLOT[stone])
            st.move(first, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(-sgn * math.pi / 2, 4, 'Z'))


def column(st, x, r, z0, zs, zt, hx, hy, stone, pale, respond=False):
    """The baluster column of Shah Jahan's palaces: a pot of leaves for a foot, twelve flat sides, a lotus and a square abacus."""
    H, ring = zs - z0, P3['ring_of']
    st.loft([ring(r * 1.55, r * 1.55, .01, z, (x, 0)) for z in (z0, z0 + .16)] + [ring(r * 1.4, r * 1.4, .02, z0 + .20, (x, 0))], SLOT[stone], caps=(False, True))
    st.turn([(r * 1.30, .20), (r * 1.36, .24), (r * 1.20, .30), (r * 1.02, .33)], (x, 0, z0), SLOT[pale], 12)
    st.turn([(r * 1.02, .33), (r * 1.22, .42), (r * 1.25, .50), (r * 1.10, .62), (r * .90, .72), (r * 1.0, .76), (r * 1.0, .80), (r * .93, .83), (r * .78, H - .62)], (x, 0, z0), SLOT[stone], 12)
    st.turn([(r * .78, H - .62), (r * .92, H - .60), (r * .92, H - .55), (r * .80, H - .52)], (x, 0, z0), SLOT[pale], 12)
    bell = []
    for h, k in ((-.52, .80), (-.42, .98), (-.30, 1.25), (-.24, 1.32), (-.22, 1.2)):
        bell.append([(x + q * math.cos(a), q * math.sin(a), zs + h) for i in range(32) for a in [math.tau * i / 32]
                     for q in [r * (k + .10 * (k - .7) * math.cos(8 * a))]])
    st.loft(bell, SLOT[stone])
    st.loft([ring(e, e, .01, zs + h, (x, 0)) for e, h in ((r * 1.2, -.22), (r * 1.5, -.17), (r * 1.5, -.07), (r * 1.62, -.05), (r * 1.62, .004), (hx, .006))], SLOT[stone], caps=(True, False))
    st.loft([ring(hx, hy, .03, z, (x, 0)) for z in (zs, zt)], SLOT[stone], caps=(False, True))
    for out in (-1, 1):
        P3['panel'](st, x - hx * .66, zs + .15, x + hx * .66, zt - .50, out * hy, out, SLOT[stone])


BRACKET = [(0, -.50), (-.04, -.52), (-.08, -.49), (-.09, -.42), (-.13, -.37), (-.19, -.355), (-.24, -.32), (-.26, -.25), (-.31, -.20), (-.37, -.185),
           (-.42, -.15), (-.44, -.09), (-.44, .095), (0, .21)]


def eaves(st, w, yf, zt, stone, pale, brackets=3, reach=1.):
    """Cornice and sloping stone eave on brackets, along one bay. yf = the wall face, zt = the top of the arch frame."""
    h = w / 2
    def run(section, m): st.prism([(yf + y * (reach if y < -.1 else 1), zt + z) for y, z in section], -h, h, SLOT[m])
    run([(.02, -.10), (0, -.10), (-.025, -.075), (-.04, -.03), (-.07, -.02), (-.07, .01), (.02, .01)], pale)
    run([(0, .21), (-.62, .045), (-.64, .055), (-.64, .105), (-.62, .12), (0, .35)], stone)
    for i in range(brackets):
        x = -h + i * w / brackets
        st.prism([(yf + y * reach, zt + z) for y, z in BRACKET], x - .055, x + .055, SLOT[stone])
        bx(st, stone, x - .09, x + .09, yf - .06, yf + .05, zt - .62, zt - .515)


def parapet(st, w, yf, zr, band, h, stone, pale, n=5, inlay=None, back=None):
    """The wall above the eave: a band with two string courses, then merlons h high."""
    a, e = w / 2, yf + .40
    st.prism([(yf + .06, zr), (e, zr), (e, zr + band), (yf + .06, zr + band)], -a, a, SLOT[pale], True)
    st.prism([(yf + .06, zr + .05), (yf + .025, zr + .07), (yf + .025, zr + .11), (yf + .06, zr + .13)], -a, a, SLOT[pale])
    st.prism([(yf + .06, zr + band - .09), (yf + .01, zr + band - .05), (yf + .01, zr + band - .01), (yf + .03, zr + band + .01), (e + .03, zr + band + .01), (e + .03, zr + band - .02), (e, zr + band - .05)],
             -a, a, SLOT[pale])
    for i in range(n if h else 0):
        merlon(st, (i + .5) * w / n - a, yf + .10, yf + .34, zr + band, w / n * .86, h, stone, inlay)


def arcade(st, w, z0, zs, rise, zt, hx, hy, t, stone, pale, round_piers=False, rose=(PALE, OCHRE), only_pier=False):
    """Pier at the left edge and the arch to the next one. With only_pier: the pier that ends a row, standing at x = 0."""
    x = 0. if only_pier else -w / 2
    if round_piers:
        column(st, x, .165, z0, zs, zt, hx, hy, stone, pale, only_pier)
    else:
        pier(st, x, hx, hy, z0, zs, zt, stone, pale, only_pier)
    if only_pier:
        return
    clear = w / 2 - hx
    frame = (-clear - .06, zs, clear + .06, zt)
    arch = Cusped(clear - .15, rise, 0., zs, frame, [d for d, _ in STEPS])
    arch_front(st, arch, -t, -1, stone, pale, 0.)
    st.loft([arch.lobed(0.), arch.lobed(t)], SLOT[stone], False)
    st.loft([arch.lobed(t), arch.square(t)], SLOT[stone], False)
    for s in (-1, 1):
        flower(st, s * clear * .80, -t - .022, zt - .33, .155, -1, *rose)
        st.loft([P3['ring_of'](.15 - e, t + .10 - e, .01, z, (s * (clear - .06), 0)) for e, z in ((.03, zs - .10), (0., zs - .075), (0., zs + .006))], SLOT[stone], caps=(True, True))


def back_wall(st, w, y, zt, d, dado, door=None, niches=(), m=LIME, dark=SLATE, foot=RED):
    """The wall behind an arcade in white plaster: a dado, small niches for lamps, and a door with timber leaves or open to a dark room."""
    out = chisel(st)
    doors = [opening(0, 0, 1.22, 1.75, .62)] if door else []
    holes = [opening(x, z, a, z + h * .62, h * .38, 5) for x, z, a, h in niches]
    wall(out, m, -w / 2, w / 2, 0, zt, y, y + d, doors, holes, back=door == 'open')
    for h in holes:
        recess(out, m, h, y, .18, m)
        strip(out, m, h, .02, .07, y, -1, .018)
    for x0, x1 in ((-w / 2, -.80), (.80, w / 2)) if door else ((-w / 2, w / 2),):
        bx(st, foot, x0, x1, y - .035, y + .02, 0, dado)
        bx(st, foot, x0, x1, y - .06, y + .02, dado, dado + .06)
    if door:
        strip(out, RED, doors[0], .0, .16, y, -1, .05, foot=False)
        strip(out, OCHRE, doors[0], .17, .21, y, -1, .035, foot=False)
    if door == 'shut':
        leaves(st, 0, 0, 1.22, 1.75, .62, y + .12)


def leaves(st, cx, z0, w, spring, rise, y, m=TEAK):
    """A pair of plank doors with ledges and copper studs, filling an arched opening."""
    out = chisel(st, False)
    plate(out, m, opening(cx, z0, w, spring, rise), y)
    for x0, x1 in ((cx - w / 2 + .03, cx - .02), (cx + .02, cx + w / 2 - .03)):
        for h in (.12, .48, .84):
            bx(st, m, x0, x1, y - .035, y, z0 + spring * h - .05, z0 + spring * h + .05)
        for x in (x0 + .05, x1 - .05):
            bx(st, m, x - .04, x + .04, y - .025, y, z0 + .04, z0 + spring)
    bx(st, m, cx - .035, cx + .035, y - .05, y, z0, z0 + spring + rise * .93)
    st.turn([(.05, 0), (.045, .02), (.0002, .03)], (cx + .16, y - .035, z0 + spring * .52), SLOT[COPPER], 8, up=(0, -1, 0))


def slab(st, w, y0, y1, zt, m=LIME, top=.38):
    bx(st, m, -w / 2, w / 2, y0, y1, zt, zt + top, True)


def outer_wall(st, w, y, z0, z1, m=LIME, window=True):
    """The plain back of a range: a small high window, a string course and a coping."""
    out = chisel(st)
    hole = [opening(0, z0 + (z1 - z0) * .52, .62, z0 + (z1 - z0) * .52 + .62, .30)] if window else []
    wall(out, m, -w / 2, w / 2, z0, z1, y, y - .3, (), hole, back=False)
    for h in hole:
        plate(out, SLATE, h, y - .28)
        for x in (-.15, .15):
            bx(st, TEAK, x - .02, x + .02, y - .2, y - .16, h[0][1], h[0][1] + .9)
        strip(out, RED, h, .0, .09, y, 1, .04)
    for z, d in ((z0, .06), (z1 - .16, .07)):
        bx(st, RED, -w / 2, w / 2, y - .02, y + d, z, z + (.45 if z == z0 else .16))


# ---------------------------------------------------------------- cut stone: the arcades themselves

A_SPRING, A_RISE, A_TOP = 2.46, 1.40, 4.38                          # audience court: eave 5.4, tips of the merlons 6.9 (photographs of 1858)
A_HEAD = PART['5a']['top'] - AF                                     # tips above the floor of the rooms


def audience_bay(st, kind, deep):
    """Court of public audience: a carved front, an open hall, and behind it a second room. Its foot is the floor of the rooms."""
    w, y = AB, .46
    arcade(st, w, 0, A_SPRING, A_RISE, A_TOP, .30, .34, .27, PALE, RED, rose=(OCHRE, RED))
    eaves(st, w, -.30, A_TOP, RED, PALE)
    zr = A_TOP + .38
    parapet(st, w, -.30, zr, A_HEAD - zr - .70, .70, RED, PALE, 5, WHITE)
    st.move(0, Matrix.Translation((0, y, 0)))
    st.prism([(.02, -1.07), (-.10, -1.07), (-.10, -.86), (-.06, -.82), (-.06, -.30), (-.10, -.24), (-.13, -.14), (-.13, -.02), (-.10, 0.004), (.10, .004)], -w / 2, w / 2, SLOT[RED], True)
    back = AD if deep else AD / 2
    slab(st, w, .20, back, A_TOP)
    bx(st, LIME, -w / 2, w / 2, back - .32, back, zr, zr + .55)
    back_wall(st, w, 4.35, A_TOP, .45, .95, {'open': 'open', 'shut': 'shut', 'niche': None}[kind], ((-1.42, 1.35, .62, .95), (1.42, 1.35, .62, .95)) if kind != 'niche' else ((-1.3, 1.3, .7, 1.1), (0, 1.3, .9, 1.5), (1.3, 1.3, .7, 1.1)))
    if deep:
        outer_wall(st, w, back, -AF + SZ, zr)
        if kind == 'open':                                          # what one sees through the door: a white room and a second lamp niche
            back_wall(st, w, 9.4, A_TOP, .3, .95, None, ((0, 1.3, .8, 1.2),))


def audience_strip(st):
    """One metre of plain wall between the last arch and a gate or corner. Stretched to fit."""
    zr = A_TOP + .38
    bx(st, PALE, -.5, .5, .16, .80, 0, A_TOP, True)
    eaves(st, 1., .16, A_TOP, RED, PALE, 1)
    parapet(st, 1., .16, zr, A_HEAD - zr - .70, .70, RED, PALE, 1, WHITE)
    st.prism([(.02, -1.07), (-.10, -1.07), (-.10, -.86), (-.06, -.82), (-.06, -.30), (-.10, -.24), (-.13, -.14), (-.13, -.02), (-.10, 0.004), (.20, .004)], -.5, .5, SLOT[RED], True)
    slab(st, 1., .20, AD / 2, A_TOP)
    bx(st, LIME, -.5, .5, .70, AD / 2, 0, A_TOP, True)


SQ_TOP = PART['3b']['top']


def guard_back(st):
    """The second room behind the arcades of the great square, seen from the roofs and from the gardens outside."""
    outer_wall(st, RB, SD, -.2, 5.30)
    slab(st, RB, 5.0, SD, 4.95, top=.36)
    bx(st, LIME, -RB / 2, RB / 2, SD - .32, SD, 5.31, 5.85)


def guard_strip(st):
    bx(st, PALE, -.5, .5, .16, .80, 0, 5.12, True)
    eaves(st, 1., .14, 5.13, RED, PALE, 1)
    bx(st, PALE, -.5, .5, .24, .72, 5.5, 5.93, True)
    bx(st, LIME, -.5, .5, .70, SD / 2, 0, 5.12, True)
    slab(st, 1., .20, SD / 2, 5.13, top=.36)
    merlon(st, 0, .35, .60, 5.92, .8, .69, RED)


STREET_TOP = PART['19a']['top']
W_SPRING, W_RISE, W_TOP = WALKH + 2.02, 1.22, 5.16


def street_bay(st, kind):
    """The streets: a raised walk 1.5 gaz wide with a low room under it, and a row of arches on the walk (Bernier 1663).
    kind: shop, cloth, office, screen or shut, for what stands in the arch."""
    w = AB
    arcade(st, w, WALKH, W_SPRING, W_RISE, W_TOP, .30, .33, .25, PALE, RED, rose=(OCHRE, RED))
    eaves(st, w, -.28, W_TOP, RED, PALE)
    zr = W_TOP + .38
    parapet(st, w, -.28, zr, STREET_TOP - zr - .56, .56, RED, PALE, 5)
    st.move(0, Matrix.Translation((0, .44, 0)))
    out, y0 = chisel(st), -WALK
    low = opening(0, .16, 1.05, .74, .42)
    wall(out, RED, -w / 2, w / 2, 0, WALKH - .12, y0, y0 + .32, (), [low], back=False)
    strip(out, PALE, low, .0, .11, y0, -1, .035)
    recess(out, LIME, low, y0 + .32, 1.4, LIME)
    bx(st, PALE, -w / 2 - .26, -w / 2 + .26, y0 - .05, y0 + .02, 0, WALKH - .12)
    bx(st, RED, -w / 2, w / 2, y0 - .03, y0 + .02, 0, .14)
    st.prism([(y0 + .05, WALKH - .13), (y0 - .05, WALKH - .13), (y0 - .10, WALKH - .08), (y0 - .10, WALKH - .01), (y0 - .09, WALKH), (4.4, WALKH), (4.4, WALKH - .13)], -w / 2, w / 2, SLOT[FLAG], True)
    slab(st, w, .20, SA, W_TOP)
    bx(st, LIME, -w / 2, w / 2, SA - .3, SA, zr, zr + .45)
    outer_wall(st, w, SA, 0, zr)
    first = len(st.v)
    back_wall(st, w, 4.2, W_TOP - WALKH, .3, .8, 'shut' if kind in ('office', 'screen', 'shut') else None, ((-1.4, 1.3, .6, .9), (1.4, 1.3, .6, .9)) if kind != 'shop' else ())
    st.move(first, Matrix.Translation((0, 0, WALKH)))
    bx(st, LIME, -w / 2 - .12, -w / 2 + .12, .78, 4.2, WALKH, W_TOP, True)
    z = WALKH
    rng = random.Random(kind)
    if kind in ('shop', 'cloth'):                                   # shelves along the back, a low platform to sit and sell on
        for h in (.75, 1.35, 1.95):
            bx(st, TEAK, -1.7, 1.7, 3.72, 4.18, z + h, z + h + .05)
        for x in (-1.7, -.57, .57, 1.7):
            bx(st, TEAK, x - .04, x + .04, 3.75, 4.18, z, z + 2.35)
        bx(st, TEAK, -1.55, 1.55, .95, 2.5, z, z + .34)
        bx(st, RUG, -1.45, 1.45, 1.0, 2.4, z + .34, z + .36)
        for h in (.80, 1.40, 2.0):
            x = -1.58
            while x < 1.45:
                a = rng.uniform(.16, .30)
                if kind == 'cloth':                                 # folded cloth, three or four to a pile
                    for i in range(rng.randrange(2, 5)):
                        bx(st, rng.choice(SILK), x, x + a, 3.80, 4.10, z + h + i * .085, z + h + i * .085 + .078)
                else:                                               # jars of copper and glazed clay
                    r = a * .42
                    st.turn([(r * .5, 0), (r, a * .5), (r * .95, a * .9), (r * .45, a * 1.25), (r * .6, a * 1.4), (.0002, a * 1.4)], (x + r, 3.95, z + h), SLOT[rng.choice([COPPER, COPPER, OCHRE, SILK[2], SILK[5], LIME])], 10)
                x += a + rng.uniform(.03, .14)
        for i in range(5):
            x = -1.2 + i * .56
            if kind == 'cloth':
                bx(st, rng.choice(SILK), x, x + .44, 1.15, 1.75, z + .36, z + rng.uniform(.44, .62))
            else:
                st.turn([(.0002, 0), (.19, .01), (.27, .11), (.25, .12), (.0002, .06)], (x + .2, 1.4, z + .36), SLOT[rng.choice([COPPER, OCHRE])], 14)
    elif kind == 'office':                                          # clerks of the market dues: a carpet, a bolster, a sloping desk
        bx(st, TEAK, -1.6, 1.6, 1.2, 3.3, z, z + .28)
        bx(st, RUG, -1.5, 1.5, 1.25, 3.2, z + .28, z + .30)
        st.turn([(.0002, 0), (.17, .02), (.19, .1), (.19, 1.2), (.17, 1.28), (.0002, 1.3)], (-.65, 2.95, z + .48), SLOT[SILK[0]], 12, up=(1, 0, 0))
        st.prism([(1.55, z + .30), (2.0, z + .30), (2.0, z + .62), (1.55, z + .50)], -.4, .4, SLOT[TEAK])
        bx(st, LIME, -.3, .1, 1.62, 1.9, z + .53, z + .60)
        for x in (.75, 1.05):
            bx(st, rng.choice(SILK), x, x + .24, 2.4, 2.75, z + .30, z + rng.uniform(.4, .6))
    elif kind in ('screen', 'shut'):                                # closed arches (Bernier): timber below, a lattice above
        y = .52
        bx(st, TEAK, -1.72, 1.72, y, y + .07, z + 2.0, z + 2.14)
        if kind == 'shut':
            for i in range(4):
                x = -1.72 + i * .86
                bx(st, TEAK, x + .02, x + .84, y + .01, y + .06, z, z + 2.0)
                for h0, h1 in ((.12, .82), (.98, 1.88)):
                    P3['panel'](st, x + .10, z + h0, x + .76, z + h1, y + .01, -1, SLOT[TEAK], .05, .02)
        else:
            bx(st, RED, -1.72, 1.72, y - .05, y + .15, z, z + .85)
            P3['panel'](st, -1.55, z + .1, 1.55, z + .75, y - .05, -1, SLOT[RED], .06, .02)
            for i in range(15):
                x = -1.68 + i * .24
                bx(st, TEAK, x - .018, x + .018, y + .02, y + .05, z + .85, z + 2.0)
            for i in range(5):
                bx(st, TEAK, -1.7, 1.7, y + .025, y + .045, z + 1.0 + i * .21, z + 1.03 + i * .21)
        for i in range(-6, 7):
            top = 1.95 + 1.15 * math.sqrt(max(0, 1 - (i * .26 / 1.7) ** 2))
            bx(st, TEAK, i * .26 - .016, i * .26 + .016, y + .02, y + .05, z + 2.1, z + top)
        for h in (2.4, 2.68, 2.96):
            a = 1.62 * math.sqrt(max(0, 1 - ((h - 2.0) / 1.2) ** 2))
            bx(st, TEAK, -a, a, y + .025, y + .045, z + h, z + h + .03)


def street_strip(st):
    """One metre of plain wall with the walk before it."""
    zr = W_TOP + .38
    bx(st, PALE, -.5, .5, .16, .80, WALKH, W_TOP, True)
    eaves(st, 1., .16, W_TOP, RED, PALE, 1)
    parapet(st, 1., .16, zr, STREET_TOP - zr - .56, .56, RED, PALE, 1)
    y0 = -WALK
    st.prism([(y0, 0), (y0, WALKH - .13), (y0 - .05, WALKH - .13), (y0 - .10, WALKH - .08), (y0 - .10, WALKH - .01), (y0 - .09, WALKH), (4.4, WALKH), (4.4, 0)], -.5, .5, SLOT[RED], True)
    bx(st, LIME, -.5, .5, .70, SA, 0, W_TOP, True)
    slab(st, 1., .20, SA, W_TOP)
    bx(st, LIME, -.5, .5, SA - .3, SA, zr, zr + .45)


P_SPRING, P_RISE, P_TOP = 2.28, 1.28, 3.92
P_HEAD = PART['9b']['top'] - .4


def private_bay(st, kind):
    """Court of private audience: red stone under polished white plaster, painted and gilt, on baluster columns, 5 gaz deep."""
    w = AB
    arcade(st, w, 0, P_SPRING, P_RISE, P_TOP, .21, .21, .19, PEARL, PEARL, True, (VINES, GOLD))
    eaves(st, w, -.21, P_TOP, PEARL, PEARL, 3, .85)
    zr, a, yf = P_TOP + .38, w / 2, -.21
    band = P_HEAD - zr - .42
    st.prism([(yf + .06, zr), (.12, zr), (.12, zr + band), (yf + .06, zr + band)], -a, a, SLOT[PEARL], True)
    for i in range(5):                                              # painted panels in the parapet, gilt knobs on top
        x = (i + .5) * w / 5 - a
        P3['panel'](st, x - .31, zr + .09, x + .31, zr + band - .10, yf + .06, -1, SLOT[PEARL], .03, .012)
        chisel(st)(VINES, [(x - .25, yf + .052, zr + .15), (x + .25, yf + .052, zr + .15), (x + .25, yf + .052, zr + band - .16), (x - .25, yf + .052, zr + band - .16)])
        st.turn([(.10, 0), (.05, .03), (.11, .12), (.115, .18), (.06, .27), (.02, .32), (.03, .35), (.0002, .42)], (x, -.03, zr + band + .02), SLOT[GOLD], 10)
    st.prism([(yf + .06, zr + band - .06), (yf + .01, zr + band - .03), (yf + .01, zr + band + .02), (.17, zr + band + .02), (.17, zr + band - .03), (.12, zr + band - .06)], -a, a, SLOT[PEARL])
    st.move(0, Matrix.Translation((0, .36, 0)))
    st.prism([(.02, -.4), (-.05, -.4), (-.05, -.10), (-.08, -.07), (-.08, .004), (.10, .004)], -a, a, SLOT[RED], True)
    slab(st, w, .16, QD, P_TOP)
    bx(st, PEARL, -a, a, QD - .22, QD, zr, zr + .5)
    out = chisel(st)
    y = QD - .45
    if kind == 'door':                                              # the way out: north to the garden side, south to the private rooms
        d = opening(0, 0, 2.2, 1.95, .85, 7)
        wall(out, PEARL, -a, a, 0, P_TOP, y, QD, [d])
        for yy, s in ((y, -1), (QD, 1)):
            strip(out, VINES, d, .06, .22, yy, s, .03, foot=False)
            strip(out, GOLD, d, .0, .05, yy, s, .035, foot=False)
    else:
        rows = ((1.25, .42, .62), (2.05, .42, .62)) if kind == 'china' else ((1.2, .8, 1.35),)
        holes = [opening(x, z, wd, z + h * .6, h * .4, 5) for z, wd, h in rows for x in ((-1.4, -.7, 0, .7, 1.4) if kind == 'china' else (-1.15, 0, 1.15))]
        wall(out, PEARL, -a, a, 0, P_TOP, y, QD, (), holes, back=False)
        rng = random.Random(7)
        for h in holes:
            recess(out, PEARL, h, y, .2, PEARL)
            strip(out, GOLD, h, .015, .04, y, -1, .012)
            if kind == 'china' and rng.random() < .8:               # glass and porcelain in the niches
                x, z, r = (h[0][0] + h[-1][0]) / 2, h[0][1], rng.uniform(.06, .09)
                st.turn([(r * .5, 0), (r, r * 1.2), (r * .8, r * 2.2), (r * .3, r * 2.9), (r * .45, r * 3.6), (.0002, r * 3.6)], (x, y + .09, z), SLOT[rng.choice([SILK[2], SILK[5], WHITE, COPPER, SILK[7]])], 10)
        P3['panel'](st, -a + .1, .12, a - .1, 1.0, y, -1, SLOT[PEARL], .05, .02)
        out(VINES, [(-a + .22, y - .012, .24), (a - .22, y - .012, .24), (a - .22, y - .012, .88), (-a + .22, y - .012, .88)])
        bx(st, GOLD, -a, a, y - .03, y + .01, 1.06, 1.09)
        wall(out, PEARL, -a, a, -.4, zr, QD, QD - .05, back=False)
    for z in (0, .15) if kind == 'door' else (0,):                  # painted frieze under the ceiling
        out(VINES, [(-a, y - .01, P_TOP - .42), (a, y - .01, P_TOP - .42), (a, y - .01, P_TOP - .12), (-a, y - .01, P_TOP - .12)])
    bx(st, GOLD, -a, a, y - .03, y + .01, P_TOP - .47, P_TOP - .44)


PLAIN_TOP = PART['28']['top']
PLAIN_ROOF = PLAIN_TOP - .9


def plain_bay(st, kind, depth, m=LIME):
    """Working courts: pointed arches in plastered brick, no carving. kind: open, door or window. Stands on the ground of its court."""
    w, out = AB, chisel(st)
    zt = PLAIN_ROOF - .38
    if kind == 'open':
        d = opening(0, 0, 3.1, 2.35, 1.35)
        wall(out, m, -w / 2, w / 2, 0, zt, .1, .6, [d])
        strip(out, m, d, .0, .14, .1, -1, .04, foot=False)
        P3['panel'](st, -w / 2 + .12, zt - .52, w / 2 - .12, zt - .16, .1, -1, SLOT[m], .04, .02)
        bx(st, RED, -w / 2 - .52, -w / 2 + .52, .05, .66, 0, .5)
        bx(st, LIME, -w / 2, w / 2, depth - .45, depth, 0, zt, True)
        bx(st, LOAM, -w / 2, w / 2, depth - .47, depth - .44, 0, 1.1)
    elif kind == 'door':
        d = opening(0, 0, 1.6, 2.0, .75)
        wall(out, m, -w / 2, w / 2, 0, zt, .1, .6, [d])
        strip(out, RED, d, .0, .15, .1, -1, .05, foot=False)
        leaves(st, 0, 0, 1.6, 2.0, .75, .34)
        big = opening(0, .55, 3.2, 2.5, 1.35)
        strip(out, m, big, .0, .12, .1, -1, .05, foot=False)
        bx(st, RED, -w / 2, -.95, .06, .12, 0, .5)
        bx(st, RED, .95, w / 2, .06, .12, 0, .5)
    else:
        hole = opening(0, 1.3, 1.3, 2.35, .6)
        wall(out, m, -w / 2, w / 2, 0, zt, .1, .6, (), [hole], back=False)
        plate(out, SLATE, hole, .45)
        strip(out, RED, hole, .0, .12, .1, -1, .05)
        for i in range(-2, 3):
            bx(st, TEAK, i * .24 - .02, i * .24 + .02, .28, .32, 1.3, 2.9)
        bx(st, TEAK, -.65, .65, .27, .33, 1.85, 1.9)
        bx(st, RED, -w / 2, w / 2, .06, .12, 0, .5)
    slab(st, w, .1, depth, zt)
    st.prism([(.1, zt - .06), (-.42, zt - .16), (-.42, zt - .10), (.1, zt + .08)], -w / 2, w / 2, SLOT[RED])
    for i in range(4):
        x = -w / 2 + (i + .5) * w / 4
        st.prism([(.1, zt - .46), (-.02, zt - .44), (-.10, zt - .28), (-.32, zt - .20), (-.32, zt - .13), (.1, zt - .05)], x - .05, x + .05, SLOT[RED])
    bx(st, m, -w / 2, w / 2, .1, .38, PLAIN_ROOF, PLAIN_TOP - .08, True)
    bx(st, RED, -w / 2, w / 2, .06, .42, PLAIN_TOP - .08, PLAIN_TOP)
    bx(st, m, -w / 2, w / 2, depth - .28, depth, PLAIN_ROOF, PLAIN_TOP - .3, True)
    outer_wall(st, w, depth, -.5, PLAIN_ROOF, window=kind != 'open')


def cut_everything(b):
    for kind in ('open', 'shut', 'niche'):
        cut(b, f'Court audience bay, {kind}', lambda st: audience_bay(st, kind, True))
    for kind in ('shut', 'niche'):
        cut(b, f'Court audience bay, {kind}, single', lambda st: audience_bay(st, kind, False))

    def last(st):
        arcade(st, AB, 0, A_SPRING, A_RISE, A_TOP, .30, .34, .27, PALE, RED, only_pier=True)
        st.move(0, Matrix.Translation((0, .46, 0)))
    cut(b, 'Court audience pier', last)
    cut(b, 'Court audience strip', audience_strip)
    cut(b, 'Court guard back', guard_back)
    cut(b, 'Court guard strip', guard_strip)
    for kind in ('shop', 'cloth', 'office', 'screen', 'shut'):
        cut(b, f'Court street bay, {kind}', lambda st: street_bay(st, kind))

    def last(st):
        arcade(st, AB, WALKH, W_SPRING, W_RISE, W_TOP, .30, .33, .25, PALE, RED, only_pier=True)
        st.move(0, Matrix.Translation((0, .44, 0)))
        bx(st, LIME, -.12, .12, .78, 4.2, WALKH, W_TOP, True)
    cut(b, 'Court street pier', last)
    cut(b, 'Court street strip', street_strip)
    for kind in ('china', 'niche', 'door'):
        cut(b, f'Court private bay, {kind}', lambda st: private_bay(st, kind))

    def last(st):
        arcade(st, AB, 0, P_SPRING, P_RISE, P_TOP, .21, .21, .19, PEARL, PEARL, True, only_pier=True)
        st.move(0, Matrix.Translation((0, .36, 0)))
    cut(b, 'Court private pier', last)
    for kind in ('open', 'door', 'window'):
        cut(b, f'Court store bay, {kind}', lambda st: plain_bay(st, kind, RD8))
        cut(b, f'Court kitchen bay, {kind}', lambda st: plain_bay(st, kind, RD7))


# ---------------------------------------------------------------- arcades in place

def arcades(b):
    col, part = 'Courts/Great square', '3b'
    z = SZ + .2
    doors = []                                                      # places of the back walls, for doors and racks

    def ready(p, q, back=True):
        """A run of the ready arcade, its pier bases on the line p to q."""
        ln = Line(p, q)
        n = int(ln.L / RB + .01)
        rest = ln.L - n * RB
        c, d = ln.at(rest / 2, .49), ln.at(ln.L - rest / 2, .49)
        b.arcade(c, d, z, col, part, 'B')
        for i in range(n):
            t = rest / 2 + (i + .5) * RB
            doors.append((*ln.at(t, .49), ln.r))
            if back:
                place(b, 'Court guard back', *ln.at(t), z, ln.r, col, part, 'B')
        if rest > .05:
            for t in (rest / 4, ln.L - rest / 4):
                place(b, 'Court guard strip', *ln.at(t), z, ln.r, col, part, 'B', sx=rest / 2)
                if back:
                    b.mesh('Court guard back')
                    place(b, 'Court guard back', *ln.at(t), z, ln.r, col, part, 'B', sx=rest / 2 / RB)
    porch = 3.2                                                     # half width of the captains' porches
    for s in (-1, 1):
        for x0, x1 in ((SX0, CX - GH), (CX + GH, SX1)):             # north and south sides, a porch in the middle of each run
            c = (x0 + x1) / 2
            for a, e in ((x0, c - porch), (c + porch, x1)):
                ready((a, s * SY), (e, s * SY)) if s > 0 else ready((e, -SY), (a, -SY))
            place(b, 'Court captain porch', c, s * SY, z, 0 if s > 0 else math.pi, col, part, 'D')
        c = s * (PY + SY) / 2
        for a, e in ((min(s * PY, s * SY), c - porch), (c + porch, max(s * PY, s * SY))):
            ready((SX0, a), (SX0, e))                               # west side, looks east
        place(b, 'Court captain porch', SX0, c, z, math.pi / 2, col, part, 'D')
        for a, e in ((s * HY, s * (WGY - 4.85)), (s * (WGY + 4.85), s * SY)):       # east side, shares its strip with 5a
            a, e = sorted((a, e))
            ready((SX1, e), (SX1, a), False)
        place(b, 'Court small gate', (SX1 + AX0) / 2, s * WGY, SZ, math.pi / 2, 'Courts/Audience court', '5a', 'B' if s > 0 else 'D')
    # the audience court
    col, part, z = 'Courts/Audience court', '5a', AF

    def deep(i, n): return 'Court audience bay, ' + ('open', 'shut', 'niche', 'shut')[i % 4 if i < n / 2 else (n - 1 - i) % 4]
    def single(i, n): return f'Court audience bay, {("niche", "shut")[i % 2]}, single'
    more = dict(end='Court audience pier', plain='Court audience strip')
    spots = {'north': [], 'south': [], 'west': [], 'east': []}
    for s, side in ((-1, 'south'), (1, 'north')):
        for x0, x1 in ((AX0, AGX - 6.5 * G), (AGX + 6.5 * G, AX1)):
            p, q = ((x0, s * AY), (x1, s * AY))
            spots[side] += row(b, *((p, q) if s > 0 else (q, p)), deep, z, col, part, 'B', **more)
        place(b, 'Court audience gate', AGX, s * (AY + AD / 2), AZ, 0 if s > 0 else math.pi, col, part, 'B')
        for a, e in ((s * HY, s * (WGY - 4.85)), (s * (WGY + 4.85), s * AY)):
            a, e = sorted((a, e))
            spots['west'] += row(b, (AX0, a), (AX0, e), single, z, col, part, 'B', **more)
        parts = ((RY, NEY - 3.5 * G), (NEY + 3.5 * G, AY)) if s > 0 else ((RY, AY),)
        for a, e in parts:
            a, e = sorted((s * a, s * e))
            spots['east'] += row(b, (AX1, e), (AX1, a), single, z, col, part, 'B', **more)
    place(b, 'Court lesser door', (AX1 + AXE) / 2, NEY, AZ, -math.pi / 2, col, part, 'C')
    # the streets
    def busy(kinds): return lambda i, n: 'Court street bay, ' + kinds[(i * 7 + n) % len(kinds)]
    walks = {}
    for part, gates, y0, y1, col in (('19', SGATES, S0, S1, 'Courts/South street'), ('20', NGATES, N0, N1, 'Courts/North street')):
        edges = [y0] + [y + d for y in sorted(gates) for d in (-GW / 2, GW / 2)] + [y1]
        for j, (a, e) in enumerate(zip(edges[::2], edges[1::2])):
            stable = part == '20' and a > STABLES[0] - GW and e < STABLES[1] + GW
            for s, side in ((-1, 'a'), (1, 'b')):
                x = CX + s * 20 * G
                p, q = ((x, a), (x, e)) if s < 0 else ((x, e), (x, a))
                if e - a < 3:
                    continue
                if stable:
                    walks[part, j, s] = (stables(b, p, q, part + side, col), True)
                else:
                    kinds = ('shop', 'shut', 'cloth', 'office', 'screen', 'shop', 'cloth') if (j + (s > 0)) % 2 else ('shut', 'cloth', 'office', 'screen', 'shop', 'shut', 'cloth', 'office')
                    walks[part, j, s] = (row(b, p, q, busy(kinds), SZ, col, part + side, 'B', end='Court street pier', plain='Court street strip'), False)
    # the private court: china niches and painted panels by turns, a door in the middle of the north and south sides
    col, z = 'Courts/Private court', QZ + .4
    inside = QX0 + QD
    for s in (-1, 1):
        p, q = (inside, QM + s * ((QY1 - QY0) / 2 - QD)), (QX1, QM + s * ((QY1 - QY0) / 2 - QD))
        row(b, *((p, q) if s > 0 else (q, p)), lambda i, n: 'Court private bay, ' + ('door' if i == n // 2 else ('niche', 'china')[(i + n // 2) % 2]), z, col, '9b', 'B', end='Court private pier')
        a, e = sorted((QM + s * 5 * G, QM + s * ((QY1 - QY0) / 2 - QD)))
        row(b, (inside, a), (inside, e), lambda i, n: 'Court private bay, ' + ('china', 'niche')[i % 2], z, col, '9b', 'B', end='Court private pier')
    return doors, spots, walks


def stables(b, p, q, part, col):
    """The royal stables of the north street (Waris): the ready arcade at ground level, so that horses can go in, with stores behind."""
    ln = Line(p, q)
    n = int(ln.L / RB + .01)
    rest, z = ln.L - n * RB, SZ - .06
    b.arcade(ln.at(rest / 2, .49), ln.at(ln.L - rest / 2, .49), z, col, part, 'B')
    out = []
    for i in range(n):
        out.append((*ln.at(rest / 2 + (i + .5) * RB), ln.r))
        place(b, 'Court stable back', *out[-1][:2], z, ln.r, col, part, 'B')
    for t in (rest / 4, ln.L - rest / 4) if rest > .05 else ():
        place(b, 'Court guard strip', *ln.at(t), z, ln.r, col, part, 'B', sx=rest / 2)
        place(b, 'Court stable back', *ln.at(t), z, ln.r, col, part, 'B', sx=rest / 2 / RB)
    return out


def corners(b):
    """Square blocks where two ranges meet, with a kiosk on top."""
    def block(name, x0, x1, y0, y1, z0, zr, top, col, part, kiosk, m=LIME, sure='B'):
        with b.unit('Court corner ' + name) as k:
            bk(k, m, x0, x1, y0, y1, z0, zr)
            bk(k, RED, x0 - .06, x1 + .06, y0 - .06, y1 + .06, zr - .16, zr)
            for xa, xb, ya, yb in ((x0, x1, y0, y0 + .3), (x0, x1, y1 - .3, y1), (x0, x0 + .3, y0 + .3, y1 - .3), (x1 - .3, x1, y0 + .3, y1 - .3)):
                bk(k, m, xa, xb, ya, yb, zr, top)
        b.put('Court corner ' + name, col=col, part=part, sure=sure)
        if kiosk:
            b.put(kiosk, (x0 + x1) / 2, (y0 + y1) / 2, zr, 0, col=col, part=part, sure='D')
    z, zr = SZ, SZ + 5.7
    for s, n in ((-1, 'south'), (1, 'north')):
        y0, y1 = sorted((s * SY, s * (SY + SD)))
        block(f'square {n}-west', SX0 - SD, SX0, y0, y1, z, zr, zr + .55, 'Courts/Great square', '3b', 'Court kiosk')
        y0, y1 = sorted((s * SY, s * (AY + AD)))
        block(f'square {n}-east', SX1, AX0, y0, y1, z, zr, zr + .55, 'Courts/Great square', '3b', 'Court kiosk')
        y0, y1 = sorted((s * AY, s * (AY + AD)))
        block(f'audience {n}-east', AX1, AXE, y0, y1, z, AF + A_TOP + .38, AF + A_TOP + .93, 'Courts/Audience court', '5a', 'Court kiosk small')
        y0, y1 = sorted((s * AY, s * RY))                           # the east range is a metre and a half deeper than one room
        parts = ((RY, NEY - 3.5 * G), (NEY + 3.5 * G, AY)) if s > 0 else ((-AY, -RY),)
        for i, (y0, y1) in enumerate(parts):
            block(f'audience {n}-east back {i}', AX1 + AD / 2, AXE, y0, y1, z, AF + A_TOP + .38, AF + A_TOP + .93, 'Courts/Audience court', '5a', None)
        y0, y1 = (QY0, QY0 + QD) if s < 0 else (QY1 - QD, QY1)
        block(f'private {n}', QX0, QX0 + QD, y0, y1, QZ, QZ + .4 + P_TOP + .38, QZ + .4 + P_TOP + .88, 'Courts/Private court', '9b', 'Court white kiosk')
    for s, n in ((-1, 'west'), (1, 'east')):                        # the north street ends at its triple gate
        x0, x1 = sorted((CX + s * GH, CX + s * (20 * G + SA)))
        block(f'north street {n}', x0, x1, N1, N1 + .5, SZ, SZ + STREET_TOP - .5, SZ + STREET_TOP, 'Courts/North street', '20', None, sure='C')


# ---------------------------------------------------------------- gates and other large pieces, drawn with the kit

def skirt(k, m, x0, x1, y0, y1, z, reach, drop=.22, brackets=.95, bm=None):
    """A sloping stone eave round all four sides of a block, on brackets."""
    def ring(d, h): return [(x0 - d, y0 - d, h), (x1 + d, y0 - d, h), (x1 + d, y1 + d, h), (x0 - d, y1 + d, h)]
    rings = [ring(-.05, z), ring(reach, z - drop), ring(reach, z - drop + .07), ring(-.05, z + .24)]
    for a, c in zip(rings, rings[1:]):
        for i in range(4):
            k.face(m, a[i], a[(i + 1) % 4], c[(i + 1) % 4], c[i])
    if not brackets:
        return
    for (ax, ay), (cx, cy), (nx, ny) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
        n = max(2, round(math.dist((ax, ay), (cx, cy)) / brackets))
        for i in range(n):
            t = (i + .5) / n
            x, y = ax + (cx - ax) * t, ay + (cy - ay) * t
            side = [(0, -.62), (.08, -.60), (.14, -.44), (.34, -.36), (.44, -.24), (.72 * reach, -.16), (.74 * reach, -.06), (0, .06)]
            pts = [[(x + nx * d + ny * e, y + ny * d - nx * e, z + h) for d, h in side] for e in (-.07, .07)]
            for a, c in zip(pts[0], pts[0][1:]):
                pass
            for i0 in range(len(side)):
                j0 = (i0 + 1) % len(side)
                k.face(bm or m, pts[0][i0], pts[0][j0], pts[1][j0], pts[1][i0])
            for p in pts:
                for i0 in range(1, len(side) - 1):
                    k.face(bm or m, p[0], p[i0], p[i0 + 1])


def rosette(k, x, y, z, r, way, petal=WHITE, eye=GOLD, n=12):
    """A raised rosette on a wall: two rows of folded petals round a boss."""
    for size, lift, turn in ((1., .02, 0), (.62, .045, .5)):
        for i in range(n):
            a = (i + turn) * math.tau / n
            def at(rad, t, d): return x + rad * r * size * math.cos(a + t), y + way * (lift + d), z + rad * r * size * math.sin(a + t)
            w = math.pi / n * .9
            mid_ = at(.6, 0, .03)
            for p, q in ((at(.2, 0, 0), at(.66, -w, -.01)), (at(.66, -w, -.01), at(1, 0, -.012)), (at(1, 0, -.012), at(.66, w, -.01)), (at(.66, w, -.01), at(.2, 0, 0))):
                k.face(petal, p, q, mid_)
    for i in range(8):
        a, c = i * math.tau / 8, (i + 1) * math.tau / 8
        k.face(eye, (x + .2 * r * math.cos(a), y + way * .06, z + .2 * r * math.sin(a)), (x + .2 * r * math.cos(c), y + way * .06, z + .2 * r * math.sin(c)), (x, y + way * .10, z))


def tendril(k, loop, y, way, m, d=.46, low=.6, gap=.27, leaf=.17):
    """An inlaid stem that follows an arch d outside it, from low above its spring to the crown, with leaves by turns on both sides."""
    line = P3['inset'](loop, -d)[1:-1]
    base, f = loop[1][1] + low, y + way * .012
    line = [q for q in line if q[1] > base]
    pts, walk = [], 0.
    for (ax, az), (cx, cz) in zip(line, line[1:]):                  # stem, and points at equal distances along it
        L = math.hypot(cx - ax, cz - az)
        if L < 1e-6:
            continue
        ux, uz = (cx - ax) / L, (cz - az) / L
        k.face(m, (ax - uz * .016, f, az + ux * .016), (cx - uz * .016, f, cz + ux * .016), (cx + uz * .016, f, cz - ux * .016), (ax + uz * .016, f, az - ux * .016))
        while walk < L:
            pts.append((ax + ux * walk, az + uz * walk, ux, uz))
            walk += gap
        walk -= L
    crown_x = (loop[0][0] + loop[-1][0]) / 2
    for i, (x, z, ux, uz) in enumerate(pts):
        up = 1 if x < crown_x else -1                               # leaves point to the crown from both feet
        s = 1 if i % 2 else -1
        dx, dz = ux * up * .72 - uz * s * .70, uz * up * .72 + ux * s * .70
        nx, nz = -dz, dx
        k.face(m, (x, f, z), (x + dx * leaf * .5 + nx * leaf * .26, f, z + dz * leaf * .5 + nz * leaf * .26), (x + dx * leaf, f, z + dz * leaf), (x + dx * leaf * .5 - nx * leaf * .26, f, z + dz * leaf * .5 - nz * leaf * .26))


def niche_panel(k, x, y, z, w, h, way, m, band, lobes=7):
    """A blind arched panel: a raised plate with an arch cut in it, edged with marble."""
    out = ink(k)
    loop = opening(x, z + .16, w - .42, z + h - .30 - (w - .42) * .55, (w - .42) * .55, lobes, 3)
    wall(out, m, x - w / 2, x + w / 2, z, z + h, y + way * .10, y - way * .02, (), [loop], back=False)
    strip(out, band, loop, .0, .05, y + way * .10, way, .02)
    box_ = P3['rect'](x - w / 2 + .03, z + .03, x + w / 2 - .03, z + h - .03)
    strip(out, band, box_, -.05, 0, y + way * .10, way, .02)


def lozenges(k, x0, x1, y, z, h, way, m, step=.42):
    """An inlaid row of upright diamonds between two fine lines."""
    n = max(1, round((x1 - x0) / step))
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n
        a, c, d = h * .30, h * .5, y + way * .012
        k.face(m, (x - a, d, z + c), (x, d, z + h * .12), (x + a, d, z + c), (x, d, z + h * .88))
    for zz in (z - .05, z + h):
        k.face(m, (x0, y + way * .012, zz), (x1, y + way * .012, zz), (x1, y + way * .012, zz + .05), (x0, y + way * .012, zz + .05))


def crown(k, m, x0, x1, y0, y1, z, h, pitch, inlay=None):
    """Merlons along all four sides of a roof."""
    for (ax, ay), (cx, cy), side in (((x0, y0), (x1, y0), False), ((x0, y1), (x1, y1), False), ((x0, y0), (x0, y1), True), ((x1, y0), (x1, y1), True)):
        L = math.dist((ax, ay), (cx, cy))
        n = max(2, round(L / pitch))
        for i in range(n):
            t = (i + .5) / n
            x, y = ax + (cx - ax) * t, ay + (cy - ay) * t
            k.batt(m, x, y, z, L / n * .98, h, .3, side)
            if inlay:
                for way in (-1, 1):
                    d = way * .158
                    p = [(-.13, .42), (0, .20), (.13, .42), (0, .70)]
                    k.face(inlay, *[(x + d, y + u, z + v * h) if side else (x + u, y + d, z + v * h) for u, v in p])


def shaft(k, x, y, z, h, r, m, band):
    """A slender eight-sided corner shaft with marble rings, ending in a bud above the parapet."""
    k.lat(m, x, y, z, [(r * 1.5, 0), (r * 1.5, .4), (r * 1.1, .5), (r, .6), (r, h - .8)], 8)
    for t in (.55, h * .33, h * .62, h - .85):
        k.lat(band, x, y, z + t, [(r, 0), (r * 1.18, .03), (r * 1.18, .12), (r, .15)], 8)
    k.lat(m, x, y, z + h - .8, [(r, 0), (r * 1.5, .08), (r * 1.5, .18), (r * .8, .25), (r * 1.35, .45), (r * 1.25, .62), (r * .5, .8), (.001, 1.)], 12)
    k.lat(GOLD, x, y, z + h + .12, [(r * .4, 0), (r * .16, .14), (r * .3, .22), (.001, .5)], 8)


def gate_leaves(k, cx, w, h, y, open_=1.42, m=TEAK):
    """Two tall plank leaves with iron bands and bosses, folded back into the passage."""
    for s in (-1, 1):
        i = len(k.F)
        a = w / 2
        k.box(m, a / 2, 0, 0, a, .10, h)
        for z in (.35, h * .36, h * .68, h - .25):
            k.box(SLATE, a / 2, -.06, z, a - .1, .03, .16)
            for j in range(5):
                k.lat(COPPER, a * (j + .5) / 5, -.075, z + .08, [(.045, -.03), (.05, 0), (.03, .03), (.001, .04)], 6)
        for j in range(1, 4):
            k.box(m, a * j / 4, -.06, 0, .05, .04, h)
        k.rot(i, cx + s * w / 2, y, math.pi / 2 + s * (math.pi / 2 - open_), 0)


def bangla(k, L, W, h, m, roof, finial=GOLD, n=3):
    """A small pavilion under a curved Bengal roof: slim columns, cusped arches, bent eaves. Stands on z = 0, long side along x."""
    out = ink(k)
    k.box(m, 0, 0, 0, L + .3, W + .3, .16)
    for sx in range(n + 1):
        for sy in (-1, 1):
            x, y = (sx / n - .5) * L, sy * W / 2
            k.lat(m, x, y, .16, [(.16, 0), (.16, .16), (.10, .24), (.085, h - .62), (.14, h - .50), (.15, h - .42)], 8)
    for sy in (-1, 1):
        for i in range(n):
            c, a = ((i + .5) / n - .5) * L, L / n
            wall(out, m, c - a / 2, c + a / 2, h * .56, h + .10, sy * W / 2 - .07, sy * W / 2 + .07, [opening(c, h * .56, a - .16, h * .60, h * .26, 5)])
    for sx in (-1, 1):
        i = len(k.F)
        wall(out, m, -W / 2, W / 2, h * .56, h + .10, -.07, .07, [opening(0, h * .56, W - .2, h * .60, h * .26, 5)])
        k.rot(i, sx * L / 2, 0, math.pi / 2)
    nu, nv, first = 14, 10, len(k.F)
    def at(u, v, under=0.):
        drop, ridge = .34 * u * u * h * .5, .16 * u * u * h * .5
        lift = max(0., math.cos(v * math.pi / 2)) ** .85
        z = h + .06 - drop + (h * .42 + drop - ridge) * lift - under
        return u * (L / 2 + .42), v * (W / 2 + .42), z
    for d in (0., .09):
        for i in range(nu):
            for j in range(nv):
                u, U, v, V = i / nu * 2 - 1, (i + 1) / nu * 2 - 1, j / nv * 2 - 1, (j + 1) / nv * 2 - 1
                k.face(roof, at(u, v, d), at(U, v, d), at(U, V, d), at(u, V, d))
    k.smooth[id(k.F)].append((first, len(k.F)))
    for i in range(nu):                                             # edges of the eaves and the two gable ends
        for v in (-1, 1):
            u, U = i / nu * 2 - 1, (i + 1) / nu * 2 - 1
            k.face(roof, at(u, v), at(U, v), at(U, v, .09), at(u, v, .09))
    for j in range(nv):
        for u in (-1, 1):
            v, V = j / nv * 2 - 1, (j + 1) / nv * 2 - 1
            k.face(roof, at(u, v), at(u, V), at(u, V, .09), at(u, v, .09))
            x, y, z = at(u * .86, v)
            X, Y, Z = at(u * .86, V)
            k.face(m, (x, y * .9, h * .95), (X, Y * .9, h * .95), (X, Y * .9, Z - .05), (x, y * .9, z - .05))
    for u in (-.6, 0, .6):
        x, y, z = at(u, 0)
        k.lat(finial, x, 0, z - .03, [(.09, 0), (.10, .05), (.04, .09), (.075, .19), (.03, .27), (.045, .33), (.001, .55)], 10)


def body(k, half, y0, y1, doors, inner, zr, m, m2, deep=1.):
    """The mass of a gate: an outer skin with the tall arches on both faces, and inside it a core with smaller arches. half = half the width."""
    out = ink(k)
    wall(out, m, -half, half, 0, zr, y0, y0 + deep, doors)
    wall(out, m, -half, half, 0, zr, y1, y1 - deep, doors)
    wall(out, m2, -half, half, 0, zr - .02, y0 + deep, y1 - deep, inner)


def triple_gate(b):
    """Three tall arches in red stone with bands of white marble, after the side gates of the Taj forecourt and of Fatehpur Sikri.
    The canal runs through the middle arch, carriages through the other two."""
    with b.unit('Court triple gate') as k:
        out, top = ink(k), PART['21a']['top']
        D, D0 = 5., 4.6                                             # half depth of the middle, and of the wings
        zr, side = 7.45, 10.5 * G
        ops = [(-side, 6 * G, 3.55, 2.25), (0, 7 * G, 3.75, 2.65), (side, 6 * G, 3.55, 2.25)]
        big = [opening(x, 0, w, s, r) for x, w, s, r in ops]
        small = [opening(x, 0, w - .9, s - .35, r - .35) for x, w, s, r in ops]
        body(k, GH, -D0, D0, big, small, zr, RED, PALE, .95)
        mid_half = 3.5 * G + 1.05
        for way in (-1, 1):
            y, ym = way * D0, way * D
            wall(out, RED, -mid_half, mid_half, 0, zr + .25, *sorted((ym, y)), [big[1]])
            for (x, w, s, r), loop in zip(ops, big):
                f = ym if x == 0 else y
                strip(out, WHITE, loop, .10, .24, f, way, .03, foot=False)
                strip(out, OCHRE, loop, .0, .07, f, way, .045, foot=False)
                a = w / 2 + .52
                fr = [(x - a, 0), (x - a, 6.85), (x + a, 6.85), (x + a, 0)]
                strip(out, WHITE, fr, .0, .11, f, way, .03, foot=False)
                strip(out, PALE, fr, .17, .34, f, way, .06, foot=False)
                for u in (-1, 1):
                    rosette(k, x + u * w * .40, f, s + r + .12, .40, way)
                tendril(k, loop, f, way, WHITE)
                strip(out, WHITE, small[ops.index((x, w, s, r))], .05, .15, way * (D0 - .95), way, .03, foot=False)    # inner arch
            for u in (-1, 1):
                for x, w in ((u * (mid_half + side - 3 * G) / 2, side - 3 * G - mid_half - .30), (u * (GH + side + 3 * G) / 2, GH - side - 3 * G - 1.2)):
                    niche_panel(k, x - (.12 * u if abs(x) > side else 0), y, .75, min(w, 1.75), 2.35, way, RED, WHITE)
                    niche_panel(k, x - (.12 * u if abs(x) > side else 0), y, 3.45, min(w, 1.75), 2.9, way, RED, WHITE)
                    bk(k, PALE, x - w / 2 - .1, x + w / 2 + .1, *sorted((y, y + way * .07)), 0, .55)
                    bk(k, OCHRE, x - w / 2 - .1, x + w / 2 + .1, *sorted((y, y + way * .11)), .55, .66)
                shaft(k, u * (mid_half - .02), ym, 0, 9.9, .17, PALE, WHITE)
                shaft(k, u * (GH - .16), y, 0, 9.3, .20, PALE, WHITE)
            lozenges(k, -GH + .5, -mid_half - .25, y, 6.98, .30, way, WHITE)
            lozenges(k, mid_half + .25, GH - .5, y, 6.98, .30, way, WHITE)
            lozenges(k, -mid_half + .3, mid_half - .3, ym, 7.12, .38, way, WHITE)
        for x, w, s, r in ops:                                      # heavy timber leaves at the city side of each passage
            if x:
                gate_leaves(k, x, w - .9, s - .38, -D0 + 1.35)
        for u in (-1, 1):                                           # guards' benches along the side passages
            for v in (-1, 1):
                bk(k, PALE, *sorted((u * side + v * (3 * G - .45), u * side + v * (3 * G - .95))), -.6, 2.4, 0, .5)
        skirt(k, PALE, -GH, GH, -D0, D0, zr + .22, .85, .24, .98, RED)
        bk(k, LIME, -GH, GH, -D0, D0, zr - .02, zr + .30)
        for way in (-1, 1):
            bk(k, PALE, -GH, GH, *sorted((way * D0, way * (D0 - .4))), zr + .3, zr + .62)
            bk(k, PALE, *sorted((way * GH, way * (GH - .4))), -D0 + .4, D0 - .4, zr + .3, zr + .62)
            bk(k, RED, -mid_half, mid_half, *sorted((way * D, way * (D0 - .4))), zr + .24, zr + .72)
        crown(k, RED, -GH + .2, GH - .2, -D0 + .2, D0 - .2, zr + .60, top - zr - .60, .78, WHITE)
        for u in (-1, 1):
            for v in (-1, 1):
                k.kiosk(RED, u * (GH - 1.75), v * (D0 - 1.75), zr + .3, 1.32)
        i = len(k.F)                                                # a long Bengal roof over the middle arch, for the music and the watch
        bangla(k, 5.6, 2.9, 2.5, RED, LIME)
        k.rot(i, 0, 0, 0, zr + .3)


def side_gate(b, name, m, m2, band, iwan):
    """A gate-way from the street into a quarter. Its front stands level with the edge of the raised walk.
    m = body, m2 = trim, band = lines round the arches; iwan = the larger kind with a deep porch."""
    with b.unit(name) as k:
        out, a, y0, y1 = ink(k), GW / 2, -WALK - .12, SA
        zr, w, s, r = 6.75, (5 if iwan else 4) * G, 3.0 if iwan else 2.9, 1.95 if iwan else 1.62
        loop = opening(0, 0, w, s, r, 0 if iwan else 9, 3)
        small = opening(0, 0, w - (1.3 if iwan else .7), s - .45, r - (.55 if iwan else .3), 7, 3)
        body(k, a, y0, y1, [loop], [small], zr, m, m, 1.7 if iwan else .8)
        for y, way in ((y0, -1), (y1, 1)):
            strip(out, band, loop, .08, .20, y, way, .03, foot=False)
            tendril(k, loop, y, way, band, .40, .5, .24, .14)
            fr = [(-w / 2 - .5, 0), (-w / 2 - .5, 5.75), (w / 2 + .5, 5.75), (w / 2 + .5, 0)]
            strip(out, band, fr, 0, .10, y, way, .03, foot=False)
            strip(out, m2, fr, .15, .32, y, way, .07, foot=False)
            for u in (-1, 1):
                rosette(k, u * w * .43, y, s + r + .12, .26, way, band)
                x, pw = u * (w / 2 + .82 + a) / 2, a - w / 2 - 1.0
                niche_panel(k, x, y, .7, pw, 2.0, way, m, band, 5)
                niche_panel(k, x, y, 3.0, pw, 2.6, way, m, band, 5)
                bk(k, m2, *sorted((u * (w / 2 + .84), u * a)), *sorted((y, y + way * .08)), 0, .58)
                shaft(k, u * (a - .13), y, 0, 8.3, .15, m2, band)
            lozenges(k, -a + .4, a - .4, y, 6.05, .34, way, band)
        gate_leaves(k, 0, w - (1.3 if iwan else .7), s - .48, y0 + (1.7 if iwan else .8) + .35)
        skirt(k, m2, -a, a, y0, y1, zr + .18, .7, .2, .92)
        bk(k, LIME, -a, a, y0, y1, zr - .02, zr + .25)
        for ya, yb in ((y0, y0 + .35), (y1 - .35, y1)):
            bk(k, m2, -a, a, ya, yb, zr + .25, zr + .5)
        for u in (-1, 1):
            bk(k, m2, *sorted((u * a, u * (a - .35))), y0 + .35, y1 - .35, zr + .25, zr + .5)
            if iwan:
                k.kiosk(m, u * (a - 1.35), y0 + 1.45, zr + .25, 1.12)
        crown(k, m, -a + .18, a - .18, y0 + .18, y1 - .18, zr + .48, .78, .74, band if m == RED else None)
        if not iwan:
            i = len(k.F)
            bangla(k, 4.1, 2.3, 2.1, m, LIME if m == RED else RED)
            k.rot(i, 0, y0 + 1.75, 0, zr + .25)


def court_gate(b, name, half, D, w, s, r, zr, top, kiosks, m=RED, m2=PALE, band=WHITE, roof=None, lift=0.):
    """A gate-way in a range of a court, alike on both faces. Its middle is the origin. lift = the ground on its far side."""
    with b.unit(name) as k:
        out = ink(k)
        loop = opening(0, min(0, lift), w, s, r)
        small = opening(0, min(0, lift), w - .8, s - .3, r - .35, 9, 3)
        foot = min(0, lift)
        def skin(m_, y0, y1, d): wall(out, m_, -half, half, foot, zr, y0, y1, d)
        skin(m, -D, -D + .85, [loop])
        skin(m, D, D - .85, [loop])
        skin(m2, -D + .85, D - .85, [small])
        for way in (-1, 1):
            y = way * D
            strip(out, band, loop, .10, .23, y, way, .03, foot=False)
            strip(out, OCHRE, loop, 0, .07, y, way, .045, foot=False)
            strip(out, band, small, .05, .14, way * (D - .85), way, .03, foot=False)
            tendril(k, loop, y, way, band, .42, .5, .24, .15)
            f = zr - .95
            fr = [(-w / 2 - .5, foot), (-w / 2 - .5, f), (w / 2 + .5, f), (w / 2 + .5, foot)]
            strip(out, band, fr, 0, .11, y, way, .03, foot=False)
            strip(out, m2, fr, .17, .34, y, way, .07, foot=False)
            pw = half - w / 2 - 1.15
            for u in (-1, 1):
                rosette(k, u * w * .42, y, s + r + .02, .30, way, band)
                if pw > .7:
                    x = u * (w / 2 + .84 + half - .1) / 2
                    niche_panel(k, x, y, .7, pw, (f - .7) * .43, way, m, band)
                    niche_panel(k, x, y, .7 + (f - .7) * .47, pw, (f - .7) * .53, way, m, band)
                    bk(k, m2, *sorted((u * (w / 2 + .85), u * half)), *sorted((y, y + way * .08)), foot, .58)
                shaft(k, u * (half - .13), y, foot, top + .5 - foot, .16, m2, band)
            lozenges(k, -half + .4, half - .4, y, f + .33, .36, way, band)
        gate_leaves(k, 0, w - .8, s - .33, -D + 1.25)
        skirt(k, m2, -half, half, -D, D, zr + .2, .75, .22, .95)
        bk(k, LIME, -half, half, -D, D, zr - .02, zr + .28)
        for way in (-1, 1):
            bk(k, m2, -half, half, *sorted((way * D, way * (D - .36))), zr + .28, zr + .55)
            bk(k, m2, *sorted((way * half, way * (half - .36))), -D + .36, D - .36, zr + .28, zr + .55)
            if kiosks:
                for u in (-1, 1):
                    k.kiosk(m, u * (half - kiosks - .35), way * (D - kiosks - .35), zr + .28, kiosks)
        crown(k, m, -half + .18, half - .18, -D + .18, D - .18, zr + .52, top - zr - .52, .74, band if m == RED else None)
        if roof:
            i = len(k.F)
            bangla(k, *roof, m, LIME if m == RED else RED)
            k.rot(i, 0, 0, 0, zr + .28)


def red_curtain_gate(b):
    """The Lal Purdah: the west gate of the private court, in white painted plaster, with a great red curtain hung on poles in its arch."""
    half, D, w, s, r = 5 * G, (QD + .8) / 2 + .35, 4 * G, 3.35, 1.75
    with b.unit('Court red curtain gate') as k:
        out, zr = ink(k), 6.35
        loop = opening(0, 0, w, s, r, 9, 4)
        wall(out, PEARL, -half, half, 0, zr, -D, D, [loop])
        for way in (-1, 1):
            y = way * D
            strip(out, GOLD, loop, .02, .07, y, way, .03, foot=False)
            strip(out, VINES, loop, .10, .34, y, way, .02, foot=False)
            fr = [(-w / 2 - .62, 0), (-w / 2 - .62, 5.75), (w / 2 + .62, 5.75), (w / 2 + .62, 0)]
            strip(out, GOLD, fr, 0, .05, y, way, .035, foot=False)
            strip(out, VINES, fr, .08, .34, y, way, .02, foot=False)
            strip(out, GOLD, fr, .37, .42, y, way, .035, foot=False)
            for u in (-1, 1):
                rosette(k, u * w * .36, y, s + r + .02, .28, way, GOLD, SILK[0])
                x, pw = u * (w / 2 + 1.05 + half) / 2, half - w / 2 - 1.2
                niche_panel(k, x, y, .75, pw, 2.0, way, PEARL, GOLD)
                niche_panel(k, x, y, 3.0, pw, 2.6, way, PEARL, GOLD)
                bk(k, RED, *sorted((u * (w / 2 + .2), u * half)), *sorted((y, y + way * .07)), 0, .55)
                shaft(k, u * (half - .12), y, 0, 7.9, .13, PEARL, GOLD)
        skirt(k, PEARL, -half, half, -D, D, zr + .1, .75, .2, .8)
        bk(k, PEARL, -half, half, -D, D, zr - .02, zr + .25)
        for way in (-1, 1):
            bk(k, PEARL, -half, half, *sorted((way * D, way * (D - .25))), zr + .25, zr + .85)
            bk(k, PEARL, *sorted((way * half, way * (half - .25))), -D + .25, D - .25, zr + .25, zr + .85)
            for u in (-1, 1):
                k.kiosk(PEARL, u * (half - 1.15), way * (D - 1.15), zr + .25, .98)
        i = len(k.F)
        bangla(k, 4.4, 2.2, 2.1, PEARL, COPPER)
        k.rot(i, 0, 0, 0, zr + .25)
        for j in range(11):
            k.lat(GOLD, (j - 5) * .72, -D + .12, zr + .85, [(.09, 0), (.04, .05), (.10, .16), (.03, .30), (.001, .42)], 8)
            k.lat(GOLD, (j - 5) * .72, D - .12, zr + .85, [(.09, 0), (.04, .05), (.10, .16), (.03, .30), (.001, .42)], 8)
        # the curtain: two heavy falls of kermes cloth with a gold border, one drawn aside, on a gilt pole
        for x in (-w / 2 + .05, w / 2 - .05):
            k.rod(COPPER, (x, 0, 0), (x, 0, 3.5), .05, n=8)
        k.rod(COPPER, (-w / 2, 0, 3.42), (w / 2, 0, 3.42), .055, n=8)
        drape(k, -w / 2 + .06, .10, .04, 3.40, -.05, 9, .085)
        drape(k, .06, w / 2 - .06, .04, 3.40, .10, 9, .085, gather=.62)
    with b.unit('Court red awning') as k:                           # a canopy of the same red cloth before the gate
        cloth(k, -2.6, 2.6, 0, -4.2, 3.95, 3.35, (VELVET, VELVET, VELVET), GOLD)


def drape(k, x0, x1, z0, z1, y, folds, amp, gather=0., cloth_=VELVET, trim=GOLD):
    """A pleated curtain with a gold hem. gather draws its foot aside to x1."""
    nu, nv, first = folds * 4, 8, len(k.F)
    def at(i, j):
        u, v = i / nu, j / nv                                       # v = 0 at the pole
        pull = gather * (1 - math.cos(min(1., v * 1.6) * math.pi / 2)) if v < .62 else gather * (1 - .35 * (v - .62) / .38)
        x = x0 + (x1 - x0) * (u + (1 - u) * pull)
        return x, y + amp * math.sin(u * folds * math.tau) * (.45 + .55 * v) + .03 * math.sin(9 * u + 4 * v), z1 + (z0 - z1) * v
    for i in range(nu):
        for j in range(nv):
            k.face(trim if j == nv - 1 or i in (0, nu - 1) else cloth_, at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
    k.smooth[id(k.F)].append((first, len(k.F)))


def cloth(k, x0, x1, ya, yb, za, zb, stripes, trim, poles=True, valance=.32):
    """An awning from (ya, za) down to (yb, zb): sagging striped cloth, a scalloped valance, poles with gilt knobs and ropes."""
    nu, nv, first = 24, 8, len(k.F)
    def at(i, j):
        u, v = i / nu, j / nv
        return x0 + (x1 - x0) * u, ya + (yb - ya) * v, za + (zb - za) * v - .16 * math.sin(math.pi * v) - .10 * math.sin(math.pi * u) * v
    for i in range(nu):
        for j in range(nv):
            k.face(trim if j == nv - 1 or i in (0, nu - 1) else stripes[(i // 2) % len(stripes)], at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
    k.smooth[id(k.F)].append((first, len(k.F)))
    def edge(p, q, i):
        d = valance * (.62 + .38 * abs(math.sin(math.pi * (i + 0) / 2)))
        D = valance * (.62 + .38 * abs(math.sin(math.pi * (i + 1) / 2)))
        k.face(stripes[0], p, q, (*q[:2], q[2] - D), (*p[:2], p[2] - d))
        k.face(trim, (*p[:2], p[2] - d), (*q[:2], q[2] - D), (*q[:2], q[2] - D - .035), (*p[:2], p[2] - d - .035))
    for i in range(nu):
        edge(at(i, nv), at(i + 1, nv), i)
    for j in range(nv):
        for i in (0, nu):
            edge(at(i, j), at(i, j + 1), j)
    if poles:
        way = 1 if yb > ya else -1
        for x in (x0, x1):
            k.rod(COPPER, (x, yb, 0), (x, yb, zb + .15), .038, n=8)
            k.lat(GOLD, x, yb, zb + .12, [(.05, 0), (.075, .06), (.04, .13), (.001, .2)], 8)
            k.lat(PALE, x, yb, 0, [(.17, 0), (.17, .10), (.09, .16), (.05, .16)], 8)
            k.rod(OCHRE, (x, yb, zb + .08), (x + (x - (x0 + x1) / 2) * .32, yb + way * 1.35, .04), .011, n=4)


def gates(b):
    triple_gate(b)
    for part, y, r in (('21a', SY + SD / 2, 0), ('21b', -SY - SD / 2, math.pi), ('21c', N1 + SD / 2, 0)):
        b.put('Court triple gate', CX, y, SZ, r, col='Courts/Triple gates', part=part, sure='C')
    side_gate(b, 'Court side gate, white', LIME, RED, RED, False)   # white in the middle of the streets, red at the ends (view of 1785)
    side_gate(b, 'Court side gate, red', RED, PALE, WHITE, False)
    side_gate(b, 'Court side gate, porch', RED, PALE, WHITE, True)
    for col, part, gs, kinds in (('Courts/South street', '19', SGATES, ('red', 'white', 'porch', 'white', 'red')), ('Courts/North street', '20', NGATES, ('red', 'porch', 'white'))):
        for y, kind in zip(gs, kinds):
            for s, side, r in ((-1, 'a', math.pi / 2), (1, 'b', -math.pi / 2)):
                b.put(f'Court side gate, {kind}', CX + s * 20 * G, y, SZ, r, col=col, part=part + side, sure='C')
    court_gate(b, 'Court audience gate', 6.5 * G, AD / 2, 5 * G, 3.6, 2.2, 7.3, 8.9, 1.25, roof=(5.2, 2.7, 2.3), lift=SZ - AZ)
    court_gate(b, 'Court small gate', 4.85, AD / 2, 4 * G, 3.5, 1.75, 6.75, 8.2, 0, roof=(4.2, 2.3, 2.1))
    court_gate(b, 'Court lesser door', 3.5 * G, (AXE - AX1) / 2, 3.2 * G, 3.1, 1.4, 5.9, 7.1, 0)
    red_curtain_gate(b)
    x = QX0 - .8 + (QD + .8) / 2
    b.put('Court red curtain gate', x, QM, QZ, math.pi / 2, col='Courts/Private court', part='9b', sure='B')
    b.put('Court red awning', x - (QD + .8) / 2 - .35, QM, QZ, -math.pi / 2, col='Supposition/Courts', part='9b', sure='D')


# ---------------------------------------------------------------- water, bridges, steps

def canal_sheet(b, name, y0, y1, z):
    """One sheet for a length of the canal and its basins."""
    side = [(CW, y0)]
    for y in sorted(y for y in BASINS if y0 < y < y1):
        side += [(CW, y - BASIN), (BASIN, y - BASIN), (BASIN, y + BASIN), (CW, y + BASIN)]
    side.append((CW, y1))
    b.water('Court ' + name, [(CX + d, y) for d, y in side] + [(CX - d, y) for d, y in reversed(side)], z, 'Courts/Canal', '22', 'B')


def flight(k, m, x0, x1, y0, n, rise, tread, z0=0., low=0., nose=PALE):
    """n steps that climb towards +y from y0, solid down to low."""
    for i in range(n):
        y, z = y0 + i * tread, z0 + (i + 1) * rise
        bk(k, m, x0, x1, y, y + tread, low, z - .05)
        bk(k, nose, x0 - .02, x1 + .02, y - .035, y + tread, z - .05, z)


def lotus_jet(k, x, y, z, r, h):
    """A marble lotus on a stem that stands in the water, with a low swelling of water in its cup."""
    k.lat(WHITE, x, y, z, [(r * .55, 0), (r * .55, .08), (r * .30, .16), (r * .24, h * .5), (r * .34, h * .72), (r * .30, h * .78)], 12)
    for ring, (a, up) in enumerate(((1., h * .88), (.72, h * 1.02))):
        for i in range(12):
            t = (i + ring / 2) * math.tau / 12
            def at(q, turn, zz): return x + q * r * a * math.cos(t + turn), y + q * r * a * math.sin(t + turn), z + zz
            w = math.pi / 12 * 1.05
            k.face(WHITE, at(.3, -w, h * .76), at(.3, w, h * .76), at(.82, w * .9, up - .03), at(.82, -w * .9, up - .03))
            k.face(WHITE, at(.82, -w * .9, up - .03), at(.82, w * .9, up - .03), at(1.08, 0, up + .02))
    k.lat('Canal', x, y, z + h * .86, [(r * .62, 0), (r * .5, .05), (r * .22, .13), (r * .08, .24), (.001, .30)], 12)


def water_works(b):
    canal_sheet(b, 'north canal', TY1, MOUTH, NWATER)
    canal_sheet(b, 'south canal', CULVERT - G, TY0 + 2.25 * G, SWATER)
    d = 2.25 * G
    b.water('Court tank water', [(TX0 + d, TY0 + d), (TX1 - d, TY0 + d), (TX1 - d, TY1 - d), (CX + CW, TY1 - d), (CX + CW, TY1), (CX - CW, TY1), (CX - CW, TY1 - d), (TX0 + d, TY1 - d)],
            SWATER, 'Courts/Great square', '3a', 'C')
    with b.unit('Court weir') as k:                                 # a carved marble slab over which the canal falls into the tank
        bk(k, WHITE, -CW, CW, 0, .35, -.9, -.02)
        n = 16
        for i in range(n):                                          # scales that break the sheet of water
            for j in range(4):
                x, y = -CW + (i + .5 + .5 * (j % 2)) * 2 * CW / n, -.02 - j * .17
                if x < CW:
                    k.face(WHITE, (x - .1, y, -.03 - j * .1), (x, y - .17, -.12 - j * .1), (x + .1, y, -.03 - j * .1), (x, y + .02, .0 - j * .1))
        k.face('Canal', (-CW, .02, .005), (CW, .02, .005), (CW, -.8, -.36), (-CW, -.8, -.36))
        k.face(WHITE, (-CW, 0, -.03), (CW, 0, -.03), (CW, -.78, -.42), (-CW, -.78, -.42))
    b.put('Court weir', CX, TY1 - .35, NWATER, 0, col='Courts/Great square', part='3a', sure='D')
    with b.unit('Court canal lotus') as k:
        lotus_jet(k, 0, 0, 0, .42, 1.15)
    for y in BASINS:
        z = NWATER if y > 0 else SWATER
        for u in (-1, 1):
            for v in (-1, 1):
                b.put('Court canal lotus', CX + u * 1.55, y + v * 1.55, z - .95, 0, col='Courts/Canal', part='22', sure='D')
    with b.unit('Court tank fountain') as k:                        # on the island: an eight-sided marble basin with a lotus bowl
        a = 2.3
        for i in range(8):
            t0, t1 = (math.tau * (i + q) / 8 for q in (-.5, .5))
            ring = [[(x * math.cos(t), x * math.sin(t), z) for x, z in ((a, 0), (a, .10), (a - .08, .14), (a - .08, .40), (a + .03, .46), (a + .03, .55), (a - .22, .55), (a - .24, .28), (.01, .28))] for t in (t0, t1)]
            for j in range(8):
                k.face(WHITE, ring[0][j], ring[1][j], ring[1][j + 1], ring[0][j + 1])
            c, r = (math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)), (a - .08) * math.cos(math.pi / 8) + .008
            tx, ty = -c[1], c[0]
            p = [(c[0] * r + tx * u, c[1] * r + ty * u, z) for u, z in ((-.58, .19), (.58, .19), (.58, .36), (-.58, .36))]
            k.face(VINES, *p)
        k.face('Canal', *[(1.98 * math.cos(math.tau * (i - .5) / 8), 1.98 * math.sin(math.tau * (i - .5) / 8), .43) for i in (0, 1, 2, 3)])
        k.face('Canal', *[(1.98 * math.cos(math.tau * (i - .5) / 8), 1.98 * math.sin(math.tau * (i - .5) / 8), .43) for i in (3, 4, 5, 6)])
        k.face('Canal', *[(1.98 * math.cos(math.tau * (i - .5) / 8), 1.98 * math.sin(math.tau * (i - .5) / 8), .43) for i in (6, 7, 0, 3)])
        lotus_jet(k, 0, 0, .28, .95, 1.5)
        for i in range(8):
            t = math.tau * i / 8
            lotus_jet(k, 1.55 * math.cos(t), 1.55 * math.sin(t), .28, .16, .38)
    b.put('Court tank fountain', CX, 0, SZ + .05, 0, col='Supposition/Courts', part='3a', sure='D')
    for w, name in ((8 * G, 'wide'), (6 * G, 'narrow')):            # low humped slabs, passable for carts and litters
        with b.unit(f'Court bridge, {name}') as k:
            A, h = KERB + 2.0, w / 2
            top_ = [(-A, .0), (-KERB, .24), (-CW * .6, .36), (0, .40), (CW * .6, .36), (KERB, .24), (A, .0)]
            low = [(-A, -.05), (-CW, -.05), (-CW * .92, -.02), (-CW * .55, .08), (0, .12), (CW * .55, .08), (CW * .92, -.02), (CW, -.05), (A, -.05)]
            for (x0, z0), (x1, z1) in zip(top_, top_[1:]):
                k.face(FLAG, (x0, -h, z0), (x1, -h, z1), (x1, h, z1), (x0, h, z0))
                for s in (-1, 1):                                   # low kerb walls that follow the hump
                    y, Y = s * h, s * (h - .26)
                    for a0, a1, za, zb in ((y, y, -.06, .30), (Y, Y, 0, .30)):
                        k.face(RED, (x0, a0, z0 + za), (x1, a1, z1 + za), (x1, a1, z1 + zb), (x0, a0, z0 + zb))
                    y1, Y1 = s * (h + .03), s * (h - .29)
                    for a0, a1, za, zb in ((y1, Y1, .37, .37), (y1, y1, .30, .37), (Y1, Y1, .30, .37)):
                        k.face(PALE, (x0, a0, z0 + za), (x1, a0, z1 + za), (x1, a1, z1 + zb), (x0, a1, z0 + zb))
            for s in (-1, 1):
                for (x0, z0), (x1, z1) in zip(low, low[1:]):
                    def over(x): return next(a[1] + (c[1] - a[1]) * (x - a[0]) / (c[0] - a[0]) for a, c in zip(top_, top_[1:]) if a[0] <= x <= c[0])
                    k.face(PALE, (x0, s * h, z0), (x1, s * h, z1), (x1, s * h, over(x1)), (x0, s * h, over(x0)))
                for u in (-1, 1):
                    x, y = u * (A - .02), s * (h - .13)
                    bk(k, RED, x - .19, x + .19, y - .19, y + .19, -.02, .62)
                    bk(k, PALE, x - .23, x + .23, y - .23, y + .23, .62, .69)
                    k.lat(RED, x, y, .69, [(.12, 0), (.20, .07), (.21, .15), (.12, .26), (.05, .30), (.001, .38)], 10)
            for (x0, z0), (x1, z1) in zip(low, low[1:]):
                k.face(PALE, (x0, -h, z0), (x1, -h, z1), (x1, h, z1), (x0, h, z0))
    for y, w in BRIDGES:
        b.put('Court bridge, wide' if w > 7 * G else 'Court bridge, narrow', CX, y, SZ, 0, col='Courts/Canal', part='22', sure='C')
    with b.unit('Court canal slab') as k:                           # in the north gate the palace canal passes under these
        bk(k, FLAG, -3 * G, 3 * G, -(CW + .75), CW + .75, -.27, -.02)
        for s in (-1, 1):
            bk(k, PALE, s * 2.8 * G - .16, s * 2.8 * G + .16, -(CW + .75), CW + .75, -.02, .30)
    for s in (-1, 1):
        b.put('Court canal slab', CX + s * 10.5 * G, CROSS, SLABZ, 0, col='Courts/Triple gates', part='21c', sure='D')


def stairs(b):
    with b.unit('Court arcade steps') as k:                         # from the audience court up to the rooms
        flight(k, RED, -1.35, 1.35, -1.75, 4, 1.07 / 5, .40)
        for s in (-1, 1):
            bk(k, PALE, *sorted((s * 1.35, s * 1.68)), -1.35, -.14, 0, .62)
            bk(k, PALE, *sorted((s * 1.30, s * 1.73)), -1.80, -1.35, 0, .78)
            k.lat(RED, s * 1.515, -1.575, .78, [(.15, 0), (.22, .08), (.23, .18), (.13, .32), (.05, .38), (.001, .46)], 10)
    with b.unit('Court walk steps') as k:                           # up to the raised walk of the south street, from both sides
        y0, y1, n, t = -WALK - .1 - 1.15, -WALK - .09, 8, .29
        for s in (-1, 1):
            for i in range(n - 1):
                x0, x1 = sorted((s * (.75 + (n - 1 - i) * t), s * (.75 + (n - 2 - i) * t)))
                bk(k, RED, x0, x1, y0 + .16, y1, 0, (i + 1) * WALKH / n - .05)
                bk(k, PALE, x0 - .02, x1 + .02, y0 + .14, y1, (i + 1) * WALKH / n - .05, (i + 1) * WALKH / n)
                bk(k, RED, x0, x1, y0, y0 + .16, 0, (i + 1) * WALKH / n + .22)
        bk(k, RED, -.75, .75, y0, y1, 0, WALKH - .05)
        bk(k, PALE, -.78, .78, y0 - .03, y1, WALKH - .05, WALKH)
        for s in (-1, 1):
            bk(k, PALE, s * .75 - .1, s * .75 + .1, y0, y0 + .2, WALKH, WALKH + .55)
            k.lat(PALE, s * .75, y0 + .1, WALKH + .55, [(.09, 0), (.14, .06), (.14, .13), (.05, .22), (.001, .28)], 8)
        bk(k, PALE, -.65, .65, y0 + .03, y0 + .15, WALKH + .38, WALKH + .48)


# ---------------------------------------------------------------- the red railing round the hall of public audience

def railing(b):
    """Red stone rail with carved posts on three sides of the platform (Waris), an opening in the middle of each."""
    span, h = 2 * G, 1.18
    mesh = P3['jali_mesh']('Court rail slab', span - .30, .62, [T.material(RED)], pitch=.235, thick=.10, frame=.07)
    mesh.name = T.PREFIX + 'Court rail slab'
    b.meshes['Court rail slab'] = mesh

    def post(st, big):
        w, H = (.23, 1.75) if big else (.145, h + .10)
        ring = P3['ring_of']
        prof = [(.07, 0, .01), (.07, .16, .01), (.03, .21, .02), (0, .25, .03), (0, H * .80, .03), (.035, H * .82, .02), (.035, H * .86, .02), (0, H * .88, .03), (0, H, .03)]
        st.loft([ring(w + d, w + d, c, z, (0, 0)) for d, z, c in prof], SLOT[RED], caps=(False, True))
        for t in range(4):
            first = len(st.v)
            P3['panel'](st, -w * .62, .33, w * .62, H * .75, -w, -1, SLOT[RED], .035, .018)
            if big:
                flower(st, 0, -w - .004, H * .54, .11, -1, WHITE, GOLD)
            st.move(first, Matrix.Rotation(t * math.pi / 2, 4, 'Z'))
        r = w * 1.05
        st.turn([(r * .8, 0), (r * 1.12, .05), (r * 1.2, .12), (r * 1.05, .22), (r * .55, .32), (r * .3, .36), (r * .42, .40), (.0002, .52)], (0, 0, H), SLOT[WHITE if big else PALE], 14)

    cut(b, 'Court rail post', lambda st: post(st, False))
    cut(b, 'Court rail great post', lambda st: post(st, True))

    def rails(st):
        a = span / 2 - .12
        st.prism([(-.10, .0), (.10, .0), (.10, .15), (.06, .19), (.06, .26), (-.06, .26), (-.06, .19), (-.10, .15)], -a, a, SLOT[RED])
        st.prism([(-.07, .86), (.07, .86), (.11, .92), (.13, 1.0), (.10, 1.08), (.04, 1.13), (-.04, 1.13), (-.10, 1.08), (-.13, 1.0), (-.11, .92)], -a, a, SLOT[RED])
    cut(b, 'Court rail beam', rails)
    col, part, z = 'Courts/Audience court', '5b', PART['5b']['floor']
    e = .32                                                         # the posts stand this far inside the edge
    for p, q, gap in (((BX1 + 1.0, BY0 + e), (BX0 + e, BY0 + e), 3 * G), ((BX0 + e, BY0 + e), (BX0 + e, BY1 - e), 4 * G), ((BX0 + e, BY1 - e), (BX1 + 1.0, BY1 - e), 3 * G)):
        ln = Line(p, q)
        middle = ln.L / 2 if gap == 4 * G else (ln.L - (BX0 + BX1) / 2 + BX0 - .5 if q[0] < p[0] else (BX0 + BX1) / 2 - BX0 + .0)
        for t0, t1 in ((0, middle - gap), (middle + gap, ln.L)):
            n = round((t1 - t0) / span)
            s = (t1 - t0) / n
            for i in range(n):
                t = t0 + (i + .5) * s
                x, y = ln.at(t)
                place(b, 'Court rail beam', x, y, z, ln.r, col, part, 'B', sx=s / span)
                b.add(b.mesh('Court rail slab'), Matrix.Translation((*ln.at(t - (s / 2 - .15), 0), z + .25)) @ Matrix.Rotation(ln.r - math.pi / 2, 4, 'Z') @ Matrix.Diagonal((1, (s - .30) / (span - .30), 1, 1)), col, part, 'C')
            for i in range(n + 1):
                t = t0 + i * s
                if t0 == 0 and i == 0 and p[0] < BX1 or t1 == ln.L and i == n and q[0] < BX1 and p[0] < BX1 + 2 and gap != 4 * G and i == n:
                    pass
                great = (i == n and t0 == 0) or (i == 0 and t0 > 0)
                corner = (t == 0 and ln.p[0] < BX0 + 1)
                if (t1 == ln.L and i == n and q[0] < BX0 + 1):      # the next side brings the post of this corner
                    continue
                place(b, 'Court rail great post' if great or corner else 'Court rail post', *ln.at(t), z, ln.r, col, part, 'C')


# ---------------------------------------------------------------- awnings, blinds, hangings

AWNINGS = [(0, 1), (3, 1), (5, 4), (2, 1), (8, 4), (9, 1)]          # pairs of silks


def hangings(b, spots, walks):
    """Bernier 1663: the nobles hung the arcades of the court with brocade. Tavernier: split bamboo and silk before the doors of the south range."""
    for i, (p, q) in enumerate(AWNINGS):
        with b.unit(f'Court brocade awning {i}') as k:
            w = AB - .1
            cloth(k, -w, w, .10, -3.5, 4.55, 3.15, (SILK[p], SILK[p], SILK[q]), GOLD)
        with b.unit(f'Court street awning {i}') as k:               # plain cotton over the walk of the street
            cloth(k, -1.9, 1.9, .12, -WALK - 1.5, 4.35, 3.10, (SILK[(6, 0, 8, 6, 1, 4)[i]], SILK[(4, 6, 6, 5, 6, 9)[i]]), SILK[(8, 3, 9, 5, 8, 3)[i]], valance=.24)
    with b.unit('Court brocade curtains') as k:                     # a pair tied back in an arch
        for s in (-1, 1):
            i = len(k.F)
            drape(k, 0, 1.55, .05, 3.0, .0, 6, .055, .72, SILK[0], GOLD)
            if s < 0:
                k.F[i:] = [tuple((-x, y, z) for x, y, z in f)[::-1] for f in k.F[i:]]
        k.rod(COPPER, (-1.68, 0, 3.02), (1.68, 0, 3.02), .03, n=6)
    for i, (z, c) in enumerate(((1.15, SILK[2]), (1.75, SILK[3]))):
        with b.unit(f'Court bamboo blind {i}') as k:
            n = round((2.95 - z) / .075)
            for j in range(n):
                bk(k, 'Jama4', -1.68, 1.68, -.008, .008, z + j * .075 + .012, z + j * .075 + .070)
            for x in (-1.60, -.55, .55, 1.60):
                bk(k, c, x - .07, x + .07, -.014, .014, z, 2.98)
            bk(k, c, -1.72, 1.72, -.02, .02, 2.92, 3.10)
            k.rod('Jama4', (-1.68, 0, z), (1.68, 0, z), .085, n=10)
    col = 'Courts/Audience court'
    for side, sp in spots.items():
        n, tone = len(sp), {'north': 0, 'south': 1, 'west': 2, 'east': 4}[side]
        for i, s in enumerate(sp):
            if side in ('north', 'south') and i % 5 in (1, 2):
                if i % 5 == 1 and i + 1 < n and math.dist(s[:2], sp[i + 1][:2]) < AB * 1.1:
                    b.put(f'Court brocade awning {(i // 5 + tone) % 6}', *beside(s, AB / 2, .16), AZ, s[2], col=col, part='5a', sure='C')
            elif side == 'south' and i % 5 in (0, 3):
                b.put(f'Court bamboo blind {i % 2}', *beside(s, 0, .92), AF, s[2], col=col, part='5a', sure='B')
            elif i % 5 == 4 or side in ('west', 'east') and i % 3 == 1:
                b.put('Court brocade curtains', *beside(s, 0, .88), AF, s[2], col=col, part='5a', sure='C')
        for i in (range(2, n, 10) if side in ('north', 'south') else ()):       # steps up to the rooms
            j = i + (2 if i % 5 == 2 else 0)
            if j < n:
                b.put('Court arcade steps', *beside(sp[j], 0, 0), AZ, sp[j][2], col=col, part='5a', sure='C')
        if side in ('west', 'east') and n > 4:
            for j in (n // 4, 3 * n // 4):
                b.put('Court arcade steps', *beside(sp[j], 0, 0), AZ, sp[j][2], col=col, part='5a', sure='C')
    for (part, j, s), (sp, stable) in walks.items():
        if stable:
            continue
        col, n = 'Courts/South street' if part == '19' else 'Courts/North street', len(sp)
        for i in range(n):
            if (i * 5 + j * 3 + (s > 0)) % 7 in (0, 3) and i != n // 2:
                b.put(f'Court street awning {(i + j + (s > 0)) % 6}', *beside(sp[i], 0, .16), SZ, sp[i][2], col=col, part=part, sure='C')
        if n > 3:
            b.put('Court walk steps', *beside(sp[n // 2], 0, 0), SZ, sp[n // 2][2], col=col, part=part, sure='C')


# ---------------------------------------------------------------- things of daily use

def saddle(k, x, y, z, seat, cover):
    """A saddle of cloth and leather over a rail that runs along x."""
    first = len(k.F)
    for m, r, a0, long_, drop in ((cover, .27, .30, .92, .30), (seat, .31, .62, .56, .06)):
        nu, nv = 8, 8
        def at(i, j):
            u, t = i / nu * 2 - 1, (j / nv * 2 - 1) * (math.pi / 2 - (.0 if m == cover else .35))
            rr = r + (.10 * u ** 4 + (.05 if u > .8 else 0) if m == seat else 0)
            dz = -drop if abs(j / nv * 2 - 1) == 1 else 0
            return x + u * long_ / 2, y + rr * math.sin(t), z + rr * math.cos(t) + dz
        for i in range(nu):
            for j in range(nv):
                k.face(GOLD if m == cover and (i in (0, nu - 1) or j in (0, nv - 1)) else m, at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
    k.smooth[id(k.F)].append((first, len(k.F)))
    for s in (-1, 1):
        k.rod(SLATE, (x + .05, y + s * .32, z + .05), (x + .05, y + s * .34, z - .42), .015, n=4)
        k.lat(COPPER, x + .05, y + s * .34, z - .52, [(.06, 0), (.07, .02), (.05, .10), (.02, .12)], 8)


def straw(k, x, y, z, a, c, h, seed, blades=110):
    """A heap of cut straw: an uneven mound with loose stalks on it."""
    rng, first, n, rings = random.Random(seed), len(k.F), 14, 5
    lump = [[rng.uniform(.86, 1.12) for _ in range(n)] for _ in range(rings + 1)]
    def at(i, j):
        t, q = j * math.tau / n, i / rings
        r = math.sin(q * math.pi / 2) * lump[i][j % n]
        return x + a * r * math.cos(t), y + c * r * math.sin(t), z + h * math.cos(q * math.pi / 2) ** .8 * (lump[i][j % n] if i else 1.)
    for i in range(rings):
        for j in range(n):
            k.face(LOAM, at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
    k.smooth[id(k.F)].append((first, len(k.F)))
    for _ in range(blades):
        t, q, d, L = rng.uniform(0, math.tau), rng.uniform(.05, 1.02), rng.uniform(0, math.tau), rng.uniform(.10, .24)
        px, py = x + a * math.sin(q * math.pi / 2) * math.cos(t), y + c * math.sin(q * math.pi / 2) * math.sin(t)
        pz = z + h * max(0., math.cos(min(q, 1.) * math.pi / 2)) ** .8 + .02
        ux, uy, uz = L * math.cos(d), L * math.sin(d), rng.uniform(-.04, .07)
        k.face(rng.choice(('Jama4', 'Jama1', 'Jama4')), (px - uy * .05, py + ux * .05, pz), (px + uy * .05, py - ux * .05, pz), (px + ux, py + uy, pz + uz), (px + ux, py + uy, pz + uz))


def sheaf(k, x, y, z, turn, seed):
    """Stalks tied in the middle, lying on the ground."""
    rng, i = random.Random(seed), len(k.F)
    for _ in range(34):
        t, r = rng.uniform(0, math.tau), .17 * math.sqrt(rng.random())
        cy, cz = r * math.cos(t), .17 + r * math.sin(t)
        for s in (-1, 1):
            k.rod(rng.choice(('Jama4', 'Jama1', LOAM)), (0, cy * .55, .17 + (cz - .17) * .55), (s * rng.uniform(.42, .56), cy * 1.5, max(.02, .17 + (cz - .17) * 1.5)), .012, n=3)
    k.rod('Jama8', (-.03, 0, .17), (.03, 0, .17), .115, n=10)
    k.rot(i, x, y, turn, z)


def jar(k, x, y, z, r, m=OCHRE):
    k.lat(m, x, y, z, [(r * .35, 0), (r * .85, r * .45), (r, r * .95), (r * .9, r * 1.4), (r * .5, r * 1.8), (r * .42, r * 2.), (r * .6, r * 2.15), (r * .5, r * 2.15), (r * .36, r * 1.95), (.001, r * 1.9)], 14)


def goods(b):
    """Small things, each one a shape that is used many times."""
    rng = random.Random(22)

    def door(st):                                                   # stands in the blind niche of the ready arcade
        out = chisel(st)
        d = opening(0, 0, 1.16, 1.72, .60)
        wall(out, RED, -.98, .98, 0, 2.95, -.16, .10, [d], back=False)
        strip(out, WHITE, d, .05, .12, -.16, -1, .02, foot=False)
        P3['panel'](st, -.88, 2.48, .88, 2.86, -.16, -1, SLOT[RED], .05, .02)
        st.prism([(-.16, 2.95), (-.24, 2.99), (-.26, 3.06), (-.24, 3.08), (.10, 3.08), (.10, 2.95)], -1.04, 1.04, SLOT[PALE])
        leaves(st, 0, 0, 1.16, 1.72, .60, .04)
        bx(st, PALE, -.75, .75, -.55, -.16, 0, .16)
    cut(b, 'Court guard door', door)
    with b.unit('Court arms rack') as k:                            # spears, swords and round shields of the guard
        for x in (-1.15, 1.15):
            bk(k, TEAK, x - .05, x + .05, -.06, .06, 0, 1.75)
            bk(k, TEAK, x - .08, x + .08, -.32, .32, 0, .08)
        for z in (.55, 1.55):
            bk(k, TEAK, -1.2, 1.2, -.05, .05, z, z + .09)
        for i in range(9):
            x = -1. + i * .25
            k.rod(TEAK, (x, -.17, 0), (x + rng.uniform(-.03, .03), -.05, 2.25), .017, n=5)
            k.lat('Chased silver', x, -.045, 2.22, [(.018, 0), (.036, .06), (.022, .15), (.001, .23)], 4)
        for x in (-.72, 0, .72):
            i = len(k.F)
            k.lat(SLATE if x else 'Jama3', 0, 0, 0, [(.29, 0), (.285, .02), (.20, .09), (.08, .125), (.001, .13)], 18)
            for q in range(4):
                k.lat(GOLD, .13 * math.cos(q * math.pi / 2 + .78), .13 * math.sin(q * math.pi / 2 + .78), .11, [(.03, 0), (.022, .02), (.001, .03)], 6)
            k.F[i:] = [tuple((x + u, -.12 - w, 1.08 + v) for u, v, w in f) for f in k.F[i:]]
    with b.unit('Court string bed') as k:
        for x in (-.95, .95):
            for y in (-.42, .42):
                k.lat('Jama0', x, y, 0, [(.035, 0), (.05, .08), (.03, .16), (.05, .3), (.045, .46)], 8)
        for s in (-1, 1):
            k.rod(TEAK, (-.95, s * .42, .38), (.95, s * .42, .38), .03, n=6)
            k.rod(TEAK, (s * .95, -.42, .38), (s * .95, .42, .38), .03, n=6)
        for i in range(12):
            t = -.87 + i * .158
            bk(k, 'Jama4', t - .03, t + .03, -.42, .42, .385, .395)
        for i in range(5):
            t = -.34 + i * .17
            bk(k, 'Jama4', -.93, .93, t - .03, t + .03, .396, .404)
        bk(k, 'Jama5', -.86, .55, -.34, .34, .40, .46)
        k.rod('Jama9', (.72, -.30, .52), (.72, .30, .52), .11, n=12)
    with b.unit('Court water stand') as k:
        bk(k, PALE, -1.0, 1.0, -.3, .3, 0, .45)
        bk(k, RED, -1.05, 1.05, -.34, .34, .45, .52)
        for i, x in enumerate((-.68, 0, .68)):
            jar(k, x, 0, .52, .27, OCHRE if i != 1 else COPPER)
        k.lat(COPPER, .34, -.2, .52, [(.03, 0), (.055, .05), (.05, .1), (.06, .11)], 8)
    with b.unit('Court tether post') as k:
        k.lat(RED, 0, 0, -.1, [(.17, 0), (.17, .20), (.13, .25), (.10, .32), (.085, .84), (.12, .87), (.12, .93), (.08, .96), (.07, 1.02), (.12, 1.10), (.13, 1.17), (.09, 1.27), (.03, 1.32), (.001, 1.37)], 12)
        for i in range(10):
            t0, t1 = i * math.tau / 10, (i + 1) * math.tau / 10
            k.rod(SLATE, (.13, .09 * math.cos(t0), .70 + .09 * math.sin(t0)), (.13, .09 * math.cos(t1), .70 + .09 * math.sin(t1)), .012, n=5)
    with b.unit('Court manger') as k:                               # a stone trough along the back of a stable, fodder in it, a rail and rings above
        a = 1.95
        bk(k, PALE, -a, a, -.62, -.50, 0, .92)
        bk(k, PALE, -a, a, -.50, 0, 0, .55)
        bk(k, PALE, -a, -a + .14, -.50, 0, .55, .92)
        bk(k, PALE, a - .14, a, -.50, 0, .55, .92)
        bk(k, PALE, -.07, .07, -.50, 0, .55, .92)
        bk(k, RED, -a - .03, a + .03, -.66, -.47, .92, .99)
        for i in range(4):
            k.frame(RED, -1.44 + i * .96, -.63, .16, .80, .60, .05, .03)
        straw(k, -.98, -.26, .72, .82, .22, .24, 3, 60)
        straw(k, 1.0, -.26, .72, .80, .22, .20, 4, 60)
        k.rod(TEAK, (-a, -.10, 1.62), (a, -.10, 1.62), .04, n=6)
        for s in (-1, 1):
            k.rod(TEAK, (s * (a - .07), -.10, .9), (s * (a - .07), -.10, 1.66), .045, n=6)
        for x in (-1.45, -.5, .5, 1.45):
            k.lat(SLATE, x, -.10, 1.40, [(.05, 0), (.06, .02), (.05, .04)], 8)
            k.rod('Jama4', (x, -.10, 1.60), (x + .05, -.62, 1.02), .012, n=4)
    with b.unit('Court stall bar') as k:                            # timber bail between two horses
        for y in (.75, 3.15):
            k.lat(TEAK, 0, y, 0, [(.10, 0), (.10, .12), (.065, .2), (.065, 1.35), (.10, 1.42), (.08, 1.52), (.001, 1.58)], 8)
        for z in (.62, 1.12):
            k.rod(TEAK, (0, .75, z), (0, 3.15, z), .05, n=7)
    for i, (a, c) in enumerate((((0, 'Jama2'), ('Jama3', 'Jama0')), ((0, 'Jama5'), ('Jama8', 'Jama1')))):
        with b.unit(f'Court saddle rack {i}') as k:
            for x in (-1.55, 0, 1.55):
                for s in (-1, 1):
                    k.rod(TEAK, (x, s * .38, 0), (x, 0, 1.12), .045, n=6)
                k.rod(TEAK, (x, -.24, .42), (x, .24, .42), .03, n=5)
            k.rod(TEAK, (-1.7, 0, 1.12), (1.7, 0, 1.12), .055, n=8)
            saddle(k, -.80, 0, 1.0, 'Jama3', a[1])
            saddle(k, .80, 0, 1.0, c[0], c[1])
            for x in (-1.35, 1.3):                                  # harness on pegs
                for q in range(3):
                    k.rod(SLATE, (x + q * .05, -.05, 1.10), (x + q * .05 + .03, -.12, .45 + q * .12), .012, n=4)
    with b.unit('Court hay') as k:
        straw(k, 0, 0, 0, 1.25, .95, .85, 5, 260)
        for x, y, z, turn in ((-1.75, -.2, 0, .3), (-1.72, .2, 0, .15), (-1.74, 0, .30, .22), (1.7, .1, 0, 1.2)):
            sheaf(k, x, y, z, turn, x * 7 + y)
    with b.unit('Court sacks') as k:
        for x, y, z in ((-.75, 0, 0), (-.05, .1, 0), (.68, -.05, 0), (-.4, .05, .38), (.32, 0, .38), (.0, .05, .74)):
            i = len(k.F)
            k.oval(rng.choice(['Jama4', 'Jama6', 'Jama4']), 0, 0, .22, .40, .29, .23, 10)
            k.lat('Jama8', .40, 0, .19, [(.05, 0), (.09, .05), (.02, .07)], 6)
            k.rot(i, x, y, rng.uniform(-.3, .3), z)
    with b.unit('Court bales') as k:
        for x, y, z, w, m in ((-.7, 0, 0, .95, 'Jama4'), (.42, .05, 0, 1.0, 'Jama8'), (-.15, .02, .58, 1.05, 'Jama4')):
            bk(k, m, x - w / 2, x + w / 2, y - .36, y + .36, z, z + .56)
            for u in (-.28, .28):
                bk(k, SLATE, x + u - .02, x + u + .02, y - .37, y + .37, z - .0, z + .57)
        bk(k, TEAK, 1.1, 1.95, -.32, .30, 0, .55)                   # a chest with copper bands
        bk(k, TEAK, 1.07, 1.98, -.35, .33, .55, .66)
        for u in (1.25, 1.52, 1.80):
            bk(k, COPPER, u - .03, u + .03, -.36, .34, 0, .67)
    with b.unit('Court hearth') as k:                               # a brick bench with three fires and copper cauldrons
        out = ink(k)
        fires = [opening(x, .06, .5, .34, .22, res=2) for x in (-1.25, 0, 1.25)]
        wall(out, LIME, -1.95, 1.95, 0, .82, -.55, .55, [], fires, back=False)
        for f in fires:
            plate(out, SLATE, f, -.05)
            for q in range(3):
                x = (f[0][0] + f[-1][0]) / 2 + (q - 1) * .13
                k.rod(TEAK, (x, -.95, .10), (x + .03, -.15, .13), .035, n=5)
        bk(k, RED, -2.0, 2.0, -.6, .58, .82, .90)
        for x, r in ((-1.25, .40), (0, .52), (1.25, .40)):
            k.lat(COPPER, x, 0, .90, [(r * .55, 0), (r * .92, r * .25), (r, r * .6), (r * .88, r * .95), (r * 1.06, r * 1.02), (r * 1.06, r * 1.08), (r * .82, r * 1.02), (r * .80, r * .85), (.001, r * .85)], 18)
        k.rod(TEAK, (.1, .1, 1.35), (.75, -.35, 1.75), .02, n=5)
    with b.unit('Court bread oven') as k:                           # a clay oven sunk in a brick block, its mouth on top, and a domed one
        bk(k, LIME, -1.5, .1, -.7, .7, 0, .72)
        k.lat(OCHRE, -.7, 0, .72, [(.56, 0), (.52, .12), (.40, .22), (.34, .22), (.34, -.10)], 16)
        k.lat(SLATE, -.7, 0, .74, [(.34, 0), (.001, 0)], 16)
        k.lat(LIME, 1.15, 0, 0, [(.98, 0), (1., .35), (.92, .75), (.70, 1.08), (.40, 1.28), (.14, 1.34), (.14, 1.52), (.09, 1.52), (.001, 1.44)], 20)
        i = len(k.F)
        d = opening(0, .12, .62, .42, .30, res=2)
        wall(ink(k), RED, -.48, .48, 0, 1.0, -1.10, -.80, [], [d], back=False)
        plate(ink(k), SLATE, d, -.90)
        k.rot(i, 1.15, 0, 0)
    with b.unit('Court jars') as k:
        for x, y, r in ((-.95, 0, .40), (0, .12, .46), (.95, 0, .40), (.45, -.65, .30), (-.5, -.62, .28)):
            jar(k, x, y, 0, r, OCHRE)
        k.lat(TEAK, 0, .12, .985, [(.29, 0), (.29, .03), (.04, .04), (.05, .10), (.001, .11)], 12)
    with b.unit('Court firewood') as k:
        for j in range(5):
            for i in range(9 - j):
                r = .075 + rng.uniform(-.015, .015)
                x = (i - (8 - j) / 2) * .17
                k.rod(TEAK, (x, -.55 + rng.uniform(-.08, .08), .08 + j * .145), (x, .55 + rng.uniform(-.08, .08), .08 + j * .145), r, n=6)
    with b.unit('Court baskets') as k:
        for x, y, r, m in ((-.7, 0, .36, 'Jama1'), (.1, .1, .42, 'Jama0'), (.9, -.05, .36, 'Foliage2'), (.35, -.72, .30, 'Jama3')):
            k.lat('Jama8', x, y, 0, [(r * .7, 0), (r * .9, .14), (r, .30), (r * 1.05, .33), (r * .95, .33), (r * .9, .26), (.001, .26)], 14)
            for _ in range(9):
                t, q = rng.uniform(0, math.tau), rng.uniform(0, .62) * r
                k.oval(m, x + q * math.cos(t), y + q * math.sin(t), .33, .11, .11, .09, 7)
    with b.unit('Court draw well') as k:                            # a round well-head with stone posts, a beam and a wheel
        k.lat(RED, 0, 0, 0, [(1.15, 0), (1.15, .12), (1.0, .18), (1.0, .72), (1.12, .78), (1.12, .90), (.78, .90), (.78, -.6)], 24)
        k.lat(SLATE, 0, 0, .12, [(.78, 0), (.001, 0)], 24)
        for s in (-1, 1):
            bk(k, PALE, s * 1.28 - .13, s * 1.28 + .13, -.13, .13, 0, 2.35)
            k.lat(PALE, s * 1.28, 0, 2.35, [(.15, 0), (.19, .05), (.15, .16), (.001, .28)], 8)
        k.rod(TEAK, (-1.3, 0, 2.05), (1.3, 0, 2.05), .07, n=8)
        for y in (-.07, .07):
            i = len(k.F)
            k.lat(TEAK, 0, 0, -.03, [(.10, 0), (.34, 0), (.34, .06), (.10, .06)], 16)
            k.F[i:] = [tuple((h + 0, u, v + 2.05) for u, v, h in f) for f in k.F[i:]]
        k.rod('Jama4', (0, .34, 2.05), (0, .34, .55), .018, n=5)
        k.lat(COPPER, 0, .34, .22, [(.12, 0), (.17, .1), (.15, .3), (.17, .33)], 10)


def furnish(b, doors, walks):
    """Put the small things where they were used."""
    goods(b)
    col = 'Courts/Great square'
    for i, (x, y, r) in enumerate(doors):
        s, z = (x, y, r), SZ + .2
        if i % 3 != 2:
            b.put('Court guard door', *beside(s, 0, 4.30), z, r, col=col, part='3b', sure='D')
        what = (None, 'Court arms rack', 'Court string bed', None, 'Court water stand', 'Court arms rack', None, 'Court string bed')[i % 8]
        if what:                                                    # beside the door, or in the middle of a bay without one
            b.put(what, *beside(s, 0 if i % 3 == 2 else 1.35 if 'bed' not in what else -1.2, 3.85 if 'bed' not in what else 2.6), z, r + (0 if 'bed' not in what else math.pi / 2), col='Supposition/Courts/Goods', part='3b', sure='D')
        if i % 2 == 0:                                              # Tavernier 1665: horses stood tied before the doors
            b.put('Court tether post', *beside(s, RB / 2, -1.35), SZ, r + math.pi / 2, col=col, part='3b', sure='C')
    for (part, j, s), (sp, stable) in walks.items():
        if not stable:
            continue
        z = SZ - .06
        for i, spot in enumerate(sp):
            if i % 6 == 3:                                          # harness bays between the stalls
                b.put(f'Court saddle rack {i // 6 % 2}', *beside(spot, 0, 1.9), z, spot[2], col='Courts/North street', part='20', sure='C')
                b.put('Court saddle rack 1', *beside(spot, 0, 3.6), z, spot[2], col='Courts/North street', part='20', sure='C')
            elif i % 6 == 0 and i:
                b.put('Court hay', *beside(spot, 0, 3.0), z, spot[2], col='Courts/North street', part='20', sure='C')
            else:
                b.put('Court manger', *beside(spot, 0, 4.30), z, spot[2], col='Courts/North street', part='20', sure='C')
                b.put('Court stall bar', *beside(spot, 0, .2), z, spot[2], col='Courts/North street', part='20', sure='C')
            b.put('Court tether post', *beside(spot, 0, -1.5), SZ, spot[2] - math.pi / 2, col='Courts/North street', part='20', sure='C')
    col, z7, z8 = 'Supposition/Courts/Goods', PART['27']['floor'], WZ
    x0, x1, y0, y1 = W7
    for what, x, y, r in (('Court hearth', 324, 108.0, 0), ('Court hearth', 330, 108.0, 0), ('Court bread oven', 337.5, 107.6, 0), ('Court bread oven', 343, 107.6, 0), ('Court jars', 320.0, 98, .3), ('Court jars', 345.5, 99.5, 2.),
                          ('Court firewood', 327, 104.4, 0), ('Court firewood', 321.5, 103.6, 1.5), ('Court firewood', 340, 104.2, .1), ('Court baskets', 332.5, 104.2, .4), ('Court baskets', 326, 97.6, 1.2), ('Court baskets', 341, 97.4, 2.6),
                          ('Court draw well', 333, 98.8, 0), ('Court water stand', 336.6, 98.0, .1), ('Court sacks', 318.9, 107, 1.4), ('Court sacks', 346.8, 104.6, 1.7)):
        b.put(what, x, y, z7, r, col=col, part='27', sure='D')
    x0, x1, y0, y1 = W8
    for what, x, y, r in (('Court bales', 214, 137.5, 0), ('Court bales', 219.5, 137.8, .1), ('Court sacks', 240, 137.6, .1), ('Court sacks', 243, 137.9, -.2), ('Court sacks', 251.8, 121, 1.5), ('Court bales', 252.2, 130, 1.6), ('Court arms rack', 212, 113.4, math.pi),
                          ('Court arms rack', 216, 113.4, math.pi), ('Court string bed', 210.5, 132, 1.6), ('Court string bed', 210.6, 129, 1.5), ('Court water stand', 246, 113.6, math.pi), ('Court jars', 249, 114.8, 2.8), ('Court hay', 222, 115, .4), ('Court firewood', 251, 117, .2)):
        b.put(what, x, y, z8, r, col=col, part='28', sure='D')
    b.tree(231, 126, WZ + .44, 'broad', 1.1, 'Trees', '28', 'D')


# ---------------------------------------------------------------- working courts, lesser court

def working_courts(b):
    def gate(name, half, D, m2):
        court_gate(b, name, half, D, 3.4 * G, 2.75, 1.45, 5.35, 6.6, 0, m=LIME, m2=m2, band=RED, lift=SZ - WZ)
    gate('Court kitchen gate', AB, RD7 / 2, RED)
    gate('Court stores gate', AB, RD8 / 2, RED)
    x0, x1, y0, y1 = W7
    col, z = 'Courts/Working courts', PART['27']['floor']
    def kitchen(order): return lambda i, n: 'Court kitchen bay, ' + order[i % len(order)]
    row(b, (x0 + RD7, y0), (x0 + RD7, y1 - RD7), kitchen(('open', 'open', 'door', 'open', 'open')), z, col, '27', 'C')
    row(b, (x1 - RD7, y1 - RD7), (x1 - RD7, y0), kitchen(('window', 'door', 'window', 'door', 'open')), z, col, '27', 'C')
    c = (x0 + x1) / 2
    row(b, (x0 + RD7, y1 - RD7), (c - AB, y1 - RD7), kitchen(('door', 'open', 'open')), z, col, '27', 'C')
    row(b, (c + AB, y1 - RD7), (x1 - RD7, y1 - RD7), kitchen(('open', 'window', 'door')), z, col, '27', 'C')
    b.put('Court kitchen gate', c, y1 - RD7 / 2, z, 0, col=col, part='27', sure='C')
    x0, x1, y0, y1 = W8
    X0, X1, Y0, Y1, cy, z = x0 + RD8, x1 - RD8, y0 + RD8, y1 - RD8, (y0 + y1) / 2, WZ
    def store(order): return lambda i, n: 'Court store bay, ' + order[i % len(order)]
    row(b, (X0, Y0), (X0, cy - AB), store(('window', 'door', 'window')), z, col, '28', 'C')
    row(b, (X0, cy + AB), (X0, Y1), store(('window', 'door', 'window')), z, col, '28', 'C')
    row(b, (X0, Y1), (X1, Y1), store(('open', 'open', 'door', 'window')), z, col, '28', 'C')
    row(b, (X1, Y1), (X1, Y0), store(('door', 'window', 'window', 'open')), z, col, '28', 'C')
    c = AGX - 70 if False else (x0 + x1) / 2
    row(b, (X1, Y0), (c + AB, Y0), store(('window', 'door')), z, col, '28', 'C')
    row(b, (c - AB, Y0), (X0, Y0), store(('door', 'window')), z, col, '28', 'C')
    b.put('Court stores gate', x0 + RD8 / 2, cy, z, math.pi / 2, col=col, part='28', sure='C')
    b.put('Court stores gate', c, y0 + RD8 / 2, z, math.pi, col=col, part='28', sure='C')
    for name, part, blocks in (('kitchens', '27', ((W7[0], W7[0] + RD7, W7[3] - RD7, W7[3]), (W7[1] - RD7, W7[1], W7[3] - RD7, W7[3]))),
                               ('stores', '28', ((x0, X0, y0, Y0), (X1, x1, y0, Y0), (x0, X0, Y1, y1), (X1, x1, Y1, y1)))):
        with b.unit(f'Court corners {name}') as k:
            for a0, a1, e0, e1 in blocks:
                bk(k, LIME, a0, a1, e0, e1, SZ, WZ + PLAIN_ROOF)
                bk(k, RED, a0 - .06, a1 + .06, e0 - .06, e1 + .06, SZ, SZ + .7)
                bk(k, LIME, a0, a1, e0, e0 + .28, WZ + PLAIN_ROOF, WZ + PLAIN_TOP - .1)
                bk(k, LIME, a0, a1, e1 - .28, e1, WZ + PLAIN_ROOF, WZ + PLAIN_TOP - .1)
                bk(k, LIME, a0, a0 + .28, e0 + .28, e1 - .28, WZ + PLAIN_ROOF, WZ + PLAIN_TOP - .1)
                bk(k, LIME, a1 - .28, a1, e0 + .28, e1 - .28, WZ + PLAIN_ROOF, WZ + PLAIN_TOP - .1)
        b.put(f'Court corners {name}', col=col, part=part, sure='C')
    # over two arches of the kitchens: vents for the smoke, small white lanterns on the roof
    with b.unit('Court smoke lantern') as k:
        bk(k, LIME, -.7, .7, -.7, .7, 0, .5)
        for u in (-.55, .55):
            for v in (-.55, .55):
                bk(k, LIME, u - .1, u + .1, v - .1, v + .1, .5, 1.25)
        bk(k, RED, -.85, .85, -.85, .85, 1.25, 1.35)
        k.lat(LIME, 0, 0, 1.35, [(.75, 0), (.72, .25), (.5, .5), (.2, .62), (.001, .66)], 12)
    for x in (321, 326, 340.5, 346):
        b.put('Court smoke lantern', x, W7[3] - RD7 / 2, PART['27']['floor'] + PLAIN_ROOF, 0, col='Supposition/Courts', part='27', sure='D')


def lesser_court(b):
    """A quiet court between two gates that do not face each other, so nobody sees through (likely: the plans show it empty)."""
    H, t = 4.3, .72
    with b.unit('Court screen bay') as k:                           # a free-standing wall, the same on both sides
        out, a = ink(k), AB / 2
        n0 = opening(0, .75, 2.5, 2.35, 1.05, 9, 3)
        for way in (-1, 1):
            y = way * t / 2
            for h_ in (n0,):
                pts = [n0]
            wall(out, LIME, -a, a, 0, H, *sorted((y, y - way * .16), reverse=way > 0), [], [n0], back=False)
            plate(out, LIME, n0, y - way * .16)
            strip(out, RED, n0, .06, .14, y, way, .02)
            strip(out, RED, [(-1.62, .55), (-1.62, 3.80), (1.62, 3.80), (1.62, .55)], 0, .07, y, way, .02)
            bk(k, RED, -a, a, *sorted((y, y + way * .07)), 0, .5)
            bk(k, LIME, -a - .22, -a + .22, *sorted((y, y + way * .09)), .5, H)
            k.lat(VINES, 0, y - way * .16, 1.25, [(.10, 0), (.24, .14), (.26, .3), (.12, .55), (.08, .72), (.15, .84)], 10, 0, .12)
        bk(k, RED, -a, a, -t / 2 - .10, t / 2 + .10, H, H + .14)
        for i in range(5):
            k.batt(LIME, -a + (i + .5) * AB / 5, 0, H + .14, AB / 5 * .95, .60, .34)
    with b.unit('Court screen post') as k:
        bk(k, LIME, -.62, .62, -.62, .62, 0, H + .5)
        bk(k, RED, -.70, .70, -.70, .70, 0, .5)
        bk(k, RED, -.76, .76, -.76, .76, H + .5, H + .66)
        k.kiosk(LIME, 0, 0, H + .66, .62)
    court_gate(b, 'Court screen gate', 3.5 * G, 1.1, 3 * G, 3.0, 1.25, 5.25, 6.35, 0, m=LIME, m2=RED, band=RED)
    col, e = 'Courts/Lesser court', .37
    def screen(p, q):
        row(b, p, q, 'Court screen bay', SZ, col, '9c', 'D')
    screen((LX0 + .6, LY0 + e), (LX1 + .78, LY0 + e))
    screen((LX0 + .6, LY1 - e), (LX1 + .78, LY1 - e))
    screen((LX0 + e, NEY + 3.5 * G), (LX0 + e, LY1 - .6))
    screen((LX1 + e, LY0 + .6), (LX1 + e, QY0))
    for x, y in ((LX0 + .5, LY0 + .5), (LX0 + .5, LY1 - .5)):
        b.put('Court screen post', x, y, SZ, 0, col=col, part='9c', sure='D')
    b.put('Court screen gate', LX0 + e, NEY, SZ, math.pi / 2, col=col, part='9c', sure='C')
    for x, y in LESSER_TREES:
        b.tree(x, y, SZ + .1, 'broad', .42, 'Trees', '9c', 'D')


# ---------------------------------------------------------------- the step-well

def step_well(b):
    """Two stairs, a square tank and the shaft; sober grey stone, older than the fort. The pit itself is part of the ground."""
    col, part = 'Courts/Step-well', '26'
    tx, ty, h, top = *TANK, TW / 2, W6Z
    for n, r in (('north', 0), ('west', math.pi / 2)):
        tread = FLIGHTS[n][0][3]
        with b.unit(f'Court well steps {n}') as k:
            flight(k, GREY, -h, h, 0, RISERS, RISE, tread, low=-.8, nose=FLAG)
        with b.unit(f'Court well niche {n}') as k:                  # blind arch on the wall beside each flight
            out, loop = ink(k), opening(0, 0, 1.35, 1.0, .62)
            strip(out, PALE, loop, 0, .13, 0, -1, .06)
            strip(out, RED, [(-.92, -.12), (-.92, 1.92), (.92, 1.92), (.92, -.12)], 0, .08, 0, -1, .04)
            plate(out, GREY, loop, -.012)
        for i, (a, e, z, _t) in enumerate(FLIGHTS[n]):
            b.put(f'Court well steps {n}', *((tx, a) if n == 'north' else (a, ty)), z, r, col=col, part=part, sure='A')
            c = (a + e) / 2
            for u in (-1, 1):
                if i < 3 and not (n == 'west' and u < 0 and c > 199 and i < 1):
                    if n == 'north':
                        b.put(f'Court well niche {n}', tx + u * h, c, z + 1.55, -u * math.pi / 2, col=col, part=part, sure='D')
                    else:
                        b.put(f'Court well niche {n}', c, ty + u * h, z + 1.55, 0 if u > 0 else math.pi, col=col, part=part, sure='D')
    seen = {}
    for n, c, u, z, far in ROOMS:                                   # arched chambers beside the landings, closed above by the terrace
        H = round(top - z, 3)
        name = seen.get(H)
        if not name:
            name = seen[H] = f'Court well chamber {len(seen)}'
            with b.unit(name) as k:
                out, d = ink(k), opening(0, 0, 1.65, 1.45, .85)
                wall(out, GREY, -1.3, 1.3, 0, H, 0, .45, [d])
                strip(out, PALE, d, .0, .16, 0, -1, .06, foot=False)
                strip(out, RED, [(-1.05, 0), (-1.05, 2.6), (1.05, 2.6), (1.05, 0)], 0, .08, 0, -1, .04, foot=False)
                bk(k, GREY, -1.3, 1.3, .45, far, 2.75, H)
                bk(k, LIME, -.9, .9, far - .55, far - .01, 0, .42)  # a stone seat along the back
        at, r = ((tx + u * h, c), -u * math.pi / 2) if n == 'north' else ((c, ty + u * h), 0 if u > 0 else math.pi)
        b.put(name, *at, z, r, col=col, part=part, sure='C')
    # the wall between tank and shaft: a tall arch whose sill lies 8.4 m down, two blind windows and string courses above it
    sill, y0, y1 = top - 8.4, SHAFT[1] + SHAFT_ACROSS / 2, ty - h
    with b.unit('Court well arch') as k:
        out, low = ink(k), WET - 1.9
        d = opening(0, low, 1.9, sill + 2.3, 1.05)
        wall(out, GREY, -1.3, 1.3, low, top, y0 - ty, y1 - ty, [d])
        y = y1 - ty
        strip(out, PALE, d, .0, .2, y, 1, .08, foot=False)
        strip(out, RED, [(-1.42, low), (-1.42, sill + 3.85), (1.42, sill + 3.85), (1.42, low)], 0, .12, y, 1, .06, foot=False)
        for x in (-1.75, 0, 1.75):
            w = opening(x, sill + 4.7, 1.05, sill + 5.7, .55)
            strip(out, PALE, w, 0, .12, y, 1, .06)
            plate(out, SLATE if x == 0 else GREY, w, y + .012)
        for z in (sill + 4.2, sill + 6.9):
            bk(k, PALE, -h, h, y, y + .10, z, z + .16)
    b.put('Court well arch', tx + .5, ty, 0, 0, col=col, part=part, sure='A')
    b.water('Court well tank water', rect(tx - h, tx + h, ty - h, ty + h + .9), WET, col, part, 'C')
    b.water('Court well link water', rect(204.2, 206.8, y0, ty - h), WET, col, part, 'C')
    b.water('Court well shaft water', eight(*SHAFT, SHAFT_ACROSS), WET, col, part, 'C')
    with b.unit('Court well shaft rim') as k:                       # kerb round the shaft, string courses inside, and the gear for drawing water
        ring = lambda d, z: [(x, y, z) for x, y in eight(0, 0, SHAFT_ACROSS + 2 * d)]
        rings = [ring(.0, -.35), ring(-.10, -.25), ring(-.10, .0), ring(0, .06), ring(0, .72), ring(-.06, .76), ring(-.06, .88), ring(.62, .88), ring(.62, .76), ring(.55, .72), ring(.55, 0)]
        for a, c in zip(rings, rings[1:]):
            for i in range(8):
                k.face(PALE if a[0][2] >= .72 else GREY, a[i], a[(i + 1) % 8], c[(i + 1) % 8], c[i])
        for z in (-3., -5.6):
            band = [ring(0, z), ring(-.12, z + .06), ring(-.12, z + .22), ring(0, z + .28)]
            for a, c in zip(band, band[1:]):
                for i in range(8):
                    k.face(PALE, a[i], a[(i + 1) % 8], c[(i + 1) % 8], c[i])
        for s in (-1, 1):
            bk(k, GREY, s * 3.75 - .25, s * 3.75 + .25, -.25, .25, 0, 3.1)
            bk(k, PALE, s * 3.75 - .32, s * 3.75 + .32, -.32, .32, 3.1, 3.25)
        k.rod(TEAK, (-3.9, 0, 2.85), (3.9, 0, 2.85), .13, .11, 10)
        for x in (-.9, .9):
            i = len(k.F)
            k.lat(TEAK, 0, 0, -.08, [(.12, 0), (.36, 0), (.42, .02), (.42, .05), (.33, .08), (.42, .11), (.42, .14), (.36, .16), (.12, .16)], 18)
            k.F[i:] = [tuple((x + w, u, 2.85 + v) for u, v, w in f) for f in k.F[i:]]
            k.rod('Jama4', (x, .38, 2.85), (x, .38, -6.8 if x < 0 else -.9), .025, n=5)
            k.lat('Jama8', x, .38, -7.3 if x < 0 else -1.4, [(.05, 0), (.24, .12), (.26, .35), (.20, .5), (.22, .54)], 10)
    b.put('Court well shaft rim', *SHAFT, top, 0, col=col, part=part, sure='C')
    x0, x1, yy0, yy1 = extent(W6)
    with b.unit('Court well parapet') as k:                         # low walls along the pit, open at the head of each stair
        def kerb(xa, xb, ya, yb):
            bk(k, GREY, xa, xb, ya, yb, top - .02, top + .62)
            bk(k, PALE, xa - .05, xb + .05, ya - .05, yb + .05, top + .62, top + .74)
        t = .42
        kerb(tx + h, tx + h + t, ty - h - t, yy1)
        kerb(tx - h - t, tx - h, ty + h, yy1)
        kerb(x0, tx - h - t, ty + h, ty + h + t)
        kerb(x0, tx + h, ty - h - t, ty - h)
        for x, y in ((tx + h + t / 2, yy1), (tx - h - t / 2, yy1), (x0, ty + h + t / 2), (x0, ty - h - t / 2)):     # posts at the heads of the stairs
            bk(k, GREY, x - .36, x + .36, y - .36, y + .36, top - .02, top + 1.35)
            bk(k, PALE, x - .43, x + .43, y - .43, y + .43, top + 1.35, top + 1.48)
            k.kupola(LIME, x, y, top + 1.48, .36, .42, 0, False)
        for i in range(5):                                          # low piers along the long sides
            y = ty + h + 5 + i * 5.
            for x in (tx + h + .30, tx - h - .30):
                bk(k, GREY, x - .30, x + .30, y - .30, y + .30, top, top + .90)
                bk(k, PALE, x - .34, x + .34, y - .34, y + .34, top + .90, top + .98)
        for i in range(4):
            x = x0 + 5 + i * 5.
            for y in (ty + h + .30, ty - h - .30):
                bk(k, GREY, x - .30, x + .30, y - .30, y + .30, top, top + .90)
                bk(k, PALE, x - .34, x + .34, y - .34, y + .34, top + .90, top + .98)
    b.put('Court well parapet', col=col, part=part, sure='C')
    with b.unit('Court well terrace steps') as k:                   # from the ground up to the rim
        flight(k, GREY, -2.4, 2.4, 0, 8, 1.3 / 8, .36, nose=FLAG)
        for s in (-1, 1):
            bk(k, GREY, *sorted((s * 2.4, s * 2.8)), 0, 8 * .36, 0, 1.3 + .3)
            bk(k, PALE, *sorted((s * 2.36, s * 2.84)), -.04, 8 * .36, 1.6, 1.7)
    m = 3.5 * G
    b.put('Court well terrace steps', x0 - 1 - 8 * .36, ty, SZ, -math.pi / 2, col=col, part=part, sure='C')
    b.put('Court well terrace steps', tx - 9, 340 - m - 8 * .36, SZ, 0, col=col, part=part, sure='C')
    b.put('Court well terrace steps', tx, yy1 + 1 + 8 * .36, SZ, math.pi, col=col, part=part, sure='C')
    for x, y, s in ((198, 354.5, 1.05), (190.5, 353.8, .85), (215.8, 357, 1.), (216.2, 372, .9)):
        b.tree(x, y, SZ, 'broad', s, 'Trees', '26', 'D')


def details(b, walks):
    """Trees along the canal and a few kiosks on the long roofs."""
    for x, y, s in TREES:
        b.tree(x, y, SZ + .06, 'broad', s, 'Trees', '19' if y < 0 else '20', 'D')
    for (part, j, s), (sp, stable) in walks.items():
        if len(sp) > 8:
            for i in (len(sp) // 4, 3 * len(sp) // 4) if len(sp) > 13 else (len(sp) // 2,):
                z = SZ + ((5.13 + .36 - .06) if stable else W_TOP + .38)
                b.put('Court kiosk', *beside(sp[i], 0, 2.6), z, sp[i][2], col='Supposition/Courts', part=part + ('a' if s < 0 else 'b'), sure='D')


VIEWS = {
    'overview': ((60, -330, 210), (250, 20, 0), 26),
    'square': ((SX0 + 3, 3.2, SZ + 1.2 + 1.6), (CX + 20, -9, 2.2), 24),
    'triple_gate': ((CX - 7.5, 52.5, SZ + 1.6), (CX + 1.6, SY, 3.0), 23),
    'south_street': ((CX + 7.5, -120, SZ + 1.6), (CX - 6, -190, 1.6), 24),
    'audience': ((BX0 - 9, -55, AZ + 1.6), (AX1 - 18, 30, 3.0), 26),
    'red_curtain': ((452, QM + 7, QZ + 1.6), (QX0, QM - 1, 2.0), 26),
    'step_well': ((206.6, 377.7, W6Z + 1.65), (204.3, 354, -4.6), 20),
    'x_guard': ((132, 70, SZ + 1.6), (137, SY + 4, 1.6), 24),
    'x_tank': ((150, 24, SZ + 1.6), (167, 2, -1.2), 24),
    'x_stall': ((178, 262, SZ + 1.6), (187, 271, .4), 22),
    'x_awning': ((268, 71, AZ + 1.6), (280, AY + 2, 2.4), 24),
    'north_street': ((CX - 7, 172, SZ + 1.6), (CX + 9, 215, 1.2), 24),
}


def build(b):
    cut_everything(b)
    with b.unit('Court kiosk') as k:
        k.kiosk(RED, 0, 0, 0, 1.55)
    with b.unit('Court kiosk small') as k:
        k.kiosk(RED, 0, 0, 0, 1.32)
    with b.unit('Court white kiosk') as k:
        k.kiosk(PEARL, 0, 0, 0, 1.32)
    cut(b, 'Court stable back', stable_back)
    captain_porch(b)
    gates(b)
    doors, spots, walks = arcades(b)
    corners(b)
    water_works(b)
    stairs(b)
    railing(b)
    hangings(b, spots, walks)
    furnish(b, doors, walks)
    working_courts(b)
    lesser_court(b)
    step_well(b)
    details(b, walks)
    if 'check=1' in sys.argv:
        check(b, spots, walks)


def check(b, spots, walks):
    """With check=1 on the command line: compares what was built with the plan, then walks the ways a visitor takes. Rays look for the
    floor 10 cm at a time: no step higher than 26 cm, and 1.9 m free above."""
    import tc_ground
    tc_ground.lay(b, [zone('check floor', rect(-900, 1400, -900, 1000), -1., LOAM, rank=-9), *ZONES], 'Check')
    bpy.context.view_layer.update()
    scene, graph, far = bpy.context.scene, bpy.context.evaluated_depsgraph_get(), 0
    local, objects = {}, [o for o in b.root.all_objects if o.type == 'MESH']
    def points(o):
        if o.data not in local:
            local[o.data] = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get('co', local[o.data])
        m = np.array(o.matrix_world)
        return local[o.data].reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    def box_of(part, words, low=-99., high=99.):
        p = np.concatenate([points(o) for o in objects if o.get('part') in part and any(w in o.data.name for w in words)])
        p = p[(p[:, 2] > low) & (p[:, 2] < high)]
        return [float(f(p[:, i])) for i in (0, 1) for f in (np.min, np.max)] + [float(p[:, 2].max())]
    def say(code, what, want, got, tol=.3):
        nonlocal far
        out = max(abs(a - c) for a, c in zip(want, got)) > tol
        far += out
        print('PLAN', code, what, '| wanted', ' '.join(f'{v:.2f}' for v in want), '| got', ' '.join(f'{v:.2f}' for v in got), '| OUT' if out else '')
    ring = lambda q, d: [q[0] - d, q[1] + d, q[2] - d, q[3] + d]
    e3, e5, e9, w = extent(PART['3']['shape']), extent(PART['5']['shape']), extent(PART['9a']['shape']), 'Ground | Court '
    say('3', 'paved square', e3, box_of(('3',), [w + 'square'])[:4])
    say('3a', 'tank', extent(PART['3a']['shape']), box_of(('3a',), [w + 'tank'])[:4])
    say('3b', 'outer walls', ring(e3, SD), box_of(('3b',), ['guard back', 'corner square'], .5, 3)[:4])
    say('3b', 'tips', [SZ + SQ_TOP], box_of(('3b',), ['Arcade bay'])[4:])
    say('5', 'court', e5, box_of(('5',), [w + 'audience'])[:4])
    want = ring(e5, AD)
    want[1] = AXE
    say('5a', 'outer walls', want, [AX0 - AD, *box_of(('5a',), ['audience bay', 'corner audience'], 1, 3)[1:4]])
    say('5a', 'tips', [PART['5a']['top']], box_of(('5a',), ['audience bay'])[4:])
    say('5b', 'platform', extent(PART['5b']['shape']), box_of(('5b',), [w + 'railed'])[:4])
    say('9a', 'court', e9, box_of(('9a',), [w + 'private'])[:4], .9)
    say('9b', 'outer walls', [e9[0], e9[1], e9[2], e9[3]], box_of(('9b',), ['private bay', 'corner private'], 1, 1.8)[:4])
    say('9b', 'tips', [QZ + PART['9b']['top']], box_of(('9b',), ['private bay'])[4:])
    say('9c', 'court', extent(PART['9c']['shape']), box_of(('9c',), [w + 'lesser |', w + 'lesser'], -1.01, -.99)[:4], .9)
    for part, y0, y1 in (('19', S0, S1), ('20', N0, N1)):
        say(part, 'street', extent(PART[part]['shape']), box_of((part,), [w + ('south' if part == '19' else 'north') + ' street'])[:4])
        want = [PART[part + 'a']['shape'][0][0], PART[part + 'b']['shape'][1][0], y0, y1]
        say(part + 'ab', 'outer walls', want, box_of((part + 'a', part + 'b'), ['street bay', 'stable back', 'street strip'], .5, 3)[:4], .3)
        say(part + 'ab', 'tips', [SZ + STREET_TOP], box_of((part + 'a', part + 'b'), ['street bay', 'Arcade bay'])[4:])
    for part in ('21a', '21b', '21c'):
        say(part, 'gate', extent(PART[part]['shape']), box_of((part,), ['triple gate'], -.9, 0)[:4])
    say('22', 'canal, along', [min(q[1] for q in PART['22']['shape']), MOUTH], box_of(('22',), [w + 'canal north', w + 'canal south'])[2:4], 8 * G)
    x0, x1, y0, y1 = extent(W6)
    say('26', 'stairs', [x0, TANK[0] + TW / 2, SHAFT[1] - SHAFT_ACROSS / 2, y1], box_of(('26',), [w + 'step-well north', w + 'step-well west', w + 'step-well tank', w + 'step-well shaft'], -99, .29)[:4])
    say('26', 'depth of the shaft', [W6Z - 14.3], [float(min(points(o)[:, 2].min() for o in objects if 'step-well shaft' in o.data.name))])
    say('27', 'outer walls', extent(PART['27']['shape']), box_of(('27',), ['kitchen bay', 'corners kitchens'], 1, 3)[:4])
    say('28', 'outer walls', W8, box_of(('28',), ['store bay', 'corners stores'], 1, 3)[:4])
    say('27, 28', 'tops', [WZ + PLAIN_TOP] * 2, [box_of(('27',), ['kitchen bay'])[4], box_of(('28',), ['store bay'])[4]])

    def walk(name, *way):
        nonlocal far
        z, rise, room, bad = way[0][2] if len(way[0]) > 2 else SZ, 0., 9., []
        way = [q[:2] for q in way]
        for (ax, ay), (cx, cy) in zip(way, way[1:]):
            n = max(1, round(math.dist((ax, ay), (cx, cy)) / .1))
            for i in range(n + 1):
                x, y = ax + (cx - ax) * i / n, ay + (cy - ay) * i / n
                hit, at, *_ = scene.ray_cast(graph, (x, y, z + .75), (0, 0, -1), distance=3)
                if not hit:
                    bad.append((round(x, 1), round(y, 1), 'no floor'))
                    break
                step = at.z - z
                if abs(step) > .26:
                    bad.append((round(x, 1), round(y, 1), f'step {step:+.2f}'))
                rise, z = max(rise, abs(step)), at.z
                up, over, *_ = scene.ray_cast(graph, (x, y, z + .30), (0, 0, 1), distance=1.6)
                if up:
                    bad.append((round(x, 1), round(y, 1), f'only {over.z - z:.2f} high under {_[2].name}'))
        far += bool(bad)
        print('WALK', name, f'| ends at {z:+.2f} | highest step {rise:.2f} |', bad[:3] or 'free')
    y = -BRIDGES[1][0]
    walk('bazaar, bridge, drum house', (110.2, 0, PF), (128, 0), (146, y), (186, y), (HX0 - 3.2, 0))
    walk('drum house to the railed platform', (HX1 + 1.4, 0, AZ), (BX0 - 3, 0), (BX0 + 12, 0))
    walk('platform from the north', ((BX0 + BX1) / 2, BY1 + 5, AZ), ((BX0 + BX1) / 2, BY1 - 5))
    for s, n in ((-1, 'south'), (1, 'north')):
        walk(f'{n} gate of the audience court', (AGX, s * 70, AZ), (AGX, s * 96))
        walk(f'small {n} gate', (AX0 + 6, s * WGY, AZ), (SX1 - 6, s * WGY))
        walk(f'{n} triple gate', (CX - 10.5 * G, s * 75), (CX - 10.5 * G, s * 96))
        sp = spots[n][2]
        walk(f'up to the {n} rooms', (*beside(sp, 0, -4), AZ), beside(sp, 0, 2.5))
    walk('to the red curtain and in', (AX1 - 4, NEY, AZ), (LX0 + 9 * G, NEY), (LX0 + 9 * G, QM - .9), (QX0 + 12, QM - .9))
    x = QX0 + QD + (QX1 - QX0 - QD) / 2
    for s in (-1, 1):
        walk('private court, door ' + ('north' if s > 0 else 'south'), (x, QM), (x, QM + s * 30))
    sp = walks['19', 1, -1][0]
    sp = sp[len(sp) // 2]
    walk('up to the raised walk', beside(sp, -4, -WALK - .5), beside(sp, 0, -WALK - .5), (beside(sp, 0, -.6)))
    walk('Delhi Gate', (CX - 5, S0 + .2, PART['23']['floor']), (CX - 5, S0 + 12))
    walk('north gate over the palace canal', (CX + 10.5 * G, 312), (CX + 10.5 * G, 333))
    for y in SGATES + NGATES:
        for s in (-1, 1):
            walk(f'side gate {y:.0f} {"west" if s < 0 else "east"}', (CX + s * 14, y), (CX + s * 27, y))
    walk('step-well from the north', (TANK[0], W6[4][1] + 6), (TANK[0], TANK[1] + TW / 2 + .5))
    walk('step-well from the west', (W6[0][0] - 6, TANK[1]), (TANK[0] - TW / 2 - .5, TANK[1]))
    walk('kitchens', ((W7[0] + W7[1]) / 2, W7[3] + 4), ((W7[0] + W7[1]) / 2, W7[3] - 8))
    walk('stores, west', (W8[0] - 4, (W8[2] + W8[3]) / 2), (W8[0] + 12, (W8[2] + W8[3]) / 2))
    walk('stores, south', ((W8[0] + W8[1]) / 2, W8[2] - 4), ((W8[0] + W8[1]) / 2, W8[2] + 11))
    print(f'CHECK tc_courts: {far} not right')


def stable_back(st):
    """Stores behind the stables: fodder, harness and the grooms' beds. Only the outside shows."""
    outer_wall(st, RB, SA, -.0, 5.35)
    slab(st, RB, 5.0, SA, 5.0, top=.36)
    bx(st, LIME, -RB / 2, RB / 2, SA - .3, SA, 5.36, 5.85)


def captain_porch(b):
    """The seat of the officer of the guard in the middle of each side: one broad arch, edged with marble, a pavilion on the roof."""
    with b.unit('Court captain porch') as k:
        out, a = ink(k), 3.2
        w, s, r, zr = 5 * G, 2.55, 1.75, 5.5
        loop = opening(0, 0, w, s, r, 9, 4)
        bk(k, FLAG, -a - .12, a + .12, -.62, 0, -.2, 0)             # its own step in front
        wall(out, RED, -a, a, 0, zr, -.15, .75, [loop])
        strip(out, WHITE, loop, .09, .20, -.15, -1, .03, foot=False)
        fr = [(-w / 2 - .4, 0), (-w / 2 - .4, 4.85), (w / 2 + .4, 4.85), (w / 2 + .4, 0)]
        strip(out, WHITE, fr, 0, .10, -.15, -1, .03, foot=False)
        strip(out, PALE, fr, .15, .30, -.15, -1, .06, foot=False)
        for u in (-1, 1):
            rosette(k, u * w * .38, -.15, s + r - .05, .27, -1)
            shaft(k, u * (a - .13), -.15, 0, 7.2, .13, PALE, WHITE)
        lozenges(k, -a + .3, a - .3, -.15, 5.02, .28, -1, WHITE)
        # the room: white walls, a door to the chamber behind, a raised seat
        bk(k, LIME, -a, a, 4.6, SD, 0, zr)
        for u in (-1, 1):
            bk(k, LIME, *sorted((u * a, u * (a - .5))), .75, 4.6, 0, zr)
            niche_panel(k, u * 1.75, 4.6, .9, 1.0, 1.9, -1, LIME, RED, 5)
        d = opening(0, 0, 1.3, 1.9, .65)
        strip(out, RED, d, 0, .16, 4.6, -1, .06, foot=False)
        plate(out, TEAK, d, 4.57)
        for z in (.3, 1.1, 1.8):
            bk(k, TEAK, -.62, .62, 4.52, 4.58, z, z + .1)
        bk(k, RED, -2.5, 2.5, 2.6, 4.3, 0, .42)
        bk(k, RUG, -2.3, 2.3, 2.7, 4.2, .42, .44)
        k.rod(SILK[3], (-.7, 4.0, .62), (.7, 4.0, .62), .17, n=14)
        bk(k, LIME, -a, a, -.15, SD, zr, zr + .3)
        i = len(k.F)
        skirt(k, PALE, -a, a, -.15, SD, zr + .1, .7, .2, .9, RED)
        bk(k, PALE, -a, a, -.15, .2, zr + .3, zr + .55)
        n = 8
        for j in range(n):
            k.batt(RED, (j + .5) * 2 * a / n - a, .02, zr + .55, 2 * a / n * .98, .72, .28)
        i = len(k.F)
        bangla(k, 4.6, 2.5, 2.2, RED, LIME)
        k.rot(i, 0, 2.2, 0, zr + .3)
