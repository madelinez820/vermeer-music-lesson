// The unfinished picture on the easel. Click it and it is wiped back to bare ground and painted again, layer by layer.
import * as THREE from "three";
export const AT = new THREE.Vector3(3.284, 1.14, 5.328), STAND = new THREE.Vector3(3.284 + .58 * 1.08, 0, 5.328 - .814 * 1.08);   // the picture, and where to stand to see it
export const work = { uWork: { value: -1 }, uFrom: { value: 0 }, uReal: { value: null } }, LENGTH = 19;
export const paint = { start() { work.uFrom.value = work.uWork.value >= LENGTH ? 1 : 0; work.uWork.value = 0; }, get busy() { return work.uWork.value >= 0 && work.uWork.value < LENGTH; }, frame(dt) { if (this.busy) work.uWork.value = Math.min(LENGTH, work.uWork.value + dt); } };
export const WORK_PARS = `uniform float uWork,uFrom; uniform sampler2D uReal;
  float wh(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  /* one layer going on: long strokes at an angle, working across the canvas, each laid at its own moment */
  float layer(vec2 u,float turn,vec2 size,float t){ if(t<=0.) return 0.; if(t>=1.) return 1.; float c=cos(turn), s=sin(turn), m=0.;
    for(int k=0;k<3;k++){ vec2 q=mat2(c,-s,s,c)*u/size+float(k)*vec2(.37,.33); q.y+=.35*sin(q.x*2.3+float(k)); float row=floor(q.y); q.x+=wh(vec2(row,float(k)))*7.; vec2 i=vec2(floor(q.x),row), f=vec2(fract(q.x),fract(q.y));
      float when=(u.x*.45+(1.-u.y)*.55)*.62+wh(i+float(k)*17.)*.26, go=clamp((t-when)/.12,0.,1.);
      m=max(m,smoothstep(0.,.10,go-f.x)*smoothstep(0.,.25,f.y+.12)*smoothstep(0.,.25,1.12-f.y)); }
    return max(m,smoothstep(.0,.10,t-.10-((u.x*.45+(1.-u.y)*.55)*.62+.27))); }`;
export const WORK = `if(uWork>=0.){ vec2 u=vec2(vMapUv.x,1.-vMapUv.y); vec3 real=texture2D(uReal,u).rgb, L=vec3(.3,.6,.1), was=mix(diffuseColor.rgb,real,uFrom);
  float weave=.94+.06*sin(u.x*1450.)*sin(u.y*1650.); vec3 ground=vec3(.33,.255,.165)*weave;
  vec2 d=vec2(.0032,.0028); float gx=sqrt(dot(textureLod(uReal,u+vec2(d.x,0.),2.5).rgb,L))-sqrt(dot(textureLod(uReal,u-vec2(d.x,0.),2.5).rgb,L)), gy=sqrt(dot(textureLod(uReal,u+vec2(0.,d.y),2.5).rgb,L))-sqrt(dot(textureLod(uReal,u-vec2(0.,d.y),2.5).rgb,L));
  float line=smoothstep(.045,.15,length(vec2(gx,gy))), tone=sqrt(dot(textureLod(uReal,u,3.).rgb,L));
  vec3 brown=mix(vec3(.030,.017,.009),vec3(.50,.385,.25),smoothstep(.08,.80,tone)), flat3=textureLod(uReal,u,4.6).rgb*1.08+.004;
  vec3 c=mix(was,ground,layer(u,.5,vec2(.42,.075),uWork/1.6)); c=mix(c,vec3(.045,.028,.016),line*.85*layer(u,-.9,vec2(.16,.05),(uWork-1.7)/3.4));
  c=mix(c,brown,layer(u,.35,vec2(.22,.040),(uWork-5.)/4.)); c=mix(c,flat3,layer(u,-.55,vec2(.17,.032),(uWork-9.)/4.2)); c=mix(c,real,layer(u,.9,vec2(.10,.018),(uWork-13.2)/5.6)); diffuseColor.rgb=c; }`;
