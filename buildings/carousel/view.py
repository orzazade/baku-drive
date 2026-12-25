"""Pictures of the carousel. p16 stands where the photographer of 2016 stood (solved, README.md).
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
from math import radians, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view, shape as Z
from view import eye


def sun(compass, high, strong=5.2, colour=(1, .97, .93), ev=-.75): a = radians(compass + 13.4); return ((sin(a), cos(a), high), strong, colour, ev)          # the model's +y looks to compass -13.4
A = radians(Z.SEEN); spot = lambda x, y, z: (x*cos(A) + y*sin(A), -x*sin(A) + y*cos(A), z + Z.TERRACE)          # from the photographer's axes to the model's
SOFT, EVENING, NOON = sun(200, 50, 1.6, (1, .99, .97), -.05), sun(265, 32), sun(190, 55)
W, H = 1920, 918; P16 = ((*spot(0., -21.137, .75), radians(-.887 + Z.SEEN), radians(1.405), radians(.725), 1005.7), (1975, 1474), (55, 0, W, H), SOFT)          # the photograph is a cut from a larger picture; its middle lies low
V = {'p16': P16, 'near': eye((-3., -15.6, 1.8), (-2.2, -8.5, 4.2), 68, (1500, 1300), SOFT), 'door': eye((1.2, -11.4, 1.8), (-.4, -4., 2.4), 74, (1500, 1200), SOFT), 'kiosk': eye((-19., -17.5, 1.7), (-11.5, -5., 1.9), 52, (1500, 1100), EVENING), 'back': eye((17., 24., 1.7), (0., 0., 3.6), 62, (1800, 1000), EVENING), 'above': eye((-24., -30., 25.), (0., 0., 2.5), 46, (1800, 1200), EVENING), 'roof': eye((6., 38., 60.), (0., 0., 3.), 32, (1500, 1200), NOON), 'panel': eye((-1.5, -13., 3.6), (-1.4, -9., 5.6), 50, (1500, 1200), SOFT)}
if __name__ == '__main__': view.main(V)
