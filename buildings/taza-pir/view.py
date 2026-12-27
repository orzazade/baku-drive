"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
GAME, GREY, REAR = ((-.78, .62, 33.), 11.0, (1, .97, .92), -1.75), ((-.6, .4, 60.), 1.0, (1, 1, 1), .10), ((.7, .6, 33.), 11.0, (1, .97, .92), -1.75)
SIDE = ((-.25, .8, 45.), 11.5, (1, .97, .92), -1.75)                     # the sun of the long view from the left
T = lambda x, y, z: (y - 13.3, 1.8 - x, z)                               # from the drawing (x along the front, y to the back) to the model
V = {
    'street': eye(T(2., -28.5, 1.6), T(0, 0, 12.), 84, (1700, 1600), GAME),
    'left': eye(T(-20., -26., 1.7), T(-1, 2, 12.), 74, (1400, 1600), GAME),
    'door': eye(T(1.5, -9., 1.7), T(0, 3, 6.5), 80, (1300, 1600), GAME),
    'porch': eye(T(18., -9., 1.7), T(9., 2., 7.), 72, (1300, 1600), GAME),
    'side': eye(T(-20., 24., 3.2), T(-6, 8, 12.), 84, (1920, 1300), GAME),
    'dome': eye(T(-30., -10., 29.), T(0, 12, 17.), 44, (1600, 1200), GAME),
    'above': eye(T(-40., -75., 55.), T(4, 4, 2.), 50, (1920, 1300), GAME),
    'gate': eye(T(-14., 60., 3.2), T(-12, 34, 6.), 68, (1920, 1200), REAR),
    'park': eye(T(62., 30., 1.6), T(8, 12, 9.), 50, (1920, 1200), REAR),
    'fountain': eye(T(-6., -25., 2.2), T(0, -16.6, .7), 62, (1600, 1100), GAME)}
V.update({k: ((x, y, z, a, b, c, l), wh, (0, 0, *wh), GREY) for k, x, y, z, a, b, c, l, wh in (    # Taza_Pir_Mosque_13, _12, _5, _7 and the long view from the left, all from Commons
    ('photo13', -38.25, 1.976, 1.588, 1.5863, .4365, -.0029, 1059.4, (1920, 1285)), ('photo12', -38.43, 1.814, 1.451, 1.5869, .4122, -.0031, 844.6, (1920, 1285)),
    ('photo5', -41.53, 24.70, 2.838, 2.1453, .1017, -.0163, 1768.4, (1920, 2868)), ('photo7', -34.51, -25.07, 2.180, .8432, .1058, -.0225, 1209.1, (1920, 2868)),
    ('photoside', -17.45, 79.65, 4.046, 2.8900, .2001, -.0027, 3111.9, (1920, 1747)))})


V['photoside'] = V['photoside'][:3] + (SIDE,)
# drivers' eyes, 1.3 over the street: behind the gate, along the wall, from the park side
V.update({'crown': eye(T(-75., 15., 8.), T(0, 15.85, 18.2), 17.5, (1600, 1000), SIDE), 'drive': eye(T(-34., 78., 2.8), T(-6, 20, 11.), 58, (1700, 1200), REAR), 'lane': eye(T(24., 62., 2.8), T(2, 22, 10.), 62, (1700, 1200), REAR), 'south': eye(T(70., 4., -.5), T(12, 13, 10.), 46, (1700, 1200), ((.35, -.8, 33.), 11., (1, .97, .92), -1.75))})


def ground(plain):
    """The streets round the court lie at other heights: 1.5 m above it at the gate, below it on the side of the park."""
    import bpy
    g = plain('ground', (.20, .19, .18), .8); bpy.ops.mesh.primitive_plane_add(size=1600, location=(-845.0, 0, -.03)); bpy.context.object.data.materials.append(g)
    r = plain('road', (.05, .05, .055), .85); bpy.ops.mesh.primitive_plane_add(size=1600, location=(828.0, 0, 1.45)); bpy.context.object.data.materials.append(r); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, -829.5, -1.8)); bpy.context.object.data.materials.append(r)


if __name__ == '__main__': view.main(V, ground)
