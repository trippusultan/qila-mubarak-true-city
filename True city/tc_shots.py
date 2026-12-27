"""tc_shots.py : the cameras of the finished file and the lamps in the new halls.

eye and aim in metres, mm on a 36 mm wide sensor, shape = width / height, ev = exposure steps on top of EXPOSURE, focus in metres (left out:
the distance to the aim). Views from the ground stay level and shift the lens, so walls stand upright; level=False looks down.
"""
EXPOSURE = -.45


def shot(name, eye, aim, mm, ev=0., shape=16 / 9, f=8., level=True, **more):
    return dict(name=name, eye=eye, aim=aim, mm=mm, ev=ev, shape=shape, f=f, level=level, frame=1, **more)


SHOTS = [
    shot('The whole fort from the south-west', (-330, -560, 330), (245, -10, 0), 30, level=False),
    shot('The palaces across the Yamuna', (700, 150, -7.0), (484, 60, 7), 38, -.9, 2.2),
    shot('Lahori Gate from the town', (-128, 34, 1.7), (-22, 2, 15), 30),
    shot('Covered bazaar', (21, -.5, 1.9), (62, .3, 4.6), 26, .7, f=5.6, focus=14),
    shot('Open court of the bazaar', (52.4, -5.2, 1.9), (61, 4.6, 5.4), 20, .9, f=5.6),
    shot('Great square and drum house', (118, -26, .7), (212, 3, 7), 28),
    shot('South street with its canal', (157.5, -112, .75), (165, -300, 8), 26),
    shot('Audience court and Diwan-i-Am', (296, -30, 1.4), (346, 0, 6), 28),
    shot('Diwan-i-Am, the pillared hall', (345, 23, 3.0), (352, -6, 5.2), 26, .35, f=5.6),
    shot('Rang Mahal over its garden tank', (392, -9, .7), (464, 1, 5), 30),
    shot('Rang Mahal, the lotus basin', (462.7, 0, 1.45), (480.1, 0, 2.15), 25, .15, f=5.6, focus=9),
    shot('Khas Mahal and the Stream of Paradise', (473.9, 26, 1.7), (473, 60, 3.6), 26, .1),
    shot('Diwan-i-Khas over its court', (432, 68, .8), (474, 88, 4.6), 30),
    shot('Diwan-i-Khas, along the stream', (474.1, 98.7, 1.5), (474.3, 82.5, 2.8), 26, .3, f=5.6, focus=9),
    shot('Moti Masjid', (451, 127, 12.5), (421, 127, 5.5), 30, .15, level=False),
    shot('Hayat Bakhsh garden from the air', (300, 118, 62), (400, 252, 0), 30, level=False),
    shot('Garden channel and north pavilion', (369.5, 262, .5), (373.5, 306, 3.8), 30, .1),
    shot('Shah Burj and the river terrace', (470.5, 268, 1.8), (473.5, 306, 6.5), 28),
    shot('Quarters south of the square', (118, -418, 88), (300, -190, 0), 32, level=False),
    shot('Wall walk', (1.2, -84, 17.1), (-2.4, -44, 17.1), 34, .2),
]

LAMPS = [                                                           # kind, x, y, a height in open air over the floor, size
    *(('Candlestick', x, y, 2.9, 1.) for x in (344, 355) for y in (-12, 12)),
    *(('Lantern', x, y, 2.2, 1.) for x in (222, 232) for y in (-1.6, 1.6)),
    *(('Candlestick', x, y, 1.8, 1.) for x in (468.5, 478.5) for y in (47, 54)),
    *(('Lantern', 372.8 + i * 3.5, y, 2., 1.) for i in (-1, 1) for y in (139, 311.7)),
    *(('Lantern', x, 312, 2., 1.) for x in (468, 480)),
    *(('Lantern', x, 124, 1.8, 1.) for x in (450, 463, 478)),
]
