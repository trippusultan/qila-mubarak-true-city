> First research notes. Some figures here were corrected later: see the three "check" files in this folder. city_data.py and the sheets hold the final values.

# INFRASTRUCTURE working notes (defences, water, streets, gardens) - Red Fort Delhi c. 1670

Axes: model metres (x east from Lahori Gate, y north, z=0 gate roadway). OSM noise 3-5 m. Gaz used: 0.82 m (derived below; Shahjahani gaz 0.81-0.82 m).
Scratch scripts and crops: city\works_tmp\ (mine only).

## Source log
- [W] Muhammad Waris, Badshahnama, tr. S.A.N. Rezavi, "The Mighty Defensive Fort", Proc. Indian History Congress 71 (2010-11), pp.1108-1121. https://archive.org/details/RedFortAtDelhiUnderShahjahanAndAurangzeb  (17th-c. text, translation of the official chronicle)
- [S] Muhammad Salih Kanbo, 'Amal-i Salih, vol. III (Lahore ed.), Persian text pp. 20-35. https://archive.org/details/AmalESalehAl-MausoomBaShahjahanNamaJildESivum-MuhammadSalehKanboFarsi (17th-c. text; read in Persian)
- [G14] G. Sanderson, Delhi Fort: a guide to the buildings and gardens (ASI 1914). https://archive.org/details/in.ernet.dli.2015.107065
- [ASI04] ASI Inventory of Monuments, Delhi Circle (2004), user's fort.pdf scans 22-38, 224-234.

## 0. Key 17th-century numbers
- Plan: "Baghdadi" (irregular) octagon 1000 x 600 gaz; area 6 lakh sq gaz [W p.1111; S p.24]; S adds perimeter 3,300 gaz.
- Wall height 25 gaz from the wall foot (khakrez) to the battlements [W, S]. W: foundations 15 gaz deep, 15 gaz thick, narrowing to 10 above ground (translator's sentence is garbled).
- River side: plinth of the palaces 12 gaz above the water front [W p.1111; S p.26].
- 21 towers: 7 round, 14 octagonal [W, S].
- Gates: W = 6 gateways (2 grand; 2 to river, one for grandees, one inside Shah Mahal for the emperor's boat; 1 on the river arm west of Nurgarh/Salimgarh; 1 between Nurgarh and the fort). S = 4 gates + 2 small doors (daricha).
- Ditch 25 gaz broad x 10 gaz deep on the land sides, filled from the Nahr and the river; river touches the east wall [W p.1112].
- Jilaukhana square 200 x 140 gaz, with arcades and chambers round it, 3 gates N, S, W [W p.1118; S p.34].
- N and S streets: 40 gaz wide, two rows of chambers and iwans, from the north gate to the south gate, used for stables and workshops, canal in the middle [W p.1112; S p.34].
- Channel 4 gaz wide from the Nahr-i Bihisht runs through the open stables (north street), the middle of the square, then south, and falls into the ditch [W p.1118].
- Diwan-i-Am court 204 x 160 gaz [W; S p.33-34].

## 1. Defences - what the texts say
- [W p.1111] 6 gateways: 2 grand (towards Agra, towards Lahore); 2 lesser gates on the river (one outside the imperial residence for grandees = most likely the Asad Burj water gate; one inside the Shah Mahal for the emperor's boat = Khizri gate under Musamman Burj); 1 smaller towards the river arm west of Nurgarh (= the NE wall postern); 1 between Nurgarh and the fort (= Salimgarh gate).
- [S p.23] river side foundations raised to 12 gaz under Ilahvardi Khan (Waris tr.: 2 gaz). [S p.24] red dressed stone from battlements to foot; perimeter 3,300 gaz = 2,706 m.
- [G14 p.2] river walls 60 ft; land side 110 ft of which 75 ft above ground and ditch; ditch 75 x 30 ft.
- [G14 p.4] Lahori Gate arch 41 x 24 ft; barbican by Aurangzeb, walls 40 ft, entrance on the N side (40 x 24 ft), corner pavilions on the W wall. Drawbridges of wood replaced by Akbar II's stone bridges 1811.
- [G14 p.6] Salimgarh gate and present bridge modern. Jahangir's bridge 1621, five arches. Postern between bridge and Shah Burj. Khizri gate under Musamman Burj. Wicket a few yards S of the Rang Mahal, bricked up by the Mughals, large underground drain behind it. Asad Burj water gate: inner gateway reached by a long flight of steps, own barbican with outer gate facing the river.
- [ZH] Zafar Hasan / ASI, List of Muhammadan and Hindu Monuments, Delhi Province, vol. I Shahjahanabad (1916), pp.1-28, https://archive.org/details/list-of-muhammadan-and-hindu-monuments : walls 45 ft thick at base, 30 ft at parapet; 110 ft high (75 above ground and ditch); river wall 60 ft; palaces stand level with its top. Nos 5-9: Salimgarh gate in the centre of the N wall is MODERN; old bridge a short distance N of it (1031 AH / 1622); postern on the NE wall close to the Salimgarh gate, red sandstone, flame battlements, 1639-48; Khizri gate: flight of steps to the river bed, lower part of Musamman Burj is a portico, 3 of its 5 sides pierced; Water Gate close to Asad Burj 1639-48, with a barbican "probably the work of Aurangzeb". Barbican of Lahore gate entered on N; gate facade rises 8 ft above adjoining 40 ft walls; Delhi barbican entered from the W, its S wall treated like the W wall of the Lahori one. Glacis made after the Mutiny.
- [CS] Carr Stephen, Archaeology and Monumental Remains of Delhi (1876) pp.216-240, https://archive.org/details/b28709548 : 21 small pavilions on the walls (7 round, rest octagonal); two wickets (near Asad Burj; NE side halfway between the N gate and the Shah Burj); stone bridges 52 x 27 ft; Lahori barbican opens N, gate 40 x 24 ft, 10-ft minarets.
- [AR12] Sanderson, "Shah Jahan's Fort, Delhi", ASI Annual Report 1911-12, pp.1-28, https://archive.org/details/in.ernet.dli.2015.35495 : p.3 measured 3,100 ft N-S; p.4 moat masonry-lined; glacis on S and W made after the Mutiny; the old plan (Pl. II) is a sketch whose measurements are not to be relied on; Hayat Bakhsh parterres drawn wrongly, N and S parts carefully shown.
- Bernier (Constable ed.) pp.242-243, 257-258: 1663, sandy space between fort and river; walls partly brick partly red stone; ditch faced with hewn stone, full of water, with fish; garden beside the ditch.
- Thevenot (1666-67) p.59, https://archive.org/details/in.ernet.dli.2015.210583 : half a league round, round towers every ten battlements, ditches full of water lined with stone.
- ASI Inventory 2004 p.3 (scan 22): 900 x 550 m; perimeter 2.41 km; walls 33.5 m town side, 18 m river side; Salimgarh 19 bastions.

## 2. Water - what the texts say
- [W p.1111] Nahr-i Bihisht 4 gaz (3.3 m) wide, N to S through the palaces.
- [W pp.1112-3] Shah Burj: 16 gaz across, 3 storeys, first 10 gaz high; octagon room 8 gaz, tank 3 gaz; W vault chute 1.5 gaz broad, marble tank 3.5 x 2.5 gaz, channel 1.5 gaz to the octagonal tank, E vault, cascade to the river.
- [W p.1118] 4-gaz channel runs through the open stables (N street), the middle of the square, S, and falls in the ditch.
- [W p.1112] ditch filled by the Nahr and on two sides by the Yamuna.
- [G14 pp.15-16] course: Shah Burj, terrace, Hammam, Diwan-i-Khas, Khwabgah, under the Mizan-i-Insaf, court, Rang Mahal, Little Rang Mahal, Mumtaz Mahal and beyond. [G14 p.30] Nahr-i-Faiz aqueduct crossed Hayat Bakhsh to where the canal issued near the Salimgarh rampart.
- [G14 pp.31-34] city canal dry c.1757-60; reopened 1819-20.
- [ZH No.32] Baoli W of Hayat Bakhsh, "Late Afghan (?)": octagon shaft 21'4" (6.5 m) wide, 46'10" (14.3 m) deep; tank 20 x 20 ft (6.1 m); opening 27'5" (8.4 m) down; stairs on N and W.
- [ZH No.29] Hayat Bakhsh tank 158'3" x 153' (48.2 x 46.6 m), scalloped border; upper parapet added 1837-57.
- [ZH No.16] Makrana basin 10' x 9'6" x 2'8" (another ASI text: 10'3" sq x 3'10").
- [ZH No.27] "Tea house" on the N wall just NW of the Shah Burj is late Mughal: not 1670.
- [ZH No.28] Sawan / Bhadon 48'4" x 35'8" (14.7 x 10.9 m); the N one has the tank with candle niches, the S one a shallow channel.
- [ZH No.26] Shah Burj pavilion 60'2" x 33' ; cascade in N wall into a scalloped basin. (G14 p.29: 63'3" x 32'.)
- [CS p.238-9, from Beresford] another branch of the canal ran due E to the Shah Burj, N of Hayat Bakhsh; stables between it and the N wall; road 700 yds long from the Delhi gate through the square to Mehtab Bagh and the N wall.

## 3. Streets - texts
- [W p.1112; S p.34] street 40 gaz (32.8 m) wide, from N gate to S gate, two rows of chambers and iwans, stables and workshops, canal in the middle.
- Bernier p.257: canal down the middle, raised divan each side 5-6 ft high (Constable), 4 ft broad, in front of closed arcades.
- [CS pp.237-9] the S lane from Chhatta Chowk octagon led to a garden, beyond it two blocks: one S towards the Delhi gate over 300 yds (274 m), one from the W wall eastwards about 150 yds (137 m). N lane led to a broad street with cross lanes, imperial workshops. Imperial kitchen N of Diwan-i-Am court.
- [ZH No.10] Chhatta Chowk 230 x 27 ft (70 x 8.2 m), 32 arched rooms each side, octagon court 30 ft (OCR "80") across.
- [ZH No.12] square 200 x 140 ft (sic); Nazir's offices SW corner; tank in the middle fed by the canal; Naubat Khana 107'6" x 68'?2" x 49'4".

## 4. Gardens - texts
- Hayat Bakhsh [W p.1113; S pp.29-30]: tank 60 x 60 gaz (49.2 m), 49 fountains in it and 112 round the edge; four walks 20 gaz (16.4 m) of red stone, channel 6 gaz (4.9 m) in each with 30 fountains; pavilions N and S with cascades of 1.5 gaz (1.2 m); river terrace as long as the garden, 26 gaz (21.3 m) wide, 1.5 gaz (1.2 m) high, 3 buildings on it.
- [W p.1115] Mahtab Bagh: Lal Mahal 16 x 10 gaz with iwans on 4 sides; 4-gaz Nahr enters from the E, passes through it, runs W; another garden 116 x 30 gaz to the N.
- [W p.1115] Angur Bagh 170 x 130 gaz (139 x 107 m), a building on its N adjoins Hayat Bakhsh.
- [W p.1117; AR 1907-8 pp.23-30 https://archive.org/details/in.ernet.dli.2015.207531] Rang Mahal garden: excavated as an exact square of 307' (93.6 m) with tank 126' x 123'6" (38.4 x 37.6 m); arcades c. 20 ft; Waris 115 gaz (94.3 m) agrees in one direction.
- [W p.1119] Begum Sahib: garden 67 gaz sq (54.9 m), octagonal tank 25 gaz (20.5 m), 25 fountains; to its S another garden 82 x 60 gaz (67 x 49 m) with a red stone iwan on the river side.
- [G14 pp.43-46] old garden levels 3 ft below modern ground; each quarter cut into 4 equal squares by side channels; E terrace c. 5 ft above the garden; 3 old wells found.
- AR 1905-6 pp.29-31, https://archive.org/details/in.ernet.dli.2015.208472 : garden on the river bed below Musamman Burj, reached by steps; river 900 ft broad and close to the wall in 1843.


---
# PART 2: measurements, plans, later authors, model check

## Source log, continued
- [OSM] OpenStreetMap outlines, local osm.json turned with frame.json. https://www.openstreetmap.org (data ODbL). Scripts osmx.py, model.py.
- [P2] Old plan = the owner's plan3.png = Sanderson AR 1911-12 Pl. II, facing p.4. https://archive.org/details/in.ernet.dli.2015.207521 leaf n23; https://dome.mit.edu/handle/1721.3/44929 . Drawn after 1842 (shows Zafar Mahal), before 1857. Unscaled; Sanderson p.4 warns that its measurements cannot be trusted.
- [SK12] Sanderson, "Sketch plan of Delhi Fort", 1912, copied from Fergusson, with dimensions taken on the buildings. https://archive.org/details/guidetobuildings00delh leaf n116. Building shapes are schematic, written feet are measured.
- [BE12] Bird's-eye view 1912, same book leaf n118; https://dome.mit.edu/handle/1721.3/44946
- [H] G. R. Hearn, The Seven Cities of Delhi (1906). https://archive.org/details/b28711038
- [F] H. C. Fanshawe, Delhi Past and Present (1902), quoting Fergusson II p.309 ff. https://archive.org/details/cu31924095603076
- [EK] Mukherji; Ehlers and Krafft, in "Shahjahanabad / Old Delhi". https://archive.org/details/in.ernet.dli.2015.463536
- [GARG] Garg, JHAM 2(2) 2022, pp.2-5. https://zenodo.org/records/7593752
- [AR10] Sanderson, "The Shah Burj, Delhi Fort", ASI AR 1909-10 pp.25-32. https://archive.org/details/in.ernet.dli.2015.35501
- [AR05] ASI AR 1904-05 pp.17-18. https://archive.org/details/in.ernet.dli.2015.207530
- [GL] later edition of the ASI Guide (post 1914), pp.7-9, 29-30, 62, 83-91. https://archive.org/details/guidetobuildings00delh
- [MAN] Manucci, Storia do Mogor, tr. Irvine, I pp.183-184. https://archive.org/details/dli.csl.5462
- [MATH] N. L. Mathur, Red Fort and Mughal Life (1964), p.19 (web copy at archive.org id esse_red-fort-and-mughal-life-by-n.-l.-mathur-1964-new-delhi-national-museum).
- [DRAIN] https://archaeology.org/news/2020/01/06/200107-india-delhi-drain
- [BAOLI] https://livehistoryindia.com/story/monuments/the-wonder-well-of-red-fort ; https://www.indiawaterportal.org/groundwater/management/abandoned-waters-red-fort-baoli
- Refused or empty, not bypassed: UNESCO documents 153016/153017 (403), TU/e thesis page (403), pressreader, Deccan Herald, Business Standard (403), yumpu CCMP summary (no text). PTI item of 22 Dec 2014 on a channel and fountains found in Mahtab Bagh: seen only as a search snippet, not used as a fact.

## 5a. ASI site plans measured with their own scale bars (fit.py, 15-20 control points)
| Scan | px/m fitted | px/m by bar | similarity rms / max | affine rms | m/px E-W : N-S |
|---|---|---|---|---|---|
| 225 | 0.715 | 0.730 | 17.9 / 28 m | 6.8 m | 1.312 : 1.448 |
| 234 | 0.7165 | 0.735 | 18.5 / 31 m | 5.5 m | 1.305 : 1.449 |
| 23 | 0.499 | 0.450 | 21.9 / 39 m | 8.6 m | 1.869 : 2.104 |
The three printed plans are stretched E-W against N-S by 10-13 %. By its bar 225/234 reads N-S about 5 % short, E-W 4-5 % long; 23 reads N-S 5-6 % long, E-W 19 % long. Even after affine correction they scatter 5.5-8.6 m, more than OSM noise, so they cannot correct OSM.
Independent check of OSM: Sanderson 3,100 x 1,650 ft (945 x 503 m); OSM E-W 492 m, N-S 981 m with the original N point. SK12 river chain (5d) agrees within 3 m. RESULT: brief control points stand.

## 5b. Outline (OSM unless said)
- Corners (-5,-322) (71,-404) (401,-409) (482,-326) (488,327) (403,412) (82,414) (0,332). Sides 112, 330, 116, 653, 120, 321, 116, 654 m; plain octagon 2,422 m = ASI 2.41 km.
- (150,510) and (212,533) in the brief are the modern wall at the railway cut (cut c. 1864-67), not Mughal corners. Producing the surviving curtains (82,414)-(129,521) and (212,533)-(403,412) gives the original N point (151,572); old plan (153,589) +-10; stub beyond the railway on scan 225 (136,584) +-7.
- Perimeter with the point 2,572 m; area 411,500 m2 = 612,000 sq gaz at 0.82 (texts 600,000).
- Towers: documented 21 = 7 round + 14 octagonal. My allocation (inference): round W curtain y -225, -119, 115, 221; S curtain x 244, 325; NW wall about (108,490) +-8. Octagonal: 8 corners, N tip (126,574) +-10, 4 gate towers, Musamman Burj.
- NE wall (403,412) to N point: no intermediate tower; postern drawn at (292,490) +-10. Parallel to and 47 m from Salimgarh's SW wall.
- Lahori barbican x -47..-7, y -35..35; turrets (-52,34) (-52,-32); opens N at (-25,37). Delhi barbican x 134..198, y -405..-457; turrets (133,-456) (197,-457); opens W at (133,-429).
- Ditch centre line x -16/-17, y -426; outer edge x -25, y -435 on scan 225 (+-7): 21-26 m from the wall face. Runs round both barbicans.
- SK12 draws a continuous row of cells in the inside thickness of W, SW, S, SE walls and both barbicans. Schematic.
- Steps from the N opening of the Chhatta octagon to the rooms over the Lahori Gate [F p.26; H p.145].
- Asad Burj barbican on P2: leaves the SE oblique wall at (452,-355), elbow (470,-374), S tower (486,-377), gate in E wall (483,-352), joins burj (482,-336); inner opening (459,-342); stair marks by (409,-381). +-10.
- Salimgarh: x 189-510, y 401-738; perimeter 1,077 m, 58,530 m2. SW wall (214,587)-(496,409); SE tower (505,408); bastions (451,437) (403,469) (354,501) (306,533) (258,562), pitch 57-60 m; W (190,628) (223,662) (254,702); N (305,737); NE (440,728); E about four more, e.g. (483,624).
- Jahangir's bridge from the N point (153,580) to the W end of Salimgarh (196,603) +-10; the railway bridge took its line [F p.40; H pp.141-2]. Old plan: well by the bridge (188,579).
- Manucci I p.184: about twelve arches; two gates to the city.

## 5c. Old plan fitted by thin plate (29 points; affine rms 11.6 m; leave-one-out median 8.3, rms 10.4 m): all +-8-10 m
- Square: W inner face x 114, Naubat wall 222, N wall 81, S wall -87. Tank platform (152,14)-(180,-13), centre (166,1).
- S street: arcades x 145-152 and 181-189, canal x 164-166, y -88 to -380; side gates (149,-230) (184,-228); end gate y about -375.
- N street: arcades x 143-151, 180-189; canal drawn y 94-182, cross barrier y 194; triple N gate (145-173, 324).
- Lane from the N gate to Salimgarh: (165,394) (170,476) (162,566).
- CANAL ENTRY: banked channel from the NW angle bastion (93,407), (134,378), (136,326), through the triple N gate, then due E on y 316-329 to the Shah Burj (477-488,327), outside the N wall of the gardens. Agrees with H p.146 (enters by the angle bastion), H p.155 (outside the N garden wall), CS pp.238-9 (branch due E), AR10 p.26 (aqueduct along the N side of Hayat Bakhsh, into the pavilion behind its central niche) . RIVAL ENTRY, not agreeing: MATH p.19 has the canal come in by a sluice under the Shah Burj at the NE corner; EK pp.11-26 say near the Shah Burj. Reported as a conflict.
- Baoli: L with two stairs; shaft (196,340), N stair to (196,377), W stair to (172,351). ASI scans: block x 183-216, y 339-371. Taken shaft (197,345) +-7.
- Mahtab Bagh corners (180,288) (290,281) (304,153) (187,165); N strip with 4 long beds to y 315 and pavilion (235,290); N-S canal x 238-246, y 276-173; E-W canal y 238-241; tank (194,241); W gate (180,241); E gate (299,230).
- Hayat Bakhsh x 297/311-461/466, y 141/155-307/325; terrace E edge 478-486; Moti Mahal (467-481, 208-270); Hira Mahal (473,177) 1842.
- N gardens (221-308, 319-374) and (220-308, 379-437), together 87 x 118 m: candidate for Angur Bagh 139 x 107 m, inference only. Triangle garden (385-462, 335-386).
- Rang Mahal garden drawn (409-461, +-43), true size 93.6 m sq. Garden 2 (415-461, -85 to -162), tank (434-443,-119 to -132). Garden 3 beds (417-457,-207 to -243). SE garden four beds (412-464,-255 to -315).
- SW gardens (7-106,-19 to -86); beds (82-124,-271 to -295), (75-120,-302 to -355).
- Chhatta S lane x 63-66 to y -117; N lane x 60-63 to y 139 and on to y 245.
- Rooms along the S wall (198,-387)-(398,-398). Pillared block (265-324,-312 to -342). Well-like marks (55,-97) (35,-198) (406,-364).
- River: W bank 50-70 m from the river wall opposite the palaces, about 95 m wide, close to the wall at the Shah Burj.

## 5d. SK12 written dimensions (nums.png, model.py)
- River chain N to S from y=320: 38'8", 567'10", Hammam 67'6", 46'8", Diwan-i-Khas 90'8", 46'1", 15'0", Musamman Burj 28'8", 73'6", Rang Mahal 156'2", 302'0", Mumtaz Mahal 88'4", 581'6". Sum 2,102.6 ft = 640.9 m; OSM 640 m. Centres: Hammam 124.9, Diwan-i-Khas 86.5, Musamman 49.7, Rang -0.9, Mumtaz -130.2; Asad Burj reached at y -320.9.
- W-E chain back from the river face x 486: Rang Mahal 69 ft, garden 306'4", rooms behind the hall 39', hall 60'3", court 327'10", Naubat 68'3", square 349'5", Chhatta 338'. Gives Diwan-i-Am hall centre x 350, Naubat 231, square x 114-220.5, Chhatta x 11-114.
- W curtain 1,013' and 1,110' (309 + 338 m); SW oblique 375'; S wall 265' or 295' (digit unclear) and 781'6"; Delhi Gate octagon 60'; Delhi barbican 94'10" x 192'; Lahori barbican 137' x 197'; Chhatta 27' wide; Naubat 98' x 68'3"; Diwan-i-Am about 179' x 60'3".
- "1630-0" on the S street, drawn from the tank edge to the Delhi Gate: 497 m, impossible; OSM gives about 376 m = 1,234 ft from the tank edge. Unresolved: the first digits may be 12, 13 or 10. Do not use it.
- Hayat Bakhsh: tank to pavilions 184'6" (56.2 m) each side; pavilions 48'10"; terrace to N pavilion 278'8" (84.9 m). The tank is printed "16-3", impossible; use Zafar Hasan 158'3" x 153'.

## 5e. Scan 37 (Hayat Bakhsh, Nahr)
Its bar (2.31-2.33 px/m) is 13 % off against the mapped pavilion spacing 171 m (2.62-2.65 px/m). At the mapped scale: garden 181 m N-S; tank with border 50 x 46 m; main channels 4.8-5.0 m; causeways 14-15 m; beds 35 m square, four per quarter; side paths 4.8 m with 1.6 m channels; perimeter walk 8-9 m; side channels on y 272, y 183, x 423; small tank 5.4 m sq E of the main one. Nahr: own bar 3.41 px/m; channel 3.4-3.55 m wide, lobes 9 m apart, terrace 21.9 m wide, centre 10.4 m from the river wall = x 477.

## 5f. Later authors
- H p.144: Lahore, Delhi, Water Gate, small river postern, Salimgarh Gate; wooden drawbridges till 1811; gardens along the moat. H p.145: canal in the centre of the Delhi Gate road, raised footways, two-storeyed houses; triple gates N and S of the square; side gates to W and E. H p.146: third triple gate at the N end, stables beyond. Diwan-i-Am court 180 x 140 yd. H p.155: N pavilion fed from the canal at its back. H p.156: Mahtab Bagh fed from the street canal by a cascade.
- F p.22: 1,600 x 3,200 ft; hall 375 ft, two storeys. F pp.23, 26-27: square 540 ft N-S x 360 ft E-W, tank at the crossing of the roads; N street believed never quite finished. F p.28: court 540 x 420 ft, two-storeyed arcade. F p.40 baoli just W of the main road outside the W end of Mahtab Bagh (contradicts P2, scans and the standing building E of the street).
- EK p.48 n.3: 3,100 x 1,650 ft. p.49 bank between fort and river, flooded in the monsoon. p.53 octagon on a 10:6 grid of 82 m, N strip added parallel to Salimgarh, a wall shutting the emperor's gardens from the N area. pp.11-26 canal by the Kabuli Gate, one branch into the palace near the Shah Burj.
- GARG: gateway inside the SE wall, long steps down E to an underground rectangular tank just short of Asad Burj, gate SE, triangular barbican with SW gate (walled up) and E gate; argues it was a water outlet.
- DRAIN: covered drain Delhi Gate to moat, stone floor, brick arch, 17th c.
- BAOLI: shaft S of tank, tank 6.1 m sq, shaft 14 m deep, stairs W and N.
- MAN p.183-4: open sandy space for elephant fights below the river front; river too low to water the gardens, hence the canal; fish in the channels; one large garden N and one S.
- AR10 pp.26-28: Shah Burj pavilion front 63'3", depth about 32 ft, 5 bays; water by aqueduct along the N side of Hayat Bakhsh; cascade slab 8'6" wide falling from a ledge 6 ft above the floor to 3'9" (AR05 p.18: 3'3"); balustrade 3'6"; shallow basin 9'6" wide, then the Nahr.
- AR10 pp.31-32 (Asar-us-Sanadid): tower 16 gaz, 3 storeys, first on a plinth 12 gaz above ground; room 8 gaz; tank 3 gaz; W tank 3.5 x 2.5 gaz; channel 1.5 gaz; fall to the river under the E niche; all the fort's waterworks start here, each channel named after what it feeds.
- GL pp.83-91: garden buried under 3 ft; big tank deepened with a parapet, probably with the Zafar Mahal; side channels cut each quarter in four squares; two old wells; E terrace about 5 ft up, brick retaining wall with recessed pointing from Hammam to Shah Burj; copper pipes of fountains in the Nahr; basin before Hira Mahal late Mughal; drain between Rang Mahal and Mumtaz Mahal to a doorway bricked up by the Mughals. GL p.62: jharna and bridge to Zafar Mahal by Bahadur Shah II; wooden mosque S of the garden 1750. GL pp.7-8: princes' houses N of Hayat Bakhsh, stables in the extreme NW, retinue houses W of the street.

## 5g. Which water branches existed in 1670
Backed by 17th-c. text: Nahr through the river palaces 4 gaz; N street, square, S street, ditch 4 gaz; Mahtab Bagh E-W 4 gaz; Hayat Bakhsh cross 6 gaz; Rang Mahal and Begum gardens; ditch fed from the Nahr and the river; fall from the Shah Burj to the river.
Only from the pre-1857 plan and later texts: entry at the NW angle bastion, feeder along the N garden wall. No other entry is drawn on P2, but MATH and EK name the Shah Burj as the entry. Well inferred at most for 1670.
Post-1670: jharna in Hayat Bakhsh, Hira Mahal basin, raised tank parapet.

## 5h. Best positions for the model
Hayat Bakhsh x 283-467, y 137-321, terrace x 466-487, Nahr centre x 477. Square x 112-218.5, y +-82, tank and street crossing (166,0). Streets 32.8 m clear centred x 166. Court x 234-335 (100 m, SK12) or to 365 with the hall, y +-83. Rang Mahal garden x 369-463, y +-47, tank (416,0) 38.4 x 37.6 m. Begum garden 54.9 m sq about (429,-128).

## 6. MODEL ERRORS (modelplan.png; x=(px-192.5)/1.6, y=(1216.5-py)/1.6; model.py)
| Item | Model | Evidence | Error |
|---|---|---|---|
| South curtain (wall line) | y -366 | y -405 at the gate, -409 at the E end | 39-43 m too far N (the model's towers on it are centred y -362) |
| Delhi Gate | (202,-362) | (166,-398) | 36 m E, 36 m N |
| Delhi barbican turrets | (171,-402) (231,-402) | (133,-456) (197,-457) | 34-38 m E, 54 m N; depth 38 for 52 m |
| SW corners | (0,-296) (57,-362) | (-5,-322) (71,-404) | 26 m N; 14 m W, 42 m N |
| S wall E corner | (425,-362) | (401,-409) | 24 m E, 47 m N |
| Asad Burj | (501,-278) | (482,-326) | 19 m E, 48 m N |
| S curtain towers | one, x 313 | two, x 244 and 325 | one missing |
| W towers | y -197 -98 102 204 | -225 -119 115 221 | 28 21 13 17 m |
| NW corners | (0,307) (40,359) | (0,332) (82,414) | 25 m S; 42 m W, 55 m S |
| N point | (138,497) | (151,572) | 75 m short |
| N tip and NW towers | none | (126,574), (108,490) | missing |
| NE wall | towers (259,439) (380,381) | bend tower (403,412), no other | 23 m W, 31 m S; one tower too many |
| Shah Burj | (501,324) | (488,327) | 13 m E |
| River curtain | x 500-504 | 487 | 13-17 m E |
| Shah Burj y, court width, Rang Mahal y etc. under 5 m | - | - | under OSM noise, not significant |
| Tower total | 19 | 21 | 2 short |
| Lahori barbican | W wall x -43, turrets (-41,+-29), 58 m centre to centre | W wall -47, turrets (-52,34) (-52,-32), 66 m centre to centre | turrets 11 m too far E, 8 m too close together; opening N is right |
| Naubat Khana | 256 | 226 | 30 m E |
| Diwan-i-Am | 382 | 354 | 28 m E |
| Rang, Khas, D-i-Khas | x 487; y 0, 43, 84 | 474-477; 0, 51, 89 | 10-13 m E; 0, 8, 5 m S |
| Mumtaz Mahal | (487,-149) | (470,-128) | 17 m E, 21 m S |
| Moti Masjid | (448,130) | (430,128) | 18 m E |
| Garden pavilions | (408,160) (408,289) | (374,142) (375,313) | 33 m E; spacing 129 for 171 m |
| Garden cross | (408,224) | (375,229) | 33 m E |
| Garden bed box | x 92-482, y -74 to 290 | Hayat Bakhsh x 283-467 y 137-321; Mahtab x 180-300 y 155-288 | covers square, court, streets |
| Street axis | N 196, S 200 | 166 | 30-34 m E |
| Street clear width | 30 m | 32.8 m (40 gaz); P2 29 m +-8 | within tolerance, not an error |
| Street arcades | y 13..290, -12..-290 | 82..324, -82..-375 | run 70 m through the square; ends 34 and 85 m short |
| Square | x 88-247, y -72..77 | x 112-218.5, y +-82 | 159 for 107 m E-W; 149 for 164 N-S |
| Court arcades | y -72, 73 | +-83 | 10 m short each side |
| Chhatta | x 8-87 (79 m) | to x 112-114 | 25 m short |
| Baoli | (254,329) (243,313) | (197,345) | 46-57 m E, 16-32 m S |
| Salimgarh | W (256,499), SE (528,376) | (200,600), (505,408) | 115 m; 23 m E, 32 m S |
| Ditch depth | 10.6 m below town | 8.2 m (10 gaz), 9.1 m (30 ft) | 1.5-2.4 m deep |
| Crest above town | 22.9 m | 20.5 m (25 gaz) text; 22.9 m (75 ft) later | 2.4 m if the text is used |
Not visible on the plan picture: Mahtab Bagh, N gardens, SW and SE gardens, Rang Mahal and Begum garden tanks, square tank, street canal, canal entry and feeder, triple N gate, side gates, Water Gate barbican, Jahangir's bridge landing on the N point.

## 7. Conflicts (source against source)
- Hayat Bakhsh tank: Waris in translation "8 gaz"; Salih 60 x 60 gaz; Zafar Hasan 158'3" x 153'. Fountains "three rows" (Waris tr.) or 30 to a channel (Salih).
- River-side foundation: 2 gaz (Waris tr. p.1111), 12 gaz (Salih p.23), 12 yards all round (Zafar Hasan, Carr Stephen).
- Wall height: 25 gaz (texts), 110 ft of which 75 above ground (Guide), 33.5 m (ASI 2004). River wall 60 ft (Guide), 18 m (ASI), palace plinth 12 gaz (texts).
- Ditch: 25 x 10 gaz (texts), 75 x 30 ft (Guide, Zafar Hasan).
- Gates: Waris six; Salih four and two wickets; Hearn five. Water Gate a true gate (ASI) or a water outlet (Garg).
- River: touches the E wall (Waris, 1648); sandy space between (Bernier 1663, Manucci); close to the wall and 900 ft broad in 1843 (AR 1905-6).
- Square: 200 x 140 gaz; 540 x 360 ft (Fergusson); 349'5" E-W (Sanderson); "200 x 140 ft" (Carr Stephen, Zafar Hasan, Guide: unit slip).
- Rang Mahal garden: 177 x 115 or 107 x 115 gaz (Waris versions); 307 ft square (AR 1907-8); 306'4" (Sanderson). Tank 50 x 7 or 50 x 48 gaz; 126' x 123'6".
- Chhatta: 230 ft (Zafar Hasan), 266 ft (later Guide), 338 ft (Sanderson 1912), 375 ft over all (Fergusson). Width 27 ft, or 13 in one text.
- Diwan-i-Am court: 204 x 160 gaz; 540 x 420 ft; 550-560 x 300 ft; 327'10" E-W to the hall. Arcade one storey (Bernier, Hearn, Guide) or two (Fanshawe).
- Perimeter: 3,300 gaz = 2,706 m (Salih); 2.41 km (ASI); 2,572 m (own, with N point).
- Canal entry: angle bastion at the NW (Hearn, old plan); under or near the Shah Burj (Mathur, Ehlers and Krafft). Water by canal (all early texts) or pumped from the river (web, INTACH text).
- Baoli: Tughlaq (Gupta, Nanda) or late Afghan (Zafar Hasan). West of the main road (Fanshawe 1902, may mean the military road) or E of the old street (plans).
- Jahangir's bridge: five arches (Guide) or about twelve (Manucci); 1621 or 1622.
- Barbican walls: 40 ft (Guide) or about 10.5 m (web); OSM tag 10 m.
- N street finished (Waris, Salih) or never quite finished (Fergusson in Fanshawe).
- Lahori barbican builder: Aurangzeb (all); dates only from the letter tradition.
- Moti Mahal: shown on the pre-1857 plan, no date found. Hira Mahal: 1842 (Zafar Hasan No. 30 area).
- Shah Burj pavilion 60'2" x 33' (Zafar Hasan) or 63'3" x 32' (Sanderson). Cascade foot 3'3" (AR 1904-05) or 3'9" (AR 1909-10).
- Platform height along the street: 5-6 ft (Constable's Bernier) or lower figures in other versions.

## 7a. Barbican dates
Guide 1914 and later Guide pp.8-9, AR 1911-12 p.4, Hearn p.145 area, Carr Stephen: both main barbicans are Aurangzeb's. The tradition of Shah Jahan's letter from his Agra prison puts them between 1658 and his death in 1666 (Fanshawe chronology), so in place by 1670: inferred from a tradition. The Water Gate barbican is only "probably" Aurangzeb's (Zafar Hasan) and has no date: standing in 1670 not proved.
Fanshawe (chapter on the fort): a garden of Shah Jahan lay in front of the Lahori Gate and was doubtless ruined by the barbican.
Delhi barbican in OSM: outer x 134-198, y -405 to -457; inner court x 149-181, y -405 to -441, gate passage at y -429 (-424 to -434). SK12 inner depth 94'10" (28.9 m) from the front of the gate, width 192' (58.5 m).

## 8. Gaps
Street, square and canal bed levels never published; CCMP, TU/e thesis and UNESCO files unread; no size for the Delhi Gate drain or the Asad Burj tank; no evidence of a water lift inside the fort; trees and paving hardly documented; exact Angur Bagh place; NE postern true place; N tip destroyed; 17th-c. river distance only in words; stairs to the wall walk only partly shown.

## 9. Late additions (AR 1911-12 pp.6, 9-10, https://archive.org/details/in.ernet.dli.2015.207521)
- Moti Mahal on the E terrace was among the palaces damaged by guns shortly before Panipat (1761), so it was older than that; Waris and Salih put three buildings on the terrace, so it may be one of them: inference.
- Sayyid Ahmad: an old zigzag channel in front of the Hira Mahal had 24 silver fountains (p.10 n.3). Copper pipes of several fountains found in the Nahr.
- A vaulted underground passage was found near the Hira Mahal, seeming to run N-S along the E wall; not explored then.
- E terrace about 5 ft above the garden; brick retaining wall with recessed pointing from the N wall of the Hammam to the Shah Burj.
- Hayat Bakhsh (contemporary historians, p.10): fruit trees interlaced so that the sky was hidden; tank 60 x 60 gaz, 49 jets inside and 112 round it; walks 20 gaz; channels 6 gaz with 30 fountains.
