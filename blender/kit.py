"""Small modelling helpers: boxes, turned legs, cloth, and texture mapping in real metres."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, "textures")
rnd = random.Random(1662)
EYE = 5.6414
def D(d):            # distance in front of Vermeer's eye -> Blender Y (far wall is Y = 0)
    return d - EYE

MATS = {}
def mat(name, img=None, color=None, rough=.6, normal=None, rimg=None, nstr=1.0, metal=0.0, size=1.0, grain=None, alpha=False):
    m = bpy.data.materials.new(name); b = m.node_tree.nodes["Principled BSDF"]; nt = m.node_tree
    def tex(f, noncolor):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f), check_existing=True)
        if noncolor: t.image.colorspace_settings.name = "Non-Color"
        return t
    if img: nt.links.new(tex(img, False).outputs[0], b.inputs["Base Color"])
    if color: b.inputs["Base Color"].default_value = (*color, 1)
    if rimg: nt.links.new(tex(rimg, True).outputs[0], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough
    if normal:
        n = nt.nodes.new("ShaderNodeNormalMap"); n.inputs[0].default_value = nstr
        nt.links.new(tex(normal, True).outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    b.inputs["Metallic"].default_value = metal
    m["size"], m["grain"] = size, grain or ""
    MATS[name] = m; return m

def obj(name, bm_or_me, m, group, smooth=False):
    if isinstance(bm_or_me, bmesh.types.BMesh):
        me = bpy.data.meshes.new(name); bm_or_me.to_mesh(me); bm_or_me.free()
    else: me = bm_or_me
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(MATS[m] if isinstance(m, str) else m)
    o["group"] = group
    if smooth: me.shade_smooth()
    return o

def uv_box(o, size=None, grain=None, axis=None, off=None):
    """Lay the texture flat on each face at true scale, wood grain along the longest side."""
    me = o.data; m = me.materials[0] if me.materials else None
    size = size or (m["size"] if m else 1); grain = grain if grain is not None else (m["grain"] if m else "")
    dims = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
    g = axis if axis is not None else dims.index(max(dims))
    ou, ov = off or (rnd.random(), rnd.random())
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = [abs(c) for c in p.normal]; k = n.index(max(n)); ax = [i for i in range(3) if i != k]
        if grain and g in ax: ax = [g, [i for i in ax if i != g][0]]
        if grain == "v": ax = ax[::-1]
        if not grain and k != 2: ax = [i for i in ax if i != 2] + [2]
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (c[ax[0]] / size + ou, c[ax[1]] / size + ov)

def bevel(o, w, seg=2):
    if w <= 0: return o
    bm = bmesh.new(); bm.from_mesh(o.data)
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6]
    bmesh.ops.bevel(bm, geom=es, offset=w, segments=seg, profile=.6, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(o.data); bm.free(); o.data.shade_smooth()
    flatten(o); return o

def flatten(o):
    """Keep big faces flat and put the rounding only on the bevel (weighted normals)."""
    md = o.modifiers.new("wn", "WEIGHTED_NORMAL"); md.weight = 100; md.keep_sharp = True
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); o.data = me; return o

def box(name, x, y, z, m, group, bev=.003, rot=None, uv=True, axis=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector(((x[0]+x[1])/2 + v.co.x*abs(x[1]-x[0]), (y[0]+y[1])/2 + v.co.y*abs(y[1]-y[0]), (z[0]+z[1])/2 + v.co.z*abs(z[1]-z[0])))
    o = obj(name, bm, m, group); bevel(o, bev)
    if uv: uv_box(o, axis=axis)
    if rot: place(o, rot)
    return o

def place(o, M):
    o.data.transform(M); o.data.update(); return o
def TR(x, y, z, rz=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z")

def spline(pts, k=5, sharp=()):
    """A smooth line through the points (Catmull-Rom), with corners kept at the listed indices."""
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P)-1):
        a, b = P[i], P[i+1]; ta = (b-P[i-1])/2 if i and i not in sharp else b-a; tb = (P[i+2]-a)/2 if i+2 < len(P) and i+1 not in sharp else b-a; L = (b-a).length
        ta, tb = [t*min(1, L*1.2/max(t.length, 1e-9)) for t in (ta, tb)]
        for q in range(k): t = q/k; out.append(tuple(a*(2*t**3-3*t*t+1)+ta*(t**3-2*t*t+t)+b*(3*t*t-2*t**3)+tb*(t**3-t*t)))
    return out+[tuple(P[-1])]
def lathe(name, prof, m, group, seg=20, M=None, smooth=True):
    """Turn a profile [(radius, height)] on a lathe."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for a in [2*math.pi*i/seg for i in range(seg)]] if r > 1e-5 else [bm.verts.new((0, 0, z))])
    uvs = bm.loops.layers.uv.new("UVMap"); acc = 0; mm = MATS[m]; s = mm["size"]; vert = mm["grain"] == "v"
    for a, b, (r0, z0), (r1, z1) in zip(rings, rings[1:], prof, prof[1:]):
        L = math.hypot(r1-r0, z1-z0); R = max(p[0] for p in prof)
        for i in range(seg):
            j = (i+1) % seg
            vs = ([a[i], a[j], b[j], b[i]] if len(a) > 1 and len(b) > 1 else [a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]])
            if len(set(vs)) < 3: continue
            f = bm.faces.new(vs); cir = 2*math.pi*R
            for l in f.loops:
                top = l.vert in b; k = i + (1 if l.vert in ((a[j] if len(a) > 1 else None), (b[j] if len(b) > 1 else None)) else 0)
                u, v = k/seg*cir/s, (acc + (L if top else 0))/s
                l[uvs].uv = (u, v) if (vert or not mm["grain"]) else (v, u)
        acc += L
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj(name, bm, m, group, smooth); o.data.set_sharp_from_angle(angle=.9)
    if M: place(o, M)
    return o

def quad(name, pts, m, group, uv=((0,0),(1,0),(1,1),(0,1))):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in pts]); l = bm.loops.layers.uv.new("UVMap")
    for lp, t in zip(f.loops, uv): lp[l].uv = t
    return obj(name, bm, m, group)

def tube(name, paths, r, m, group, res=2, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    for p in paths:
        s = cu.splines.new("POLY"); s.points.add(len(p)-1); s.use_cyclic_u = cyclic
        for q, c in zip(s.points, p): q.co = (*c, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); n = obj(name, me, m, group, True); uv_box(n); return n

def cut(o, cutter):
    md = o.modifiers.new("cut", "BOOLEAN"); md.object = cutter; md.solver = "EXACT"
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); o.data = me; bpy.data.objects.remove(cutter); me.shade_flat(); return o

TURNED = [(.0,0),(.030,0),(.034,.02),(.026,.05),(.020,.07),(.030,.10),(.034,.16),(.031,.26),(.024,.40),(.022,.42),(.032,.45),(.034,.47),(.022,.50),(.0,.50)]
def leg(name, x, y, z0, z1, r, m, group, foot=.12, head=.10):
    """Square foot and head with a turned baluster between, as on the virginal stand."""
    a = box(name+"_f", (x-r, x+r), (y-r, y+r), (z0, z0+foot), m, group, .003, axis=2)
    b = box(name+"_h", (x-r, x+r), (y-r, y+r), (z1-head, z1), m, group, .003, axis=2)
    H = z1-head-(z0+foot); P = [(.55,0),(.95,.02),(1,.05),(.6,.08),(.62,.10),(.86,.18),(.96,.30),(.90,.48),(.66,.76),(.55,.86),(.60,.88),(1,.91),(1,.94),(.6,.97),(.6,1)]
    return [a, b, lathe(name+"_t", [(p*r, z0+foot+h*H) for p, h in P], m, group, 20, Matrix.Translation((x, y, 0)))]
