"""audit.py : measures the finished .blend against the plan, by casting rays at it. It knows nothing of how the file was made.

    blender -b "<the city>.blend" --factory-startup -P audit.py [-- report.csv]

Three checks: extent and top of every building (from its own meshes), floors and grounds (rays from above), and walls and towers (rays from
outside, 24 directions to a tower, so a round one can be told from an eight-sided one). Prints what is out of tolerance; exits with 1 if anything is.
"""
import csv
import math
import os
import statistics
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'City research', 'Working'))
import city_data as C                                               # noqa: E402

s = bpy.context.scene
for c in bpy.data.collections:
    if c.name.startswith(('QM6 Light and air', 'QM6 Trees', 'QM6 Cameras')):
        c.hide_viewport = True                                      # rays must not stop at haze or leaves
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
rows, bad = [], 0


def note(what, want, got, tol):
    global bad
    ok = got is not None and abs(got - want) <= tol
    bad += not ok
    rows.append((what, f'{want:.2f}', 'nothing' if got is None else f'{got:.2f}', f'{tol:.2f}', 'ok' if ok else 'OUT'))


def ray(at, way, far=400.):
    hit, p, n, _i, ob, _m = s.ray_cast(graph, Vector(at), Vector(way).normalized(), distance=far)
    return (p, n, ob) if hit else (None, None, None)


def floor(x, y, z):
    p = ray((x, y, z), (0, 0, -1), 60)[0]
    return p.z if p else None


# ---- 1. buildings
boxes = {}
for ob in s.objects:
    code = ob.get('part')
    if code and ob.type == 'MESH' and not ob.data.name.startswith('QM6 Ground') and ob.visible_get():
        w = np.array(ob.matrix_world)
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get('co', co)
        at = co.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
        lo, hi = at.min(0), at.max(0)
        a, b = boxes.get(code, (lo, hi))
        boxes[code] = np.minimum(a, lo), np.maximum(b, hi)
for p in C.P:
    if p['kind'] in ('hall', 'palace', 'mosque', 'gate') and p['cert'] in 'AB':
        if p['code'] not in boxes:
            bad += 1
            rows.append((f'{p["code"]} {p["name"]}', 'a building', 'nothing', '', 'OUT'))
            continue
        lo, hi = boxes[p['code']]
        if p['code'] == '2' and '2b' in boxes:
            hi = hi.copy()
            hi[0] = max(hi[0], boxes['2b'][1][0])               # the outline of the bazaar in the survey includes its east portal
        xs, ys = zip(*p['shape'])
        if p['code'] == '8':                                        # so does that of the Khas Mahal its river tower
            xs = (*xs, *(x + width / 2 for x, y, width, _, _ in C.TOWERS if x > 480 and 40 < y < 60))
        # steps, eaves and balconies stand out from the drawn walls, so the box may be larger but hardly smaller
        for side, want, got in (('west', min(xs), lo[0]), ('east', max(xs), hi[0]), ('south', min(ys), lo[1]), ('north', max(ys), hi[1])):
            out = (want - got) if side in ('west', 'south') else (got - want)
            bad += not -.9 <= out <= 4.5
            rows.append((f'{p["code"]} {p["name"]}, {side} side', f'{want:.2f}', f'{got:.2f}', '-0.9 to +4.5', 'ok' if -.9 <= out <= 4.5 else 'OUT'))

# ---- 2. floors and grounds
LEVELS = [
    ('Roadway in the Lahori Gate', 0, (( -4, .6), (2, -.6)), 2.5, .35), ('Street of the bazaar', .2, ((30, 0), (80, 1), (92, -1)), 3., .12),
    ('Great square', -1., ((130, 40), (200, -50), (200, 50)), 4, .15), ('Tank bed or water in the square', -1.5, ((157, 5), (171, -6)), 3, 1.0),
    ('Court of public audience', -.2, ((260, 30), (290, -50), (300, 60)), 4, .15), ('Railed platform', .3, ((325, 20), (330, -25)), 4, .25),
    ('Hall of public audience', 1.29, ((349, 0), (346, 14), (352, -14)), 4, .12), ('Walks of the Rang Mahal garden', -1.05, ((438.3, 10), (438.3, -10), (395.7, 12)), 4, .15),
    ('Rang Mahal', .20, ((470, 14), (474, -14)), 3, .12), ('Khas Mahal', .26, ((472, 46), (474.5, 52)), 2.2, .25), ('Diwan-i-Khas', .27, ((468, 95), (466, 87), (474, 87.5)), 3, .12),
    ('Hammam', .2, ((452, 120), (465, 126)), 2, .35), ('Moti Masjid', 0, ((431, 127),), 3, .35), ('Garden beds of the Hayat Bakhsh', -1.36, ((320, 180), (430, 280), (320, 280)), 3, .45),
    ('River terrace', .2, ((468, 180), (468, 275)), 4, .25), ('South street', -1., ((157, -150), (157, -300), (172, -220)), 4, .15), ('North street', -1., ((157, 150), (172, 250)), 4, .15),
    ('Ditch, water or bed', -7.6, ((-15, 200), (-15, -200), (300, -417)), 8, .8), ('River', -9.6, ((560, 0), (620, 200)), 8, .5), ('Town', 0, ((-90, 150), (-90, -150)), 30, .8),
]
for name, want, spots, up, tol in LEVELS:
    got = [z for z in (floor(x, y, want + up) for x, y in spots) if z is not None]
    note(name + ', level', want, statistics.median(got) if got else None, tol)

# ---- 3. the wall and its towers
walls = [('west', (-60, 170), (1, 0)), ('west', (-60, -170), (1, 0)), ('south', (300, -445), (0, 1)), ('south', (380, -445), (0, 1)), ('river', (560, -170), (-1, 0)), ('river', (560, 180), (-1, 0))]
for name, at, way in walls:
    p = ray((*at, 5. if name != 'river' else -3.), (*way, 0))[0]
    want = {'west': -3.4, 'south': -405.2, 'river': 484.6}[name]
    note(f'Wall, {name} face at {at}', want, None if p is None else p.y if name == 'south' else p.x, 1.3)
for name, (x, y), way in (('west', (-3.4, 170), (1, 0)), ('west', (-3.4, -270), (1, 0)), ('south', (300, -405.2), (0, 1))):
    # a strip 3 m long across the wall, so it meets a merlon and not only the gap between two
    line = [(d / 4, floor(x + way[0] * d / 4 + way[1] * a, y + way[1] * d / 4 + way[0] * a, 30)) for d in range(-4, 25) for a in np.arange(0, 3, .3)]
    z = [h for _d, h in line if h is not None]
    note(f'Tips of the merlons, {name}', 18.8, max(z) if z else None, .5)
    walk = [h for d, h in line if h is not None and 2 < d < 5]
    note(f'Wall-walk, {name}', 15.4, statistics.median(walk) if walk else None, .4)
for x, y, across, kind, _sure in C.TOWERS:
    inwards = math.atan2(-y, 240 - x)
    r, turn = {}, []
    for k in range(-14, 15):                                        # the outer half in steps of 5 degrees
        a = inwards + math.pi + math.radians(k * 5)
        level = -2. if x > 480 and 40 < y < 60 else 6.              # the river tower is all windows higher up
        p, n, _ob = ray((x + 25 * math.cos(a), y + 25 * math.sin(a), level), (-math.cos(a), -math.sin(a), 0), 25)
        if p:
            r[k] = math.hypot(p.x - x, p.y - y)
            if abs(n.z) < .4:
                turn.append((r[k], abs((math.degrees(math.atan2(n.y, n.x) - math.atan2(p.y - y, p.x - x)) + 180) % 360 - 180)))
    if len(r) < 20:
        note(f'Tower at {x:.0f}, {y:.0f}: rays that hit', 29, len(r), 9)
        continue
    v = sorted(r.values())
    middle = v[:max(8, len(v) * 2 // 3)]                            # the curtain walls at the sides are farther out
    wide = 2 * statistics.fmean(middle)
    note(f'Tower at {x:.0f}, {y:.0f}: metres across', across, wide, 1.6)
    # The face of a round tower looks straight out everywhere; that of an eight-sided one is up to 22 degrees off, 11 in the middle.
    off = statistics.median([t for d, t in turn if d <= middle[-1]] or [90])
    looks = 'round' if off < 5 else 'octagon' if off < 20 else 'neither'
    bad += looks != kind
    rows.append((f'Tower at {x:.0f}, {y:.0f}: shape', kind, f'{looks} (face {off:.0f} degrees off)', '', 'ok' if looks == kind else 'OUT'))

# ---- 4. nothing that does not belong
people = [o.name for o in bpy.data.objects if 'ttendant' in o.name]
bad += bool(people)
rows.append(('Human figures', '0', str(len(people)), '0', 'ok' if not people else 'OUT'))
if '--' in sys.argv:
    with open(sys.argv[sys.argv.index('--') + 1], 'w', newline='', encoding='utf-8-sig') as f:
        csv.writer(f).writerows([('What', 'Plan', 'Model', 'Tolerance', 'Result'), *rows])
for r in rows:
    if r[-1] != 'ok':
        print('OUT  ', ' | '.join(r[:-1]))
print(f'AUDIT: {len(rows)} checks, {bad} out of tolerance; certainty: ' + ', '.join(f'{k} {sum(o.get("certainty") == k for o in s.objects)}' for k in ('measured', 'recorded', 'likely', 'supposition')))
sys.exit(1 if bad else 0)
