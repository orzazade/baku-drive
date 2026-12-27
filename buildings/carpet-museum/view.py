"""Pictures of the Carpet Museum: standing views, and the spots where nine photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CarpetMuseum.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model. The names with p are photographs, by year and by what they show."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, park
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75): a = radians(compass - 10.); return ((sin(a), cos(a), high), strong, colour, ev)
GAME, DULL = sun(238, 33, 12., (1, .98, .95)), sun(230, 40, .8, (1, 1, 1), -1.0)
def shot(c, size, light): return (tuple(c), size, (0, 0, *size), light)
PHOTOS = {
    'p2014_flap': ((71.1176, 40.9285, -.3628, -2.3451, .201, .0255, 1551.1), (2362, 1367), sun(84, 20, 10., (1, .90, .76))),
    'p2020_flap': ((72.6238, 46.3237, .0806, -2.405, .2065, .0063, 2822.2), (3840, 2880), sun(140, 25, 2., (1, 1, 1), -1.2)),
    'p2015_road': ((-154.6794, 50.7652, 1.7822, 2.0439, .0492, .0325, 3494.9), (2048, 1409), sun(285, 25, 11., (1, .94, .84))),
    'p2015_door': ((-91.863, 41.0873, 1.6617, 2.3604, .0497, -.053, 3529.7), (3840, 2560), sun(150, 60)),
    'p2015_west': ((24.3245, 45.1649, .5739, -2.3148, .0747, -.0046, 3239.1), (3840, 2880), DULL),
    'p2015_lawn': ((23.8223, 41.6687, .8073, 2.4706, .0621, .0181, 3247.7), (3840, 2880), DULL),
    'p2015_east': ((-38.9102, 42.0059, 1.1463, 2.315, .1166, .0113, 3225.3), (3840, 2880), DULL),
    'p2015_square': ((-48.221, 43.763, 1.1527, 2.2848, .0466, .0058, 3327.7), (3840, 2560), sun(150, 60)),
    'p2022_canopy': ((-1.8948, 43.208, 1.3326, -1.9193, .143, -.0051, 1392.7), (1920, 1440), sun(262, 28, 12.))}
HILL = ((-387.2937, -382.6157, 123.5604, 1.1956, -.1894, .0334, 6304.4), (8160, 3768), (1000, 1700, 1300, 520), sun(228, 20, 9., (1, .92, .80)))          # the back, from the hill, February 2024
V = {
    'hill': HILL,
    'behind': eye((-28., -52., 1.3), (10., -20., 6.), 70, (1500, 900), GAME),
    'driver': eye((-128., 34., 1.3), (-50., 0., 7.), 60, (1500, 900), GAME),
    'lawn': eye((20., 46., .6), (-14., 6., 5.), 72, (1500, 950), GAME),
    'street': eye((-104., 26., 1.6), (-46., -4., 9.), 62, (1500, 1000), GAME),
    'close': eye((-52., 30., 1.6), (-46., 8., 4.5), 74, (1500, 1050), GAME),
    'corner': eye((88., 46., 0.), (30., -6., 9.), 62, (1500, 1000), GAME),
    'back': eye((-70., -75., 1.6), (-8., -14., 9.), 72, (1500, 900), GAME),
    'above': eye((-105., 92., 62.), (0., -4., 4.), 48, (1500, 1050), GAME),
    'end': eye((-92., 4., 1.6), (-58., -13., 11.), 56, (1300, 1100), GAME),
    'plates': eye((-6., 24., 3.), (-2., -6., 13.), 60, (1300, 1000), GAME),
    **{k: shot(*v) for k, v in PHOTOS.items()}}


def ground(plain):
    """A stand-in for the park: grey paving that falls a little to the east, lawns, dark trees and plain houses for the glass to mirror."""
    import bpy
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    low = lambda x, y: -.03 + park.land(x, y)
    pave = plain('pave', (.135, .145, .160), .55); nt = pave.node_tree; b = nt.nodes.new('ShaderNodeTexBrick'); b.inputs['Scale'].default_value = 1.; b.inputs['Brick Width'].default_value = 1.2; b.inputs['Row Height'].default_value = .6; b.inputs['Mortar Size'].default_value = .006; b.inputs['Color1'].default_value = (.12, .13, .145, 1); b.inputs['Color2'].default_value = (.16, .17, .185, 1); b.inputs['Mortar'].default_value = (.05, .05, .055, 1); c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], b.inputs['Vector']); nt.links.new(b.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    n = 241; X, Y = np.meshgrid(np.linspace(-1500, 1500, n)*np.abs(np.linspace(-1, 1, n))**1.6, np.linspace(-1500, 1500, n)*np.abs(np.linspace(-1, 1, n))**1.6); i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel(); mesh('pave', np.stack([X, Y, low(X, Y)], 2).reshape(-1, 3).tolist(), np.stack([i, i + 1, i + n + 1, i + n], 1).tolist(), pave)
    grass = plain('grass', (.060, .115, .022), .95); nt = grass.node_tree; t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3.; t.inputs['Detail'].default_value = 9; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.030, .065, .010, 1); r.color_ramp.elements[1].color = (.090, .160, .035, 1); c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    for x0, x1, y0, y1 in ((-120, -72.6, 14, 38), (-116, -70, -34, 1), (-58, 56, -28.5, -23.3)):          # the flat lawns, which the map lays
        X, Y = np.meshgrid(np.linspace(x0, x1, 40), np.linspace(y0, y1, 24)); Z = low(X, Y) + .05; i = (np.arange(23)[:, None]*40 + np.arange(39)).ravel(); mesh('lawn', np.stack([X, Y, Z], 2).reshape(-1, 3).tolist(), np.stack([i, i + 1, i + 41, i + 40], 1).tolist(), grass)
    r = np.random.default_rng(6); M = [plain(f'house{j}', c, .85) for j, c in enumerate(((.42, .36, .28), (.50, .45, .37), (.33, .28, .23)))] + [plain('tree', (.030, .050, .020), .95)]; Q = [[] for _ in M]; eyes = [np.array(p[0][:2]) for p in PHOTOS.values()] + [np.array(V[k][0][:2]) for k in ('street', 'close', 'corner', 'back', 'above', 'end', 'hill', 'behind', 'driver', 'lawn')]
    for _ in range(900):
        p = np.array([r.uniform(-900, 900), r.uniform(-700, 900)]); tree = r.random() < .6
        if (abs(p[0]) < 150 and -90 < p[1] < 95) or any(np.linalg.norm(p - a) < 40 for a in eyes) or (not tree and abs(p[1]) < 130 and abs(p[0]) < 330): continue
        w, l, t = (r.uniform(5, 14), r.uniform(5, 14), r.uniform(5, 10)) if tree else (r.uniform(14, 24), r.uniform(20, 60), r.choice([12, 18, 24, 30])); Q[3 if tree else r.integers(0, 3)].append((*p, w, l, t, r.uniform(0, 3)))
    for m, q in zip(M, Q):
        P, F = [], []
        for x, y, w, l, t, a in q: b = len(P); c, s = np.cos(a), np.sin(a); P += [(x + u*w/2*c - v*l/2*s, y + u*w/2*s + v*l/2*c, k*t) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        mesh('houses', P, F, m)


if __name__ == '__main__': view.main(V, ground)
