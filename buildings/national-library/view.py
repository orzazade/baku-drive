"""Pictures from the spots where the photographers stood, found by the solver (front, corner, old), and a few of our own.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
from view import eye
GAME, OLD, DULL = ((-.62, -.78, 33.), 5.2, (1, .97, .93), -.75), ((-.35, -.95, 58.), 5.2, (1, .97, .92), -.75), ((.2, -.9, 60.), .9, (1, .99, .97), -.25)
V = {
    'front': ((27.8402, -55.3095, 1.363, -.1819, .3657, .0343, 1100.3), (1620, 1080), (0, 0, 1620, 1080), DULL),
    'corner': ((79.3127, -56.8703, .5072, -.9712, .2243, .0231, 1534.), (1620, 1080), (0, 0, 1620, 1080), DULL),
    'old': ((81.473, -62.7759, 15.6175, -.9382, -.0693, -.0514, 2142.8), (1920, 1372), (0, 0, 1920, 1372), OLD),
    'arcade': eye((2., -44., 1.6), (-9., -29., 11.), 58, (1726, 1080), DULL),
    'walk': eye((-14., -58., 1.6), (18., -29., 11.), 70, (1920, 1200), GAME),
    'door': eye((22.3, -37.5, 1.7), (22.3, -25., 6.6), 78, (1500, 1500), GAME),
    'statue': eye((41.6, -39., 1.7), (42.9, -28.6, 10.7), 34, (1400, 1500), GAME),
    'side': eye((66., -4., 1.6), (44., 1., 9.5), 80, (1920, 1200), GAME),
    'back': eye((66., 62., 1.6), (22., 30., 9.), 66, (1920, 1200), ((.5, .85, 30.), 4., (1, .95, .88), -.6)),
    'court': eye((-24., 10., 1.6), (2., -8., 10.), 80, (1600, 1200), GAME),
    'above': eye((105., -95., 75.), (4., 0., 9.), 50, (1920, 1300), GAME)}


def ground(plain):
    """Street, paving and the lawn of the garden across the street."""
    import bpy
    def plane(name, col, x0, x1, y0, y1, z, rough=.85): bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1)/2, (y0 + y1)/2, z)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, 1); o.data.materials.append(plain(name, col, rough))
    plane('road', (.075, .077, .085), -900, 900, -900, 900, -.03); plane('paving', (.20, .19, .18), -110, 58, -39, 41, -.012); plane('street', (.19, .175, .16), -110, 58, 41.5, 52, -.014)


if __name__ == '__main__': view.main(V, ground)
