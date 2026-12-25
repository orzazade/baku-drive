"""Pictures from the spot of the photographer, found by the solver, and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape as S
from view import eye
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SIDE, REAR = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((-.95, -.25, 33.), 5.2, (1, .97, .93), -.75), ((.3, .95, 33.), 5.2, (1, .97, .93), -.75)
H = -S.LIFT + 1.6          # eyes of somebody in the street
VIEWS = {
    'front': ((-14.61, -82.51, -4.8, .185, .217, -.018, 1761.6), (1640, 660), (0, 0, 1640, 660), GAME),
    'corner': eye((-52., -58., H), (-2., 0., 10.), 50, (1920, 1200), GAME),
    'panel': eye((17., -47., .5), (12.5, -27., 6.), 40, (1300, 1300), GAME),
    'door': eye((-4.5, -39., 1.6), (1., -27., 3.6), 66, (1600, 1200), GAME),
    'south': eye((66., -22., H), (6., 0., 10.), 46, (1920, 1200), GAME),
    'back': eye((-30., 66., H), (0., 0., 10.), 50, (1920, 1200), REAR),
    'above': eye((-50., -95., 62.), (0., 0., 10.), 40, (1920, 1300), GAME)}


def ground(plain):
    """The terrace round the house, falling away to its edge at 46 m, and the street below it."""
    import bpy
    from math import sin, cos, pi
    pave, wall = plain('paving', (.17, .172, .176), .55), plain('terrace wall', (.36, .33, .28), .9); n = 96; rim = lambda r, z: [(r*cos(2*pi*i/n), r*sin(2*pi*i/n), z) for i in range(n)]
    V = rim(32., -.02) + rim(46., -2.2) + rim(46., -S.LIFT); me = bpy.data.meshes.new('terrace'); me.from_pydata(V, [], [list(range(n))] + [[k + i, k + i + n, k + (i + 1) % n + n, k + (i + 1) % n] for k in (0, n) for i in range(n)]); me.materials.append(pave); me.materials.append(wall)
    for f in me.polygons: f.material_index = int(f.index > n)
    bpy.context.collection.objects.link(bpy.data.objects.new('terrace', me)); bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, -S.LIFT)); bpy.context.object.data.materials.append(plain('street', (.10, .10, .102), .8))


if __name__ == '__main__': view.main(VIEWS, ground)
