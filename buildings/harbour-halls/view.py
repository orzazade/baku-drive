"""Pictures of the harbour buildings. p19 and p15 stand where the photographers of 2019 and 2015 stood (solved, README.md); p15h is the same eye for the house, p15w for the west hall.
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
from math import radians, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye


def sun(compass, high, strong=5.2, colour=(1, .97, .93), ev=-.75): a = radians(compass - 21.8 + 0); return ((sin(a), cos(a), high), strong, colour, ev)
# compass 158 is out of the sea front: the model's own north (its +y) looks to compass 338, so a compass way c lies at c - 338 here
def true(c, *k): return sun(c - 338 + 21.8, *k)
def solved(x, y, z, yaw, pitch, roll, f, size, cut, s): return ((x, y, z, radians(yaw), radians(pitch), radians(roll), f), size, cut, s)
GAME, LAND, LATE = true(200, 33), true(60, 33), true(222, 17, 6., (1, .93, .84), -.9)
B = lambda x, y: solved(50.835 - x, 66.798 - y, 3.745, -132.842, 6.678, 1.143, 2472.655, (2360, 1196), (0, 0, 2360, 1196), true(140, 62, 5.5))
V = {'p19': solved(8.192, -49.929, 1.951, -17.287, 13.783, -.175, 2841.993, (3840, 2560), (0, 0, 3840, 2560), LATE), 'p15': B(0, 0), 'p15w': B(-65.09, .52), 'p15h': B(-29.5, 10.1),
     'p19h': solved(8.192 - 65.09 + 29.5, -49.929 + .52 - 10.1, 1.8, -17.287, 13.783, -.175, 2841.993, (3840, 2560), (3000, 1200, 840, 1000), LATE),
     'street': eye((14., -62., 1.6), (0., -20., 7.), 52, (1800, 1200), GAME), 'door': eye((-9.5, -32., 1.6), (-4., -24., 3.6), 62, (1500, 1200), GAME), 'corner': eye((34., -44., 1.6), (3., -8., 7.), 56, (1800, 1200), GAME), 'side': eye((46., 6., 1.6), (8., -2., 7.), 66, (1800, 1000), true(120, 33)),
     'north': eye((-22., 52., 1.6), (0., 20., 7.), 58, (1800, 1200), LAND), 'above': eye((62., -78., 58.), (0., 0., 4.), 44, (1800, 1300), GAME), 'close': eye((-13., -28.5, 1.7), (-8.4, -24.1, 2.7), 60, (1200, 1000), GAME),
     'hwest': eye((-42., -8., 1.6), (-6., 2., 5.), 60, (1800, 1100), true(250, 33)), 'hsouth': eye((-20., -46., 1.6), (0., -12., 5.), 54, (1800, 1100), GAME), 'heast': eye((36., 34., 1.6), (6., 8., 6.), 60, (1800, 1100), LAND), 'hnorth': eye((16., 52., 1.6), (-3., 18., 5.), 56, (1800, 1100), LAND), 'habove': eye((48., 60., 44.), (0., 2., 5.), 46, (1800, 1300), LAND)}
if __name__ == '__main__': view.main(V)
