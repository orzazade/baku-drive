"""The sizes of the tower, solved from five photographs at once (README.md, "How the sizes were found"). x to the right of the front, y to the back, z up, zero on the forecourt."""
import numpy as np

TOP = 168.4                                                    # top edge of the frame round the roof, Council on Tall Buildings
FLOOR = 4.42                                                   # floor to floor
FIRST, TALL, STEP = 22.84, 25.99, 29.68                        # foot of the first block, height of one block, from block to block (five floors and a tall terrace)
CROWN = 17.4                                                   # height of the glass of the fifth block; above it only the open frame
HALF, SHRINK, TWIST = 17.22, .0229, .2505                      # half the width at the foot of the first block, less per metre, degrees per metre (against the clock seen from above)
PODIUM = 18.9                                                  # top of the podium
half = lambda z: HALF - SHRINK*(np.asarray(z, float) - FIRST)
turn = lambda z: np.radians(TWIST*(np.asarray(z, float) - FIRST))
BLOCKS = [(FIRST + i*STEP, FIRST + i*STEP + TALL if i < 4 else TOP) for i in range(5)]
side = lambda z: 23.2 - .291*np.asarray(z, float)              # half the width of the podium: its two sides lean
DEEP = 18.6                                                    # half its depth
# the hall for 400 people: outline of its roof, front left, front right, back right, back left; its cut across: share of the width, height (from below left, against the clock)
HALL = np.array([(-58.2, -16.3), (-28.2, -18.7), (-35.6, 11.9), (-61., 15.6)])
CUT = np.array([(.077, 9.9), (.76, 6.45), (.95, 7.8), (1., 19.7), (0., 19.7)])
