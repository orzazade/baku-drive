"""Pictures from the spots where the photographers stood, found by the solver, and a few of our own.
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48] [trees=<Trees.glb of trees/>]"""
import sys, os
from math import sin, cos, radians
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, surround
from ground import AT, TURN
A = radians(-4.2)
def stood(x, y, z, yaw, p, r, f): return (-11.7 + x*cos(A) - y*sin(A), -22.5 + x*sin(A) + y*cos(A), z - .08, yaw - A, p, r, f)      # from the axes of the corner front
# where the sun came from (x, y, height in degrees), its strength and colour, the exposure
GAME, NOON, DUSK = ((-.62, -.70, 33.), 12, (1, .97, .93), -1.75), ((.62, -.72, 52.), 12., (1, .95, .87), -1.75), ((.9, .5, 12.), 1.5, (1, .9, .8), .1)
E = view.eye; W = lambda x, y, z: stood(x, y, z, 0, 0, 0, 1)[:3]
V = {
    'front': (stood(.3597, -21.3215, 2.7498, .0185, .1007, -.0108, 1138.9), (1643, 2176), (0, 0, 1643, 1259), NOON),
    'left': (stood(-35.8427, -31.7731, 1.5641, .6267, .2881, .0094, 2927.2), (1920, 2418), (0, 0, 1920, 2418), DUSK),
    'street': E(W(6., -36., 1.7), W(2., 0., 10.5), 66., (1700, 1300), GAME),
    'door': E(W(1.5, -11.5, 1.7), W(.2, 0, 4.6), 62., (1500, 1400), GAME),
    'driver': E(W(9., -19., 1.3), W(-1., 0., 7.5), 74., (1900, 1300), GAME), 'face': E(W(12.5, -3., 1.7), W(12.6, 7., 7.2), 14., (1300, 1300), NOON),
    'corner': E(W(9., -11., 1.7), W(5.0, 2., 10.), 62., (1200, 1600), NOON),
    'right': E(W(34., 2., 1.7), W(20., 14., 9.5), 74., (1700, 1300), GAME),
    'wing': E(W(24., 5., 1.7), W(22., 16., 10.), 78., (1300, 1500), GAME),
    'back': E(W(-30., 60., 38.), W(2., 10., 14.), 40., (1600, 1200), GAME),
    'top': E(W(-6., -30., 30.), W(0., 6., 28.), 40., (1200, 1500), GAME),
    'above': E(W(-34., -52., 46.), W(4., 8., 10.), 44., (1700, 1300), GAME)}
if __name__ == '__main__': view.main(V, None if 'road' in sys.argv else lambda plain: surround.show(plain, here, AT, TURN))
