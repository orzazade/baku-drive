"""Pictures of Baku Tower: standing views, and the spots where two photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <BakuTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model. p2019 and p2021 are photographs."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(compass - shape.PLACE[1]); return ((sin(a), cos(a), high), strong, colour, ev)
GAME = sun(238, 33, 12., (1, .98, .95))
def shot(c, size, light): return (tuple(c), size, (0, 0, *size), light)
PHOTOS = {
    'p2019': ((306.8, -1746.8, 30.7, -.2016, .0743, 0., 23500.), (3000, 4000), (1720, 480, 760, 1420), sun(195, 72, 12.)),
    'p2021': ((202.0, 537.8, 114.9, 3.509, .028, .004, 2290.3), (900, 1200), (280, 0, 340, 1200), sun(235, 40, 11.))}
V = {
    'street': eye((60., -36., 1.7), (0., 0., 34.), 84, (1200, 1500), GAME),
    'close': eye((4., 46., 1.7), (2., 16., 6.), 80, (1500, 1100), GAME),
    'corner': eye((150., 160., 2.), (0., 0., 125.), 62, (1200, 1600), GAME),
    'back': eye((-190., -200., 2.), (0., 0., 125.), 56, (1200, 1600), GAME),
    'above': eye((170., 210., 190.), (0., 0., 130.), 56, (1300, 1500), GAME),
    'crown': eye((70., 95., 236.), (0., 0., 226.), 50, (1300, 1300), GAME),
    'foot': eye((75., 85., 40.), (6., 8., 12.), 50, (1500, 1100), GAME),
    **{k: v if len(v) > 3 else shot(*v) for k, v in PHOTOS.items()}}


def ground(plain):
    """A stand-in for the place: grass, the avenue, plain houses for the glass to mirror."""
    import bpy
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    flat = lambda q, z, m: mesh('land', [(*p, z) for p in q], [tuple(range(len(q)))], m)
    flat([(-4000, -4000), (4000, -4000), (4000, 4000), (-4000, 4000)], -.06, plain('earth', (.20, .18, .15), .95)); flat([(-50, -44), (50, -44), (50, 60), (-50, 60)], -.03, plain('lawn', (.045, .085, .022), .95)); flat([(62, -900), (125, -900), (125, 900), (62, 900)], -.02, plain('road', (.055, .055, .058), .9))
    r = np.random.default_rng(6); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.42, .36, .28), (.50, .45, .37), (.33, .28, .23), (.42, .42, .41)))] + [plain('tree', (.030, .050, .020), .95)]; Q = [[] for _ in M]
    eyes = [np.array(V[k][0][:2]) for k in V]; near = lambda p, a: np.linalg.norm(p - a*np.clip((p@a)/(a@a), 0, 1))
    for _ in range(1500):
        p = r.uniform(-1500, 1500, 2); tree = r.random() < .4
        if np.hypot(*p) < 170 or abs(p[0] - 95) < 48 or any(near(p, a) < 45 or np.linalg.norm(p - a) < 45 for a in eyes): continue
        w, l, t = (r.uniform(6, 20), r.uniform(6, 20), r.uniform(5, 9)) if tree else (r.uniform(14, 24), r.uniform(20, 60), r.choice([9, 12, 18, 30, 48])); Q[4 if tree else r.integers(4)].append((*p, w, l, t, r.uniform(0, 3)))
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
