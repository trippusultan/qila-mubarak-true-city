import * as THREE from 'three';

/* Skips what stands behind walls. After each frame the graphics card is asked, for boxes around groups of things,
   whether any pixel of the box would have shown. The answers arrive a frame or two later. A box cut off by the edge of
   the picture is only tested in part, so its answer holds no longer than you keep looking the same way. */

const LATE = 12;                              // an answer older than this many frames no longer counts

export class Hidden {
  constructor(renderer) {
    this.gl = renderer.getContext(); this.renderer = renderer; this.frame = 0; this.asked = []; this.list = []; this.pool = []; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false;
    this.box = new THREE.BoxGeometry();
    this.skin = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, colorWrite: false, depthWrite: false,
      vertexShader: 'void main() { gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * ((modelMatrix * vec4(position, 1.)).xyz - cameraPosition), 1.); }',
      fragmentShader: 'layout(location = 0) out uvec4 none; void main() { none = uvec4(0u); }' });
  }

  /** Reads the answers that have come in. */
  begin(camera) {
    const { gl } = this; this.frame++; this.eye = camera.position; this.way = camera.getWorldDirection(new THREE.Vector3()); this.list.length = 0;
    this.asked = this.asked.filter(c => {
      if (!gl.getQueryParameter(c.query, gl.QUERY_RESULT_AVAILABLE)) return true;
      c.out = !gl.getQueryParameter(c.query, gl.QUERY_RESULT); c.known = c.sent; c.held = c.whole; c.toward = c.way; c.wait = false; return false;
    });
  }

  /** True when a group was behind something moments ago. Also queues the next question about it. */
  hides(c, whole) {
    const { eye, frame } = this, m = .6;
    if (eye.x > c.lo[0] - m && eye.y > c.lo[1] - m && eye.z > c.lo[2] - m && eye.x < c.hi[0] + m && eye.y < c.hi[1] + m && eye.z < c.hi[2] + m) { c.out = false; return false; }
    const out = c.out === true && frame - c.known < LATE && (c.held || c.toward.dot(this.way) > .99996);
    if (!c.wait && (c.out || !(frame - c.sent < 6 + (c.id & 3)))) { c.whole = whole(c); c.way = this.way; this.list.push(c); }
    return out;
  }

  /** After a jump none of the answers count, nor those still on their way. */
  forget() { this.frame += LATE; }

  ask(camera) {
    const { gl } = this;
    this.list.forEach((c, i) => {
      let m = this.pool[i];
      if (!m) { m = this.pool[i] = new THREE.Mesh(this.box, this.skin); m.frustumCulled = m.matrixAutoUpdate = m.matrixWorldAutoUpdate = false; this.scene.add(m); m.onBeforeRender = () => gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, m.about.query); m.onAfterRender = () => gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); }
      m.about = c; c.query ??= gl.createQuery(); c.sent = this.frame; c.wait = true; this.asked.push(c);
      const e = m.matrixWorld.elements; for (let k = 0; k < 3; k++) { e[k * 5] = c.hi[k] - c.lo[k] + .2; e[12 + k] = (c.hi[k] + c.lo[k]) / 2; }
    });
    this.pool.forEach((m, i) => { m.visible = i < this.list.length; });
    if (this.list.length) this.renderer.render(this.scene, camera);
  }
}
