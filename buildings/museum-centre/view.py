"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
from math import radians
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import view
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure. South is (-.53, -.85) here
GAME, SIDE, NOON, HAZE, BACK = ((-.55, -.83, 33.), 5.2, (1, .97, .93), -.75), ((-.95, -.30, 33.), 5.2, (1, .97, .93), -.75), ((-.30, -.95, 48.), 5.2, (1, .97, .93), -.75), ((-.62, -.80, 38.), 4.2, (1, .97, .93), -.72), ((-.80, .60, 33.), 5.2, (1, .97, .93), -.75)
E = view.eye
def solved(x, y, z, yaw, pitch, roll, f, size, pp, sun):
    """A solved camera. pp: how far the middle of the lens lies beside the middle of the picture; the picture is then cut out of a larger one."""
    W, H = size; L, T = int(max(0, -2*pp[0]*W)), int(max(0, -2*pp[1]*H)); w, h = W + int(abs(2*pp[0]*W)), H + int(abs(2*pp[1]*H)); return ((x*4.70, y*4.70 - 21.15, z*4.70 + 1.95, radians(yaw), radians(pitch), radians(roll), f*max(size)), (w, h), (L, T, W, H), sun)
V = {
    'west': solved(-22.72, -9.02, .02, 68.8, 1.6, 1.4, 1.45, (1200, 785), (.009, .013), GAME), 'east': solved(12.98, -12.14, -.12, -42.9, 7.2, -.6, 1.71, (1500, 1092), (.044, -.038), NOON),
    'pool': solved(-5.25, -43.13, -.05, 8.6, .1, -.1, 1.26, (3840, 2880), (.034, .015), HAZE), 'slide': solved(-5.44, -68.08, -.05, 4.7, 2.4, 1.2, 3.31, (2080, 1350), (.014, .040), NOON),
    'door': E((-7., -36., 1.65), (1.5, -17., 6.2), 72., (1500, 1300), GAME), 'head': E((-9., -40., 3.), (-9.5, -21., 16.), 34., (1400, 1300), GAME), 'street': E((-34., -62., 1.6), (0., -20., 9.), 70., (1800, 1000), GAME),
    'side': E((-70., -14., 1.6), (-26., 4., 9.), 66., (1700, 1100), SIDE), 'back': E((44., 62., 1.6), (6., 21., 9.), 74., (1800, 1100), BACK), 'inside': E((-24., -19., 3.6), (6., -17.5, 8.), 84., (1500, 1200), GAME), 'lamp': E((-24., -34., 1.7), (-18.8, -23.6, 5.), 58., (1000, 1300), GAME),
    'above': E((-62., -78., 62.), (0., -2., 10.), 48., (1800, 1200), GAME), 'top': E((0., -1., 160.), (0., 0., 0.), 24., (1400, 1200), GAME), 'tower': E((-594., -107., 34.), (-14., -6., 13.5), 5.6, (1680, 1140), GAME)}


def ground(plain):
    """Pale paving slabs."""
    import bpy
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.012)); bpy.context.object.data.materials.append(plain('paving', (.20, .19, .18), .8))


if __name__ == '__main__': view.main(V, ground)
