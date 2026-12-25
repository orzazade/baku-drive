"""Pictures of the stadium: the standing views, and the spots where the photographers stood (SOURCES.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye
def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands seen from the model: 0 behind it, 90 to its right, 180 before the front."""
    a = np.radians(east); return ((np.sin(a), np.cos(a), high), strong, colour, ev)
GAME = sun(120, 33)
B02 = (-18.01, -141.0, 1.96, .5137, .0994, .0018, 1767.); B01 = (5.92, -181.59, 1.91, -.4395, -.0978, -.0006, 1468.3); B03 = (108.05, -60.89, 1.70, -1.6111, .2004, -.0091, 1848.3)
B07 = (40.6, -66.3, 5.6, -.3244, .0129, .0022, 795.6); B08 = (-110.5, 8.8, 2.4, 1.4218, .0908, .0394, 779.1); B11 = (-51.27, 77.77, -8.65, 2.7479, -.0039, -.0099, 1694.6)
V = {
    'street': eye((10., -172., 1.6), (0., -108., 6.), 74, (1700, 950), GAME),
    'door': eye((-19., -140., 1.6), (2., -108., 6.4), 64, (1700, 1050), GAME),
    'corner': eye((116., -67., 1.6), (74., -82., 8.), 62, (1700, 1100), GAME),
    'low': eye((158., 26., .5), (126., 40., 4.), 74, (1700, 1050), GAME),
    'tower': eye((92., 107., -5.6), (60., 92., 6.), 72, (1300, 1500), GAME),
    'back': eye((30., 150., -5.6), (0., 95., 3.), 72, (1700, 950), GAME),
    'gate': eye((-9., -186., 1.6), (-8., -159., 3.2), 78, (1700, 900), GAME),
    'wheel': eye((6., -128., 2.), (0., -108., 13.6), 26, (1500, 1100), GAME),
    'porch': eye((3., -113., 1.7), (-9., -102., 5.), 80, (1700, 1200), GAME),
    'stand': eye((8., 40., -8.6), (4., 90., -1.5), 74, (1700, 900), GAME),
    'crown': eye((40., 70., -8.7), (59.3, 92., 9.), 42, (1200, 1500), GAME),
    'rear': eye((22., 128., -5.6), (14., 97., 1.), 46, (1700, 1000), GAME),
    'bend': eye((62., -8., 3.), (92., 28., -9.), 70, (1700, 1000), GAME),
    'above': eye((150., -230., 150.), (0., 0., -4.), 52, (1700, 1050), GAME),
    'top': eye((0., 14., 330.), (0., 14.5, 0.), 52, (1700, 1400), GAME),
    'bowl': eye((-52., 74., -8.6), (30., -60., 4.), 74, (1700, 1050), GAME),
    # as photographed (SOURCES.md): the same spot, the same lens
    'p_house': (B02, (2047, 1356), (0, 0, 2047, 1356), sun(150, 50, 11.)),
    'p_front': (B01, (2047, 1356), (0, 0, 2047, 1356), sun(150, 50, 11.)),
    'p_side': (B03, (2047, 1356), (0, 0, 2047, 1356), sun(150, 50, 11.)),
    'p_stands': (B07, (1600, 1065), (0, 0, 1600, 1065), sun(150, 50, 11.)),
    'p_round': (B08, (1600, 1048), (0, 0, 1600, 1048), sun(150, 50, 11.)),
    'p_field': (B11, (2047, 1356), (0, 0, 2047, 1356), sun(150, 50, 11.)),
}
def ground(plain):
    """A stand-in for the map: asphalt that falls to the back, a lawn at the foot of the wall."""
    import bpy
    def sheet(name, V, F, col, rough): me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], [tuple(int(i) for i in f) for f in F]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain(name, col, rough))
    P, F = shape.ground(); sheet('road', P, F, (.20, .195, .185), .85); l = np.linspace(-shape.END, shape.END, 200); l = l[np.abs(l) > 27]; p, n = shape.WALL.at(l); z = shape.land(l) + .03; k = len(l); G = np.concatenate([np.column_stack([p + n*o, z]) for o in (0, 4.6)]); i = np.array([j for j in range(k - 1) if l[j + 1] - l[j] < 5]); sheet('lawn', G, np.stack([i, i + k, i + k + 1, i + 1], 1), (.05, .085, .025), .9)
if __name__ == '__main__': view.main(V, ground)
