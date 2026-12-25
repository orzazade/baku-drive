"""The Mirvari cafe as numbers. x, y, z in metres as in the finished file: zero is the floor under the middle of the shell; -y runs through one of the eight feet, to the avenue; +y to the sea.
The shell is eight saddles (z = h + a u² - b v²) that meet in eight sharp valleys, one over each foot. Its numbers come from two photographs and the street map (README.md)."""
import numpy as np
GROUND, Z0 = -2.75, -5.8                                                 # paving on the sea side; how far walls go down
FOOT, TIP = 7.86, 11.58                                                  # from the middle to the feet, to the tips of the petals
CROWN, PEAK, LOW, FALL = 3.89, 5.60, -.10, 2.30                          # height of the middle, of the tips, of the valley at its foot; how the valley falls
APO = 8.84                                                               # floor: from the middle to its sides
STAIR, EDGE, TREAD, RISE, STEPS = (3.33, 7.65), 7.20, .32, .15, 10       # the wide steps: along the side, top edge, one step
FASCIA = .62
STACK = (-10.8, .4, .47, 8.05)                                           # chimney: x, y, half side, top
E_, D_ = np.array([.92388, -.38268]), np.array([-.38268, -.92388])       # along the side with the steps, and out of it (towards the avenue)
ed = lambda e, d: np.multiply.outer(np.asarray(e, float), E_) + np.multiply.outer(np.asarray(d, float), D_)
DECK = [(-3.66, 8.84), (3.33, 8.84), (3.33, 7.20), (7.65, 7.20), (7.65, 8.84), (8.84, 8.84), (8.84, -3.66), (3.66, -8.84), (-3.66, -8.84), (-8.84, -3.66), (-8.84, 3.66)]          # corners of the floor (along, out)
SIGN = (-.27, 1.74, 7.50, 8.36, 2.02)                                    # wall of pebbles: along, out, height
FEET, PETALS = -90. + 45*np.arange(8), -67.5 + 45*np.arange(8)


def rim(s):
    """How far out the shell reaches at s: 0 on the middle line of a petal, 1 over a foot. In plan its edge runs straight from tip to foot."""
    a = np.radians(22.5)*np.abs(np.asarray(s, float)); t = np.array([FOOT*np.cos(np.radians(22.5)) - TIP, FOOT*np.sin(np.radians(22.5))]); k = TIP*np.sin(a)/(t[1]*np.cos(a) - t[0]*np.sin(a)); return np.hypot(TIP + k*t[0], k*t[1])


def height(r, s, soft=.20):
    """Middle of the shell at distance r from the middle; the valley is rounded by `soft` metres."""
    r, s = np.broadcast_arrays(np.asarray(r, float), np.abs(np.asarray(s, float))); w = np.maximum(r, .05)*np.radians(22.5); s = np.clip(1 - (np.sqrt(((1 - s)*w)**2 + soft**2) - soft*.35)/w, 0, 1)
    ridge = CROWN + (PEAK - CROWN)*(r/TIP)**2; valley = CROWN - (CROWN - LOW)*(r/FOOT)**FALL; return ridge - (ridge - valley)*s**1.88
