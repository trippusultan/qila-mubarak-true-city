import * as THREE from 'three';
import { Hidden } from './hidden.js';
import { FullScreen } from './screen.js';
import { CARD, DEPTH_VERTEX, LIGHT, SHADE, VERTEX } from './stone.js';

const MAPS = [ // how far each sun map reaches around you, its size in pixels, and the finest level of detail it draws
  { wide: 30, tall: 24, px: [2048, 1536], floor: 1, move: 5 },
  { wide: 150, tall: 60, px: [2048, 1024], floor: 2, move: 30 },
  { wide: 900, tall: 230, px: [4096, 1024], floor: 3, move: Infinity },
];

export class View {
  constructor(canvas) {
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, reversedDepthBuffer: true, powerPreference: 'high-performance' });
    r.autoClear = true; r.sortObjects = false; r.info.autoReset = false; r.setClearColor(0, 1); r.outputColorSpace = THREE.LinearSRGBColorSpace;
    if (!r.getContext().getExtension('WEBGL_multi_draw')) console.warn('No multi-draw here: expect a lower frame rate.');
    this.flipped = r.capabilities.reversedDepthBuffer;
    this.camera = new THREE.PerspectiveCamera(68, 1, this.flipped ? .06 : .12, 12000);   // ordinary depth is coarse far away, more so with a near start
    this.camera.up.set(0, 0, 1); this.camera._reversedDepth = this.flipped;
    this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false;
    this.frustum = new THREE.Frustum(); this.clip = new THREE.Matrix4();
    this.scale = 1; this.count = 0; this.fresh = true;
    const gl = this.gl = r.getContext(), kit = gl.getExtension('EXT_disjoint_timer_query_webgl2'); this.clock = kit && { kit, query: gl.createQuery(), asked: false };
  }

  build({ city, table, art, noise, cells, light }) {
    const { mesh, ground, info } = city, to = new THREE.Vector3(...info.sun.to).normalize(), k = info.sun.power;
    this.city = mesh; this.sun = to; this.hidden = new Hidden(this.renderer);
    this.maps = MAPS.map(m => {
      const target = new THREE.WebGLRenderTarget(...m.px, { depthTexture: new THREE.DepthTexture(...m.px, THREE.FloatType) });
      target.depthTexture.minFilter = target.depthTexture.magFilter = THREE.NearestFilter;
      const camera = new THREE.OrthographicCamera(-m.wide, m.wide, m.tall, -m.tall, 0, 1000); camera.up.set(0, 0, 1);
      return { ...m, target, camera, at: null };
    });
    const u = this.uniforms = {
      noiseTex: { value: noise }, cellTex: { value: cells }, table: { value: table },
      plain: { value: art.plain }, plainRelief: { value: art.plainRelief }, pictures: { value: art.pictures }, sky: { value: art.sky },
      sunDir: { value: to }, sunColour: { value: new THREE.Vector3(...info.sun.colour).multiplyScalar(k) }, time: { value: 0 },
      shade0: { value: this.maps[0].target.depthTexture }, shade1: { value: this.maps[1].target.depthTexture }, shade2: { value: this.maps[2].target.depthTexture },
      shadeM: { value: this.maps.map(() => new THREE.Matrix4()) }, shadeT: { value: this.maps.map(m => new THREE.Vector4(1 / m.px[0], 1 / m.px[1] * (m.wide / m.tall) / (m.px[0] / m.px[1]), 1000, m.wide * 2)) },
      closeness: { value: null }, screen: { value: new THREE.Vector2(1, 1) },
      gi0: { value: light[0].texture }, gi1: { value: light[1].texture },
      giLo: { value: light.map(l => l.lo) }, giCell: { value: light.map(l => l.cell) }, giDim: { value: light.map(l => l.dim) },
    };
    const defines = { 'SHADE_GAP(d, z)': this.flipped ? '((d) - (z))' : '((z) - (d))' }, deep = { 'DEEP(d)': this.flipped ? '(d)' : '(1. - (d))', 'EMPTY(d)': this.flipped ? '((d) <= 0.)' : '((d) >= 1.)' };
    const share = { glslVersion: THREE.GLSL3, uniforms: u, side: THREE.DoubleSide, extensions: { multiDraw: true } };
    const cards = () => new THREE.ShaderMaterial({ ...share, vertexShader: VERTEX, fragmentShader: CARD });
    const plain = () => new THREE.ShaderMaterial({ ...share, vertexShader: DEPTH_VERTEX, fragmentShader: 'layout(location = 0) out vec4 none; void main() { none = vec4(1.); }' });
    this.skins = { cards: [cards(), cards()], depth: [plain(), plain()] };
    this.parts = [mesh, ...ground];
    this.scene.add(...ground, mesh);             // walls and ground first: they hide much of the rest

    // What is at each pixel, then its stone and light, then this frame blended into the ones before it.
    const sharp = { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }, wide = { type: THREE.HalfFloatType, depthBuffer: false };
    this.cards = new THREE.WebGLRenderTarget(1, 1, { ...sharp, format: THREE.RGBAIntegerFormat, type: THREE.UnsignedIntType, internalFormat: 'RGBA32UI', depthTexture: new THREE.DepthTexture(1, 1, THREE.FloatType) });
    this.picture = new THREE.WebGLRenderTarget(1, 1, wide); this.kept = [0, 1].map(() => new THREE.WebGLRenderTarget(1, 1, wide));
    const see = this.see = { depthMap: { value: this.cards.depthTexture }, turn: { value: new THREE.Matrix3() }, lens: { value: new THREE.Vector4() }, depths: { value: new THREE.Vector3() }, px: { value: new THREE.Vector2() } };
    const past = { was: { value: null }, before: { value: new THREE.Matrix4() }, moved: { value: new THREE.Vector3() }, fresh: { value: 1 } };
    this.shadePass = new FullScreen(SHADE, Object.assign(u, see, past, { cards: { value: this.cards.texture }, cameraAt: { value: this.camera.position }, frame: { value: 0 } }), { ...defines, ...deep });
    this.blendPass = new FullScreen(`uniform sampler2D now, was; uniform highp sampler2D depthMap; uniform mat4 before; uniform mat3 turn; uniform vec4 lens; uniform vec3 depths, moved; uniform vec2 px; uniform float fresh;
      vec3 tame(vec3 c) { return c / (1. + max(c.r, max(c.g, c.b))); } vec3 loud(vec3 c) { return c / max(1. - max(c.r, max(c.g, c.b)), 2e-3); }
      vec3 split(vec3 c) { return vec3(dot(c, vec3(.25, .5, .25)), c.r - c.b, c.g - (c.r + c.b) * .5); } vec3 join(vec3 c) { float t = c.x - c.z * .5; float b = t - c.y * .5; return vec3(b + c.y, c.z + t, b); }
      vec3 past(vec2 uv) {   // a sharp look-up, so the picture does not go soft as you move
        vec2 p = uv / px, c = floor(p - .5) + .5, f = p - c, a = f * (-.5 + f * (1. - .5 * f)), b = 1. + f * f * (-2.5 + 1.5 * f), d = f * (.5 + f * (2. - 1.5 * f)), e = f * f * (-.5 + .5 * f), m = b + d;
        vec2 u0 = (c - 1.) * px, u1 = (c + d / m) * px, u2 = (c + 2.) * px; float k0 = m.x * a.y, k1 = a.x * m.y, k2 = m.x * m.y, k3 = e.x * m.y, k4 = m.x * e.y;
        return max((texture(was, vec2(u1.x, u0.y)).rgb * k0 + texture(was, vec2(u0.x, u1.y)).rgb * k1 + texture(was, u1).rgb * k2 + texture(was, vec2(u2.x, u1.y)).rgb * k3 + texture(was, vec2(u1.x, u2.y)).rgb * k4) / (k0 + k1 + k2 + k3 + k4), 0.); }
      void main() {
        vec3 c = split(tame(texture(now, vUv).rgb)), sum = c, sq = c * c; float best = DEEP(textureLod(depthMap, vUv, 0.).r); vec2 at = vUv;
        for (int i = 0; i < 9; i++) { if (i == 4) continue; vec2 q = vUv + vec2(i % 3 - 1, i / 3 - 1) * px; vec3 s = split(tame(textureLod(now, q, 0.).rgb)); sum += s; sq += s * s; float d = DEEP(textureLod(depthMap, q, 0.).r); if (d > best) { best = d; at = q; } }
        vec3 mean = sum / 9., wide = sqrt(max(sq / 9. - mean * mean, 0.)) * 1.25 + 1e-4;
        vec4 q = before * vec4(turn * vec3((at * 2. - 1.) * lens.xy, -1.) * depths.x / (best * depths.y + depths.z) + moved, 1.); vec2 old = q.xy / q.w * .5 + .5 - at + vUv;
        vec3 h = split(tame(past(old))), away = abs((h - mean) / wide); float over = max(away.x, max(away.y, away.z)); if (over > 1.) h = mean + (h - mean) / over;
        float k = fresh > .5 || q.w <= 0. || any(lessThan(old, vec2(0.))) || any(greaterThan(old, vec2(1.))) ? 1. : mix(.07, .16, clamp(length((old - vUv) / px) * .1, 0., 1.));
        outColour = vec4(loud(join(mix(h, c, k))), 1.); }`,
    { ...see, ...past, now: { value: this.picture.texture }, lens: { value: new THREE.Vector4() } }, deep);

    // Closeness: how boxed in each spot is, from a half-size picture of the distances.
    const small = { format: THREE.RedFormat, depthBuffer: false };
    this.close = [new THREE.WebGLRenderTarget(1, 1, small), new THREE.WebGLRenderTarget(1, 1, small)];
    const eye = { ...see, px: { value: new THREE.Vector2() }, frame: u.frame };
    const at = `uniform highp sampler2D depthMap; uniform vec4 lens; uniform vec3 depths; uniform vec2 px; uniform float frame;
      float far(vec2 uv) { return depths.x / (DEEP(textureLod(depthMap, uv, 0.).r) * depths.y + depths.z); }
      vec3 spot(vec2 uv) { float z = far(uv); return vec3((uv * 2. - 1.) * lens.xy * z, -z); }`;
    this.closePass = new FullScreen(`${at}
      void main() { vec3 p = spot(vUv); if (-p.z > 300.) { outColour = vec4(1.); return; }
        vec3 r = spot(vUv + vec2(px.x, 0.)) - p, l = p - spot(vUv - vec2(px.x, 0.)), t = spot(vUv + vec2(0., px.y)) - p, b = p - spot(vUv - vec2(0., px.y));
        vec3 n = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(t.z) < abs(b.z) ? t : b));
        ivec2 g = ivec2(gl_FragCoord.xy) & 3; float spin = (float((g.x * 5 + g.y * 11) & 15) / 16. + frame * .381966) * 6.2832, wide = clamp(.55 / (-p.z * lens.y), px.y * 6., .22), sum = 0.;
        for (int i = 0; i < 10; i++) { float a = (float(i) + .5) / 10., an = float(i) * 2.39996 + spin; vec3 v = spot(vUv + vec2(cos(an) * px.x / px.y, sin(an)) * wide * a) - p; float d = length(v), reach = wide * -p.z * lens.y * 2.;
          sum += max(dot(v / max(d, 1e-4), n) - .06, 0.) * smoothstep(reach * 1.3, reach * .1, d); }
        outColour = vec4(pow(clamp(1. - sum / 10. * 2.6, 0., 1.), 1.25)); }`, eye, deep);
    this.smoothPass = new FullScreen(`${at} uniform sampler2D raw;
      void main() { float z = far(vUv), sum = 0., w = 0.; for (int x = -2; x < 2; x++) for (int y = -2; y < 2; y++) { vec2 o = vUv + (vec2(x, y) + .5) * px; float k = max(0., 1. - abs(far(o) - z) / (z * .03 + .02)) + 1e-4; sum += texture(raw, o).r * k; w += k; } outColour = vec4(sum / w); }`, { ...eye, raw: { value: this.close[0].texture } }, deep);
    u.closeness.value = this.close[1].texture;

    this.glare = [0, 1].map(() => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false }));
    const wipe = { map: { value: null }, step_: { value: new THREE.Vector2() }, first: { value: 0 } };
    this.glarePass = new FullScreen(`uniform sampler2D map; uniform vec2 step_; uniform float first;
      void main() { vec3 s = vec3(0.); float w = 0.; for (int i = -10; i <= 10; i++) { float k = exp(-float(i * i) / 40.); vec3 c = texture(map, vUv + step_ * float(i)).rgb; if (first > .5) { c = min(c, 30.); c *= smoothstep(1.4, 5., max(c.r, max(c.g, c.b))); } s += c * k; w += k; } outColour = vec4(s / w, 1.); }`, wipe);
    this.finish = new FullScreen(`uniform sampler2D map, glare; uniform sampler3D response; uniform float exposure, fade; uniform vec2 px; flat in float vEye;
      vec3 at(vec2 o) { vec3 c = texture(map, vUv + o * px).rgb; return c / (1. + max(c.r, max(c.g, c.b))); }
      void main() { vec3 m = at(vec2(0.)), s = max(m + (m * 4. - at(vec2(1., 0.)) - at(vec2(-1., 0.)) - at(vec2(0., 1.)) - at(vec2(0., -1.))) * .11, 0.), c = s / max(1. - max(s.r, max(s.g, s.b)), 2e-3);
        c = (c + texture(glare, vUv).rgb * .22) * exposure * vEye;
        vec2 q = vUv - .5; c *= 1. - dot(q, q) * .42; c = (log2(max(c, 0.) + exp2(-11.)) + 11.) / 17.;
        vec3 o = texture(response, clamp(c, 0., 1.) * 32. / 33. + .5 / 33.).rgb;
        float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5; outColour = vec4(o * fade + n / 255., 1.); }`,
    { map: { value: null }, px: see.px, glare: { value: this.glare[1].texture }, response: { value: art.response }, exposure: { value: 1 }, fade: { value: 1 }, cameraAt: u.cameraAt, ...Object.fromEntries(Object.entries(u).filter(([k]) => /^(gi|shade|sky|sun|time)/.test(k))) }, defines);
    // Eyes open up a little under a roof: the baked light says how dark it is around you, lamps overhead left out.
    this.finish.material.vertexShader = `precision highp sampler3D; uniform vec3 cameraAt; out vec2 vUv; flat out float vEye; ${LIGHT}
      void main() { vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); vec3 s = vec3(0.); for (int i = 0; i < 4; i++) { vec3 n = vec3(0.); n[i >> 1] = (i & 1) == 0 ? 1. : -1.; s += ambient(cameraAt, vec3(0.), n); }
        vEye = clamp(sqrt(.42 / max(dot(s / 4., vec3(.25, .6, .15)), 1e-3)), .85, 2.); }`;
  }

  dress(how) { this.parts.forEach((p, i) => { p.material = this.skins[how][i ? 1 : 0]; }); }

  size(width, height) {
    const w = Math.max(2, Math.round(width * this.scale)), h = Math.max(2, Math.round(height * this.scale)), w2 = w >> 1, h2 = h >> 1;
    this.renderer.setPixelRatio(1); this.renderer.setSize(w, h, false);
    [this.cards, this.picture, ...this.kept].forEach(t => t.setSize(w, h)); this.close.forEach(t => t.setSize(w2, h2)); this.glare.forEach(t => t.setSize(w >> 2, h >> 2));
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
    this.uniforms.screen.value.set(w, h); this.see.px.value.set(1 / w, 1 / h); this.closePass.uniforms.px.value.set(1 / w2, 1 / h2); this.dims = [w, h]; this.fresh = true;
  }

  /** Redraws a sun map when you have walked far enough for it to matter. Nothing in the city moves, so it keeps. */
  shade(force) {
    const eye = this.camera.position, r = this.renderer;
    for (const [i, m] of this.maps.entries()) {
      if (m.at && !force && m.at.distanceTo(eye) < m.move) continue;
      m.at = eye.clone();
      const c = m.camera, centre = i === 2 ? new THREE.Vector3(60, -20, 0) : eye.clone(), side = new THREE.Vector3(0, 0, 1).cross(this.sun).normalize(), up = this.sun.clone().cross(side);
      if (i < 2) centre.addScaledVector(up, m.tall * .35);
      for (const [axis, px, wide] of [[side, m.px[0], m.wide], [up, m.px[1], m.tall]]) { const grain = wide * 2 / px, d = centre.dot(axis); centre.addScaledVector(axis, Math.round(d / grain) * grain - d); }
      const back = i === 2 ? 2600 : 420; c.far = i === 2 ? 5200 : 840; this.uniforms.shadeT.value[i].z = c.far;
      c.position.copy(centre).addScaledVector(this.sun, back); c.lookAt(centre); c._reversedDepth = this.flipped; c.updateProjectionMatrix(); c.updateMatrixWorld();
      this.clip.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.frustum.setFromProjectionMatrix(this.clip, c.coordinateSystem, c.reversedDepth);
      const s = this.flipped ? [.5, .5, 1, .5, .5, 0] : [.5, .5, .5, .5, .5, .5];
      this.uniforms.shadeM.value[i].set(s[0], 0, 0, s[3], 0, s[1], 0, s[4], 0, 0, s[2], s[5], 0, 0, 0, 1).multiply(this.clip);
      this.city.select(this.frustum, eye, { floor: m.floor, far: i === 2, small: i === 2 ? 0 : .0025 });
      this.dress('depth'); r.setRenderTarget(m.target); r.render(this.scene, c);
    }
  }

  /** Milliseconds the graphics card spent on a recent frame, once it is known. */
  cost() {
    const { gl, clock } = this; if (!clock?.asked) return 0;
    if (!gl.getQueryParameter(clock.query, gl.QUERY_RESULT_AVAILABLE)) return 0;
    clock.asked = false; return gl.getParameter(clock.kit.GPU_DISJOINT_EXT) ? 0 : gl.getQueryParameter(clock.query, gl.QUERY_RESULT) / 1e6;
  }

  draw(time) {
    const { clock, gl } = this, timed = clock && !clock.asked; if (timed) gl.beginQuery(clock.kit.TIME_ELAPSED_EXT, clock.query);
    this.paint(time); if (timed) { gl.endQuery(clock.kit.TIME_ELAPSED_EXT); clock.asked = true; }
  }

  paint(time) {
    const r = this.renderer, c = this.camera, [w, h] = this.dims, u = this.uniforms, b = this.blendPass.uniforms, P = c.projectionMatrix.elements; r.info.reset();
    c.updateProjectionMatrix(); c.updateMatrixWorld(); u.time.value = time; this.shade();
    const n = this.count = (this.count + 1) % 64, [px, py] = [2, 3].map(k => { let f = 1, v = 0; for (let i = n % 16 + 1; i; i = Math.floor(i / k)) { f /= k; v += f * (i % k); } return v - .5; });
    // Where everything was a frame ago, for blending; then this frame's small shift, which smooths the edges.
    const turn = new THREE.Matrix4().extractRotation(c.matrixWorld), now = new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, turn.clone().transpose());
    if (this.last && this.last.at.distanceTo(c.position) < 4) { b.before.value.copy(this.last.clip); b.moved.value.copy(c.position).sub(this.last.at); } else { this.fresh = true; this.hidden.forget(); }
    this.last = { clip: now, at: c.position.clone() }; b.lens.value.set(1 / P[0], 1 / P[5], 0, 0);
    this.clip.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); this.frustum.setFromProjectionMatrix(this.clip, c.coordinateSystem, c.reversedDepth); 
    this.hidden.begin(c); this.city.select(this.frustum, c.position, { sharp: Math.max(.6, P[5] * h / 1400), hidden: this.hidden });
    P[8] += px * 2 / w; P[9] += py * 2 / h; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    this.see.turn.value.setFromMatrix4(turn); this.see.lens.value.set(1 / P[0], 1 / P[5], P[8], P[9]); this.see.depths.value.set(c.near * c.far, c.far - c.near, c.near); u.frame.value = n;
    const pass = (target, what) => { r.setRenderTarget(target); what.draw(r); };
    const [was, out] = this.kept; b.was.value = was.texture; b.fresh.value = this.fresh ? 1 : 0; this.fresh = false;
    this.dress('cards'); r.setRenderTarget(this.cards); r.render(this.scene, c); r.autoClear = false; this.hidden.ask(c); r.autoClear = true;
    pass(this.close[0], this.closePass); pass(this.close[1], this.smoothPass); pass(this.picture, this.shadePass);
    pass(out, this.blendPass); this.kept.reverse();
    const g = this.glarePass.uniforms; g.map.value = out.texture; g.first.value = 1; g.step_.value.set(4 / w, 0); pass(this.glare[0], this.glarePass);
    g.map.value = this.glare[0].texture; g.first.value = 0; g.step_.value.set(0, 4 / h); pass(this.glare[1], this.glarePass);
    this.finish.uniforms.map.value = out.texture; pass(null, this.finish);
  }
}
