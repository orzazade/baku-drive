"""Pictures of the church: the standing views, and the spots where the photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from shape import MID


def eye(p, t, *k): return view.eye((p[0] + MID, *p[1:]), (t[0] + MID, *t[1:]), *k)
def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)


GAME, SOFT = sun(140, 33), ((.3, -.6, 60), 1.2, (1, 1, 1), -1.05)
def cam(x, y, *k): return (x + MID, y, *k)
def shot(c, w, h, x, y, light): W, H = 2*max(x, w - x), 2*max(y, h - y); return (c, (W, H), (W//2 - x, H//2 - y, w, h), light)


H = cam(-1.523, -34.796, 2.416, -0.0226, 0.2032, -0.0172, 2307.9)
J = cam(-1.171, -32.645, 1.816, 0.0466, 0.1608, -0.0571, 1736.5)
L = cam(40.483, -79.349, 0.539, -0.6598, 0.2609, 0.0172, 4917.5)
W = cam(80.474, 67.354, 4.308, -2.1942, 0.1482, -0.0329, 1500.6)
N = cam(0.520, -18.385, 1.921, 0.0645, 0.7440, -0.0382, 1997.8)
S = cam(197.070, -123.071, 2.706, -1.0231, 0.0729, 0.0279, 3917.1)
V = {
    'court': eye((-1., -36., 1.6), (-1., 0., 7.5), 62, (1700, 1200), SOFT),
    'street': eye((30., -62., 1.6), (-3., 0., 13.), 40, (1300, 1600), GAME),
    'side': eye((48., 6., 1.6), (0., 6., 11.), 70, (1700, 1300), sun(110, 33)),
    'rear': eye((52., 58., 6.), (-4., 10., 11.), 56, (1700, 1300), sun(80, 33)),
    'north': eye((-110., -40., 14.), (-35., 10., 6.), 50, (1900, 1000), sun(200, 33)),
    'above': eye((60., -70., 75.), (-30., 5., 3.), 50, (1800, 1300), GAME),
    'statue': eye((-1.5, -22., 1.6), (1.2, -8., 9.), 26, (1000, 1300), GAME),
    # as photographed: 2017 and 2019 from the court, 2021 and 2024 from the streets, 2023 close, 2012 from the south
    'p_front': shot(H, 1920, 1327, 960, 485, SOFT), 'p_left': shot(J, 1920, 1280, 960, 640, SOFT), 'p_street': shot(L, 1920, 2560, 340, 1039, SOFT), 'p_rear': shot(W, 1920, 887, 960, 444, sun(100, 40)), 'p_near': shot(N, 1920, 2310, 960, 1296, SOFT), 'p_far': shot(S, 860, 715, 430, 357, sun(150, 45)),
}


def ground(plain):
    """A stand-in for the map: pink paving in the court, asphalt beyond."""
    import bpy
    def sheet(name, pts, z, col, rough): me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in pts], [], [tuple(range(len(pts)))]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain(name, col, rough))
    sheet('far', [(-900, -900), (900, -900), (900, 900), (-900, 900)], -.06, (.10, .10, .095), .9); sheet('yard', [(MID - 9.5, -37), (MID + 6, -37), (MID + 6, 2), (MID - 9.5, 2)], -.01, (.30, .24, .22), .85)


if __name__ == '__main__': view.main(V, ground)
