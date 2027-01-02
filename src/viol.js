// The bass viol on the floor. Where you touch it, from one side to the other, picks one of its six gut strings.
import * as THREE from "three";
import { EYE } from "./space.js";
const TAIL = [1.055, EYE.z - 3.44], ALONG = [.575, -.818], ACROSS = [.818, .575];   // how it lies on the tiles, seen from above
const at = (long, lat, y) => [TAIL[0] + ALONG[0] * long + ACROSS[0] * lat, y, TAIL[1] + ALONG[1] * long + ACROSS[1] * lat];
const PARTS = new Set(["viol", "string", "ebony", "keyblack", "pine", "fringe", "dark", "bone"]);
export const VIOL = new THREE.Vector3(...at(.45, 0, .14));
export class Viol {
  constructor(music) {
    this.music = music; this.amp = [0, 0, 0, 0, 0, 0]; const p = [], a = [], idx = [], N = 24;
    for (let s = 0; s < 6; s++) for (let i = 0; i <= N; i++) for (const side of [-1, 1]) { const t = i / N, x = -.040 + .016 * s; p.push(...at(.264 + .736 * t, x * (1 - .45 * t), .1955 - .0165 * t)); a.push(side, t, s); if (i < N && side < 0) { const k = (s * (N + 1) + i) * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("a", new THREE.Float32BufferAttribute(a, 3)); g.setIndex(idx);
    this.blur = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { amp: { value: this.amp } },
      vertexShader: `attribute vec3 a; uniform float amp[6]; varying float s, k; void main(){ k=amp[int(a.z+.5)]; s=a.x; vec3 q=position+vec3(${ACROSS[0]},0.,${ACROSS[1]})*a.x*k*.010*sin(3.14159*a.y); gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); }`,
      fragmentShader: "varying float s, k; void main(){ gl_FragColor=vec4(vec3(1.25,1.02,.70),min(1.,.30/sqrt(1.03-s*s))*smoothstep(0.,.12,k)); }" }));   // a swinging string looks brightest where it turns back
    this.blur.frustumCulled = false; this.blur.raycast = () => {};
  }
  /** Which string is under this point of the room, or -1. */
  find(h) {
    const { x, y, z } = h.point; if (y < .006 || y > .34 || !PARTS.has(h.object.material.name)) return -1;
    const dx = x - TAIL[0], dz = z - TAIL[1], long = dx * ALONG[0] + dz * ALONG[1], lat = dx * ACROSS[0] + dz * ACROSS[1]; if (long < -.12 || long > 1.26 || Math.abs(lat) > .26) return -1;
    return Math.min(5, Math.max(0, Math.floor((lat / (h.object.material.name === "string" ? .044 : .20) + 1) * 3)));
  }
  pluck(s) { this.amp[s] = 1; this.music.pluck(s); }
  frame(dt) { for (let s = 0; s < 6; s++) this.amp[s] *= Math.exp(-dt * (1.5 + s * .18)); }
}
