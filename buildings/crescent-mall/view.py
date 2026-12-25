"""Pictures of the Crescent Mall: standing views, and the spots where eight photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CrescentMall.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model. The names p2022 to p2026 are photographs, by year and side."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(compass - 168.9); return ((sin(a), cos(a), high), strong, colour, ev)
GAME, DULL = sun(238, 33, 12., (1, .98, .95)), sun(230, 40, .8, (1, 1, 1), -1.0)
def shot(c, size, light, cut=None): return (tuple(c), size, cut or (0, 0, *size), light)
# the four near ones stand 2.7 m farther out than the solver put them: the photographs set the walls that much behind the map, the model keeps to the map
PHOTOS = {
    'p2022_hill': ((2857.949, 1393.782, 153.535, -1.985, -.07, .023, 4797.318), (1920, 1042), sun(255, 14, 9., (1, .88, .74)), (700, 190, 210, 240)),
    'p2024_hill': ((2557.492, 1312.573, 43.996, -2.017, -.074, .01, 1469.331), (1920, 1124), sun(228, 50, 12.), (880, 370, 80, 100)),
    'p2023_park': ((2790.066, 1155.947, 57.032, -1.963, -.122, .009, 3600.877), (1920, 2560), DULL, (905, 740, 125, 185)),
    'p2026_race': ((794.404, 80.034, 7.908, -1.399, .083, -.036, 1260.952), (1920, 1280), sun(222, 44, 12.), (500, 380, 240, 400)),
    'p2024_mall': ((-14.633, -93.874, 1.805, -5.853, .161, -.03, 1489.565), (1920, 887), DULL),
    'p2024_street': ((-2.862, -160.067, .935, -5.87, .141, -.034, 1518.069), (1920, 887), DULL, (180, 0, 1000, 760)),
    'p2024_door': ((-103.549, -63.653, 1.141, -.005, .274, -.016, 1485.536), (1920, 887), DULL),
    'p2024_east': ((-198.737, -22.54, 2.844, -5.132, .265, -.008, 1464.778), (1920, 887), DULL)}
V = {
    'street': eye((-20., -76., 1.6), (-6., -34., 15.), 84, (1500, 1100), GAME),
    'close': eye((-106., -45.5, 1.7), (-100., -31., 4.6), 78, (1500, 1100), GAME),
    'corner': eye((-168., -66., 1.7), (-90., -20., 16.), 62, (1500, 1100), GAME),
    'back': eye((-20., 118., 2.), (20., 30., 26.), 84, (1500, 1100), GAME),
    'above': eye((-150., 150., 190.), (10., 0., 25.), 50, (1500, 1200), GAME),
    'west': eye((180., -78., 1.7), (100., -10., 20.), 70, (1500, 1100), GAME),
    'east': eye((-178., 40., 1.7), (-112., 2., 10.), 66, (1500, 1100), GAME),
    'portal': eye((40., 70., 1.7), (34., 32., 8.), 70, (1500, 1100), GAME),
    'avenue': eye((430., -52., 2.), (40., 0., 60.), 34, (1200, 1500), GAME),
    'bay': eye((700., 900., 6.), (20., 0., 70.), 14, (1200, 1500), GAME),
    **{k: shot(*v) for k, v in PHOTOS.items()}}


def ground(plain):
    """A stand-in for the place: street and paving, plain houses for the glass to mirror."""
    import bpy
    pave = plain('pave', (.17, .165, .16), .85); bpy.ops.mesh.primitive_plane_add(size=7000, location=(0, 0, -.06)); bpy.context.object.data.materials.append(pave); road = plain('road', (.055, .055, .058), .8); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -64, -.04)); o = bpy.context.object; o.scale = (2600, 34, 1); o.data.materials.append(road)
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    r = np.random.default_rng(6); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.42, .36, .28), (.50, .45, .37), (.33, .28, .23), (.30, .33, .35)))] + [plain('tree', (.030, .050, .020), .95)]; Q = [[] for _ in M]; eyes = [np.array(v[0][:2]) for v in V.values()]; near = lambda p, a: np.linalg.norm(p - a*np.clip((p@a)/(a@a), 0, 1))
    for _ in range(1500):
        p = np.array([r.uniform(-1300, 1500), r.uniform(-1500, -105)]); tree = r.random() < .2
        if np.hypot(p[0]/1.6, p[1]) < 110 or any(near(p, a) < 46 or np.linalg.norm(p - a) < 60 for a in eyes): continue
        w, l, t = (r.uniform(6, 20), r.uniform(6, 20), r.uniform(5, 9)) if tree else (r.uniform(16, 26), r.uniform(20, 60), r.choice([12, 20, 30, 45, 60])); Q[4 if tree else r.integers(4)].append((*p, w, l, t, r.uniform(0, 3)))
    Q[3] += [(159.9, 26., 44., 40., 175., .6)]          # the tall Crescent City tower next to it
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
