"""Daylight: a cool sky outside three north windows, and a separate low sun, so the browser can mix clouds."""
import bpy, math, json, os
from mathutils import Vector
EYE = 5.6414; D = lambda d: d - EYE
def setup(sky=1.0, sun=1.0):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    w = bpy.data.worlds.get("W") or bpy.data.worlds.new("W"); sc.world = w
    bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0,0,0,1); bg.inputs[1].default_value = 0
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" or o.name.startswith("hull")]: bpy.data.objects.remove(o)
    def hull(x, y, z):
        me = bpy.data.meshes.new("hull"); v = [(a,b,c) for a in x for b in y for c in z]
        me.from_pydata(v, [], [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o = bpy.data.objects.new("hull", me); sc.collection.objects.link(o); o["group"] = "none"
    e = -.36                       # stop at the outside of the wall, or the roof shades the windows
    hull((e,6),(-7,1),(3.16,3.3)); hull((e,6),(.02,.2),(-.5,3.3)); hull((e,6),(-6.7,-6.42),(-.5,3.3)); hull((5.22,5.4),(-7,1),(-.5,3.3)); hull((e,6),(-7,1),(-.4,-.05))
    if sky:
        for a, b, e in ((4.06,5.62,1.0),(1.78,3.34,.9),(-.5,1.06,.55)):
            l = bpy.data.lights.new("sky","AREA"); l.shape = "RECTANGLE"; l.size = 2.2; l.size_y = 2.6; l.energy = 330*e*sky; l.color = (.80,.90,1.0)
            o = bpy.data.objects.new("sky", l); sc.collection.objects.link(o); o.location = (-1.25, D((a+b)/2), 2.55)
            o.rotation_euler = (Vector((1,.12,-.42))).to_track_quat("-Z","Y").to_euler()
    if sun:
        l = bpy.data.lights.new("sun","SUN"); l.energy = 5.5*sun; l.angle = math.radians(1.1); l.color = (1.0,.84,.60)
        o = bpy.data.objects.new("sun", l); sc.collection.objects.link(o); o.rotation_euler = Vector((1,.38,-.80)).to_track_quat("-Z","Y").to_euler()
def painters_camera():
    v = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "viewpoint.json")))
    c = bpy.data.cameras.new("eye"); o = bpy.data.objects.new("eye", c); bpy.context.scene.collection.objects.link(o)
    W, H = v["image_px"]; u, t = v["vp_px"]; c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36; c.lens = 36*v["f_px"]/W; c.shift_x = (W/2-u)/W; c.shift_y = (t-H/2)/W
    c.clip_start = .05; o.location = (v["eye_from_left_wall_m"], D(0)+.03, v["eye_height_m"]); o.rotation_euler = (math.pi/2,0,0); return o
