// Baked daylight, box-corrected reflections, and flat mirrors.
import * as THREE from "three";
import { WIDE, BACK, HIGH, EYE, SUN } from "./space.js";
import { work, WORK, WORK_PARS } from "./canvas.js";
import { BODY, BODY_PARS, BODY_NORMAL, FACE_PARS } from "./life.js";

export const light = { uSky: { value: 1 }, uSun: { value: 0 }, uDark: { value: 0 }, uTime: { value: 0 }, uFlat: { value: 1 },
  uGlow: { value: Array.from({ length: 5 }, () => new THREE.Vector4()) }, uGlowR: { value: Array.from({ length: 5 }, () => new THREE.Vector3(1, 1, 1)) } };   // warm light on what you can click: where and how strong, and how far it spreads
const probe = { uProbe: { value: new THREE.Vector3(2.0, 1.45, 2.6) } };

// A tree outside the windows: its leaves break up the sun wherever it lands, softer the further it has come.
export const LEAVES = `float lh(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
  float ln(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(lh(i),lh(i+vec2(1.,0.)),f.x),mix(lh(i+vec2(0.,1.)),lh(i+1.),f.x),f.y); }
  float leaves(vec3 p,float t){ vec3 s=vec3(${SUN.x.toFixed(4)},${SUN.y.toFixed(4)},${SUN.z.toFixed(4)}); vec2 w=(p-s*(p.x/s.x)).zy, gust=vec2(sin(t*.53)+.5*sin(t*1.31+1.),.6*sin(t*.71+2.))*(.5+.5*sin(t*.17));
    vec2 a=w*3.1+gust*.10, b=w*7.3+gust*.30+.10*vec2(sin(t*1.9+w.y*5.),cos(t*1.6+w.x*6.)); float n=ln(a+7.)*.58+ln(b)*.42, soft=.07+.035*clamp(p.x,0.,4.);
    return mix(1.,smoothstep(.44-soft,.44+soft,n),.74); }`;

// The figures' own skin is tinted to match the sharp face laid over it, and their clothes get a real linen weave.
const CLOTH = `float cloth=0., palm=0.; vec2 slope=vec2(0.); {
  // hands: even out the blotches left in the model's own picture of them
  palm=uWho<.5?smoothstep(.142,.160,vBody.z)*smoothstep(-.62,-.58,vBody.y)*(1.-smoothstep(-.44,-.40,vBody.y)):smoothstep(.235,.26,vBody.z)*step(vBody.x,-.2);
  { float fold=smoothstep(.02,.16,dot(diffuseColor.rgb,vec3(.3,.6,.1))); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.78,.455,.345)*mix(.55,1.,fold)*mix(vec3(1.),vec3(1.06,.86,.82),uWho<.5?smoothstep(.23,.28,vBody.z):0.),palm*.62); }
  vec3 c=diffuseColor.rgb; float gr=c.g/max(c.r,.001), skin=smoothstep(.22,.4,c.r)*smoothstep(.80,.70,gr)*smoothstep(.36,.46,gr);
  vec2 f=vBody.xy/uFaceB.z+.5, e=(f-uFaceC.xy)/uFaceC.zw; float k=(1.-smoothstep(.72,1.,length(e)))*smoothstep(.62,.88,vSide.z)*step(uFaceB.w,vBody.z);
  if(k>0.) diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(uFace,alive(f)).rgb,k);
  skin=max(skin,k*.9); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(dot(diffuseColor.rgb,vec3(.3,.6,.1))),diffuseColor.rgb,.80)*uSkin,skin);   // one tone for face, neck and hands, as dim as the room they stand in
  cloth=smoothstep(-.11,-.16,vBody.y)*(1.-skin); vec3 w=pow(abs(normalize(vSide)),vec3(4.)); w/=w.x+w.y+w.z; vec3 q=vBody/.40;
  vec3 t=texture2D(uWeave,q.xy).rgb*w.z+texture2D(uWeave,q.zy).rgb*w.x+texture2D(uWeave,q.xz).rgb*w.y;
  slope=(t.gb-.5)*2.; diffuseColor.rgb*=mix(1.,.50+1.0*t.r,cloth);
  // hair: fine strands running down the head, bent by the waves already in the colour
  float hue=(diffuseColor.r-diffuseColor.b)/max(diffuseColor.r,.004), hair=smoothstep(.30,.48,hue)*(1.-smoothstep(.11,.20,diffuseColor.r))*smoothstep(.004,.012,diffuseColor.r)*step(-.27,vBody.y)*step(length(vBody.xz),.24)*(1.-k);
  float turn=atan(vBody.x,vBody.z+.03)*26.+sin(vBody.y*38.+vBody.x*20.)*.9+dot(diffuseColor.rgb,vec3(9.)), st=fract(sin(floor(turn*5.))*917.3)*.5+fract(sin(floor(turn*11.+vBody.y*6.))*431.7)*.5;
  diffuseColor.rgb*=mix(1.,.55+.95*st,hair*.8*clamp(1.4-fwidth(turn)*3.,0.,1.));
  float rim=1.-abs(dot(normalize(vNormal),normalize(vViewPosition))); diffuseColor.rgb+=cloth*.045*rim*rim*rim*(.5+t.r);   // the nap of the wool catches light at the edges
}`;

/** Swap three's lighting for: two light maps mixed by the clouds, and reflections that line up with the walls. */
// old tin glaze: cream, not white; thin on the edges, fine cracks, a few pits from the kiln, and never quite flat
const GRAIN = `vec3 h3(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
  vec3 soft(vec3 p){ vec3 i=floor(p),f=p-i; f=f*f*(3.-2.*f); vec2 e=vec2(0.,1.);
    return mix(mix(mix(h3(i),h3(i+e.yxx),f.x),mix(h3(i+e.xyx),h3(i+e.yyx),f.x),f.y),mix(mix(h3(i+e.xxy),h3(i+e.yxy),f.x),mix(h3(i+e.xyy),h3(i+e.yyy),f.x),f.y),f.z); }`;
const GLAZE = `vec3 wave; { vec3 p=vRoom*105.+1.6*soft(vRoom*60.); float a=9.,b=9.; vec3 i=floor(p);
    for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){ vec3 c=i+vec3(x,y,z); float d=distance(p,c+h3(c)); if(d<a){b=a;a=d;}else if(d<b)b=d; }
    float w=fwidth(p.y)+fwidth(p.x)+.02, crack=(1.-smoothstep(.0,.035+w*.5,b-a))*clamp(.05/w,0.,1.);
    vec3 m=soft(vRoom*17.), n=soft(vRoom*48.); float pit=.7*smoothstep(.79,.90,soft(vRoom*420.).x)*smoothstep(.45,.7,n.y)*clamp(.2/w,0.,1.);
    diffuseColor.rgb*=mix(vec3(.80,.74,.62),vec3(.95,.93,.87),smoothstep(.25,.75,m.x*.65+n.x*.35)); diffuseColor.rgb*=1.-crack*vec3(.22,.28,.36)*(.35+m.y); diffuseColor.rgb*=1.-pit*vec3(.5,.6,.7);
    wave=(soft(vRoom*38.)-.5)*.11+(n-.5)*.05; }`;
export function daylit(m, sky, sun, { mirror, alive } = {}) {
  const glazed = m.name === "faience", easel = m.name === "unfinished";
  m.lightMap = sky; m.lightMapIntensity = 1; m.envMapIntensity = 1;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, light, probe, alive ?? {}, easel ? work : {}, { sunMap: { value: sun } }, mirror ? { flatMap: { value: mirror.texture }, flatMatrix: { value: mirror.matrix } } : {});
    s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>\nvarying vec3 vRoom;${mirror ? "varying vec4 vFlat; uniform mat4 flatMatrix;" : ""}${alive ? BODY_PARS : ""}`)
      .replace("#include <begin_vertex>", alive ? BODY : "#include <begin_vertex>").replace("#include <beginnormal_vertex>", alive ? BODY_NORMAL : "#include <beginnormal_vertex>").replace("#include <project_vertex>", `#include <project_vertex>\nvRoom=(modelMatrix*vec4(transformed,1.)).xyz;${mirror ? "vFlat=flatMatrix*vec4(vRoom,1.);" : ""}`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
      ${LEAVES} varying vec3 vRoom; uniform sampler2D sunMap; uniform float uSky,uSun,uDark,uTime; uniform vec3 uProbe; uniform vec4 uGlow[5]; uniform vec3 uGlowR[5];
      ${mirror ? "varying vec4 vFlat; uniform sampler2D flatMap; uniform float uFlat;" : ""}${alive ? "varying vec3 vBody; varying vec3 vSide; uniform float uWho; uniform sampler2D uFace,uWeave; uniform vec4 uFaceB,uFaceC; uniform vec3 uSkin;" + FACE_PARS : ""}${glazed ? GRAIN : ""}${easel ? WORK_PARS : ""}`)
      .replace("#include <map_fragment>", `#include <map_fragment>
        ${m.name === "plaster" ? "{ float g=dot(diffuseColor.rgb,vec3(.3,.6,.1)); vec3 lime=vec3(.66,.622,.548); diffuseColor.rgb=mix(lime*(.62+.38*g/.40),diffuseColor.rgb,.34); }   // old limewash: stains, but not dirt" : ""}${m.name === "blue" ? "diffuseColor.rgb=mix(vec3(dot(diffuseColor.rgb,vec3(.3,.6,.1))),diffuseColor.rgb,1.22)*vec3(.88,.95,1.08);" : ""}
        ${alive ? CLOTH : ""}${glazed ? GLAZE : ""}${easel ? WORK : ""}`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
${alive ? "normal=normalize(normal+cloth*.8*(slope.x*(viewMatrix*vec4(uFaceB.x,0.,-uFaceB.y,0.)).xyz+slope.y*(viewMatrix*vec4(0.,1.,0.,0.)).xyz));" : ""}${glazed ? "normal=normalize(normal+(viewMatrix*vec4(wave,0.)).xyz);" : ""}`)
      .replace("#include <opaque_fragment>", `for(int i=0;i<5;i++){ if(uGlow[i].w<.002) continue; vec3 q=(vRoom-uGlow[i].xyz)/uGlowR[i]; outgoingLight+=vec3(1.,.62,.26)*(diffuseColor.rgb*1.6+.10)*uGlow[i].w*exp(-2.*dot(q,q)); }
        #include <opaque_fragment>`)
      .replace("#include <envmap_physical_pars_fragment>", THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
        "reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );",
        `reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
         { vec3 lo=vec3(-.2,0.,0.), hi=vec3(${WIDE.toFixed(3)},${HIGH.toFixed(3)},${BACK.toFixed(3)});
           vec3 t=max((hi-vRoom)/reflectVec,(lo-vRoom)/reflectVec); float d=min(min(t.x,t.y),t.z);
           reflectVec=normalize(vRoom+reflectVec*max(d,0.)-uProbe); }`))
      .replace("#include <lights_fragment_maps>", THREE.ShaderChunk.lights_fragment_maps
        .replace("vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );", `vec2 lu=vec2(vLightMapUv.x,1.-vLightMapUv.y); vec3 sunny=texture2D(sunMap,lu).rgb;${alive ? " { vec2 px=2.6/vec2(textureSize(sunMap,0)); for(int i=0;i<8;i++){ float a=float(i)*.7854; sunny+=texture2D(sunMap,lu+px*vec2(cos(a),sin(a))*(i%2==0?1.:.55)).rgb; } sunny/=9.; }" : ""} float hot=dot(sunny,vec3(.333)); sunny*=mix(1.,1.30*leaves(vRoom,uTime),smoothstep(.04,.22,hot)); vec4 lightMapTexel=vec4(texture2D(lightMap,lu).rgb*uSky*vec3(.97,1.,1.05)+sunny*uSun*vec3(1.68,1.44,1.13),1.);`)
        .replace("vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;", `vec3 lightMapIrradiance = lightMapTexel.rgb * PI;
          { float q=max(max(lightMapIrradiance.r,lightMapIrradiance.g),lightMapIrradiance.b); lightMapIrradiance*=1./(1.+max(q-3.4,0.)*.10); }   // paper-white next to the glass, not burnt out
          float shut = step(${(EYE.z + .021).toFixed(3)},vRoom.z)*step(.70,vRoom.x)*step(vRoom.x,2.245)*step(vRoom.y,2.16);
          lightMapIrradiance += vec3(.055,.052,.048)*uSky;   // folds are never quite black
          lightMapIrradiance *= mix(1.,.012,shut*uDark);
          ${alive ? "lightMapIrradiance=mix(lightMapIrradiance,uWho<.5?vec3(1.15,1.14,1.13)*uSky+vec3(2.1,1.72,1.30)*uSun*(.55+.45*leaves(vRoom,uTime)):vec3(1.0,.98,.96)*uSky+vec3(.42,.36,.29)*uSun,palm*.86);   // hands move, so their light cannot be baked\n vec3 wn=normalize((vec4(normalize(vNormal),0.)*viewMatrix).xyz); float lit=dot(wn,vec3(-.86,.42,.28)); lightMapIrradiance*=mix(vec3(.46,.42,.40),vec3(1.24,1.22,1.20),smoothstep(-.75,.75,lit));   // the windows are on one side: let faces and folds turn away from them" : ""}`)
        .replace("irradiance += getIBLIrradiance( geometryNormal );", "") + `
        float seen = clamp(dot(lightMapIrradiance,vec3(.3333))*1.6,.0,1.); radiance *= mix(.06,1.,seen);
        ${mirror ? `if(uFlat>.5){ vec2 fu=vFlat.xy/vFlat.w; float lod=${mirror.blur.toFixed(2)};
          vec2 px=1./vec2(textureSize(flatMap,0)); vec4 c=vec4(0.); float w=0.;
          for(int i=-1;i<=1;i++)for(int j=-2;j<=2;j++){ float k=exp(-float(i*i)*.6-float(j*j)*.35); c+=k*textureLod(flatMap,fu+vec2(float(i)*1.6,float(j)*2.6)*px*exp2(lod)*.7,lod); w+=k; }
          c/=w; radiance=mix(vec3(1.5,1.62,1.75),c.rgb/max(c.a,.01),smoothstep(.0,.12,c.a))*2.1; }   // samples that fall past the foot of a wall do not count` : ""}`);
  };
  m.customProgramCacheKey = () => "daylit" + (mirror ? mirror.blur : "") + (alive ? "alive" : "")+(glazed ? "glazed" : "")+(/^(plaster|blue|unfinished)$/.test(m.name) ? m.name : "");
  return m;
}

/** Photograph the finished room once from inside and use it for every soft reflection. */
export function takeProbe(renderer, scene) {
  const rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType });
  const cam = new THREE.CubeCamera(.05, 30, rt); cam.position.copy(probe.uProbe.value); scene.add(cam); cam.update(renderer, scene); scene.remove(cam);
  const pm = new THREE.PMREMGenerator(renderer), env = pm.fromCubemap(rt.texture).texture; pm.dispose(); rt.dispose(); return env;
}

/** The view from the far side of a flat mirror. */
export class Flat {
  constructor(point, normal, size, blur = 0) {
    this.p = point; this.n = normal.normalize(); this.blur = blur; this.cam = new THREE.PerspectiveCamera(); this.matrix = new THREE.Matrix4();
    this.rt = new THREE.WebGLRenderTarget(size, size, { type: THREE.HalfFloatType, samples: blur ? 0 : 4, generateMipmaps: blur > 0, minFilter: blur > 0 ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter });
    this.texture = this.rt.texture;
  }
  resize(w, h) { this.rt.setSize(w, h); }
  render(renderer, scene, camera, hide) {
    const pos = camera.getWorldPosition(new THREE.Vector3()), v = this.p.clone().sub(pos);
    if (v.dot(this.n) > 0) return false;
    v.reflect(this.n).negate().add(this.p);
    const rot = new THREE.Matrix4().extractRotation(camera.matrixWorld);
    const look = new THREE.Vector3(0, 0, -1).applyMatrix4(rot).add(pos), tgt = this.p.clone().sub(look).reflect(this.n).negate().add(this.p), c = this.cam;
    c.position.copy(v); c.up.set(0, 1, 0).applyMatrix4(rot).reflect(this.n); c.lookAt(tgt); c.updateMatrixWorld();
    c.projectionMatrix.copy(camera.projectionMatrix); c.projectionMatrixInverse.copy(camera.projectionMatrixInverse);
    this.matrix.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    // cut away everything behind the glass
    const pl = new THREE.Plane().setFromNormalAndCoplanarPoint(this.n, this.p).applyMatrix4(c.matrixWorldInverse), q = new THREE.Vector4(), P = c.projectionMatrix.elements;
    const clip = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant);
    q.x = (Math.sign(clip.x) + P[8]) / P[0]; q.y = (Math.sign(clip.y) + P[9]) / P[5]; q.z = -1; q.w = (1 + P[10]) / P[14];
    clip.multiplyScalar(2 / clip.dot(q)); P[2] = clip.x; P[6] = clip.y; P[10] = clip.z + 1; P[14] = clip.w;
    const was = hide.map(o => o.visible), sky = scene.background, alpha = renderer.getClearAlpha(); hide.forEach(o => o.visible = false);
    if (this.blur) { scene.background = null; renderer.setClearColor(0, 0); }
    renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(scene, c); renderer.setRenderTarget(null);
    hide.forEach((o, i) => o.visible = was[i]); scene.background = sky; renderer.setClearColor(0, alpha); return true;
  }
}
