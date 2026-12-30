"""Where was Vermeer's eye? Work it out from the floor tiles.

The floor is a grid of squares laid on the diagonal. We know they are square,
so the way they shrink in the picture fixes the lens, the eye height and the
distance. Corner positions were read by hand from the public domain scan
(4356 x 5014 px). One unit = one tile diagonal.
"""
import json, sys
import numpy as np
from scipy.optimize import least_squares

W, H = 4356, 5014
DIAGONAL_M = 0.3913            # Garcia-Salgado 2009: tile side 27.67 cm
CANVAS_M = (0.645, 0.733)

# (tile column, tile row): {corner: pixel in the 1800 px wide floor crop}
S, Y0 = W / 1800, 3114
TILES = {
    (0, 0):  dict(l=(228, 411), r=(505, 408), t=(410, 361), b=(320, 466)),
    (1, -1): dict(l=(424, 528), r=(751, 527), t=(622, 464), b=(550, 605)),
    (2, 0):  dict(l=(803, 408), t=(950, 361), b=(934, 465)),
    (1, 1):  dict(l=(581, 316), r=(828, 317), t=(730, 279), b=(685, 357)),
    (0, 2):  dict(l=(402, 243), r=(623, 242), t=(535, 213), b=(470, 278)),
    (0, -2): dict(r=(306, 695), t=(188, 606)),
    (2, -2): dict(l=(700, 693), t=(902, 606)),
    (0, 4):  dict(l=(530, 139), r=(698, 138), t=(635, 116), b=(592, 160)),
    (1, 3):  dict(l=(671, 186), b=(762, 213)),
    (1, 5):  dict(l=(748, 97), t=(822, 81), b=(792, 113)),
    (0, 6):  dict(l=(612, 60), t=(692, 46), b=(664, 75)),
}
OFF = dict(l=(-.5, 0), r=(.5, 0), t=(0, .5), b=(0, -.5))

world, pix = [], []
for (i, j), corners in TILES.items():
    for c, (px, py) in corners.items():
        world.append((i + OFF[c][0], j + OFF[c][1]))
        pix.append((px * S, py * S + Y0))
world, pix = np.array(world, float), np.array(pix)

def project(p, w):
    f, u0, v0, xc, zc, h = p
    d = w[:, 1] - zc
    return np.c_[u0 + f * (w[:, 0] - xc) / d, v0 + f * h / d]

# u0 and xc trade off against each other only if the wall is not square to us;
# it is, so the vanishing point (u0, v0) is well fixed.
fit = least_squares(lambda p: (project(p, world) - pix).ravel(),
                    [4000, 2700, 2100, 2, -8, 2.8], loss="soft_l1", f_scale=8,
                    x_scale=[1000, 1000, 1000, 1, 1, 1])
f, u0, v0, xc, zc, h = fit.x
err = np.linalg.norm(project(fit.x, world) - pix, axis=1)
d = DIAGONAL_M
LEFT, REAR = -1.0, 7.0         # walls: half tiles start in the far left corner
out = dict(
    f_px=f, vp_px=[u0, v0], image_px=[W, H],
    eye_height_m=h * d,
    eye_from_left_wall_m=(xc - LEFT) * d,
    eye_from_rear_wall_m=(REAR - zc) * d,
    fov_deg=[float(np.degrees(np.arctan(u0 / f) + np.arctan((W - u0) / f))),
             float(np.degrees(np.arctan(v0 / f) + np.arctan((H - v0) / f)))],
    canvas_distance_m=f / W * CANVAS_M[0],
    mean_error_px=float(err.mean()), max_error_px=float(err.max()),
)
print(json.dumps(out, indent=2))
if len(sys.argv) > 1:
    json.dump(out, open(sys.argv[1], "w"), indent=2)
