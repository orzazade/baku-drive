"""Pictures of the SOFAZ Tower: standing views, and the spots where three photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <SofazTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
The names p_* are photographs."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(90 - compass - 29.6); return ((cos(a), sin(a), high), strong, colour, ev)
GAME, DULL, EVENING, MORNING = sun(238, 33, 12., (1, .98, .95)), sun(200, 45, 3.), sun(285, 8, 1.2, (1, .8, .6), -.9), sun(150, 35, 12.)
def shot(c, size, light):
    """A solved camera; its last number says how far the lens was shifted up, so the picture is cut from a taller one."""
    x, y, z, yaw, pitch, roll, f, up = c; up = max(0, round(up)); return ((x, y, z, yaw, pitch, roll, float(np.exp(f))), (size[0], size[1] + 2*up), (0, 0, *size), light)
EYES = [(-70., -84.), (62., -88.), (-58.4, -102.9), (70., -75.)]          # no trees in front of these
V = {
    'street': eye((-34., -72., 1.7), (0., -2., 52.), 84, (1200, 1700), GAME),
    'door': eye((-9., -43., 1.7), (0., -29., 5.2), 74, (1500, 1200), GAME),
    'corner': eye((62., -88., 1.7), (0., 0., 58.), 66, (1200, 1700), GAME),
    'back': eye((-75., 85., 6.), (0., 0., 58.), 66, (1200, 1700), GAME),
    'above': eye((-95., -120., 175.), (0., 0., 62.), 48, (1300, 1300), GAME),
    'top': eye((-60., -60., 128.), (0., 0., 104.), 44, (1500, 1100), GAME),
    'far': eye((-900., -78., 2.), (0., 0., 62.), 12, (1500, 1300), GAME),
    # as photographed
    'p_east': shot((392.9653, -95.514, .6793, -1.34, .0853, .0088, 8.0077, 564.8222), (1800, 2464), DULL),
    'p_west': shot((-58.3907, -102.8835, 1.2569, 1.1895, .0211, -.0125, 7.1945, 452.7357), (1800, 1314), EVENING),
    'p_corner': eye((66., -92., 1.7), (0., -2., 56.), 62, (512*2, 900*2), MORNING),
    'p_door': eye((26., -72., 1.7), (0., 0., 47.), 60, (639*2, 960*2), MORNING),
}


def ground(plain):
    """A stand-in for the city, for the glass to mirror: the avenue, the drive, lawns, trees, the neighbours."""
    import bpy
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    def flat(x0, x1, y0, y1, z, m): mesh('flat', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)
    earth, tar, pave, lawn, line = plain('earth', (.16, .145, .115), .9), plain('tar', (.060, .060, .063), .8), plain('site', (.30, .295, .28), .8), plain('lawn', (.055, .078, .030), .95), plain('line', (.6, .6, .58), .7)
    flat(-3000, 3000, -3000, 3000, -.04, earth); flat(-46, 48, -53, 62, -.03, pave); flat(-3000, 3000, -103, -57, -.02, tar); flat(-3000, 3000, -57, -53, -.015, pave); flat(-3000, 3000, -80.6, -79., .1, pave); flat(-28, 36, -45, -39.5, -.02, tar); flat(-24, 30, -52.5, -46.5, -.01, lawn); flat(8.5, 34, -38.5, -30, -.01, lawn); flat(-34, -9, -38.5, -30, -.01, lawn); flat(30, 44, -28, 40, -.01, lawn)
    for y in (-61, -64.6, -68.2, -71.8, -75.4, -84.4, -88, -91.6, -95.2):
        for x in range(-60, 60): flat(x*9, x*9 + 3.4, y, y + .14, -.01, line)
    r = np.random.default_rng(7); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.45, .39, .30), (.52, .47, .39), (.34, .29, .24), (.42, .42, .41)))] + [plain('tree', (.030, .046, .020), .95), plain('glass', (.10, .13, .15), .08)]; Q = [[] for _ in M]
    for _ in range(1400):
        p = np.array([r.uniform(-1500, 1500), r.uniform(-1300, 1500)]); tree = r.random() < .35; low = tree or r.random() < .8
        if (-125 < p[1] < -30) or (abs(p[0]) < 130 and -60 < p[1] < 130) or (p[1] < 0 and p[1] > -190 and -200 < p[0] < 420): continue
        w, l, t = (r.uniform(6, 20), r.uniform(6, 20), r.uniform(5, 9)) if tree else (r.uniform(12, 26), r.uniform(18, 60), r.uniform(5, 14) if low else r.choice([36, 45, 54])); Q[4 if tree else r.integers(4)].append((*p, w, l, t, r.uniform(0, 3)))
    for x in np.arange(-900, 900, 9.):
        for y in (-50.5, -110.):
            if not (-75 < x < 75 and y > -60) and r.random() < .8 and all(np.hypot(x - c[0], y - c[1]) > 40 for c in EYES): Q[4].append((x + r.uniform(-2, 2), y, r.uniform(3, 6), r.uniform(3, 6), r.uniform(5, 10), r.uniform(0, 3)))
    Q[5] += [(146, 12, 46, 40, 157, .3), (-200, 10, 34, 34, 200, 0.), (92, -150, 46, 17, 104, 0.)]; Q[1] += [(-90, 30, 40, 30, 9, 0.), (70, 95, 60, 24, 12, 0.)]
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
