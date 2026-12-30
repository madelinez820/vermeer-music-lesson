// Look by dragging, walk by clicking the floor or with W A S D. Furniture is solid.
import * as THREE from "three";
import { solids, WIDE, BACK, EYE, inBooth } from "./space.js";
const R = .17, STEP = .08, NX = Math.ceil(WIDE / STEP), NZ = Math.ceil(BACK / STEP);
const hit = (x, z, r = R) => x < r + .02 || x > WIDE - r || z < r || z > BACK - r + .06 || solids.some(b => x > b.x0 - r && x < b.x1 + r && z > b.z0 - r && z < b.z1 + r);
const free = new Uint8Array(NX * NZ); for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) free[i + j * NX] = hit((i + .5) * STEP, (j + .5) * STEP) ? 0 : 1;
const cell = (x, z) => [Math.min(NX - 1, Math.max(0, x / STEP | 0)), Math.min(NZ - 1, Math.max(0, z / STEP | 0))];
function near(x, z) { let best = null, bd = 9; for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) if (free[i + j * NX]) { const d = Math.hypot((i + .5) * STEP - x, (j + .5) * STEP - z); if (d < bd) { bd = d; best = [i, j]; } } return best; }
function clear(a, b) { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .04); for (let i = 0; i <= n; i++) if (hit(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, R - .012)) return false; return true; }
function route(p, q) {
  const s = near(p.x, p.z), e = near(q.x, q.z), S = s[0] + s[1] * NX, E = e[0] + e[1] * NX, g = new Float32Array(NX * NZ).fill(1e9), from = new Int32Array(NX * NZ).fill(-1), open = new Map([[S, 0]]); g[S] = 0;
  while (open.size) {
    let c = -1, m = 1e9; for (const [k, v] of open) if (v < m) { m = v; c = k; } open.delete(c); if (c === E) break;
    const x = c % NX, z = c / NX | 0;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { if (!a && !b) continue; const i = x + a, j = z + b; if (i < 0 || j < 0 || i >= NX || j >= NZ) continue; const k = i + j * NX; if (!free[k]) continue; const d = g[c] + Math.hypot(a, b); if (d < g[k]) { g[k] = d; from[k] = c; open.set(k, d + Math.hypot(i - e[0], j - e[1])); } }
  }
  if (from[E] < 0 && E !== S) return [];
  const raw = []; for (let k = E; k >= 0; k = from[k]) raw.unshift([(k % NX + .5) * STEP, ((k / NX | 0) + .5) * STEP]);
  const out = []; let at = [p.x, p.z]; for (let i = 0; i < raw.length; i++) if (i === raw.length - 1 || !clear(at, raw[i + 1])) { out.push(raw[i]); at = raw[i]; } return out;
}
export class Walker {
  constructor(canvas, camera) {
    this.cam = camera; this.c = canvas; this.yaw = 0; this.pitch = 0; this.ty = 0; this.tp = 0; this.pos = EYE.clone(); this.vel = new THREE.Vector3(); this.path = []; this.on = false; this.h = EYE.y; this.keys = {}; this.bob = 0; this.moved = 0; this.looked = 0; this.calm = matchMedia("(prefers-reduced-motion: reduce)").matches; this.pick = () => null;
    let id = null, sx, sy, x0, y0, far;
    canvas.addEventListener("pointerdown", e => { if (!this.on) return; id = e.pointerId; canvas.setPointerCapture(id); x0 = sx = e.clientX; y0 = sy = e.clientY; far = 0; canvas.classList.add("held"); canvas.focus(); });
    canvas.addEventListener("pointermove", e => {
      if (!this.on) return; if (id !== e.pointerId) { this.over = e; return; }   // looked up once a frame, not once a mouse report
      const k = this.cam.fov * Math.PI / 180 / innerHeight * (innerHeight > innerWidth ? 2.1 : 1.35), dx = e.clientX - sx, dy = e.clientY - sy; sx = e.clientX; sy = e.clientY; far = Math.max(far, Math.hypot(sx - x0, sy - y0));
      if (far > 4) { this.ty += dx * k; this.tp = Math.max(-1.25, Math.min(1.2, this.tp + dy * k)); this.looked += Math.abs(dx * k); }
    });
    const up = e => { if (id !== e.pointerId) return; id = null; canvas.classList.remove("held"); if (far <= 4 && e.type === "pointerup") { const p = this.pick(e); if (p) this.go(p); } };
    canvas.addEventListener("pointerup", up); canvas.addEventListener("pointercancel", up);
    const map = { KeyW: "f", ArrowUp: "f", KeyS: "b", ArrowDown: "b", KeyA: "l", KeyD: "r", ArrowLeft: "tl", ArrowRight: "tr" };
    addEventListener("keydown", e => { if (map[e.code]) { this.keys[map[e.code]] = 1; if (this.on) { e.preventDefault(); this.path = []; } } }); addEventListener("keyup", e => { if (map[e.code]) this.keys[map[e.code]] = 0; }); addEventListener("blur", () => { this.keys = {}; });
  }
  go(p) { /* not nose to the wall */ p.x = Math.min(WIDE - .6, Math.max(.45, p.x)); p.z = Math.max(.6, p.z); this.path = route(this.pos, p); }
  frame(dt) {
    if (this.over) { this.c.classList.toggle("floor", !!this.pick(this.over, true)); this.over = null; }
    const k = this.keys, sp = 1.25; if (k.tl) this.ty += dt * 1.5; if (k.tr) this.ty -= dt * 1.5;
    const s = 1 - Math.exp(-dt * 11); this.yaw += (this.ty - this.yaw) * s; this.pitch += (this.tp - this.pitch) * s;
    if (this.on) {
      const want = new THREE.Vector3(((k.r || 0) - (k.l || 0)), 0, ((k.b || 0) - (k.f || 0)));
      if (want.lengthSq()) want.normalize().applyAxisAngle(new THREE.Vector3(0, 1, 0), this.yaw).multiplyScalar(sp);
      else if (this.path.length) { const [x, z] = this.path[0], dx = x - this.pos.x, dz = z - this.pos.z, d = Math.hypot(dx, dz), last = this.path.length === 1; if (d < (last ? .03 : .10)) this.path.shift(); else want.set(dx / d, 0, dz / d).multiplyScalar(sp * (last ? Math.min(1, d / .45 + .12) : 1)); }
      this.vel.lerp(want, 1 - Math.exp(-dt * 7)); const nx = this.pos.x + this.vel.x * dt, nz = this.pos.z + this.vel.z * dt, r = R - .015;
      if (!hit(nx, this.pos.z, r) || hit(this.pos.x, this.pos.z, r)) this.pos.x = nx; else this.vel.x = 0; if (!hit(this.pos.x, nz, r) || hit(this.pos.x, this.pos.z, r)) this.pos.z = nz; else this.vel.z = 0;
      const v = Math.hypot(this.vel.x, this.vel.z); this.moved += v * dt; this.bob += v * dt * 4.6;
      const H = inBooth(this.pos) ? 1.22 : 1.58; this.h += (H - this.h) * (1 - Math.exp(-dt * 1.7));
      this.pos.y = this.h + Math.sin(this.bob) * (this.calm ? 0 : .010) * Math.min(1, v);
    }
    this.cam.position.copy(this.pos); this.cam.rotation.set(this.pitch, this.yaw, 0, "YXZ");
  }
}
