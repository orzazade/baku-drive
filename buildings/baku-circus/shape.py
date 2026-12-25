"""The Baku State Circus as numbers. Metres; the front looks to -y, z = 0 is the terrace before the doors. How they were found: README.md.
The house is a wheel of 40 bays. Bay 0 is the middle of the front, bay 1 the next one to the right seen from the street, bay 20 the middle of the back."""
import numpy as np
from math import radians, tan
BAYS = 40; STEP = radians(360/BAYS)
WALL, FIN, GLASS = 30.10, 31.05, 29.25           # radius of the wall, of the outer edge of the fins, of the windows
FOOT = -4.
HEAD, TOP = 8.26, 12.14                          # foot and top of the round band above the windows
SLOTS = (10.48, 11.06)                           # the row of small openings, in every second bay
FIN_TOP = (10.45, 11.02)                         # height of a fin at its outer edge and at the wall
FIN_W = .42
SILL3, BAND3, HEAD2, SILL2, BAND2 = 6.64, 5.98, 5.68, 3.92, 3.24; LINTEL = 2.93
DOORS = 25.2                                     # radius of the wall with the doors
FRONT = range(-2, 3); PANELS = (-3, 3); TALL = [*range(4, 10), *range(-9, -3)]
DOME = np.array([(29.62, 12.20), (27.4, 14.05), (24.9, 15.85), (21.8, 18.05), (18.7, 20.0), (15.5, 21.75), (12.4, 23.2), (9.3, 24.45), (6.2, 25.4), (3.1, 26.0), (0., 26.2)])          # the roof from the edge to the middle: radius, height
HOODS = [k*45. for k in range(8)]; LOW = (-80., -37., 38., 80.)          # degrees from the front, to the right
MAST = 30.5
GREY = {'HeroStone': .95, 'HeroZinc': .95}
LIFT = 6.4                                       # the terrace lies so much above the street (README.md)
