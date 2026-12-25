"""Pictures from the spots where the photographers stood, found by the solver (square, cat, night, roof), and a few of our own.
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
GAME, EVENING, DULL, SOUTH, NORTH = light(120., 33.), light(283., 24., 4.6, (1, .90, .76), -.2), light(200., 50., .9, (1, .98, .96), -.2), light(190., 40.), light(300., 33.)
V = {
    'square': solved(254.7529, -7.3585, 11.1878, -1.5118, -.165, -.0096, 1473.2996, (1920, 1080), (536, 70, 780, 340), EVENING),
    'cat': solved(173.5765, 1.249, 4.7445, -1.8519, .0554, -.019, 1291.2635, (1920, 1080), (740, 210, 1180, 420), EVENING),
    'night': solved(112.1842, -14.4279, 3.8393, -1.7025, .1763, -.0042, 1330.2555, (1920, 1080), (260, 160, 1660, 740), GAME),
    'roof': solved(-48.627, -92.4643, 77.0666, 1.2594, -.1273, -.0206, 1659.8742, (1920, 1440), (0, 1120, 1000, 320), DULL),
    'street': mine((92., -30., 1.6), (54., 4., 11.), 80, (1920, 1200), GAME),
    'driver': mine((95., 62., 1.4), (54., 10., 9.), 75, (1920, 1080), GAME),
    'door': mine((66., -58., 1.6), (54., -38., 7.), 80, (1500, 1500), GAME),
    'terrace': mine((72., -4., 9.), (52., 3., 16.), 75, (1700, 1200), GAME),
    'south': mine((-30., -76., 1.6), (18., -48., 9.), 82, (1920, 1100), SOUTH),
    'north': mine((66., 72., 1.6), (18., 47., 9.), 82, (1920, 1100), NORTH),
    'west': mine((-92., -10., 14.), (-44., 5., 13.), 85, (1920, 1100), NORTH),
    'above': mine((120., -110., 95.), (0., 0., 10.), 55, (1800, 1300), GAME),
    'plant': mine((62., -66., 46.), (30., -30., 20.), 60, (1800, 1200), GAME)}


def ground(plain):
    import bpy
    for name, col, x, y, sx, sy, z, ro in (('road', (.06, .06, .062), 0, 0, 3000, 3000, -.14, .8), ('walk', (.30, .29, .28), 2, 0, 136, 112, -.01, .75), ('square', (.36, .35, .34), 150, -4, 140, 90, -.02, .7)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, 1); o.data.materials.append(plain(name, col, ro))


if __name__ == '__main__': view.main(V, ground)
