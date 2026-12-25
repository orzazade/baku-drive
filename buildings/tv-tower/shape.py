"""The form of the TV Tower as numbers. x, y from its axis, z up from the ground at its foot. How they were found: README.md, "How the sizes were found"."""
import numpy as np
from math import radians

AXIS = (14.7, 5.2)            # where the axis stands in the axes of first-outlines.json
PLACE = ((-1626.9, -2063.7, 139.1), -65.)
Z0, TIP = -3.4, 310.          # the houses go down to HOUSE['foot']: the hill falls away on the west side
NICHE = radians(20.)          # the four tall niches of the foot look this way and at right angles to it (compass 5, 95, 185, 275)

SHAFT = ((-3.4, 7.3), (0., 7.22), (7.5, 7.1), (62.5, 6.0), (90., 5.25), (155.6, 4.5))          # height, radius
def shaft(z): return np.interp(z, *np.transpose(SHAFT))

# The four boxes at the foot: outer face and half width, at the base and where the hood begins; the pointed hood; the lattice in front
BOX = dict(z0=7.4, z1=58.4, top=62.2, out=(9.6, 8.25), half=(2.35, 2.12)); RAIL_ROWS, COLS = 56, 5
def box_at(z): t = (np.asarray(z, float) - BOX['z0'])/(BOX['z1'] - BOX['z0']); return BOX['out'][0] + (BOX['out'][1] - BOX['out'][0])*t, BOX['half'][0] + (BOX['half'][1] - BOX['half'][0])*t

# The round body: each storey has a band of ribs (radius, foot of the slope under it, lower edge, upper edge), and a strip of glass set back above it (radius, head)
STOREYS = ((7.5, 155.2, 156.3, 160.2, 6.8, 160.75), (9.35, 160.75, 161.6, 165.0, 8.6, 165.95), (12.9, 165.95, 167.1, 170.7, 12.1, 171.55), (15.1, 171.55, 172.7, 177.2, 0., 0.))
DOME = ((13.0, 176.4), (12.3, 178.2), (11.3, 180.2), (9.6, 182.4), (7.4, 184.4), (5.6, 185.5), (3.9, 186.1)); HOODS = 16
DRUM = (4.0, 185.6, 199.4)
DECKS = ((9.0, 188.4), (8.3, 199.2))                # radius, height of the two platforms with aerials

# The mast: (radius, foot, head, colour)
MAST = ((1.9, 199., 209.5, 'w'), (2.05, 209.5, 222.4, 'r'), (1.9, 222.4, 227.9, 'w'), (1.45, 227.9, 235.6, 'w'), (1.6, 235.6, 248.1, 'r'), (1.45, 248.1, 263.2, 'w'), (.95, 263.2, 273.8, 'r'), (.9, 273.8, 282.7, 'w'), (.60, 282.7, 302.1, 'r'), (.32, 302.1, 310., 'r'))
RINGS = ((4.8, 227.9), (4.4, 263.2), (3.4, 282.7), (1.9, 302.1))

# The round house at the foot and the long house to its south, from the map: way 1375055417 and way 1375091334 in the axes of the model
HOUSE = dict(r=21.8, line=3.9, top=7.4, foot=-8.); WING = ((-41.8, -8.9), (-33.6, -26.8), (11.2, -12.9), (-4.1, 17.6)); WING_TOP = 4.1
