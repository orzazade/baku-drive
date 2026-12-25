"""Pictures of the Mirvari cafe. `p11` and `p16` stand where the photographers stood (solved, README.md), so a picture can lie beside its photograph.
blender -b -t 5 --factory-startup -P view.py -- <MirvariCafe.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, bpy
import shape as S
from view import eye
TURN = 122.3


def sun(compass, high, strong=12., colour=(1, .98, .95), ev=-1.75): a = radians(compass - TURN); return ((sin(a), cos(a), high), strong, colour, ev)
GAME, DULL, SPRING = sun(238, 33), sun(238, 30, .6, (1, 1, 1), -1.0), sun(154, 46)
out = lambda e, d, z: (*S.ed(e, d), z)          # along the side with the steps, out towards the avenue
a = radians(147.18)
V = {'p11': ((1.066, -13.455, .771, -.088, .056, -.031, 2564.), (4032, 3024), (0, 0, 4032, 3024), SPRING),
     'p16': ((124.6*cos(a), 124.6*sin(a), -.41, np.arctan2(-cos(a), -sin(a)) - .032, .110, 0., 3197.), (4160, 3120), (1700, 1600, 800, 400), DULL),
     'street': eye(out(9., 40., .1), (0., 0., 1.6), 40, (1700, 900), GAME), 'steps': eye(out(8.6, 15.5, .1), out(3.5, 3., 1.6), 66, (1500, 1050), GAME), 'sea': eye((14., 26., -1.15), (0., 0., 1.), 56, (1700, 950), GAME), 'inside': eye((3.4, -4.6, 1.6), (-2.6, 4., 2.1), 84, (1500, 1050), GAME),
     'corner': eye((-27., -2., -1.15), (0., 0., 1.4), 50, (1700, 950), GAME), 'above': eye((-26., -34., 30.), (0., 0., .6), 38, (1500, 1050), GAME), 'rim': eye(out(6.6, 11.6, .6), out(3.4, 6.2, 1.5), 60, (1400, 1050), GAME)}


def park(plain):
    pave = plain('pave', (.36, .35, .33), .8); lawn = plain('lawn', (.07, .11, .035), .95); tree = plain('tree', (.045, .065, .025), .95); sea = plain('sea', (.03, .05, .06), .15)
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, S.GROUND)); bpy.context.object.data.materials.append(pave)
    c = S.ed(0., 70.); bpy.ops.mesh.primitive_cube_add(size=1, location=(*c, -4.), rotation=(0, 0, radians(-22.5))); o = bpy.context.object; o.scale = (150, 119.2, 5.0); o.data.materials.append(pave)
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 2060, S.GROUND + .02)); bpy.context.object.data.materials.append(sea)
    r = np.random.default_rng(3)
    for i in range(46):
        x, y = r.uniform(-70, 70), r.uniform(-95, -34); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r.uniform(2.5, 4.6), location=(x, y, 2.)); bpy.context.object.data.materials.append(tree)


if __name__ == '__main__': view.main(V, park)
