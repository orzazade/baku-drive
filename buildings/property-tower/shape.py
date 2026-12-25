"""The sizes, solved from two photographs of 30 March 2023 (README.md, "How the sizes were found"). x to the right of the front, y to the back, z up, zero on the forecourt."""
import numpy as np

TOP, FOOT, TURN = 114.3, 5.2, -84.6                            # top edge of the glass, roof of the low building where the tower stands on it, the whole turn in degrees (with the clock)
HOUSE = 116.6                                                  # top of the machine house on the roof
RIM = 1.5                                                      # glass above the last floor line
ROWS = 30; FLOOR = (TOP - RIM - FOOT)/ROWS                     # 3.59 m
share = lambda z: (np.asarray(z, float) - FOOT)/(TOP - FOOT)
wide = lambda z: 13.10*(1 + .024*share(z))                     # half the width and half the depth: 26.2 x 28.9 m at the foot, 26.8 x 27.0 m at the top
deep = lambda z: 14.45*(1 - .065*share(z))
turn = lambda z: np.radians(TURN*share(z))
# the red frame round the corner: height, from u on the front, to u on the right side
FRAME = (61.4, 68.2, .49, .39)
VENTS = {0: ((-.57, -.16), (.05, .88)), 1: ((-.89, -.72), (-.60, -.42), (-.26, .38)), 2: ((-.62, -.10), (.12, .80)), 3: ((-.80, -.30), (-.05, .55))}          # louvres in the 26th row; sides 2 and 3 guessed
# edge of the wavy roof, against the clock, and of the small house beside it; heights of the two
ROOF = [(-14.4, 27.), (-15.9, 18.4), (-18.9, 16.6), (-22.5, 18.9), (-25.8, 19.6), (-28.7, 17.1), (-29.3, 12.9), (-28.8, 9.1), (-26., 8.2), (-24.8, 3.5), (-24.6, -1.7), (-22.9, -4.4), (-20.4, -5.6), (-19.9, -10.5), (-19.6, -16.1), (-17.2, -20.2), (-15.1, -24.2), (-14.1, -28.1), (-12.3, -30.1), (-9.8, -30.7), (-7.4, -29.4), (-5.6, -25.9), (-2.9, -23.), (1.4, -21.1), (6.2, -19.3), (9., -19.6), (10.2, -23.2), (10., -27.1),
        (8.9, -31.), (10.1, -33.9), (12.7, -36.6), (13.9, -40.4), (15.6, -42.7), (18.5, -42.8), (20.6, -40.), (21.5, -34.), (20.9, -30.2), (21.4, -27.5), (23.5, -26.8), (25.8, -25.4), (27.2, -20.4), (27.2, -15.2), (27., -12.6), (28.6, -9.8), (32.9, -8.1), (37.4, -5.5), (39.3, -.9), (38.4, 3.3), (34., 6.1), (29.9, 8.5), (26.8, 12.2), (24.6, 17.2), (22.3, 21.), (20.1, 25.), (17.6, 28.4), (8., 29.6), (-6., 29.4)]
BEAN = [(-34.9, -13.), (-34.5, -18.5), (-32., -22.5), (-29.1, -25.7), (-26.3, -29.5), (-24.2, -30.6), (-21.3, -30.3), (-19.4, -27.9), (-18.9, -23.9), (-20.5, -20.3), (-23.7, -16.6), (-27.4, -13.), (-31.1, -10.6), (-34.1, -10.5)]
BEANTOP = 4.6
POOL = [(20.5, -42.), (42.6, -42.), (44.2, 27.6), (30.5, 27.6), (18., 14.)]          # edge of the water; the house stands in it
