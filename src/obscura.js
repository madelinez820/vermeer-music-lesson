// The dark booth. A second camera sits in the lens hole and its picture lands, upside down, on the wall behind.
import * as THREE from "three";
import { EYE, BACK, THROW, W, H, F, U0, V0 } from "./space.js";
const X0 = .73, X1 = 2.235, Y0 = .02, Y1 = 2.05;
export class Obscura {
  constructor(painting) {
    this.first = true; this.overlay = false; this.o = 0; const n = .05, s = n / THROW;
    this.cam = new THREE.PerspectiveCamera(); this.cam.position.copy(EYE); this.cam.position.z -= .06; this.cam.updateMatrixWorld();
    const l = (EYE.x - X1) * s, r = (EYE.x - X0) * s, t = (EYE.y - Y0) * s, b = (EYE.y - Y1) * s; this.cam.projectionMatrix.makePerspective(l, r, t, b, n, 60); this.cam.projectionMatrixInverse.copy(this.cam.projectionMatrix).invert();
    this.rt = new THREE.WebGLRenderTarget(1280, 1728, { type: THREE.HalfFloatType, samples: 4 });
    const g = new THREE.PlaneGeometry(X1 - X0, Y1 - Y0); this.screen = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, uniforms: { t: { value: this.rt.texture }, p: { value: painting }, uIn: { value: 0 }, uOver: { value: 0 }, uGlow: { value: 0 }, uPic: { value: new THREE.Vector4(EYE.x - (W - U0) / F * THROW, EYE.y - V0 / F * THROW, W / F * THROW, H / F * THROW) } },
      vertexShader: "varying vec2 vUv; varying vec3 q; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); q=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }",
      fragmentShader: `varying vec2 vUv; varying vec3 q; uniform sampler2D t,p; uniform float uIn,uOver,uGlow; uniform vec4 uPic;
        void main(){ vec2 u=vec2(vUv.x,1.-vUv.y);   /* the lens swaps left and right, and you have turned round, which swaps them back */ vec2 a=(q.xy-vec2(${EYE.x.toFixed(4)},${EYE.y.toFixed(4)}))/${THROW.toFixed(4)}; float r=dot(a,a), blur=.0006+.0026*r; vec3 c=vec3(0.);
          for(int i=0;i<12;i++){ float k=float(i)*2.39996, d=sqrt((float(i)+.5)/12.)*blur; vec2 o=vec2(cos(k),sin(k)*.78)*d; c.r+=texture2D(t,u+o*1.12).r; c.g+=texture2D(t,u+o).g; c.b+=texture2D(t,u+o*.9).b; } c/=12.;
          vec2 e=(q.xy-uPic.xy)/uPic.zw; float in1=step(0.,e.x)*step(e.x,1.)*step(0.,e.y)*step(e.y,1.); vec3 pc=texture2D(p,vec2(1.-e.x,1.-e.y)).rgb*.72;
          c=mix(c,pc,in1*uOver); float fall=pow(1./(1.+r),2.); c*=fall*.075*uIn*(1.+.35*(in1*uOver));
          vec2 h=uPic.zw*.5, b=abs(q.xy-uPic.xy-h)-h; float edge=length(max(b,0.))+min(max(b.x,b.y),0.); c+=vec3(1.,.62,.26)*.022*uGlow*exp(-abs(edge)/.03);   /* where the painting will fit */
          gl_FragColor=vec4(c,1.); }` }));
    this.screen.position.set((X0 + X1) / 2, (Y0 + Y1) / 2, BACK - .012); this.screen.rotation.y = Math.PI;
    // seen from inside, the plane's own left is the room's right
    this.screen.material.uniforms.uIn.value = 1;
  }
  expose(renderer, scene, k, dt) { this.first = false; this.o += ((this.overlay ? 1 : 0) - this.o) * (1 - Math.exp(-dt * 3)); this.screen.material.uniforms.uOver.value = this.o; const v = this.screen.visible; this.screen.visible = false; renderer.setRenderTarget(this.rt); renderer.render(scene, this.cam); this.screen.visible = v; }
}
