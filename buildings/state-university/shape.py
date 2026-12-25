"""Measures of the three houses of Baku State University, in metres. How they were found: README.md.
Each house has its own axes: x to the right of the front, y to the back, z up. Zero of the main building is its forecourt; the blocks in the north have theirs 1.0 m higher, the block in the south 3.0 m higher."""
NAMES = ('BakuStateUniversity', 'BakuStateUniversity2', 'BakuStateUniversity3')

# --- main building -------------------------------------------------------------------------------------------------------------------------------------------
XC, PITCH, BAYS, FIN, DEEP = .26, 4.80, 13, .83, 1.21                 # middle bay, distance of the bays, how many, width of the fins, how far the windows lie back
X0, X1, XA = XC - 34.35, XC + 34.35, XC + 32.05                       # ends of the high front; end of its attic and ledge
FRONT, SIDE, HIGH, BACK = -35.52, -35.12, -26.80, -17.80               # planes of the fins, of the two strips at the ends, end of the high side walls, the back wall
LOWTOP, BACKTOP = 22.30, 18.05                                          # top of the lower part of the side walls, back edge of the roof
TOP, FRIEZE, LEDGE, OPEN, SLIT = 23.30, 18.13, 19.75, 18.13, (21.40, 22.44)
FLOOR = 1.35
W4, W3, W2, W1 = (14.78, 17.70), (10.92, 13.12), (6.72, 8.88), (2.62, 4.68)
WINGS = ((-91.10, X0, -30.60, -12.85), (X1, 89.10, -29.40, -11.70)); EAVE, RIDGE = 18.60, 21.60; WTOPS, WHIGH = (16.98, 13.02, 9.02, 4.88), (1.98, 2.20, 2.10, 2.10); WSTEP = 3.55
LINKS = ((-104.05, -91.10, -27.6, -16.6), (89.10, 105.45, -26.2, -16.0)); LEAVE = 15.60
HALL, HEAVE, STAGE = (-21.55, 19.00, -12.40, 35.55), 18.20, (-23.40, 19.60, 21.50, 35.55, 20.90)
NECK = (-12.45, 9.41, BACK, -12.40)
PORCH = dict(cx=.50, w1=7.67, w2=10.22, y1=-43.20, y2=-41.97, sag=.59, z0=5.28, z1=6.89, cols=(2.53, 7.58), cy=-39.67)
STAIR = (-11.75, 13.60, -43.00, -40.95)

# --- the two blocks in the north: B1 runs along the way, B2 stands across it. Their zero is the court before the door of B2, 1.0 m over the forecourt -------
B1 = (36.85, 52.30, -71.14, 13.01); B1TOP, B1WIN, B1HIGH = 36.55, 34.65, 1.90           # box; edge of the roof; upper edge of the highest windows; their height
B2 = (-36.87, 36.85, -7.32, 7.35); B2TOP, B2WIN, B2HIGH = 37.50, 34.75, 1.84
STOREY = 3.705; COURT = 0.; NORTHEAST = -1.50                                              # the court before the door of B2, the ground at the north-east corner

# --- the block in the south ------------------------------------------------------------------------------------------------------------------------------------
B3 = (-42.79, 42.80, -7.92, 7.87); B3TOP = 37.90; B3STEP = 3.62; B3WIN = (36.75, 33.85)     # upper edges of the highest row and of the one below it
HALL3 = (.17, 7.87, 9.10, 14.2)                                                             # the round hall behind: middle x, wall, half width, how far it reaches

# colours, light sent back, linear; measured in the photographs (README.md)
OLD, SAND, OCHRE, NEW = (.480, .438, .358), (.50, .405, .305), (.500, .418, .305), (.600, .552, .455)
PANEL = (.285, .135, .105)          # the red fields under the windows
BRICK, GRANITE, BLACK, REDTIN, TIN = (.250, .088, .062), (.105, .040, .038), (.030, .031, .034), (.300, .062, .056), (.250, .272, .270)
