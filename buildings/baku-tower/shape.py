"""Where everything of Baku Tower stands. Metres, x to the right of the front, y to the back (the avenue side is x+, the canopy is at y+ and x+), z up; the origin is the middle of the tower on the map.
Read off photographs of 2019, 2021 and 2026 in units of the picture (a storey is 5.07 of them), then K brings the tip to the known 276.3 m (README.md)."""
import numpy as np

PLACE = ((4710.1, 4790.9, 16.9), 59.7)
K = .857
HX, HY = 18.2, 15.6                            # half the shaft
RIM = (21.1, 18.35)                            # half the two rims with the steel balls: the outline of the map
STOREY, LINE0 = 5.07*K, 225.1*K                # height of a storey; the highest storey line, 192.9 m
up = lambda raw: LINE0 + np.asarray(raw, float)*K     # a height over the highest storey line, from the pictures
UPPER, LOWER = (float(up(3.9)), float(up(9.6))), (float(up(-169.5)), float(up(-163.7)))       # the rims, from and to
LINES = [float(LINE0 - STOREY*i) for i in range(32)] + [float(LINE0 - STOREY*(34.3 + i)) for i in range(7)]
CANOPY = (12.0, 13.6)                          # underside and top
COLUMNS = (22, 19)                             # panes on the front and on the side
TIP = 276.3

knots = lambda q: (lambda z, q=np.array(q, float): np.interp(np.asarray(z, float), up(q[:, 0]), q[:, 1]*K))
# the four leaves at the corners: height, how far the glass stands from the middle on the diagonal, its width
leaf = knots([(9.4, 25.4), (10.6, 26.3), (12.2, 27.7), (14., 29.), (15.8, 30.3), (18.8, 32.1), (22., 33.7), (26., 35.6), (30., 37.4), (36., 40.2), (37., 40.7)])
leaf_wide = knots([(9.4, 8.5), (15.8, 10.4), (26., 11.9), (36., 13.0)])
LEAF_TOP, LEAF_BACK = float(up(36.)), (25.5*K, float(up(33.5)))           # its top slopes down to here
# the four bays in the middle of the sides: height, how far they stand out before the shaft
BAY = np.array([(9.4, 2.7), (11.5, 3.5), (14., 4.9), (16.2, 6.1), (18.2, 7.5), (20.4, 9.4), (22.6, 11.2), (24.6, 12.4), (26.5, 12.9), (28., 12.8), (29.5, 12.2), (31., 11.1), (32.5, 9.3), (33.6, 7.2), (34.3, 5.), (34.7, 2.6), (34.8, .2), (34.8, -2.)])
BAY_WIDE = 15.4*K
wall = knots([(9.4, -1.6), (12., -1.6), (14., -1.35), (16., -.8), (18., .0), (20., .95), (24., 2.9), (31.6, 6.6)])                      # the glass between leaves and bays, before the shaft
ROOF = (float(up(31.4)), float(up(33.6)), 7.3*K)                         # the roof slab, from, to, how far before the shaft
# the open cone: height and radius; one flat band winds down round it, one turn each 7.35
cone = knots([(33.4, 23.0), (38., 21.8), (43.9, 19.2), (51.3, 14.4), (58.9, 9.3), (66.3, 4.6), (67.4, 3.5)])
TURN, BAND = 7.35, (66.3, 34.9)
