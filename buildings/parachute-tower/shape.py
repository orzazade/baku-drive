"""The Parachute Tower as numbers. x, y, z in metres as in the finished file: zero is the terrace round the stone house at the foot, in the axis of the tower; -y looks to the sea promenade.
Heights and widths come from three photographs whose cameras were solved together (README.md)."""
import numpy as np
Z0 = -3.
HOUSE, WALL, FLOOR = 4.8, 1.6, 1.5                                       # top of the stone house, foot of its laid wall, sill of its door
HALF, CROWN = 3.30, 3.48                                                 # half its side at the wall and at the crown
half = lambda z: 2.98 - .0280*(np.asarray(z, float) - 9.23)             # half the side of the steel tower, one straight line from foot to top
LEVELS = [9.23, 17.58, 25.98, 34.56, 41.9, 53.73, 59.26, 63.60]         # where bars run round the tower; the last under the upper lookout
GALLERY = 25.98                                                          # the lower gallery
# the two decks of the clock: half side, underside and top of the rail of each
CLOCK, DECKS = 4.56, [(43.55, 46.15), (46.78, 49.30)]
LOOKOUT, LOOK_HALF, LOOK_RAIL = 63.66, 2.52, 65.03
CAGE, CAGE_HALF, RING, TIP = 69.72, .70, 71.36, 74.4
# landings of the stair: height and side (+1 to +x, -1 to -x), one list for each unbroken run
RUNS = [[(HOUSE, 1), (7.10, -1), (10.15, 1), (13.20, -1), (16.25, 1), (19.30, -1), (22.35, 1), (GALLERY, -1)], [(GALLERY, 1), (29.05, -1), (32.05, 1), (35.10, -1), (38.10, 1), (41.10, -1), (43.90, 1)],
        [(43.90, -1), (47.12, 1)], [(47.12, 1), (49.85, -1), (52.85, 1), (55.90, -1), (58.90, 1), (61.90, -1), (LOOKOUT + .12, 1)]]
CORE = .74                                                               # half the side of the frame that holds the stair
TIME, WARMTH = '16:30', '24°C'                                           # what the clock shows
