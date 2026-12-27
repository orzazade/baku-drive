"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, surround
from ground import AT, TURN
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, SUN36, SOFT = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((-.30, -.95, 60.), 12., (1, .97, .93), -1.75), ((-.9, -.3, 60.), 4., (1, .97, .94), -.95)
E = view.eye; M = 600                              # the pictures' middles lie off the optical axis: a larger picture is cut
def cam(c, size, x, y): W, H = size; return (c, (W + 2*M, H + 2*M), (M - x, M - y, W, H))
V = {
    'corner': (*cam((-18.3936, -16.1279, 1.7559, .9656, .2523, .0405, 1583.), (1280, 1920), -52, 30), SUN36),
    'long': (*cam((-17.1489, -18.5152, .6898, .8099, .216, -.0072, 1232.35), (1280, 967), 9, 301), SOFT),
    'door': (*cam((-16.8238, -.0471, -.0298, 1.663, .2487, -.0043, 1495.85), (1280, 1862), 18, 508), SOFT),
    'niche': E((-19., -8.5, 1.7), (-7.6, -9.8, 10.2), 20., (1300, 1500), SUN36), 'driver': E((-13.5, -26., 1.3), (-6.2, -8., 6.2), 62., (1600, 1200), GAME),
    'south': E((-3.5, -19.5, 1.7), (.5, -11.5, 5.4), 72., (1500, 1200), SUN36),
    'portal': E((2.2, -17.2, 1.5), (2.2, -11.8, 1.9), 62., (1100, 1400), SOFT),
    'window': E((-13.2, -7.2, 1.7), (-7.3, -6.6, 2.7), 50., (1100, 1400), SOFT),
    'tower': E((-14.6, -13.2, 1.7), (-7.5, -9.8, 8.8), 50., (1200, 1500), SUN36),
    'street': E((-19., 34., 1.7), (-5., 3., 5.6), 52., (1600, 1200), GAME),
    'above': E((-34., -36., 30.), (-1., -1., 6.), 34., (1600, 1300), GAME),
    'yard': E((30., 24., 22.), (0., 0., 6.), 40., (1500, 1200), ((.7, .5, 35.), 12, (1, .97, .93), -1.75))}
def ground(plain):
    """The far side of the street lies lower than the wall; the photograph of the door was taken from there."""
    import bpy
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -.46 if set(sys.argv) & {'door', 'portal'} else -.02)); bpy.context.object.data.materials.append(plain('land', (.10, .10, .10), .8))
if __name__ == '__main__': view.main(V, ground if set(sys.argv) & {'door', 'portal'} else lambda plain: surround.show(plain, here, AT, TURN))
