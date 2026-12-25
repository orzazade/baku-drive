"""Pictures of the mall from the spots where the photographers stood (found by a solver, README.md), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
DAY, NOON = ((.55, -.72, 42.), 5.2, (1, .96, .90), -.75), ((.70, -.45, 50.), 5.2, (1, .97, .92), -.75)
def solved(c, size, cut, sun): return tuple(c), size, cut, sun
def mine(a, b, wide, size=(1800, 1200), sun=DAY): return eye(a, b, wide, size, sun)
V = {
    'avenue': solved([110.1543, -116.5577, 1.5, -0.6881, 0.2661, -0.0093, 631.9761], (982, 488), (0, 0, 982, 488), DAY),
    'junction': solved([149.7734, -115.9055, 1.3854, -0.7439, 0.1806, -0.0062, 730.98], (1089, 440), (0, 0, 1089, 440), DAY),
    'side': solved([143.6852, -34.8416, 8.7617, -1.0383, 0.1613, 0.0101, 447.8153], (1131, 424), (0, 0, 1131, 424), DAY),
    'right': solved([151.3768, -114.9569, 1.6051, -0.8759, 0.1547, -0.0054, 860.6051], (1019, 469), (0, 0, 1019, 469), DAY),
    'leftnight': solved([-114.9005, -102.007, 1.2858, 0.8298, 0.2261, -0.0039, 855.8238], (1280, 622), (0, 0, 1280, 622), DAY),
    'left': solved([-128.1218, -70.637, 0.283, 0.9075, 0.0293, -0.0024, 743.1559], (1540, 1612), (40, 0, 1500, 1000), DAY),
    'porch': mine((118., -82., 1.6), (87., -48., 8.), 74), 'gate': mine((101., -63., 1.6), (87., -48., 5.), 74), 'stone': mine((8., -78., 1.6), (30., -62., 11.), 74), 'terrace': mine((-18., -61., 13.7), (30., -56., 15.), 84), 'under': mine((62., -66., 1.6), (90., -58., 20.), 80), 'steps': mine((-108., -76., -.2), (-88., -52., 5.), 74),
    'back': mine((60., 120., 1.8), (10., 55., 9.), 80, sun=((.4, .8, 40.), 5., (1, .96, .9), -.75)), 'backleft': mine((-125., 60., .5), (-70., 10., 9.), 80, sun=((-.6, .5, 40.), 5., (1, .96, .9), -.75)), 'above': mine((150., -190., 120.), (0., -5., 8.), 52), 'top': mine((-160., 150., 130.), (0., 0., 8.), 52, sun=((.4, .8, 45.), 5., (1, .96, .9), -.75))}


def ground(plain):
    """Road and pavement; at the left corner the pavement lies lower, here it is flat."""
    import bpy
    for name, col, w, d, x, y, z in (('road', (.10, .10, .102), 1600, 1600, 0, 0, -1.98), ('paving', (.42, .40, .37), 240, 60, 90, -62, -.03), ('car park', (.12, .12, .12), 300, 400, 215, 70, -.05)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, d, 1); o.data.materials.append(plain(name, col, .8))


if __name__ == '__main__': view.main(V, ground)
