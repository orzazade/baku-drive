"""Pictures from the spots where the photographers stood, found by the solver (hill, feb, may, walk, quay), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
from math import radians, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye
BASE = 120.                    # the turn of the file in the city, as in first-outlines.json


def spin(x, y): a, b = radians(BASE + 90), radians(BASE); return x*sin(a) + y*cos(a), x*sin(b) + y*cos(b)
def solved(x, y, z, yaw, p, r, f, size, cut, sun): return ((*spin(x, y), z + 1.7, yaw - radians(BASE), p, r, f), size, cut, sun)      # metres east and north of the middle of the mall
def light(az, high, strength=5.2, col=(1, .97, .93), ex=-.75): return ((*spin(sin(radians(az)), cos(radians(az))), high), strength, col, ex)          # where the sun stands in the sky
def mine(a, b, wide, size, sun): return eye(tuple(shape.out(a).tolist()), tuple(shape.out(b).tolist()), wide, size, sun)              # in the axes of the front: x to the right, y outwards
GAME, WINTER, MAY, DULL, EVENING = light(255., 33.), light(228., 24., 5.2, (1, .92, .80)), light(150., 58.), light(200., 50., .9, (1, .98, .96), -.2), light(287., 20., 5., (1, .86, .68))
V = {
    'hill': solved(-598.1258, -73.0731, 95.8254, 1.0284, 0.0209, 0.0086, 1489.1161, (1920, 1440), (1340, 800, 570, 340), DULL),
    'feb': solved(-623.9143, -114.298, 97.8306, 1.3828, -0.1528, -0.0053, 1559.5316, (1920, 887), (750, 260, 460, 240), WINTER),
    'may': solved(-538.1859, -194.3142, 85.3265, 0.9195, -0.0707, 0.0052, 1562.3985, (1920, 1124), (1180, 480, 600, 300), MAY),
    'walk': solved(-25.1891, 329.1904, -1.9226, 3.0735, 0.1561, 0.0295, 1489.0165, (1920, 1440), (480, 610, 940, 420), DULL),
    'quay': solved(-105.9153, -328.8675, 1.4378, 0.5998, 0.0162, -0.0025, 1460.1279, (1920, 1440), (60, 430, 860, 370), DULL),
    'street': mine((-28., 122., 1.6), (6., 60., 17.), 82, (1920, 1200), GAME),
    'driver': mine((60., 135., 1.25), (15., 60., 12.), 75, (1920, 1080), GAME),
    'door': mine((-8., 84., 1.6), (6., 62., 5.), 70, (1600, 1200), GAME),
    'stairs': mine((92., 92., 1.6), (45., 45., 13.), 75, (1600, 1300), GAME),
    'leg': mine((14., 63.5, 14.2), (26., 57., 21.8), 92, (1300, 1500), GAME),
    'sea': mine((60., -190., 3.), (-5., 0., 24.), 58, (1920, 1080), light(120., 40.)),
    'bud': mine((-60., 150., 60.), (0., 0., 58.), 21, (1400, 1500), GAME),
    'cafe': mine((95., -40., 1.6), (62., 5., 7.), 72, (1800, 1100), light(200., 45.)),
    'above': mine((90., 150., 125.), (0., 0., 22.), 52, (1700, 1300), GAME)}


def ground(plain):
    """Pale paving on the land side and round the foot, water on the other."""
    import bpy
    for name, col, x, y, sx, sy, z, ro in (('water', (.05, .085, .10), 0, 0, 5000, 5000, -2.1, .12), ('land', (.42, .39, .35), 0, 560, 1100, 900, -.02, .75), ('quay', (.36, .34, .32), 0, 10, 205, 210, -.03, .75)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=tuple(shape.out((x, y, z)).tolist()), rotation=(0, 0, radians(shape.TURN))); o = bpy.context.object; o.scale = (sx, sy, 1); o.data.materials.append(plain(name, col, ro))


if __name__ == '__main__': view.main(V, ground)
