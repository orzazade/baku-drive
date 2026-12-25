"""Measures of the hotel, in metres. x to the right of the front, y to the back, z up. Zero is the floor before the entrance. How they were found: README.md."""
NAME = 'QafqazHotel'
W, E, BACK, WALL = -36.5, 36.5, 15.9, -3.35                                                       # west, east, back; the white wall on the right
def Z(k): return 4.25 + 3.39*k                                                                    # floors above the ground floor
BAND = .56                                                                                       # height of the white bands
# glass front in three tiers: plane of the glass
def Y1(x): return -10.20 + max(0., x)**2/124.
def Y2(x): return -8.35 + max(0., x + 1.)**2/100.
Y3 = -7.10; TOP3 = 58.70
MULL = (-19.9, -16.6, -12.85, -9.12, -5.38, -1.62, 2.56, 6.60, 10.37, 14.16, 17.90, 21.65, 25.43, 29.30); WIDE = 6    # uprights; the sixth is a wide one
END2, END3 = 21.95, 10.12
STEPS = ((13.55, 21.8, 59.4), (21.8, 30.0, 52.6), (28.6, 36.5, 45.7))                                # the white wall: x, x, top
TOPS = [s[2] for s in STEPS]
PAIRS = ((15.55, 18.25), (23.1, 25.85), (30.45, 33.05)); PW, PH = 1.55, 2.40; ROWS = ((11, 16), (9, 14), (0, 12))        # two windows side by side: left edges; size; floors
# the tower
T0, T1, FRONT = -36.5, -19.9, -15.85
IN0, IN1 = -32.8, -23.65                                                                           # the round bay between the two piers
PIER = ((-15.85, -12.2, 53.4, -36.5, -19.9), (-12.2, -8.3, 58.8, -36.05, -19.72), (-8.3, 3.2, 65.4, -35.7, -19.55))        # y, y, top, x, x
WING = (-37.1, -5.1, 3.2, 64.1)                                                                     # block in the west: x, y, y, top
POSTX, BULGE, SWELL, HALL = -28.35, 1.50, .15, 9.9                                                    # HALL: right end of the glass hall on the roof
ARCH = ((-15.95, 55.25, 57.40, -33.4, -22.7), (-12.95, 61.25, 63.45, -33.1, -22.5))                                  # y of the front, height of the tips, of the middle, x, x
# colours, light sent back, linear
WHITE, STREET, FRAME, RAIL, STEEL = (.565, .565, .550), (.30, .295, .285), (.052, .046, .040), (.040, .038, .037), (.42, .42, .42)
