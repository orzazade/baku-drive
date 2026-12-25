"""The plan and the heights of the Crescent Mall and of the glass tower that stands on it, read off photographs and the map (README.md, "How the sizes were found").
Local axes as in first-outlines.json: x to the right seen from Neftchilar Avenue (west), y to the back (the bay), z up, metres, zero on the pavement.
Lines run against the clock, the outside to their right: front from the north-east corner, west wall, south wall from the west corner, east wall."""
import numpy as np
from way import Way

NE, KINK, SE, SW, NW = (-120.91, -30.62), (-118.71, 15.42), (-110.69, 31.37), (126.44, 31.32), (121.95, -21.20)
FRONT = Way([NE, (-101.69, -31.33), (-2.42, -34.91), (59.58, -31.08), NW], smooth=True)
WEST, SOUTH, EAST = Way([NW, SW]), Way([SW, SE]), Way([SE, KINK, NE])
STEP = 109.                                  # metres along the front: here the high part begins
C0 = tuple(FRONT.at(STEP, 0.)[:2])
CURVE = Way([(-8.55, 31.35), (-20., 27.3), (-26.9, 19.), (-27.9, 10.3), (-25.3, 2.8), (-21.95, -2.55), (-17.8, -8.95), (-14.7, -15.3), (-12.4, -23.), C0], smooth=True)          # the rounded east end of the high part, from the back to the front

FOOT = -3.2
SOFFIT = 6.17                                # the under side of everything that stands out over the ground floor
BOX, BOXCAP = 19.1, 19.36                     # top of the plates of the low part, top of its dark cap
LEDGE, WHITE, CAP = 28.5, 29.7, 30.0         # the high part: foot of the light band, its top, top of the cap
DECK, LOWDECK = 29.0, 18.7                   # the two roofs
PENT = 36.6                                  # top of the penthouse roof
RECESS = {'front': 2., 'west': 2., 'south': 2., 'east': 4.}

# The glass tower on the mall ("City Tower" on the map): a leaf with one full and one flat face, the same at every height, cut off slanting
MID = np.array([44.619, 3.276]); AXIS = np.array([-.5810, -.8139]); AXIS /= np.linalg.norm(AXIS); SIDE = np.array([-AXIS[1], AXIS[0]]); HALF, FULL, FLAT = 25.5, 38.2, 10.0
FLOOR, STRIP, LINE, PITCH = 3.82, .94, 47.25, 1.45
LOWROWS = [29.0, 33.25, 35.95, 37.62, 40.30, 42.27, 45.16, 47.25]          # below the thick line the panes are squarer
TOPS = {'south': 147.8, 'north-east': 136.5, 'nose': 156.}


def leaf(t, face):
    """The tower's outline: t from 0 (south corner) to 1 (north-east corner), on the 'full' face (to the west and the avenue) or the 'flat' one."""
    t = np.asarray(t, float); out = {'full': FULL, 'flat': -FLAT}[face]*4*t*(1 - t); return MID + np.multiply.outer((2*t - 1)*HALF, AXIS) + np.multiply.outer(out, SIDE)


def _plane():
    P = np.concatenate([leaf([0., 1.], 'full'), leaf([.5], 'full')]); return np.linalg.solve(np.column_stack([P, np.ones(3)]), [TOPS['south'], TOPS['north-east'], TOPS['nose']])


SLOPE = _plane()
def top(p): p = np.asarray(p, float); return p[..., 0]*SLOPE[0] + p[..., 1]*SLOPE[1] + SLOPE[2]          # height of the tower's upper edge over a spot
def tower(n=60): t = np.linspace(0, 1, n + 1); return np.concatenate([leaf(t, 'flat')[:-1], leaf(t[::-1], 'full')[:-1]])          # against the clock?


def line(w, a, b, n=60): return w.at(np.linspace(a, b, n), 0.)[:, :2]
def outline(): return np.concatenate([line(FRONT, 0, FRONT.long, 120), line(WEST, 0, WEST.long, 2)[1:], line(SOUTH, 0, SOUTH.long, 2)[1:], line(EAST, 0, EAST.long, 2)[1:-1], [KINK]])
def high(): return np.concatenate([line(FRONT, STEP, FRONT.long, 70), line(WEST, 0, WEST.long, 2)[1:], [(-8.55, 31.35)], line(CURVE, 0, CURVE.long, 50)[1:-1]])          # the plan of the high part
def low(): c = line(CURVE, 0, CURVE.long, 50)[::-1]; return np.concatenate([line(FRONT, 0, STEP, 60), c[1:], [SE, KINK]])          # the plan of the low part
def area(p): p = np.asarray(p, float); q = np.roll(p, -1, 0); return float((p[:, 0]*q[:, 1] - p[:, 1]*q[:, 0]).sum()/2)
