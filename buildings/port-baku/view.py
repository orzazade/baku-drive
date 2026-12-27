"""Pictures of Port Baku. The file named first gives the axes; the other two stand beside it if they lie in the same folder (alone=1: only that file).
blender -b -t 5 --factory-startup -P view.py -- <PortBakuMall.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
Spots are in the plan metres of shape.py, heights above the zero of the mall. The names p2024 and p2019 are photographs (README.md)."""
import sys, os
import numpy as np
from math import radians, degrees, cos, sin, atan2, hypot
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
arg = sys.argv[sys.argv.index('--') + 1:]; GLB = arg[0]; NAME = os.path.basename(GLB)[:-4]; ZERO = {k: v[0][2] for k, v in shape.PLACE.items()}


def here_(p): q = shape.local(NAME, np.array([p[:2]], float))[0]; return (float(q[0]), float(q[1]), float(p[2] + ZERO['PortBakuMall'] - ZERO[NAME]))
def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75):
    a = radians(compass); d = shape.local(NAME, np.array([[0., 0.], [sin(a), cos(a)]])); d = d[1] - d[0]; return ((float(d[0]), float(d[1]), high), strong, colour, ev)
GAME, DULL, LATE = sun(225, 33, 12., (1, .98, .95)), sun(230, 40, .8, (1, 1, 1), -1.0), sun(262, 17, 10., (1, .88, .70))
def eye(at, to, wide, size, light=GAME): return view.eye(here_(at), here_(to), wide, size, light)
def shot(at, yaw, pitch, roll, f, size, light, cut=None): a, b = here_(at), here_((at[0] + 100*sin(yaw), at[1] + 100*cos(yaw), at[2])); return ((*a, atan2(b[0] - a[0], b[1] - a[1]), pitch, roll, f), size, cut or (0, 0, *size), light)


V = {
    # the round mall and the flats
    'street': eye((-46., -14., 1.6), (-48., 60., 22.), 92, (1500, 1000)), 'door': eye((-9., 26., 1.7), (0., 52., 6.), 88, (1500, 1000)), 'corner': eye((52., 25., 1.7), (-20., 80., 34.), 80, (1500, 1200)), 'side': eye((22., 110., 1.7), (-10., 160., 40.), 88, (1200, 1500)),
    'back': eye((-60., 330., 1.7), (-60., 240., 60.), 84, (1300, 1500)), 'above': eye((60., -150., 210.), (-20., 90., 30.), 56, (1500, 1200)), 'west': eye((-215., 80., 1.7), (-110., 130., 45.), 84, (1300, 1500)), 'garden': eye((-40., 48., 17.6), (-60., 100., 22.), 90, (1500, 1000)),
    'fins': eye((22., 92., 1.7), (4., 104., 7.), 84, (1500, 1000)), 'drum': eye((24., 44., 1.7), (6., 58., 7.), 84, (1500, 1000)), 'middle': eye((-52., 4., 1.7), (-50., 34., 7.), 84, (1500, 1000)), 'balcony': eye((30., 60., 24.), (-6., 96., 34.), 60, (1500, 1200)),
    # the shops between the towers
    'shops': eye((106., 52., 1.6), (92., 90., 7.), 88, (1500, 900)), 'tip': eye((40., 38., 1.7), (52., 76., 8.), 80, (1500, 1000)), 'end': eye((196., 150., 1.7), (150., 160., 12.), 80, (1500, 1000)), 'roofs': eye((170., 30., 90.), (90., 140., 8.), 60, (1500, 1200)),
    # tower 1 and tower 2
    't1': eye((60., 14., 1.6), (66., 95., 62.), 86, (1100, 1500)), 't1west': eye((14., 70., 1.7), (52., 110., 60.), 88, (1100, 1500)), 't1north': eye((70., 330., 12.), (62., 110., 70.), 40, (1100, 1500)), 't1top': eye((150., -20., 190.), (66., 105., 112.), 34, (1500, 1200)),
    't2': eye((205., 122., 1.6), (228., 215., 78.), 92, (1100, 1500)), 't2door': eye((216., 164., 1.7), (228., 200., 8.), 86, (1500, 1000)), 't2corner': eye((300., 160., 1.7), (232., 215., 78.), 86, (1100, 1500)), 't2back': eye((215., 330., 1.7), (232., 235., 72.), 86, (1100, 1500)), 't2top': eye((330., 80., 230.), (232., 220., 145.), 34, (1500, 1200)),
    # everything
    'avenue': eye((262., 158., 1.6), (90., 130., 55.), 74, (1500, 1100)), 'bay': eye((420., -760., 6.), (60., 130., 62.), 26, (1600, 900)), 'east': eye((1680., 232., 8.), (150., 160., 62.), 18, (1600, 900), sun(215, 45, 11.)), 'park': eye((60., -230., 3.), (30., 120., 50.), 62, (1600, 1100)),
    'wnw': eye((-1560., 640., 45.), (-10., 150., 58.), 11, (1200, 900), sun(250, 42, 12.)), 'nne': eye((330., 1150., 50.), (60., 150., 60.), 24, (1600, 900), sun(200, 45, 11.)),
    'hall': eye((196., 158., 3.), (212., 190., 8.), 88, (1500, 900)), 'hallwest': eye((176., 172., 3.), (200., 200., 10.), 84, (1500, 1000)), 'shops2': eye((86., 44., 1.6), (112., 96., 6.), 84, (1500, 900)),
    # photographs
    'p2023': shot((184.15, 80.7, 3.2), .316, 0., 0., 484.3, (1024, 1296), sun(262, 14, 3., (1, .92, .8)), (0, 0, 1024, 768)),
    'p2024': shot((73.39, 1.99, 1.7), radians(308.47), radians(9.78), radians(-.57), 2911.5/2, (1920, 887), DULL), 'p2019': shot((20.4, -142., 200.), radians(-5.1), radians(-27.8), radians(5.5), 1008., (1070, 668), LATE)}


def ground(plain):
    """A stand-in for the place: the avenue, paving, plain houses for the glass to mirror; and the other two models."""
    import bpy
    from mathutils import Matrix
    opt = dict(x.split('=') for x in arg if '=' in x)
    for k in shape.PLACE:
        f = os.path.join(os.path.dirname(GLB), k + '.glb')
        if k == NAME or 'alone' in opt or not os.path.exists(f): continue
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); (x, y, z), t = shape.PLACE[k]; o = shape.local(NAME, np.array([[x - shape.OFF[0], y - shape.OFF[1]]]))[0]; M = Matrix.Translation((o[0], o[1], z - ZERO[NAME])) @ Matrix.Rotation(radians(shape.PLACE[NAME][1] - t), 4, 'Z')
        for ob in set(bpy.data.objects) - old:
            if ob.parent is None: ob.matrix_world = M @ ob.matrix_world
    dz = ZERO['PortBakuMall'] - ZERO[NAME]; L = lambda p: shape.local(NAME, np.asarray(p, float))
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in P], [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    def sheet(name, p, z, m): q = L(p); mesh(name, [(*a, z + dz) for a in q], [tuple(range(len(q)))], m)
    pave = plain('pave', (.23, .22, .205), .85); sheet('pave', [(-3500, -3500), (3500, -3500), (3500, 3500), (-3500, 3500)], -.06, pave); road, line, lawn = plain('road', (.055, .055, .058), .8), plain('line', (.55, .55, .53), .7), plain('lawn', (.05, .085, .03), .95)
    c = np.array([(-420, -70), (-260, -40), (-132, -3), (-106, 3), (-81, 7), (-51, 12), (-21, 17), (7, 22), (28, 27), (45, 31), (55, 34), (66, 39), (74, 43), (96, 57), (155, 94), (219, 134), (245, 151), (420, 262), (700, 440)], float); t = np.gradient(c, axis=0); n = np.stack([t[:, 1], -t[:, 0]], 1); n /= np.hypot(*n.T)[:, None]
    strip = lambda a, b, z, m, name: mesh(name, [(*q, z + dz) for q in np.vstack([L(c + n*a), L(c + n*b)])], [(i, i + 1, i + 1 + len(c), i + len(c)) for i in range(len(c) - 1)], m); strip(-14.5, 14.5, -.05, road, 'avenue'); strip(16, 90, -.05, lawn, 'park')
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]); at = lambda u, d: np.array([np.interp(u, s, c[:, k]) + d*np.interp(u, s, n[:, k]) for k in (0, 1)]).T; P, F = [], []
    for d in (-10.5, -7., -3.5, 0., 3.5, 7., 10.5):
        for u in np.arange(0, s[-1], 9.): b = len(P); P += [(*q, dz - .045) for q in L(np.array([at(u, d - .07), at(u + 3.5, d - .07), at(u + 3.5, d + .07), at(u, d + .07)]))]; F.append((b, b + 1, b + 2, b + 3))
    mesh('lines', P, F, line); r = np.random.default_rng(6); M = [plain(f'house{j}', k, .85) for j, k in enumerate(((.42, .36, .28), (.50, .45, .37), (.33, .28, .23), (.30, .33, .35)))] + [plain('tree', (.030, .050, .020), .95)]; Q = [([], []) for _ in M]
    def box(j, x, y, w, l, h, a): u, v = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); q = L(np.array([np.array([x, y]) + u*i*w/2 + v*k*l/2 for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))])); P, F = Q[j]; b = len(P); P += [(*e, dz - .1) for e in q] + [(*e, dz + h) for e in q]; F += [(b + 4, b + 5, b + 6, b + 7)] + [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i) for i in range(4)]
    for _ in range(900):                       # houses to the north and west, trees in the park and on the avenue
        x, y = r.uniform(-1100, 900), r.uniform(-300, 1300)
        if (-300 < x < 420 and y < 330) or y < 160 + .5*x or (x < -160 and y < -40 + .1*x) or (abs(x + 60) < 45 and y < 460): continue
        box(int(r.integers(0, 4)), x, y, r.uniform(16, 26), r.uniform(20, 60), r.choice([12, 16, 25, 40, 55]), r.uniform(0, 3))
    for _ in range(420):
        u, d = r.uniform(100, s[-1] - 100), r.uniform(18, 88); x, y = at(u, d); w = r.uniform(2.5, 5)
        if hypot(x - 73, y - 2) < 45 or hypot(x + 46, y + 14) < 24 or hypot(x - 60, y - 14) < 16: continue
        box(4, x, y, w, w, r.uniform(4, 7), r.uniform(0, 3))
    for j, (P, F) in enumerate(Q): mesh(f'houses{j}', P, F, M[j])


if __name__ == '__main__': view.main(V, ground)
