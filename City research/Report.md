# The Red Fort of about 1670: true layout, what was wrong in the model, and what was built

Written 27 December 2026; the section *What was built* was added on 28 December. Your earlier .blend files have not been changed, and no human figure has been touched.

## The short version

- The model has the right buildings in the right order, but most stand **13 to 55 m from their true place**. The southern wall is about 41 m too far north, and the northern point of the fort is about 53 m short.
- The model's ground is one flat sheet. The real fort is stepped: private courts lie 1.25 m below the palace floors, and the great garden lies 1.6 m below the river terrace.
- The river is about 7 m too low, so the river wall looks 18 m high. It was 7.5 m.
- About 68 near-identical house courts fill the south and west. They are invented. No record of 1670 shows how those quarters were laid out.
- The wall towers are far too fat: about 24 m across and all round. The real ones are 9 to 13 m across, 7 round and 14 eight-sided.
- Gates, main halls and the bazaar have believable heights. Most are within 1 to 2 m; the drum house and Diwan-i-Am kiosks are the main exceptions.

## What is in this folder

| File | What it shows |
|---|---|
| Sheet 1 - Measured master plan | Every part at its true place, with size, level, height and how sure we are |
| Sheet 2 - Your model against the true plan | Your model in blue on top of the truth, with arrows and distances |
| Sheet 3 - Levels and heights | Cuts through the fort, true above, model below |
| Parts table.csv | All 80 parts as a table (opens in Excel), with sources |
| Notes, Working | Full research notes (where they differ from the sheets, the sheets are right), the checkers' notes, and the data and scripts behind the sheets |

Each sheet is there as a PDF (sharp at any zoom) and a PNG.

**How sure:** A = measured, still standing or dug up (within about 1.5 m, 3 m at the far north and south ends). B = size written down in the 1600s. C = likely, seen only on plans made after 1750. D = not known.

## How the fort was laid out

Positions are metres east (x) and north (y) of the Lahori Gate.

**Main axis, west to east**

1. Lahori Gate. The outwork in front of it has its own gate on the north side, so you came in from the side and then turned left to the main gate. (Tradition gives the outwork to Aurangzeb; no text gives its year.)
2. Covered bazaar, 93 m long (96 m counted from the gate's domed hall): eight bays, an open eight-sided court 15 m wide, eight more bays.
3. Great square, 162 by 114 m, open to the sky, with low guard rooms round it. The two long streets and their canal cross it.
4. Drum house, 21 by 30 m. Everyone but princes dismounted here.
5. Court of public audience, 166 by 130 m, with one-storey arcades round it. A railed platform 84 by 49 m surrounds the Diwan-i-Am.
6. Rang Mahal garden, an exact square of 93.6 m, dug up in 1907-08. Its tank is 38 m square.
7. Rang Mahal, on the river wall.

**River front, south to north:** south river tower, Jahanara's palace with a garden court and eight-sided tank, Rang Mahal, Khas Mahal with its gilt-domed tower, Diwan-i-Khas behind an arcaded court of 57 by 49 m, Hammam, then the terrace of the great garden, ending at the Shah Burj where the water came in.

**North:** the Hayat Bakhsh garden, about 182 m square, with a tank of 47 by 48 m and no building in it before 1842. West of it a second garden with a red pavilion in its middle. Then the north street, with the royal stables along it, leading to Jahangir's bridge and Salimgarh.

**South:** an open street 32.5 m wide with a canal down the middle and a raised walk along each side, running from the square to the Delhi Gate. The women's quarter lay east of it.

**Water:** one canal, 4 gaz (3.25 m) wide, fed the palaces along the river terrace. Another line ran through the stables, the north street, the square and the south street to the ditch.

## Levels that matter

0.0 is today's roadway in the Lahori Gate.

| Place | True level |
|---|---|
| Diwan-i-Am floor | +1.29 |
| Rang Mahal, Khas Mahal, Diwan-i-Khas floors | +0.20 to +0.27 |
| River terrace | about +0.2 |
| Great square | -0.4 today; about -1 in 1670 (inferred) |
| Courts before the river palaces | about -1.0 |
| Hayat Bakhsh garden beds | -1.36 |
| Ditch bed | about -8.2 when new (10 gaz deep, from the texts) |
| Old ground at the foot of the river wall | -7.35 |
| River | about -9.6 (12 gaz below the terrace, from the texts) |
| Wall-walk, and tips of the merlons | +15.4, and about +18.8 |

## What is wrong in the model

| Building | Must move | Direction | Size in the model | True size |
|---|---|---|---|---|
| Lahori Gate | 0 m | in the right place | 20 × 63 m | 26 × 49 m |
| Delhi Gate | 53 m | 38 west and 38 south | 44 × 24 m | 50 × 23 m |
| Covered bazaar | 15 m | 15 east | 79 × 17 m | 93 × 26 m |
| Drum house | 29 m | 29 west | 17 × 34 m | 21 × 30 m |
| Diwan-i-Am | 28 m | 28 west | 26 × 60 m | 18 × 54 m |
| Rang Mahal | 13 m | 13 west | 23 × 49 m | 21 × 48 m |
| Khas Mahal | 15 m | 13 west and 7 north | 23 × 26 m | 22 × 18 m |
| Diwan-i-Khas | 15 m | 14 west and 4 north | 21 × 28 m | 21 × 28 m |
| Hammam | 23 m | 23 west and 5 south, and a quarter turn | 22 × 33 m | 40 × 21 m |
| Moti Masjid | 21 m | 21 west and 2 south | 24 × 15 m | 21 × 15 m |
| Jahanara's palace | 26 m | 15 west and 21 north | 26 × 25 m | 25 × 27 m |
| South pavilion | 41 m | 35 west and 20 south | 18 × 16 m | 14 × 11 m |
| North pavilion | 42 m | 35 west and 24 north | 18 × 16 m | 14 × 11 m |
| Shah Burj pavilion | 19 m | 12 west and 15 north | 25 × 26 m | 21 × 11 m |
| Step-well | 55 m | 48 west and 26 north | 30 × 30 m | 35 × 48 m |

Also wrong:

- **Hayat Bakhsh garden:** 137 by 131 m, about half its true area. Its tank is 16 m wide instead of 47.
- **Rang Mahal garden:** 67 m square instead of 94, tank 16 m instead of 38.
- **Before the Diwan-i-Khas** there is a garden. It was a paved court with red stone arcades on three sides.
- **Arcades** run straight across the great square, which should be open.
- **Palace floors on the river** stand 0.9 to 1.1 m too high.
- **Missing:** the street canal, the canal's entry from the north-west, the triple gates, the wide railed platform, Jahanara's garden, the second garden of her mansion, the Water Gate, two red pavilions on the terrace, the low rooms behind the walls, the raised street walks, and two of the 21 wall towers.

## The covered bazaar, against the measured drawing

I built the bazaar before I found this drawing, so these are errors in my own work:

| | Model | Measured |
|---|---|---|
| Length | 79 m | 93 m |
| Open octagon | 9 m | 15.1 by 15.5 m |
| Bay width | 4.38 m | 4.17 m |
| Upper floor | about 4.65 m | 4.2 m |
| Top of the vault inside | 11.9 m | 10.5 m |
| Roof | 12.6 m | 11.4 m |

The bay count (8 + 8) and the clear street width (8.2 m, true 7.9 m) are right. The older books give the octagon as 30 ft (9 m), which is the length of one side of it.

## What nobody knows

- The plan of the women's quarter and of the workshops. Bernier saw large halls and courts with gardens and running water, but gives no layout. Salih puts workshops in the rows along the two long streets.
- How many storeys the street arcades had. One is likely; no writer says.
- Whether a tank stood in the middle of the great square. Only plans made after 1750 show it.
- Where the kitchens, mint, treasury and arsenal stood. No writer of the 1600s says. The usual places come from books of the 1870s and 1900s.
- Which garden pavilion was Sawan and which Bhadon. The authorities contradict each other, and nobody in the 1600s uses the names.
- The years the two gate outworks were built. Tradition says Aurangzeb. Bernier in 1663 describes none, and Tavernier in 1665 mentions a first court.
- Where the canal crossed the fort wall. Inside, it came first to the Shah Burj.

**Your plan image** shows the fort of the 1840s, not 1670. The house lots along the south street, "Naumohalla", the wooden mosque, and the buildings in and beside the garden are later. I left them out.

## Where sources disagree, and what I followed

| Question | Followed | Why |
|---|---|---|
| River wall: 60 ft, or 12 gaz | 7.5 m of wall above the old ground | Survey, 1600s texts and 1858 photographs agree; the 60 ft of the old guidebooks does not |
| Rang Mahal garden: 177, 107 or 115 gaz | 93.6 m square | It was excavated |
| Great tank: 8 or 60 gaz | 47 × 48 m (60 gaz) | It still stands; the 8 is a slip |
| Red pavilion: middle or north end of its garden | Middle | Waris, about 1656, over a plan made after 1750 |
| Drum house height: 46 ft or 56 ft 6 in | Both | 14.1 m at the west edge, 17.0 m at the east parapet |
| Length of Chandni Chowk: 1,520 gaz (1,234 m) | about 1,430 m from the royal square | The mosque at its west end still stands |
| Length of the south street: 1630 ft on the 1912 plan | about 297 m | 1630 ft would end outside the fort; it must be a misprint |

## Checks

- **Overlay on the survey:** I laid my drawn plan on top of the 2006 survey map. The first try showed the great garden, its tank and pavilions, the Hammam and Jahanara's palace 2 to 4 m out, and the wall towers drawn far too large. I corrected them and looked again close up at every part I had moved. They follow the survey lines. (The Water Gate outwork is only roughly drawn.)
- **Scale:** the great tank, Hammam and Jahanara's palace, read off the survey, match their taped sizes within 0.7%.
- **Against the 1912 tape:** 16 distances, 15 within 1.5 m, the last within 2 m. One row assumes the tape started at the front platform of the Diwan-i-Am; from the columns it would be 3 m out.
- **One disagreement left:** added end to end, the 1912 tape makes the river front 641 m between the two corner towers. The survey makes it 635 m, 1% less. I followed the survey, because single buildings match it. Allow up to 3 m at the far north and south ends.
- **Against the texts:** the garden measures 224 gaz (225 recorded), the river terrace 26 (26), the Shah Burj 16 (16). The towers come to 7 round and 14 eight-sided, as recorded, if the lost tower at the north tip was eight-sided.
- **Three separate checkers** tried to disprove the levels, sizes and dates from the original page images. Of 116 claims, 61 held, 38 were corrected, 2 were thrown out and 15 cannot be settled from any source found. The sheets follow those results. Their notes are in the Notes folder.
- **Self-check:** no two parts of the plan overlap by mistake and nothing falls outside the walls.
- **Not checked by eye:** some later books (Marshall, Hearn, Fanshawe, Carr Stephen, the 1916 List) were read as scanned text only. The heights of the low arcades and of the lost courts are estimates. Today's ground is partly raised or silted, so 1670 ground levels are inferred where the table says so.

## What was built

You said yes, so the corrected fort now exists as a new file, `Qila Mubarak - True City 1670.blend`. The comparison above describes the earlier model.

**From the evidence (A and B):** the walls with their 21 towers, both gates with their courts, the ditch, the river wall and its terrace, the square with its two streets and street canals, the drum house, the court and hall of public audience, all palaces on the river, the baths, the Pearl Mosque, the great garden with its tank, channels and pavilions, and the stepped ground at the levels in the table. Your detailed buildings are reused there as linked copies.

**The covered bazaar** follows the measured drawing: 93 m long, open octagon of 15 m, bays of 4.17 m, upper floor at 4.2 m, vault at 10.5 m, roof at 11.4 m.

**Improvised in the style of the time (D, tagged as supposition):** the workshops, stables, kitchens, storehouses and guard yards; the courts and gardens of the women's quarter; the houses of the town; and small things such as carts, looms, awnings and flower beds. The view layer *Without suppositions* leaves these out.

**The town** was not part of the first study. It is placed from the open street map, wherever a building of the time still stands or its site is known:

- *Jami Masjid, Fatehpuri mosque, and the Delhi, Turkman, Ajmeri and Kashmiri Gates* stand at their real sites. So does the city's own Lahori Gate, which is gone.
- *Chandni Chowk* is about 1,430 m long here, from the royal square to the Fatehpuri mosque. The texts give 1,520 gaz, which is 1,234 m. But the mosque still stands at the end of the street, about 1,575 m from the fort, so I followed the ground.
- *The city wall* runs between those gates, but its exact line, its towers and the Kabul, Mori and Nigambodh Gates are approximate (C). The walls of Salimgarh served as the pattern.
- *The river* comes down from the north-west, past the Kashmiri Gate and the Nigambodh Gate. Its course is likely (C). The fields, trees and villages on the far bank are improvised (D).

**No people.** The new file has no human figures, because you asked me to leave them alone.

## Main sources

- Archaeological Survey of India / CRCI: total station survey of the fort (map dated 2006) and measured section along the main axis.
- Waris, *Padshahnama*, translated by S. A. N. Rezavi; Muhammad Salih Kanbo, *Amal-i Salih*; *Alamgirnama*; *Maasir-i Alamgiri*.
- F. Bernier (letter of 1663); J.-B. Tavernier (visit of 1665).
- G. Sanderson, *Delhi Fort: a Guide*, with the taped plan of about 1912; J. P. Tucker's excavation report, 1907-08; Zafar Hasan's *List of Monuments*, 1916.
- Plans: Jaipur (after 1750) and the 1840s drawing you attached.

Links to every page are in the Notes folder.
