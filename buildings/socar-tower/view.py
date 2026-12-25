"""Pictures of SOCAR Tower: standing views, and the spots where three photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <SocarTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model. p2016, p2019 and yard are photographs."""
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
    'p2016': ((14.6245, -193.392, 2.7448, -.1566, .4331, .0131, 1066.9), (958, 1292), sun(112, 48, 12.)),
    'p2019': ((140.9593, -118.6313, 1.7156, -.9419, -.0642, .0212, 582.6*1.8), (959, 2798), (0, 0, 959, 1390), sun(185, 34, 11.)),          # a straightened picture: its middle lies far below
    'yard': ((-197.3243, 1292.4558, 3.1329, 2.9241, .0725, -.0031, 9839.), (3000, 4000), (1900, 1120, 480, 1440), sun(100, 45, 11.))}
V = {
    'street': eye((2., -58., 1.7), (0., -14., 26.), 88, (1200, 1500), GAME),
    'close': eye((9., -36., 1.7), (6., -16., 5.5), 80, (1500, 1100), GAME),
    'corner': eye((150., -150., 2.), (-4., 0., 86.), 62, (1200, 1500), GAME),
    'back': eye((-120., 230., 2.), (-6., 0., 92.), 52, (1200, 1500), GAME),
    'above': eye((-190., -210., 170.), (-10., 0., 70.), 56, (1500, 1300), GAME),
    'low': eye((-20., -100., 1.7), (-34., -40., 11.), 66, (1500, 1000), GAME),
    'crown': eye((90., -120., 205.), (2., 0., 190.), 24, (1300, 1200), GAME),
    'crownback': eye((-70., 140., 200.), (0., 0., 188.), 24, (1300, 1200), GAME),
    **{k: v if len(v) > 3 else shot(*v) for k, v in PHOTOS.items()}}


def ground(plain):
    """A stand-in for the place: grass, the avenue, plain houses for the glass to mirror."""
    import bpy
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    flat = lambda q, z, m: mesh('land', [(*p, z) for p in q], [tuple(range(len(q)))], m)
    flat([(-4000, -4000), (4000, -4000), (4000, 4000), (-4000, 4000)], -.06, plain('earth', (.20, .18, .15), .95)); flat([(-95, -112), (95, -100), (95, 90), (-95, 90)], -.03, plain('lawn', (.045, .085, .022), .95)); flat([(-900, -175), (900, -135), (900, -112), (-900, -152)], -.02, plain('road', (.055, .055, .058), .9))
    r = np.random.default_rng(6); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.42, .36, .28), (.50, .45, .37), (.33, .28, .23), (.42, .42, .41)))] + [plain('tree', (.030, .050, .020), .95)]; Q = [[] for _ in M]
    eyes = [np.array(V[k][0][:2]) for k in V]; near = lambda p, a: np.linalg.norm(p - a*np.clip((p@a)/(a@a), 0, 1))
    for _ in range(1500):
        p = r.uniform(-1500, 1500, 2); tree = r.random() < .4
        if np.hypot(*p) < 170 or abs(p[1] + 145 - .02*p[0]) < 45 or any(near(p, a) < 45 or np.linalg.norm(p - a) < 45 for a in eyes): continue
        w, l, t = (r.uniform(6, 20), r.uniform(6, 20), r.uniform(5, 9)) if tree else (r.uniform(14, 24), r.uniform(20, 60), r.choice([9, 12, 18, 30, 48])); Q[4 if tree else r.integers(4)].append((*p, w, l, t, r.uniform(0, 3)))
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
