"""Pictures of the cathedral: the standing views, and the spots where the photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
from shape import FRONT


def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)


GAME, SOFT = sun(150, 33), ((.3, -.6, 60), 1.2, (1, 1, 1), -1.05)
def cam(x, y, *k): return (x, y - FRONT, *k)


A = cam(-15.561, -17.789, 1.666, .691, .416, -.009, 2324.)
B = cam(-.463, -17.411, .490, .002, .229, .005, 1790.9)
C = cam(22.132, -20.575, 1.441, -.772, .076, .053, 1589.4)
D = cam(23.863, 48.277, 14.833, -2.382, -.009, -.047, 627.4)
E = cam(-20.002, -17.811, 3.019, .653, .098, -.017, 1651.2)
def shot(c, w, h, x, y, light):
    """A photograph that was cut: x, y is the spot the camera looked at, which need not be its middle."""
    W, H = 2*max(x, w - x), 2*max(y, h - y); return (c, (W, H), (W//2 - x, H//2 - y, w, h), light)


V = {
    'street': eye((-22., -44., 1.6), (0., -8., 11.), 62, (1500, 1300), GAME),
    'door': eye((-6., -30., 1.6), (0., -15., 5.5), 76, (1300, 1500), GAME),
    'corner': eye((22., -36., 1.6), (2., -6., 9.), 74, (1500, 1300), GAME),
    'back': eye((26., 40., 9.), (0., 10., 9.), 70, (1500, 1200), sun(60, 33)),
    'side': eye((-34., 4., 1.6), (0., 3., 8.), 80, (1700, 1000), sun(250, 33)),
    'above': eye((-48., -52., 48.), (0., 3., 8.), 40, (1500, 1200), GAME),
    # as photographed: 2018 and 2023 from the front, 2023 from the right, 2003 from the roof of the house behind, 2016 from the left
    'p_corner': shot(A, 1920, 2880, 960, 1440, SOFT), 'p_front': shot(B, 1854, 2573, 887, 1836, SOFT), 'p_right': shot(C, 1250, 1455, 433, 1323, SOFT),
    'p_rear': shot(D, 644, 824, 341, 355, sun(70, 40)), 'p_left': shot(E, 1920, 2162, 961, 1703, SOFT),
}


def ground(plain):
    """A stand-in for the map: grey paving round the church, asphalt beyond."""
    import bpy
    def sheet(name, pts, z, col, rough): me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in pts], [], [tuple(range(len(pts)))]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain(name, col, rough))
    sheet('far', [(-900, -900), (900, -900), (900, 900), (-900, 900)], -.06, (.10, .10, .095), .9); sheet('yard', [(-22, -34), (22, -34), (22, 34), (-22, 34)], -.01, (.24, .22, .19), .85)


if __name__ == '__main__': view.main(V, ground)
