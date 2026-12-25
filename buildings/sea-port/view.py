"""Pictures of the sea terminal from the spots where the photographers stood (found by a solver, README.md), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
DAY, SEA = ((-.55, -.65, 38.), 5.2, (1, .96, .90), -.75), ((.75, .45, 45.), 5.2, (1, .97, .92), -.75)
def solved(c, size, cut, sun): return tuple(c), size, cut, sun
def mine(a, b, wide, size=(1800, 1200), sun=DAY): return eye(a, b, wide, size, sun)
V = {
    'air': solved([5.4708, -100.6705, 23.3227, -.1095, -.2785, -.024, 1844.67], (1920, 960), (0, 0, 1920, 960), DAY),
    'corner': solved([-47.3058, -59.4968, 1.2829, .6991, .1613, -.0392, 1444.35], (1920, 887), (0, 0, 1920, 887), DAY),
    'right': solved([41.4763, -60.9178, 10.5597, -1.0245, -.1057, -.0378, 1723.28], (1920, 1226), (0, 0, 1920, 1226), DAY),
    'sea': solved([80.0897, 69.7281, .8478, -2.277, .1803, -.0023, 726.74], (600, 388), (0, 0, 600, 388), SEA),
    'sea2': solved([72.2793, 92.3321, .4, -2.3955, .1099, -.0247, 501.07], (600, 400), (0, 0, 600, 400), SEA),
    'end': solved([-52.5257, -63.9931, 3.1092, .1784, .0647, -.0148, 982.39], (400, 600), (0, 0, 400, 600), DAY),
    'front': mine((2., -62., 1.6), (0., -20., 8.), 78), 'court': mine((-9., -24., 3.9), (6., -4., 7.), 84), 'anchor': mine((-24., -34., 1.6), (-14., -24., 2.), 60), 'terrace': mine((34., 14.5, 3.8), (0., 13., 7.), 80, sun=SEA), 'quay': mine((-14., 44., 1.6), (4., 12., 7.), 80, sun=SEA), 'stair': mine((-58., 6., 1.6), (-41., -5., 6.), 70),
    'above': mine((-70., -95., 60.), (0., 0., 8.), 54), 'top': mine((75., 90., 75.), (0., 0., 8.), 54, sun=SEA)}


def ground(plain):
    """Car park and road to the avenue, paving round the house, lawns at both ends."""
    import bpy
    for name, col, w, d, x, y, z in (('road', (.09, .09, .092), 1600, 1600, 0, 0, -.06), ('paving', (.40, .385, .36), 120, 78, 0, 6, -.03), ('lawn right', (.075, .105, .032), 60, 60, 84, -2, -.02)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, d, 1); o.data.materials.append(plain(name, col, .8))


if __name__ == '__main__': view.main(V, ground)
