"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
from math import radians, cos, sin, atan2
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, NORTH, SOFT, NOON = ((-.55, -.80, 33.), 12, (1, .97, .93), -1.75), ((.35, .95, 48.), 7., (1, .97, .94), -1.45), ((-.1, -.9, 45.), 5., (1, .97, .94), -1.25), ((.90, -.42, 26.), 12., (1, .96, .90), -1.75)
E = view.eye


def solved(gate, half, far, z, pitch, yaw, roll, f, size, sun):
    """A camera of the solver: half points beside the axis of the entrance at `gate` degrees, metres from the middle of the hall."""
    a = radians(gate + half*2.5); x, y = far*cos(a), far*sin(a); return ((x, y, z, atan2(-x, -y) + yaw, pitch, -roll, f), size, (0, 0, *size), sun)


V = {
    'gateD': solved(45., .203, 83.52, 1.37, .420, -.013, -.002, 654.5, (1340, 839), NORTH),
    'gateG': solved(-90., 1.57, 88.78, 1.97, .398, .040, -.012, 610.6, (1340, 769), SOFT),
    'avenue': solved(-90., -10.91, 192.3, -2.22, .132, -.004, -.015, 1736., (1340, 879), NOON),
    'stairs': E((-1.2, -88.6, -.5), (3.5, -60., 11.5), 70., (1340, 891), GAME),
    'street': E((18., -104., 1.6), (0., -60., 14.), 78., (1500, 1000), GAME),
    'door': E((-9., -74.5, 1.6), (0., -61., 2.6), 72., (1500, 1000), GAME),
    'legs': E((26., -68., 1.6), (30.5, -56., 3.2), 70., (1500, 1000), GAME),
    'house': E((-60., -92., 1.7), (-86., -45., 9.), 75., (1500, 1000), GAME),
    'back': E((-150., 40., 1.7), (-60., 10., 14.), 80., (1500, 1000), GAME),
    'above': E((95., -165., 95.), (-15., 5., 8.), 52., (1600, 1100), GAME),
    'inside': E((40., -78., 48.), (-10., 25., 22.), 60., (1500, 1000), GAME)}


def ground(plain):
    import bpy
    land = plain('land', (.10, .10, .095), .85); road = plain('road', (.055, .054, .05), .8)
    bpy.ops.mesh.primitive_cylinder_add(radius=79.4, depth=1, location=(0, 0, -.5), vertices=128); bpy.context.object.data.materials.append(road)
    for (x0, x1, y0, y1, z) in ((-400, 400, -900, -79.4, -4.), (-400, -3.6, -79.4, 900, -.02), (3.6, 400, -79.4, 900, -.02)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(land)


if __name__ == '__main__': view.main(V, ground)
