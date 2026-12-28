import * as THREE from 'three';

const triangle = new THREE.BufferGeometry();
triangle.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
const flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

/** One shader over the whole picture. */
export class FullScreen {
  constructor(fragment, uniforms, defines = {}) {
    this.material = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, uniforms, defines, depthTest: false, depthWrite: false,
      vertexShader: 'out vec2 vUv; void main() { vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `precision highp sampler3D; in vec2 vUv; layout(location = 0) out vec4 outColour; ${fragment}`,
    });
    this.uniforms = uniforms;
    this.mesh = new THREE.Mesh(triangle, this.material);
    this.mesh.frustumCulled = false;
  }

  draw(renderer) { renderer.render(this.mesh, flat); }
}
