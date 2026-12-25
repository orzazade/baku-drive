"""Pictures from the spots where the photographers stood, found by the solver (front, air, street, pool, yard), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SUNNY, BACK, WESTERN, DULL = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((1., .15, 52.), 5.2, (1, .96, .90), -.75), ((.45, .9, 50.), 2.6, (1, .97, .92), -.5), ((-.75, -.65, 26.), 5.2, (1, .92, .82), -.75), ((.4, .8, 60.), 1.4, (1, .98, .95), -.35)
V = {
    'front': ((57.74, 72.48, 13.50, 3.1673, 0.0471, -0.0057, 1717.0), (2000, 1333), (0, 0, 2000, 1333), BACK),
    'air': ((115.95, 29.46, 19.57, -1.8333, -0.0527, 0.0072, 1334.7), (2000, 1333), (0, 0, 2000, 1333), SUNNY),
    'street': ((104.68, -22.58, 1.16, -1.2199, 0.1202, 0.0016, 3424.3), (1600, 2512), (0, 0, 1600, 2000), WESTERN),
    'pool': ((-30.79, 53.32, 6.98, 2.2561, 0.0054, -0.0004, 1016.8), (2000, 1540), (0, 205, 2000, 1335), BACK),
    'yard': ((18.96, 39.26, 8.89, -1.6220, 0.0763, 0.0035, 1002.2), (2000, 1368), (0, 0, 2000, 1335), DULL),
    'walk': eye((20., -38., 1.6), (50., -8., 13.), 74, (1920, 1200), GAME),
    'driver': eye((-60., -30., 1.25), (10., -8., 11.), 66, (1920, 1080), GAME),
    'door': eye((84., -26., 1.6), (67., -8., 4.), 62, (1700, 1300), GAME),
    'corner': eye((118., -34., 1.6), (70., -2., 14.), 60, (1500, 1700), GAME),
    'windows': eye((40., -30., 12.), (48., -8., 17.), 46, (1600, 1200), GAME),
    'garden': eye((88., 34., -2.2), (55., 16., 6.), 70, (1800, 1300), BACK),
    'terrace': eye((62., 27., 3.2), (56., 15., 1.2), 72, (1800, 1100), BACK),
    'court': eye((-32., 34., 1.6), (-5., 16., 7.), 70, (1800, 1200), BACK),
    'stair': eye((-52., 36., 4.), (-44., 10., 14.), 60, (1300, 1700), BACK),
    'north': eye((-125., -40., 1.6), (-80., 0., 13.), 60, (1600, 1300), GAME),
    'long': eye((-120., -75., 14.), (0., -8., 12.), 66, (2000, 1000), GAME),
    'above': eye((120., -110., 85.), (0., 0., 8.), 56, (1920, 1300), GAME)}


def ground(plain):
    """Paving and road in the front, the court of the pool, the lawn one storey lower."""
    import bpy
    def plane(name, col, x0, x1, y0, y1, z, rough=.8): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(plain(name, col, rough))
    plane('road', (.085, .085, .09), -900, 900, -900, -24, -.10); plane('paving', (.24, .21, .20), -120, 120, -24, 13, -.02); plane('court', (.42, .41, .39), -90, 20, 13, 60, 0.); plane('lawn', (.05, .10, .025), 19.5, 130, 13, 70, -3.9); plane('far', (.12, .13, .09), -900, 900, 60, 900, -4.); plane('water', (.01, .12, .20), -28, 0, 25, 40, .02, .05)


if __name__ == '__main__': view.main(V, ground)
