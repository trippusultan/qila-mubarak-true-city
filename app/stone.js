import * as THREE from 'three';

/* One material for the whole city. Each point carries the number of its material; a table holds that material's
   recipe. The stone recipes are the Blender file's own (masonry courses, block tones, bedding, veins, joints),
   worked out in world space, so walls stay sharp however close you stand. Everything else is a baked swatch. */

export const NOISE = /* glsl */`
uniform highp sampler3D noiseTex, cellTex;
float ease(float x, float a, float b) { return smoothstep(0., 1., clamp((x - a) / (b - a), 0., 1.)); }
float ease(float x, float a, float b, float lo, float hi) { return mix(lo, hi, ease(x, a, b)); }
vec4 fbm(vec3 p) { return texture(noiseTex, p * .125); }          // three layered noises, one plain
vec4 cells(vec3 p) { return texture(cellTex, p * .0625); }        // distance to the nearest point, its two random numbers
uvec3 pcg(uvec3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v; }
vec3 white(ivec3 p) { return vec3(pcg(uvec3(p + 100000))) / 4294967295.; }
`;

/* The city is drawn once into a picture of cards: for each pixel the material, its numbers and three directions.
   Stone, light and shadow are then worked out once per pixel in SHADE, however many small pieces overlap there. */
const DIRECTION = /* glsl */`
uint fold(vec3 n) { n /= abs(n.x) + abs(n.y) + abs(n.z); return packSnorm2x16(n.z >= 0. ? n.xy : (1. - abs(n.yx)) * vec2(n.x < 0. ? -1. : 1., n.y < 0. ? -1. : 1.)); }
vec3 unfold(uint u) { vec2 o = unpackSnorm2x16(u); vec3 n = vec3(o, 1. - abs(o.x) - abs(o.y)); float t = max(-n.z, 0.); n.xy -= vec2(n.x < 0. ? -t : t, n.y < 0. ? -t : t); return normalize(n); }`;

export const VERTEX = /* glsl */`
#include <batching_pars_vertex>
in vec4 at; in vec4 nor; in vec2 st;
uniform highp sampler2D table;
out vec4 vSpot; out vec4 vTurn; flat out uvec3 vFlat;            // few and packed: this runs for millions of points
${DIRECTION}
void main() {
  uint packed = uint(at.w * 65535. + .5); vec3 p = at.xyz, n = nor.xyz; float own = .37, coat = 0.;
  float kind = texelFetch(table, ivec2(0, int(packed & 255u)), 0).x; bool laid = kind == 1. || kind == 2.;
  vec3 face = laid ? vec3(vec2(cos(st.x), sin(st.x)) * sqrt(max(0., 1. - st.y * st.y)), st.y) : n;
  #ifdef USE_BATCHING
    mat4 B = getBatchingMatrix(getIndirectIndex(gl_DrawID)); own = B[0][3]; coat = B[1][3];
    mat3 R = mat3(B); vec3 k = vec3(dot(R[0], R[0]), dot(R[1], R[1]), dot(R[2], R[2]));
    p = R * p + B[3].xyz; n = R * (n / k); face = R * (face / k);
  #else
    p = (modelMatrix * vec4(p, 1.)).xyz; n = mat3(modelMatrix) * n; face = mat3(modelMatrix) * face;
  #endif
  vec3 rel = p - cameraPosition; vSpot = vec4(rel, st.x); vTurn = vec4(normalize(n), st.y);
  vFlat = uvec3(packed | uint(clamp(own, 0., 1.) * 255.) << 16 | (nor.w > .5 ? 1u << 24 : 0u), laid ? fold(normalize(face)) : 0u, floatBitsToUint(coat));
  gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * rel, 1.);
}`;

export const DEPTH_VERTEX = /* glsl */`
#include <batching_pars_vertex>
in vec4 at;
void main() {
  vec3 p = at.xyz;
  #ifdef USE_BATCHING
    mat4 B = getBatchingMatrix(getIndirectIndex(gl_DrawID));
    p = mat3(B) * p + B[3].xyz;
  #else
    p = (modelMatrix * vec4(p, 1.)).xyz;
  #endif
  gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * (p - cameraPosition), 1.);
}`;

/** Light shared by city, water and mist: sun through three shadow maps, baked sky and bounce, haze. */
export const LIGHT = /* glsl */`
uniform vec3 sunDir, sunColour;
uniform highp sampler2D shade0, shade1, shade2; uniform mat4 shadeM[3]; uniform vec4 shadeT[3];   // texel, texel, metres deep, metres wide
uniform highp sampler3D gi0, gi1; uniform vec3 giLo[4], giCell[4], giDim[4];
uniform sampler2D sky; uniform float time;
const float PI = 3.14159265;

float dither(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
vec2 disk(int i, float n, float spin) { float r = sqrt((float(i) + .5) / n), a = float(i) * 2.39996 + spin; return r * vec2(cos(a), sin(a)); }

// Penumbras widen with the distance to whatever casts them, as they do under a real sun.
float softShade(sampler2D map, vec3 c, vec4 t, float spin) {
  float gap = 0., hits = 0.;
  vec2 search = vec2(.55) / t.w * vec2(1., t.y / t.x);
  for (int i = 0; i < 4; i++) { float d = textureLod(map, c.xy + disk(i, 4., spin) * search, 0.).r; float g = SHADE_GAP(d, c.z); if (g > 0.) { gap += g; hits++; } }
  if (hits < .5) return 1.;
  float wide = clamp(gap / hits * t.z * .0075, .6 * t.x * t.w, .8);
  vec2 r = vec2(wide) / t.w * vec2(1., t.y / t.x); float lit = 0.;
  for (int i = 0; i < 8; i++) lit += SHADE_GAP(textureLod(map, c.xy + disk(i, 8., spin) * r, 0.).r, c.z) > 0. ? 0. : 1.;
  return lit / 8.;
}
bool inside(vec3 c) { return all(greaterThan(c, vec3(.012, .012, .0))) && all(lessThan(c, vec3(.988, .988, 1.))); }
float sunlit(vec3 P, vec3 N, float spin) {
  float slope = 1. - abs(dot(N, sunDir));
  vec3 c = (shadeM[0] * vec4(P + N * (.012 + slope * .03) + sunDir * .01, 1.)).xyz;
  if (inside(c)) return softShade(shade0, c, shadeT[0], spin);
  c = (shadeM[1] * vec4(P + N * (.06 + slope * .14) + sunDir * .04, 1.)).xyz;
  if (inside(c)) return softShade(shade1, c, shadeT[1], spin);
  c = (shadeM[2] * vec4(P + N * (.2 + slope * .5) + sunDir * .3, 1.)).xyz;
  return inside(c) ? softShade(shade2, c, shadeT[2], spin) : 1.;
}

// A box of baked light: six directions, some of them side by side on a floor, starting so many layers above the bottom of the texture.
vec3 cube(highp sampler3D g, vec3 q, vec3 dim, vec3 n, float up, float row) {
  vec3 a = n * n, big = vec3(textureSize(g, 0)), sum = vec3(0.); q = clamp(q, vec3(.5), dim - .5);
  for (int i = 0; i < 3; i++) { float side = float(i * 2) + (n[i] < 0. ? 1. : 0.); sum += a[i] * textureLod(g, (q + vec3(0., mod(side, row) * dim.y, up + floor(side / row) * dim.z)) / big, 0.).rgb; }
  return sum;
}
/** Light from sky, lamps and neighbouring walls reaching a surface that faces n, per unit of white. The second value leads away from the wall. */
vec3 ambient(vec3 P, vec3 off, vec3 n) {
  vec3 q = (P + off * giCell[3].x * .5 - giLo[3]) / giCell[3], room = min(q - .6, giDim[3] - .6 - q); float fine = clamp(min(room.x, min(room.y, room.z)) * .5, 0., 1.);
  vec3 shop = vec3(0.);
  if (fine > 0.) {
    shop = cube(gi0, q, giDim[3], n, giDim[0].z * 6., 3.);
    if (fine == 1.) return shop;
  }
  q = (P + off * giCell[0].x * .34 - giLo[0]) / giCell[0];
  if (all(greaterThan(q, vec3(.6))) && all(lessThan(q, giDim[0] - .6))) {
    vec3 c = cube(gi0, q, giDim[0], n, 0., 1.);
    return fine > 0. ? mix(c, shop, fine) : c;
  }
  q = (P + off * giCell[1].x * .34 - giLo[1]) / giCell[1];
  bool fort = giDim[2].x < 1. || (all(greaterThan(q.xy, vec2(.6))) && all(lessThan(q.xy, giDim[1].xy - .6)));
  return cube(gi1, fort ? q : (P + off * giCell[2].x * .2 - giLo[2]) / giCell[2], fort ? giDim[1] : giDim[2], n, fort ? 0. : giDim[1].z * 6., 1.);
}
vec3 skyAt(vec3 d, float blur) { return textureLod(sky, vec2(atan(d.y, d.x) / (2. * PI) + .5, asin(clamp(d.z, -1., 1.)) / PI + .5), blur).rgb; }
/* Dust in the air, as in the Blender file: 16 km of sight, up to 120 m high, and it throws sunlight mostly forward.
   Low down, walls keep most of the sun off it. */
vec3 air(vec3 colour, vec3 rel, float eye) {
  float d = length(rel), end = eye + rel.z, s = dot(rel / d, sunDir);
  float keep = exp(-.000245 * d * clamp((120. - min(eye, end)) / max(abs(rel.z), 1e-3), 0., 1.)), lit = mix(.25, 1., smoothstep(2., 26., mix(eye, end, .4)));
  return colour * keep + (vec3(.6, .56, .55) + vec3(6.9, 4.5, 1.95) * .0406 / pow(1.49 - 1.4 * s, 1.5) * lit) * (1. - keep);
}
`;

export const CARD = /* glsl */`
in vec4 vSpot; in vec4 vTurn; flat in uvec3 vFlat;
uniform highp sampler2D table; uniform float time;
layout(location = 0) out uvec4 card;
${NOISE} ${DIRECTION}
void main() {
  vec3 rel = vSpot.xyz, side = normalize(cross(dFdx(rel), dFdy(rel))), N = normalize(vTurn.xyz), P = rel + cameraPosition; if (dot(side, rel) > 0.) side = -side; if (dot(N, side) < 0.) N = -N;
  float kind = texelFetch(table, ivec2(0, int(vFlat.x & 255u)), 0).x, coat = uintBitsToFloat(vFlat.z);
  if (kind == 4. && (vFlat.x >> 24) == 1u) {                      // jets and falls: broken strands
    float strand = fbm(P * vec3(38., 38., 7.) + vec3(0., 0., time * 9.)).b, n = fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588 * fract(time * 7.) * 64., vec2(.06711056, .00583715))));
    if (ease(strand, .36, .66) * .8 + .15 < n) discard;
  }
  // Where in its picture this point lies. Whole repeats are taken off, or a carpet laid 200 repeats from zero would break into blocks.
  // A repeat only a pixel or two wide cannot be told from its neighbour afterwards, so it is marked to take the picture's average.
  vec2 pic = vec2(vSpot.w, vTurn.w), wide = max(abs(dFdx(pic)), abs(dFdy(pic))); bool tiny = false;
  if (kind == 8.) { vec2 lay = texelFetch(table, ivec2(1, int(vFlat.x & 255u)), 0).yz; wide *= lay; tiny = max(wide.x, wide.y) > .4; pic = fract(pic * lay); }
  card = uvec4(fold(N), kind == 1. || kind == 2. ? vFlat.y : packHalf2x16(pic), vFlat.x | (coat > 0. && P.z > coat ? 1u << 25 : 0u) | (tiny ? 1u << 26 : 0u), fold(side));
}`;

export const SHADE = /* glsl */`
precision highp sampler2DArray; precision highp usampler2D;
uniform usampler2D cards; uniform highp sampler2D depthMap; uniform mat3 turn; uniform vec4 lens; uniform vec3 depths, cameraAt;
uniform highp sampler2D table; uniform sampler2DArray plain, plainRelief, pictures; uniform sampler2D closeness; uniform vec2 screen; uniform float frame;
uniform sampler2D was; uniform mat4 before; uniform vec3 moved; uniform float fresh;
${NOISE}
${LIGHT}
${DIRECTION}
#define SET(i) texelFetch(table, ivec2(i, mat), 0)
int mat; vec2 st, own; float piece, carved; bool coat, tiny; vec3 rel, side, face, dx, dy; float same;
vec3 P, N; float dist, foot, near, mid, spec = .04, grain = 0.;   // grain: how rough the matt part is; rough stone glows back towards the sun
 vec3 through = vec3(0.), glow = vec3(0.);

struct Block { vec3 rnd; float edge; vec3 rim, lean; float slim; };   // rim leads away from the nearest joint, lean is the block's own tilt
Block ashlar(float H, float L, float thin, float upright, float panel) {
  bool floorish = abs(face.z) > .75;
  float wob = fbm(P * 1.9).a - .5;
  vec3 U = floorish ? vec3(1., 0., 0.) : vec3(normalize(vec2(-face.y, face.x)), 0.), W = floorish ? vec3(0., 1., 0.) : vec3(0., 0., 1.);
  float u = dot(P, U) + wob * .012, v = dot(P, W) + wob * .007;
  float pitch = H * (1. + thin), vr = v / pitch, row = floor(vr), y = (vr - row) * pitch;
  float slim = step(H, y); y -= slim * H; float h = mix(H, H * thin, slim); row = row * 2. + slim;
  float rr = white(ivec3(int(row), 7, 7)).x, len = L * (rr * .5 + .75), ur = u / len + rr * 7.31, col = floor(ur), x = (ur - col) * len;
  float s = upright * H * (1. - slim), up = s > 0. ? step(len - s, x) : 0.; x -= up * (len - s); float w = mix(len - s, s, up);
  Block b;
  b.rnd = panel > .5 ? white(ivec3(int(col) * 2 + int(up), int(row), int(round(dot(face, vec3(3.1, 5.3, 1.7)))))) : white(ivec3(int(piece * 255.), int(own.x * 991.), 3));
  float ex = min(x, w - x), ey = min(y, h - y); b.edge = min(ex, ey) + (1. - panel) * 9.;
  b.rim = ex < ey ? U * sign(w * .5 - x) : W * sign(h * .5 - y); b.lean = ((b.rnd.x - .5) / w * U + (b.rnd.y - .5) / h * W) * panel; b.slim = slim * panel;
  return b;
}
// How much of the pixel a joint of width J covers, so far walls do not shimmer.
float joint(float edge, float J) { float f = max(foot, J * .45); return clamp((J * .52 + f * .5 - edge) / f, 0., 1.) * min(1., J / foot); }

// Joints and tilted blocks bend the light by a slope worked out exactly, not measured between pixels.
vec3 tilt = vec3(0.);
void sink(Block k, float edge, float wide, float deep) { float t = clamp(edge / wide, 0., 1.); tilt += k.rim * (deep / wide * 6. * t * (1. - t)); }

struct Skin { vec3 colour; float rough, metal, height; };

Skin sandstone() {
  grain = .85;
  vec4 a = SET(1), b = SET(2), c = SET(3); vec3 tint = a.rgb; float J = b.z, panel = 1. - carved;
  Block k = ashlar(b.x, b.y, b.w, c.x, panel);
  float r1 = k.rnd.x, r2 = k.rnd.y, r3 = k.rnd.z, blockFade = clamp(1.6 - foot / b.x * 2., .15, 1.);
  float t = ((r1 + fract(r1 * 5.7 + r2)) * .5 - .5) * c.y * blockFade + k.slim * ease(r3, .3, .9) * .16 + .5;
  vec3 col = t < .24 ? mix(vec3(.2, .046, .025), vec3(.292, .071, .037), clamp(t / .24, 0., 1.)) : t < .5 ? mix(vec3(.292, .071, .037), vec3(.372, .099, .051), (t - .24) / .26)
    : t < .76 ? mix(vec3(.372, .099, .051), vec3(.424, .131, .072), (t - .5) / .26) : mix(vec3(.424, .131, .072), vec3(.49, .207, .124), min((t - .76) / .24, 1.));
  vec3 shift = k.rnd * 43.; float dip = P.z + P.x * (r2 - .5) * .7 + P.y * (r3 - .5) * .7;
  float beds = fbm(vec3(P.xy * .8, dip * 21.) + shift).r, bedded = c.z * ease(r2, .25, 1., .18, 1.);
  col = mix(col, vec3(.49, .22, .135), ease(beds, .55, .78) * bedded * .62);
  col = mix(col, vec3(.16, .04, .024), ease(beds, .44, .24) * bedded * .6);
  vec4 dots = cells((P + k.rnd * .7) * 46.); float size = ease(fbm(P * 7.).a, .35, .75, .02, .3);
  float spot = ease(dots.r, size, size * .55) * ease(r3, .55, .85) * c.w * mid;
  col = mix(col, vec3(.54, .31, .205), spot * .42);
  float cloud = fbm((P + shift) * 2.3).g, grain = fbm(mod(P, 16.) * 620.).b, mottle = fbm(P * 34.).b;
  float edge = k.edge - ease(mottle, .52, .78) * .01 * mid, gap = joint(edge, J);
  vec4 pore = cells((P + k.rnd * .31) * 58.); float pit = ease(pore.r, .3, .12) * ease(pore.g, .7, .82) * ease(cloud, .42, .62) * mid;
  float sgn = r3 > .5 ? 1. : -1., tooled = fbm(vec3((P.x + P.y + P.z * sgn) * 62., (P.x + P.y - P.z * sgn) * 5., r1 * 50.)).g, broad = fbm(P * vec3(.33, .33, .045)).r;
  float value = ease(cloud, .25, .75, .86, 1.13) * ease(broad, .3, .7, .84, 1.12);
  value *= ((grain - .5) * near * .6 + 1.) * ((mottle - .5) * mid * .62 + 1.) * ((tooled - .5) * mid * panel * .34 + 1.) * (1. - pit * .5);
  col *= value * tint;
  float ledge = ease(face.z, .35, .85) * ease(fbm(P * .9).g, .25, .7), drip = ease(fbm(P * vec3(5.5, 5.5, .22)).r, .52, .74) * ease(abs(face.z), .55, .25);
  col = mix(col, col * vec3(.55, .46, .44), ease(edge, .045, 0.) * .3 * blockFade);
  col = mix(col, mix(vec3(.085, .034, .022), vec3(.3, .185, .12), fbm(P * 3.).g), gap * .85);
  col = mix(col, vec3(.36, .19, .112), ledge * SET(4).x * .36);
  col = mix(col, col * vec3(.46, .44, .46), drip * .16 * ease(broad, .45, .7));
  sink(k, edge, max(J * 2.2, foot * 2.), mix(.005, .002, ease(abs(face.z), .5, .8)) * min(1., J * 3. / foot)); tilt += k.lean * .0075;   // worn flat underfoot
  float hgt = ((cloud - .5) * .006 + beds * bedded * .0011 - spot * .0004 + (tooled - .5) * .0046 * panel * mid + (grain - .5) * .00055 * near + (mottle - .5) * .0046 * mid - pit * .0028);
  Skin s = Skin(col, SET(4).y + (cloud - .5) * .16 - (1. - panel) * .13 + ledge * .1, 0., hgt); spec = .034;
  // Shell-lime coat of the public audience hall, from the plinth up.
  if (coat) s = Skin(vec3(.745, .69, .59) * ease(cloud, .2, .8, .93, 1.04), .34, 0., (cloud - .5) * .0035);
  return s;
}

Skin marble() {
  grain = .15;
  vec4 b = SET(2), c = SET(3); float J = b.z, panel = 1. - carved, clouding = c.x, patina = c.y;
  Block k = ashlar(b.x, b.y, 0., 0., panel); float r1 = k.rnd.x, r2 = k.rnd.y, r3 = k.rnd.z;
  vec3 q = P + k.rnd * 61., lean = vec3(q.x * .75 + q.z * .85, q.y * .75 - q.z * .5, q.z * .42 + q.x * .2) * mix(2.3, 1., panel);
  vec3 bend = (vec3(fbm(lean * .95 + 3.1).a, fbm(lean * .95 + 5.7).a, .5) - .5) * 2.2;
  float drift = fbm(lean * .95 + bend).r, cloud = ease(drift, .43, .72) * clouding * ease(r1, 0., 1., .45, 1.);
  vec3 col = mix(vec3(.765, .74, .7), vec3(.755, .702, .625), r3) * ((r2 - .5) * .15 + 1.);
  col *= (fbm(P * 19.).b - .5) * mid * .34 + 1.;
  col = mix(col, vec3(.45, .465, .475), cloud * .62);
  float bands = fbm(vec3(lean.xy * 5.2, lean.z * .9) + bend * .5).g;
  col = mix(col, vec3(.375, .385, .392), ease(bands, .47, .72) * ease(r2, .1, .9, .6, 1.) * clouding * .7);
  float warm = fbm(q * 1.25 + bend * .3).g;
  col = mix(col, vec3(.66, .56, .42), ease(warm, .48, .74) * patina * .46);
  float line = fbm(lean * 1.5 + bend).b, hair = ease(abs(line - .5), .026, 0.) * ease(drift, .46, .62) * ease(r3, .3, .8);
  col = mix(col, vec3(.33, .318, .3), hair * clouding * .52);
  float gap = joint(k.edge, J), ledge = ease(face.z, .35, .85) * ease(fbm(P * .9).g, .25, .7);
  col = mix(col, vec3(.5, .42, .32), ease(k.edge, .022, 0.) * .28 * min(1., .02 / foot));
  col = mix(col, vec3(.215, .165, .115), gap * .8);
  col = mix(col, vec3(.56, .455, .335), ledge * .16 * patina);
  float wave = fbm(P * 5.).a, scuff = fbm(P * 2.6).b;
  sink(k, k.edge, max(J * 1.5, foot * 1.5), .0009 * min(1., J * 2. / foot)); tilt += k.lean * .003;
  float hgt = (wave - .5) * .00085;
  through = vec3(.05, .042, .035);
  return Skin(col, c.z + ease(scuff, .35, .75) * .13 + cloud * .03 + gap * .3 + ledge * .06, 0., hgt);
}

Skin plaster() {
  grain = .4;
  vec3 own = P + white(ivec3(int(own.x * 991.), 5, 5)) * 31.;
  float cloud = fbm(own * .8).g, trowel = fbm(own * vec3(4.5, 4.5, 9.9)).r, patch_ = fbm(own * .22).b;
  vec3 col = vec3(.665, .59, .47) * ease(cloud, .25, .75, .84, 1.1) * SET(1).rgb;
  col = mix(col, vec3(.56, .455, .32), ease(patch_, .46, .66) * .42);
  col = mix(col, vec3(.76, .7, .59), ease(trowel, .52, .8) * .22);
  float up = ease(abs(face.z), .55, .25), drip = ease(fbm(P * vec3(5.5, 5.5, .22)).r, .52, .74) * up, ledge = ease(face.z, .35, .85) * ease(fbm(P * .9).g, .25, .7);
  col = mix(col, vec3(.36, .295, .22), drip * .22);
  col = mix(col, vec3(.47, .35, .235), ledge * .25);
  float hgt = (trowel - .5) * .004 + (cloud - .5) * .006, rough = .36 + ease(cloud, .3, .7) * .2;
  if (carved < .5) return Skin(col, rough, 0., hgt);
  vec3 leaf = white(ivec3(floor(P * 11.))); float thin = ease(fbm(P * 26.).b, .6, .78);
  return Skin(mix(vec3(1., .64, .23) * (leaf.x * .16 + .84), vec3(.3, .11, .045), thin * .55), leaf.y * .08 + trowel * .16 + thin * .2 + .26, .86 - thin * .6, hgt);
}

Skin turf() {
  grain = .6;
  float clump = fbm(P * 5.5).b, patch_ = fbm(P * .33).g, fine = fbm(mod(P, 16.) * vec3(125., 11., 40.)).r, fine2 = fbm(mod(P.yxz, 16.) * vec3(210., 18., 40.)).g;
  vec4 tuft = cells(P * 15.); float blade = max(ease(fine, .3, .72) * (tuft.g * .6 + .4), ease(fine2, .3, .72) * (tuft.b * .6 + .4) * .85);
  float k = tuft.g * .55 + clump * .55;
  vec3 col = k < .45 ? mix(vec3(.07, .135, .018), vec3(.125, .205, .03), clamp((k - .18) / .27, 0., 1.)) : k < .68 ? mix(vec3(.125, .205, .03), vec3(.205, .26, .048), (k - .45) / .23) : mix(vec3(.205, .26, .048), vec3(.37, .345, .11), min((k - .68) / .22, 1.));
  col *= mix(1., ease(blade, .02, .75, .24, 1.55), mid) * ease(clump, .3, .7, .72, 1.2);
  col = mix(col, vec3(.25, .205, .088) * (blade * 1.5 + .25), ease(patch_, .54, .74) * .62);
  col = mix(col, vec3(.098, .062, .034), ease(fbm(P * 1.35).b, .6, .7) * .7);
  spec = .02;
  return Skin(col, .8, 0., clump * .03 + blade * .016 * mid);
}

Skin earth() {
  grain = 1.;
  float silt = SET(1).x, broad = fbm(P * .045).r, mid1 = fbm(P * .62).g, fine = fbm(P * 21.).b, grit = fbm(mod(P, 16.) * 130.).b, clod = fbm(P * 6.5).b * .75 + fbm(mod(P, 16.) * 104.).b * .25;
  vec3 dry = mix(vec3(.405, .275, .162), vec3(.395, .315, .215), silt), damp = mix(vec3(.27, .18, .108), vec3(.262, .208, .14), silt);
  vec3 col = mix(damp, dry, ease(broad * .6 + mid1 * .4, .36, .66)) * ease(clod, .3, .7, .58, 1.34) * ease(fine, .22, .8, .74, 1.24) * ((grit - .5) * mid * 1.5 + 1.);
  float keep = 0.;
  for (int i = 0; i < 2; i++) { float size = i == 0 ? 11. : 27., rare = i == 0 ? .86 : .66; vec4 c = cells(P * size); float here = ease(c.r + (fine - .5) * .16, .27, .2) * ease(c.g, rare, rare + .05) * mid; col = mix(col, mix(vec3(.2, .13, .09), vec3(.55, .48, .4), c.b), here * .8); keep += here * .25 / size; }
  float scrub = ease(fbm(P * .17).b, .55, .72) * ease(fbm(P * 3.3).b, .47, .62);
  col = mix(col, vec3(.165, .158, .062) * (fine + .5), scrub * .6);
  spec = .015;
  return Skin(col, .94, 0., mid1 * .02 + clod * .034 + fine * .012 * mid + grit * .003 * near + keep + scrub * .02);
}

Skin leaf(vec3 base) {
  grain = .3;
  float age = fract(piece * 7.13 + own.x * 3.7);
  vec3 col = base * (age < .45 ? mix(vec3(.55, .66, .6), vec3(.95, 1., .85), age / .45) : age < .84 ? mix(vec3(.95, 1., .85), vec3(1.3, 1.18, .78), (age - .45) / .39) : mix(vec3(1.3, 1.18, .78), vec3(2.3, 1.35, .55), (age - .84) / .16));
  col *= mix(.78, 1.22, fract(own.x * 5.31)) * (fbm(P * 9.).a * .8 + .6);
  through = col * vec3(1.55, 1.75, .55) * .36;
  return Skin(col * .64, .42, 0., 0.);
}

/** How far a point lies from the nearest edge between slowly moving cells one unit wide. */
float rim(vec2 p) {
  ivec2 i = ivec2(floor(p)), at = i; vec2 f = fract(p), own = vec2(0.); float best = 9.;
  for (int k = 0; k < 9; k++) { ivec2 o = ivec2(k % 3, k / 3) - 1; vec2 d = vec2(o) + .5 + .42 * sin(time * .55 + 6.283 * white(ivec3(i + o, 5)).xy) - f; float l = dot(d, d); if (l < best) { best = l; own = d; at = o; } }
  best = 9.;
  for (int k = 0; k < 25; k++) { ivec2 o = at + ivec2(k % 5, k / 5) - 2; vec2 d = vec2(o) + .5 + .42 * sin(time * .55 + 6.283 * white(ivec3(i + o, 5)).xy) - f, g = d - own; float l = dot(g, g); if (l > 1e-5) best = min(best, dot(own + d, g) * .5 / sqrt(l)); }
  return best;
}

Skin water(vec3 V) {
  spec = .02;
  if (carved > .5) {                                              // jets and falls
    float strand = fbm(P * vec3(38., 38., 7.) + vec3(0., 0., time * 9.)).b;
    through = vec3(.5, .53, .54); return Skin(vec3(.6, .64, .66), .15, 0., strand * .01);
  }
  if (P.z < -7.) {                                                // river and moat: silty, the bed is hidden
    vec3 col = mix(vec3(.098, .118, .076), vec3(.178, .168, .108), ease(fbm(P * vec3(.012, .0034, .012)).r, .3, .7));
    float gust = ease(fbm(P * vec3(.021, .0095, .021)).g, .38, .68);
    float chop = fbm(vec3(P.xy * vec2(1.15, .63), time * .5)).g * .085 + fbm(vec3(P.xy * .22, time * .2)).a * .2;
    return Skin(col, .05 + gust * .08, 0., chop * mid * (gust * .8 + .2) * .8);
  }
  float fine = fbm(vec3(P.xy * 6.5, time * .8)).g, swell = fbm(vec3(P.xy * 1.6, time * .5)).a;
  vec3 bent = refract(-V, vec3((swell - .5) * .06, (fine - .5) * .05, 1.), .75); float path = .42 / max(abs(bent.z), .25); vec3 bed = P + bent * path;
  vec2 t = bed.xy / .62; float row = floor(t.y); t.x += mod(row, 2.) * .5; vec2 f = abs(fract(t) - .5) * .62; float line = ease(max(f.x, f.y), .296, .309);
  vec3 stone = mix(mix(vec3(.66, .625, .565), vec3(.55, .525, .475), white(ivec3(floor(t), 2)).x), vec3(.3, .265, .2), line);
  stone = mix(stone, vec3(.3, .27, .17), ease(fbm(bed * .55).r, .45, .75) * .38);
  // Sunlight the ripples gather: bright lines along the edges of drifting cells.
  vec2 warp = bed.xy + fbm(bed * 2.1).rg * .55; stone *= .84 + pow(ease(rim(warp * 2.7), .17, 0.), 1.8) * .62 + pow(ease(rim(warp * 4.3 + 9.), .12, 0.), 1.8) * .46;
  float lit = path + .57; vec3 clear = exp(-lit * vec3(.3, .062, .03));
  return Skin(mix(vec3(.085, .125, .082), stone * clear, exp(-lit * .12)), .03, 0., fine * .0016 + swell * .005);
}

Skin plainAt(vec2 uv, vec2 gx, vec2 gy, float layer, float vary, float relief) {
  vec4 c = textureGrad(plain, vec3(uv, layer), gx, gy); vec2 r = textureGrad(plainRelief, vec3(uv, layer), gx, gy).rg;
  return Skin(c.rgb * mix(1., .88 + own.x * .24, vary), c.a, r.g, (r.r - .5) * relief);
}
Skin swatch() {
  vec4 a = SET(1); vec3 n = abs(N); bool top = n.z > max(n.x, n.y), east = n.x > n.y;
  #define FLAT(v) ((top ? (v).xy : east ? (v).yz : (v).xz) * a.y)
  return plainAt(FLAT(P) + own.x * 7., FLAT(dx), FLAT(dy), a.x, a.z, a.w);
}
Skin wrapped() { vec4 a = SET(1); vec2 uv = st * a.yz; return plainAt(uv, dFdx(uv) * same, dFdy(uv) * same, a.x, SET(2).x, a.w); }
Skin picture() {
  vec4 a = SET(1); vec2 gx = dFdx(st), gy = dFdy(st); gx -= round(gx); gy -= round(gy); if (tiny) gx = gy = vec2(1.); vec4 c = textureGrad(pictures, vec3(st, a.x), gx * same, gy * same); float wear = fbm(P * 1.7).r;
  float gilt = smoothstep(.3, .1, distance(c.rgb, vec3(.604, .319, .04)));
  return Skin(mix(c.rgb, vec3(.35, .28, .19), ease(wear, .42, .75) * .1), c.a + (wear - .5) * .15, max(SET(2).x, gilt * .8), fbm(P * 9.).a * .0012);
}

// Tilts the surface by its own relief. Pixels on the edge between two things have no slope to measure, so they stay flat.
vec3 bump(vec3 n, float h) {
  if (abs(dot(n, side)) < .02) return n;                          // the upright rim of a pool, shaded as level water
  vec3 a = cross(dy, n), b = cross(n, dx); float det = dot(dx, a), m = .9 * foot, hx = clamp(dFdx(h), -m, m) * same, hy = clamp(dFdy(h), -m, m) * same;
  return normalize(abs(det) * (n - tilt) - sign(det) * (hx * a + hy * b));
}
/** What still water mirrors: follows the ray over the picture and takes the colour it had a frame ago. The last value says how sure that is. */
vec4 mirrored(vec3 R, float spin) {
  if (fresh > .5) return vec4(0.);
  float t = .25 + dist * .004, t0 = 0.; vec3 lo = rel;
  for (int i = 0; i < 34; i++) {
    float go = t * (1. + .12 * spin); vec3 q = rel + R * go; float z = -dot(q, turn[2]); if (z < .1) break;
    vec2 uv = (vec2(dot(q, turn[0]), dot(q, turn[1])) / (z * lens.xy) - lens.zw) * .5 + .5; if (any(lessThan(uv, vec2(0.))) || any(greaterThan(uv, vec2(1.)))) break;
    float d = textureLod(depthMap, uv, 0.).r, there = depths.x / (DEEP(d) * depths.y + depths.z);
    if (!(EMPTY(d)) && z > there) {
      float a = t0, b = go;                                         // somewhere in this step: close in on it
      for (int k = 0; k < 5; k++) { float m = (a + b) * .5; q = rel + R * m; z = -dot(q, turn[2]); uv = (vec2(dot(q, turn[0]), dot(q, turn[1])) / (z * lens.xy) - lens.zw) * .5 + .5; d = textureLod(depthMap, uv, 0.).r; there = depths.x / (DEEP(d) * depths.y + depths.z); if (!(EMPTY(d)) && z > there) b = m; else a = m; }
      if (abs(z - there) < .25 + go * .03) {
        vec4 o = before * vec4(rel + R * b + moved, 1.); vec2 p = o.xy / o.w * .5 + .5, e = min(p, 1. - p); if (o.w <= 0. || min(e.x, e.y) < 0.) break;
        return vec4(min(textureLod(was, p, 0.).rgb, 12.), smoothstep(0., .06, min(e.x, e.y)));
      }
    }
    t0 = go; t *= 1.22;
  }
  return vec4(0.);
}
vec3 skyward(vec3 d) {
  float c = dot(d, sunDir), low = smoothstep(.0, .22, d.z); vec3 s = skyAt(vec3(d.xy, max(d.z, .002)), 0.);
  s += sunColour * vec3(1., .8, .5) * 90. * smoothstep(.99994, .99997, c);
  return mix(air(s, d * 5200., cameraAt.z), s, low);
}

void main() {
  ivec2 at = ivec2(gl_FragCoord.xy); float d = texelFetch(depthMap, at, 0).r; vec2 ndc = vUv * 2. - 1.;
  vec3 ray = turn * vec3((ndc + lens.zw) * lens.xy, -1.);
  if (EMPTY(d)) { outColour = vec4(skyward(normalize(ray)), 1.); return; }
  float z = depths.x / (DEEP(d) * depths.y + depths.z); rel = ray * z; dist = length(rel); P = rel + cameraAt;
  uvec4 card = texelFetch(cards, at, 0); vec3 V = -rel / dist; N = unfold(card.x); side = unfold(card.w);
  mat = int(card.z & 255u); piece = float(card.z >> 8 & 255u) / 255.; own = vec2(float(card.z >> 16 & 255u) / 255., 0.); carved = float(card.z >> 24 & 1u); coat = (card.z >> 25 & 1u) == 1u; tiny = (card.z >> 26 & 1u) == 1u; st = unpackHalf2x16(card.y);
  vec3 rx = turn[0] * lens.x * 2. / screen.x, ry = turn[1] * lens.y * 2. / screen.y; float into = min(dot(side, ray), -.03 * length(ray));
  dx = z * (rx - ray * (dot(side, rx) / into)); dy = z * (ry - ray * (dot(side, ry) / into));
  same = distance(dFdx(rel), dx) + distance(dFdy(rel), dy) < length(dx) + length(dy) + dist * 1e-4 && fwidth(float(mat)) == 0. ? 1. : 0.;
  foot = max(length(dx), length(dy)); foot = mix(foot, dist * .0009, .35); near = 1. / (1. + dist * dist / 121.); mid = 1. / (1. + dist * dist / 4900.);
  uint kind = uint(SET(0).x); face = kind == 1u || kind == 2u ? unfold(card.y) : N; Skin s;
  if (kind == 1u) s = sandstone(); else if (kind == 2u) s = marble(); else if (kind == 3u) s = plaster(); else if (kind == 4u) { N = vec3(0., 0., 1.); s = water(V); }
  else if (kind == 5u) s = turf(); else if (kind == 6u) s = earth(); else if (kind == 7u) s = leaf(SET(1).rgb);
  else if (kind == 9u) { float u = floor(st.x + .5); vec3 c = vec3(mod(u, 32.), floor(u / 32.), st.y) / 31.; s = leaf(c * c); }
  else if (kind == 8u) s = picture(); else if (kind == 12u) s = wrapped(); else if (kind == 10u) { glow = SET(1).rgb; s = Skin(vec3(0.), 1., 0., 0.); }
  else if (kind == 11u) { float cloud = fbm(P * 2.3).g; s = Skin(vec3(.745, .69, .59) * ease(cloud, .2, .8, .93, 1.04), .34, 0., 0.); } else s = swatch();

  vec3 n = bump(N, s.height); if (dot(n, V) < .02) n = normalize(n + V * (.03 - dot(n, V)));
  float rough = clamp(s.rough, .05, 1.), spin = dither(gl_FragCoord.xy + 5.588238 * frame) * 2. * PI;
  float facing = dot(N, sunDir), lit = facing > -.02 || through.g > 0. ? sunlit(P, facing < 0. ? -N : N, spin) : 0.;
  float open = texture(closeness, vUv).r;
  vec3 off = abs(side.z) > .7 ? side : normalize(side + vec3(0., 0., .25)), soft = ambient(P, off, n) * open;
  vec3 albedo = s.colour * (1. - s.metal), F0 = mix(vec3(spec), s.colour, s.metal), light = albedo * soft, sun = sunColour * lit / PI;
  // Oren and Nayar's rough surface, in the form Blender uses.
  float nv = max(dot(n, V), .02), nl = max(dot(n, sunDir), 0.), back = dot(sunDir, V) - nl * nv, A = 1. / (1. + .2878 * grain), B = grain * A; if (back > 0.) back /= max(nl, nv) + 1e-4;
  soft *= A + B * .288 * pow(1. - min(nv, 1.), 1.33); light = albedo * soft;
  light += albedo * sun * nl * (A + B * back) * smoothstep(-.02, .06, facing);
  if (through.g > 0.) light += through * (sun * max(-dot(n, sunDir) * .8 + .2, 0.) + soft * .5);
  // Shine: the sun's glint, and whatever the surface mirrors.
  float a2 = rough * rough; a2 *= a2;
  if (lit > 0. && facing > 0.) {
    vec3 H = normalize(V + sunDir); float nh = max(dot(n, H), 0.), vh = max(dot(V, H), 0.);
    float D = a2 / (PI * pow(nh * nh * (a2 - 1.) + 1., 2.)), G = .5 / (nl * sqrt(nv * nv * (1. - a2) + a2) + nv * sqrt(nl * nl * (1. - a2) + a2) + 1e-4);
    light += min(D * G, 40.) * (F0 + (1. - F0) * pow(max(1. - vh, 0.), 5.)) * nl * sunColour * lit;
  }
  vec3 env = F0 + (max(vec3(1. - rough), F0) - F0) * pow(max(1. - nv, 0.), 5.) * (1. - rough * .6), mirror = soft;
  {   // rough stone too: at a low angle it picks up the sky ahead
    vec3 R = reflect(-V, n), sees = vec3(R.xy, abs(R.z) + .01); mirror = ambient(P, off, R);
    float seen = clamp(dot(mirror, vec3(.3, .6, .1)) / max(dot(skyAt(sees, 7.), vec3(.3, .6, .1)), 1e-3), 0., 1.); seen = smoothstep(.35, .95, seen) * step(-.15, R.z);
    mirror = mix(mirror, skyAt(normalize(sees), rough * 6.5), seen);
    if (kind == 4u && carved < .5) { vec4 w = mirrored(normalize(vec3(R.xy, abs(R.z) + .002)), spin / (2. * PI)); mirror = mix(mirror, w.rgb, w.a); }
  }
  light += mirror * env * mix(1., open, .7);
  outColour = vec4(air(light + glow, rel, cameraAt.z), 1.);
}`;

const KIND = { swatch: 0, 'Red sandstone': 1, 'Khas marble': 2, 'Shell-lime plaster': 3, Water: 4, 'Garden turf': 5, Earth: 6, Leaf: 7 };

/** Packs the materials' settings into a small texture the shader reads by material number. */
export function materialTable(materials, art) {
  const rows = materials.length + 1, kinds = new Uint8Array(256), table = new Float32Array(8 * 256 * 4);
  const set = (row, i, v) => table.set(v, (row * 8 + i) * 4);
  materials.forEach((m, i) => {
    const s = m.set || {}, a = art[m.name];
    kinds[i] = KIND[m.kind] ?? 0;
    if (m.kind === 'Red sandstone') {
      set(i, 1, [...s.Tint, 0]); set(i, 2, [s['Course height'], s['Block length'], s['Joint width'], s['Thin course']]);
      set(i, 3, [s.Upright, s['Block variation'], s.Bedding, s.Flecks]); set(i, 4, [s.Dust, s.Roughness, 0, 0]);
    } else if (m.kind === 'Khas marble') {
      set(i, 2, [s['Course height'], s['Block length'], s['Joint width'], 0]); set(i, 3, [s.Clouding, s.Patina, s.Roughness, 0]);
    } else if (m.kind === 'Shell-lime plaster') set(i, 1, [...(s.Tint || [1, 1, 1]), 0]);
    else if (m.kind === 'Earth') set(i, 1, [s.Silt || 0, 0, 0, 0]);
    else if (m.kind === 'Leaf') set(i, 1, [...s.Colour, 0]);
    else if (/Leaf and petal/.test(m.name)) kinds[i] = 9;
    else if (a?.glow) { kinds[i] = 10; set(i, 1, [...a.glow, 0]); }
    else if (a?.picture) { kinds[i] = 8; set(i, 1, [a.layer, ...a.scale, 0]); set(i, 2, [a.metal || 0, 0, 0, 0]); }
    else if (a?.uv) { kinds[i] = 12; set(i, 1, [a.layer, ...a.scale, a.relief || 0]); set(i, 2, [a.vary || 0, 0, 0, 0]); }
    else if (a) set(i, 1, [a.layer, a.scale, a.vary || 0, a.relief || 0]);
  });
  kinds[rows - 1] = 11;
  kinds.forEach((k, i) => set(i, 0, [k, 0, 0, 0]));
  const t = new THREE.DataTexture(table, 8, 256, THREE.RGBAFormat, THREE.FloatType);
  t.needsUpdate = true;
  return t;
}
