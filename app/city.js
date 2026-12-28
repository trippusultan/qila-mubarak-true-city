import * as THREE from '../vendor/three.module.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';

const CELL = 64;                              // metres; far away, each square of the city is one merged piece
const SOFT = /Clover and grass/, FLOWER = /marigold|noonflower|sewti rose|hibiscus|basil/;       // tufts are only drawn close by, and of the flowers one in five from afar
/* How far, in metres, each level of detail is used when a metre at one metre's distance is 700 pixels tall. */
export const DETAIL = { near: 100, steps: [13, 44], small: .0016 };
const GROUP = 16;                             // metres; near you, things are hidden behind walls group by group

// Stream the GitHub Pages parts directly into the original meshopt buffer.
export async function fetchBytes(url, report = () => {}) {
  const total = 128378119, size = 16777216, bytes = new Uint8Array(total);
  let got = 0;
  await Promise.all(Array.from({ length: Math.ceil(total / size) }, async (_, i) => {
    const part = new URL('city-' + i + '.bin', url);
    const r = await fetch(part);
    if (!r.ok) throw Error(part + ': ' + r.status);
    const reader = r.body.getReader(), end = Math.min((i + 1) * size, total);
    let offset = i * size;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if (offset + value.length > end) throw Error(part + ': oversized download');
      bytes.set(value, offset);
      offset += value.length;
      got += value.length;
      report(got, total);
    }
    if (offset !== end) throw Error(part + ': incomplete download');
  }));
  return bytes;
}

/**
 * The whole city as one mesh drawn with one multi-draw call. three.js treats it as a BatchedMesh, but the list of
 * what to draw is made here: near squares copy by copy at a fitting level of detail, far squares as merged pieces.
 */
class City extends THREE.Mesh {
  constructor(geometry, table, rows) {
    super(geometry);
    this.isBatchedMesh = true;
    this.frustumCulled = this.matrixAutoUpdate = false;
    this._colorsTexture = null;
    this._matricesTexture = table;
    const side = Math.ceil(Math.sqrt(rows));
    this._indirectTexture = new THREE.DataTexture(new Uint32Array(side * side), side, side, THREE.RedIntegerFormat, THREE.UnsignedIntType);
    this._multiDrawStarts = new Int32Array(side * side);
    this._multiDrawCounts = new Int32Array(side * side);
    this._multiDrawCount = 0;
  }

  push(start, count, row) {
    const n = this._multiDrawCount++;
    this._multiDrawStarts[n] = start * 4;
    this._multiDrawCounts[n] = count;
    this._indirectTexture.image.data[n] = row;
  }

  /**
   * Lists what a camera at `eye` sees within the frustum. `floor` is the finest level to use, `far` true draws merged
   * squares only, `sharp` stretches the distances with the number of pixels, `hidden` leaves out what walls cover.
   */
  select(frustum, eye, { floor = 0, far = false, small = DETAIL.small, sharp = 1, hidden = null } = {}) {
    const { squares, always, spheres, which, shapes, ground, land } = this.city, planes = frustum.planes, [d1, d2] = DETAIL.steps.map(d => d * sharp), near = DETAIL.near * sharp;
    this._multiDrawCount = 0; small /= sharp;
    const seen = (x, y, z, r) => { for (const p of planes) if (p.normal.x * x + p.normal.y * y + p.normal.z * z + p.constant < -r) return false; return true; };
    const inside = c => { for (const { normal: n, constant: k } of planes) if (n.x * (n.x > 0 ? c.hi[0] : c.lo[0]) + n.y * (n.y > 0 ? c.hi[1] : c.lo[1]) + n.z * (n.z > 0 ? c.hi[2] : c.lo[2]) + k < 0) return false; return true; };
    const whole = c => { for (const { normal: n, constant: k } of planes) if (n.x * (n.x < 0 ? c.hi[0] : c.lo[0]) + n.y * (n.y < 0 ? c.hi[1] : c.lo[1]) + n.z * (n.z < 0 ? c.hi[2] : c.lo[2]) + k < 0) return false; return true; };
    const one = i => {
      const a = i * 4, x = spheres[a], y = spheres[a + 1], z = spheres[a + 2], r = spheres[a + 3];
      const d = Math.max(Math.hypot(x - eye.x, y - eye.y, z - eye.z) - r, 0);
      if (r < d * small || !seen(x, y, z, r)) return;
      const s = shapes[which[i]];
      if (s.soft && d > 42) return;
      const e = s.tree ? d * .7 : d;           // leaves show their size longest
      const l = s.lods[Math.max(floor, far || d > near ? 3 : e > d2 ? 2 : e > d1 ? 1 : 0, s.small ? d > d2 ? 3 : d > d1 ? 2 : d > 4 ? 1 : 0 : 0)];
      if (l[3]) this.push(l[2], l[3], i);
    };
    land.forEach((i, n) => { const a = i * 4; ground[n].visible = seen(spheres[a], spheres[a + 1], spheres[a + 2], spheres[a + 3]); });
    for (const i of always) one(i);
    const list = [];
    for (const q of squares) if (inside(q)) { q.d = Math.hypot(Math.max(q.lo[0] - eye.x, eye.x - q.hi[0], 0), Math.max(q.lo[1] - eye.y, eye.y - q.hi[1], 0)); list.push(q); }
    list.sort((a, b) => a.d - b.d);           // near first, so walls hide what is behind before it is looked at
    for (const q of list) {
      if (far || q.d > near) { if (q.count && !(hidden && q.count > 1500 && hidden.hides(q, whole))) this.push(q.start, q.count, q.row); continue; }
      for (const g of q.groups) if (inside(g) && !(hidden && g.weight > 1500 && hidden.hides(g, whole))) for (const i of g.copies) one(i);
    }
    this._indirectTexture.needsUpdate = true;
  }
}

const M = new THREE.Matrix4(), V = new THREE.Vector3(), half = THREE.DataUtils.toHalfFloat;

// The optional Rust kernel writes into the same buffers that meshopt decodes
// and Three renders. Never grow its memory after taking the typed-array views.
async function kernel(source) {
  if (source === false) return null;
  try {
    if (!source) {
      const response = await fetch(new URL('./merge.wasm', import.meta.url));
      if (!response.ok) throw Error('merge.wasm: ' + response.status);
      source = await response.arrayBuffer();
    }
    const { instance } = await WebAssembly.instantiate(source, { env: {
      hypot3: Math.hypot,
      stone_uv: (x, y, z) => half(Math.atan2(Math.round(y * 64), Math.round(x * 64))) | (half(z) << 16)
    } });
    return instance.exports;
  } catch (error) {
    console.warn('Using JavaScript for distant geometry', error);
    return null;
  }
}

function buffers(all, total, mason, wasm) {
  if (wasm) {
    try {
      wasm.init(all, total);
      const memory = wasm.memory.buffer;
      const bits = new Uint32Array(memory, wasm.offset(4), 8);
      mason.forEach((yes, i) => { if (yes) bits[i >> 5] |= 1 << (i & 31); });
      return {
        at: new Uint16Array(memory, wasm.offset(0), all * 4),
        nor: new Int8Array(memory, wasm.offset(1), all * 4),
        st: new Uint16Array(memory, wasm.offset(2), all * 2),
        index: new Uint32Array(memory, wasm.offset(3), total),
        merge: wasm.merge
      };
    } catch (error) {
      console.warn('Using JavaScript geometry buffers', error);
    }
  }
  return { at: new Uint16Array(all * 4), nor: new Int8Array(all * 4),
           st: new Uint16Array(all * 2), index: new Uint32Array(total), merge: null };
}

const transforms = where => i => { const w = where, a = i * 14; return M.set(w[a], w[a + 1], w[a + 2], w[a + 3], w[a + 4], w[a + 5], w[a + 6], w[a + 7], w[a + 8], w[a + 9], w[a + 10], w[a + 11], 0, 0, 0, 1); };

export async function prepareCity(url, report, source) {
  const moduleReady = kernel(source);
  const [bin, info] = await Promise.all([fetchBytes(url + 'city.bin', report), fetch(url + 'city.json').then(r => r.json()), MeshoptDecoder.ready]);
  const { files, shapes, points, corners, materials } = info;
  const view = (f, T) => new T(bin.slice(f[0], f[0] + f[1]).buffer);
  const where = view(files.where, Float32Array), which = view(files.which, Uint32Array), count = which.length;
  const mason = materials.map(m => m.kind === 'Red sandstone' || m.kind === 'Khas marble');
  for (const s of shapes) { s.soft = SOFT.test(s.name); s.small = s.soft || FLOWER.test(s.name); s.tree = /Tree Crown/.test(s.name); }
  const lone = (s, i) => s.soft || s.small && i % 5;      // left out of the merged squares
  const matrixOf = transforms(where);

  // Where every copy stands, how big it is, and which square it belongs to.
  const spheres = new Float32Array(count * 4), reach = new Float32Array(count * 6), grid = new Map(), always = [], land = [];
  let farPoints = 0, farCorners = 0;
  for (let i = 0; i < count; i++) {
    const s = shapes[which[i]], r = Math.hypot(...s.size) / 2 * matrixOf(i).getMaxScaleOnAxis();
    V.set(s.box[0] + s.size[0] / 2, s.box[1] + s.size[1] / 2, s.box[2] + s.size[2] / 2).applyMatrix4(M);
    spheres.set([V.x, V.y, V.z, r], i * 4);
    for (let k = 0; k < 3; k++) {              // the box around it, straight to the axes
      const e = M.elements, half = (Math.abs(e[k]) * s.size[0] + Math.abs(e[4 + k]) * s.size[1] + Math.abs(e[8 + k]) * s.size[2]) / 2, c = spheres[i * 4 + k]; reach[i * 6 + k] = c - half; reach[i * 6 + 3 + k] = c + half;
    }
    if (s.big) { land.push(i); continue; }
    if (r > CELL * .7) { always.push(i); continue; }
    const key = `${Math.floor(V.x / CELL)},${Math.floor(V.y / CELL)}`;
    let q = grid.get(key);
    if (!q) grid.set(key, q = { copies: [], lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] });
    q.copies.push(i);
    for (let k = 0; k < 3; k++) { q.lo[k] = Math.min(q.lo[k], reach[i * 6 + k]); q.hi[k] = Math.max(q.hi[k], reach[i * 6 + 3 + k]); }
    if (r > .2 && !lone(s, i)) { farPoints += s.lods[3][1]; farCorners += s.lods[3][3]; }
  }

  // Unpack the shapes, then add one merged piece per square behind them.
  const allocationStart = performance.now();
  const all = points + farPoints;
  const { at, nor, st, index, merge } = buffers(all, corners + farCorners, mason, await moduleReady);
  const allocationMs = performance.now() - allocationStart;
  const unpack = (list, target, size, how) => { let a = 0; for (const f of list) { MeshoptDecoder[how](new Uint8Array(target.buffer, target.byteOffset + a, f[2] * size), f[2], size, bin.subarray(f[0], f[0] + f[1])); a += f[2] * size; } };
  unpack(files.at, at, 8, 'decodeVertexBuffer'); unpack(files.nor, nor, 4, 'decodeVertexBuffer'); unpack(files.uv, st, 4, 'decodeVertexBuffer'); unpack(files.index, index, 4, 'decodeIndexBuffer');
  await new Promise(r => setTimeout(r));
  const squares = [], rows = count + grid.size, side = Math.ceil(Math.sqrt(rows * 4) / 4) * 4, table = new Float32Array(side * side * 4), lime = materials.length;
  let p = points, c = corners, ids = 0;
  const fit = v => Math.min(Math.max(v, 0), 65535);       // far leaves are drawn larger and may poke out of the square's box
  const mergeStart = performance.now();
  for (const q of grid.values()) {
    const row = count + squares.length, size = Math.max(q.hi[0] - q.lo[0], q.hi[1] - q.lo[1], q.hi[2] - q.lo[2]), f = 65535 / size, start = c;
    for (const i of q.copies) {
      const s = shapes[which[i]];
      if (spheres[i * 4 + 3] <= .2 || lone(s, i)) continue;
      const [v0, vn, i0, n] = s.lods[3], e = matrixOf(i).elements, k = s.box[3] / 65535, turn = M.determinant() < 0 ? 1 : 0, own = Math.floor(where[i * 14 + 12] * 255), coat = where[i * 14 + 13];
      if (merge) {
        merge(v0, vn, i0, n, p, c, turn, own, coat, lime, s.box[0], s.box[1], s.box[2], k,
              q.lo[0], q.lo[1], q.lo[2], f, e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]);
        p += vn; c += n;
        continue;
      }
      const q0 = e[0] ** 2 + e[1] ** 2 + e[2] ** 2, q1 = e[4] ** 2 + e[5] ** 2 + e[6] ** 2, q2 = e[8] ** 2 + e[9] ** 2 + e[10] ** 2, move = p - v0;
      for (let v = v0; v < v0 + vn; v++, p++) {
        const a = v * 4, o = p * 4, x = at[a] * k + s.box[0], y = at[a + 1] * k + s.box[1], z = at[a + 2] * k + s.box[2], up = e[2] * x + e[6] * y + e[10] * z + e[14], mat = at[a + 3] & 255;
        at[o] = fit((e[0] * x + e[4] * y + e[8] * z + e[12] - q.lo[0]) * f); at[o + 1] = fit((e[1] * x + e[5] * y + e[9] * z + e[13] - q.lo[1]) * f); at[o + 2] = fit((up - q.lo[2]) * f);
        at[o + 3] = (coat > 0 && up > coat ? lime : mat) | (((at[a + 3] >> 8) + own) & 255) << 8;
        const a0 = nor[a] / q0, a1 = nor[a + 1] / q1, a2 = nor[a + 2] / q2, nx = e[0] * a0 + e[4] * a1 + e[8] * a2, ny = e[1] * a0 + e[5] * a1 + e[9] * a2, nz = e[2] * a0 + e[6] * a1 + e[10] * a2, l = 1 / (Math.hypot(nx, ny, nz) || 1);
        nor[o] = nx * l * 127; nor[o + 1] = ny * l * 127; nor[o + 2] = nz * l * 127; nor[o + 3] = nor[a + 3];
        if (mason[mat]) { st[p * 2] = half(Math.atan2(Math.round(ny * l * 64), Math.round(nx * l * 64))); st[p * 2 + 1] = half(nz * l); } else { st[p * 2] = st[v * 2]; st[p * 2 + 1] = st[v * 2 + 1]; }
      }
      for (let t = i0; t < i0 + n; t += 3) { index[c++] = index[t] + move; index[c++] = index[t + 1 + turn] + move; index[c++] = index[t + 2 - turn] + move; }
    }
    table.set([size, 0, 0, .5, 0, size, 0, 0, 0, 0, size, 0, ...q.lo, 1], row * 16);
    // Small things go in groups; anything longer than a group stands alone, so it cannot stretch the box of its neighbours.
    const groups = new Map();
    for (const i of q.copies) {
      const b = reach.subarray(i * 6, i * 6 + 6), long = Math.max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) > GROUP, key = long ? i : `${Math.floor(spheres[i * 4] / GROUP)},${Math.floor(spheres[i * 4 + 1] / GROUP)},${Math.floor(spheres[i * 4 + 2] / 6)}`;
      let g = groups.get(key); if (!g) groups.set(key, g = { id: ids++, copies: [], weight: 0, lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] });
      g.copies.push(i); g.weight += shapes[which[i]].lods[1][3]; for (let k = 0; k < 3; k++) { g.lo[k] = Math.min(g.lo[k], b[k]); g.hi[k] = Math.max(g.hi[k], b[3 + k]); }
    }
    squares.push({ id: ids++, lo: q.lo, hi: q.hi, groups: [...groups.values()], copies: q.copies, row, start, count: c - start });
  }
  const mergeMs = performance.now() - mergeStart;
  for (let i = 0; i < count; i++) {
    const { box } = shapes[which[i]], e = matrixOf(i).elements, r = i * 16;
    for (let k = 0; k < 12; k++) table[r + k] = e[k] * box[3];
    for (let k = 0; k < 3; k++) table[r + 12 + k] = e[k] * box[0] + e[4 + k] * box[1] + e[8 + k] * box[2] + e[12 + k];
    table[r + 3] = where[i * 14 + 12]; table[r + 7] = where[i * 14 + 13]; table[r + 11] = 0; table[r + 15] = 1;
  }
  const L = files.land;
  const terrain = [view(L.at, Float32Array), view(L.nor, Int8Array), view(L.uv, Uint16Array), view(L.index, Uint32Array)];
  return { mergeEngine: merge ? 'wasm' : 'js', allocationMs, mergeMs, terrain, table, side, rows,
           at, nor, st, index, info, where, which, spheres, squares, always, land };
}

export async function loadCity(url, report, source) {
  return assemble(await prepareCity(url, report, source));
}

function assemble(data) {
  const { mergeEngine, allocationMs, mergeMs, terrain, table, side, rows,
          at, nor, st, index, info, where, which, spheres, squares, always, land } = data;
  const matrixOf = transforms(where), shapes = info.shapes;
  const matrices = new THREE.DataTexture(table, side, side, THREE.RGBAFormat, THREE.FloatType);
  matrices.needsUpdate = true;

  const geometry = (a, n, s, i, solid) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('at', new THREE.BufferAttribute(a, 4, !solid));
    g.setAttribute('nor', new THREE.BufferAttribute(n, 4, true));
    g.setAttribute('st', new THREE.BufferAttribute(typeof Float16Array === 'undefined' ? Float32Array.from(s, v => THREE.DataUtils.fromHalfFloat(v)) : new Float16Array(s.buffer, s.byteOffset, s.length), 2));
    g.setIndex(new THREE.BufferAttribute(i, 1));
    return g;
  };
  const mesh = new City(geometry(at, nor, st, index), matrices, rows);

  // The ground, river, city wall and other very large shapes: few, always drawn, at full precision.
  const g = geometry(...terrain, true), ground = [];
  for (const i of land) {
    const l = shapes[which[i]].lods[0], part = new THREE.Mesh();
    part.geometry.attributes = g.attributes; part.geometry.setIndex(g.index); part.geometry.setDrawRange(l[2], l[3]);
    part.matrixAutoUpdate = part.frustumCulled = false; part.matrixWorld.copy(matrixOf(i)); part.matrix.copy(M); part.matrixWorldAutoUpdate = false;
    ground.push(part);
  }
  mesh.city = { squares, always, spheres, which, shapes, ground, land };
  return { mergeEngine, allocationMs, mergeMs,
           mesh, ground, info, at, index, where, which, spheres, squares, always, matrixOf, land };
}

// Keep WebGL objects on the page. Only numbers and transferable buffers cross threads.
export async function loadInWorker(url, report, signal, started) {
  let worker;
  try {
    worker = new Worker(new URL('./city-worker.js', import.meta.url), { type: 'module' });
  } catch {
    started(); return loadCity(url, report);
  }
  try {
    const result = await new Promise((resolve, reject) => {
      signal.addEventListener('abort', () => reject(signal.reason), { once: true });
      worker.onerror = e => { started(); e.preventDefault(); resolve(null); };
      worker.onmessageerror = () => { started(); resolve(null); };
      worker.onmessage = ({ data }) => {
        if (data.started) { started(); return; }
        // A main-thread retry can use WASM memory directly if copying it failed.
        if (data.retry) resolve(null);
        else if (data.error) reject(new Error(data.error));
        else if (data.progress) report(...data.progress);
        else resolve(data);
      };
      worker.postMessage(url);
    });
    return result ? assemble(result) : loadCity(url, report);
  } finally {
    started();
    worker.terminate();
  }
}
