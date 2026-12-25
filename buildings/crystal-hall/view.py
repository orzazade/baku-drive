"""Pictures of the Crystal Hall: standing views, and the spot where a photographer stood (found by a solver, see README.md).
blender -b -t 5 --factory-startup -P view.py -- <CrystalHall.glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]
x, y, z as in the model. `night` puts the sun out and turns the lamps up."""
import sys, os
import numpy as np
from math import radians, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape
from view import eye


def sun(compass, high, strong=12., colour=(1, .98, .95), ev=-1.75): a = radians(90 - compass - shape.PLACE[1]); return ((cos(a), sin(a), high), strong, colour, ev)
def city(x, y, z): a = radians(shape.PLACE[1]); (X, Y, Z), _ = shape.PLACE; dx, dy = x - X, y - Y; return (dx*cos(a) + dy*sin(a), -dx*sin(a) + dy*cos(a), z - Z)
GAME = sun(238, 33)
V = {
    'street': eye((126., 30., 1.6), (84., 4., 9.), 78, (1500, 1000), GAME),
    'close': eye((99., 9., 1.6), (74., 13., 4.2), 80, (1500, 1050), GAME),
    'corner': eye((118., -124., 1.7), (40., -50., 8.), 70, (1500, 900), GAME),
    'back': eye((-140., 60., 1.7), (-60., 20., 9.), 70, (1500, 900), GAME),
    'above': eye((190., -150., 120.), (0., 0., 5.), 52, (1500, 1000), GAME),
    'inside': eye((88., 28., 2.1), (69., 4., 6.), 84, (1500, 1050), GAME),
    'skin': eye((128., 14., 14.), (80., 14., 12.), 34, (1300, 1200), GAME),
    'photo2013': eye(city(-988.5, -1579.6, 71.1), city(681.4 - 14, -2863.7, -14.), 7.4, (1600, 420), sun(230, 40, 3.)),
    'photo2025': eye(city(-1150., -330., 75.), city(657., -2868.8, -14.), 5.4, (1600, 460), sun(235, 62)),
    'night': eye((190., -150., 60.), (0., 0., 5.), 52, (1500, 900), sun(238, 1, .02, (.3, .4, 1.), 1.5))}


def ground(plain):
    """A stand-in for the place: pinkish paving, lawns, the sea."""
    import bpy
    def mesh(name, P, F, m): me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    flat = lambda q, z, m: mesh('land', [(*p, z) for p in q], [tuple(range(len(q)))], m)
    flat([(-9000, -9000), (9000, -9000), (9000, 9000), (-9000, 9000)], -2., plain('sea', (.03, .09, .12), .15)); flat([(-110, -260), (180, -260), (180, 420), (-110, 420)], -.03, plain('plaza', (.44, .38, .34), .8))
    for a, b, c, d in ((120, 160, -60, -10), (120, 160, 5, 60), (120, 160, 75, 130)): flat([(a, c), (b, c), (b, d), (a, d)], 0., plain('lawn', (.05, .09, .025), .95))
    for m in bpy.data.materials:                             # by day the lamps are off
        if m.name == 'Led' and m.use_nodes: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.
    if 'night' in sys.argv:
        for m in bpy.data.materials:
            if m.name in ('Led',) and m.use_nodes: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = 40.
            if m.name == 'Skin': b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.02, .06, 1., 1); b.inputs['Emission Strength'].default_value = .22
        w = bpy.context.scene.world
        def dark(*_):
            for n in bpy.context.scene.world.node_tree.nodes:
                if n.type == 'BACKGROUND': n.inputs[1].default_value = .012
        bpy.app.handlers.render_pre.append(dark)


if __name__ == '__main__': view.main(V, ground)
