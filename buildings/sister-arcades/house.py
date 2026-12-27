"""Long house of the 1950s on Bakikhanov avenue: rows of three pointed arches and a door, tiny round balconies, loggias two floors high, iron balconies, a red belt and a red eave.
x along the avenue (to the west), y to the back, z up from the pavement. The parts are in kit/arcades.py, its sister house uses the same ones."""
import mason, arcades as k, stately as t, highflats as h, numpy as np
from faced import Side
from arcades import F2, F3, F4, F5, WALL, EAVE, FOOT

W, D = 32.27, 5.45                                                     # half the front, half the depth
KINDS = 'AMADAMADAMADAMADAMA'; P = 2*W/len(KINDS)


def lay():
    t.dice = np.random.default_rng(92); t.STONE = k.S; t.FRAME = k.WHITE; h.plain_panes(((.060, .072, .080), (.042, .052, .058), (.085, .100, .110)))
    s = Side((-W, -D), (W, -D)); k.front(s, 0., P, KINDS, 0., s.L, (-.03, s.L + .03), seed=2)
    k.plain(Side((W, D), (-W, D)), 19, 0., 2*W, (2, 5, 9, 13, 16), seed=32)
    for a, c in (((W, -D), (W, D)), ((-W, D), (-W, -D))): r = Side(a, c); k.plain(r, 3, .46, r.L - .46, seed=42)
    k.top(W, D, chimneys=[(x, 1.5) for x in (-26.,-12.,4.,19.,27.)])


def hull(): mason.hull.clear(); mason.hull_box(-W, W, -D, D, FOOT, EAVE)
