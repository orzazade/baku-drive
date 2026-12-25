"""Pictures of the old pier: the two spots on the hill where photographers stood, the seafront walk, the pier itself.
blender -b -t 5 --factory-startup -P view.py -- <BayPier.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, bpy
import shape as S
from view import eye


def sun(compass, high, strong=12., colour=(1, .97, .92), ev=-1.75):
    p = S.en([(sin(radians(compass)), cos(radians(compass)))])[0]; return ((p[0], p[1], high), strong, colour, ev)
GAME, DULL = sun(238, 33, 12., (1, .98, .95)), sun(230, 40, .8, (1, 1, 1), -1.0)
H19, H23 = S.en([(-1864., -596.)])[0], S.en([(-1901., -689.)])[0]          # the hill in 2019 (solved) and in 2023 (from the place written in the picture)
walk = lambda u, d: S.SHORE + np.array([d, u])                              # d metres to the right along the shore, u metres inland
V = {
    'hill19': eye((*H19, 128.), (*S.ab([6., 0.]), 17.), 3.2, (1900, 760), sun(238, 25, 12., (1, .9, .76))),
    'hill23': eye((*H23, 118.), (*S.ab([-60., 0.]), 12.), 9., (1900, 700), DULL),
    'hill24': eye((*H23, 118.), (*S.ab([6., 0.]), 17.), 3.2, (1900, 760), DULL),
    'walk': eye((*walk(4, 130), 6.6), (*S.ab([0., 0.]), 12.), 34, (1600, 800), GAME),
    'walkwest': eye((*walk(-60, -420), 6.6), (*S.ab([0., 0.]), 12.), 34, (1600, 800), GAME),
    'deck': eye((*walk(-6, 0), S.DECK + 1.7), (*S.ab([0., 0.]), 12.), 62, (1500, 1000), GAME),
    'house': eye((*S.ab([-96., -22.]), S.SAND + 1.7), (*S.ab([4., 0.]), 15.), 62, (1500, 1000), GAME),
    'back': eye((*S.ab([60., 190.]), 3.), (*S.ab([4., 0.]), 14.), 34, (1500, 900), GAME),
    'above': eye((-260., -190., 150.), (-6., 70., 4.), 62, (1500, 1100), GAME)}


def sea(plain):
    water = plain('water', (.030, .050, .058), .12); bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, 0)); bpy.context.object.data.materials.append(water)
    land = plain('land', (.30, .29, .26), .8); c = walk(400, 0); bpy.ops.mesh.primitive_cube_add(size=1, location=(c[0], c[1] - .2, 0.)); o = bpy.context.object; o.scale = (1800, 799, 9.4); o.data.materials.append(land)


if __name__ == '__main__': view.main(V, sea)
