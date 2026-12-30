"""The figures' textures smear one cloth into the next and paint skin in flat, hard-edged patches.
Sort every pixel into a material, smooth the borders between materials in 3D (so it works across the
texture's seams), then give border pixels the clean colour of the side they are on, and even out the skin.
usage: clean_people.py IN.glb OUT.glb HEIGHT_M name=r,g,b/r,g,b ...
(several tones per material, the usual one first; a name starting with "skin" is evened out; --skin-only leaves the rest alone)"""
import sys, struct, json, numpy as np, cv2
from scipy.ndimage import gaussian_filter, map_coordinates
only = "--skin-only" in sys.argv and sys.argv.remove("--skin-only") is None
src, dst, tall = sys.argv[1], sys.argv[2], float(sys.argv[3])
names, sets = zip(*[(k, [[int(x) for x in t.split(",")] for t in v.split("/")]) for k, v in (a.split("=") for a in sys.argv[4:])]); tones = [t[0] for t in sets]
d = open(src, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20+n]); blob = d[28+n:]
views = [bytes(blob[v.get("byteOffset", 0):v.get("byteOffset", 0)+v["byteLength"]]) for v in j["bufferViews"]]
prim, mat = j["meshes"][0]["primitives"][0], j["materials"][0]
def read(i):
    a = j["accessors"][i]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
    return np.frombuffer(views[a["bufferView"]], t, a["count"]*k, a.get("byteOffset", 0)).reshape(-1, k)
pos, uv, tri = read(prim["attributes"]["POSITION"]), read(prim["attributes"]["TEXCOORD_0"]), read(prim["indices"]).reshape(-1, 3)
im = j["images"][j["textures"][mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]
pic = cv2.imdecode(np.frombuffer(views[im["bufferView"]], np.uint8), 1); H, W = pic.shape[:2]
# where on the body each pixel sits
at = np.full((H, W, 3), np.nan, np.float32); P = (pos-pos.min(0))*tall/np.ptp(pos, 0).max(); T = uv[tri]*[W, H]-.5
for t, p in zip(T, P[tri]):
    x0, y0 = np.maximum(np.floor(t.min(0)).astype(int)-1, 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int)+2, [W, H])
    a, b, c = t; q = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(q) < 1e-9: continue
    X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); v = ((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/q; w = ((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/q; m = (v > -.3) & (w > -.3) & (v+w < 1.3)
    at[Y[m], X[m]] = p[0]+v[m][:, None]*(p[1]-p[0])+w[m][:, None]*(p[2]-p[0])
on = ~np.isnan(at[..., 0]); A = at[on]; C = pic[on][:, ::-1].astype(np.float32)
lab = lambda c: cv2.cvtColor((np.asarray(c, np.float32)/255).reshape(-1, 1, 3), cv2.COLOR_RGB2LAB)[:, 0]*[.7, 2, 2]
L = lab(C); D = np.stack([np.min([np.linalg.norm(L-q, axis=1) for q in lab(t)], 0) for t in sets], 1); kind = D.argmin(1); pure = np.sort(D, 1); pure = (pure[:, 0] < 22) & (pure[:, 1]-pure[:, 0] > 8)
V = .003; g = tuple(np.ceil(A.max(0)/V).astype(int)+8); I = A/V+3; near = np.round(I).astype(int)
def grid(w, s): a = np.zeros(g, np.float32); np.add.at(a, tuple(near.T), w); return map_coordinates(gaussian_filter(a, s/V, mode="constant"), I.T, order=1)
all1 = np.ones(len(A), np.float32)+1e-6; vote, clean = np.zeros((len(A), len(names)), np.float32), np.zeros((len(A), len(names), 3), np.float32)
for k, nm in enumerate(names):
    one = (kind == k).astype(np.float32); vote[:, k] = .5*grid(one, .0036)/grid(all1, .0036)+.5*grid(one, .011)/grid(all1, .011); s = .016 if nm.startswith("skin") else .007; w = ((kind == k) & pure).astype(np.float32); den = grid(w, s)
    for c in range(3): clean[:, k, c] = np.where(den > 1e-4, grid(w*C[:, c], s)/np.maximum(den, 1e-4), tones[k][c])
vote /= vote.sum(1, keepdims=True)+1e-6; soft = np.clip((vote-vote.max(1, keepdims=True))/.12+1, 0, 1); soft /= soft.sum(1, keepdims=True); out = np.zeros_like(C)
for k, nm in enumerate(names):
    own = C.copy(); bad = (kind != k) | ~pure | (vote[:, k] < .8); own[bad] = clean[bad, k]
    if nm.startswith("skin"): own = .6*clean[:, k]+.4*np.array(tones[k], np.float32)
    out += soft[:, k:k+1]*own
if only: s = soft[:, names.index("skin")][:, None]*(kind == names.index("skin"))[:, None]; out = s*out+(1-s)*C
new = pic.copy(); new[on] = np.clip(out, 0, 255)[:, ::-1]
print(dst, {nm: int((kind == k).sum()) for k, nm in enumerate(names)}, "changed", round(float((np.abs(out-C).max(1) > 12).mean()), 3))
views[im["bufferView"]] = cv2.imencode(".png", new)[1].tobytes(); im["mimeType"] = "image/png"; body = b""
for b, v in zip(j["bufferViews"], views): body += b"\0"*(-len(body) % 4); b["byteOffset"] = len(body); b["byteLength"] = len(v); body += v
body += b"\0"*(-len(body) % 4); j["buffers"][0]["byteLength"] = len(body); head = json.dumps(j, separators=(",", ":")).encode(); head += b" "*(-len(head) % 4)
open(dst, "wb").write(struct.pack("<4sII", b"glTF", 2, 28+len(head)+len(body)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(body), b"BIN\0") + body)
