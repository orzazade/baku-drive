"""Pictures of the hall from fixed eyes, and from the spots where photographers stood (README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
def sun(turn, high, strong=13., colour=(1, .97, .92), ev=-1.75):
    """turn: degrees against the clock from the right of the front, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME = sun(-60, 33)
V = {
    # the five of every round
    'street': eye((30, -66, 1.6), (36, -25, 14), 82, (1600, 1100), GAME),
    'door': eye((44, -39, 1.6), (50, -22, 7.0), 74, (1500, 1200), GAME),
    'corner': eye((104, -62, 1.6), (52, -8, 19), 72, (1500, 1200), GAME),
    'back': eye((-6, 62, 7.6), (18, 14, 17), 80, (1600, 1200), sun(60, 40)),
    'above': eye((112, -92, 78), (18, -2, 14), 56, (1600, 1100), GAME),
    # beside photographs
    'photo2024': ((91.65, 109.97, 1.27, -2.4452, .097, -.003, 2739.), (3840, 1773), (0, 0, 2100, 1773), sun(20, 58)),
    'front2017': ((61.096, -62.503, 1.499, -.285, .5086, -.0159, 943.8), (928, 1292), (0, 0, 928, 1292), sun(-60, 60, 3., (1, 1, 1), -1.0)),
    'terrace2017': ((6.650, 70.326, 7.701, 2.9674, .1826, .035, 1189.8), (1920, 1213), (0, 0, 1920, 1213), sun(60, 60, 3., (1, 1, 1), -1.0)),
    'terrace': eye((-20, 38, 7.5), (20, 22, 13), 70, (1600, 1100), sun(60, 45)),
    'end': eye((104, 6, 1.6), (62, 2, 9.), 76, (1600, 1100), sun(-20, 40)),
    'under': eye((30, -20.8, 2.1), (60, -21.6, 3.6), 80, (1500, 1100), GAME),
    'tower': eye((24, -58, 1.6), (47, -19, 38), 58, (1100, 1500), GAME),
}


def ground(plain):
    """A grey street, and ground.json on it. trees=<Trees.glb of trees/build.py> plants the trees."""
    import surround, importlib.util
    q = importlib.util.spec_from_file_location('own_ground', os.path.join(here, 'ground.py')); g = importlib.util.module_from_spec(q); q.loader.exec_module(g); surround.show(plain, here, g.AT, g.TURN, level=-.04, under=(.085, .085, .09))


if __name__ == '__main__': view.main(V, ground)
