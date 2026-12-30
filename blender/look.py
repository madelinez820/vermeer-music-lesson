"""Quick check pictures. usage: ... --python look.py -- OUT sky sun cam[,cam] [samples] [width]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from light import *
a = sys.argv[sys.argv.index("--")+1:]; out, sky, sun, cams = a[0], float(a[1]), float(a[2]), a[3].split(","); n = int(a[4]) if len(a) > 4 else 48; wd = int(a[5]) if len(a) > 5 else 700
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "room.blend")); setup(sky, sun)
sc = bpy.context.scene; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(os.environ.get("EXPO", ".6"))
V = {"back": ((1.9,D(3.1),1.6),(2.6,D(-.3),1.0),60), "studio": ((1.2,D(2.0),1.6),(4.6,D(.6),.8),62), "virg": ((2.9,D(3.9),1.6),(1.0,D(5.5),.95),52), "carpet": ((.55,D(1.6),1.5),(2.0,D(3.2),.5),50), "booth": ((3.4,D(1.2),1.55),(1.6,D(-.4),1.0),52), "table": ((3.7,D(1.7),1.5),(4.8,D(1.0),.8),46), "wall": ((3.2,D(1.9),1.55),(4.9,D(2.4),1.2),62), "pair": ((3.1,D(3.3),1.5),(1.8,D(4.9),1.05),46), "top": ((2.4,D(3.0),1.65),(1.5,D(4.2),.2),55)}
for c in cams:
    if c == "eye": o = painters_camera(); sc.render.resolution_x, sc.render.resolution_y = wd, int(wd*5014/4356)
    else:
        p, t, f = V[c]; cam = bpy.data.cameras.new(c); o = bpy.data.objects.new(c, cam); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler(); cam.lens_unit = "FOV"; cam.angle = math.radians(f); cam.clip_start = .05; sc.render.resolution_x, sc.render.resolution_y = wd, int(wd*1.15)
    sc.camera = o; sc.render.filepath = f"{out}_{c}.png"; bpy.ops.render.render(write_still=True)
