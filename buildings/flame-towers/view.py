"""Pictures of all towers together: standing views, and the spots where five photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <folder with the .glb files>/FlameSouth.glb <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
Here x runs east, y north, zero is a spot between the towers (40.3597 N, 49.8262 E), heights are those of the city."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye
MIDDLE = (-1385.7, -1144.0)                                   # the zero of these pictures in the city of the game
def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(90 - compass); return ((cos(a), sin(a), high), strong, colour, ev)
GAME, MORNING, GREY = sun(238, 33, 12., (1, .98, .95)), sun(112, 34), sun(200, 45, 1.5, (1, 1, 1), -.9)
def shot(c, size, light): x, y, z, yaw, pitch, roll, f = c; return ((x, y, z, yaw, pitch, roll, float(np.exp(f))), size, (0, 0, *size), light)
V = {
    'sea': eye((1420., 760., -23.), (10., 10., 135.), 20, (1920, 1240), GAME),
    'street': eye((150., 175., 72.8), (45., 40., 128.), 62, (1100, 1500), GAME),
    'foot': eye((116., -44., 83.6), (66., -48., 137.), 84, (1100, 1500), GAME),
    'slot': eye((25., 12., 110.1), (47., -45., 160.), 70, (1100, 1500), GAME),
    'above': eye((330., -260., 330.), (15., 20., 130.), 36, (1500, 1200), GAME),
    'close': eye((100., -90., 100.), (75., -70., 104.), 40, (1500, 1100), GAME),
    # as photographed
    'mosque': eye((345., -212., 90.), (52., -72., 107.), 11.4, (1920, 1269), sun(165, 55)),          # the low floors of the south tower behind the mosque; place of the camera guessed
    'p014': shot((1948.7, 1060.7, -19.6, -2.0818, 0.0680, -0.0120, 8.6310), (1920, 1242), MORNING),
    'p031': shot((350.3, -213.6, 90.8, -0.7505, 0.1325, -0.0039, 7.2510), (1920, 1280), GREY),
    'p028': shot((791.3, 95.0, 3.8, -1.6506, 0.1406, 0.0121, 7.9860), (1920, 1280), GREY),
    'p004': shot((771.9, 594.8, -114.6, -2.2478, 0.3664, -0.0354, 8.2456), (1920, 1440), sun(330, 35)),
    'p019': shot((-733.2, -143.5, 173.3, 1.1852, 0.2668, 0.0100, 7.5281), (1920, 2560), sun(265, 40)),
}


def ground(plain):
    """A stand-in for the city: the hill, falling to the sea in the east, and plain houses for the glass to mirror."""
    import bpy
    folder = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('--') + 1]))
    for k in ('FlameNorth', 'FlameWest', 'FlamePodium'):
        f = os.path.join(folder, k + '.glb')
        if os.path.exists(f): bpy.ops.import_scene.gltf(filepath=f)
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.name.startswith('Flame'): continue
        (px, py, pz), turn = shape.PLACE['FlameSouth' if o.name.startswith('FlamePodium') else o.name.split('.')[0]]; o.rotation_mode = 'XYZ'; o.location = (px - MIDDLE[0], py - MIDDLE[1], pz); o.rotation_euler = (0, 0, radians(-turn))
    n = 161; x, y = np.meshgrid(np.linspace(-1500, 2500, n), np.linspace(-1800, 1800, n)); h = lambda x, y: np.where(np.asarray(x) > -20, 79.2, 81.) - .071*np.clip(y, -60, 120)*(np.asarray(x) > -20) - 100*np.clip((np.asarray(x) - 130)/900, 0, 1)**.8 + 14*np.clip((-np.asarray(x) - 100)/500, 0, 1)
    me = bpy.data.meshes.new('ground'); i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel(); me.from_pydata(np.stack([x, y, h(x, y) - .05], 2).reshape(-1, 3).tolist(), [], np.stack([i, i + 1, i + n + 1, i + n], 1).tolist()); ob = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain('earth', (.10, .11, .07), .9))
    r = np.random.default_rng(4); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.45, .37, .27), (.52, .46, .38), (.36, .30, .24), (.42, .42, .41)))] + [plain('tree', (.035, .055, .022), .95)]; Q = [[] for _ in M]
    for _ in range(1500):
        a, d = r.uniform(0, 2*np.pi), r.uniform(170, 1300); p = np.array([d*np.cos(a), d*np.sin(a)]); tree = r.random() < .55
        if p[0] > 1000 or any(d > .25*np.hypot(ex, ey) and np.cos(a - np.arctan2(ey, ex)) > .93 for ex, ey in ((350, -214), (791, 95), (1420, 760), (-733, -143), (772, 595))): continue
        w, l, t = (r.uniform(8, 30), r.uniform(8, 30), r.uniform(5, 9)) if tree else (r.uniform(12, 22), r.uniform(18, 60), r.choice([12, 15, 18, 30, 36]) if p[0] < 600 else r.uniform(10, 18)); Q[4 if tree else r.integers(4)].append((*p, float(h(*p)), w, l, t, r.uniform(0, 3)))
    for m, q in zip(M, Q):
        P, F = [], []
        for x_, y_, z_, w, l, t, a in q:
            b = len(P); c, s = np.cos(a), np.sin(a); P += [(x_ + u*w/2*c - v*l/2*s, y_ + u*w/2*s + v*l/2*c, z_ - 8 + k*(t + 8)) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        me = bpy.data.meshes.new('houses'); me.from_pydata(P, [], F); ob = bpy.data.objects.new('houses', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m)


if __name__ == '__main__': view.main(V, ground)
