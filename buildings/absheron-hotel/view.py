"""Pictures from the spots where the photographers stood, found by the solver (avenue, square), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
from math import radians, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
BASE = -19.                    # the turn of the file in the city, as in first-outlines.json


def solved(x, y, z, yaw, p, r, f, size, cut, sun): return ((x, y, z, yaw, p, r, f), size, cut, sun)
def light(az, high, strength=5.2, col=(1, .97, .93), ex=-.75): return ((sin(radians(az - BASE)), cos(radians(az - BASE)), high), strength, col, ex)          # where the sun stands in the sky
def mine(a, b, wide, size, sun): return eye(a, b, wide, size, sun)
GAME, SUMMER, DULL, SEA, INLAND = light(255., 33.), light(200., 55.), light(200., 50., .9, (1, .98, .96), -.2), light(190., 33.), light(330., 25.)
V = {
    'avenue': solved(-90.737, -83.8035, 2.7024, .6725, .274, -.0263, 2953.8972, (1920, 4158), (0, 0, 1920, 3100), DULL),
    'corner': solved(70.652, -72.965, 2.564, -1.278, .386, -.014, 1404.766, (1536, 2048), (0, 0, 1536, 2048), SUMMER),
    'square': solved(-536.085, -11.0448, 1.8485, 1.2608, .1953, -.0001, 2200.2583, (1920, 1280), (1400, 640, 460, 460), SUMMER),
    'street': mine((-112., -30., 1.6), (-40., 4., 26.), 80, (1500, 1800), GAME),
    'driver': mine((-85., -62., 1.4), (-30., -20., 14.), 75, (1920, 1080), GAME),
    'door': mine((-74., 9., 1.6), (-42., -4., 7.), 85, (1700, 1100), GAME),
    'sea': mine((30., -130., 1.6), (-4., -20., 42.), 62, (1300, 1700), SEA),
    'lane': mine((52., -34., 1.6), (22., 6., 30.), 88, (1400, 1700), light(80., 30.)),
    'inland': mine((-70., 100., 1.6), (-8., 20., 36.), 65, (1400, 1500), INLAND),
    'balcony': mine((-62., -52., 40.), (-20., -24., 44.), 45, (1500, 1200), GAME),
    'above': mine((-130., -120., 160.), (-6., 0., 34.), 48, (1600, 1500), GAME)}


def ground(plain):
    import bpy
    for name, col, x, y, sx, sy, z, ro in (('road', (.06, .06, .062), 0, 0, 3000, 3000, -.14, .8), ('walk', (.30, .29, .28), -20, 0, 118, 104, -.01, .75)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, 1); o.data.materials.append(plain(name, col, ro))


if __name__ == '__main__': view.main(V, ground)
