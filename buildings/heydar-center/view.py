"""Pictures of the Center: five standing views, and the spots where the photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
def sun(east, high, strong=13., colour=(1, .97, .92), ev=-1.95):
    """east: where the sun stands on the compass (0 north, 90 east); the model is turned 21 degrees against the map."""
    a = np.radians(east + 21); return ((np.sin(a), np.cos(a), high), strong, colour, ev)
GAME = sun(228, 33); GREY = sun(150, 50, 3., (1, .98, .95), -.35)
def spot(x, y, z, yaw, pitch, roll, f, cx, cy, W, H, s):
    """As photographed. The middle of the lens is not always the middle of the picture: the frame is made larger and cut."""
    w, h = 2*max(cx, W - cx), 2*max(cy, H - cy); return ((x, y, z, yaw, pitch, roll, f), (round(w), round(h)), (round(w/2 - cx), round(h/2 - cy), W, H), s)
V = {
    'street': eye((-62., -101., 1.6), (-28., -40., 14.), 74, (1700, 1100), GAME),
    'door': eye((-46., -79., 1.6), (-22., -36., 7.), 70, (1600, 1100), GAME),
    'corner': eye((-150., -70., 1.6), (-20., 5., 20.), 62, (1700, 1000), GAME),
    'back': eye((118., 128., 1.6), (30., 38., 24.), 62, (1700, 1100), sun(60, 33)),
    'above': eye((-190., -230., 190.), (0., 0., 8.), 40, (1700, 1200), GAME),
    'slits': eye((38., -96., 1.6), (66., -62., 9.), 72, (1600, 1100), GAME),
    'rim': eye((95., 62., 2.), (68., 35., 25.), 34, (1500, 1100), sun(60, 33)),
    'crest': eye((85., 130., 40.), (47., 74., 68.), 24, (1300, 1300), sun(60, 33)),
    'corner2': eye((-62., -74., 1.6), (-54., -52., 5.), 60, (1500, 1100), GAME),
    'nose': eye((-32., -38., 1.6), (-14., -5., 13.), 50, (1300, 1300), GAME),
    'knee': eye((-74., -78., 1.6), (-57., -57., 4.), 40, (1300, 1000), GAME),
    'heel': eye((62., 97., 1.6), (43., 78., 4.), 35, (1300, 1100), sun(60, 33)),
    'tip': eye((-50., -86., 1.6), (-36., -70., .8), 50, (1600, 1000), GAME),
    'foot': eye((4., -84., 1.6), (12., -68., 1.5), 50, (1600, 1000), GAME),
    'stairs': eye((-150., -108., 1.6), (-100., -62., 4.), 66, (1700, 1000), GAME),
    'fins': eye((8., 104., 1.6), (30., 70., 22.), 74, (1300, 1500), sun(300, 25)),
    # as photographed
    'p6': spot(-336.5, -185.5, -15.9, 1.2092, 0.1595, -0.0049, 1429.3, 960.0, 720.0, 1920, 1440, sun(242.0, 1.5)),
    'p5': spot(-351.4, -202.0, -15.6, 1.1792, 0.1739, -0.0084, 1429.6, 960.0, 720.0, 1920, 1440, sun(242.0, 1.5)),
    'p15': spot(-275.2, -148.3, -18.5, 1.1768, 0.0856, -0.0147, 1400.4, 960.0, 540.0, 1920, 1080, sun(127.7, 21.7)),
    'n00': spot(-246.3, -98.3, -5.8, 1.2252, 0.1075, -0.0032, 2934.4, 960.0, 640.0, 1920, 1280, GREY),
    'e02': spot(-169.8, -137.0, -7.5, 0.8469, 0.169, 0.0379, 1583.5, 881.2, 610.6, 1920, 1131, sun(178.7, 70.5)),
    'r08': spot(-56.9, -141.6, 2.4, 0.1169, 0.2774, 0.0336, 1863.6, 980.1, 423.7, 1920, 1232, sun(181.6, 70.5)),
    'e03': spot(-58.3, -131.2, 2.8, 0.6109, 0.1561, -0.0191, 1486.1, 959.9, 540.0, 1920, 1080, GREY),
    'e01': spot(-44.4, -114.3, 2.7, 0.4138, 0.1386, 0.0038, 1347.7, 500.7, 326.0, 1024, 657, sun(207.3, 28.9)),
    'r09': spot(-181.9, 28.0, -1.8, 1.7945, 0.2214, -0.0129, 1772.2, 1027.8, 523.4, 1920, 1085, sun(142.3, 56.9)),
    'r07': spot(122.8, 178.4, 1.0, 3.7724, 0.1863, 0.0463, 1858.4, 1046.1, 835.7, 1920, 1540, sun(84.4, 29.3)),
    'p13': spot(188.9, -134.1, 1.5, 5.3008, 0.1526, -0.0046, 1511.6, 960.0, 540.1, 1920, 1080, GREY),
    'r06': spot(190.8, -43.3, -0.5, 4.9492, 0.2734, 0.0477, 1551.6, 930.8, 586.3, 1920, 1128, sun(183.6, 70.5)),
}
def ground(plain):
    """A stand-in for the map: grass that falls away to the avenue in the west."""
    import bpy
    n = 241; x, y = np.meshgrid(np.linspace(-600, 600, n), np.linspace(-600, 600, n)); out = np.hypot(np.maximum(np.maximum(-137 - x, x - 110), 0), np.maximum(np.maximum(-129 - y, y - 90), 0)); z = -.06 - 2.4*np.clip(out/40, 0, 1) - np.clip(.115*((-x - y)/2**.5 - 134), 0, 20); me = bpy.data.meshes.new('ground'); i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel()
    me.from_pydata(np.stack([x, y, z], 2).reshape(-1, 3).tolist(), [], np.stack([i, i + 1, i + n + 1, i + n], 1).tolist()); ob = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plain('grass', (.055, .085, .025), .95))
if __name__ == '__main__': view.main(V, ground)
