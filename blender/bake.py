"""Join each part of the room, unwrap it for light, and let Cycles work out the daylight.

Two light maps per part, sky and sun, so clouds can pass in the browser.
usage: ... --python bake.py -- GROUP SIZE SAMPLES [sky|sun|both]     (GROUP: shell props studio people, or "prep")
"""
import bpy, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from light import setup
a = sys.argv[sys.argv.index("--")+1:]; group = a[0]; ROOT = os.path.dirname(HERE)
os.makedirs(os.path.join(HERE, "light"), exist_ok=True); READY = os.path.join(HERE, "ready.blend")
sc = lambda: bpy.context.scene
def select(objs, active=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]

if group == "prep":
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "room.blend"))
    for g in ("shell", "props", "studio", "people"):
        obs = [o for o in bpy.data.objects if o.get("group") == g or (g == "props" and o.get("group") == "keys")]
        if not obs: continue
        t = time.time()
        for o in obs:
            me = o.data; at = me.attributes.new("midi", "INT", "FACE"); n = int(o.get("midi", 0))
            at.data.foreach_set("value", [n]*len(me.polygons))
            for l in [l for l in me.uv_layers if l.name != "UVMap"]: me.uv_layers.remove(l)
            if not me.uv_layers: me.uv_layers.new(name="UVMap")
            if me.users > 1: o.data = me.copy()
        select(obs); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = g; o.data.name = g
        lm = o.data.uv_layers.new(name="light"); o.data.uv_layers.active = lm
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        if g == "people":            # the figures already have a clean unwrap: copy it, then repack
            bpy.ops.object.mode_set(mode="OBJECT"); src = o.data.uv_layers["UVMap"].data; buf = [0.0]*len(src)*2; src.foreach_get("uv", buf); o.data.uv_layers["light"].data.foreach_set("uv", buf); bpy.ops.object.mode_set(mode="EDIT")
        else: bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=.2, scale_to_bounds=False)
        bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=g != "people", margin_method="FRACTION", margin=.0011 if g != "people" else .003, shape_method="AABB")
        bpy.ops.object.mode_set(mode="OBJECT"); print("PREP", g, len(o.data.polygons), "faces", round(time.time()-t), "s")
    bpy.ops.wm.save_as_mainfile(filepath=READY, compress=True); print('READY')
else:
    size, samples, which = int(a[1]), int(a[2]), a[3] if len(a) > 3 else "both"
    bpy.ops.wm.open_mainfile(filepath=READY); o = bpy.data.objects[group]
    for l in o.data.uv_layers: l.active_render = l.name == "UVMap"
    o.data.uv_layers.active = o.data.uv_layers["light"]
    for light in (("sky", "sun") if which == "both" else (which,)):
        setup(1 if light == "sky" else 0, 1 if light == "sun" else 0); s = sc(); t = time.time()
        img = bpy.data.images.new(f"{group}_{light}", size, size, float_buffer=True, alpha=False); img.colorspace_settings.name = "Linear Rec.709"
        for m in o.data.materials:
            n = m.node_tree.nodes.get("bake") or m.node_tree.nodes.new("ShaderNodeTexImage"); n.name = "bake"; n.image = img
            m.node_tree.nodes.active = n
            for q in m.node_tree.nodes: q.select = q == n
        for m in o.data.materials:      # metal has no diffuse light to bake, so treat it as a plain surface
            for q in m.node_tree.nodes:
                if q.type == "BSDF_PRINCIPLED": q.inputs["Metallic"].default_value = 0
        select([o]); s.cycles.samples = samples; s.cycles.max_bounces = 10; s.cycles.diffuse_bounces = 8; s.cycles.use_adaptive_sampling = False; s.cycles.caustics_reflective = False; s.cycles.sample_clamp_indirect = 4
        b = s.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 6; b.margin_type = "EXTEND"
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=6, use_clear=True)
        p = os.path.join(HERE, "light", f"{group}_{light}_raw.exr"); img.filepath_raw = p; img.file_format = "OPEN_EXR"; img.save(); print("BAKED", group, light, size, samples, round(time.time()-t), "s")
