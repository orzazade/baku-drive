"""Pictures of the Crescent Hotel: standing views, and the spots where six photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CrescentHotel.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model. The names p2022 to p2026 are photographs, by year and side."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(compass - shape.PLACE[1]); return ((sin(a), cos(a), high), strong, colour, ev)
GAME, DULL = sun(238, 33, 12., (1, .98, .95)), sun(230, 40, .8, (1, 1, 1), -1.0)
def shot(c, size, light): return (tuple(c), size, (0, 0, *size), light)
PHOTOS = {
    'p2022_hill': ((-1689.2814, -2327.9315, 118.1137, .618, -.0593, .0165, 4686.1825), (1920, 1042), sun(255, 14, 9., (1, .88, .74))),
    'p2024_hill': ((-1678.9542, -2305.4316, 112.8246, 1.0249, -.1676, -.0077, 1525.4413), (1920, 887), sun(228, 22, 11.)),
    'p2024_back': ((152.74, 384.6417, 2.8529, -2.5411, .2656, -.0066, 1490.8991), (1920, 887), DULL),
    'p2024_quay': ((-210.9153, -99.948, 3.2385, 1.1246, .236, -.0227, 1501.4477), (1920, 887), DULL),
    'p2024_near': ((-173.6267, -64.65, .472, 1.1176, .3124, -.019, 3260.8627), (1920, 4158), DULL),
    'p2026_race': ((-637.6839, -206.8426, 8.4931, 1.2108, .0836, -.0381, 1266.2838), (1920, 1280), sun(222, 44, 12.))}
V = {
    'street': eye((-141., -40., 1.7), (-38., -6., 66.), 92, (1200, 1500), GAME),
    'close': eye((-97., -26., 1.9), (-66., -24., 9.), 88, (1500, 1100), GAME),
    'corner': eye((-150., -200., 2.5), (-5., 0., 62.), 62, (1500, 1300), GAME),
    'back': eye((110., 210., 2.), (5., 0., 58.), 66, (1500, 1300), GAME),
    'above': eye((-180., -230., 210.), (0., 0., 50.), 46, (1500, 1200), GAME),
    'bay': eye((-420., -1000., 6.), (0., 0., 62.), 17, (1500, 1200), GAME),
    'terrace': eye((-126., -72., 7.), (-60., -26., 14.), 50, (1500, 1000), GAME),
    **{k: shot(*v) for k, v in PHOTOS.items()}}


def ground(plain):
    """A stand-in for the bay: water, the shore behind and to the left, plain houses for the glass to mirror."""
    import bpy
    sea = plain('sea', (.018, .045, .060), .07); nt = sea.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 6; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .5; c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, -2.2)); bpy.context.object.data.materials.append(sea)
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    def land(q, z, m): k = len(q); mesh('land', [(*p, z) for p in q] + [(*p, -4.) for p in q], [tuple(range(k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)
    pave = plain('pave', (.16, .155, .15), .85); land([(-1400, 90), (-130, 60), (-60, 52), (130, 56), (1500, 120), (1500, 1700), (-1400, 1700)], .1, pave); land([(-1400, -260), (-175, -100), (-128, -96), (-128, 92), (-1400, 92)], .0, pave)
    r = np.random.default_rng(6); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.42, .36, .28), (.50, .45, .37), (.33, .28, .23), (.42, .42, .41)))] + [plain('tree', (.030, .050, .020), .95)]; Q = [[] for _ in M]
    eyes = [np.array(p[0][:2]) for p in PHOTOS.values()] + [np.array(V[k][0][:2]) for k in ('street', 'corner', 'back')]; near = lambda p, a: np.linalg.norm(p - a*np.clip((p@a)/(a@a), 0, 1))
    for _ in range(1700):
        p = np.array([r.uniform(-1500, 1300), r.uniform(-240, 1500)]); tree = r.random() < .35
        if (p[1] < 240 and p[0] > -300) or np.hypot(*p) < 330 or (p[1] < 120 and p[0] > -200) or any(near(p, a) < 60 or np.linalg.norm(p - a) < 60 for a in eyes): continue
        w, l, t = (r.uniform(6, 26), r.uniform(6, 26), r.uniform(5, 9)) if tree else (r.uniform(14, 24), r.uniform(20, 60), r.choice([12, 18, 30, 48, 60])); Q[4 if tree else r.integers(4)].append((*p, w, l, t, r.uniform(0, 3)))
    Q[3] += [(-92, 330, 44, 44, 210, .3), (-30, 420, 40, 60, 170, .3)]          # the two tall neighbours on the shore
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
