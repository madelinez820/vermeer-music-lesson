"""Lay a flat front or back picture of a figure onto its texture, only where that view really sees the surface.
usage: project_people.py IN.glb OUT.glb SIZE VIEW PICTURE CX CZ S [VIEW PICTURE CX CZ S ...]
VIEW is front, back or left (left only fills what the others see at a slant); the picture is a square, S wide, centred on (CX, CZ) in the figure's own units."""
import sys, struct, json, numpy as np, cv2
src, dst, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); a = sys.argv[4:]; shots = [(a[i], a[i+1], *map(float, a[i+2:i+5])) for i in range(0, len(a), 5)]
d = open(src, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20+n]); blob = d[28+n:]
views = [bytes(blob[v.get("byteOffset", 0):v.get("byteOffset", 0)+v["byteLength"]]) for v in j["bufferViews"]]
prim, mat = j["meshes"][0]["primitives"][0], j["materials"][0]
def read(i):
    q = j["accessors"][i]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[q["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[q["type"]]
    return np.frombuffer(views[q["bufferView"]], t, q["count"]*k, q.get("byteOffset", 0)).reshape(-1, k)
pos, nor, uv, tri = read(prim["attributes"]["POSITION"]), read(prim["attributes"]["NORMAL"]), read(prim["attributes"]["TEXCOORD_0"]), read(prim["indices"]).reshape(-1, 3)
im = j["images"][j["textures"][mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]
pic = cv2.resize(cv2.imdecode(np.frombuffer(views[im["bufferView"]], np.uint8), 1), (N, N), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def fill(T, vals, out, pad, nearest=False):
    H, W = out.shape[:2]
    for t, p in zip(T, vals):
        x0, y0 = np.maximum(np.floor(t.min(0)).astype(int)-1, 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int)+2, [W, H]); A, B, C = t; q = (B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
        if abs(q) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); v = ((X-A[0])*(C[1]-A[1])-(C[0]-A[0])*(Y-A[1]))/q; w = ((B[0]-A[0])*(Y-A[1])-(X-A[0])*(B[1]-A[1]))/q; m = (v > -pad) & (w > -pad) & (v+w < 1+pad)
        c = p[0]+v[m][:, None]*(p[1]-p[0])+w[m][:, None]*(p[2]-p[0])
        if nearest: out[Y[m], X[m], 0] = np.minimum(out[Y[m], X[m], 0], c[:, 0])
        else: out[Y[m], X[m]] = c
    return out
at = fill(uv[tri]*N-.5, np.concatenate([pos, nor], 1)[tri], np.full((N, N, 6), np.nan, np.float32), .3); on = ~np.isnan(at[..., 0]); P, Q = at[on][:, :3], at[on][:, 3:]; Q /= np.linalg.norm(Q, axis=1, keepdims=True)+1e-9; col = pic[on]
ease = lambda x, lo, hi: (lambda t: t*t*(3-2*t))(np.clip((x-lo)/(hi-lo), 0, 1))
for view, f, cx, cz, S in shots:
    turn = {"front": lambda v: v, "back": lambda v: v*[-1, 1, -1], "left": lambda v: np.stack([-v[:, 2], v[:, 1], v[:, 0]], 1)}[view]; g = 1; pv, Pv, Qv = turn(pos), turn(P), turn(Q); cx = -cx if view == "back" else cx; I = cv2.imread(f, 1); R = I.shape[0]; k = R/S; I = I.astype(np.float32)
    # the picture's own background must never land on the figure
    flood = np.zeros((R+2, R+2), np.uint8); flat8 = cv2.GaussianBlur(I, (0, 0), 1.5).astype(np.uint8)
    for c in ((3, 3), (R-4, 3), (3, R//2), (R-4, R//2)): cv2.floodFill(flat8, flood, c, 0, (1, 1, 1), (1, 1, 1), 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    clear = cv2.GaussianBlur(cv2.erode(255-flood[1:-1, 1:-1], np.ones((11, 11), np.uint8)).astype(np.float32)/255, (0, 0), 2)
    pale = lambda q: ease(q.min(-1), 175, 205)*(1-ease(q.max(-1)-q.min(-1), 22, 40))   # and white only goes where the figure was white already
    white = cv2.GaussianBlur(cv2.dilate(pale(I).astype(np.float32), np.ones((13, 13), np.uint8)), (0, 0), 2)
    to = lambda p: np.stack([(p[..., 0]-cx)*g*k+R/2-.5, R/2-.5-(p[..., 1]-cz)*k], -1)
    depth = lambda p: -p[..., 2:3]*g
    z = fill(to(pv)[tri], depth(pv)[tri], np.full((R, R, 1), 9, np.float32), .02, True)[..., 0]
    front = cv2.erode(z, np.ones((5, 5), np.uint8)); body = cv2.GaussianBlur(cv2.erode((z < 8).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 2)
    xy = to(Pv).astype(np.float32); take = lambda q, how=cv2.INTER_LINEAR: cv2.remap(q, xy[:, 0].reshape(-1, 1)[:, :1], xy[:, 1].reshape(-1, 1), how, borderMode=cv2.BORDER_CONSTANT, borderValue=0) if len(xy) < 32000 else np.concatenate([cv2.remap(q, xy[i:i+30000, :1], xy[i:i+30000, 1:], how, borderMode=cv2.BORDER_CONSTANT, borderValue=0) for i in range(0, len(xy), 30000)])
    w = ease(Qv[:, 2], *((.4, .7) if view == "left" else (.12, .42)))*(depth(Pv)[:, 0] < take(front, cv2.INTER_NEAREST)[:, 0]+.02)*take(body)[:, 0]*take(clear)[:, 0]*ease(R-xy[:, 1], 0, 60)
    w = w*(1-take(white)[:, 0]*(1-ease(col.min(-1), 120, 165)*(1-ease(col.max(-1)-col.min(-1), 30, 55))))
    col = col+(take(I)[:, 0]-col)*w[:, None]; print(view, "covers", round(float((w > .5).mean()), 3))
pic[on] = np.clip(col, 0, 255); views[im["bufferView"]] = cv2.imencode(".jpg", pic.astype(np.uint8), [1, 93])[1].tobytes(); im["mimeType"] = "image/jpeg"; body = b""
for b, v in zip(j["bufferViews"], views): body += b"\0"*(-len(body) % 4); b["byteOffset"] = len(body); b["byteLength"] = len(v); body += v
body += b"\0"*(-len(body) % 4); j["buffers"][0]["byteLength"] = len(body); head = json.dumps(j, separators=(",", ":")).encode(); head += b" "*(-len(head) % 4)
open(dst, "wb").write(struct.pack("<4sII", b"glTF", 2, 28+len(head)+len(body)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(body), b"BIN\0") + body); print(dst, len(body)>>10, "KB")
