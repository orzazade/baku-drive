"""Pictures of the theatre from fixed eyes, and from the spots where photographers stood (README.md, SOURCES.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
def sun(turn, high, strong=13., colour=(1, .97, .92), ev=-1.75):
    """turn: degrees against the clock from the right of the front, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME, DULL = sun(-115, 33), sun(-90, 60, 2.5, (1, 1, 1), -1.0); Y, F = -33.1, 1.5
def was(x, y, z, *rest): return (x, y + Y, z + F, *rest)          # the cameras were solved from the front wall and the floor before the doors
V = {
    'street': eye((9, Y - 46, 1.6), (0, Y, 9.), 70, (1600, 1000), GAME),
    'door': eye((-5, Y - 13, 3.0), (-4.2, Y, 5.2), 74, (1400, 1200), GAME),
    'corner': eye((46, Y - 32, 1.6), (12, Y + 10, 9.), 64, (1600, 1000), sun(-60, 33)),
    'back': eye((-44, Y + 112, 5.), (-2, Y + 58, 11.), 62, (1600, 1000), sun(150, 33)),
    'above': eye((-66, Y - 70, 60), (0, Y + 26, 8), 52, (1600, 1100), GAME),
    'steps': eye((27, Y - 13, 3.2), (19.5, Y, 4.6), 74, (1400, 1000), GAME),
    'head': eye((-6.5, Y - 9, 7.), (-4.5, Y, 14.6), 66, (1400, 1100), GAME),
    # beside photographs
    'photo_left': (was(1.598, -44.224, 2.495, -0.029, 0.215, 0.010, 2954.3), (3840, 2560), (560, 700, 3000, 1500), sun(-120, 48)),
    'photo_front': (was(0.578, -45.115, 1.998, -0.007, 0.323, 0.000, 3068.0), (3840, 2560), (300, 950, 3300, 1600), sun(-120, 48)),
    'photo_dull': (was(-13.300, -45.303, 0.208, 0.267, 0.219, -0.035, 2056.6), (1920, 1440), (0, 200, 1920, 1200), DULL),
    'photo_corner': (was(28.345, -26.587, 1.013, -0.771, 0.290, -0.009, 1133.4), (1280, 853), (0, 0, 1280, 853), DULL),
    'photo_night': (was(9.380, -37.534, 3.036, -0.195, 0.135, 0.028, 795.8), (960, 640), (0, 0, 960, 640), DULL),
    'photo_yard': (was(-31.183, 81.470, 6.272, 2.265, 0.275, -0.025, 676.9), (960, 640), (0, 0, 960, 640), sun(95, 40)),
    'photo_far': (was(35.050, -233.809, -3.074, -0.390, 0.052, 0.038, 1701.0), (1920, 1440), (1150, 550, 500, 350), DULL),
}
if __name__ == '__main__': view.main(V)
