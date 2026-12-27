> First research notes. Some figures here were corrected later: see the three "check" files in this folder. city_data.py and the sheets hold the final values.

# THE PLANS - working notes

Model axes: metres, x = 0 at the Lahori Gate, +x east, +y north. gaz = 0.82 m unless said otherwise. All "own measurement" numbers come from scripts in `city/plans_scripts` (fit.py, fit2.py, parts.py, unfit.py, jaipur.py, blmatch.py).
Date target 1670. Things that are later carry their date.

## 1. The owner's plan (plan3.png)

- It is Plate II of Gordon Sanderson, "Shah Jahan's Fort, Delhi", Archaeological Survey of India Annual Report 1911-12 (Calcutta 1915), facing p. 4. Title: Old plan of Delhi Fort, copied from an old drawing, no scale. Signed by Sanderson, Superintendent, Muhammadan and British Monuments, Northern Circle. Lithotype by W. Griggs, London. The red labels on the owner's copy are modern; who added them was not found.
- Largest copy: https://archive.org/details/in.ernet.dli.2015.207521 leaf n23, 5078 x 6752 px, black and white. Second: https://archive.org/details/in.ernet.dli.2015.35495 leaf n17, 3527 x 5540. Grey photo 3000 x 2019: https://dome.mit.edu/handle/1721.3/44929
- Printed legend: 1 Lahore gate, 2 vaulted arcade, 3 Naqqar Khana, 4 Diwan-i-Amm, 5 Asad Burj, 6 Mumtaz Mahal, 7 Rang Mahal, 8 Musamman Burj, 9 Diwan-i-Khas, 10 Hammam, 11 Moti Masjid, 12 Hira Mahal, 13 Moti Mahal, 14 Shah Burj, 15 Zafar Mahal, 16 Hayat Bakhsh garden, 17 Mahtab Bagh, 18 Delhi gate, 19 Jahangir's Bridge. Hira Mahal and Zafar Mahal (both 1842) are drawn, so the source is later than 1842.
- Sanderson p. 4 says of it: "Its measurements are, unfortunately, not to be relied on". He says it was unpublished, that the parterres of Hayat Bakhsh are wrong, and that the north and south parts are the careful ones.
- THE SOURCE DRAWING, or its twin (well inferred; no text says which sheet Sanderson copied). The fort part of the British Library map X/1659 (Urdu map of Shahjahanabad, 1846-47) is the same drawing. I fitted the copy on the cover of Liddle's book to Plate II with 17 points: rms 10 px of 5078 = 2.8 m, max 16 px, and seven inner points not used in the fit fall 4-32 px off. Every inner wall matches. Sanderson's copy is squeezed 8 per cent north-south against that cover picture (if the cover picture itself is not stretched).
- X/1659 is in colour. Red marks the fort walls, Chatta, the two big squares, both streets, the garden walls, the courts of Diwan-i-Khas, Rang Mahal and Mumtaz Mahal, the Baradari court and three store courts. Thin black lines mark the rest. Red = the public masonry of the first plan; black = lesser or later houses. This reading is mine (well inferred).
- Copies of X/1659 on the web: cover of Swapna Liddle, Shahjahanabad: Mapping a Mughal City (Roli), 2558 x 2560 px, https://scroll.in/article/1048859/a-new-book-revives-works-of-a-mapmaker-who-depicted-in-1846-how-shahjahanabad-had-evolved (local plans/web/roli2.jpg).
- BEST COPY OF ALL for tracing: a clean vector redrawing of the same plan with romanised labels in the Indian nomination file to UNESCO, https://whc.unesco.org/uploads/nominations/231rev.pdf , pdf p. 97 (printed p. 93), titled as the state of 1648; pdf p. 113 (printed p. 108) for Aurangzeb with barbicans and Moti Masjid. Local: plans/web/UNESCO_plan_1648_vector.png (3459 x 6418) and plans/web/unesco_plans.pdf. WARNING: it is the 1840s map with a few things taken off, not evidence for 1648. It still shows Zinat Mahall, the Naumohalla blocks, the Water Gate outwork and the mosque south of Chatta.
- No section or elevation belongs to Plate II. Related drawings by Sanderson: plan with taped feet and inches, https://archive.org/details/guidetobuildings00delh leaf n116; bird's-eye view of 1912, same book n118 and https://dome.mit.edu/handle/1721.3/44946 . Modern long section X-X' 1:1000, CCMP 2009: https://web.archive.org/web/20101224025219/http://asi.nic.in/ccmp_dwg_pdf/ (1-composed_section_A2.pdf).
- Museum catalogue 1926 (https://archive.org/details/in.gov.ignca.22314 , n73-77) lists other old plans: K.2 (1807-1832), J.90 photograph of an old plan, K.1, K.3 after Fergusson, K.4 after the Mutiny.

## 2. Other plans

| Plan | Date | What it adds | Link |
|---|---|---|---|
| Nidhamal, BL Add.Or.1790, gouache 800 x 735 mm | c. 1750 | Walls, gates and buildings in elevation; centre left blank; labels in Urdu and English such as Angur-i Bagh and Bagh-i Gulabi | https://searcharchives.bl.uk/catalog/032-003263700 |
| Jaipur plan, Devanagari labels | 18th c. (Liddle); drawn things fix it after about 1663 (barbicans, Moti Masjid) and before 1842 (no Hira or Zafar Mahal); guess: after 1750 (a pillared building where the Chobi Masjid stood) | A true plan with rooms, 50 to 90 years older than the owner's plan | image: https://scroll.in/article/1048859/... ; local plans/web/roli1.png 1263 x 737 |
| BL X/1659 | 1846-47 | Source of Plate II and of Hearn's plan; about 1:2800, about 1 x 1 m | Ehlers and Krafft 1993, https://archive.org/details/in.ernet.dli.2015.463536 |
| Hearn, "The Palace before 1857", 400 ft to 1 inch | 1906 from a plan of about 1847 by an Indian artist | English names on the same drawing | https://archive.org/details/b28711038 leaf n212, facing p. 160 |
| Fanshawe, scale in feet | 1902 | Independent plan; corrects Fergusson | https://archive.org/details/delhipastpresent00hcfa leaf n61, facing p. 23 |
| Fergusson type (Carr Stephen, Murray, Guide) | 1865-1912 | Public courts only; Diwan-i-Am court drawn too wide | https://archive.org/details/b28709548 leaf n236 |
| Mukherji grid reconstruction, 100 gaz = 82 m | 1993-2003 | Shahjahani grid | https://archive.org/details/AzeemDefaiQilaWarisDescriptionOfDelhiFort n17-19 |
| Mukherji Map 1, based on the 1850 map | 2010 | Caption only in web text | https://usiofindia.org/pdf/USI%20Journal%20Apr%20-%20June%202010-41-44.pdf |
| CCMP map 1:3000, Mughal / colonial / modern | 2006-07 | Real survey of what stands | web.archive.org link above, 12-pre-mughal-col-mod.pdf |
| Harvey plan, Ordnance Survey zincograph | August 1857 | City plan, not the inside of the fort | https://artsandculture.google.com/asset/delhi/GQFUnv-2ICzB7g |

Labels on X/1659 inside the fort as given by Liddle: Darwaza Salimgarh, Chhatta Chowk, Bazaar-e Dehli Darwaza, Naumohalla, Meena Bazaar, Khurd Rang Mahal, Asad Burj, hammam, Khizri Darwaza, Nazarat, Baradari. Romanised by the UNESCO redrawing: Astabal (two), Baghichah (three), Baghichah Jahangir, Makan Badshah, Nahr Shutur Galu, Masjid, Zinat Mahall, Chattah Chawk, Darwazah Chattah, Chandni Mahal, Rasta Bakht Burj.

## 3. Pixel to metre fits

Control points: the CCMP 1:3000 survey map gives the true bastions (rms 4.0 m, max 6.9 against the brief's points). True bastions: SW (0,-322) and (80,-401); W wall (-2,-218), (-1,-115), (-2,120), (-1,223); NW (4,321); (81,406); (114,474); S wall (252,-403), (333,-403); SE (405,-399); Delhi Gate (164,-397); NE tower (405,405).
NORTH TIP: the old outline north of the railway survives on the CCMP map at about (137,552), (166,557), (193,542). The present wall there is a British rebuild. So the 1670 tip lay 35-60 m north of the present wall, and the brief's corners (212,533) and (150,510) are not the first ones.

| Plan | Similarity rms | Affine rms / max | Rubber sheet, leave-one-out median / rms / max |
|---|---|---|---|
| Owner's plan (Plate II, 28 points) | 25 m | 13.2 / 22 m | 7.0 / 12 / 36 m |
| UNESCO vector plan (28) | 14.7 m | 14.1 / 27 m | 8.4 / 11 / 28 m |
| Hearn 1906 (27) | 16.6 m | 15.1 / 30 m | 7.3 / 13 / 35 m |
| Fanshawe 1902 (28) | 26 m | 26 / 50 m | 12.5 / 20 / 54 m |
| Jaipur 18th c. (17) | - | - | 24 / 31 / 52 m |

Owner's plan, affine on the body of the fort (22 points, rms 11.3 m): x = 0.26010 px + 0.00161 py - 421.34 ; y = -0.00627 px - 0.30186 py + 1287.85 (px, py on the 5078 x 6752 scan). Scale differs: 0.260 m/px east-west, 0.302 north-south, so the plan is squeezed 14 per cent north-south. In plan3.png pixels (1353 x 1941): x about (px-240)/1.545 - 5, y about 327 - (py-717)/1.42.
UNESCO vector plan at 560 dpi: one scale of 0.257 m/px both ways, no squeeze. Use it, not Plate II, for tracing.
Checks not used in the fits: baoli shaft true (209,346), owner's plan (196,341), UNESCO (193,339), Hearn (196,333), Fanshawe (217,335). East end of Chatta true 113, owner's plan 117, UNESCO 116. (The modern Salimgarh gate at (293,477) falls on the stair drawn on the owner's plan at (290,476), but they are not the same thing, so this is no check.)
So expect about 7-15 m error on inner courts, and up to 28 m around the south side of Hayat Bakhsh, where Plate II squeezes the garden (137 m between the pavilions by straight fit, 171 m true).

## 4. Parts of the owner's plan

Extents through the rubber-sheet fit. "In 1670?" rule: documented = named or measured in Waris, Salih or Bernier; well inferred = regular court on the grid that is also on the 18th c. Jaipur plan or painted red on X/1659; later = dated later, or irregular infill missing on the Jaipur plan.

| Code | Part (name on labelled plans) | Use | x W..E | y S..N | centre | size E-W x N-S | In 1670? | Basis |
|---|---|---|---|---|---|---|---|---|
| A01 | Jilaukhana, chauk before the Naubat Khana, open space | Forecourt; mounts left here; petty officials | 116..220 | -83..82 | (168, -0) | 104 x 165 | Yes, documented | Waris 200 x 140 gaz = 164 x 115 m; plan 165 x 103; Jaipur 18th c. plan labels it |
| A02 | Same with its arcades | One-storey arcaded cells all round | 107..229 | -94..93 | (168, -1) | 122 x 187 | Yes, documented | Waris; Carr Stephen; X/1659 paints it red (public masonry) |
| A03 | Tank (hauz) at the crossing | Water; N-S canal passes through | 154..181 | -13..16 | (168, 2) | 27 x 28 | Yes, documented | Waris; Jaipur plan draws a bigger square, c. 36-42 m platform |
| A04 | N triple gate (tirpoliya) | To the Salimgarh road | 153..178 | 82..92 | (166, 87) | 25 x 10 | Yes, documented | Hearn text; Jaipur plan label |
| A05 | S triple gate | To the Delhi Gate street | 157..184 | -94..-82 | (170, -88) | 27 x 11 | Yes, documented | as A04 |
| A06 | Nazir's public buildings | Office block pushed into the court | 118..157 | -85..-19 | (138, -52) | 38 x 66 | No, later | Carr Stephen; List p. 6-7; CCMP ch. 3: later, asymmetrical; absent on the Jaipur plan |
| A07 | Chatta, covered bazaar | Shops both sides, two storeys | -4..118 | -16..16 | (57, 0) | 122 x 32 | Yes, documented | Waris; Sanderson 338 ft = 103 m |
| A08 | Chatta Chawk, open octagon | Light well; side doors N and S | 57..72 | -10..10 | (64, -0) | 15 x 20 | Yes, documented | Waris chaharsuq; UNESCO label |
| B01 | Diwan-i-Am court, open space | Public audience | 229..362 | -83..72 | (295, -6) | 132 x 155 | Yes, documented | Waris 204 x 160 gaz = 167 x 131 m; plan 155 x 132 |
| B02 | Gulal Bari, railed platform round the hall | Rank enclosure | 315..364 | -51..45 | (340, -3) | 49 x 96 | Yes, documented | Waris 104 x 60 gaz = 85 x 49 m; plan 96 x 49 |
| B03 | Diwan-i-Am hall | Throne hall 9 x 3 bays | 340..365 | -37..32 | (353, -2) | 25 x 70 | Yes, documented | true size 53 x 33 m with steps; plan draws 70 x 25, wrong |
| B04 | N gate of the court | To kitchens and stores | 288..298 | 71..80 | (293, 75) | 10 x 9 | Yes, documented | Waris: gates W, N, S |
| B05 | S gate of the court | To the women's side | 296..307 | -93..-82 | (301, -87) | 11 x 11 | Yes, documented | Waris |
| B06 | NE door | To Diwan-i-Khas | 359..369 | 51..59 | (364, 55) | 10 x 8 | Well inferred | Jaipur plan, Hearn text |
| B07 | "Chief Court" (Hearn), "Naqqar Khana" (UNESCO) | Later office or house in the SE corner | 344..366 | -82..-57 | (355, -70) | 21 x 26 | No, later | absent on Jaipur plan; breaks the court symmetry |
| B08 | S small gate in W arcade | Side door | 223..233 | -75..-64 | (228, -69) | 10 x 11 | Unknown | only on the 1840s plan |
| B09 | N small gate in W arcade | Side door | 218..228 | 60..70 | (223, 65) | 10 x 10 | Unknown | only on the 1840s plan |
| C01 | Strip court between Diwan-i-Am and the private palaces | Ante-court, private way of the emperor | 367..390 | -51..103 | (378, 26) | 23 x 154 | Yes, well inferred | Jaipur plan: court labelled Lal Parda, 24 x 56 m, only N half |
| C02 | Lal Pardah gate | Red-curtain gate to Diwan-i-Khas court | 388..396 | 78..85 | (392, 82) | 8 x 7 | Yes, well inferred | Hearn label; Waris court gates |
| C03 | Diwan-i-Khas court (Jalau Khana, Fanshawe) | Private audience court | 396..462 | 57..110 | (429, 84) | 66 x 53 | Yes, documented | Waris 70 x 60 gaz = 57 x 49 m; plan 66 x 53 |
| C04 | W arcade of that court | Red sandstone rooms | 390..396 | 51..114 | (393, 82) | 6 x 63 | Yes, documented | Waris; foundations found, List |
| C05 | Khwabgah side court, long narrow | Service strip between Khas and Imtiaz courts | 402..478 | 45..53 | (440, 49) | 76 x 9 | Guess: yes | red on X/1659 only |
| C06 | Second gate S of Lal Pardah | To strip court | 393..400 | 51..56 | (396, 54) | 7 x 5 | Unknown | 1840s plan |
| D01 | Imtiaz Mahal (Rang Mahal) garden court | Harem garden with tank and channels | 404..465 | -55..40 | (434, -8) | 61 x 96 | Yes, documented | Waris 177 x 115 gaz = 145 x 94 m, Salih 107 x 115 gaz = 88 x 94 m; plan 96 N-S x 61 E-W |
| D02 | Tank in it | Sanderson measured 126 ft 0 x 123 ft 6 = 38.4 x 37.6 m | 426..441 | -12..9 | (433, -2) | 16 x 22 | Yes, documented | Guide p. 60-63; plan draws it far too small |
| D03 | Choti Baithak / Daria Mahal court | Small palace between Rang and Mumtaz Mahal | 423..482 | -83..-57 | (453, -70) | 59 x 26 | Court yes; Daria Mahal building late | Jaipur plan shows an arcaded court here; Hearn calls Daria Mahal modern |
| D04 | Khurd (Little) Rang Mahal = Mumtaz Mahal garden | Jahanara's mansion, court with octagonal tank | 420..464 | -164..-86 | (442, -125) | 44 x 77 | Yes, documented | Waris 67 gaz sq = 55 m, tank 25 gaz; Jaipur plan draws the octagonal tank |
| D05 | Khurd Jahan, garden and river hall | Harem palace | 414..480 | -252..-194 | (447, -223) | 66 x 57 | Yes, well inferred | Waris further garden 82 x 60 gaz = 67 x 49 m; UNESCO wrongly calls it Mumtaz Mahal |
| D06 | Khurd Jahan beds only | Garden with small tank | 416..459 | -245..-200 | (437, -222) | 42 x 45 | Well inferred | as D05 |
| D07 | Asad Burj Garden | Garden with N-S channel | 416..464 | -314..-256 | (440, -285) | 48 x 58 | Well inferred | Jaipur plan: 4 beds, small tank, pavilion |
| D08 | Raised river terrace E of it | Terrace | 465..483 | -317..-266 | (474, -291) | 18 x 51 | Well inferred | 1840s plan |
| D09 | Row of seven small house courts | Servants or minor ladies | 370..480 | -189..-166 | (425, -177) | 110 x 23 | Later or altered | Jaipur plan shows pillared halls, not seven houses |
| D10 | Hammam (bath) near Asad Burj | Bath house | 449..466 | -334..-316 | (457, -325) | 17 x 19 | Unknown | Liddle: X/1659 label hammam; Hearn: Baths |
| E01 | Double row of cells with a lane, S of Diwan-i-Am court | Closed passage from the S street to the harem | 194..311 | -120..-92 | (252, -106) | 116 x 27 | Passage well inferred | Jaipur plan: long closed alley with an octagonal lobby on the same line |
| E02 | Four courts block | Household quarters | 314..362 | -154..-94 | (338, -124) | 48 x 60 | Unknown | 1840s plan |
| E03 | Three courts E of the passage | Household quarters | 372..394 | -158..-69 | (383, -113) | 22 x 89 | Unknown | 1840s plan |
| E04 | Row of cells W of Mumtaz garden | Attendants' rooms | 400..416 | -161..-61 | (408, -111) | 16 x 100 | Well inferred | arcaded rooms also on Jaipur plan |
| E05 | Cul-de-sac lanes | Infill houses | 217..311 | -164..-120 | (264, -142) | 94 x 44 | No, later | irregular; not on Jaipur plan |
| E06 | Two courts W of the flower court | Household courts | 220..251 | -242..-189 | (235, -216) | 31 x 53 | Well inferred | Jaipur plan has a court here, c. 44 x 69 m |
| E07 | Four-bed flower court | Garden court | 258..304 | -241..-190 | (281, -216) | 46 x 51 | Well inferred | Jaipur plan: court with four long beds and channel, c. 59 x 71 m |
| E08 | Silver Palace / Chandni Mahal | Garden court, square tank, open halls on 4 sides | 310..369 | -246..-183 | (340, -214) | 59 x 63 | Yes, well inferred | Hearn; UNESCO; Jaipur plan: largest inner garden court, c. 72 x 79 m |
| E09 | New Quarter / Naumohalla | Quarter of the princes' families | 209..376 | -371..-249 | (292, -310) | 167 x 122 | No, later | name means new quarter; Jaipur plan shows 4-5 regular courts here instead |
| E10 | Hall of long aisles, 59 x 30 m | Stable or store? | 272..330 | -341..-310 | (301, -326) | 59 x 30 | No, later | not on Jaipur plan |
| E11 | Row of cells S side of New Quarter | Lodgings | 232..378 | -370..-353 | (305, -362) | 146 x 17 | No, later | not on Jaipur plan |
| E12 | Casemates along the S wall | Guard rooms against the wall | 205..404 | -393..-382 | (305, -387) | 199 x 12 | Well inferred | 1840s plan; UNESCO small cells |
| E13 | Rasta Bakht Burj, lane inside the S wall | Patrol lane | 202..403 | -379..-370 | (302, -375) | 201 x 8 | Well inferred | UNESCO label |
| E14 | Yards W of Asad Burj garden | House yards | 385..417 | -363..-287 | (401, -325) | 32 x 76 | Later or altered | Jaipur plan has one house with four beds near (360,-366) |
| E15 | Two narrow court columns | Lodgings | 370..399 | -246..-163 | (384, -205) | 28 x 84 | Unknown | 1840s plan |
| F01 | Rasta / Bazaar Dehli Darwaza, S street | Market street with central canal | 153..181 | -376..-94 | (167, -235) | 28 x 282 | Yes, documented | Waris 40 gaz = 33 m wide; plan 28 clear + 9 + 9 arcades |
| F02 | W arcade | Shops below | 145..154 | -367..-95 | (149, -231) | 9 x 272 | Yes, documented | Waris; Salih |
| F03 | E arcade | Shops below | 181..190 | -377..-94 | (186, -235) | 9 x 283 | Yes, documented | as F02 |
| F04 | Upper pair of side gates | To quarters E and W | 149..195 | -112..-102 | (172, -107) | 46 x 10 | Well inferred | Jaipur plan shows three pairs |
| F05 | Middle pair of side gates | Larger gate rooms (octagonal on Jaipur plan) | 147..193 | -228..-219 | (170, -224) | 47 x 10 | Well inferred | as F04 |
| F06 | Lower pair of side gates | To quarters E and W | 140..186 | -376..-368 | (163, -372) | 45 x 8 | Well inferred | as F04 |
| F07 | Mina Bazar | Private market for the women | 190..212 | -370..-129 | (201, -250) | 22 x 241 | Name documented on 1840s plans only | Hearn; Liddle; Jaipur plan seems to put the same name on the street itself |
| G01 | Garden S of Chatta | Garden reached by the S door of the octagon | 10..105 | -86..-21 | (58, -54) | 94 x 66 | Yes, well inferred | Carr Stephen p. 237; Jaipur plan 40 x 56 m with four L-shaped beds |
| G02 | Well | Garden well | 53..59 | -97..-91 | (56, -94) | 6 x 6 | Unknown | 1840s plan |
| G03 | Walled yard | Yard | 17..81 | -174..-119 | (49, -147) | 64 x 55 | Unknown | 1840s plan |
| G04 | Baradari court | Seat of the Nazir, five-bay hall on its S side | 82..141 | -253..-192 | (111, -222) | 60 x 61 | Well inferred | Liddle; Jaipur plan: Masnad Naziron ki; Hearn: Asrab Beg's House; red walls on X/1659 |
| G05 | House lots by the W wall | Houses | 9..80 | -259..-175 | (45, -217) | 72 x 84 | No, later | empty ground on Jaipur plan |
| G06 | Garden of 8 beds | Garden | 85..126 | -292..-262 | (106, -277) | 41 x 30 | Unknown | 1840s plan |
| G07 | Garden of 16 beds | Garden | 79..123 | -352..-298 | (101, -324) | 44 x 54 | Unknown | 1840s plan |
| G08 | Magazine (Hearn) | Munitions yard in the SW corner | 75..133 | -384..-354 | (104, -369) | 57 x 30 | Later use | Hearn |
| G09 | Small house plots | Houses | 82..148 | -172..-97 | (115, -134) | 66 x 75 | No, later | empty on Jaipur plan |
| G10 | Row of rooms by the chauk | Lodgings | 108..149 | -107..-95 | (129, -101) | 40 x 12 | Unknown | 1840s plan |
| H01 | Baghichah N of Chatta with a well | Garden, later the Commandant's | 14..56 | 25..77 | (35, 51) | 42 x 51 | Well inferred | Fanshawe; Jaipur plan: court with four beds, c. 76 x 69 m |
| H02 | Open yard N of Chatta | Yard | 68..104 | 22..77 | (86, 50) | 36 x 55 | Unknown | 1840s plan |
| H03 | Court 1 N of the garden | Artillery quarters (Fanshawe) | 13..58 | 82..103 | (36, 93) | 45 x 20 | Later use | Fanshawe p. 23 |
| H04 | Court 2 | Artillery quarters | 14..60 | 107..146 | (37, 126) | 46 x 40 | Later use | as H03 |
| H05 | N-S lane from the Chatta octagon | Lane to the workshops | 57..67 | 17..236 | (62, 126) | 10 x 219 | Yes, well inferred | Carr Stephen p. 237-238 for Aurangzeb's time |
| H06 | Common Houses (Hearn); Zinat Mahall (UNESCO) | Imperial workshops in 1670, lanes of houses by 1840s | 10..139 | 100..317 | (74, 208) | 129 x 218 | Zone yes; drawn lanes later | Bernier; Carr Stephen; Jaipur plan: open ground with two big courts |
| I01 | Rasta Salimgarh, N street | Road to stables and Salimgarh | 148..177 | 92..319 | (163, 206) | 29 x 226 | Yes, documented | Waris: stables along it; Jaipur plan 3 sections between cross gates |
| I02 | W arcade | Cells | 139..148 | 94..320 | (143, 207) | 9 x 226 | Yes, documented | Waris |
| I03 | E arcade | Cells | 176..185 | 91..318 | (181, 204) | 8 x 227 | Yes, documented | Waris |
| I04 | N end triple gate | Gate toward Salimgarh; canal crosses on it | 144..173 | 320..329 | (159, 324) | 28 x 10 | Yes, well inferred | Waris gate to Nurgarh; Jaipur label |
| I05 | Middle cross gate | Divides the street | 147..176 | 192..201 | (162, 197) | 29 x 9 | Well inferred | Jaipur plan has two cross gates between the end ones |
| J01 | Hayat Bakhsh garden | Garden | 300..457 | 145..316 | (379, 230) | 157 x 171 | Yes, documented | Waris 250 gaz = 205 m planned, 225 = 184 m planted; plan 157 x 171 |
| J02 | Tank with later Zafar Mahal in it | Tank | 357..392 | 206..252 | (375, 229) | 36 x 46 | Tank yes; Zafar Mahal 1842 | List 158 ft 3 x 153 ft = 48.2 x 46.6 m |
| J03 | N pavilion | Cascade pavilion | 367..385 | 310..318 | (376, 314) | 18 x 9 | Yes, documented | 48 ft 4 x 35 ft 8 = 14.7 x 10.9 m; Bhadon on Jaipur plan (my reading) |
| J04 | S pavilion | Cascade pavilion | 366..382 | 138..144 | (374, 141) | 16 x 6 | Yes, documented | same size; Sawan on Jaipur plan (my reading) |
| J05 | River terrace | Raised terrace with halls | 459..484 | 139..319 | (472, 229) | 24 x 180 | Yes, documented | Waris 202 x 26 gaz = 166 x 21 m, 1.5 gaz = 1.2 m high |
| J06 | Moti Mahal | Red sandstone hall | 464..477 | 206..255 | (470, 230) | 13 x 49 | Yes, documented | Waris 15 x 8 gaz; Jaipur plan draws a three-arch marble hall with a tank before it |
| J07 | Hira Mahal | Small marble pavilion | 464..475 | 166..176 | (470, 171) | 11 x 10 | No, 1842 | List |
| J08 | Shah Burj pavilion | Marble hall by the tower | 464..485 | 284..316 | (475, 300) | 21 x 31 | Yes | 60 ft 2 x 38 ft 3 = 18.3 x 11.7 m |
| J09 | Mahtab Bagh | Garden of moonlight | 183..292 | 161..287 | (237, 224) | 109 x 126 | Yes, documented | Waris: garden W of Hayat Bakhsh |
| J10 | Strip of two pairs of long beds, building plot between | Garden 116 x 30 gaz of Waris; plot = Lal Mahal | 180..290 | 290..315 | (235, 303) | 109 x 25 | Yes, well inferred | plan 109 x 25 m vs 95 x 25; Jaipur plan draws a pillared building in the N part |
| J11 | N-S tank of Mahtab Bagh | Long water | 235..243 | 172..283 | (239, 228) | 8 x 110 | Yes, well inferred | Jaipur plan has it too |
| J12 | W cascade and small tank | Water inlet | 186..197 | 237..250 | (191, 244) | 11 x 13 | Pavilion later | Hearn Cascade; not on Jaipur plan |
| J13 | Gate between the gardens | Small pavilion gate | 290..298 | 227..240 | (294, 234) | 8 x 13 | Yes, well inferred | Jaipur plan draws an arched gate here |
| K01 | Chobi Masjid court | Wooden mosque | 247..265 | 123..158 | (256, 140) | 18 x 35 | No, 1750, rebuilt 1850 | Guide; also on the Jaipur plan at the same place |
| K02 | Court E of it | Store court | 270..295 | 113..151 | (283, 132) | 25 x 38 | Unknown | red on X/1659 |
| K03 | Stores (Hearn) | Imperial stores | 188..237 | 89..163 | (212, 126) | 50 x 74 | Well inferred | Hearn; Jaipur plan has two courts here |
| K04 | Regalia chambers (Hearn), Jewel House (Fanshawe) | Treasury of jewels | 305..348 | 123..141 | (326, 132) | 43 x 18 | Guess: yes | red on X/1659; names of 1902-06 |
| K05 | Court S of S pavilion | Passage court | 356..379 | 117..133 | (368, 125) | 23 x 16 | Unknown | 1840s plan |
| K06 | Kitchens (Hearn) | Imperial kitchens N of Diwan-i-Am | 310..353 | 76..112 | (331, 94) | 43 x 35 | Yes, well inferred | Carr Stephen p. 238; Jaipur plan court here |
| K07 | Moti Masjid | Aurangzeb's private mosque | 384..426 | 116..133 | (405, 125) | 42 x 17 | Yes, 1659-63 | List A.H. 1070; true centre (430,128), plan puts it 25 m too far W |
| K08 | Hammam | Bath | 439..476 | 119..136 | (457, 127) | 37 x 17 | Yes, documented | Waris |
| K09 | Passage to the garden | Alley beside the mosque | 429..437 | 113..139 | (433, 126) | 8 x 26 | Yes, well inferred | Hearn text |
| K10 | N gate of the strip court | Gate | 358..382 | 103..113 | (370, 108) | 24 x 10 | Guess: yes | red on X/1659 only |
| L01 | Baoli and its block | Step-well older than the fort | 165..218 | 328..375 | (191, 351) | 53 x 47 | Yes, pre-Mughal | List p. 24; Guide |
| L02 | South Garden / Baghichah | Garden | 219..307 | 324..373 | (263, 348) | 87 x 49 | Angur Bagh zone: well inferred | Waris Angur Bagh 170 x 130 gaz = 139 x 107 m; Jaipur plan has one square garden here |
| L03 | North Garden / Baghichah | Garden | 220..307 | 379..427 | (263, 403) | 88 x 48 | as L02 | two gardens with the lane = 87 x 103 m |
| L04 | Lane between them | Lane | 166..334 | 375..380 | (250, 378) | 168 x 6 | Unknown | 1840s plan |
| L05 | Yard W of N garden | Yard | 184..218 | 382..430 | (201, 406) | 34 x 48 | Unknown | 1840s plan |
| L06 | Small court N of N garden | Yard | 219..246 | 431..444 | (233, 437) | 28 x 13 | Unknown | 1840s plan |
| L07 | Princes' Houses / Makan Badshah(i) | Houses of the princes | 352..389 | 328..391 | (371, 360) | 37 x 63 | Later form | Hearn; UNESCO |
| L08 | House with an axial walk | House | 320..348 | 326..368 | (334, 347) | 28 x 42 | Unknown | Jaipur plan: a separate building near here with a hammam label |
| L09 | Jahangir Garden / Baghichah Jahangir | Triangular garden | 386..484 | 329..386 | (435, 358) | 98 x 57 | No, named for Akbar II's son Jahangir (inferred) | Hearn; UNESCO |
| L10 | Zenana of the Heir Apparent | House | 324..408 | 386..426 | (366, 406) | 85 x 40 | No, later | Hearn |
| L11 | Canal on its wall | Aqueduct from the NW to Shah Burj | 179..478 | 320..328 | (328, 324) | 299 x 8 | Yes, documented | Waris; Jaipur plan draws a double wall |
| M01 | Stable W (Astabal) | Royal stables | 167..215 | 487..531 | (191, 509) | 48 x 44 | Zone yes, well inferred | Hearn; UNESCO; Waris puts the stables on the N street |
| M02 | Stable E (Astabal) | Royal stables | 209..266 | 449..500 | (237, 475) | 58 x 50 | as M01 | as M01 |
| M03 | Tosha Khana N (Hearn) | Wardrobe store | 140..162 | 489..539 | (151, 514) | 22 x 50 | Unknown | Hearn |
| M04 | Tosha Khana S (Hearn) | Wardrobe store | 130..166 | 447..492 | (148, 470) | 36 x 45 | Unknown | Hearn |
| M05 | Stair on the N wall | Steps or postern to the river arm | 279..302 | 468..484 | (290, 476) | 23 x 16 | Unknown | UNESCO draws steps |
| M06 | Nahr Shutur Galu (camel-neck channel) | Canal entry, from the W bastion to the N gate | 94..145 | 322..399 | (119, 360) | 51 x 77 | Yes, documented | Waris canal; UNESCO label; Jaipur plan: diagonal double wall |
| M07 | Jahangir's Bridge | Bridge to Salimgarh | 167..198 | 548..584 | (182, 566) | 31 x 36 | Yes, 1622 | List p. 27 |
| N01 | Lahore barbican | Outer gate court | -44..-3 | -40..36 | (-24, -2) | 41 x 76 | Yes, Aurangzeb | Mukherji USI; Sanderson |
| N02 | Delhi barbican | Outer gate court | 132..194 | -450..-402 | (163, -426) | 62 x 48 | Yes, Aurangzeb | as N01 |
| N03 | Water Gate outwork, Khizri Darwaza | Triangular outwork | 456..489 | -375..-332 | (472, -354) | 32 x 43 | Yes, probably Aurangzeb | Mukherji USI; List |
| N04 | Moat, outer line | Moat | -14..1 | 136..202 | (-7, 169) | 15 x 67 | Yes, documented | Waris 25 x 10 gaz = 20.5 x 8.2 m |

## 5. The Jaipur 18th-century plan, main evidence (positions +-25-30 m)

- S street: closed arcades both sides, three pairs of side gates; the middle pair has octagonal gate rooms. Central canal strip.
- N street: cut into three lengths by triple gates (label tirpoliya) at about y = 87, 180, 270 and 324.
- Three regular courts stand E of the S street: one about 44 x 69 m near (198,-180), one with four long beds and a channel about 59 x 71 m near (257,-182), and the biggest garden court, 72 x 79 m near (344,-185), with a central square tank (= Chandni Mahal). South of them: a court with a square tank near (265,-263), one near (207,-270), a small garden court near (308,-292), a house with four beds near (360,-366). No Naumohalla block and no pillared hall.
- S side of Diwan-i-Am court: a closed alley runs E from the S street to an octagonal lobby and on to the Mumtaz garden.
- Mumtaz garden has an octagonal tank, as Waris says.
- W of the S street: two courts, a small mosque with a niche on its W side near (72,-205), a court with a channel and pillared halls near (69,-272). The ground up to the W wall is empty.
- N of Chatta: a court with four beds and rooms, c. 76 x 69 m; open ground; a second court with four large beds in the NW, c. 98 x 114 m. No lanes of houses.
- Garden S of Chatta: four L-shaped beds round a tank, rooms on two sides.
- Mahtab Bagh: 16 square beds, long tank, and in its N part a pillared building (= Lal Mahal of Waris, 16 x 10 gaz = 13 x 8 m).
- Canal: a double wall from the NW bastion, diagonal, then E along the N side of the gardens to Shah Burj.
- The web copy is small: label readings from it (Lal Parda, Jawahir Khana, tirpoliya, Bhadon N and Sawan S) are guesses. Shapes are clear.
- A belt of trees runs along the foot of the river wall.
- Not drawn: Hira Mahal, Zafar Mahal, Nazarat block in the chauk, building in the SE corner of the Diwan-i-Am court.
- Guess: a building with two pillar rows just S of Mahtab Bagh, at the place of the Chobi Masjid (1750) on the owner's plan. If so the plan is later than 1750. Either way it cannot prove by itself that a court existed in 1670. A regular court on it that also fits Waris or the grid is counted as well inferred.

## 6. Measured numbers that fix the plan

- Sanderson's tape, Guide plan n116. River front N to S in feet-inches: Shah Burj 40-1; 38-8; 567-10; Hammam 67-6; 46-8; Diwan-i-Khas 90-8; 46-7; 15-0; Musamman 28-8; 73-6; Rang Mahal 156-2; 302-0; Mumtaz Mahal 88-4; 581-6 to Asad Burj. Sum 2103 ft = 641.0 m; the model axes give 641 m.
- Axis E to W: Rang Mahal 69-2; Rang Mahal to back of Diwan-i-Am 306-4; rear part 39-0; hall 60-3; hall front to Naubat Khana 327-10; Naubat Khana 98-0 x 68-3; to Chatta 349-5; Chatta 338-0 long. Barbican 197-0 x 137-0 (last figure may be 157).
- Garden: 184-6 on each side of the tank; pavilions 48-10 and 48-9 wide; W wall 1013 ft N and 1110 ft S of the gate; SW chamfer 375 ft = 114 m; S wall 781-6 + 265-0.
- UNESCO file, pdf p. 15 (printed 11): 656 x 328 m, chamfers 116 m, wall about 3.0 km round, 20-23 m high, 14 m thick at the base, 10 m at the top; moat 24 m wide, 9.5 m deep. Mughal buildings take 30 per cent of the area (p. 13).
- CCMP section X-X', plinths relative to the Lahori Gate roadway: Chatta +0.10, Naubat Khana -0.07, Diwan-i-Am +1.03, Rang Mahal -0.06 m. Ground read off the drawn line: Chatta to Naubat about -0.6, Diwan-i-Am court -0.6 to -0.4, behind the hall -1.1, garden round the tank -1.3, tank floor -2.3, ground outside the river wall -5.0, outside the barbican -3.7. These are ground levels of 2006.
- Waris (Rezavi, IHC Proc. 71, pp. 1108-1121, https://archive.org/details/RedFortAtDelhiUnderShahjahanAndAurangzeb ): fort 1000 x 600 gaz; rampart 25 gaz high; 21 bastions; moat 25 x 10 gaz; Jilaukhana street 40 gaz wide; canal 4 gaz; chauk 200 x 140; Diwan-i-Am court 204 x 160, hall 67 x 24, platform 104 x 60; Hayat Bakhsh 250, tank 60; walks 20 with 6 gaz channels; terrace 202 x 26, 1.5 high; Lal Mahal 16 x 10; N strip garden 116 x 30; Angur Bagh 170 x 130; Diwan-i-Khas court 70 x 60; Imtiyaz garden 177 x 115; Jahanara's court 67 square with octagonal tank 25; next garden 82 x 60; Shah Burj 16 gaz across.
- Mukherji (USI lecture 2010): Aurangzeb added the two gate walls and the triangular outwork before the Water Gate soon after 1658, and gave his grown sons quarters in the NW part next to Salimgarh. She puts the loss after 1857 at more than 85 per cent of the pavilions, colonnades, gardens, gates and courts.

## 7. Conflicts

- North tip of the walls: the brief has corners (212,533) and (150,510). The CCMP map shows the wall there as colonial (code B/FWS/01) and an older outline N of the railway, about (137,552), (166,557), (193,542). Inferred from one modern map plus the three old plans, not confirmed on the ground.
- Way out to Salimgarh in 1670: at the tip by Jahangir's bridge, near (182,566). The gate now at (293,477) is modern (List p. 27); the 1840s plan has only a stair or postern there. They are two different things.
- Naubat court: 200 x 140 ft (Carr Stephen, List), 540 x 360 ft (Fanshawe), 200 x 140 gaz (Waris). The feet are the gaz numbers misread.
- Diwan-i-Am court: 550 x 300 ft (Carr Stephen, List), 540 x 420 ft (Fanshawe), 204 x 160 gaz (Waris) = 549 x 430 ft.
- Imtiyaz garden: 177 x 115 gaz (Waris in Rezavi) or 107 x 115 (Salih in the Guide). The space on the plan (96 m N-S) fits 107 gaz = 88 m.
- Mumtaz Mahal: UNESCO's plan puts that name on the next palace south (Khurd Jahan) and calls the real one a second Rang Mahal. Sanderson and Hearn: Mumtaz = Little Rang Mahal.
- SE building in the Diwan-i-Am court: Chief Court (Hearn), Naqqar Khana (UNESCO), house of the heir (Carr Stephen, CCMP).
- Baradari court W of the S street: Baradari (X/1659 after Liddle), Asrab Beg's House (Hearn), seat of the Nazirs (Jaipur plan after Liddle).
- Nazir's office: Carr Stephen and the List put it in the SW corner of the chauk; Liddle only says SW quarter; I see an Urdu word on X/1659 in that corner block that fits Nazarat.
- Sawan and Bhadon: Fanshawe and the UNESCO plan put Bhadon N, Sawan S (the Jaipur plan perhaps too); Hearn's plan and Sanderson's plan put Sawan N; the List says uncertain.
- Mina Bazar: a strip E of the S street (Hearn, Liddle); the Jaipur plan seems to use the name for the street.
- Hira Mahal 1842 or 1844; Zafar Mahal 1842 or 1847.
- Chatta 230 ft (Carr Stephen, List) or 338 ft (Sanderson's tape).
- UNESCO's 1648 plan shows the Water Gate outwork; Mukherji and the List give it to Aurangzeb.

## 8. Gaps

- X/1659 itself and the Jaipur plan only as book-publicity pictures; many labels stay unread. The museum number and exact date of the Jaipur plan not found.
- Add.Or.1790: BL pictures offline; record only.
- Books not open on the web: Mukherji, The Red Fort of Shahjahanabad (OUP 2003); Koch, Mughal Architecture; Blake, Shahjahanabad; Liddle's book itself.
- kamit.jp (Kamiya) did not answer; the maker of the coloured copy with red labels is not known.
- No plan of 1857-58 of the inside found, only the OS city sheet and entry K.4 in the Museum catalogue.
- No heights on any plan. No contemporary plan of 1670 exists in the sources seen.
- Guide n116: distance along the S street is printed as 1630 ft but the ground gives about 1310-1330; not resolved.
