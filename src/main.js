import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { EXRLoader } from "three/addons/loaders/EXRLoader.js";
import { W, H, F, U0, V0, EYE, BACK, THROW, SUN, frameAt, inBooth } from "./space.js";
import { daylit, takeProbe, Flat, light } from "./light.js";
import { finish, down } from "./final.js";
import { Walker } from "./walk.js";
import { Music } from "./music.js";
import { Obscura } from "./obscura.js";
import { dust } from "./dust.js";
import { Viol, VIOL } from "./viol.js";
import { paint, work, AT, STAND } from "./canvas.js";
import { Life, bodyUniforms } from "./life.js";

const $ = q => document.querySelector(q), canvas = $("#view"), clamp = THREE.MathUtils.clamp, ease = t => t * t * (3 - 2 * t);
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
renderer.toneMapping = THREE.NoToneMapping; renderer.setPixelRatio(1); renderer.info.autoReset = false;
const scene = new THREE.Scene(); scene.background = new THREE.Color(1.5, 1.62, 1.75);
const camera = new THREE.PerspectiveCamera(60, 1, .05, 60), walker = new Walker(canvas, camera), music = new Music(new THREE.Vector3(1.2, .9, .35));
const main = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(8, 8, THREE.FloatType) });
const glow = [0, 1].map(() => new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType }));
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), flatCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false;
const pass = (m, to) => { quad.material = m; renderer.setRenderTarget(to); renderer.render(quad, flatCam); };
const glassOn = { value: 0 }; let quality = 1, slow = 16, frames = 0, drape, faced = false, vw = 1, vh = 1, enter = 0, entered = false, floor, glass, obscura, motes, sun = 0, exposure = 1, booth = 0, clock = 0, sinceIn = 0, life, viol, street, weather = null, aim = null;

const exr = f => new EXRLoader().loadAsync(f).then(t => { t.channel = 1; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; });
const pic = f => new THREE.TextureLoader().loadAsync(f).then(t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; });

// where each body bends, in room metres, and where its face photograph lands
const bodies = {}, V = (x, y, z) => ({ value: new THREE.Vector3(x, y, z) }), faces = {};
const PEOPLE = {
  woman: { at: [1.505, .9414], turn: Math.PI + .06, s: 1.64 / 1.90235, bot: -.95107, cx: -.00237, cz: .78958, S: .36145, oval: [.485, .53, .235, .31], skin: [.80, .80, .79], head: 1.52, chest: 1.2, base: [0, 0, -.036], eyes: [[355, 512, 44, 17], [557, 503, 50, 16]], lips: [394, 700, 545, 697] },
  man: { at: [2.44, .5114], turn: -Math.PI * .30, s: 1.76 / 1.89417, bot: -.94706, cx: -.01035, cz: .7861, S: .35989, oval: [.45, .51, .25, .36], skin: [.70, .71, .71], head: 1.62, chest: 1.28, base: [0, 0, 0], eyes: [[332, 403, 40, 15], [518, 396, 42, 16]], lips: [345, 612, 500, 610] },
};
function body(n) {
  const p = PEOPLE[n], px = ([x, y, w, h]) => ({ value: new THREE.Vector4(x / 1024, 1 - y / 1024, w / 1024, h / 1024) }), c = Math.cos(p.turn), k = Math.sin(p.turn), [x, z] = p.at;
  return bodies[n] = { uHead: V(x, p.head, z), uChest: V(x, p.chest, z), ...bodyUniforms(n === "man" ? 1 : 0, p.base), facing: p.turn, uEyeL: px(p.eyes[0]), uEyeR: px(p.eyes[1]), uLips: { value: new THREE.Vector4(p.lips[0] / 1024, 1 - p.lips[1] / 1024, p.lips[2] / 1024, 1 - p.lips[3] / 1024) }, uFace: { value: faces[n] },
    uFaceA: V(x + c * p.cx * p.s, (p.cz - p.bot) * p.s, z - k * p.cx * p.s), uFaceB: { value: new THREE.Vector4(c, k, p.S * p.s, 0) }, uFaceC: { value: new THREE.Vector4(...p.oval) }, uSkin: V(...p.skin), uWeave: { value: faces.weave } };
}

async function load() {
  const painting = await pic("room/painting.jpg"); finish.uniforms.tPaint.value = work.uReal.value = painting; finish.uniforms.uMix.value = 1; canvas.classList.add("ready"); $("#label").hidden = false;
  for (const n of ["woman", "man"]) faces[n] = await pic(`room/face_${n}.jpg`);
  faces.weave = await pic("room/weave.jpg"); faces.weave.colorSpace = THREE.NoColorSpace; faces.weave.wrapS = faces.weave.wrapT = THREE.RepeatWrapping;
  const parts = ["shell", "props", "studio", "people"], [gltf, view, , ...maps] = await Promise.all([new GLTFLoader().loadAsync("room/room.glb"), pic("room/street.jpg"), music.load(), ...parts.flatMap(p => [exr(`room/${p}_sky.exr`), exr(`room/${p}_sun.exr`)])]);
  const maps2 = Object.fromEntries(parts.map((p, i) => [p, maps.slice(i * 2, i * 2 + 2)])), room = gltf.scene; scene.add(room); room.updateMatrixWorld(true);
  floor = new Flat(new THREE.Vector3(0, .004, 0), new THREE.Vector3(0, 1, 0), 512, 1.4); floor.hide = [];
  const seen = new Map();
  room.traverse(o => {
    if (!o.isMesh) return;
    const root = (function up(q) { return q.parent === room ? q : up(q.parent); })(o), key = root.name.match(/^key_(\d+)/), part = key ? "props" : root.name; if (key) { music.keys[+key[1]] = root; root.userData.midi = +key[1]; }
    if (part === "mirror_glass") {
      const n = new THREE.Vector3().fromBufferAttribute(o.geometry.attributes.normal, 0).transformDirection(o.matrixWorld), p = new THREE.Vector3().fromBufferAttribute(o.geometry.attributes.position, 0).applyMatrix4(o.matrixWorld);
      glass = new Flat(p, n, 1024); glass.hide = [o];
      o.material = new THREE.ShaderMaterial({ uniforms: { t: { value: glass.texture }, m: { value: glass.matrix }, uOn: glassOn, uSky: light.uSky }, vertexShader: "varying vec4 v; uniform mat4 m; void main(){ vec4 w=modelMatrix*vec4(position,1.); v=m*w; gl_Position=projectionMatrix*viewMatrix*w; }",
        fragmentShader: "varying vec4 v; uniform sampler2D t; uniform float uOn,uSky; void main(){ gl_FragColor=vec4(uOn>.5?texture2D(t,v.xy/v.w).rgb*vec3(.80,.83,.78):vec3(.10)*uSky,1.); }" }); return;
    }
    const tile = /^(white|black)tile$/.test(o.material.name), id = part + o.material.name;
    if (!seen.has(id)) { const m = o.material.clone(); m.name = o.material.name; for (const t of [m.map, m.normalMap]) if (t) t.anisotropy = 8; if (m.normalMap && /plaster|carpet|blue|canvas/.test(m.name)) m.normalScale.setScalar(1.3); seen.set(id, daylit(m, maps2[part][0], maps2[part][1], { mirror: tile ? floor : null, alive: part === "people" ? body(m.name) : null })); }
    o.material = seen.get(id); if (tile || (part === "shell" && /^blackcloth$/.test(o.material.name))) floor.hide.push(o);   // stone and the joints between
  });
  const out = street = new THREE.Mesh(new THREE.PlaneGeometry(13, 16.1), new THREE.MeshBasicMaterial({ map: view, color: new THREE.Color(1.75, 1.75, 1.75), fog: false })); out.rotation.y = Math.PI / 2; out.position.set(-11, 2.1, 3); scene.add(out);
  // hairline gaps between floor and walls look out on brickwork, not on the sky (the window side stays open)
  const bricks = new THREE.Mesh(new THREE.BoxGeometry(5.6, 3.5, 6.8), [0, 1, 2, 3, 4, 5].map(i => new THREE.MeshBasicMaterial({ color: 0x0b0907, side: THREE.BackSide, visible: i !== 1 }))); bricks.position.set(2.62, 1.55, 3.2); bricks.raycast = () => {}; scene.add(bricks);
  const lid = new THREE.Mesh(new THREE.BoxGeometry(6.2, .1, 7.4), new THREE.MeshBasicMaterial({ color: 0x050403 })); lid.position.set(2.7, 3.24, 3.2); scene.add(lid);   // no daylight between the boards
  const lens = new THREE.Mesh(new THREE.CircleGeometry(.027, 40), new THREE.MeshBasicMaterial({ color: new THREE.Color(.9, .82, .68) })); lens.position.set(EYE.x, EYE.y, EYE.z + .046); scene.add(lens);   // the lit glass, seen from the dark side
  drape = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.3), new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { k: { value: 0 }, g: { value: 0 } }, vertexShader: "varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
    fragmentShader: "varying vec2 v; uniform float k,g; void main(){ float x=v.x*46.+sin(v.y*3.)*.5+sin(v.x*17.)*1.6, f=.5+.5*sin(x); gl_FragColor=vec4(vec3(1.,.93,.84)*(.0006+.0016*f*f*f)+vec3(1.,.62,.26)*.012*g*(.3+.7*f)*exp(-9.*dot(v-vec2(.5,.52),(v-vec2(.5,.52))*vec2(1.,3.))),smoothstep(0.,.35,k)); }" })); drape.position.set(2.232, 1.12, 5.95); drape.rotation.y = -Math.PI / 2; scene.add(drape);   // falls shut behind you
  music.measure(); light.uGlow.value[0].copy(music.middle()).w = 0; light.uGlowR.value[0].set(.62, .20, .26); light.uGlow.value[1].set(EYE.x, EYE.y, EYE.z - .02, 0); light.uGlowR.value[1].set(.34, .34, .2);
  [[VIOL, [.45, .16, .5]], [AT, [.42, .48, .42]], [new THREE.Vector3(-.12, 1.9, 3.08), [.3, .95, .75]]].forEach(([p, r], i) => { light.uGlow.value[i + 2].set(p.x, p.y, p.z, 0); light.uGlowR.value[i + 2].set(...r); });
  viol = new Viol(music); scene.add(viol.blur); life = new Life(bodies.woman, bodies.man, music); obscura = new Obscura(painting); scene.add(obscura.screen); motes = dust(); scene.add(motes);
  scene.environment = takeProbe(renderer, scene); scene.background.multiplyScalar(2.3); out.material.color.multiplyScalar(1.35);   // the day outside is far brighter than the room
  resize(); await warm(); $("#enter").textContent = "Step inside"; $("#enter").disabled = false; $("#enter").onclick = go; addEventListener("keydown", e => { if (e.code === "Enter" && !entered && e.target !== $("#sound")) go(); });
  if (import.meta.env.DEV) window.__v = { ray, drape, viol, paint, work, set weather(v) { weather = v; }, life, bodies, walker, music, light, finish, scene, camera, renderer, obscura, go, get quality() { return quality; }, get sun() { return sun; }, force: {}, set enter(v) { enter = v; } };
}
/** Draw every view once behind the painting, so nothing has to be prepared at the moment you step in. */
async function warm() {
  scene.traverse(o => { if (o.isMesh && !o.userData.midi && !o.parent?.userData.midi && o !== quad) { o.updateMatrix(); o.matrixAutoUpdate = false; } });   // only the keys ever move
  await renderer.compileAsync(scene, camera); const on = [obscura.screen.visible, drape.visible];
  obscura.screen.visible = drape.visible = motes.visible = true; for (const o of scene.children) o.traverse(q => { if (q.isMesh) { q.userData.cull = q.frustumCulled; q.frustumCulled = false; } });
  for (const flat of [0, 1]) { light.uFlat.value = flat; renderer.setRenderTarget(main); renderer.render(scene, camera); }
  glass.render(renderer, scene, camera, glass.hide); floor.render(renderer, scene, camera, floor.hide);
  scene.traverse(q => { if (q.isMesh) q.frustumCulled = q.userData.cull ?? true; }); [obscura.screen.visible, drape.visible] = on; renderer.setRenderTarget(null);
  const u = finish.uniforms, mix = u.uMix.value; u.uAir.value = 1; u.uMix.value = .5; pass(finish, glow[0]); u.uMix.value = mix; renderer.setRenderTarget(null); await new Promise(requestAnimationFrame);
}
function go() { if (entered) return; entered = true; $("#label").classList.add("gone"); setTimeout(() => { $("#label").hidden = true; }, 1000); music.start(); canvas.focus(); }

$("#sound").onclick = () => { music.on = !music.on; $("#sound").textContent = `Sound: ${music.on ? "on" : "off"}`; };

const hint = $("#hint"); let hints = [], showing = 0;
function say(t, s) { hint.textContent = t; hint.classList.add("on"); clearTimeout(showing); showing = setTimeout(() => hint.classList.remove("on"), s * 1000); }

const ray = new THREE.Raycaster();
walker.pick = (e, looking) => {   // looking: the mouse only passes over it
  ray.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), camera);
  const h = ray.intersectObjects(scene.children, true).find(q => q.object.visible && q.object.isMesh);
  if (!h || h.object === street || (h.point.x < -.02 && h.point.y > 1.02 && /^(lead|iron|window)$/.test(h.object.material.name))) { if (!looking) { weather = sun > .5 ? 0 : 1; aired = true; } return looking; }   // a window, or the sky through it: send the clouds over, or away
  let o = h.object; while (o && !o.userData.midi) o = o.parent; if (o) { if (!looking) { music.press(o.userData.midi); played = true; } return looking; }
  if (h.object === obscura.screen) { if (!looking) obscura.overlay = !obscura.overlay; return looking; }
  const s = viol.find(h); if (s >= 0) { if (!looking) { viol.pluck(s); plucked = true; } return looking; }
  if (h.object.material.name === "unfinished") {   // step up to the easel and watch
    if (looking) return true; if (!paint.busy) { paint.start(); setTimeout(() => say("Vermeer worked in layers: a rough sketch in paint, then light and dark, then colour, then detail.", 11), 2500); } painted = true;
    const from = camera.position.distanceTo(AT) > 1.9 ? STAND : camera.position, turn = Math.atan2(from.x - AT.x, from.z - AT.z); aim = { yaw: turn + 2 * Math.PI * Math.round((walker.ty - turn) / (2 * Math.PI)), pitch: -Math.atan2(1.58 - AT.y, Math.hypot(from.x - AT.x, from.z - AT.z)), looked: walker.looked }; return from === STAND ? STAND.clone() : null;
  }
  if (!inBooth(camera.position) && h.point.z > EYE.z - .08 && h.point.x > .6 && h.point.x < 2.4 && h.point.y > .1) return new THREE.Vector3(1.42, 0, 5.90);   // the dark room: go round and in
  if (h.object === drape) return new THREE.Vector3(2.7, 0, 5.80);
  return h.point.add(ray.ray.direction.clone().setY(0).normalize().multiplyScalar(h.point.y < .05 ? 0 : -.95));   // walk to the floor you clicked, or stop short of a thing
};

/** Off-axis lens of the painting, easing into an ordinary one as you walk. */
function lens(t) {
  const a = vw / vh, k = Math.max(W / vw, H / vh) * (vh > vw ? 1.07 : 1.14), cx = vw * (a < 1 ? .5 : .40), cy = vh * (a < 1 ? .555 : .5), n = .05;   // k: painting pixels per screen pixel
  const px = W / 2 - cx * k, py = H / 2 - (vh - cy) * k, p = { l: (px - U0) / F, r: (px + vw * k - U0) / F, t: (V0 - py) / F, b: (V0 - py - vh * k) / F };
  const fov = (a < 1 ? 70 : 56) + booth * (a < 1 ? 36 : 34), v = Math.tan(fov * Math.PI / 360), q = { l: -v * a, r: v * a, t: v, b: -v }, m = i => (p[i] + (q[i] - p[i]) * t) * n;
  camera.projectionMatrix.makePerspective(m("l"), m("r"), m("t"), m("b"), n, 60); camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert(); camera.fov = fov;
  finish.uniforms.uRect.value.set((cx - W / 2 / k) / vw, (cy - H / 2 / k) / vh, W / k / vw, H / k / vh);
}
function resize() {
  const dpr = Math.min(devicePixelRatio, 2), w = innerWidth, h = innerHeight, q = Math.min(1, Math.sqrt(3.4e6 / (w * h * dpr * dpr))) * quality; vw = Math.round(w * dpr * q); vh = Math.round(h * dpr * q);
  renderer.setSize(vw, vh, false); main.setSize(vw, vh); glow.forEach(g => g.setSize(vw >> 2, vh >> 2)); floor?.resize(vw >> 1, vh >> 1); glass?.resize(vw * 1.25 | 0, vh * 1.25 | 0);
}
addEventListener("resize", resize); resize();
/** On a slow graphics card, draw fewer pixels instead of fewer frames. */
function pace(ms) { if (ms > 400 || document.hidden || enter < .3) return; slow += (Math.min(ms, 80) - slow) * .08; if (++frames > 24 && slow > 26 && quality > .45) { quality = Math.max(.45, quality * (slow > 45 ? .62 : .8)); finish.uniforms.uSteps.value = quality < .7 ? 12 : 28; frames = 0; slow = 16; resize(); } }

const eye = new THREE.Frustum(), inView = o => eye.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)).intersectsObject(o);
let last = performance.now();
renderer.setAnimationLoop(now => {
  if (scene.environment) pace(now - last); const dt = Math.min(.1, (now - last) / 1000); last = now; clock += dt; const u = finish.uniforms, dbg = window.__v?.force ?? {};
  if (entered && enter < 1) enter = Math.min(1, enter + dt / 6.5);
  const open = clamp(enter / .62, 0, 1), step = ease(clamp((enter - .5) / .5, 0, 1)); u.uMix.value = 1 - open; if (entered && enter < 1) walker.pos.z = EYE.z - .42 * step; if (enter > .55) sinceIn += dt; if (enter >= 1) walker.on = true;   // out through the front of the dark room
  if (aim) { const k = 1 - Math.exp(-dt * 1.8); if (walker.looked !== aim.looked || Math.abs(aim.yaw - walker.ty) < .004) aim = null; else { walker.ty += (aim.yaw - walker.ty) * k; walker.tp += (aim.pitch - walker.tp) * k; } }   // turn to what you clicked, unless you look away
  walker.frame(dt); lens(step); camera.updateMatrixWorld();
  if (!floor || !scene.environment) { u.uAir.value = 0; pass(finish, null); return; }
  // clouds: the picture opens under an even sky, then the sun finds the windows
  const c = Math.sin(clock * .11) + .7 * Math.sin(clock * .047 + 1.3) + .4 * Math.sin(clock * .23 + .4), want = weather ?? (sinceIn < 7 ? 0 : sinceIn < 40 ? 1 : clamp(.62 + c * .62, 0, 1));
  sun += ((dbg.sun ?? want) - sun) * (dbg.sun != null ? 1 : 1 - Math.exp(-dt * .7)); light.uSun.value = sun; light.uSky.value = 1 - .45 * sun; light.uTime.value = clock;
  const inside = inBooth(camera.position); if (inside && !faced) { faced = true; walker.ty = Math.PI * (2 * Math.round((walker.ty - Math.PI) / (2 * Math.PI)) + 1) + .03; walker.tp = -.06; } if (!inside && booth < .02) faced = false; booth += ((inside ? 1 : 0) - booth) * (1 - Math.exp(-dt * 2.2)); light.uDark.value = booth;
  const wantE = (inside ? 11 : 1.18 - .08 * sun); exposure = dbg.exp ?? Math.exp(Math.log(exposure) + (Math.log(wantE) - Math.log(exposure)) * (1 - Math.exp(-dt * (wantE > exposure ? .55 : 1.9))));
  music.frame(camera, inside ? 900 : entered ? 19000 : 500, entered ? ease(clamp(enter * 1.5, 0, 1)) : 0, dt);
  beckon(inside, dt); viol.frame(dt); paint.frame(dt); life.seen = sinceIn > 2; life.frame(dt, camera.position, inside);
  renderer.info.reset(); motes.material.uniforms.uSun.value = sun; motes.material.uniforms.uTime.value = clock; motes.material.uniforms.uPx.value = vh;
  light.uFlat.value = 0; motes.visible = false;
  glassOn.value = 0; if (inside) { glassOn.value = +(glass.render(renderer, scene, obscura.cam, glass.hide) !== false); } if (inside || obscura.first) obscura.expose(renderer, scene, booth, dt); obscura.screen.visible = inside; drape.visible = inside; drape.material.uniforms.k.value = booth;
  if (!inside && inView(glass.hide[0])) glass.render(renderer, scene, camera, glass.hide);
  floor.render(renderer, scene, camera, floor.hide);
  light.uFlat.value = 1; glassOn.value = +!inside; motes.visible = true; renderer.setRenderTarget(main); renderer.render(scene, camera);
  down.uniforms.uFirst.value = 1; down.uniforms.t.value = main.texture; down.uniforms.d.value.set(3 / vw, 0); pass(down, glow[0]); down.uniforms.uFirst.value = 0; down.uniforms.t.value = glow[0].texture; down.uniforms.d.value.set(0, 7 / vh); pass(down, glow[1]);
  u.tColor.value = main.texture; u.tDepth.value = main.depthTexture; u.tGlow.value = glow[1].texture; u.uInv.value.copy(camera.matrixWorld).multiply(camera.projectionMatrixInverse); u.uCam.value.copy(camera.position);
  u.uSun.value = sun; u.uSky.value = light.uSky.value; u.uExp.value = exposure; u.uTime.value = clock; u.uAir.value = 1; pass(finish, null);
  if (sinceIn > 0) guide(inside);
});

/** A slow warm pulse on what you can click next. Each one stops once you have used it. */
const lit = Array(7).fill(0); let played = false, been = false, plucked = false, painted = false, aired = false;
function beckon(inside, dt) {
  been ||= inside; const pulse = i => walker.calm ? .7 : .55 - .45 * Math.cos(clock * 1.75 - i * 1.3), out = sinceIn > 8 && !inside;   // out of step, so the room does not blink as one
  [!played, !been, !plucked, !painted, !aired].map(q => q && out).concat(inside && booth > .9 && !laid, inside && laid).forEach((on, i) => { lit[i] += (on - lit[i]) * (1 - Math.exp(-dt * 1.6)); });
  [4, 1, 3, .5, 1].forEach((k, i) => { light.uGlow.value[i].w = inside ? 0 : lit[i] * pulse(i) * k; });   // never in the picture the lens throws
  obscura.screen.material.uniforms.uGlow.value = lit[5] * pulse(0); drape.material.uniforms.g.value = lit[6] * pulse(0);
}

let told = 0, laid = false, leave = 0;
const leaving = ms => { clearTimeout(leave); leave = setTimeout(() => { if (inBooth(camera.position)) say("To leave, click the curtain on your left", 7); }, ms); };
function guide(inside) {
  if (told === 0 && sinceIn > 1.5) { told = 1; say(matchMedia("(pointer: coarse)").matches ? "Drag to look around. Tap the floor to walk." : "Drag to look around. Click the floor to walk.", 7); }
  if (told === 1 && sinceIn > 24 && !inside) { told = 2; if (Math.cos(walker.yaw) > -.2) say("He never painted what is behind you", 7); }
  if (told === 2 && !inside && sinceIn > 34 && Math.cos(walker.yaw) < -.3) { told = 2.5; say("The dark box by the window is a room you can enter. Click it.", 8); }
  if (told < 3 && inside && booth > .9) { told = 3; say("This is a camera obscura. The lens flips the picture upside down.", 8); setTimeout(() => { if (!laid && inBooth(camera.position)) say("Click the picture to lay the painting over it", 8); }, 10000); leaving(32000); }
  if (!laid && inside && obscura.overlay) { laid = true; setTimeout(() => say("The real painting fits right over it. Vermeer may have used a camera obscura to get it this exact.", 13), 1500); leaving(18000); }   // once the painting has faded in
}
load().catch(e => { console.error(e); $("#label").hidden = false; $("#enter").textContent = "The room did not load. Try again"; $("#enter").disabled = false; $("#enter").onclick = () => location.reload(); });
