import * as THREE from 'three';
import { jobs } from './art-worker.js';
import { FullScreen } from './screen.js';

const PERLIN = /* glsl */`
uint h3(uvec3 p) { p = p * 1664525u + 1013904223u; p.x += p.y * p.z; p.y += p.z * p.x; p.z += p.x * p.y; p ^= p >> 16u; p.x += p.y * p.z; return p.x; }
float slope(ivec3 c, int cells, int seed, vec3 d) {
  uint h = h3(uvec3((c % cells + cells) % cells) + uint(seed) * 131u) >> 9u & 15u;
  float u = h < 8u ? d.x : d.y, v = h < 4u ? d.y : (h == 12u || h == 14u) ? d.x : d.z;
  return ((h & 1u) != 0u ? -u : u) + ((h & 2u) != 0u ? -v : v);
}
float perlin(vec3 p, int cells, int seed) {
  p *= float(cells); ivec3 i = ivec3(floor(p)); vec3 f = fract(p), w = f * f * f * (f * (f * 6. - 15.) + 10.); float r[8];
  for (int k = 0; k < 8; k++) { ivec3 o = ivec3(k & 1, k >> 1 & 1, k >> 2); r[k] = slope(i + o, cells, seed, f - vec3(o)); }
  return .982 * mix(mix(mix(r[0], r[1], w.x), mix(r[2], r[3], w.x), w.y), mix(mix(r[4], r[5], w.x), mix(r[6], r[7], w.x), w.y), w.z);
}
float layers(vec3 p, int seed, float rough) { float s = 0., a = 1., m = 0.; for (int o = 0; o < 4; o++) { s += a * perlin(p, 8 << o, seed + o); m += a; a *= rough; } return s / m * .5 + .5; }`;

/** Fills a small cube of noise on the graphics card, slice by slice. */
async function volume(renderer, size, type, body) {
  const target = new THREE.WebGL3DRenderTarget(size, size, size, { type, depthBuffer: false });
  const t = target.texture;
  t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  const pass = new FullScreen(`uniform float slice; ${PERLIN} void main() { vec3 p = vec3(vUv, slice); ${body} }`, { slice: { value: 0 } });
  await renderer.compileAsync(pass.mesh, new THREE.OrthographicCamera());
  for (let k = 0; k < size; k++) { pass.uniforms.slice.value = (k + .5) / size; renderer.setRenderTarget(target, k); pass.draw(renderer); }
  renderer.setRenderTarget(null);
  const gl = renderer.getContext(), raw = renderer.properties.get(t).__webglTexture;
  renderer.state.bindTexture(gl.TEXTURE_3D, raw); gl.generateMipmap(gl.TEXTURE_3D); renderer.state.unbindTexture();
  return t;
}
export const makeNoise = renderer => volume(renderer, 128, THREE.HalfFloatType, 'outColour = vec4(layers(p, 1, .6), layers(p, 21, .6), layers(p, 41, .7), perlin(p, 8, 61) * .5 + .5);');
export const makeCells = renderer => volume(renderer, 64, THREE.UnsignedByteType, `
  vec3 q = p * 16.; ivec3 i = ivec3(floor(q)); float best = 9.; vec2 own = vec2(0.);
  for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) {
    ivec3 c = i + ivec3(x, y, z); uvec3 w = uvec3((c % 16 + 16) % 16); vec3 r = vec3(h3(w) >> 8u, h3(w + 77u) >> 8u, h3(w + 191u) >> 8u) / 16777215.;
    float d = distance(q, vec3(c) + r); if (d < best) { best = d; own = vec2(h3(w + 311u) >> 8u, h3(w + 433u) >> 8u) / 16777215.; }
  } outColour = vec4(min(best, 1.), own, 1.);`);

/** Hands a job to a worker of its own. If that fails for any reason, the page does the job itself. */
const away = (...task) => new Promise((done, lost) => {
  const w = new Worker(new URL('./art-worker.js', import.meta.url), { type: 'module' });
  w.onmessage = e => { w.terminate(); e.data ? done(e.data) : lost(); }; w.onerror = w.onmessageerror = e => { e.preventDefault(); w.terminate(); lost(); };
  w.postMessage(task);
}).catch(() => jobs[task[0]](...task.slice(1)));

/** Square tiles as the layers of an array texture. */
function tiles(data, px, count) {
  const t = new THREE.DataArrayTexture(new Uint8Array(data.buffer), px, px, count);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8;
  return t;
}

export async function loadArt(url, art) {
  const rows = Object.values(art), small = rows.filter(r => r.layer !== undefined && !r.picture).length, large = rows.filter(r => r.picture).length;
  const halves = new Uint16Array(65536).map((_, i) => THREE.DataUtils.toHalfFloat(Math.min((i & 255) * 2 ** ((i >> 8) - 136), 65504)));
  const [[colour, relief], [painted], [heaven], film] = await Promise.all([away('plain', url, small), away('pictures', url, large), away('sky', url, halves), fetch(`${url}response.bin`).then(r => r.arrayBuffer())]);
  const plain = tiles(colour, 256, small), plainRelief = tiles(relief, 256, small), pictures = tiles(painted, 1024, large);
  plain.wrapS = plain.wrapT = plainRelief.wrapS = plainRelief.wrapT = THREE.MirroredRepeatWrapping;
  plain.colorSpace = pictures.colorSpace = THREE.SRGBColorSpace; plainRelief.format = THREE.RGFormat;
  const sky = new THREE.DataTexture(heaven, 2048, 1024, THREE.RGBAFormat, THREE.HalfFloatType);
  sky.wrapS = THREE.RepeatWrapping; sky.magFilter = THREE.LinearFilter; sky.minFilter = THREE.LinearMipmapLinearFilter; sky.generateMipmaps = true;
  const response = new THREE.Data3DTexture(new Uint8Array(film), 33, 33, 33);
  response.magFilter = response.minFilter = THREE.LinearFilter;
  for (const t of [plain, plainRelief, pictures, sky, response]) t.needsUpdate = true;
  return { plain, plainRelief, pictures, sky, response };
}
