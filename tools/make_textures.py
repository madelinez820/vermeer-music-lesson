"""Flatten and clean the museum photos into textures for the instrument, carpet and floor.

Every letter on the lid is cut from the real 1622 Ruckers lid (Met 11.176.1);
the words are the ones Vermeer painted. The Ruckers lid has no C, so C is an O
with its right side taken away.
usage: make_textures.py SOURCES_DIR OUT_DIR
"""
import sys, os
import numpy as np, cv2
SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
rd = lambda p: cv2.imread(os.path.join(SRC, p))
def wr(n, im, q=93): cv2.imwrite(os.path.join(OUT, n), im, [cv2.IMWRITE_JPEG_QUALITY, q])
def flat(im, quad, w, h):
    M = cv2.getPerspectiveTransform(np.float32(quad), np.float32([[0,0],[w,0],[w,h],[0,h]]))
    return cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_CUBIC)

m = rd('refimg/505004_2.jpg')
# keyboard side, front and drop flap
wr('virginal_front_left.jpg',  flat(m, [(172,800),(841,797),(841,946),(176,942)], 2048, 456))
wr('virginal_keywell.jpg',     flat(m, [(853,784),(1536,784),(1534,906),(853,906)], 2048, 366))
wr('virginal_front_right.jpg', flat(m, [(1557,806),(1718,806),(1717,944),(1553,944)], 1024, 878))
wr('virginal_flap.jpg',        flat(m, [(191,1028),(1291,1028),(1291,1170),(180,1172)], 3072, 392))
# lid: blank out the words by borrowing bare wood, then set the new words
lid = flat(m, [(333,333),(1596,331),(1597,605),(335,606)], 3780, 820)
S = 3780/1263
def box(x0,x1,y0,y1): return [int((x0-333)*S), int((x1-333)*S), int((y0-332)*S), int((y1-332)*S)]
L1, L2 = (426,464), (470,506)
letters = {'O':(398,430,*L1),'M':(460,502,*L1),'N':(552,592,*L1),'I':(614,632,*L1),'S':(660,690,*L1),
           'R':(1016,1054,*L1),'T':(1180,1214,*L1),'V':(1264,1300,*L1),'L':(403,430,*L2),'A':(466,500,*L2),
           'D':(620,652,*L2),'E':(690,716,*L2)}
gray = cv2.cvtColor(lid, cv2.COLOR_BGR2GRAY).astype(np.float32)
bg = cv2.medianBlur(cv2.cvtColor(lid, cv2.COLOR_BGR2GRAY), 151).astype(np.float32)
ink = np.clip((bg-gray-22)/45, 0, 1)
stamps = {}
for k,(x0,x1,y0,y1) in letters.items():
    a,b,c,d = box(x0,x1,y0,y1); s = ink[c:d,a:b].copy()
    n,lab,st,_ = cv2.connectedComponentsWithStats((s>.25).astype(np.uint8))
    keep = np.isin(lab, [i for i in range(1,n) if st[i,4]>60]); s *= cv2.dilate(keep.astype(np.uint8), np.ones((3,3)))
    ys,xs = np.where(s>.3); stamps[k] = s[ys.min():ys.max()+1, xs.min():xs.max()+1]
o = stamps['O']; c = o.copy(); w = o.shape[1]
hh = np.arange(o.shape[0])/o.shape[0]; c[(hh>.24)&(hh<.76), int(w*.62):] = 0; stamps['C'] = c
a,b,c0,d0 = box(380,1545,418,512)
mask = np.zeros(lid.shape[:2], np.uint8); mask[c0:d0,a:b] = (cv2.dilate(ink[c0:d0,a:b], np.ones((9,9)))>.12)*255
lid = cv2.inpaint(lid, mask, 9, cv2.INPAINT_TELEA)
rng = np.random.default_rng(3); lid = np.clip(lid + (mask[...,None]>0)*rng.normal(0,5,lid.shape[:2])[...,None], 0, 255)
def line(words, yc, x0, x1):
    global lid
    seq = [ch for ch in words]; step = (x1-x0)/(len(seq)-1)
    for i,ch in enumerate(seq):
        if ch == ' ': continue
        if ch == '.':
            cv2.circle(lid, (int(x0+i*step), int(yc)), 8, (38,42,48), -1, cv2.LINE_AA); continue
        s = stamps[ch]; h,w = s.shape; x = int(x0+i*step-w/2); y = int(yc-h/2)
        reg = lid[y:y+h, x:x+w]; al = (s*.88)[...,None]
        lid[y:y+h, x:x+w] = reg*(1-al) + np.array([38,42,48])*al
line('MVSICA.LETITIAE.COMES', 340, 260, 3520)
line('MEDICINA.DOLORVM', 500, 420, 3360)
wr('virginal_lid.jpg', lid.astype(np.uint8))
sb = rd('refimg/505004_3.jpg'); wr('virginal_soundboard.jpg', cv2.resize(sb[330:3000, 0:3990], (2048,1370), interpolation=cv2.INTER_AREA))
# black japanned case paint: a bare patch of the real case
wr('virginal_case.jpg', cv2.resize(flat(m, [(300,620),(1620,620),(1620,655),(300,655)], 2048, 64), (2048,256)))

# carpet: straighten, lift, trim the grey ground
c = rd('refimg/445311_1.jpg')
g = np.abs(c.astype(int)-c[60:90,20:60].reshape(-1,3).mean(0)).sum(2)>45
ys,xs = np.where(cv2.morphologyEx(g.astype(np.uint8), cv2.MORPH_OPEN, np.ones((15,15)))); print('carpet', xs.min(),xs.max(),ys.min(),ys.max())
c = flat(c, [(172,168),(2160,168),(2132,3815),(196,3815)], 2048, 3712)
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]*=1.28; hsv[...,2]=255*(hsv[...,2]/255)**1.05
wr('carpet.jpg', cv2.cvtColor(np.clip(hsv,0,255).astype(np.uint8), cv2.COLOR_HSV2BGR), 90)

# floor: Vermeer's veins are bolder than any quarry's, so push the contrast
w = rd('../tmp/acg/Marble012/Marble012_2K-JPG_Color.jpg').astype(np.float32)/255
w = np.clip((w-.62)*1.9+.60, .06, .86); w *= np.array([.93,.985,1.0]); wr('marble_white.jpg', (w*255).astype(np.uint8))
k = rd('../tmp/acg/Marble006/Marble006_2K-JPG_Color.jpg').astype(np.float32)/255
k = k*.42+np.array([.095,.046,.030]); wr('marble_black.jpg', (k*255).astype(np.uint8))
for a,b in [('Marble012','marble_white'),('Marble006','marble_black')]:
    r = rd(f'../tmp/acg/{a}/{a}_2K-JPG_Roughness.jpg'); print(a, r.mean()/255)

d = rd('refimg/commons/delft.jpg'); wr('map_delft.jpg', cv2.resize(d, (2560, int(2560*d.shape[0]/d.shape[1])), interpolation=cv2.INTER_AREA), 88)
# the picture on the right wall, as dark and yellowed as Vermeer shows it
b = rd('refimg/commons/baburen.jpg'); b = cv2.resize(b, (1400, int(1400*b.shape[0]/b.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32)/255
wr('roman_charity.jpg', (np.clip(b**1.25*np.array([.42,.55,.66]),0,1)*255).astype(np.uint8))

# scanned plaster, wood and cloth, pulled to the painting's own colours
def tint(src, dst, rgb, contrast=1.0, sat=.5, q=88):
    a = cv2.imread(os.path.join(OUT, src)).astype(np.float32)/255
    lin = a**2.2; mean = lin.reshape(-1,3).mean(0); g = lin.mean(2, keepdims=True); gm = g.mean()
    rel = (lin/mean)*sat + (g/gm)*(1-sat); rel = np.clip(1+(rel-1)*contrast, .02, 4)
    wr(dst, (np.clip(rel*np.array(rgb[::-1]),0,1)**(1/2.2)*255).astype(np.uint8), q)
tint('painted_plaster_wall_Diffuse.jpg','plaster.jpg',(.72,.665,.545),1.35,.25)
tint('brown_planks_09_Diffuse.jpg','wood_beam.jpg',(.25,.145,.062),1.0,.9)
tint('brown_planks_09_Diffuse.jpg','wood_ceiling.jpg',(.15,.085,.04),1.0,.4)
tint('oak_veneer_01_Diffuse.jpg','wood_window.jpg',(.17,.098,.038),1.7,.8)
tint('oak_veneer_01_Diffuse.jpg','wood_dark.jpg',(.085,.047,.021),1.6,.5)
tint('oak_veneer_01_Diffuse.jpg','wood_oak.jpg',(.20,.100,.036),1.6,.9)
tint('oak_veneer_01_Diffuse.jpg','wood_viol.jpg',(.47,.23,.055),1.1,.6)
tint('oak_veneer_01_Diffuse.jpg','wood_pine.jpg',(.46,.33,.18),1.2,.6)
tint('black_oak_veneer_Diffuse.jpg','wood_ebony.jpg',(.016,.014,.013),1.4,.2)
tint('rough_linen_Diffuse.jpg','cloth_blue.jpg',(.072,.108,.205),1.6,.3)
tint('rough_linen_Diffuse.jpg','cloth_black.jpg',(.014,.013,.014),1.6,.1)
tint('rough_linen_Diffuse.jpg','cloth_canvas.jpg',(.42,.34,.23),1.8,.1)
# the canvas on the easel: the picture half made, brown underpainting with a few parts in colour
p = cv2.imread(os.path.join(OUT,'painting.jpg')).astype(np.float32)/255; h,w = p.shape[:2]
g = cv2.GaussianBlur(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), (0,0), 5)
g = np.clip(g + (cv2.cvtColor(p, cv2.COLOR_BGR2GRAY)-g)*.35, 0, 1)[...,None]
under = (1-g)*np.array([.07,.12,.19]) + g*np.array([.52,.68,.80])
yy,xx = np.mgrid[0:h,0:w]; f = lambda cx,cy,rx,ry: np.clip(1.6-1.6*(((xx/w-cx)/rx)**2+((yy/h-cy)/ry)**2),0,1)
mask = np.clip(f(.42,.17,.32,.13)+f(.36,.42,.16,.13)+f(.10,.33,.16,.26),0,1)
mask = cv2.GaussianBlur((mask*(.75+.25*np.sin(yy/9+3*np.sin(xx/70)))).astype(np.float32),(0,0),6)[...,None]
wr('unfinished.jpg', (np.clip(under*(1-mask)+p*mask,0,1)*255).astype(np.uint8))

# the weave laid over the figures' clothes: brightness in red, slope in green and blue
g = cv2.cvtColor(cv2.imread(os.path.join(OUT, 'rough_linen_Diffuse.jpg')), cv2.COLOR_BGR2GRAY).astype(np.float32); n = cv2.imread(os.path.join(OUT, 'rough_linen_nor_gl.jpg')); g = g/cv2.blur(g, (301,301), borderType=cv2.BORDER_REFLECT)
lo, hi = np.percentile(g, [1, 99]); w3 = np.dstack([n[...,1], n[...,2], np.clip((g-lo)/(hi-lo), 0, 1)*255]).astype(np.uint8)   # B: slope y, G: slope x, R: brightness
cv2.imwrite(os.path.join(os.path.dirname(OUT.rstrip('/')), '..', 'public', 'room', 'weave.jpg'), cv2.resize(w3, (1024, 1024), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
