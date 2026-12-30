"""The figures' textures end in black right at the edge of each patch, which shows up as dark dashes
along every seam. Grow each patch's own colour outwards until the empty space is full.
usage: pad_people.py FIGURE.glb ...   (rewrites the file)"""
import sys, struct, json, numpy as np, cv2
for f in sys.argv[1:]:
    d = open(f, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20+n]); blob = d[28+n:]
    views = [bytearray(blob[v.get("byteOffset", 0):v.get("byteOffset", 0)+v["byteLength"]]) for v in j["bufferViews"]]
    p = j["meshes"][0]["primitives"][0]
    def read(i):
        a = j["accessors"][i]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        assert "byteStride" not in j["bufferViews"][a["bufferView"]] or j["bufferViews"][a["bufferView"]]["byteStride"] == k*np.dtype(t).itemsize
        return np.frombuffer(views[a["bufferView"]], t, a["count"]*k, a.get("byteOffset", 0)).reshape(-1, k)
    uv, tri = read(p["attributes"]["TEXCOORD_0"]), read(p["indices"]).reshape(-1, 3)
    for im in j["images"]:
        v = im["bufferView"]; pic = cv2.imdecode(np.frombuffer(views[v], np.uint8), cv2.IMREAD_COLOR); h, w = pic.shape[:2]
        cover = np.zeros((h, w), np.uint8); q = np.round(uv[tri]*[w, h]*16-8).astype(np.int32)
        for t in q: cv2.fillConvexPoly(cover, t, 255, cv2.LINE_8, 4)
        cover = cv2.erode(cover, np.ones((3, 3), np.uint8), iterations=2)
        _, lab = cv2.distanceTransformWithLabels(255-cover, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(cover); near = np.zeros(lab.max()+1, np.int64); near[lab[ys, xs]] = np.arange(len(ys)); k = near[lab]
        out = pic[ys[k], xs[k]]; print(f.split("/")[-1], im.get("name"), (w, h), "covered", round(cover.mean()/255, 3), "edge-dark", round(float(pic[cover == 0].mean()), 1))
        views[v] = bytearray(cv2.imencode(".png", out)[1].tobytes()); im["mimeType"] = "image/png"
    body = b""
    for b, v in zip(j["bufferViews"], views): body += b"\0"*(-len(body) % 4); b["byteOffset"] = len(body); b["byteLength"] = len(v); body += bytes(v)
    body += b"\0"*(-len(body) % 4); j["buffers"][0]["byteLength"] = len(body); head = json.dumps(j, separators=(",", ":")).encode(); head += b" "*(-len(head) % 4)
    open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28+len(head)+len(body)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(body), b"BIN\0") + body)
