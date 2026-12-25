"""The SOFAZ Tower as numbers. Axes as in first-outlines.json: zero in the middle of the round podium, x to the right of the front with the porch, y to the back, z up from
the paving, metres. README.md says how the numbers were found."""
import numpy as np

HALF = np.array([13.3, 14.1])           # half the glass shaft: along the avenue, to the back
NOTCH = .5                              # its corners are cut in by this much
DECK, GLASS = 22.7, 100.1               # roof of the podium; upper end of the glass
# upper edge of the pale strip of each storey; between 57.0 and 60.9 lies the open storey with the machines
LINES = [24.85, 28.87, 32.89, 36.91, 40.93, 44.95, 48.97, 52.99, 56.45]; UPPER = [61.75, 65.8, 69.7, 73.65, 77.65, 81.5, 85.4, 89.1, 94.7, 100.1]; STRIP = .95
BANDS = [(56.45, 57.0), (60.9, 61.75)]  # white ledges round the shaft
PARAPET = 101.55
TOP, BEAM = 112.1, 107.9                # pillars and beams: upper and lower edge
THICK, DEEP, GAP = 1.44, 3.6, 1.6       # a pillar: across, along the diagonal; free space to the corner of the shaft
DRUM = [(6.8, 107.9), (6.78, 108.7), (6.6, 109.8), (6.25, 110.9), (5.6, 112.1)]; UP, UP_TOP = 4.03, 117.0; MAST = 132.1
R, IN = 27.9, 27.6                      # podium: the stone, the glass
STONE = [(7.5, 10.4), (13.6, 17.1), (20.15, 23.65)]          # its three bands of stone
PORCH = (2.85, -30.6, 9.65)             # half its width, its front, its height
BAY = (6.05, -25.4)                     # half the width of the recess behind it, the back of the recess

NEAR = float(np.hypot(*HALF)); ALONG = HALF/NEAR; IN_R, OUT_R = NEAR + GAP, NEAR + GAP + DEEP          # pillars stand on the diagonals, at these distances from the middle


def diagonal(sx, sy):
    """Direction from the middle to a corner, and the one across it."""
    d = np.array([sx, sy])*ALONG; return np.array([*d, 0.]), np.array([-d[1], d[0], 0.])
