"""All plans, heights and window rows of the hotel tower as numbers, measured on six solved photographs (README.md).

The house is the same on both sides of the diagonal through its north corner. So most of it is drawn once, for a `wing`: `a` metres along the outer wall from the north corner, `b` metres from
the outer wall inwards, z up. Wing 0 is the north-east side (the front, -y), wing 1 the north-west side."""
import numpy as np
HALF = 27.                                 # the north corner lies at x 27, y -27
T = 23.6                                   # how thick a wing is
Z0, S = 14.2, 3.726                        # floor of the lowest row of windows, height of a storey
F = [Z0 + S*i for i in range(28)] + [119.0, 122.8, 125.9]
TIP = 134.6
_z = np.array([13.4, 21., 29., 37., 45., 55., 63., 70.2, 77.8, 84.2, 91., 95.4, 99.8, 106.7, 112.6, 117.7, 121.9, 125.5, 129., 132.2, 134.6])
_a = np.array([45.7, 48.05, 50.2, 52., 53.05, 53.5, 53.1, 52.1, 50.3, 48.1, 45.0, 42.55, 39.8, 34.95, 30., 25., 20., 15., 10., 5., 0.])
_m = np.empty(len(_z)); _m[1:-1] = (_a[2:] - _a[:-2])/(_z[2:] - _z[:-2]); _m[0], _m[-1] = .32, -2.12


def W(z):
    """How far the sail reaches at the height z."""
    z = np.clip(np.asarray(z, float), _z[0], _z[-1]); i = np.clip(np.searchsorted(_z, z) - 1, 0, len(_z) - 2); h = _z[i + 1] - _z[i]; t = (z - _z[i])/h
    return (2*t**3 - 3*t**2 + 1)*_a[i] + (t**3 - 2*t**2 + t)*h*_m[i] + (3*t**2 - 2*t**3)*_a[i + 1] + (t**3 - t**2)*h*_m[i + 1]


def out(z):
    """Direction out of the edge of the sail, (along a, up)."""
    d = (W(np.asarray(z) + .05) - W(np.asarray(z) - .05))/(np.minimum(np.asarray(z) + .05, _z[-1]) - np.maximum(np.asarray(z) - .05, _z[0])); n = np.hypot(1, d); return 1/n, -d/n


K = lambda z: 38.6 + .0983*(98.2 - np.asarray(z, float))              # the glass core stands out this far (both ways), and further towards its foot
CORE = 38.                                                       # its two faces end here, between them stand the stepped bays
DRUM = 32.3, 25., 21.3, 17.6                                     # round hall: middle (both ways), edge of its roof, its glass, the doors in it

# Windows, one letter for 1.10 m, from 5.80 m on, the top row (row 4 from above) first. P pier, G glass, D dark panel, L open loggia, X dark louvres.
U0, M = 5.8, 1.1
ROWS = (tuple('''GGGPGGGGGGPGGPGGGGG
GGPDGGGPGGGGGDGGPGGGG
GGGPGGGLLLPGGGGGGGGPGGGG
GGPGGGGPGGGGGPLLPGGGGPGGGG
GGGGPGGDLLLLPGGGGGGPGGGGGGGG
LLLPGGGDGGGGGPGGPLLDLLLPGGGGGG
GGPDGGGPLLLPLLLLDGGDGGPGGPGGGGGG
GGGPLLLLLPGGGDGGPLLLLPLLLLDGGGPGGG
GGPGGPGDLLLLPLLDGGGPGGDLLLPGGGGPLLL
GGGGGGPGGDGGDGGGPLLLLPDLLLLDGGGGGPGG
GGGPGGGGPLLLLDGGDGGGGGPGGGGGDLLPGGGPGG
GGDLLLLPGGGGGPGGPLLLLPLLDLLLPGGGGGPGGG
GGGPGGGGGPLLLLDLLPGGGGPDGGGGDLLDPGGGGG
XXXXXXXXXXXXXPXXXGGPLLLLLLLLPGGPGGGPGG
GGGDLLLPGPGGGGGGPLLDLLPGGGGGDGGDGGPGGG
GGPLLLLDLLLLPGGGDGGDGGGGPLLLPGGGGPGPLLL
GGGPGGGPGGGGGPGGPLLLLLPGGGGPGGPGGGGGGPG
GGGPLLDGGPGGGDLLDDGGGGGGGPGGPGGGGGGPGGG
GGPGGGGPGGGGPGGGGGPGGGGGPLLLDLPGGGPLLLL
GGGGPGDGPLLLLDLLLLDGGGPGGDGGPGGGDPGGGPG
GGGPGGGPGGGGGPLLDLLDLLDLLPGGGGPGGGPLLL
GGGDGPGGGPLLLDGGPGDPGGPGGGPLDLLGGPGGG
GGDGLLLPGGGGGDGGDGPGGGGGPGGGPGDGGGPGG
GGGGGDDPGPGGGPGGPGDGGGDGGPGGDGPGGGG
GDGGPLLDPLLLLDLPGDPGGGDGGGGGPLDGGPGG
GGGPLLPGGGGPGDGGPGDGGGPLLLLPDGPGGGG
GGGGGGGPLLLLLPLLLDPGGPGGPGDGPGDGG'''.split()),)


def _row(piers, open_=(), dark=()):
    r = ['G']*42
    for a, b in open_: r[a:b + 1] = 'L'*(b + 1 - a)
    for a, b in dark: r[a:b + 1] = 'X'*(b + 1 - a)
    for p in piers: r[min(p, 41)] = 'P'
    return ''.join(r)


# the north-west side: number of each pier and the open loggias (from, to), read off two photographs taken at a sharp angle, good to one letter
ROWS += (tuple(_row(*r) for r in (
    ((2, 6, 10, 13, 17),), ((2, 5, 10, 17, 20),), ((2, 6, 9, 13, 23), ((10, 12),)), ((2, 5, 10, 17, 20, 25), ((18, 19),)), ((2, 7, 10, 16, 23), ((11, 15),)),
    ((2, 6, 10, 17, 20, 23, 27), ((3, 5), (21, 22), (24, 26))), ((2, 5, 10, 15, 20, 26, 29), ((11, 14), (16, 19))), ((2, 6, 12, 17, 20, 25, 31, 35), ((7, 11), (21, 24), (26, 30))),
    ((2, 5, 8, 10, 16, 19, 23, 26, 30, 36), ((11, 15), (17, 18), (27, 29), (37, 40))), ((2, 9, 13, 20, 25, 32, 38), ((21, 24), (27, 31))), ((2, 6, 11, 17, 26, 32, 36, 39), ((12, 16), (33, 35))),
    ((2, 5, 10, 17, 20, 25, 33, 39), ((6, 9), (21, 24), (26, 32))), ((2, 6, 12, 21, 26, 32, 37), ((14, 20), (33, 36))), ((2, 6, 10, 17, 23, 33, 36, 40), ((25, 32),), ((3, 5), (7, 9), (11, 16), (18, 19))),
    ((2, 6, 10, 12, 20, 26, 33, 39), ((7, 9), (21, 25))), ((2, 5, 10, 15, 20, 28, 33, 38, 40), ((6, 9), (11, 14), (29, 32))), ((2, 6, 10, 16, 20, 26, 32, 35), ((21, 25),)),
    ((2, 6, 10, 12, 22, 29, 33, 40), ((7, 9), (16, 21))), ((2, 5, 10, 15, 22, 28, 35, 39), ((29, 34),)), ((2, 7, 11, 22, 26, 33, 38), ((13, 21),)), ((2, 6, 10, 17, 30, 35, 39), ((18, 29),)),
    ((2, 8, 13, 20, 23, 26, 31, 38), ((14, 18),)), ((2, 10, 22, 29, 33, 39), ((4, 9),)), ((2, 10, 12, 17, 20, 30, 35, 40),), ((2, 7, 12, 19, 23, 33, 38), ((8, 11), (13, 18))),
    ((2, 6, 9, 15, 20, 26, 32, 36), ((7, 8), (27, 31))), ((2, 6, 9, 14, 18, 24, 29, 33), ((25, 27),)))),)
