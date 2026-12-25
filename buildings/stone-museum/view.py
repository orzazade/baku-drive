"""Pictures of the Museum of Stone. p15 and p19 stand where the photographers of 2015 and 2019 stood (solved, README.md).
nice blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
from math import radians, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye


def sun(compass, high, strong=5.2, colour=(1, .97, .93), ev=-.75): a = radians(compass - 148.); return ((sin(a), cos(a), high), strong, colour, ev)          # the model's +y looks to compass 148
def solved(x, y, z, yaw, pitch, roll, f, size, light): return ((x, y, z, radians(yaw), radians(pitch), radians(roll), f), size, (0, 0, *size), light)


NOON, MORNING, EVENING, GREY = sun(215, 45), sun(110, 35), sun(268, 42), sun(250, 50, 1.2, (1, 1, 1), .1)
V = {'p15': solved(-146.93, -172.69, 12.54, 42.05, .73, .47, 4597.49, (1920, 1278), EVENING), 'p19': solved(-40.03, -131.49, 10.2, 17.32, 1.28, .43, 7186.36, (3840, 2587), GREY),
     'street': eye((-30., -62., 1.6), (0., -10., 8.), 60, (1800, 1200), EVENING), 'door': eye((6., -32., 1.6), (11., -16., 4.), 62, (1500, 1200), EVENING), 'block': eye((-30., -38., 1.6), (-14., -27., 4.5), 58, (1500, 1200), EVENING),
     'sea': eye((-52., 62., 1.6), (-4., 8., 9.), 50, (1800, 1100), MORNING), 'west': eye((62., 40., 1.6), (14., 4., 9.), 56, (1800, 1100), NOON), 'above': eye((-62., -78., 62.), (0., -4., 6.), 44, (1800, 1300), EVENING), 'hill': eye((70., 60., 70.), (0., 0., 8.), 42, (1800, 1300), NOON),
     'close': eye((-27., 14., 1.7), (-23.1, 6., 4.6), 66, (1200, 1000), MORNING)}
if __name__ == '__main__': view.main(V)
