"""Pictures of the Central Bank: standing views, and the spots where five photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CBATower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
Eyes are given in the axes of the site plan (shape.py). The names p_* are photographs."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(90 - compass + shape.TURN); return ((cos(a), sin(a), high), strong, colour, ev)
GAME, NOON, DULL, EVENING = sun(238, 33, 12., (1, .98, .95)), sun(215, 62), sun(200, 45, 1.2, (1, 1, 1), -1.0), sun(285, 8, 1.2, (1, .8, .6), -.9)
def at(p): x, y, _ = shape.to_model((p[0], p[1], 0.)); return (float(x), float(y), p[2])
def look(a, b, wide, size, light): return eye(at(a), at(b), wide, size, light)
def shot(c, size, light):
    """A solved camera; its last number says how far the lens was shifted up, so the picture is cut from a taller one."""
    x, y, z, yaw, pitch, roll, f, up = c; up = max(0, round(up)); return ((*at((x, y, z)), yaw - radians(shape.SPIN), pitch, roll, float(np.exp(f))), (size[0], size[1] + 2*up), (0, 0, *size), light)
EYES = [(-46., -84.), (78., -90.), (-198., -105.), (72., -107.), (239., -102.)]          # no trees in front of these
V = {
    'street': look((-46., -84., 1.7), (-6., -12., 66.), 88, (1200, 1700), GAME),
    'door': look((-23., -40., 1.7), (-10., -25., 7.), 82, (1500, 1200), GAME),
    'corner': look((78., -90., 1.7), (2., -4., 66.), 74, (1200, 1700), GAME),
    'back': look((-70., 105., 9.), (0., 5., 66.), 74, (1200, 1700), GAME),
    'portal': look((-13., -46., 1.7), (-10.5, -26., 11.), 78, (1200, 1500), GAME),
    'above': look((-190., -190., 210.), (4., 14., 50.), 46, (1500, 1300), GAME),
    'far': look((-900., -78., 2.), (-20., -10., 80.), 16, (1500, 1300), GAME),
    # as photographed
    'p_west': shot((-203.9254, -108.2550, 0.7684, 1.1947, 0.0173, -0.0117, 7.1988, 449.1806), (1800, 1314), EVENING),
    'p_south': shot((72.9781, -106.2006, 1.1553, -0.7046, 0.0682, 0.0076, 7.2313, 786.1299), (1396, 2126), sun(200, 40, 3.)),
    'p_east': shot((243.7241, -102.5323, 1.1047, -1.3294, 0.1008, 0.0112, 7.9957, 496.8307), (1800, 2464), sun(200, 40, 3.)),
    'p_drone': shot((1109.1575, -175.6805, 164.5540, -1.4545, -0.0343, 0.0166, 8.3646, -0.0019), (1960, 1244), sun(170, 68)),
    'p_above': shot((-48.9408, -141.1779, 112.9341, 0.2960, -0.2833, 0.0043, 5.9161, -0.1867), (597, 800), sun(195, 60)),
}


def ground(plain):
    """A stand-in for the city, for the glass to mirror: the avenue, lawns, trees, the neighbours."""
    import bpy
    from mathutils import Matrix
    turn = radians(shape.SPIN)
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(shape.to_model(np.array(P, float)).tolist(), [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    def flat(x0, x1, y0, y1, z, m): mesh('flat', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)
    # the ground has a hole where the way to the garage goes down
    earth, tar, pave, lawn, line = plain('earth', (.16, .145, .115), .9), plain('tar', (.060, .060, .063), .8), plain('site', (.30, .295, .28), .8), plain('lawn', (.055, .078, .030), .95), plain('line', (.6, .6, .58), .7)
    for q in ((-3000, 3000, -3000, -46, -.03), (-3000, 3000, 97, 3000, -.03), (-3000, -100, -46, 97, -.03), (110, 3000, -46, 97, -.03)): flat(*q, earth)
    for q in ((-100, 46, -46, 97), (46, 110, -46, 48), (104, 110, 48, 97)): flat(*q, -.03, pave)
    flat(-3000, 3000, -103, -57, -.02, tar); flat(-3000, 3000, -57, -46.6, -.015, lawn); flat(-3000, 3000, -80.6, -79., .1, pave)
    for y in (-61, -64.6, -68.2, -71.8, -75.4, -84.4, -88, -91.6, -95.2):
        for x in range(-60, 60): flat(x*9, x*9 + 3.4, y, y + .14, -.01, line)
    for q in ((-61, -26, -42, -26), (-64, -49, -20, -14), (24, 57, -42, -22), (46, 57, -20, 14), (-90, 34, 34, 58), (-60, 3, 60, 97), (3, 45, 34, 72)): flat(*q, -.01, lawn)
    r = np.random.default_rng(6); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.45, .39, .30), (.52, .47, .39), (.34, .29, .24), (.42, .42, .41)))] + [plain('tree', (.030, .046, .020), .95), plain('glass', (.10, .13, .15), .08), plain('white', (.62, .61, .58), .6)]; Q = [[] for _ in M]
    for _ in range(1500):
        p = np.array([r.uniform(-1700, 1500), r.uniform(-1300, 1500)]); tree = r.random() < .35; low = tree or r.random() < .8
        if (-125 < p[1] < -30) or (abs(p[0]) < 190 and -60 < p[1] < 230) or (p[1] < 0 and p[1] > -190 and -330 < p[0] < 330) or (p[0] > 90 and abs(p[1] + 40) < 130 and p[0] < 1100): continue
        w, l, t = (r.uniform(6, 20), r.uniform(6, 20), r.uniform(5, 9)) if tree else (r.uniform(12, 26), r.uniform(18, 60), r.uniform(5, 14) if low else r.choice([36, 45, 54])); Q[4 if tree else r.integers(4)].append((*p, w, l, t, r.uniform(0, 3)))
    for x in np.arange(-900, 900, 9.):
        for y in (-52.5, -110.): 
            if not (-60 < x < 40 and y > -60) and r.random() < .8 and all(np.hypot(x - c[0], y - c[1]) > 45 and not (abs(y - c[1]) < 70 and min(0, c[0]) < x < max(0, c[0]) and y > c[1]) for c in EYES): h = r.uniform(5, 10); Q[4].append((x + r.uniform(-2, 2), y, r.uniform(3, 6), r.uniform(3, 6), h, r.uniform(0, 3)))
    Q[5] += [(-144, -3, 27, 27, 104, 0.), (-52, -150, 46, 17, 104, 0.), (-20, -152, 40, 17, 86, .05)]; Q[6] += [(-144, -3, 48, 48, 17, 0.), (-160, -19, 4, 4, 117, 0.), (-128, -19, 4, 4, 117, 0.), (-160, 13, 4, 4, 117, 0.), (-128, 13, 4, 4, 117, 0.)]; Q[1] += [(165, -22, 118, 17, 15, 0.), (70, -135, 90, 20, 11, 0.), (175, -140, 90, 24, 13, 0.)]
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
