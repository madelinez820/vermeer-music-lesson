"""Clean the noise out of the light maps, write small half-float EXRs, and export the room as GLB.
usage: ... --python finish.py -- [maps] [glb]"""
import bpy, sys, os, glob, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PUB = os.path.join(ROOT, "public", "room"); os.makedirs(PUB, exist_ok=True)
a = sys.argv[sys.argv.index("--")+1:]
if "maps" in a:
    only = [x for x in a if x.startswith("only=")]; only = only[0][5:].split(",") if only else None
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    ng = bpy.data.node_groups.new("clean", "CompositorNodeTree"); sc.compositing_node_group = ng; sc.render.use_compositing = True
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    im, dn, out = ng.nodes.new("CompositorNodeImage"), ng.nodes.new("CompositorNodeDenoise"), ng.nodes.new("NodeGroupOutput")
    ng.links.new(im.outputs[0], dn.inputs[0]); ng.links.new(dn.outputs[0], out.inputs[0])
    sc.render.engine = "BLENDER_WORKBENCH"; s = sc.render.image_settings; s.file_format = "OPEN_EXR"; s.color_depth = "16"; s.exr_codec = "DWAB"; s.color_mode = "RGB"; sc.view_settings.view_transform = "Raw"
    for f in sorted(glob.glob(os.path.join(HERE, "light", "*_raw.exr"))):
        n = os.path.basename(f)[:-8]
        if only and n.split("_")[0] not in only: continue
        im.image = bpy.data.images.load(f); im.image.colorspace_settings.name = "Linear Rec.709"
        sc.render.resolution_x, sc.render.resolution_y = im.image.size; sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(PUB, n+".exr"); bpy.ops.render.render(write_still=True)
        print("CLEAN", n, tuple(im.image.size), os.path.getsize(sc.render.filepath)//1024, "KB")
if "glb" in a:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "ready.blend"))
    # keys leave the instrument as separate nodes so the music can press them
    o = bpy.data.objects["props"]; me = o.data; mid = np.zeros(len(me.polygons), np.int32); me.attributes["midi"].data.foreach_get("value", mid)
    import bmesh
    for n in [int(x) for x in np.unique(mid) if x]:
        k = o.copy(); k.data = me.copy(); k.name = k.data.name = f"key_{n}"; bpy.context.scene.collection.objects.link(k)
        bm = bmesh.new(); bm.from_mesh(k.data); l = bm.faces.layers.int["midi"]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[l] != n], context="FACES"); bm.to_mesh(k.data); bm.free()
    bm = bmesh.new(); bm.from_mesh(me); l = bm.faces.layers.int["midi"]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[l]], context="FACES"); bm.to_mesh(me); bm.free()
    for ob in bpy.data.objects:
        if ob.type != "MESH": continue
        ob.data.attributes.remove(ob.data.attributes["midi"]) if "midi" in ob.data.attributes else None
        ob.data.uv_layers.active = ob.data.uv_layers["UVMap"]; ob.data.uv_layers["UVMap"].active_render = True
        used = {p.material_index for p in ob.data.polygons}
        for i in reversed(range(len(ob.data.materials))):
            if i not in used: ob.data.materials.pop(index=i)
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.nodes.get("bake"): m.node_tree.nodes.remove(m.node_tree.nodes["bake"])
    for img in bpy.data.images:
        if img.size[0] > 2048 and "lid" not in img.name and "flap" not in img.name: img.scale(2048, int(img.size[1]*2048/img.size[0]))
        if re.search(r"(nor_gl|Rough)", img.name) and img.size[0] > 1024: img.scale(1024, 1024)
    p = os.path.join(PUB, "room.glb")
    bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=False, export_apply=True, export_animations=False, export_lights=False, export_cameras=False, export_image_format="WEBP", export_image_quality=86, export_texcoords=True, export_normals=True, export_tangents=False, export_yup=True)
    print("GLB", os.path.getsize(p)//1024, "KB")
