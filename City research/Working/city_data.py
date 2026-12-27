"""city_data.py : the Red Fort of about 1670, part by part.

Axes: metres. x = 0 at the Lahori Gate, east (towards the river) is +x, north is +y, the palace axis is y = 0.
Levels: metres above or below today's roadway through the Lahori Gate (survey 211.60 m).
gaz = 0.812 m, the length that fits both the standing fort and the measured Rang Mahal.

Certainty
  A  measured   still standing or dug up, and measured (about 1.5 m, up to 3 m at the far north and south ends)
  B  recorded   size written down in the 1600s, place fitted to the standing buildings (about 3 to 6 m)
  C  likely     a regular part shown on the old plans (both later than 1750), not placed or not named by any writer of the 1600s (about 8 to 10 m); label it as supposition if built
  D  unknown    only on the 1840s plan, or its place is not recorded; do not build as fact
"""
G = 0.812
SRC = {
    'TSS': 'Total station survey of the fort, map dated 2006 (CRCI for the Archaeological Survey of India)',
    'XX': 'Measured plan and section along the main axis, 1:1000, 2006-07 (CRCI for the Archaeological Survey of India)',
    'TAPE': "G. Sanderson's taped plan, about 1912, in Delhi Fort: a Guide",
    'WARIS': 'Waris, Padshahnama, about 1656 (translated by S. A. N. Rezavi, 2010-11)',
    'SALIH': 'Muhammad Salih Kanbo, Amal-i Salih, about 1660',
    'TAVERNIER': 'J.-B. Tavernier, Travels in India, visit of 1665',
    'BERNIER': 'F. Bernier, letter of 1663',
    'ALAMGIR': 'Alamgirnama, about 1668',
    'DUG': 'J. P. Tucker, excavation of the Rang Mahal garden, 1907-08',
    'LIST': 'Zafar Hasan, List of Monuments, 1916',
    'P1840': 'Plan of the 1840s (your picture; the same drawing as British Library map X/1659)',
    'JAIPUR': 'Jaipur plan, after 1750',
    'OSM': 'Present map (OpenStreetMap), checked against the tape',
}
def box(cx, cy, w, d): return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def octagon(cx, cy, across):
    from math import cos, sin, pi
    r = across / 2 / cos(pi / 8); return [(cx + r * cos(pi / 8 + k * pi / 4), cy + r * sin(pi / 8 + k * pi / 4)) for k in range(8)]

# outer face of the curtain wall, clockwise from the south-west
WALL = [(-3.4, -326), (-3.4, 325), (79, 409), (114, 487), (125.6, 530), (135, 551.6), (137.3, 553), (162.8, 555.8), (168, 554.8), (184, 544.9), (207.5, 528.6), (404, 406.5), (484.6, 324), (484.6, -325), (403, -405.2), (75.5, -405.2)]
# 21 towers with the 4 beside the two main gates: 7 round on the straight walls, 14 eight-sided (Salih, Waris); the survey shows the same shapes; the lost tower at the north tip is assumed eight-sided
TOWERS = [  # x, y, across, shape, certainty
    (-2.2, -323.8, 9.6, 'octagon', 'A'), (77.6, -403.9, 9.8, 'octagon', 'A'), (250.5, -405.1, 8.5, 'round', 'A'), (331, -405.4, 8.5, 'round', 'A'), (403.9, -404.2, 9.8, 'octagon', 'A'), (482.6, -323.8, 13, 'octagon', 'A'),
    (486.1, 49.8, 8.7, 'octagon', 'A'), (482.6, 323.8, 13, 'octagon', 'A'), (403, 403.2, 13, 'octagon', 'A'), (137, 550, 10, 'octagon', 'C'), (108.5, 474.7, 8.8, 'round', 'A'), (77.5, 403.9, 9.6, 'octagon', 'A'),
    (-1.9, 323.7, 9.8, 'octagon', 'A'), (-3.2, 220.6, 8.7, 'round', 'A'), (-3.3, 118, 8.7, 'round', 'A'), (-3.2, -117.9, 8.7, 'round', 'A'), (-3.1, -220.7, 8.8, 'round', 'A')]

P = []  # code, name, kind, outline, floor, top (above the floor), certainty, sources, note
def add(code, name, kind, shape, floor, top, cert, src, note=''): P.append(dict(code=code, name=name, kind=kind, shape=shape, floor=floor, top=top, cert=cert, src=src, note=note))

# ---- 1 gates and the main axis -------------------------------------------------------------------------------------
add('1', 'Lahori Gate', 'gate', rect(-9.6, 16.8, -24.7, 24.7), 0.26, 35.8, 'A', 'TSS XX', 'above the plinth: roof 21.2, east parapet 22.7, turret kiosks 33.8, minaret tips 35.8')
add('1a', 'Lahori Gate outwork (year not known)', 'outwork', rect(-53.3, -9.6, -36.7, 36.7), 0.0, 11.1, 'A', 'XX TAPE', "stands today, but no writer of the 1600s mentions it, so 1670 is not proved; Aurangzeb's by tradition; its own gate opens NORTH; corner kiosk tips 18.1")
add('2', 'Covered bazaar (Chhatta Chowk)', 'hall', rect(16.8, 109.6, -12.8, 12.8), 0.2, 11.4, 'A', 'XX TSS', '8 + 8 bays of 4.17, clear street 7.9, upper floor 4.2, vault 10.5')
add('2a', 'Open octagon of the bazaar', 'court', octagon(58.2, 0, 15.1), 0.2, 11.9, 'A', 'XX', '15.1 x 15.5, open to the sky; the 30 ft (9 m) of the books is one side of it, not its width; side doors north and south')
add('2b', 'East portal of the bazaar', 'gate', rect(100.3, 109.6, -15.6, 15.6), 0.2, 10.9, 'A', 'XX')
sx0, sx1 = 109.6, 109.6 + 140 * G; sy = 100 * G
add('3', 'Great square (Jilaukhana)', 'court', rect(sx0, sx1, -sy, sy), -1.0, 0, 'B', 'WARIS SALIH TAPE', '200 x 140 gaz')
add('3a', 'Tank at the crossing', 'water', box(164.4, 0, 24, 24), -1.0, 0, 'C', 'JAIPUR P1840', 'only on plans later than 1750; no writer of the 1600s mentions it')
A = 10.0
add('3b', 'Arcades round the great square', 'range', ('ring', rect(sx0, sx1, -sy, sy), A), -1.0, 6.8, 'B', 'SALIH TAVERNIER P1840', 'one storey likely, not stated; low rooms used by the guard of nobles (Tavernier 1665); height from views, 6.4 to 7.4')
add('4', 'Drum house (Naubat Khana)', 'hall', box(227, 0, 21.4, 30.2), 0.19, 17.0, 'A', 'TSS XX TAPE', 'west roof edge 14.1; east parapet 17.0; two kiosks on the EAST edge, tips 21.9')
cx0, cx1 = sx1 + A, sx1 + A + 160 * G; cy = 102 * G
add('5', 'Court of public audience', 'court', rect(cx0, cx1, -cy, cy), -0.2, 0, 'B', 'WARIS SALIH TSS', '204 x 160 gaz; today it rises from -0.45 at the drum house to +0.1 at the hall')
add('5a', 'Arcades round the audience court', 'range', ('ringE', rect(cx0, cx1, -cy, cy), A, 369.6), 0.0, 6.9, 'B', 'BERNIER TSS', 'one storey, nothing above (Bernier 1663); rooms two deep, floor about 1.07 up; eaves 5.4; the long range on one side held the best royal horses (Tavernier)')
add('5b', 'Railed platform', 'court', rect(cx1 - 60 * G, cx1, -52 * G, 52 * G), 0.3, 0, 'B', 'WARIS SALIH', '104 x 60 gaz, red stone rail')
add('6', 'Hall of public audience (Diwan-i-Am)', 'hall', rect(340.6, 359.0, -27.2, 27.2), 1.29, 11.3, 'A', 'TSS XX TAPE', '67 x 24 gaz; roof 8.3, parapet 11.3, two roof kiosks 16.3; ceiling 7.2')
add('6a', 'Rooms behind the throne', 'hall', rect(359.0, 370.0, -11, 11), 0.0, 7.4, 'A', 'XX TAPE', 'two floors; throne alcove 2.7 above the hall floor')
# ---- 2 river palaces, chained by tape from the Rang Mahal -------------------------------------------------------------
add('7', 'Rang Mahal (Imtiyaz Mahal)', 'palace', rect(463.4, 484.5, -23.8, 23.8), 0.20, 9.8, 'A', 'TSS XX TAPE', 'roof 7.5 falling to 7.3, parapet 9.8, four corner kiosks 12.7 without their lost gilt domes')
add('7a', 'Rang Mahal garden', 'garden', rect(369.8, 463.4, -46.8, 46.8), -1.05, 0, 'A', 'DUG TAPE TSS', 'an exact square of 307 ft; the floor of the palace is 1.25 above it')
add('7b', 'Rang Mahal garden tank', 'water', box(417, 0, 38.4, 37.6), -1.05, 0, 'A', 'DUG TSS', 'bed 0.9 below the garden; 22 candle niches in two rows where the water falls')
add('7c', 'Garden arcade, north', 'range', rect(371.5, 463.4, 46.8 - 6, 46.8), -1.05, 5.5, 'B', 'WARIS DUG', '7 gaz deep; 2,000 small gilt domes along the top')
add('7d', 'Garden arcade, south', 'range', rect(371.5, 463.4, -46.8, -46.8 + 6), -1.05, 5.5, 'B', 'WARIS DUG')
add('8', 'Khas Mahal and Musamman Burj', 'palace', rect(462.5, 484.6, 41.3, 59.3), 0.26, 6.8, 'A', 'TSS OSM TAPE', 'gilt dome on the tower, its exact shape unknown; its balcony is of 1808')
add('9', 'Hall of private audience (Diwan-i-Khas)', 'palace', rect(463.5, 484.7, 73.7, 101.3), 0.27, 8.6, 'A', 'TSS TAPE', '34 x 26 gaz; floor 1.26 above its court; four roof kiosks')
add('9a', 'Court of private audience', 'court', rect(463.5 - 60 * G, 463.5, 87.5 - 35 * G, 87.5 + 35 * G), -1.0, 0, 'B', 'WARIS SALIH TSS', '70 x 60 gaz')
add('9b', 'Arcades of the private court', 'range', ('three', rect(463.5 - 60 * G, 463.5, 87.5 - 35 * G, 87.5 + 35 * G), 5 * G), -1.0, 5.7, 'B', 'WARIS SALIH', 'red stone, 5 gaz deep, on three sides; west gate with the red curtain')
add('9c', 'Lesser court west of it', 'court', rect(378, 414, 52, 112), -1.0, 0, 'C', 'JAIPUR P1840', 'way from the public to the private court; the red curtain hung in the gate between the two')
add('10', 'Hammam', 'palace', [(444.9, 134.7), (444.9, 119.4), (458.9, 119.4), (458.9, 115.4), (463.6, 115.4), (463.6, 114.1), (484.6, 114.1), (484.6, 134.7)], 0.2, 5.6, 'A', 'TSS TAPE')
add('11', 'Moti Masjid', 'mosque', rect(416.9, 437.7, 119.4, 134.6), 0.0, 11.3, 'A', 'ALAMGIR TSS', '1659 to 1663-64; court wall 5.0, hall 7.6, 11.3 is the top of the marble domes of after 1857; the first three domes were gilt metal and smaller')
add('12', "Jahanara's palace (Mumtaz Mahal)", 'palace', rect(459.6, 484.5, -141.0, -114.3), 0.0, 7.5, 'A', 'TSS TAPE WARIS')
add('12a', "Jahanara's garden court", 'garden', rect(457.5 - 67 * G, 457.5, -127.65 - 33.5 * G, -127.65 + 33.5 * G), -1.2, 0, 'B', 'WARIS', '67 gaz square; ground still buried today')
add('12b', 'Eight-sided tank', 'water', octagon(457.5 - 33.5 * G, -127.65, 25 * G), -1.2, 0, 'B', 'WARIS JAIPUR', '25 gaz across')
add('13', 'Second garden of her mansion', 'garden', rect(484 - 20 - 60 * G, 464, -223 - 41 * G, -223 + 41 * G), -1.2, 0, 'C', 'WARIS P1840', '82 x 60 gaz with a red hall over the river; its place is not written down, the plans put it here')
add('13a', 'Red stone hall over the river', 'palace', rect(464, 484, -238, -208), 0.0, 7, 'C', 'WARIS P1840')
add('14', 'Garden by the south river tower (Asad Burj)', 'garden', rect(416, 464, -314, -272), -1.2, 0, 'C', 'JAIPUR P1840')
# ---- 3 great gardens -------------------------------------------------------------------------------------------------
add('15', 'Hayat Bakhsh garden', 'garden', rect(282, 463.5, 135, 316.5), -1.36, 0, 'A', 'WARIS TSS TAPE', '250 gaz with its terrace, 225 planted: it measures 224; beds about 35 square, four to a quarter')
add('15a', 'Great tank', 'water', box(372.8, 225.4, 46.5, 48.2), -1.0, 0, 'A', 'SALIH LIST TSS', '60 gaz square; bed 1.0 below the walks; no building in it before 1842')
add('15b', 'Four channels in stone walks', 'cross', (372.8, 225.4, 282, 463.5, 144.5, 306.3, 6 * G, 20 * G), -1.0, 0, 'A', 'WARIS TSS', 'channels 6 gaz, walks 20 gaz')
add('15c', 'North pavilion', 'palace', box(372.8, 311.7, 14.5, 10.9), 0.52, 7.4, 'A', 'TSS LIST', 'Sawan or Bhadon: the old writers disagree')
add('15d', 'South pavilion', 'palace', box(372.7, 139, 14.5, 10.9), 0.55, 7.4, 'A', 'TSS LIST')
add('16', 'River terrace', 'terrace', rect(463.5, 484.6, 135, 316.5), 0.2, 0, 'A', 'WARIS TSS', '26 gaz wide, 1.6 above the garden')
add('16a', 'Red pavilion later called Moti Mahal', 'palace', box(474.05, 225.4, 22 * G, 30 * G), 1.4, 7, 'B', 'WARIS', 'white-plastered red stone; two porches 30 x 7 gaz of five arches, a room 15 x 8 between, four roof kiosks; stood in 1648')
add('16b', 'Red-stone twin of the Shah Burj pavilion', 'palace', rect(463.6, 484.6, 136, 147), 0.43, 6.8, 'C', 'WARIS SALIH', 'same plan as 16c in plastered red stone, at the end by the Hammam; exact place not recorded')
add('16c', 'Shah Burj pavilion', 'palace', rect(463.6, 484.6, 306.4, 317.4), 0.43, 6.8, 'A', 'TSS LIST', 'white marble, hall 15 x 6 gaz with a room each side; the water enters here down a marble slope')
add('17', 'Moonlight garden (Mahtab Bagh)', 'garden', rect(190.8, 279, 161.4, 289.4), -1.2, 0, 'C', 'WARIS JAIPUR P1840', 'the garden is in Waris, its outline only on the later plans; the name is not found in any writer of the 1600s')
add('17a', 'Its long tank and channel', 'cross', (234.9, 225.4, 190.8, 279, 173, 278, 4 * G, 9), -1.2, 0, 'C', 'WARIS JAIPUR', '4 gaz channel')
add('17b', 'Red pavilion (Lal Mahal)', 'palace', box(234.9, 225.4, 16 * G, 10 * G), -0.6, 6, 'B', 'WARIS', '16 x 10 gaz, in the MIDDLE of the garden with the stream running through it; the Jaipur plan shows a building at the north end instead')
add('18', 'Long garden north of it', 'garden', rect(189.2, 282, 316.5 - 30 * G, 316.5), -1.2, 0, 'B', 'WARIS P1840', '116 x 30 gaz (94 m): it fills the 93 m strip between street and garden wall')
# ---- 4 streets and water ---------------------------------------------------------------------------------------------
hw = 20 * G; c = 164.4  # the passage of the Delhi Gate
add('19', 'South street, open to the sky', 'street', rect(c - hw, c + hw, -388, -sy - A), -1.0, 0, 'B', 'WARIS BERNIER P1840', '40 gaz wide; a raised walk 1.2 wide along each side, 1.5 to 1.8 high (Bernier; Tavernier gives about 0.65)')
add('19a', 'Its arcades, west', 'range', rect(c - hw - 8.5, c - hw, -388, -sy - A), -1.0, 6.5, 'B', 'SALIH BERNIER P1840', 'one storey likely, not stated; height guessed')
add('19b', 'Its arcades, east', 'range', rect(c + hw, c + hw + 8.5, -388, -sy - A), -1.0, 6.5, 'B', 'SALIH BERNIER P1840', 'one storey likely, not stated; height guessed')
add('20', 'North street', 'street', rect(c - hw, c + hw, sy + A, 317), -1.0, 0, 'B', 'WARIS SALIH P1840', 'royal stables along it')
add('20a', 'Its arcades, west', 'range', rect(c - hw - 8.5, c - hw, sy + A, 317), -1.0, 6.5, 'B', 'SALIH P1840', 'one storey likely, not stated; height guessed')
add('20b', 'Its arcades, east', 'range', rect(c + hw, c + hw + 8.5, sy + A, 317), -1.0, 6.5, 'B', 'SALIH P1840', 'one storey likely, not stated; height guessed')
for k, y0, y1 in (('21a', sy, sy + A), ('21b', -sy - A, -sy), ('21c', 317, 327)): add(k, {'21a': 'North triple gate of the square', '21b': 'South triple gate of the square', '21c': 'North triple gate, to the stables'}[k], 'gate', rect(c - 14, c + 14, y0, y1), -1.0, 9, 'C', 'JAIPUR P1840', 'height not recorded')
add('22', 'Canal of the streets and square', 'canal', [(c, 324), (c, -388)], -1.0, 0, 'B', 'WARIS SALIH BERNIER', '4 gaz wide')
add('22a', 'Canal feeding the palaces', 'canal', [(88, 402), (142, 380), (142, 323.8), (477, 323.8)], -0.5, 0, 'C', 'P1840 JAIPUR', 'no writer of the 1600s says where the water crossed the fort wall; inside, it came first to the Shah Burj')
add('22b', 'Stream of Paradise (Nahr-i Bihisht)', 'canal', [(473.7, 312), (473.7, -139)], 0.1, 0, 'A', 'WARIS TSS', '4 gaz; runs through every river palace')
# ---- 5 Delhi Gate, other gates, bridge --------------------------------------------------------------------------------
add('23', 'Delhi Gate', 'gate', rect(139.7, 189.2, -411, -388), -0.3, 34, 'A', 'TSS', 'parapet 22.7 above its passage; twin of the Lahori Gate; its two stone elephants were ordered away late in 1668')
add('23a', 'Delhi Gate outwork (year not known)', 'outwork', rect(133.1, 195.9, -455, -405.4), -0.3, 11, 'A', 'TSS TAPE', "stands today; Aurangzeb's by tradition, probably built 1663-65 but not proved; its own gate opens WEST")
add('24', 'Water Gate and outwork', 'outwork', [(484.6, -331), (484.6, -360), (449, -360)], -7.4, 7, 'C', 'TSS P1840 LIST', "probably Aurangzeb's, not dated; stairs drop 6.7 to the river")
add('25', "Jahangir's bridge", 'bridge', [(176, 556), (193, 602), (201, 599), (184, 553)], 0.0, 0, 'C', 'LIST P1840', '1621-22, five arches; destroyed by the railway')
add('26', 'Step-well (Baoli)', 'well', [(176, 340), (200, 340), (200, 329.5), (211, 329.5), (211, 377), (201.5, 377), (201.5, 348), (176, 348)], 0.3, 0, 'A', 'TSS LIST', 'older than the fort; stairs from north and west meet at a square tank (205, 343.5), eight-sided shaft just south of it (206, 334.5), 6.5 across, 14.3 deep')
# ---- 6 quarters ------------------------------------------------------------------------------------------------------
add('27', 'Court north of the audience court', 'range', rect(312, 354, cy + A + .5, 117), -0.5, 6, 'C', 'P1840 JAIPUR', 'called the kitchens by writers of the 1870s and later; nobody in the 1600s says where the kitchens were')
add('28', 'Court north of the drum house', 'range', ('ring', rect(200, 262, 104, 148), 7), -0.5, 6, 'C', 'JAIPUR P1840', 'use not recorded')
add('29', 'Garden court with a square tank', 'garden', rect(310, 369, -246, -183), -1.0, 0, 'C', 'JAIPUR P1840', 'largest inner garden court of the women')
add('29a', 'Its halls on four sides', 'range', ('ring', rect(310, 369, -246, -183), 6), -1.0, 6, 'C', 'JAIPUR P1840')
add('29b', 'Its tank', 'water', box(340, -214, 15, 15), -1.0, 0, 'C', 'JAIPUR P1840')
add('30', 'Court of four long beds', 'garden', rect(256, 304, -241, -190), -1.0, 0, 'C', 'JAIPUR P1840')
add('30a', 'Its halls', 'range', ('ring', rect(256, 304, -241, -190), 6), -1.0, 6, 'C', 'JAIPUR P1840')
add('31', 'Court east of the street', 'court', rect(208, 246, -241, -190), -1.0, 0, 'C', 'JAIPUR P1840')
add('31a', 'Its rooms', 'range', ('ring', rect(208, 246, -241, -190), 6), -1.0, 6, 'C', 'JAIPUR P1840')
add('32', 'Court with a five-arched hall', 'court', rect(86, 139, -247, -198), -1.0, 0, 'C', 'JAIPUR P1840', 'seat of the Nazir on the Jaipur plan')
add('32a', 'Its rooms', 'range', ('ring', rect(86, 139, -247, -198), 6), -1.0, 6, 'C', 'JAIPUR P1840')
add('33', 'Garden south of the bazaar', 'garden', rect(18, 99, -84, -26), -1.0, 0, 'C', 'JAIPUR P1840')
add('34', 'Garden north of the bazaar', 'garden', rect(18, 70, 27, 80), -1.0, 0, 'C', 'JAIPUR P1840')
add('Z1', 'North-west quarter', 'zone', rect(12, 138, 100, 318), -1.0, 0, 'D', 'BERNIER P1840', 'called the workshops by later writers; Salih puts workshops in the rows along the two streets, Bernier saw large halls in many places')
add('Z2', "Women's quarter", 'zone', [(192, -98), (412, -98), (412, -372), (192, -372)], -1.0, 0, 'D', 'BERNIER P1840', 'courts, gardens, running water; the house lots on your plan are later')
add('Z3', 'South-west quarter', 'zone', [(12, -100), (139, -100), (139, -385), (78, -385), (12, -318)], -1.0, 0, 'D', 'JAIPUR P1840', 'mostly open ground on the Jaipur plan')
add('Z4', 'Northern yards', 'zone', [(128, 440), (160, 548), (190, 535), (282, 476), (255, 440)], -0.2, 0, 'D', 'P1840', 'stables by tradition; the stables recorded in the 1600s are along the north street')
add('Z5', "Vineyard and north gardens (Angur Bagh)", 'zone', rect(222, 330, 334, 440), -0.2, 0, 'D', 'WARIS P1840', '170 x 130 gaz recorded; it touched the Hayat Bakhsh garden, the side is not stated')
SALIMGARH = [(303, 726), (260, 701), (254, 703), (227, 665), (223, 660), (195, 628), (190, 629), (195, 599), (327, 523), (354, 504), (361, 500), (451, 434), (496, 409), (508, 403), (508, 413), (504, 458), (478, 615), (476, 651), (445, 714), (443, 727), (320, 732), (303, 726)]  # present map, about 3 m
LATER = [('Zafar Mahal, in the great tank', '1842'), ('Hira Mahal, on the river terrace', '1842'), ('Balcony on the Musamman Burj', '1808-09'), ('Wooden mosque south of the garden', '1750'), ('Stone bridges at the two gates', '1811; wooden drawbridges before'),
         ("Nazir's block inside the great square", 'after 1750'), ('House in the south-east corner of the audience court', 'after 1750'), ('Naumohalla, the "new quarter" of princes\' houses', '1700s to 1840s'), ('House lots and blind lanes either side of the south street', '1700s to 1840s'),
         ('Zinat Mahal and lanes north of the bazaar', '1840s'), ('Mosques south and north-west of the bazaar', '1837-57'), ("Triangular garden and princes' houses north of the canal", 'early 1800s'), ('Marble domes of the Moti Masjid', 'after 1857')]
HEIGHTS = [  # what, the model now, the truth
    ('Ground of the private palace courts', '0.0', '-1.0'), ('Rang Mahal garden', '0.0', '-1.05'), ('Hayat Bakhsh garden beds', '0.0', '-1.36'), ('River terrace', '0.0', '+0.2'), ('Rang Mahal floor', '+1.15', '+0.20'), ('Khas Mahal floor', '+1.15', '+0.26'), ('Diwan-i-Khas floor', '+1.37', '+0.27'), ('Diwan-i-Am floor', '+1.24', '+1.29'),
    ('River outside the wall', '-17.0', 'about -9.6'), ('Foot of the river wall', 'under water', '-7.4'), ('Bed of the ditch', '-12.2', 'about -8.2'), ('Town ground', '-3.8', 'about 0'), ('Wall-walk behind the merlons', '+17.0', '+15.4'), ('Tips of the merlons', '+18.9', 'about +18.8'), ('Drum house, roof and kiosk tips', '13.4 and 18.7', '14.1 and 22.0'), ('Diwan-i-Am, floor to parapet', '9.3, no kiosks', '11.3, kiosks to 16.4'), ('Khas Mahal, floor to top', '7.8', '6.8'), ('Moti Masjid, tips of the domes', '14.3', '11.3 or lower'), ('Bazaar upper floor', '4.65', '4.2'), ('Bazaar vault', '11.9', '10.5'), ('Lahori Gate, minaret tips', '35.1', '36.1')]
MISSING = ['Canal down the middle of both streets and through the square', 'Canal bringing the water in from the north-west', 'Triple gates of the square and of the north street', 'Railed platform, 84 m wide, before the Diwan-i-Am', 'Arcaded court before the Diwan-i-Khas, with the red curtain gate', "Jahanara's garden with its eight-sided tank", 'South palace garden, corner garden, Water Gate', 'Red pavilion of the Moonlight garden; long garden north of it', 'Two red-stone pavilions on the river terrace', "Jahangir's bridge landing; two of the 21 wall towers", 'Lower walk behind the walls, with rooms under it', 'Raised walks along both sides of the south street']
WRONG = [  # there, but the wrong size, place or kind
    ('Wall towers', '24 m across, round', '9 to 13 m; 7 round, 14 eight-sided'), ('Hayat Bakhsh garden', '137 × 131', '182 × 182'), ('its great tank', '16 × 16', '47 × 48'), ('Rang Mahal garden', '67 × 68', '94 × 94'), ('its tank', '16 × 16', '38 × 38'), ('Moonlight garden', '103 × 131', '88 × 128, and 50 m west'), ('Tank in the great square', '24 × 24', 'about the same, 39 m west'), ('Before the Diwan-i-Khas', 'a garden', 'a paved court, 49 × 57'), ('House courts', '68 near-copies', 'layout of 1670 not known')]
