"""Pictures from the spots where the photographers stood, found by the solver (race, square, spring, old_city, sea, corner), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
from math import pi
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
# The numbers are in the axes of shape.py; the file is turned by half a turn, so the eyes are too.
def solved(x, y, z, yaw, p, ro, f, size, cut, sun): return ((-x, -y, z, yaw + pi, p, ro, f), size, cut, light(sun))
def light(s): (x, y, h), *r = s; return ((-x, -y, h), *r)
def mine(a, b, wide, size, sun): return eye((-a[0], -a[1], a[2]), (-b[0], -b[1], b[2]), wide, size, light(sun))
GAME, BACKLIT, SOFT, WEST = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((.5, .85, 40.), 5.2, (1, .95, .88), -.75), ((-.3, -.9, 60.), 1.6, (1, .98, .95), -.35), ((.45, .9, 24.), 5.2, (1, .90, .76), -.75)
V = {
    'race': solved(-54.886, -1175.747, -28.824, .024, .055, .001, 23162.066, (3543, 2197), (1380, 0, 1800, 1400), BACKLIT),
    'spring': solved(-59., -562., 2., .368, .094, -.024, 3246.332, (3840, 1773), (700, 600, 700, 700), SOFT),
    'square': solved(-54.89, -238.297, 1.7, .52, .114, -.015, 1561.439, (1600, 1200), (0, 120, 480, 660), SOFT),
    'sea': solved(-363.902, 696.124, -4.465, 2.855, .037, -.008, 6301.434, (3840, 2551), (330, 660, 740, 600), WEST),
    'corner': solved(-82.12, -20.67, .38, 1.825, .187, -.05, 1674., (1920, 1440), (0, 0, 640, 1080), SOFT),
    'street': mine((-30., -62., 1.6), (-12., -10., 16.), 78, (1920, 1300), GAME),
    'driver': mine((-60., -48., 1.25), (-20., -16., 7.), 70, (1920, 1080), GAME),
    'door': mine((-3., -42., 1.6), (1., -20., 5.6), 66, (1600, 1300), GAME),
    'under': mine((-9., -20., 1.6), (2., -12., 3.4), 80, (1600, 1100), GAME),
    'foot': mine((-32., -30., 1.6), (-30., -11., 11.), 62, (1300, 1700), GAME),
    'crown': mine((-60., -90., 96.), (-10., -5., 84.), 42, (1920, 1200), GAME),
    'back': mine((60., 120., 12.), (-4., 5., 45.), 58, (1500, 1700), WEST),
    'yard': mine((-20., 45., 3.), (-34., 10., 9.), 70, (1700, 1200), WEST),
    'south': mine((-105., -10., 1.6), (-45., -1., 40.), 64, (1300, 1700), GAME),
    'above': mine((-110., -130., 130.), (0., 0., 52.), 46, (1700, 1500), GAME)}


def ground(plain):
    """Grey paving, dark road round it."""
    import bpy
    if any(w in sys.argv for w in ('race', 'sea')): return           # these two stood lower than the square, far away
    for name, col, x, y, sx, sy, z in (('road', (.085, .085, .09), 0, 0, 1600, 1600, -.10), ('paving', (.30, .29, .27), 0, 0, 104, 56, -.02)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, 1); o.data.materials.append(plain(name, col, .75))


if __name__ == '__main__': view.main(V, ground)
