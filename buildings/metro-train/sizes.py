"""Sizes both cars share, in metres. x along the train (the cab looks to +x), y to the left, z = 0 on top of the rail; the middle of the car, half way between its bogies, is x = 0.

Known: 20.12 m and 19.14 m long, 2.69 m wide, 3.68 m high, floor 1.16 m (data of the 81-765 family), track 1.52 m, bogies 12.6 m apart.
Measured on two side views of the Baku cars (pictures straightened with the four wheels): doors every 4.65 m, leaves of 0.83 m, windows 1.44 m, stripe 1.97 to 2.07 m, 0.9 m between two bodies."""
import numpy as np

FLOOR, SIDE, LOW, HALF, SEAM, NOSE, CUT = 1.16, 1.343, .92, 9.57, 9.17, 10.55, 10.02
DOORS, WINDOWS, BOGIES, AXLE, WHEEL = (-6.975, -2.325, 2.325, 6.975), (-4.65, 0., 4.65), (-6.3, 6.3), 1.1, .43
LEAF, LEAF_LOW, LEAF_TOP, CLEAR, CLEAR_TOP = .83, 1.115, 3.205, .69, 3.09       # half the doorway outside, its foot and head; half the way through, its head
WIN = (.72, 2.085, 2.965)                                                       # half width, foot, head
GUTTER = (3.235, 3.315)
# half the cross-section from the lower edge to the ridge
PROFILE = [(1.262, .58), (1.302, .92), (1.327, 1.15), (1.341, 1.4), (1.343, 1.75), (1.343, 2.05), (1.336, 2.45), (1.322, 2.85), (1.304, 3.2), (1.296, 3.315)]
ROOF = [(1.296, 3.315), (1.272, 3.385), (1.222, 3.452), (1.14, 3.512), (1.02, 3.562), (.86, 3.603), (.66, 3.637), (.44, 3.661), (.22, 3.675), (0., 3.68)]
KINKS = [z for _, z in PROFILE[2:-1]]

DEEP, LILAC, PALE, TOP = '40309a', '9c62c0', 'a9b7ea', '5646b4'                 # paint: below, above, the line, the roof
BLACK, RUBBER, WHITE, GREY = '08080a', '161617', 'dcdbd6', 'b9bfc4'
NUMBER = {'HeadCar': '0481', 'MiddleCar': '0482'}                               # ours, no car of this number in the photos


def width(z): P = np.array(PROFILE + ROOF[1:]); return np.interp(z, P[:, 1], P[:, 0])
