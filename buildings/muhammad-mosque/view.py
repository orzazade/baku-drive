"""Pictures of the Muhammad Mosque: the standing views, and the spots where the photographers stood (SOURCES.md).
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
DX, DY = shape.SHIFT; cam = lambda x, y, z, *r: (x + DX, y + DY, z, *r, 0., 0.)
P039 = cam(-4.848, 25.762, -2.82, 3.078, .372, .017, 1576.96); P012 = cam(2.697, 18.598, -2.895, 3.321, .583, -.019, 1564.53); P046 = cam(5.55, 18.964, -3.187, 3.642, .395, -.011, 1030.46); P048 = cam(-14.277, -6.619, 1.003, .896, .381, .079, 1547.56); P051 = cam(-3.498, -4.763, 1.822, -.877, .209, .004, 864.47); P042 = cam(-4.776, 25.699, -2.854, 3.073, .364, -.005, 1570.89)
YARD = sun(5, 45, 11.)
V = {
    'drive': eye((22., -5.5, 2.8), (2., -1., 7.5), 62, (1300, 1500), sun(110, 33, ev=-1.75)),       # a driver's eye in the lane, 1.3 over it
    'lane': eye((-16., -7.5, .8), (0., -1.5, 6.5), 66, (1500, 1400), GAME),
    'square': eye((-10., 40., -4.9), (-2., 3., 5.), 50, (1300, 1500), YARD),
    'street': eye((9., -12., 2.2), (-2., -1.5, 5.), 74, (1700, 1200), GAME),
    'left': eye((-15., -13., 1.4), (-2., -2., 6.), 74, (1500, 1300), GAME),
    'yard': eye((-14., 17., -3.5), (-1., 4., 3.), 72, (1700, 1300), YARD),
    'stairs': eye((3., 16., -3.4), (4.5, 5., -1.5), 66, (1500, 1200), YARD),
    'window': eye((-5., 10.5, -2.), (-1.8, 5.4, .6), 56, (1300, 1300), YARD),
    'door': eye((-7.5, -7.4, 1.6), (-8.4, -4.2, 1.3), 62, (1300, 1200), GAME),
    'crown': eye((-6., 22., -1.), (4.27, .82, 18.6), 20, (1200, 1300), YARD),
    'above': eye((-22., -26., 24.), (0., 1., 4.), 46, (1500, 1200), GAME),
    # as photographed (SOURCES.md): the same spot, the same lens
    'p_front': photo(P039, 1280, 1920, YARD), 'p_tower': photo(P012, 1280, 1920, YARD), 'p_yard': photo(P046, 1280, 853, SOFT), 'p_street': photo(P048, 1280, 1920, GAME), 'p_corner': photo(P051, 1280, 1373, GAME),
}


def ground(plain):
    """A stand-in for the map: the street, the yard below it and the wall between them."""
    import bpy
    P, F = shape.ground(); me = bpy.data.meshes.new('street'); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); ob = bpy.data.objects.new('street', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain('street', (.23, .215, .195), .85))


if __name__ == '__main__': view.main(V, ground)
