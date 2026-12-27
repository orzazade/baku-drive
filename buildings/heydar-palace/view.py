"""Pictures of the palace from fixed eyes, and from the spots where photographers stood (README.md, SOURCES.md).
blender -b -t 5 --factory-startup -P view.py -- <glb> <out folder> <view ...> sky=<some .hdr> [scale=.5] [samples=48]"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import view
from view import eye
def sun(turn, high, strong=13., colour=(1, .97, .92), ev=-1.75):
    """turn: degrees against the clock from the right of the front, where the sun stands."""
    a = np.radians(turn); return ((np.cos(a), np.sin(a), high), strong, colour, ev)
GAME, DULL = sun(-115, 33), sun(-90, 60, 2.5, (1, 1, 1), -1.0); F = -32.7          # the solved cameras were measured from the front frame
V = {
    'street': eye((12, F - 52, 1.6), (0, F, 9.), 76, (1600, 900), GAME),
    'door': eye((-6, F - 14, 1.7), (-6.5, F + 4, 6.0), 72, (1400, 1200), GAME),
    'corner': eye((52, F - 34, 1.6), (14, F + 12, 9.), 66, (1600, 1000), sun(-60, 33)),
    'back': eye((47, F + 125, 1.8), (2, F + 72, 9.), 62, (1600, 1000), sun(120, 33)),
    'above': eye((-70, F - 90, 62), (0, F + 28, 8), 56, (1600, 1100), GAME),
    'left': eye((-60, F + 6, 1.7), (-26, F + 30, 7.5), 74, (1600, 1000), sun(-160, 33)),
    # beside photographs
    'photo_front': ((2.385, F - 170.158, 1.612, -.086, .038, -.007, 4212.7), (3840, 2160), (1480, 700, 1520, 620), sun(-55, 42)),
    'photo_air': ((-113.663, F - 336.228, 96.146, .331, -.267, .016, 3625.1), (3840, 2880), (1440, 1040, 800, 520), DULL),
    'photo_corner': ((34.855, F - 25.948, 1.972, -.675, .269, -.001, 787.2), (1000, 665), (0, 0, 1000, 665), sun(100, 30, 4., (1, 1, 1), -1.0)),
    'photo_road': ((17.437, F - 51.679, 1.407, -.308, .133, -.002, 1063.9), (800, 600), (0, 0, 800, 600), DULL),
    'photo_stairs': ((41.22, F - 56.999, 1.999, -.059, -.203, -.005, 2587.5), (3840, 2160), (0, 0, 2000, 760), sun(-55, 42)),
    'photo_back': ((47.47, F + 137.325, 1.836, -2.046, .017, -.021, 1380.8), (1920, 864), (0, 0, 760, 560), DULL),
    'photo_far': ((-91.501, F + 897.998, 9.089, -3.464, .133, .013, 3718.5), (1920, 1535), (1630, 1180, 260, 150), DULL),
}


def ground(plain):
    """A grey street, and ground.json on it. trees=<Trees.glb of trees/build.py> plants the trees."""
    import surround, importlib.util
    q = importlib.util.spec_from_file_location('own_ground', os.path.join(here, 'ground.py')); g = importlib.util.module_from_spec(q); q.loader.exec_module(g); surround.show(plain, here, g.AT, g.TURN, level=-.04, under=(.085, .085, .09))


if __name__ == '__main__': view.main(V, ground)
