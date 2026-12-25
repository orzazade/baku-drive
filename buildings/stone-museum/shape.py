"""The sizes of the Museum of Stone in metres. x to the right as seen from the square before the gables (south-west), y to the back (south-east, the sea), z up. Zero is the middle of the street map's outline, on the paving at the
front door. How they were found: README.md."""
FOOT = -3.                                # everything goes this far into the ground
X0, X1 = -23.10, 23.30                    # outer sides of the pair of halls
IN = -.80                                 # side wall of the right hall, where it stands before the left one
FL, FR, BACK = -5.10, -16.30, 16.20       # fronts of the left and the right hall, common back
CL, CR = -11.55, 11.35                    # middles of the gables
VALLEY = -.10
PLINTH, STAND = 2.75, .30                 # top of the smooth foot, how far it stands out
LEDGE = 5.50                              # thin band
CAP = 17.30, 17.95                        # capital of the corner piers
SLOPE = .28
rake = lambda d: 21.87 - SLOPE*abs(d)     # top of the sloping coping, d from the middle of the gable
roof = lambda d: 21.55 - SLOPE*abs(d)     # sheet metal
HALF = 3.43                               # raised part of a gable
DEEP = 1.20                               # its thickness
TOP = 23.29, 25.01                        # its coping: ends (at 3.87) and ridge
EYE = 21.62, 1.0, .69                     # round window: height, ring, opening
LANTERN = 3.57, 20.35, 22.95, 24.50       # glass strip: half width, foot, eave, ridge
# arches: (middle, half width, foot, top of the opening, border, top of the pointed border)
SIDE = 1.30, 7.10, 13.70, .43, 14.90      # north-east side; every 5.45 m
SIDER = 1.36, 7.00, 14.30, .43, 15.55     # south-west side, five of them
BLOCK = -16.05, -10.20, -35.70, -17.10, 6.10      # the stone block that carries the turbine
