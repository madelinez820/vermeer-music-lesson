# The painter's half. What stands here comes from the inventory of this room made in February 1676:
# two Spanish chairs, two easels, three palettes, six panels, ten canvases, three bundles of prints,
# a reading desk, an oak pull table, a cupboard with drawers, "here and there some rummage".
S = "studio"
# ---- the dark cubicle (theory, not record): front board at the eye, room wall as the screen
bx0, bx1, bz = .70, 2.26, 2.16; lens = (1.346, 1.0592)
n = 6; bw = (bx1-bx0)/n
for i in range(n):
    b = box(f"booth_front{i}", (bx0+i*bw+.0008,bx0+(i+1)*bw-.0008), (D(-.022),D(0)), (.0,bz), "dark", S, .003, axis=2)
    if bx0+i*bw < lens[0]+.04 and bx0+(i+1)*bw > lens[0]-.04:
        cy = lathe("_cut", [(0,-.1),(.030,-.1),(.030,.1),(0,.1)], "dark", S, 32, Matrix.Translation((lens[0],D(-.01),lens[1])) @ Matrix.Rotation(math.pi/2,4,"X")); cut(b, cy); uv_box(b, axis=2)
for z in (.22,1.72): box("booth_bat", (bx0+.02,bx1-.02), (D(-.046),D(-.022)), (z,z+.09), "dark", S, .004)
for i in range(3): box("booth_side", (bx0-.02,bx0), (BACK+i*.253,BACK+(i+1)*.253-.002), (0,bz), "dark", S, .003, axis=2)
box("booth_roof", (bx0-.03,bx1+.03), (BACK,D(.02)), (bz,bz+.022), "dark", S, .003); box("booth_post", (bx1-.05,bx1), (D(-.075),D(-.022)), (0,bz), "dark", S, .004)
Mr = Matrix.Translation((lens[0],D(0),lens[1])) @ Matrix.Rotation(math.pi/2,4,"X")
lathe("lens_ring", [(.026,-.012),(.026,.030),(.034,.032),(.036,.024),(.036,.006),(.050,.004),(.052,0),(.052,-.002)], "brass", S, 40, Mr)
# curtain on an iron rail, drawn back to leave a way in
tube("rail", [[(bx1+.02,D(-.02),2.08),(bx1+.02,BACK+.02,2.08)]], .008, "iron", S)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); nu, nv = 70, 16; g = []
for j in range(nv+1):
    v = j/nv; row = []
    for i in range(nu+1):
        u = i/nu; sp = .20+.05*(1-v); row.append(bm.verts.new((bx1+.02+math.sin(u*math.pi*13)*(.030+.012*(1-v))+.008*math.sin(u*9+v*5), D(-.045)-u*sp, .02+v*2.05)))
    g.append(row)
for j in range(nv):
    for i in range(nu):
        f = bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
        for l, (a, b) in zip(f.loops, ((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uvl].uv = (a/nu*2.4, b/nv*4)
obj("curtain", bm, "blackcloth", S, True)
solid((bx0-.03,bx1), (D(-.05),D(.03)), "booth front"); solid((bx0-.06,bx0+.02), (BACK,D(0)), "booth side"); solid((bx1-.02,bx1+.08), (D(-.30),D(.03)), "curtain")
# ---- easels
def easel(M, g, cv=None, cw=.645, ch=.733, shelf=.78, img=True):
    L = []; t = math.radians(9)
    T = Matrix.Rotation(-t, 4, "X")
    def bar(a, b, r, m="pine"):
        a, b = Vector(a), Vector(b); o = box("e_bar", (-r,r), (-r*.7,r*.7), (0,(b-a).length), m, g, .004, axis=2); q = (b-a).to_track_quat("Z","Y").to_matrix().to_4x4(); place(o, Matrix.Translation(a) @ q); L.append(o)
    top = T @ Vector((0,0,1.95))
    for sx in (-1,1): bar((sx*.36,0,0), (sx*.07,top.y,top.z), .020)
    bar((0,.72,0), (0,top.y+.02,top.z-.12), .018)
    p = lambda z, o=0: T @ Vector((0,o,z))
    for z, w in ((.42,.31),(1.55,.14)): a = p(z,-.018); bar((-w,a.y,a.z),(w,a.y,a.z),.016)
    s = p(shelf,-.05); L.append(box("e_shelf", (-.36,.36), (s.y-.035,s.y+.045), (s.z-.03,s.z), "pine", g, .004))
    for sx in (-.2,.2): L.append(lathe("e_peg", [(.008,0),(.008,.07),(.012,.075),(0,.085)], "dark", g, 10, Matrix.Translation((sx,s.y-.03,s.z-.045)) @ Matrix.Rotation(math.pi/2,4,"X")))
    if cv:
        C = Matrix.Translation((0,s.y+.002,s.z)) @ T
        c = box("e_canvas", (-cw/2,cw/2), (0,.022), (0,ch), "canvas", g, .003); q = quad("e_paint", [(-cw/2+.002,-.0012,.002),(cw/2-.002,-.0012,.002),(cw/2-.002,-.0012,ch-.002),(-cw/2+.002,-.0012,ch-.002)], cv, g)
        for o in (c,q): place(o, C); L.append(o)
    for o in L: place(o, M)
easel(TR(3.36, D(.42), 0, math.pi-.62), S, "unfinished"); solid((2.96,3.76), (D(0),D(.72)), "easel")
easel(TR(4.86, D(-.42), 0, math.pi/2+2.2), S, "ground", .53, .46)
# ---- second Spanish chair, stool with palette
chair(TR(2.60, D(1.22), 0, .55), S); solid((2.33,2.87), (D(.95),D(1.5)), "chair 2")
# ---- ten canvases and six panels against the back wall
for i in range(10):
    w, h = rnd.choice([(.45,.40),(.51,.46),(.645,.733),(.53,.47),(.72,.65)]); x = 2.93+.09*(i%5)+(.75 if i > 4 else 0); k = i % 5
    M = Matrix.Translation((x, BACK+.055+.038*k, 0)) @ Matrix.Rotation(-.10-.012*k, 4, "X") @ Matrix.Rotation(rnd.uniform(-.05,.05), 4, "Z")
    M = Matrix.Translation((x, BACK+.14+.040*k, 0)) @ Matrix.Rotation(.13+.012*k, 4, "X").inverted() @ Matrix.Rotation(rnd.uniform(-.03,.03), 4, "Y")
    for o in [box("cv", (0,w), (-.004,0), (0,h), "canvas", S, 0)]+[box("cvs", a, (0,.018), b, "pine", S, .002) for a, b in (((0,w),(0,.035)),((0,w),(h-.035,h)),((0,.035),(.035,h-.035)),((w-.035,w),(.035,h-.035)))]: place(o, M)
for i in range(6): place(box("panel", (0,.23), (0,.007), (0,.30), "oak", S, .001), Matrix.Translation((4.20+.012*i, BACK+.05+.02*i, 0)) @ Matrix.Rotation(-.16, 4, "X"))
solid((2.9,4.55), (BACK,BACK+.36), "canvases")
# ---- oak pull table under the window side of the right wall, where the colours are ground
gx, gy, gz = (4.46,5.10), (D(.55),D(1.75)), .76
box("g_top", gx, gy, (gz-.032,gz), "oak", S, .006); box("g_top2", (gx[0]+.03,gx[1]-.03), (gy[0]+.03,gy[1]-.03), (gz-.066,gz-.034), "oak", S, .004); box("g_ap", (gx[0]+.05,gx[1]-.05), (gy[0]+.05,gy[1]-.05), (gz-.17,gz-.066), "oak", S, .004)
for x in (gx[0]+.075,gx[1]-.075):
    for y in (gy[0]+.075,gy[1]-.075): leg("g_leg", x, y, 0, gz-.07, .046, "oak", S, .13, .11)
    box("g_st", (x-.022,x+.022), (gy[0]+.08,gy[1]-.08), (.05,.11), "oak", S, .005)
solid((gx[0]-.02,W), (gy[0]-.02,gy[1]+.02), "grinding table")
box("slab", (4.52,4.94), (D(.72),D(1.18)), (gz,gz+.032), "stone", S, .006)
lathe("muller", [(0,0),(.036,0),(.038,.006),(.034,.030),(.026,.062),(.030,.090),(.026,.108),(0,.114)], "stone", S, 24, Matrix.Translation((4.80,D(.93),gz+.033)))
def heap(x, y, z, r, h, p):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    from mathutils import noise
    for v in bm.verts:
        c = v.co.copy(); q = math.hypot(c.x,c.y); n = noise.noise(c*2.3+Vector((x*9,y*7,0)))*.22+noise.noise(c*9)*.07
        v.co = Vector((c.x*r*(1+n), c.y*r*(1+n), max(0,c.z)**.8*h*(1-.55*q)*(1+n)))
    o = obj("heap", bm, p, S, True); place(o, Matrix.Translation((x,y,z)))
heap(4.66, D(.90), gz+.032, .062, .040, "p_ultramarine")
def dish(x, y, p, r=.05, m="faience"):
    lathe("dish", [(0,0),(r*.5,0),(r*.55,.004),(r*.9,.018),(r,.030),(r*.94,.031),(r*.82,.018),(r*.45,.008),(0,.007)], m, S, 28, Matrix.Translation((x,y,gz))); heap(x, y, gz+.010, r*.66, .024, p)
for i, p in enumerate(("p_leadtin","p_vermilion","p_leadwhite","p_ochre","p_boneblack")): dish(4.60+.13*(i%3)+rnd.uniform(-.01,.01), D(1.30+.14*(i//3)), p, .046+.006*(i%2))
for i, (x, dd, s) in enumerate(((4.98,.64,1.0),(4.92,1.62,1.25),(5.02,1.56,.9),(4.80,1.66,.8))): lathe("jar", [(0,0),(.030*s,0),(.036*s,.02*s),(.038*s,.06*s),(.030*s,.085*s),(.026*s,.092*s),(.030*s,.102*s),(.027*s,.103*s),(.022*s,.09*s),(0,.088*s)], ("faience","oak","faience","bone")[i], S, 24, Matrix.Translation((x,D(dd),gz)))
for i in range(9):
    a = rnd.uniform(0,6.28); r = .012; tip = (4.92+math.cos(a)*.05, D(1.62)+math.sin(a)*.05, gz+.30+rnd.uniform(-.03,.04)); tube("brush", [[(4.92+math.cos(a)*r,D(1.62)+math.sin(a)*r,gz+.02),tip]], .0028, "pine", S, 1)
# ---- palettes: one on the chair, one on the table, one hung up
def palette(M, g=S):
    pts = [(math.cos(a)*(.165+.012*math.cos(2*a)), math.sin(a)*.118) for a in [2*math.pi*i/48 for i in range(48)]]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x,y,0)) for x, y in pts]); e = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [q for q in e["geom"] if isinstance(q, bmesh.types.BMVert)]: v.co.z += .006
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj("palette", bm, "oak", g); uv_box(o)
    cut(o, lathe("_c", [(0,-.1),(.014,-.1),(.014,.1),(0,.1)], "oak", g, 20, Matrix.Translation((.105,.035,0)))); L = [o]
    for i, k in enumerate(("leadwhite","leadtin","ochre","vermilion","ultramarine","boneblack")):
        a = 1.15+i*.36; bpy.context.view_layer.update(); n0 = len(bpy.data.objects); heap(math.cos(a)*.125, math.sin(a)*.085, .006, .013, .008, "p_"+k); L.append(bpy.data.objects[-1] if False else [q for q in bpy.context.scene.collection.objects if q.name.startswith("heap")][-1])
    for q in L: place(q, M)
palette(TR(2.60, D(1.20), .470, .9)); palette(TR(4.70, D(1.02), gz+.034, 2.1) @ Matrix.Translation((.0,.0,0)) if False else TR(4.68, D(.66), gz, .4))
palette(Matrix.Translation((W-.012, D(1.52), 1.62)) @ Matrix.Rotation(-math.pi/2, 4, "Y") @ Matrix.Rotation(.2, 4, "Z"))
# mahlstick: "a cane with an ivory knob on it"
tube("mahlstick", [[(3.20,D(1.34),.02),(3.39,D(.62),1.06)]], .007, "dark", S); lathe("knob", [(0,0),(.012,.004),(.016,.014),(.012,.025),(0,.029)], "bone", S, 14, Matrix.Translation((3.392,D(.612),1.055)))
# ---- map of Delft, on its rollers
my0, my1, mz0, mz1 = D(3.18), D(1.88), 1.34, 2.36
quad("map", [(W-.012,my0,mz0),(W-.012,my1,mz0),(W-.012,my1,mz1),(W-.012,my0,mz1)], "map", S, uv=((1,0),(0,0),(0,1),(1,1)))
for z in (mz0,mz1): tube("map_roll", [[(W-.016,my1-.05,z),(W-.016,my0+.05,z)]], .013, "ebony", S)
# ---- cupboard with drawers under the map
cx, cy = (4.74,5.19), (D(2.02),D(3.06))
box("cu_body", cx, cy, (.10,.90), "oak", S, .004); box("cu_top", (cx[0]-.025,cx[1]), (cy[0]-.025,cy[1]+.025), (.90,.93), "oak", S, .008); box("cu_base", (cx[0]-.015,cx[1]), (cy[0]-.015,cy[1]+.015), (.05,.12), "oak", S, .006)
for y in (cy[0]+.06,cy[1]-.06): lathe("cu_foot", [(0,0),(.035,0),(.045,.02),(.035,.05),(0,.05)], "ebony", S, 18, Matrix.Translation((cx[0]+.05,y,0)))
for r in range(3):
    for c in range(2):
        y0 = cy[0]+.03+c*.495; box("cu_dr", (cx[0]-.012,cx[0]+.01), (y0,y0+.485), (.145+r*.25,.145+r*.25+.23), "oak", S, .008, axis=1); box("cu_in", (cx[0]-.016,cx[0]), (y0+.05,y0+.435), (.185+r*.25,.185+r*.25+.15), "dark", S, .005, axis=1)
        lathe("cu_kn", [(.004,0),(.005,.010),(.012,.016),(.012,.022),(0,.027)], "brass", S, 14, Matrix.Translation((cx[0]-.016,y0+.2425,.26+r*.25)) @ Matrix.Rotation(-math.pi/2,4,"Y"))
solid((cx[0]-.05,W), (cy[0]-.03,cy[1]+.03), "cupboard")
# three bundles of prints on the cupboard
for i, (yy, zz, a) in enumerate(((2.27,.930,.1),(2.31,.972,-.25),(2.29,1.015,.12))):
    M = TR(4.95, D(yy), zz, a)
    for k in range(7): place(box("print", (-.14+rnd.uniform(-.006,.006),.14), (-.19,.19+rnd.uniform(-.008,.008)), (k*.006,k*.006+.0055), "paper", S, 0), M)
    for o in (tube("tie", [[(-.142,0,-.0),(-.142,0,.043),(.142,0,.043),(.142,0,0)]], .0016, "fringe", S, 1), tube("tie", [[(0,-.192,0),(0,-.192,.043),(0,.194,.043),(0,.194,0)]], .0016, "fringe", S, 1)): place(o, M)

# ---- the little reading desk, with a book of blank leaves open on it
L = []; bm = bmesh.new(); hw = .21
pr = [(-.15,0),(.17,0),(.17,.17),(-.15,.05)]; vs = [[bm.verts.new((x,y,z)) for x, z in pr] for y in (-hw,hw)]
bm.faces.new(vs[0]); bm.faces.new(vs[1][::-1])
for i in range(4): bm.faces.new((vs[0][i],vs[1][i],vs[1][(i+1)%4],vs[0][(i+1)%4]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj("reading_desk", bm, "dark", S); uv_box(o, axis=1); L.append(o); Ms = Matrix.Translation((0,0,.108)) @ Matrix.Rotation(-math.atan2(.12,.32), 4, "Y")
o = box("rd_lip", (-.165,-.150), (-hw,hw), (-.01,.022), "dark", S, .003, axis=1); place(o, Ms); L.append(o)
for sgn in (-1,1):
    bm = bmesh.new(); n = 12; g = [[bm.verts.new((x, sgn*.155*i/n, .006+.020*math.sin(math.pi*min(1,i/n*1.15))**.7*(1-.35*i/n))) for i in range(n+1)] for x in (-.13,.10)]
    for i in range(n): bm.faces.new((g[0][i],g[0][i+1],g[1][i+1],g[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj("leaves", bm, "paper", S, True); uv_box(o); md = o.modifiers.new("s","SOLIDIFY"); md.thickness = -.010; o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); place(o, Ms); L.append(o)
for o in L: place(o, TR(4.94, D(2.80), .93, .04))
