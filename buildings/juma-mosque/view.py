"""Pictures of the Juma Mosque: the standing views, and the spots where the photographers stood (SOURCES.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)


def photo(c, W, H, light):
    """c: x, y, z, yaw, pitch, roll, focal length in pixels, how far the middle of the lens lies right of and under the middle of the picture (shares of its size)."""
    px, py = W/2 + c[7]*W, H/2 + c[8]*H; w, h = 2*max(px, W - px), 2*max(py, H - py); return (c[:7], (round(w), round(h)), (round(w/2 - px), round(h/2 - py), W, H), light)


GAME = sun(150, 33, ev=-1.75); HIGH = sun(150, 55, 11.); SOFT = sun(165, 60, 2.5, (1, 1, 1), -.9)
P086 = (-.47, -22.45, 1.39, .02, -.03, -.01, 1083.8, -.02, .49); P073 = (.08, -38.84, 2.73, .06, -.06, 0., 1380.3, .04, .25); P071 = (.90, -33.22, 2.10, .35, .23, .01, 1358.2, .11, -.04); P077 = (-4.22, -36.35, 3.22, .19, .28, 0., 1279.6, .01, -.17); P110 = (-8.20, -32.09, 2.99, .41, .06, .01, 1144.7, -.16, .05)
V = {
    'drive': eye((-13., -42., .1), (-1., -16., 2.6), 58, (1700, 1000), GAME),            # a driver's eye, 1.3 over the street
    'near': eye((4.5, -36., .1), (-1.5, -16., 2.8), 66, (1700, 1000), GAME),
    'lane': eye((9.5, -23.5, .6), (11., -4., 4.6), 70, (1500, 1100), GAME),
    'court': eye((.3, -26., .45), (0., -14., 2.6), 58, (1300, 1300), GAME),
    'street': eye((-7., -36., .4), (2., -10., 5.), 74, (1700, 1000), GAME),
    'gate': eye((-2.4, -28.4, .7), (.2, -22., 2.3), 62, (1500, 1150), GAME),
    'door': eye((1.2, -20.2, 2.8), (0., -13.5, 4.6), 70, (1300, 1300), GAME),
    'left': eye((-26., -2., 1.8), (-10., -.5, 5.), 74, (1700, 1000), GAME),
    'right': eye((21., -22., 2.2), (13., -4., 7.), 74, (1500, 1200), GAME),
    'back': eye((-9., 27., 3.2), (0., 10., 5.), 72, (1700, 1000), sun(20, 40)),
    'backdoor': eye((-1.5, 19., 3.2), (0., 13., 4.8), 74, (1300, 1300), sun(20, 40)),
    'window': eye((-7.4, -17.8, 3.6), (-6.6, -10.6, 5.2), 52, (1500, 1200), GAME),
    'crown': eye((6., -19., 2.6), (16.85, 2., 17.6), 15, (1300, 1300), GAME),
    'foot': eye((14.6, -10.6, 3.2), (16.6, 0., 4.2), 66, (1300, 1300), GAME),
    'above': eye((-34., -52., 38.), (3., -4., 4.), 44, (1700, 1200), GAME),
    # as photographed (SOURCES.md): the same spot, the same lens
    'p_door': photo(P086, 1280, 1171, SOFT), 'p_front': photo(P073, 1280, 886, HIGH), 'p_right': photo(P071, 1280, 960, HIGH), 'p_left': photo(P077, 1280, 853, HIGH), 'p_gate': photo(P110, 1280, 988, HIGH),
}


def ground(plain):
    """A stand-in for the map: the paved street, and the houses that throw their shade."""
    import bpy
    P, F = shape.ground(); me = bpy.data.meshes.new('street'); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); ob = bpy.data.objects.new('street', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain('street', (.23, .215, .195), .85))


if __name__ == '__main__': view.main(V, ground)
