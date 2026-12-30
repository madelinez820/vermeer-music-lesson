import * as THREE from "three";
import { beam } from "./final.js";
export function dust() {
  const n = 1500, p = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { p.set([Math.random() * 3.6, Math.random() * 2.7, .1 + Math.random() * 4.4], i * 3); s[i] = Math.random(); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("s", new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime: { value: 0 }, uSun: { value: 0 }, uPx: { value: 1000 }, ...beam.uniforms },
    vertexShader: `attribute float s; uniform float uTime,uPx,uSun; varying float a; ${beam.glsl}
      void main(){ vec3 q=position; float t=uTime*.05; q+=.16*vec3(sin(t*3.+s*40.),sin(t*2.3+s*91.),cos(t*2.7+s*63.)); q.y=mod(q.y-t*.12*(.4+s),2.7); a=beam(q)*uSun*(.35+.65*abs(sin(uTime*(.6+s)+s*50.)));
        vec4 v=viewMatrix*vec4(q,1.); gl_Position=projectionMatrix*v; gl_PointSize=clamp(uPx*.0016*(.5+s)/-v.z,1.,7.); if(a<.02) gl_Position=vec4(2.,2.,2.,1.); }`,
    fragmentShader: "varying float a; void main(){ float d=length(gl_PointCoord-.5); gl_FragColor=vec4(vec3(1.,.86,.62)*smoothstep(.5,.1,d)*a*.62,1.); }" });
  const o = new THREE.Points(g, m); o.frustumCulled = false; o.raycast = () => {}; return o;
}
