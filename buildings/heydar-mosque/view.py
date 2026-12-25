"""Pictures from the spot where the photographer stood, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
GAME, GREY, REAR = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((-.3, -.5, 60.), 1.0, (1, 1, 1), .10), ((.3, .95, 33.), 5.2, (1, .97, .93), -.75)
A = -18.
V = {
    'photo': ((A + 8.59, -62.78, 1.60, .0222, .4497, .0138, 1194.4), (1920, 1440), (0, 0, 1920, 1440), GREY),
    'street': eye((A - 34., -58., 1.6), (A + 6., -12., 20.), 78, (1920, 1200), GAME),
    'door': eye((A + 3., -41., 1.7), (A, -16., 11.5), 64, (1300, 1700), GAME),
    'porch': eye((A + 19.5, -26.5, 1.7), (A + 10., -13.5, 9.6), 62, (1200, 1600), GAME),
    'hall': eye((A + 47., -40., 1.7), (A + 33., -6., 12.), 66, (1920, 1200), GAME),
    'corner': eye((A + 66., -46., 1.7), (A + 20., 0., 24.), 74, (1700, 1500), GAME),
    'back': eye((A - 48., 62., 6.), (A + 4., 8., 24.), 72, (1920, 1300), REAR),
    'side': eye((A + 78., 52., 7.), (A + 26., 8., 18.), 66, (1920, 1200), REAR),
    'above': eye((A - 52., -92., 78.), (A + 14., -4., 14.), 46, (1920, 1300), GAME),
    'dome': eye((A + 24., -58., 40.), (A + 0., 0., 35.), 40, (1500, 1200), GAME),
    'far': eye((A - 150., -260., 12.), (A + 10., 0., 24.), 28, (1920, 1000), GAME)}


def ground(plain):
    """Pale paving in front; the road behind lies higher."""
    import bpy
    g = plain('paving', (.52, .50, .46), .6); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, -770, 0)); bpy.context.object.data.materials.append(g)
    r = plain('road', (.05, .05, .055), .85); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 829.8, 4.4)); bpy.context.object.data.materials.append(r)


if __name__ == '__main__': view.main(V, ground)
