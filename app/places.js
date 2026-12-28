/** Places you can jump to: where you stand (metres east, north, up), and which way you face (degrees, 0 = east, 90 = north). */
export const SPOTS = [
  { name: 'Chandni Chowk', note: 'The city’s main street, with the fort at its end', at: [-262, 3.3, 1], yaw: 0 },
  { name: 'Lahori Gate', note: 'The great west gate, seen from the royal square', at: [-84, 62, 1], yaw: -45 },
  { name: 'Covered bazaar', note: 'Two floors of shops under one long vault', at: [21, -.5, 1], yaw: 0 },
  { name: 'Great square', note: 'The drum house and the first court', at: [118, -26, 0], yaw: 17 },
  { name: 'Audience court', note: 'The hall where the emperor sat before the public', at: [296, -30, 0], yaw: 31 },
  { name: 'Rang Mahal', note: 'The painted palace and its garden', at: [440, 4, 0], yaw: -8 },
  { name: 'Khas Mahal', note: 'The emperor’s rooms and the Stream of Paradise', at: [470.6, 27, 1], yaw: 82 },
  { name: 'Diwan-i-Khas', note: 'The marble hall of private audience', at: [432, 68, 0], yaw: 25 },
  { name: 'Hayat Bakhsh garden', note: 'Channels, flower beds and the great tank', at: [366, 266, 0], yaw: 80 },
  { name: 'River terrace', note: 'The Shah Burj tower above the Yamuna', at: [470.5, 262, 1], yaw: 85 },
  { name: 'Wall walk', note: 'On top of the wall beside the Lahori Gate', at: [-1, -84, 15.4], yaw: 84 },
  { name: 'South street', note: 'The arcaded street that runs to the Delhi Gate', at: [157.5, -112, 0], yaw: -88 },
];

// Name, west, south, east, north. The first one you are inside of is shown.
const AREAS = [
  ['Lahori Gate', -9.6, -24.7, 16.8, 24.7], ['Forecourt of the Lahori Gate', -53, -37, -9.6, 37], ['Open court of the bazaar', 50.7, -7.5, 65.8, 7.5], ['Covered bazaar (Chhatta Chowk)', 16.8, -13, 109.6, 13],
  ['Drum house (Naubat Khana)', 216.3, -15, 237.7, 15], ['Great square (Jilaukhana)', 99.6, -91, 223.3, 91], ['Hall of public audience (Diwan-i-Am)', 340.6, -27.2, 370, 27.2], ['Court of public audience', 223.3, -93, 369.8, 93],
  ['Rang Mahal', 463.4, -24, 486, 24], ['Garden of the Rang Mahal', 369.8, -47, 463.4, 47], ['Khas Mahal and Musamman Burj', 462.5, 41, 490, 59.3], ['Hall of private audience (Diwan-i-Khas)', 463.4, 73, 486, 102],
  ['Hammam', 444.9, 114, 486, 134.8], ['Moti Masjid', 416.9, 119, 437.7, 134.8], ['Court of private audience', 414.8, 59, 463.5, 116], ['Lesser court', 378, 52, 414, 112],
  ['Jahanara’s palace', 459.6, -141, 486, -114], ['Jahanara’s garden', 403, -155, 459.6, -100], ['Second garden of Jahanara’s mansion', 415, -257, 486, -189], ['Garden by the south river tower', 416, -314, 486, -272],
  ['North pavilion', 365, 306, 381, 318], ['South pavilion', 365, 133, 381, 144.5], ['Great tank', 349, 201, 397, 250], ['Shah Burj', 463.5, 300, 500, 335], ['River terrace', 463.5, 135, 486, 306], ['Hayat Bakhsh garden', 282, 135, 463.5, 317],
  ['Lal Mahal', 228, 221, 242, 230], ['Moonlight garden (Mahtab Bagh)', 190, 161, 282, 292], ['Long garden', 189, 292, 282, 317], ['South street', 139.7, -388, 189.1, -91], ['North street', 139.7, 91, 189.1, 317], ['Delhi Gate', 130, -456, 196, -388],
  ['Step-well (Baoli)', 176, 329, 211, 377], ['Vineyard (Angur Bagh)', 222, 334, 330, 440], ['Women’s quarter', 192, -372, 412, -98], ['South-west quarter', 12, -385, 139, -100], ['North-west quarter', 12, 100, 138, 318], ['Garden south of the bazaar', 17, -84, 99, -13], ['Garden north of the bazaar', 17, 13, 99, 80],
  ['River terrace', 463, -420, 490, 420], ['Qila Mubarak', 0, -420, 490, 560], ['Royal square before the fort', -160, -170, 0, 170], ['Chandni Chowk', -1600, -45, -160, 45], ['Shahjahanabad', -2200, -2000, 0, 1600], ['Bank of the Yamuna', 480, -2000, 900, 2000],
];
export const areaAt = (x, y, z) => { if (z > 12 && x < 495) return 'Up on the walls'; const a = AREAS.find(([, w, s, e, n]) => x >= w && x <= e && y >= s && y <= n); return a ? a[0] : 'Shahjahanabad'; };

/** What the plan picture covers: west, south, east, north. */
export const PLAN = [-330, -450, 530, 410];
