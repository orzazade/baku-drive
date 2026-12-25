"""The sizes of the carousel in metres. Zero is the axis, on the ground beside the terrace; the front (-y) is the middle of the bay the photographer of 2016 stood before, a little to its left. Heights here count from the
terrace, which lies TERRACE above zero. How they were found: README.md."""
from math import pi
TERRACE = .30
FOOT = -3.3                               # everything goes this far into the ground
N = 10                                    # bays
R0 = 9.                                   # flat work (u, d, z) is bent on a circle of this radius
HALF = pi*R0/N                            # half a bay
PIER, PIER_IN, PIER_W = 8.85, 8.32, .56   # outer and inner side of the piers, their width
ABACUS = 2.81, 2.97
ARCH = 1.40, 2.87                         # height of its middle, radius of the white lip
WALL = 8.85, 8.45                         # outer and inner face over the arches
GLASS = 8.45
TRANSOM = 2.79, 2.92
DOOR = 1.19                               # half the opening
BAND = 9.00, 5.05, 5.97                   # cornice: radius, foot and top of its flat part
TOP = 6.08
WAVE = 6.27                               # raised edge behind the crests
SHELL = 6.17, .33                         # middle and half width of the grey shells
ROOF = 8.80, 5.60, .50, 9.72              # cone: foot and top
CUPOLA = .66, 10.22, 11.05, 11.48         # radius, eaves, top of the dome, tip
FENCE, EDGE = 13.75, 14.60                # railing, edge of the terrace
RAIL = 1.11, 1.17                         # rail and posts
KIOSK = -10.30, -6.02, 1.20               # as seen from the photographer: middle and radius over corners
SEEN = 5.39                               # degrees from the photographer's line to the middle of the bay
FLOOR = .21, .33                          # rim of the turning floor
TURN = 6.95                               # its radius
DECK = 4.90, 2.27, 2.55                   # upper floor: radius, underside, top
CANOPY = 4.80, 5.12                       # ceiling that turns with it
