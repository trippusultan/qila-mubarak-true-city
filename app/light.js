import * as THREE from 'three';
import { stack } from './light-worker.js';

/** The baked light: boxes of samples (palaces and bazaar, fort, town), six directions each, stacked upwards. The fine box for
    the shops shares the first one's texture and the town the fort's, as 16 textures is all a shader may use. A guest box lies on
    top of its host, its six sides `row` to a floor. */
const none = () => ({ lo: new THREE.Vector3(), cell: new THREE.Vector3(1, 1, 1), dim: new THREE.Vector3() });   // a box that covers nothing

/** Stacks one texture's boxes in a worker of its own. If that fails for any reason, the page does it itself. */
const away = (...task) => new Promise((done, lost) => {
  const w = new Worker(new URL('./light-worker.js', import.meta.url), { type: 'module' });
  w.onmessage = e => { w.terminate(); e.data ? done(e.data) : lost(); }; w.onerror = w.onmessageerror = e => { e.preventDefault(); w.terminate(); lost(); };
  w.postMessage(task);
}).catch(() => stack(...task));

export async function loadLight(url) {
  const boxes = await fetch(url + 'light.json').then(r => r.ok ? r.json() : null).catch(() => null);
  if (!boxes) {   // no bake: an even sky
    const e = THREE.DataUtils, flat = () => { const t = new THREE.Data3DTexture(new Uint16Array(24).map((_, i) => e.toHalfFloat([.34, .35, .38, 1][i % 4] * [.8, .8, .8, .8, 1, .45][i >> 2])), 1, 1, 6); t.type = THREE.HalfFloatType; t.needsUpdate = true; return t; };
    return [0, 1].map(() => ({ texture: flat(), lo: new THREE.Vector3(-1e4, -1e4, -1e3), cell: new THREE.Vector3(2e4, 2e4, 2e3), dim: new THREE.Vector3(1, 1, 1) })).concat([none(), none()]);
  }
  if (boxes.length < 4) boxes.push(null);
  return Promise.all(boxes.map(async (b, i) => {
    if (!b) return none();
    const place = { lo: new THREE.Vector3(...b.lo), cell: new THREE.Vector3(...b.cell), dim: new THREE.Vector3(...b.dim) };
    if (i > 1) return place;
    const { data, w, d, tall } = await away(url, b, boxes[[3, 2][i]], [3, 1][i]), t = new THREE.Data3DTexture(data, w, d, tall);
    t.format = THREE.RGBFormat; t.type = THREE.UnsignedInt5999Type; t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
    return { texture: t, ...place };
  }));
}
