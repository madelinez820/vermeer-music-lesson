// The last look at the picture: sun in the dusty air, the eye getting used to the dark, and colour.
import * as THREE from "three";
import { panes, SUN, EYE } from "./space.js";
import { LEAVES } from "./light.js";
const open = panes.filter(p => !(p.k === 2 && p.y0 < 1.5));
/** How much sun reaches a point in the air: follow the ray back to the wall and see if it left through a pane. */
export const beam = { uniforms: { uSunDir: { value: SUN }, uP: { value: open.map(p => new THREE.Vector4(p.y0, p.y1, p.z0, p.z1)) }, uX: { value: open.map(p => p.x) } },
  glsl: `uniform vec3 uSunDir; uniform vec4 uP[${open.length}]; uniform float uX[${open.length}];
    float beam(vec3 p){ float b=0.;
      for(int i=0;i<${open.length};i++){ vec3 q=p-uSunDir*((p.x-uX[i])/uSunDir.x); float s=.012+.018*max(p.x-uX[i],0.);
        b+=smoothstep(-s,s,q.y-uP[i].x)*smoothstep(-s,s,uP[i].y-q.y)*smoothstep(-s,s,q.z-uP[i].z)*smoothstep(-s,s,uP[i].w-q.z); }
      return b*step(-.2,p.x); }` };
export const finish = new THREE.ShaderMaterial({
  depthTest: false, depthWrite: false, toneMapped: false,
  uniforms: { tColor: { value: null }, tDepth: { value: null }, tGlow: { value: null }, uInv: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() }, uSun: { value: 0 }, uSky: { value: 1 }, uExp: { value: 1 }, uTime: { value: 0 }, uAir: { value: 1 }, uSteps: { value: 28 }, tPaint: { value: null }, uMix: { value: 1 }, uRect: { value: new THREE.Vector4(0, 0, 1, 1) }, ...beam.uniforms },
  vertexShader: "varying vec2 vUv; void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}",
  fragmentShader: /* glsl */`
    varying vec2 vUv; uniform sampler2D tColor,tDepth,tGlow; uniform mat4 uInv; uniform vec3 uCam; uniform sampler2D tPaint; uniform float uMix; uniform vec4 uRect; uniform float uSun,uSky,uExp,uTime,uAir,uSteps;
    ${beam.glsl}
    ${LEAVES}
    float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float r=0.;for(int k=0;k<8;k++){vec3 o=vec3(k&1,(k>>1)&1,(k>>2)&1);vec3 w=mix(1.-f,f,o);r+=w.x*w.y*w.z*hash(i.xy+o.xy+(i.z+o.z)*17.3);}return r;}
    vec3 film(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
    void main(){
      vec3 c=texture2D(tColor,vUv).rgb; float z=texture2D(tDepth,vUv).r; vec4 w=uInv*vec4(vec3(vUv,z)*2.-1.,1.); vec3 e0=w.xyz/w.w-uCam, ray=e0; float L=min(length(ray),9.); ray=normalize(ray);
      if(uAir>.0){
        float air=0., j=hash(gl_FragCoord.xy+fract(uTime*7.1)*91.); float N=uSteps;
        for(int i=0;i<28;i++){ if(float(i)>=N) break; vec3 p=uCam+ray*L*(float(i)+j)/N; if(p.z>${(EYE.z).toFixed(3)}&&p.x<2.26&&p.x>.7) continue; float lit=beam(p); if(lit>.001) air+=lit*leaves(p,uTime)*1.15*(.55+.9*n3(p*2.1+vec3(uTime*.05,-uTime*.03,uTime*.02))); }
        float ph=.35+.65*pow(max(dot(ray,-uSunDir),0.),3.);
        c+=vec3(1.,.83,.60)*air*L/N*uSun*ph*.105*uAir;
        c+=vec3(.62,.72,.85)*uSky*.0045*L*uAir;
      }
      c+=texture2D(tGlow,vUv).rgb*vec3(.150,.142,.132);
      c*=uExp; float l=dot(c,vec3(.2126,.7152,.0722));
      c=mix(vec3(l),c,1.14); c*=mix(vec3(.965,1.,1.035),vec3(1.045,1.,.935),smoothstep(.03,.75,l));   // cool shade, warm light
      c=film(c*.92); c=mix(c,c*c*(3.-2.*c),.22);
      c=pow(c,vec3(1./2.2)); vec2 v=vUv-.5; c*=1.-dot(v,v)*.34;
      c+=(hash(gl_FragCoord.xy+fract(uTime)*317.)-.5)*.013;
      if(uMix>0.){ // the picture opens from the nearest thing to the farthest
        vec2 e=(vUv-uRect.xy)/uRect.zw; float in1=step(0.,e.x)*step(e.x,1.)*step(0.,e.y)*step(e.y,1.);
        float far=uAir>.0?clamp((length(e0)-1.)/6.,0.,1.):1., n=n3(vec3(vUv*vec2(9.,14.),1.))*.6+n3(vec3(vUv*vec2(40.,60.),3.))*.4, g=1.-uMix, k=smoothstep(0.,.16,g*1.5-far*.95-n*.32);
        vec3 pic=texture2D(tPaint,e).rgb; pic=pow(pic,vec3(1./2.2))*in1; c=mix(pic,c,uMix>=1.?0.:k); }
      gl_FragColor=vec4(c,1.);
    }` });
export const down = new THREE.ShaderMaterial({ depthTest: false, uniforms: { t: { value: null }, d: { value: new THREE.Vector2() }, uFirst: { value: 0 } }, vertexShader: finish.vertexShader,
  fragmentShader: `varying vec2 vUv; uniform sampler2D t; uniform vec2 d; uniform float uFirst; void main(){ vec3 c=vec3(0.); float w=0.; for(int i=-6;i<=6;i++){ float k=exp(-float(i*i)/14.); vec3 s=texture2D(t,vUv+d*float(i)).rgb; if(uFirst>.5) s=min(max(s-1.1,0.),6.); c+=s*k; w+=k; } gl_FragColor=vec4(c/w,1.); }` });
