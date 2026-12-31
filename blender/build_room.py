"""Build the room in The Music Lesson, and the half behind the painter, in metres.

Every painted thing is placed by sending its pixel back through the solved
viewpoint (tools/solve_viewpoint.py). X runs right from the window wall, Z up.
run: blender -b --python-exit-code 1 --python blender/build_room.py
"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
W, BACK, H = 5.2, D(-.76), 3.12         # width, wall behind the painter, underside of the boards
colliders = []
def solid(x, y, name=""): colliders.append([x[0], x[1], y[0], y[1], name])

PN, PR = "painted_plaster_wall_nor_gl.jpg", "painted_plaster_wall_Rough.jpg"
BN, ON, EN, LN = "brown_planks_09_nor_gl.jpg", "oak_veneer_01_nor_gl.jpg", "black_oak_veneer_nor_gl.jpg", "rough_linen_nor_gl.jpg"
mat("plaster", "plaster.jpg", normal=PN, rough=.93, size=2.3)
mat("beam", "wood_beam.jpg", normal=BN, rough=.75, size=1.6, grain="u")
mat("boards", "wood_ceiling.jpg", normal=BN, rough=.8, size=1.6, grain="u")
mat("window", "wood_window.jpg", normal=ON, rough=.55, size=1.0, grain="v")
mat("dark", "wood_dark.jpg", normal=ON, rough=.42, size=.9, grain="v")
mat("oak", "wood_oak.jpg", normal=ON, rough=.5, size=1.0, grain="v")
mat("pine", "wood_pine.jpg", normal=ON, rough=.7, size=1.0, grain="v")
mat("viol", "wood_viol.jpg", normal=ON, rough=.25, nstr=.3, size=.7, grain="v")
mat("ebony", "wood_ebony.jpg", normal=EN, rough=.28, nstr=.6, size=.6, grain="u")
mat("blue", "cloth_blue.jpg", normal=LN, rough=.9, size=.35)
mat("blackcloth", "cloth_black.jpg", normal=LN, rough=.95, size=.5)
mat("canvas", "cloth_canvas.jpg", normal=LN, rough=.9, size=.3)
mat("whitetile", "marble_white.jpg", rough=.22); mat("blacktile", "marble_black.jpg", rough=.14)
mat("lead", color=(.045,.047,.05), rough=.5, metal=.6); mat("iron", color=(.03,.028,.027), rough=.55, metal=.7)
mat("brass", color=(.62,.42,.14), rough=.28, metal=1); mat("silver", color=(.72,.70,.66), rough=.25, metal=1); mat("dullsilver", color=(.40,.385,.35), rough=.34, metal=1)
mat("faience", color=(.78,.79,.77), rough=.12); mat("bone", color=(.72,.66,.52), rough=.35)
mat("keyblack", color=(.018,.014,.012), rough=.3); mat("string", color=(.55,.40,.18), rough=.35, metal=.8)
for n in ["lid","front_left","front_right","keywell","flap","soundboard"]: mat("v_"+n, f"virginal_{n}.jpg", rough=.5)
mat("case", "virginal_case.jpg", rough=.32, size=1.2, grain="u")
mat("carpet", "carpet.jpg", normal=LN, nstr=1.0, rough=1.0); mat("fringe", color=(.42,.31,.15), rough=1)
mat("charity", "roman_charity.jpg", rough=.35); mat("map", "map_delft.jpg", rough=.8); mat("unfinished", "unfinished.jpg", rough=.5)
mat("ground", color=(.24,.165,.10), rough=.8); mat("mirror", color=(.9,.9,.88), rough=.02, metal=1); mat("screen", "plaster.jpg", rough=.95, size=2.3)
mat("paper", color=(.62,.55,.42), rough=.95); mat("stone", "marble_white.jpg", rough=.4, size=1.5)
PIG = dict(ultramarine=(.012,.035,.42), leadtin=(.80,.58,.10), vermilion=(.62,.045,.02), leadwhite=(.80,.79,.74), ochre=(.42,.21,.05), boneblack=(.015,.014,.014))
for k, c in PIG.items(): mat("p_"+k, color=c, rough=1)

# ------------------------------------------------------------------ floor
d, half = .3913, .3913/2
bmw, bmb = bmesh.new(), bmesh.new()
for bm in (bmw, bmb): bm.loops.layers.uv.new("UVMap")
def clip_poly(poly, x0, x1, y0, y1):
    for ax, lim, keep in ((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
        out = []
        for a, b in zip(poly, poly[1:]+poly[:1]):
            ia, ib = (a[ax]-lim)*keep >= -1e-9, (b[ax]-lim)*keep >= -1e-9
            if ia: out.append(a)
            if ia != ib:
                t = (lim-a[ax])/(b[ax]-a[ax]); out.append((a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])))
        poly = out
        if not poly: return []
    return poly
for i in range(0, 60):
    for j in range(0, 60):
        if (i+j) % 2: continue
        cx, cy = i*half, -j*half; r = half - .0011
        poly = clip_poly([(cx-r,cy),(cx,cy-r),(cx+r,cy),(cx,cy+r)], 0, W, BACK, 0)
        if len(poly) < 3: continue
        # tile centres in Vermeer's grid: white where column+row (from the solver) is even
        col, row = i/2 - 1, 7 - j/2
        white = (i % 2 == 0 and int(col+row) % 2 == 0)
        bm = bmw if white else bmb; uv = bm.loops.layers.uv["UVMap"]
        f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in poly])
        if f.normal.z < 0 or f.calc_area() and (f.normal_update() or f.normal.z < 0): f.normal_flip()
        a, ox, oy, s = rnd.choice([0,1,2,3])*math.pi/2 + math.pi/4, rnd.random(), rnd.random(), (.40 if white else .8)
        for l in f.loops:
            x, y = l.vert.co.x-cx, l.vert.co.y-cy
            l[uv].uv = ((x*math.cos(a)-y*math.sin(a))/s+ox, (x*math.sin(a)+y*math.cos(a))/s+oy)
obj("floor_white", bmw, "whitetile", "shell"); obj("floor_black", bmb, "blacktile", "shell")
quad("floor_joint", [(0,BACK,-.002),(W,BACK,-.002),(W,0,-.002),(0,0,-.002)], "blackcloth", "shell")

# ------------------------------------------------------------------ walls, windows
def plane(name, a, b, c, e, m="plaster", g="shell", div=1):
    o = quad(name, [a, b, c, e], m, g); uv_box(o); return o
TOP = 3.12
plane("wall_far",  (-.35,0,0),(W,0,0),(W,0,TOP),(-.35,0,TOP))
plane("wall_back", (W,BACK,0),(-.35,BACK,0),(-.35,BACK,TOP),(W,BACK,TOP))
plane("wall_right",(W,0,0),(W,BACK,0),(W,BACK,TOP),(W,0,TOP))
SILL = .935
box("apron", (-.35,0), (BACK,0), (0,SILL), "plaster", "shell", 0)
wins = [(4.06,5.62),(1.78,3.34),(-.50,1.06)]      # distance from the eye, near end and far end
niches = [(4.06,5.6414),(1.78,3.92),(-.50,1.64)]
edges = [-.76]+[v for n in niches[::-1] for v in n]
for a, b in zip(edges[0::2], edges[1::2]):
    if b-a > .001: box("pier", (-.35,0), (D(a),D(b)), (SILL,TOP), "plaster", "shell", .008)
GX = -.215
def lead_pattern(w, h):
    """The knot pattern of the lower lights: hexagons, petals and half rounds."""
    P = []; arc = lambda cx, cy, r, a, b, n=14: [(cx+r*math.cos(a+(b-a)*i/n), cy+r*math.sin(a+(b-a)*i/n)) for i in range(n+1)]
    pi = math.pi; r = w*.115; R = w*.30
    for cy in (h*.18, h*.82):
        hexa = [(w/2+r*math.cos(pi/6+k*pi/3), cy+r*math.sin(pi/6+k*pi/3)) for k in range(6)]; P.append(hexa+hexa[:1])
        for k, (x, y) in enumerate(hexa):
            a = pi/6+k*pi/3; P.append([(x,y),(w/2+R*math.cos(a), cy+R*math.sin(a))])
            P.append(arc(w/2+R*math.cos(a+pi/6)*.93, cy+R*math.sin(a+pi/6)*.93, R*.42, a+pi/6+pi*.62, a+pi/6+pi*1.38, 8))
        P.append(arc(w/2, cy, R, 0, 2*pi, 30))
        for s in (0, w):
            P.append([(s, cy), (w/2+(R if s else -R), cy)])
    for s, a in ((0,-pi/2),(w,pi/2)): P.append(arc(s, h/2, h*.17, a, a+pi, 18))
    P += [[(0,h*t),(w,h*t)] for t in (.40,.60)] + [[(w*t,h*.36),(w*t,h*.64)] for t in (.35,.65)] + [[(w/2,0),(w/2,h*.18-R)],[(w/2,h),(w/2,h*.82+R)]]
    P += [[(w*.05,0),(w*.05,h)],[(w*.95,0),(w*.95,h)]]
    return P
panes = []
for k, (a, b) in enumerate(wins):
    y0, y1 = D(a), D(b); n0, n1 = D(niches[k][0]), D(niches[k][1])
    box(f"sill{k}", (-.35,.045), (n0-.03, min(n1+.03,0)), (SILL,SILL+.04), "window", "shell", .008)
    ym = (y0+y1)/2; X = (-.31,-.12); XU = (-.34,-.20); XR = (-.30,-.128); XH = (-.33,-.208)   # rails sit just behind the posts
    for y in ((y0,y0+.10),(y1-.10,y1)): box(f"post{k}", X, y, (.975,1.86), "window", "shell", .010); box(f"upost{k}", XU, (y[0]-(.0),y[1]+.0), (1.98,2.96), "window", "shell", .014)
    box(f"mull{k}", X, (ym-.075,ym+.075), (.975,1.86), "window", "shell", .010); box(f"umull{k}", XU, (ym-.085,ym+.085), (1.98,2.96), "window", "shell", .014)
    box(f"rail{k}", XR, (y0,y1), (.975,1.05), "window", "shell", .008); box(f"transom{k}", (-.33,-.09), (y0-.01,y1+.01), (1.82,1.985), "window", "shell", .016)
    box(f"head{k}", XH, (y0,y1), (2.86,2.97), "window", "shell", .01)
    if n1 > y1+.02: plane(f"rec{k}", (-.21,n1,SILL),(-.21,y1,SILL),(-.21,y1,TOP),(-.21,n1,TOP))
    if k == 0: plane("recback", (-.33,0,SILL),(-.33,y1,SILL),(-.33,y1,TOP),(-.33,0,TOP))
    for s, (p, q) in enumerate(((y0+.10,ym-.075),(ym+.075,y1-.10))):
        w, h = q-p, .77
        for nm, z0, hh, gx in (("lo",1.05,.77,GX),("up",1.985,.875,-.275)):
            if nm == "lo":
                fr = .028
                for bx in (((p,p+fr),(z0,z0+hh)),((q-fr,q),(z0,z0+hh)),((p,q),(z0,z0+fr)),((p,q),(z0+hh-fr,z0+hh))): box(f"case{k}", (gx-.02,gx+.02), bx[0], bx[1], "window", "shell", .004)
                pts = [[(gx, p+fr+u*(w-2*fr)/1, z0+fr+v) for u, v in ((x/(w-2*fr), y) for x, y in pl)] for pl in lead_pattern(w-2*fr, hh-2*fr)]
                tube(f"lead{k}{s}", pts, .0032, "lead", "shell", 1)
            else:
                g = [[(gx,p+w*t,z0),(gx,p+w*t,z0+hh)] for t in (.25,.5,.75)] + [[(gx,p,z0+hh*t),(gx,q,z0+hh*t)] for t in (.14,.28,.42,.56,.70,.84)]
                tube(f"lead{k}{s}u", g, .0032, "lead", "shell", 1)
                tube(f"bars{k}{s}", [[(gx+.02,p,z0+hh*t),(gx+.02,q,z0+hh*t)] for t in (.14,.42,.70)], .006, "iron", "shell", 1)
            if k == 2 and nm == "lo":     # the painter's own window is shuttered below
                box(f"shutter{s}", (-.185,-.16), (p-.03,q+.03), (1.03,1.84), "window", "shell", .006)
                for zz in (1.16,1.66): box("batten", (-.16,-.14), (p-.02,q+.02), (zz,zz+.07), "window", "shell", .005)
            else: panes.append((gx, p, q, z0, z0+hh, k))

# ------------------------------------------------------------------ ceiling
box("wallplate", (-.36,.01), (BACK,0), (2.96,3.13), "beam", "shell", .012)
y = 5.545
while y > -.9: box("joist", (0,W), (max(D(y-.075),BACK),min(D(y+.075),0)), (2.985,3.13), "beam", "shell", .010); y -= .41
x = -.3
for i in range(9): box("ceil", (-.35,W), (BACK+i*.712,BACK+(i+1)*.712-.004), (3.12,3.14), "boards", "shell", 0, axis=0)
box("skirt", (W-.015,W), (BACK,D(3.30)), (0,.10), "window", "shell", .003); box("skirt", (W-.015,W), (D(4.52),0), (0,.10), "window", "shell", .003)

# door in the right wall
dy0, dy1 = D(3.42), D(4.40)
for bx in (((dy0-.11,dy0),(0,2.16)),((dy1,dy1+.11),(0,2.16)),((dy0-.12,dy1+.12),(2.06,2.17))): box("doorframe", (W-(.056 if bx[1][0] else .05),W), bx[0], bx[1], "window", "studio", .008)
for i in range(5): box("doorplank", (W-.035,W-.005), (dy0+i*.196+.002,dy0+(i+1)*.196-.002), (.01,2.06), "oak", "studio", .004, axis=2)
for z in (.35,1.72): box("doorbar", (W-.06,W-.034), (dy0+.05,dy1-.05), (z,z+.13), "oak", "studio", .006); box("hinge", (W-.066,W-.058), (dy0+.02,dy0+.62), (z+.045,z+.085), "iron", "studio", .002)
tube("latch", [[(W-.06,dy1-.12,1.08),(W-.10,dy1-.12,1.09),(W-.10,dy1-.12,1.19),(W-.06,dy1-.12,1.20)]], .007, "iron", "studio")

# ------------------------------------------------------------------ virginal
vx0, vx1, vy0, vy1 = .245, 2.125, D(4.98), D(5.50); G = "props"
vz0, vz1 = .905, 1.15
kx0, kx1 = 1.125, 1.825; t = .014; kd = .155     # keywell
box("v_bottom", (vx0,vx1), (vy0-.006,vy1), (vz0-.012,vz0+.012), "case", G, .004)
box("v_back", (vx0,vx1), (vy1-t,vy1), (vz0,vz1), "case", G, .002)
for x in ((vx0,vx0+t),(vx1-t,vx1)): box("v_side", x, (vy0,vy1), (vz0,vz1), "case", G, .002)
box("v_fl", (vx0+t,kx0), (vy0,vy0+t), (vz0+.012,vz1), "case", G, .002); box("v_fr", (kx1,vx1-t), (vy0,vy0+t), (vz0+.012,vz1), "case", G, .002)
box("v_well", (kx0-t,kx1+t), (vy0+kd,vy0+kd+t), (vz0+.012,vz1), "case", G, .002)
for x in (kx0-t, kx1): box("v_cheek", (x,x+t), (vy0,vy0+kd+t), (vz0+.012,vz1), "case", G, .002)
for a, b, yy in ((vx0-.006,kx0,vy0),(kx1,vx1+.006,vy0),(kx0-t,kx1+t,vy0+kd)): box("v_mold", (a,b), (yy-.008,yy+t+.004), (vz1-.004,vz1+.012), "ebony", G, .004)
box("v_mold2", (vx0-.006,vx1+.006), (vy0-.012,vy0+.002), (vz0-.012,vz0+.026), "ebony", G, .006)
def panel(n, x0, x1, y, z0, z1, m, face=-1, uv=((0,0),(1,0),(1,1),(0,1))): return quad(n, [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)], m, G, uv)
panel("v_p1", vx0+.022, kx0-.004, vy0-.0012, vz0+.032, vz1-.010, "v_front_left"); panel("v_p2", kx1+.006, vx1-.020, vy0-.0012, vz0+.032, vz1-.010, "v_front_right")
panel("v_p3", kx0+.001, kx1-.001, vy0+kd-.0012, vz0+.088, vz1-.008, "v_keywell")
quad("v_sb", [(vx0+t,vy0+kd+t,vz1-.055),(vx1-t,vy0+kd+t,vz1-.055),(vx1-t,vy1-t,vz1-.055),(vx0+t,vy1-t,vz1-.055)], "v_soundboard", G)
for x0, x1 in ((vx0+t,kx0-t),(kx1+t,vx1-t)): quad("v_sb2", [(x0,vy0+t,vz1-.055),(x1,vy0+t,vz1-.055),(x1,vy0+kd+t,vz1-.055),(x0,vy0+kd+t,vz1-.055)], "pine", G, ((0,.1),(.2,.1),(.2,.9),(0,.9)))
jr = box("v_jackrail", (-.40,.40), (-.018,.018), (0,.016), "oak", G, .003); place(jr, TR(1.42, vy0+.335, vz1-.004, .16))
strs = []
for i in range(45):
    y = vy0+kd+.05+i*(vy1-vy0-kd-.09)/44; strs.append([(vx0+.06+i*.004,y-.02,vz1-.040),(vx1-.06-i*.007,y,vz1-.040)])
tube("v_strings", strs, .0006, "string", G, 0)
br = box("v_bridge", (-.55,.55), (-.007,.007), (0,.016), "oak", G, .003); place(br, TR(.92, vy0+.36, vz1-.055, .12))
br = box("v_bridge2", (-.32,.32), (-.007,.007), (0,.016), "oak", G, .003); place(br, TR(1.78, vy0+.40, vz1-.055, .05))
# lid leaning on the wall, and the drop flap
Mlid = Matrix.Translation((0, vy1-.004, vz1+.012)) @ Matrix.Rotation(-.10, 4, "X")
lx0, lx1, lh = vx0-.012, vx1+.002, .57
place(box("v_lid", (lx0,lx1), (0,.016), (0,lh), "case", G, .003), Mlid)
place(quad("v_lidpaper", [(lx0+.055,-.0012,.052),(lx1-.055,-.0012,.052),(lx1-.055,-.0012,lh-.055),(lx0+.055,-.0012,lh-.055)], "v_lid", G), Mlid)
tube("v_cord", [[(vx0+.02,vy0+.12,vz1+.01),tuple(Mlid @ Vector((lx0+.045,0,lh*.62)))]], .0016, "fringe", G, 1)
Mfl = Matrix.Translation((0, vy0-.004, vz0-.014)) @ Matrix.Rotation(-.03, 4, "X")
place(box("v_flap", (vx0+.004,vx1-.004), (-.013,0), (-.225,0), "case", G, .003), Mfl)
place(quad("v_flappaper", [(vx0+.030,-.0145,-.200),(vx1-.030,-.0145,-.200),(vx1-.030,-.0145,-.028),(vx0+.030,-.0145,-.028)], "v_flap", G), Mfl)
# stand
for xx in (.585, 1.79):
    for yy in (vy0+.075, vy1-.075): leg("v_leg", xx, yy, 0, vz0-.012, .046, "dark", G, .15, .10)
    box("v_foot", (xx-.05,xx+.05), (vy0+.0,vy1-.0), (.0,.045), "dark", G, .012, axis=1)
    box("v_st", (xx-.022,xx+.022), (vy0+.09,vy1-.09), (.115,.175), "dark", G, .006)
box("v_stl", (.60,1.775), (vy0+.055,vy0+.095), (.105,.190), "dark", G, .008); box("v_rail", (.55,1.83), (vy0+.05,vy0+.10), (vz0-.09,vz0-.012), "dark", G, .005)
solid((vx0-.02,vx1+.02), (vy0-.03,0), "virginal")
# 45 keys with a short bottom octave: the key that looks like E plays C, and so on
names, midi = [], [36,41,43,45,47]+[48+12*o+s for o in range(3) for s in (0,2,4,5,7,9,11)]+[84]
kw = (kx1-kx0-.016)/len(midi); ky = vy0+.012; kz = vz0+.064
for i, n in enumerate(midi):
    x = kx0+.008+i*kw; box(f"key_{n}", (x+.0005,x+kw-.0005), (ky,vy0+kd+.004), (kz-.012,kz), "bone", "keys", .0012)["midi"] = n
sharps = {1:38, 2:40, 3:46}
for i, n in enumerate(midi):
    s = sharps.get(i) if i < 5 else (n+1 if n % 12 in (0,2,5,7,9) and n < 84 else None)
    if s: x = kx0+.008+(i+1)*kw; box(f"key_{s}", (x-.0058,x+.0058), (ky+.048,vy0+kd+.004), (kz-.006,kz+.010), "keyblack", "keys", .0018)["midi"] = s

# ------------------------------------------------------------------ mirror, picture
mw, mh, fw = .80, .80, .105; mxc = 1.545
Mm = Matrix.Translation((mxc, -.018, 1.712)) @ Matrix.Rotation(math.radians(17.5), 4, "X")
for bx in (((-mw/2,mw/2),(0,fw)),((-mw/2,mw/2),(mh-fw,mh)),((-mw/2,-mw/2+fw),(fw,mh-fw)),((mw/2-fw,mw/2),(fw,mh-fw))):
    place(box("m_frame", bx[0], (-.045,-.006), bx[1], "ebony", G, .010), Mm)
f2 = fw+.014
for bx in (((-mw/2+fw,mw/2-fw),(fw,f2)),((-mw/2+fw,mw/2-fw),(mh-f2,mh-fw)),((-mw/2+fw,-mw/2+f2),(f2,mh-f2)),((mw/2-f2,mw/2-fw),(f2,mh-f2))): place(box("m_slip", bx[0], (-.030,-.006), bx[1], "ebony", G, .004), Mm)
gl = quad("mirror_glass", [(-mw/2+f2,-.014,f2),(mw/2-f2,-.014,f2),(mw/2-f2,-.014,mh-f2),(-mw/2+f2,-.014,mh-f2)], "mirror", "mirror"); place(gl, Mm)
top = Mm @ Vector((0,-.02,mh)); tube("m_cord", [[tuple(top),(mxc,-.01,top.z+.045)]], .003, "fringe", G, 1)
lathe("m_hook", [(0,0),(.012,.002),(.008,.02),(.015,.035),(.017,.045),(.012,.058),(.006,.066),(0,.068)], "brass", G, 14, Matrix.Translation((mxc,-.03,top.z+.03)))
px0, px1, pz0, pz1, pf = 2.76, 4.42, 1.235, 2.64, .115
for bx in (((px0,px1),(pz0,pz0+pf)),((px0,px1),(pz1-pf,pz1)),((px0,px0+pf),(pz0+pf,pz1-pf)),((px1-pf,px1),(pz0+pf,pz1-pf))): box("p_frame", bx[0], (-.055,-.004), bx[1], "ebony", G, .012)
panel("p_paint", px0+pf, px1-pf, -.022, pz0+pf, pz1-pf, "charity", uv=((1,0),(0,0),(0,1),(1,1)))   # Vermeer shows it in reverse

# ------------------------------------------------------------------ table, carpet, jug
tx, ty, tz = (1.86,2.86), (D(2.46),D(3.34)), .845
box("t_top", tx, ty, (tz-.035,tz), "oak", G, .006); box("t_ap", (tx[0]+.05,tx[1]-.05), (ty[0]+.05,ty[1]-.05), (tz-.13,tz-.035), "oak", G, .004)
for x in (tx[0]+.09,tx[1]-.09):
    for y in (ty[0]+.09,ty[1]-.09): leg("t_leg", x, y, 0, tz-.03, .052, "oak", G, .13, .12)
    box("t_st", (x-.025,x+.025), (ty[0]+.09,ty[1]-.09), (.05,.12), "oak", G, .006)
solid((tx[0]-.10,tx[1]), (ty[0]-.15,ty[1]+.12), "table")
def carpet():
    sc = bpy.context.scene; cw, cl, nx, ny = 1.92, 3.00, 76, 120; x0, y0 = .88, (ty[0]+ty[1])/2-cl/2
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    g = [[bm.verts.new((x0+cw*i/nx, y0+cl*j/ny, tz+.012+.003*math.sin(i*.35+j*.13))) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
            for l, (u, v) in zip(f.loops, ((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uv].uv = (u/nx, v/ny)
    o = obj("carpet", bm, "carpet", G, True)
    tmp = []
    def col(ob, thick=.012):
        m = ob.modifiers.new("c", "COLLISION"); ob.collision.thickness_outer = thick; ob.collision.cloth_friction = 12; tmp.append(ob)
    a = box("_ct", tx, ty, (0,tz), "oak", G, .02); col(a); b = box("_cf", (-1,6), (BACK-1,2), (-.3,0), "oak", G, 0); col(b)
    # a heavy carpet does not slide: hold the part that lies flat on the table
    pin = o.vertex_groups.new(name="pin")
    pin.add([v.index for v in o.data.vertices if tx[0]+.03 < v.co.x and ty[0]+.05 < v.co.y < ty[1]-.05], 1, "REPLACE")
    c = o.modifiers.new("cloth", "CLOTH"); s = c.settings; s.vertex_group_mass = "pin"; s.pin_stiffness = 30; s.quality = 10; s.mass = .9; s.tension_stiffness = s.compression_stiffness = 40; s.shear_stiffness = 20; s.bending_stiffness = 9; s.air_damping = 2.0; s.bending_damping = 2
    c.collision_settings.distance_min = .008; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .010; c.collision_settings.collision_quality = 4
    c.point_cache.frame_start, c.point_cache.frame_end = 1, 110
    for f in range(1, 111): sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    for t in tmp: bpy.data.objects.remove(t)
    me.shade_smooth()
    fr = bmesh.new()      # knotted fringe on the two short ends
    for j, sgn in ((0,-1),(ny,1)):
        for i in range(nx*3):
            k = i/3; a = me.vertices[j*(nx+1)+int(k)].co; b = me.vertices[j*(nx+1)+min(int(k)+1,nx)].co; p = a.lerp(b, k-int(k))
            inn = me.vertices[(j-sgn)*(nx+1)+int(k)].co; dr = (a-inn).normalized(); L = rnd.uniform(.05,.09); q = p+dr*L*.5+Vector((rnd.uniform(-.008,.008),0,-.004)); e = p+dr*L+Vector((rnd.uniform(-.02,.02),rnd.uniform(-.01,.01),-.02))
            q.z, e.z = max(q.z,.006), max(e.z,.004); wv = (b-a).normalized()*.0022
            v = [fr.verts.new(c) for c in (p-wv,p+wv,q+wv,q-wv,e+wv*.6,e-wv*.6)]; fr.faces.new((v[0],v[1],v[2],v[3])); fr.faces.new((v[3],v[2],v[4],v[5]))
    f = obj("carpet_fringe", fr, "fringe", G); uv_box(f, .1)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .009; md.offset = 1
    o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear()
    return o
# the drop takes a while to simulate, so keep the result; pass "resim" to do it again
CACHE = os.path.join(HERE, "carpet.blend")
if os.path.exists(CACHE) and "resim" not in sys.argv:
    with bpy.data.libraries.load(CACHE) as (src, dst): dst.objects = src.objects
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(MATS["fringe" if "fringe" in o.name else "carpet"])
else:
    carpet(); bpy.data.libraries.write(CACHE, {bpy.data.objects["carpet"], bpy.data.objects["carpet_fringe"]})
jx, jy, jz = 2.21, D(2.87), tz+.030
lathe("tray", [(0,0),(.095,0),(.125,.004),(.158,.013),(.164,.014),(.167,.0165),(.165,.019),(.160,.0185),(.156,.0162),(.150,.0142),(.147,.0148),(.144,.0128),(.125,.0075),(.108,.005),(.100,.0062),(.096,.0045),(0,.004)], "dullsilver", G, 72, Matrix.Translation((jx,jy,jz-.004)))
lathe("jug", spline([(0,0),(.043,0),(.0465,.006),(.040,.015),(.043,.028),(.064,.060),(.0775,.092),(.0785,.112),(.069,.142),(.048,.170),(.0365,.190),(.034,.222),(.037,.240),(.034,.243),(.030,.225),(.0,.222)], 6, (1,14)), "faience", G, 72, Matrix.Translation((jx,jy,jz)))
lathe("jug_lid", [(.040,.238),(.041,.246),(.032,.254),(.012,.259),(.007,.268),(.009,.274),(0,.278)], "silver", G, 28, Matrix.Translation((jx,jy,jz)))
hd = spline([(.034,.215),(.062,.232),(.088,.222),(.098,.190),(.092,.158),(.074,.136)], 5); tube("jug_handle", [[(jx+a*.95,jy-a*.3,jz+b) for a, b in hd]], .0085, "faience", G, 6)

# ------------------------------------------------------------------ blue Spanish chair
def chair(M, g, bare=False):
    w, dp, sh, L = .49, .45, .455, []
    def B(*a, **k): L.append(box(*a, **k))
    for x in (-w/2+.022, w/2-.022):
        L.extend(leg("c_leg", x, -dp/2+.022, 0, sh-.03, .021, "oak", g, .15, .09))
        B("c_post", (x-.019,x+.019), (dp/2-.040,dp/2-.002), (0,1.02), "oak", g, .004)
        B("c_sst", (x-.012,x+.012), (-dp/2+.03,dp/2-.02), (.10,.135), "oak", g, .004); B("c_sst", (x-.012,x+.012), (-dp/2+.03,dp/2-.02), (.21,.24), "oak", g, .004)
        L.append(lathe("c_fin", [(.013,0),(.020,.006),(.012,.014),(.017,.026),(.022,.040),(.020,.055),(.024,.064),(.016,.080),(.007,.088),(0,.090)], "oak", g, 12, Matrix.Translation((x,dp/2-.021,1.02))))
    B("c_fst", (-w/2+.03,w/2-.03), (-dp/2+.010,-dp/2+.034), (.20,.255), "oak", g, .005); B("c_bst", (-w/2+.03,w/2-.03), (dp/2-.035,dp/2-.010), (.16,.20), "oak", g, .005)
    seat = box("c_seat", (-w/2,w/2), (-dp/2,dp/2-.045), (sh-.035,sh+.012), "blue", g, .016); L.append(seat)
    back = box("c_back", (-w/2+.002,w/2-.002), (dp/2-.052,dp/2-.030), (.63,1.01), "blue", g, .008); L.append(back)
    stud = lambda x, y, z, ax: L.append(lathe("c_stud", [(.0075,0),(.0065,.0025),(.004,.0042),(0,.005)], "brass", g, 8, Matrix.Translation((x,y,z)) @ (Matrix.Rotation(math.pi/2,4,"X") if ax == "y" else Matrix.Rotation(-math.pi/2 if ax == "l" else math.pi/2,4,"Y") if ax in "lr" else Matrix())))
    for i in range(9): x = -w/2+.022+i*(w-.044)/8; stud(x,-dp/2,sh-.008,"y"); [stud(x,dp/2-.052,z,"y") for z in (.652,.988)]
    for i in range(1,8): z = .652+i*.042; [stud(x,dp/2-.052,z,"y") for x in (-w/2+.022,w/2-.022)]
    for i in range(7): y = -dp/2+.02+i*.058; stud(-w/2,y,sh-.008,"l"); stud(w/2,y,sh-.008,"r")
    fr = bmesh.new()
    def fringe(a, b, z, n):
        for i in range(n):
            p = Vector(a).lerp(Vector(b), (i+rnd.random())/n); e = p+Vector((rnd.uniform(-.004,.004),rnd.uniform(-.004,.004),-rnd.uniform(.028,.045))); t = (Vector(b)-Vector(a)).normalized()*.0014
            fr.faces.new([fr.verts.new(c) for c in (p-t,p+t,e+t,e-t)])
    y = -dp/2; fringe((-w/2,y-.002,sh-.03),(w/2,y-.002,sh-.03),0,190); fringe((-w/2-.002,dp/2-.05,sh-.03),(-w/2-.002,y,sh-.03),0,160); fringe((w/2+.002,y,sh-.03),(w/2+.002,dp/2-.05,sh-.03),0,160); fringe((w/2,dp/2-.053,.635),(-w/2,dp/2-.053,.635),0,180)
    f = obj("c_fringe", fr, "blue", g); uv_box(f); L.append(f)
    for o in L: place(o, M)
# faces the way the painted seat edges run
ang = math.atan2(-.32, .47); chair(TR(1.695, D(3.72), 0, ang), G); solid((1.42,1.98), (D(3.42),D(4.05)), "chair")

# ------------------------------------------------------------------ bass viol
def viol(M, g):
    prof = [(0,0),(.006,.075),(.025,.135),(.06,.178),(.11,.200),(.17,.203),(.23,.186),(.28,.160),(.315,.138),(.33,.140),(.345,.122),(.38,.112),(.42,.116),(.45,.132),(.462,.150),(.475,.147),(.52,.152),(.56,.142),(.60,.112),(.635,.072),(.66,.040),(.675,.026)]; prof = spline(prof, 5, (13,18))
    L = []; out = [(w, s) for s, w in prof] + [(-w, s) for s, w in prof[::-1][:-1]]; out = out[1:] if out[0][0] == 0 else out; n = len(out)
    cx, cy = 0, .33; rib = .084
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); lv = [(1,0),(.985,.004),(.93,.007),(.80,.017),(.6,.028),(.35,.034),(.12,.036)]
    rings = [[bm.verts.new((x*k, cy+(y-cy)*k, rib+h)) for x, y in out] for k, h in lv]
    fs = [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for a, b in zip(rings,rings[1:]) for i in range(n)]+[bm.faces.new(rings[-1])]
    for f in fs:
        for l in f.loops: l[uv].uv = (l.vert.co.x/.7+.5, l.vert.co.y/.7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); L.append(obj("vi_top", bm, "viol", g, True))
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); a = [bm.verts.new((x*.975,cy+(y-cy)*.985,0)) for x, y in out]; b = [bm.verts.new((x*.975,cy+(y-cy)*.985,rib+.001)) for x, y in out]; s = 0
    for i in range(n):
        f = bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])); e = (a[i].co-a[(i+1)%n].co).length
        for l, t in zip(f.loops, ((0,s),(0,s+e),(rib,s+e),(rib,s))): l[uv].uv = (t[0]/.7+.2, t[1]/.7)
        s += e
    bm.faces.new(a[::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj("vi_ribs", bm, "viol", g, True); o.data.set_sharp_from_angle(angle=.7); L.append(o)
    L.append(tube("vi_purfling", [[(x*.955, cy+(y-cy)*.955, rib+.0066) for x, y in out+out[:1]]], .0011, "ebony", g, 1))
    c = lambda sx: [(sx*(.082+.022*math.sin(t*math.pi)), .235+.115*t, rib+.0305+.0035*math.sin(t*math.pi)) for t in [i/12 for i in range(13)]]
    L.append(tube("vi_holes", [c(1),c(-1)], .0038, "keyblack", g, 2))
    L.append(box("vi_neck", (-.017,.017), (.655,1.00), (rib+.002,rib+.030), "viol", g, .010, axis=1))
    fb = box("vi_board", (-.030,.030), (.43,1.0), (0,.012), "ebony", g, .004, axis=1); place(fb, Matrix.Translation((0,0,rib+.088-.052)) ); L.append(fb)
    L.append(box("vi_peg", (-.020,.020), (1.0,1.17), (rib-.02,rib+.028), "viol", g, .008, axis=1))
    L.append(lathe("vi_scroll", [(0,-.021),(.024,-.021),(.028,-.012),(.024,0),(.028,.012),(.024,.021),(0,.021)], "viol", g, 18, Matrix.Translation((0,1.185,rib-.002)) @ Matrix.Rotation(math.pi/2,4,"Y")))
    for i in range(6): sx = 1 if i % 2 else -1; L.append(lathe("vi_pegs", [(.004,0),(.004,.045),(.011,.050),(.012,.068),(.005,.076),(0,.077)], "ebony", g, 10, Matrix.Translation((0,1.03+i*.021,rib+.006)) @ Matrix.Rotation(sx*math.pi/2,4,"Y")))
    def slab(name, pts, t, m, R):
        bm = bmesh.new(); lo, hi = [[bm.verts.new((x,y,z)) for x, y in pts] for z in (0,t)]; bm.faces.new(lo[::-1]); bm.faces.new(hi); [bm.faces.new((lo[i],lo[(i+1)%len(pts)],hi[(i+1)%len(pts)],hi[i])) for i in range(len(pts))]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(name, bm, m, g); uv_box(o); place(o, R); L.append(o)
    half = [(0,.016),(.016,.013),(.026,0),(.052,0),(.053,.007),(.044,.016),(.047,.034),(.043,.052),(.030,.060),(.015,.0645),(0,.066)]   # a bridge stands on two feet and is arched on top
    slab("vi_bridge", half+[(-x,y) for x, y in half[::-1][1:-1]], .005, "pine", Matrix.Translation((0,.267,rib+.030)) @ Matrix.Rotation(math.pi/2, 4, "X"))
    slab("vi_tail", [(-.012,.015),(.012,.015),(.024,.10),(.031,.185),(.018,.192),(0,.194),(-.018,.192),(-.031,.185),(-.024,.10)], .008, "ebony", Matrix.Translation((0,0,rib+.052)))
    L.append(tube("vi_strings", [[(x*.7,.18,rib+.060),(x,.264,rib+.0965),(x*.55,1.0,rib+.054),(x*.4,1.07,rib+.024)] for x in [-.040+.016*i for i in range(6)]], .0009, "string", g, 1))
    L.append(tube("vi_frets", [[(-.031,1.0-.565*(1-2**(-k/12))*1.25,rib+.0495),(.031,1.0-.565*(1-2**(-k/12))*1.25,rib+.0495)] for k in range(1,8)], .0012, "fringe", g, 1))
    for o in L: place(o, M)
vb = Vector((1.055, D(3.44), 0)); ve = Vector((1.80, D(4.50), 0)); a = math.atan2(-(ve-vb).x, (ve-vb).y)
viol(TR(vb.x, vb.y, .004, a) @ Matrix.Rotation(.035, 4, "X"), G); solid((.80,1.42), (D(3.36),D(4.25)), "viol")
bow = [tube("bow", [[(0,0,0),(0,.35,.012),(0,.70,.004)]], .0045, "dark", G), tube("bow_hair", [[(0,.03,-.016),(0,.68,-.002)]], .0022, "bone", G, 0)]
for o in bow: place(o, Matrix.Translation((.93, D(3.50), .172)) @ Matrix.Rotation(-1.02, 4, "Z"))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "studio.py")).read())

# ------------------------------------------------------------------ the two people (meshes from Higgsfield, see README)
def person(name, x, d, turn, height, faces):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "assets", name, name+".glb")); new = [o for o in bpy.data.objects if o not in before]
    o = next(q for q in new if q.type == "MESH"); o.parent, mw = None, o.matrix_world.copy(); o.data.transform(mw); o.matrix_world = Matrix(); o.name = o.data.name = name; o["group"] = "people"
    for q in new:
        if q is not o: bpy.data.objects.remove(q)
    md = o.modifiers.new("d", "DECIMATE"); md.ratio = faces/len(o.data.polygons); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    zs = [v.co.z for v in me.vertices]; s = height/(max(zs)-min(zs)); me.transform(Matrix.Translation((x, D(d), 0)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((0,0,-min(zs))))
    me.uv_layers[0].name = "UVMap"; m = me.materials[0]; m.name = name
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE": n.image.name = name+"_"+("colour" if "diffuse" in n.image.name else "normal" if "normal" in n.image.name else "rough")
    r = .42 if name == "woman" else .46; solid((x-r,x+r), (D(d)-r,D(d)+r), name)
person("woman", 1.505, 4.70, math.pi+.06, 1.64, 100000); person("man", 2.44, 5.13, -math.pi*.30, 1.76, 100000)
json.dump({"colliders": colliders, "panes": panes, "room": [W, BACK, H]}, open(os.path.join(os.path.dirname(HERE), "src", "room.json"), "w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "room.blend"), compress=True)
print("BUILT", len(bpy.data.objects), "objects", sum(len(o.data.polygons) for o in bpy.data.objects), "faces")
