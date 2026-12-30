// Room metres, y up. The far wall is z = 0; Vermeer's eye is EYE.
import * as THREE from "three";
import view from "./viewpoint.json";
import room from "./room.json";
export const [W, H] = view.image_px;
export const F = view.f_px, U0 = view.vp_px[0], V0 = view.vp_px[1];
export const EYE = new THREE.Vector3(view.eye_from_left_wall_m, view.eye_height_m, view.eye_from_rear_wall_m);
export const BACK = -room.room[1], WIDE = room.room[0], HIGH = room.room[2];
export const THROW = BACK - EYE.z;                 // lens to the wall behind it
export const panes = room.panes.map(([x, a, b, lo, hi, k]) => ({ x, z0: -b, z1: -a, y0: lo, y1: hi, k }));
export const solids = room.colliders.map(([x0, x1, a, b, name]) => ({ x0, x1, z0: -b, z1: -a, name }));
/** Where the painting's edges fall on a plane `d` metres from the eye. */
export const frameAt = d => ({ l: -U0 / F * d, r: (W - U0) / F * d, t: V0 / F * d, b: -(H - V0) / F * d });
export const inBooth = p => p.z > EYE.z + .02 && p.x > .70 && p.x < 2.24;
export const SUN = new THREE.Vector3(1, -.80, -.38).normalize();   // the way the light travels
