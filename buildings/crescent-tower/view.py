"""Pictures of the Crescent City tower: standing views, and the spots where seven photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CrescentTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model. The names p2022 to p2026 are photographs, by year and side."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(compass - shape.PLACE[1]); return ((sin(a), cos(a), high), strong, colour, ev)
GAME, DULL = sun(238, 33, 12., (1, .98, .95)), sun(230, 40, .8, (1, 1, 1), -1.0)
def shot(c, size, light, cut=None): return (tuple(c), size, cut or (0, 0, *size), light)
PHOTOS = {
    'p2022_hill': ((2648.13, 1473.561, 153.535, -2.023, -.07, .023, 4797.318), (1920, 1042), sun(255, 14, 9., (1, .88, .74)), (640, 100, 180, 330)),
    'p2024_hill': ((2351.011, 1380.877, 43.996, -2.056, -.074, .01, 1469.331), (1920, 1124), sun(228, 50, 12.), (860, 350, 90, 130)),
    'p2023_park': ((2589.426, 1233.294, 57.032, -2.001, -.122, .009, 3600.877), (1920, 2560), DULL, (840, 640, 160, 290)),
    'p2026_race': ((636.537, 81.566, 7.908, -1.437, .083, -.036, 1260.952), (1920, 1280), sun(222, 44, 12.), (500, 380, 240, 400)),
    'p2024_bay': ((1125.973, 505.679, 11.115, -2.048, .085, -.013, 1281.056), (1920, 1440), sun(200, 35, 11.), (980, 630, 110, 210)),
    'p2024_mall': ((-165.331, -120.574, 1.805, -5.891, .161, -.03, 1489.565), (1920, 887), DULL, (1660, 0, 260, 180)),
    'p2024_street': ((-151.028, -186.265, .935, -5.908, .141, -.034, 1518.069), (1920, 887), DULL, (1280, 0, 320, 300))}
V = {
    'street': eye((34., -62., 1.6), (-4., 0., 62.), 92, (1200, 1500), GAME),
    'close': eye((-2., -36., 1.7), (6., -15., 6.), 84, (1500, 1100), GAME),
    'corner': eye((-62., -58., 1.7), (0., 0., 74.), 88, (1200, 1500), GAME),
    'back': eye((52., 96., 2.), (0., 0., 84.), 78, (1200, 1500), GAME),
    'above': eye((130., 130., 260.), (0., 0., 150.), 40, (1500, 1200), GAME),
    'avenue': eye((420., -40., 2.), (0., 0., 92.), 32, (1200, 1500), GAME),
    'bay': eye((760., 900., 6.), (0., 0., 92.), 13, (1200, 1500), GAME),
    'seam': eye((-60., -48., 1.7), (-26., -18., 30.), 40, (1200, 1500), GAME),
    **{k: shot(*v) for k, v in PHOTOS.items()}}


def ground(plain):
    """A stand-in for the place: street and paving, plain houses for the glass to mirror."""
    import bpy
    pave = plain('pave', (.17, .165, .16), .85); bpy.ops.mesh.primitive_plane_add(size=7000, location=(0, 0, -.06)); bpy.context.object.data.materials.append(pave); road = plain('road', (.055, .055, .058), .8); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -66, -.04)); o = bpy.context.object; o.scale = (2600, 34, 1); o.data.materials.append(road)
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    r = np.random.default_rng(6); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.42, .36, .28), (.50, .45, .37), (.33, .28, .23), (.30, .33, .35)))] + [plain('tree', (.030, .050, .020), .95)]; Q = [[] for _ in M]; eyes = [np.array(v[0][:2]) for v in V.values()]; near = lambda p, a: np.linalg.norm(p - a*np.clip((p@a)/(a@a), 0, 1))
    for _ in range(1500):
        p = np.array([r.uniform(-1300, 1500), r.uniform(-1500, -95)]); tree = r.random() < .2
        if np.hypot(*p) < 120 or any(near(p, a) < 46 or np.linalg.norm(p - a) < 60 for a in eyes): continue
        w, l, t = (r.uniform(6, 20), r.uniform(6, 20), r.uniform(5, 9)) if tree else (r.uniform(16, 26), r.uniform(20, 60), r.choice([12, 20, 30, 45, 60])); Q[4 if tree else r.integers(4)].append((*p, w, l, t, r.uniform(0, 3)))
    Q[3] += [(-112., 28., 150., 78., 24., 0.), (-84., 30., 46., 50., 150., .6)]          # the mall and the lower tower beside it
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
