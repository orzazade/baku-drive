"""Pictures of State Flag Square: standing views, and the spots where photographers stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <FlagPole.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(compass, high, strong=12., colour=(1, .98, .95), ev=-1.75): a = radians(90 - compass - shape.PLACE[1]); return ((cos(a), sin(a), high), strong, colour, ev)
def city(x, y, z): a = radians(shape.PLACE[1]); (X, Y, Z), _ = shape.PLACE; dx, dy = x - X, y - Y; return (dx*cos(a) + dy*sin(a), -dx*sin(a) + dy*cos(a), z - Z)
GAME = sun(238, 33); LOW = sun(60, 33)          # the great stair looks to the north, away from the sun of the game; LOW lights it for a look at the stone
V = {
    'stairs': eye((236., -112., -7.8), (92., -30., 5.5), 58, (1500, 990), GAME),
    'stairs2': eye((210., -128., -7.8), (92., -38., 12.), 62, (1500, 1000), LOW),
    'whole': eye((420., -190., -7.), (-10., 10., 92.), 44, (1100, 1500), GAME),
    'above': eye((230., -210., 150.), (0., 15., 5.), 62, (1500, 1000), GAME),
    'behind': eye((-230., 190., 120.), (0., 15., 0.), 60, (1500, 1000), GAME),
    'foot': eye((38., 18., 13.1), (-3.8, 22., 19.), 66, (1500, 1000), GAME),
    'arms': eye((0., -8., 22.), (-3.6, 9., 14.5), 80, (1400, 1000), GAME),
    'map': eye((-34., 20., 17.), (-12., 22., 15.), 56, (1400, 900), GAME),
    'house': eye((52., -134., -7.8), (-10., -80., 6.), 62, (1500, 1000), GAME),
    'flag': eye((60., -150., 150.), (-34., 12., 178.), 36, (1500, 1000), GAME),
    'photo2013': eye(city(-988.5, -1579.6, 71.1), city(212., -2830., 30.), 8.4, (1600, 1400), sun(230, 40, 3.)),
    'far': eye((1500., -700., -8.), (0., 0., 60.), 12, (1500, 1300), GAME)}


def ground(plain):
    """A stand-in for the place: paving round the hill, higher at the back, the sea."""
    import bpy
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    p = plain('plaza', (.42, .36, .33), .8); mesh('sea', [(-9000, -9000, -11.5), (9000, -9000, -11.5), (9000, 9000, -11.5), (-9000, 9000, -11.5)], [(0, 1, 2, 3)], plain('sea', (.03, .09, .12), .15))
    h = lambda x, y: -9.5 + 9.5*np.clip((y + .3*(140 - x)*(y > 0) + 10)/70, 0, 1)
    X, Y = np.linspace(-260, 330, 60), np.linspace(-240, 260, 51); mesh('land', [(x, y, float(h(x, y))) for y in Y for x in X], [(j*60 + i, j*60 + i + 1, j*60 + i + 61, j*60 + i + 60) for j in range(50) for i in range(59)], p)
    for m in bpy.data.materials:                             # by day the lamps are off
        if m.name == 'Light' and m.use_nodes: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.


if __name__ == '__main__': view.main(V, ground)
