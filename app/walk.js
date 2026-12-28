import * as THREE from 'three';
import { ExtendedTriangle, MeshBVH } from 'three-mesh-bvh';

/* Walking. The body is an upright capsule that floats a step's height above the feet, so stairs, thresholds and
   kerbs pass under it while walls, railings and columns stop it. The feet stand on the highest floor below. After a
   fall that would hurt you are back on the edge you left, so nobody ends up at the bottom of the moat for good. */

const WIDE = .24, TALL = 1.74, STEP = .46, FOOT = .15, REACH = globalThis.WALK_REACH || 1.7, LEAP = 4.9, DROP = 1.55, DEEP = -10.6;   // LEAP gets you out of a street canal; the river lies at -9.6, so DEEP is waist high
export const EYE = 1.62;
const PASS = /Clover and grass|haze|steam|smoke/i;     // things you walk through whatever they are made of

export class Walker {
  constructor(city) {
    this.city = city; this.trees = new Map(); this.feet = new THREE.Vector3(); this.fall = 0; this.onFloor = true;
    this.solid = city.info.materials.map(m => !(m.kind === 'Water' || m.kind === 'Leaf' || /Leaf and petal|water|flame|glow/i.test(m.name)));
    this.soup = new Float32Array(9 * 4096); this.count = 0; this.around = null; this.shapeOf = city.info.shapes.map(s => !PASS.test(s.name));
  }

  /** The triangles of one shape, sorted for quick search. Made the first time you come near it. */
  tree(id, land) {
    let t = this.trees.get(id);
    if (t === undefined) {
      const { info, at, index } = this.city, s = info.shapes[id], g = new THREE.BufferGeometry();
      let corners, material;
      if (land) {
        const a = land.geometry.attributes.at.array, r = land.geometry.drawRange, from = land.geometry.index.array.subarray(r.start, r.start + r.count), xyz = new Float32Array(r.count * 3);
        from.forEach((v, i) => { for (let k = 0; k < 3; k++) xyz[i * 3 + k] = a[v * 4 + k]; });
        g.setAttribute('position', new THREE.BufferAttribute(xyz, 3)); corners = Uint32Array.from(from, (_, i) => i); material = i => a[from[i] * 4 + 3] * 65535 + .5 & 255;
      } else { const l = s.lods[1]; g.setAttribute('position', new THREE.BufferAttribute(at, 4, true)); corners = index.slice(l[2], l[2] + l[3]); material = v => at[v * 4 + 3] & 255; }
      let n = 0;
      for (let i = 0; i < corners.length; i += 3) if (this.solid[material(corners[i])] !== false) { corners[n++] = corners[i]; corners[n++] = corners[i + 1]; corners[n++] = corners[i + 2]; }
      if (n) { g.setIndex(new THREE.BufferAttribute(corners.slice(0, n), 1)); t = new MeshBVH(g, { maxLeafSize: 12 }); } else t = null;
      this.trees.set(id, t);
    }
    return t;
  }

  // gather() always builds missing trees on demand. Prepare distant trees
  // one at a time when the page is idle. Offline checks can build all at once.
  ready(idle = false) {
    const { which, land, ground, info } = this.city, pending = [];
    land.forEach((i, n) => { if (info.shapes[which[i]].lods[0][3] > 24000) pending.push([which[i], ground[n]]); });
    info.shapes.forEach((s, id) => { if (!s.big && s.lods[1][3] > 24000 && this.shapeOf[id]) pending.push([id]); });
    if (!idle) return pending.forEach(args => this.tree(...args));
    const schedule = () => {
      while (pending.length && this.trees.has(pending.at(-1)[0])) pending.pop();
      if (!pending.length) return;
      const next = () => { this.tree(...pending.pop()); schedule(); };
      if (globalThis.requestIdleCallback) requestIdleCallback(next, { timeout: 500 });
      else setTimeout(next, 50);
    };
    schedule();
  }

  /** Collects every solid triangle within arm's reach, in world coordinates. */
  gather(p) {
    const { spheres, squares, always, which, land, ground, matrixOf, info } = this.city;
    const box = new THREE.Box3(new THREE.Vector3(p.x - REACH, p.y - REACH, p.z - 3.2), new THREE.Vector3(p.x + REACH, p.y + REACH, p.z + 3.4)), local = new THREE.Box3(), M = new THREE.Matrix4(), back = new THREE.Matrix4(), v = new THREE.Vector3();
    this.count = 0; this.around = p.clone();
    const take = (i, part) => {
      const id = which[i], s = info.shapes[id];
      if (!this.shapeOf[id]) return;
      if (part) {
        const bounds = part.userData.walkBounds ??= new THREE.Box3(
          new THREE.Vector3(...s.box), new THREE.Vector3(...s.box).add(new THREE.Vector3(...s.size))
        ).expandByScalar(.01).applyMatrix4(part.matrixWorld);
        if (!bounds.intersectsBox(box)) return;
      }
      if (!part) { const a = i * 4, r = spheres[a + 3]; if (r < .16 || box.distanceToPoint(v.set(spheres[a], spheres[a + 1], spheres[a + 2])) > r) return; }
      const t = this.tree(id, part); if (!t) return;
      M.copy(matrixOf(i)); if (!part) { const k = s.box[3]; M.multiply(back.set(k, 0, 0, s.box[0], 0, k, 0, s.box[1], 0, 0, k, s.box[2], 0, 0, 0, 1)); }
      local.copy(box).applyMatrix4(back.copy(M).invert());
      t.shapecast({ intersectsBounds: b => local.intersectsBox(b), intersectsTriangle: tri => {
        let o = this.count * 9; if (o + 9 > this.soup.length) { const more = new Float32Array(this.soup.length * 2); more.set(this.soup); this.soup = more; }
        const w = this.soup; let lo = Infinity, hi = -Infinity, l1 = Infinity, h1 = -Infinity, l2 = Infinity, h2 = -Infinity;
        for (const c of [tri.a, tri.b, tri.c]) { v.copy(c).applyMatrix4(M); w[o++] = v.x; w[o++] = v.y; w[o++] = v.z; lo = Math.min(lo, v.x); hi = Math.max(hi, v.x); l1 = Math.min(l1, v.y); h1 = Math.max(h1, v.y); l2 = Math.min(l2, v.z); h2 = Math.max(h2, v.z); }
        if (hi >= box.min.x && lo <= box.max.x && h1 >= box.min.y && l1 <= box.max.y && h2 >= box.min.z && l2 <= box.max.z) this.count++;
      } });
    };
    const beside = c => c.lo[0] < box.max.x && c.hi[0] > box.min.x && c.lo[1] < box.max.y && c.hi[1] > box.min.y && c.lo[2] < box.max.z && c.hi[2] > box.min.z;
    for (const q of squares) if (beside(q)) for (const g of q.groups) if (beside(g)) for (const i of g.copies) take(i);
    for (const i of always) take(i);
    land.forEach((i, n) => take(i, ground[n]));
  }
  near(p) { const a = this.around; if (!a || Math.hypot(p.x - a.x, p.y - a.y) > REACH - .7 || Math.abs(p.z - a.z) > 1.2) this.gather(p); }

  /** Highest floor between two heights under a point, or -Infinity. */
  floor(x, y, low, high) {
    const w = this.soup; let best = -Infinity;
    for (let n = 0, o = 0; n < this.count; n++, o += 9) {
      const ax = w[o] - x, ay = w[o + 1] - y, bx = w[o + 3] - x, by = w[o + 4] - y, cx = w[o + 6] - x, cy = w[o + 7] - y;
      const a = bx * cy - by * cx, b = cx * ay - cy * ax, c = ax * by - ay * bx, all = a + b + c;
      if ((a < 0 || b < 0 || c < 0) && (a > 0 || b > 0 || c > 0) || Math.abs(all) < 1e-9) continue;
      const z = (a * w[o + 2] + b * w[o + 5] + c * w[o + 8]) / all;
      if (z > high || z < low || z < best) continue;
      const ux = bx - ax, uy = by - ay, uz = w[o + 5] - w[o + 2], vx = cx - ax, vy = cy - ay, vz = w[o + 8] - w[o + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz;
      if (Math.abs(all) > .55 * Math.hypot(nx, ny, all)) best = z;                      // not too steep to stand on
    }
    return best;
  }
  stand(p, low, high) { let z = this.floor(p.x, p.y, low, high); for (const [x, y] of [[FOOT, 0], [-FOOT, 0], [0, FOOT], [0, -FOOT]]) z = Math.max(z, this.floor(p.x + x, p.y + y, low, high)); return z; }

  /** Pushes the body sideways out of walls. Returns false where it cannot fit. */
  clear(p) {
    const w = this.soup, tri = Walker.tri, line = Walker.line, a = Walker.a, b = Walker.b;
    for (let turn = 0; turn < 5; turn++) {
      let deep = 0, px = 0, py = 0;
      const lo = p.z + STEP, hi = p.z + TALL;
      for (let n = 0, o = 0; n < this.count; n++, o += 9) {
        if (Math.min(w[o], w[o + 3], w[o + 6]) > p.x + WIDE || Math.max(w[o], w[o + 3], w[o + 6]) < p.x - WIDE || Math.min(w[o + 1], w[o + 4], w[o + 7]) > p.y + WIDE || Math.max(w[o + 1], w[o + 4], w[o + 7]) < p.y - WIDE || Math.min(w[o + 2], w[o + 5], w[o + 8]) > hi || Math.max(w[o + 2], w[o + 5], w[o + 8]) < lo) continue;
        tri.a.fromArray(w, o); tri.b.fromArray(w, o + 3); tri.c.fromArray(w, o + 6); tri.needsUpdate = true;
        line.start.set(p.x, p.y, lo + WIDE); line.end.set(p.x, p.y, hi - WIDE);
        const d = tri.closestPointToSegment(line, a, b); if (d >= WIDE - 1e-4) continue;
        let x = b.x - a.x, y = b.y - a.y; const flat = Math.hypot(x, y);
        if (flat < .03) { if (Math.abs(b.z - a.z) > .05) return false; tri.getNormal(a); x = a.x; y = a.y; if (Math.hypot(x, y) < .2) return false; }
        const l = Math.hypot(x, y), rise = b.z - a.z, out = Math.sqrt(Math.max(0, WIDE * WIDE - (flat < .03 ? 0 : rise * rise))) - (flat < .03 ? 0 : flat);
        if (out > deep) { deep = out; px = x / l; py = y / l; }
      }
      if (deep < 1e-3) return true;
      p.x += px * (deep + 1e-4); p.y += py * (deep + 1e-4);
    }
    return false;
  }

  /** Puts you down at a place, on the floor nearest below eye height. */
  place(x, y, z) { this.feet.set(x, y, z); this.fall = 0; this.gather(this.feet); const f = this.stand(this.feet, z - 2.5, z + .3); if (f > -Infinity) this.feet.z = f; const ok = this.clear(this.feet); this.onFloor = true; this.top = this.feet.z; this.safe = [this.feet.clone(), this.feet.clone()]; return ok && f > -Infinity; }

  /** Moves by a wish in metres; returns whether the feet are on a floor. Sets `fell` when a fall put you back. */
  move(dx, dy, dt, jump) {
    const p = this.feet, parts = Math.max(1, Math.ceil(Math.hypot(dx, dy) / .11)), was = new THREE.Vector3();
    for (let i = 0; i < parts; i++) {
      was.copy(p); this.near(p);
      const tries = [[dx, dy], [dx, 0], [0, dy]];
      for (const [x, y] of tries) {
        p.copy(was); p.x += x / parts; p.y += y / parts;
        if (this.onFloor) { const f = this.stand(p, p.z - STEP, p.z + STEP); if (f > -Infinity) p.z = f; }
        if (p.z > DEEP && this.clear(p)) break;
        p.copy(was);
      }
    }
    this.near(p);
    if (jump && this.onFloor) { this.fall = -LEAP; this.onFloor = false; }
    const f = this.stand(p, p.z - (this.onFloor ? STEP : 0) - Math.max(this.fall * dt, 0) - .02, p.z + STEP);
    let wedged = false;
    if (f > -Infinity && this.fall >= 0) { p.z = f; this.fall = 0; if (!this.onFloor) { this.onFloor = true; wedged = !this.clear(was.copy(p)); } } else {
      this.onFloor = false; this.fall = Math.min(this.fall + 9.8 * dt, 22);
      const z = p.z; p.z -= this.fall * dt; if (this.fall < 0 && !this.clear(was.copy(p))) { p.z = z; this.fall = 0; }
    }
    if (this.onFloor ? wedged || this.top - p.z > DROP || p.z < DEEP : p.z < -40) { p.copy(this.safe[0]); this.fall = 0; this.onFloor = this.fell = true; }
    if (this.onFloor) { this.top = p.z; if (p.distanceTo(this.safe[1]) > 1) { this.safe[0].copy(this.safe[1]); this.safe[1].copy(p); } }
    return this.onFloor;
  }
}
Walker.tri = new ExtendedTriangle(); Walker.line = new THREE.Line3(); Walker.a = new THREE.Vector3(); Walker.b = new THREE.Vector3();
