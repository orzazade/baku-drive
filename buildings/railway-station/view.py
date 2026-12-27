"""Pictures of the station from fixed eyes, and from the spots where photographers stood (README.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
def sun(turn, high, strong=13., colour=(1, .97, .92), ev=-1.75):
    """turn: degrees against the clock from the right of the front, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME = sun(-115, 33)
W = -10.92                                                    # the front of the wings: the eyes below were measured from there
V = {
    # the five of every round
    'street': eye((9, -52, 1.6), (2, -11, 6.6), 74, (1600, 900), GAME),
    'door': eye((-6.5, -24, 1.6), (.4, -12, 4.6), 66, (1300, 1300), GAME),
    'corner': eye((66, -40, 1.6), (36, -8, 6.2), 62, (1600, 1000), sun(-60, 33)),
    'back': eye((-58, 46, 6.), (-14, 11, 8.), 62, (1600, 1000), sun(150, 33)),
    'above': eye((50, -72, 48), (3, -2, 6), 58, (1600, 1000), GAME),
    # beside photographs
    'photo2024': ((10.099, W - 67.425, 1.27, -.452, .097, -.003, 2739.), (3840, 1773), (0, 0, 3840, 1773), sun(-100, 58)),
    'front2016': ((-26.076, W - 98.883, 1.723, .238, .095, .018, 3597.), (3570, 2610), (100, 860, 3300, 1000), sun(-90, 60, 5., (1, 1, 1), -1.4)),
    'near2014': eye((-46.5, -23.5, 1.5), (-28.5, -9.5, 6.6), 66, (1600, 1200), sun(-150, 30)),
    'pavilion': eye((37, -28.5, 1.6), (36, -11, 9.0), 62, (1600, 1200), sun(-60, 45)),
    'northeast': eye((70, -30, 1.6), (47, -4, 7.5), 52, (1600, 1200), sun(-60, 50, 5., (1, 1, 1), -1.4)),
    'window': eye((-20, -17.5, 1.7), (-19, -10.9, 5.6), 74, (1400, 1300), GAME),
}


def ground(plain):
    """A grey street, and ground.json on it. trees=<Trees.glb of trees/build.py> plants the trees."""
    import surround, importlib.util
    q = importlib.util.spec_from_file_location('own_ground', os.path.join(here, 'ground.py')); g = importlib.util.module_from_spec(q); q.loader.exec_module(g); surround.show(plain, here, g.AT, g.TURN, level=-.04, under=(.085, .085, .09))


if __name__ == '__main__': view.main(V, ground)
