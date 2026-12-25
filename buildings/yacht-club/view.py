"""Pictures of the Yacht Club. `p14` stands where the photographer of 2014 stood (solved, README.md); p12 and n10 stand where two others must have stood, to about 5 m.
blender -b -t 5 --factory-startup -P view.py -- <YachtClub.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, bpy
import shape as S
from view import eye


def sun(compass, high, strong=12., colour=(1, .98, .95), ev=-1.75): a = radians(compass); return ((sin(a), cos(a), high), strong, colour, ev)
GAME, DULL, LATE = sun(238, 33), sun(238, 30, .6, (1, 1, 1), -1.0), sun(225, 20, 6., (1, .93, .8), -1.4)
f = lambda s, n, z: (*S.at(s, n), z)
V = {'p14': ((-924.557, 208.160, 51.584, np.pi/2 - 6.0185, -.0327, 0., 18030.35), (1920, 1292), (0, 680, 1460, 570), LATE),
     'p12': eye((-248., -9., 4.6), (0., -2.5, 6.2), 9.3, (1700, 1000), DULL), 'n10': eye((-178., 145., 2.5), (4., 12., 6.5), 17.5, (1700, 750), GAME), 'n05': eye((-95., 205., -1.9), (-2., 8., 5.), 21., (1700, 900), GAME),
     'street': eye((-243., 38., 1.7), (0., 2., 5.), 34, (1700, 900), GAME), 'pier': eye((-62., 9., 1.7), (0., -1., 7.), 58, (1500, 1050), GAME), 'front': eye(f(-1., 34., 1.7), f(-.4, 11., 7.6), 46, (1100, 1250), GAME),
     'boats': eye((-146., -48., -2.4), (-70., -6., 2.), 58, (1700, 950), GAME), 'sea': eye((120., -60., -1.4), (10., 0., 3.), 46, (1700, 850), GAME), 'above': eye((-190., -190., 120.), (-55., -45., 0.), 58, (1700, 1150), GAME), 'top': eye((-60., -70., 55.), (6., -8., 4.), 46, (1500, 1050), GAME), 'under': eye((-30., 40., -3.3), (6., 34., -1.5), 60, (1500, 900), GAME)}


def bay(plain):
    sea = plain('sea', (.022, .042, .050), .12); land = plain('land', (.36, .35, .33), .8); tree = plain('tree', (.045, .065, .025), .95)
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, S.WATER)); bpy.context.object.data.materials.append(sea)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-328.6, 30., -4.), rotation=(0, 0, radians(-9))); o = bpy.context.object; o.scale = (200, 1200, 7.96); o.data.materials.append(land)
    r = np.random.default_rng(3)
    for i in range(40): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r.uniform(2.5, 4.6), location=(r.uniform(-400, -275), r.uniform(-260, 300), 3.)); bpy.context.object.data.materials.append(tree)


if __name__ == '__main__': view.main(V, bay)
