"""Pictures of the TV Tower: standing views, and the spots where photographers stood (README.md, "How the sizes were found").
blender -b -t 5 --factory-startup -P view.py -- <TvTower.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye
X, Y = shape.AXIS


def sun(compass, high, strong=12., colour=(1, .98, .95), ev=-1.75): a = radians(compass - shape.PLACE[1] - 90); return ((cos(-a), sin(-a), high), strong, colour, ev)
def spot(compass, far, z): a = radians(25 - compass); return (X + far*cos(a), Y + far*sin(a), z)         # a place seen from the tower at this compass bearing
GAME = sun(238, 33)
V = {
    'street': eye(spot(150, 66, 1.7), (X, Y, 26.), 80, (1200, 1500), GAME),
    'close': eye(spot(105, 38, 1.7), (X + 4, Y + 12, 6.), 84, (1500, 1100), GAME),
    'corner': eye(spot(60, 260, 4.), (X, Y, 150.), 66, (1000, 1600), GAME),
    'back': eye(spot(300, 60, 1.7), (X, Y, 14.), 84, (1500, 1100), GAME),
    'above': eye(spot(170, 90, 70.), (X, Y, 6.), 70, (1500, 1100), GAME),
    'body': eye(spot(200, 95, 150.), (X, Y, 172.), 42, (1300, 1300), GAME),
    'under': eye(spot(95, 62, 96.), (X, Y, 165.), 46, (1300, 1300), GAME),
    'mast': eye(spot(210, 120, 215.), (X, Y, 245.), 62, (900, 1600), GAME),
    'far': eye(spot(80, 3000, -90.), (X, Y, 130.), 11, (1200, 1600), GAME),
    'aztv': eye(spot(23, 1100, -90.), (X, Y, 170.), 17, (640, 1400), sun(200, 60)),
    'flame': eye(spot(10.5, 2973, -110.), (X, Y, 175.), 5.4, (600, 1500), sun(80, 8, 6., (1, .75, .6))),
    'foot': eye(spot(50, 75, 14.), (X, Y, 30.), 60, (1000, 1400), sun(150, 45)),
    'sab17': eye(spot(26, 820, -80.), (X, Y, 170.), 20, (640, 1400), sun(230, 40))}


def ground(plain):
    """A stand-in for the place: dry grass, a road, pines."""
    import bpy
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    r = np.random.default_rng(4); n = 72; R = (0., 60., 130., 260., 600., 1200., 9000.); Z = (-.05, -.05, -3., -30., -95., -135., -140.); a = 2*np.pi*np.arange(n)/n          # the hill falls away on all sides
    mesh('hill', [(X + q*cos(t), Y + q*sin(t), z) for q, z in zip(R, Z) for t in a], [(i*n + j, i*n + (j + 1) % n, (i + 1)*n + (j + 1) % n, (i + 1)*n + j) for i in range(len(R) - 1) for j in range(n)], plain('earth', (.27, .22, .15), .95))
    P, F = [], []; tree = plain('pine', (.030, .048, .020), .95)
    for _ in range(260):                       # pines round the fence
        t, q = r.uniform(0, 2*np.pi), r.uniform(48, 150); z = float(np.interp(q, R, Z)); h = r.uniform(5, 11); c = np.array([X + q*cos(t), Y + q*sin(t)])
        if any(np.hypot(*(np.array(v[0][:2]) - c)) < 14 or (q < np.hypot(v[0][0] - X, v[0][1] - Y) < 300 and abs(((c[0] - X)*(v[0][1] - Y) - (c[1] - Y)*(v[0][0] - X))/np.hypot(v[0][0] - X, v[0][1] - Y)) < 12) for v in V.values()): continue
        b = len(P); k = 9; P += [(c[0] + w*cos(2*np.pi*i/k)*r.uniform(.8, 1.2), c[1] + w*sin(2*np.pi*i/k)*r.uniform(.8, 1.2), z + zz) for w, zz in ((h*.12, .8), (h*.26, h*.35), (h*.17, h*.7), (.1, h)) for i in range(k)]; F += [(b + j*k + i, b + j*k + (i + 1) % k, b + (j + 1)*k + (i + 1) % k, b + (j + 1)*k + i) for j in range(3) for i in range(k)]
    mesh('pines', P, F, tree)


if __name__ == '__main__': view.main(V, ground)
